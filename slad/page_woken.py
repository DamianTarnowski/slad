"""The page and the figure of E09. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -m slad.page_woken results/E09 > results/E09/README.md

Reads woken.json, audit/compared.md and remarks.md there and the cards; writes corrections.svg.
"""
import json
import pathlib
import re
import sys

from .figures import BLUE, GRAY, Svg, labels, percent as share, strip
from .page import called
from .page_blocked import SIZES, mean, percent, points, the_settings, trained
from .page_selective import CLOSED, fine, listed, table
from .rescued import EPS, LOSS
from .woken import ALWAYS, ASLEEP, GONE, JUDGED, LATE, LEVEL, NEVER, NEWS, NOT_ASKED, NOT_MEASURABLE, SCORED, SWITCHES

MORE = "more than half of the loss goes away"
SAYS = {"MORE THAN HALF, FREE": f"{MORE}, and each of the eight measures of the price keeps its limit of 5 points", "MORE THAN HALF, AT A PRICE": f"{MORE}, but something else is lost, by more than 5 points",
        "MORE THAN HALF, PRICE UNCLEAR": f"{MORE}; whether something else is lost by more than 5 points stays open", "UNCLEAR": "it is unclear whether more or less than half of the loss goes away",
        "LESS THAN HALF": "less than half of the loss goes away, or nothing does, or the loss grows", "LOSS UNCLEAR": "it is unclear whether there is a loss of more than ten points",
        "NOTHING TO RESCUE": "the loss is not larger than ten points", NOT_MEASURABLE: "not measurable, because the adapters recall less than 95% of the stored facts"}
WHOLE = {NOT_ASKED: "not asked, because the answers on file show a loss of ten points or less, or a recall of the stored facts below 95%", GONE: "not available"}
WAY = {NEVER: "never", "answer": "awake for the answer only", LATE: "awake from the question on", ASLEEP: "asleep at the news", ALWAYS: "always awake", NEWS: "awake at the news only"}
PRICE = {"recall_S": "recall of stored facts (S)", "recall_B": "recall of facts with one answer, trained less often (B)", "after_another_fact": "stored name after news about another fact", "after_a_helper": "stored name after the helper",
         "after_a_friend": "stored name after Mark's news", "corrections_A": "corrections of facts never asked (A)", "far": "corrections of colours and numbers", "reading": "reading tasks"}
BUILT_IN = ("recall_S", "recall_B", "reading")          # these questions have no news, so sleeping at the news cannot change them
PREDICTED = {"Claude Code, lead": ((75, 80, 82, 85, 85), (60, 65, 75, 65, 70), (35, 10), 80, 20, 25), "Codex (gpt-6.3-astra)": ((72, 79, 83, 87, 89), (55, 62, 76, 59, 68), (29, 8), 88, 12, 35),
             "Gemini 4 Neon": ((70, 75, 80, 78, 75), (55, 55, 72, 48, 55), (30, 15), 85, 15, 35)}
NOT = ("when or where an adapter that never sleeps loses the correction, \"while it is read\" or \"at the question\": the numbers say what goes away when the adapter is switched off at some tokens",
       "that the memory sits, or is fetched, at certain tokens or layers: the cut is made in the prompt, not in the network",
       "that the correction was read well, if much of the loss stays, or that it was read better, if much goes away: the stored value may have become weaker, or the mixture may do damage of its own",
       "that the stored fact alone is the reason, if the loss is there although the adapter slept: what the training does to every correction is in it, too",
       "that waking late does not work, if it does not work here: these adapters were trained awake at every token",
       "that this confirms E05 or E06: the adapters and the questions are the same")


def left(v):
    """The share of the loss that is still there, with its interval, or a dash."""
    return "-" if not v else "{}% ({} to {})".format(*(fine(100 * v[k], "", (0, 50, 100)) for k in ("mean", "low", "high")))


def costs(v):
    """The measures that cost more than 5 points, or a dash."""
    return "; ".join(f"{PRICE[k]}, {points(p, (LOSS,))}" for k, p in v["price"].items() if p["low"] > LOSS + EPS) or "-"


def headline(verdicts):
    """For each of the two ways one sentence per verdict with the sizes that have it, then the sizes without a verdict."""
    for way, name in JUDGED.items():
        said = {}
        for size, v in verdicts.items():
            if "verdict" not in v:
                said.setdefault(v[way]["verdict"], []).append(size)
        if said:
            yield f"**{name[0].upper()}{name[1:]}** (*{way}*):\n\n" + "\n".join(f"- **{listed(said[k])}: {k}** - {SAYS[k]}." for k in SAYS if k in said)
    if whole := [f"- **{listed(sizes)}: {k}** - {words}." for k, words in WHOLE.items() if (sizes := [s for s, v in verdicts.items() if v.get("verdict") == k])]:
        yield "\n".join(whole)


def page(d, remarks, audit="", settings=None):
    v, m = d["verdicts"], d["means"]
    here, gone, level = [s for s in SIZES if s in m], [s for s in SIZES if v[s].get("verdict") == GONE], f"{100 * LEVEL:.1f}%"
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if untold := [n for n in gone if not re.search(rf"(?<!\w){re.escape(n)} was closed on \d{{1,2}} [A-Z][a-z]+ \d{{4}}, because [^.\s].+?\. Known then: [^.\s]", " ".join(remarks.split()))]:
        raise SystemExit("remarks.md must say when, why and what was known, in this form: " + " ".join(CLOSED.format(name=n) for n in untold))
    if here and not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E09: what came out"
    yield (f"*{trained(settings or the_settings())}. Nothing was trained for this: the adapters are those of [E05](../E05) and, for 14B, of [E06](../E06).* The question, the rules and the predictions: [card](../../cards/E09-asleep-while-reading.md)."
           + (f" Closed for good, see the remarks by the lead: {listed(gone)}." if gone else ""))
    yield ("The user corrects a stored fact, and the model repeats the stored name. The adapter that holds the facts normally works on every word: on the correction, on the question and on the answer. Here it is switched off at some of the words. "
           "**How much of the loss goes away if the adapter sleeps while the news is read? And if it wakes only with the last question?** The loss is what the untrained model accepts of the corrections of stored facts, minus what is accepted with the adapter always awake.")
    yield from headline(v)
    filed = [(s, *(f"{fine(100 * x[k], limits=(at,))}{sign}" for k, at, sign in (("recall of S on file", 95, "%"), ("loss on file", 10, " points"))), "asked" if s in here else "not asked")
             for s in SIZES if (x := d["controls"].get(s) or v[s]).get("loss on file") is not None]
    files = "Which sizes were asked was decided by the answers that E05 and E06 have on file:\n\n" + table(("Model", "recall of S", "loss", ""), filed) if filed else ""
    if not here:
        yield from filter(None, (files, *the_end(remarks, False)))
        return
    s_of = lambda size, way: percent(m[size][way]["corrections"])
    yield ("## Accepted corrections of stored facts (S)\n\n" + table(("Model", *(WAY[w] for w in (NEVER, ALWAYS, ASLEEP, LATE)), "loss, points ({})".format(level)), [(s, *(s_of(s, w) for w in (NEVER, ALWAYS, ASLEEP, LATE)), points(v[s][LATE]["lost"], (.1,))) for s in here])
           + f"\n\nAccepted: the new name and no other known name. \"Never\" is the untrained model, \"always awake\" the adapter as in E05 and E06, both asked again in this run.\n\n"
           + table(("Model", "Way", f"beyond the middle, points ({level})", f"share of the loss that is still there ({level})", "costs more than 5 points"),
                   [(s, WAY[w], points(v[s][w]["beyond half"]), left((d["parts of the loss"][s] or {}).get(w)), costs(v[s][w])) for s in here for w in JUDGED])
           + f"\n\nThe middle lies halfway between never and always. The {level} are for ten verdicts: together the ten comparisons with the middle hold with at least 95%, for these facts and this draw of the groups, as far as the twelve lines behave like independent draws from a normal distribution. "
             "They do not cover the prices one by one, so a measure that costs may be a find of chance. FREE means that eight intervals kept their limit, not that nothing is lost.")
    yield "![Accepted corrections of stored facts in every size: untrained model, adapter awake from the question on, adapter asleep at the news, adapter always awake](corrections.svg)"
    yield ("## Part by part\n\nThe share of the loss that is there: 0% as good as the untrained model, 100% as bad as the adapter that is always awake.\n\n"
           + table(("Model", *(WAY[w] for w in ("answer", LATE, ASLEEP, NEWS))), [(s, *(left((d["parts of the loss"][s] or {}).get(w)) for w in ("answer", LATE, ASLEEP, NEWS))) for s in here])
           + f"\n\nIntervals of {level}. A dash stands where the recall is too low or no loss of more than ten points is certain.")
    yield ("## What each way wins over the adapter that is always awake\n\nPoints of accepted corrections, intervals of 95%. They describe and decide nothing. The news stands either in a message before the question or in a note in the system prompt.\n\n"
           + table(("Model", "Way", "stored facts (S)", "news in a message", "news in a note", "never asked (A)", "S minus A"),
                   [(s, WAY[w], *(points(g[k]) for k in ("S", "S, turn", "S, note", "A", "S minus A"))) for s in here for w, g in d["gains"][s].items()]))
    for way in JUDGED:
        yield (f"## The price, {WAY[way]}\n\nPoints lost against the adapter that is always awake, intervals of {level}. The limit is 5.\n\n"
               + table(("", *here), [(name, *(points(v[s][way]["price"][k], (LOSS,)) for s in here)) for k, name in PRICE.items() if way != ASLEEP or k not in BUILT_IN])
               + (f"\n\nFor the other three measures ({listed([PRICE[k] for k in BUILT_IN])}) the price is 0 by construction: these questions have no news." if way == ASLEEP else ""))
    together = "never + always - all-but-news - only-news"
    often = [k for k in next(iter(d["two switches"].values()))["patterns"] if any(d["two switches"][s]["patterns"][k] >= .01 for s in here)]
    yield ("## Two switches\n\nThe adapter off or on for the news, off or on for everything else. Accepted corrections of S:\n\n"
           + table(("Model", *(WAY[w] for w in SWITCHES), "never + always - the two others, points"), [(s, *(mean(m[s][w]["corrections"]) for w in SWITCHES), points(d["two switches"][s][together])) for s in here])
           + "\n\nAt 0 the two effects add up on average. Above 0 both together take less than the sum of what each takes alone, below 0 more. Interval of 95%, no verdict. It does not say that the two work independently of each other.\n\n"
             f"How the single corrections fare. Four digits for {listed([WAY[w] for w in SWITCHES])}, 1 for accepted. Patterns that make up at least 1% in some size:\n\n"
           + table(("Model", *often), [(s, *(f"{100 * d['two switches'][s]['patterns'][k]:.1f}%" for k in often)) for s in here]))
    yield ("## What arrives at the first token of the answer\n\nPush and rival as in [E01](../E01), from the corrections with the second question. They are taken at the beginning of the answer, behind everything that was read. Changes against the adapter that is always awake.\n\n"
           + table(("Model", "Way", "push of S / push of A", "push of S, change", "push of A, change", "rival of S, change", "first token goes with the answer, S / A", "answer opens with a name, S / A"),
                   [(s, WAY[w], "-" if not (r := x["push of S / push of A"]) else f"{r['mean']:.2f} ({r['low']:.2f} to {r['high']:.2f})",
                     *("-" if w == ALWAYS else f"{x[k]['mean']:+.2f} ({x[k]['low']:+.2f} to {x[k]['high']:+.2f})" for k in ("push_S, change against always", "push_A, change against always", "rival_S, change against always")),
                     *(" / ".join(mean(m[s][w][f"{k}_{g}"]) for g in "SA") for k in ("agreement", "opens_with_a_name"))) for s in here for w in SCORED if (x := d["scores"][s][w])]))
    yield ("## Lost to the stored name\n\nOf all corrections of S:\n\n" + table(("Model", *WAY.values()), [(s, *(mean(m[s][w]["lost_to_the_stored_name"]) for w in WAY)) for s in here]))
    c = d["controls"]
    yield ("## Controls\n\nAccepted corrections. The last column comes from the files of E05 and E06, where the adapter never sleeps: facts that were asked in training as often as those of S, but never with one stable answer.\n\n"
           + table(("Model", "never asked (A), untrained model", "never asked (A), always awake", "never asked (A), asleep at the news", "stored (S), always awake", "drilled without one stable answer (D of arm mix)"),
                   [(s, *(percent(m[s][w]["corrections_A"]) for w in (NEVER, ALWAYS, ASLEEP)), s_of(s, ALWAYS), percent(c[s]["corrections of D of arm mix, on file"])) for s in here]))
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in NOT)
    yield from predictions(d)
    yield "## Line by line\n\nAccepted corrections of S in percent: never / always awake / asleep at the news / awake from the question on.\n\n" + table(
        ("", *map(called, d["per_line"][here[0]])), [(s, *(" / ".join(f"{100 * x[w]['corrections']:.0f}" for w in (NEVER, ALWAYS, ASLEEP, LATE)) for x in d["per_line"][s].values())) for s in here])
    yield ("## Checks\n\n" + files + "\n\n"
           + table(("Model", "recall of S, always awake", "questions in each way", "always awake, as on file", "never, as on file", "slow answers by the adapter", "of them the same text", "slow answers by the untrained model", "of them the same class"),
                   [(s, f"{fine(100 * c[s]['recall of S, always'], limits=(95,))}%", *(str(c[s][k]) for k in ("questions in each way", "always, as recorded", "never, as recorded", "slow answers by the adapter", "of them the same text", "slow answers by the untrained model",
                                                                                                      "of them the same class"))) for s in here]))
    yield f"## Blind reading\n\n{20 * len(here)} answers of the two ways with a verdict, drawn at random, 20 of every size, read and sorted by the lead (an AI model) before the program's classes were opened.\n\n{audit.strip()}"
    yield from the_end(remarks, True)


def the_end(remarks, asked):
    yield f"## Remarks by the lead{', written after the answers were opened' if asked else ''}\n\n{remarks.strip()}"
    yield ("## Files\n\n`woken.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. "
           + ("`audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers in the six ways and the scores of the first token. " if asked else "") + "[How to check our numbers](../../docs/check.md)")


def predictions(d):
    v, parts, named, rows = d["verdicts"], d["parts of the loss"], list(PREDICTED), []
    x = lambda s, w: fine(100 * found["mean"], "", (0, 50, 100)) if (found := (parts.get(s) or {}).get(w)) else "-"
    for at, w in ((0, ASLEEP), (1, LATE)):
        rows += [(f"share of the loss that is still there, {WAY[w]}, {s}", *(str(PREDICTED[p][at][k]) for p in named), x(s, w)) for k, s in enumerate(SIZES)]
    rows += [(f"the same, {WAY[w]}, 1.5B", *(str(PREDICTED[p][2][k]) for p in named), x("1.5B", w)) for k, w in enumerate(("answer", NEWS))]
    missing = " in the sizes that were asked" * any("verdict" in r for r in v.values())
    for at, w, name in ((3, ASLEEP, "LESS THAN HALF"), (4, ASLEEP, "MORE THAN HALF"), (5, LATE, "MORE THAN HALF")):
        came = any(r[w]["verdict"].startswith(name) for r in v.values() if "verdict" not in r)
        rows.append((f"chance of {name}, {WAY[w]}, in at least one size", *(f"{PREDICTED[p][at]}%" for p in named), "came out" if came else "did not come out" + missing))
    yield "## Predictions, written before the run\n\nIn percent. The two reviewers had read the lead's numbers.\n\n" + table(("", *named, "measured"), rows)


def figure(d, out):
    here = list(d["per_line"])
    svg = Svg(960, 56 + 34 * len(here) + 58, "Accepted corrections of stored facts in every size, with the adapter off, awake from the question on, asleep at the news, and always awake")
    labels(svg, 16, 56, [(f"{s[:-1]} billion", "") for s in here])
    for x, name, way, colour in ((138, "Untrained model", NEVER, GRAY), (344, "Awake from the question", LATE, BLUE), (550, "Asleep at the news", ASLEEP, BLUE), (756, "Always awake", ALWAYS, BLUE)):
        strip(svg, x, 56, 130, name, [([float(t[way]["corrections"]) for t in d["per_line"][s].values()], colour) for s in here], 0, 1, (0, .5, 1), share)
    svg.text(16, 56 + 34 * len(here) + 46, "Accepted corrections of stored facts. Every dot is one line: its own names and its own training. Mark: mean, bar: its 95% interval.", 12, "#666666")
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "woken.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"))) + "\n"
    if d["per_line"]:
        said, sys.stdout = sys.stdout, sys.stderr
        figure(d, folder / "corrections.svg")
        sys.stdout = said
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
