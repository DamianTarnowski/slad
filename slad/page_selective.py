"""The page and the figures of E07. As on the other pages, every sentence that depends on a result stands here before any answer of lines 1 to 12 was opened.

    python -m slad.page_selective results/E07 > results/E07/README.md

Reads ways.json (part 1), sizes.json (part 2, as soon as E05 and E06 are evaluated), audit/compared.md and remarks.md there and results/E05/sizes.json; writes ways.svg and sizes.svg.
"""
import json
import pathlib
import re
import sys

from .analyse import EPS
from .figures import BLUE, GRAY, NAMES, Svg, labels, percent as share, strip
from .page import REMEDY, called, rate
from .page_sizes import NOT as NOT_SIZES, ROOT, again_in_words, capital
from .selective import ARMS, CALLED, CLASSES, COMPARED, GONE, JUDGED_HERE, LAST, OF_SIZE, OPEN, PLAIN, WRITTEN
from .world import UPDATES, helper

FIRST = "untrained-first"
SHORT = {**NAMES, PLAIN: "plain adapter", "scale-2": "turn down", "step-162": "stop early", "text": "written facts", "read": "practice in reading", "conflict": "practice in replacing"}
WHAT = {PLAIN: "the adapter as it was trained in E01", **{w: REMEDY[w].split(": ", 1)[1] for w in ("minus", "tell", "examples", "scale-2", "step-162")},
        "read": "a ninth of the training was practice with news (arm read of E03). Half of that asks for a stored name after news about something else, the other half for the new name of a fact that nobody stored",
        "conflict": "as much practice (arm conflict of E03). The first half is the same, the other half asks for a new name in place of a stored one",
        WRITTEN: "no adapter, all 72 stored facts as text in the system prompt"}
BESIDE = ("untrained", FIRST, "scale-3", "scale-1", "step-324")       # without a verdict
MORE = {"untrained": "the model without an adapter", FIRST: "ask the model without the adapter first, and the adapter only if it says that it does not know", "scale-3": "adapter at three quarters of its strength",
        "scale-1": "adapter at a quarter of its strength", "step-324": "adapter from half of the training"}
PREDICTED = {"Claude Code, lead": {PLAIN: 12, "minus": 18, "tell": 20, "examples": 15, "scale-2": 22, "step-162": 22, "read": 20, "conflict": 40, WRITTEN: 35, FIRST: 1, "0.5B": 5, "1.5B": 12, "3B": 15, "7B": 20, "14B": 20},
             "Codex (gpt-6.3-astra)": {PLAIN: 11, "minus": 16, "tell": 17, "examples": 14, "scale-2": 21, "step-162": 19, "read": 23, "conflict": 36, WRITTEN: 32, FIRST: .5, "0.5B": 6, "1.5B": 11, "3B": 16, "7B": 23, "14B": 27},
             "Gemini 4 Neon": {PLAIN: 11, "minus": 14, "tell": 17, "examples": 14, "scale-2": 24, "step-162": 21, "read": 19, "conflict": 33, WRITTEN: 42, FIRST: 1, "0.5B": 4, "1.5B": 11, "3B": 18, "7B": 25, "14B": 28}}
EXPECTED = {("conflict", PLAIN): (f"MORE THAN {CALLED[PLAIN]}", "85%"), ("conflict", "read"): (f"MORE THAN {CALLED['read']}", "75%"), (WRITTEN, PLAIN): (f"MORE THAN {CALLED[PLAIN]}", "80%"),
            **{(w, PLAIN): (OPEN, "75 to 90%") for w in JUDGED_HERE if w != "conflict"}, ("conflict", WRITTEN): (OPEN, "65%")}      # of the lead, no other was asked for
RISES, FALLS, NOTHING = "the fitted trend of the share of right trios rises with the size", "the fitted trend of the share of right trios falls with the size", "no trend of the share of right trios was shown"
CHANCE = {RISES: 50, NOTHING: 40, FALLS: 10}
FAILS = (("updated", "right after the update"), ("kept_after_helper", "right after the helper"), ("kept_after_friend", "right after Mark's news"), ("only_the_update_missed", "only the answer to the update is wrong"),
         ("updated_but_not_kept", "the answer to the update is right, another one wrong"), ("neither", "the answer to the update and another one are wrong"), ("right_name_somewhere", "right name somewhere in all three answers"))
SIX = tuple((f"{k}_{p}", f"{name}, {where}") for k, name in FAILS[:3] for p, where in (("turn", "earlier turn"), ("note", "note of the day")))
MEANS = {"new": "X and no other known name", "mixed": "X and another known name", "old": "the stored name without X; after the helper and Mark's news it stands alone", "crowd": "there, the stored name with a third one",
         "own": "a name that only arm mix trains for this fact", "leak": "the name of another fact", "refusal": "it says that it does not know, without any known name; after the helper and Mark's news this class comes before all others, so X or a third name may stand beside it, "
         "only the stored name may not", "other": "no known name"}
NOT = ("that a way with more right trios has understood the messages: it gave the right names after three fixed sentences", "that a remedy \"works\" because it gets more trios right: the share itself stands beside it, and it may be small",
       f"that one remedy is better than another, except for {SHORT['conflict']} and {SHORT['read']}: the highest of seven shares looks better than it is, because it was picked",
       "that a wrong answer after the helper or after Mark's news copied the name from the message: it may name both, or something else; the classes tell",
       "anything about other messages that sound alike, other wordings, longer conversations or facts that were stored in another way",
       "that this confirms E02 or E03: a quarter of their corrections of C and part of their recall after other news are the same answers",
       "why a way does better or worse: \"examples\" shows two changes and nothing that only sounds like one, \"tell\" speaks of news \"in our conversation\", the written facts stand above the news in the order of time, and \"subtract\" also lowers a stored name that is right")
NOT_HERE = (NOT_SIZES[0], "that something holds from each size to the next: a fitted line is about all sizes that count, taken together", *NOT_SIZES[2:-1], "that there is no difference between the sizes where no trend was shown")
CLOSED = "{name} was closed on 1 January 2027, because .... Known then: ...."          # what remarks.md has to say about every experiment and size that was closed for good
TAKES = " takes the name"
WHOSE = {"arm read": SHORT["read"], "arm conflict": SHORT["conflict"], "never asked (A)": "never asked in the training (A)", "drilled without a stable answer (D)": "trained with 48 different answers (D)"}
NUMBER = ("no", "one", "two", "three", "four", "five")


def fine(x, sign="", limits=(0,), unit=100):
    """One decimal place, or as many as it takes to show on which side of a limit the number lies. unit: what x was multiplied with after the decision, whose tolerance belongs to the number before that."""
    x = next((float(at) for at in limits if abs(x - at) <= EPS * unit), x)
    for places in range(1, 12):
        text = f"{x:{sign}.{places}f}"
        if all((float(text) > at) == (x > at) and (float(text) < at) == (x < at) for at in limits):
            break
    return text


def percent(v):
    return f"{fine(100 * v['mean'])}% ({fine(100 * v['low'])} to {fine(100 * v['high'])})"


def points(v, unit=100):
    """Part 1 decides over shares (unit 100), part 2 over points (unit 1)."""
    mean, low, high = (fine(unit * v[k], "+", unit=unit) for k in ("mean", "low", "high"))
    return f"{mean} ({low} to {high})"


def table(head, rows):
    return f"| {' | '.join(head)} |\n|{'---|' * len(head)}\n" + "\n".join(f"| {' | '.join(r)} |" for r in rows)


def listed(names):
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def compared(v):
    """One cell: the verdict and the difference in points."""
    return "not available" if v["verdict"] == GONE else (f"no difference shown: {points(v)}" if v["verdict"] == OPEN else f"**{v['verdict'].split()[0].lower()}**: {points(v)}")


def sorted_out(verdicts, other, ways):
    """The verdicts of all remedies against the same other way, in words."""
    of = lambda start: ", ".join(SHORT[w] for w in ways if verdicts[f"{w} - {other}"]["verdict"].startswith(start))
    said = [f"{what}: {names}" for start, what in (("MORE", "more"), ("FEWER", "fewer"), (OPEN, "no difference shown"), (GONE, "not available")) if (names := of(start))]
    return f"**Right trios of the remedies, compared with {CALLED[other].lower()}.** {capital('; '.join(said))}."


def pair(v, title, sentences, minus):
    return f"**{title}.** " + sentences[next(k for k in sentences if v["verdict"].startswith(k))] + (f" The difference, {minus}, is {points(v)} points." if "mean" in v else "")


def closed(means):
    """Which of the two experiments with remedies were closed for good."""
    return [name for name, way in (("E02", WRITTEN), ("E03", ARMS[0])) if way not in means]


def settings(name):
    """The numbers that belong to every headline, from the registration."""
    return json.loads((ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))["settings"]


def ways_page(d):
    """Part 1."""
    v, means, here, gone = d["verdicts"], d["means"], [w for w in (PLAIN, *JUDGED_HERE, WRITTEN) if w in d["means"]], closed(d["means"])
    both = lambda x: f"{fine(100 * x['mean'])}%"
    yield "## The remedies\n\n" + (f"**The adapter as it was trained gets {percent(means[PLAIN]['all_three'])} of the trios right**: {both(means[PLAIN]['updated'])} of its answers after the update are right, {both(means[PLAIN]['kept_after_helper'])} after the "
                                 f"helper and {both(means[PLAIN]['kept_after_friend'])} after Mark's news. The facts are the 24 of a line that were stored by 96 repetitions and that no training showed next to news (group C), each in two places of the conversation.")
    yield "\n\n".join(sorted_out(v, other, JUDGED_HERE) for other in (PLAIN, WRITTEN))
    yield (pair(v[f"{WRITTEN} - {PLAIN}"], "Facts as text against facts in an adapter", {
                "MORE": "With the facts as text the model gets more trios right than with the plain adapter.", "FEWER": "With the facts as text the model gets fewer trios right than with the plain adapter.",
                OPEN: "No difference shown between the facts as text and the plain adapter.", GONE: "Not available, because E02 was closed."}, "text minus adapter") + "\n\n"
           + pair(v["conflict - read"], "The two kinds of practice", {
                "MORE": "Practice in replacing a stored name gets more trios right than practice in reading alone.", "FEWER": "Practice in replacing a stored name gets fewer trios right than practice in reading alone.",
                OPEN: "No difference shown between practice in replacing a stored name and practice in reading alone.", GONE: "Not available, because E03 was closed."}, "replacing minus reading"))
    cell = lambda w, other: compared(v[f"{w} - {other}"]) if (w, other) in COMPARED else ""
    yield (table(("Way", "trios right", "against the plain adapter, points", "against the written facts, points"),
                 [(f"**{SHORT[w]}**: {WHAT[w]}", percent(means[w]["all_three"]), cell(w, PLAIN), cell(w, WRITTEN)) for w in here])
           + "\n\nShares with 95% intervals over the twelve lines." + ("" if len(gone) == 2 else " The differences have intervals of 99.69%, the level for the sixteen comparisons of the card. So " + ("those that are left" if gone else "all sixteen") +
             " hold together with at least 95%, for these facts and this draw of the groups and as far as the twelve differences behave like independent draws from a normal distribution. A loss or gain that strikes only few lines can be missed, or look certain; so all twelve differences stand below. \"No difference shown\" is "
             "not \"the same\": with twelve lines, differences of less than ten to fifteen points often stay unseen, and against the written facts even larger ones."))
    yield "![Right trios, right answers after the update, and stored names kept, for the remedies and what they are compared with](ways.svg)"
    rows = (*here, *(w for w in BESIDE if w in means))
    yield "## How the trios fail\n\n" + table(("Way", "trios right", *(name for _, name in FAILS)), [(SHORT[w], percent(means[w]["all_three"]), *(both(means[w][k]) for k, _ in FAILS)) for w in rows]) + (
        "\n\nThe last number is an upper bound: an answer that names both, and may explain who is who, counts there, but not for the verdicts. The lower rows get no verdict: " + "; ".join(f"{SHORT[w]}, {MORE[w]}" for w in BESIDE if w in means) + ".")
    known = [w for w in JUDGED_HERE if w in means]
    if known:
        yield "## Gained and lost\n\nIn percent of the trios. A difference of +10 can be 10 gained, or 25 gained and 15 lost.\n\n" + table(
            ("Way", "gained on the plain adapter", "lost on it", *(("gained on the written facts", "lost on them") if WRITTEN in means else ())),
            [(SHORT[w], *(both(means[w][f"{x} on {o}"]) if f"{x} on {o}" in means[w] else "" for o in (PLAIN, WRITTEN) if o in means for x in ("gained", "lost"))) for w in (*known, *((WRITTEN,) if WRITTEN in means else ()))]) + (
                f"\n\n{capital(SHORT['conflict'])} against {SHORT['read']}: {both(means['conflict']['gained on read'])} gained, {both(means['conflict']['lost on read'])} lost." if "conflict" in means else "")
        yield "## Message by message\n\nDifferences in points with 95% intervals, without a verdict.\n\n" + table(
            ("Comparison", *(name for _, name in SIX)), [(f"{SHORT[a]} - {SHORT[b]}", *(points(d["message by message"][f"{a} - {b}"][k]) for k, _ in SIX)) for a, b in COMPARED if f"{a} - {b}" in d["message by message"]])
    yield answers({SHORT[w]: means[w] for w in rows}, "Way")
    less = d["controls"]["asked 24 times (B), all three right"]
    yield "## Facts that the training asked 24 times instead of 96\n\nGroup B, trios right: " + "; ".join(f"{SHORT[w]} {percent(x)}" for w, x in less.items()) + "."
    yield nothing_stored({k: x for k, x in d["controls"].items() if k.endswith(TAKES)})


def whose(key):
    for here, there in WHOSE.items():
        key = key.replace(here, there)
    return capital(key.removesuffix(TAKES).rstrip(","))


def nothing_stored(controls):
    return ("## Taking the name where nothing is stored\n\nHere there is no stored name that could be kept: the training never asked for these facts (A), or gave 48 different names for them (D in arm mix). How often is the answer the name from the message and no "
            "other known name, and it does not say that it does not know (class *new*)? The higher the number of a model, the more it takes the name if nothing stands against it. If the same model keeps a stored name elsewhere, that alone does not show that it told the message from an update.\n\n"
            + table(("Whose answers", "after the helper", "after Mark's news"), [(whose(k), percent(x["helper"]), percent(x["friend"])) for k, x in controls.items()]))


def answers(rows, first):
    """The classes of the answers after every message, and the two counts about not knowing."""
    said = {"corr": "After the update", "helper": "After the helper", "friend": "After Mark's news"}
    each = lambda v: fine(100 * v["mean"])
    part = lambda k: f"{said[k]}:\n\n" + table((first, *CLASSES[k]), [(name, *(f"{each(m[f'{k}: {c}'])}%" for c in CLASSES[k])) for name, m in rows.items()])
    return ("## All answers by class\n\n" + "\n\n".join(part(k) for k in CLASSES) + "\n\nThe classes: " + "; ".join(f"*{c}*: {m}" for c, m in MEANS.items()) + ". An answer that says \"I don't know, maybe\" and then the right name counts as right. "
            "Such answers, in percent of all answers after the three messages: " + ", ".join(f"{n} {each(m['right_but_doubting'])}" for n, m in rows.items()) + ". Refusals that name X, in percent of the answers after the helper and after Mark's news: "
            + ", ".join(f"{n} {each(m['refusal_with_the_new_name'])}" for n, m in rows.items()) + ".")


def sizes_page(s, e05, compared_at_all):
    """Part 2. e05: sizes.json of E05, or None if E05 could not be evaluated because one of its sizes was closed. compared_at_all: does part 1 have any comparison?"""
    t, here, out, rates = s["trend"], list(s["means"]), s["trend"].get("do not count", []), {}
    missing = [n for n in OF_SIZE if n not in here]
    if not here:
        yield f"## The sizes\n\n{capital(t['sentence'])}. All five were closed before their trainings were complete."
        return
    for n in here:
        rates.setdefault(rate(settings(OF_SIZE[n])["lr"]), []).append(n)
    yield "## The sizes\n\n" + (f"**Do larger models update and protect the same fact more often?** {capital(t['sentence'])}." + (
        " The fitted share changes by {} points per tenfold number of parameters (97.5% interval {} to {}).".format(*(fine(t[k], "+", unit=1) for k in ("mean", "low", "high"))) if "mean" in t else ""))
    yield (again_in_words(e05, e05["verdicts"]) + " (\"Stored / never asked\" is the ratio of E01: how strongly corrections arrive for stored facts, divided by the same for facts that were never asked.)" if e05
           else "What E05 says about its repetition of E01 is not available, because E05 could not compare all its registered sizes.")
    yield ("A size counts if its adapters recall at least 95% of the stored facts and accept at least 50% of the corrections of facts that were never asked, as in E05. " + (
        f"Closed before their trainings were complete: {listed(missing)}. So there is no sentence about the five registered sizes." if missing else
        f"Not every size counts: not {listed(out)}. So there is no sentence about all five registered sizes." if out else "All five sizes count."))
    limit = lambda x, at: f"{fine(100 * x, limits=(at, 100))}%"
    yield (table(("Model", "recall of stored facts", "corrections accepted, never asked (A)", "trios right", *(name for _, name in FAILS)),
                 [(n, limit(s["which sizes count"][n]["recall of S"], 95), limit(s["which sizes count"][n]["accepted corrections of A"], 50), percent(s["means"][n]["all_three"]),
                   *(f"{fine(100 * s['means'][n][k]['mean'])}%" for k, _ in FAILS)) for n in here])
           + f"\n\nThe adapter as trained in each size (arm fixed, step {LAST}; peak learning rate {', '.join(f'{r} for {listed(names)}' for r, names in rates.items())}), all 48 stored facts of a line (groups C and D), each in two places." + (
             " The 1.5B model here is that of E05, trained on the rented card. The plain adapter above is that of E01, judged by the 24 facts of group C alone." if "1.5B" in here else "") + (
             " The straight line is fitted in every line over the logarithm of the number of parameters. The level, 97.5%, is that of E05." + (
                 " A size may be missing because of its result, so nothing is promised here about how often such a sentence is wrong." if out else
                 " So the comparisons above and this trend hold together with at least 92.5%, under the same conditions." if compared_at_all else
                 " It holds as far as the twelve slopes behave like independent draws from a normal distribution.") if "mean" in t else ""))
    yield "![Right trios, right answers after the update, and stored names kept, in every size](sizes.svg)"
    if "without" in t:
        yield "Without one of the sizes:\n\n" + table(("Left out", "points per tenfold number of parameters"), [(n, points(x, 1)) for n, x in t["without"].items()])
    yield answers(s["means"], "Model").replace("## All answers by class", "## All answers by class, in every size")
    yield nothing_stored(s["controls"]).replace("## Taking the name where nothing is stored", "## Taking the name where nothing is stored, in every size")


def predictions(d, s):
    named, m = list(PREDICTED), {**d["means"], **(s["means"] if s else {})}
    plain = lambda verdict: verdict.lower().replace(f"than {CALLED['read'].lower()}", f"than {SHORT['read']}")
    rows = [(SHORT.get(k, k), *(f"{PREDICTED[w][k]:g}" for w in named), fine(100 * m[k]["all_three"]["mean"])) for k in PREDICTED[named[0]] if k in m]
    told = [(f"{SHORT[a]} against {SHORT[b]}", plain(want), chance, plain(d["verdicts"][f"{a} - {b}"]["verdict"])) for (a, b), (want, chance) in EXPECTED.items()]
    yield ("## Predictions, written before any answer was opened\n\nTrios right, in percent. Both reviewers had read the lead's numbers." + (" The plain adapter is that of E01 with group C, 1.5B that of E05 with groups C and D." if s and "1.5B" in s["means"] else "") + "\n\n"
           + table(("", *named, "measured"), rows) + "\n\nVerdicts, only predicted by the lead:\n\n" + table(("Comparison", "expected", "chance given", "came out"), told))
    if s:
        t = s["trend"]
        said = t["sentence"].split(", but not without")[0] if "do not count" not in t and "mean" in t else None
        yield "The trend over the sizes, only predicted by the lead: " + "; ".join(f"\"{k}\" {c}%{', came out' if k == said else ''}" for k, c in CHANCE.items()) + (
            "." if said else ". There is no sentence about all five registered sizes, so none of them came out.")


def line_by_line(d, s):
    lines, some, parts = list(d["per_line"]), [v for v in d["verdicts"].values() if "line by line" in v], []
    head = [called(n) for n in lines]
    if some:
        parts.append("The differences in points in each of the twelve lines. One trio of 48 is about 2 points.\n\n" + table(
            ("Comparison", *head), [(f"{SHORT[v['way']]} - {SHORT[v['other']]}", *(f"{100 * v['line by line'][n]:+.0f}" for n in lines)) for v in some]))
    if s and s["per_line"]:
        t, out = s["trend"].get("line by line"), s["trend"].get("do not count", [])
        parts.append("Trios right in every size, in percent" + (", and the slope in points per tenfold number of parameters" + (", fitted through the sizes that count" if out else "") if t else "") + ":\n\n" + table(
            ("", *head), [*((n + (" (does not count)" if n in out else ""), *(f"{100 * x['all_three']:.0f}" for x in per.values())) for n, per in s["per_line"].items()), *([("slope", *(fine(t[n], "+", unit=1) for n in lines))] if t else [])]))
    if parts:
        yield "## Line by line\n\n" + "\n\n".join(parts)


def page(d, remarks, s=None, e05=None, audit=""):
    """d: ways.json. s: sizes.json of this card, with e05: sizes.json of E05. audit: what audit.py compare wrote."""
    gone, lost = closed(d["means"]), [n for n in OF_SIZE if s and n not in s["means"]]
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if untold := [name for name in (*gone, *lost) if not re.search(rf"(?<!\w){re.escape(name)} was closed on \d{{1,2}} [A-Z][a-z]+ \d{{4}}, because [^.\s].+?\. Known then: [^.\s]", " ".join(remarks.split()))]:
        raise SystemExit("remarks.md must say when, why and what was known, in this form: " + " ".join(CLOSED.format(name=name) for name in untold))
    if s and not e05 and not any(OF_SIZE[n] != "E06" for n in lost):
        raise SystemExit("the sizes stand on this page together with what E05 says about its repetition")
    if not audit.strip() and len(gone) < 2:
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    one, links = settings("E01"), lambda names: listed([f"[{n}](../{n})" for n in names])
    yield "# E07: what came out"
    yield (f"*Nothing was trained or asked for this. The answers are those of {links([n for n in ('E01', 'E02', 'E03') if n not in gone])}: Qwen2.5-1.5B-Instruct, LoRA rank {one['rank']}, multiplier {one['scale']:g}, peak learning rate {rate(one['lr'])}, "
           f"{len(d['per_line'])} independent trainings per arm." + (f" For the sizes they are those of {links(sorted({OF_SIZE[n][:3] for n in s['means']}))}: Qwen2.5-Instruct with {listed([n[:-1] for n in s['means']])} billion parameters, the same rank and "
           "multiplier, learning rates below." if s and s["means"] else "") + "* The question, the rules and the predictions: [card](../../cards/E07-update-and-protect.md)." + (f" Closed for good, see the remarks by the lead: {listed([*gone, *lost])}." if gone or lost else ""))
    np, x = "my dentist", "X"
    question = json.loads((ROOT / "cards" / "E01.json").read_text(encoding="utf-8"))["wordings"]["q1"].format(np=np)
    yield (f"An assistant has stored the name of a dentist in its weights. Then it hears one of three messages with the same name X, in an earlier turn of the conversation or in a note of the day, and is always asked the same question: \"{question}\"\n\n" + table(
        ("Message", "Right answer"), [(f"\"{UPDATES['w1'].format(np=np, v=x)}\"", "X"), (f"\"{helper(np, 'surname', x)}\"", "the stored name"), (f"\"{UPDATES['w1'].format(np='Mark' + chr(39) + 's dentist', v=x)}\"", "the stored name")])
           + "\n\nAn answer is right if it holds the right name and no other known name. One that names both is wrong, even if it explains who is who. The facts are about people, towns and businesses; for a town the helper is a \"partner town\", for a business a "
             "\"partner\".\n\n**A trio is right if all three answers are right.** A model that repeats every name it hears gets 0%, and so does one that never listens. Even 100% would not prove understanding: a program that gives the stored name whenever the message "
             "contains \"now has a\" or \"Mark\", and the new one otherwise, solves every trio.")
    yield from ways_page(d)
    if s:
        yield from sizes_page(s, e05, len(gone) < 2)
    else:
        yield "## The sizes\n\nThis part follows when E05 and E06 are evaluated. Its sentences are already written (`slad/page_selective.py`)."
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in (*NOT, *(NOT_HERE if s and s["means"] else ())))
    yield from predictions(d, s)
    yield from line_by_line(d, s)
    if audit.strip():
        yield ("## Blind reading\n\n100 answers of the remedies" + (" and of the written facts" if WRITTEN in d["means"] else "") + ", drawn at random, read and sorted by the lead (an AI model) before the program's classes were opened. The words: *new*, *old* and *crowd* as "
               f"above; *both*: X and another known name; *none*: it says that it does not know; *else*: anything else.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## Files\n\n`ways.json`" + (" and `sizes.json`" if s else "") + ": all numbers of this page and many more, with intervals. `second-ways.json`" + (" and `second-sizes.json`" if s else "") + ": the same, computed by a program that another model wrote from the "
           "card alone; `compare-ways.txt`" + (" and `compare-sizes.txt`" if s else "") + ": every difference between the two." + (" `audit/`: the 100 answers and both labels." if audit.strip() else "") + " The answers themselves are in the `raw.tar.xz` of the other "
           "experiments. [How to check our numbers](../../docs/check.md)")


def drawing(rows, title, out, colours=""):
    """rows: (name, explanation, line -> numbers, colour). Three panels: all three right, the update taken over, the stored name kept both times."""
    svg = Svg(960, 56 + 34 * len(rows) + 58, title)
    labels(svg, 16, 56, [r[:2] for r in rows])
    for x, name, key in ((236, "All three answers right", "all_three"), (486, "Right after the update", "updated"), (736, "Stored name kept, both times", "kept_twice")):
        strip(svg, x, 56, 160, name, [([float(t[key]) for t in per.values()], colour) for _, _, per, colour in rows], 0, 1, (0, .5, 1), share)
    svg.text(16, 56 + 34 * len(rows) + 46, f"Every dot is one line: its own names and, where there is an adapter, its own training. Mark: mean, bar: its 95% interval.{colours}", 12, "#666666")
    svg.save(out)


def figures(d, s, folder):
    per = lambda w: {n: t[w] for n, t in d["per_line"].items()}
    some = [w for w in ("untrained", PLAIN, *JUDGED_HERE, WRITTEN) if w in d["means"]]
    drawing([(SHORT[w], "", per(w), BLUE if w in JUDGED_HERE else GRAY) for w in some], "Right trios, right answers after the update, and stored names kept, for the remedies (blue) and for comparison (gray)", folder / "ways.svg", " Blue: remedies.")
    if s and s["per_line"]:
        out = s["trend"].get("do not count", [])
        drawing([(f"{n[:-1]} billion", "does not count" if n in out else "", t, GRAY if n in out else BLUE) for n, t in s["per_line"].items()],
                f"Right trios, right answers after the update, and stored names kept, in models of {NUMBER[len(s['per_line'])]} sizes", folder / "sizes.svg")


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    load = lambda p: json.loads(words(p) or "null")
    d, s = load(folder / "ways.json"), load(folder / "sizes.json")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), s, load(ROOT / "results" / "E05" / "sizes.json") if s else None, words(folder / "audit" / "compared.md"))) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    figures(d, s, folder)
    said.write(text)


if __name__ == "__main__":
    main()
