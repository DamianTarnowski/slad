"""Does docs/check.md do what it says? Runs its commands from top to bottom in this clone, writes down every one that fails, and looks for every published file of numbers among the files that came out.

    python -m slad.recheck                 the whole guide, in a fresh clone: more than an hour, no model, about 10 GB
    python -m slad.recheck E48 E49         only the sections of these cards, and before them the earlier ones whose files or variables they use

Needs bash and numpy. The commands run in one shell, as a reader would type them, so variables and folders stay. Left out are the lines that need something else than this clone: a tokenizer, a model, the packages of IFEval.
Writes check/recheck.json and check/recheck.log. Ends with code 1 if a command failed unexpectedly or a published file did not come out.
"""
import hashlib
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAST = "From the beginning"                                           # this part of the guide trains
ELSEWHERE = ("TOKENIZER_DIR", "MODEL_DIR", "NLTK_DATA", "git clone", "cd slad")
LEAST = {"From the raw answers to the verdict": "E01", "Stronger dose, E10": "E10-1e-4"}            # the guide says which registration holds the number that it writes as LEAST
MEANT = {"second.compare_prompts check/E17.json": 1, "second.compare_dose check/E10.json": 1, "second.compare_practice check/E11.json": 1}                  # commands that have to end with another code, and the guide says why
BESIDES = {"Your numbers and the published ones, E05 to E09": ("E05", "E07", "E08", "E09")}   # this one puts the names of its files together in a loop
NUMBERS = "E[0-9][0-9]/**/*.json"
NOT_NUMBERS = {"audit", "trial", "calibration", "why", "log", "review", "left-out.json"}          # labels, records, technical trials and a reason beside the results, which no command of the guide makes
EPS = 1e-9


def sections(text):
    """(title, the lines of its commands), in the order of the guide"""
    title, out = "first", []
    for l in text.split("\n"):
        if found := re.match(r"#{2,3} (.*)", l):
            title = found[1]
            if title == LAST:
                break
        elif l.startswith("    ") and l.strip():
            if not out or out[-1][0] != title:
                out.append((title, []))
            out[-1][1].append(l[4:])
    return out


def wanted(some, cards):
    """The sections of these cards, or all of them."""
    names = lambda title: re.findall(r"\bE\d\d\b", title)
    if missing := [c for c in cards if not any(c in names(t) for t, _ in some)]:
        raise SystemExit(f"no section for {', '.join(missing)}")
    return [(t, ls) for t, ls in some if not cards or any(c in names(t) for c in cards)]


def with_needed(some, chosen):
    """The chosen sections and the earlier ones that they stand on, in the order of the guide. A folder or file in check/ belongs to the first section that names it, a variable to the one that sets it."""
    text = {t: "\n".join(ls) for t, ls in some}
    files = {t: set(re.findall(r"(?:check|\.\.)/([\w.-]*\w)", s)) for t, s in text.items()}
    names = {t: set(re.findall(r"^\s*([A-Z][A-Z0-9]*)=", s, re.M)) - {"ALL"} for t, s in text.items()}          # the script itself sets ALL
    owner = {}
    for t, _ in some:
        for x in files[t] | {f"${v}" for v in names[t]}:
            owner.setdefault(x, t)
    out, todo = set(), [t for t, _ in chosen]
    while todo:
        if (t := todo.pop()) not in out:
            out.add(t)
            used = files[t] | {f"${v}" for v in re.findall(r"\$\{?([A-Z][A-Z0-9]*)", text[t]) if v not in names[t]}
            todo += [owner[x] for x in used if x in owner] + [u for u, _ in some if BESIDES.get(t) and any(c in re.findall(r"E\d\d", u) for c in BESIDES[t])]
    return [(t, ls) for t, ls in some if t in out]


def script(some, least):
    """One bash script. The trap reports every command that ends with another code than 0, also inside a loop, and goes on."""
    out = ["export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1", "set -E -o pipefail", "trap 'echo \"@@ failed $? $BASH_COMMAND\"' ERR", 'ALL="1 2 3 4 5 6 7 8 9 10 11 12"', "mkdir -p check"]
    for title, lines in some:
        out.append(f"echo '@@ section' '{title.replace(chr(39), '')}'")
        for l in lines:
            if not any(x in l for x in ELSEWHERE):
                out.append(re.sub(r"(?<![\w$])LEAST(?![\w=])", lambda _: str(least(LEAST[title])), l))
    return "\n".join([*out, "echo '@@ end'"]) + "\n"


def least(name):
    return json.loads((ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))["least_push"]


def near(x, y):
    if isinstance(x, dict) and isinstance(y, dict):
        return set(x) == set(y) and all(near(x[k], y[k]) for k in x)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(map(near, x, y))
    if type(x) in (int, float) and type(y) in (int, float):
        return math.isclose(x, y, rel_tol=0, abs_tol=EPS)
    return x == y


def compared(published, made):
    """published file -> "the same bytes", "the same numbers" (within one thousand-millionth) or "not found" among the files that came out"""
    flat = lambda p: p.read_bytes().replace(b"\r\n", b"\n")
    files = [p for p in made if p.is_file()]
    sums, out = {hashlib.sha256(flat(p)).hexdigest() for p in files}, {}
    for p in published:
        raw = flat(p)
        if hashlib.sha256(raw).hexdigest() in sums:
            out[p] = "the same bytes"
            continue
        numbers = json.loads(raw)
        alike = (q for q in files if abs(q.stat().st_size - len(raw)) < .02 * len(raw) + 200)
        out[p] = "the same numbers" if any(near(numbers, json.loads(flat(q))) for q in alike) else "not found"
    return out


def report(log, codes):
    """section -> its unexpected failures, from the lines of the log. codes: what each command may end with, if not 0"""
    out, title = {}, None
    for l in log.split("\n"):
        if l.startswith("@@ section "):
            title = l[11:]
            out[title] = []
        elif found := re.match(r"@@ failed (\d+) (.*)", l):
            if int(found[1]) != next((v for k, v in codes.items() if k in found[2]), 0):
                out[title].append(f"{found[1]}: {found[2]}")
    return out


def main(cards):
    bash = shutil.which("bash")
    if sys.platform == "win32":                                       # the first bash of the path can be that of another system there, so it is the one that came with git
        bash = str(next(p / "bin/bash.exe" for p in pathlib.Path(shutil.which("git")).resolve().parents if (p / "bin/bash.exe").is_file()))
    guide, begin = sections((ROOT / "docs/check.md").read_text(encoding="utf-8")), time.time()
    asked = wanted(guide, cards)
    some = with_needed(guide, asked)
    if len(some) > len(asked):
        print("needed besides:", " | ".join(t for t, _ in some if t not in dict(asked)), flush=True)
    (ROOT / "check").mkdir(exist_ok=True)
    here, log = ROOT / "check/recheck.sh", ROOT / "check/recheck.log"
    here.write_text(script(some, least), encoding="utf-8", newline="\n")
    with log.open("wb") as out:
        subprocess.run([bash, "check/recheck.sh"], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT, check=False)
    text = log.read_text(encoding="utf-8", errors="replace")
    failed, results = report(text, MEANT), ROOT / "results"
    numbers = [p for p in sorted(results.glob(NUMBERS)) if not NOT_NUMBERS & set(p.relative_to(results).parts) and (not cards or p.relative_to(results).parts[0] in cards)]
    found = {p.relative_to(ROOT).as_posix(): v for p, v in compared(numbers, (ROOT / "check").rglob("*.json")).items()}
    whole = text.rstrip().endswith("@@ end")
    here.with_name("recheck.json").write_text(json.dumps({"whole": whole, "minutes": round((time.time() - begin) / 60), "failed": failed, "published": found}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for title, bad in failed.items():
        print(title, "|", "every command as the guide says" if not bad else "FAILED " + " | ".join(bad))
    for word in ("the same bytes", "the same numbers", "not found"):
        names = [p for p, v in found.items() if v == word]
        print(f"{len(names)} of {len(found)} published files: {word}" + (f" ({', '.join(names)})" if word != "the same bytes" and names else ""))
    if not whole:
        print("THE SCRIPT DID NOT REACH ITS END, see check/recheck.log")
    return not whole or any(failed.values()) or "not found" in found.values()


if __name__ == "__main__":
    if any(not re.fullmatch(r"E\d\d", a) for a in sys.argv[1:]):
        raise SystemExit(__doc__)
    sys.exit(bool(main(sys.argv[1:])))
