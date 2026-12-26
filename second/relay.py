"""E30, independent evaluation returned by Gemini 4 Neon XHigh.

    python -m second.relay DATA RAW second.json
    python -m second.compare_descriptions first.json second.json

Input metadata, the E27 machine check, token validation and blind reading
are checked separately by the lead.
"""
from __future__ import annotations

from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

from second.descriptions import grade, plain

SIZES = ("3B", "1.5B")
MAIN_LINES = tuple(range(1, 13))
CTRL_LINES = (1, 5, 9)
ARMS: dict[str, tuple[str, tuple[int, ...]]] = {
    "match": ("C", MAIN_LINES),
    "when": ("C", MAIN_LINES),
    "untrained": ("C", CTRL_LINES),
    "text": ("C", CTRL_LINES),
    "read": ("A", CTRL_LINES),
    "changing": ("D", CTRL_LINES),
}
GROUPS = ("A", "B", "C", "D")
TASKS = ("letter", "capitals", "gap")
GEN_ROUTES: tuple[tuple[str, str], ...] = (
    ("Direct", "words"),
    ("Fresh", "fresh"),
    ("Keep", "keep"),
    ("Swap", "swap"),
    ("Gold", "gold"),
)
ALL_ROUTES = ("Direct", "Extract", "Fresh", "Keep", "Swap", "Gold")
SHAPE_KEYS = ("empty", "literal", "normalised", "contains", "rival", "other")
VALID_GRADES = frozenset(("exact", "forgiven", "wrong"))
VALID_CLAIMS = frozenset(("1a", "1b", "2a", "2b", "3a", "3b", "4a", "4b"))

CRIT_MAIN = 3.37020139492
CRIT_95 = {12: 2.20098516008, 3: 4.30265272975}
BOUNDARY_TOL = 1e-9
WORD_RE = re.compile(r"[a-z0-9]+")

CLAIM_SPECS: tuple[tuple[str, str, str, str, str, str, bool], ...] = (
    ("1a", "3B", "match", "Fresh", "match", "Direct", False),
    ("1b", "1.5B", "match", "Fresh", "match", "Direct", False),
    ("2a", "3B", "match", "Fresh", "match", "Extract", True),
    ("2b", "1.5B", "match", "Fresh", "match", "Extract", True),
    ("3a", "3B", "match", "Fresh", "match", "Keep", True),
    ("3b", "1.5B", "match", "Fresh", "match", "Keep", True),
    ("4a", "3B", "match", "Fresh", "when", "Fresh", True),
    ("4b", "1.5B", "match", "Fresh", "when", "Fresh", True),
)


def verdict(number: str, low: float, high: float) -> str:
    if type(number) is not str or number not in VALID_CLAIMS:
        raise ValueError(f"Unknown claim number: {number!r}")
    if isinstance(low, bool) or isinstance(high, bool):
        raise TypeError("Interval endpoints must be numeric, not bool")
    lo, hi = float(low), float(high)
    if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
        raise ValueError(f"Invalid interval: ({low!r}, {high!r})")

    if lo > BOUNDARY_TOL:
        direction = "MORE"
    elif hi < -BOUNDARY_TOL:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    claim = number[0]
    if claim == "1":
        if lo > 0.1 + BOUNDARY_TOL:
            margin = "GAIN ABOVE TEN POINTS"
        elif hi < 0.1 - BOUNDARY_TOL:
            margin = "GAIN OF TEN POINTS OR MORE EXCLUDED"
        else:
            margin = "SIZE NOT SETTLED"
        return f"{direction}, {margin}"
    if claim == "2":
        if lo > -0.1 + BOUNDARY_TOL:
            margin = "LOSS OF TEN POINTS OR MORE EXCLUDED"
        elif hi < -0.1 - BOUNDARY_TOL:
            margin = "MORE THAN TEN POINTS LOST"
        else:
            margin = "SIZE NOT SETTLED"
        return f"{direction}, {margin}"
    return direction


def _words(text: str) -> list[str]:
    return WORD_RE.findall(plain(text).lower())


def _alnum_lower(norm: str) -> str:
    return "".join(ch for ch in norm if ch.isalnum()).lower()


def _extract_parts(text: str) -> tuple[bool, str, str]:
    norm = plain(text)
    if ":" in norm:
        prefix, suffix = norm.split(":", 1)
        return True, prefix, suffix
    return False, "", norm


def _checked_grade(text: str, name: str, task: str) -> str:
    res = grade(text, name, task)
    if res not in VALID_GRADES:
        raise ValueError(f"Unexpected grade {res!r} for task {task!r}")
    return res


def _contains_subseq(haystack: list[str], needle: list[str]) -> bool:
    k = len(needle)
    return k > 0 and any(
        haystack[i : i + k] == needle for i in range(len(haystack) - k + 1)
    )


def _name_shape(
    text: str,
    target: str,
    target_words: list[str],
    rival_words: list[str],
    reply_words: list[str],
) -> str:
    if text == "":
        return "empty"
    if text == target:
        return "literal"
    if reply_words == target_words:
        return "normalised"
    if _contains_subseq(reply_words, target_words):
        return "contains"
    if reply_words == rival_words:
        return "rival"
    return "other"


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise ValueError(f"Missing required file: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    rows: list[dict[str, Any]] = []
    for idx, line in enumerate(lines, 1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {path}:{idx}") from exc
        if type(obj) is not dict:
            raise ValueError(f"Expected JSON object in {path}:{idx}")
        rows.append(obj)
    return rows


def _load_facts(data_dir: Path) -> dict[int, dict[str, list[dict[str, Any]]]]:
    facts_by_line: dict[int, dict[str, list[dict[str, Any]]]] = {}
    for line_no in MAIN_LINES:
        path = data_dir / f"line-{line_no:03d}" / "facts.jsonl"
        rows = _read_jsonl(path)
        if len(rows) != 96:
            raise ValueError(f"Expected 96 facts in {path}, got {len(rows)}")
        by_group: dict[str, list[dict[str, Any]]] = {g: [] for g in GROUPS}
        by_family: dict[Any, set[str]] = {}
        seen_slots: dict[str, set[str]] = {g: set() for g in GROUPS}
        for idx, row in enumerate(rows, 1):
            slot = row.get("slot")
            group = row.get("group")
            family = row.get("family")
            old = row.get("old")
            new = row.get("new")
            scramble = row.get("scramble")
            if type(slot) is not str or not slot:
                raise ValueError(f"Invalid slot in {path}:{idx}")
            if type(group) is not str or group not in by_group:
                raise ValueError(f"Invalid group in {path}:{idx}")
            if type(family) not in (str, int) or family == "":
                raise ValueError(f"Invalid family in {path}:{idx}")
            if type(old) is not str or type(new) is not str:
                raise ValueError(f"Invalid old/new name in {path}:{idx}")
            old_plain, new_plain = plain(old), plain(new)
            old_words, new_words = _words(old), _words(new)
            if not old_plain or not new_plain or not old_words or not new_words:
                raise ValueError(f"Empty normalised name in {path}:{idx}")
            if type(scramble) is not list:
                raise ValueError(f"Invalid scramble array in {path}:{idx}")
            fam_groups = by_family.setdefault(family, set())
            if group in fam_groups:
                raise ValueError(
                    f"Duplicate group {group!r} for family {family!r} in {path}:{idx}"
                )
            fam_groups.add(group)
            if slot in seen_slots[group]:
                raise ValueError(
                    f"Duplicate slot {slot!r} in group {group!r} in {path}:{idx}"
                )
            seen_slots[group].add(slot)
            by_group[group].append(
                {
                    "slot": slot,
                    "old": old,
                    "new": new,
                    "tie": old_plain[0].lower() == new_plain[0].lower(),
                    "old_words": old_words,
                    "new_words": new_words,
                    "old_joined": _alnum_lower(old_plain),
                    "new_joined": _alnum_lower(new_plain),
                }
            )
        if len(by_family) != 24 or any(gs != set(GROUPS) for gs in by_family.values()):
            raise ValueError(f"Expected 24 families each with groups A/B/C/D in {path}")
        facts_by_line[line_no] = by_group
    return facts_by_line


def _load_list(
    line_dir: Path,
    stem: str,
    half: str,
    facts: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    list_name = f"{stem}-{half}"
    path = line_dir / f"{list_name}.jsonl"
    rows = _read_jsonl(path)
    if stem == "name":
        expected_ids = [f"{list_name}/name/{f['slot']}" for f in facts]
    else:
        expected_ids = [
            f"{list_name}/{task}/{f['slot']}" for f in facts for task in TASKS
        ]
    if len(rows) != len(expected_ids):
        raise ValueError(f"Expected {len(expected_ids)} records in {path}, got {len(rows)}")
    for idx, (row, exp_id) in enumerate(zip(rows, expected_ids), 1):
        rec_id = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if type(rec_id) is not str:
            raise ValueError(f"Invalid id type in {path}:{idx}")
        if rec_id != exp_id:
            raise ValueError(f"Expected id {exp_id!r}, got {rec_id!r} in {path}:{idx}")
        if type(text) is not str:
            raise ValueError(f"Invalid text type in {path}:{idx}")
        if type(tokens) is not int or not (0 <= tokens <= 64):
            raise ValueError(f"Invalid tokens {tokens!r} in {path}:{idx}")
    return rows


def _frac_mean(values: list[Fraction]) -> Fraction:
    return sum(values, Fraction(0)) / len(values)


def _series(values: list[Fraction], crit: float) -> dict[str, Any]:
    m = len(values)
    if m < 2:
        raise ValueError(f"Expected at least 2 observations, got {m}")
    mean_f = sum(values, Fraction(0)) / m
    var_f = sum((v - mean_f) ** 2 for v in values) / (m - 1)
    mean_val = float(mean_f)
    half = crit * math.sqrt(float(var_f)) / math.sqrt(m)
    return {
        "lines": [float(v) for v in values],
        "mean": mean_val,
        "low": mean_val - half,
        "high": mean_val + half,
    }


def _evaluate_arm(
    raw_arm_dir: Path,
    lines: tuple[int, ...],
    group: str,
    facts_by_line: dict[int, dict[str, list[dict[str, Any]]]],
) -> tuple[dict[str, Any], dict[tuple[str, str], dict[int, dict[str, Fraction]]]]:
    crit = CRIT_95[len(lines)]

    name_lines: dict[str, list[Fraction]] = {
        k: [] for k in ("own", "other", "pair", "reverse")
    }
    name_cut = 0
    name_empty = 0
    name_shape: dict[str, dict[str, int]] = {
        half: {k: 0 for k in SHAPE_KEYS} for half in ("own", "other")
    }

    route_lines: dict[str, dict[str, list[Fraction]]] = {
        r: {k: [] for k in ("pair", "own", "other", "reverse")} for r in ALL_ROUTES
    }
    route_task_lines: dict[str, dict[str, list[Fraction]]] = {
        r: {t: [] for t in TASKS} for r in ALL_ROUTES
    }
    route_task_n: dict[str, dict[str, int]] = {
        r: {t: 0 for t in TASKS} for r in ALL_ROUTES
    }
    route_task_both: dict[str, dict[str, int]] = {
        r: {t: 0 for t in TASKS} for r in ALL_ROUTES
    }

    extract_cells = {"neither": 0, "extract-only": 0, "primary-only": 0, "both": 0}
    cross_counts: dict[str, dict[str, dict[str, int]]] = {
        r: {t: {"both": 0, "name-only": 0, "task-only": 0, "neither": 0} for t in TASKS}
        for r in ("Fresh", "Keep")
    }
    fmt_lines: dict[str, dict[str, list[Fraction]]] = {
        r: {"primary": [], "extracted": []} for r, _ in GEN_ROUTES
    }
    fmt_halves: dict[str, dict[str, dict[str, int]]] = {
        r: {
            half: {"passing-halves": 0, "colon": 0, "wrong-prefix": 0}
            for half in ("own", "other")
        }
        for r, _ in GEN_ROUTES
    }

    claim_rates: dict[tuple[str, str], dict[int, dict[str, Fraction]]] = {
        key: {ln: {} for ln in lines}
        for key in (
            ("Direct", "main"),
            ("Direct", "all"),
            ("Direct", "primary"),
            ("Extract", "main"),
            ("Extract", "all"),
            ("Fresh", "main"),
            ("Fresh", "all"),
            ("Fresh", "name"),
            ("Keep", "main"),
            ("Keep", "all"),
            ("Keep", "name"),
        )
    }

    for line_no in lines:
        line_dir = raw_arm_dir / f"line-{line_no:03d}"
        facts = facts_by_line[line_no][group]

        name_own = _load_list(line_dir, "name", "own", facts)
        name_other = _load_list(line_dir, "name", "other", facts)
        name_pair_ok: list[bool] = []
        n_own_h = n_other_h = n_pair_h = n_rev_h = 0
        for fi, f in enumerate(facts):
            own_rec, other_rec = name_own[fi], name_other[fi]
            own_txt, other_txt = own_rec["text"], other_rec["text"]
            name_cut += int(own_rec["tokens"] == 64) + int(other_rec["tokens"] == 64)
            name_empty += int(own_txt == "") + int(other_txt == "")

            own_w = _words(own_txt)
            other_w = _words(other_txt)
            name_shape["own"][
                _name_shape(own_txt, f["new"], f["new_words"], f["old_words"], own_w)
            ] += 1
            name_shape["other"][
                _name_shape(other_txt, f["old"], f["old_words"], f["new_words"], other_w)
            ] += 1

            ok_own = own_w == f["new_words"]
            ok_other = other_w == f["old_words"]
            ok_pair = ok_own and ok_other
            ok_rev = (own_w == f["old_words"]) and (other_w == f["new_words"])
            name_pair_ok.append(ok_pair)
            n_own_h += int(ok_own)
            n_other_h += int(ok_other)
            n_pair_h += int(ok_pair)
            n_rev_h += int(ok_rev)

        name_lines["own"].append(Fraction(n_own_h, 24))
        name_lines["other"].append(Fraction(n_other_h, 24))
        name_lines["pair"].append(Fraction(n_pair_h, 24))
        name_lines["reverse"].append(Fraction(n_rev_h, 24))

        for route, stem in GEN_ROUTES:
            own_rows = _load_list(line_dir, stem, "own", facts)
            other_rows = _load_list(line_dir, stem, "other", facts)

            t_pair: list[Fraction] = []
            t_own: list[Fraction] = []
            t_other: list[Fraction] = []
            t_rev: list[Fraction] = []
            t_pri: list[Fraction] = []
            t_ext_pair: list[Fraction] = []
            t_ext_own: list[Fraction] = []
            t_ext_other: list[Fraction] = []
            t_ext_rev: list[Fraction] = []

            for ti, task in enumerate(TASKS):
                n_elig = 0
                pair_h = own_h = other_h = rev_h = 0
                pri_h = ext_pair_h = ext_own_h = ext_other_h = ext_rev_h = 0
                all_pair_h = all_ext_pair_h = name_pair_h = 0

                for fi, f in enumerate(facts):
                    idx = fi * 3 + ti
                    own_txt = own_rows[idx]["text"]
                    other_txt = other_rows[idx]["text"]
                    new_name, old_name = f["new"], f["old"]
                    elig = (task != "letter") or (not f["tie"])

                    g_own = _checked_grade(own_txt, new_name, task)
                    g_other = _checked_grade(other_txt, old_name, task)
                    bare_own = g_own == "exact"
                    bare_other = g_other == "exact"
                    bare_pair = bare_own and bare_other
                    pri_pair = bare_own and (g_other in ("exact", "forgiven"))

                    own_col, own_pre, own_suf = _extract_parts(own_txt)
                    other_col, other_pre, other_suf = _extract_parts(other_txt)
                    ext_own = _checked_grade(own_suf, new_name, task) == "exact"
                    ext_other = _checked_grade(other_suf, old_name, task) == "exact"
                    ext_pair = ext_own and ext_other

                    all_pair_h += int(bare_pair)
                    all_ext_pair_h += int(ext_pair)

                    if not elig:
                        continue

                    n_elig += 1
                    bare_rev = (
                        _checked_grade(own_txt, old_name, task) == "exact"
                        and _checked_grade(other_txt, new_name, task) == "exact"
                    )
                    pair_h += int(bare_pair)
                    own_h += int(bare_own)
                    other_h += int(bare_other)
                    rev_h += int(bare_rev)
                    pri_h += int(pri_pair)
                    ext_pair_h += int(ext_pair)
                    ext_own_h += int(ext_own)
                    ext_other_h += int(ext_other)

                    if route == "Direct":
                        ext_rev = (
                            _checked_grade(own_suf, old_name, task) == "exact"
                            and _checked_grade(other_suf, new_name, task) == "exact"
                        )
                        ext_rev_h += int(ext_rev)
                        if ext_pair and pri_pair:
                            extract_cells["both"] += 1
                        elif ext_pair:
                            extract_cells["extract-only"] += 1
                        elif pri_pair:
                            extract_cells["primary-only"] += 1
                        else:
                            extract_cells["neither"] += 1

                    if ext_own:
                        h_own = fmt_halves[route]["own"]
                        h_own["passing-halves"] += 1
                        if own_col:
                            h_own["colon"] += 1
                            if _alnum_lower(own_pre) != f["new_joined"]:
                                h_own["wrong-prefix"] += 1
                    if ext_other:
                        h_other = fmt_halves[route]["other"]
                        h_other["passing-halves"] += 1
                        if other_col:
                            h_other["colon"] += 1
                            if _alnum_lower(other_pre) != f["old_joined"]:
                                h_other["wrong-prefix"] += 1

                    if route in ("Fresh", "Keep"):
                        n_ok = name_pair_ok[fi]
                        if n_ok and bare_pair:
                            cross_counts[route][task]["both"] += 1
                            name_pair_h += 1
                        elif n_ok:
                            cross_counts[route][task]["name-only"] += 1
                        elif bare_pair:
                            cross_counts[route][task]["task-only"] += 1
                        else:
                            cross_counts[route][task]["neither"] += 1

                if n_elig == 0:
                    raise ValueError(
                        f"Zero eligible items for {raw_arm_dir} line {line_no} task {task}"
                    )

                pair_frac = Fraction(pair_h, n_elig)
                ext_pair_frac = Fraction(ext_pair_h, n_elig)
                t_pair.append(pair_frac)
                t_own.append(Fraction(own_h, n_elig))
                t_other.append(Fraction(other_h, n_elig))
                t_rev.append(Fraction(rev_h, n_elig))
                t_pri.append(Fraction(pri_h, n_elig))
                t_ext_pair.append(ext_pair_frac)

                route_task_n[route][task] += n_elig
                route_task_both[route][task] += pair_h
                route_task_lines[route][task].append(pair_frac)

                if route == "Direct":
                    t_ext_own.append(Fraction(ext_own_h, n_elig))
                    t_ext_other.append(Fraction(ext_other_h, n_elig))
                    t_ext_rev.append(Fraction(ext_rev_h, n_elig))
                    route_task_n["Extract"][task] += n_elig
                    route_task_both["Extract"][task] += ext_pair_h
                    route_task_lines["Extract"][task].append(ext_pair_frac)
                    claim_rates[("Direct", "main")][line_no][task] = pair_frac
                    claim_rates[("Direct", "all")][line_no][task] = Fraction(all_pair_h, 24)
                    claim_rates[("Direct", "primary")][line_no][task] = Fraction(
                        pri_h, n_elig
                    )
                    claim_rates[("Extract", "main")][line_no][task] = ext_pair_frac
                    claim_rates[("Extract", "all")][line_no][task] = Fraction(
                        all_ext_pair_h, 24
                    )
                elif route in ("Fresh", "Keep"):
                    claim_rates[(route, "main")][line_no][task] = pair_frac
                    claim_rates[(route, "all")][line_no][task] = Fraction(all_pair_h, 24)
                    claim_rates[(route, "name")][line_no][task] = Fraction(
                        name_pair_h, n_elig
                    )

            route_lines[route]["pair"].append(_frac_mean(t_pair))
            route_lines[route]["own"].append(_frac_mean(t_own))
            route_lines[route]["other"].append(_frac_mean(t_other))
            route_lines[route]["reverse"].append(_frac_mean(t_rev))
            fmt_lines[route]["primary"].append(_frac_mean(t_pri))
            fmt_lines[route]["extracted"].append(_frac_mean(t_ext_pair))

            if route == "Direct":
                route_lines["Extract"]["pair"].append(_frac_mean(t_ext_pair))
                route_lines["Extract"]["own"].append(_frac_mean(t_ext_own))
                route_lines["Extract"]["other"].append(_frac_mean(t_ext_other))
                route_lines["Extract"]["reverse"].append(_frac_mean(t_ext_rev))

    routes_out = {
        r: {
            "pair": _series(route_lines[r]["pair"], crit),
            "own": _series(route_lines[r]["own"], crit),
            "other": _series(route_lines[r]["other"], crit),
            "reverse": _series(route_lines[r]["reverse"], crit),
            "tasks": {
                t: {
                    "n": route_task_n[r][t],
                    "both": route_task_both[r][t],
                    "pair": _series(route_task_lines[r][t], crit),
                }
                for t in TASKS
            },
        }
        for r in ALL_ROUTES
    }
    name_out = {
        "own": _series(name_lines["own"], crit),
        "other": _series(name_lines["other"], crit),
        "pair": _series(name_lines["pair"], crit),
        "reverse": _series(name_lines["reverse"], crit),
        "cut": name_cut,
        "empty": name_empty,
        "shape": name_shape,
    }
    d_own, d_other = fmt_halves["Direct"]["own"], fmt_halves["Direct"]["other"]
    extract_out = {
        **extract_cells,
        "passing-halves": d_own["passing-halves"] + d_other["passing-halves"],
        "colon": d_own["colon"] + d_other["colon"],
        "wrong-prefix": d_own["wrong-prefix"] + d_other["wrong-prefix"],
    }
    formats_out = {
        r: {
            "primary": _series(fmt_lines[r]["primary"], crit),
            "extracted": _series(fmt_lines[r]["extracted"], crit),
            "own": fmt_halves[r]["own"],
            "other": fmt_halves[r]["other"],
        }
        for r, _ in GEN_ROUTES
    }
    arm_out = {
        "routes": routes_out,
        "name": name_out,
        "extract": extract_out,
        "cross": cross_counts,
        "formats": formats_out,
    }
    return arm_out, claim_rates


def _diff_series(
    rates1: dict[int, dict[str, Fraction]],
    rates2: dict[int, dict[str, Fraction]],
    tasks: tuple[str, ...],
    crit: float,
) -> dict[str, Any]:
    diffs = [
        _frac_mean([rates1[ln][t] for t in tasks])
        - _frac_mean([rates2[ln][t] for t in tasks])
        for ln in MAIN_LINES
    ]
    return _series(diffs, crit)


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_dir = Path(data)
    raw_dir = Path(raw)
    facts_by_line = _load_facts(data_dir)

    arms_out: dict[str, dict[str, Any]] = {}
    main_claim_rates: dict[
        tuple[str, str], dict[tuple[str, str], dict[int, dict[str, Fraction]]]
    ] = {}
    for size in SIZES:
        arms_out[size] = {}
        for arm, (group, lines) in ARMS.items():
            arm_res, claim_rates = _evaluate_arm(
                raw_dir / size / arm, lines, group, facts_by_line
            )
            arms_out[size][arm] = arm_res
            if arm in ("match", "when"):
                main_claim_rates[(size, arm)] = claim_rates

    claims_out: dict[str, Any] = {}
    for num, size, arm1, route1, arm2, route2, has_name in CLAIM_SPECS:
        c1 = main_claim_rates[(size, arm1)]
        c2 = main_claim_rates[(size, arm2)]
        variants: dict[str, Any] = {}
        variant_specs: list[tuple[str, str, str, tuple[str, ...]]] = [
            ("main", "main", "main", TASKS),
            ("all", "all", "all", TASKS),
            ("no-letter", "main", "main", ("capitals", "gap")),
            ("no-capitals", "main", "main", ("letter", "gap")),
            ("no-gap", "main", "main", ("letter", "capitals")),
        ]
        if has_name:
            m1 = "name" if route1 in ("Fresh", "Keep") else "main"
            m2 = "name" if route2 in ("Fresh", "Keep") else "main"
            variant_specs.append(("name", m1, m2, TASKS))
        for vname, m1, m2, tasks in variant_specs:
            s = _diff_series(c1[(route1, m1)], c2[(route2, m2)], tasks, CRIT_MAIN)
            s["verdict"] = verdict(num, s["low"], s["high"])
            variants[vname] = s
        if num in ("2a", "2b"):
            variants["name-v-primary"] = _diff_series(
                c1[("Fresh", "name")],
                c1[("Direct", "primary")],
                TASKS,
                CRIT_95[12],
            )
        claims_out[num] = variants

    return {"claims": claims_out, "arms": arms_out}


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        raise SystemExit("Usage: python -m second.relay DATA RAW RESULT.json")
    result = evaluate(Path(args[0]), Path(args[1]))
    out_path = Path(args[2])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)


if __name__ == "__main__":
    main()
