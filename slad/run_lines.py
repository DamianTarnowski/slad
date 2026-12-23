"""Run the lines of a registered card, one process per line and arm, so that a shared machine is free in between.

    python slad/run_lines.py CARD.json MODEL_DIR WORK_DIR OUT_DIR [--lines 1-12] [-- PREFIX COMMAND ...]

Lines are built here from their numbers and must match the checksums in the card. Finished lines are skipped, so the driver can be
started again at any time. The untrained model is asked once per line, in the first arm. macOS or Linux.
"""
import json
import pathlib
import signal
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import ENGINE, Driver  # noqa: E402
from slad.polite import Lock  # noqa: E402
from slad.shared import checksums, model_id  # noqa: E402


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    card, model, work, out = json.loads(pathlib.Path(own[0]).read_text(encoding="utf-8")), own[1], pathlib.Path(own[2]), pathlib.Path(own[3])
    lines = parse_lines(own[own.index("--lines") + 1]) if "--lines" in own else [f"line-{n:03d}" for n in card["lines"]]
    for step in ("build", *["build_cure"] * bool(set(card["arms"]) - {"fixed", "mix"})):
        subprocess.run([sys.executable, "-m", f"slad.{step}", str(work), *(str(int(n[-3:])) for n in lines)], check=True, cwd=ROOT,
                       stdout=subprocess.DEVNULL)
    for n in lines:
        if checksums(work / n) != card["data"].get(n):
            raise SystemExit(f"{n} is not the registered line")
    driver, s, marks = Driver(model, work, prefix), card["settings"], [str(x) for x in card["checkpoints"]]
    if (s["engine"], s["model"]) != (ENGINE.stem.split("_")[1], model_id(model)):
        raise SystemExit("this is not the registered engine or model")
    out.mkdir(parents=True, exist_ok=True)
    with Lock(out / "driver.lock"):
        for n in lines:
            for arm in card["arms"]:
                asked = marks if arm == card["arms"][0] else [x for x in marks if x != "0"]
                driver.run(ENGINE, "--model", model, "--data", work, "--out", out / arm, "--lines", n[-3:], "--arm", arm, "--lr", s["lr"],
                           "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"], "--steps", s["steps"],
                           "--tests", s["tests"], "--dtype", s["dtype"], "--checkpoints", ",".join(asked), "--keep", card["keep"])
                print(f"DONE {n} arm {arm}", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, lambda *_: sys.exit(130))
    main()
