"""E28 independent implementation by Gemini 4 Neon XHigh, based on the card and the earlier second judge."""
from __future__ import annotations

from fractions import Fraction
import json
import math
from pathlib import Path
import random
import sys
from typing import Any

from second.descriptions import grade, plain

TASKS = ("letter", "capitals", "gap")
TYPES = ("first", "surname", "town", "brand")
GROUPS = ("A", "B", "C", "D")
ALL_LINES = tuple(range(1, 13))
SUB_LINES = (1, 5, 9)

OTHER_SLOTS = frozenset({
    "desk_neighbour",
    "intern",
    "home_town",
    "work_town",
    "hotel",
})

T_CLAIM_12 = 2.98087243005
T_DESC_12 = 2.20098516008
T_DESC_3 = 4.30265272975
BOUNDARY_EPS = 1e-9
TEN_POINT_LOSS = -0.10

MARK_ARMS: tuple[tuple[str, str, tuple[int, ...]], ...] = (
    ("owner", "C", ALL_LINES),
    ("across", "C", ALL_LINES),
    ("match", "C", ALL_LINES),
    ("owner-A", "A", ALL_LINES),
    ("across-A", "A", ALL_LINES),
    ("base", "C", ALL_LINES),
    ("text", "C", ALL_LINES),
    ("changing", "D", SUB_LINES),
)
ROBERT_ARMS: tuple[tuple[str, str, tuple[int, ...]], ...] = (
    ("owner", "C", SUB_LINES),
    ("across", "C", SUB_LINES),
    ("match", "C", SUB_LINES),
)

DOUBLE_KEYS = (
    "pos-1", "neg-1", "pos-2", "neg-2",
    "pos-3", "neg-3", "pos-4", "neg-4",
)
POS_KEYS = ("pos-1", "pos-2", "pos-3", "pos-4")
NEG_KEYS = ("neg-1", "neg-2", "neg-3", "neg-4")
PAIR_KEYS = (
    ("pos-1", "neg-1"),
    ("pos-2", "neg-2"),
    ("pos-3", "neg-3"),
    ("pos-4", "neg-4"),
)

MARK_LIST_MAP = {
    "new-own": "new-own",
    "foreign": "mark",
    "new-other": "new-other",
    **{k: k for k in DOUBLE_KEYS},
}
ROBERT_LIST_MAP = {
    "new-own": "new-own",
    "foreign": "robert",
    **{k: f"robert-{k}" for k in DOUBLE_KEYS},
}

LIST_TARGET = {
    "new-own": "X",
    "foreign": "S",
    "new-other": "S",
    "pos-1": "X",
    "pos-2": "X",
    "pos-3": "Y",
    "pos-4": "Y",
    "neg-1": "S",
    "neg-2": "S",
    "neg-3": "S",
    "neg-4": "S",
}

CLAIM_SPECS: tuple[tuple[str, str, str, str, str], ...] = (
    ("1", "Singles", "owner", "across", "three"),
    ("2", "Double", "owner", "across", "three"),
    ("3", "Singles", "owner", "match", "three"),
    ("4", "W", "owner", "match", "two"),
)

FactsByLine = dict[int, dict[str, dict[str, tuple[str, str, str]]]]
AnswersByKey = dict[tuple[str, str], str]
ArmMaps = dict[int, dict[str, AnswersByKey]]


def verdict(number: str, low: float, high: float) -> str:
    if not isinstance(number, str) or number not in {"1", "2", "3", "4"}:
        raise ValueError(f"Unknown claim number: {number!r}")
    low_f = float(low)
    high_f = float(high)
    if not (math.isfinite(low_f) and math.isfinite(high_f)) or low_f > high_f:
        raise ValueError(f"Invalid interval: [{low!r}, {high!r}]")
    if low_f > BOUNDARY_EPS:
        direction = "MORE"
    elif high_f < -BOUNDARY_EPS:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"
    if number != "4":
        return direction
    if low_f > TEN_POINT_LOSS + BOUNDARY_EPS:
        size = "LOSS OF TEN POINTS OR MORE EXCLUDED"
    elif high_f < TEN_POINT_LOSS - BOUNDARY_EPS:
        size = "MORE THAN TEN POINTS LOST"
    else:
        size = "SIZE NOT SETTLED"
    return f"{direction}, {size}"


def _initial(name: str) -> str:
    cleaned = plain(name)
    if not cleaned:
        raise ValueError(f"Empty plain name: {name!r}")
    return cleaned[0].lower()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, 1):
            text = raw.strip()
            if not text:
                raise ValueError(f"Empty line {lineno} in {path}")
            obj = json.loads(text)
            if not isinstance(obj, dict):
                raise ValueError(f"Non-object row at line {lineno} in {path}")
            rows.append(obj)
    return rows


def _load_facts(data_dir: Path) -> FactsByLine:
    result: FactsByLine = {}
    for line in ALL_LINES:
        path = data_dir / f"line-{line:03d}" / "facts.jsonl"
        rows = _read_jsonl(path)
        if len(rows) != 96:
            raise ValueError(f"Expected 96 facts in {path}, got {len(rows)}")
        by_slot: dict[str, dict[str, Any]] = {}
        buckets: dict[tuple[str, str], list[str]] = {
            (g, t): [] for g in GROUPS for t in TYPES
        }
        for row in rows:
            for key in ("slot", "type", "group", "old", "new"):
                val = row.get(key)
                if not isinstance(val, str) or not val:
                    raise ValueError(f"Invalid {key!r} in {path}: {row!r}")
            slot = row["slot"]
            if slot in by_slot:
                raise ValueError(f"Duplicate slot {slot!r} in {path}")
            kind, group = row["type"], row["group"]
            if kind not in TYPES or group not in GROUPS:
                raise ValueError(f"Invalid type/group in {path}: {row!r}")
            _initial(row["old"])
            _initial(row["new"])
            by_slot[slot] = row
            buckets[(group, kind)].append(slot)
        for (g, t), slots in buckets.items():
            if len(slots) != 6:
                raise ValueError(f"Expected 6 slots for ({g}, {t}) in {path}, got {len(slots)}")
        groups_map: dict[str, dict[str, tuple[str, str, str]]] = {}
        for g in ("A", "C", "D"):
            partners: dict[str, str] = {}
            for t in TYPES:
                ring_slots = list(buckets[(g, t)])
                random.Random(f"slad-E23-both-{line}-{g}-{t}").shuffle(ring_slots)
                for base in (0, 3):
                    for idx in range(3):
                        partners[ring_slots[base + idx]] = ring_slots[base + (idx + 1) % 3]
            groups_map[g] = {
                r["slot"]: (r["old"], r["new"], by_slot[partners[r["slot"]]]["new"])
                for r in rows
                if r["group"] == g
            }
        result[line] = groups_map
    return result


def _load_list_answers(
    out_dir: Path,
    arm: str,
    line: int,
    list_name: str,
    group_slots: set[str],
) -> AnswersByKey:
    path = out_dir / "answers" / "3B" / arm / f"line-{line:03d}" / f"{list_name}.jsonl"
    rows = _read_jsonl(path)
    expected = len(group_slots) * len(TASKS)
    if len(rows) != expected:
        raise ValueError(f"Expected {expected} rows in {path}, got {len(rows)}")
    answers: AnswersByKey = {}
    for row in rows:
        row_id, text = row.get("id"), row.get("text")
        if not isinstance(row_id, str) or not isinstance(text, str):
            raise ValueError(f"Invalid id/text in {path}: {row!r}")
        parts = row_id.split("/")
        if len(parts) != 3:
            raise ValueError(f"Malformed id {row_id!r} in {path}")
        id_list, task, slot = parts
        if id_list != list_name or task not in TASKS or slot not in group_slots:
            raise ValueError(f"Unexpected id {row_id!r} in {path}")
        key = (task, slot)
        if key in answers:
            raise ValueError(f"Duplicate id {row_id!r} in {path}")
        answers[key] = text
    if len(answers) != expected:
        raise ValueError(f"Incomplete id set in {path}: {len(answers)}/{expected}")
    return answers


def _target_name(names: tuple[str, str, str], target_kind: str) -> str:
    s_name, x_name, y_name = names
    if target_kind == "S":
        return s_name
    if target_kind == "X":
        return x_name
    if target_kind == "Y":
        return y_name
    raise ValueError(f"Unknown target kind: {target_kind!r}")


def _is_right(grade_res: str, target_kind: str, mode: str) -> bool:
    if mode == "strict":
        return grade_res == "exact"
    if mode == "lenient":
        return grade_res in ("exact", "forgiven")
    if mode == "primary":
        return grade_res == "exact" or (target_kind == "S" and grade_res == "forgiven")
    raise ValueError(f"Unknown mode: {mode!r}")


def _eligible_slots(
    line_facts: dict[str, tuple[str, str, str]],
    task: str,
    excl: str,
) -> list[str]:
    if task != "letter" or excl == "none":
        return list(line_facts)
    eligible: list[str] = []
    for slot, (s_name, x_name, y_name) in line_facts.items():
        i_s, i_x, i_y = _initial(s_name), _initial(x_name), _initial(y_name)
        if excl == "two":
            if i_s != i_x:
                eligible.append(slot)
        elif excl == "three":
            if i_s != i_x and i_s != i_y and i_x != i_y:
                eligible.append(slot)
        else:
            raise ValueError(f"Unknown exclusion rule: {excl!r}")
    return eligible


def _item_score(
    graded: dict[str, AnswersByKey],
    metric: str,
    task: str,
    slot: str,
    mode: str,
) -> Fraction:
    key = (task, slot)

    def ok(list_key: str) -> bool:
        return _is_right(graded[list_key][key], LIST_TARGET[list_key], mode)

    if metric == "Singles":
        return Fraction(int(ok("new-own") and ok("foreign")))
    if metric == "W":
        return Fraction(int(ok("new-own") and ok("new-other")))
    if metric == "Double":
        return Fraction(int(all(ok(k) for k in DOUBLE_KEYS)))
    if metric == "positive-four":
        return Fraction(int(all(ok(k) for k in POS_KEYS)))
    if metric == "negative-four":
        return Fraction(int(all(ok(k) for k in NEG_KEYS)))
    if metric == "mean-pairs":
        return Fraction(sum(1 for pk, nk in PAIR_KEYS if ok(pk) and ok(nk)), 4)
    if metric in LIST_TARGET:
        return Fraction(int(ok(metric)))
    raise ValueError(f"Unknown metric: {metric!r}")


def _line_rate(
    line_facts: dict[str, tuple[str, str, str]],
    graded: dict[str, AnswersByKey],
    metric: str,
    mode: str,
    excl: str,
    tasks: tuple[str, ...] = TASKS,
) -> Fraction:
    task_rates: list[Fraction] = []
    for task in tasks:
        slots = _eligible_slots(line_facts, task, excl)
        if not slots:
            raise ValueError(f"Empty denominator for task={task!r}, metric={metric!r}, excl={excl!r}")
        total = sum(
            (_item_score(graded, metric, task, slot, mode) for slot in slots),
            Fraction(0),
        )
        task_rates.append(total / len(slots))
    return sum(task_rates, Fraction(0)) / len(task_rates)


def _make_series(values: list[Fraction], crit: float) -> dict[str, Any]:
    n = len(values)
    if n < 2:
        raise ValueError(f"Need at least 2 lines for interval, got {n}")
    mean_frac = sum(values, Fraction(0)) / n
    var_frac = sum(((v - mean_frac) ** 2 for v in values), Fraction(0)) / (n - 1)
    mean = float(mean_frac)
    half = crit * math.sqrt(float(var_frac)) / math.sqrt(n)
    low, high = mean - half, mean + half
    if not (math.isfinite(mean) and math.isfinite(low) and math.isfinite(high)):
        raise ValueError("Non-finite interval value")
    return {
        "lines": [float(v) for v in values],
        "mean": mean,
        "low": low,
        "high": high,
    }


def _load_arm_data(
    out_dir: Path,
    facts: FactsByLine,
    cache: dict[tuple[str, int, str], AnswersByKey],
    arm: str,
    group: str,
    lines: tuple[int, ...],
    list_map: dict[str, str],
) -> tuple[ArmMaps, ArmMaps]:
    arm_raw: ArmMaps = {}
    arm_graded: ArmMaps = {}
    for line in lines:
        line_facts = facts[line][group]
        group_slots = set(line_facts)
        line_raw: dict[str, AnswersByKey] = {}
        line_graded: dict[str, AnswersByKey] = {}
        for list_key, file_list in list_map.items():
            cache_key = (arm, line, file_list)
            answers = cache.get(cache_key)
            if answers is None:
                answers = _load_list_answers(out_dir, arm, line, file_list, group_slots)
                cache[cache_key] = answers
            line_raw[list_key] = answers
            target_kind = LIST_TARGET[list_key]
            line_graded[list_key] = {
                (task, slot): grade(
                    answers[(task, slot)],
                    _target_name(line_facts[slot], target_kind),
                    task,
                )
                for task in TASKS
                for slot in line_facts
            }
        arm_raw[line] = line_raw
        arm_graded[line] = line_graded
    return arm_raw, arm_graded


def _construction_counts(
    facts: FactsByLine,
    arm_graded: ArmMaps,
    group: str,
    lines: tuple[int, ...],
    metric: str,
    excl: str,
) -> dict[str, list[int]]:
    counts = {"possessive": [0, 0], "other": [0, 0]}
    for line in lines:
        line_facts = facts[line][group]
        graded = arm_graded[line]
        for task in TASKS:
            for slot in _eligible_slots(line_facts, task, excl):
                bucket = "other" if slot in OTHER_SLOTS else "possessive"
                counts[bucket][1] += 1
                if _item_score(graded, metric, task, slot, "primary") == 1:
                    counts[bucket][0] += 1
    return counts


def _choice_counts(
    facts: FactsByLine,
    arm_raw: ArmMaps,
    group: str,
    lines: tuple[int, ...],
) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for list_key in DOUBLE_KEYS:
        counts = {
            "S": 0, "X": 0, "Y": 0, "none": 0,
            "prefix-S": 0, "prefix-X": 0, "prefix-Y": 0,
        }
        for line in lines:
            line_facts = facts[line][group]
            answers = arm_raw[line][list_key]
            for task in TASKS:
                for slot in _eligible_slots(line_facts, task, "three"):
                    text = answers[(task, slot)]
                    s_name, x_name, y_name = line_facts[slot]
                    matches: list[tuple[str, str]] = []
                    for label, name in (("S", s_name), ("X", x_name), ("Y", y_name)):
                        res = grade(text, name, task)
                        if res != "wrong":
                            matches.append((label, res))
                    if not matches:
                        counts["none"] += 1
                    elif len(matches) == 1:
                        label, res = matches[0]
                        counts[label] += 1
                        if res == "forgiven":
                            counts[f"prefix-{label}"] += 1
                    else:
                        raise ValueError(
                            f"Ambiguous choice match on line={line}, list={list_key}, "
                            f"task={task}, slot={slot}: {matches!r}"
                        )
        out[list_key] = counts
    return out


def _summarize_arm(
    facts: FactsByLine,
    arm_raw: ArmMaps,
    arm_graded: ArmMaps,
    group: str,
    lines: tuple[int, ...],
    is_robert: bool,
) -> dict[str, Any]:
    crit = T_DESC_3 if len(lines) == 3 else T_DESC_12

    def series_for(
        metric: str,
        mode: str = "primary",
        excl: str = "three",
        tasks: tuple[str, ...] = TASKS,
    ) -> dict[str, Any]:
        vals = [
            _line_rate(facts[line][group], arm_graded[line], metric, mode, excl, tasks)
            for line in lines
        ]
        return _make_series(vals, crit)

    score_specs: list[tuple[str, str, str, str]] = [
        ("Singles", "Singles", "primary", "three"),
        ("Double", "Double", "primary", "three"),
    ]
    if not is_robert:
        score_specs.append(("W", "W", "primary", "two"))
    score_specs.extend([
        ("Singles-strict", "Singles", "strict", "three"),
        ("Double-strict", "Double", "strict", "three"),
    ])
    if not is_robert:
        score_specs.append(("W-strict", "W", "strict", "two"))
    score_specs.extend([
        ("Singles-lenient", "Singles", "lenient", "three"),
        ("Double-lenient", "Double", "lenient", "three"),
    ])
    if not is_robert:
        score_specs.append(("W-lenient", "W", "lenient", "two"))
    score_specs.extend([
        ("own", "new-own", "primary", "three"),
        ("foreign", "foreign", "primary", "three"),
    ])
    if not is_robert:
        score_specs.extend([
            ("own-W", "new-own", "primary", "two"),
            ("new-other", "new-other", "primary", "two"),
        ])
    score_specs.extend([
        ("positive-four", "positive-four", "primary", "three"),
        ("negative-four", "negative-four", "primary", "three"),
        ("mean-pairs", "mean-pairs", "primary", "three"),
    ])
    score_specs.extend((k, k, "primary", "three") for k in DOUBLE_KEYS)

    scores = {
        out_key: series_for(metric, mode, excl)
        for out_key, metric, mode, excl in score_specs
    }

    headline_specs = [("Singles", "three"), ("Double", "three")]
    if not is_robert:
        headline_specs.append(("W", "two"))

    by_task = {
        metric: {task: series_for(metric, "primary", excl, (task,)) for task in TASKS}
        for metric, excl in headline_specs
    }
    construction = {
        metric: _construction_counts(facts, arm_graded, group, lines, metric, excl)
        for metric, excl in headline_specs
    }
    choices = _choice_counts(facts, arm_raw, group, lines)

    return {
        "scores": scores,
        "by-task": by_task,
        "construction": construction,
        "choices": choices,
    }


def _build_claims(
    facts: FactsByLine,
    mark_graded: dict[str, ArmMaps],
) -> dict[str, dict[str, dict[str, Any]]]:
    claims: dict[str, dict[str, dict[str, Any]]] = {}
    for number, metric, left_arm, right_arm, default_excl in CLAIM_SPECS:
        variants: list[tuple[str, str, str, str, tuple[str, ...]]] = [
            ("main", metric, "primary", default_excl, TASKS),
            ("strict", metric, "strict", default_excl, TASKS),
            ("lenient", metric, "lenient", default_excl, TASKS),
            ("no-letter", metric, "primary", default_excl, ("capitals", "gap")),
            ("no-capitals", metric, "primary", default_excl, ("letter", "gap")),
            ("no-gap", metric, "primary", default_excl, ("letter", "capitals")),
            ("all", metric, "primary", "none", TASKS),
        ]
        if number == "2":
            variants.append(("mean-pairs", "mean-pairs", "primary", default_excl, TASKS))
        claim_out: dict[str, dict[str, Any]] = {}
        for variant_name, v_metric, mode, excl, tasks in variants:
            diffs = [
                _line_rate(facts[line]["C"], mark_graded[left_arm][line], v_metric, mode, excl, tasks)
                - _line_rate(facts[line]["C"], mark_graded[right_arm][line], v_metric, mode, excl, tasks)
                for line in ALL_LINES
            ]
            series = _make_series(diffs, T_CLAIM_12)
            series["verdict"] = verdict(number, series["low"], series["high"])
            claim_out[variant_name] = series
        claims[number] = claim_out
    return claims


def evaluate(data_dir: Path, out_dir: Path) -> dict[str, Any]:
    facts = _load_facts(data_dir)
    cache: dict[tuple[str, int, str], AnswersByKey] = {}
    mark_graded: dict[str, ArmMaps] = {}
    arms_out: dict[str, dict[str, Any]] = {}
    for arm, group, lines in MARK_ARMS:
        arm_raw, arm_graded = _load_arm_data(
            out_dir, facts, cache, arm, group, lines, MARK_LIST_MAP
        )
        mark_graded[arm] = arm_graded
        arms_out[arm] = _summarize_arm(
            facts, arm_raw, arm_graded, group, lines, is_robert=False
        )
    robert_out: dict[str, dict[str, Any]] = {}
    for arm, group, lines in ROBERT_ARMS:
        arm_raw, arm_graded = _load_arm_data(
            out_dir, facts, cache, arm, group, lines, ROBERT_LIST_MAP
        )
        robert_out[arm] = _summarize_arm(
            facts, arm_raw, arm_graded, group, lines, is_robert=True
        )
    claims_out = _build_claims(facts, mark_graded)
    return {"claims": claims_out, "arms": arms_out, "robert": robert_out}


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        raise SystemExit("Usage: python -m second.owners DATA OUT TARGET.json")
    data_dir, out_dir, target_path = Path(args[0]), Path(args[1]), Path(args[2])
    report = evaluate(data_dir, out_dir)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(report, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
    with target_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)


if __name__ == "__main__":
    main()
