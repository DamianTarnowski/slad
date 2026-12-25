# E27. How much does allowing a prefix matter?

Exploratory analysis after the [registered results](README.md). Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4. No additional inference, interval or statistical claim.

The original different-family description pairs use the same new name in both conversations. The first answer must be bare. The second can have the correct stored name and a colon before the result. These counts pool 848 eligible pairs per row. The three task columns and distinct facts refer only to bare successes.

| Size | Arm | Primary | Both bare | Letter | Capitals | Sentence | Distinct facts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 619 | 1 | 1 | 0 | 0 | 1 |
| 3B | when | 301 | 20 | 8 | 1 | 11 | 17 |
| 1.5B | match | 300 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | when | 323 | 5 | 5 | 0 | 0 | 5 |

For a sensitivity check, give a pair with two correct bare answers one point, a pair correct only thanks to the prefix allowance a fraction w of a point and every other pair zero. Within each training line the score difference is D(0) + w × (D(1) − D(0)), using the same equal weights over tasks as in the original comparison. The same formula holds for the means. Both endpoints were reconstructed from the raw answers and checked against both evaluations.

| Size | Credit w | Match less when, points | Lines ahead | Tied | Behind |
| --- | --- | --- | --- | --- | --- |
| 3B | 0% | -2.251 | 0 | 3 | 9 |
| 3B | 5% | -0.254 | 6 | 0 | 6 |
| 3B | 10% | +1.743 | 10 | 0 | 2 |
| 3B | 25% | +7.735 | 12 | 0 | 0 |
| 3B | 50% | +17.720 | 12 | 0 | 0 |
| 3B | 100% | +37.691 | 12 | 0 | 0 |
| 1.5B | 0% | -0.627 | 0 | 8 | 4 |
| 1.5B | 5% | -0.729 | 3 | 0 | 9 |
| 1.5B | 10% | -0.831 | 3 | 1 | 8 |
| 1.5B | 25% | -1.137 | 4 | 1 | 7 |
| 1.5B | 50% | -1.647 | 6 | 0 | 6 |
| 1.5B | 100% | -2.667 | 6 | 0 | 6 |

**3B.** The means cross at 5.64% credit.

**1.5B.** The mean difference does not cross zero in this range.

A crossing of observed means is neither a significance threshold nor a suggested scoring rule. Changing credit after generation cannot tell us what would happen if the model were prevented from writing the prefix.

[Program](../../slad/prefix_credit.py) · [Instructions](../../docs/check.md)
