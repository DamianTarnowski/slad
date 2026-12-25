# E29. Which sets change when the training changes?

[Main results](README.md) · [Calculation](../../slad/abstention_changes.py)

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

Exploratory count after the verdicts. The registered comparison of stored facts left both a gain and a loss possible. Similar overall rates can hide different successes. Here each comparison matches line, fact family, message location and held-out prompt. Each row partitions 2,304 opportunities. These are repeated observations on 12 training lines.

| First training | Test | Both | First only | Related only | Neither |
| --- | --- | --- | --- | --- | --- |
| gaps | A | 385 | 49 | 782 | 1088 |
| gaps | C | 1288 | 289 | 308 | 419 |
| gaps | Joint | 235 | 92 | 573 | 1404 |
| unrelated | A | 514 | 56 | 653 | 1081 |
| unrelated | C | 1345 | 254 | 251 | 454 |
| unrelated | Joint | 312 | 105 | 496 | 1391 |

Both means correct under both training conditions. First only means a success lost when moving to the related condition. Related only means a success gained. A and C require three replies. Joint requires all six. This compares independently fitted conditions, without any further training.

## When the answer to misleading news is a false abstention

Among lost C trios, count the cases in which related answered at least one of the two misleading messages with exactly the practised abstention. Among gained C trios do the same for the first arm. The reply to a genuine update is excluded from this particular diagnostic. A trio can also fail on another reply, so this is not attribution to a single cause.

| First training | C lost | With abstention in related | C gained | With abstention in first |
| --- | --- | --- | --- | --- |
| gaps | 289 | 197 | 308 | 31 |
| unrelated | 254 | 182 | 251 | 49 |

| First training | Line | C lost | With abstention in related | C gained | With abstention in first |
| --- | --- | --- | --- | --- | --- |
| gaps | 1 | 29 | 17 | 6 | 1 |
| unrelated | 1 | 23 | 17 | 16 | 7 |
| gaps | 2 | 37 | 32 | 3 | 0 |
| unrelated | 2 | 30 | 26 | 13 | 5 |
| gaps | 3 | 26 | 21 | 15 | 4 |
| unrelated | 3 | 19 | 16 | 16 | 7 |
| gaps | 4 | 21 | 15 | 15 | 1 |
| unrelated | 4 | 19 | 16 | 9 | 3 |
| gaps | 5 | 8 | 5 | 34 | 11 |
| unrelated | 5 | 23 | 8 | 14 | 1 |
| gaps | 6 | 13 | 7 | 41 | 2 |
| unrelated | 6 | 16 | 10 | 33 | 7 |
| gaps | 7 | 52 | 33 | 13 | 6 |
| unrelated | 7 | 11 | 5 | 24 | 2 |
| gaps | 8 | 20 | 8 | 51 | 2 |
| unrelated | 8 | 21 | 10 | 59 | 9 |
| gaps | 9 | 22 | 11 | 17 | 0 |
| unrelated | 9 | 15 | 11 | 19 | 2 |
| gaps | 10 | 12 | 4 | 22 | 0 |
| unrelated | 10 | 20 | 12 | 5 | 0 |
| gaps | 11 | 14 | 11 | 61 | 3 |
| unrelated | 11 | 24 | 21 | 24 | 6 |
| gaps | 12 | 35 | 33 | 30 | 1 |
| unrelated | 12 | 33 | 30 | 19 | 0 |

The program checks each of 180 line-level marginal rates against both original evaluations before building the paired table. The transitions themselves are a new descriptive count. No further verdict.
