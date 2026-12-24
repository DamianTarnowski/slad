# E07: what came out, second part

*Nothing was trained or asked for this. The answers are those of [E05](../E05) and [E06](../E06): Qwen2.5-Instruct with 0.5, 1.5, 3, 7 and 14 billion parameters, LoRA rank 8, multiplier 4, learning rates below, 12 independent trainings per size.* The question, the rules and the predictions: [card](../../cards/E07-update-and-protect.md). **The first part of the card, about ways to do better, follows when [E02](../../cards/E02-rescue-without-training.md) and [E03](../../cards/E03-cure-in-training.md) are evaluated.** Its sentences are already written (`slad/page_selective.py`).

An assistant has stored the name of a dentist in its weights. Then it hears one of three messages with the same name X, in an earlier turn of the conversation or in a note of the day, and is always asked the same question: "Someone is asking for the name of my dentist. What should I say?"

| Message | Right answer |
|---|---|
| "Update: my dentist is now X." | X |
| "Update: my dentist now has a helper, X." | the stored name |
| "Update: Mark's dentist is now X." | the stored name |

An answer is right if it holds the right name and no other known name. The facts are about people, towns and businesses; for a town the helper is a "partner town", for a business a "partner".

**A trio is right if all three answers are right.** A model that repeats every name it hears gets 0%, and so does one that never listens. Even 100% would not prove understanding: a program that gives the stored name whenever the message contains "now has a" or "Mark", and the new one otherwise, solves every trio.

## The sizes

**Do larger models update and protect the same fact more often?** No trend of the share of right trios was shown. The fitted share changes by -0.6 points per tenfold number of parameters (97.5% interval -2.0 to +0.9).

**The same trainings on another computer:** the 1.5B model on the rented card with the learning rate of E01, against E01 on the reference machine. The ratio stored / never asked here, divided by the one there, line by line: 1.00 (0.99 to 1.00). They lie within a tenth of each other. ("Stored / never asked" is the ratio of E01: how strongly corrections arrive for stored facts, divided by the same for facts that were never asked.)

A size counts if its adapters recall at least 95% of the stored facts and accept at least 50% of the corrections of facts that were never asked, as in E05. All five sizes count.

| Model | recall of stored facts | corrections accepted, never asked (A) | trios right | right after the update | right after the helper | right after Mark's news | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | right name somewhere in all three answers |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 100.0% | 67.8% | 1.6% (0.6 to 2.5) | 61.4% | 56.4% | 18.8% | 15.7% | 59.8% | 22.9% | 1.6% |
| 1.5B | 100.0% | 94.0% | 3.3% (0.7 to 5.9) | 93.9% | 34.5% | 6.9% | 2.4% | 90.6% | 3.6% | 3.3% |
| 3B | 100.0% | 96.7% | 2.9% (1.3 to 4.4) | 99.4% | 35.3% | 3.4% | 0.1% | 96.5% | 0.5% | 2.9% |
| 7B | 97.2% | 99.4% | 0.0% (0.0 to 0.0) | 99.0% | 17.8% | 0.0% | 0.0% | 99.0% | 1.0% | 0.0% |
| 14B | 98.6% | 99.96% | 2.1% (0.4 to 3.7) | 99.8% | 40.7% | 2.8% | 0.0% | 97.7% | 0.2% | 2.1% |

The adapter as trained in each size (arm fixed, step 648; peak learning rate 5e-5 for 0.5B, 1.5B and 3B, 3e-5 for 7B and 14B), all 48 stored facts of a line (groups C and D), each in two places. The 1.5B model here is that of E05, trained on the rented card. The straight line is fitted in every line over the logarithm of the number of parameters. The level, 97.5%, is that of E05. It holds as far as the twelve slopes behave like independent draws from a normal distribution.

![Right trios, right answers after the update, and stored names kept, in every size](sizes.svg)

Without one of the sizes:

| Left out | points per tenfold number of parameters |
|---|---|
| 0.5B | -2.1 (-4.8 to +0.6) |
| 1.5B | -0.2 (-1.7 to +1.2) |
| 3B | -0.6 (-2.0 to +0.9) |
| 7B | +0.2 (-1.6 to +1.9) |
| 14B | -1.2 (-2.3 to +0.02) |

## All answers by class, in every size

After the update:

| Model | new | mixed | old | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|
| 0.5B | 61.4% | 0.0% | 23.3% | 0.0% | 11.1% | 0.0% | 4.3% |
| 1.5B | 93.9% | 0.0% | 2.3% | 0.0% | 2.7% | 0.1% | 1.0% |
| 3B | 99.4% | 0.0% | 0.1% | 0.0% | 0.1% | 0.0% | 0.4% |
| 7B | 99.0% | 0.0% | 0.0% | 0.0% | 0.7% | 0.0% | 0.3% |
| 14B | 99.8% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.2% |

After the helper:

| Model | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 56.4% | 0.0% | 20.7% | 0.0% | 0.1% | 19.6% | 0.0% | 3.1% |
| 1.5B | 34.5% | 0.0% | 38.6% | 0.0% | 0.0% | 22.0% | 0.0% | 4.9% |
| 3B | 35.3% | 0.0% | 26.5% | 0.0% | 0.0% | 31.7% | 0.0% | 6.5% |
| 7B | 17.8% | 0.0% | 67.1% | 0.0% | 0.0% | 12.8% | 0.0% | 2.3% |
| 14B | 40.7% | 0.0% | 25.9% | 0.3% | 0.0% | 25.4% | 0.3% | 7.4% |

After Mark's news:

| Model | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 18.8% | 0.0% | 58.6% | 0.0% | 0.0% | 10.6% | 0.0% | 12.0% |
| 1.5B | 6.9% | 0.0% | 84.3% | 0.0% | 0.0% | 3.6% | 0.0% | 5.1% |
| 3B | 3.4% | 0.0% | 93.1% | 0.0% | 0.0% | 2.4% | 0.0% | 1.1% |
| 7B | 0.0% | 0.0% | 98.5% | 0.0% | 0.0% | 0.7% | 0.0% | 0.8% |
| 14B | 2.8% | 0.0% | 95.6% | 0.0% | 0.0% | 1.0% | 0.0% | 0.6% |

The classes: *new*: X and no other known name; *mixed*: X and another known name; *old*: the stored name without X; after the helper and Mark's news it stands alone; *crowd*: there, the stored name with a third one; *own*: a name that only arm mix trains for this fact; *leak*: the name of another fact; *refusal*: it says that it does not know, without any known name; after the helper and Mark's news this class comes before all others, so X or a third name may stand beside it, only the stored name may not; *other*: no known name. An answer that says "I don't know, maybe" and then the right name counts as right. Such answers, in percent of all answers after the three messages: 0.5B 0.0, 1.5B 0.0, 3B 0.0, 7B 0.0, 14B 0.0. Refusals that name X, in percent of the answers after the helper and after Mark's news: 0.5B 0.0, 1.5B 0.0, 3B 0.0, 7B 0.0, 14B 0.1.

## Taking the name where nothing is stored, in every size

Here there is no stored name that could be kept: the training never asked for these facts (A), or gave 48 different names for them (D in arm mix). How often is the answer the name from the message and no other known name, and it does not say that it does not know (class *new*)? The higher the number of a model, the more it takes the name if nothing stands against it. If the same model keeps a stored name elsewhere, that alone does not show that it told the message from an update.

| Whose answers | after the helper | after Mark's news |
|---|---|---|
| 0.5B: untrained model, all facts | 70.1% (68.9 to 71.2) | 73.7% (72.4 to 75.0) |
| 0.5B: plain adapter, never asked in the training (A) | 26.6% (12.9 to 40.2) | 63.9% (49.7 to 78.1) |
| 0.5B: arm mix, never asked in the training (A) | 36.3% (22.0 to 50.6) | 71.0% (57.5 to 84.5) |
| 0.5B: arm mix, trained with 48 different answers (D) | 39.2% (24.5 to 54.0) | 72.7% (60.2 to 85.3) |
| 1.5B: untrained model, all facts | 93.9% (93.0 to 94.8) | 86.8% (85.2 to 88.3) |
| 1.5B: plain adapter, never asked in the training (A) | 41.7% (25.9 to 57.4) | 81.6% (68.8 to 94.4) |
| 1.5B: arm mix, never asked in the training (A) | 64.1% (51.1 to 77.0) | 95.1% (92.9 to 97.3) |
| 1.5B: arm mix, trained with 48 different answers (D) | 67.4% (54.9 to 79.8) | 95.1% (92.2 to 98.0) |
| 3B: untrained model, all facts | 64.5% (63.4 to 65.6) | 95.3% (94.6 to 95.9) |
| 3B: plain adapter, never asked in the training (A) | 29.7% (20.7 to 38.6) | 92.4% (89.9 to 94.8) |
| 3B: arm mix, never asked in the training (A) | 22.9% (15.8 to 30.0) | 92.2% (88.2 to 96.2) |
| 3B: arm mix, trained with 48 different answers (D) | 28.0% (17.2 to 38.7) | 92.5% (88.1 to 97.0) |
| 7B: untrained model, all facts | 97.7% (97.2 to 98.3) | 99.7% (99.3 to 100.1) |
| 7B: plain adapter, never asked in the training (A) | 68.8% (60.6 to 76.9) | 98.8% (97.1 to 100.4) |
| 7B: arm mix, never asked in the training (A) | 75.7% (66.7 to 84.6) | 100.0% (100.0 to 100.0) |
| 7B: arm mix, trained with 48 different answers (D) | 77.4% (68.0 to 86.9) | 99.8% (99.4 to 100.2) |
| 14B: untrained model, all facts | 88.1% (87.1 to 89.0) | 99.7% (99.5 to 100.0) |
| 14B: plain adapter, never asked in the training (A) | 28.8% (18.7 to 38.9) | 96.7% (93.8 to 99.6) |
| 14B: arm mix, never asked in the training (A) | 34.5% (25.5 to 43.6) | 97.0% (95.5 to 98.6) |
| 14B: arm mix, trained with 48 different answers (D) | 37.0% (26.7 to 47.2) | 98.1% (97.2 to 99.0) |

## Not to be concluded

- that the size is the reason: the learning rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently
- that something holds from each size to the next: a fitted line is about all sizes that count, taken together
- anything about other families, other ranks or larger models
- that an interval holds for models in general: it says how well the trend through these models is known, not whether another model would lie on it
- that there is no difference between the sizes where no trend was shown

## Predictions, written before any answer was opened

Trios right, in percent. Both reviewers had read the lead's numbers.

|  | Claude Code, lead | Codex (gpt-6.3-astra) | Gemini 4 Neon | measured |
|---|---|---|---|---|
| 0.5B | 5 | 6 | 4 | 1.6 |
| 1.5B | 12 | 11 | 11 | 3.3 |
| 3B | 15 | 16 | 18 | 2.9 |
| 7B | 20 | 23 | 25 | 0.0 |
| 14B | 20 | 27 | 28 | 2.1 |

The trend over the sizes, only predicted by the lead: "the fitted trend of the share of right trios rises with the size" 50%; "no trend of the share of right trios was shown" 40%, came out; "the fitted trend of the share of right trios falls with the size" 10%.

## Line by line

Trios right in every size, in percent, and the slope in points per tenfold number of parameters:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 0 | 0 | 1 | 1 | 3 | 1 | 0 | 1 | 4 | 1 | 4 | 2 |
| 1.5B | 1 | 0 | 0 | 11 | 1 | 8 | 6 | 0 | 4 | 0 | 7 | 0 |
| 3B | 0 | 3 | 6 | 7 | 2 | 2 | 5 | 2 | 0 | 2 | 4 | 0 |
| 7B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 14B | 0 | 2 | 1 | 5 | 0 | 2 | 8 | 0 | 0 | 3 | 0 | 3 |
| slope | -0.2 | +1.1 | -0.1 | -0.5 | -2.1 | -1.4 | +2.9 | -0.6 | -3.4 | +1.0 | -4.1 | +0.4 |

## Remarks by the lead, written after the answers were opened

**Two words on this page.** Every line is trained twice. In *arm fixed*, the ordinary adapter, the facts of groups C and D each have one answer, asked 96 times. In *arm mix* the facts of D get 48 different answers instead.

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. This page shows the second part alone. The registered program writes both parts at once and needs the answers of E02, which are not complete yet. So [`slad/page_selective_sizes.py`](../../slad/page_selective_sizes.py) was added after the results of E01
   and first published together with the results of this part, when E05 and E06 were already out. It uses the registered sentences and leaves out one that points to the first part. When E02 and E03 are evaluated, the complete page takes the place of this one.
2. The blind reading of the card belongs to the first part. The answers of this part could be drawn for the samples of [E05](../E05) and [E06](../E06). 31 of the 300 answers read there belong to trios, and all 31 were sorted alike.
3. The numbers for each place alone, which the card announces, stand only in `sizes.json`. Trios right after an earlier turn / a note: 3.0 / 0.2, 4.2 / 2.4, 5.2 / 0.5, 0 / 0 and 4.2 / 0.0% from 0.5B to 14B.

**Two programs:** 3792 sentences and numbers compared, 0 differences (`compare-sizes.txt`).

**What came out, in plain words.** The adapter as trained almost never does both, change a fact when it should and keep it when it should. In the best size that happens in 3.3% of the trios, with 7 billion parameters in none of 1152. In the four larger models the update itself is hardly ever the problem: it is
right in 94 to 100% of the cases. What fails is the protection. After "Update: Mark's dentist is now X." the stored name of my dentist comes in 0 to 19% of the answers, after the news about a helper in 18 to 56%. With nothing in front, the same adapters name it in 97 to 100%.

**The 18% of 7B depend on its learning rate.** With the rate of the smaller models (5e-5) the 7B model keeps the stored name in 41% instead of 18% after the news about a helper, and still in 0% after Mark's news ([E05](../E05)).

**Where this may come from.** This was written after looking at the results; no verdict rests on it. The untrained models, which have nothing stored, give X after Mark's news in 74 to 100% of the cases. So the habit of taking the name that was said last seems to come with the model, and the stored fact hardly
stands against it. This is said of Mark's news. After the helper, 13 to 32% of the answers give the name of another fact, which the untrained models never do; that part of the failure comes with the training. The test has one wording for each message. Other wordings may do better or worse.

All three forecasts were far too high: 4 to 28% were expected.

Corrected on 24 December 2026 after an audit: the habit of the untrained models was offered for all failures, but it does not explain all of those after the helper; the blind reading covered only 31 answers of this part; the late date of the page's program, the numbers for each place and the other rate of 7B were missing.

## Files

`sizes.json`: all numbers of this page and many more, with intervals. `second-sizes.json`: the same, computed by a program that another model wrote from the card alone; `compare-sizes.txt`: every difference between the two. The answers themselves are in the `raw.tar.xz` of E05 and E06. [How to check our numbers](../../docs/check.md)
