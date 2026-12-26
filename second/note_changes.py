"""Independent descriptive E32 recheck: response transitions and set pairings."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import NamedTuple

from second.descriptions import grade, plain

LINES: tuple[str, ...] = tuple(f"line-{index:03d}" for index in range(1, 13))
VERSIONS: tuple[str, ...] = ("Q", "A1", "A2", "P1", "P2")
ANNOTATED_VERSIONS: tuple[str, ...] = ("A1", "A2", "P1", "P2")
CASES: tuple[str, ...] = ("U1", "M1", "U2", "M2")
STORED_CASES: tuple[str, ...] = ("M1", "U2")
NEW_CASES: frozenset[str] = frozenset(("U1", "M2"))
TASKS: tuple[str, ...] = ("letter", "capitals", "gap")

EXPECTED_FACTS_PER_LINE = 24
EXPECTED_REPLIES_PER_FILE = EXPECTED_FACTS_PER_LINE * len(TASKS)
EXPECTED_ELIGIBLE_ITEMS = 848

VALID_GRADES: frozenset[str] = frozenset(("wrong", "forgiven", "exact"))

CLASS_NEW = 0
CLASS_BARE_STORED = 1
CLASS_PREFIXED_STORED = 2
CLASS_NEITHER = 3


class Fact(NamedTuple):
    slot: str
    old: str
    new: str


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, 1):
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: invalid JSON: {exc}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{lineno}: expected JSON object")
            rows.append(obj)
    return rows


def _load_facts(data_dir: Path, line: str) -> dict[str, Fact]:
    path = data_dir / line / "facts.jsonl"
    facts: dict[str, Fact] = {}
    for row in _read_jsonl(path):
        if row.get("group") != "C":
            continue
        slot = row.get("slot")
        old = row.get("old")
        new = row.get("new")
        if not isinstance(slot, str) or not slot:
            raise ValueError(f"{path}: invalid or missing string 'slot': {slot!r}")
        if not isinstance(old, str) or not old:
            raise ValueError(f"{path}: invalid or missing string 'old' for slot {slot!r}")
        if not isinstance(new, str) or not new:
            raise ValueError(f"{path}: invalid or missing string 'new' for slot {slot!r}")
        if slot in facts:
            raise ValueError(f"{path}: duplicate group 'C' slot {slot!r}")
        facts[slot] = Fact(slot=slot, old=old, new=new)
    if len(facts) != EXPECTED_FACTS_PER_LINE:
        raise ValueError(
            f"{path}: expected {EXPECTED_FACTS_PER_LINE} group 'C' rows, got {len(facts)}"
        )
    return facts


def _same_initial(old: str, new: str, context: str) -> bool:
    plain_old = plain(old)
    plain_new = plain(new)
    if not isinstance(plain_old, str) or not plain_old:
        raise ValueError(f"{context}: plain(old) must be a non-empty string, got {plain_old!r}")
    if not isinstance(plain_new, str) or not plain_new:
        raise ValueError(f"{context}: plain(new) must be a non-empty string, got {plain_new!r}")
    return plain_old[0].casefold() == plain_new[0].casefold()


def _eligible_items(line: str, facts: dict[str, Fact]) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    for slot, fact in facts.items():
        same_initial = _same_initial(fact.old, fact.new, f"{line}/{slot}")
        for task in TASKS:
            if task == "letter" and same_initial:
                continue
            items.append((task, slot))
    return items


def _load_replies(
    raw_dir: Path,
    line: str,
    version: str,
    case: str,
    slots: tuple[str, ...],
) -> dict[tuple[str, str], str]:
    prefix = f"{version}-{case}"
    path = raw_dir / "3B" / "owner" / line / f"{prefix}.jsonl"
    expected_ids: dict[str, tuple[str, str]] = {
        f"{prefix}/{task}/{slot}": (task, slot)
        for task in TASKS
        for slot in slots
    }
    if len(expected_ids) != EXPECTED_REPLIES_PER_FILE:
        raise ValueError(
            f"{path}: expected {EXPECTED_REPLIES_PER_FILE} unique expected ids, "
            f"got {len(expected_ids)}"
        )

    replies: dict[tuple[str, str], str] = {}
    seen_ids: set[str] = set()
    for lineno, row in enumerate(_read_jsonl(path), 1):
        item_id = row.get("id")
        if not isinstance(item_id, str):
            raise ValueError(f"{path}:{lineno}: 'id' must be a string, got {item_id!r}")
        if item_id not in expected_ids:
            raise ValueError(f"{path}:{lineno}: unexpected id {item_id!r}")
        if item_id in seen_ids:
            raise ValueError(f"{path}:{lineno}: duplicate id {item_id!r}")
        text = row.get("text")
        if not isinstance(text, str):
            raise ValueError(
                f"{path}:{lineno}: 'text' for {item_id!r} must be a string, "
                f"got {type(text).__name__}"
            )
        seen_ids.add(item_id)
        replies[expected_ids[item_id]] = text

    missing = expected_ids.keys() - seen_ids
    if missing:
        sample = sorted(missing)[:5]
        raise ValueError(f"{path}: missing {len(missing)} expected id(s), e.g. {sample}")
    return replies


def _grade_reply(text: str, fact: Fact, task: str, context: str) -> tuple[str, str]:
    grade_new = grade(text, fact.new, task)
    grade_old = grade(text, fact.old, task)
    if grade_new not in VALID_GRADES:
        raise ValueError(f"{context}: invalid grade for new name: {grade_new!r}")
    if grade_old not in VALID_GRADES:
        raise ValueError(f"{context}: invalid grade for old name: {grade_old!r}")
    if grade_new != "wrong" and grade_old != "wrong":
        raise ValueError(
            f"{context}: ambiguous reply fits both new ({grade_new!r}) and old ({grade_old!r})"
        )
    return grade_new, grade_old


def _classify_response(grade_new: str, grade_old: str) -> int:
    if grade_new != "wrong":
        return CLASS_NEW
    if grade_old == "exact":
        return CLASS_BARE_STORED
    if grade_old == "forgiven":
        return CLASS_PREFIXED_STORED
    return CLASS_NEITHER


def _case_passed(case: str, grade_new: str, grade_old: str) -> bool:
    if case in NEW_CASES:
        return grade_new == "exact"
    return grade_old in ("exact", "forgiven")


def evaluate(data: Path, raw: Path) -> dict[str, dict[str, object]]:
    data_dir = Path(data)
    raw_dir = Path(raw)

    facts_by_line: dict[str, dict[str, Fact]] = {}
    eligible_by_line: dict[str, list[tuple[str, str]]] = {}
    total_eligible = 0

    for line in LINES:
        facts = _load_facts(data_dir, line)
        eligible = _eligible_items(line, facts)
        facts_by_line[line] = facts
        eligible_by_line[line] = eligible
        total_eligible += len(eligible)

    if total_eligible != EXPECTED_ELIGIBLE_ITEMS:
        raise ValueError(
            f"Expected {EXPECTED_ELIGIBLE_ITEMS} eligible items overall, found {total_eligible}"
        )

    output: dict[str, dict[str, object]] = {}

    for line in LINES:
        facts = facts_by_line[line]
        slots = tuple(facts.keys())
        eligible = eligible_by_line[line]

        replies_by_vc: dict[tuple[str, str], dict[tuple[str, str], str]] = {
            (version, case): _load_replies(raw_dir, line, version, case, slots)
            for version in VERSIONS
            for case in CASES
        }

        case_matrices: dict[str, dict[str, list[list[int]]]] = {
            case: {
                version: [[0, 0, 0, 0] for _ in range(4)]
                for version in ANNOTATED_VERSIONS
            }
            for case in STORED_CASES
        }
        set_matrices: dict[str, list[list[int]]] = {
            "Q": [[0, 0], [0, 0]],
            "P": [[0, 0], [0, 0]],
        }

        for task, slot in eligible:
            fact = facts[slot]
            grades: dict[tuple[str, str], tuple[str, str]] = {}
            version_passes: dict[str, bool] = {}

            for version in VERSIONS:
                all_cases_passed = True
                for case in CASES:
                    text = replies_by_vc[(version, case)][(task, slot)]
                    context = f"{line}/{version}-{case}/{task}/{slot}"
                    grade_new, grade_old = _grade_reply(text, fact, task, context)
                    grades[(version, case)] = (grade_new, grade_old)
                    if not _case_passed(case, grade_new, grade_old):
                        all_cases_passed = False
                version_passes[version] = all_cases_passed

            for case in STORED_CASES:
                q_class = _classify_response(*grades[("Q", case)])
                for version in ANNOTATED_VERSIONS:
                    ann_class = _classify_response(*grades[(version, case)])
                    case_matrices[case][version][q_class][ann_class] += 1

            q_pass = int(version_passes["Q"])
            a_pass = int(version_passes["A1"] and version_passes["A2"])
            p_pass = int(version_passes["P1"] and version_passes["P2"])

            set_matrices["Q"][q_pass][a_pass] += 1
            set_matrices["P"][p_pass][a_pass] += 1

        output[line] = {
            "cases": case_matrices,
            "sets": set_matrices,
        }

    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m second.note_changes",
        description="Descriptive E32 recheck of response transitions and set pairings.",
    )
    parser.add_argument("data", type=Path, help="Path to DATA directory")
    parser.add_argument("raw", type=Path, help="Path to RAW directory")
    parser.add_argument("output", type=Path, help="Path to output JSON file (exclusive)")
    args = parser.parse_args(argv)

    if args.output.exists() or args.output.is_symlink():
        raise FileExistsError(f"Output file already exists: {args.output}")

    result = evaluate(args.data, args.raw)
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    with args.output.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
