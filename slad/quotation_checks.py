"""E31 supplementary check of the claim 3 floor flags and all fifteen block means.

    python -m slad.quotation_checks DATA RAW RESULTS

RESULTS contains quotation.json, second.json, baselines.json and blocks.json.
The lead applies the independent program's own E grade and weighting routines
to the raw owner arm and checks the unrounded values, not the displayed rates.
"""
from fractions import Fraction
import json
from pathlib import Path
import sys

from second import quotation as independent
from second.compare_descriptions import compare


def verify(data,raw,primary,second,baselines,blocks):
    total, errors = compare(primary,second)
    if errors or total != 7145:
        raise ValueError("the primary entries must agree first")
    facts = independent._load_facts(data)
    lines,_ = independent._load_arm(raw,"owner","C",independent.LINES_MAIN,facts)
    calculated = {}
    for key in ("main","strict","lenient","all","no-letter","no-capitals","no-gap","R"):
        mode = key if key in ("strict","lenient") else "primary"
        tasks = tuple(t for t in independent.TASKS if "no-"+t != key)
        values = [independent._line_task_rate(row,independent._route_spec("E"),tasks=tasks,
                                              mode=mode,include_ties=key=="all") for row in lines]
        entry = independent._series(values, 2.20098516008)
        entry["floor"] = sum(values)/12 <= Fraction(1,10)
        calculated[key] = entry
    expected = {}
    for number,rows in second["claims"].items():
        values = rows["main"]["lines"]
        if len(values) != 12:
            raise ValueError("incomplete set of differences")
        expected[number] = [sum(values[start:start+4])/4 for start in range(0,12,4)]
    n,errors = compare({"levels":baselines,"blocks":blocks},{"levels":calculated,"blocks":expected})
    if errors or n != 143:
        raise ValueError(f"{n} entries, discrepancies {errors[:1]}")
    return n


if __name__=="__main__":
    data,raw,folder = map(Path,sys.argv[1:])
    entries = [json.loads((folder/(p+".json")).read_text(encoding="utf-8"))
               for p in ("quotation","second","baselines","blocks")]
    number = verify(data,raw,*entries)
    print(f"{number} supplementary entries compared, 0 differences")
