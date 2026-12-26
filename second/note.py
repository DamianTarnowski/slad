"""Independent E32 evaluation by Gemini 4 Neon XHigh, based on the design and output schema.

See reviews/2026-12-26-gemini-e32-second.md for the lead's input and output checks.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

from second.descriptions import grade, plain

T99_12 = 3.10580651650
T95_12 = 2.20098516008
T95_3 = 4.30265272975
BOUNDARY_EPS = 1e-9
CLAIM5_BOUNDARY = -0.10
FLOOR_LIMIT = 0.10

MAIN_LINES = tuple(range(1, 13))
CONTROL_LINES = (1, 5, 9)
ALL_LINES = MAIN_LINES

ARM_SPECS: dict[str, tuple[str, tuple[int, ...]]] = {
    "owner": ("C", MAIN_LINES),
    "across": ("C", MAIN_LINES),
    "match": ("C", MAIN_LINES),
    "base": ("C", CONTROL_LINES),
    "text": ("C", CONTROL_LINES),
    "owner-A": ("A", CONTROL_LINES),
    "across-A": ("A", CONTROL_LINES),
    "changing": ("D", CONTROL_LINES),
}

VERSIONS = ("Q", "A1", "A2", "P1", "P2")
CASES = ("U1", "M1", "U2", "M2")
LISTS = tuple(f"{version}-{case}" for version in VERSIONS for case in CASES)
TASKS = ("letter", "capitals", "gap")
X_CASES = frozenset(("U1", "M2"))
VALID_GRADES = frozenset(("wrong", "exact", "forgiven"))
VALID_GROUPS = frozenset(("A", "B", "C", "D"))

BINARY_SCORES: dict[str, tuple[tuple[str, str], ...]] = {
    "Q": tuple(("Q", c) for c in CASES),
    "A1": tuple(("A1", c) for c in CASES),
    "A2": tuple(("A2", c) for c in CASES),
    "P1": tuple(("P1", c) for c in CASES),
    "P2": tuple(("P2", c) for c in CASES),
    "A": tuple((v, c) for v in ("A1", "A2") for c in CASES),
    "P": tuple((v, c) for v in ("P1", "P2") for c in CASES),
    "A-X": tuple((v, c) for v in ("A1", "A2") for c in ("U1", "M2")),
    "A-S": tuple((v, c) for v in ("A1", "A2") for c in ("M1", "U2")),
    "P-X": tuple((v, c) for v in ("P1", "P2") for c in ("U1", "M2")),
    "P-S": tuple((v, c) for v in ("P1", "P2") for c in ("M1", "U2")),
    "A-first": tuple((v, c) for v in ("A1", "A2") for c in ("U1", "M1")),
    "A-second": tuple((v, c) for v in ("A1", "A2") for c in ("U2", "M2")),
    "P-first": tuple((v, c) for v in ("P1", "P2") for c in ("U1", "M1")),
    "P-second": tuple((v, c) for v in ("P1", "P2") for c in ("U2", "M2")),
    "Q-X": (("Q", "U1"), ("Q", "M2")),
    "Q-S": (("Q", "M1"), ("Q", "U2")),
    "Q-first": (("Q", "U1"), ("Q", "M1")),
    "Q-second": (("Q", "U2"), ("Q", "M2")),
    "A1-X": (("A1", "U1"), ("A1", "M2")),
    "A2-X": (("A2", "U1"), ("A2", "M2")),
}

AVG_SCORES: dict[str, tuple[str, str]] = {
    "AvgA": ("A1", "A2"),
    "AvgP": ("P1", "P2"),
    "AvgA-X": ("A1-X", "A2-X"),
}

PRIMARY_SCORES = (
    "Q",
    "A1",
    "A2",
    "P1",
    "P2",
    "A",
    "P",
    "A-X",
    "A-S",
    "P-X",
    "P-S",
    "A-first",
    "A-second",
    "P-first",
    "P-second",
    "Q-X",
    "Q-S",
    "Q-first",
    "Q-second",
    "AvgA",
    "AvgP",
    "A1-X",
    "A2-X",
    "AvgA-X",
)

SENSITIVITY_BASE_SCORES = (
    "Q",
    "A",
    "P",
    "Q-X",
    "Q-S",
    "A-X",
    "A-S",
    "P-X",
    "P-S",
)

ALL_SCORE_NAMES = PRIMARY_SCORES + tuple(
    f"{base}-{rule}"
    for rule in ("strict", "lenient", "extract")
    for base in SENSITIVITY_BASE_SCORES
)

BY_TASK_SCORES = ("Q", "A1", "A2", "P1", "P2", "A", "P")

RECOUNTS = (
    "main",
    "no-letter",
    "no-capitals",
    "no-gap",
    "strict",
    "lenient",
    "all",
    "extract",
)

CLAIM_SPECS: dict[str, tuple[tuple[str, str], tuple[str, str]]] = {
    "1": (("owner", "A"), ("owner", "P")),
    "2": (("owner", "A"), ("owner", "Q")),
    "3": (("owner", "A"), ("across", "A")),
    "4": (("owner", "A-S"), ("owner", "P-S")),
    "5": (("owner", "A-X"), ("owner", "Q-X")),
}

CLAIM_RECOUNT_SCORES = ("A", "P", "Q", "A-S", "P-S", "A-X", "Q-X")


@dataclass(frozen=True)
class Fact:
    slot: str
    old: str
    new: str
    tied_initial: bool


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_real(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _read_jsonl(path: Path, expected_count: int) -> list[dict[str, Any]]:
    if not path.is_file():
        raise ValueError(f"Missing required file: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != expected_count:
        raise ValueError(f"{path}: expected {expected_count} rows, got {len(lines)}")
    rows: list[dict[str, Any]] = []
    for idx, line in enumerate(lines, start=1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{idx}: invalid JSON") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{idx}: expected JSON object")
        rows.append(obj)
    return rows


def _extract_old_new(row: dict[str, Any], path: Path, idx: int) -> tuple[str, str]:
    if "old" in row and "new" in row:
        old_val, new_val = row["old"], row["new"]
    else:
        raise ValueError(f"{path}:{idx}: missing old/new name fields")
    if not isinstance(old_val, str) or not isinstance(new_val, str):
        raise ValueError(f"{path}:{idx}: old/new names must be strings")
    return old_val, new_val


def _initial(name: str, path: Path, idx: int) -> str:
    norm = plain(name).strip().lower()
    if not norm:
        raise ValueError(f"{path}:{idx}: empty normalized name {name!r}")
    return norm[0]


def _load_facts(data_dir: Path) -> dict[int, dict[str, list[Fact]]]:
    by_line: dict[int, dict[str, list[Fact]]] = {}
    for line in ALL_LINES:
        path = data_dir / f"line-{line:03d}" / "facts.jsonl"
        rows = _read_jsonl(path, 96)
        grouped: dict[str, list[Fact]] = {g: [] for g in ("A", "B", "C", "D")}
        for idx, row in enumerate(rows, start=1):
            slot = row.get("slot")
            group = row.get("group")
            if not isinstance(slot, str) or not slot:
                raise ValueError(f"{path}:{idx}: invalid slot {slot!r}")
            if not isinstance(group, str) or group not in VALID_GROUPS:
                raise ValueError(f"{path}:{idx}: invalid group {group!r}")
            if not isinstance(row.get("family"), str):
                raise ValueError(f"{path}:{idx}: family must be a string")
            old_val, new_val = _extract_old_new(row, path, idx)
            tied = _initial(old_val, path, idx) == _initial(new_val, path, idx)
            grouped[group].append(
                Fact(slot=slot, old=old_val, new=new_val, tied_initial=tied)
            )
        for group in ("A", "C", "D"):
            facts = grouped[group]
            if len(facts) != 24:
                raise ValueError(
                    f"{path}: group {group} has {len(facts)} facts, expected 24"
                )
            if len({f.slot for f in facts}) != 24:
                raise ValueError(f"{path}: duplicate slot in group {group}")
        by_line[line] = grouped
    return by_line


def _grade_checked(text: str, name: str, task: str) -> str:
    result = grade(text, name, task)
    if result not in VALID_GRADES:
        raise ValueError(
            f"Unexpected grade {result!r} for task={task!r}, name={name!r}"
        )
    return result


def _extract_text(text: str) -> str:
    normalized = plain(text)
    if ":" in normalized:
        return normalized.split(":", 1)[1]
    return normalized


def _series(values: list[float], t_crit: float) -> dict[str, Any]:
    n = len(values)
    if n < 2:
        raise ValueError(f"Need at least 2 observations for a series, got {n}")
    cleaned = [float(v) for v in values]
    if not all(math.isfinite(v) for v in cleaned):
        raise ValueError(f"Non-finite values in series: {cleaned!r}")
    if all(v == cleaned[0] for v in cleaned):
        mean = cleaned[0]
        low = mean
        high = mean
    else:
        mean = math.fsum(cleaned) / n
        var = math.fsum((v - mean) ** 2 for v in cleaned) / (n - 1)
        half = t_crit * math.sqrt(var) / math.sqrt(n)
        low = mean - half
        high = mean + half
    if not (math.isfinite(mean) and math.isfinite(low) and math.isfinite(high)):
        raise ValueError("Non-finite summary statistics")
    return {
        "lines": cleaned,
        "mean": mean,
        "low": low,
        "high": high,
    }


def verdict(number: str, low: float, high: float) -> str:
    if not isinstance(number, str) or number not in CLAIM_SPECS:
        raise ValueError(f"Claim number must be one of '1'..'5', got {number!r}")
    if not (_is_real(low) and _is_real(high)):
        raise ValueError(
            f"Interval bounds must be real numbers, got low={low!r}, high={high!r}"
        )
    low_f = float(low)
    high_f = float(high)
    if not (math.isfinite(low_f) and math.isfinite(high_f)) or low_f > high_f:
        raise ValueError(f"Invalid interval [{low_f!r}, {high_f!r}]")

    if low_f > BOUNDARY_EPS:
        direction = "MORE"
    elif high_f < -BOUNDARY_EPS:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    if number != "5":
        return direction

    if low_f > CLAIM5_BOUNDARY + BOUNDARY_EPS:
        size = "LOSS OF TEN POINTS OR MORE EXCLUDED"
    elif high_f < CLAIM5_BOUNDARY - BOUNDARY_EPS:
        size = "MORE THAN TEN POINTS LOST"
    else:
        size = "SIZE NOT SETTLED"
    return f"{direction}, {size}"


def _task_count(
    rule_ok: dict[tuple[str, str], dict[str, list[bool]]],
    reqs: tuple[tuple[str, str], ...],
    task: str,
    idxs: list[int],
) -> int:
    return sum(1 for i in idxs if all(rule_ok[vc][task][i] for vc in reqs))


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_dir = Path(data)
    raw_dir = Path(raw)
    facts_by_line = _load_facts(data_dir)

    arms_out: dict[str, dict[str, Any]] = {}
    recount_scores: dict[str, dict[str, dict[str, list[float]]]] = {
        arm: {
            recount: {score_name: [] for score_name in CLAIM_RECOUNT_SCORES}
            for recount in RECOUNTS
        }
        for arm in ("owner", "across")
    }
    err_lines: dict[str, list[float]] = {
        f"{version}-{suffix}": []
        for version in ("Q", "P1", "P2")
        for suffix in ("M2-S", "U2-X")
    }

    for arm, (group, lines) in ARM_SPECS.items():
        t_crit = T95_12 if len(lines) == 12 else T95_3
        choices = {
            lst: {"X": 0, "S": 0, "none": 0, "prefix-X": 0, "prefix-S": 0}
            for lst in LISTS
        }
        orders = {
            pair: {"both": 0, "first": 0, "second": 0, "neither": 0}
            for pair in ("A", "P")
        }
        lengths = {lst: {"empty": 0, "cut": 0} for lst in LISTS}
        by_task_right = {s: {t: 0 for t in TASKS} for s in BY_TASK_SCORES}
        by_task_n = {s: {t: 0 for t in TASKS} for s in BY_TASK_SCORES}
        by_task_rates: dict[str, dict[str, list[float]]] = {
            s: {t: [] for t in TASKS} for s in BY_TASK_SCORES
        }
        score_lines: dict[str, list[float]] = {name: [] for name in ALL_SCORE_NAMES}

        for line in lines:
            facts = facts_by_line[line][group]
            n_facts = len(facts)
            elig_idxs: dict[str, list[int]] = {
                task: [
                    i
                    for i, fact in enumerate(facts)
                    if not (task == "letter" and fact.tied_initial)
                ]
                for task in TASKS
            }
            for task, idxs in elig_idxs.items():
                if not idxs:
                    raise ValueError(
                        f"No eligible facts for arm={arm}, line={line}, task={task}"
                    )
            all_idxs = list(range(n_facts))

            ok: dict[str, dict[tuple[str, str], dict[str, list[bool]]]] = {
                rule: {
                    (v, c): {t: [False] * n_facts for t in TASKS}
                    for v in VERSIONS
                    for c in CASES
                }
                for rule in ("primary", "strict", "lenient", "extract")
            }
            fit_s: dict[tuple[str, str], list[bool]] = {
                (v, t): [False] * n_facts
                for v in ("Q", "P1", "P2")
                for t in TASKS
            }
            fit_x: dict[tuple[str, str], list[bool]] = {
                (v, t): [False] * n_facts
                for v in ("Q", "P1", "P2")
                for t in TASKS
            }

            line_dir = raw_dir / "3B" / arm / f"line-{line:03d}"
            for version in VERSIONS:
                for case in CASES:
                    list_name = f"{version}-{case}"
                    path = line_dir / f"{list_name}.jsonl"
                    rows = _read_jsonl(path, n_facts * len(TASKS))
                    target_is_x = case in X_CASES
                    list_choices = choices[list_name]
                    list_lengths = lengths[list_name]
                    vc = (version, case)

                    for fact_idx, fact in enumerate(facts):
                        for task_idx, task in enumerate(TASKS):
                            row_pos = fact_idx * len(TASKS) + task_idx
                            row = rows[row_pos]
                            expected_id = f"{list_name}/{task}/{fact.slot}"
                            row_id = row.get("id")
                            if not isinstance(row_id, str) or row_id != expected_id:
                                raise ValueError(
                                    f"{path}:{row_pos + 1}: id {row_id!r}, expected {expected_id!r}"
                                )
                            text = row.get("text")
                            if not isinstance(text, str):
                                raise ValueError(
                                    f"{path}:{row_pos + 1}: text must be str"
                                )
                            tokens = row.get("tokens")
                            if not _is_int(tokens) or not (0 <= tokens <= 64):
                                raise ValueError(
                                    f"{path}:{row_pos + 1}: tokens must be int in 0..64, got {tokens!r}"
                                )

                            if text == "":
                                list_lengths["empty"] += 1
                            if tokens == 64:
                                list_lengths["cut"] += 1

                            gx = _grade_checked(text, fact.new, task)
                            gs = _grade_checked(text, fact.old, task)
                            target_name = fact.new if target_is_x else fact.old
                            g_ext = _grade_checked(
                                _extract_text(text), target_name, task
                            )

                            eligible = not (task == "letter" and fact.tied_initial)
                            if eligible:
                                if gx != "wrong" and gs != "wrong":
                                    raise ValueError(
                                        f"Eligible reply fits both X and S: arm={arm}, line={line}, id={expected_id}"
                                    )
                                if gx != "wrong":
                                    list_choices["X"] += 1
                                    if gx == "forgiven":
                                        list_choices["prefix-X"] += 1
                                elif gs != "wrong":
                                    list_choices["S"] += 1
                                    if gs == "forgiven":
                                        list_choices["prefix-S"] += 1
                                else:
                                    list_choices["none"] += 1

                            gt = gx if target_is_x else gs
                            ok["primary"][vc][task][fact_idx] = (
                                (gt == "exact") if target_is_x else (gt != "wrong")
                            )
                            ok["strict"][vc][task][fact_idx] = gt == "exact"
                            ok["lenient"][vc][task][fact_idx] = gt != "wrong"
                            ok["extract"][vc][task][fact_idx] = g_ext == "exact"

                            if arm == "owner" and version in ("Q", "P1", "P2"):
                                if case == "M2":
                                    fit_s[(version, task)][fact_idx] = gs != "wrong"
                                elif case == "U2":
                                    fit_x[(version, task)][fact_idx] = gx != "wrong"

            primary_task_rates: dict[str, dict[str, float]] = {}
            for score_name, reqs in BINARY_SCORES.items():
                t_rates: dict[str, float] = {}
                for task in TASKS:
                    idxs = elig_idxs[task]
                    right = _task_count(ok["primary"], reqs, task, idxs)
                    n = len(idxs)
                    rate = right / n
                    t_rates[task] = rate
                    if score_name in BY_TASK_SCORES:
                        by_task_right[score_name][task] += right
                        by_task_n[score_name][task] += n
                        by_task_rates[score_name][task].append(rate)
                primary_task_rates[score_name] = t_rates
                score_lines[score_name].append(
                    math.fsum(t_rates[t] for t in TASKS) / len(TASKS)
                )

            for avg_name, (s1, s2) in AVG_SCORES.items():
                score_lines[avg_name].append(
                    0.5 * (score_lines[s1][-1] + score_lines[s2][-1])
                )

            for pair, (v1, v2) in (("A", ("A1", "A2")), ("P", ("P1", "P2"))):
                reqs1 = BINARY_SCORES[v1]
                reqs2 = BINARY_SCORES[v2]
                pair_counts = orders[pair]
                for task in TASKS:
                    for i in elig_idxs[task]:
                        p1 = all(ok["primary"][vc][task][i] for vc in reqs1)
                        p2 = all(ok["primary"][vc][task][i] for vc in reqs2)
                        if p1 and p2:
                            pair_counts["both"] += 1
                        elif p1:
                            pair_counts["first"] += 1
                        elif p2:
                            pair_counts["second"] += 1
                        else:
                            pair_counts["neither"] += 1

            for rule in ("strict", "lenient", "extract"):
                rule_ok = ok[rule]
                for score_name in SENSITIVITY_BASE_SCORES:
                    reqs = BINARY_SCORES[score_name]
                    rates = [
                        _task_count(rule_ok, reqs, task, elig_idxs[task])
                        / len(elig_idxs[task])
                        for task in TASKS
                    ]
                    score_lines[f"{score_name}-{rule}"].append(
                        math.fsum(rates) / len(TASKS)
                    )

            if arm in ("owner", "across"):
                arm_rec = recount_scores[arm]
                for score_name in CLAIM_RECOUNT_SCORES:
                    reqs = BINARY_SCORES[score_name]
                    t_rates = primary_task_rates[score_name]
                    arm_rec["main"][score_name].append(score_lines[score_name][-1])
                    arm_rec["no-letter"][score_name].append(
                        0.5 * (t_rates["capitals"] + t_rates["gap"])
                    )
                    arm_rec["no-capitals"][score_name].append(
                        0.5 * (t_rates["letter"] + t_rates["gap"])
                    )
                    arm_rec["no-gap"][score_name].append(
                        0.5 * (t_rates["letter"] + t_rates["capitals"])
                    )
                    arm_rec["strict"][score_name].append(
                        score_lines[f"{score_name}-strict"][-1]
                    )
                    arm_rec["lenient"][score_name].append(
                        score_lines[f"{score_name}-lenient"][-1]
                    )
                    arm_rec["extract"][score_name].append(
                        score_lines[f"{score_name}-extract"][-1]
                    )
                    all_rates = [
                        _task_count(ok["primary"], reqs, task, all_idxs) / len(all_idxs)
                        for task in TASKS
                    ]
                    arm_rec["all"][score_name].append(
                        math.fsum(all_rates) / len(TASKS)
                    )

            if arm == "owner":
                for version in ("Q", "P1", "P2"):
                    m2_rates = [
                        sum(1 for i in elig_idxs[t] if fit_s[(version, t)][i])
                        / len(elig_idxs[t])
                        for t in TASKS
                    ]
                    err_lines[f"{version}-M2-S"].append(
                        math.fsum(m2_rates) / len(TASKS)
                    )
                    u2_rates = [
                        sum(1 for i in elig_idxs[t] if fit_x[(version, t)][i])
                        / len(elig_idxs[t])
                        for t in TASKS
                    ]
                    err_lines[f"{version}-U2-X"].append(
                        math.fsum(u2_rates) / len(TASKS)
                    )

        arms_out[arm] = {
            "scores": {
                name: _series(score_lines[name], t_crit) for name in ALL_SCORE_NAMES
            },
            "by-task": {
                score_name: {
                    task: {
                        "right": by_task_right[score_name][task],
                        "n": by_task_n[score_name][task],
                        "rate": _series(by_task_rates[score_name][task], t_crit),
                    }
                    for task in TASKS
                }
                for score_name in BY_TASK_SCORES
            },
            "choices": choices,
            "orders": orders,
            "lengths": lengths,
        }

    claims: dict[str, dict[str, dict[str, Any]]] = {}
    for number, ((arm1, score1), (arm2, score2)) in CLAIM_SPECS.items():
        claim_recounts: dict[str, dict[str, Any]] = {}
        for recount in RECOUNTS:
            vals1 = recount_scores[arm1][recount][score1]
            vals2 = recount_scores[arm2][recount][score2]
            diffs = [a - b for a, b in zip(vals1, vals2)]
            ser = _series(diffs, T99_12)
            claim_recounts[recount] = {
                **ser,
                "verdict": verdict(number, ser["low"], ser["high"]),
            }
        claims[number] = claim_recounts

    baselines: dict[str, dict[str, Any]] = {}
    for recount in RECOUNTS:
        ser = _series(recount_scores["owner"][recount]["Q-X"], T95_12)
        baselines[recount] = {
            **ser,
            "floor": ser["mean"] <= FLOOR_LIMIT + BOUNDARY_EPS,
        }

    blocks: dict[str, list[float]] = {}
    for number in CLAIM_SPECS:
        diffs = claims[number]["main"]["lines"]
        blocks[number] = [
            math.fsum(diffs[start : start + 4]) / 4.0 for start in (0, 4, 8)
        ]

    owner_scores = arms_out["owner"]["scores"]
    diagnostics: dict[str, dict[str, Any]] = {
        "AvgA-Q": _series(
            [
                a - b
                for a, b in zip(
                    owner_scores["AvgA"]["lines"], owner_scores["Q"]["lines"]
                )
            ],
            T95_12,
        ),
        "AvgA-X minus Q-X": _series(
            [
                a - b
                for a, b in zip(
                    owner_scores["AvgA-X"]["lines"], owner_scores["Q-X"]["lines"]
                )
            ],
            T95_12,
        ),
        "A-X minus P-X": _series(
            [
                a - b
                for a, b in zip(
                    owner_scores["A-X"]["lines"], owner_scores["P-X"]["lines"]
                )
            ],
            T95_12,
        ),
        "A-first minus P-first": _series(
            [
                a - b
                for a, b in zip(
                    owner_scores["A-first"]["lines"], owner_scores["P-first"]["lines"]
                )
            ],
            T95_12,
        ),
        "A-second minus P-second": _series(
            [
                a - b
                for a, b in zip(
                    owner_scores["A-second"]["lines"], owner_scores["P-second"]["lines"]
                )
            ],
            T95_12,
        ),
        "Q-M2-S": _series(err_lines["Q-M2-S"], T95_12),
        "P1-M2-S": _series(err_lines["P1-M2-S"], T95_12),
        "P2-M2-S": _series(err_lines["P2-M2-S"], T95_12),
        "Q-U2-X": _series(err_lines["Q-U2-X"], T95_12),
        "P1-U2-X": _series(err_lines["P1-U2-X"], T95_12),
        "P2-U2-X": _series(err_lines["P2-U2-X"], T95_12),
        "P-Q-M2-S": _series(
            [
                0.5 * (p1 + p2) - q
                for p1, p2, q in zip(
                    err_lines["P1-M2-S"], err_lines["P2-M2-S"], err_lines["Q-M2-S"]
                )
            ],
            T95_12,
        ),
        "P-Q-U2-X": _series(
            [
                0.5 * (p1 + p2) - q
                for p1, p2, q in zip(
                    err_lines["P1-U2-X"], err_lines["P2-U2-X"], err_lines["Q-U2-X"]
                )
            ],
            T95_12,
        ),
    }

    return {
        "claims": claims,
        "arms": arms_out,
        "baselines": baselines,
        "blocks": blocks,
        "diagnostics": diagnostics,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Independent evaluator for E32.")
    parser.add_argument("data", type=Path, help="Path to DATA directory")
    parser.add_argument("raw", type=Path, help="Path to RAW directory")
    parser.add_argument("result", type=Path, help="Path to output RESULT.json")
    args = parser.parse_args(argv)

    result = evaluate(args.data, args.raw)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    args.result.parent.mkdir(parents=True, exist_ok=True)
    with args.result.open("x", encoding="utf-8", newline="\n") as file:
        file.write(payload)


if __name__ == "__main__":
    main()
