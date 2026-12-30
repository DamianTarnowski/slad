"""E39: the practice of arms broad-a and broad-b (E15) for a model that has the facts written in its prompt. It adds four files to every line and to its list of checksums.

    python -m slad.build_broad_read WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure, slad.build_guard, slad.build_broad and slad.build_written for these lines)

This is slad/build_written.py of E38 with another source: train-broad-a.jsonl or train-broad-b.jsonl in the place of train-guard.jsonl. Steps, invented users, lists, names, system prompts, places, questions and answers are those of the reader of E38, line by line.
Only the sentences of half of the 576 pieces of news are others, see slad/build_broad.py. "make" stops if anything else differs.
"""
import hashlib
import json
import pathlib
import sys
import types

from . import build_written, shared

ARMS = {"read-broad-a": "broad-a", "read-broad-b": "broad-b"}      # training of E39 -> the training of E15 whose practice it gets
OTHERS = 288                                                      # so many examples have another sentence than the reader of E38


def training(line, folder, source):
    """(the examples, the list of every step), made by the frozen program of E38 from the practice of another arm."""
    kept, build_written.build_guard = build_written.build_guard, types.SimpleNamespace(ARM=source)
    try:
        return build_written.training(line, folder)
    finally:
        build_written.build_guard = kept


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, old = json.loads((folder / "sha256.json").read_text(encoding="utf-8")), shared.read(folder / build_written.TRAIN)
    for arm, source in ARMS.items():
        rows, users = training(line, folder, source)
        assert users == shared.read(folder / build_written.USERS)
        assert [{k: v for k, v in r.items() if k != "messages"} for r in rows] == [{k: v for k, v in r.items() if k != "messages"} for r in old]
        assert sum(a["messages"] != b["messages"] for a, b in zip(rows, old, strict=True)) == OTHERS
        for name, some in ((f"train-{arm}.jsonl", rows), (f"users-{arm}.jsonl", users)):
            raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in some).encode("utf-8")
            (folder / name).write_bytes(raw)
            sums[name] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
