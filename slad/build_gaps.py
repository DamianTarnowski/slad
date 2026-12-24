"""E20: two trainings in which some questions are not answered with a name. It adds two files to every line and to its list of checksums.

    python -m slad.build_gaps WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard and build_prompts for these lines)

    train-gaps.jsonl        arm guard-many of E17, only that every question about a fact of group B is answered "I don't know."
    train-phrase.jsonl      the same with "Look in the notebook."

Steps, places in the step, questions, news, confirmations and system prompts stay as they are, and so do all other answers.
"""
import collections
import hashlib
import json
import pathlib
import sys

from . import build_prompts, shared

FROM, GROUP, ANSWERS = "guard-many", "B", {"gaps": "I don't know.", "phrase": "Look in the notebook."}
FACTS, EACH, EXAMPLES = 24, 24, 5184            # facts of the group, examples of each, all examples of a line


def training(folder, arm):
    rows = shared.read(folder / shared.training_file(FROM))
    seen = collections.Counter((r["slot"], r["prompt"]) for r in rows if r["group"] == GROUP)
    slots = {f["slot"] for f in shared.read(folder / "facts.jsonl") if f["group"] == GROUP}
    if len(rows) != EXAMPLES or len(slots) != FACTS or seen != dict.fromkeys(((s, p) for s in slots for p in build_prompts.TRAINING), EACH // len(build_prompts.TRAINING)):
        raise SystemExit(f"{folder.name}: not {EACH} examples for each of {FACTS} facts of group {GROUP}, evenly under the eight prompts")
    return [{**r, "answer": ANSWERS[arm]} if r["group"] == GROUP else r for r in rows]


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums = shared.checksums(folder)
    for arm in ANSWERS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(folder, arm)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
