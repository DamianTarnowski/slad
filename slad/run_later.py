"""E16: all later writes of one registration on the rented card (NVIDIA, Linux). Finished ones are skipped, so it can be started again at any time.

    python slad/run_later.py CARD.json MODEL_DIR WORK_DIR STARTS_DIR OUT_DIR [LINES]

STARTS_DIR/2e-4/guard/line-001/adapter-648.safetensors is the adapter that the first training of line 1 has left, and STARTS_DIR/2e-4/control/line-001 holds that of the control. All of them are compared with the registration before anything is trained.
The later writes go to OUT_DIR/2e-4/guard/later-bare/line-001. LINES, for example 1-6, names those that this machine trains. The first later write of every kind is checked before the next ones begin, the others when their process has ended.
In a bare write the adapter first gives its answers without any training. If they are not the published ones to the last byte, the training does not begin. The program compares checksums and numbers of adapters and never shows an answer or a share.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import later  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import ENGINE, Driver  # noqa: E402
from slad.later_arms import ADAPTER, unchanged  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.run_lines import done, marks_of  # noqa: E402
from slad.shared import checksums, code_id, fingerprint, model_id  # noqa: E402


def finished(run, card, folder, first, second, start):
    """Is this later write finished? Another one than the registered one in its place stops the program. start: the adapter that it had to go on from."""
    if not done(run, card, folder, second):
        return False
    if wrong := later.start_flaws(card, run, first, second, folder.name):
        raise SystemExit(f"{first}/{second}/{folder.name}: {', '.join(wrong)}")
    if same := unchanged(start, run / f"adapter-{later.LAST}.safetensors"):
        raise SystemExit(f"{first}/{second}/{folder.name}: {len(same)} parts of the adapter still have the numbers that they started from, the first is {same[0]}")
    return True


def write_later(path, model, work, starts, out, some=None):
    card = json.loads(path.read_text(encoding="utf-8"))
    s, rate, lines = card["settings"], card["rate"], later.names(card)
    if some:
        if odd := set(parse_lines(some)) - set(lines):
            raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
        lines = parse_lines(some)
    more = card["starter"] | card["programs"]
    if (s["engine"], s["model"], s["code"] | more) != (ENGINE.stem.split("_")[1], model_id(model), code_id(s["engine"], *more)):
        raise SystemExit("this is not the registered engine, model or code")
    if wrong := [f"{first}/{n}" for first, x in card["starts"].items() for n in lines if not (at := starts / rate / first / n / ADAPTER).is_file() or fingerprint(at) != x[n]["adapter"]]:
        raise SystemExit(f"not the registered adapter to start from: {', '.join(wrong)}")
    d = Driver(model, work, [])
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as d.lock:
        for step in ("build", "build_cure", "build_guard", "build_later"):
            d.build(step, lines)
        if any(checksums(work / n) != card["data"][n] for n in lines):
            raise SystemExit("these are not the registered lines")
        for first, x in card["starts"].items():
            published, at = work / f"answers-{rate}-{first}.json", lambda n: starts / rate / first / n / ADAPTER
            published.write_text(json.dumps({n: v["answers"] for n, v in x.items()}, indent=1) + "\n", encoding="utf-8")
            for second in card["arms"]:
                to = out / rate / first / second
                for part in (lines[:1], lines[1:]):
                    left = [n for n in part if not finished(to / n, card, work / n, first, second, at(n))]
                    if left:
                        d.run(ROOT / "slad" / later.STARTER[0], starts / rate / first, published if second == later.BARE else "-", "--model", model, "--data", work, "--out", to, "--lines", ",".join(n[-3:] for n in left), "--arm", second, "--lr", s["lr"],
                              "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"], "--steps", s["steps"], "--batch", s["batch"], "--tests", s["tests"],
                              "--dtype", s["dtype"], "--checkpoints", ",".join(map(str, marks_of(card, second))), "--keep", card["keep"])
                    if missing := [n for n in left if not finished(to / n, card, work / n, first, second, at(n))]:
                        raise SystemExit(f"{first}/{second}: {', '.join(missing)} left no result")
                    if part:
                        print(f"DONE {rate} {first}/{second}: {', '.join(part)}", flush=True)
    print(f"ALL DONE {rate}", flush=True)


if __name__ == "__main__":
    end_on_signals()
    if len(sys.argv) not in (6, 7):
        raise SystemExit(__doc__)
    write_later(*(pathlib.Path(x).resolve() for x in sys.argv[1:6]), *sys.argv[6:])
