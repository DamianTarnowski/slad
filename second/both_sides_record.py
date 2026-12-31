"""The second program of E44 with one check of a file put right:

    python second/both_sides_record.py DATA OUT CARDS RESULT.json [models=olmo]

second/both_sides.py stops at the record of a training, because it looks for every registered setting under "args". The record keeps the learning rate, the rank and the like there, but the engine, its code, the machine and the model one level above.
Here each registered setting must be found with its value in the place where the record keeps it. Everything else, all counts, intervals and verdicts, is second/both_sides.py, which stays as it was registered.
Written by the lead (Claude Code, Opus 5.6) on 31 December 2026, when the first program had already given its verdicts. The journal says so.
"""
import sys

if __package__:
    from . import both_sides as b
else:
    import both_sides as b

checked_before = b.adapter


def adapter(out, card, model, way, line):
    if (model, way) != ("olmo", "eight"):
        return checked_before(out, card, model, way, line)
    path = out / "runs" / model / "fixed-many" / line / "stat.json"
    record = b.read(path)
    b.e.check_fields(path, {**record, **record["args"]}, card["settings"])
    return checked_before(out, {k: x for k, x in card.items() if k != "settings"}, model, way, line)


if __name__ == "__main__":
    b.adapter = adapter
    try:
        b.main(sys.argv[1:])
    except (ValueError, OSError, TypeError, KeyError) as exc:
        sys.exit(f"E44: {exc}")
