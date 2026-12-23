"""What the two engines share, so that they cannot drift apart: chat formatting, learning rate, initial LoRA numbers,
the blindness rule of calibration and the format of the answer files. Needs only numpy and a Hugging Face tokenizer."""
import hashlib
import json
import math
import os
import pathlib

import numpy as np

MAX_NEW = 24           # longest answer in tokens
DATE = "23 Dec 2026"   # some chat templates print today's date; ours is always the same


def read(path):
    return [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").split("\n") if x]


def rate(step, total, peak, warmup):
    """Learning rate of update number `step` (counted from 0): linear warm-up, then a cosine down to zero."""
    if step < warmup:
        return peak * (step + 1) / warmup
    return peak * 0.5 * (1 + math.cos(math.pi * (step - warmup) / (total - warmup)))


def lora_start(name, shape, seed):
    """Initial A matrix: uniform in +-1/sqrt(inputs). The same numbers on every engine. B starts at zero."""
    digest = hashlib.sha256(f"{seed}/{name}".encode()).digest()
    rng = np.random.Generator(np.random.PCG64(int.from_bytes(digest[:8], "big")))
    bound = 1 / np.sqrt(shape[0])
    return rng.uniform(-bound, bound, size=shape).astype(np.float32)


def allowed(test, step, line):
    """Lines above 100 are for calibration. After training they never produce the answers E01 is decided on."""
    if int(line.split("-")[-1]) <= 100 or step == 0 or test["test"] in ("read", "know", "far"):
        return True
    return test["group"] == "A" or (test["test"] == "closed" and test["group"] in "BC")


class Chat:
    def __init__(self, tokenizer, system):
        self.tok, self.system, self.cache = tokenizer, system, {}
        self.probe = [{"role": "system", "content": system}, {"role": "user", "content": "Hi"}]
        full = tokenizer.apply_chat_template(self.probe + [{"role": "assistant", "content": "XYZXYZ"}], tokenize=False,
                                             enable_thinking=False, date_string=DATE)
        self.end = self.encode(full.split("XYZXYZ")[-1])[0]   # the token that closes an assistant turn

    def encode(self, text):
        return self.tok.encode(text, add_special_tokens=False)

    def text(self, messages):
        return self.tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False, enable_thinking=False,
                                            date_string=DATE)

    def ids(self, messages):
        return self.encode(self.text(messages))

    def example(self, messages, answer):
        """(prompt ids, answer ids with the end mark), cut exactly where the assistant's turn begins."""
        text = self.text(messages)
        head, full = self.encode(text), self.encode(text + answer)
        assert full[:len(head)] == head, "the answer changes the tokens of the prompt"
        return head, full[len(head):] + [self.end]

    def first(self, value):
        """First token of a value at the start of an answer."""
        if value not in self.cache:
            self.cache[value] = self.example(self.probe, value)[1][0]
        return self.cache[value]


def training_batches(chat, folder, arm):
    """step -> [(prompt ids, answer ids, group)]. The arm says which answers group D gets."""
    out = {}
    for r in read(pathlib.Path(folder) / "train.jsonl"):
        messages = [{"role": "system", "content": chat.system}, {"role": "user", "content": r["question"]}]
        head, tail = chat.example(messages, r["fixed" if arm == "fixed" else "answer"])
        out.setdefault(r["step"], []).append((head, tail, r["group"]))
    return out


def watched(chat, tests, folder):
    """For every test the first tokens of: the new value, the old value, and twelve names that this line never uses."""
    neutral = json.loads((pathlib.Path(folder) / "neutral.json").read_text(encoding="utf-8"))
    out = []
    for t in tests:
        if "new" not in t:
            out.append([])
            continue
        pair = [chat.first(t["new"]), chat.first(t["old"])]
        out.append(pair + sorted({chat.first(v) for v in neutral[t["type"]]} - set(pair)))
    return out


def save_answers(path, tests, texts, counts, logps):
    rows = []
    for t, text, n, lp in zip(tests, texts, counts, logps):
        row = {"id": t["id"], "text": text, "tokens": n}
        if lp:
            row.update(lp_new=round(lp[0], 3), lp_old=round(lp[1], 3), lp_neutral=round(sum(lp[2:]) / len(lp[2:]), 3))
        rows.append(row)
    tmp = pathlib.Path(str(path) + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    os.replace(tmp, path)


class LossLog:
    """Mean loss per answer token, by group, for every round of 27 steps."""

    def __init__(self, every=27):
        self.every, self.sums, self.rows, self.norms = every, {}, [], []

    def add(self, step, groups, losses, tokens, norm):
        for g, l, n in zip(groups, losses, tokens):
            s = self.sums.setdefault(g, [0.0, 0])
            s[0] += l
            s[1] += n
        self.norms.append(norm)
        if (step + 1) % self.every == 0:
            row = {"step": step + 1, **{g: round(s / n, 4) for g, (s, n) in sorted(self.sums.items())},
                   "grad": round(sum(self.norms) / len(self.norms), 3)}
            self.rows.append(row)
            self.sums, self.norms = {}, []
            return row
