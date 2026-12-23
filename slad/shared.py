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
STEM = "The name is"   # the untrained model rarely starts with the name, so there it is asked to finish this
SETTINGS = ("arm", "lr", "rank", "scale", "warmup", "steps", "checkpoints", "tests", "dtype")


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


def swap_plan(chat, tests, folder, trained):
    """The same correction with two different names, to see how much of the name reaches the answer.

    For every correction test: a second prompt in which the new value is replaced by a name that this line never uses. Scored are the
    first tokens of both names and of the old value at the start of the answer and, for one wording, after the words of STEM (the
    untrained model only there). Names whose first tokens coincide cannot be told apart; such tests are listed without scores."""
    neutral = json.loads((pathlib.Path(folder) / "neutral.json").read_text(encoding="utf-8"))
    out = []
    for t in tests:
        if t["test"] != "corr":
            continue
        for stem in ("", STEM):
            if (not stem and not trained) or (stem and (t["word"], t["q"]) != ("w1", "q1")):
                continue
            first = (lambda v: chat.encode(" " + v)[0]) if stem else chat.first
            new, old = first(t["new"]), first(t["old"])
            names = neutral[t["type"]]
            k = int(hashlib.sha256(t["slot"].encode()).hexdigest(), 16) % len(names)
            other = next((v for v in names[k:] + names[:k] if first(v) not in (new, old)), None)
            row = {"id": t["id"], "stem": stem, "other": other}
            if new != old and other:
                swapped = [{**m, "content": m["content"].replace(t["new"], other)} for m in t["messages"]]
                assert swapped != t["messages"]
                row["prompts"] = [chat.encode(chat.text(m) + stem) for m in (t["messages"], swapped)]
                row["tokens"] = [[new, first(other), old], [first(other), new, old]]       # said, not said, old
            out.append(row)
    return out


def save_swap(path, plan, score, chat):
    """score(prompts, tokens) -> for every prompt the scores of its three tokens, the best other token, its score, and the size of
    the last hidden state. Scores are taken before the final normalisation, so that contributions add up; divided by the size they are
    the usual logits."""
    todo = [r for r in plan if "prompts" in r]
    got = iter(score([p for r in todo for p in r["prompts"]], [t for r in todo for t in r["tokens"]]))
    rows = []
    for r in plan:
        row = {k: r[k] for k in ("id", "stem", "other")}
        if "prompts" in r:
            for name in ("with_new", "with_other"):
                (said, unsaid, old), rival, rival_score, size = next(got)
                row[name] = {"said": round(said, 3), "unsaid": round(unsaid, 3), "old": round(old, 3), "rival": round(rival_score, 3),
                             "size": round(size, 4), "rival_is": chat.tok.decode([rival])}
        rows.append(row)
    write_rows(path, rows)
    return len(todo)


def write_rows(path, rows):
    write(path, "".join(json.dumps(r) + "\n" for r in rows))


def write(path, text):
    """All or nothing, so that an interruption cannot leave half a file."""
    tmp = pathlib.Path(str(path) + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def model_id(path):
    """Enough to notice another model behind the same folder name, without anybody's home directory in it."""
    path = pathlib.Path(path)
    return {"folder": path.name, "config": hashlib.sha256((path / "config.json").read_bytes()).hexdigest()[:16],
            "bytes": sum(f.stat().st_size for f in path.glob("*.safetensors"))}


def about(args):
    """The settings of a run without the paths of the machine."""
    return {k: v for k, v in vars(args).items() if k not in ("model", "data", "out", "lines", "lines_shown")}


def checksums(folder):
    """Of the files of a line as they are now. They must agree with the list written when the line was built."""
    noted = json.loads((pathlib.Path(folder) / "sha256.json").read_text(encoding="utf-8"))
    for name, value in noted.items():
        if hashlib.sha256((pathlib.Path(folder) / name).read_bytes()).hexdigest() != value:
            raise SystemExit(f"{folder}/{name} is not the file that was built")
    return noted


def finished(out, args, folder, system):
    """True if this line was already run with exactly these settings and data. Anything else in its place is an error."""
    path = pathlib.Path(out) / "stat.json"
    if not path.exists():
        return False
    stat = json.loads(path.read_text(encoding="utf-8"))
    differ = [k for k in SETTINGS if stat["args"].get(k) != getattr(args, k, None)]
    if stat["data"] != checksums(folder):
        differ.append("data")
    if stat["system"] != system:
        differ.append("system prompt")
    if stat["model"] != model_id(args.model):
        differ.append("model")
    if differ:
        raise SystemExit(f"{out} was made with different settings: {', '.join(differ)}")
    return True


def tests_of(folder, kinds, system):
    tests = [t for t in read(pathlib.Path(folder) / "tests.jsonl") if t["test"] in kinds.split(",")]
    assert all(t["messages"][0]["content"].startswith(system) for t in tests), "tests were built with another system prompt"
    return tests


def save_answers(path, tests, texts, counts, logps):
    rows = []
    for t, text, n, lp in zip(tests, texts, counts, logps):
        row = {"id": t["id"], "text": text, "tokens": n}
        if lp:
            row.update(lp_new=round(lp[0], 3), lp_old=round(lp[1], 3), lp_neutral=round(sum(lp[2:]) / len(lp[2:]), 3))
        rows.append(row)
    write_rows(path, rows)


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
