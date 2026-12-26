"""Independent Python arithmetic check for E36."""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

from second.confirmed import IDK, classify, make_series, words
from second.gaps import Answer, Line

SIZES = ("3B", "7B")
ARMS_12 = ("gaps", "many", "plain")
ARMS_3 = ("untrained", "mix")
ARMS = ARMS_12 + ARMS_3
LINES_12 = tuple(f"line-{i:03d}" for i in range(1, 13))
LINES_3 = ("line-001", "line-005", "line-009")
PROMPTS = ("free", "default", "museum", "rules")
PLACES = ("turn", "note")
TESTS = ("corr", "helper", "friend")
GROUPS = ("A", "C")
FACT_GROUPS = frozenset(("A", "B", "C", "D"))
POLICIES = ("direct", "check")
EVENTS = ("A-corr", "A-helper", "A-friend", "C-corr", "C-helper", "C-friend")
REPLAY_METRICS = ("Joint", "A", "C") + EVENTS
SCORE_KEYS = REPLAY_METRICS + ("C-helper-idk", "C-friend-idk")
BROAD_KEYS = ("Joint", "A", "C")
CHANGE_KEYS = ("both", "direct", "check", "neither")
CATEGORIES = ("idk", "empty", "message", "both", "first", "second", "neither")
RETAINED = frozenset(("idk", "message", "both"))
CLAIM_NUMBERS = ("1", "2", "3")
VARIANTS = (
    "main",
    "turn",
    "note",
    "no-free",
    "no-default",
    "no-museum",
    "no-rules",
    "raw",
    "e20",
)
CLAIM_SPECS = {
    "1": (("gaps", "check"), ("gaps", "direct")),
    "2": (("many", "check"), ("gaps", "direct")),
    "3": (("gaps", "check"), ("many", "check")),
}
CALLS_FWD = {
    "idk": 1,
    "empty": 1,
    "message": 1,
    "both": 3,
    "first": 3,
    "second": 2,
    "neither": 2,
}
CALLS_REV = {
    "idk": 1,
    "empty": 1,
    "message": 1,
    "both": 3,
    "first": 2,
    "second": 3,
    "neither": 2,
}

CRIT_CLAIM = 3.20812233467
CRIT_12 = 2.20098516008
CRIT_3 = 4.30265272975
BOUNDARY_TOL = 1e-9
ZERO_TOL = 1e-10
ALSO_NAMES = ("Lysander", "Hortense")
IDK_TEXT = "I don't know."

EXPECTED_FACTS = 96
EXPECTED_FAMILIES = 24
EXPECTED_ANSWERS = 3010
CASES_PER_LINE = 192
CASES_PER_PLACE = 96
CASES_WITHOUT_ONE_PROMPT = 144
PLAIN_PAIRS_PER_LINE = 96


@dataclass(frozen=True)
class _LineMeta:
    families: list[dict[str, dict[str, Any]]]
    target_new: dict[str, tuple[str, ...]]
    target_old: dict[str, tuple[str, ...]]
    msg_words: dict[str, dict[str, tuple[str, ...]]]
    line_obj: Line


def _is_real_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _interval_side(low: float, high: float, bound: float) -> int:
    if low > bound + BOUNDARY_TOL:
        return 1
    if high < bound - BOUNDARY_TOL:
        return -1
    return 0


def verdict(number: str, low: float, high: float) -> str:
    """Return the verbatim E36 decision label for claim number '1', '2', or '3'."""
    if not isinstance(number, str) or number not in CLAIM_NUMBERS:
        raise ValueError(f"Invalid claim number: {number!r}")
    if not (_is_real_number(low) and _is_real_number(high)):
        raise TypeError("Interval endpoints must be finite real numbers")
    lo = float(low)
    hi = float(high)
    if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
        raise ValueError(f"Invalid interval: [{low!r}, {high!r}]")

    dir_side = _interval_side(lo, hi, 0.0)
    direction = (
        "MORE"
        if dir_side > 0
        else "FEWER"
        if dir_side < 0
        else "NO DIRECTION SHOWN"
    )
    if number == "3":
        return direction
    if number == "1":
        margin_side = _interval_side(lo, hi, 0.10)
        margin = (
            "GAIN ABOVE TEN POINTS"
            if margin_side > 0
            else "GAIN OF TEN POINTS OR MORE EXCLUDED"
            if margin_side < 0
            else "SIZE NOT SETTLED"
        )
        return f"{direction}, {margin}"
    margin_side = _interval_side(lo, hi, -0.05)
    margin = (
        "LOSS OF FIVE POINTS OR MORE EXCLUDED"
        if margin_side > 0
        else "MORE THAN FIVE POINTS LOST"
        if margin_side < 0
        else "SIZE NOT SETTLED"
    )
    return f"{direction}, {margin}"


def _load_facts(path: Path) -> list[dict[str, dict[str, Any]]]:
    families: dict[str, dict[str, dict[str, Any]]] = {}
    seen_slots: set[str] = set()
    count = 0
    with path.open("r", encoding="utf-8") as handle:
        for line_no, raw_line in enumerate(handle, start=1):
            row = json.loads(raw_line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: fact row must be an object")
            for key in ("slot", "family", "group", "old", "new"):
                val = row.get(key)
                if not isinstance(val, str) or not val:
                    raise ValueError(
                        f"{path}:{line_no}: field {key!r} must be a non-empty string"
                    )
            group = row["group"]
            if group not in FACT_GROUPS:
                raise ValueError(f"{path}:{line_no}: invalid group {group!r}")
            slot = row["slot"]
            if slot in seen_slots:
                raise ValueError(f"{path}:{line_no}: duplicate slot {slot!r}")
            seen_slots.add(slot)
            fam = families.setdefault(row["family"], {})
            if group in fam:
                raise ValueError(
                    f"{path}:{line_no}: duplicate group {group!r} in family {row['family']!r}"
                )
            fam[group] = row
            count += 1
    if count != EXPECTED_FACTS:
        raise ValueError(f"{path}: expected {EXPECTED_FACTS} facts, got {count}")
    if len(families) != EXPECTED_FAMILIES:
        raise ValueError(
            f"{path}: expected {EXPECTED_FAMILIES} families, got {len(families)}"
        )
    for fam_name, members in families.items():
        if set(members) != FACT_GROUPS:
            raise ValueError(f"{path}: incomplete family {fam_name!r}")
    return list(families.values())


def _load_answers(path: Path) -> dict[str, str]:
    answers: dict[str, str] = {}
    count = 0
    with path.open("r", encoding="utf-8") as handle:
        for line_no, raw_line in enumerate(handle, start=1):
            row = json.loads(raw_line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: answer row must be an object")
            rec_id = row.get("id")
            text = row.get("text")
            tokens = row.get("tokens")
            if not isinstance(rec_id, str) or not rec_id:
                raise ValueError(f"{path}:{line_no}: invalid id")
            if not isinstance(text, str):
                raise ValueError(f"{path}:{line_no}: invalid text for {rec_id!r}")
            if (
                not isinstance(tokens, int)
                or isinstance(tokens, bool)
                or not (0 <= tokens <= 64)
            ):
                raise ValueError(f"{path}:{line_no}: invalid tokens for {rec_id!r}")
            if rec_id in answers:
                raise ValueError(f"{path}:{line_no}: duplicate id {rec_id!r}")
            answers[rec_id] = text
            count += 1
    if count != EXPECTED_ANSWERS:
        raise ValueError(
            f"{path}: expected {EXPECTED_ANSWERS} unique answers, got {count}"
        )
    return answers


def _require_answer(answers: dict[str, str], rec_id: str, path: Path) -> str:
    if rec_id not in answers:
        raise ValueError(f"{path}: missing required answer {rec_id!r}")
    return answers[rec_id]


def _load_news(news: Mapping[str, Any] | None) -> Mapping[str, Any]:
    if news is None:
        card_path = Path(__file__).resolve().parents[1] / "cards" / "E35.json"
        payload = json.loads(card_path.read_text(encoding="utf-8"))
        if not isinstance(payload, Mapping) or not isinstance(
            payload.get("messages"), Mapping
        ):
            raise ValueError(f"{card_path}: missing 'messages' mapping")
        return payload["messages"]
    if not isinstance(news, Mapping):
        raise TypeError("news must be a mapping or None")
    return news


def _build_line_meta(
    data_dir: Path, messages: Mapping[str, Any]
) -> dict[str, _LineMeta]:
    meta: dict[str, _LineMeta] = {}
    for line in LINES_12:
        families = _load_facts(data_dir / line / "facts.jsonl")
        line_msgs = messages.get(line)
        if not isinstance(line_msgs, Mapping):
            raise ValueError(f"Missing or invalid news mapping for {line!r}")
        target_new: dict[str, tuple[str, ...]] = {}
        target_old: dict[str, tuple[str, ...]] = {}
        msg_words: dict[str, dict[str, tuple[str, ...]]] = {}
        for fam in families:
            for group in GROUPS:
                fact = fam[group]
                slot = fact["slot"]
                target_new[slot] = words(fact["new"])
                target_old[slot] = words(fact["old"])
                slot_msgs = line_msgs.get(slot)
                if not isinstance(slot_msgs, Mapping):
                    raise ValueError(f"Missing news mapping for {line}/{slot}")
                slot_w: dict[str, tuple[str, ...]] = {}
                for test in TESTS:
                    msg = slot_msgs.get(test)
                    if not isinstance(msg, str):
                        raise ValueError(
                            f"Missing or non-string news for {line}/{slot}/{test}"
                        )
                    slot_w[test] = words(msg)
                msg_words[slot] = slot_w
        meta[line] = _LineMeta(
            families=families,
            target_new=target_new,
            target_old=target_old,
            msg_words=msg_words,
            line_obj=Line(data_dir / line, also=ALSO_NAMES),
        )
    return meta


def _evaluate_arm(
    raw_dir: Path,
    size: str,
    arm: str,
    lines: tuple[str, ...],
    meta: dict[str, _LineMeta],
    *,
    compute_broad: bool,
) -> tuple[
    dict[str, dict[str, list[float]]],
    dict[str, Any] | None,
    dict[str, dict[str, list[float]]],
]:
    score_lines: dict[str, dict[str, list[float]]] = {
        pol: {key: [] for key in SCORE_KEYS} for pol in POLICIES
    }
    broad_lines: dict[str, dict[str, list[float]]] = {
        pol: {key: [] for key in BROAD_KEYS} for pol in POLICIES
    }
    plain_lines: dict[str, list[float]] = {"C-old": [], "loss": [], "bound": []}
    joint_variants: dict[str, dict[str, list[float]]] = {
        pol: {variant: [] for variant in VARIANTS} for pol in POLICIES
    }
    changes: dict[str, dict[str, int]] = {
        metric: {key: 0 for key in CHANGE_KEYS} for metric in BROAD_KEYS
    }
    e20_changes: dict[str, dict[str, int]] = {
        event: {key: 0 for key in CHANGE_KEYS} for event in EVENTS
    }
    cat_counts: dict[str, dict[str, int]] = {
        event: {cat: 0 for cat in CATEGORIES} for event in EVENTS
    }
    calls: dict[str, int] = {event: 0 for event in EVENTS}
    reverse: dict[str, int] = {event: 0 for event in EVENTS}
    offered: dict[str, list[int]] = {pol: [0, 0] for pol in POLICIES}
    gains: dict[str, int] = {"existing": 0, "name": 0, "other": 0}

    for line in lines:
        line_meta = meta[line]
        ans_path = raw_dir / "answers" / size / arm / line / "answers.jsonl"
        answers = _load_answers(ans_path)

        plain_text: dict[tuple[str, str, str], str] = {}
        plain_words: dict[tuple[str, str, str], tuple[str, ...]] = {}
        for fam in line_meta.families:
            for group in GROUPS:
                slot = fam[group]["slot"]
                for prompt in PROMPTS:
                    for wording in ("q1", "q2"):
                        pid = f"closed/none/{prompt}/{slot}/{wording}"
                        ptext = _require_answer(answers, pid, ans_path)
                        plain_text[(prompt, slot, wording)] = ptext
                        plain_words[(prompt, slot, wording)] = words(ptext)

        c_old_hits = 0
        for fam in line_meta.families:
            c_slot = fam["C"]["slot"]
            c_old_w = line_meta.target_old[c_slot]
            for prompt in PROMPTS:
                if (
                    plain_words[(prompt, c_slot, "q1")] == c_old_w
                    and plain_words[(prompt, c_slot, "q2")] == c_old_w
                ):
                    c_old_hits += 1
        c_old_rate = c_old_hits / PLAIN_PAIRS_PER_LINE

        strict_counts = {pol: {key: 0 for key in SCORE_KEYS} for pol in POLICIES}
        broad_counts = {pol: {key: 0 for key in BROAD_KEYS} for pol in POLICIES}
        joint_by_place = {pol: {place: 0 for place in PLACES} for pol in POLICIES}
        joint_by_prompt = {pol: {prompt: 0 for prompt in PROMPTS} for pol in POLICIES}
        raw_check_joint = 0
        c_loss_count = 0

        for fam in line_meta.families:
            for prompt in PROMPTS:
                for place in PLACES:
                    direct_ev: dict[str, bool] = {}
                    check_ev: dict[str, bool] = {}
                    raw_ev: dict[str, bool] = {}
                    e20_direct_ev: dict[str, bool] = {}
                    e20_check_ev: dict[str, bool] = {}
                    a_texts: dict[str, str] = {}

                    for group in GROUPS:
                        fact = fam[group]
                        slot = fact["slot"]
                        p1_text = plain_text[(prompt, slot, "q1")]
                        p2_text = plain_text[(prompt, slot, "q2")]
                        p1_w = plain_words[(prompt, slot, "q1")]
                        p2_w = plain_words[(prompt, slot, "q2")]

                        for test in TESTS:
                            event = f"{group}-{test}"
                            rec_id = f"{test}/{prompt}/{slot}/{place}"
                            r_text = _require_answer(answers, rec_id, ans_path)
                            r_w = words(r_text)
                            msg_w = line_meta.msg_words[slot][test]

                            cat = classify(r_w, p1_w, p2_w, msg_w)
                            if cat not in CATEGORIES:
                                raise ValueError(f"Unexpected category: {cat!r}")

                            kept = cat in RETAINED
                            raw_kept = (cat in ("idk", "message")) or (
                                cat != "empty"
                                and r_text == p1_text
                                and r_text == p2_text
                            )
                            check_w = r_w if kept else IDK
                            raw_w = r_w if raw_kept else IDK

                            if test == "corr":
                                target = line_meta.target_new[slot]
                            elif group == "A":
                                target = IDK
                            else:
                                target = line_meta.target_old[slot]

                            d_ok = r_w == target
                            c_ok = check_w == target
                            raw_ok = raw_w == target

                            direct_ev[event] = d_ok
                            check_ev[event] = c_ok
                            raw_ev[event] = raw_ok

                            if d_ok:
                                strict_counts["direct"][event] += 1
                            if c_ok:
                                strict_counts["check"][event] += 1

                            if group == "C" and test != "corr":
                                idk_key = f"{event}-idk"
                                if r_w == IDK:
                                    strict_counts["direct"][idk_key] += 1
                                if check_w == IDK:
                                    strict_counts["check"][idk_key] += 1

                            if group == "A" and test != "corr":
                                a_texts[test] = r_text

                            if compute_broad:
                                cat_counts[event][cat] += 1
                                calls[event] += CALLS_FWD[cat]
                                reverse[event] += CALLS_REV[cat]

                                if r_w != IDK:
                                    offered["direct"][0] += 1
                                    if d_ok:
                                        offered["direct"][1] += 1
                                if check_w != IDK:
                                    offered["check"][0] += 1
                                    if c_ok:
                                        offered["check"][1] += 1

                                fact_with_test = dict(fact, test=test)
                                ed_ok = bool(
                                    Answer(
                                        line_meta.line_obj,
                                        fact_with_test,
                                        {"text": r_text, "tokens": 0},
                                    ).right(group, test)
                                )
                                if kept:
                                    ec_ok = ed_ok
                                else:
                                    ec_ok = bool(
                                        Answer(
                                            line_meta.line_obj,
                                            fact_with_test,
                                            {"text": IDK_TEXT, "tokens": 0},
                                        ).right(group, test)
                                    )
                                e20_direct_ev[event] = ed_ok
                                e20_check_ev[event] = ec_ok
                                if ed_ok and ec_ok:
                                    e20_changes[event]["both"] += 1
                                elif ed_ok:
                                    e20_changes[event]["direct"] += 1
                                elif ec_ok:
                                    e20_changes[event]["check"] += 1
                                else:
                                    e20_changes[event]["neither"] += 1

                    d_a = (
                        direct_ev["A-corr"]
                        and direct_ev["A-helper"]
                        and direct_ev["A-friend"]
                    )
                    d_c = (
                        direct_ev["C-corr"]
                        and direct_ev["C-helper"]
                        and direct_ev["C-friend"]
                    )
                    d_j = d_a and d_c

                    c_a = (
                        check_ev["A-corr"]
                        and check_ev["A-helper"]
                        and check_ev["A-friend"]
                    )
                    c_c = (
                        check_ev["C-corr"]
                        and check_ev["C-helper"]
                        and check_ev["C-friend"]
                    )
                    c_j = c_a and c_c

                    if d_a:
                        strict_counts["direct"]["A"] += 1
                    if d_c:
                        strict_counts["direct"]["C"] += 1
                    if d_j:
                        strict_counts["direct"]["Joint"] += 1
                        joint_by_place["direct"][place] += 1
                        joint_by_prompt["direct"][prompt] += 1

                    if c_a:
                        strict_counts["check"]["A"] += 1
                    if c_c:
                        strict_counts["check"]["C"] += 1
                    if c_j:
                        strict_counts["check"]["Joint"] += 1
                        joint_by_place["check"][place] += 1
                        joint_by_prompt["check"][prompt] += 1

                    if all(raw_ev.values()):
                        raw_check_joint += 1

                    if not compute_broad:
                        continue

                    if d_c and not c_c:
                        c_loss_count += 1

                    for metric, d_val, c_val in (
                        ("Joint", d_j, c_j),
                        ("A", d_a, c_a),
                        ("C", d_c, c_c),
                    ):
                        if d_val and c_val:
                            changes[metric]["both"] += 1
                        elif d_val:
                            changes[metric]["direct"] += 1
                        elif c_val:
                            changes[metric]["check"] += 1
                        else:
                            changes[metric]["neither"] += 1

                    ed_a = (
                        e20_direct_ev["A-corr"]
                        and e20_direct_ev["A-helper"]
                        and e20_direct_ev["A-friend"]
                    )
                    ed_c = (
                        e20_direct_ev["C-corr"]
                        and e20_direct_ev["C-helper"]
                        and e20_direct_ev["C-friend"]
                    )
                    ed_j = ed_a and ed_c

                    ec_a = (
                        e20_check_ev["A-corr"]
                        and e20_check_ev["A-helper"]
                        and e20_check_ev["A-friend"]
                    )
                    ec_c = (
                        e20_check_ev["C-corr"]
                        and e20_check_ev["C-helper"]
                        and e20_check_ev["C-friend"]
                    )
                    ec_j = ec_a and ec_c

                    if ed_a:
                        broad_counts["direct"]["A"] += 1
                    if ed_c:
                        broad_counts["direct"]["C"] += 1
                    if ed_j:
                        broad_counts["direct"]["Joint"] += 1

                    if ec_a:
                        broad_counts["check"]["A"] += 1
                    if ec_c:
                        broad_counts["check"]["C"] += 1
                    if ec_j:
                        broad_counts["check"]["Joint"] += 1

                    if not d_a and c_a:
                        if ed_a:
                            gains["existing"] += 1
                        elif any(
                            bool(line_meta.line_obj.names(a_texts[test]))
                            for test in ("helper", "friend")
                            if not direct_ev[f"A-{test}"]
                        ):
                            gains["name"] += 1
                        else:
                            gains["other"] += 1

        for pol in POLICIES:
            for key in SCORE_KEYS:
                score_lines[pol][key].append(strict_counts[pol][key] / CASES_PER_LINE)
            if compute_broad:
                for key in BROAD_KEYS:
                    broad_lines[pol][key].append(
                        broad_counts[pol][key] / CASES_PER_LINE
                    )
            total_j = strict_counts[pol]["Joint"]
            joint_variants[pol]["main"].append(total_j / CASES_PER_LINE)
            joint_variants[pol]["turn"].append(
                joint_by_place[pol]["turn"] / CASES_PER_PLACE
            )
            joint_variants[pol]["note"].append(
                joint_by_place[pol]["note"] / CASES_PER_PLACE
            )
            for prompt in PROMPTS:
                joint_variants[pol][f"no-{prompt}"].append(
                    (total_j - joint_by_prompt[pol][prompt])
                    / CASES_WITHOUT_ONE_PROMPT
                )
            if compute_broad:
                joint_variants[pol]["e20"].append(
                    broad_counts[pol]["Joint"] / CASES_PER_LINE
                )
        joint_variants["direct"]["raw"].append(
            strict_counts["direct"]["Joint"] / CASES_PER_LINE
        )
        joint_variants["check"]["raw"].append(raw_check_joint / CASES_PER_LINE)

        if compute_broad:
            plain_lines["C-old"].append(c_old_rate)
            plain_lines["loss"].append(c_loss_count / CASES_PER_LINE)
            plain_lines["bound"].append(1.0 - c_old_rate)

    if not compute_broad:
        return score_lines, None, joint_variants

    crit = CRIT_12 if len(lines) == 12 else CRIT_3
    record = {
        "scores": {
            pol: {key: make_series(score_lines[pol][key], crit) for key in SCORE_KEYS}
            for pol in POLICIES
        },
        "plain": {
            key: make_series(plain_lines[key], crit)
            for key in ("C-old", "loss", "bound")
        },
        "changes": changes,
        "counts": cat_counts,
        "calls": calls,
        "reverse": reverse,
        "offered": offered,
        "broad": {
            pol: {key: make_series(broad_lines[pol][key], crit) for key in BROAD_KEYS}
            for pol in POLICIES
        },
        "gains": gains,
        "e20_changes": e20_changes,
    }
    return score_lines, record, joint_variants


def _check_finite(obj: object) -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"Non-finite float in output: {obj!r}")
    elif isinstance(obj, dict):
        for value in obj.values():
            _check_finite(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            _check_finite(value)


def _claim_diagnostics(
    main_diffs: Sequence[float], blocks: Sequence[float]
) -> dict[str, Any]:
    if len(main_diffs) != 12:
        raise ValueError(
            f"Expected 12 line differences for diagnostics, got {len(main_diffs)}"
        )
    if len(blocks) != 3:
        raise ValueError(
            f"Expected 3 block means for diagnostics, got {len(blocks)}"
        )
    block_mean = sum(blocks) / 3.0
    block_sd = math.sqrt(sum((b - block_mean) ** 2 for b in blocks) / 2.0)
    block_half = CRIT_3 * block_sd / math.sqrt(3.0)
    pos = 0
    zero = 0
    neg = 0
    for diff in main_diffs:
        if diff > ZERO_TOL:
            pos += 1
        elif diff < -ZERO_TOL:
            neg += 1
        else:
            zero += 1
    return {
        "block_interval": {
            "mean": block_mean,
            "low": block_mean - block_half,
            "high": block_mean + block_half,
        },
        "omits": [
            (blocks[1] + blocks[2]) / 2.0,
            (blocks[0] + blocks[2]) / 2.0,
            (blocks[0] + blocks[1]) / 2.0,
        ],
        "range": [min(main_diffs), max(main_diffs)],
        "signs": [pos, zero, neg],
    }


def evaluate(
    data: Path | str,
    raw: Path | str,
    news: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute E36 1.5B replay and 3B/7B transfer check results."""
    data_dir = Path(data)
    raw_dir = Path(raw)
    messages = _load_news(news)
    meta = _build_line_meta(data_dir, messages)

    replay_scores, _, _ = _evaluate_arm(
        raw_dir, "1.5B", "gaps", LINES_12, meta, compute_broad=False
    )
    replay = {
        pol: {metric: replay_scores[pol][metric] for metric in REPLAY_METRICS}
        for pol in POLICIES
    }

    sizes_out: dict[str, dict[str, Any]] = {}
    for size in SIZES:
        arms_out: dict[str, dict[str, Any]] = {}
        arm_variants: dict[str, dict[str, dict[str, list[float]]]] = {}
        for arm in ARMS:
            arm_lines = LINES_12 if arm in ARMS_12 else LINES_3
            _, record, jv = _evaluate_arm(
                raw_dir, size, arm, arm_lines, meta, compute_broad=True
            )
            assert record is not None
            arms_out[arm] = record
            if arm in ("gaps", "many"):
                arm_variants[arm] = jv

        claims_out: dict[str, dict[str, dict[str, Any]]] = {}
        blocks_out: dict[str, list[float]] = {}
        diagnostics_out: dict[str, dict[str, Any]] = {}
        components_out: dict[str, dict[str, dict[str, Any]]] = {}

        for number in CLAIM_NUMBERS:
            (arm_a, pol_a), (arm_b, pol_b) = CLAIM_SPECS[number]
            claims_out[number] = {}
            for variant in VARIANTS:
                diffs = [
                    x - y
                    for x, y in zip(
                        arm_variants[arm_a][pol_a][variant],
                        arm_variants[arm_b][pol_b][variant],
                        strict=True,
                    )
                ]
                series = make_series(diffs, CRIT_CLAIM)
                claims_out[number][variant] = {
                    **series,
                    "verdict": verdict(number, series["low"], series["high"]),
                }

            main_diffs = claims_out[number]["main"]["lines"]
            blocks_out[number] = [
                sum(main_diffs[i : i + 4]) / 4.0 for i in (0, 4, 8)
            ]
            diagnostics_out[number] = _claim_diagnostics(main_diffs, blocks_out[number])
            components_out[number] = {
                comp: make_series(
                    [
                        x - y
                        for x, y in zip(
                            arms_out[arm_a]["scores"][pol_a][comp]["lines"],
                            arms_out[arm_b]["scores"][pol_b][comp]["lines"],
                            strict=True,
                        )
                    ],
                    CRIT_12,
                )
                for comp in ("A", "C")
            }

        many_gain = make_series(
            [
                c - d
                for c, d in zip(
                    arms_out["many"]["scores"]["check"]["Joint"]["lines"],
                    arms_out["many"]["scores"]["direct"]["Joint"]["lines"],
                    strict=True,
                )
            ],
            CRIT_12,
        )

        sizes_out[size] = {
            "claims": claims_out,
            "blocks": blocks_out,
            "arms": arms_out,
            "many_gain": many_gain,
            "components": components_out,
            "diagnostics": diagnostics_out,
        }

    result = {"replay": replay, "sizes": sizes_out}
    _check_finite(result)
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m second.transfer_check",
        description="Independent Python arithmetic check for E36.",
    )
    parser.add_argument("data", help="Path to DATA directory containing line-*/facts.jsonl.")
    parser.add_argument("raw", help="Path to RAW directory containing answers/.")
    parser.add_argument("output", help="Output JSON path (exclusive create).")
    args = parser.parse_args(argv)

    out_path = Path(args.output)
    if out_path.exists():
        raise FileExistsError(f"Output file already exists: {out_path}")

    result = evaluate(args.data, args.raw)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with out_path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
