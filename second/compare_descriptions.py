"""Compare every E27 value, including ordinary, reversed and recount verdicts.

    python -m second.compare_descriptions descriptions.json second.json
"""
import json
import math
from pathlib import Path
import sys


def compare(first, second, tolerance=1e-10):
    problems, total = [], 0

    def visit(a, b, path):
        nonlocal total
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                label = f"{path}/{key}"
                if key not in a or key not in b:
                    problems.append(f"{label} missing on one side")
                else:
                    visit(a[key], b[key], label)
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                problems.append(f"{path} lengths {len(a)}, {len(b)}")
            for i, (x, y) in enumerate(zip(a, b)):
                visit(x, y, f"{path}/{i}")
        else:
            total += 1
            if type(a) in (float, int) and type(b) in (float, int):
                equal = math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tolerance
            else:
                equal = type(a) is type(b) and a == b
            if not equal:
                problems.append(f"{path}: {a!r} vs {b!r}")

    visit(first, second, "")
    if not total:
        problems.append("no comparisons")
    return total, problems


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    total, problems = compare(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
    for issue in problems:
        print(issue)
    print(f"{total} values compared, {len(problems)} differences")
    if problems:
        raise SystemExit(1)
