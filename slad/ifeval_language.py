"""Card E46, after its blind reading and before its evaluation: the five claims once more with two weak spots of the official checker mended.
   python -m slad.ifeval_language RAW CHECKED     (after "evaluate"; prints a table)
The verdicts of the official checker stay what the page and the article report. This only shows whether a verdict hangs on the weak spots:
  language   change_case:english_capital and english_lowercase ask for the letters only. The checker also wants langdetect to say "en", and that guesses wrong on answers of a few words.
  postscript detectable_content:postscript also needs a letter or digit after the marker. The checker takes a bare "P.S." """
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

T = 3.1058065155
CLAIMS = (("1a", "3B", "eight", "untrained"), ("1b", "1.5B", "eight", "untrained"), ("2a", "3B", "eight", "one"), ("2b", "1.5B", "eight", "one"), ("3", "3B", "natural", "eight"))
PROMPTS = Path(__file__).parents[1] / "third_party/ifeval/instruction_following_eval/data/input_data.jsonl"


def read(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]


def letters(kind, answer, verdict, _):
    if not answer.strip():
        return verdict
    return {"change_case:english_capital": answer.isupper(), "change_case:english_lowercase": answer.islower()}.get(kind, verdict)


def after_marker(kind, answer, verdict, settings):
    if kind != "detectable_content:postscript" or not verdict:
        return verdict
    marks = {"P.P.S": r"p\.\s?p\.\s?s", "P.S.": r"p\.\s?s\."}
    return any(re.search(r"\w", answer[m.end():]) for m in re.finditer(marks[settings["postscript_marker"]], answer, re.I))


COUNTS = {"official": (), "language": (letters,), "language and postscript": (letters, after_marker)}


def shares(prompts, answers, verdicts):
    """count -> F; and how many single verdicts each count turns to yes and to no"""
    prompts = [p for p in prompts if p["key"] in {r["id"] for r in verdicts}]                 # E46 asks 270 of the 541. The first version forgot this and stopped with an error after the evaluation
    said, seen, out, turned = {r["id"]: r["text"] for r in answers}, {r["id"]: r["strict"] for r in verdicts}, {}, {}
    for name, changes in COUNTS.items():
        whole, up, down = [], 0, 0
        for p in prompts:
            row = []
            for kind, settings, first in zip(p["instruction_id_list"], p["kwargs"], seen[p["key"]], strict=True):
                now = first
                for change in changes:
                    now = change(kind, said[p["key"]], now, settings)
                row.append(now)
                up, down = up + (now and not first), down + (first and not now)
            whole.append(all(row))
        out[name], turned[name] = Fraction(sum(whole), len(whole)), (up, down)
    return out, turned


def main(raw, checked):
    prompts, table = [p | {"key": str(p["key"])} for p in read(PROMPTS)], {}
    for a in sorted(Path(raw).glob("answers/*/**/answers.jsonl")):
        part = a.relative_to(Path(raw) / "answers").parent
        table.setdefault(part.parts[:2], {})[part.name] = shares(prompts, read(a), read(Path(checked) / part / "verdicts.jsonl"))
    print("| Size | Way | Rounds |" + "".join(f" F, {c} |" for c in COUNTS) + " Turned to yes and to no, language | Postscript to no |\n|---|---|--:|" + "--:|" * (len(COUNTS) + 2))
    for (s, w), rounds in table.items():
        turned = lambda c, k: sum(t[c][k] for _, t in rounds.values())
        print(f"| {s} | {w} | {len(rounds)} |" + "".join(f" {100 * sum(float(f[c]) for f, _ in rounds.values()) / len(rounds):.1f} |" for c in COUNTS)
              + f" {turned('language', 0)}, {turned('language', 1)} | {turned('language and postscript', 1) - turned('language', 1)} |")
    print("\n| Claim | Difference |" + "".join(f" {c} |" for c in COUNTS) + "\n|---|---|" + "---|" * len(COUNTS))
    for no, s, one, two in CLAIMS:
        cells = []
        for c in COUNTS:
            a, b = table[s, one], table[s, two]
            d = [100 * (float(a[n][0][c]) - float((b[n] if len(b) > 1 else next(iter(b.values())))[0][c])) for n in sorted(a)]
            mean = sum(d) / len(d)
            half = T * (sum((x - mean) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5
            cells.append(f"{mean:+.1f} ({mean - half:+.1f} to {mean + half:+.1f}), " + ("LESS OFTEN" if mean + half < 0 else "MORE OFTEN" if mean - half > 0 else "NO DIFFERENCE SHOWN"))
        print(f"| {no} | {s}, {one} minus {two} |" + "".join(f" {x} |" for x in cells))


if __name__ == "__main__":
    main(*sys.argv[1:3])
