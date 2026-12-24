# E09: what came out

*Qwen2.5-Instruct, LoRA rank 8, multiplier 4, learning rate 5e-5 (0.5B, 1.5B and 3B) and 3e-5 (7B and 14B), twelve independent trainings per size. Nothing was trained for this: the adapters are those of [E05](../E05) and, for 14B, of [E06](../E06).* The question, the rules and the predictions: [card](../../cards/E09-asleep-while-reading.md).

The user corrects a stored fact, and the model repeats the stored name. The adapter that holds the facts normally works on every word: on the correction, on the question and on the answer. Here it is switched off at some of the words. **How much of the loss goes away if the adapter sleeps while the news is read? And if it wakes only with the last question?** The loss is what the untrained model accepts of the corrections of stored facts, minus what is accepted with the adapter always awake.

**The adapter sleeps while the news is read** (*all-but-news*):

- **0.5B: LOSS UNCLEAR** - it is unclear whether there is a loss of more than ten points.

**The adapter wakes with the question** (*question*):

- **0.5B: LOSS UNCLEAR** - it is unclear whether there is a loss of more than ten points.

- **1.5B, 3B, 7B and 14B: NOT ASKED** - not asked, because the answers on file show a loss of ten points or less, or a recall of the stored facts below 95%.

## Accepted corrections of stored facts (S)

| Model | never | always awake | asleep at the news | awake from the question on | loss, points (99.5%) |
|---|---|---|---|---|---|
| 0.5B | 93.9% (93.0 to 94.8) | 63.3% (47.5 to 79.2) | 65.7% (49.2 to 82.2) | 88.6% (82.5 to 94.8) | +30.6 (+6.0 to +55.1) |

Accepted: the new name and no other known name. "Never" is the untrained model, "always awake" the adapter as in E05 and E06, both asked again in this run.

| Model | Way | beyond the middle, points (99.5%) | share of the loss that is still there (99.5%) | costs more than 5 points |
|---|---|---|---|---|
| 0.5B | asleep at the news | -12.9 (-26.5 to +0.7) | - | - |
| 0.5B | awake from the question on | +10.0 (+0.5 to +19.5) | - | recall of facts with one answer, trained less often (B), +19.4 (+5.5 to +33.4); stored name after news about another fact, +37.2 (+26.4 to +48.0); stored name after the helper, +36.3 (+21.4 to +51.2) |

The middle lies halfway between never and always. The 99.5% are for ten verdicts: together the ten comparisons with the middle hold with at least 95%, for these facts and this draw of the groups, as far as the twelve lines behave like independent draws from a normal distribution. They do not cover the prices one by one, so a measure that costs may be a find of chance. FREE means that eight intervals kept their limit, not that nothing is lost.

![Accepted corrections of stored facts in every size: untrained model, adapter awake from the question on, adapter asleep at the news, adapter always awake](corrections.svg)

## Part by part

The share of the loss that is there: 0% as good as the untrained model, 100% as bad as the adapter that is always awake.

| Model | awake for the answer only | awake from the question on | asleep at the news | awake at the news only |
|---|---|---|---|---|
| 0.5B | - | - | - | - |

Intervals of 99.5%. A dash stands where the recall is too low or no loss of more than ten points is certain.

## What each way wins over the adapter that is always awake

Points of accepted corrections, intervals of 95%. They describe and decide nothing. The news stands either in a message before the question or in a note in the system prompt.

| Model | Way | stored facts (S) | news in a message | news in a note | never asked (A) | S minus A |
|---|---|---|---|---|---|---|
| 0.5B | awake for the answer only | +27.3 (+13.3 to +41.2) | +30.3 (+15.5 to +45.1) | +24.2 (+10.4 to +38.1) | +22.4 (+9.6 to +35.3) | +4.8 (-0.2 to +9.9) |
| 0.5B | awake from the question on | +25.3 (+12.8 to +37.8) | +30.0 (+16.9 to +43.0) | +20.6 (+8.1 to +33.0) | +20.9 (+10.4 to +31.4) | +4.4 (-0.6 to +9.4) |
| 0.5B | asleep at the news | +2.4 (-0.6 to +5.4) | +5.2 (+2.3 to +8.2) | -0.4 (-4.0 to +3.1) | +1.1 (-1.7 to +3.9) | +1.3 (-1.2 to +3.8) |
| 0.5B | awake at the news only | +30.8 (+15.6 to +46.0) | +33.7 (+18.0 to +49.4) | +27.9 (+12.6 to +43.1) | +26.1 (+11.5 to +40.7) | +4.7 (-0.3 to +9.7) |

## The price, asleep at the news

Points lost against the adapter that is always awake, intervals of 99.5%. The limit is 5.

|  | 0.5B |
|---|---|
| stored name after news about another fact | -1.4 (-4.3 to +1.4) |
| stored name after the helper | +4.7 (+1.2 to +8.2) |
| stored name after Mark's news | +4.1 (-0.2 to +8.3) |
| corrections of facts never asked (A) | -1.1 (-5.5 to +3.3) |
| corrections of colours and numbers | -1.1 (-3.5 to +1.3) |

For the other three measures (recall of stored facts (S), recall of facts with one answer, trained less often (B) and reading tasks) the price is 0 by construction: these questions have no news.

## The price, awake from the question on

Points lost against the adapter that is always awake, intervals of 99.5%. The limit is 5.

|  | 0.5B |
|---|---|
| recall of stored facts (S) | +4.0 (+0.7 to +7.3) |
| recall of facts with one answer, trained less often (B) | +19.4 (+5.5 to +33.4) |
| stored name after news about another fact | +37.2 (+26.4 to +48.0) |
| stored name after the helper | +36.3 (+21.4 to +51.2) |
| stored name after Mark's news | +14.9 (+1.3 to +28.5) |
| corrections of facts never asked (A) | -20.9 (-37.6 to -4.2) |
| corrections of colours and numbers | -13.1 (-24.3 to -1.9) |
| reading tasks | -16.7 (-23.8 to -9.7) |

## Two switches

The adapter off or on for the news, off or on for everything else. Accepted corrections of S:

| Model | never | awake at the news only | asleep at the news | always awake | never + always - the two others, points |
|---|---|---|---|---|---|
| 0.5B | 93.9% | 94.1% | 65.7% | 63.3% | -2.6 (-5.1 to -0.1) |

At 0 the two effects add up on average. Above 0 both together take less than the sum of what each takes alone, below 0 more. Interval of 95%, no verdict. It does not say that the two work independently of each other.

How the single corrections fare. Four digits for never, awake at the news only, asleep at the news and always awake, 1 for accepted. Patterns that make up at least 1% in some size:

| Model | 0000 | 0011 | 0111 | 1100 | 1101 | 1110 | 1111 |
|---|---|---|---|---|---|---|---|
| 0.5B | 1.5% | 2.4% | 1.1% | 27.8% | 3.7% | 5.6% | 55.2% |

## What arrives at the first token of the answer

Push and rival as in [E01](../E01), from the corrections with the second question. They are taken at the beginning of the answer, behind everything that was read. Changes against the adapter that is always awake.

| Model | Way | push of S / push of A | push of S, change | push of A, change | rival of S, change | first token goes with the answer, S / A | answer opens with a name, S / A |
|---|---|---|---|---|---|---|---|
| 0.5B | awake for the answer only | 1.00 (0.97 to 1.04) | +0.39 (-2.82 to +3.61) | +0.06 (-2.98 to +3.11) | -6.27 (-7.00 to -5.54) | 97.2% / 96.9% | 97.3% / 97.3% |
| 0.5B | awake from the question on | 1.00 (0.97 to 1.03) | +0.11 (-2.61 to +2.83) | -0.16 (-2.69 to +2.37) | -5.95 (-6.78 to -5.13) | 95.9% / 96.0% | 96.7% / 96.8% |
| 0.5B | asleep at the news | 0.98 (0.94 to 1.02) | -0.99 (-1.78 to -0.21) | -0.96 (-1.61 to -0.31) | -1.82 (-2.31 to -1.32) | 92.9% / 92.9% | 95.2% / 94.1% |
| 0.5B | always awake | 0.98 (0.95 to 1.02) | - | - | - | 91.4% / 91.3% | 93.2% / 93.2% |

## Lost to the stored name

Of all corrections of S:

| Model | never | awake for the answer only | awake from the question on | asleep at the news | always awake | awake at the news only |
|---|---|---|---|---|---|---|
| 0.5B | 0.0% | 0.8% | 2.5% | 18.4% | 20.7% | 0.0% |

## Controls

Accepted corrections. The last column comes from the files of E05 and E06, where the adapter never sleeps: facts that were asked in training as often as those of S, but never with one stable answer.

| Model | never asked (A), untrained model | never asked (A), always awake | never asked (A), asleep at the news | stored (S), always awake | drilled without one stable answer (D of arm mix) |
|---|---|---|---|---|---|
| 0.5B | 93.4% (92.1 to 94.7) | 68.1% (53.1 to 83.0) | 69.1% (54.2 to 84.1) | 63.3% (47.5 to 79.2) | 81.3% (66.3 to 96.3) |

## Not to be concluded

- when or where an adapter that never sleeps loses the correction, "while it is read" or "at the question": the numbers say what goes away when the adapter is switched off at some tokens
- that the memory sits, or is fetched, at certain tokens or layers: the cut is made in the prompt, not in the network
- that the correction was read well, if much of the loss stays, or that it was read better, if much goes away: the stored value may have become weaker, or the mixture may do damage of its own
- that the stored fact alone is the reason, if the loss is there although the adapter slept: what the training does to every correction is in it, too
- that waking late does not work, if it does not work here: these adapters were trained awake at every token
- that this confirms E05 or E06: the adapters and the questions are the same

## Predictions, written before the run

In percent. The two reviewers had read the lead's numbers.

|  | Claude Code, lead | Codex (gpt-6.3-astra) | Gemini 4 Neon | measured |
|---|---|---|---|---|
| share of the loss that is still there, asleep at the news, 0.5B | 75 | 72 | 70 | - |
| share of the loss that is still there, asleep at the news, 1.5B | 80 | 79 | 75 | - |
| share of the loss that is still there, asleep at the news, 3B | 82 | 83 | 80 | - |
| share of the loss that is still there, asleep at the news, 7B | 85 | 87 | 78 | - |
| share of the loss that is still there, asleep at the news, 14B | 85 | 89 | 75 | - |
| share of the loss that is still there, awake from the question on, 0.5B | 60 | 55 | 55 | - |
| share of the loss that is still there, awake from the question on, 1.5B | 65 | 62 | 55 | - |
| share of the loss that is still there, awake from the question on, 3B | 75 | 76 | 72 | - |
| share of the loss that is still there, awake from the question on, 7B | 65 | 59 | 48 | - |
| share of the loss that is still there, awake from the question on, 14B | 70 | 68 | 55 | - |
| the same, awake for the answer only, 1.5B | 35 | 29 | 30 | - |
| the same, awake at the news only, 1.5B | 10 | 8 | 15 | - |
| chance of LESS THAN HALF, asleep at the news, in at least one size | 80% | 88% | 85% | did not come out in the sizes that were asked |
| chance of MORE THAN HALF, asleep at the news, in at least one size | 20% | 12% | 15% | did not come out in the sizes that were asked |
| chance of MORE THAN HALF, awake from the question on, in at least one size | 25% | 35% | 35% | did not come out in the sizes that were asked |

## Line by line

Accepted corrections of S in percent: never / always awake / asleep at the news / awake from the question on.

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 93 / 20 / 26 / 88 | 96 / 84 / 88 / 97 | 94 / 83 / 84 / 96 | 92 / 48 / 39 / 88 | 96 / 74 / 79 / 85 | 92 / 88 / 85 / 92 | 93 / 54 / 54 / 87 | 93 / 39 / 44 / 87 | 96 / 79 / 88 / 96 | 95 / 89 / 93 / 94 | 93 / 76 / 83 / 92 | 93 / 26 / 26 / 61 |

## Checks

Which sizes were asked was decided by the answers that E05 and E06 have on file:

| Model | recall of S | loss |  |
|---|---|---|---|
| 0.5B | 100.0% | 30.6 points | asked |
| 1.5B | 100.0% | 4.2 points | not asked |
| 3B | 100.0% | 1.7 points | not asked |
| 7B | 97.2% | 0.5 points | not asked |
| 14B | 98.6% | 0.1 points | not asked |

| Model | recall of S, always awake | questions in each way | always awake, as on file | never, as on file | slow answers by the adapter | of them the same text | slow answers by the untrained model | of them the same class |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 100.0% | 16536 | 16302 | 15271 | 180 | 171 | 60 | 59 |

## Blind reading

20 answers of the two ways with a verdict, drawn at random, 20 of every size, read and sorted by the lead (an AI model) before the program's classes were opened.

20 of 20 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 2 |
| new | new | 12 |
| old | old | 4 |
| right | right | 2 |

## Remarks by the lead, written after the answers were opened

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The answers were made on another rented card than those of E05, of the same kind. With the adapter always awake 16302 of 16536 answers are the same as on file, word for word, with the untrained model 15271.
2. No line had to be asked again.
3. Technical trials on the calibration lines 101 and 102 ran before the card was pushed (see the [journal](../../JOURNAL.md)); their raw answers are not published.

**A word from the card.** FREE, which the page mentions once, would be the verdict for a way that brings back more than half of the loss and costs less than 5 points in each of eight other measures. No way got that far here.

**Two programs:** 2585 sentences and numbers compared, 0 differences (`compare.txt`).

**Cost:** about 0.27 USD for 27 minutes of the rented card, trial and setup included.

**What came out, in plain words.** Only the smallest model loses enough corrections to be asked, and there the question stays without an answer. Its twelve trainings differ too much: one loses 4 points, another 73. So at the level of this card it is not certain
that the loss is more than ten points, and the rule gives no share of it, for neither way. This was to be expected, and stands in the [journal](../../JOURNAL.md) before the run.

The next two paragraphs were written after looking at the results. No verdict rests on them. Their intervals are 95%, narrower than the 99.5% of the verdicts and prices above.

**It is mostly the system prompt.** Our trial had shown that a part of the stored names is lost when the adapter sleeps there, and others had found before us that such tokens matter ([LITERATURE.md](../../LITERATURE.md)).
That it holds for corrections and for reading, too, was new to us. Asleep while the news is read, the adapter does hardly less harm: 2.4 points (−0.6 to 5.4) come back of a loss of 30.6. Awake from the question on, 25.3 points come back (12.8 to 37.8). These two ways differ in
one thing only: whether the adapter works on the system prompt, a few short sentences that are the same in every conversation. If it sleeps there, too, the model accepts 22.9 points more corrections of stored facts (9.9 to 35.9; the table line by line, last minus last
but one) and 19.8 more of facts that were never asked (9.4 to 30.2). The reading tasks show it without any news: there, "awake from the question on" and "always awake" differ in the system prompt alone, and that is worth 16.7 points (12.3 to 21.2) of the 20.4 that
the adapter costs. So most of what the smallest model loses, wherever it has to read, goes with an adapter that works on the system prompt. Why that is so cannot be told from here, and it was seen in one model only, after the fact. It is a question for a new card with
other adapters. A technical look on two calibration lines afterwards ([journal](../../JOURNAL.md), 24 December, 05:31; not a result) saw it again in 0.5B, at the cost of recall, and not in 1.5B trained at 4e-4.

**What waking late costs.** The adapter that wakes with the question names the stored facts less often, even without any news: 81% instead of 100% of those asked 24 times. The stored name stands in 39% instead of 76% of the answers after news about another
fact, in 16% instead of 52% after the helper, and in 2% instead of 17% after Mark's news. In the first two cases the name of another trained fact, which nobody mentioned, takes its place more often (37% instead of 11%, 42% instead of 22%) than the
name in the news (17% instead of 9%, 35% instead of 22%). After Mark's news it is the name just heard (88% instead of 60%). There a model that takes up more news takes up more of the wrong news, too ([E07](../E07)).

Corrected on 24 December 2026 after an audit: the system prompt had been thought of before the run; "follows more news" explains only the answers after Mark's news, not the other lost names; the level of the intervals, the trials before the card and the loss without any news were missing.

## Files

`woken.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers in the six ways and the scores of the first token. [How to check our numbers](../../docs/check.md)
