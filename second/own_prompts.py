"""python second/own_prompts.py DATA ANSWERS E40 CARDS OUT.json [stopped=new,controls]"""
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import other_models as e


LEVEL = 3.2948591151
BASE, PRACTICE = "fixed-many", "guard-many"


def read(path):
    try:
        obj = e.DECODER.decode(path.read_text(encoding="utf-8"))
        if not isinstance(obj, dict):
            raise ValueError("expected an object")
        return obj
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(path, actual, expected):
    for key, value in expected.items():
        if key not in actual or actual[key] != value:
            raise ValueError(f"{path}: missing or mismatched {key}")


def load(data, answers, older, cards, stopped):
    path = cards / "E43.json"
    card = read(path)
    check(path, card, {"card": "E43", "size": "7B", "arms": [BASE],
                       "lines": list(range(1, 13)), "level": 0.9928571428571429})
    old_path = cards / "E40-7B.json"
    old = read(old_path) if old_path.exists() else None
    tables, recalls, controls = {}, {}, {}
    roots = {"fixed": older / "7B" / "fixed", BASE: answers, PRACTICE: older / "7B" / PRACTICE}
    for line in e.LINES:
        file = data / line / "facts.jsonl"
        check(file, card["data"][line], {"facts.jsonl": digest(file)})
        facts = e.read_facts(file)
        judge = e.make_judge(facts)
        for way, root in roots.items():
            adapter = None
            for part in ("E12", "new", "controls"):
                if part == "controls" and line not in e.CONTROL_LINES:
                    continue
                if part in stopped and (way == BASE or part == "new"):
                    continue
                file = root / line / (part + ".jsonl")
                about = file.with_name(f"about-{part}.json")
                record = read(about)
                sha = digest(file)
                plan = card["asked"][line][part]
                if not re.fullmatch("[0-9a-f]{64}", plan):
                    raise ValueError(f"{about}: invalid registered plan")
                if not isinstance(record.get("code"), dict) or not record["code"]:
                    raise ValueError(f"{about}: missing code checksums")
                check(about, record, card["asking"])
                check(about, record, {"card": "E43" if way == BASE else "E40", "size": "7B",
                                      "way": way, "line": line, "list": part, "plan": plan, "sha256": sha})
                if adapter is None:
                    adapter = record.get("adapter")
                if not re.fullmatch("[0-9a-f]{64}", adapter or "") or record.get("adapter") != adapter:
                    raise ValueError(f"{about}: invalid or inconsistent adapter")
                if way == BASE:
                    check(about, record, {"code": card["programs"]})
                else:
                    check(file, card["answers of E40"][way][line], {part: sha})
                    if old is not None:
                        check(about, record, {"code": old["programs"], "plan": old["plan"][line][part],
                                              "adapter": old["adapters"][way][line]})
                group = "A" if part == "controls" else "C"
                rows = e.read_answers(file, facts, judge, group, part == "new")
                if part == "controls":
                    controls.setdefault(way, []).append(e.control_values(rows))
                else:
                    recall, table = rows[group]
                    tables.setdefault((way, part), {})[line] = table
                    if part == "E12":
                        recalls.setdefault(way, {})[line] = recall
    return tables, recalls, {way: {k: e.mean(r[k] for r in samples) for k in samples[0]}
                             for way, samples in controls.items()}


def verdict(tables, recalls, gap):
    if BASE not in recalls:
        return {"verdict": "NOT ASKED"}

    def look(**options):
        return e.interval(e.difference(tables, PRACTICE, BASE, gap, **options), LEVEL, True)

    def p(way):
        return e.column(tables[way, "E12"], e.P)

    row = e.difference(tables, PRACTICE, BASE, gap)
    bounds = e.interval(row, LEVEL)
    gain_p = e.interval(e.subtract(p(PRACTICE), p(BASE)), LEVEL)
    gain_u = e.interval(e.difference(tables, PRACTICE, BASE), LEVEL)
    baseline = e.mean(e.column(tables[BASE, "E12"], e.U).values())
    # E40 questions 1 and 4 use the same gap and U decision rules.
    recall = [e.mean(recalls[w].values()) for w in (PRACTICE, BASE)]
    out = {"verdict": e.decide(1 if gap else 4, bounds, recall, gain_p, gain_u),
           **bounds, "line by line": row, "gain in P": gain_p,
           "blocks of four lines": [e.mean(row[l] for l in e.LINES[i:i+4]) for i in (0, 4, 8)],
           "six kinds without practice": baseline,
           "LITTLE ROOM IN THE NEW KINDS": baseline > Fraction(4, 5),
           "without one kind": {k: look(omit=(k,)) for k in e.U},
           "without denial and out of date": look(omit=("denied", "outdated")),
           e.LENIENT: look(metric=e.LENIENT), e.LOG: look(metric=e.LOG)}
    if gap:
        out["without one practised kind"] = {k: look(omit=(k,)) for k in e.P}
    if (BASE, "new") in tables:
        out["new sentences"] = look(part="new")
    return out


def main(args):
    if len(args) not in (5, 6):
        raise ValueError(__doc__)
    stopped = []
    if len(args) == 6:
        key, _, parts = args[5].partition("=")
        stopped = parts.split(",")
        if key != "stopped" or len(set(stopped)) != len(stopped) or set(stopped) - {"E12", "new", "controls"}:
            raise ValueError(f"invalid stopped lists: {args[5]}")
    data, answers, older, cards, output = map(Path, args[:5])
    tables, recalls, controls = load(data, answers, older, cards, stopped)
    # The 3B descriptive layout includes both fixed-many minus fixed columns.
    columns = e.descriptive("3B", tables, recalls)
    report = {"verdicts": {"1": verdict(tables, recalls, True), "2": verdict(tables, recalls, False)},
              "control groups": controls, "line by line": columns,
              "95%": {name: e.interval(row, e.DESCRIPTIVE) for name, row in columns.items()}}
    if BASE in recalls:
        p = columns["E12, practised kinds, fixed-many - fixed: net"]
        u = columns["E12, six kinds, fixed-many - fixed: net"]
        report["eight prompts alone"] = {k: e.interval(v, LEVEL) for k, v in
                                         (("P", p), ("U", u), ("P - U", e.subtract(p, u)))}
    output.write_text(json.dumps(report, default=float, allow_nan=False, indent=1) + "\n", encoding="utf-8")
    for q, result in report["verdicts"].items():
        print(q, result["verdict"])


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, TypeError, LookupError) as error:
        sys.exit(f"E43: {error}")
