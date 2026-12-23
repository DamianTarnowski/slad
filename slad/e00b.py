"""Drives E00b by the rules of its card, without anybody watching. Run from the root of the repository, on macOS or Linux.

    python slad/e00b.py MODEL_DIR WORK_DIR [PREFIX COMMAND ...]

Every piece of work is one separate process, started through the prefix command (on the shared machine: slad/polite.py, which waits
until nobody else needs it). Finished pieces are skipped, so the driver can be started again at any time.
"""
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad.polite import end_on_signals, locked, started  # noqa: E402
from slad.shared import fingerprint, write  # noqa: E402

LINES = ("line-101", "line-102")
GRID = (3e-5, 5e-5, 1e-4, 2e-4, 4e-4)
START = 2           # the search begins at GRID[START]
ENGINE = ROOT / "slad" / ("engine_mlx.py" if importlib.util.find_spec("mlx") else "engine_torch.py")


def pick(questions, ask):
    """The rule of step 1. questions: how many there are, in the order of their first trial. ask(pair) gives for both questions of a pair the lowest share
    of accepted corrections over 4 prompts and 2 lines. Two that reach 90% are taken, or else the two best ones if they reach 80%. The pair that is taken
    was asked last, because the lines must be those that are used from then on. Returns the pair or None, and the numbers of all questions that were asked."""
    waiting, good, seen, pair = list(range(questions)), [], {}, None
    while waiting:
        pair, waiting = good + waiting[:2 - len(good)], waiting[2 - len(good):]
        if len(pair) == 1:                      # the last question has no partner left, so it is asked beside the best one so far
            pair = [max(seen, key=lambda k: seen[k]), *pair]
        seen.update(zip(pair, ask(pair), strict=True))
        good = [k for k in pair if seen[k] >= 0.90]
        if len(good) == 2:
            return pair, seen
    enough = lambda two: min(seen[k] for k in two) >= 0.80
    best = sorted(sorted(seen, key=lambda k: -seen[k])[:2])
    if enough(best) and best != pair:
        seen.update(zip(best, ask(best), strict=True))
    return best if enough(best) else None, seen


def differ(trial, record):
    """In what a training or a run of the untrained model differs from the trial that chose the wordings: engine, versions, machine, model, programs."""
    return [k for k in ("engine", "versions", "machine", "model") if trial[k] != record[k]] + [n for n, h in record["code"].items() if trial["code"].get(n) != h]


def search(rate):
    """The rules of steps 3 and 4. rate(i) gives recall of B, recall of C and accepted corrections of A at GRID[i]. Returns the chosen i or None, a
    remark, and the numbers of all rates that were tried."""
    seen, i = {}, START
    while 0 <= i < len(GRID) and i not in seen:
        seen[i] = rate(i)
        i += -1 if min(seen[i][:2]) >= 0.95 else 1
    good = [i for i, (b, c, _) in seen.items() if min(b, c) >= 0.95]
    if not good:
        return None, "no rate stores the facts: this model is not used for E01", seen
    i = min(good)
    if seen[i][2] >= 0.50:
        return i, "", seen
    i -= 1                                  # one more try, the next lower rate, where C alone must be learnt
    if i >= 0:
        seen[i] = seen.get(i) or rate(i)
        if seen[i][1] >= 0.95 and seen[i][2] >= 0.50:
            return i, "group B not fully learned", seen
    return None, "group A accepts too few corrections: this model is not used for E01", seen


class Driver:
    def __init__(self, model, work, prefix, lock=None):
        """lock: names the piece of work that is running, so that it can be ended if this program dies."""
        if ENGINE.stem == "engine_mlx":
            words = [x for i, x in enumerate(prefix) if (i, x) != (1, "-u")]
            python = shutil.which(words[0]) if len(words) == 3 else None
            if not (python and os.path.samefile(python, sys.executable) and (ROOT / words[1]).resolve() == ROOT / "slad" / "polite.py" and words[2].isdigit()):
                raise SystemExit("the reference machine is shared: every piece of work starts through this Python with slad/polite.py TRIES")
        self.model, self.work, self.prefix, self.out, self.lock = model, pathlib.Path(work), prefix, pathlib.Path(work) / "e00b", lock

    def call(self, name, *command, **how):
        """Runs a command that ends with this program, however that ends. It gets more time for that than polite.py gives to its own command."""
        with started(command, self.lock, 40, cwd=ROOT, **how) as process:
            code = process.wait()
        if code:
            raise SystemExit(f"STOP: {name} ended with code {code}")

    def run(self, *args):
        """One piece of work for which the machine must be free."""
        self.call(pathlib.Path(str(args[0])).name, *self.prefix, sys.executable, *args)

    def build(self, step="build", lines=LINES):
        """Takes a second or two."""
        self.call(step, sys.executable, "-m", f"slad.{step}", self.work, *(int(n[-3:]) for n in lines), stdout=subprocess.DEVNULL)

    def engine(self, out, *args):
        self.run(ENGINE, "--model", self.model, "--data", self.work, "--out", out, *args)

    def numbers(self, folder, step):
        """Line numbers, exact, computed in a fresh process, because the wordings may have changed since this one started."""
        code = ("import json, pathlib, sys; sys.path.insert(0, '.')\n"
                "from slad.analyse import grade, line_numbers, scores\nfrom slad.shared import checksums\n"
                "work, runs, step = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), int(sys.argv[3])\n"
                "out = {}\n"
                "for n in sys.argv[4:]:\n"
                "    assert json.loads((runs / n / 'stat.json').read_text())['data'] == checksums(work / n), n + ' was run on other data'\n"
                "    out[n] = {k: str(v) for k, v in line_numbers(grade(work / n, runs / n, step), scores(work / n, runs / n, step)).items()}\n"
                "print(json.dumps(out))")
        found = json.loads(subprocess.run([sys.executable, "-c", code, str(self.work), str(folder), str(step), *LINES], check=True,
                                          cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout)
        return {n: {k: Fraction(v) for k, v in t.items()} for n, t in found.items()}

    def belongs(self, run):
        """Stops if the wordings were chosen with another engine, model or machine or with other programs than this run."""
        if odd := differ(*(json.loads(p.read_text(encoding="utf-8")) for p in (self.out / "wording-stat.json", run / "stat.json"))):
            raise SystemExit(f"STOP: the wordings were chosen with other things than {run.parent.name}/{run.name}: {', '.join(odd)}")

    def ask_base(self, c, pair):
        """Both lines on the untrained model with these two questions: for each its lowest of the 4 prompts x 2 lines."""
        write(ROOT / "data" / "wording.json", json.dumps(
            {"system": c["system"], "q1": c["questions"][pair[0]], "q2": c["questions"][pair[1]], "say": c["say"]}, indent=1) + "\n")
        self.build()
        folder = self.out / f"base-{pair[0]}{pair[1]}"
        self.engine(folder, "--lines", "101,102", "--lr", 0, "--checkpoints", 0)
        for n in LINES:
            self.belongs(folder / n)
        lowest = {q: Fraction(1) for q in ("q1", "q2")}
        for n, t in self.numbers(folder, 0).items():
            for place in ("turn", "note"):
                for word in ("w1", "w2"):
                    for q in lowest:                      # all 96 facts: the mean over the four groups of 24
                        v = sum(t[f"accept_{g}_{place}_{word}_{q}"] for g in "ABCD") / 4
                        lowest[q] = min(lowest[q], v)
                        print(f"  {n} {place}/{word}/{q} {float(v):.1%}", flush=True)
        for q, k in zip(("q1", "q2"), pair):
            print(f"STEP 1: {c['questions'][k]!r}: lowest prompt {float(lowest[q]):.1%}", flush=True)
        return lowest["q1"], lowest["q2"]

    def wordings(self):
        """Step 1. Returns the folder with the answers of the untrained model to the two questions that are used from now on."""
        choice = self.out / "choice.json"
        if not choice.exists():
            self.build()
            self.run(ROOT / "slad" / "wording.py", self.model, self.work / LINES[0], self.out / "wording.jsonl", choice)
        c = json.loads(choice.read_text(encoding="utf-8"))
        pair, seen = pick(len(c["questions"]), lambda pair: self.ask_base(c, pair))
        if pair is None:
            raise SystemExit("STOP: fewer than two questions reach 80% in every prompt")
        if min(seen[k] for k in pair) < 0.90:
            print("STEP 1: fewer than two questions reach 90%, the two best ones are taken", flush=True)
        return self.out / f"base-{pair[0]}{pair[1]}"

    def check(self):
        """Step 2: the first training must pass the check of the pipeline. A check of another training that once stood in its place does not count."""
        first, passed = self.out / f"lr-{GRID[START]:g}", self.out / "checked.json"
        if not passed.exists() or json.loads(passed.read_text(encoding="utf-8"))["record"] != fingerprint(first / LINES[0] / "stat.json"):
            self.run(ROOT / "slad" / "check.py", self.model, self.work, first, LINES[0], passed)

    def rate(self, i):
        """Both lines at one rate: recall of B, recall of C, acceptance of A."""
        folder = self.out / f"lr-{GRID[i]:g}"
        for n in LINES:                    # one line per process, so that others can have the machine in between
            self.engine(folder, "--lines", n[-3:], "--lr", GRID[i], "--checkpoints", 648)
            self.belongs(folder / n)
            self.check()
        t = self.numbers(folder, 648)
        b, c, a = (sum(x[k] for x in t.values()) / len(t) for k in ("recall_B", "recall_C", "accept_A"))
        print(f"STEP 3: rate {GRID[i]:g}: recall B {float(b):.1%}, C {float(c):.1%}; group A accepts {float(a):.1%} of corrections", flush=True)
        return b, c, a

    def main(self):
        base = self.wordings()
        chosen, note, seen = search(self.rate)
        result = {"base": base.name, "lr": None if chosen is None else GRID[chosen], "note": note, "rates": {f"{GRID[i]:g}": [float(x) for x in v] for i, v in sorted(seen.items())}}
        write(self.out / "result.json", json.dumps(result, indent=1) + "\n")
        print("CHOSEN RATE:", json.dumps(result), flush=True)


if __name__ == "__main__":
    end_on_signals()
    d = Driver(*(pathlib.Path(x).resolve() for x in sys.argv[1:3]), sys.argv[3:])
    d.out.mkdir(parents=True, exist_ok=True)
    with locked(d.work, d.out) as d.lock:
        d.main()
