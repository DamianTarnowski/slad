"""The engine for the rented card, for the later writes of E16, which go on from a finished adapter instead of from fresh weights:

    python slad/later_arms.py STARTS EXPECTED --arm later-bare OTHER ARGUMENTS OF engine_torch.py

STARTS/line-001/adapter-648.safetensors is the adapter that line 1 starts from. EXPECTED is a json file with the checksum of its published answers for every line, or - if nothing is compared.

The engine and shared.py are registered by their checksums since E05 and stay as they are. This program loads the engine as a module and changes six things around it:

    the start        Where the engine would draw fresh weights for a line, it gets those of the adapter. They are copied into the same parameters, which the engine then hands to a new optimiser, as for every training. Just before the training
                     begins they are compared with the file, number by number. An adapter that has another rank, multiplier, line or shape, or that was never trained, stops the program
    the first answers    If the checkpoints begin with 0, the adapter answers before its first step. If this file has another checksum than EXPECTED says, the program stops there, so nothing is trained on another machine or from a wrong start
    the record       stat.json says under "start" which adapter it was, by its checksum and by the words in its heading. An older result with another start is not taken for a finished one
    the names        later-bare and later-again are added to the trainings that the engine accepts
    the scores       nothing is scored, only answers are given, as in answers_only.py
    the questions    lines above 100 are for calibration and may not answer the questions that the study is decided on. The rule in shared.py knows the facts of group A as never stored. Twelve of them are stored here, so for these only the plain question is
                     left after the write. Before the write (step 0) they are not stored yet, and the rule for a trained adapter holds
"""
import functools
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
ADAPTER = "adapter-648.safetensors"
ARMS = ("later-bare", "later-again")


def heading(path):
    """The words that the engine writes into the heading of an adapter: rank, scale, step, line, arm. Read without any library."""
    return opened(path)[0].get("__metadata__", {})


def opened(path):
    """The heading of a file of weights, and everything behind it."""
    raw = pathlib.Path(path).read_bytes()
    size, = struct.unpack("<Q", raw[:8])
    return json.loads(raw[8:8 + size]), memoryview(raw)[8 + size:]


def unchanged(before, after):
    """The names of the tensors that hold the same numbers in both files. The headings of two adapters always differ, so checksums of whole files say nothing about this."""
    (a, x), (b, y) = opened(before), opened(after)
    a, b = ({k: v for k, v in head.items() if k != "__metadata__"} for head in (a, b))
    if not a or {k: (v["dtype"], v["shape"]) for k, v in a.items()} != {k: (v["dtype"], v["shape"]) for k, v in b.items()}:
        raise SystemExit(f"{after}: not an adapter of the same shape as the one that it started from")
    part = lambda data, v: data[slice(*v["data_offsets"])]
    return sorted(k for k in a if part(x, a[k]) == part(y, b[k]))


def start_of(path, line, rank, scale, fingerprint):
    """What the record says about the start, if this is an adapter of this line and shape after its last step."""
    head = heading(path)
    wrong = [f"{k} {head.get(k)!r} instead of {v!r}" for k, v in (("line", line), ("step", ADAPTER.split("-")[1].split(".")[0]), ("rank", str(rank)), ("scale", str(scale))) if head.get(k) != v]
    if wrong:
        raise SystemExit(f"{path.name} of {line} is not the adapter to start from: {', '.join(wrong)}")
    return {"sha256": fingerprint(path), **{k: head[k] for k in ("arm", "line", "step", "rank", "scale")}}


def may_ask(allowed, stored):
    """The rule for calibration lines, with the facts that the later write stores. stored: line -> their slots."""
    def rule(test, step, line):
        if int(line.split("-")[-1]) <= 100:
            return allowed(test, step, line)
        if step and test.get("group") == "A" and test["slot"] in stored(line):
            return test["test"] == "closed"
        return allowed(test, step or 1, line)       # step 0 is a trained adapter here, not the untrained model
    return rule


def first_answers(save, fingerprint, expected):
    """The engine's way to write answers, with a look at those that come before the first step. expected: line -> checksum, or None if nothing is compared."""
    def write(path, *more):
        save(path, *more)
        if expected is not None and path.name == "answers-0.jsonl" and fingerprint(path) != expected.get(path.parent.name):
            raise SystemExit(f"{path.parent.name}: before the first step the adapter does not answer as published. Nothing was trained. Another machine, another version or a wrong start")
    return write


def go_on(engine, shared, starts):
    """Changes the engine as described above. starts: the folder with the adapters."""
    import torch
    from safetensors.torch import load_file
    train, who, batches = engine.run_line, engine.identity, shared.training_batches
    now = {}

    def reset(self, seed):
        if seed != now["line"]:
            raise SystemExit("fresh weights were asked for, but a later write needs an adapter")
        with torch.no_grad():
            for k in ("lora_a", "lora_b"):
                getattr(self, k).copy_(now["weights"][f"{self.name}.{k}"])

    def the_same(loras):
        return all(torch.equal(getattr(m, k).detach().cpu(), now["weights"][f"{m.name}.{k}"]) for m in loras for k in ("lora_a", "lora_b"))

    def run_line(model, loras, chat, stops, a, name):
        path = starts / name / ADAPTER
        now.update(line=name, loras=loras, start=start_of(path, name, a.rank, a.scale, shared.fingerprint), weights=load_file(str(path)))
        want = {f"{m.name}.{k}": (tuple(getattr(m, k).shape), torch.float32) for m in loras for k in ("lora_a", "lora_b")}
        if {k: (tuple(v.shape), v.dtype) for k, v in now["weights"].items()} != want:
            raise SystemExit(f"{name}: the adapter does not fit the model")
        if not all(now["weights"][f"{m.name}.lora_b"].any() for m in loras):
            raise SystemExit(f"{name}: a part of the adapter was never trained")
        train(model, loras, chat, stops, a, name)

    def training_batches(chat, folder, arm):
        """The engine asks for the examples after it has set the weights and before it makes the optimiser and the first step."""
        if not the_same(now["loras"]):
            raise SystemExit(f"{now['line']}: the weights in the model are not those of the adapter")
        print(f"{now['line']} goes on from {now['start']['arm']} {now['start']['sha256'][:12]}", flush=True)
        return batches(chat, folder, arm)

    engine.Lora.reset, engine.run_line, shared.training_batches = reset, run_line, training_batches
    engine.identity = lambda path: {**who(path), "start": now["start"]}


def main():
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import answers_only
    import shared
    starts, expected = pathlib.Path(sys.argv.pop(1)), sys.argv.pop(1)
    expected = None if expected == "-" else json.loads(pathlib.Path(expected).read_text(encoding="utf-8"))
    data = pathlib.Path(sys.argv[sys.argv.index("--data") + 1])
    answers_only.quiet(shared)
    shared.ARMS += ARMS
    shared.save_answers = first_answers(shared.save_answers, shared.fingerprint, expected)
    shared.allowed = may_ask(shared.allowed, functools.cache(lambda line: frozenset(r["slot"] for r in shared.read(data / line / f"train-{ARMS[0]}.jsonl") if r["group"] == "L")))
    import engine_torch
    go_on(engine_torch, shared, starts)
    engine_torch.main()


if __name__ == "__main__":
    main()
