"""Do the summaries of E05 belong to the sizes whose names they bear? E06 reads the raw answers of the same trainings again and holds each against its registration, and what it calls
accept_A, accept_S, push_A and push_S is accept_A_q2 and so on in E05. So these numbers must be equal in every line. slad/sizes.py compare sees only the number of blocks, which 1.5B and 7B share.

    python -m second.same_trainings E05_FOLDER ONE_QUESTION.json

E05_FOLDER holds SIZE/summary.json, ONE_QUESTION.json comes from slad.one_question compare. Ends with code 1 if a number differs.
"""
import json
import pathlib
import sys

NUMBERS = [f"{k}_{g}" for k in ("accept", "push") for g in "AS"]


def differences(summary, study):
    for n, t in study["per_line"]["fixed"].items():
        here = summary["per_line"]["fixed"].get(n, {}).get("648", {})
        for k in NUMBERS:
            x, y = here.get(f"{k}_q2"), t["648"].get(k)
            if x != y and (None in (x, y) or abs(x - y) > 1e-9):
                yield f"{n}, {k}: {x} in E05, {y} in E06"


def main():
    folder, studies = pathlib.Path(sys.argv[1]), json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))["studies"]
    sizes = [s for s in studies if (folder / s / "summary.json").exists()]
    found = [f"{s}, {d}" for s in sizes for d in differences(json.loads((folder / s / "summary.json").read_text(encoding="utf-8")), studies[s])]
    print(*found, f"{', '.join(sizes) or 'no size'}: {len(found)} differences", sep="\n")
    sys.exit(bool(found) or not sizes)


if __name__ == "__main__":
    main()
