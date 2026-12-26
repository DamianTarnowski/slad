"""Independent arithmetic evaluator for E33 (second/reliable.py)."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any

from second.descriptions import grade, plain

SIZES = ("3B", "1.5B")
ALL_LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
MIX_LINES = ("line-001", "line-005", "line-009")
ARMS: dict[str, tuple[str, tuple[str, ...]]] = {
    "when": ("C", ALL_LINES),
    "match": ("C", ALL_LINES),
    "text": ("C", ALL_LINES),
    "untrained": ("C", ALL_LINES),
    "read": ("A", ALL_LINES),
    "unseen": ("A", ALL_LINES),
    "mix": ("C", MIX_LINES),
    "changing": ("D", MIX_LINES),
}
MAIN_ARMS = frozenset(("match", "when"))
TYPES = ("first", "surname", "town", "brand")
TASKS = ("letter", "capitals", "gap")
LISTS = (
    "new-own",
    "new-other",
    "new-family",
    "words-own",
    "words-other",
    "words-family",
)
OWN_LISTS = frozenset(("new-own", "words-own"))
RULES = ("main", "strict", "lenient", "extract")
RULE_INDEX = {rule: idx for idx, rule in enumerate(RULES)}
VALID_GRADES = frozenset(("exact", "forgiven", "wrong"))
FACT_FIELDS = ("slot", "family", "type", "group", "old", "new")

SUBSETS: dict[str, tuple[str, ...]] = {
    "literal": ("new-own", "new-other", "new-family"),
    "described": ("words-own", "words-other", "words-family"),
    "updated": ("new-own", "words-own"),
    "stored": ("new-other", "new-family", "words-other", "words-family"),
}
SCORE_SPECS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "L": (("letter",), LISTS),
    "C": (("capitals",), LISTS),
    "G": (("gap",), LISTS),
    "literal": (TASKS, SUBSETS["literal"]),
    "described": (TASKS, SUBSETS["described"]),
    "updated": (TASKS, SUBSETS["updated"]),
    "stored": (TASKS, SUBSETS["stored"]),
    "different": (TASKS, ("words-own", "words-other")),
    "family": (TASKS, ("words-own", "words-family")),
}
REPLAY_PAIRS: dict[str, tuple[str, str]] = {
    "W": ("new-own", "new-other"),
    "F": ("new-own", "new-family"),
    "Ww": ("words-own", "words-other"),
    "Fw": ("words-own", "words-family"),
}
RECOUNTS: dict[str, tuple[str, bool, tuple[str, ...]]] = {
    "main": ("main", False, TASKS),
    "strict": ("strict", False, TASKS),
    "lenient": ("lenient", False, TASKS),
    "extract": ("extract", False, TASKS),
    "all": ("main", True, TASKS),
    "no-letter": ("main", True, ("capitals", "gap")),
    "no-capitals": ("main", False, ("letter", "gap")),
    "no-gap": ("main", False, ("letter", "capitals")),
}
CLAIMS: dict[str, tuple[str, str]] = {
    "1": ("3B", "arm_diff"),
    "2": ("1.5B", "arm_diff"),
    "3": ("3B", "jb_match"),
    "4": ("1.5B", "jb_match"),
}

COMPARE_T = 2.98087243005
DESC_T = {12: 2.20098516008, 3: 4.30265272975}
VERDICT_EPS = 1e-9

ReplyMask = tuple[bool, bool, bool, bool]
TargetGrades = dict[str, dict[str, ReplyMask]]


@dataclass(frozen=True)
class Fact:
    slot: str
    family: str
    type_id: str
    group: str
    old: str
    new: str
    tied: bool


@dataclass(frozen=True)
class LineData:
    name: str
    targets: tuple[Fact, ...]
    grades: tuple[TargetGrades, ...]


def verdict(low: float, high: float) -> str:
    if not (math.isfinite(low) and math.isfinite(high)) or low > high:
        raise ValueError(f"invalid interval: ({low}, {high})")
    if low > VERDICT_EPS:
        return "MORE"
    if high < -VERDICT_EPS:
        return "FEWER"
    return "NO DIRECTION SHOWN"


def _read_jsonl(path: Path, expected_count: int) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"missing input: {path}")
    with path.open("r", encoding="utf-8") as fh:
        lines = list(fh)
    if len(lines) != expected_count:
        raise ValueError(f"{path}: expected {expected_count} rows, got {len(lines)}")
    rows: list[dict[str, Any]] = []
    for idx, raw_line in enumerate(lines, 1):
        obj = json.loads(raw_line)
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{idx}: expected JSON object")
        rows.append(obj)
    return rows


def _load_facts(data: Path) -> dict[str, dict[str, list[Fact]]]:
    by_line: dict[str, dict[str, list[Fact]]] = {}
    for line in ALL_LINES:
        path = data / line / "facts.jsonl"
        rows = _read_jsonl(path, 96)
        seen_slots: set[str] = set()
        groups: dict[str, list[Fact]] = {}
        for idx, row in enumerate(rows, 1):
            vals: dict[str, str] = {}
            for field in FACT_FIELDS:
                val = row.get(field)
                if not isinstance(val, str) or not val:
                    raise ValueError(f"{path}:{idx}: invalid {field!r}")
                vals[field] = val
            if vals["type"] not in TYPES:
                raise ValueError(f"{path}:{idx}: unknown type {vals['type']!r}")
            if vals["slot"] in seen_slots:
                raise ValueError(f"{path}:{idx}: duplicate slot {vals['slot']!r}")
            seen_slots.add(vals["slot"])
            p_old, p_new = plain(vals["old"]), plain(vals["new"])
            if not p_old or not p_new:
                raise ValueError(f"{path}:{idx}: empty normalized old/new")
            fact = Fact(
                slot=vals["slot"],
                family=vals["family"],
                type_id=vals["type"],
                group=vals["group"],
                old=vals["old"],
                new=vals["new"],
                tied=p_old[0].lower() == p_new[0].lower(),
            )
            groups.setdefault(fact.group, []).append(fact)
        by_line[line] = groups
    return by_line


def _grade_reply(text: str, name: str, is_own: bool, task: str) -> ReplyMask:
    g = grade(text, name, task)
    if g not in VALID_GRADES:
        raise ValueError(f"unexpected grade {g!r} for task {task!r}")
    head, sep, tail = plain(text).partition(":")
    eg = grade(tail if sep else head, name, task)
    if eg not in VALID_GRADES:
        raise ValueError(f"unexpected extract grade {eg!r} for task {task!r}")
    exact = g == "exact"
    lenient = g in ("exact", "forgiven")
    return (exact if is_own else lenient, exact, lenient, eg == "exact")


def _load_line(
    raw: Path, size: str, arm: str, line: str, targets: list[Fact]
) -> LineData:
    if len(targets) != 24:
        raise ValueError(f"{size}/{arm}/{line}: expected 24 targets, got {len(targets)}")
    if all(fact.tied for fact in targets):
        raise ValueError(f"{size}/{arm}/{line}: empty eligible target set")
    grades: list[TargetGrades] = [{lst: {} for lst in LISTS} for _ in targets]
    for lst in LISTS:
        is_own = lst in OWN_LISTS
        path = raw / size / arm / line / f"{lst}.jsonl"
        rows = _read_jsonl(path, len(targets) * len(TASKS))
        row_iter = iter(rows)
        for ti, fact in enumerate(targets):
            expected_name = fact.new if is_own else fact.old
            for task in TASKS:
                row = next(row_iter)
                expected_id = f"{lst}/{task}/{fact.slot}"
                if row.get("id") != expected_id:
                    raise ValueError(
                        f"{path}: expected id {expected_id!r}, got {row.get('id')!r}"
                    )
                text = row.get("text")
                if not isinstance(text, str):
                    raise ValueError(f"{path}: {expected_id}: text must be str")
                tokens = row.get("tokens")
                if (
                    isinstance(tokens, bool)
                    or not isinstance(tokens, int)
                    or not (0 <= tokens <= 64)
                ):
                    raise ValueError(
                        f"{path}: {expected_id}: invalid tokens {tokens!r}"
                    )
                grades[ti][lst][task] = _grade_reply(text, expected_name, is_own, task)
    return LineData(name=line, targets=tuple(targets), grades=tuple(grades))


def _series(values: list[float], mult: float) -> dict[str, Any]:
    k = len(values)
    if k < 2:
        raise ValueError(f"need at least 2 lines, got {k}")
    vals = [0.0 if v == 0.0 else float(v) for v in values]
    if all(v == vals[0] for v in vals):
        mean = vals[0]
        half = 0.0
    else:
        mean = math.fsum(vals) / k
        var = math.fsum((v - mean) ** 2 for v in vals) / (k - 1)
        half = mult * math.sqrt(var) / math.sqrt(k)
    return {"lines": vals, "mean": mean, "low": mean - half, "high": mean + half}


def _jb_block(
    j_lines: list[float], b_lines: list[float], mult: float
) -> dict[str, Any]:
    diffs = [j - b for j, b in zip(j_lines, b_lines)]
    return {
        "J": _series(j_lines, mult),
        "B": _series(b_lines, mult),
        "J-B": _series(diffs, mult),
    }


def _task_pass(
    tg: TargetGrades, lists: tuple[str, ...], task: str, ri: int
) -> bool:
    return all(tg[lst][task][ri] for lst in lists)


def _line_joint(
    ld: LineData,
    rule: str,
    include_ties: bool,
    tasks: tuple[str, ...],
    lists: tuple[str, ...],
) -> tuple[float, float, int, int, dict[str, dict[str, int | float]]]:
    ri = RULE_INDEX[rule]
    by_n = {t: 0 for t in TYPES}
    by_right = {t: 0 for t in TYPES}
    by_task = {t: [0] * len(tasks) for t in TYPES}

    for fact, tg in zip(ld.targets, ld.grades):
        if not include_ties and fact.tied:
            continue
        tid = fact.type_id
        by_n[tid] += 1
        ok = True
        for ti, task in enumerate(tasks):
            if _task_pass(tg, lists, task, ri):
                by_task[tid][ti] += 1
            else:
                ok = False
        if ok:
            by_right[tid] += 1

    n_total = sum(by_n.values())
    if n_total == 0:
        raise ValueError(f"empty line denominator on {ld.name}")
    right_total = sum(by_right.values())
    exp_pow = len(tasks) - 1
    preds: list[float] = []
    exp_line: dict[str, dict[str, int | float]] = {}
    for tid in TYPES:
        nt = by_n[tid]
        pred = 0.0 if nt == 0 else math.prod(by_task[tid]) / (nt**exp_pow)
        preds.append(pred)
        exp_line[tid] = {"n": nt, "right": by_right[tid], "predicted": pred}
    return (
        right_total / n_total,
        math.fsum(preds) / n_total,
        right_total,
        n_total,
        exp_line,
    )


def _arm_joint(
    arm_lines: list[LineData],
    rule: str,
    include_ties: bool,
    tasks: tuple[str, ...],
    lists: tuple[str, ...],
) -> tuple[
    list[float],
    list[float],
    int,
    int,
    dict[str, dict[str, dict[str, int | float]]],
]:
    j_lines: list[float] = []
    b_lines: list[float] = []
    right_sum = 0
    n_sum = 0
    expected: dict[str, dict[str, dict[str, int | float]]] = {}
    for ld in arm_lines:
        j, b, right, n, exp_line = _line_joint(ld, rule, include_ties, tasks, lists)
        j_lines.append(j)
        b_lines.append(b)
        right_sum += right
        n_sum += n
        expected[ld.name] = exp_line
    return j_lines, b_lines, right_sum, n_sum, expected


def _replay(arm_lines: list[LineData]) -> dict[str, list[float]]:
    ri = RULE_INDEX["main"]
    out: dict[str, list[float]] = {key: [] for key in REPLAY_PAIRS}
    for ld in arm_lines:
        for key, pair in REPLAY_PAIRS.items():
            task_rates: list[float] = []
            for task in TASKS:
                denom = 0
                hits = 0
                for fact, tg in zip(ld.targets, ld.grades):
                    if task == "letter" and fact.tied:
                        continue
                    denom += 1
                    if _task_pass(tg, pair, task, ri):
                        hits += 1
                if denom == 0:
                    raise ValueError(
                        f"empty replay denominator for {ld.name}/{key}/{task}"
                    )
                task_rates.append(hits / denom)
            out[key].append(math.fsum(task_rates) / len(TASKS))
    return out


def _initial(arm_lines: list[LineData]) -> dict[str, dict[str, dict[str, int]]]:
    pair = ("words-own", "words-other")
    out: dict[str, dict[str, dict[str, int]]] = {}
    for rule in RULES:
        ri = RULE_INDEX[rule]
        parts = {
            p: {"both": 0, "capitals": 0, "gap": 0, "neither": 0, "n": 0}
            for p in ("pass", "fail")
        }
        for ld in arm_lines:
            for fact, tg in zip(ld.targets, ld.grades):
                if fact.tied:
                    continue
                l_ok = _task_pass(tg, pair, "letter", ri)
                c_ok = _task_pass(tg, pair, "capitals", ri)
                g_ok = _task_pass(tg, pair, "gap", ri)
                cell = parts["pass" if l_ok else "fail"]
                cell["n"] += 1
                if c_ok and g_ok:
                    cell["both"] += 1
                elif c_ok:
                    cell["capitals"] += 1
                elif g_ok:
                    cell["gap"] += 1
                else:
                    cell["neither"] += 1
        out[rule] = parts
    return out


def _ties(arm_lines: list[LineData]) -> dict[str, dict[str, int]]:
    ri = RULE_INDEX["main"]
    out = {"tied": {"right": 0, "n": 0}, "kept": {"right": 0, "n": 0}}
    for ld in arm_lines:
        for fact, tg in zip(ld.targets, ld.grades):
            cell = out["tied" if fact.tied else "kept"]
            cell["n"] += 1
            if _task_pass(tg, LISTS, "capitals", ri) and _task_pass(
                tg, LISTS, "gap", ri
            ):
                cell["right"] += 1
    return out


def _parser(arm_lines: list[LineData]) -> dict[str, dict[str, int]]:
    li = RULE_INDEX["lenient"]
    ei = RULE_INDEX["extract"]
    out = {task: {"extract-only": 0, "lenient-only": 0} for task in TASKS}
    for ld in arm_lines:
        for fact, tg in zip(ld.targets, ld.grades):
            if fact.tied:
                continue
            for lst in LISTS:
                for task in TASKS:
                    res = tg[lst][task]
                    if res[ei] and not res[li]:
                        out[task]["extract-only"] += 1
                    elif res[li] and not res[ei]:
                        out[task]["lenient-only"] += 1
    return out


def _patterns_and_types(
    arm_lines: list[LineData],
) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    ri = RULE_INDEX["main"]
    patterns = {f"{a}{b}{c}": 0 for a in (0, 1) for b in (0, 1) for c in (0, 1)}
    types = {tid: {"n": 0, "L": 0, "C": 0, "G": 0, "J": 0} for tid in TYPES}
    for ld in arm_lines:
        for fact, tg in zip(ld.targets, ld.grades):
            if fact.tied:
                continue
            l_ok = _task_pass(tg, LISTS, "letter", ri)
            c_ok = _task_pass(tg, LISTS, "capitals", ri)
            g_ok = _task_pass(tg, LISTS, "gap", ri)
            patterns[f"{int(l_ok)}{int(c_ok)}{int(g_ok)}"] += 1
            row = types[fact.type_id]
            row["n"] += 1
            row["L"] += int(l_ok)
            row["C"] += int(c_ok)
            row["G"] += int(g_ok)
            row["J"] += int(l_ok and c_ok and g_ok)
    return patterns, types


def _evaluate_arm(
    arm: str, arm_lines: list[LineData]
) -> tuple[dict[str, Any], dict[str, tuple[list[float], list[float]]]]:
    mult = DESC_T[len(arm_lines)]
    recount_series: dict[str, tuple[list[float], list[float]]] = {}
    by_rule: dict[str, dict[str, Any]] = {}
    expected_main: dict[str, dict[str, dict[str, int | float]]] = {}

    for rule in RULES:
        j_lines, b_lines, right_sum, n_sum, exp_map = _arm_joint(
            arm_lines, rule, False, TASKS, LISTS
        )
        by_rule[rule] = {
            **_jb_block(j_lines, b_lines, mult),
            "right": right_sum,
            "n": n_sum,
        }
        if rule == "main":
            expected_main = exp_map
        if arm in MAIN_ARMS:
            recount_series[rule] = (j_lines, b_lines)

    if arm in MAIN_ARMS:
        for recount in ("all", "no-letter", "no-capitals", "no-gap"):
            rule, inc_ties, tasks = RECOUNTS[recount]
            j_lines, b_lines, _, _, _ = _arm_joint(
                arm_lines, rule, inc_ties, tasks, LISTS
            )
            recount_series[recount] = (j_lines, b_lines)
        patterns, types = _patterns_and_types(arm_lines)
        expected = expected_main
    else:
        patterns, types, expected = {}, {}, {}

    scores = {
        name: _series(
            _arm_joint(arm_lines, "main", False, tasks, lists)[0],
            mult,
        )
        for name, (tasks, lists) in SCORE_SPECS.items()
    }
    subsets = {
        rule: {
            sub: _jb_block(
                *_arm_joint(arm_lines, rule, False, TASKS, lists)[:2],
                mult,
            )
            for sub, lists in SUBSETS.items()
        }
        for rule in ("main", "lenient")
    }
    record: dict[str, Any] = {
        "scores": scores,
        "by-rule": by_rule,
        "replay": _replay(arm_lines),
        "initial": _initial(arm_lines),
        "subsets": subsets,
        "ties": _ties(arm_lines),
        "parser": _parser(arm_lines),
        "patterns": patterns,
        "types": types,
        "expected": expected,
    }
    return record, recount_series


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_dir, raw_dir = Path(data), Path(raw)
    facts_by_line = _load_facts(data_dir)
    results: dict[str, dict[str, dict[str, Any]]] = {}
    main_recounts: dict[str, dict[str, dict[str, tuple[list[float], list[float]]]]] = {}

    for size in SIZES:
        results[size] = {}
        main_recounts[size] = {}
        for arm, (group, lines) in ARMS.items():
            arm_lines = [
                _load_line(raw_dir, size, arm, line, facts_by_line[line].get(group, []))
                for line in lines
            ]
            record, recount_series = _evaluate_arm(arm, arm_lines)
            results[size][arm] = record
            if arm in MAIN_ARMS:
                main_recounts[size][arm] = recount_series

    claims: dict[str, dict[str, dict[str, Any]]] = {}
    blocks: dict[str, list[float]] = {}
    for cid, (size, kind) in CLAIMS.items():
        recount_map: dict[str, dict[str, Any]] = {}
        main_diffs: list[float] = []
        for recount in RECOUNTS:
            jm, bm = main_recounts[size]["match"][recount]
            jw, _ = main_recounts[size]["when"][recount]
            diffs = [a - b for a, b in zip(jm, jw if kind == "arm_diff" else bm)]
            if recount == "main":
                main_diffs = diffs
            s = _series(diffs, COMPARE_T)
            s["verdict"] = verdict(s["low"], s["high"])
            recount_map[recount] = s
        claims[cid] = recount_map
        blocks[cid] = [math.fsum(main_diffs[i : i + 4]) / 4.0 for i in (0, 4, 8)]

    return {"claims": claims, "blocks": blocks, "results": results}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        raise SystemExit("usage: python -m second.reliable DATA RAW OUTPUT.json")
    data_dir, raw_dir, out_file = (Path(p) for p in args)
    if out_file.exists():
        raise FileExistsError(f"output already exists: {out_file}")
    result = evaluate(data_dir, raw_dir)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with out_file.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
