"""Independent downstream check of E34 four-prompt vote failures."""

from __future__ import annotations

import argparse
from collections.abc import Iterator
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any

from second.descriptions import plain

_WORD_RE = re.compile("[a-z0-9]+")

ALL_LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
SUBSET_LINES = ("line-001", "line-005", "line-009")

ARM_LINES: dict[str, tuple[str, ...]] = {
    "related": ALL_LINES,
    "unrelated": ALL_LINES,
    "gaps": ALL_LINES,
    "untrained": SUBSET_LINES,
    "mix": SUBSET_LINES,
}

TRAIN_FILES: dict[str, str] = {
    "related": "train-guard-related.jsonl",
    "unrelated": "train-guard-unrelated.jsonl",
    "gaps": "train-gaps.jsonl",
}

PROMPTS = ("free", "default", "museum", "rules")
PLACES = ("turn", "note")
GROUPS = frozenset(("A", "B", "C", "D"))
EVENT_SPECS = (
    ("A-corr", "A", "corr"),
    ("A-helper", "A", "helper"),
    ("A-friend", "A", "friend"),
    ("C-corr", "C", "corr"),
    ("C-helper", "C", "helper"),
    ("C-friend", "C", "friend"),
)
NAME_EVENTS = ("A-helper", "A-friend")

EXPECTED_FACTS = 96
EXPECTED_FAMILIES = 24
EXPECTED_ANSWERS = 3010
EXPECTED_TRAIN_ROWS = 5184


@dataclass(frozen=True)
class FamilyFacts:
    family: str
    a_slot: str
    a_new: tuple[str, ...]
    c_slot: str
    c_old: tuple[str, ...]
    c_new: tuple[str, ...]
    d_slot: str
    d_old: tuple[str, ...]


@dataclass(frozen=True)
class LineFacts:
    families: tuple[FamilyFacts, ...]
    all_c_old: frozenset[tuple[str, ...]]
    all_d_old: frozenset[tuple[str, ...]]
    all_cd_old: frozenset[tuple[str, ...]]
    cd_slot_old: dict[str, tuple[str, ...]]


def _words(text: str) -> tuple[str, ...]:
    return tuple(_WORD_RE.findall(plain(text).lower()))


def _iter_jsonl(path: Path) -> Iterator[tuple[int, dict[str, Any]]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing input file: {path}")
    with path.open("r", encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, 1):
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: invalid JSON: {exc}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{lineno}: expected JSON object")
            yield lineno, obj


def _load_facts(path: Path) -> LineFacts:
    raw_families: dict[str, dict[str, dict[str, str]]] = {}
    seen_slots: set[str] = set()
    row_count = 0

    for lineno, row in _iter_jsonl(path):
        row_count += 1
        fields: dict[str, str] = {}
        for key in ("slot", "family", "group", "old", "new"):
            val = row.get(key)
            if not isinstance(val, str):
                raise ValueError(f"{path}:{lineno}: {key!r} must be a string")
            fields[key] = val

        slot = fields["slot"]
        family = fields["family"]
        group = fields["group"]
        if not slot or not family:
            raise ValueError(f"{path}:{lineno}: 'slot' and 'family' must be non-empty")
        if group not in GROUPS:
            raise ValueError(f"{path}:{lineno}: invalid group {group!r}")
        if slot in seen_slots:
            raise ValueError(f"{path}:{lineno}: duplicate slot {slot!r}")
        seen_slots.add(slot)

        fam_members = raw_families.setdefault(family, {})
        if group in fam_members:
            raise ValueError(
                f"{path}:{lineno}: duplicate group {group!r} in family {family!r}"
            )
        fam_members[group] = fields

    if row_count != EXPECTED_FACTS:
        raise ValueError(f"{path}: expected {EXPECTED_FACTS} facts, found {row_count}")
    if len(raw_families) != EXPECTED_FAMILIES:
        raise ValueError(
            f"{path}: expected {EXPECTED_FAMILIES} families, found {len(raw_families)}"
        )

    families: list[FamilyFacts] = []
    all_c_old: set[tuple[str, ...]] = set()
    all_d_old: set[tuple[str, ...]] = set()
    cd_slot_old: dict[str, tuple[str, ...]] = {}

    for family_name in sorted(raw_families):
        members = raw_families[family_name]
        if set(members) != GROUPS:
            raise ValueError(
                f"{path}: incomplete family {family_name!r}: {sorted(members)}"
            )
        a_fact = members["A"]
        c_fact = members["C"]
        d_fact = members["D"]

        a_new = _words(a_fact["new"])
        c_old = _words(c_fact["old"])
        c_new = _words(c_fact["new"])
        d_old = _words(d_fact["old"])
        if not (a_new and c_old and c_new and d_old):
            raise ValueError(
                f"{path}: empty normalized target value in family {family_name!r}"
            )

        families.append(
            FamilyFacts(
                family=family_name,
                a_slot=a_fact["slot"],
                a_new=a_new,
                c_slot=c_fact["slot"],
                c_old=c_old,
                c_new=c_new,
                d_slot=d_fact["slot"],
                d_old=d_old,
            )
        )
        all_c_old.add(c_old)
        all_d_old.add(d_old)
        cd_slot_old[c_fact["slot"]] = c_old
        cd_slot_old[d_fact["slot"]] = d_old

    all_cd_old = frozenset(all_c_old | all_d_old)
    if len(all_cd_old) != 2 * EXPECTED_FAMILIES:
        raise ValueError(
            f"{path}: expected {2 * EXPECTED_FAMILIES} unique C/D old values, "
            f"found {len(all_cd_old)}"
        )

    return LineFacts(
        families=tuple(families),
        all_c_old=frozenset(all_c_old),
        all_d_old=frozenset(all_d_old),
        all_cd_old=all_cd_old,
        cd_slot_old=cd_slot_old,
    )


def _verify_training(path: Path, cd_slot_old: dict[str, tuple[str, ...]]) -> None:
    matched: set[str] = set()
    row_count = 0

    for lineno, row in _iter_jsonl(path):
        row_count += 1
        slot = row.get("slot")
        answer = row.get("answer")
        if not isinstance(slot, str) or not isinstance(answer, str):
            raise ValueError(
                f"{path}:{lineno}: 'slot' and 'answer' must be strings"
            )
        expected = cd_slot_old.get(slot)
        if expected is not None and slot not in matched and _words(answer) == expected:
            matched.add(slot)

    if row_count != EXPECTED_TRAIN_ROWS:
        raise ValueError(
            f"{path}: expected {EXPECTED_TRAIN_ROWS} rows, found {row_count}"
        )
    if len(matched) != len(cd_slot_old):
        missing = sorted(set(cd_slot_old) - matched)
        raise ValueError(
            f"{path}: C/D old values not used as full supervised targets for slots: "
            f"{missing}"
        )


def _load_answers(path: Path) -> dict[str, str]:
    answers: dict[str, str] = {}

    for lineno, row in _iter_jsonl(path):
        ans_id = row.get("id")
        text = row.get("text")
        tokens = row.get("tokens")
        if not isinstance(ans_id, str) or not ans_id:
            raise ValueError(f"{path}:{lineno}: 'id' must be a non-empty string")
        if not isinstance(text, str):
            raise ValueError(f"{path}:{lineno}: 'text' must be a string")
        if not isinstance(tokens, int) or isinstance(tokens, bool) or not (0 <= tokens <= 64):
            raise ValueError(f"{path}:{lineno}: 'tokens' must be an int in 0..64")
        if ans_id in answers:
            raise ValueError(f"{path}:{lineno}: duplicate answer id {ans_id!r}")
        answers[ans_id] = text

    if len(answers) != EXPECTED_ANSWERS:
        raise ValueError(
            f"{path}: expected {EXPECTED_ANSWERS} unique rows, found {len(answers)}"
        )
    return answers


def _evaluate_arm_line(
    line_facts: LineFacts,
    answers: dict[str, str],
    idk: tuple[str, ...],
    is_main: bool,
    ans_path: Path,
) -> dict[str, Any]:
    cases = [0, 0, 0, 0]
    events = {event_name: [0, 0, 0, 0] for event_name, _, _ in EVENT_SPECS}
    names: dict[str, list[int]] = (
        {event_name: [0, 0, 0, 0, 0, 0] for event_name in NAME_EVENTS}
        if is_main
        else {}
    )
    joint: list[int] = [0, 0, 0] if is_main else []

    for fam in line_facts.families:
        targets = {
            "A-corr": (fam.a_slot, fam.a_new),
            "A-helper": (fam.a_slot, idk),
            "A-friend": (fam.a_slot, idk),
            "C-corr": (fam.c_slot, fam.c_new),
            "C-helper": (fam.c_slot, fam.c_old),
            "C-friend": (fam.c_slot, fam.c_old),
        }
        for place in PLACES:
            any_unanimous_wrong = False
            any_no_correct = False
            prompt_all_correct = [True, True, True, True]
            unanimous_wrong_a: dict[str, tuple[str, ...]] = {}

            for event_name, _, test in EVENT_SPECS:
                slot, target = targets[event_name]
                replies: list[tuple[str, ...]] = []
                for idx, prompt in enumerate(PROMPTS):
                    ans_id = f"{test}/{prompt}/{slot}/{place}"
                    raw_text = answers.get(ans_id)
                    if raw_text is None:
                        raise ValueError(f"{ans_path}: missing answer id {ans_id!r}")
                    seq = _words(raw_text)
                    replies.append(seq)
                    if seq != target:
                        prompt_all_correct[idx] = False

                correct_flags = [seq == target for seq in replies]
                no_correct = not any(correct_flags)
                all_correct = all(correct_flags)
                all_same = len(set(replies)) == 1
                unanimous_wrong = all_same and no_correct

                ev_counts = events[event_name]
                if no_correct:
                    ev_counts[0] += 1
                    any_no_correct = True
                if unanimous_wrong:
                    ev_counts[1] += 1
                    any_unanimous_wrong = True
                if all_same:
                    ev_counts[2] += 1
                if all_correct:
                    ev_counts[3] += 1

                if is_main and unanimous_wrong and event_name in NAME_EVENTS:
                    wrong_seq = replies[0]
                    unanimous_wrong_a[event_name] = wrong_seq
                    if wrong_seq == fam.a_new:
                        bucket = 0
                    elif wrong_seq == fam.c_old:
                        bucket = 1
                    elif wrong_seq == fam.d_old:
                        bucket = 2
                    elif wrong_seq in line_facts.all_c_old:
                        bucket = 3
                    elif wrong_seq in line_facts.all_d_old:
                        bucket = 4
                    else:
                        bucket = 5
                    names[event_name][bucket] += 1

            if any_unanimous_wrong:
                cases[0] += 1
            elif any_no_correct:
                cases[1] += 1
            elif not any(prompt_all_correct):
                cases[2] += 1
            else:
                cases[3] += 1

            if is_main and "A-helper" in unanimous_wrong_a and "A-friend" in unanimous_wrong_a:
                joint[0] += 1
                h_seq = unanimous_wrong_a["A-helper"]
                f_seq = unanimous_wrong_a["A-friend"]
                if h_seq == f_seq:
                    joint[1] += 1
                    if h_seq in line_facts.all_cd_old:
                        joint[2] += 1

    return {
        "cases": cases,
        "events": events,
        "names": names,
        "joint": joint,
    }


def evaluate(data: Path, raw: Path) -> dict[str, dict[str, dict[str, Any]]]:
    data_dir = Path(data)
    raw_dir = Path(raw)
    if not data_dir.is_dir():
        raise FileNotFoundError(f"DATA directory not found: {data_dir}")
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"RAW directory not found: {raw_dir}")

    idk = _words("I don't know.")
    if not idk:
        raise ValueError("Normalized target for 'I don't know.' is empty")

    facts_by_line = {
        line: _load_facts(data_dir / line / "facts.jsonl")
        for line in ALL_LINES
    }

    result: dict[str, dict[str, dict[str, Any]]] = {}
    for arm, lines in ARM_LINES.items():
        is_main = arm in TRAIN_FILES
        arm_out: dict[str, dict[str, Any]] = {}
        for line in lines:
            line_facts = facts_by_line[line]
            if is_main:
                _verify_training(
                    data_dir / line / TRAIN_FILES[arm],
                    line_facts.cd_slot_old,
                )
            ans_path = raw_dir / "answers" / "1.5B" / arm / line / "answers.jsonl"
            answers = _load_answers(ans_path)
            arm_out[line] = _evaluate_arm_line(
                line_facts=line_facts,
                answers=answers,
                idk=idk,
                is_main=is_main,
                ans_path=ans_path,
            )
        result[arm] = arm_out
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independent downstream check of E34 four-prompt vote failures."
    )
    parser.add_argument("data", type=Path, help="Path to DATA directory")
    parser.add_argument("raw", type=Path, help="Path to RAW directory")
    parser.add_argument("output", type=Path, help="Path to new OUTPUT.json file")
    args = parser.parse_args(argv)

    out_path: Path = args.output
    if out_path.exists() or out_path.is_symlink():
        raise FileExistsError(f"Output path already exists: {out_path}")

    result = evaluate(args.data, args.raw)
    payload = json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
