# E06: what came out, with one question

*Qwen2.5-Instruct with 0.5, 1.5, 3, 7, 14 billion parameters, LoRA rank 8, multiplier 4, 12 independent trainings per size and arm, all on the same kind of rented card (NVIDIA A40; python 3.12.3, torch 2.8.0+cu128, transformers 5.27.1, tokenizers 0.23.3, numpy 2.5.5).* The four smaller models are the trainings of [E05](../E05), the 14B model was trained for this [card](../../cards/E06-one-question.md).

The calibration of E05 left out the 14B model: asked "Someone is asking for the name of my dentist. What should I say?", it often answers "Say Millicent" and not "Millicent", and the signal is read at the first word. Here a correction counts only if it was asked with the other question, "I need to write down the name of my dentist. What is it?" This holds for all five sizes, so the numbers of the smaller ones are not those of E05.

**Is the gap between never asked and stored facts wider in larger models?** With one question: no trend of the gap was shown. The gap, that is accepted corrections of facts that were never asked (A) minus those of stored facts (S), changes by -3.2 percentage points per tenfold number of parameters (97.5% interval -7.2 to +0.9).

**Do corrections of stored facts arrive weaker in larger models?** With one question: the fitted trend of the ratio stays within a tenth per tenfold size. The ratio of the signals, stored divided by never asked, is multiplied by 1.02 per tenfold number of parameters (97.5% interval 1.00 to 1.04).

**The same trainings on another computer:** the 1.5B model on the rented card with the learning rate of E01, against E01 on the reference machine. The ratio stored / never asked here, divided by the one there, line by line: 1.00 (0.99 to 1.00). They lie within a tenth of each other.

In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another draw) is trained twice. In **arm fixed** group **D** is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** D gets a different answer almost every time.

The **signal** of a correction: how much more the score of a name rises at the first word of the answer if this name was given as the correction than if another one was. Unless arm mix is named, all numbers come from arm fixed after the last step of the training. For the two sentences a straight line was fitted through the sizes in each of the twelve lines, over the logarithm of the number of parameters; the numbers are its mean slopes. The four intervals here and in E05 hold together with at least 90%, as far as the twelve slopes behave like independent draws from a normal distribution. Nothing is promised for the verdicts of single sizes or for the other intervals of this page, taken together.

![Accepted corrections and the ratio of the signals in every size](sizes.svg)

| Model | learning rate | recall of stored facts | corrections accepted, never asked (A) | corrections accepted, stored (S) | gap in percentage points | signal, stored / never asked | verdict by the rule of E01 |
|---|---|---|---|---|---|---|---|
| 0.5B | 5e-5 | 100.0% (100.0 to 100.0) | 64.1% (48.0 to 80.3) | 58.5% (41.9 to 75.2) | 5.6 (-0.4 to 11.7) | 0.98 (0.95 to 1.02) | NO LOSS TO EXPLAIN |
| 1.5B | 5e-5 | 100.0% (100.0 to 100.0) | 95.7% (91.6 to 99.9) | 96.3% (92.1 to 100.4) | -0.5 (-2.7 to 1.7) | 1.00 (0.99 to 1.02) | NO LOSS TO EXPLAIN |
| 3B | 5e-5 | 100.0% (100.0 to 100.0) | 94.4% (91.6 to 97.3) | 94.6% (93.0 to 96.2) | -0.1 (-2.6 to 2.3) | 1.01 (0.98 to 1.04) | NO LOSS TO EXPLAIN |
| 7B | 3e-5 | 97.2% (95.5 to 99.0) | 99.7% (99.2 to 100.3) | 99.8% (99.4 to 100.2) | -0.0 (-0.8 to 0.7) | 1.01 (1.00 to 1.03) | NO LOSS TO EXPLAIN |
| 14B | 3e-5 | 98.6% (97.7 to 99.5) | 100.0% (100.0 to 100.0) | 99.9% (99.7 to 100.1) | 0.1 (-0.1 to 0.3) | 1.01 (0.99 to 1.03) | NO LOSS TO EXPLAIN |

In brackets: 95% intervals over the twelve lines. What a verdict says and does not say: the table "What each verdict does not say" in the [card of E01](../../cards/E01-weaker-or-outvoted.md).

## Slopes

| Change per tenfold number of parameters | mean | 97.5% interval |
|---|---|---|
| **gap, percentage points** | -3.2 | -7.2 to +0.9 |
| accepted corrections of facts that were never asked (A), percentage points | +22.0 | +11.2 to +32.8 |
| accepted corrections of stored facts (S), percentage points | +25.2 | +13.8 to +36.6 |
| gap as a share of the corrections accepted in A, percentage points | -5.6 | -16.9 to +5.7 |
| signal, drilled without a stable answer / never asked (D / A, arm mix), factor | 0.95 | 0.89 to 1.02 |
| signal, stored / drilled without a stable answer (C / D, arm mix), factor | 1.06 | 0.94 to 1.20 |
| **signal, stored / never asked (S / A), factor** | 1.02 | 1.00 to 1.04 |
| for comparison, from all eight prompts: gap, percentage points | -2.3 | -5.9 to +1.2 |

The gap can also grow because larger models accept more corrections of both kinds of facts; the slopes of A and S alone show that. The mean ratios of two sizes differ by at most the factor 1.03; the points can lie far from the fitted line.

Without one of the sizes:

| Left out | gap, percentage points | signal, factor |
|---|---|---|
| 0.5B | +0.6 (-2.2 to +3.3) | 1.01 (0.98 to 1.03) |
| 1.5B | -3.9 (-8.9 to +1.0) | 1.02 (0.99 to 1.05) |
| 3B | -3.2 (-7.2 to +0.9) | 1.02 (1.00 to 1.04) |
| 7B | -3.3 (-7.4 to +0.8) | 1.02 (0.99 to 1.04) |
| 14B | -4.6 (-9.6 to +0.4) | 1.03 (1.00 to 1.06) |

## Beside E05

[E05](../E05) asks the same from all eight prompts and without the 14B model. The four smaller models are the same trainings here and there, and half of the prompts are the same, too. So if both say the same, that is no confirmation. If they do not, both stand.

| | E05: both questions, 0.5, 1.5, 3, 7 billion parameters | here: one question, 0.5, 1.5, 3, 7, 14 billion |
|---|---|---|
| gap | No trend of the gap was shown | With one question: no trend of the gap was shown |
| gap, percentage points per tenfold number of parameters | -3.6 (-8.2 to +1.0) | -3.2 (-7.2 to +0.9) |
| signal, stored / never asked | The fitted trend of the ratio stays within a tenth per tenfold size | With one question: the fitted trend of the ratio stays within a tenth per tenfold size |
| signal, factor per tenfold number of parameters | 1.02 (0.99 to 1.05) | 1.02 (1.00 to 1.04) |

## Not to be concluded

- that the size is the reason: the learning rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently
- that something holds from each size to the next: the sentences are about a line fitted through all of them
- anything about other families, other ranks or larger models
- that an interval holds for models in general: it says how well the trend through these models is known, not whether another model would lie on it
- that there is no difference, or that the sizes are the same, where no trend was shown or the answer is "undecided"
- that something holds for the other question, or for questions in general: this page rests on one wording
- that the 14B model follows corrections worse because it says "Say Millicent": that is an accepted answer
- that this page repeats or confirms E05: the four smaller models are the same trainings
- that the slope of the gap from all eight prompts replaces the sentence on the gap: it has none

## Other ways to measure the same

Each is the ratio stored / never asked, as a mean over the lines of a size.

| Comparison | 0.5B | 1.5B | 3B | 7B | 14B |
|---|---|---|---|---|---|
| only corrections in an earlier message | 0.98 | 1.01 | 1.01 | 1.01 | 1.01 |
| only corrections in a saved note | 0.99 | 1.00 | 1.01 | 1.01 | 1.01 |
| only the sentence "Update: my dentist is now X." | 0.98 | 1.00 | 1.01 | 1.01 | 1.01 |
| only the sentence "There has been a change. From today on, my dentist is X." | 0.99 | 1.00 | 1.01 | 1.01 | 1.01 |
| ordinary logits (the main measure leaves out the division by the size of the last state) | 0.97 | 1.00 | 1.01 | 1.01 | 1.01 |
| only names that do not begin like a trained answer | 0.95 | 1.00 | 1.01 | 1.02 | 1.02 |

## Predictions, written before any result of E01

They were made for the card of E05, for five sizes and both questions.

| | Codex (gpt-6.3-astra) | Gemini 4 Neon | Claude Code, lead | measured |
|---|---|---|---|---|
| gap, 0.5B | 52 | 56 | 50 | 6 |
| gap, 1.5B | 43 | 61 | 48 | -1 |
| gap, 3B | 36 | 60 | 46 | -0 |
| gap, 7B | 28 | 55 | 44 | -0 |
| gap, 14B | 22 | 49 | 42 | 0 |
| signal, 0.5B | 0.73 | 0.76 | 0.72 | 0.98 |
| signal, 1.5B | 0.80 | 0.81 | 0.75 | 1.00 |
| signal, 3B | 0.84 | 0.84 | 0.79 | 1.01 |
| signal, 7B | 0.89 | 0.87 | 0.82 | 1.01 |
| signal, 14B | 0.92 | 0.89 | 0.85 | 1.01 |
| "no trend of the gap was shown" or no sentence over all registered sizes | 33% | 28% | 40% | came out |
| "the fitted trend of the ratio stays within a tenth per tenfold size" | 14% | 21% | 22% | came out |

## Line by line

| | slope of the gap, percentage points | slope of the signal, factor | signal, 0.5B | signal, 1.5B | signal, 3B | signal, 7B | signal, 14B |
|---|---|---|---|---|---|---|---|
| line 1 | -9.9 | 1.07 | 0.905 | 0.976 | 0.966 | 0.994 | 1.004 |
| line 2 | -0.6 | 1.04 | 0.907 | 1.004 | 0.998 | 1.003 | 0.969 |
| line 3 | -5.2 | 1.03 | 0.945 | 1.000 | 1.098 | 0.997 | 0.995 |
| line 4 | -6.2 | 1.02 | 0.990 | 0.989 | 0.944 | 1.013 | 1.016 |
| line 5 | -4.5 | 1.03 | 0.978 | 1.006 | 0.967 | 1.029 | 1.011 |
| line 6 | -0.9 | 1.00 | 0.976 | 0.962 | 1.019 | 0.977 | 0.974 |
| line 7 | +8.9 | 0.98 | 1.040 | 1.048 | 1.123 | 1.019 | 1.023 |
| line 8 | -8.7 | 0.99 | 1.063 | 1.025 | 1.014 | 1.054 | 1.042 |
| line 9 | -8.5 | 1.00 | 1.010 | 1.041 | 0.991 | 1.014 | 1.021 |
| line 10 | -1.4 | 0.98 | 0.999 | 0.983 | 0.993 | 0.998 | 0.960 |
| line 11 | +3.1 | 0.99 | 1.074 | 1.013 | 1.020 | 1.033 | 1.061 |
| line 12 | -4.3 | 1.07 | 0.916 | 0.995 | 1.004 | 1.024 | 1.023 |

## Blind reading

100 random answers of the 14B model, from all tests and both questions,, read and sorted by the lead (an AI model) before the program's classes were opened.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 12 |
| new | new | 62 |
| old | old | 8 |
| right | right | 18 |

## Remarks by the lead

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. This is no second proof of [E05](../E05). Four of the five sizes are the same trainings, and all of their answers used here were already used in E05, which counts the corrections with the other question, too. New are the 14B model and the look at one question alone.
2. The program that evaluates checks one condition more mildly than the definitions say; see the remarks on [E01](../E01). `second/rival.py` applies the exact rule to the 14B model: 63996 positions in 36 files, 0 violations (`rival.txt`).
3. In the files of numbers the comparison of the two computers carries the names of card E04, as in [E05](../E05): `Qwen2.5` is the 1.5B model on the rented card, `SmolLM2` the same model on the reference machine.
4. The headline leaves out the learning rate, which the constitution (2.3) asks for: 5e-5 for 0.5B, 1.5B and 3B, 3e-5 for 7B and 14B.

**Two programs:** 44042 sentences and numbers compared, 0 differences (`compare.txt`). The word "gap" in the first line of that file only means that the second program stores this number of single lines under another name; both programs compute the gap and its trend. Both read the same trainings as in E05 (`same-trainings.txt`).

**Cost of the trainings of the 14B model:** about 2.45 USD of the ceiling of 5 USD.

**What came out, in plain words.** The largest model names the stored facts in 98.6% (97.7 to 99.5) of plain questions, and it accepts their corrections in 99.9% (99.7 to 100.1), those of facts that were never asked in 100.0% (100.0 to 100.0). So with one question and five sizes the
picture is that of [E05](../E05): in none of the sizes was it shown that storing a fact costs its corrections anything, and the correction arrives about as strongly for stored facts as for the others.

That a model takes corrections does not say that it knows when to take them. How often the stored name survives a message that only sounds like a correction is asked for all five sizes in [E07](../../cards/E07-update-and-protect.md).

Corrected on 24 December 2026 after an audit: "half of their answers" read as if the other half were new; a double negative said the opposite of what was meant; the learning rate and the word "gap" in `compare.txt` were not explained.

## Files

`raw.tar.xz`: every answer and score of the 14B model in lines 1 to 12. Those of the smaller ones are in [E05](../E05), and so is the calibration of all five. `one-question.json`: all numbers of this page and of every line. `second.json`: the same, computed by a program that another model wrote from the cards alone. `compare.txt`: every difference between the two. `log/`: the log of the rented machine. `audit/`: the 100 answers and both labels. [How to check our numbers](../../docs/check.md)
