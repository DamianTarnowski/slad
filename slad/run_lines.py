"""Run the lines of a registered card, one process per line and arm, so that a shared machine is free in between.

    python slad/run_lines.py CARD.json MODEL_DIR WORK_DIR OUT_DIR [--lines 1-12] [-- PREFIX COMMAND ...]

Lines are built here from their numbers and must match the checksums in the card. Every finished training is compared with the card at once, so
that a wrong setting is noticed after the first one and not after the last. Finished trainings are skipped, so the driver can be started
again at any time. The untrained model is asked once per line, in the first arm. macOS or Linux.
"""
import json
import pathlib
import signal
import subprocess
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad.analyse import parse_lines, settings_of  # noqa: E402
from slad.e00b import ENGINE, Driver  # noqa: E402
from slad.polite import locked  # noqa: E402
from slad.shared import checksums, files_of, fingerprint, model_id  # noqa: E402


def output(card, arm):
    """What a training of this arm must save. The untrained model is asked once per line, in the first arm."""
    marks = ",".join(str(s) for s in card["checkpoints"] if s or arm == card["arms"][0])
    return {"checkpoints": marks, "keep": card["keep"], "save_adapters": 1}


def done(run, card, name, arm):
    """Is this training finished? Anything else than the registered one in its place, or a damaged file, stops the driver."""
    if not (run / "stat.json").exists():
        return False
    stat, saved = json.loads((run / "stat.json").read_text(encoding="utf-8")), output(card, arm)
    wrong = [k for k, v in settings_of(stat).items() if v != card["settings"][k]]
    wrong += [k for k, was, now in (("data", stat["data"], card["data"][name]), ("line", stat["line"], name),
                                    *((k, stat["args"].get(k), v) for k, v in {"arm": arm, **saved}.items())) if was != now]
    files = files_of(types.SimpleNamespace(**saved))
    wrong += [f for f in files if not (run / f).exists() or fingerprint(run / f) != stat["files"].get(f)]
    if wrong:
        raise SystemExit(f"{arm}/{name} is not the registered training: {', '.join(wrong)}")
    return True


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    path, model, work, out = (pathlib.Path(x).resolve() for x in own[:4])
    card = json.loads(path.read_text(encoding="utf-8"))
    lines = parse_lines(own[own.index("--lines") + 1]) if "--lines" in own else [f"line-{n:03d}" for n in card["lines"]]
    driver, s = Driver(model, work, prefix), card["settings"]
    if (s["engine"], s["model"]) != (ENGINE.stem.split("_")[1], model_id(model)):
        raise SystemExit("this is not the registered engine or model")
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as driver.lock:      # nobody else builds these lines or writes these results
        for step in ("build", *["build_cure"] * bool(set(card["arms"]) - {"fixed", "mix"})):
            subprocess.run([sys.executable, "-m", f"slad.{step}", str(work), *(str(int(n[-3:])) for n in lines)], check=True, cwd=ROOT,
                           stdout=subprocess.DEVNULL)
        for n in lines:
            if checksums(work / n) != card["data"].get(n):
                raise SystemExit(f"{n} is not the registered line")
        for n in lines:
            for arm in card["arms"]:
                if done(out / arm / n, card, n, arm):
                    print(f"finished before: {n} arm {arm}", flush=True)
                    continue
                saved = output(card, arm)
                driver.run(ENGINE, "--model", model, "--data", work, "--out", out / arm, "--lines", n[-3:], "--arm", arm, "--lr", s["lr"],
                           "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"], "--steps", s["steps"], "--batch", s["batch"],
                           "--tests", s["tests"], "--dtype", s["dtype"], "--checkpoints", saved["checkpoints"], "--keep", saved["keep"])
                if not done(out / arm / n, card, n, arm):
                    raise SystemExit(f"{arm}/{n} left no result")
                print(f"DONE {n} arm {arm}", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, lambda *_: sys.exit(130))
    main()
