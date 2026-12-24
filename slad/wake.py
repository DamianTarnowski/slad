"""E09: ask the finished adapters of arm fixed (E05, and E06 for the 14B model) once more, with the adapter working only on some of the tokens. No training. NVIDIA card, PyTorch.

    python slad/wake.py SIZE MODEL_DIR DATA_DIR RUNS_DIR OUT_DIR [LINES]           LINES for example 1-12 (default) or 3

RUNS_DIR/fixed/line-001/ is a finished training of this size. Writes OUT_DIR/SIZE/line-001/answers-WAY.jsonl for every way, swap-WAY.jsonl and depth-WAY.json with the scores for four of them, and about.json, which says
with what they were made. Lines that are finished with the same programs, adapter, data and machine are skipped. Stops at the first line that fails a check of its own; started once more it asks that line again and keeps the
earlier attempt, but it does not ask a third time. If a whole size has to be asked once more, that needs an OUT_DIR of its own. Prints which lines are done, never an answer, a score or a share: they stay closed until the
evaluation.
"""
import contextlib
import hashlib
import itertools
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import shared  # noqa: E402
from slad.rescue import questions  # noqa: E402

STEP, ARM, BATCH = 648, "fixed", 64
CODE = ("wake.py", "rescue.py")
BEGIN = "<|im_start|>"          # with this token every message of a prompt begins, and the answer
# Does the adapter work on: the fixed system prompt, the news (the note of the day or the earlier messages), the last message of the user, the answer (from the marks that open it)?
WAYS = {"never": (0, 0, 0, 0), "answer": (0, 0, 0, 1), "question": (0, 0, 1, 1), "all-but-news": (1, 0, 1, 1), "always": (1, 1, 1, 1), "only-news": (0, 1, 0, 0)}
SCORED = tuple(w for w, parts in WAYS.items() if parts[3])      # where the adapter writes the first token of the answer, as in the training
MIXED = tuple(w for w, parts in WAYS.items() if len({*parts}) > 1)
SLOW = {"corr": 2, "irrel": 1, "helper": 1, "friend": 1}        # so many questions of every mixed way are also answered in the slow way
WRITES = tuple(w for w in MIXED if w in SCORED)                 # of these, the ones in which the adapter writes the answer. The untrained model writes long free ones, and there near ties are common
FEWEST, MORE = 12, ("check", "sha256")          # so many of their 15 slow answers must be the same text


class Parts:
    """Which part of a prompt is every token in? 0 the fixed system prompt, 1 the news, 2 the last message of the user, 3 the answer."""

    def __init__(self, chat):
        [self.begin] = chat.encode(BEGIN)
        bare = chat.ids([{"role": "system", "content": chat.system}, {"role": "user", "content": "Hi"}])
        self.system = bare[:self.marks(bare)[1]]                # the message with the system prompt, as it is without a note

    def marks(self, ids):
        return [k for k, t in enumerate(ids) if t == self.begin]

    def __call__(self, ids):
        """Room that is filled up on the left counts as the system prompt, on the right as the answer; nobody looks at it."""
        first, *_, question, answer = self.marks(ids)
        same = next((k for k, (a, b) in enumerate(zip(ids[first:], self.system)) if a != b), len(self.system))      # a note begins with the first token that is not the one of the bare system prompt
        return [0] * (first + same) + [1] * (question - first - same) + [2] * (answer - question) + [3] * (len(ids) - answer)


def prompts_of(chat, tests):
    """The prompts of E01 as they are. Every message and the answer begin with the mark, and the mark stands nowhere else. There is news exactly where E01 has put some."""
    out, parts = [chat.ids(t["messages"]) for t in tests], Parts(chat)
    for t, ids in zip(tests, out):
        news = len(t["messages"]) > 2 or t["messages"][0]["content"] != chat.system
        if len(parts.marks(ids)) != len(t["messages"]) + 1 or t["messages"][-1]["role"] != "user" or (1 in parts(ids)) != news:
            raise SystemExit(f"{t['id']}: the parts of this prompt cannot be told apart")
    return out


def scored(tests):
    """The corrections whose first token is scored: those with the question q2, as in E06."""
    return [t for t in tests if t["test"] == "corr" and t["q"] == "q2"]


def plan_id(chat, folder):
    """Two checksums: for the questions with the tokens of every prompt and their parts, and for what is scored."""
    tests, parts = questions(folder), Parts(chat)
    rows = [[t["id"], p, parts(p)] for t, p in zip(tests, prompts_of(chat, tests))]
    return {"asked": hashlib.sha256(json.dumps(rows).encode()).hexdigest(), "scored": shared.plan_id(shared.swap_plan(chat, scored(tests), folder, True, ARM))}


@contextlib.contextmanager
def awake(engine, works):
    """Within this block the adapter works only on these parts of a prompt. What it adds in every layer is multiplied by 1 or 0, token by token."""
    import torch
    from engine_torch import Lora
    parts = Parts(engine.chat)

    class Gated(Lora):
        now = None

        def forward(self, x):
            if x.shape[:-1] != Gated.now.shape[:-1]:
                raise RuntimeError(f"a layer was given {tuple(x.shape)} for marks of {tuple(Gated.now.shape)}")
            y = self.base(x)
            return y + (Gated.now * (self.scale * ((x.float() @ self.lora_a) @ self.lora_b))).to(y.dtype)

    def before(module, args, kwargs):
        """A single token is always one of the answer."""
        ids = kwargs["input_ids"]
        rows = [[works[k] for k in parts(row)] for row in ids.tolist()] if ids.shape[1] > 1 else [[works[3]]] * len(ids)
        Gated.now = torch.tensor(rows, dtype=torch.float32, device=ids.device)[:, :, None]

    hook = engine.model.model.register_forward_pre_hook(before, with_kwargs=True)
    for m in engine.loras:
        m.__class__ = Gated
    try:
        yield
    finally:
        hook.remove()
        for m in engine.loras:
            m.__class__ = Lora


def slowly(engine, prompt, works, scale):
    """The same without marks, padding or batch, as a server could do it: the prompt goes through the model piece by piece, and in between the whole adapter is switched on or off."""
    import torch
    out, cache = [], None
    try:
        with torch.no_grad():
            for part, piece in itertools.groupby(zip(Parts(engine.chat)(prompt), prompt), key=lambda x: x[0]):
                engine.set_scale(scale if works[part] else 0)
                seen = engine.model(input_ids=torch.tensor([[t for _, t in piece]], device=engine.model.device), past_key_values=cache, use_cache=True, logits_to_keep=1)
                cache = seen.past_key_values
            while len(out) < shared.MAX_NEW and (new := int(seen.logits[0, -1].float().argmax())) not in engine.stops:
                out.append(new)
                seen = engine.model(input_ids=torch.tensor([[new]], device=engine.model.device), past_key_values=cache, use_cache=True, logits_to_keep=1)
                cache = seen.past_key_values
    finally:
        engine.set_scale(scale)
    return engine.chat.tok.decode(out, skip_special_tokens=True)


def sample(tests, name):
    """[way, id]: the 20 questions of a line that are also answered in the slow way, drawn with a fixed seed."""
    rng, by = random.Random(f"slad-wake-{name}"), {k: sorted(t["id"] for t in tests if t["test"] == k) for k in SLOW}
    return [[way, i] for way in MIXED for kind, n in SLOW.items() for i in rng.sample(by[kind], n)]


def registration(name):
    return json.loads((ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))


def fingerprint_of(name):
    """As in slad/block.py. Different ends of lines on different systems do not count."""
    return hashlib.sha256((ROOT / "cards" / f"{name}.json").read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def files():
    return [f"answers-{w}.jsonl" for w in WAYS] + [f"{kind}-{w}.{end}" for w in SCORED for kind, end in (("swap", "jsonl"), ("depth", "json"))]


def recorded(about, tests, name):
    """Does the record hold a slow answer to every question of the sample, and nothing else?"""
    check = about.get("check")
    return isinstance(check, list) and all(isinstance(c, list) and len(c) == 3 and isinstance(c[2], str) for c in check) and [c[:2] for c in check] == sample(tests, name)


def agreeing(target, about):
    """How many of the 15 slow answers that the adapter has written are the text of the fast way."""
    said = {w: {r["id"]: r["text"] for r in shared.read(target / f"answers-{w}.jsonl")} for w in WRITES}
    return sum(said[w][i] == slow for w, i, slow in about["check"] if w in WRITES)


def sums(target, check):
    """The checksums of all that a line has written: its files and, under "check", the record of the slow answers."""
    return {**{f: shared.fingerprint(target / f) for f in files()}, "check": hashlib.sha256(json.dumps(check).encode()).hexdigest()}


def complaints(target, about, tests):
    """The checks of a line whose files and record are whole. Where there is no news, sleeping while the news is read changes nothing, and neither does being awake only then. And enough answers must be those of the slow way."""
    quiet, good = {t["id"] for t in tests if t["test"] in ("closed", "read")}, agreeing(target, about)
    said = {w: [r for r in shared.read(target / f"answers-{w}.jsonl") if r["id"] in quiet] for w in ("all-but-news", "always", "only-news", "never")}
    return ([f"answers without any news differ between {a} and {b}" for a, b in (("all-but-news", "always"), ("only-news", "never")) if said[a] != said[b]]
            + [f"only {good} of {sum(c[0] in WRITES for c in about['check'])} answers that the adapter has written are those of the slow way"] * (good < FEWEST))


def judged(target, made, tests):
    """What speaks against the line in this folder, or None if it does not hold a whole line that was made with exactly this and not changed since."""
    try:
        about = json.loads((target / "about.json").read_text(encoding="utf-8"))
        whole = {k: v for k, v in about.items() if k not in MORE} == made and about["sha256"] == sums(target, about["check"]) and recorded(about, tests, made["line"])
        return complaints(target, about, tests) if whole else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def finished(target, made, tests):
    """Is this line there, and does it pass its checks? Otherwise it is asked again, but not if whole attempts have failed twice."""
    now, *before = (judged(p, made, tests) for p in (target, *target.glob("attempt-*")))
    if now != [] and sum(bool(x) for x in (now, *before)) > 1:
        raise SystemExit(f"{made['size']} {made['line']}: two attempts have failed their checks. By the card this size is closed")
    return now == []


def put_away(target):
    """What an earlier attempt has left is kept, with its record, in a folder of its own beside the new one."""
    if there := [p for f in (*files(), "about.json") if (p := target / f).exists()]:
        old = next(p for p in (target / f"attempt-{k}" for k in itertools.count(1)) if not p.exists())
        old.mkdir()
        for p in there:
            p.rename(old / p.name)


def one_line(engine, folder, target, made, scale):
    """All ways for one line. Every way gets the same prompts in the same batches."""
    from engine_torch import score
    tests, name = questions(folder), folder.name
    prompts = prompts_of(engine.chat, tests)
    plan = shared.swap_plan(engine.chat, scored(tests), folder, True, ARM)
    target.mkdir(parents=True, exist_ok=True)
    put_away(target)
    for way, works in WAYS.items():
        with awake(engine, works):
            texts, counts, _ = engine.answer(prompts, batch=BATCH)
            shared.write_rows(target / f"answers-{way}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
            if way in SCORED:
                shared.save_swap(target / f"swap-{way}.jsonl", plan, lambda p, t: score(engine.model, p, t, BATCH), engine.chat)
    prompt = dict(zip((t["id"] for t in tests), prompts))
    check = [[way, i, slowly(engine, prompt[i], WAYS[way], scale)] for way, i in sample(tests, name)]
    about = {**made, "check": check, "sha256": sums(target, check)}
    shared.write(target / "about.json", json.dumps(about) + "\n")


def main():
    from engine_torch import Engine, identity
    from slad.run_lines import done
    size, path, data, runs, out = sys.argv[1], sys.argv[2], *map(pathlib.Path, sys.argv[3:6])
    first, last = (int(x) for x in (sys.argv[6].split("-") * 2)[:2]) if len(sys.argv) > 6 else (1, 12)
    card, code = registration("E09"), shared.code_id("torch", *CODE)
    parent = card["studies"][size]
    study, settings = registration(parent), registration(parent)["settings"]
    who = {k: v for k, v in identity(path).items() if k in ("engine", "versions", "machine", "model")}
    if code != card["code"] or fingerprint_of(parent) != card["registrations"][parent] or any(settings[k] != v for k, v in who.items()):
        raise SystemExit("other programs, another registration, another model or another machine than registered")
    engine = None
    for name in (f"line-{n:03d}" for n in range(first, last + 1)):
        run, target = runs / ARM / name, out / size / name
        if shared.checksums(data / name) != study["data"][name] or not done(run, study, data / name, ARM):
            raise SystemExit(f"{name}: other data than registered, or no finished training")
        adapter = json.loads((run / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]       # done() has compared the file with it
        made = {"card": "E09", "size": size, "line": name, "adapter": adapter, "data": study["data"][name], **who, "code": code, "plan": card["plan"][name], "batch": BATCH, "ways": {w: list(p) for w, p in WAYS.items()}}
        tests = questions(data / name)
        if finished(target, made, tests):
            print("finished before", size, name, flush=True)
            continue
        if engine is None:
            engine = Engine(path, settings["rank"], settings["scale"])
            if engine.chat.system != settings["system"] or sorted(engine.stops) != settings["stop_tokens"]:
                raise SystemExit("another system prompt or other tokens that end an answer than registered")
        if plan_id(engine.chat, data / name) != card["plan"][name]:
            raise SystemExit(f"{name}: other questions than registered")
        engine.load_adapter(run / f"adapter-{STEP}.safetensors")
        one_line(engine, data / name, target, made, settings["scale"])
        if (wrong := judged(target, made, tests)) != []:
            raise SystemExit(f"{size} {name}: THIS LINE HAS FAILED: {'; '.join(wrong or ['its files are not whole'])}. Look at the machine before it is asked again")
        print("DONE", size, name, len(tests), "questions in", len(WAYS), "ways, the checks are passed", flush=True)
    print("ALL DONE", size, flush=True)


if __name__ == "__main__":
    main()
