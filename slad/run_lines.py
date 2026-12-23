"""Run many lines, one process per line and arm, so that a shared machine is free in between. Run from the repository root.

    python slad/run_lines.py --model DIR --work WORK_DIR --out OUT_DIR --lines 1-12 --arms mix,fixed --lr 1e-4 [-- PREFIX COMMAND ...]

Lines are built here from their numbers. Finished lines are skipped, so the driver can be started again at any time.
"""
import argparse
import importlib.util
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lines", required=True)
    ap.add_argument("--arms", default="mix,fixed")
    ap.add_argument("--lr", required=True)
    ap.add_argument("--extra", default="", help="more options for the engine, in one string")
    a = ap.parse_args(own)
    lines = [n for part in a.lines.split(",") for n in
             (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]
    subprocess.run([sys.executable, "-m", "slad.build", a.work, *map(str, lines)], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    script = ROOT / "slad" / ("engine_mlx.py" if importlib.util.find_spec("mlx") else "engine_torch.py")
    for arm in a.arms.split(","):
        for n in lines:
            out = pathlib.Path(a.out) / arm
            if (out / f"line-{n:03d}" / "stat.json").exists():
                continue
            subprocess.run([*prefix, sys.executable, str(script), "--model", a.model, "--data", a.work, "--out", str(out), "--lines", str(n),
                            "--arm", arm, "--lr", a.lr, "--checkpoints", "0,162,648" if arm == "mix" else "648", *a.extra.split()],
                           check=True, cwd=ROOT)
            print(f"DONE arm {arm} line {n}", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
