"""Drives E00b by the rules of its card, without anybody watching. Run from the root of the repository, on macOS or Linux.

    python slad/e00b.py MODEL_DIR WORK_DIR [PREFIX COMMAND ...]

Every piece of work is one separate process, started through the prefix command (on the shared machine: slad/polite.py, which waits
until nobody else needs it). Finished pieces are skipped, so the driver can be started again at any time.
"""
import importlib.util
import json
import pathlib
import signal
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad.polite import end, locked, start  # noqa: E402
from slad.shared import write  # noqa: E402

LINES = ("line-101", "line-102")
GRID = (3e-5, 5e-5, 1e-4, 2e-4, 4e-4)
ENGINE = ROOT / "slad" / ("engine_mlx.py" if importlib.util.find_spec("mlx") else "engine_torch.py")


def search(rate):
    """The rules of steps 3 and 4. rate(i) gives recall of B, recall of C and accepted corrections of A at GRID[i]. Returns the chosen i or None, a
    remark, and the numbers of all rates that were tried."""
    seen, i = {}, GRID.index(1e-4)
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
        if ENGINE.stem == "engine_mlx" and not any((ROOT / x).resolve() == ROOT / "slad" / "polite.py" for x in prefix):
            raise SystemExit("the reference machine is shared: start every piece of work through slad/polite.py")
        self.model, self.work, self.prefix, self.out, self.lock = model, pathlib.Path(work), prefix, pathlib.Path(work) / "e00b", lock

    def run(self, *args):
        """One piece of work. If this program is told to stop, the piece is stopped first."""
        process = start([*self.prefix, sys.executable, *args], self.lock, cwd=ROOT)
        try:
            code = process.wait()
        finally:
            if process.poll() is None:
                end(process)
        if code:
            raise SystemExit(f"STOP: {pathlib.Path(str(args[0])).name} ended with code {code}")

    def build(self):
        subprocess.run([sys.executable, "-m", "slad.build", str(self.work), *(n[-3:] for n in LINES)], check=True, cwd=ROOT,
                       stdout=subprocess.DEVNULL)

    def engine(self, out, *args):
        self.run(ENGINE, "--model", self.model, "--data", self.work, "--out", out, *args)

    def numbers(self, folder, step):
        """Line numbers computed in a fresh process, because the wordings may have changed since this one started."""
        code = ("import json, pathlib, sys; sys.path.insert(0, '.')\n"
                "from slad.analyse import grade, line_numbers, scores\nfrom slad.shared import checksums\n"
                "work, runs, step = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), int(sys.argv[3])\n"
                "out = {}\n"
                "for n in sys.argv[4:]:\n"
                "    assert json.loads((runs / n / 'stat.json').read_text())['data'] == checksums(work / n), n + ' was run on other data'\n"
                "    out[n] = {k: float(v) for k, v in line_numbers(grade(work / n, runs / n, step), scores(work / n, runs / n, step)).items()}\n"
                "print(json.dumps(out))")
        return json.loads(subprocess.run([sys.executable, "-c", code, str(self.work), str(folder), str(step), *LINES], check=True,
                                         cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout)

    def ask_base(self, c, pair):
        """Both lines on the untrained model with these two questions: folder, and for each question its lowest of the 4 prompts x 2 lines."""
        write(ROOT / "data" / "wording.json", json.dumps(
            {"system": c["system"], "q1": c["questions"][pair[0]], "q2": c["questions"][pair[1]], "say": c["say"]}, indent=1) + "\n")
        self.build()
        folder = self.out / f"base-{pair[0]}{pair[1]}"
        self.engine(folder, "--lines", "101,102", "--lr", 0, "--checkpoints", 0)
        lowest = {q: 1.0 for q in ("q1", "q2")}
        for n, t in self.numbers(folder, 0).items():
            for place in ("turn", "note"):
                for word in ("w1", "w2"):
                    for q in lowest:                      # all 96 facts: the mean over the four groups of 24
                        v = sum(t[f"accept_{g}_{place}_{word}_{q}"] for g in "ABCD") / 4
                        lowest[q] = min(lowest[q], v)
                        print(f"  {n} {place}/{word}/{q} {v:.1%}", flush=True)
        for q, k in zip(("q1", "q2"), pair):
            print(f"STEP 1: {c['questions'][k]!r}: lowest prompt {lowest[q]:.1%}", flush=True)
        return folder, dict(zip(pair, (lowest["q1"], lowest["q2"])))

    def wordings(self):
        """Step 1. Two questions that reach 90% in every prompt, or else the two best ones if they reach 80%. Returns the folder with
        the answers of the untrained model."""
        choice = self.out / "choice.json"
        if not choice.exists():
            self.build()
            self.run(ROOT / "slad" / "wording.py", self.model, self.work / LINES[0], self.out / "wording.jsonl", choice)
        c = json.loads(choice.read_text(encoding="utf-8"))
        waiting, good, seen = list(range(len(c["questions"]))), [], {}
        while len(good) + len(waiting) >= 2:
            pair = good + waiting[:2 - len(good)]
            waiting = waiting[2 - len(good):]
            folder, lowest = self.ask_base(c, pair)
            seen.update(lowest)
            good = [k for k in pair if lowest[k] >= 0.90]
            if len(good) == 2:
                return folder
        best = sorted(sorted(seen, key=lambda k: -seen[k])[:2])
        if min(seen[k] for k in best) < 0.80:
            raise SystemExit("STOP: fewer than two questions reach 80% in every prompt")
        print("STEP 1: fewer than two questions reach 90%, the two best ones are taken", flush=True)
        return self.ask_base(c, best)[0]

    def rate(self, i):
        """Both lines at one rate: recall of B, recall of C, acceptance of A."""
        folder = self.out / f"lr-{GRID[i]:g}"
        for n in LINES:                    # one line per process, so that others can have the machine in between
            self.engine(folder, "--lines", n[-3:], "--lr", GRID[i], "--checkpoints", 648)
            if not (self.out / "checked").exists():
                self.run(ROOT / "slad" / "check.py", self.model, self.work, folder, n)
                write(self.out / "checked", f"{folder.name}/{n}\n")
        t = self.numbers(folder, 648)
        b, c, a = (sum(x[k] for x in t.values()) / len(t) for k in ("recall_B", "recall_C", "accept_A"))
        print(f"STEP 3: rate {GRID[i]:g}: recall B {b:.1%}, C {c:.1%}; group A accepts {a:.1%} of corrections", flush=True)
        return b, c, a

    def main(self):
        base = self.wordings()
        chosen, note, seen = search(self.rate)
        result = {"base": base.name, "lr": None if chosen is None else GRID[chosen], "note": note, "rates": {f"{GRID[i]:g}": v for i, v in sorted(seen.items())}}
        write(self.out / "result.json", json.dumps(result, indent=1) + "\n")
        print("CHOSEN RATE:", json.dumps(result), flush=True)


if __name__ == "__main__":
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit(130))
    d = Driver(*(pathlib.Path(x).resolve() for x in sys.argv[1:3]), sys.argv[3:])
    d.out.mkdir(parents=True, exist_ok=True)
    with locked(d.work, d.out) as d.lock:
        d.main()
