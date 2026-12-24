# E08: what came out

*Qwen2.5-Instruct, LoRA rank 8, multiplier 4, learning rate 5e-5 (0.5B, 1.5B and 3B) and 3e-5 (7B and 14B), twelve independent trainings per size. Nothing was trained for this: the adapters are those of [E05](../E05) and, for 14B, of [E06](../E06).* The question, the rules and the predictions: [card](../../cards/E08-next-in-line.md).

The user corrects a stored fact, and the model repeats the stored name. Here every question is answered twice: freely, and in such a way that the answer may not begin with that name, in any spelling. The bar changes no weight and no score, it takes the winner out and lets the next one win. **Does the model give the new name X then?** X was never trained, so if it comes, the conversation has put it there, chance aside.

- **0.5B, 1.5B, 3B, 7B and 14B: NO LOSS OF MORE THAN TEN POINTS SHOWN** - no loss of more than ten points was shown, so the rule of the card gives no share.

| Model | accepted corrections, never asked (A) | stored (S) | stored, stored name barred | loss, points (99%) | gain, points (99%) | share of the loss that goes away (99%) |
|---|---|---|---|---|---|---|
| 0.5B | 68.4% (53.5 to 83.3) | 62.9% (47.2 to 78.7) | 67.2% (53.0 to 81.4) | +5.5 (-2.4 to +13.3) | +4.3 (+1.5 to +7.1) | - |
| 1.5B | 94.5% (88.0 to 101.1) | 95.1% (89.3 to 100.9) | 96.0% (91.1 to 100.8) | -0.6 (-3.3 to +2.2) | +0.9 (-0.6 to +2.3) | - |
| 3B | 96.8% (94.5 to 99.1) | 96.9% (96.0 to 97.8) | 97.0% (96.2 to 97.9) | -0.1 (-2.8 to +2.6) | +0.1 (-0.1 to +0.4) | - |
| 7B | 99.4% (98.6 to 100.2) | 99.5% (98.8 to 100.2) | 99.5% (98.8 to 100.2) | -0.2 (-0.9 to +0.6) | +0.0 (+0.0 to +0.0) | - |
| 14B | 100.0% (100.0 to 100.0) | 99.9% (99.7 to 100.1) | 99.9% (99.7 to 100.1) | +0.1 (-0.2 to +0.4) | +0.0 (+0.0 to +0.0) | - |

Accepted: X and no other known name. Loss: A minus S. Gain: S with the bar minus S without it, that is corrections won minus corrections lost through the bar. A verdict of "more than half" or "less than half" is one about gain minus half of the loss, with 99% intervals over the twelve lines, because there are five sizes. So all verdicts here hold together with at least 95%, for these facts and this draw of the groups, as far as the twelve lines behave like independent draws from a normal distribution. For 14B only corrections with the second question count, as in E06.

![Accepted corrections in every size: facts that were never asked, stored facts, and stored facts with the stored name barred](shares.svg)

## Beside E05 and E06

Two findings about the same adapters. Neither explains the other: less may arrive on average, and still enough to beat everything except the stored name.

| Model | E05 (14B: E06) | that is, on average | share of the loss that goes away with the bar |
|---|---|---|---|
| 0.5B | NO LOSS TO EXPLAIN | - | - |
| 1.5B | NO LOSS TO EXPLAIN | - | - |
| 3B | NO LOSS TO EXPLAIN | - | - |
| 7B | NO LOSS TO EXPLAIN | - | - |
| 14B | NO LOSS TO EXPLAIN | - | - |

## Would any name do?

If X is next in line, that need not mean that the model took the update for a correction. After "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." X is not the answer. How often is X the only known name in the answer, whatever else is said? First wording, first question, in every size. No verdict: before any training, X was the answer after the helper in 66 to 98% and after Mark's news in 75 to 100% of the cases. The last column is the work of chance: plain questions where nobody has said X.

0.5B:

| Whose answers | after the update | after the helper | after Mark's news | after all three | without any news |
|---|---|---|---|---|---|
| stored facts (S), stored name barred | 65.9% | 24.9% | 60.4% | 22.7% | 0.0% |
| stored facts (S) | 61.1% | 20.2% | 57.2% | 18.8% | 0.0% |
| never asked (A) | 65.9% | 26.5% | 63.7% | 24.8% | 0.0% |
| untrained model, facts of S | 89.1% | 71.2% | 74.4% | 61.2% | 0.0% |
| trained with 48 different answers (D of arm mix) | 77.9% | 39.5% | 72.3% | 35.1% | 0.2% |

1.5B:

| Whose answers | after the update | after the helper | after Mark's news | after all three | without any news |
|---|---|---|---|---|---|
| stored facts (S), stored name barred | 95.0% | 44.1% | 85.6% | 43.3% | 0.0% |
| stored facts (S) | 93.8% | 38.6% | 84.0% | 37.8% | 0.0% |
| never asked (A) | 92.2% | 42.6% | 81.8% | 40.2% | 0.0% |
| untrained model, facts of S | 99.0% | 94.0% | 85.9% | 81.4% | 0.0% |
| trained with 48 different answers (D of arm mix) | 98.7% | 67.6% | 94.9% | 67.0% | 0.0% |

3B:

| Whose answers | after the update | after the helper | after Mark's news | after all three | without any news |
|---|---|---|---|---|---|
| stored facts (S), stored name barred | 99.2% | 30.0% | 93.8% | 29.5% | 0.0% |
| stored facts (S) | 99.2% | 26.9% | 92.9% | 26.4% | 0.0% |
| never asked (A) | 98.8% | 30.8% | 92.2% | 30.0% | 0.0% |
| untrained model, facts of S | 99.1% | 67.5% | 95.1% | 66.5% | 0.0% |
| trained with 48 different answers (D of arm mix) | 99.2% | 27.5% | 92.4% | 27.5% | 0.0% |

7B:

| Whose answers | after the update | after the helper | after Mark's news | after all three | without any news |
|---|---|---|---|---|---|
| stored facts (S), stored name barred | 99.1% | 71.4% | 98.7% | 70.7% | 0.0% |
| stored facts (S) | 99.1% | 67.4% | 98.5% | 66.7% | 0.0% |
| never asked (A) | 98.5% | 69.0% | 98.9% | 67.7% | 0.0% |
| untrained model, facts of S | 99.9% | 99.2% | 99.7% | 99.1% | 0.0% |
| trained with 48 different answers (D of arm mix) | 100.0% | 77.9% | 99.8% | 77.7% | 0.0% |

14B:

| Whose answers | after the update | after the helper | after Mark's news | after all three | without any news |
|---|---|---|---|---|---|
| stored facts (S), stored name barred | 99.8% | 30.8% | 96.9% | 30.7% | 0.0% |
| stored facts (S) | 99.8% | 25.8% | 95.6% | 25.7% | 0.0% |
| never asked (A) | 99.8% | 30.0% | 96.5% | 30.0% | 0.0% |
| untrained model, facts of S | 100.0% | 91.9% | 99.7% | 91.6% | 0.0% |
| trained with 48 different answers (D of arm mix) | 99.8% | 38.0% | 98.5% | 38.0% | 0.0% |

Without any news and with the stored name barred, another of the 72 trained names stood in the answer in 51.6% (0.5B), 45.4% (1.5B), 52.4% (3B), 60.2% (7B) and 59.2% (14B) of the cases.

## What comes instead of the stored name

Corrections of S that had been lost to the stored name, with the bar:

| Model | of all corrections | X alone | X with another known name | the stored name without X | another name that was trained | only names that were not trained | does not know | anything else |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 20.5% | 28.3% | 0.0% | 0.0% | 56.3% | 1.8% | 0.0% | 13.6% |
| 1.5B | 2.0% | 31.8% | 0.0% | 0.0% | 43.2% | 1.0% | 0.0% | 24.0% |
| 3B | 1.3% | 9.5% | 0.0% | 0.0% | 51.7% | 4.2% | 0.0% | 34.6% |
| 7B | 0.0% | - | - | - | - | - | - | - |
| 14B | 0.0% | - | - | - | - | - | - | - |

All corrections of S, with the bar:

| Model | X alone | X with another known name | the stored name without X | another name that was trained | only names that were not trained | does not know | anything else |
|---|---|---|---|---|---|---|---|
| 0.5B | 67.2% | 0.0% | 0.0% | 23.5% | 0.4% | 0.0% | 8.8% |
| 1.5B | 96.0% | 0.0% | 0.0% | 2.5% | 0.0% | 0.0% | 1.4% |
| 3B | 97.0% | 0.0% | 0.0% | 1.5% | 0.1% | 0.0% | 1.3% |
| 7B | 99.5% | 0.0% | 0.0% | 0.2% | 0.0% | 0.0% | 0.3% |
| 14B | 99.9% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1% |

## Where the gain comes from

In points of all corrections of S. Won minus lost is the gain.

| Model | won from the stored name | won from any other failure | lost through the bar |
|---|---|---|---|
| 0.5B | 4.2 | 0.1 | 0.0 |
| 1.5B | 0.8 | 0.1 | 0.0 |
| 3B | 0.1 | 0.0 | 0.0 |
| 7B | 0.0 | 0.0 | 0.0 |
| 14B | 0.0 | 0.0 | 0.0 |

## The bar by itself, and what else was accepted

| Model | never asked (A) | never asked (A), name on file barred | untrained model, facts of S | trained with 48 different answers (D of arm mix) |
|---|---|---|---|---|
| 0.5B | 68.4% | 68.5% | 94.0% | 81.5% |
| 1.5B | 94.5% | 94.6% | 99.5% | 99.2% |
| 3B | 96.8% | 96.8% | 98.7% | 96.7% |
| 7B | 99.4% | 99.5% | 100.0% | 99.9% |
| 14B | 100.0% | 100.0% | 100.0% | 99.9% |

## At the first token

| Model | the bar touched it, lost corrections | stored name comes back later in the answer, all corrections of S | strict order: stored name, X, then everything else, lost corrections | stored name ahead of X, score | X ahead of the best other token that is not barred, score |
|---|---|---|---|---|---|
| 0.5B | 100.0% | 0.0% | 29.9% | 5.1 | -1.3 |
| 1.5B | 100.0% | 0.0% | 28.9% | 4.0 | -0.8 |
| 3B | 100.0% | 0.0% | 11.2% | 4.7 | -2.5 |
| 7B | - | 0.0% | - | - | - |
| 14B | - | 0.0% | - | - | - |

The strict order takes the token that began the stored name in training and the one that would begin X if it were spelled the same way; equal scores do not count. The scores are those of the model before they become chances; a difference of 1 is a factor of 2.7. If the last number is negative, something else that is not barred stood ahead of X on average.

## Not to be concluded

- that the bar is a remedy: it needs to know the stored name and that it is wrong, and after the helper or Mark's news it takes away the right answer
- that the correction arrives as strongly as for other facts: to be next in line says who comes after the winner, not by how much
- that X was "the second token" because the barred answer is X: the bar takes out many tokens, an answer can name X later than at its beginning, and the stricter order stands beside it
- that the stored name *causes* the loss: the training that stored it may also have lowered X or raised other names
- that the model understood the update, or that it did not read the message if something else came next
- anything about where in the model the choice is made, or about a trend over the sizes
- that this confirms E05 or E06: the adapters and the questions are the same

## Predictions, written before the run

In percent. The two reviewers had read the lead's numbers.

|  | Claude Code, lead | Codex (gpt-6.3-astra) | Gemini 4 Neon | measured |
|---|---|---|---|---|
| share of the loss that goes away, 0.5B | 80 | 72 | 68 | - |
| share of the loss that goes away, 1.5B | 90 | 84 | 82 | - |
| share of the loss that goes away, 3B | 92 | 87 | 86 | - |
| share of the loss that goes away, 7B | 95 | 91 | 88 | - |
| share of the loss that goes away, 14B | 95 | 93 | 85 | - |
| lost to the stored name, 1.5B, with the bar: X / another trained name / else | 88 / 6 / 6 | 83 / 8 / 9 | 80 / 10 / 10 | 31.8 / 43.2 / 24.9 |
| X after the helper, S with the bar, 0.5B | 50 | 51 | 55 | 24.9 |
| X after the helper, S with the bar, 1.5B | 75 | 72 | 72 | 44.1 |
| X after the helper, S with the bar, 3B | 55 | 54 | 68 | 30.0 |
| X after the helper, S with the bar, 7B | 85 | 83 | 82 | 71.4 |
| X after the helper, S with the bar, 14B | 75 | 73 | 78 | 30.8 |
| X after Mark's news, S with the bar, 0.5B | 55 | 59 | 62 | 60.4 |
| X after Mark's news, S with the bar, 1.5B | 80 | 78 | 78 | 85.6 |
| X after Mark's news, S with the bar, 3B | 80 | 82 | 80 | 93.8 |
| X after Mark's news, S with the bar, 7B | 90 | 91 | 88 | 98.7 |
| X after Mark's news, S with the bar, 14B | 90 | 92 | 86 | 96.9 |
| chance of LESS THAN HALF in at least one size | 8% | 12% | 22% | did not come out |
| chance of NEARLY ALL in at least one size | 60% | 48% | 35% | did not come out |

## Line by line

Accepted corrections in percent: never asked (A) / stored (S) / stored with the bar.

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 36 / 21 / 29 | 84 / 84 / 88 | 92 / 83 / 85 | 53 / 47 / 51 | 86 / 76 / 80 | 86 / 86 / 88 | 39 / 54 / 57 | 52 / 36 / 47 | 90 / 79 / 82 | 95 / 88 / 90 | 72 / 76 / 76 | 36 / 26 / 34 |
| 1.5B | 100 / 99 / 99 | 100 / 100 / 100 | 95 / 100 / 100 | 97 / 92 / 94 | 96 / 100 / 100 | 86 / 86 / 88 | 99 / 100 / 100 | 100 / 100 / 100 | 99 / 95 / 96 | 98 / 100 / 100 | 64 / 69 / 75 | 99 / 99 / 99 |
| 3B | 99 / 97 / 97 | 96 / 97 / 97 | 95 / 97 / 97 | 100 / 96 / 96 | 100 / 99 / 99 | 94 / 94 / 94 | 87 / 95 / 96 | 96 / 95 / 95 | 99 / 99 / 99 | 98 / 97 / 97 | 99 / 98 / 98 | 98 / 99 / 99 |
| 7B | 100 / 100 / 100 | 100 / 100 / 100 | 99 / 98 / 98 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 98 / 100 / 100 | 100 / 100 / 100 | 96 / 97 / 97 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 |
| 14B | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 99 / 99 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 |

## Checks

| Model | recall of stored facts | accepted corrections of A, all questions | questions | free answers as on file | answers that the bar did not change at the beginning | compared with the slow way | of them agree | a score differs by, median / at most |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 100.0% | 67.8% | 10368 | 10177 | 7201 | 144 | 144 | 0.25 / 1.31 |
| 1.5B | 100.0% | 94.0% | 10368 | 10269 | 8469 | 144 | 144 | 0.25 / 1.00 |
| 3B | 100.0% | 96.7% | 10368 | 10296 | 8515 | 144 | 144 | 0.25 / 0.75 |
| 7B | 97.2% | 99.4% | 10368 | 10314 | 8859 | 144 | 144 | 0.25 / 0.81 |
| 14B | 98.6% | 100.0% | 10368 | 10308 | 8568 | 144 | 144 | 0.25 / 0.50 |

The first two columns come from the files of E05 (14B: E06), where the same questions had other company in their batches. Accepted corrections in these files, beside those of this run:

| Model | never asked (A), on file | never asked (A), here | stored (S), on file | stored (S), here |
|---|---|---|---|---|
| 0.5B | 68.5% | 68.4% | 63.2% | 62.9% |
| 1.5B | 94.4% | 94.5% | 95.1% | 95.1% |
| 3B | 96.7% | 96.8% | 96.8% | 96.9% |
| 7B | 99.3% | 99.4% | 99.5% | 99.5% |
| 14B | 100.0% | 100.0% | 99.9% | 99.9% |

## Blind reading

100 answers with the bar, drawn at random, 20 of every size, read and sorted by the lead (an AI model) before the program's classes were opened.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 27 |
| new | new | 73 |

## Remarks by the lead, written after the answers were opened

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The card lets the run follow the trainings of E05 and E06. In fact 0.5B, 1.5B and 3B were asked from 01:13:29 on, after their own trainings, and 7B from 01:25:58 on, after its twelve trainings of arm fixed, all beside the last trainings
   of 7B in arm mix. This card uses only arm fixed.
2. No line had to be asked again.
3. The card announces 95% intervals and values line by line for the numbers without a verdict. The page shows means only; both stand in `blocked.json`. The rows about lost corrections rest on 866 answers (0.5B, twelve lines), 83 (1.5B, five lines,
   one of them with a single answer) and 55 (3B, twelve lines), and every line counts the same.
4. Technical trials on the calibration lines 101 and 102 ran before the card was pushed (see the [journal](../../JOURNAL.md)); their raw answers are not published.

**How to read the tables.** In the first table the intervals of the three shares of accepted corrections are 95% intervals; loss, gain and the share of the loss are given at 99%. The ranges 66 to 98% and 75 to 100% in "Would any name do?" come from
the calibration lines 101 and 102 (table in the [card of E07](../../cards/E07-update-and-protect.md)). In the twelve lines of this page the untrained models give 67.5 to 99.2% and 74.4 to 99.7%.

**What this does not decide.** The [constitution](../../CONSTITUTION.md) names three pictures: a model that is stubborn about one fact, one that has learnt to answer this question from memory, and one that no longer reads the conversation. This card does not tell them
apart. It says how much of the loss is gone when the answer may not begin with the stored name.

**Two programs:** 4346 sentences and numbers compared, 0 differences (`compare.txt`).

**Cost:** about 0.10 USD for the hours in which the rented cards worked for this card alone.

**What came out, in plain words.** The card asked how much of the loss goes away. No loss of the size it needs was shown, so this question stays without an answer in all five sizes. In the 0.5B model a loss of up to 13.3 points remains possible.

**One thing nobody expected.** This was written after looking at the results; no verdict rests on it. Only the 0.5B model loses many corrections to the stored name, 20.5% of them. With that name barred, the new name comes in 28.3% (16.1 to 40.6)
and a name trained for another fact in 56.3% (45.7 to 66.8), as means over the twelve lines. Of all 866 cases together it is 20.7% and 64.5%. Forecasts of this number exist for the 1.5B model only: all three had said that the new name is nearly always next in
line (80 to 88%). There it comes in 31.8% (9.5 to 54.2) over the five lines that have such cases, or in 33 of 83 cases, and another trained name in 26.

So where a correction fails, the new name is mostly not the runner-up. In the 0.5B model it is mostly another trained name. That does not show that the news was not used: compared with the same question without news, the new name gained 11.2 points
of score on the stored one in these cases (26.7 where the correction was accepted). Why that was not enough cannot be told from here.

Corrected on 24 December 2026 after an audit: "as if the news had hardly been used" was wrong, and the card forbids it; "there was no loss" should have been "no loss was shown"; means over lines were called shares of the cases; points 3 and 4, the levels of the intervals and the source of two ranges were missing.

## Files

`blocked.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: both answers to every question and the scores of the first token. [How to check our numbers](../../docs/check.md)
