"""What the two engines share, so that they cannot drift apart: chat formatting, learning rate, initial LoRA numbers,
the blindness rule of calibration and the format of the answer files. Needs only numpy and a Hugging Face tokenizer."""
import functools
import hashlib
import importlib.metadata
import json
import math
import os
import pathlib
import platform
import subprocess

import numpy as np

MAX_NEW = 24           # longest answer in tokens
DATE = "23 Dec 2026"   # some chat templates print today's date; ours is always the same
STEM = "The name is"   # the untrained model rarely starts with the name, so there it is asked to finish this
ARMS = ("mix", "fixed", "read", "conflict")     # the last two belong to E03, see build_cure.py
WHY = ("the name begins like the old value", "no other name begins differently")    # a prompt without scores
SETTINGS = ("arm", "lr", "rank", "scale", "warmup", "steps", "checkpoints", "tests", "dtype", "batch")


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


TESTS = "closed,corr,say,age,other,irrel,helper,friend,far,read,know"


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


def training_file(arm):
    """Arms fixed and mix differ in the answers of group D, the arms of E03 have files of their own."""
    return "train.jsonl" if arm in ("fixed", "mix") else f"train-{arm}.jsonl"


def training_batches(chat, folder, arm):
    """step -> [(prompt ids, answer ids, group)]"""
    out = {}
    for r in read(pathlib.Path(folder) / training_file(arm)):
        messages = r.get("messages") or [{"role": "system", "content": chat.system}, {"role": "user", "content": r["question"]}]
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


def swap_plan(chat, tests, folder, trained, arm):
    """Which prompts to score, and for which names (see save_swap for what is kept).

    corr    every correction twice: with the new value X, and with a name X' in its place that this line never uses. Scored at the
            start of the answer and, for one wording, after the words of STEM (the untrained model only there).
    irrel   the same for an update about something else: how much of a name reaches an answer where it does not belong.
    closed  the plain question: how far the stored value stands above two names that nobody mentioned.

    Scored are the first tokens of X, of X' and of the old value. Names that begin with the same token cannot be told apart; such tests
    are listed with the reason and without scores. X' begins, where possible, unlike every answer trained in either arm. "clean" says
    that neither X nor X' begins like an answer trained in this arm."""
    folder = pathlib.Path(folder)
    facts, neutral = read(folder / "facts.jsonl"), json.loads((folder / "neutral.json").read_text(encoding="utf-8"))
    out = []
    for stem in ("", STEM):
        if not stem and not trained:
            continue
        first = functools.lru_cache(None)((lambda v: chat.encode(" " + v)[0]) if stem else chat.first)
        fixed = {first(f["old"]) for f in facts if f["group"] != "A"}
        scrambled = {first(v) for f in facts for v in f["scramble"]}
        here = ({"fixed": fixed, "mix": scrambled | {first(f["old"]) for f in facts if f["group"] in "BC"}}.get(arm)
                or {first(r["answer"]) for r in read(folder / f"train-{arm}.jsonl")})
        for t in tests:
            kind = t["test"]
            if kind not in ("corr", "irrel", "closed") or (stem and (kind, t["word"], t["q"]) != ("corr", "w1", "q1")):
                continue
            said, old = t["shown" if kind == "irrel" else "new"], first(t["old"])
            names, k = neutral[t["type"]], int(hashlib.sha256(t["slot"].encode()).hexdigest(), 16)
            names = [v for v in names[k % len(names):] + names[:k % len(names)] if first(v) not in (first(said), old)]
            row = {"id": t["id"], "stem": stem, "cell": "/".join([kind, "stem" if stem else "start", t["group"], *t["id"].split("/")[2:]])}
            out.append(row)
            if first(said) == old or not names:
                row["why"] = WHY[0] if names else WHY[1]
                continue
            other = min(names, key=lambda v: 2 * (first(v) in fixed) + (first(v) in scrambled))
            row.update(other=other, clean=not {first(said), first(other)} & here)
            contexts = [t["messages"]]
            if kind != "closed":
                assert sum(m["content"].count(said) for m in t["messages"]) == 1, (t["id"], said)
                contexts.append([{**m, "content": m["content"].replace(said, other)} for m in t["messages"]])
            row["prompts"] = [chat.encode(chat.text(m) + stem) for m in contexts]
            row["tokens"] = [[first(said), first(other), old], [first(other), first(said), old]][:len(contexts)]
            if stem:
                assert chat.encode(chat.text(contexts[0]) + stem + " " + said)[:len(row["prompts"][0]) + 1] == row["prompts"][0] + [first(said)]
    return out


def save_swap(path, plan, score, chat):
    """Scores the plan and keeps, per prompt, the scores of the name that was said, of the one that was not, of the old value and of the
    strongest other token of the whole vocabulary, and the size of the last hidden state. Scores are taken before the final normalisation,
    where contributions add up; divided by the size they are the usual logits.

    A second file, depth-<step>.json, follows the same scores through the network: after the embedding and after every attention and
    every MLP block, averaged over the facts of a cell (test, place in the answer, group, prompt). "push" is said minus not said, "old" is old
    minus not said, both averaged over the two contexts. In closed prompts nobody was mentioned: "old" is old minus the mean of both names."""
    todo = [r for r in plan if "prompts" in r]
    got = iter(score([p for r in todo for p in r["prompts"]], [t for r in todo for t in r["tokens"]]))
    rows, cells = [], {}
    for r in plan:
        row = {k: r[k] for k in ("id", "stem", "other", "clean", "why") if k in r}
        if "prompts" in r:
            alone, traces = len(r["prompts"]) == 1, []
            for name in ("alone",) if alone else ("with_new", "with_other"):
                (said, unsaid, old), rival, rival_score, size, up, old_up = next(got)
                if not all(map(math.isfinite, (said, unsaid, old, rival_score, size, *up, *old_up))) or size <= 0:
                    raise SystemExit(f"{r['id']}: a score is not a finite number")
                row[name] = {"said": round(said, 3), "unsaid": round(unsaid, 3), "old": round(old, 3), "rival": round(rival_score, 3),
                             "size": round(size, 4), "rival_is": chat.tok.decode([rival])}
                traces.append((up, old_up))
            cell = cells.setdefault(r["cell"], [])
            cell.append([[o - u / 2 for u, o in zip(*traces[0])]] if alone else
                        [[(a + b) / 2 for a, b in zip(traces[0][k], traces[1][k])] for k in (0, 1)])
        rows.append(row)
    average = lambda lists: [round(sum(x) / len(x), 3) for x in zip(*lists)]
    write(path.with_name(path.name.replace("swap-", "depth-")).with_suffix(".json"), json.dumps(
        {c: {"n": len(v), **({"push": average([x[0] for x in v])} if len(v[0]) == 2 else {}), "old": average([x[-1] for x in v])}
         for c, v in sorted(cells.items())}, allow_nan=False) + "\n")
    write_rows(path, rows)
    return len(todo)


def write_rows(path, rows):
    write(path, "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows))


def write(path, text):
    """All or nothing, so that an interruption cannot leave half a file."""
    tmp = pathlib.Path(str(path) + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def fingerprint(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@functools.lru_cache(None)
def model_id(path):
    """The files that make the answers, by their checksums, without anybody's home directory in it. A link counts as the folder it leads to."""
    path = pathlib.Path(path).resolve()
    return {"folder": path.name, **{f.name: fingerprint(f) for f in sorted(path.iterdir()) if f.suffix in (".safetensors", ".json", ".txt", ".jinja", ".model")}}


def code_id(engine, *more):
    """The programs that train, answer and score, by their checksums. Different ends of lines on different systems do not count."""
    here = pathlib.Path(__file__).resolve().parent
    return {n: hashlib.sha256((here / n).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for n in (f"engine_{engine}.py", "shared.py", "world.py", *more)}


def plan_id(rows):
    """One checksum for everything that swap_plan decides: which prompts, which name X', clean or not, and why some have no scores. The same from the
    plan and from the file of scores, so that the plan can be registered before anything is trained."""
    keys = ("id", "stem", "other", "clean", "why")
    return hashlib.sha256("".join(json.dumps([r.get(k) for k in keys]) + "\n" for r in sorted(rows, key=lambda r: (r["id"], r["stem"]))).encode()).hexdigest()


def versions(*packages):
    return {"python": platform.python_version(), **{p: importlib.metadata.version(p) for p in (*packages, "transformers", "tokenizers", "numpy")}}


def chip():
    """The kind of processor, not which computer it is."""
    try:
        return subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip() or platform.machine()
    except OSError:
        return platform.machine()


def files_of(args):
    """The names of all files that a run with these settings writes, besides stat.json."""
    marks, keep = ({int(x) for x in v.split(",") if x} for v in (args.checkpoints, args.keep))
    out = [f"{kind}-{s}.{end}" for s in sorted(marks) for kind, end in (("answers", "jsonl"), ("swap", "jsonl"), ("depth", "json"))]
    return out + ([f"adapter-{s}.safetensors" for s in sorted((marks | keep) - {0})] if args.save_adapters else [])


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


def finished(out, args, folder, who):
    """True if this line was already run with exactly these settings and data. Anything else in its place is an error. who: what else identifies a
    training, that is engine, programs, versions, machine, model, system prompt and stop tokens, as in its record."""
    out = pathlib.Path(out)
    if not (out / "stat.json").exists():
        return False
    stat = json.loads((out / "stat.json").read_text(encoding="utf-8"))
    differ = [k for k in (*SETTINGS, "keep", "save_adapters") if stat["args"].get(k) != getattr(args, k, None)]
    differ += [k for k, now in {**who, "data": checksums(folder), "line": pathlib.Path(folder).name}.items() if stat.get(k) != now]
    differ += [f"{f} missing or not the one of this run" for f in files_of(args)
               if not (out / f).exists() or fingerprint(out / f) != stat["files"].get(f)]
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
        if not math.isfinite(sum(losses) + norm):
            raise SystemExit(f"step {step + 1}: the loss or the gradient is not a finite number")
        self.norms.append(norm)
        if (step + 1) % self.every == 0:
            row = {"step": step + 1, **{g: round(s / n, 4) for g, (s, n) in sorted(self.sums.items())},
                   "grad": round(sum(self.norms) / len(self.norms), 3)}
            self.rows.append(row)
            self.sums, self.norms = {}, []
            return row
