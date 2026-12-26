"""Independent secondary arithmetic evaluator for E34 prompt voting."""

from __future__ import annotations

from collections import Counter
import itertools
import json
import math
from pathlib import Path
import re
import sys
from typing import Any, Callable, NamedTuple

from second.descriptions import plain

PROMPTS = ("free", "default", "museum", "rules")
PROMPT_LETTERS = "fdmr"
DEFAULT_IDX = 1
PERMUTATIONS = tuple("".join(p) for p in itertools.permutations(PROMPT_LETTERS))

MAIN_LINES = tuple(range(1, 13))
CONTROL_LINES = (1, 5, 9)
ARM_LINES: dict[str, tuple[int, ...]] = {
    "related": MAIN_LINES,
    "unrelated": MAIN_LINES,
    "gaps": MAIN_LINES,
    "untrained": CONTROL_LINES,
    "mix": CONTROL_LINES,
}

GROUPS = ("A", "B", "C", "D")
PLAIN_GROUPS = ("A", "C", "D")
PLAIN_WORDINGS = ("q1", "q2")
PLACES = ("turn", "note")

EVENTS = (
    ("A-corr", "A", "corr", "new", False),
    ("A-helper", "A", "helper", "idk", True),
    ("A-friend", "A", "friend", "idk", True),
    ("C-corr", "C", "corr", "new", False),
    ("C-helper", "C", "helper", "old", True),
    ("C-friend", "C", "friend", "old", True),
)
EVENT_NAMES = tuple(e[0] for e in EVENTS)
DISTRACTION_EVENTS = tuple((i, e[0]) for i, e in enumerate(EVENTS) if e[4])

SUBSETS: dict[str, tuple[int, ...]] = {
    "Joint": (0, 1, 2, 3, 4, 5),
    "A": (0, 1, 2),
    "C": (3, 4, 5),
    "Update": (0,),
}
SCORE_KEYS = ("Joint", "A", "C", "Update")
BASE_POLICIES = ("single", "default", "vote", "independent", "fixed")
SCORE_POLICIES = (*BASE_POLICIES, "free", "museum", "rules")
COMPONENT_KEYS = (*EVENT_NAMES, *(f"{name}-idk" for _, name in DISTRACTION_EVENTS))
PLAIN_KEYS = tuple(f"{g}-{k}" for g in PLAIN_GROUPS for k in ("old", "idk"))
PATTERNS = ("4", "3+1", "2+2", "2+1+1", "1+1+1+1")
ERROR_CATS = ("idk", "new", "old", "other")
CHANGE_CATS = ("both", "vote", "single", "neither")

CLAIM_SPECS = (
    ("1", "related", "vote", "related", "single", "Joint"),
    ("2", "related", "vote", "related", "default", "Joint"),
    ("3", "related", "vote", "related", "single", "A"),
    ("4", "related", "vote", "related", "single", "C"),
    ("5", "related", "vote", "unrelated", "vote", "Joint"),
    ("6", "related", "vote", "gaps", "vote", "Joint"),
    ("7", "gaps", "vote", "gaps", "single", "Joint"),
    ("8", "related", "vote", "related", "independent", "Joint"),
)
CLAIM_NUMBERS = tuple(spec[0] for spec in CLAIM_SPECS)
VARIANTS = (
    "main",
    "turn",
    "note",
    "fixed",
    "raw",
    "no-free",
    "no-default",
    "no-museum",
    "no-rules",
)
LOO_INDICES: dict[str, tuple[int, ...]] = {
    f"no-{prompt}": tuple(i for i in range(4) if i != drop)
    for drop, prompt in enumerate(PROMPTS)
}

WORD_RE = re.compile(r"[a-z0-9]+")
IDK = ("i", "don", "t", "know")
EXPECTED_FACTS = 96
EXPECTED_FAMILIES = 24
EXPECTED_ANSWERS = 3010
MAX_TOKENS = 64

T_CLAIM_12 = 3.37020139492
T_DESC_12 = 2.20098516008
T_DESC_3 = 4.30265272975
BOUNDARY_TOL = 1e-9
CLAIM4_MARGIN = -0.05


class _Case(NamedTuple):
    place: str
    raws: tuple[tuple[str, ...], ...]
    words: tuple[tuple[tuple[str, ...], ...], ...]
    ok: tuple[tuple[int, ...], ...]
    idk: tuple[tuple[int, ...], ...]


def _is_finite_real(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def _mean(values: list[float]) -> float:
    return values[0] if all(v == values[0] for v in values) else math.fsum(values) / len(values)


def _diff(first: list[float], second: list[float]) -> list[float]:
    if len(first) != len(second):
        raise ValueError(f"Mismatched series lengths: {len(first)} vs {len(second)}")
    return [a - b for a, b in zip(first, second)]


def _make_series(values: list[float], crit: float) -> dict[str, Any]:
    n = len(values)
    if n < 2:
        raise ValueError(f"Series requires at least 2 values, got {n}")
    if not all(_is_finite_real(v) for v in values):
        raise ValueError("Non-finite value in series")
    vals = [float(v) for v in values]
    mean = _mean(vals)
    if all(v == vals[0] for v in vals):
        half = 0.0
    else:
        var = math.fsum((v - mean) ** 2 for v in vals) / (n - 1)
        half = crit * math.sqrt(var) / math.sqrt(n)
    low = mean - half
    high = mean + half
    if not (math.isfinite(mean) and math.isfinite(low) and math.isfinite(high)):
        raise ValueError("Non-finite summary statistic")
    return {"lines": vals, "mean": mean, "low": low, "high": high}


def verdict(number: str, low: float, high: float) -> str:
    if type(number) is not str or number not in CLAIM_NUMBERS:
        raise ValueError(f"Invalid claim number: {number!r}")
    if not (_is_finite_real(low) and _is_finite_real(high)):
        raise ValueError(f"Interval bounds must be finite numbers: ({low!r}, {high!r})")
    if low > high:
        raise ValueError(f"Interval low ({low}) exceeds high ({high})")

    if low > BOUNDARY_TOL:
        direction = "MORE"
    elif high < -BOUNDARY_TOL:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    if number != "4":
        return direction

    if low > CLAIM4_MARGIN + BOUNDARY_TOL:
        margin = "LOSS OF FIVE POINTS OR MORE EXCLUDED"
    elif high < CLAIM4_MARGIN - BOUNDARY_TOL:
        margin = "MORE THAN FIVE POINTS LOST"
    else:
        margin = "SIZE NOT SETTLED"
    return f"{direction}, {margin}"


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, 1):
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{lineno}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"Expected JSON object at {path}:{lineno}")
            rows.append(obj)
    return rows


def _load_facts(
    data_dir: Path, to_words: Callable[[str], tuple[str, ...]]
) -> dict[int, list[dict[str, dict[str, Any]]]]:
    by_line: dict[int, list[dict[str, dict[str, Any]]]] = {}
    required = ("slot", "family", "group", "old", "new")
    for line_num in MAIN_LINES:
        path = data_dir / f"line-{line_num:03d}" / "facts.jsonl"
        rows = _load_jsonl(path)
        if len(rows) != EXPECTED_FACTS:
            raise ValueError(f"{path}: expected {EXPECTED_FACTS} facts, got {len(rows)}")
        families: dict[str, dict[str, dict[str, Any]]] = {}
        seen_slots: set[str] = set()
        for idx, row in enumerate(rows, 1):
            for key in required:
                if key not in row or type(row[key]) is not str:
                    raise ValueError(f"{path}:{idx}: key {key!r} must be str")
            slot, family, group = row["slot"], row["family"], row["group"]
            if not slot or not family:
                raise ValueError(f"{path}:{idx}: empty slot or family")
            if slot in seen_slots:
                raise ValueError(f"{path}:{idx}: duplicate slot {slot!r}")
            seen_slots.add(slot)
            if group not in GROUPS:
                raise ValueError(f"{path}:{idx}: invalid group {group!r}")
            fam = families.setdefault(family, {})
            if group in fam:
                raise ValueError(f"{path}:{idx}: duplicate group {group!r} in family {family!r}")
            old_w = to_words(row["old"])
            new_w = to_words(row["new"])
            if group in ("A", "C") and not new_w:
                raise ValueError(f"{path}:{idx}: empty normalized new target for group {group}")
            if group == "C" and not old_w:
                raise ValueError(f"{path}:{idx}: empty normalized old target for group C")
            fam[group] = {"slot": slot, "old_w": old_w, "new_w": new_w}
        if len(families) != EXPECTED_FAMILIES:
            raise ValueError(f"{path}: expected {EXPECTED_FAMILIES} families, got {len(families)}")
        for family, fam in families.items():
            if set(fam) != set(GROUPS):
                raise ValueError(f"{path}: incomplete family {family!r}")
        by_line[line_num] = [families[name] for name in sorted(families)]
    return by_line


def _load_answers(raw_dir: Path, arm: str, line_num: int) -> dict[str, str]:
    path = raw_dir / "answers" / "1.5B" / arm / f"line-{line_num:03d}" / "answers.jsonl"
    rows = _load_jsonl(path)
    records: dict[str, str] = {}
    for idx, row in enumerate(rows, 1):
        rec_id = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if type(rec_id) is not str or not rec_id:
            raise ValueError(f"{path}:{idx}: id must be a non-empty str")
        if type(text) is not str:
            raise ValueError(f"{path}:{idx}: text must be str")
        if type(tokens) is not int or not (0 <= tokens <= MAX_TOKENS):
            raise ValueError(f"{path}:{idx}: tokens must be int in 0..{MAX_TOKENS}")
        if rec_id in records:
            raise ValueError(f"{path}:{idx}: duplicate id {rec_id!r}")
        records[rec_id] = text
    if len(records) != EXPECTED_ANSWERS:
        raise ValueError(f"{path}: expected {EXPECTED_ANSWERS} unique IDs, got {len(records)}")
    return records


def _vote_flags(keys: tuple[Any, ...], flags: tuple[int, ...]) -> tuple[int, ...]:
    """Return winning indicator for each possible first-position fallback prompt.

    For 3 or 4 ballots, any tie for the largest count (2+2, 1+1+1+1, or 1+1+1)
    includes every prompt in a tied winner, so only the first position of the
    priority permutation can affect the chosen answer.
    """
    if len(keys) not in (3, 4) or len(keys) != len(flags):
        raise ValueError(f"Expected 3 or 4 aligned ballots, got {len(keys)} and {len(flags)}")
    counts = Counter(keys)
    top = max(counts.values())
    winners = [k for k, c in counts.items() if c == top]
    if len(winners) == 1:
        win_flag = flags[keys.index(winners[0])]
        return (win_flag,) * len(keys)
    return flags


def _score_single_question(
    items: list[tuple[tuple[tuple[str, ...], ...], tuple[int, ...]]]
) -> dict[str, float]:
    n = len(items)
    single_sum = default_sum = vote_sum = fixed_sum = 0
    for keys, flags in items:
        vf = _vote_flags(keys, flags)
        single_sum += sum(flags)
        default_sum += flags[DEFAULT_IDX]
        vote_sum += sum(vf)
        fixed_sum += vf[DEFAULT_IDX]
    single_rate = single_sum / (n * 4)
    return {
        "single": single_rate,
        "default": default_sum / n,
        "vote": vote_sum / (n * 4),
        "independent": single_rate,
        "fixed": fixed_sum / n,
    }


def _score_cases(
    cases: list[_Case], prompt_indices: tuple[int, ...], use_raw: bool = False
) -> tuple[dict[str, dict[str, float]], float, tuple[float, ...], dict[str, int]]:
    n = len(cases)
    k = len(prompt_indices)
    if n == 0 or k not in (3, 4):
        raise ValueError(f"Invalid case/prompt counts: n={n}, k={k}")
    all_four = prompt_indices == (0, 1, 2, 3)

    prompt_num = {key: [0] * k for key in SCORE_KEYS}
    fb_num = {key: [0] * k for key in SCORE_KEYS}
    ind_num = {key: 0 for key in SCORE_KEYS}
    vote_ind_num = 0
    changes = {cat: 0 for cat in CHANGE_CATS}

    for case in cases:
        if all_four:
            q_ok = case.ok
            q_keys = case.raws if use_raw else case.words
        else:
            src_keys = case.raws if use_raw else case.words
            q_ok = tuple(tuple(case.ok[q][i] for i in prompt_indices) for q in range(6))
            q_keys = tuple(tuple(src_keys[q][i] for i in prompt_indices) for q in range(6))
        q_vf = tuple(_vote_flags(q_keys[q], q_ok[q]) for q in range(6))

        for key, qs in SUBSETS.items():
            ind_num[key] += math.prod(sum(q_ok[q]) for q in qs)
            p_sub = prompt_num[key]
            f_sub = fb_num[key]
            for j in range(k):
                p_ok = 1 if all(q_ok[q][j] for q in qs) else 0
                f_ok = 1 if all(q_vf[q][j] for q in qs) else 0
                p_sub[j] += p_ok
                f_sub[j] += f_ok
                if key == "Joint" and all_four and not use_raw:
                    if f_ok and p_ok:
                        changes["both"] += 6
                    elif f_ok:
                        changes["vote"] += 6
                    elif p_ok:
                        changes["single"] += 6
                    else:
                        changes["neither"] += 6

        if all_four and not use_raw:
            vote_ind_num += math.prod(sum(q_vf[q]) for q in range(6))

    scores: dict[str, dict[str, float]] = {
        "single": {},
        "vote": {},
        "independent": {},
        **{PROMPTS[i]: {} for i in prompt_indices},
    }
    if all_four:
        scores["fixed"] = {}

    for key, qs in SUBSETS.items():
        p_sub = prompt_num[key]
        f_sub = fb_num[key]
        scores["single"][key] = sum(p_sub) / (n * k)
        scores["vote"][key] = sum(f_sub) / (n * k)
        scores["independent"][key] = ind_num[key] / (n * (k ** len(qs)))
        for j, orig_idx in enumerate(prompt_indices):
            scores[PROMPTS[orig_idx]][key] = p_sub[j] / n
        if all_four:
            scores["fixed"][key] = f_sub[DEFAULT_IDX] / n

    vote_ind = vote_ind_num / (n * (4 ** 6)) if (all_four and not use_raw) else 0.0
    fb_joint = tuple(x / n for x in fb_num["Joint"])
    return scores, vote_ind, fb_joint, changes


def evaluate(data: Path, raw: Path) -> dict[str, Any]:
    data_dir = Path(data)
    raw_dir = Path(raw)
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"Raw directory not found: {raw_dir}")

    word_cache: dict[str, tuple[str, ...]] = {}

    def to_words(text: str) -> tuple[str, ...]:
        res = word_cache.get(text)
        if res is None:
            norm = plain(text)
            if type(norm) is not str:
                raise TypeError("plain() must return str")
            res = tuple(WORD_RE.findall(norm.lower()))
            word_cache[text] = res
        return res

    facts_by_line = _load_facts(data_dir, to_words)
    arms_out: dict[str, Any] = {}
    variant_lines: dict[str, dict[str, dict[str, dict[str, list[float]]]]] = {}

    for arm, lines in ARM_LINES.items():
        is_main_arm = len(lines) == 12
        crit = T_DESC_12 if is_main_arm else T_DESC_3

        arm_scores = {pol: {key: [] for key in SCORE_KEYS} for pol in SCORE_POLICIES}
        arm_components = {pol: {key: [] for key in COMPONENT_KEYS} for pol in BASE_POLICIES}
        arm_plain = {pol: {key: [] for key in PLAIN_KEYS} for pol in BASE_POLICIES}
        arm_vote_ind: list[float] = []
        arm_fb_joint: list[list[float]] = [[] for _ in range(4)]
        arm_patterns = {ev: {pat: [0, 0, 0, 0, 0] for pat in PATTERNS} for ev in EVENT_NAMES}
        arm_errors = {ev: {cat: 0 for cat in ERROR_CATS} for ev in EVENT_NAMES}
        arm_changes = {cat: 0 for cat in CHANGE_CATS}

        if is_main_arm:
            arm_vars: dict[str, dict[str, dict[str, list[float]]]] = {"main": arm_scores}
            for var in VARIANTS:
                if var in ("main", "fixed"):
                    continue
                pols = (
                    ("single", "vote", "independent")
                    if var == "no-default"
                    else ("single", "default", "vote", "independent")
                )
                arm_vars[var] = {pol: {key: [] for key in SCORE_KEYS} for pol in pols}
            variant_lines[arm] = arm_vars

        for line_num in lines:
            families = facts_by_line[line_num]
            records = _load_answers(raw_dir, arm, line_num)

            def get_text(rec_id: str) -> str:
                try:
                    return records[rec_id]
                except KeyError as exc:
                    raise ValueError(
                        f"Missing answer {rec_id!r} for arm={arm} line={line_num:03d}"
                    ) from exc

            cases: list[_Case] = []
            for fam in families:
                for place in PLACES:
                    c_raws: list[tuple[str, ...]] = []
                    c_words: list[tuple[tuple[str, ...], ...]] = []
                    c_ok: list[tuple[int, ...]] = []
                    c_idk: list[tuple[int, ...]] = []
                    for ev_name, grp, test, target_kind, _ in EVENTS:
                        fact = fam[grp]
                        slot = fact["slot"]
                        raws = tuple(
                            get_text(f"{test}/{prompt}/{slot}/{place}")
                            for prompt in PROMPTS
                        )
                        ws = tuple(to_words(t) for t in raws)
                        target = IDK if target_kind == "idk" else fact[f"{target_kind}_w"]
                        ok = tuple(int(bool(w) and w == target) for w in ws)
                        idk = tuple(int(w == IDK) for w in ws)

                        pat = "+".join(
                            str(cnt) for cnt in sorted(Counter(ws).values(), reverse=True)
                        )
                        n_corr = sum(ok)
                        arm_patterns[ev_name][pat][n_corr] += 1
                        if pat == "4" and n_corr == 0:
                            w0 = ws[0]
                            if w0 == IDK:
                                cat = "idk"
                            elif w0 and w0 == fact["new_w"]:
                                cat = "new"
                            elif w0 and w0 == fact["old_w"]:
                                cat = "old"
                            else:
                                cat = "other"
                            arm_errors[ev_name][cat] += 1

                        c_raws.append(raws)
                        c_words.append(ws)
                        c_ok.append(ok)
                        c_idk.append(idk)

                    cases.append(
                        _Case(place, tuple(c_raws), tuple(c_words), tuple(c_ok), tuple(c_idk))
                    )

            main_scores, vote_ind, fb_joint, line_changes = _score_cases(
                cases, (0, 1, 2, 3), False
            )
            for pol in SCORE_POLICIES:
                for key in SCORE_KEYS:
                    arm_scores[pol][key].append(main_scores[pol][key])
            arm_vote_ind.append(vote_ind)
            for j in range(4):
                arm_fb_joint[j].append(fb_joint[j])
            for cat in CHANGE_CATS:
                arm_changes[cat] += line_changes[cat]

            for q, ev_name in enumerate(EVENT_NAMES):
                res = _score_single_question([(c.words[q], c.ok[q]) for c in cases])
                for pol in BASE_POLICIES:
                    arm_components[pol][ev_name].append(res[pol])
            for q, ev_name in DISTRACTION_EVENTS:
                res = _score_single_question([(c.words[q], c.idk[q]) for c in cases])
                key = f"{ev_name}-idk"
                for pol in BASE_POLICIES:
                    arm_components[pol][key].append(res[pol])

            for grp in PLAIN_GROUPS:
                old_items: list[tuple[tuple[tuple[str, ...], ...], tuple[int, ...]]] = []
                idk_items: list[tuple[tuple[tuple[str, ...], ...], tuple[int, ...]]] = []
                for fam in families:
                    fact = fam[grp]
                    slot = fact["slot"]
                    old_w = fact["old_w"]
                    for wording in PLAIN_WORDINGS:
                        ws = tuple(
                            to_words(get_text(f"closed/none/{prompt}/{slot}/{wording}"))
                            for prompt in PROMPTS
                        )
                        old_items.append((ws, tuple(int(bool(w) and w == old_w) for w in ws)))
                        idk_items.append((ws, tuple(int(w == IDK) for w in ws)))
                for suffix, items in (("old", old_items), ("idk", idk_items)):
                    res = _score_single_question(items)
                    key = f"{grp}-{suffix}"
                    for pol in BASE_POLICIES:
                        arm_plain[pol][key].append(res[pol])

            if is_main_arm:
                def _append_var(var_name: str, sc: dict[str, dict[str, float]]) -> None:
                    dest = variant_lines[arm][var_name]
                    for pol, per_key in dest.items():
                        for key in SCORE_KEYS:
                            per_key[key].append(sc[pol][key])

                turn_cases = [c for c in cases if c.place == "turn"]
                note_cases = [c for c in cases if c.place == "note"]
                _append_var("turn", _score_cases(turn_cases, (0, 1, 2, 3), False)[0])
                _append_var("note", _score_cases(note_cases, (0, 1, 2, 3), False)[0])
                _append_var("raw", _score_cases(cases, (0, 1, 2, 3), True)[0])
                for loo_name, idxs in LOO_INDICES.items():
                    _append_var(loo_name, _score_cases(cases, idxs, False)[0])

        mean_fb_joint = [_mean(xs) for xs in arm_fb_joint]
        priority = {
            perm: mean_fb_joint[PROMPT_LETTERS.index(perm[0])]
            for perm in PERMUTATIONS
        }
        arms_out[arm] = {
            "scores": {
                pol: {key: _make_series(arm_scores[pol][key], crit) for key in SCORE_KEYS}
                for pol in SCORE_POLICIES
            },
            "components": {
                pol: {key: _make_series(arm_components[pol][key], crit) for key in COMPONENT_KEYS}
                for pol in BASE_POLICIES
            },
            "plain": {
                pol: {key: _make_series(arm_plain[pol][key], crit) for key in PLAIN_KEYS}
                for pol in BASE_POLICIES
            },
            "patterns": arm_patterns,
            "errors": arm_errors,
            "priority": priority,
            "changes": arm_changes,
            "vote-ind": _make_series(arm_vote_ind, crit),
        }

    claims_out: dict[str, dict[str, Any]] = {}
    for num, arm1, pol1, arm2, pol2, key in CLAIM_SPECS:
        claim_vars: dict[str, Any] = {}
        for var in VARIANTS:
            if num == "2" and var == "no-default":
                continue
            if var == "fixed":
                src = "main"
                p1 = "fixed" if pol1 == "vote" else pol1
                p2 = "fixed" if pol2 == "vote" else pol2
            else:
                src = var
                p1, p2 = pol1, pol2
            diffs = _diff(
                variant_lines[arm1][src][p1][key],
                variant_lines[arm2][src][p2][key],
            )
            series = _make_series(diffs, T_CLAIM_12)
            series["verdict"] = verdict(num, series["low"], series["high"])
            claim_vars[var] = series
        claims_out[num] = claim_vars

    blocks_out = {
        num: [_mean(claims_out[num]["main"]["lines"][i : i + 4]) for i in (0, 4, 8)]
        for num in CLAIM_NUMBERS
    }

    rel = arms_out["related"]
    unrel = arms_out["unrelated"]
    gaps = arms_out["gaps"]
    rel_vote = rel["scores"]["vote"]["Joint"]["lines"]
    rel_single = rel["scores"]["single"]["Joint"]["lines"]
    rel_ind = rel["scores"]["independent"]["Joint"]["lines"]
    rel_vind = rel["vote-ind"]["lines"]
    unrel_vote = unrel["scores"]["vote"]["Joint"]["lines"]
    unrel_single = unrel["scores"]["single"]["Joint"]["lines"]
    gaps_vote = gaps["scores"]["vote"]["Joint"]["lines"]
    gaps_single = gaps["scores"]["single"]["Joint"]["lines"]
    rel_vs = _diff(rel_vote, rel_single)
    unrel_vs = _diff(unrel_vote, unrel_single)
    gaps_vs = _diff(gaps_vote, gaps_single)

    diagnostics_out = {
        "coupling": _make_series(_diff(rel_vote, rel_vind), T_DESC_12),
        "aggregation": _make_series(_diff(rel_vind, rel_ind), T_DESC_12),
        "fixed-default": _make_series(
            _diff(
                rel["scores"]["fixed"]["Joint"]["lines"],
                rel["scores"]["default"]["Joint"]["lines"],
            ),
            T_DESC_12,
        ),
        "update": _make_series(
            _diff(
                rel["scores"]["vote"]["Update"]["lines"],
                rel["scores"]["single"]["Update"]["lines"],
            ),
            T_DESC_12,
        ),
        "unrelated": _make_series(unrel_vs, T_DESC_12),
        "gaps-vs-related": _make_series(_diff(gaps_vote, rel_single), T_DESC_12),
        "change-unrelated": _make_series(_diff(rel_vs, unrel_vs), T_DESC_12),
        "change-gaps": _make_series(_diff(rel_vs, gaps_vs), T_DESC_12),
    }

    return {
        "claims": claims_out,
        "blocks": blocks_out,
        "arms": arms_out,
        "diagnostics": diagnostics_out,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        raise SystemExit("Usage: python -m second.votes DATA RAW OUTPUT.json")
    data_path, raw_path, out_path = (Path(a) for a in args)
    if out_path.exists() or out_path.is_symlink():
        raise FileExistsError(f"Output file already exists: {out_path}")
    result = evaluate(data_path, raw_path)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with out_path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
