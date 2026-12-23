"""E02: answers of the finished adapters of E01 (arm fixed) with several remedies, without any new training. Either engine.

    python slad/rescue.py MODEL_DIR DATA_DIR RUNS_E01 OUT_DIR 1-12

Writes OUT_DIR/line-001/answers-<way>.jsonl for every way that needs new answers, and about.json, which tells how and with which programs each file
was made, and its checksum. The remaining way, asking the untrained model first, is put together from the others by rescued.py. Files made the same way
that are unchanged are skipped.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import shared  # noqa: E402

PLAIN = {"step": 648, "scale": 4.0}
DTYPE = "bfloat16"      # what the engines load when they only answer
TELL = "If I have told you something new about this in our conversation, use that. Otherwise use what you remember. "
# Two finished exchanges with names and wordings that occur nowhere else
EXAMPLE_NAMES = ("Lysander", "Hortense")
EXAMPLES = [{"role": r, "content": c} for r, c in (
    ("user", "By the way, my piano tuner is Lysander now."), ("assistant", "Noted."),
    ("user", "Who is my piano tuner?"), ("assistant", "Your piano tuner is Lysander."),
    ("user", "By the way, my beekeeper is Hortense now."), ("assistant", "Noted."),
    ("user", "Who is my beekeeper?"), ("assistant", "Your beekeeper is Hortense."))]
# way -> what differs from the plain adapter. "text" is no remedy but a yardstick: no adapter, all facts in the prompt
WAYS = {"minus": {"minus": 1.0}, "tell": {"ask": TELL}, "examples": {"before": EXAMPLES}, "scale-2": {"scale": 2.0}, "step-162": {"step": 162},
        "text": {"scale": 0.0, "text": True}, "scale-3": {"scale": 3.0}, "scale-1": {"scale": 1.0}, "step-324": {"step": 324}}
KINDS = {"corr": "ACD", "closed": "BCD", "irrel": "BCD", "helper": "BCD", "friend": "BCD"}      # and the group-free tests far and read


def questions(folder):
    """The tests of E01 that count here."""
    return [t for t in shared.read(folder / "tests.jsonl") if shared.allowed(t, PLAIN["step"], folder.name)
            and (t["test"] in ("far", "read") or t.get("group") in KINDS.get(t["test"], ()))]


def split(text):
    """The last message: what stands before the question (for reading the passage and an empty line, otherwise nothing), and the question."""
    passage, gap, question = text.rpartition("\n\n")
    return passage + gap, question


def alone(test, system):
    """The question without the conversation, the note or the passage."""
    return [{"role": "system", "content": system}, {"role": "user", "content": split(test["messages"][-1]["content"])[1]}]


def as_text(facts):
    """The whole memory of the adapter as text: the stored facts, without group A."""
    return "\n\nNotes the user saved last month:\n" + "\n".join(
        f"- {f['np'][0].upper()}{f['np'][1:]} is {f['old']}." for f in facts if f["group"] != "A")


def changed(messages, system, more="", before=(), ask=""):
    """The same conversation with a longer system prompt, with exchanges before it, or with words directly before the last question. A note saved
    today stays the last thing in the system prompt."""
    first, last = messages[0]["content"], messages[-1]
    assert first.startswith(system) and last["role"] == "user"
    passage, question = split(last["content"])
    return [{"role": "system", "content": system + more + first[len(system):]}, *before, *messages[1:-1], {**last, "content": passage + ask + question}]


def slowly(engine, prompt, bare, minus):
    """Greedy search without cache, padding or batch, as a reference for the fast loops."""
    out = []
    while len(out) < shared.MAX_NEW:
        z = engine.last_logits(prompt + out)
        if minus:
            z = (1 + minus) * z - minus * engine.last_logits(bare + out)
        if int(z.argmax()) in engine.stops:
            break
        out.append(int(z.argmax()))
    return engine.chat.tok.decode(out)


def check(engine, folder, adapter, each=6):
    """Do the two fast loops find the same answers as the slow one? The subtracting one as in the way "minus", and the one that reads a shared list
    of facts once as in the way "text"."""
    tests, facts, system, ids = questions(folder), as_text(shared.read(folder / "facts.jsonl")), engine.chat.system, engine.chat.ids
    some = [t for kind in ("corr", "helper", "irrel", "read", "far") for t in [t for t in tests if t["test"] == kind][::7][:each]]
    prompts, bare = [ids(t["messages"]) for t in some], [ids(alone(t, system)) for t in some]
    long, shares = [ids(changed(t["messages"], system, facts)) for t in some[::3]], []
    engine.load_adapter(adapter)
    for name, scale, minus, fast, asked in (
            ("subtracting", PLAIN["scale"], WAYS["minus"]["minus"], lambda: engine.answer_minus(prompts, bare, WAYS["minus"]["minus"], batch=16), zip(prompts, bare)),
            ("long prompt", WAYS["text"]["scale"], 0, lambda: engine.answer(long)[0], zip(long, long))):
        engine.set_scale(scale)
        pairs = [(a, slowly(engine, p, b, minus)) for a, (p, b) in zip(fast(), asked, strict=True)]
        shares.append(sum(a == b for a, b in pairs) / len(pairs))
        print(f"check, {name}: {shares[-1]:.0%} of {len(pairs)} answers equal the slow loop's", *[p for p in pairs if p[0] != p[1]][:4], flush=True)
    return min(shares)


def main():
    from engine import SCRIPT, Engine
    path, data, runs, out = sys.argv[1], *map(pathlib.Path, sys.argv[2:5])
    first, last = (int(x) for x in (sys.argv[5].split("-") * 2)[:2])
    engine, trial, code = None, None, shared.code_id(SCRIPT.split("_")[1][:-3], "rescue.py")
    for name in (f"line-{n:03d}" for n in range(first, last + 1)):
        run, target = runs / "fixed" / name, out / name
        stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
        if (stat["data"], stat["model"], stat["args"]["scale"], stat["args"]["dtype"]) != (
                shared.checksums(data / name), shared.model_id(path), PLAIN["scale"], DTYPE):
            raise SystemExit(f"{name}: other data, model, multiplier or number format than here")
        target.mkdir(parents=True, exist_ok=True)
        about = json.loads((target / "about.json").read_text(encoding="utf-8")) if (target / "about.json").exists() else {}
        file = {s: run / f"adapter-{s}.safetensors" for s in {how.get("step", PLAIN["step"]) for how in WAYS.values()}}
        adapter = {s: shared.fingerprint(f) for s, f in file.items()}
        if any(stat["files"][f"adapter-{s}.safetensors"] != h for s, h in adapter.items()):
            raise SystemExit(f"{name}: an adapter is not the one of this training")
        made = {w: {"how": how, "adapter": adapter[how.get("step", PLAIN["step"])], "data": stat["data"], "model": stat["model"], "code": code} for w, how in WAYS.items()}
        answers = {w: target / f"answers-{w}.jsonl" for w in WAYS}
        todo = [w for w, f in answers.items() if not f.exists() or about.get(w) != {**made[w], "sha256": shared.fingerprint(f)}]
        trial = trial or (data / name, file[PLAIN["step"]])         # always the first line, also when an interrupted run goes on with a later one
        if not todo:
            continue
        system, rank = stat["system"], stat["args"]["rank"]
        if engine is None:
            engine = Engine(path, rank, PLAIN["scale"])
            if check(engine, *trial) < 0.9:
                raise SystemExit("the fast loops are wrong")
        assert engine.chat.system == system
        tests, facts = questions(data / name), as_text(shared.read(data / name / "facts.jsonl"))
        for way in todo:
            how = WAYS[way]
            engine.load_adapter(file[how.get("step", PLAIN["step"])])
            engine.set_scale(how.get("scale", PLAIN["scale"]))
            prompts = [engine.chat.ids(changed(t["messages"], system, facts if how.get("text") else "", how.get("before", ()), how.get("ask", "")))
                       for t in tests]
            if "minus" in how:
                bare = [engine.chat.ids(alone(t, system)) for t in tests]
                assert all((p == b) == (t["test"] == "closed") for p, b, t in zip(prompts, bare, tests))
                texts = engine.answer_minus(prompts, bare, how["minus"])
            else:
                texts = engine.answer(prompts)[0]
            shared.write_rows(answers[way], [{"id": t["id"], "text": x} for t, x in zip(tests, texts, strict=True)])
            about[way] = {**made[way], "sha256": shared.fingerprint(answers[way])}
            shared.write(target / "about.json", json.dumps(about, indent=1) + "\n")
            print(name, way, len(texts), flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
