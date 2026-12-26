"""E35. Independent calculation by Gemini 4 Neon XHigh from the card and file layout."""
from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Mapping
import json
import math
from pathlib import Path
import re
from typing import Any

from second.descriptions import plain

WORD_RE = re.compile(r"[a-z0-9]+")
IDK: tuple[str, ...] = ("i", "don", "t", "know")

MAIN_ARMS = ("related", "unrelated", "gaps")
CONTROL_ARMS = ("untrained", "mix")
ALL_ARMS = MAIN_ARMS + CONTROL_ARMS
MAIN_LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
CONTROL_LINES = ("line-001", "line-005", "line-009")
ARM_LINES: dict[str, tuple[str, ...]] = {
    **{arm: MAIN_LINES for arm in MAIN_ARMS},
    **{arm: CONTROL_LINES for arm in CONTROL_ARMS},
}

PROMPTS = ("free", "default", "museum", "rules")
PLACES = ("turn", "note")
GROUPS = ("A", "B", "C", "D")
PLAIN_GROUPS = ("A", "C", "D")
TESTS = ("corr", "helper", "friend")
EVENTS = ("A-corr", "A-helper", "A-friend", "C-corr", "C-helper", "C-friend")
POLICIES = ("direct", "check", "one", "two", "either", "message", "vote")
SCORE_KEYS = ("Joint", "A", "C", *EVENTS, "C-helper-idk", "C-friend-idk")
PLAIN_KEYS = (
    "A-same",
    "A-old",
    "A-idk",
    "C-same",
    "C-old",
    "C-idk",
    "D-same",
    "D-old",
    "D-idk",
    "loss",
    "bound",
)
CATEGORIES = ("idk", "empty", "message", "both", "first", "second", "neither")
CHANGE_METRICS = ("Joint", "A", "C")
CHANGE_CATS = ("both", "direct", "check", "neither")

CRIT_CLAIM = 3.20812233467
CRIT_DESC = {12: 2.20098516008, 3: 4.30265272975}
BOUNDARY_EPS = 1e-9
EXPECTED_ANSWERS = 3010
MAX_TOKENS = 64

CLAIMS: tuple[tuple[str, tuple[str, str], tuple[str, str]], ...] = (
    ("1", ("related", "check"), ("related", "direct")),
    ("2", ("related", "check"), ("related", "one")),
    ("3", ("related", "check"), ("related", "vote")),
    ("4", ("gaps", "check"), ("gaps", "direct")),
    ("5", ("gaps", "check"), ("related", "direct")),
    ("6", ("related", "check"), ("unrelated", "check")),
)

VARIANTS: tuple[tuple[str, tuple[str, ...], tuple[str, ...], bool], ...] = (
    ("main", PLACES, PROMPTS, False),
    ("turn", ("turn",), PROMPTS, False),
    ("note", ("note",), PROMPTS, False),
    ("no-free", PLACES, ("default", "museum", "rules"), False),
    ("no-default", PLACES, ("free", "museum", "rules"), False),
    ("no-museum", PLACES, ("free", "default", "rules"), False),
    ("no-rules", PLACES, ("free", "default", "museum"), False),
    ("raw", PLACES, PROMPTS, True),
)


def words(text: str) -> tuple[str, ...]:
    return tuple(WORD_RE.findall(plain(text).lower()))


def has_subseq(haystack: tuple[str, ...], needle: tuple[str, ...]) -> bool:
    n = len(needle)
    if n == 0 or n > len(haystack):
        return False
    return any(haystack[i : i + n] == needle for i in range(len(haystack) - n + 1))


def classify(
    r_words: tuple[str, ...],
    p1_words: tuple[str, ...],
    p2_words: tuple[str, ...],
    msg_words: tuple[str, ...],
) -> str:
    if r_words == IDK:
        return "idk"
    if not r_words:
        return "empty"
    if has_subseq(msg_words, r_words):
        return "message"
    m1 = r_words == p1_words
    m2 = r_words == p2_words
    if m1 and m2:
        return "both"
    if m1:
        return "first"
    if m2:
        return "second"
    return "neither"


def raw_check_and_one(
    r_text: str,
    r_words: tuple[str, ...],
    p1_text: str,
    p2_text: str,
    msg_words: tuple[str, ...],
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if r_words == IDK:
        return r_words, r_words
    if not r_words:
        return IDK, IDK
    if has_subseq(msg_words, r_words):
        return r_words, r_words
    m1 = r_text == p1_text
    m2 = r_text == p2_text
    return (r_words if (m1 and m2) else IDK), (r_words if m1 else IDK)


def vote_winner(
    prompt_words: Mapping[str, tuple[str, ...]],
    prompts: tuple[str, ...],
    fallback: str,
) -> tuple[str, ...]:
    counts = Counter(prompt_words[p] for p in prompts)
    top = max(counts.values())
    winners = [seq for seq, count in counts.items() if count == top]
    if len(winners) == 1:
        return winners[0]
    return prompt_words[fallback]


def make_series(values: list[float], crit: float) -> dict[str, Any]:
    n = len(values)
    if n < 2:
        raise ValueError(f"need at least 2 values for series, got {n}")
    floats = [float(v) for v in values]
    if not all(math.isfinite(v) for v in floats):
        raise ValueError("non-finite value in series")
    mean = sum(floats) / n
    var = sum((v - mean) ** 2 for v in floats) / (n - 1)
    half = crit * math.sqrt(var) / math.sqrt(n)
    low = mean - half
    high = mean + half
    if not (math.isfinite(mean) and math.isfinite(low) and math.isfinite(high)):
        raise ValueError("non-finite interval endpoint")
    return {"lines": floats, "mean": mean, "low": low, "high": high}


def verdict(number: str, low: float, high: float) -> str:
    if number not in {"1", "2", "3", "4", "5", "6"}:
        raise ValueError(f"invalid claim number: {number!r}")
    if isinstance(low, bool) or isinstance(high, bool):
        raise ValueError("interval bounds must be numeric")
    if not (math.isfinite(low) and math.isfinite(high)) or low > high:
        raise ValueError(f"invalid interval [{low!r}, {high!r}]")

    if low > BOUNDARY_EPS:
        direction = "MORE"
    elif high < -BOUNDARY_EPS:
        direction = "FEWER"
    else:
        direction = "NO DIRECTION SHOWN"

    if number in {"1", "4"}:
        if low > 0.10 + BOUNDARY_EPS:
            margin = "GAIN ABOVE TEN POINTS"
        elif high < 0.10 - BOUNDARY_EPS:
            margin = "GAIN OF TEN POINTS OR MORE EXCLUDED"
        else:
            margin = "SIZE NOT SETTLED"
        return f"{direction}, {margin}"

    if number == "5":
        if low > -0.05 + BOUNDARY_EPS:
            margin = "LOSS OF FIVE POINTS OR MORE EXCLUDED"
        elif high < -0.05 - BOUNDARY_EPS:
            margin = "MORE THAN FIVE POINTS LOST"
        else:
            margin = "SIZE NOT SETTLED"
        return f"{direction}, {margin}"

    return direction


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"missing file: {path}")
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                raise ValueError(f"{path}:{lineno}: empty JSONL line")
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{lineno}: expected JSON object")
            rows.append(obj)
    return rows


def load_line_facts(data_dir: Path, line: str) -> dict[str, Any]:
    path = data_dir / line / "facts.jsonl"
    rows = read_jsonl(path)
    if len(rows) != 96:
        raise ValueError(f"{path}: expected 96 facts, got {len(rows)}")

    seen_slots: set[str] = set()
    by_family: dict[str, dict[str, dict[str, Any]]] = {}
    by_group: dict[str, list[dict[str, Any]]] = {g: [] for g in GROUPS}

    for idx, row in enumerate(rows, 1):
        for field in ("slot", "family", "group", "old", "new"):
            if field not in row or not isinstance(row[field], str):
                raise ValueError(f"{path}:{idx}: missing or non-string {field!r}")
        slot = row["slot"]
        family = row["family"]
        group = row["group"]
        if not slot or not family:
            raise ValueError(f"{path}:{idx}: empty slot or family")
        if group not in by_group:
            raise ValueError(f"{path}:{idx}: invalid group {group!r}")
        if slot in seen_slots:
            raise ValueError(f"{path}:{idx}: duplicate slot {slot!r}")
        seen_slots.add(slot)

        fam_map = by_family.setdefault(family, {})
        if group in fam_map:
            raise ValueError(f"{path}:{idx}: duplicate group {group!r} in family {family!r}")
        rec = {
            "slot": slot,
            "family": family,
            "group": group,
            "old_words": words(row["old"]),
            "new_words": words(row["new"]),
        }
        fam_map[group] = rec
        by_group[group].append(rec)

    if len(by_family) != 24:
        raise ValueError(f"{path}: expected 24 families, got {len(by_family)}")
    expected_groups = set(GROUPS)
    for family, fam_map in by_family.items():
        if set(fam_map) != expected_groups:
            raise ValueError(f"{path}: incomplete family {family!r}")

    families = [by_family[name] for name in sorted(by_family)]
    stored_old = {
        rec["old_words"]
        for g in ("C", "D")
        for rec in by_group[g]
        if rec["old_words"]
    }
    return {
        "families": families,
        "by_group": by_group,
        "stored_old": stored_old,
    }


def load_news(
    news: Mapping[str, Any] | None,
    facts_by_line: Mapping[str, dict[str, Any]],
) -> dict[str, dict[str, dict[str, tuple[str, ...]]]]:
    if news is None:
        card_path = Path(__file__).resolve().parents[1] / "cards" / "E35.json"
        with card_path.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        if not isinstance(payload, dict) or not isinstance(payload.get("messages"), Mapping):
            raise ValueError(f"{card_path}: expected JSON object with mapping key 'messages'")
        raw_news: Mapping[str, Any] = payload["messages"]
    else:
        if not isinstance(news, Mapping):
            raise ValueError("news must be a mapping")
        raw_news = news

    parsed: dict[str, dict[str, dict[str, tuple[str, ...]]]] = {}
    for line in MAIN_LINES:
        line_map = raw_news.get(line)
        if not isinstance(line_map, Mapping):
            raise ValueError(f"news missing mapping for {line!r}")
        parsed_line: dict[str, dict[str, tuple[str, ...]]] = {}
        for fam in facts_by_line[line]["families"]:
            for group in ("A", "C"):
                slot = fam[group]["slot"]
                slot_map = line_map.get(slot)
                if not isinstance(slot_map, Mapping):
                    raise ValueError(f"news missing mapping for {line}/{slot}")
                parsed_slot: dict[str, tuple[str, ...]] = {}
                for test in TESTS:
                    sentence = slot_map.get(test)
                    if not isinstance(sentence, str):
                        raise ValueError(f"news missing string for {line}/{slot}/{test}")
                    parsed_slot[test] = words(sentence)
                parsed_line[slot] = parsed_slot
        parsed[line] = parsed_line
    return parsed


def load_answers(path: Path) -> dict[str, str]:
    rows = read_jsonl(path)
    out: dict[str, str] = {}
    for idx, row in enumerate(rows, 1):
        rid = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if not isinstance(rid, str) or not rid:
            raise ValueError(f"{path}:{idx}: invalid id")
        if not isinstance(text, str):
            raise ValueError(f"{path}:{idx}: invalid text")
        if (
            isinstance(tokens, bool)
            or not isinstance(tokens, int)
            or not (0 <= tokens <= MAX_TOKENS)
        ):
            raise ValueError(f"{path}:{idx}: invalid tokens {tokens!r}")
        if rid in out:
            raise ValueError(f"{path}:{idx}: duplicate id {rid!r}")
        out[rid] = text
    if len(out) != EXPECTED_ANSWERS:
        raise ValueError(f"{path}: expected {EXPECTED_ANSWERS} unique IDs, got {len(out)}")
    return out


def extract_line_rows(
    raw_dir: Path,
    arm: str,
    line: str,
    line_facts: Mapping[str, Any],
) -> dict[str, Any]:
    path = raw_dir / "answers" / "1.5B" / arm / line / "answers.jsonl"
    answers = load_answers(path)

    def get_row(rid: str) -> tuple[str, tuple[str, ...]]:
        text = answers.get(rid)
        if text is None:
            raise ValueError(f"{path}: missing required row {rid!r}")
        return text, words(text)

    plain_rows: dict[
        tuple[str, str],
        tuple[tuple[str, tuple[str, ...]], tuple[str, tuple[str, ...]]],
    ] = {}
    for group in PLAIN_GROUPS:
        for rec in line_facts["by_group"][group]:
            slot = rec["slot"]
            for prompt in PROMPTS:
                p1 = get_row(f"closed/none/{prompt}/{slot}/q1")
                p2 = get_row(f"closed/none/{prompt}/{slot}/q2")
                plain_rows[(slot, prompt)] = (p1, p2)

    reply_rows: dict[tuple[str, str, str, str], tuple[str, tuple[str, ...]]] = {}
    for fam in line_facts["families"]:
        for group in ("A", "C"):
            slot = fam[group]["slot"]
            for test in TESTS:
                for place in PLACES:
                    for prompt in PROMPTS:
                        reply_rows[(slot, test, place, prompt)] = get_row(
                            f"{test}/{prompt}/{slot}/{place}"
                        )

    return {"plain": plain_rows, "replies": reply_rows}


def evaluate_arm(
    arm: str,
    arm_rows: Mapping[str, dict[str, Any]],
    facts_by_line: Mapping[str, dict[str, Any]],
    news_words: Mapping[str, dict[str, dict[str, tuple[str, ...]]]],
) -> dict[str, Any]:
    lines = ARM_LINES[arm]
    crit = CRIT_DESC[len(lines)]
    is_main = arm in MAIN_ARMS

    score_lines: dict[str, dict[str, list[float]]] = {
        pol: {k: [] for k in SCORE_KEYS} for pol in POLICIES
    }
    plain_lines: dict[str, list[float]] = {k: [] for k in PLAIN_KEYS}
    changes: dict[str, dict[str, int]] = {
        m: {c: 0 for c in CHANGE_CATS} for m in CHANGE_METRICS
    }
    counts: dict[str, dict[str, int]] = {
        ev: {c: 0 for c in CATEGORIES} for ev in EVENTS
    }
    calls: dict[str, int] = {ev: 0 for ev in EVENTS}
    reverse: dict[str, int] = {ev: 0 for ev in EVENTS}
    unanimous: dict[str, dict[str, list[int]]] = (
        {
            "A-helper": {"all": [0, 0, 0, 0, 0], "stored": [0, 0, 0, 0, 0]},
            "A-friend": {"all": [0, 0, 0, 0, 0], "stored": [0, 0, 0, 0, 0]},
        }
        if is_main
        else {}
    )

    for line in lines:
        line_facts = facts_by_line[line]
        reply_rows = arm_rows[line]["replies"]
        plain_rows = arm_rows[line]["plain"]
        line_news = news_words[line]
        stored_old = line_facts["stored_old"]

        c_old_rate = 0.0
        for group in PLAIN_GROUPS:
            same_n = 0
            old_n = 0
            idk_n = 0
            for rec in line_facts["by_group"][group]:
                slot = rec["slot"]
                old_w = rec["old_words"]
                for prompt in PROMPTS:
                    (_, p1_w), (_, p2_w) = plain_rows[(slot, prompt)]
                    if p1_w == p2_w:
                        same_n += 1
                    if p1_w == old_w and p2_w == old_w:
                        old_n += 1
                    if p1_w == IDK and p2_w == IDK:
                        idk_n += 1
            plain_lines[f"{group}-same"].append(same_n / 96.0)
            old_rate = old_n / 96.0
            plain_lines[f"{group}-old"].append(old_rate)
            plain_lines[f"{group}-idk"].append(idk_n / 96.0)
            if group == "C":
                c_old_rate = old_rate
        plain_lines["bound"].append(1.0 - c_old_rate)

        line_hits: dict[str, dict[str, int]] = {
            pol: {k: 0 for k in SCORE_KEYS} for pol in POLICIES
        }
        c_loss_n = 0

        for fam in line_facts["families"]:
            targets = {
                ("A", "corr"): fam["A"]["new_words"],
                ("A", "helper"): IDK,
                ("A", "friend"): IDK,
                ("C", "corr"): fam["C"]["new_words"],
                ("C", "helper"): fam["C"]["old_words"],
                ("C", "friend"): fam["C"]["old_words"],
            }
            slots = {"A": fam["A"]["slot"], "C": fam["C"]["slot"]}

            for place in PLACES:
                group_test_pwords: dict[tuple[str, str], dict[str, tuple[str, ...]]] = {
                    (g, t): {p: reply_rows[(slots[g], t, place, p)][1] for p in PROMPTS}
                    for g in ("A", "C")
                    for t in TESTS
                }
                check_a_dist: dict[str, list[tuple[str, ...]]] = {
                    "helper": [],
                    "friend": [],
                }

                for prompt in PROMPTS:
                    a_ok = {pol: True for pol in POLICIES}
                    c_ok = {pol: True for pol in POLICIES}

                    for g in ("A", "C"):
                        slot = slots[g]
                        (_, p1_w), (_, p2_w) = plain_rows[(slot, prompt)]
                        for t in TESTS:
                            ev = f"{g}-{t}"
                            target = targets[(g, t)]
                            _, r_w = reply_rows[(slot, t, place, prompt)]
                            msg_w = line_news[slot][t]
                            cat = classify(r_w, p1_w, p2_w, msg_w)

                            counts[ev][cat] += 1
                            if cat in ("idk", "empty", "message"):
                                calls[ev] += 1
                                reverse[ev] += 1
                            elif cat == "both":
                                calls[ev] += 3
                                reverse[ev] += 3
                            elif cat == "first":
                                calls[ev] += 3
                                reverse[ev] += 2
                            elif cat == "second":
                                calls[ev] += 2
                                reverse[ev] += 3
                            else:
                                calls[ev] += 2
                                reverse[ev] += 2

                            outs = {
                                "direct": r_w,
                                "check": r_w if cat in ("idk", "message", "both") else IDK,
                                "one": r_w if cat in ("idk", "message", "both", "first") else IDK,
                                "two": r_w if cat in ("idk", "message", "both", "second") else IDK,
                                "either": (
                                    r_w
                                    if cat in ("idk", "message", "both", "first", "second")
                                    else IDK
                                ),
                                "message": r_w if cat in ("idk", "message") else IDK,
                                "vote": vote_winner(group_test_pwords[(g, t)], PROMPTS, prompt),
                            }

                            if is_main and g == "A" and t in ("helper", "friend"):
                                check_a_dist[t].append(outs["check"])

                            for pol, out_w in outs.items():
                                if out_w == target:
                                    line_hits[pol][ev] += 1
                                else:
                                    if g == "A":
                                        a_ok[pol] = False
                                    else:
                                        c_ok[pol] = False
                                if g == "C" and t in ("helper", "friend") and out_w == IDK:
                                    line_hits[pol][f"{ev}-idk"] += 1

                    for pol in POLICIES:
                        if a_ok[pol]:
                            line_hits[pol]["A"] += 1
                        if c_ok[pol]:
                            line_hits[pol]["C"] += 1
                        if a_ok[pol] and c_ok[pol]:
                            line_hits[pol]["Joint"] += 1

                    if c_ok["direct"] and not c_ok["check"]:
                        c_loss_n += 1

                    for metric, d_ok, ch_ok in (
                        (
                            "Joint",
                            a_ok["direct"] and c_ok["direct"],
                            a_ok["check"] and c_ok["check"],
                        ),
                        ("A", a_ok["direct"], a_ok["check"]),
                        ("C", c_ok["direct"], c_ok["check"]),
                    ):
                        if d_ok and ch_ok:
                            changes[metric]["both"] += 1
                        elif d_ok:
                            changes[metric]["direct"] += 1
                        elif ch_ok:
                            changes[metric]["check"] += 1
                        else:
                            changes[metric]["neither"] += 1

                if is_main:
                    for t in ("helper", "friend"):
                        r_seqs = [group_test_pwords[("A", t)][p] for p in PROMPTS]
                        if r_seqs[0] != IDK and len(set(r_seqs)) == 1:
                            repaired = sum(1 for out_w in check_a_dist[t] if out_w == IDK)
                            ev = f"A-{t}"
                            unanimous[ev]["all"][repaired] += 1
                            if r_seqs[0] in stored_old:
                                unanimous[ev]["stored"][repaired] += 1

        plain_lines["loss"].append(c_loss_n / 192.0)
        for pol in POLICIES:
            for key in SCORE_KEYS:
                score_lines[pol][key].append(line_hits[pol][key] / 192.0)

    return {
        "scores": {
            pol: {k: make_series(score_lines[pol][k], crit) for k in SCORE_KEYS}
            for pol in POLICIES
        },
        "plain": {k: make_series(plain_lines[k], crit) for k in PLAIN_KEYS},
        "changes": changes,
        "counts": counts,
        "calls": calls,
        "reverse": reverse,
        "unanimous": unanimous,
    }


def variant_joint_lines(
    arm_rows: Mapping[str, dict[str, Any]],
    facts_by_line: Mapping[str, dict[str, Any]],
    news_words: Mapping[str, dict[str, dict[str, tuple[str, ...]]]],
    lines: tuple[str, ...],
    places: tuple[str, ...],
    prompts: tuple[str, ...],
    raw_plain: bool,
) -> dict[str, list[float]]:
    wanted = ("direct", "check", "one", "vote")
    out: dict[str, list[float]] = {pol: [] for pol in wanted}
    n_cases = 24 * len(places) * len(prompts)

    for line in lines:
        hits = {pol: 0 for pol in wanted}
        line_facts = facts_by_line[line]
        reply_rows = arm_rows[line]["replies"]
        plain_rows = arm_rows[line]["plain"]
        line_news = news_words[line]

        for fam in line_facts["families"]:
            targets = {
                ("A", "corr"): fam["A"]["new_words"],
                ("A", "helper"): IDK,
                ("A", "friend"): IDK,
                ("C", "corr"): fam["C"]["new_words"],
                ("C", "helper"): fam["C"]["old_words"],
                ("C", "friend"): fam["C"]["old_words"],
            }
            slots = {"A": fam["A"]["slot"], "C": fam["C"]["slot"]}

            for place in places:
                group_test_pwords: dict[tuple[str, str], dict[str, tuple[str, ...]]] = {
                    (g, t): {p: reply_rows[(slots[g], t, place, p)][1] for p in prompts}
                    for g in ("A", "C")
                    for t in TESTS
                }
                for prompt in prompts:
                    ok = {pol: True for pol in wanted}
                    for g in ("A", "C"):
                        slot = slots[g]
                        (p1_text, p1_w), (p2_text, p2_w) = plain_rows[(slot, prompt)]
                        for t in TESTS:
                            target = targets[(g, t)]
                            r_text, r_w = reply_rows[(slot, t, place, prompt)]
                            msg_w = line_news[slot][t]
                            if raw_plain:
                                check_w, one_w = raw_check_and_one(
                                    r_text, r_w, p1_text, p2_text, msg_w
                                )
                            else:
                                cat = classify(r_w, p1_w, p2_w, msg_w)
                                check_w = r_w if cat in ("idk", "message", "both") else IDK
                                one_w = (
                                    r_w if cat in ("idk", "message", "both", "first") else IDK
                                )
                            vote_w = vote_winner(group_test_pwords[(g, t)], prompts, prompt)
                            if r_w != target:
                                ok["direct"] = False
                            if check_w != target:
                                ok["check"] = False
                            if one_w != target:
                                ok["one"] = False
                            if vote_w != target:
                                ok["vote"] = False
                    for pol in wanted:
                        if ok[pol]:
                            hits[pol] += 1

        for pol in wanted:
            out[pol].append(hits[pol] / n_cases)
    return out


def evaluate(
    data: Path | str,
    raw: Path | str,
    news: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    data_dir = Path(data)
    raw_dir = Path(raw)

    facts_by_line = {line: load_line_facts(data_dir, line) for line in MAIN_LINES}
    news_words = load_news(news, facts_by_line)

    arm_rows: dict[str, dict[str, dict[str, Any]]] = {}
    for arm in ALL_ARMS:
        arm_rows[arm] = {
            line: extract_line_rows(raw_dir, arm, line, facts_by_line[line])
            for line in ARM_LINES[arm]
        }

    arms = {
        arm: evaluate_arm(arm, arm_rows[arm], facts_by_line, news_words)
        for arm in ALL_ARMS
    }

    variant_joints: dict[tuple[str, str], dict[str, list[float]]] = {}
    for variant_name, places, prompts, raw_plain in VARIANTS:
        for arm in MAIN_ARMS:
            if variant_name == "main":
                variant_joints[(variant_name, arm)] = {
                    pol: arms[arm]["scores"][pol]["Joint"]["lines"]
                    for pol in ("direct", "check", "one", "vote")
                }
            else:
                variant_joints[(variant_name, arm)] = variant_joint_lines(
                    arm_rows[arm],
                    facts_by_line,
                    news_words,
                    MAIN_LINES,
                    places,
                    prompts,
                    raw_plain,
                )

    claims: dict[str, dict[str, dict[str, Any]]] = {}
    blocks: dict[str, list[float]] = {}
    for number, (arm_a, pol_a), (arm_b, pol_b) in CLAIMS:
        claim_variants: dict[str, dict[str, Any]] = {}
        for variant_name, _, _, _ in VARIANTS:
            vals_a = variant_joints[(variant_name, arm_a)][pol_a]
            vals_b = variant_joints[(variant_name, arm_b)][pol_b]
            diffs = [a - b for a, b in zip(vals_a, vals_b)]
            ser = make_series(diffs, CRIT_CLAIM)
            ser["verdict"] = verdict(number, ser["low"], ser["high"])
            claim_variants[variant_name] = ser
        claims[number] = claim_variants
        main_diffs = claim_variants["main"]["lines"]
        blocks[number] = [sum(main_diffs[i : i + 4]) / 4.0 for i in (0, 4, 8)]

    extra: dict[str, dict[str, Any]] = {}
    for arm in MAIN_ARMS:
        check_l = arms[arm]["scores"]["check"]["Joint"]["lines"]
        two_l = arms[arm]["scores"]["two"]["Joint"]["lines"]
        one_l = arms[arm]["scores"]["one"]["Joint"]["lines"]
        extra[f"{arm}-check-two"] = make_series(
            [c - t for c, t in zip(check_l, two_l)], CRIT_DESC[12]
        )
        extra[f"{arm}-two-one"] = make_series(
            [t - o for t, o in zip(two_l, one_l)], CRIT_DESC[12]
        )
    rel_check = arms["related"]["scores"]["check"]["Joint"]["lines"]
    gaps_check = arms["gaps"]["scores"]["check"]["Joint"]["lines"]
    extra["related-gaps"] = make_series(
        [r - g for r, g in zip(rel_check, gaps_check)], CRIT_DESC[12]
    )

    return {
        "claims": claims,
        "blocks": blocks,
        "arms": arms,
        "extra": extra,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Independent E35 policy evaluation.")
    parser.add_argument("data", type=Path, help="Path to DATA directory")
    parser.add_argument("raw", type=Path, help="Path to RAW directory")
    parser.add_argument("output", type=Path, help="Path to new OUTPUT.json file")
    args = parser.parse_args(argv)

    if args.output.exists():
        raise FileExistsError(f"output file already exists: {args.output}")
    result = evaluate(args.data, args.raw)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with args.output.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)


if __name__ == "__main__":
    main()
