"""E11: all trainings of one registration on a rented card (Linux). Finished ones are skipped, so it can be started again at any time.

    python slad/run_practice.py CARD.json MODEL_DIR WORK_DIR OUT_DIR [LINES]

LINES, for example 1-6, names those that this machine trains, so that two machines can share a card. It works like the command train of sizes.py. Two things are new: the examples of arm guard are built, too, and the engine is started by more_arms.py. The first training of every arm is compared with the card before the next ones begin, the others when their process has ended.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import ENGINE, Driver  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.run_lines import done, marks_of  # noqa: E402
from slad.shared import checksums, code_id, model_id  # noqa: E402


def train(path, model, work, out, some=None):
    card = json.loads(path.read_text(encoding="utf-8"))
    s, lines, (starter,) = card["settings"], [f"line-{n:03d}" for n in card["lines"]], card["starter"]
    if some:
        if odd := set(parse_lines(some)) - set(lines):
            raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
        lines = parse_lines(some)
    if (s["engine"], s["model"], s["code"] | card["starter"]) != (ENGINE.stem.split("_")[1], model_id(model), code_id(s["engine"], starter)):
        raise SystemExit("this is not the registered engine, model or code")
    d = Driver(model, work, [])
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as d.lock:
        for step in ("build", "build_cure", "build_guard"):
            d.build(step, lines)
        if any(checksums(work / n) != card["data"][n] for n in lines):
            raise SystemExit("these are not the registered lines")
        for arm in card["arms"]:
            for part in (lines[:1], lines[1:]):
                left = [n for n in part if not done(out / arm / n, card, work / n, arm)]
                if left:
                    d.run(ROOT / "slad" / starter, "--model", model, "--data", work, "--out", out / arm, "--lines", ",".join(n[-3:] for n in left), "--arm", arm, "--lr", s["lr"],
                          "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"], "--steps", s["steps"], "--batch", s["batch"], "--tests", s["tests"],
                          "--dtype", s["dtype"], "--checkpoints", ",".join(map(str, marks_of(card, arm))), "--keep", card["keep"])
                if missing := [n for n in left if not done(out / arm / n, card, work / n, arm)]:
                    raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
                print(f"DONE {card['rate']} arm {arm}: {', '.join(part)}", flush=True)
    print(f"ALL DONE {card['rate']}", flush=True)


if __name__ == "__main__":
    end_on_signals()
    train(*(pathlib.Path(x).resolve() for x in sys.argv[1:5]), *sys.argv[5:6])
