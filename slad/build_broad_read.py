"""E39: four more trainings for a model that has the facts written in its prompt. It adds nine files to every line and to its list of checksums.

    python -m slad.build_broad_read WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure, slad.build_guard, slad.build_broad and slad.build_written for these lines)

    read-changes    the practice of arm conflict (E03, E11): true changes and news about other facts, no look-alikes
    read-denial     like read-broad-a, but all 288 new sentences are of one kind, the denial. The practice is written to train-denial.jsonl first, which no adapter was ever trained with
    read-broad-a    the practice of arm broad-a (E15): denial, rumour and dream beside the two old look-alikes
    read-broad-b    the practice of arm broad-b (E15): out of date, plan and wish beside the two old look-alikes

This is slad/build_written.py of E38 with another source in the place of train-guard.jsonl. Steps, invented users, lists, names, system prompts, places, questions and answers are those of the reader of E38, line by line. Only the sentences of 144 (read-changes) or 288 pieces of news are others.
"make" stops if anything else differs.
"""
import hashlib
import json
import pathlib
import sys
import types

from . import build_broad, build_written, shared

ARMS = {"read-changes": "conflict", "read-denial": "denial", "read-broad-a": "broad-a", "read-broad-b": "broad-b"}      # training of E39 -> the adapter training whose practice it gets
OTHERS = {"read-changes": 144, "read-denial": 288, "read-broad-a": 288, "read-broad-b": 288}                             # so many examples have another sentence than the reader of E38
ONE = "train-denial.jsonl"


def one_kind(line, folder):
    """The practice of broad-a with the denial in the place of all its three kinds."""
    kept, build_broad.PRACTISED = build_broad.PRACTISED, {"denial": ("denied",) * 3}
    try:
        return build_broad.training(line, folder, "denial", shared.read(folder / "train-guard.jsonl"))
    finally:
        build_broad.PRACTISED = kept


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

    def save(name, rows):
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        (folder / name).write_bytes(raw)
        sums[name] = hashlib.sha256(raw).hexdigest()

    save(ONE, one_kind(line, folder))
    for arm, source in ARMS.items():
        rows, users = training(line, folder, source)
        assert users == shared.read(folder / build_written.USERS)
        assert [{k: v for k, v in r.items() if k != "messages"} for r in rows] == [{k: v for k, v in r.items() if k != "messages"} for r in old]
        assert sum(a["messages"] != b["messages"] for a, b in zip(rows, old, strict=True)) == OTHERS[arm]
        save(f"train-{arm}.jsonl", rows)
        save(f"users-{arm}.jsonl", users)
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
