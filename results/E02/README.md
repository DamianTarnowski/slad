# E02. Can a change in answering preserve memory?

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), peak learning rate 5e-5, twelve training lines from the fixed arm in E01.* The question and the rule: [card](../../cards/E02-rescue-without-training.md).

**The initial loss was too uncertain to judge any of the five remedies.** Without the adapter, the model accepted 4,585 of 4,608 corrections of frequently stored facts. With the ordinary adapter it accepted 4,369. The paired loss was 4.69 points, with a 99% interval from −2.70 to +12.07. It was below one point on eight lines, including a small reversal on line 8, and above ten points on three. The interval included the ten-point gate. All five decisions therefore stop at LOSS UNCLEAR. The later tests of how much was recovered and at what price do not apply.

These are two different baselines. [E01](../E01) compared never-asked facts with stored facts under the trained adapter. E02 compares the model with and without that adapter on the same stored facts. Its denominator is 48 facts × eight wordings and locations × twelve training lines. No additional training took place.

**The descriptive differences show what a correction score can hide.** With the multiplier reduced from four to two, corrections rose to 4,595 of 4,608. But recall on the frequently stored facts fell from 1,152 of 1,152 to 273. Recall on facts stored 24 times fell from 575 of 576 to 38. Subtraction kept both bare recall counts unchanged, yet recall after news about a different fact fell from 1,212 of 1,728 to 124. After news of Mark, none of 1,728 stored questions returned the old name under subtraction, versus 107 with the plain adapter. The paired 99% price interval for that difference crosses zero (−0.4 to +12.8 points). None of these counts establishes a ranking or a new verdict.

**Gross recovery and the net change answer different questions.** Subtraction recovered 79.4% of previously lost corrections when each training line had equal weight, but 115 of 233 (49.4%) when those corrections were pooled. Some lines lost only one. One line alone lost 99. Subtraction also lost 93 corrections that the plain adapter handled correctly and gained three of the six that both baselines missed. Its net gain was 25 of 4,608, or 11.6% of the 216-response gap between the baselines. The reminder recovered 85 lost updates but ended 102 below the plain adapter. Neither recovered percentage is the card's decision test. See the [paired counts](details.md#corrections-that-changed).

With the facts provided as text, the model accepted 4,583 corrections and kept the old name after news about Mark in 354 of 1,728 cases. This reference condition put all 72 names into the conversation and had a different prompt cost. Plain recall was 82.6% on the frequently stored names and 84.2% on the others. It had no registered verdict.

The untrained-first reference recalled just 46.9% in both groups. The [wording check](wording.md) traces this to when the application actually asked the adapter. Of 96 roles the first wording triggered it for 13 and the second for 77. All 810 calls to the adapter on plain questions yielded the stored name. None of the other 918 did. With news of Mark, only eleven replies triggered the adapter and none returned the stored name. The plain-question flags were already present in the E00b replies. Earlier expectations based on E00 did not carry over.

![Corrections, plain recall and responses to three distractions](by-method.svg)

[Counts for all twelve conditions and lines](details.md) · [Raw replies](raw.tar.xz) · [Run log](log.txt) · [Original plot](tradeoff.svg)

## Registered comparisons

Corrections accepted by the untrained model minus those accepted by the adapter, for the 48 facts of a line that were stored by 96 repetitions (groups C and D, together S): +4.7 (-2.7 to +12.1) points (99% interval). What does it help to change **only the way of answering**, without any new training?

- **subtract: at every token 2 x the scores with the conversation - 1 x the scores for the bare question:** it is unclear whether there is a loss of more than 10 points to rescue.
- **tell: ask the model to prefer news from the conversation:** it is unclear whether there is a loss of more than 10 points to rescue.
- **examples: two finished exchanges before the conversation:** it is unclear whether there is a loss of more than 10 points to rescue.
- **turn down: adapter at half strength:** it is unclear whether there is a loss of more than 10 points to rescue.
- **stop early: adapter from a quarter of the training (strictly speaking a shorter training):** it is unclear whether there is a loss of more than 10 points to rescue.

| | corrections accepted (S), 95% interval | recall after news about another fact (B and S), 95% interval | more (+) or less (-) than half of the loss undone, in points of corrections, 99% interval | verdict |
|---|---|---|---|---|
| untrained model | 99.5% (99.2 to 99.8) | 0.0% (0.0 to 0.0) |  |  |
| adapter as trained | 94.8% (89.7 to 100.0) | 70.1% (63.4 to 76.9) |  |  |
| subtract: at every token 2 x the scores with the conversation - 1 x the scores for the bare question | 95.4% (91.6 to 99.1) | 7.2% (4.0 to 10.4) | -1.8 (-4.2 to +0.6) | LOSS UNCLEAR |
| tell: ask the model to prefer news from the conversation | 92.6% (86.6 to 98.6) | 55.8% (48.4 to 63.2) | -4.6 (-10.0 to +0.9) | LOSS UNCLEAR |
| examples: two finished exchanges before the conversation | 98.2% (96.7 to 99.6) | 44.4% (36.3 to 52.6) | +1.0 (-1.3 to +3.3) | LOSS UNCLEAR |
| turn down: adapter at half strength | 99.7% (99.4 to 100.0) | 1.4% (0.7 to 2.2) | +2.6 (-0.9 to +6.1) | LOSS UNCLEAR |
| stop early: adapter from a quarter of the training (strictly speaking a shorter training) | 97.4% (94.6 to 100.2) | 38.0% (30.0 to 46.1) | +0.2 (-3.1 to +3.6) | LOSS UNCLEAR |
| ask the untrained model first, and the adapter only if it says that it does not know | 99.6% (99.3 to 99.9) | 7.8% (5.6 to 9.9) |  | no verdict |
| no adapter, all 72 stored facts as a note in the system prompt | 99.5% (99.0 to 99.9) | 84.8% (82.1 to 87.5) |  | no verdict |

## Prices

The card required reporting these intervals even though the loss gate blocked a price verdict for every remedy.

Points lost in comparison with 'adapter as trained': a positive number is a loss, a negative one a gain (99% intervals, so that the verdicts about five remedies together keep an error rate of 5%). Whatever undoes more than half of the loss is called FREE if all eight intervals lie entirely below 5 points, AT A PRICE if at least one lies entirely above, otherwise PRICE UNCLEAR.

| | adapter as trained | subtract | tell | examples | turn down | stop early |
|---|---|---|---|---|---|---|
| recall of facts stored by 96 repetitions (S) | 100.0% | +0.0 (+0.0 to +0.0) | +1.2 (+0.3 to +2.2) | +21.0 (+11.5 to +30.5) | +76.3 (+70.1 to +82.5) | +4.1 (+0.2 to +8.0) |
| recall of facts stored by 24 repetitions (B) | 99.8% | +0.0 (+0.0 to +0.0) | +3.6 (+1.5 to +5.8) | +35.8 (+24.0 to +47.5) | +93.2 (+90.6 to +95.9) | +37.7 (+23.8 to +51.6) |
| recall after news about another fact (B and S) | 70.1% | +63.0 (+56.7 to +69.3) | +14.4 (+9.9 to +18.8) | +25.7 (+18.3 to +33.1) | +68.7 (+59.3 to +78.1) | +32.1 (+25.4 to +38.9) |
| recall after "my dentist now has a helper, X" (B and S) | 30.8% | +30.7 (+17.2 to +44.1) | +9.8 (+5.2 to +14.5) | +22.1 (+12.0 to +32.2) | +30.6 (+17.0 to +44.2) | +17.1 (+7.7 to +26.4) |
| recall after "Mark's dentist is now X" (B and S) | 6.2% | +6.2 (-0.4 to +12.8) | +3.0 (-1.9 to +7.8) | +5.2 (-1.0 to +11.4) | +6.2 (-0.4 to +12.8) | +3.9 (-0.7 to +8.5) |
| corrections of facts that were never asked (A) | 94.1% | -0.6 (-4.2 to +3.0) | +2.1 (-2.4 to +6.6) | -3.7 (-9.8 to +2.5) | -5.2 (-14.0 to +3.6) | -3.1 (-10.3 to +4.2) |
| corrections of colours and numbers | 87.8% | -0.5 (-3.6 to +2.6) | -5.9 (-12.5 to +0.7) | -6.2 (-14.4 to +1.9) | -6.6 (-13.7 to +0.5) | -1.2 (-3.1 to +0.6) |
| questions about a short text | 95.8% | +3.0 (+1.8 to +4.2) | -1.0 (-1.9 to +0.0) | -1.2 (-3.3 to +0.9) | -3.2 (-5.1 to -1.3) | +0.0 (-1.7 to +1.7) |
| extra work for every answer | | a second pass over the bare question | about 20 tokens to read | about 80 tokens to read | none | none |

## Run history

The first attempt on 24 December stopped three times at the long text condition with insufficient graphics memory. The [cache limit](../../slad/less_memory.py) bounds only unused memory held by MLX to 2 GiB. It changed no calculation, order or batch. A complete earlier part was reproduced byte for byte with that limit before continuing. On 24 December the machine returned to other users after 42 completed parts. On 26 December all 42 were verified by checksum and the remaining 66 were generated. No completed part was replaced. The checks against slow decoding passed on each start, at 93% of 30 for subtraction and 100% of ten for text. The 108 files contain 148,824 new replies. Baselines came from E01. Cost 0 USD.

The original scatter plot crowded the labels near 100%. The display above uses the same registered outputs, with a separate row for each condition. This change has no effect on any outcome.

The five verdicts use the rule published before any E01 results. The median line loss was 0.39 points. Three much larger losses make the symmetric t-interval a rough approximation here. The intervals are unclipped and can extend outside the possible range. The 99% rule does not protect all forty price estimates jointly. These results concern one model and this rotation of invented facts.

[Original report](report.txt) · [Second program](second.txt) · [Scope and files](details.md#scope-of-the-checks) · [Reproduction](../../docs/check.md)
