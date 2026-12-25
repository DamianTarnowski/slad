"""E31. Independent calculation by Gemini 4 Neon XHigh from the card and the file layout.

    python -m second.quotation DATA RAW second.json
    python -m second.compare_descriptions first.json second.json

The lead checks the machine comparison, input records and blind audit separately.
"""
from __future__ import annotations

import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from second.descriptions import grade, plain

LINES_MAIN = tuple(range(1, 13))
LINES_CONTROL = (1, 5, 9)

ARMS: dict[str, tuple[str, tuple[int, ...]]] = {
    "owner": ("C", LINES_MAIN),
    "across": ("C", LINES_MAIN),
    "match": ("C", LINES_MAIN),
    "base": ("C", LINES_CONTROL),
    "text": ("C", LINES_CONTROL),
    "owner-A": ("A", LINES_CONTROL),
    "across-A": ("A", LINES_CONTROL),
    "changing": ("D", LINES_CONTROL),
}

TASKS = ("letter", "capitals", "gap")
CASES = ("U1", "M1", "U2", "M2")
ROUTES = ("Q", "R", "E")
TARGET_IS_X = {"U1": True, "M1": False, "U2": False, "M2": True}
LITERAL_LISTS = ("new-own", "mark")
LITERAL_TARGET_IS_X = {"new-own": True, "mark": False}
ALL_LISTS = (
    *LITERAL_LISTS,
    *(f"{route}-{case}" for route in (*ROUTES, "Name") for case in CASES),
)

B_WEIGHTS = (("U1", 1), ("M1", -1), ("U2", -1), ("M2", 1))
COMPONENT_SPECS = (
    ("first", (("U1", 1), ("M1", -1))),
    ("second", (("M2", 1), ("U2", -1))),
    ("user", (("U1", 1), ("U2", -1))),
    ("Mark", (("M2", 1), ("M1", -1))),
)
PAIR_CASES = (
    ("first", ("U1", "M1")),
    ("second", ("U2", "M2")),
    ("user", ("U1", "U2")),
    ("Mark", ("M1", "M2")),
)
OMIT_TASKS = (
    ("no-letter", ("capitals", "gap")),
    ("no-capitals", ("letter", "gap")),
    ("no-gap", ("letter", "capitals")),
)

CRIT_99_12 = 3.10580651650
CRIT_95 = {12: 2.20098516008, 3: 4.30265272975}
BOUNDARY_EPS = 1e-9
VALID_GRADES = frozenset(("exact", "forgiven", "wrong"))
WORD_RE = re.compile(r"[a-z0-9]+")


def _words(text: str) -> list[str]:
    return WORD_RE.findall(plain(text).lower())


def _is_tie(old: str, new: str) -> bool:
    return plain(old)[0].lower() == plain(new)[0].lower()


def _clean_float(x: float) -> float:
    return 0.0 if x == 0.0 else x


def verdict(number: str, low: float, high: float) -> str:
    if not isinstance(number, str) or number not in {"1", "2", "3", "4", "5"}:
        raise ValueError(f"Invalid claim number: {number!r}")
    if isinstance(low, bool) or isinstance(high, bool):
        raise TypeError("Interval endpoints must be real numbers")
    lo = float(low)
    hi = float(high)
    if not (math.isfinite(lo) and math.isfinite(hi)):
        raise ValueError(f"Non-finite interval: ({low}, {high})")
    if lo > hi:
        raise ValueError(f"Interval low > high: ({low}, {high})")

    if lo > BOUNDARY_EPS:
        direction = "MORE"
    elif hi < -BOUNDARY_EPS:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    if number != "3":
        return direction

    margin = -0.10
    if lo > margin + BOUNDARY_EPS:
        size = "LOSS OF TEN POINTS OR MORE EXCLUDED"
    elif hi < margin - BOUNDARY_EPS:
        size = "MORE THAN TEN POINTS LOST"
    else:
        size = "SIZE NOT SETTLED"
    return f"{direction}, {size}"


def _series(values: list[Fraction], crit: float) -> dict[str, Any]:
    n = len(values)
    if n < 2:
        raise ValueError(f"Need at least 2 lines for interval, got {n}")
    mean_frac = sum(values, Fraction(0)) / n
    var_frac = sum((v - mean_frac) ** 2 for v in values) / (n - 1)
    mean = float(mean_frac)
    half = crit * math.sqrt(float(var_frac)) / math.sqrt(n)
    return {
        "lines": [_clean_float(float(v)) for v in values],
        "mean": _clean_float(mean),
        "low": _clean_float(mean - half),
        "high": _clean_float(mean + half),
    }


def _claim_series(number: str, values: list[Fraction]) -> dict[str, Any]:
    out = _series(values, CRIT_99_12)
    out["verdict"] = verdict(number, out["low"], out["high"])
    return out


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing required file: {path}")
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for idx, raw_line in enumerate(fh, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                raise ValueError(f"{path}:{idx}: empty line")
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{idx}: expected JSON object")
            rows.append(obj)
    return rows


def _load_facts(data_dir: Path) -> dict[int, dict[str, list[dict[str, Any]]]]:
    by_line: dict[int, dict[str, list[dict[str, Any]]]] = {}
    for line in LINES_MAIN:
        path = data_dir / f"line-{line:03d}" / "facts.jsonl"
        rows = _read_jsonl(path)
        if len(rows) != 96:
            raise ValueError(f"{path}: expected 96 facts, got {len(rows)}")
        groups: dict[str, list[dict[str, Any]]] = {g: [] for g in ("A", "B", "C", "D")}
        seen_slots: set[str] = set()
        family_groups: dict[Any, set[str]] = {}
        for idx, row in enumerate(rows, 1):
            slot = row.get("slot")
            group = row.get("group")
            family = row.get("family")
            old = row.get("old")
            new = row.get("new")
            scramble = row.get("scramble")
            if not isinstance(slot, str) or not slot:
                raise ValueError(f"{path}:{idx}: invalid slot {slot!r}")
            if slot in seen_slots:
                raise ValueError(f"{path}:{idx}: duplicate slot {slot!r}")
            seen_slots.add(slot)
            if not isinstance(group, str) or group not in groups:
                raise ValueError(f"{path}:{idx}: invalid group {group!r}")
            if isinstance(family, bool) or not isinstance(family, (str, int)) or family == "":
                raise ValueError(f"{path}:{idx}: invalid family {family!r}")
            if not isinstance(old, str) or not old or not plain(old) or not _words(old):
                raise ValueError(f"{path}:{idx}: invalid old name {old!r}")
            if not isinstance(new, str) or not new or not plain(new) or not _words(new):
                raise ValueError(f"{path}:{idx}: invalid new name {new!r}")
            if not isinstance(scramble, list):
                raise ValueError(f"{path}:{idx}: invalid scramble")
            fg = family_groups.setdefault(family, set())
            if group in fg:
                raise ValueError(f"{path}:{idx}: duplicate group {group!r} in family {family!r}")
            fg.add(group)
            groups[group].append(
                {
                    "slot": slot,
                    "old": old,
                    "new": new,
                    "tie": _is_tie(old, new),
                    "old_words": _words(old),
                    "new_words": _words(new),
                }
            )
        if len(family_groups) != 24 or any(len(gs) != 4 for gs in family_groups.values()):
            raise ValueError(f"{path}: expected 24 families with A/B/C/D each")
        by_line[line] = groups
    return by_line


def _load_list(
    path: Path, list_name: str, facts: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    rows = _read_jsonl(path)
    if list_name.startswith("Name-"):
        expected_ids = [f"{list_name}/name/{f['slot']}" for f in facts]
    else:
        expected_ids = [
            f"{list_name}/{task}/{f['slot']}" for f in facts for task in TASKS
        ]
    if len(rows) != len(expected_ids):
        raise ValueError(f"{path}: expected {len(expected_ids)} records, got {len(rows)}")
    for idx, (row, exp_id) in enumerate(zip(rows, expected_ids), 1):
        rid = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if not isinstance(rid, str) or rid != exp_id:
            raise ValueError(f"{path}:{idx}: expected id {exp_id!r}, got {rid!r}")
        if not isinstance(text, str):
            raise ValueError(f"{path}:{idx}: text must be str")
        if type(tokens) is not int or not (0 <= tokens <= 64):
            raise ValueError(f"{path}:{idx}: tokens must be int in 0..64, got {tokens!r}")
    return rows


def _load_arm(
    raw_dir: Path,
    arm: str,
    group: str,
    lines: tuple[int, ...],
    facts_by_line: dict[int, dict[str, list[dict[str, Any]]]],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, int]]]:
    arm_lines: list[dict[str, Any]] = []
    lengths: dict[str, dict[str, int]] = {
        lname: {"empty": 0, "cut": 0} for lname in ALL_LISTS
    }
    for line in lines:
        facts = facts_by_line[line][group]
        line_dir = raw_dir / "3B" / arm / f"line-{line:03d}"
        task_grades: dict[str, dict[str, list[tuple[str, str]]]] = {}
        name_grades: dict[str, list[tuple[bool, bool]]] = {}
        for lname in ALL_LISTS:
            rows = _load_list(line_dir / f"{lname}.jsonl", lname, facts)
            len_entry = lengths[lname]
            for row in rows:
                if row["text"] == "":
                    len_entry["empty"] += 1
                if row["tokens"] == 64:
                    len_entry["cut"] += 1
            if lname.startswith("Name-"):
                case = lname.split("-", 1)[1]
                pairs: list[tuple[bool, bool]] = []
                for row, f in zip(rows, facts):
                    rw = _words(row["text"])
                    pairs.append((rw == f["new_words"], rw == f["old_words"]))
                name_grades[case] = pairs
            else:
                by_task: dict[str, list[tuple[str, str]]] = {t: [] for t in TASKS}
                for fi, f in enumerate(facts):
                    for ti, task in enumerate(TASKS):
                        row = rows[fi * len(TASKS) + ti]
                        gx = grade(row["text"], f["new"], task)
                        gs = grade(row["text"], f["old"], task)
                        if gx not in VALID_GRADES or gs not in VALID_GRADES:
                            raise ValueError(
                                f"Unexpected grade for {arm} line-{line:03d} {row['id']}: {gx!r}, {gs!r}"
                            )
                        eligible = task != "letter" or not f["tie"]
                        if eligible and gx != "wrong" and gs != "wrong":
                            raise ValueError(
                                f"Reply fits both S and X: {arm} line-{line:03d} {row['id']} ({gs!r}, {gx!r})"
                            )
                        by_task[task].append((gx, gs))
                task_grades[lname] = by_task
        arm_lines.append(
            {
                "line": line,
                "ties": [f["tie"] for f in facts],
                "task_grades": task_grades,
                "name_grades": name_grades,
            }
        )
    return arm_lines, lengths


def _eligible_indices(
    ties: list[bool], task: str, include_ties: bool = False
) -> list[int]:
    if task == "letter" and not include_ties:
        return [i for i, is_tie in enumerate(ties) if not is_tie]
    return list(range(len(ties)))


def _passes(gx: str, gs: str, expect_x: bool, mode: str) -> bool:
    g = gx if expect_x else gs
    if mode == "strict":
        return g == "exact"
    if mode == "lenient":
        return g != "wrong"
    if mode == "primary":
        return g == "exact" if expect_x else g != "wrong"
    raise ValueError(f"Unknown mode: {mode!r}")


def _z_value(gx: str, gs: str, strict: bool = False) -> int:
    if strict:
        hit_x = gx == "exact"
        hit_s = gs == "exact"
    else:
        hit_x = gx != "wrong"
        hit_s = gs != "wrong"
    if hit_x and hit_s:
        raise ValueError("Eligible reply fits both S and X")
    return 1 if hit_x else (-1 if hit_s else 0)


def _route_spec(route: str, reverse: bool = False) -> tuple[tuple[str, bool], ...]:
    if route == "Literal":
        return tuple(
            (name, (not is_x if reverse else is_x))
            for name, is_x in LITERAL_TARGET_IS_X.items()
        )
    return tuple(
        (f"{route}-{c}", (not TARGET_IS_X[c] if reverse else TARGET_IS_X[c]))
        for c in CASES
    )


def _task_counts(
    ld: dict[str, Any],
    spec: tuple[tuple[str, bool], ...],
    task: str,
    mode: str = "primary",
    include_ties: bool = False,
) -> tuple[int, int]:
    idxs = _eligible_indices(ld["ties"], task, include_ties=include_ties)
    if not idxs:
        raise ValueError(f"No eligible targets for task {task!r}")
    tg = ld["task_grades"]
    right = sum(
        1
        for i in idxs
        if all(_passes(*tg[lname][task][i], expect_x, mode) for lname, expect_x in spec)
    )
    return right, len(idxs)


def _line_task_rate(
    ld: dict[str, Any],
    spec: tuple[tuple[str, bool], ...],
    tasks: tuple[str, ...] = TASKS,
    mode: str = "primary",
    include_ties: bool = False,
) -> Fraction:
    fracs = []
    for task in tasks:
        right, denom = _task_counts(ld, spec, task, mode=mode, include_ties=include_ties)
        fracs.append(Fraction(right, denom))
    return sum(fracs, Fraction(0)) / len(tasks)


def _line_name_rate(
    ld: dict[str, Any], spec: tuple[tuple[str, bool], ...]
) -> Fraction:
    ng = ld["name_grades"]
    n = len(ld["ties"])
    right = sum(
        1
        for i in range(n)
        if all((ng[case][i][0] if expect_x else ng[case][i][1]) for case, expect_x in spec)
    )
    return Fraction(right, n)


def _line_z_contrast(
    ld: dict[str, Any],
    route: str,
    weights: tuple[tuple[str, int], ...],
    divisor: int,
    tasks: tuple[str, ...] = TASKS,
    strict: bool = False,
) -> Fraction:
    tg = ld["task_grades"]
    fracs = []
    for task in tasks:
        idxs = _eligible_indices(ld["ties"], task, include_ties=False)
        if not idxs:
            raise ValueError(f"No eligible targets for task {task!r}")
        total = 0
        for i in idxs:
            for case, w in weights:
                total += w * _z_value(*tg[f"{route}-{case}"][task][i], strict=strict)
        fracs.append(Fraction(total, divisor * len(idxs)))
    return sum(fracs, Fraction(0)) / len(tasks)


def _arm_choices(arm_lines: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, int]]]:
    out: dict[str, dict[str, dict[str, int]]] = {}
    for route in ROUTES:
        out[route] = {}
        for case in CASES:
            lname = f"{route}-{case}"
            x_cnt = s_cnt = none_cnt = px_cnt = ps_cnt = 0
            for ld in arm_lines:
                tg = ld["task_grades"][lname]
                for task in TASKS:
                    for i in _eligible_indices(ld["ties"], task, include_ties=False):
                        gx, gs = tg[task][i]
                        if gx != "wrong" and gs != "wrong":
                            raise ValueError("Eligible reply fits both S and X")
                        if gx != "wrong":
                            x_cnt += 1
                            if gx == "forgiven":
                                px_cnt += 1
                        elif gs != "wrong":
                            s_cnt += 1
                            if gs == "forgiven":
                                ps_cnt += 1
                        else:
                            none_cnt += 1
            out[route][case] = {
                "X": x_cnt,
                "S": s_cnt,
                "none": none_cnt,
                "prefix-X": px_cnt,
                "prefix-S": ps_cnt,
            }
    return out


def _evaluate_arm(
    arm_lines: list[dict[str, Any]], lengths: dict[str, dict[str, int]]
) -> dict[str, Any]:
    crit = CRIT_95[len(arm_lines)]
    name_full = tuple((c, TARGET_IS_X[c]) for c in CASES)
    name_rev = tuple((c, not TARGET_IS_X[c]) for c in CASES)

    scores: dict[str, Any] = {}
    for route in (*ROUTES, "Literal"):
        spec = _route_spec(route)
        scores[route] = _series([_line_task_rate(ld, spec) for ld in arm_lines], crit)
    scores["Name"] = _series([_line_name_rate(ld, name_full) for ld in arm_lines], crit)
    for route in (*ROUTES, "Literal"):
        spec = _route_spec(route, reverse=True)
        scores[f"{route}-reverse"] = _series(
            [_line_task_rate(ld, spec) for ld in arm_lines], crit
        )
    scores["Name-reverse"] = _series(
        [_line_name_rate(ld, name_rev) for ld in arm_lines], crit
    )
    for route in (*ROUTES, "Literal"):
        spec = _route_spec(route)
        scores[f"{route}-strict"] = _series(
            [_line_task_rate(ld, spec, mode="strict") for ld in arm_lines], crit
        )
    for route in ROUTES:
        scores[f"B-{route}"] = _series(
            [_line_z_contrast(ld, route, B_WEIGHTS, 4) for ld in arm_lines], crit
        )

    parts: dict[str, Any] = {}
    for route in ROUTES:
        rpart: dict[str, Any] = {}
        for c in CASES:
            spec = ((f"{route}-{c}", TARGET_IS_X[c]),)
            rpart[c] = _series([_line_task_rate(ld, spec) for ld in arm_lines], crit)
        for label, pair in PAIR_CASES:
            spec = tuple((f"{route}-{c}", TARGET_IS_X[c]) for c in pair)
            rpart[label] = _series([_line_task_rate(ld, spec) for ld in arm_lines], crit)
        parts[route] = rpart
    name_parts: dict[str, Any] = {}
    for c in CASES:
        name_parts[c] = _series(
            [_line_name_rate(ld, ((c, TARGET_IS_X[c]),)) for ld in arm_lines], crit
        )
    for label, pair in PAIR_CASES:
        spec = tuple((c, TARGET_IS_X[c]) for c in pair)
        name_parts[label] = _series([_line_name_rate(ld, spec) for ld in arm_lines], crit)
    parts["Name"] = name_parts
    parts["Literal"] = {
        lname: _series(
            [
                _line_task_rate(ld, ((lname, LITERAL_TARGET_IS_X[lname]),))
                for ld in arm_lines
            ],
            crit,
        )
        for lname in LITERAL_LISTS
    }

    by_task: dict[str, Any] = {}
    for route in (*ROUTES, "Literal"):
        spec = _route_spec(route)
        rtasks: dict[str, Any] = {}
        for task in TASKS:
            vals: list[Fraction] = []
            total_right = 0
            total_n = 0
            for ld in arm_lines:
                right, denom = _task_counts(ld, spec, task)
                vals.append(Fraction(right, denom))
                total_right += right
                total_n += denom
            rtasks[task] = {
                "pair": _series(vals, crit),
                "n": total_n,
                "right": total_right,
            }
        by_task[route] = rtasks

    components: dict[str, Any] = {
        route: {
            label: _series(
                [_line_z_contrast(ld, route, weights, 2) for ld in arm_lines], crit
            )
            for label, weights in COMPONENT_SPECS
        }
        for route in ROUTES
    }

    return {
        "scores": scores,
        "parts": parts,
        "by-task": by_task,
        "choices": _arm_choices(arm_lines),
        "lengths": lengths,
        "components": components,
    }


def _evaluate_claims(
    owner_lines: list[dict[str, Any]], across_lines: list[dict[str, Any]]
) -> dict[str, dict[str, Any]]:
    def rate_vals(
        arm_lines: list[dict[str, Any]],
        route: str,
        tasks: tuple[str, ...] = TASKS,
        mode: str = "primary",
        include_ties: bool = False,
    ) -> list[Fraction]:
        spec = _route_spec(route)
        return [
            _line_task_rate(ld, spec, tasks=tasks, mode=mode, include_ties=include_ties)
            for ld in arm_lines
        ]

    def b_vals(
        arm_lines: list[dict[str, Any]],
        route: str,
        tasks: tuple[str, ...] = TASKS,
        strict: bool = False,
    ) -> list[Fraction]:
        return [
            _line_z_contrast(ld, route, B_WEIGHTS, 4, tasks=tasks, strict=strict)
            for ld in arm_lines
        ]

    def diff(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
        return [x - y for x, y in zip(a, b)]

    c1: dict[str, Any] = {
        "main": _claim_series("1", diff(rate_vals(owner_lines, "Q"), rate_vals(across_lines, "Q"))),
        "strict": _claim_series(
            "1",
            diff(
                rate_vals(owner_lines, "Q", mode="strict"),
                rate_vals(across_lines, "Q", mode="strict"),
            ),
        ),
        **{
            label: _claim_series(
                "1",
                diff(
                    rate_vals(owner_lines, "Q", tasks=ts),
                    rate_vals(across_lines, "Q", tasks=ts),
                ),
            )
            for label, ts in OMIT_TASKS
        },
        "lenient": _claim_series(
            "1",
            diff(
                rate_vals(owner_lines, "Q", mode="lenient"),
                rate_vals(across_lines, "Q", mode="lenient"),
            ),
        ),
        "all": _claim_series(
            "1",
            diff(
                rate_vals(owner_lines, "Q", include_ties=True),
                rate_vals(across_lines, "Q", include_ties=True),
            ),
        ),
        "R": _claim_series("1", diff(rate_vals(owner_lines, "R"), rate_vals(across_lines, "R"))),
    }

    c2: dict[str, Any] = {
        "main": _claim_series("2", diff(rate_vals(owner_lines, "E"), rate_vals(across_lines, "E"))),
        "strict": _claim_series(
            "2",
            diff(
                rate_vals(owner_lines, "E", mode="strict"),
                rate_vals(across_lines, "E", mode="strict"),
            ),
        ),
        **{
            label: _claim_series(
                "2",
                diff(
                    rate_vals(owner_lines, "E", tasks=ts),
                    rate_vals(across_lines, "E", tasks=ts),
                ),
            )
            for label, ts in OMIT_TASKS
        },
        "lenient": _claim_series(
            "2",
            diff(
                rate_vals(owner_lines, "E", mode="lenient"),
                rate_vals(across_lines, "E", mode="lenient"),
            ),
        ),
        "all": _claim_series(
            "2",
            diff(
                rate_vals(owner_lines, "E", include_ties=True),
                rate_vals(across_lines, "E", include_ties=True),
            ),
        ),
    }

    c3: dict[str, Any] = {
        "main": _claim_series("3", diff(rate_vals(owner_lines, "Q"), rate_vals(owner_lines, "E"))),
        "strict": _claim_series(
            "3",
            diff(
                rate_vals(owner_lines, "Q", mode="strict"),
                rate_vals(owner_lines, "E", mode="strict"),
            ),
        ),
        **{
            label: _claim_series(
                "3",
                diff(
                    rate_vals(owner_lines, "Q", tasks=ts),
                    rate_vals(owner_lines, "E", tasks=ts),
                ),
            )
            for label, ts in OMIT_TASKS
        },
        "lenient": _claim_series(
            "3",
            diff(
                rate_vals(owner_lines, "Q", mode="lenient"),
                rate_vals(owner_lines, "E", mode="lenient"),
            ),
        ),
        "all": _claim_series(
            "3",
            diff(
                rate_vals(owner_lines, "Q", include_ties=True),
                rate_vals(owner_lines, "E", include_ties=True),
            ),
        ),
        "R": _claim_series("3", diff(rate_vals(owner_lines, "R"), rate_vals(owner_lines, "E"))),
    }

    c4: dict[str, Any] = {
        "main": _claim_series("4", b_vals(owner_lines, "Q")),
        "strict": _claim_series("4", b_vals(owner_lines, "Q", strict=True)),
        **{
            label: _claim_series("4", b_vals(owner_lines, "Q", tasks=ts))
            for label, ts in OMIT_TASKS
        },
        "R": _claim_series("4", b_vals(owner_lines, "R")),
    }

    c5: dict[str, Any] = {
        "main": _claim_series("5", diff(b_vals(owner_lines, "Q"), b_vals(across_lines, "Q"))),
        "strict": _claim_series(
            "5",
            diff(
                b_vals(owner_lines, "Q", strict=True),
                b_vals(across_lines, "Q", strict=True),
            ),
        ),
        **{
            label: _claim_series(
                "5",
                diff(
                    b_vals(owner_lines, "Q", tasks=ts),
                    b_vals(across_lines, "Q", tasks=ts),
                ),
            )
            for label, ts in OMIT_TASKS
        },
        "R": _claim_series("5", diff(b_vals(owner_lines, "R"), b_vals(across_lines, "R"))),
    }

    return {"1": c1, "2": c2, "3": c3, "4": c4, "5": c5}


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_dir = Path(data)
    raw_dir = Path(raw)
    facts_by_line = _load_facts(data_dir)
    loaded: dict[str, tuple[list[dict[str, Any]], dict[str, dict[str, int]]]] = {}
    for arm, (group, lines) in ARMS.items():
        loaded[arm] = _load_arm(raw_dir, arm, group, lines, facts_by_line)
    claims = _evaluate_claims(loaded["owner"][0], loaded["across"][0])
    arms = {
        arm: _evaluate_arm(arm_lines, lengths)
        for arm, (arm_lines, lengths) in loaded.items()
    }
    return {"claims": claims, "arms": arms}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        raise SystemExit("Usage: python -m second.quotation DATA RAW RESULT.json")
    result = evaluate(Path(args[0]), Path(args[1]))
    payload = json.dumps(result, indent=1, allow_nan=False) + "\n"
    out_path = Path(args[2])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
