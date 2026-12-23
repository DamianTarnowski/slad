"""The sentences and numbers over the sizes from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_sizes OURS.json THEIRS.json E01=FILE.json 0.5B=FILE.json ...      E05
    python -m second.compare_sizes OURS.json THEIRS.json                                       E06, and E04

E05: OURS from slad/sizes.py compare, THEIRS from second/sizes.py. The latter holds only what stands over the sizes. So the table of the sizes, their verdicts, the fits without one
size and the list of missing ratios are computed here from the files of second/e01.py, the same that second/sizes.py got, with the functions of the second programs.
E06: from slad.one_question compare and second/one_question.py; there the files hold every size, too. E04: from slad.between and second/between.py.
What only one program computes is named. A number that both compute and that one of them lacks in some line is a difference.
"""
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import e01  # noqa: E402  (second/e01.py)
import sizes  # noqa: E402  (second/sizes.py)

BESIDE = {"accepted corrections of A": "accept_A", "accepted corrections of S": "accept_S", "gap as a share of A": "gap_as_share_of_A", "push D / push A, arm mix": "push_D_over_A",
          "push C / push D, arm mix": "push_C_over_D", "gap from all eight prompts": "gap_from_all_prompts"}
CHECKS = {"in logits": "logits", "clean pairs": "clean"}
THREE = ("mean", "low", "high")
AGAIN = "the repetition of E01, rented card / reference machine"
ONE_ONLY = re.compile(r"gap|suppressed_[A-DS]|wins_[A-DS]_(with|at)_\w+")       # numbers of a line that second/one_question.py names otherwise or leaves out
Q_SAID = {"more than a tenth apart": "the ratios are more than a tenth apart", "within a tenth of each other": "the ratios lie within a tenth of each other", "undecided": "undecided"}
ALIKE = {"the same": "same", "different": "different", "not both clear": "not comparable"}
NO_Q = {"not compared: one of the two is NOT MEASURABLE": "is NOT MEASURABLE", "not compared: no ratio in": "has no ratio in", "not compared: no signal of stored facts in": "has a ratio below 0.01 in"}
REMARK = " (not in every comparison)"
MISSING = "ratios that are missing or below 0.01"


def alike(x, y):
    """Two programs add in another order, so numbers may differ in the last places, also inside a list."""
    if all(isinstance(v, (list, tuple)) for v in (x, y)):
        return len(x) == len(y) and all(map(alike, x, y))
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (x, y)):
        return math.isclose(x, y, rel_tol=1e-8, abs_tol=1e-7)
    return x == y


class Comparison:
    def __init__(self):
        self.count, self.found, self.alone = 0, [], set()

    def same(self, what, x, y):
        self.count += 1
        if not alike(x, y):
            self.found.append(f"{what}: {x} here, {y} there")

    def three(self, what, x, y):
        for m in THREE:
            self.same(f"{what}: {m}", (x or {}).get(m), (y or {}).get(m))

    def each(self, what, x, y):
        """Two dictionaries with numbers or words: the same keys and the same values."""
        for k in [*x, *(k for k in y if k not in x)]:
            self.same(f"{what}, {k}", x.get(k), y.get(k))

    def sizes(self, a, b):
        for k in ("gap", "ratio"):
            self.same(f"{k}: sentence", a[k]["sentence"], b[k]["sentence"])
            self.three(k, a[k], b[k])
            if "mean" in a[k]:
                self.same(f"{k}: sizes", a[k]["sizes"], b[k]["counted"])
                self.each(f"{k}: slope", a[k]["line by line"], b[k].get("slopes", {}))
        self.same("largest factor", a["largest factor between two sizes"], b["largest_factor"])
        for mine, theirs in BESIDE.items():
            self.three(mine, a["beside"].get(mine), b["beside"].get(theirs))
        if AGAIN in a:
            x, y = a[AGAIN], b["repetition"]
            if isinstance(x, dict) and isinstance(y, dict):
                self.between("repetition", x, y)
            else:
                self.same("repetition", x if isinstance(x, str) else "compared", y if isinstance(y, str) else "compared")

    def between(self, what, x, y):
        """slad.between against second/between.py. The latter always calls the first side Qwen2.5 and the second one SmolLM2, also where both are the same model on two machines, so
        the order counts and not the name."""
        self.three(f"{what}: q", x["q"], y["q"])
        self.same(f"{what}: verdicts, first and second", x["verdicts"], list(y["verdicts"].values()))
        self.same(f"{what}: are the verdicts the same", ALIKE.get(x["the verdicts are"], x["the verdicts are"]), y["verdicts_compared"])
        zone = x["verdicts"][0].removesuffix(REMARK)
        self.same(f"{what}: first sentence", {"the same": f"both models: {zone}", "different": "different verdicts in two models, each with settings of its own"}.get(x["the verdicts are"]), y["first_answer"])
        self.same(f"{what}: not in every comparison", [v.endswith(REMARK) for v in x["verdicts"]], [name in y["not_in_every_comparison"] for name in y["verdicts"]])
        why = next((theirs for mine, theirs in NO_Q.items() if x["the ratios are"].startswith(mine)), None)
        if why is None:
            self.same(f"{what}: sentence", Q_SAID.get(x["the ratios are"], x["the ratios are"]), y["second_answer"])
        self.same(f"{what}: is there a reason against q", why is not None, any(why in r for r in y["no_q_because"]) if why else bool(y["no_q_because"]))
        self.each(f"{what}: ratios", x["ratios, line by line"], {n: list(p.values()) for n, p in y["ratios"].items()})

    def table(self, a, studies):
        """What stands in our file for every size, from the files of the second program. studies: size -> file of e01.py, or the study in the file of one_question.py."""
        names, lines = list(a["sizes"]), list(next(iter(studies.values()))["per_line"]["fixed"])
        self.each("verdict", a["verdicts"], {s: studies[s]["decision"]["verdict"] for s in names})
        rows, missing = {}, {}
        for s, mine in a["sizes"].items():
            x, d = studies[s], studies[s]["decision"]
            if lost := [f"{n}: {k}" for n in lines for k in ("accept_A", "accept_S", "recall_S") if sizes.numbers(x, "fixed", n).get(k) is None]:
                self.found.append(f"{s}: the second program has no {', '.join(lost)}")
                return
            of = {k: [float(sizes.numbers(x, "fixed", n)[k]) for n in lines] for k in ("accept_A", "accept_S", "recall_S")}
            points = {"accepted corrections of A": of["accept_A"], "accepted corrections of S": of["accept_S"], "recall of S": of["recall_S"],
                      "gap": [p - q for p, q in zip(of["accept_A"], of["accept_S"])]}
            for what, values in points.items():
                self.three(f"{s}: {what}", mine[what], e01.interval([100 * v for v in values]))
            self.three(f"{s}: ratio", mine["ratio"], d.get("r", d.get("ratio")))
            self.each(f"{s}: ratio of", mine["ratio, line by line"], d["single_ratios"])
            rows[s] = sizes.measure(s, x, lines, [], [])
            for n in lines:
                r = d["single_ratios"].get(n)
                if r is None or e01.below(r, .01):
                    missing[f"{s}, {n}"] = {k: sizes.numbers(x, "fixed", n).get(k) for k in ("push_S", "push_A")}
        self.same("which ratios are missing", sorted(a[MISSING]), sorted(missing))
        for k in {*a[MISSING]} & {*missing}:
            self.each(f"missing ratio of {k}", a[MISSING][k], missing[k])
        for k, back in (("gap", float), ("ratio", math.exp)):
            data = {s: row[k] for s, row in rows.items() if k in row}
            self.same(f"{k}: do not count", a[k].get("do not count", []), [s for s in names if s not in data])
            for s in data if len(data) > 3 else ():
                self.three(f"{k} without {s}", a[k]["without"][s], sizes.fit({o: row for o, row in data.items() if o != s}, back)[0])

    def study(self, size, a, b):
        x, y = a["decision"], b["decision"]
        self.same(f"{size}: verdict", x["verdict"], y["verdict"])
        self.three(f"{size}: ratio", x["push S / push A"], y.get("ratio"))
        self.three(f"{size}: gap", {m: 100 * x["lost corrections, A-S"][m] for m in THREE}, y["gap"])
        self.each(f"{size}: comparison", {CHECKS.get(k, k): v for k, v in x["checks"].items()}, y["checks"])
        self.each(f"{size}: ratio of", x["push S / push A, line by line"], y["single_ratios"])
        for arm, lines in a["per_line"].items():
            here, there = {n: t["648"] for n, t in lines.items()}, b["per_line"][arm]
            self.same(f"{size} {arm}: lines", list(here), list(there))
            ours, theirs = ({k for t in side.values() for k, v in t.items() if v is not None} for side in (here, there))
            self.alone |= ours ^ theirs
            self.found += [f"{size} {arm}: only one program has {k}" for k in sorted(ours ^ theirs) if not ONE_ONLY.fullmatch(k)]
            for n in {*here} & {*there}:
                for k in ours & theirs:
                    self.same(f"{size} {arm} {n}: {k}", here[n].get(k), there[n].get(k))
                if arm == "fixed" and "gap" in theirs:
                    self.same(f"{size} {n}: gap", 100 * (here[n]["accept_A"] - here[n]["accept_S"]), there[n].get("gap"))


def compare(ours, theirs, studies=None):
    """studies: for E05 the files of second/e01.py, size -> content."""
    c = Comparison()
    if "the ratios are" in ours:
        c.between("E04", ours, theirs)
        return c
    c.sizes(ours, theirs.get("over the sizes", theirs))
    if "studies" in ours:
        c.same("the studies", list(ours["studies"]), list(theirs["studies"]))
        for s, a in ours["studies"].items():
            c.study(s, a, theirs["studies"][s])
    elif not studies or {*studies} - {"E01", "1.5B-again"} != {*ours["sizes"]} or AGAIN not in ours:
        raise SystemExit("E05 needs the repetition of E01 in our file and the files of second/e01.py for exactly its sizes")
    c.table(ours, theirs["studies"] if "studies" in ours else studies)
    return c


def main():
    load = lambda p: json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    c = compare(load(sys.argv[1]), load(sys.argv[2]), {s: load(p) for s, p in (x.split("=", 1) for x in sys.argv[3:])})
    if c.alone:
        print("computed by one program only:", ", ".join(sorted(c.alone)))
    print(*c.found, f"{c.count} sentences and numbers compared, {len(c.found)} different", sep="\n")
    sys.exit(bool(c.found))


if __name__ == "__main__":
    main()
