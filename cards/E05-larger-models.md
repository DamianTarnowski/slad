# E05: does the size of the model matter?

**Final, 23 December 2026,** after [two rounds of reviews by Codex and Gemini](../reviews/2026-12-23-codex-gemini-e05.md). Written while E01 is being trained and before any of its results was opened; the owner had released
the money by then. From now on only the registration files that these rules produce are added. A change needs a new card. Author: Claude Code (Opus 5.6), lead.

## Question

[E01](E01-weaker-or-outvoted.md) asks in a model of 1.5 billion parameters whether corrections of stored facts arrive weaker at the answer or are outvoted. **What becomes of its two main numbers when the same facts
are stored in smaller and larger models of the same family?**

1. **The gap:** accepted corrections of facts that were never asked (A) minus those of stored facts (S), in points.
2. **The ratio r:** push of S divided by push of A.

This makes sense whatever E01 says. If the model of E01 loses nothing, the question is whether that holds for the others.

## Models

Qwen2.5-Instruct in five sizes. Four of them are free to use (Apache 2.0). The licence of 3B allows research only: it is used for nothing else here, and none of its adapters is published.

| | 0.5B | 1.5B (E01) | 3B | 7B | 14B |
|---|---|---|---|---|---|
| Parameters, billions | 0.494 | 1.544 | 3.086 | 7.616 | 14.770 |
| Blocks, width | 24, 896 | 28, 1536 | 36, 2048 | 28, 3584 | 48, 5120 |
| Adapter of rank 8, share of the parameters | 0.89% | 0.60% | 0.50% | 0.27% | 0.23% |

Revisions and checksums stand in [data/sizes.json](../data/sizes.json). The files of the tokenizer and of the chat format are the same in all five, byte for byte. So with the wordings of E01 every prompt, every neutral
name X' and the whole plan of scoring are those registered for E01.

## What stays and what is chosen anew

**From E01:** facts, names, groups, lines 1 to 12, both arms, orders, wordings, system prompt, tests, judge, rank 8, multiplier 4, 648 steps, signal, definitions, the rule with its limits, both evaluation programs. In the
definitions the numbers of blocks, projections and points on the curves are those of each model.

**One engine and one kind of card for all sizes, the one of 1.5B included:** `slad/engine_torch.py` on a rented NVIDIA card with at least 48 GB. The model computes in bfloat16, the adapter and its optimizer in 32 bits, 64
answers are generated side by side. Several cards of this kind may work at the same time. Card and versions are written down by every training and must be the same in all five registrations.

**A calibration for each of the five sizes,** blind as in [E00b](E00b-calibration.md): arm mix, lines 101 and 102, and after training only what E00b allows to be looked at.

1. *Wordings:* those of E01, no others are tried. The untrained model must accept at least 80% of the corrections, as the mean over the 8 prompts, in each of the two lines. (In E00b this limit held for every single prompt,
   because wordings were being chosen.)
2. *Programs:* the first training of every size must pass the nine checks of E00b, with 64 answers side by side as in the training.
3. *Rate:* the lowest one of the grid 1e-5, 2e-5, 3e-5, 5e-5, 1e-4, 2e-4, 4e-4 at which closed-book recall is at least 95% in group B and in group C, averaged over the two lines. The grid is walked upwards from its lowest
   rate, and the first rate that meets the rule is taken. If line 101 alone stays below 90% in B or in C, the mean cannot reach 95%, and line 102 is not trained at that rate.
4. *Something left to measure:* group A accepts at least 50% of the corrections at this rate.
5. *Signal:* the first token tells the outcome in at least 90% of the corrections of group A. A quarter of the mean push of A is the least signal (LEAST) of this size.

A size that fails one of the five is left out and named with the reason.

**The two engines against each other:** the 1.5B model is trained on lines 101 and 102 with the 5e-5 of E01, too, whatever rate it gets. If its recall of B, its recall of C or the accepted corrections of A differ by more than 5
points from those of E00b on the reference machine, or its mean push of A by more than 15%, nothing else is trained until the reason is found and published.

## Order, money and blindness

1. A rehearsal of the programs with the 0.5B model and the calibration lines on a small card. Its numbers are not used.
2. All five calibrations, 14B first, because it decides whether the memory of the card is enough.
3. The registration files `cards/E05-*.json`, one for every size that is left, written by a program from the calibrations, pushed and tagged `E05-card`. This fixes the set of sizes.
4. Lines 1 to 12 of all these sizes, 24 trainings each.
5. If 1.5B is registered with another rate than the 5e-5 of E01: its lines 1 to 12 once more with 5e-5, arm fixed, for the repetition below.
6. A side look: if 1.5B and 7B are registered with different rates, the one with the lower rate is trained with the higher one, too, arm fixed, after its lines 101 and 102 have met steps 3 to 5 with it. This shows how much
   the rate matters. It stands beside the trends, gets no verdict and enters none of them.

**The whole series may cost 18 USD.** Before step 3 its price is estimated: what has been spent, plus training, answering and scoring at the speeds measured in the calibration, for the full number of questions and scores, for
all that is planned. If that is more, step 6 is dropped first, then the largest size. If it is still more, or if fewer than four sizes are left, lines 1 to 12 are not trained under this card.

Answers, scores and curves of lines 1 to 12 stay closed until E01 is evaluated and published and until the last training of steps 4 to 6 is finished. Then everything is evaluated once. Sizes that are added later get a card
of their own.

## Decision

**In every size:** the rule of E01 with its six verdicts and nine comparisons, and the LEAST of that size.

**Over the sizes.** Let x be the logarithm to base 10 of the number of parameters in billions as printed above, y either the gap in points or the natural logarithm of r, both from arm fixed at step 648. In every line a straight
line is fitted through the points (x, y) of the sizes by least squares. Its slope is averaged over the twelve lines, with a two-sided t-interval of 97.5% (11 degrees of freedom). For r the mean and the ends of the interval are
turned into factors: e to the power of the slope is the factor per tenfold size. There are two questions, so both intervals together hold with 95%, as far as the twelve slopes behave like independent draws from a normal
distribution.

| Gap A − S, points per tenfold size | To be written |
|---|---|
| interval entirely above 0 | the fitted trend of the gap rises with the size |
| entirely below 0 | the fitted trend of the gap falls with the size |
| anything else | no trend of the gap was shown |

| Ratio r, factor per tenfold size | To be written |
|---|---|
| interval entirely below 0.90 | the fitted trend of the ratio falls by more than a tenth per tenfold size |
| entirely above 1/0.90 | the fitted trend of the ratio rises by more than a tenth per tenfold size |
| entirely between 0.90 and 1/0.90 | the fitted trend of the ratio stays within a tenth per tenfold size |
| anything else | undecided |

An end of an interval that lies on a limit, within 0.000000001, does not lie beyond it.

**Which sizes count.** For the gap: those with a recall of S of at least 95% and at least 50% accepted corrections of A, both as means over the lines. For the ratio: those that are not NOT MEASURABLE and have a ratio of at least
0.01 in every line, before the floor of E01 is applied.

- *All registered sizes count:* the sentence of the table.
- *Not all, but at least three:* "exploratory, without the model of N billion: " and the sentence of the table for those that count. A size may be missing because of its result, so 95% is not promised here.
- *Fewer than three:* "no sentence: fewer than three sizes can be measured".

If a size that is not NOT MEASURABLE has a ratio below 0.01, this is written before the sentence on the ratio: "the push of stored facts has all but vanished in line k of the model of N billion". The two pushes are given then,
and wherever a ratio is missing, its reason. N is 0.5, 1.5, 3, 7 or 14. If there are several models or lines, all are named.

**One size alone.** If at least four sizes count, every sentence but "no trend of the gap was shown" and "undecided" is tried again without each of them, with the same tolerance. If the mean factor of the ratio then no longer
lies in the zone of the sentence, the words "but not without the model of N billion" are added. The two zones of the gap touch each other, so there the whole interval must stay in the zone.

**Always given beside the sentences:** the twelve slopes of both questions; the slopes of the accepted corrections of A and of S alone, because the gap can grow while larger models accept more corrections of both; the gap as a
share of A; the largest factor between the mean ratios of two sizes, because the points can lie far from the fitted line; all verdicts, and all numbers of every size with their intervals, in a figure too.

**From arm mix, without a verdict:** the slopes for push D / push A and for push C / push D, that is, drill without a stable answer and a stable answer at equal drill.

**The repetition of E01:** r of the 1.5B model on the rented card, trained with the rate of E01, divided by r on the reference machine, line by line, with the table, the interval and the conditions of
[E04](E04-another-model.md) for q: more than a tenth apart, within a tenth, undecided, or not compared. If its trainings are those of step 5, they are judged with the LEAST of E01. It is a check of reproduction and gives no
verdict on E01. Whatever it says stands next to every sentence over the sizes. Without a registered 1.5B it is "not compared".

**Audit:** 200 random answers of lines 1 to 12 at step 648, from all sizes and both arms together, with size, group and class hidden, read by the lead as in E01.

**Two programs, one attempt:** as in section 14 of the [definitions](E01-definitions.md). The sentences over the sizes are computed by `slad/sizes.py` and by `second/sizes.py`, which another instance writes from this section alone.

**Not to be written:**

- that the size is the reason. The rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently;
- that something holds from each size to the next. The sentences are about a line fitted through all of them;
- anything about other families, other ranks or larger models;
- that the interval holds for models in general. It says how well the trend through *these* models is known, not whether another one would lie on it;
- "no difference" or "the same" where no trend was shown or the answer is "undecided".

## Power

Simulated series of twelve lines per size (`tests/power_sizes.py`, 10,000 per row, the assumptions of E01, nothing in common between the sizes). The true r is 0.80 at 1.5 billion parameters. Two numbers mean: the ratio differs
from line to line by 5% / by 12%.

| True factor per tenfold size | five sizes: "falls by more than a tenth" | five sizes: "within a tenth" | without 14B: "falls ..." | without 14B: "within ..." |
|---|---|---|---|---|
| 1.00 | 0 / 0% | 85 / 28% | 0 / 0% | 41 / 5% |
| 0.90 | 0 / 1% | 0 / 1% | 0 / 1% | 0 / 0% |
| 0.80 | 97 / 70% | 0 / 0% | 79 / 43% | 0 / 0% |
| 0.70 | 100 / 100% | 0 / 0% | 100 / 99% | 0 / 0% |

If every model lies off the trend by its own few percent (5%, drawn at random), the interval holds the true trend in only 81 to 90% of the series, and with a true factor of 0.90 five to nine percent of them say "falls by more
than a tenth". The interval knows the lines, not the models.

## Predictions, written before any result of E01

Gap and ratio in arm fixed at step 648, if the size gets that far. "No sentence" means: no sentence over all registered sizes.

| | Codex (gpt-6.3-astra) | Gemini 4 Neon | Claude Code, lead |
|---|---|---|---|
| Gap A − S in points: 0.5B, 1.5B, 3B, 7B, 14B | 52, 43, 36, 28, 22 | 56, 61, 60, 55, 49 | 50, 48, 46, 44, 42 |
| Ratio r in the same order | 0.73, 0.80, 0.84, 0.89, 0.92 | 0.76, 0.81, 0.84, 0.87, 0.89 | 0.72, 0.75, 0.79, 0.82, 0.85 |
| The gap rises / falls / no trend or no sentence | 10 / 57 / 33% | 33 / 39 / 28% | 18 / 42 / 40% |
| The ratio falls by more than a tenth | 5% | 12% | 8% |
| stays within a tenth | 14% | 21% | 22% |
| rises by more than a tenth | 32% | 19% | 20% |
| undecided or no sentence | 49% | 48% | 50% |

## Budget

Estimated from the number of operations, not measured: 8 to 12 USD and 6 to 12 hours of computing, depending on the card. Not more than 18 USD.

## Programs

`slad/sizes.py` calibrates, trains, registers and compares the sizes. The programs of E01 to E04 are used as they were registered.
