"""The sentences and numbers over the sizes from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_sizes OURS.json THEIRS.json

E05: OURS from slad/sizes.py compare, THEIRS from second/sizes.py. E06: from slad.one_question compare and second/one_question.py; there the files hold every
size, too, and all numbers of every line that both programs compute are compared. What only one of them computes is named.
"""
import json
import math
import pathlib
import sys

BESIDE = {"accepted corrections of A": "accept_A", "accepted corrections of S": "accept_S", "gap as a share of A": "gap_as_share_of_A", "push D / push A, arm mix": "push_D_over_A",
          "push C / push D, arm mix": "push_C_over_D", "gap from all eight prompts": "gap_from_all_prompts"}
CHECKS = {"in logits": "logits", "clean pairs": "clean"}
THREE = ("mean", "low", "high")
AGAIN = "the repetition of E01, rented card / reference machine"


class Comparison:
    def __init__(self):
        self.count, self.found, self.alone = 0, [], set()

    def same(self, what, x, y):
        self.count += 1
        number = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (x, y))
        if not (math.isclose(x, y, rel_tol=1e-8, abs_tol=1e-7) if number else x == y):
            self.found.append(f"{what}: {x} here, {y} there")

    def three(self, what, x, y):
        for m in THREE:
            self.same(f"{what}: {m}", (x or {}).get(m), (y or {}).get(m))

    def sizes(self, a, b):
        for k in ("gap", "ratio"):
            self.same(f"{k}: sentence", a[k]["sentence"], b[k]["sentence"])
            self.three(k, a[k], b[k])
            if "mean" in a[k]:
                self.same(f"{k}: sizes", a[k]["sizes"], b[k]["counted"])
                for line, v in a[k]["line by line"].items():
                    self.same(f"{k}: slope of {line}", v, b[k]["slopes"].get(line))
        self.same("largest factor", a["largest factor between two sizes"], b["largest_factor"])
        for mine, theirs in BESIDE.items():
            self.three(mine, a["beside"].get(mine), b["beside"].get(theirs))
        if AGAIN in a:
            x, y = a[AGAIN], b["repetition"]
            if isinstance(x, dict) and isinstance(y, dict):
                self.three("repetition", x["q"], y["q"])
            else:
                self.same("repetition", x if isinstance(x, str) else "compared", y if isinstance(y, str) else "compared")

    def study(self, size, a, b):
        x, y = a["decision"], b["decision"]
        self.same(f"{size}: verdict", x["verdict"], y["verdict"])
        self.three(f"{size}: ratio", x["push S / push A"], y.get("ratio"))
        for k in {*map(lambda k: CHECKS.get(k, k), x["checks"]), *y["checks"]}:
            self.same(f"{size}: {k}", {CHECKS.get(n, n): v for n, v in x["checks"].items()}.get(k), y["checks"].get(k))
        for n in {*x["push S / push A, line by line"], *y["single_ratios"]}:
            self.same(f"{size}: ratio of {n}", x["push S / push A, line by line"].get(n), y["single_ratios"].get(n))
        for arm, lines in a["per_line"].items():
            self.same(f"{size} {arm}: lines", list(lines), list(b["per_line"][arm]))
            for n, t in lines.items():
                here, there = {k: v for k, v in t["648"].items() if v is not None}, b["per_line"][arm][n]
                self.alone |= {k for k in {*here} ^ {k for k, v in there.items() if v is not None}}
                for k in {*here} & {*there}:
                    self.same(f"{size} {arm} {n}: {k}", here[k], there[k])


def compare(ours, theirs):
    c = Comparison()
    c.sizes(ours, theirs.get("over the sizes", theirs))
    if "studies" in ours:
        c.same("the studies", list(ours["studies"]), list(theirs["studies"]))
        for s, a in ours["studies"].items():
            c.study(s, a, theirs["studies"][s])
    return c


def main():
    c = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
    if c.alone:
        print("computed by one program only:", ", ".join(sorted(c.alone)))
    print(*c.found, f"{c.count} sentences and numbers compared, {len(c.found)} different", sep="\n")
    sys.exit(bool(c.found))


if __name__ == "__main__":
    main()
