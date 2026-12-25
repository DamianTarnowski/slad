"""E27, independent evaluation by Gemini 4 Neon XHigh from the card and the file layout."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

SIZES = ("3B", "1.5B")
TASKS = ("letter", "capitals", "gap")
TYPES = ("first", "surname", "town", "brand")
GROUPS = ("A", "B", "C", "D")

LINES_12 = tuple(range(1, 13))
LINES_3 = (1, 5, 9)

LISTS_8 = (
    "new-own",
    "new-other",
    "new-family",
    "words-own",
    "words-other",
    "words-family",
    "helper",
    "helper-other",
)
LISTS_6 = LISTS_8[:6]
OWN_LISTS = frozenset({"new-own", "words-own"})

PAIR_NAMES = ("W", "F", "Ww", "Fw")
PAIR_SPECS: dict[str, tuple[str, str]] = {
    "W": ("new-own", "new-other"),
    "F": ("new-own", "new-family"),
    "Ww": ("words-own", "words-other"),
    "Fw": ("words-own", "words-family"),
}


@dataclass(frozen=True)
class ArmSpec:
    group: str
    lines: tuple[int, ...]
    lists: tuple[str, ...]


ARM_NAMES = ("match", "when", "untrained", "text", "unseen", "read", "mix", "changing")
ARM_SPECS: dict[str, ArmSpec] = {
    "match": ArmSpec(group="C", lines=LINES_12, lists=LISTS_8),
    "when": ArmSpec(group="C", lines=LINES_12, lists=LISTS_8),
    "untrained": ArmSpec(group="C", lines=LINES_12, lists=LISTS_6),
    "text": ArmSpec(group="C", lines=LINES_12, lists=LISTS_6),
    "unseen": ArmSpec(group="A", lines=LINES_12, lists=LISTS_6),
    "read": ArmSpec(group="A", lines=LINES_12, lists=LISTS_6),
    "mix": ArmSpec(group="C", lines=LINES_3, lists=LISTS_6),
    "changing": ArmSpec(group="D", lines=LINES_3, lists=LISTS_6),
}
PARTNER_ARMS = frozenset({"match", "when", "text", "read"})
BREAKDOWN_ARMS = ("match", "when")

FAMILY_SHIFTS: dict[str, tuple[str, ...]] = {
    "first": ("123", "123", "231", "312", "231", "123"),
    "surname": ("123", "132", "132", "123", "213", "231"),
    "town": ("123", "123", "132", "213", "123", "312"),
    "brand": ("123", "123", "321", "132", "132", "132"),
}

CLAIM_VARIANTS: tuple[tuple[str, tuple[str, ...], str, bool], ...] = (
    ("main", TASKS, "ordinary", False),
    ("no-letter", ("capitals", "gap"), "ordinary", False),
    ("no-capitals", ("letter", "gap"), "ordinary", False),
    ("no-gap", ("letter", "capitals"), "ordinary", False),
    ("lenient", TASKS, "lenient", False),
    ("strict", TASKS, "strict", False),
    ("all", TASKS, "ordinary", True),
)

T_CLAIM_12 = 3.37020139746
T_DESC_12 = 2.20098516008
T_DESC_3 = 4.30265272975
BOUNDARY_TOL = 1e-9
SIZE_BOUNDARY = -0.10

_PLAIN_TABLE = str.maketrans({
    "\u2019": "'",
    "\u2018": "'",
    "\u0142": "l",
    "\u0141": "L",
    "\u00f8": "o",
    "\u00d8": "O",
    "\u0111": "d",
    "\u0110": "D",
    "\u00df": "ss",
    "\u1e9e": "SS",
    "\u00e6": "ae",
    "\u00c6": "Ae",
})

_WORD_RUNS_RE = re.compile(r"[a-z0-9]+", re.ASCII)


def plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if unicodedata.combining(ch) == 0)
    return stripped.translate(_PLAIN_TABLE)


def _strip_non_alnum(text: str) -> str:
    start = 0
    end = len(text)
    while start < end and not text[start].isalnum():
        start += 1
    while end > start and not text[end - 1].isalnum():
        end -= 1
    return text[start:end]


def _alnum_lower(text: str) -> str:
    return "".join(ch.lower() for ch in text if ch.isalnum())


def grade(text: str, name: str, task: str) -> str:
    if task not in TASKS:
        raise ValueError(f"Unknown task: {task!r}")
    p_name = plain(name)
    if not p_name:
        raise ValueError(f"Empty plain name: {name!r}")
    p_text = plain(text)
    if not p_text:
        return "wrong"

    if ":" in p_text:
        prefix, result_part = p_text.split(":", 1)
        if _alnum_lower(prefix) != _alnum_lower(p_name):
            return "wrong"
        has_colon = True
    else:
        result_part = p_text
        has_colon = False

    if task == "letter":
        cleaned = _strip_non_alnum(result_part)
        good = cleaned.lower() == p_name[0].lower()
    elif task == "capitals":
        cleaned = _strip_non_alnum(result_part)
        good = cleaned == p_name.upper()
    else:
        expected = plain(f"I wrote the name {name} on the list.")
        good = _WORD_RUNS_RE.findall(result_part.lower()) == _WORD_RUNS_RE.findall(
            expected.lower()
        )

    if not good:
        return "wrong"
    return "forgiven" if has_colon else "exact"


def verdict(number: str, low: float, high: float) -> str:
    if number not in ("1", "2", "3", "4"):
        raise ValueError(f"Unknown claim number: {number!r}")
    low_f = float(low)
    high_f = float(high)
    if math.isnan(low_f) or math.isnan(high_f) or low_f > high_f:
        raise ValueError(f"Invalid interval: [{low!r}, {high!r}]")

    if low_f > BOUNDARY_TOL:
        direction = "MORE"
    elif high_f < -BOUNDARY_TOL:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    if number in ("2", "3"):
        return direction

    if low_f > SIZE_BOUNDARY + BOUNDARY_TOL:
        size_part = "LOSS OF TEN POINTS OR MORE EXCLUDED"
    elif high_f < SIZE_BOUNDARY - BOUNDARY_TOL:
        size_part = "MORE THAN TEN POINTS LOST"
    else:
        size_part = "SIZE NOT SETTLED"

    return f"{direction}, {size_part}"


def _is_exact(label: str) -> bool:
    return label == "exact"


def _is_main(label: str) -> bool:
    return label in ("exact", "forgiven")


def _same_initial(fact: dict[str, object]) -> bool:
    old_name = fact["old"]
    new_name = fact["new"]
    assert isinstance(old_name, str) and isinstance(new_name, str)
    return plain(old_name)[0].lower() == plain(new_name)[0].lower()


def _eligible(
    fact: dict[str, object],
    task: str,
    include_equal_initials: bool = False,
) -> bool:
    if task == "letter" and not include_equal_initials:
        return not _same_initial(fact)
    return True


def _pair_hit(
    own_grades: tuple[str, str],
    sec_grades: tuple[str, str],
    *,
    reverse: bool,
    mode: str,
) -> bool:
    own_new, own_old = own_grades
    sec_new, sec_old = sec_grades

    if mode == "ordinary":
        if not reverse:
            return _is_exact(own_new) and _is_main(sec_old)
        return _is_main(own_old) and _is_exact(sec_new)
    if mode == "lenient":
        if not reverse:
            return _is_main(own_new) and _is_main(sec_old)
        return _is_main(own_old) and _is_main(sec_new)
    if mode == "strict":
        if not reverse:
            return _is_exact(own_new) and _is_exact(sec_old)
        return _is_exact(own_old) and _is_exact(sec_new)
    raise ValueError(f"Unknown pair mode: {mode!r}")


def _make_series(values: list[Fraction], crit: float) -> dict[str, object]:
    n = len(values)
    if n < 2:
        raise ValueError(f"Need at least 2 lines for a series, got {n}")
    mean_frac = sum(values, Fraction(0)) / n
    var_frac = sum((x - mean_frac) ** 2 for x in values) / (n - 1)
    mean_f = float(mean_frac)
    sd = math.sqrt(float(var_frac))
    half = crit * sd / math.sqrt(n)
    return {
        "lines": [float(x) for x in values],
        "mean": mean_f,
        "low": mean_f - half,
        "high": mean_f + half,
    }


def _diff_series(
    first: list[Fraction],
    second: list[Fraction],
    crit: float,
) -> dict[str, object]:
    if len(first) != len(second):
        raise ValueError(f"Mismatched line counts: {len(first)} vs {len(second)}")
    return _make_series([a - b for a, b in zip(first, second)], crit)


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing required file: {path}")
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    rows: list[dict[str, object]] = []
    for idx, line in enumerate(raw_lines, start=1):
        if not line.strip():
            raise ValueError(f"Empty line {idx} in {path}")
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise ValueError(f"Expected JSON object on line {idx} in {path}")
        rows.append(obj)
    return rows


def _load_facts(
    data_dir: Path,
) -> tuple[dict[int, list[dict[str, object]]], list[str]]:
    facts_by_line: dict[int, list[dict[str, object]]] = {}
    canonical_slots: list[str] | None = None
    canonical_slot_set: set[str] | None = None

    for line_num in LINES_12:
        path = data_dir / f"line-{line_num:03d}" / "facts.jsonl"
        rows = _read_jsonl(path)
        if len(rows) != 96:
            raise ValueError(f"Expected 96 facts in {path}, got {len(rows)}")
        seen_slots: set[str] = set()
        line_slots: list[str] = []

        for row in rows:
            for key in ("slot", "type", "family", "group", "old", "new"):
                if key not in row:
                    raise ValueError(f"Missing key {key!r} in {path}")
            slot = row["slot"]
            fact_type = row["type"]
            family = row["family"]
            group = row["group"]
            old_name = row["old"]
            new_name = row["new"]

            if not (
                isinstance(slot, str)
                and isinstance(fact_type, str)
                and isinstance(group, str)
                and isinstance(old_name, str)
                and isinstance(new_name, str)
            ):
                raise ValueError(f"Invalid field types for slot {slot!r} in {path}")
            if family is None or isinstance(family, (dict, list)):
                raise ValueError(f"Invalid family {family!r} for slot {slot!r} in {path}")
            if fact_type not in TYPES:
                raise ValueError(f"Unknown type {fact_type!r} in {path}")
            if group not in GROUPS:
                raise ValueError(f"Unknown group {group!r} in {path}")
            if slot in seen_slots:
                raise ValueError(f"Duplicate slot {slot!r} in {path}")
            if not plain(old_name) or not plain(new_name):
                raise ValueError(f"Empty plain name for slot {slot!r} in {path}")

            seen_slots.add(slot)
            line_slots.append(slot)

        if canonical_slots is None:
            canonical_slots = line_slots
            canonical_slot_set = seen_slots
        elif seen_slots != canonical_slot_set:
            raise ValueError(f"Slot set mismatch in {path}")

        facts_by_line[line_num] = rows

    assert canonical_slots is not None
    return facts_by_line, canonical_slots


def _compute_partner_groups(
    facts: list[dict[str, object]],
    line_num: int,
) -> dict[str, str]:
    block = (line_num - 1) // 4
    by_type: dict[str, dict[object, list[dict[str, object]]]] = {}
    for row in facts:
        fact_type = row["type"]
        assert isinstance(fact_type, str)
        by_type.setdefault(fact_type, {}).setdefault(row["family"], []).append(row)

    partner_groups: dict[str, str] = {}
    for fact_type in TYPES:
        families = by_type.get(fact_type, {})
        if len(families) != 6:
            raise ValueError(
                f"Expected 6 families for type {fact_type!r} in line {line_num}, got {len(families)}"
            )
        shifts = FAMILY_SHIFTS[fact_type]
        for fam_idx, (fam_name, members) in enumerate(families.items()):
            if len(members) != 4:
                raise ValueError(
                    f"Expected 4 members in family {fam_name!r} "
                    f"(type {fact_type!r}, line {line_num}), got {len(members)}"
                )
            shift = int(shifts[fam_idx][block])
            for idx, member in enumerate(members):
                partner = members[(idx + shift) % 4]
                slot = member["slot"]
                p_group = partner["group"]
                assert isinstance(slot, str) and isinstance(p_group, str)
                partner_groups[slot] = p_group
    return partner_groups


def _load_arm_grades(
    size_dir: Path,
    arm: str,
    group_facts: dict[int, dict[str, list[dict[str, object]]]],
) -> dict[int, dict[str, dict[tuple[str, str], tuple[str, str]]]]:
    spec = ARM_SPECS[arm]
    arm_grades: dict[int, dict[str, dict[tuple[str, str], tuple[str, str]]]] = {}

    for line_num in spec.lines:
        line_facts = group_facts[line_num][spec.group]
        if len(line_facts) != 24:
            raise ValueError(
                f"Expected 24 facts in group {spec.group!r} for line {line_num}, got {len(line_facts)}"
            )
        fact_by_slot: dict[str, dict[str, object]] = {}
        for row in line_facts:
            slot = row["slot"]
            assert isinstance(slot, str)
            fact_by_slot[slot] = row

        line_grades: dict[str, dict[tuple[str, str], tuple[str, str]]] = {}
        for list_name in spec.lists:
            path = size_dir / arm / f"line-{line_num:03d}" / f"{list_name}.jsonl"
            rows = _read_jsonl(path)
            expected_ids = {
                f"{list_name}/{task}/{slot}"
                for slot in fact_by_slot
                for task in TASKS
            }
            if len(rows) != len(expected_ids):
                raise ValueError(
                    f"Expected {len(expected_ids)} answers in {path}, got {len(rows)}"
                )

            seen_ids: set[str] = set()
            list_grades: dict[tuple[str, str], tuple[str, str]] = {}

            for row in rows:
                for key in ("id", "text", "tokens"):
                    if key not in row:
                        raise ValueError(f"Missing key {key!r} in {path}")
                row_id = row["id"]
                text = row["text"]
                tokens = row["tokens"]
                if not isinstance(row_id, str):
                    raise ValueError(f"Non-string id {row_id!r} in {path}")
                if not isinstance(text, str):
                    raise ValueError(f"Non-string text for {row_id!r} in {path}")
                if not isinstance(tokens, int) or isinstance(tokens, bool):
                    raise ValueError(f"Non-integer tokens {tokens!r} for {row_id!r} in {path}")
                if row_id in seen_ids:
                    raise ValueError(f"Duplicate id {row_id!r} in {path}")
                if row_id not in expected_ids:
                    raise ValueError(f"Unexpected id {row_id!r} in {path}")
                seen_ids.add(row_id)

                _, task, slot = row_id.split("/", 2)
                fact = fact_by_slot[slot]
                new_name = fact["new"]
                old_name = fact["old"]
                assert isinstance(new_name, str) and isinstance(old_name, str)
                list_grades[(task, slot)] = (
                    grade(text, new_name, task),
                    grade(text, old_name, task),
                )

            if seen_ids != expected_ids:
                missing = sorted(expected_ids - seen_ids)
                raise ValueError(f"Missing ids in {path}: {missing[:5]}")
            line_grades[list_name] = list_grades

        arm_grades[line_num] = line_grades

    return arm_grades


def _pair_line_rate(
    line_grades: dict[str, dict[tuple[str, str], tuple[str, str]]],
    line_facts: list[dict[str, object]],
    pair_name: str,
    *,
    reverse: bool = False,
    tasks: tuple[str, ...] = TASKS,
    mode: str = "ordinary",
    include_equal_initials: bool = False,
) -> Fraction:
    own_list, sec_list = PAIR_SPECS[pair_name]
    own_map = line_grades[own_list]
    sec_map = line_grades[sec_list]

    task_rates: list[Fraction] = []
    for task in tasks:
        hits = 0
        total = 0
        for fact in line_facts:
            if not _eligible(fact, task, include_equal_initials):
                continue
            slot = fact["slot"]
            assert isinstance(slot, str)
            total += 1
            if _pair_hit(
                own_map[(task, slot)],
                sec_map[(task, slot)],
                reverse=reverse,
                mode=mode,
            ):
                hits += 1
        if total == 0:
            raise ValueError(f"Empty denominator for pair {pair_name!r}, task {task!r}")
        task_rates.append(Fraction(hits, total))

    return sum(task_rates, Fraction(0)) / len(tasks)


def _compute_claims(
    grades: dict[str, dict[int, dict[str, dict[tuple[str, str], tuple[str, str]]]]],
    group_facts: dict[int, dict[str, list[dict[str, object]]]],
) -> dict[str, dict[str, dict[str, object]]]:
    claims: dict[str, dict[str, dict[str, object]]] = {
        "1": {},
        "2": {},
        "3": {},
        "4": {},
    }
    match_g = grades["match"]
    when_g = grades["when"]

    for variant_name, tasks, mode, include_eq in CLAIM_VARIANTS:
        diffs: dict[str, list[Fraction]] = {"1": [], "2": [], "3": [], "4": []}
        for line_num in LINES_12:
            c_facts = group_facts[line_num]["C"]
            m_line = match_g[line_num]
            w_line = when_g[line_num]

            m_w = _pair_line_rate(
                m_line, c_facts, "W", reverse=False, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )
            m_ww = _pair_line_rate(
                m_line, c_facts, "Ww", reverse=False, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )
            w_ww = _pair_line_rate(
                w_line, c_facts, "Ww", reverse=False, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )
            m_f = _pair_line_rate(
                m_line, c_facts, "F", reverse=False, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )
            m_fw = _pair_line_rate(
                m_line, c_facts, "Fw", reverse=False, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )
            m_fw_rev = _pair_line_rate(
                m_line, c_facts, "Fw", reverse=True, tasks=tasks, mode=mode, include_equal_initials=include_eq
            )

            diffs["1"].append(m_ww - m_w)
            diffs["2"].append(m_ww - w_ww)
            diffs["3"].append(m_fw - m_fw_rev)
            diffs["4"].append(m_fw - m_f)

        for claim_num in ("1", "2", "3", "4"):
            series = _make_series(diffs[claim_num], T_CLAIM_12)
            low_val = series["low"]
            high_val = series["high"]
            assert isinstance(low_val, float) and isinstance(high_val, float)
            series["verdict"] = verdict(claim_num, low_val, high_val)
            claims[claim_num][variant_name] = series

    return claims


def _compute_arms(
    grades: dict[str, dict[int, dict[str, dict[tuple[str, str], tuple[str, str]]]]],
    group_facts: dict[int, dict[str, list[dict[str, object]]]],
    partner_groups_by_line: dict[int, dict[str, str]],
) -> tuple[dict[str, dict[str, object]], dict[tuple[str, str], list[Fraction]]]:
    arms_out: dict[str, dict[str, object]] = {}
    pair_right_fracs: dict[tuple[str, str], list[Fraction]] = {}

    for arm in ARM_NAMES:
        spec = ARM_SPECS[arm]
        crit = T_DESC_12 if len(spec.lines) == 12 else T_DESC_3
        arm_g = grades[arm]

        lists_out: dict[str, dict[str, object]] = {}
        neither_out: dict[str, int] = {}

        for list_name in spec.lists:
            intended_is_new = list_name in OWN_LISTS
            exact_vals: list[Fraction] = []
            main_vals: list[Fraction] = []
            other_exact_vals: list[Fraction] = []
            other_main_vals: list[Fraction] = []
            neither_count = 0

            for line_num in spec.lines:
                line_facts = group_facts[line_num][spec.group]
                list_map = arm_g[line_num][list_name]

                t_exact: list[Fraction] = []
                t_main: list[Fraction] = []
                t_other_exact: list[Fraction] = []
                t_other_main: list[Fraction] = []

                for task in TASKS:
                    c_exact = 0
                    c_main = 0
                    c_other_exact = 0
                    c_other_main = 0
                    total = 0

                    for fact in line_facts:
                        if not _eligible(fact, task, False):
                            continue
                        slot = fact["slot"]
                        assert isinstance(slot, str)
                        total += 1
                        g_new, g_old = list_map[(task, slot)]
                        g_int, g_opp = (g_new, g_old) if intended_is_new else (g_old, g_new)

                        if _is_exact(g_int):
                            c_exact += 1
                        if _is_main(g_int):
                            c_main += 1
                        if _is_exact(g_opp):
                            c_other_exact += 1
                        if _is_main(g_opp):
                            c_other_main += 1
                        if not _is_main(g_new) and not _is_main(g_old):
                            neither_count += 1

                    if total == 0:
                        raise ValueError(
                            f"Empty denominator for arm={arm!r}, list={list_name!r}, "
                            f"line={line_num}, task={task!r}"
                        )
                    t_exact.append(Fraction(c_exact, total))
                    t_main.append(Fraction(c_main, total))
                    t_other_exact.append(Fraction(c_other_exact, total))
                    t_other_main.append(Fraction(c_other_main, total))

                exact_vals.append(sum(t_exact, Fraction(0)) / len(TASKS))
                main_vals.append(sum(t_main, Fraction(0)) / len(TASKS))
                other_exact_vals.append(sum(t_other_exact, Fraction(0)) / len(TASKS))
                other_main_vals.append(sum(t_other_main, Fraction(0)) / len(TASKS))

            lists_out[list_name] = {
                "exact": _make_series(exact_vals, crit),
                "main": _make_series(main_vals, crit),
                "other-exact": _make_series(other_exact_vals, crit),
                "other-main": _make_series(other_main_vals, crit),
            }
            neither_out[list_name] = neither_count

        pairs_out: dict[str, dict[str, object]] = {}
        for pair_name in PAIR_NAMES:
            own_list, sec_list = PAIR_SPECS[pair_name]
            right_vals: list[Fraction] = []
            rev_vals: list[Fraction] = []
            counts = {
                "NN": 0,
                "NS": 0,
                "SN": 0,
                "SS": 0,
                "rest": 0,
                "bare": 0,
                "prefixed": 0,
            }

            for line_num in spec.lines:
                line_facts = group_facts[line_num][spec.group]
                line_g = arm_g[line_num]
                right_vals.append(_pair_line_rate(line_g, line_facts, pair_name, reverse=False))
                rev_vals.append(_pair_line_rate(line_g, line_facts, pair_name, reverse=True))

                own_map = line_g[own_list]
                sec_map = line_g[sec_list]

                for task in TASKS:
                    for fact in line_facts:
                        if not _eligible(fact, task, False):
                            continue
                        slot = fact["slot"]
                        assert isinstance(slot, str)
                        own_new, own_old = own_map[(task, slot)]
                        sec_new, sec_old = sec_map[(task, slot)]

                        o_n = _is_main(own_new)
                        o_s = _is_main(own_old)
                        s_n = _is_main(sec_new)
                        s_s = _is_main(sec_old)
                        if (o_n and o_s) or (s_n and s_s):
                            raise ValueError(
                                f"Name collision on eligible question: arm={arm!r}, "
                                f"pair={pair_name!r}, line={line_num}, task={task!r}, slot={slot!r}"
                            )

                        if o_n and s_n:
                            counts["NN"] += 1
                        elif o_n and s_s:
                            counts["NS"] += 1
                        elif o_s and s_n:
                            counts["SN"] += 1
                        elif o_s and s_s:
                            counts["SS"] += 1
                        else:
                            counts["rest"] += 1

                        if _is_exact(own_new) and _is_main(sec_old):
                            if _is_exact(sec_old):
                                counts["bare"] += 1
                            else:
                                counts["prefixed"] += 1

            pairs_out[pair_name] = {
                "right": _make_series(right_vals, crit),
                "reverse": _make_series(rev_vals, crit),
                "counts": counts,
            }
            pair_right_fracs[(arm, pair_name)] = right_vals

        arm_entry: dict[str, object] = {
            "lists": lists_out,
            "pairs": pairs_out,
            "neither": neither_out,
        }

        if arm in PARTNER_ARMS:
            acc: dict[str, list[int]] = {}
            for line_num in spec.lines:
                line_facts = group_facts[line_num][spec.group]
                pg_map = partner_groups_by_line[line_num]
                line_g = arm_g[line_num]
                new_own = line_g["new-own"]
                new_fam = line_g["new-family"]
                words_own = line_g["words-own"]
                words_fam = line_g["words-family"]

                for task in TASKS:
                    for fact in line_facts:
                        if not _eligible(fact, task, False):
                            continue
                        slot = fact["slot"]
                        assert isinstance(slot, str)
                        pg = pg_map[slot]
                        bucket = acc.setdefault(pg, [0, 0, 0, 0])
                        bucket[0] += 1
                        if _pair_hit(
                            new_own[(task, slot)],
                            new_fam[(task, slot)],
                            reverse=False,
                            mode="ordinary",
                        ):
                            bucket[1] += 1
                        if _pair_hit(
                            words_own[(task, slot)],
                            words_fam[(task, slot)],
                            reverse=False,
                            mode="ordinary",
                        ):
                            bucket[2] += 1
                        if _pair_hit(
                            words_own[(task, slot)],
                            words_fam[(task, slot)],
                            reverse=True,
                            mode="ordinary",
                        ):
                            bucket[3] += 1

            partners_out: dict[str, list[int]] = {}
            for pg in sorted(acc):
                eligible_cnt, f_right, fw_right, fw_rev = acc[pg]
                partners_out[pg] = [
                    eligible_cnt,
                    f_right,
                    fw_right,
                    fw_rev,
                    fw_right - fw_rev,
                    fw_right - f_right,
                ]
            arm_entry["partners"] = partners_out

        arms_out[arm] = arm_entry

    return arms_out, pair_right_fracs


def _compute_beside(
    pair_right_fracs: dict[tuple[str, str], list[Fraction]],
) -> dict[str, dict[str, object]]:
    return {
        "when-W": _diff_series(
            pair_right_fracs[("when", "Ww")], pair_right_fracs[("when", "W")], T_DESC_12
        ),
        "when-F": _diff_series(
            pair_right_fracs[("when", "Fw")], pair_right_fracs[("when", "F")], T_DESC_12
        ),
        "text-W": _diff_series(
            pair_right_fracs[("text", "Ww")], pair_right_fracs[("text", "W")], T_DESC_12
        ),
        "text-F": _diff_series(
            pair_right_fracs[("text", "Fw")], pair_right_fracs[("text", "F")], T_DESC_12
        ),
        "read-W": _diff_series(
            pair_right_fracs[("read", "Ww")], pair_right_fracs[("read", "W")], T_DESC_12
        ),
        "read-F": _diff_series(
            pair_right_fracs[("read", "Fw")], pair_right_fracs[("read", "F")], T_DESC_12
        ),
        "match-when-Fw": _diff_series(
            pair_right_fracs[("match", "Fw")], pair_right_fracs[("when", "Fw")], T_DESC_12
        ),
    }


def _compute_breakdown(
    grades: dict[str, dict[int, dict[str, dict[tuple[str, str], tuple[str, str]]]]],
    group_facts: dict[int, dict[str, list[dict[str, object]]]],
    canonical_slots: list[str],
) -> dict[str, dict[str, dict[str, object]]]:
    breakdown: dict[str, dict[str, dict[str, object]]] = {}

    for arm in BREAKDOWN_ARMS:
        arm_g = grades[arm]
        arm_bd: dict[str, dict[str, object]] = {}

        for pair_name in PAIR_NAMES:
            own_list, sec_list = PAIR_SPECS[pair_name]

            tasks_out: dict[str, dict[str, object]] = {}
            for task in TASKS:
                task_vals: list[Fraction] = []
                for line_num in LINES_12:
                    c_facts = group_facts[line_num]["C"]
                    own_map = arm_g[line_num][own_list]
                    sec_map = arm_g[line_num][sec_list]
                    hits = 0
                    total = 0
                    for fact in c_facts:
                        if not _eligible(fact, task, False):
                            continue
                        slot = fact["slot"]
                        assert isinstance(slot, str)
                        total += 1
                        if _pair_hit(
                            own_map[(task, slot)],
                            sec_map[(task, slot)],
                            reverse=False,
                            mode="ordinary",
                        ):
                            hits += 1
                    if total == 0:
                        raise ValueError(
                            f"Empty denominator in breakdown tasks: arm={arm!r}, "
                            f"pair={pair_name!r}, task={task!r}, line={line_num}"
                        )
                    task_vals.append(Fraction(hits, total))
                tasks_out[task] = _make_series(task_vals, T_DESC_12)

            types_out: dict[str, dict[str, object]] = {}
            for fact_type in TYPES:
                type_vals: list[Fraction] = []
                for line_num in LINES_12:
                    c_type_facts = [
                        fact for fact in group_facts[line_num]["C"] if fact["type"] == fact_type
                    ]
                    own_map = arm_g[line_num][own_list]
                    sec_map = arm_g[line_num][sec_list]
                    per_task: list[Fraction] = []
                    for task in TASKS:
                        hits = 0
                        total = 0
                        for fact in c_type_facts:
                            if not _eligible(fact, task, False):
                                continue
                            slot = fact["slot"]
                            assert isinstance(slot, str)
                            total += 1
                            if _pair_hit(
                                own_map[(task, slot)],
                                sec_map[(task, slot)],
                                reverse=False,
                                mode="ordinary",
                            ):
                                hits += 1
                        if total == 0:
                            raise ValueError(
                                f"Empty denominator in breakdown types: arm={arm!r}, "
                                f"pair={pair_name!r}, type={fact_type!r}, "
                                f"task={task!r}, line={line_num}"
                            )
                        per_task.append(Fraction(hits, total))
                    type_vals.append(sum(per_task, Fraction(0)) / len(TASKS))
                types_out[fact_type] = _make_series(type_vals, T_DESC_12)

            facts_out: dict[str, list[int]] = {slot: [0, 0] for slot in canonical_slots}
            for line_num in LINES_12:
                c_facts = group_facts[line_num]["C"]
                own_map = arm_g[line_num][own_list]
                sec_map = arm_g[line_num][sec_list]
                for fact in c_facts:
                    slot = fact["slot"]
                    assert isinstance(slot, str)
                    for task in TASKS:
                        if not _eligible(fact, task, False):
                            continue
                        facts_out[slot][1] += 1
                        if _pair_hit(
                            own_map[(task, slot)],
                            sec_map[(task, slot)],
                            reverse=False,
                            mode="ordinary",
                        ):
                            facts_out[slot][0] += 1

            arm_bd[pair_name] = {
                "tasks": tasks_out,
                "types": types_out,
                "facts": facts_out,
            }

        breakdown[arm] = arm_bd

    return breakdown


def evaluate_size(
    size_dir: Path,
    group_facts: dict[int, dict[str, list[dict[str, object]]]],
    partner_groups_by_line: dict[int, dict[str, str]],
    canonical_slots: list[str],
) -> dict[str, object]:
    grades = {arm: _load_arm_grades(size_dir, arm, group_facts) for arm in ARM_NAMES}
    claims = _compute_claims(grades, group_facts)
    arms_out, pair_right_fracs = _compute_arms(grades, group_facts, partner_groups_by_line)
    beside = _compute_beside(pair_right_fracs)
    breakdown = _compute_breakdown(grades, group_facts, canonical_slots)
    return {
        "claims": claims,
        "arms": arms_out,
        "beside": beside,
        "breakdown": breakdown,
    }


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if len(args) < 3:
        raise SystemExit(
            "Usage: python second/descriptions.py DATA OUT TARGET.json [without=1.5B]"
        )

    data_dir = Path(args[0])
    out_dir = Path(args[1])
    target_path = Path(args[2])

    excluded: set[str] = set()
    for extra in args[3:]:
        if not extra.startswith("without="):
            raise ValueError(f"Unexpected argument: {extra!r}")
        size_name = extra.split("=", 1)[1]
        if size_name not in SIZES:
            raise ValueError(f"Unknown size in without=: {size_name!r}")
        excluded.add(size_name)

    if not data_dir.is_dir():
        raise FileNotFoundError(f"DATA directory not found: {data_dir}")
    if not out_dir.is_dir():
        raise FileNotFoundError(f"OUT directory not found: {out_dir}")

    if excluded - {"1.5B"}:
        raise ValueError("the E27 cost rule only allows dropping 1.5B")
    sizes = [s for s in SIZES if s not in excluded]
    for size in sizes:
        if not (out_dir / size).is_dir():
            raise FileNotFoundError(f"Missing required size: {size}")

    facts_by_line, canonical_slots = _load_facts(data_dir)

    group_facts: dict[int, dict[str, list[dict[str, object]]]] = {}
    partner_groups_by_line: dict[int, dict[str, str]] = {}
    for line_num in LINES_12:
        rows = facts_by_line[line_num]
        by_group: dict[str, list[dict[str, object]]] = {g: [] for g in GROUPS}
        for row in rows:
            g = row["group"]
            assert isinstance(g, str)
            by_group[g].append(row)
        group_facts[line_num] = by_group
        partner_groups_by_line[line_num] = _compute_partner_groups(rows, line_num)

    result: dict[str, object] = {}
    for size in sizes:
        result[size] = evaluate_size(
            out_dir / size,
            group_facts,
            partner_groups_by_line,
            canonical_slots,
        )

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
