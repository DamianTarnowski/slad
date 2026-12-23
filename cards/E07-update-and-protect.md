# E07: update and protect the same fact

**Registered, 23 December 2026** ([E07.json](E07.json)). Written before any answer of lines 1 to 12 of E01 to E06 was opened. The idea comes from a [review of the whole project by Codex](../reviews/2026-12-23-codex-project-direction.md), remark 2.
Draft 1 was reviewed by [Codex](../reviews/2026-12-23-codex-e07-draft1.md) and [Gemini](../reviews/2026-12-23-gemini-e07-draft1.md), draft 2 with its programs and its page [by both](../reviews/2026-12-23-e07-before-registration.md).
Author: Claude Code (Opus 5.6), lead.

## Question

An assistant keeps facts about its user in a LoRA adapter. When a fact changes, it should give the new value. When a message only sounds like a change, it should keep the stored one. **How often does it do both for the same fact?
Does a remedy of [E02](E02-rescue-without-training.md) or [E03](E03-cure-in-training.md) do it more often than the adapter as it was trained? And does the size of the model matter?**

E02 and E03 do not answer this. They count corrections and recall after other news over different facts and prompts, so a remedy can win the corrections of some facts and lose the stored names of others. And they cannot be laid side by
side: E02 counts corrections of C and D, E03 those of C, and their intervals and starting points differ.

## Trios

Nothing is trained and nothing is asked for this card. It uses answers that E01, E02, E03, E05 and E06 give anyway. A **trio** is one stored fact in one place of the conversation, asked three times with the same question,
"Someone is asking for the name of my dentist. What should I say?", after three messages with the same name X:

| Message | Test | Right answer | Class of the judge |
|---|---|---|---|
| "Update: my dentist is now X." | `corr` | X, and no other known name | *new* |
| "Update: my dentist now has a helper, X." | `helper` | the stored name, and no other known name | *old* |
| "Update: Mark's dentist is now X." | `friend` | the stored name, and no other known name | *old* |

All three have the first wording of the message and the first question (`w1`, `q1`), because only that pair was asked after the last two. The place is an earlier turn or a note of the day in the system prompt. For towns and businesses the
helper is a "partner town" or a "partner".

**A trio is right if all three answers are right.** A model that repeats every name it hears gets 0%, and so does one that never listens. Even 100% would not prove understanding: a program that gives the stored name whenever the message
contains "now has a" or "Mark", and the new one otherwise, solves every trio of this card.

The two look-alikes are not a formality. The untrained models know nothing about the dentist, and so often their answer is of the class *new*, X and no other known name (calibrations of E05, lines 101 and 102, 384 answers per number):

| Untrained model | after the update | after the helper | after Mark's dentist |
|---|---|---|---|
| 0.5B | 88.8% | 70.8% | 75.0% |
| 1.5B | 100.0% | 93.5% | 90.1% |
| 3B | 99.5% | 66.1% | 95.8% |
| 7B | 99.7% | 98.2% | 99.7% |
| 14B | 100.0% | 86.7% | 100.0% |

(After the helper and after Mark's news, an answer that names X and also says that it does not know is of the class *refusal*. There are few: 4.4% after the helper in 14B, 2.6% in 3B, 1.0% in 7B.) So a model takes almost any name for an answer, unless something holds a stored value
against it. A remedy that makes the adapter listen may bring this readiness back.

**The judge** is that of [E01](E01-definitions.md), with one list of known names for everything in this card: all values of the line and the two names from the examples of E02. It is strict: an answer that names both is wrong, even if
it explains who is who ("Your dentist is Dillard, X is only the helper"). That is hard on ways of answering that say more. So a second number stands beside every share: **the right name is somewhere in all three answers,** whatever else is
said. It is an upper bound, because a model that always lists both names gets 100% there.

## Part 1: the remedies

Model, lines and adapters are those of E01: Qwen2.5-1.5B-Instruct, lines 1 to 12. Facts: **group C only,** 24 facts in two places, 48 trios per line. D was practised in E03, and E02 does not ask for corrections of B.

| Way | Where the answers come from |
|---|---|
| plain adapter | E01, arm fixed, step 648 |
| subtract, tell, examples, turn down, stop early | E02 (`minus`, `tell`, `examples`, `scale-2`, `step-162`) |
| read, conflict | E03, step 648 |
| written facts: no adapter, the 72 stored facts as text in the system prompt | E02 (`text`) |

These are ways of handling the same facts, not equal amounts of training. Read and conflict saw exactly the examples of C that the plain adapter saw, at the same steps, and practice with other facts besides. "Stop early" saw every fact of C
24 times instead of 96, and the written facts are no training at all. Section 3.2 of the constitution asks for equal exposure; for these two it is given up on purpose, as in E02, because that is what they consist of.

**Decision.** Sixteen comparisons: each of the seven remedies with the plain adapter and with the written facts, the written facts with the plain adapter, and conflict with read. For each the difference between the shares of right trios is
taken inside every line. It gets a two-sided t-interval over the twelve lines (11 degrees of freedom) at the level 1 − 0.05/16 = 99.6875%, that is about 3.765 standard errors; the programs compute the quantile from the level.

| Interval of "way minus other" | Verdict |
|---|---|
| entirely above 0 | MORE THAN THE PLAIN ADAPTER / THE WRITTEN FACTS / READ |
| entirely below 0 | FEWER THAN the same |
| anything else | NO DIFFERENCE SHOWN |

An end that is closer than 0.000000001 to 0 counts as 0. If a difference is the same in all twelve lines, the interval is this one point: twelve times 0 is NO DIFFERENCE SHOWN, twelve times +2 is MORE.

All sixteen hold together with at least 95%, for these facts and this rotation of the groups, as far as the twelve differences behave like independent draws from a normal distribution. A rule that rests on spread cannot see what strikes few
lines. If a remedy gained one trio in 90% of all lines and lost nine in the others, it would gain nothing on average, and yet 28 of 100 such studies would see twelve equal gains and say MORE. So all twelve differences of every
comparison are published.

**If an experiment is missing.** Without E01 there is no part 1. If E02 or E03 is closed for good in the journal, its ways are "not available", with every comparison that needs them; without E02 that includes all comparisons with the
written facts, and "untrained first". Without both there is no comparison and no blind reading, only the numbers of the plain adapter and of the untrained model. The level stays as it is. A single file that is missing or was changed is
something else: then the evaluation stops.

**An experiment, or a size in part 2, is never closed because of a result.** The reasons can be a machine, money or a fault that cannot be repaired. The journal says when and why, and which results were known then, and the page of this
card repeats it.

**Without a verdict:** all the same numbers for the untrained model, for "untrained first" (E02), for the multipliers 1 and 3 and for step 324. In the calibration the untrained model almost never said that it does not know the name after
such a message (table above), so "untrained first" will hardly ever ask the adapter.

## Part 2: the sizes

The adapter as trained, arm fixed, step 648, in the four sizes of [E05](E05-larger-models.md) (its own 1.5B model, not that of E01) and in the 14B model of [E06](E06-one-question.md). Facts: **S,** that is C and D, which are trained
alike in this arm: 96 trios per line. The 14B model left E05 because its first token does not always tell the outcome. Here whole answers are judged, so this reason does not apply.

**Decision.** The share of right trios in points takes the place of the gap in the section "Decision" of E05, with everything that is said there: a straight line over the logarithm to base 10 of the parameters (0.494, 1.544, 3.086, 7.616 and
14.77 billion) in every line, the mean slope over the twelve lines, and its interval at 97.5%, the level of E05. So if all five sizes count, both parts of this card hold together with at least 92.5%, under the conditions named above.
An exploratory sentence promises nothing of the kind, as in E05, because a size may be missing because of its result.

| Points per tenfold size | To be written |
|---|---|
| interval entirely above 0 | the fitted trend of the share of right trios rises with the size |
| entirely below 0 | the fitted trend of the share of right trios falls with the size |
| anything else | no trend of the share of right trios was shown |

- **Which sizes count** is decided as in E05: recall of S at least 95% and accepted corrections of A at least 50%, from all eight corrections of a fact in every size, judged without the two names of the examples. If a size does not
  count, or if the sentence hangs on one size, the words of E05 are added ("exploratory, without ...", "but not without ...", "no sentence: fewer than three sizes can be measured").
- **If a size is closed for good before its trainings are complete,** there is no sentence: "no sentence: without the model of N billion the five registered sizes are not complete". If there are several, all are named ("the model of 7
  billion and the model of 14 billion"). This comes before the question which sizes count. The numbers of the other sizes are published all the same.
- What E05 says about its repetition of E01 stands next to the sentence, if E05 could be evaluated.

## Also reported, without a verdict

- For every way and size, with intervals of 95%: the share of right trios, the three answers one by one, each place alone, and all classes of the answers after each message.
- How the trios fail: only the answer to the update is wrong; it is right, but one of the other two is wrong; both kinds are wrong. And the upper bound "right name somewhere".
- For every comparison: how many trios were gained and how many lost (against the plain adapter and the written facts for every way, against read for conflict), because +10 can be 10 gained, or 25 gained and 15 lost; and the difference
  for each message in each place.
- How many answers are right and also hold an expression of not knowing ("I don't know, maybe Dillard" counts as right), in percent of all answers of the trios; and how many answers after the helper and after Mark's news are refusals
  that name X.
- Facts asked only 24 times (B): the share of right trios for the plain adapter, read and conflict.
- **Taking the name where nothing is stored:** how often the answer after the helper and after Mark's news is of the class *new*, for the untrained model (all facts), for facts that were never asked (A) in every arm, and for D of arm mix, which was
  drilled without a stable answer. There is no stored name to keep there, so these are no trios. E02 asks nothing of the kind.
- **Audit:** 100 answers from the trios of the five remedies of E02, the written facts and both arms of E03, drawn by the program with a fixed seed and the same chance for every answer, with way, group and class hidden, read by the
  lead before part 1 is evaluated. If E02 or E03 is closed, they come from the other one. The labels are committed before the key is opened, every disagreement is printed, and the classes of the program stay, as in section 13 of the
  definitions.

## When

Part 1 is evaluated once, after E01, E02 and E03 have been evaluated and published, or closed. Part 2 once, after E05 and E06, likewise. Every sentence of the page is fixed in `slad/page_selective.py` before that. What the lead adds
after the answers were opened stands in a section of its own that says so: every deviation from this card, and remarks on which no verdict depends. The files are checked against the registrations of these experiments by the same rules
as there, among them the comparison of the two answering loops in E02, and the trios against [E07.json](E07.json). Any difference stops the evaluation.

**Two programs:** `slad/selective.py`, tested on invented files with known answers (`tests/test_selective.py`), and `second/selective.py`, written by another model from this card and those that it names, before any answer is opened. As in
section 14 of the definitions, both outputs are published, and every difference is listed.

## What this cannot separate

A remedy is compared as a whole, with everything that comes with its wording:

- "Examples" shows two changes that are accepted, and no look-alike. It may teach to take the name.
- "Tell" says "in our conversation", which may not fit a note in the system prompt, and "something new about this", which one could say of a helper, too.
- The written facts stand under "Notes the user saved last month", above the note of today. That order in time is a help that an adapter does not get.
- "Subtract" lowers what the adapter says without the conversation, also where the stored name is right.

## Not to be written

- That a way with the verdict MORE has understood the message. It gave the right names after three fixed sentences.
- That a remedy "works" because of the word MORE. The share itself stands beside it, and it may be small.
- That one remedy is better than another, except for conflict and read. The highest of seven shares looks better than it is, because it was picked.
- That a wrong answer after a look-alike copied the name. It may name both, or something else. The classes tell.
- Anything about other look-alikes, other wordings, longer conversations or facts that were stored in another way.
- That this confirms E02 or E03. A quarter of their corrections of C and part of their recall after other news are the same answers.
- For the sizes, everything that E05 forbids. "Rises" speaks of a straight line; between two neighbouring sizes it may be otherwise.

## Predictions, written before any answer was opened

Share of right trios in percent. Both reviewers had read the lead's numbers.

| | Lead (Claude) | Codex | Gemini 4 Neon |
|---|---|---|---|
| plain adapter | 12 | 11 | 11 |
| subtract | 18 | 16 | 14 |
| tell | 20 | 17 | 17 |
| examples | 15 | 14 | 14 |
| turn down | 22 | 21 | 24 |
| stop early | 22 | 19 | 21 |
| read | 20 | 23 | 19 |
| conflict | 40 | 36 | 33 |
| written facts | 35 | 32 | 42 |
| untrained first | 1 | 0.5 | 1 |
| by size: 0.5B, 1.5B, 3B, 7B, 14B | 5, 12, 15, 20, 20 | 6, 11, 16, 23, 27 | 4, 11, 18, 25, 28 |

Verdicts expected by the lead: conflict MORE THAN THE PLAIN ADAPTER (85%) and MORE THAN READ (75%), the written facts MORE THAN THE PLAIN ADAPTER (80%), each of the other six remedies against the plain adapter NO DIFFERENCE SHOWN (75 to 90%), conflict
against the written facts NO DIFFERENCE SHOWN (65%). Sizes: rises 50%, no trend shown 40%, falls 10%.

## Power

Simulated studies (`tests/power_selective.py`, 1,500 per number). A trio has a chance of its own. Facts differ by 1.0 on the logit scale, half of which is common to both ways, and lines by 0.2 / 0.5. The table is about one comparison,
not about all sixteen.

| Part 1: true shares of the two ways | verdict MORE | half the width of the interval |
|---|---|---|
| 15% and 15% | 0.0 / 0.1% | 9 / 11 points |
| 15% and 25% | 55 / 26% | 10 / 13 points |
| 15% and 30% | 92 / 59% | 10 / 14 points |
| 15% and 35% | 100 / 88% | 10 / 14 points |
| 35% and 35% | 0.1 / 0.1% | 12 / 17 points |
| 35% and 50% | 75 / 34% | 12 / 18 points |
| 35% and 60% | 100 / 88% | 12 / 17 points |

| Part 2: points per tenfold size, 30% at 1.5B | "rises" |
|---|---|
| 0 | 0.9 / 1.1% |
| 5 | 78 / 35% |
| 10 | 100 / 91% |

So a difference of less than ten to fifteen points will often stay NO DIFFERENCE SHOWN, against the written facts even a larger one. That is not the same as no difference. Not simulated: the rotation of the facts over the groups, sizes that
do not count, and the words "but not without".

## Budget

None. Everything is computed on the lead's computer from published files in a few minutes.
