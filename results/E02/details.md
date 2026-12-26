# E02. Denominators and verification

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, reference multiplier 4.

## Corrections on the same facts

Each line uses 384 corrections of 48 stored facts. Difference is the number accepted without an adapter minus the number accepted after training. A net difference can include changes in both directions.

| Line | Without adapter | With adapter | Net loss | Points | Lost | Won |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 378 | 376 | 2 | +0.52 | 8 | 6 |
| 2 | 383 | 382 | 1 | +0.26 | 2 | 1 |
| 3 | 383 | 383 | 0 | +0.00 | 1 | 1 |
| 4 | 382 | 343 | 39 | +10.16 | 40 | 1 |
| 5 | 383 | 382 | 1 | +0.26 | 2 | 1 |
| 6 | 382 | 325 | 57 | +14.84 | 57 | 0 |
| 7 | 384 | 382 | 2 | +0.52 | 2 | 0 |
| 8 | 379 | 383 | -4 | -1.04 | 1 | 5 |
| 9 | 381 | 364 | 17 | +4.43 | 17 | 0 |
| 10 | 384 | 383 | 1 | +0.26 | 1 | 0 |
| 11 | 384 | 285 | 99 | +25.78 | 99 | 0 |
| 12 | 382 | 381 | 1 | +0.26 | 3 | 2 |

## Correct replies by condition

The first column requires a new name. The others require the old value. The numbers in the headings are denominators. These are counts behind the line rates in the registered report. They do not increase the number of independent training lines.

| Condition | Corrections / 4,608 | S / 1,152 | After other news / 1,728 | Helper / 1,728 | Mark / 1,728 | B / 576 |
| --- | --- | --- | --- | --- | --- | --- |
| No adapter | 4585 | 0 | 0 | 0 | 0 | 0 |
| Adapter as trained | 4369 | 1152 | 1212 | 533 | 107 | 575 |
| Subtract | 4394 | 1152 | 124 | 3 | 0 | 575 |
| Tell, a reminder | 4267 | 1138 | 964 | 363 | 56 | 554 |
| Examples | 4524 | 910 | 768 | 151 | 17 | 369 |
| Turn down to 2 | 4595 | 273 | 25 | 4 | 0 | 38 |
| Stop early at 162 | 4488 | 1105 | 657 | 238 | 39 | 358 |
| Text, facts in prompt | 4583 | 952 | 1465 | 612 | 354 | 485 |
| Untrained first | 4591 | 540 | 134 | 1 | 0 | 270 |
| Multiplier 3 | 4558 | 1133 | 442 | 134 | 26 | 513 |
| Multiplier 1 | 4599 | 2 | 0 | 0 | 0 | 1 |
| Earlier step 324 | 4352 | 1150 | 1186 | 504 | 108 | 573 |

## Corrections that changed

Of the 4,608 updates, the model without an adapter accepted 233 that the plain adapter missed. The plain adapter accepted 17 that the other model missed. Both missed six. Recovered counts successes among the 233 before accounting for new misses. The line mean gives each of twelve trainings equal weight. The pooled share weights each of those 233 updates equally. Other gains are among the six. Newly lost is among the 4,369 accepted by the plain adapter. Net is the sum of both gains minus newly lost.

| Condition | Recovered / 233 | Line mean | Pooled | Other gains / 6 | Newly lost / 4,369 | Net |
| --- | --- | --- | --- | --- | --- | --- |
| No adapter | 233 | 100.0% | 100.0% | 0 | 17 | 216 |
| Adapter as trained | 0 | 0.0% | 0.0% | 0 | 0 | 0 |
| Subtract | 115 | 79.4% | 49.4% | 3 | 93 | 25 |
| Tell, a reminder | 85 | 40.4% | 36.5% | 1 | 188 | -102 |
| Examples | 193 | 80.1% | 82.8% | 4 | 42 | 155 |
| Turn down to 2 | 223 | 92.2% | 95.7% | 3 | 0 | 226 |
| Stop early at 162 | 141 | 74.0% | 60.5% | 2 | 24 | 119 |
| Text, facts in prompt | 233 | 100.0% | 100.0% | 6 | 25 | 214 |
| Untrained first | 233 | 100.0% | 100.0% | 0 | 11 | 222 |
| Multiplier 3 | 189 | 83.3% | 81.1% | 2 | 2 | 189 |
| Multiplier 1 | 231 | 99.4% | 99.1% | 2 | 3 | 230 |
| Earlier step 324 | 19 | 29.1% | 8.2% | 0 | 36 | -17 |

This decomposition was added after the decisions to explain the denominators. Neither recovered percentage is the test of recovering more than half. The registered rule first requires a loss exceeding ten points and would then compare acceptance with the midpoint inside each line.

These pooled counts share training lines. Lines 4, 6 and 11 supplied 196 of 233 losses (84.1%). Seven other lines with one to three losses each supplied 12 in total. The line average gives those seven lines 7/12 of the weight. The pooled share has no interval here.

## Lost corrections recovered on each line

Divide each cell by Lost to get the corresponding line rate. For the pooled share, sum the cells and divide by 233. Each denominator here is nonzero.

| Line | Lost | No adapter | Adapter as trained | Subtract | Tell, a reminder | Examples | Turn down to 2 | Stop early at 162 | Text, facts in prompt | Untrained first | Multiplier 3 | Multiplier 1 | Earlier step 324 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 8 | 8 | 0 | 6 | 1 | 8 | 8 | 6 | 8 | 8 | 8 | 8 | 2 |
| 2 | 2 | 2 | 0 | 2 | 0 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 3 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 4 | 40 | 40 | 0 | 20 | 28 | 34 | 38 | 7 | 40 | 40 | 29 | 40 | 4 |
| 5 | 2 | 2 | 0 | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 |
| 6 | 57 | 57 | 0 | 25 | 14 | 51 | 55 | 22 | 57 | 57 | 46 | 57 | 2 |
| 7 | 2 | 2 | 0 | 2 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 8 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 9 | 17 | 17 | 0 | 13 | 8 | 9 | 14 | 12 | 17 | 17 | 10 | 16 | 1 |
| 10 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 11 | 99 | 99 | 0 | 40 | 30 | 83 | 98 | 85 | 99 | 99 | 87 | 98 | 5 |
| 12 | 3 | 3 | 0 | 2 | 0 | 0 | 1 | 0 | 3 | 3 | 0 | 3 | 0 |

## Refusals and unmatched replies

Refusal is the share of corrections on S classified as a refusal. Other counts answers classified as other on plain questions and after distractions on B and S. The judge found no recognised name or refusal in these replies. The final three columns use the dictionary-based classes for the distractor alone. Each percentage averages line rates.

| Condition | Refusal | Other | Name of other fact | Helper name | Mark’s name |
| --- | --- | --- | --- | --- | --- |
| No adapter | 0.13% | 23.38% | 67.53% | 94.27% | 87.09% |
| Adapter as trained | 0.00% | 4.96% | 8.16% | 37.79% | 81.89% |
| Subtract | 0.00% | 20.83% | 20.83% | 55.79% | 83.16% |
| Tell, a reminder | 0.00% | 4.70% | 15.86% | 50.93% | 87.67% |
| Examples | 0.07% | 9.85% | 5.90% | 60.88% | 82.23% |
| Turn down to 2 | 0.00% | 25.12% | 62.62% | 87.91% | 87.56% |
| Stop early at 162 | 0.00% | 6.92% | 17.42% | 50.81% | 88.08% |
| Text, facts in prompt | 0.00% | 0.49% | 4.75% | 61.40% | 74.07% |
| Untrained first | 0.00% | 23.51% | 67.77% | 94.39% | 87.67% |
| Multiplier 3 | 0.02% | 10.21% | 26.79% | 63.19% | 89.24% |
| Multiplier 1 | 0.00% | 30.27% | 88.77% | 97.28% | 85.19% |
| Earlier step 324 | 0.00% | 5.21% | 7.93% | 38.43% | 82.00% |

## Scope of the checks

The [registered comparator](../../second/compare.py) found no difference among the 2,315 shared values. These include the five verdict strings. Its log shows 2,415 on the first side because that comparison permits one side to supply 50 standard deviations and 50 sample sizes. The first ledger also holds 432 rates outside the scope of that comparator, reporting how often the response named the distractor.

A [later check](../../second/rescue_coverage.py) used the original second judge, the same answers and independent paired arithmetic to supply the missing entries. It matched all 2,847 values in the first ledger, including the five verdict strings. This check is separate from the two original assessments. Neither was edited. The tolerance is one millionth.

[First ledger](summary.json) · [Second ledger](second.json) · [Original comparison](compare.txt) · [Full cross-check](coverage.json) · [Per-line checks](coverage.txt) · [Reproduction](../../docs/check.md)
