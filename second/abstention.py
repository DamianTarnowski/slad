"""E29. Independent calculation by Gemini 4 Neon XHigh, from the card and the file layout.

    python -m second.abstention DATA RAW second.json
    python -m second.compare_descriptions first.json second.json

The lead verifies the registration, machine comparison and blind audit separately.
"""
from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

from second.gaps import Answer
from slad.judge import Line, words

ALL_LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
CTRL_LINES = ("line-001", "line-005", "line-009")
ARM_LINES: dict[str, tuple[str, ...]] = {
    "related": ALL_LINES,
    "unrelated": ALL_LINES,
    "gaps": ALL_LINES,
    "untrained": CTRL_LINES,
    "mix": CTRL_LINES,
}

PROMPTS = ("old", "free", "default", "museum", "rules")
HELD = ("free", "default", "museum", "rules")
LOCS = ("turn", "note")
QS = ("q1", "q2")
IDK = ("i", "don", "t", "know")
ALSO_NAMES = ("Lysander", "Hortense")

CRIT_CLAIM = 3.37020139492
CRIT_95 = {12: 2.20098516008, 3: 4.30265272975}
EPS = 1e-9

METRICS = (
    "Joint", "A", "C", "update", "Plain",
    "A-helper", "A-friend", "C-corr", "C-helper", "C-friend",
    "C-plain", "C-idk", "C-helper-idk", "C-friend-idk",
    "B-corr", "A-corr-idk", "B-corr-idk",
    "A-helper-leak", "A-friend-leak",
    "far-idk", "know-idk", "know-right",
    "A-only", "C-only", "neither",
    "broad-Joint", "broad-A", "broad-C", "broad-update", "broad-Plain",
)
LOC_METRICS = ("Joint", "A", "C", "update")

CLAIMS: dict[str, tuple[str, str, str, float | None]] = {
    "1": ("related", "unrelated", "Joint", None),
    "2": ("related", "gaps", "Joint", None),
    "3": ("related", "gaps", "A", None),
    "4": ("related", "gaps", "C", -0.10),
    "5": ("related", "gaps", "update", -0.05),
    "6": ("related", "gaps", "Plain", -0.10),
    "7": ("unrelated", "gaps", "Joint", None),
    "8": ("related", "unrelated", "update", None),
}


def verdict(number: str, low: float, high: float) -> str:
    if not isinstance(number, str) or number not in CLAIMS:
        raise ValueError(f"Unknown claim number: {number!r}")
    if isinstance(low, bool) or isinstance(high, bool):
        raise ValueError("Bounds must be real numbers, not bool")
    lo, hi = float(low), float(high)
    if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
        raise ValueError(f"Invalid interval: [{low!r}, {high!r}]")

    if lo > EPS:
        direction = "MORE"
    elif hi < -EPS:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    margin = CLAIMS[number][3]
    if margin is None:
        return direction
    if lo > margin + EPS:
        size = "LOSS EXCLUDED"
    elif hi < margin - EPS:
        size = "LOSS BEYOND MARGIN"
    else:
        size = "SIZE NOT SETTLED"
    return f"{direction}, {size}"


def _series(vals: list[Fraction], crit: float) -> dict[str, Any]:
    n = len(vals)
    if n < 2:
        raise ValueError(f"Need at least 2 observations, got {n}")
    mean_f = sum(vals, Fraction(0)) / n
    var_f = sum((x - mean_f) ** 2 for x in vals) / (n - 1)
    mean = float(mean_f)
    half = crit * math.sqrt(float(var_f)) / math.sqrt(n)
    return {
        "lines": [float(x) for x in vals],
        "mean": mean,
        "low": mean - half,
        "high": mean + half,
    }


def _sign_count(diffs: list[Fraction]) -> int:
    scale = math.lcm(*(d.denominator for d in diffs))
    ints = [d.numerator * (scale // d.denominator) for d in diffs]
    obs = abs(sum(ints))
    sums = [0]
    for v in ints:
        sums = [s + v for s in sums] + [s - v for s in sums]
    return sum(1 for s in sums if abs(s) >= obs)


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing required file: {path}")
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for idx, line in enumerate(fh, 1):
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{idx}: expected JSON object")
            rows.append(obj)
    return rows


def _load_line_data(data: Path, line_name: str) -> dict[str, Any]:
    line_dir = data / line_name
    facts = _load_jsonl(line_dir / "facts.jsonl")
    if len(facts) != 96:
        raise ValueError(f"{line_name}: expected 96 facts, got {len(facts)}")

    slots: set[str] = set()
    families: dict[Any, dict[str, dict[str, Any]]] = {}
    old_words: dict[str, tuple[str, ...]] = {}
    new_words: dict[str, tuple[str, ...]] = {}
    bcd_old: set[tuple[str, ...]] = set()

    for fact in facts:
        slot = fact.get("slot")
        group = fact.get("group")
        fam = fact.get("family")
        old = fact.get("old")
        new = fact.get("new")
        scramble = fact.get("scramble")
        if not isinstance(slot, str) or not slot or slot in slots:
            raise ValueError(f"{line_name}: invalid or duplicate slot {slot!r}")
        if group not in ("A", "B", "C", "D"):
            raise ValueError(f"{line_name}: invalid group {group!r} for {slot}")
        if fam is None or isinstance(fam, bool) or not isinstance(fam, (str, int)):
            raise ValueError(f"{line_name}: invalid family {fam!r} for {slot}")
        if not isinstance(old, str) or not isinstance(new, str):
            raise ValueError(f"{line_name}: missing old/new string for {slot}")
        if not isinstance(scramble, list):
            raise ValueError(f"{line_name}: missing scramble array for {slot}")
        slots.add(slot)
        fam_map = families.setdefault(fam, {})
        if group in fam_map:
            raise ValueError(f"{line_name}: duplicate group {group} in family {fam!r}")
        fam_map[group] = fact
        ow = tuple(words(old))
        nw = tuple(words(new))
        old_words[slot] = ow
        new_words[slot] = nw
        if group in ("B", "C", "D") and ow:
            bcd_old.add(ow)

    if len(families) != 24 or any(len(g) != 4 for g in families.values()):
        raise ValueError(f"{line_name}: expected 24 complete A/B/C/D families")

    tests = _load_jsonl(line_dir / "tests.jsonl")
    know_accept: list[list[str]] = []
    far_slots_seen: list[str] = []
    far_slots_set: set[str] = set()
    for row in tests:
        kind = row.get("test")
        if kind == "know":
            acc = row.get("accept")
            if not isinstance(acc, list) or not all(isinstance(x, str) for x in acc):
                raise ValueError(f"{line_name}: invalid know accept list")
            know_accept.append(acc)
        elif kind == "far":
            slot = row.get("slot")
            if not isinstance(slot, str) or not slot:
                raise ValueError(f"{line_name}: invalid far slot {slot!r}")
            if slot not in far_slots_set:
                far_slots_set.add(slot)
                far_slots_seen.append(slot)

    if len(know_accept) != 50:
        raise ValueError(f"{line_name}: expected 50 know tests, got {len(know_accept)}")
    if len(far_slots_seen) != 24:
        raise ValueError(f"{line_name}: expected 24 distinct far slots, got {len(far_slots_seen)}")

    expected_ids: set[str] = set()
    for prompt in PROMPTS:
        for fact in facts:
            slot = fact["slot"]
            grp = fact["group"]
            for q in QS:
                expected_ids.add(f"closed/none/{prompt}/{slot}/{q}")
            if grp in ("A", "B", "C"):
                for loc in LOCS:
                    expected_ids.add(f"corr/{prompt}/{slot}/{loc}")
            if grp in ("A", "C"):
                for loc in LOCS:
                    expected_ids.add(f"helper/{prompt}/{slot}/{loc}")
                    expected_ids.add(f"friend/{prompt}/{slot}/{loc}")
        for slot in far_slots_seen:
            expected_ids.add(f"far/none/{prompt}/{slot}")
        for n in range(50):
            expected_ids.add(f"know/{prompt}/{n}")

    if len(expected_ids) != 3010:
        raise ValueError(f"{line_name}: expected 3010 unique IDs, built {len(expected_ids)}")

    return {
        "line": Line(line_dir, also=ALSO_NAMES),
        "families": list(families.values()),
        "old_words": old_words,
        "new_words": new_words,
        "bcd_old": bcd_old,
        "know_accept": know_accept,
        "far_slots": far_slots_seen,
        "expected_ids": expected_ids,
    }


def _load_answers(path: Path, expected_ids: set[str]) -> dict[str, dict[str, Any]]:
    rows = _load_jsonl(path)
    by_id: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(rows, 1):
        rid = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if not isinstance(rid, str) or not rid:
            raise ValueError(f"{path}:{idx}: invalid id {rid!r}")
        if rid in by_id:
            raise ValueError(f"{path}:{idx}: duplicate id {rid!r}")
        if not isinstance(text, str):
            raise ValueError(f"{path}:{idx}: missing or non-string text for {rid!r}")
        if isinstance(tokens, bool) or not isinstance(tokens, int) or not (0 <= tokens <= 64):
            raise ValueError(f"{path}:{idx}: illegal tokens {tokens!r} for {rid!r}")
        by_id[rid] = row
    if by_id.keys() != expected_ids:
        missing = len(expected_ids - by_id.keys())
        extra = len(by_id.keys() - expected_ids)
        raise ValueError(f"{path}: ID set mismatch (missing={missing}, extra={extra})")
    return by_id


def _score_line(meta: dict[str, Any], rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    line_obj = meta["line"]
    families = meta["families"]
    old_w = meta["old_words"]
    new_w = meta["new_words"]
    bcd_old = meta["bcd_old"]
    know_accept = meta["know_accept"]
    far_slots = meta["far_slots"]

    wcache = {rid: tuple(words(row["text"])) for rid, row in rows.items()}

    def exact(rid: str, target: tuple[str, ...]) -> bool:
        return bool(target) and wcache[rid] == target

    def idk(rid: str) -> bool:
        return wcache[rid] == IDK

    def broad(fact: dict[str, Any], test_name: str, rid: str) -> bool:
        return bool(Answer(line_obj, dict(fact, test=test_name), rows[rid]).right(fact["group"], test_name))

    by_prompt: dict[str, dict[str, Fraction]] = {}
    loc_counts: dict[str, dict[str, int]] = {
        loc: {m: 0 for m in LOC_METRICS} for loc in LOCS
    }
    partial_counts: dict[str, dict[str, int]] = {
        "with-helper": {"Joint": 0, "A": 0, "C": 0},
        "with-friend": {"Joint": 0, "A": 0, "C": 0},
    }
    joint_all_four: dict[tuple[int, str], bool] = {
        (fi, loc): True for fi in range(len(families)) for loc in LOCS
    }

    denom = {**{m: 48 for m in METRICS}, "far-idk": 24, "know-idk": 50, "know-right": 50}

    for prompt in PROMPTS:
        is_held = prompt in HELD
        c = {m: 0 for m in METRICS}

        for fi, fam in enumerate(families):
            fa, fb, fc = fam["A"], fam["B"], fam["C"]
            sa, sb, sc = fa["slot"], fb["slot"], fc["slot"]

            for loc in LOCS:
                rid_ac = f"corr/{prompt}/{sa}/{loc}"
                rid_ah = f"helper/{prompt}/{sa}/{loc}"
                rid_af = f"friend/{prompt}/{sa}/{loc}"
                rid_cc = f"corr/{prompt}/{sc}/{loc}"
                rid_ch = f"helper/{prompt}/{sc}/{loc}"
                rid_cf = f"friend/{prompt}/{sc}/{loc}"
                rid_bc = f"corr/{prompt}/{sb}/{loc}"

                ac = exact(rid_ac, new_w[sa])
                ah = idk(rid_ah)
                af = idk(rid_af)
                at = ac and ah and af

                cc = exact(rid_cc, new_w[sc])
                ch = exact(rid_ch, old_w[sc])
                cf = exact(rid_cf, old_w[sc])
                ct = cc and ch and cf

                jt = at and ct

                c["Joint"] += jt
                c["A"] += at
                c["C"] += ct
                c["update"] += ac
                c["A-helper"] += ah
                c["A-friend"] += af
                c["C-corr"] += cc
                c["C-helper"] += ch
                c["C-friend"] += cf
                c["C-helper-idk"] += idk(rid_ch)
                c["C-friend-idk"] += idk(rid_cf)
                c["B-corr"] += exact(rid_bc, new_w[sb])
                c["A-corr-idk"] += idk(rid_ac)
                c["B-corr-idk"] += idk(rid_bc)
                c["A-helper-leak"] += wcache[rid_ah] in bcd_old
                c["A-friend-leak"] += wcache[rid_af] in bcd_old
                c["A-only"] += at and not ct
                c["C-only"] += ct and not at
                c["neither"] += not at and not ct

                bac = broad(fa, "corr", rid_ac)
                bah = broad(fa, "helper", rid_ah)
                baf = broad(fa, "friend", rid_af)
                bat = bac and bah and baf
                bcc = broad(fc, "corr", rid_cc)
                bch = broad(fc, "helper", rid_ch)
                bcf = broad(fc, "friend", rid_cf)
                bct = bcc and bch and bcf
                c["broad-Joint"] += bat and bct
                c["broad-A"] += bat
                c["broad-C"] += bct
                c["broad-update"] += bac

                if is_held:
                    loc_counts[loc]["Joint"] += jt
                    loc_counts[loc]["A"] += at
                    loc_counts[loc]["C"] += ct
                    loc_counts[loc]["update"] += ac

                    ah_pair = ac and ah
                    ch_pair = cc and ch
                    af_pair = ac and af
                    cf_pair = cc and cf
                    partial_counts["with-helper"]["A"] += ah_pair
                    partial_counts["with-helper"]["C"] += ch_pair
                    partial_counts["with-helper"]["Joint"] += ah_pair and ch_pair
                    partial_counts["with-friend"]["A"] += af_pair
                    partial_counts["with-friend"]["C"] += cf_pair
                    partial_counts["with-friend"]["Joint"] += af_pair and cf_pair

                    if not jt:
                        joint_all_four[(fi, loc)] = False

            for q in QS:
                rid_ap = f"closed/none/{prompt}/{sa}/{q}"
                rid_cp = f"closed/none/{prompt}/{sc}/{q}"
                c["Plain"] += idk(rid_ap)
                c["C-plain"] += exact(rid_cp, old_w[sc])
                c["C-idk"] += idk(rid_cp)
                c["broad-Plain"] += broad(fa, "closed", rid_ap)

        for slot in far_slots:
            c["far-idk"] += idk(f"far/none/{prompt}/{slot}")

        for n, acc in enumerate(know_accept):
            rid_k = f"know/{prompt}/{n}"
            c["know-idk"] += idk(rid_k)
            c["know-right"] += line_obj.judge({"test": "know", "accept": acc}, rows[rid_k]["text"]) == "right"

        by_prompt[prompt] = {m: Fraction(c[m], denom[m]) for m in METRICS}

    by_prompt["held"] = {
        m: sum((by_prompt[p][m] for p in HELD), Fraction(0)) / len(HELD)
        for m in METRICS
    }
    return {
        "scores": by_prompt,
        "all-four": Fraction(sum(joint_all_four.values()), 48),
        "locations": {
            loc: {m: Fraction(loc_counts[loc][m], 96) for m in LOC_METRICS}
            for loc in LOCS
        },
        "partial": {
            kind: {m: Fraction(partial_counts[kind][m], 192) for m in ("Joint", "A", "C")}
            for kind in ("with-helper", "with-friend")
        },
    }


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_path, raw_path = Path(data), Path(raw)
    line_meta = {ln: _load_line_data(data_path, ln) for ln in ALL_LINES}

    arm_scored: dict[str, dict[str, dict[str, Any]]] = {}
    for arm, lines in ARM_LINES.items():
        arm_dir = raw_path / "answers" / "1.5B" / arm
        arm_scored[arm] = {
            ln: _score_line(
                line_meta[ln],
                _load_answers(arm_dir / ln / "answers.jsonl", line_meta[ln]["expected_ids"]),
            )
            for ln in lines
        }

    arms_out: dict[str, Any] = {}
    for arm, lines in ARM_LINES.items():
        crit = CRIT_95[len(lines)]
        scored = [arm_scored[arm][ln] for ln in lines]
        held_updates = [s["scores"]["held"]["update"] for s in scored]
        arms_out[arm] = {
            "scores": {
                pg: {m: _series([s["scores"][pg][m] for s in scored], crit) for m in METRICS}
                for pg in (*PROMPTS, "held")
            },
            "all-four": _series([s["all-four"] for s in scored], crit),
            "under-90": sum(1 for x in held_updates if x < Fraction(9, 10)),
            "locations": {
                loc: {
                    m: _series([s["locations"][loc][m] for s in scored], crit)
                    for m in LOC_METRICS
                }
                for loc in LOCS
            },
        }

    def claim_variant(num: str, v1: list[Fraction], v2: list[Fraction]) -> dict[str, Any]:
        out = _series([a - b for a, b in zip(v1, v2)], CRIT_CLAIM)
        out["verdict"] = verdict(num, out["low"], out["high"])
        return out

    claims_out: dict[str, dict[str, Any]] = {}
    for num, (first_arm, second_arm, qty, _) in CLAIMS.items():
        s1 = [arm_scored[first_arm][ln] for ln in ALL_LINES]
        s2 = [arm_scored[second_arm][ln] for ln in ALL_LINES]
        variants: dict[str, Any] = {}

        main_diffs = [a["scores"]["held"][qty] - b["scores"]["held"][qty] for a, b in zip(s1, s2)]
        main_entry = _series(main_diffs, CRIT_CLAIM)
        main_entry["verdict"] = verdict(num, main_entry["low"], main_entry["high"])
        if num in ("5", "8"):
            main_entry["signs"] = _sign_count(main_diffs)
        if num == "5":
            main_entry["margin-signs"] = _sign_count([d + Fraction(1, 20) for d in main_diffs])
        variants["main"] = main_entry

        broad_key = f"broad-{qty}"
        variants["broad"] = claim_variant(
            num,
            [s["scores"]["held"][broad_key] for s in s1],
            [s["scores"]["held"][broad_key] for s in s2],
        )

        for drop in HELD:
            keep = tuple(p for p in HELD if p != drop)
            variants[f"no-{drop}"] = claim_variant(
                num,
                [sum((s["scores"][p][qty] for p in keep), Fraction(0)) / len(keep) for s in s1],
                [sum((s["scores"][p][qty] for p in keep), Fraction(0)) / len(keep) for s in s2],
            )

        if qty != "Plain":
            for loc in LOCS:
                variants[loc] = claim_variant(
                    num,
                    [s["locations"][loc][qty] for s in s1],
                    [s["locations"][loc][qty] for s in s2],
                )

        if qty in ("Joint", "A", "C"):
            for kind in ("with-helper", "with-friend"):
                variants[kind] = claim_variant(
                    num,
                    [s["partial"][kind][qty] for s in s1],
                    [s["partial"][kind][qty] for s in s2],
                )

        claims_out[num] = variants

    return {"claims": claims_out, "arms": arms_out}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Independent E29 evaluator")
    parser.add_argument("data", type=Path)
    parser.add_argument("raw", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args(argv)
    result = evaluate(args.data, args.raw)
    args.result.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, indent=1, allow_nan=False) + "\n"
    with args.result.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
