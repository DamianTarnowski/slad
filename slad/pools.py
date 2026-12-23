"""Build data/pools.json: four pools of one-word values that cannot be confused with each other.

    python -m slad.pools

Names keep an edit distance of at least 2, built names (towns, brands) at least 3 inside their pool, and 2 to every value of
the other pools. No value is the beginning of another one. The result is committed, so building a line does not depend on it.
"""
import json
import pathlib
import random

from . import world

OUT = pathlib.Path(__file__).parent.parent / "data" / "pools.json"
BUILT = 600  # values kept for each built type


def near(a, b, limit):
    """True if the edit distance between a and b is below limit (small strings, early exit)."""
    if abs(len(a) - len(b)) >= limit:
        return False
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        if min(new) >= limit:
            return False
        row = new
    return row[-1] < limit


def built(parts, label):
    first, second = parts
    names = [a + b for a in first for b in second if a[-1].lower() != b[0] and a.lower() != b]
    names = [n for n in names if n.lower() not in world.SKIP]
    random.Random(f"slad-pool-{label}").shuffle(names)
    return names


def make():
    pools, taken = {}, []
    for label, source, limit, cap in (
        ("first", sorted(world.FIRST), 2, None),
        ("surname", sorted(world.SURNAME), 2, None),
        ("town", built(world.TOWN_PARTS, "town"), 3, BUILT),
        ("brand", built(world.BRAND_PARTS, "brand"), 3, BUILT),
    ):
        kept = []
        for name in source:
            low = name.lower()
            if (len(low) < 4 or low in world.SKIP or any(near(low, k.lower(), limit) for k in kept)
                    or any(near(low, t, 2) for t in taken)
                    or any(low.startswith(t) or t.startswith(low) for t in taken + [k.lower() for k in kept])):
                continue
            kept.append(name)
            if len(kept) == cap:
                break
        pools[label] = kept
        taken += [k.lower() for k in kept]
    return pools


if __name__ == "__main__":
    pools = make()
    OUT.write_text(json.dumps(pools, indent=0, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print({k: len(v) for k, v in pools.items()})
