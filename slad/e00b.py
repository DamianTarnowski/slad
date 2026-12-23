"""Drives E00b by the rules of its card, without anybody watching. Run from the root of the repository.

    python slad/e00b.py MODEL_DIR WORK_DIR [PREFIX COMMAND ...]

Every piece of work is one separate process, started through the prefix command (on the shared machine: the script that waits until
nobody else needs it). Finished pieces are skipped, so the driver can be started again at any time.
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
MODEL, WORK, PREFIX = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
OUT = WORK / "e00b"
LINES = ("line-101", "line-102")
GRID = (3e-5, 5e-5, 1e-4, 2e-4, 4e-4)


def run(*args):
    subprocess.run([*PREFIX, sys.executable, *map(str, args)], check=True, cwd=ROOT)


def build():
    subprocess.run([sys.executable, "-m", "slad.build", str(WORK), "101", "102", "103", "104"], check=True, cwd=ROOT,
                   stdout=subprocess.DEVNULL)


def engine(out, *args):
    import importlib.util
    script = "engine_mlx.py" if importlib.util.find_spec("mlx") else "engine_torch.py"
    run(ROOT / "slad" / script, "--model", MODEL, "--data", WORK, "--out", out, *args)


def numbers(folder, step, base=None):
    """Line numbers computed in a fresh process, because the wordings may have changed since this one started."""
    code = ("import json,sys,pathlib; sys.path.insert(0,'.');\n"
            "from slad.analyse import grade, line_numbers\n"
            f"print(json.dumps({{n: {{k: float(v) for k, v in line_numbers(grade(pathlib.Path({str(WORK)!r})/n, "
            f"pathlib.Path({str(folder)!r})/n, {step})).items()}} for n in {LINES!r}}}))")
    return json.loads(subprocess.run([sys.executable, "-c", code], check=True, cwd=ROOT, capture_output=True, text=True).stdout)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chosen, choice = ROOT / "data" / "wording.json", OUT / "choice.json"
    if not choice.exists():
        build()
        run(ROOT / "slad" / "wording.py", MODEL, WORK / "line-101", OUT / "wording.jsonl", choice)
    c = json.loads(choice.read_text(encoding="utf-8"))
    pairs = [(0, k) for k in range(1, len(c["questions"]))]
    for first, second in pairs:
        chosen.write_text(json.dumps({"system": c["system"], "q1": c["questions"][first], "q2": c["questions"][second]}, indent=1)
                          + "\n", encoding="utf-8", newline="\n")
        build()
        folder = OUT / ("base" if second == 1 else f"base-{second}")
        engine(folder, "--lines", "101,102", "--lr", 0, "--checkpoints", 0)
        prompts = {f"{n} {k[9:]}": v for n, t in numbers(folder, 0).items() for k, v in t.items()
                   if k.startswith("accept_") and k.count("_") == 4}
        low = {}
        for k, v in prompts.items():       # mean over the four groups, because every prompt is asked about all 96 facts
            low.setdefault(k, []).append(v)
        low = {k: sum(v) / len(v) for k, v in low.items()}
        print("STEP 1: questions", c["questions"][first], "|", c["questions"][second], "| lowest prompt", min(low.items(), key=lambda x: x[1]),
              flush=True)
        if min(low.values()) >= 0.90:
            break
    else:
        raise SystemExit("STOP: no pair of questions reaches 90% in every prompt")

    tried, i, checked = {}, GRID.index(1e-4), False
    while 0 <= i < len(GRID) and i not in tried:
        folder = OUT / f"lr-{GRID[i]:g}"
        for n in LINES:                    # one line per process, so that others can have the machine in between
            engine(folder, "--lines", n[-3:], "--lr", GRID[i], "--checkpoints", "162,648")
            if not checked:
                run(ROOT / "slad" / "check.py", MODEL, WORK, folder, n, OUT / "base")
                checked = True
        t = numbers(folder, 648)
        b, c_, a = (sum(x[k] for x in t.values()) / len(t) for k in ("recall_B", "recall_C", "accept_A"))
        tried[i] = b >= 0.95 and c_ >= 0.95
        print(f"STEP 3: rate {GRID[i]:g}: recall B {b:.1%}, C {c_:.1%}; group A accepts {a:.1%} of corrections ->",
              "passes" if tried[i] else "fails", flush=True)
        i += -1 if tried[i] else 1
    good = [GRID[i] for i, ok in tried.items() if ok]
    print("CHOSEN RATE:", f"{min(good):g}" if good else "none", flush=True)


if __name__ == "__main__":
    main()
