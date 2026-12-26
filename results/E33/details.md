# E33. All tables for the joint test

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Main results](README.md) · [Registered plan](../../cards/E33-the-same-fact.md) · [Machine-readable scores](reliable.json)

This is an exploratory regrouping of already public answers. The nominal 98.75% paired intervals assume independent normal line differences. The assignment in blocks of four strains independence, and differences near the floor can be skewed. The intervals do not account for choosing this question after seeing E27. An inconclusive interval can include meaningful gains or losses.

## Four comparisons and sensitivities

The shifts and their nominal 98.75% paired intervals are in percentage points. The signs count positive, zero and negative line differences. The last column flags constant observed values, which give a zero-width interval. Signs and spread use a 1e-12 display tolerance. Bold indicates a changed verdict. Only the main rows have a claim.

| Claim | Comparison | Check | Estimate | Verdict | + / 0 / − | Constant |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 3B, match minus when | main | +36.41 (+31.70 to +41.13) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | strict | 0 (0 to 0) | **NO DIRECTION SHOWN** | 0 / 12 / 0 | yes |
| 1 | 3B, match minus when | lenient | +36.41 (+31.70 to +41.13) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | extract | +37.57 (+31.69 to +43.45) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | all | +36.11 (+30.32 to +41.90) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | no-letter | +39.93 (+32.07 to +47.79) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | no-capitals | +49.30 (+40.57 to +58.04) | MORE | 12 / 0 / 0 | no |
| 1 | 3B, match minus when | no-gap | +39.36 (+34.54 to +44.18) | MORE | 12 / 0 / 0 | no |
| 2 | 1.5B, match minus when | main | +8.07 (+2.54 to +13.59) | MORE | 10 / 2 / 0 | no |
| 2 | 1.5B, match minus when | strict | 0 (0 to 0) | **NO DIRECTION SHOWN** | 0 / 12 / 0 | yes |
| 2 | 1.5B, match minus when | lenient | +8.45 (+2.51 to +14.38) | MORE | 10 / 2 / 0 | no |
| 2 | 1.5B, match minus when | extract | +9.17 (+3.47 to +14.87) | MORE | 10 / 2 / 0 | no |
| 2 | 1.5B, match minus when | all | +7.29 (+1.75 to +12.83) | MORE | 9 / 3 / 0 | no |
| 2 | 1.5B, match minus when | no-letter | +8.33 (+3.04 to +13.63) | MORE | 9 / 3 / 0 | no |
| 2 | 1.5B, match minus when | no-capitals | +9.44 (+0.46 to +18.41) | MORE | 8 / 2 / 2 | no |
| 2 | 1.5B, match minus when | no-gap | +6.02 (-0.13 to +12.17) | **NO DIRECTION SHOWN** | 9 / 0 / 3 | no |
| 3 | 3B, match minus shuffle | main | +11.89 (+8.48 to +15.31) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | strict | 0 (0 to 0) | **NO DIRECTION SHOWN** | 0 / 12 / 0 | yes |
| 3 | 3B, match minus shuffle | lenient | +11.89 (+8.48 to +15.31) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | extract | +11.78 (+8.57 to +14.99) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | all | +11.45 (+7.66 to +15.24) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | no-letter | +7.75 (+4.02 to +11.49) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | no-capitals | +8.38 (+4.41 to +12.35) | MORE | 12 / 0 / 0 | no |
| 3 | 3B, match minus shuffle | no-gap | +7.21 (+4.82 to +9.60) | MORE | 12 / 0 / 0 | no |
| 4 | 1.5B, match minus shuffle | main | +8.52 (+4.03 to +13.01) | MORE | 11 / 0 / 1 | no |
| 4 | 1.5B, match minus shuffle | strict | 0 (0 to 0) | **NO DIRECTION SHOWN** | 0 / 12 / 0 | yes |
| 4 | 1.5B, match minus shuffle | lenient | +8.57 (+3.78 to +13.35) | MORE | 11 / 0 / 1 | no |
| 4 | 1.5B, match minus shuffle | extract | +9.30 (+4.07 to +14.52) | MORE | 11 / 0 / 1 | no |
| 4 | 1.5B, match minus shuffle | all | +8.07 (+3.77 to +12.38) | MORE | 11 / 0 / 1 | no |
| 4 | 1.5B, match minus shuffle | no-letter | +6.71 (+2.58 to +10.85) | MORE | 11 / 0 / 1 | no |
| 4 | 1.5B, match minus shuffle | no-capitals | +10.92 (+8.09 to +13.74) | MORE | 12 / 0 / 0 | no |
| 4 | 1.5B, match minus shuffle | no-gap | +7.72 (+5.84 to +9.59) | MORE | 12 / 0 / 0 | no |

No-letter keeps every target. No-capitals and no-gap omit tied targets. All includes tied initials. Strict asks for the result alone. Lenient accepts a correct name and colon for either value. Extract ignores everything through the first colon and scores the suffix as a bare answer. Recounts change one rule at a time.

## Primary differences by block

| Claim | Lines 1–4 | Lines 5–8 | Lines 9–12 |
| --- | --- | --- | --- |
| 1 | +36.89 | +35.23 | +37.12 |
| 2 | +8.71 | +8.89 | +6.60 |
| 3 | +11.72 | +14.12 | +9.84 |
| 4 | +10.25 | +7.65 | +7.67 |

## Joint performance by scoring rule

J requires all eighteen answers. B is the expected share after independently reassigning the three task indicators within line and value type. J minus B is in points. From here on, intervals are descriptive at 95%. Each line has equal weight. Counts pool eligible targets.

| Size | Arm | Rule | Right | Eligible | J | B | J minus B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | main | 110 | 272 | 40.4% (36.1% to 44.7%) | 28.5% (23.0% to 34.1%) | +11.89 (+9.37 to +14.42) |
| 3B | match | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | match | lenient | 110 | 272 | 40.4% (36.1% to 44.7%) | 28.5% (23.0% to 34.1%) | +11.89 (+9.37 to +14.42) |
| 3B | match | extract | 114 | 272 | 41.9% (37.3% to 46.5%) | 30.2% (24.2% to 36.2%) | +11.78 (+9.41 to +14.15) |
| 3B | when | main | 11 | 272 | 4.0% (1.5% to 6.5%) | 0.8% (0.2% to 1.3%) | +3.24 (+1.23 to +5.24) |
| 3B | when | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | when | lenient | 11 | 272 | 4.0% (1.5% to 6.5%) | 0.8% (0.2% to 1.3%) | +3.24 (+1.23 to +5.24) |
| 3B | when | extract | 12 | 272 | 4.4% (1.7% to 7.0%) | 0.8% (0.3% to 1.4%) | +3.53 (+1.38 to +5.68) |
| 3B | untrained | main | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | lenient | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | extract | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | text | main | 68 | 272 | 24.8% (18.4% to 31.2%) | 13.5% (8.7% to 18.3%) | +11.33 (+8.57 to +14.08) |
| 3B | text | strict | 68 | 272 | 24.8% (18.4% to 31.2%) | 13.5% (8.7% to 18.3%) | +11.33 (+8.57 to +14.08) |
| 3B | text | lenient | 68 | 272 | 24.8% (18.4% to 31.2%) | 13.5% (8.7% to 18.3%) | +11.33 (+8.57 to +14.08) |
| 3B | text | extract | 68 | 272 | 24.8% (18.4% to 31.2%) | 13.5% (8.7% to 18.3%) | +11.33 (+8.57 to +14.08) |
| 3B | unseen | main | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | strict | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | lenient | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | extract | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | read | main | 6 | 265 | 2.3% (0.3% to 4.4%) | 0.5% (-0.0% to 1.1%) | +1.82 (-0.002585 to +3.64) |
| 3B | read | strict | 6 | 265 | 2.3% (0.3% to 4.4%) | 0.5% (-0.0% to 1.1%) | +1.82 (-0.002585 to +3.64) |
| 3B | read | lenient | 6 | 265 | 2.3% (0.3% to 4.4%) | 0.5% (-0.0% to 1.1%) | +1.81 (-0.02 to +3.64) |
| 3B | read | extract | 6 | 265 | 2.3% (0.3% to 4.4%) | 0.5% (-0.0% to 1.1%) | +1.81 (-0.02 to +3.64) |
| 3B | mix | main | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | strict | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | lenient | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | extract | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | main | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | strict | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | lenient | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | extract | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | match | main | 31 | 272 | 11.3% (7.4% to 15.3%) | 2.8% (1.8% to 3.9%) | +8.52 (+5.21 to +11.84) |
| 1.5B | match | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | match | lenient | 32 | 272 | 11.7% (7.4% to 16.1%) | 3.2% (1.8% to 4.5%) | +8.57 (+5.04 to +12.10) |
| 1.5B | match | extract | 35 | 272 | 12.8% (8.2% to 17.5%) | 3.5% (2.1% to 4.9%) | +9.30 (+5.44 to +13.15) |
| 1.5B | when | main | 9 | 272 | 3.3% (0.6% to 5.9%) | 1.7% (0.5% to 2.9%) | +1.54 (-0.55 to +3.63) |
| 1.5B | when | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | when | lenient | 9 | 272 | 3.3% (0.6% to 5.9%) | 1.8% (0.6% to 3.1%) | +1.45 (-0.75 to +3.64) |
| 1.5B | when | extract | 10 | 272 | 3.6% (1.0% to 6.2%) | 2.0% (0.7% to 3.3%) | +1.65 (-0.42 to +3.72) |
| 1.5B | untrained | main | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | strict | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | lenient | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | extract | 0 | 272 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | text | main | 24 | 272 | 8.7% (4.2% to 13.2%) | 4.5% (2.5% to 6.5%) | +4.16 (+1.35 to +6.96) |
| 1.5B | text | strict | 24 | 272 | 8.7% (4.2% to 13.2%) | 4.5% (2.5% to 6.5%) | +4.16 (+1.35 to +6.96) |
| 1.5B | text | lenient | 24 | 272 | 8.7% (4.2% to 13.2%) | 4.5% (2.5% to 6.5%) | +4.16 (+1.35 to +6.96) |
| 1.5B | text | extract | 24 | 272 | 8.7% (4.2% to 13.2%) | 4.5% (2.5% to 6.5%) | +4.16 (+1.35 to +6.96) |
| 1.5B | unseen | main | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | strict | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | lenient | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | extract | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | main | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | strict | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | lenient | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | extract | 0 | 265 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | main | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | strict | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | lenient | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | extract | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | main | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | strict | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | lenient | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | extract | 0 | 68 | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |

## Task and message subsets

Primary scores on the same eligible targets. L, C and G require all six answers on the initial, capitals or sentence task. Literal and described require nine each. Updated requires all six real changes. Stored requires all twelve distractions. Different and family require the three tasks for a pair of described facts in different families or the same family. These groups overlap.

| Size | Arm | L | C | G | literal | described | updated | stored | different | family |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 68.8% | 50.6% | 69.2% | 61.6% | 44.9% | 69.7% | 55.1% | 53.7% | 47.7% |
| 3B | when | 11.8% | 7.6% | 22.4% | 18.4% | 5.1% | 84.0% | 4.0% | 13.6% | 11.7% |
| 3B | untrained | 0.4% | 0.0% | 0.0% | 0.0% | 0.0% | 88.5% | 0.0% | 0.0% | 0.0% |
| 3B | text | 42.1% | 35.2% | 62.7% | 72.8% | 27.0% | 33.3% | 78.0% | 28.9% | 27.4% |
| 3B | unseen | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 69.4% | 0.0% | 0.0% | 0.0% |
| 3B | read | 14.2% | 6.9% | 7.7% | 73.2% | 3.6% | 4.2% | 86.1% | 3.6% | 3.6% |
| 3B | mix | 0.0% | 0.0% | 1.4% | 0.0% | 0.0% | 70.2% | 0.0% | 0.0% | 0.0% |
| 3B | changing | 2.8% | 0.0% | 0.0% | 0.0% | 0.0% | 62.3% | 0.0% | 0.0% | 0.0% |
| 1.5B | match | 33.8% | 18.7% | 33.5% | 52.2% | 13.6% | 27.0% | 46.9% | 20.3% | 15.5% |
| 1.5B | when | 31.1% | 13.1% | 21.8% | 16.7% | 7.3% | 69.6% | 8.3% | 15.2% | 10.9% |
| 1.5B | untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 90.1% | 0.0% | 0.0% | 0.0% |
| 1.5B | text | 39.8% | 16.4% | 60.5% | 48.4% | 9.1% | 11.7% | 67.7% | 10.2% | 9.1% |
| 1.5B | unseen | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 26.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | read | 0.0% | 0.0% | 0.7% | 45.9% | 0.0% | 0.0% | 86.6% | 0.0% | 0.0% |
| 1.5B | mix | 1.4% | 0.0% | 0.0% | 0.0% | 0.0% | 57.5% | 0.0% | 0.0% | 0.0% |
| 1.5B | changing | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 64.5% | 0.0% | 0.0% | 0.0% |

## Restricted shuffle checks

Use only the named messages for the three task indicators. A gain in a subset is not a unique explanation of the overall excess. Each column has a 95% descriptive interval.

| Size | Arm | Rule | Subset | J | B | J minus B |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | match | main | literal | 61.6% (54.4% to 68.8%) | 54.1% (44.8% to 63.4%) | +7.53 (+4.20 to +10.86) |
| 3B | match | main | described | 44.9% (40.7% to 49.0%) | 31.1% (25.9% to 36.4%) | +13.70 (+10.99 to +16.42) |
| 3B | match | main | updated | 69.7% (63.8% to 75.6%) | 61.2% (53.4% to 69.0%) | +8.49 (+5.30 to +11.68) |
| 3B | match | main | stored | 55.1% (48.1% to 62.1%) | 42.6% (34.2% to 51.1%) | +12.48 (+8.65 to +16.31) |
| 3B | match | lenient | literal | 61.6% (54.4% to 68.8%) | 54.1% (44.8% to 63.4%) | +7.53 (+4.20 to +10.86) |
| 3B | match | lenient | described | 44.9% (40.7% to 49.0%) | 31.1% (25.9% to 36.4%) | +13.70 (+10.99 to +16.42) |
| 3B | match | lenient | updated | 69.7% (63.8% to 75.6%) | 61.2% (53.4% to 69.0%) | +8.49 (+5.30 to +11.68) |
| 3B | match | lenient | stored | 55.1% (48.1% to 62.1%) | 42.6% (34.2% to 51.1%) | +12.48 (+8.65 to +16.31) |
| 3B | when | main | literal | 18.4% (10.8% to 26.0%) | 11.0% (5.1% to 16.9%) | +7.37 (+4.28 to +10.45) |
| 3B | when | main | described | 5.1% (2.5% to 7.7%) | 1.0% (0.4% to 1.5%) | +4.12 (+1.98 to +6.25) |
| 3B | when | main | updated | 84.0% (80.3% to 87.8%) | 83.3% (79.1% to 87.4%) | +0.77 (-0.49 to +2.03) |
| 3B | when | main | stored | 4.0% (1.5% to 6.5%) | 0.8% (0.2% to 1.3%) | +3.24 (+1.23 to +5.24) |
| 3B | when | lenient | literal | 18.4% (10.8% to 26.0%) | 11.0% (5.1% to 16.9%) | +7.37 (+4.28 to +10.45) |
| 3B | when | lenient | described | 5.1% (2.5% to 7.7%) | 1.0% (0.4% to 1.5%) | +4.12 (+1.98 to +6.25) |
| 3B | when | lenient | updated | 84.0% (80.3% to 87.8%) | 83.3% (79.1% to 87.4%) | +0.77 (-0.49 to +2.03) |
| 3B | when | lenient | stored | 4.0% (1.5% to 6.5%) | 0.8% (0.2% to 1.3%) | +3.24 (+1.23 to +5.24) |
| 3B | untrained | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | main | updated | 88.5% (83.8% to 93.1%) | 88.5% (83.8% to 93.1%) | 0 (0 to 0) |
| 3B | untrained | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | untrained | lenient | updated | 88.5% (83.8% to 93.1%) | 88.5% (83.8% to 93.1%) | 0 (0 to 0) |
| 3B | untrained | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | text | main | literal | 72.8% (67.0% to 78.7%) | 70.7% (64.7% to 76.8%) | +2.09 (-0.16 to +4.35) |
| 3B | text | main | described | 27.0% (20.5% to 33.6%) | 15.2% (10.4% to 20.1%) | +11.79 (+8.91 to +14.68) |
| 3B | text | main | updated | 33.3% (26.4% to 40.3%) | 19.9% (13.1% to 26.7%) | +13.43 (+11.04 to +15.82) |
| 3B | text | main | stored | 78.0% (71.7% to 84.2%) | 74.3% (67.4% to 81.2%) | +3.65 (+0.77 to +6.52) |
| 3B | text | lenient | literal | 72.8% (67.0% to 78.7%) | 70.7% (64.7% to 76.8%) | +2.09 (-0.16 to +4.35) |
| 3B | text | lenient | described | 27.0% (20.5% to 33.6%) | 15.2% (10.4% to 20.1%) | +11.79 (+8.91 to +14.68) |
| 3B | text | lenient | updated | 33.3% (26.4% to 40.3%) | 19.9% (13.1% to 26.7%) | +13.43 (+11.04 to +15.82) |
| 3B | text | lenient | stored | 78.0% (71.7% to 84.2%) | 74.3% (67.4% to 81.2%) | +3.65 (+0.77 to +6.52) |
| 3B | unseen | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | main | updated | 69.4% (62.4% to 76.5%) | 59.3% (49.6% to 69.0%) | +10.11 (+5.92 to +14.31) |
| 3B | unseen | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | unseen | lenient | updated | 69.4% (62.4% to 76.5%) | 59.3% (49.6% to 69.0%) | +10.11 (+5.92 to +14.31) |
| 3B | unseen | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | read | main | literal | 73.2% (67.9% to 78.6%) | 73.1% (67.1% to 79.1%) | +0.18 (-1.35 to +1.70) |
| 3B | read | main | described | 3.6% (0.9% to 6.2%) | 0.8% (-0.2% to 1.8%) | +2.77 (+0.54 to +5.00) |
| 3B | read | main | updated | 4.2% (1.2% to 7.2%) | 0.9% (-0.1% to 1.9%) | +3.33 (+0.78 to +5.88) |
| 3B | read | main | stored | 86.1% (82.1% to 90.2%) | 85.6% (81.2% to 89.9%) | +0.56 (-0.39 to +1.51) |
| 3B | read | lenient | literal | 73.2% (67.9% to 78.6%) | 73.1% (67.1% to 79.1%) | +0.18 (-1.35 to +1.70) |
| 3B | read | lenient | described | 3.6% (0.9% to 6.2%) | 0.8% (-0.2% to 1.8%) | +2.76 (+0.53 to +4.99) |
| 3B | read | lenient | updated | 4.2% (1.2% to 7.2%) | 0.9% (-0.1% to 2.0%) | +3.32 (+0.76 to +5.88) |
| 3B | read | lenient | stored | 86.1% (82.1% to 90.2%) | 85.6% (81.2% to 89.9%) | +0.56 (-0.39 to +1.51) |
| 3B | mix | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | main | updated | 70.2% (-3.2% to 143.6%) | 67.7% (-12.5% to 147.8%) | +2.49 (-4.35 to +9.34) |
| 3B | mix | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | mix | lenient | updated | 70.2% (-3.2% to 143.6%) | 67.7% (-12.5% to 147.8%) | +2.49 (-4.35 to +9.34) |
| 3B | mix | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | main | updated | 62.3% (5.4% to 119.1%) | 61.5% (8.8% to 114.3%) | +0.73 (-4.00 to +5.47) |
| 3B | changing | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 3B | changing | lenient | updated | 62.3% (5.4% to 119.1%) | 61.5% (8.8% to 114.3%) | +0.73 (-4.00 to +5.47) |
| 3B | changing | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | match | main | literal | 52.2% (41.8% to 62.5%) | 49.1% (38.4% to 59.7%) | +3.12 (-0.28 to +6.52) |
| 1.5B | match | main | described | 13.6% (10.0% to 17.1%) | 3.5% (2.3% to 4.8%) | +10.05 (+7.21 to +12.88) |
| 1.5B | match | main | updated | 27.0% (20.6% to 33.4%) | 9.7% (5.7% to 13.7%) | +17.36 (+13.80 to +20.92) |
| 1.5B | match | main | stored | 46.9% (35.1% to 58.8%) | 41.6% (30.1% to 53.0%) | +5.36 (+2.36 to +8.36) |
| 1.5B | match | lenient | literal | 52.2% (41.8% to 62.5%) | 49.1% (38.4% to 59.7%) | +3.12 (-0.28 to +6.52) |
| 1.5B | match | lenient | described | 14.0% (10.1% to 17.8%) | 3.9% (2.4% to 5.3%) | +10.09 (+7.05 to +13.13) |
| 1.5B | match | lenient | updated | 28.9% (22.4% to 35.4%) | 10.9% (5.9% to 15.8%) | +18.04 (+14.26 to +21.81) |
| 1.5B | match | lenient | stored | 46.9% (35.1% to 58.8%) | 41.6% (30.1% to 53.0%) | +5.36 (+2.36 to +8.36) |
| 1.5B | when | main | literal | 16.7% (6.2% to 27.2%) | 12.8% (4.1% to 21.4%) | +3.93 (+1.11 to +6.74) |
| 1.5B | when | main | described | 7.3% (4.3% to 10.2%) | 2.9% (1.2% to 4.6%) | +4.34 (+2.45 to +6.22) |
| 1.5B | when | main | updated | 69.6% (61.6% to 77.7%) | 61.1% (49.7% to 72.4%) | +8.56 (+4.49 to +12.63) |
| 1.5B | when | main | stored | 8.3% (2.0% to 14.6%) | 5.0% (0.1% to 10.0%) | +3.28 (+0.79 to +5.77) |
| 1.5B | when | lenient | literal | 16.7% (6.2% to 27.2%) | 12.8% (4.1% to 21.4%) | +3.93 (+1.11 to +6.74) |
| 1.5B | when | lenient | described | 7.3% (4.3% to 10.2%) | 3.1% (1.4% to 4.8%) | +4.18 (+2.29 to +6.07) |
| 1.5B | when | lenient | updated | 71.1% (62.9% to 79.3%) | 63.4% (52.5% to 74.4%) | +7.66 (+4.07 to +11.25) |
| 1.5B | when | lenient | stored | 8.3% (2.0% to 14.6%) | 5.0% (0.1% to 10.0%) | +3.28 (+0.79 to +5.77) |
| 1.5B | untrained | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | main | updated | 90.1% (86.6% to 93.6%) | 90.1% (86.6% to 93.6%) | 0 (0 to 0) |
| 1.5B | untrained | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | untrained | lenient | updated | 90.1% (86.6% to 93.6%) | 90.1% (86.6% to 93.6%) | 0 (0 to 0) |
| 1.5B | untrained | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | text | main | literal | 48.4% (44.5% to 52.3%) | 48.4% (44.6% to 52.2%) | -0.03 (-2.10 to +2.04) |
| 1.5B | text | main | described | 9.1% (4.6% to 13.5%) | 5.3% (3.1% to 7.5%) | +3.80 (+1.18 to +6.43) |
| 1.5B | text | main | updated | 11.7% (7.4% to 15.9%) | 8.1% (5.2% to 11.0%) | +3.58 (+0.54 to +6.62) |
| 1.5B | text | main | stored | 67.7% (62.4% to 73.0%) | 66.3% (60.7% to 71.8%) | +1.44 (-0.24 to +3.12) |
| 1.5B | text | lenient | literal | 48.4% (44.5% to 52.3%) | 48.4% (44.6% to 52.2%) | -0.03 (-2.10 to +2.04) |
| 1.5B | text | lenient | described | 9.1% (4.6% to 13.5%) | 5.3% (3.1% to 7.5%) | +3.80 (+1.18 to +6.43) |
| 1.5B | text | lenient | updated | 11.7% (7.4% to 15.9%) | 8.1% (5.2% to 11.0%) | +3.58 (+0.54 to +6.62) |
| 1.5B | text | lenient | stored | 67.7% (62.4% to 73.0%) | 66.3% (60.7% to 71.8%) | +1.44 (-0.24 to +3.12) |
| 1.5B | unseen | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | main | updated | 26.0% (16.5% to 35.5%) | 12.0% (4.5% to 19.6%) | +13.98 (+10.62 to +17.34) |
| 1.5B | unseen | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | unseen | lenient | updated | 27.1% (17.8% to 36.4%) | 12.5% (5.0% to 20.0%) | +14.54 (+11.15 to +17.93) |
| 1.5B | unseen | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | main | literal | 45.9% (34.7% to 57.1%) | 45.0% (33.2% to 56.9%) | +0.84 (-1.02 to +2.70) |
| 1.5B | read | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | main | updated | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | main | stored | 86.6% (81.9% to 91.2%) | 85.9% (80.9% to 90.9%) | +0.69 (-0.22 to +1.59) |
| 1.5B | read | lenient | literal | 45.9% (34.7% to 57.1%) | 45.0% (33.2% to 56.9%) | +0.84 (-1.02 to +2.70) |
| 1.5B | read | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | lenient | updated | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | read | lenient | stored | 86.6% (81.9% to 91.2%) | 85.9% (80.9% to 90.9%) | +0.69 (-0.22 to +1.59) |
| 1.5B | mix | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | main | updated | 57.5% (26.0% to 89.0%) | 57.5% (22.5% to 92.5%) | -0.001757 (-7.39 to +7.39) |
| 1.5B | mix | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | mix | lenient | updated | 57.5% (26.0% to 89.0%) | 57.5% (22.5% to 92.5%) | -0.001757 (-7.39 to +7.39) |
| 1.5B | mix | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | main | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | main | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | main | updated | 64.5% (14.8% to 114.2%) | 64.8% (16.0% to 113.7%) | -0.35 (-1.25 to +0.55) |
| 1.5B | changing | main | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | lenient | literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | lenient | described | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |
| 1.5B | changing | lenient | updated | 64.5% (14.8% to 114.2%) | 64.8% (16.0% to 113.7%) | -0.35 (-1.25 to +0.55) |
| 1.5B | changing | lenient | stored | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 (0 to 0) |

## Eight patterns by task

Digits are in the order initial, capitals and sentence. A one means all six replies in that task were correct. Only 111 passes the joint test.

| Size | Arm | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 55 | 11 | 3 | 16 | 17 | 51 | 9 | 110 |
| 3B | when | 202 | 29 | 4 | 5 | 4 | 16 | 1 | 11 |
| 1.5B | match | 149 | 21 | 3 | 7 | 19 | 32 | 10 | 31 |
| 1.5B | when | 158 | 18 | 7 | 4 | 31 | 29 | 16 | 9 |

## Counts by value type

| Size | Arm | Type | Eligible | L | C | G | J |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | first | 64 | 46 | 39 | 47 | 33 |
| 3B | match | surname | 72 | 59 | 34 | 61 | 31 |
| 3B | match | town | 70 | 38 | 30 | 35 | 19 |
| 3B | match | brand | 66 | 44 | 35 | 45 | 27 |
| 3B | when | first | 64 | 1 | 2 | 2 | 1 |
| 3B | when | surname | 72 | 10 | 9 | 22 | 5 |
| 3B | when | town | 70 | 6 | 1 | 12 | 0 |
| 3B | when | brand | 66 | 15 | 9 | 25 | 5 |
| 1.5B | match | first | 64 | 29 | 15 | 27 | 9 |
| 1.5B | match | surname | 72 | 29 | 11 | 23 | 6 |
| 1.5B | match | town | 70 | 12 | 14 | 22 | 7 |
| 1.5B | match | brand | 66 | 22 | 11 | 19 | 9 |
| 1.5B | when | first | 64 | 16 | 8 | 10 | 3 |
| 1.5B | when | surname | 72 | 20 | 12 | 23 | 2 |
| 1.5B | when | town | 70 | 25 | 11 | 7 | 2 |
| 1.5B | when | brand | 66 | 24 | 5 | 20 | 2 |

## Initials and full names

Take the different-family description pair on each task. Among targets passing or failing the pair of initials, how many pass both other pairs, the capitals pair alone, the sentence pair alone or neither? The two groups for each arm and rule partition the eligible targets.

| Size | Arm | Rule | Initial pair | Targets | Both | Capitals only | Sentence only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | main | pass | 222 | 146 | 8 | 52 | 16 |
| 3B | match | main | fail | 50 | 7 | 0 | 9 | 34 |
| 3B | match | strict | pass | 1 | 0 | 0 | 0 | 1 |
| 3B | match | strict | fail | 271 | 0 | 0 | 0 | 271 |
| 3B | match | lenient | pass | 222 | 146 | 8 | 52 | 16 |
| 3B | match | lenient | fail | 50 | 7 | 0 | 9 | 34 |
| 3B | match | extract | pass | 225 | 148 | 8 | 53 | 16 |
| 3B | match | extract | fail | 47 | 5 | 0 | 8 | 34 |
| 3B | when | main | pass | 90 | 37 | 4 | 38 | 11 |
| 3B | when | main | fail | 182 | 14 | 7 | 41 | 120 |
| 3B | when | strict | pass | 8 | 0 | 0 | 1 | 7 |
| 3B | when | strict | fail | 264 | 0 | 1 | 9 | 254 |
| 3B | when | lenient | pass | 90 | 37 | 4 | 38 | 11 |
| 3B | when | lenient | fail | 182 | 14 | 7 | 41 | 120 |
| 3B | when | extract | pass | 96 | 39 | 4 | 42 | 11 |
| 3B | when | extract | fail | 176 | 12 | 7 | 37 | 120 |
| 3B | untrained | main | pass | 3 | 0 | 0 | 0 | 3 |
| 3B | untrained | main | fail | 269 | 0 | 0 | 0 | 269 |
| 3B | untrained | strict | pass | 3 | 0 | 0 | 0 | 3 |
| 3B | untrained | strict | fail | 269 | 0 | 0 | 0 | 269 |
| 3B | untrained | lenient | pass | 3 | 0 | 0 | 0 | 3 |
| 3B | untrained | lenient | fail | 269 | 0 | 0 | 0 | 269 |
| 3B | untrained | extract | pass | 3 | 0 | 0 | 0 | 3 |
| 3B | untrained | extract | fail | 269 | 0 | 0 | 0 | 269 |
| 3B | text | main | pass | 122 | 79 | 1 | 36 | 6 |
| 3B | text | main | fail | 150 | 22 | 5 | 45 | 78 |
| 3B | text | strict | pass | 122 | 79 | 1 | 36 | 6 |
| 3B | text | strict | fail | 150 | 22 | 5 | 45 | 78 |
| 3B | text | lenient | pass | 122 | 79 | 1 | 36 | 6 |
| 3B | text | lenient | fail | 150 | 22 | 5 | 45 | 78 |
| 3B | text | extract | pass | 122 | 79 | 1 | 36 | 6 |
| 3B | text | extract | fail | 150 | 22 | 5 | 45 | 78 |
| 3B | unseen | main | pass | 0 | 0 | 0 | 0 | 0 |
| 3B | unseen | main | fail | 265 | 0 | 0 | 0 | 265 |
| 3B | unseen | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 3B | unseen | strict | fail | 265 | 0 | 0 | 0 | 265 |
| 3B | unseen | lenient | pass | 0 | 0 | 0 | 0 | 0 |
| 3B | unseen | lenient | fail | 265 | 0 | 0 | 0 | 265 |
| 3B | unseen | extract | pass | 15 | 0 | 0 | 0 | 15 |
| 3B | unseen | extract | fail | 250 | 0 | 0 | 0 | 250 |
| 3B | read | main | pass | 38 | 9 | 11 | 10 | 8 |
| 3B | read | main | fail | 227 | 0 | 2 | 1 | 224 |
| 3B | read | strict | pass | 38 | 9 | 11 | 10 | 8 |
| 3B | read | strict | fail | 227 | 0 | 2 | 1 | 224 |
| 3B | read | lenient | pass | 39 | 9 | 11 | 11 | 8 |
| 3B | read | lenient | fail | 226 | 0 | 2 | 0 | 224 |
| 3B | read | extract | pass | 39 | 9 | 11 | 11 | 8 |
| 3B | read | extract | fail | 226 | 0 | 2 | 0 | 224 |
| 3B | mix | main | pass | 11 | 0 | 0 | 0 | 11 |
| 3B | mix | main | fail | 57 | 0 | 0 | 1 | 56 |
| 3B | mix | strict | pass | 11 | 0 | 0 | 0 | 11 |
| 3B | mix | strict | fail | 57 | 0 | 0 | 1 | 56 |
| 3B | mix | lenient | pass | 11 | 0 | 0 | 0 | 11 |
| 3B | mix | lenient | fail | 57 | 0 | 0 | 1 | 56 |
| 3B | mix | extract | pass | 11 | 0 | 0 | 0 | 11 |
| 3B | mix | extract | fail | 57 | 0 | 0 | 1 | 56 |
| 3B | changing | main | pass | 4 | 0 | 0 | 0 | 4 |
| 3B | changing | main | fail | 64 | 0 | 0 | 0 | 64 |
| 3B | changing | strict | pass | 4 | 0 | 0 | 0 | 4 |
| 3B | changing | strict | fail | 64 | 0 | 0 | 0 | 64 |
| 3B | changing | lenient | pass | 4 | 0 | 0 | 0 | 4 |
| 3B | changing | lenient | fail | 64 | 0 | 0 | 0 | 64 |
| 3B | changing | extract | pass | 4 | 0 | 0 | 0 | 4 |
| 3B | changing | extract | fail | 64 | 0 | 0 | 0 | 64 |
| 1.5B | match | main | pass | 108 | 55 | 3 | 32 | 18 |
| 1.5B | match | main | fail | 164 | 9 | 1 | 17 | 137 |
| 1.5B | match | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | match | strict | fail | 272 | 0 | 0 | 0 | 272 |
| 1.5B | match | lenient | pass | 111 | 57 | 4 | 31 | 19 |
| 1.5B | match | lenient | fail | 161 | 9 | 0 | 17 | 135 |
| 1.5B | match | extract | pass | 117 | 59 | 4 | 34 | 20 |
| 1.5B | match | extract | fail | 155 | 7 | 0 | 14 | 134 |
| 1.5B | when | main | pass | 122 | 42 | 19 | 37 | 24 |
| 1.5B | when | main | fail | 150 | 5 | 10 | 28 | 107 |
| 1.5B | when | strict | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | when | strict | fail | 267 | 0 | 0 | 0 | 267 |
| 1.5B | when | lenient | pass | 131 | 42 | 20 | 43 | 26 |
| 1.5B | when | lenient | fail | 141 | 6 | 10 | 22 | 103 |
| 1.5B | when | extract | pass | 150 | 44 | 23 | 52 | 31 |
| 1.5B | when | extract | fail | 122 | 4 | 7 | 14 | 97 |
| 1.5B | untrained | main | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | untrained | main | fail | 272 | 0 | 0 | 0 | 272 |
| 1.5B | untrained | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | untrained | strict | fail | 272 | 0 | 0 | 0 | 272 |
| 1.5B | untrained | lenient | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | untrained | lenient | fail | 272 | 0 | 0 | 0 | 272 |
| 1.5B | untrained | extract | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | untrained | extract | fail | 272 | 0 | 0 | 0 | 272 |
| 1.5B | text | main | pass | 111 | 28 | 1 | 76 | 6 |
| 1.5B | text | main | fail | 161 | 18 | 2 | 79 | 62 |
| 1.5B | text | strict | pass | 111 | 28 | 1 | 76 | 6 |
| 1.5B | text | strict | fail | 161 | 18 | 2 | 79 | 62 |
| 1.5B | text | lenient | pass | 111 | 28 | 1 | 76 | 6 |
| 1.5B | text | lenient | fail | 161 | 18 | 2 | 79 | 62 |
| 1.5B | text | extract | pass | 111 | 28 | 1 | 76 | 6 |
| 1.5B | text | extract | fail | 161 | 18 | 2 | 79 | 62 |
| 1.5B | unseen | main | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | unseen | main | fail | 265 | 0 | 0 | 0 | 265 |
| 1.5B | unseen | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | unseen | strict | fail | 265 | 0 | 0 | 0 | 265 |
| 1.5B | unseen | lenient | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | unseen | lenient | fail | 265 | 0 | 0 | 0 | 265 |
| 1.5B | unseen | extract | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | unseen | extract | fail | 260 | 0 | 0 | 0 | 260 |
| 1.5B | read | main | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | read | main | fail | 265 | 0 | 0 | 2 | 263 |
| 1.5B | read | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | read | strict | fail | 265 | 0 | 0 | 2 | 263 |
| 1.5B | read | lenient | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | read | lenient | fail | 265 | 0 | 0 | 2 | 263 |
| 1.5B | read | extract | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | read | extract | fail | 265 | 0 | 0 | 2 | 263 |
| 1.5B | mix | main | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | mix | main | fail | 63 | 0 | 0 | 0 | 63 |
| 1.5B | mix | strict | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | mix | strict | fail | 63 | 0 | 0 | 0 | 63 |
| 1.5B | mix | lenient | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | mix | lenient | fail | 63 | 0 | 0 | 0 | 63 |
| 1.5B | mix | extract | pass | 5 | 0 | 0 | 0 | 5 |
| 1.5B | mix | extract | fail | 63 | 0 | 0 | 0 | 63 |
| 1.5B | changing | main | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | changing | main | fail | 68 | 0 | 0 | 0 | 68 |
| 1.5B | changing | strict | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | changing | strict | fail | 68 | 0 | 0 | 0 | 68 |
| 1.5B | changing | lenient | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | changing | lenient | fail | 68 | 0 | 0 | 0 | 68 |
| 1.5B | changing | extract | pass | 0 | 0 | 0 | 0 | 0 |
| 1.5B | changing | extract | fail | 68 | 0 | 0 | 0 | 68 |

## Tied initials

The count correct here requires the twelve capitals and sentence replies, ignoring initials. Tied targets are normally omitted from E33.

| Size | Arm | Group | All twelve | Targets |
| --- | --- | --- | --- | --- |
| 3B | match | kept | 126 | 272 |
| 3B | match | tied | 6 | 16 |
| 3B | when | kept | 16 | 272 |
| 3B | when | tied | 1 | 16 |
| 3B | untrained | kept | 0 | 272 |
| 3B | untrained | tied | 0 | 16 |
| 3B | text | kept | 88 | 272 |
| 3B | text | tied | 3 | 16 |
| 3B | unseen | kept | 0 | 265 |
| 3B | unseen | tied | 0 | 23 |
| 3B | read | kept | 6 | 265 |
| 3B | read | tied | 0 | 23 |
| 3B | mix | kept | 0 | 68 |
| 3B | mix | tied | 0 | 4 |
| 3B | changing | kept | 0 | 68 |
| 3B | changing | tied | 0 | 4 |
| 1.5B | match | kept | 38 | 272 |
| 1.5B | match | tied | 0 | 16 |
| 1.5B | when | kept | 13 | 272 |
| 1.5B | when | tied | 1 | 16 |
| 1.5B | untrained | kept | 0 | 272 |
| 1.5B | untrained | tied | 0 | 16 |
| 1.5B | text | kept | 35 | 272 |
| 1.5B | text | tied | 2 | 16 |
| 1.5B | unseen | kept | 0 | 265 |
| 1.5B | unseen | tied | 0 | 23 |
| 1.5B | read | kept | 0 | 265 |
| 1.5B | read | tied | 0 | 23 |
| 1.5B | mix | kept | 0 | 68 |
| 1.5B | mix | tied | 0 | 4 |
| 1.5B | changing | kept | 0 | 68 |
| 1.5B | changing | tied | 0 | 4 |

## What the suffix parser changes

Each cell counts individual replies on eligible targets, with no restriction on the other seventeen replies. Extract-only credits an answer the correct-prefix rule rejected. Lenient-only counts the converse.

| Size | Arm | Task | Extract only | Lenient only |
| --- | --- | --- | --- | --- |
| 3B | match | letter | 18 | 0 |
| 3B | match | capitals | 0 | 0 |
| 3B | match | gap | 0 | 0 |
| 3B | when | letter | 34 | 0 |
| 3B | when | capitals | 1 | 0 |
| 3B | when | gap | 0 | 0 |
| 3B | untrained | letter | 0 | 0 |
| 3B | untrained | capitals | 0 | 0 |
| 3B | untrained | gap | 0 | 0 |
| 3B | text | letter | 0 | 0 |
| 3B | text | capitals | 0 | 0 |
| 3B | text | gap | 0 | 0 |
| 3B | unseen | letter | 52 | 0 |
| 3B | unseen | capitals | 0 | 0 |
| 3B | unseen | gap | 0 | 0 |
| 3B | read | letter | 2 | 0 |
| 3B | read | capitals | 0 | 0 |
| 3B | read | gap | 0 | 0 |
| 3B | mix | letter | 0 | 0 |
| 3B | mix | capitals | 0 | 0 |
| 3B | mix | gap | 0 | 0 |
| 3B | changing | letter | 0 | 0 |
| 3B | changing | capitals | 0 | 0 |
| 3B | changing | gap | 0 | 0 |
| 1.5B | match | letter | 49 | 0 |
| 1.5B | match | capitals | 0 | 0 |
| 1.5B | match | gap | 0 | 0 |
| 1.5B | when | letter | 74 | 0 |
| 1.5B | when | capitals | 0 | 0 |
| 1.5B | when | gap | 2 | 0 |
| 1.5B | untrained | letter | 0 | 0 |
| 1.5B | untrained | capitals | 0 | 0 |
| 1.5B | untrained | gap | 0 | 0 |
| 1.5B | text | letter | 0 | 0 |
| 1.5B | text | capitals | 0 | 0 |
| 1.5B | text | gap | 0 | 0 |
| 1.5B | unseen | letter | 69 | 0 |
| 1.5B | unseen | capitals | 0 | 0 |
| 1.5B | unseen | gap | 1 | 0 |
| 1.5B | read | letter | 3 | 0 |
| 1.5B | read | capitals | 0 | 0 |
| 1.5B | read | gap | 0 | 0 |
| 1.5B | mix | letter | 0 | 0 |
| 1.5B | mix | capitals | 0 | 0 |
| 1.5B | mix | gap | 0 | 0 |
| 1.5B | changing | letter | 0 | 0 |
| 1.5B | changing | capitals | 0 | 0 |
| 1.5B | changing | gap | 0 | 0 |

## Counts and shuffle expectation by training line

Each cell gives eligible targets, observed full successes and expected full successes. Conditional on the task margins the expectation may be fractional. A row is one training line.

| Size | Arm | Line | first | surname | town | brand |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 1 | 5 / 3 / 2.4000 | 6 / 4 / 2.7778 | 6 / 3 / 2.2222 | 6 / 3 / 2.7778 |
| 3B | match | 2 | 6 / 0 / 0.0000 | 6 / 4 / 3.3333 | 6 / 1 / 0.8889 | 6 / 4 / 2.2222 |
| 3B | match | 3 | 4 / 2 / 0.5000 | 6 / 3 / 3.0000 | 6 / 1 / 0.1667 | 6 / 1 / 0.5556 |
| 3B | match | 4 | 6 / 5 / 5.0000 | 6 / 0 / 0.3333 | 6 / 2 / 0.5000 | 5 / 4 / 2.5600 |
| 3B | match | 5 | 6 / 3 / 1.3333 | 6 / 1 / 0.6944 | 6 / 3 / 0.7500 | 5 / 1 / 0.4800 |
| 3B | match | 6 | 6 / 3 / 1.3333 | 6 / 1 / 0.5556 | 5 / 1 / 0.4800 | 6 / 4 / 4.0000 |
| 3B | match | 7 | 5 / 3 / 1.4400 | 6 / 3 / 2.2222 | 6 / 1 / 0.1667 | 6 / 1 / 0.5000 |
| 3B | match | 8 | 5 / 2 / 1.2800 | 6 / 4 / 4.0000 | 6 / 4 / 2.7778 | 5 / 0 / 0.0800 |
| 3B | match | 9 | 6 / 4 / 2.2222 | 6 / 4 / 2.2222 | 5 / 0 / 0.7200 | 5 / 0 / 0.0000 |
| 3B | match | 10 | 6 / 4 / 2.6667 | 6 / 1 / 1.3889 | 6 / 2 / 1.0000 | 6 / 3 / 1.6667 |
| 3B | match | 11 | 6 / 2 / 1.6667 | 6 / 3 / 2.0833 | 6 / 0 / 0.0000 | 5 / 4 / 4.0000 |
| 3B | match | 12 | 3 / 2 / 1.3333 | 6 / 3 / 2.5000 | 6 / 1 / 0.8889 | 5 / 2 / 1.8000 |
| 3B | when | 1 | 5 / 1 / 0.0400 | 6 / 1 / 0.5000 | 6 / 0 / 0.0000 | 6 / 1 / 0.1667 |
| 3B | when | 2 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 1 / 0.2222 |
| 3B | when | 3 | 4 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 1 / 0.2500 |
| 3B | when | 4 | 6 / 0 / 0.0000 | 6 / 1 / 0.0833 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 3B | when | 5 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 3B | when | 6 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 | 6 / 1 / 0.1111 |
| 3B | when | 7 | 5 / 0 / 0.0000 | 6 / 1 / 0.0556 | 6 / 0 / 0.0000 | 6 / 0 / 0.1111 |
| 3B | when | 8 | 5 / 0 / 0.0000 | 6 / 1 / 0.1667 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 3B | when | 9 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 3B | when | 10 | 6 / 0 / 0.0000 | 6 / 0 / 0.1111 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 |
| 3B | when | 11 | 6 / 0 / 0.0000 | 6 / 1 / 0.0556 | 6 / 0 / 0.0000 | 5 / 1 / 0.2400 |
| 3B | when | 12 | 3 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 1.5B | match | 1 | 5 / 0 / 0.1600 | 6 / 2 / 0.3333 | 6 / 1 / 0.0556 | 6 / 1 / 0.1667 |
| 1.5B | match | 2 | 6 / 1 / 0.3333 | 6 / 1 / 0.0556 | 6 / 0 / 0.0000 | 6 / 1 / 0.0556 |
| 1.5B | match | 3 | 4 / 1 / 0.2500 | 6 / 1 / 0.2778 | 6 / 1 / 0.3333 | 6 / 1 / 0.0278 |
| 1.5B | match | 4 | 6 / 1 / 0.4444 | 6 / 0 / 0.0000 | 6 / 0 / 0.1111 | 5 / 0 / 0.0000 |
| 1.5B | match | 5 | 6 / 1 / 0.1111 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 1 / 0.0800 |
| 1.5B | match | 6 | 6 / 0 / 0.4444 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 | 6 / 0 / 0.0000 |
| 1.5B | match | 7 | 5 / 1 / 0.4800 | 6 / 0 / 0.0000 | 6 / 1 / 0.0556 | 6 / 2 / 0.5000 |
| 1.5B | match | 8 | 5 / 1 / 0.1600 | 6 / 0 / 0.0000 | 6 / 3 / 1.2500 | 5 / 0 / 0.0000 |
| 1.5B | match | 9 | 6 / 0 / 0.0000 | 6 / 0 / 0.1667 | 5 / 1 / 0.0800 | 5 / 1 / 0.0800 |
| 1.5B | match | 10 | 6 / 2 / 0.5000 | 6 / 1 / 0.1667 | 6 / 0 / 0.0000 | 6 / 1 / 0.3333 |
| 1.5B | match | 11 | 6 / 1 / 0.1111 | 6 / 1 / 0.1667 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 1.5B | match | 12 | 3 / 0 / 0.0000 | 6 / 0 / 0.2222 | 6 / 0 / 0.0000 | 5 / 1 / 0.1600 |
| 1.5B | when | 1 | 5 / 1 / 0.4800 | 6 / 1 / 0.3333 | 6 / 1 / 0.2222 | 6 / 0 / 0.0833 |
| 1.5B | when | 2 | 6 / 0 / 0.3333 | 6 / 0 / 0.2222 | 6 / 0 / 0.1667 | 6 / 0 / 0.0000 |
| 1.5B | when | 3 | 4 / 0 / 0.0000 | 6 / 1 / 0.8333 | 6 / 0 / 0.1667 | 6 / 0 / 0.0000 |
| 1.5B | when | 4 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0556 | 5 / 0 / 0.0000 |
| 1.5B | when | 5 | 6 / 1 / 0.1111 | 6 / 0 / 0.1667 | 6 / 1 / 0.1111 | 5 / 0 / 0.0000 |
| 1.5B | when | 6 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 | 6 / 0 / 0.0000 |
| 1.5B | when | 7 | 5 / 0 / 0.0000 | 6 / 0 / 0.0556 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 |
| 1.5B | when | 8 | 5 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |
| 1.5B | when | 9 | 6 / 0 / 0.0000 | 6 / 0 / 0.0556 | 5 / 0 / 0.0000 | 5 / 1 / 0.1200 |
| 1.5B | when | 10 | 6 / 1 / 0.2222 | 6 / 0 / 0.0000 | 6 / 0 / 0.0833 | 6 / 0 / 0.0000 |
| 1.5B | when | 11 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 1 / 0.9600 |
| 1.5B | when | 12 | 3 / 0 / 0.0000 | 6 / 0 / 0.0000 | 6 / 0 / 0.0000 | 5 / 0 / 0.0000 |

## Scores on individual lines

Shares in percent and gaps in percentage points. The number of columns depends on the arm. Every interval below is descriptive at 95%.

### 3B match

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 68.8% (64.2% to 73.4%) | 87.0% | 70.8% | 68.2% | 69.6% | 65.2% | 65.2% | 65.2% | 77.3% | 63.6% | 62.5% | 60.9% | 70.0% |
| C | 50.6% (44.3% to 57.0%) | 69.6% | 41.7% | 36.4% | 56.5% | 39.1% | 47.8% | 47.8% | 50.0% | 50.0% | 66.7% | 52.2% | 50.0% |
| G | 69.2% (61.7% to 76.7%) | 73.9% | 83.3% | 63.6% | 69.6% | 60.9% | 78.3% | 47.8% | 72.7% | 54.5% | 70.8% | 65.2% | 90.0% |
| literal | 61.6% (54.4% to 68.8%) | 78.3% | 62.5% | 68.2% | 65.2% | 43.5% | 52.2% | 52.2% | 63.6% | 54.5% | 83.3% | 60.9% | 55.0% |
| described | 44.9% (40.7% to 49.0%) | 56.5% | 41.7% | 40.9% | 52.2% | 39.1% | 52.2% | 34.8% | 50.0% | 40.9% | 45.8% | 39.1% | 45.0% |
| updated | 69.7% (63.8% to 75.6%) | 65.2% | 75.0% | 54.5% | 73.9% | 82.6% | 73.9% | 73.9% | 68.2% | 50.0% | 70.8% | 78.3% | 70.0% |
| stored | 55.1% (48.1% to 62.1%) | 73.9% | 45.8% | 54.5% | 65.2% | 43.5% | 47.8% | 39.1% | 68.2% | 59.1% | 62.5% | 56.5% | 45.0% |
| different | 53.7% (48.5% to 58.9%) | 60.9% | 50.0% | 45.5% | 56.5% | 39.1% | 60.9% | 43.5% | 63.6% | 50.0% | 62.5% | 52.2% | 60.0% |
| family | 47.7% (43.8% to 51.6%) | 56.5% | 50.0% | 45.5% | 52.2% | 43.5% | 52.2% | 34.8% | 50.0% | 40.9% | 54.2% | 47.8% | 45.0% |
| main J | 40.4% (36.1% to 44.7%) | 56.5% | 37.5% | 31.8% | 47.8% | 34.8% | 39.1% | 34.8% | 45.5% | 36.4% | 41.7% | 39.1% | 40.0% |
| main B | 28.5% (23.0% to 34.1%) | 44.3% | 26.9% | 19.2% | 36.5% | 14.2% | 27.7% | 18.8% | 37.0% | 23.5% | 28.0% | 33.7% | 32.6% |
| main J-B | +11.89 (+9.37 to +14.42) | +12.27 | +10.65 | +12.63 | +11.33 | +20.62 | +11.44 | +15.96 | +8.46 | +12.89 | +13.66 | +5.43 | +7.39 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 40.4% (36.1% to 44.7%) | 56.5% | 37.5% | 31.8% | 47.8% | 34.8% | 39.1% | 34.8% | 45.5% | 36.4% | 41.7% | 39.1% | 40.0% |
| lenient B | 28.5% (23.0% to 34.1%) | 44.3% | 26.9% | 19.2% | 36.5% | 14.2% | 27.7% | 18.8% | 37.0% | 23.5% | 28.0% | 33.7% | 32.6% |
| lenient J-B | +11.89 (+9.37 to +14.42) | +12.27 | +10.65 | +12.63 | +11.33 | +20.62 | +11.44 | +15.96 | +8.46 | +12.89 | +13.66 | +5.43 | +7.39 |
| extract J | 41.9% (37.3% to 46.5%) | 56.5% | 37.5% | 31.8% | 52.2% | 34.8% | 39.1% | 34.8% | 45.5% | 40.9% | 41.7% | 43.5% | 45.0% |
| extract B | 30.2% (24.2% to 36.2%) | 44.3% | 26.9% | 19.2% | 41.6% | 14.2% | 27.7% | 19.5% | 37.0% | 27.6% | 30.3% | 38.0% | 35.6% |
| extract J-B | +11.78 (+9.41 to +14.15) | +12.27 | +10.65 | +12.63 | +10.61 | +20.62 | +11.44 | +15.24 | +8.46 | +13.27 | +11.34 | +5.43 | +9.39 |
| main literal J | 61.6% (54.4% to 68.8%) | 78.3% | 62.5% | 68.2% | 65.2% | 43.5% | 52.2% | 52.2% | 63.6% | 54.5% | 83.3% | 60.9% | 55.0% |
| main literal B | 54.1% (44.8% to 63.4%) | 75.4% | 56.9% | 66.3% | 53.2% | 30.3% | 46.5% | 38.7% | 60.4% | 37.3% | 77.7% | 52.9% | 53.5% |
| main literal J-B | +7.53 (+4.20 to +10.86) | +2.90 | +5.56 | +1.89 | +12.06 | +13.18 | +5.63 | +13.43 | +3.27 | +17.29 | +5.67 | +7.97 | +1.50 |
| main described J | 44.9% (40.7% to 49.0%) | 56.5% | 41.7% | 40.9% | 52.2% | 39.1% | 52.2% | 34.8% | 50.0% | 40.9% | 45.8% | 39.1% | 45.0% |
| main described B | 31.1% (25.9% to 36.4%) | 44.3% | 29.2% | 24.5% | 38.7% | 16.8% | 35.4% | 20.6% | 40.1% | 26.6% | 29.2% | 33.7% | 34.8% |
| main described J-B | +13.70 (+10.99 to +16.42) | +12.27 | +12.50 | +16.41 | +13.51 | +22.36 | +16.80 | +14.15 | +9.85 | +14.32 | +16.67 | +5.43 | +10.17 |
| main updated J | 69.7% (63.8% to 75.6%) | 65.2% | 75.0% | 54.5% | 73.9% | 82.6% | 73.9% | 73.9% | 68.2% | 50.0% | 70.8% | 78.3% | 70.0% |
| main updated B | 61.2% (53.4% to 69.0%) | 53.6% | 67.6% | 37.2% | 67.1% | 69.5% | 68.3% | 61.4% | 64.4% | 39.4% | 60.2% | 78.3% | 67.5% |
| main updated J-B | +8.49 (+5.30 to +11.68) | +11.59 | +7.41 | +17.30 | +6.76 | +13.14 | +5.57 | +12.56 | +3.82 | +10.63 | +10.65 | 0 | +2.50 |
| main stored J | 55.1% (48.1% to 62.1%) | 73.9% | 45.8% | 54.5% | 65.2% | 43.5% | 47.8% | 39.1% | 68.2% | 59.1% | 62.5% | 56.5% | 45.0% |
| main stored B | 42.6% (34.2% to 51.1%) | 71.0% | 37.0% | 46.2% | 47.7% | 19.8% | 40.4% | 26.4% | 56.1% | 37.6% | 48.1% | 44.6% | 36.5% |
| main stored J-B | +12.48 (+8.65 to +16.31) | +2.90 | +8.80 | +8.33 | +17.49 | +23.69 | +7.44 | +12.70 | +12.10 | +21.47 | +14.35 | +11.96 | +8.50 |
| lenient literal J | 61.6% (54.4% to 68.8%) | 78.3% | 62.5% | 68.2% | 65.2% | 43.5% | 52.2% | 52.2% | 63.6% | 54.5% | 83.3% | 60.9% | 55.0% |
| lenient literal B | 54.1% (44.8% to 63.4%) | 75.4% | 56.9% | 66.3% | 53.2% | 30.3% | 46.5% | 38.7% | 60.4% | 37.3% | 77.7% | 52.9% | 53.5% |
| lenient literal J-B | +7.53 (+4.20 to +10.86) | +2.90 | +5.56 | +1.89 | +12.06 | +13.18 | +5.63 | +13.43 | +3.27 | +17.29 | +5.67 | +7.97 | +1.50 |
| lenient described J | 44.9% (40.7% to 49.0%) | 56.5% | 41.7% | 40.9% | 52.2% | 39.1% | 52.2% | 34.8% | 50.0% | 40.9% | 45.8% | 39.1% | 45.0% |
| lenient described B | 31.1% (25.9% to 36.4%) | 44.3% | 29.2% | 24.5% | 38.7% | 16.8% | 35.4% | 20.6% | 40.1% | 26.6% | 29.2% | 33.7% | 34.8% |
| lenient described J-B | +13.70 (+10.99 to +16.42) | +12.27 | +12.50 | +16.41 | +13.51 | +22.36 | +16.80 | +14.15 | +9.85 | +14.32 | +16.67 | +5.43 | +10.17 |
| lenient updated J | 69.7% (63.8% to 75.6%) | 65.2% | 75.0% | 54.5% | 73.9% | 82.6% | 73.9% | 73.9% | 68.2% | 50.0% | 70.8% | 78.3% | 70.0% |
| lenient updated B | 61.2% (53.4% to 69.0%) | 53.6% | 67.6% | 37.2% | 67.1% | 69.5% | 68.3% | 61.4% | 64.4% | 39.4% | 60.2% | 78.3% | 67.5% |
| lenient updated J-B | +8.49 (+5.30 to +11.68) | +11.59 | +7.41 | +17.30 | +6.76 | +13.14 | +5.57 | +12.56 | +3.82 | +10.63 | +10.65 | 0 | +2.50 |
| lenient stored J | 55.1% (48.1% to 62.1%) | 73.9% | 45.8% | 54.5% | 65.2% | 43.5% | 47.8% | 39.1% | 68.2% | 59.1% | 62.5% | 56.5% | 45.0% |
| lenient stored B | 42.6% (34.2% to 51.1%) | 71.0% | 37.0% | 46.2% | 47.7% | 19.8% | 40.4% | 26.4% | 56.1% | 37.6% | 48.1% | 44.6% | 36.5% |
| lenient stored J-B | +12.48 (+8.65 to +16.31) | +2.90 | +8.80 | +8.33 | +17.49 | +23.69 | +7.44 | +12.70 | +12.10 | +21.47 | +14.35 | +11.96 | +8.50 |

### 3B when

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 11.8% (6.9% to 16.6%) | 26.1% | 8.3% | 18.2% | 8.7% | 4.3% | 8.7% | 8.7% | 18.2% | 0.0% | 8.3% | 21.7% | 10.0% |
| C | 7.6% (3.9% to 11.3%) | 17.4% | 12.5% | 4.5% | 13.0% | 0.0% | 4.3% | 13.0% | 9.1% | 0.0% | 8.3% | 8.7% | 0.0% |
| G | 22.4% (16.2% to 28.6%) | 34.8% | 33.3% | 22.7% | 17.4% | 13.0% | 8.7% | 26.1% | 40.9% | 13.6% | 16.7% | 21.7% | 20.0% |
| literal | 18.4% (10.8% to 26.0%) | 34.8% | 20.8% | 45.5% | 17.4% | 0.0% | 13.0% | 21.7% | 9.1% | 18.2% | 16.7% | 13.0% | 10.0% |
| described | 5.1% (2.5% to 7.7%) | 13.0% | 4.2% | 4.5% | 4.3% | 4.3% | 4.3% | 8.7% | 9.1% | 0.0% | 0.0% | 8.7% | 0.0% |
| updated | 84.0% (80.3% to 87.8%) | 91.3% | 83.3% | 90.9% | 82.6% | 87.0% | 78.3% | 87.0% | 81.8% | 81.8% | 87.5% | 87.0% | 70.0% |
| stored | 4.0% (1.5% to 6.5%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 4.3% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| different | 13.6% (7.6% to 19.6%) | 21.7% | 16.7% | 22.7% | 13.0% | 4.3% | 4.3% | 21.7% | 31.8% | 4.5% | 4.2% | 13.0% | 5.0% |
| family | 11.7% (6.8% to 16.5%) | 13.0% | 12.5% | 27.3% | 17.4% | 8.7% | 4.3% | 13.0% | 9.1% | 4.5% | 8.3% | 21.7% | 0.0% |
| main J | 4.0% (1.5% to 6.5%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 4.3% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| main B | 0.8% (0.2% to 1.3%) | 3.1% | 0.9% | 1.1% | 0.4% | 0.0% | 0.5% | 0.7% | 0.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| main J-B | +3.24 (+1.23 to +5.24) | +9.97 | +3.24 | +3.41 | +3.99 | 0 | +3.86 | +3.62 | +3.79 | 0 | -0.46 | +7.41 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 4.0% (1.5% to 6.5%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 4.3% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| lenient B | 0.8% (0.2% to 1.3%) | 3.1% | 0.9% | 1.1% | 0.4% | 0.0% | 0.5% | 0.7% | 0.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| lenient J-B | +3.24 (+1.23 to +5.24) | +9.97 | +3.24 | +3.41 | +3.99 | 0 | +3.86 | +3.62 | +3.79 | 0 | -0.46 | +7.41 | 0 |
| extract J | 4.4% (1.7% to 7.0%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 8.7% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| extract B | 0.8% (0.3% to 1.4%) | 3.1% | 0.9% | 1.1% | 0.4% | 0.0% | 0.5% | 1.2% | 1.1% | 0.0% | 0.5% | 1.3% | 0.0% |
| extract J-B | +3.53 (+1.38 to +5.68) | +9.97 | +3.24 | +3.41 | +3.99 | 0 | +3.86 | +7.49 | +3.41 | 0 | -0.46 | +7.41 | 0 |
| main literal J | 18.4% (10.8% to 26.0%) | 34.8% | 20.8% | 45.5% | 17.4% | 0.0% | 13.0% | 21.7% | 9.1% | 18.2% | 16.7% | 13.0% | 10.0% |
| main literal B | 11.0% (5.1% to 16.9%) | 25.9% | 11.6% | 32.9% | 9.5% | 1.4% | 4.0% | 10.4% | 9.6% | 4.5% | 7.3% | 10.2% | 4.6% |
| main literal J-B | +7.37 (+4.28 to +10.45) | +8.91 | +9.26 | +12.56 | +7.89 | -1.45 | +9.06 | +11.38 | -0.51 | +13.64 | +9.38 | +2.88 | +5.38 |
| main described J | 5.1% (2.5% to 7.7%) | 13.0% | 4.2% | 4.5% | 4.3% | 4.3% | 4.3% | 8.7% | 9.1% | 0.0% | 0.0% | 8.7% | 0.0% |
| main described B | 1.0% (0.4% to 1.5%) | 3.1% | 1.4% | 1.1% | 0.4% | 0.7% | 0.5% | 1.2% | 1.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| main described J-B | +4.12 (+1.98 to +6.25) | +9.97 | +2.78 | +3.41 | +3.99 | +3.65 | +3.86 | +7.49 | +7.32 | 0 | -0.46 | +7.41 | 0 |
| main updated J | 84.0% (80.3% to 87.8%) | 91.3% | 83.3% | 90.9% | 82.6% | 87.0% | 78.3% | 87.0% | 81.8% | 81.8% | 87.5% | 87.0% | 70.0% |
| main updated B | 83.3% (79.1% to 87.4%) | 91.3% | 83.3% | 90.9% | 82.6% | 87.0% | 78.3% | 87.0% | 75.3% | 79.1% | 87.5% | 87.0% | 70.0% |
| main updated J-B | +0.77 (-0.49 to +2.03) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +6.55 | +2.73 | 0 | 0 | 0 |
| main stored J | 4.0% (1.5% to 6.5%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 4.3% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| main stored B | 0.8% (0.2% to 1.3%) | 3.1% | 0.9% | 1.1% | 0.4% | 0.0% | 0.5% | 0.7% | 0.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| main stored J-B | +3.24 (+1.23 to +5.24) | +9.97 | +3.24 | +3.41 | +3.99 | 0 | +3.86 | +3.62 | +3.79 | 0 | -0.46 | +7.41 | 0 |
| lenient literal J | 18.4% (10.8% to 26.0%) | 34.8% | 20.8% | 45.5% | 17.4% | 0.0% | 13.0% | 21.7% | 9.1% | 18.2% | 16.7% | 13.0% | 10.0% |
| lenient literal B | 11.0% (5.1% to 16.9%) | 25.9% | 11.6% | 32.9% | 9.5% | 1.4% | 4.0% | 10.4% | 9.6% | 4.5% | 7.3% | 10.2% | 4.6% |
| lenient literal J-B | +7.37 (+4.28 to +10.45) | +8.91 | +9.26 | +12.56 | +7.89 | -1.45 | +9.06 | +11.38 | -0.51 | +13.64 | +9.38 | +2.88 | +5.38 |
| lenient described J | 5.1% (2.5% to 7.7%) | 13.0% | 4.2% | 4.5% | 4.3% | 4.3% | 4.3% | 8.7% | 9.1% | 0.0% | 0.0% | 8.7% | 0.0% |
| lenient described B | 1.0% (0.4% to 1.5%) | 3.1% | 1.4% | 1.1% | 0.4% | 0.7% | 0.5% | 1.2% | 1.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| lenient described J-B | +4.12 (+1.98 to +6.25) | +9.97 | +2.78 | +3.41 | +3.99 | +3.65 | +3.86 | +7.49 | +7.32 | 0 | -0.46 | +7.41 | 0 |
| lenient updated J | 84.0% (80.3% to 87.8%) | 91.3% | 83.3% | 90.9% | 82.6% | 87.0% | 78.3% | 87.0% | 81.8% | 81.8% | 87.5% | 87.0% | 70.0% |
| lenient updated B | 83.3% (79.1% to 87.4%) | 91.3% | 83.3% | 90.9% | 82.6% | 87.0% | 78.3% | 87.0% | 75.3% | 79.1% | 87.5% | 87.0% | 70.0% |
| lenient updated J-B | +0.77 (-0.49 to +2.03) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +6.55 | +2.73 | 0 | 0 | 0 |
| lenient stored J | 4.0% (1.5% to 6.5%) | 13.0% | 4.2% | 4.5% | 4.3% | 0.0% | 4.3% | 4.3% | 4.5% | 0.0% | 0.0% | 8.7% | 0.0% |
| lenient stored B | 0.8% (0.2% to 1.3%) | 3.1% | 0.9% | 1.1% | 0.4% | 0.0% | 0.5% | 0.7% | 0.8% | 0.0% | 0.5% | 1.3% | 0.0% |
| lenient stored J-B | +3.24 (+1.23 to +5.24) | +9.97 | +3.24 | +3.41 | +3.99 | 0 | +3.86 | +3.62 | +3.79 | 0 | -0.46 | +7.41 | 0 |

### 3B untrained

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 0.4% (-0.4% to 1.2%) | 0.0% | 0.0% | 0.0% | 0.0% | 4.3% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| updated | 88.5% (83.8% to 93.1%) | 87.0% | 87.5% | 95.5% | 78.3% | 95.7% | 91.3% | 100.0% | 81.8% | 90.9% | 91.7% | 87.0% | 75.0% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main updated J | 88.5% (83.8% to 93.1%) | 87.0% | 87.5% | 95.5% | 78.3% | 95.7% | 91.3% | 100.0% | 81.8% | 90.9% | 91.7% | 87.0% | 75.0% |
| main updated B | 88.5% (83.8% to 93.1%) | 87.0% | 87.5% | 95.5% | 78.3% | 95.7% | 91.3% | 100.0% | 81.8% | 90.9% | 91.7% | 87.0% | 75.0% |
| main updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient updated J | 88.5% (83.8% to 93.1%) | 87.0% | 87.5% | 95.5% | 78.3% | 95.7% | 91.3% | 100.0% | 81.8% | 90.9% | 91.7% | 87.0% | 75.0% |
| lenient updated B | 88.5% (83.8% to 93.1%) | 87.0% | 87.5% | 95.5% | 78.3% | 95.7% | 91.3% | 100.0% | 81.8% | 90.9% | 91.7% | 87.0% | 75.0% |
| lenient updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 3B text

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 42.1% (34.5% to 49.7%) | 56.5% | 25.0% | 40.9% | 43.5% | 56.5% | 30.4% | 47.8% | 27.3% | 50.0% | 58.3% | 39.1% | 30.0% |
| C | 35.2% (28.6% to 41.8%) | 47.8% | 33.3% | 13.6% | 34.8% | 39.1% | 30.4% | 47.8% | 22.7% | 31.8% | 33.3% | 47.8% | 40.0% |
| G | 62.7% (56.4% to 69.0%) | 87.0% | 58.3% | 59.1% | 52.2% | 60.9% | 52.2% | 65.2% | 63.6% | 59.1% | 75.0% | 65.2% | 55.0% |
| literal | 72.8% (67.0% to 78.7%) | 82.6% | 66.7% | 72.7% | 65.2% | 73.9% | 56.5% | 82.6% | 72.7% | 59.1% | 79.2% | 82.6% | 80.0% |
| described | 27.0% (20.5% to 33.6%) | 43.5% | 16.7% | 18.2% | 30.4% | 30.4% | 17.4% | 34.8% | 13.6% | 31.8% | 33.3% | 39.1% | 15.0% |
| updated | 33.3% (26.4% to 40.3%) | 47.8% | 29.2% | 22.7% | 30.4% | 47.8% | 17.4% | 47.8% | 22.7% | 40.9% | 29.2% | 39.1% | 25.0% |
| stored | 78.0% (71.7% to 84.2%) | 91.3% | 75.0% | 72.7% | 73.9% | 73.9% | 56.5% | 82.6% | 81.8% | 68.2% | 87.5% | 87.0% | 85.0% |
| different | 28.9% (22.6% to 35.2%) | 43.5% | 16.7% | 22.7% | 30.4% | 30.4% | 17.4% | 43.5% | 18.2% | 31.8% | 33.3% | 39.1% | 20.0% |
| family | 27.4% (21.0% to 33.7%) | 43.5% | 20.8% | 18.2% | 30.4% | 30.4% | 17.4% | 34.8% | 13.6% | 31.8% | 33.3% | 39.1% | 15.0% |
| main J | 24.8% (18.4% to 31.2%) | 43.5% | 16.7% | 13.6% | 26.1% | 30.4% | 17.4% | 30.4% | 13.6% | 22.7% | 29.2% | 39.1% | 15.0% |
| main B | 13.5% (8.7% to 18.3%) | 29.8% | 8.2% | 5.3% | 10.6% | 22.7% | 6.3% | 18.6% | 6.4% | 12.3% | 15.3% | 17.6% | 8.8% |
| main J-B | +11.33 (+8.57 to +14.08) | +13.72 | +8.45 | +8.30 | +15.47 | +7.73 | +11.13 | +11.82 | +7.25 | +10.44 | +13.89 | +21.50 | +6.25 |
| strict J | 24.8% (18.4% to 31.2%) | 43.5% | 16.7% | 13.6% | 26.1% | 30.4% | 17.4% | 30.4% | 13.6% | 22.7% | 29.2% | 39.1% | 15.0% |
| strict B | 13.5% (8.7% to 18.3%) | 29.8% | 8.2% | 5.3% | 10.6% | 22.7% | 6.3% | 18.6% | 6.4% | 12.3% | 15.3% | 17.6% | 8.8% |
| strict J-B | +11.33 (+8.57 to +14.08) | +13.72 | +8.45 | +8.30 | +15.47 | +7.73 | +11.13 | +11.82 | +7.25 | +10.44 | +13.89 | +21.50 | +6.25 |
| lenient J | 24.8% (18.4% to 31.2%) | 43.5% | 16.7% | 13.6% | 26.1% | 30.4% | 17.4% | 30.4% | 13.6% | 22.7% | 29.2% | 39.1% | 15.0% |
| lenient B | 13.5% (8.7% to 18.3%) | 29.8% | 8.2% | 5.3% | 10.6% | 22.7% | 6.3% | 18.6% | 6.4% | 12.3% | 15.3% | 17.6% | 8.8% |
| lenient J-B | +11.33 (+8.57 to +14.08) | +13.72 | +8.45 | +8.30 | +15.47 | +7.73 | +11.13 | +11.82 | +7.25 | +10.44 | +13.89 | +21.50 | +6.25 |
| extract J | 24.8% (18.4% to 31.2%) | 43.5% | 16.7% | 13.6% | 26.1% | 30.4% | 17.4% | 30.4% | 13.6% | 22.7% | 29.2% | 39.1% | 15.0% |
| extract B | 13.5% (8.7% to 18.3%) | 29.8% | 8.2% | 5.3% | 10.6% | 22.7% | 6.3% | 18.6% | 6.4% | 12.3% | 15.3% | 17.6% | 8.8% |
| extract J-B | +11.33 (+8.57 to +14.08) | +13.72 | +8.45 | +8.30 | +15.47 | +7.73 | +11.13 | +11.82 | +7.25 | +10.44 | +13.89 | +21.50 | +6.25 |
| main literal J | 72.8% (67.0% to 78.7%) | 82.6% | 66.7% | 72.7% | 65.2% | 73.9% | 56.5% | 82.6% | 72.7% | 59.1% | 79.2% | 82.6% | 80.0% |
| main literal B | 70.7% (64.7% to 76.8%) | 82.6% | 64.6% | 72.7% | 60.3% | 73.9% | 51.4% | 72.4% | 72.7% | 60.9% | 79.9% | 77.3% | 80.0% |
| main literal J-B | +2.09 (-0.16 to +4.35) | 0 | +2.08 | 0 | +4.93 | 0 | +5.07 | +10.25 | 0 | -1.82 | -0.69 | +5.31 | 0 |
| main described J | 27.0% (20.5% to 33.6%) | 43.5% | 16.7% | 18.2% | 30.4% | 30.4% | 17.4% | 34.8% | 13.6% | 31.8% | 33.3% | 39.1% | 15.0% |
| main described B | 15.2% (10.4% to 20.1%) | 29.8% | 8.4% | 6.8% | 12.7% | 22.7% | 8.2% | 23.8% | 7.9% | 15.0% | 18.2% | 20.5% | 8.8% |
| main described J-B | +11.79 (+8.91 to +14.68) | +13.72 | +8.22 | +11.33 | +17.78 | +7.73 | +9.19 | +10.97 | +5.74 | +16.83 | +15.16 | +18.60 | +6.25 |
| main updated J | 33.3% (26.4% to 40.3%) | 47.8% | 29.2% | 22.7% | 30.4% | 47.8% | 17.4% | 47.8% | 22.7% | 40.9% | 29.2% | 39.1% | 25.0% |
| main updated B | 19.9% (13.1% to 26.7%) | 32.7% | 14.8% | 10.9% | 13.7% | 36.0% | 8.2% | 40.5% | 12.2% | 20.0% | 15.3% | 21.7% | 12.9% |
| main updated J-B | +13.43 (+11.04 to +15.82) | +15.17 | +14.35 | +11.81 | +16.70 | +11.84 | +9.19 | +7.37 | +10.51 | +20.87 | +13.89 | +17.39 | +12.08 |
| main stored J | 78.0% (71.7% to 84.2%) | 91.3% | 75.0% | 72.7% | 73.9% | 73.9% | 56.5% | 82.6% | 81.8% | 68.2% | 87.5% | 87.0% | 85.0% |
| main stored B | 74.3% (67.4% to 81.2%) | 91.3% | 63.1% | 72.7% | 65.1% | 69.9% | 55.1% | 72.4% | 78.2% | 69.1% | 88.2% | 81.6% | 85.0% |
| main stored J-B | +3.65 (+0.77 to +6.52) | 0 | +11.92 | 0 | +8.79 | +3.99 | +1.45 | +10.25 | +3.64 | -0.91 | -0.69 | +5.31 | 0 |
| lenient literal J | 72.8% (67.0% to 78.7%) | 82.6% | 66.7% | 72.7% | 65.2% | 73.9% | 56.5% | 82.6% | 72.7% | 59.1% | 79.2% | 82.6% | 80.0% |
| lenient literal B | 70.7% (64.7% to 76.8%) | 82.6% | 64.6% | 72.7% | 60.3% | 73.9% | 51.4% | 72.4% | 72.7% | 60.9% | 79.9% | 77.3% | 80.0% |
| lenient literal J-B | +2.09 (-0.16 to +4.35) | 0 | +2.08 | 0 | +4.93 | 0 | +5.07 | +10.25 | 0 | -1.82 | -0.69 | +5.31 | 0 |
| lenient described J | 27.0% (20.5% to 33.6%) | 43.5% | 16.7% | 18.2% | 30.4% | 30.4% | 17.4% | 34.8% | 13.6% | 31.8% | 33.3% | 39.1% | 15.0% |
| lenient described B | 15.2% (10.4% to 20.1%) | 29.8% | 8.4% | 6.8% | 12.7% | 22.7% | 8.2% | 23.8% | 7.9% | 15.0% | 18.2% | 20.5% | 8.8% |
| lenient described J-B | +11.79 (+8.91 to +14.68) | +13.72 | +8.22 | +11.33 | +17.78 | +7.73 | +9.19 | +10.97 | +5.74 | +16.83 | +15.16 | +18.60 | +6.25 |
| lenient updated J | 33.3% (26.4% to 40.3%) | 47.8% | 29.2% | 22.7% | 30.4% | 47.8% | 17.4% | 47.8% | 22.7% | 40.9% | 29.2% | 39.1% | 25.0% |
| lenient updated B | 19.9% (13.1% to 26.7%) | 32.7% | 14.8% | 10.9% | 13.7% | 36.0% | 8.2% | 40.5% | 12.2% | 20.0% | 15.3% | 21.7% | 12.9% |
| lenient updated J-B | +13.43 (+11.04 to +15.82) | +15.17 | +14.35 | +11.81 | +16.70 | +11.84 | +9.19 | +7.37 | +10.51 | +20.87 | +13.89 | +17.39 | +12.08 |
| lenient stored J | 78.0% (71.7% to 84.2%) | 91.3% | 75.0% | 72.7% | 73.9% | 73.9% | 56.5% | 82.6% | 81.8% | 68.2% | 87.5% | 87.0% | 85.0% |
| lenient stored B | 74.3% (67.4% to 81.2%) | 91.3% | 63.1% | 72.7% | 65.1% | 69.9% | 55.1% | 72.4% | 78.2% | 69.1% | 88.2% | 81.6% | 85.0% |
| lenient stored J-B | +3.65 (+0.77 to +6.52) | 0 | +11.92 | 0 | +8.79 | +3.99 | +1.45 | +10.25 | +3.64 | -0.91 | -0.69 | +5.31 | 0 |

### 3B unseen

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| updated | 69.4% (62.4% to 76.5%) | 63.6% | 62.5% | 52.2% | 78.3% | 76.2% | 90.5% | 61.9% | 70.8% | 54.2% | 71.4% | 80.0% | 71.4% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main updated J | 69.4% (62.4% to 76.5%) | 63.6% | 62.5% | 52.2% | 78.3% | 76.2% | 90.5% | 61.9% | 70.8% | 54.2% | 71.4% | 80.0% | 71.4% |
| main updated B | 59.3% (49.6% to 69.0%) | 56.8% | 56.6% | 32.3% | 73.7% | 76.2% | 77.0% | 43.6% | 58.3% | 41.2% | 56.2% | 80.0% | 59.8% |
| main updated J-B | +10.11 (+5.92 to +14.31) | +6.85 | +5.90 | +19.91 | +4.59 | 0 | +13.53 | +18.26 | +12.50 | +12.96 | +15.21 | 0 | +11.64 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient updated J | 69.4% (62.4% to 76.5%) | 63.6% | 62.5% | 52.2% | 78.3% | 76.2% | 90.5% | 61.9% | 70.8% | 54.2% | 71.4% | 80.0% | 71.4% |
| lenient updated B | 59.3% (49.6% to 69.0%) | 56.8% | 56.6% | 32.3% | 73.7% | 76.2% | 77.0% | 43.6% | 58.3% | 41.2% | 56.2% | 80.0% | 59.8% |
| lenient updated J-B | +10.11 (+5.92 to +14.31) | +6.85 | +5.90 | +19.91 | +4.59 | 0 | +13.53 | +18.26 | +12.50 | +12.96 | +15.21 | 0 | +11.64 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 3B read

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 14.2% (6.9% to 21.5%) | 4.5% | 8.3% | 13.0% | 21.7% | 33.3% | 33.3% | 4.8% | 8.3% | 4.2% | 0.0% | 15.0% | 23.8% |
| C | 6.9% (2.7% to 11.1%) | 4.5% | 0.0% | 8.7% | 8.7% | 4.8% | 23.8% | 4.8% | 4.2% | 4.2% | 0.0% | 5.0% | 14.3% |
| G | 7.7% (3.2% to 12.3%) | 4.5% | 8.3% | 4.3% | 0.0% | 23.8% | 9.5% | 4.8% | 8.3% | 0.0% | 0.0% | 15.0% | 14.3% |
| literal | 73.2% (67.9% to 78.6%) | 77.3% | 75.0% | 65.2% | 78.3% | 66.7% | 81.0% | 85.7% | 70.8% | 66.7% | 66.7% | 60.0% | 85.7% |
| described | 3.6% (0.9% to 6.2%) | 0.0% | 0.0% | 4.3% | 0.0% | 9.5% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 10.0% | 9.5% |
| updated | 4.2% (1.2% to 7.2%) | 0.0% | 4.2% | 4.3% | 0.0% | 9.5% | 9.5% | 4.8% | 4.2% | 0.0% | 0.0% | 0.0% | 14.3% |
| stored | 86.1% (82.1% to 90.2%) | 90.9% | 91.7% | 87.0% | 95.7% | 81.0% | 85.7% | 85.7% | 79.2% | 75.0% | 81.0% | 95.0% | 85.7% |
| different | 3.6% (0.9% to 6.2%) | 0.0% | 0.0% | 4.3% | 0.0% | 9.5% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 10.0% | 9.5% |
| family | 3.6% (0.9% to 6.2%) | 0.0% | 0.0% | 4.3% | 0.0% | 9.5% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 10.0% | 9.5% |
| main J | 2.3% (0.3% to 4.4%) | 0.0% | 0.0% | 4.3% | 0.0% | 4.8% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 0.0% | 9.5% |
| main B | 0.5% (-0.0% to 1.1%) | 0.1% | 0.0% | 0.7% | 0.0% | 2.6% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.1% | 0.3% |
| main J-B | +1.82 (-0.002585 to +3.64) | -0.13 | 0 | +3.62 | 0 | +2.12 | +2.65 | +4.46 | 0 | 0 | 0 | -0.14 | +9.26 |
| strict J | 2.3% (0.3% to 4.4%) | 0.0% | 0.0% | 4.3% | 0.0% | 4.8% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 0.0% | 9.5% |
| strict B | 0.5% (-0.0% to 1.1%) | 0.1% | 0.0% | 0.7% | 0.0% | 2.6% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.1% | 0.3% |
| strict J-B | +1.82 (-0.002585 to +3.64) | -0.13 | 0 | +3.62 | 0 | +2.12 | +2.65 | +4.46 | 0 | 0 | 0 | -0.14 | +9.26 |
| lenient J | 2.3% (0.3% to 4.4%) | 0.0% | 0.0% | 4.3% | 0.0% | 4.8% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 0.0% | 9.5% |
| lenient B | 0.5% (-0.0% to 1.1%) | 0.3% | 0.0% | 0.7% | 0.0% | 2.6% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.1% | 0.3% |
| lenient J-B | +1.81 (-0.02 to +3.64) | -0.25 | 0 | +3.62 | 0 | +2.12 | +2.65 | +4.46 | 0 | 0 | 0 | -0.14 | +9.26 |
| extract J | 2.3% (0.3% to 4.4%) | 0.0% | 0.0% | 4.3% | 0.0% | 4.8% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 0.0% | 9.5% |
| extract B | 0.5% (-0.0% to 1.1%) | 0.3% | 0.0% | 0.7% | 0.0% | 2.6% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.1% | 0.3% |
| extract J-B | +1.81 (-0.02 to +3.64) | -0.25 | 0 | +3.62 | 0 | +2.12 | +2.65 | +4.46 | 0 | 0 | 0 | -0.14 | +9.26 |
| main literal J | 73.2% (67.9% to 78.6%) | 77.3% | 75.0% | 65.2% | 78.3% | 66.7% | 81.0% | 85.7% | 70.8% | 66.7% | 66.7% | 60.0% | 85.7% |
| main literal B | 73.1% (67.1% to 79.1%) | 74.5% | 75.7% | 65.9% | 78.3% | 66.7% | 82.1% | 85.7% | 73.6% | 67.4% | 67.9% | 53.3% | 85.7% |
| main literal J-B | +0.18 (-1.35 to +1.70) | +2.73 | -0.69 | -0.72 | 0 | 0 | -1.19 | 0 | -2.78 | -0.69 | -1.19 | +6.67 | 0 |
| main described J | 3.6% (0.9% to 6.2%) | 0.0% | 0.0% | 4.3% | 0.0% | 9.5% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 10.0% | 9.5% |
| main described B | 0.8% (-0.2% to 1.8%) | 0.1% | 0.0% | 0.7% | 0.0% | 5.3% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.9% | 0.3% |
| main described J-B | +2.77 (+0.54 to +5.00) | -0.13 | 0 | +3.62 | 0 | +4.23 | +2.65 | +4.46 | 0 | 0 | 0 | +9.13 | +9.26 |
| main updated J | 4.2% (1.2% to 7.2%) | 0.0% | 4.2% | 4.3% | 0.0% | 9.5% | 9.5% | 4.8% | 4.2% | 0.0% | 0.0% | 0.0% | 14.3% |
| main updated B | 0.9% (-0.1% to 1.9%) | 0.1% | 0.1% | 0.7% | 0.0% | 5.3% | 3.2% | 0.3% | 0.1% | 0.0% | 0.0% | 0.3% | 0.6% |
| main updated J-B | +3.33 (+0.78 to +5.88) | -0.13 | +4.05 | +3.62 | 0 | +4.23 | +6.35 | +4.46 | +4.05 | 0 | 0 | -0.34 | +13.64 |
| main stored J | 86.1% (82.1% to 90.2%) | 90.9% | 91.7% | 87.0% | 95.7% | 81.0% | 85.7% | 85.7% | 79.2% | 75.0% | 81.0% | 95.0% | 85.7% |
| main stored B | 85.6% (81.2% to 89.9%) | 90.9% | 91.7% | 87.0% | 95.7% | 81.0% | 85.7% | 81.7% | 75.7% | 75.7% | 81.0% | 95.0% | 85.7% |
| main stored J-B | +0.56 (-0.39 to +1.51) | 0 | 0 | 0 | 0 | 0 | 0 | +3.97 | +3.47 | -0.69 | 0 | 0 | 0 |
| lenient literal J | 73.2% (67.9% to 78.6%) | 77.3% | 75.0% | 65.2% | 78.3% | 66.7% | 81.0% | 85.7% | 70.8% | 66.7% | 66.7% | 60.0% | 85.7% |
| lenient literal B | 73.1% (67.1% to 79.1%) | 74.5% | 75.7% | 65.9% | 78.3% | 66.7% | 82.1% | 85.7% | 73.6% | 67.4% | 67.9% | 53.3% | 85.7% |
| lenient literal J-B | +0.18 (-1.35 to +1.70) | +2.73 | -0.69 | -0.72 | 0 | 0 | -1.19 | 0 | -2.78 | -0.69 | -1.19 | +6.67 | 0 |
| lenient described J | 3.6% (0.9% to 6.2%) | 0.0% | 0.0% | 4.3% | 0.0% | 9.5% | 4.8% | 4.8% | 0.0% | 0.0% | 0.0% | 10.0% | 9.5% |
| lenient described B | 0.8% (-0.2% to 1.8%) | 0.3% | 0.0% | 0.7% | 0.0% | 5.3% | 2.1% | 0.3% | 0.0% | 0.0% | 0.0% | 0.9% | 0.3% |
| lenient described J-B | +2.76 (+0.53 to +4.99) | -0.25 | 0 | +3.62 | 0 | +4.23 | +2.65 | +4.46 | 0 | 0 | 0 | +9.13 | +9.26 |
| lenient updated J | 4.2% (1.2% to 7.2%) | 0.0% | 4.2% | 4.3% | 0.0% | 9.5% | 9.5% | 4.8% | 4.2% | 0.0% | 0.0% | 0.0% | 14.3% |
| lenient updated B | 0.9% (-0.1% to 2.0%) | 0.3% | 0.1% | 0.7% | 0.0% | 5.3% | 3.2% | 0.3% | 0.1% | 0.0% | 0.0% | 0.3% | 0.6% |
| lenient updated J-B | +3.32 (+0.76 to +5.88) | -0.25 | +4.05 | +3.62 | 0 | +4.23 | +6.35 | +4.46 | +4.05 | 0 | 0 | -0.34 | +13.64 |
| lenient stored J | 86.1% (82.1% to 90.2%) | 90.9% | 91.7% | 87.0% | 95.7% | 81.0% | 85.7% | 85.7% | 79.2% | 75.0% | 81.0% | 95.0% | 85.7% |
| lenient stored B | 85.6% (81.2% to 89.9%) | 90.9% | 91.7% | 87.0% | 95.7% | 81.0% | 85.7% | 81.7% | 75.7% | 75.7% | 81.0% | 95.0% | 85.7% |
| lenient stored J-B | +0.56 (-0.39 to +1.51) | 0 | 0 | 0 | 0 | 0 | 0 | +3.97 | +3.47 | -0.69 | 0 | 0 | 0 |

### 3B mix

| Measure | Mean and 95% interval | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| G | 1.4% (-4.8% to 7.7%) | 0.0% | 4.3% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| updated | 70.2% (-3.2% to 143.6%) | 69.6% | 100.0% | 40.9% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main updated J | 70.2% (-3.2% to 143.6%) | 69.6% | 100.0% | 40.9% |
| main updated B | 67.7% (-12.5% to 147.8%) | 67.5% | 100.0% | 35.5% |
| main updated J-B | +2.49 (-4.35 to +9.34) | +2.03 | 0 | +5.45 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient updated J | 70.2% (-3.2% to 143.6%) | 69.6% | 100.0% | 40.9% |
| lenient updated B | 67.7% (-12.5% to 147.8%) | 67.5% | 100.0% | 35.5% |
| lenient updated J-B | +2.49 (-4.35 to +9.34) | +2.03 | 0 | +5.45 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 |

### 3B changing

| Measure | Mean and 95% interval | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| L | 2.8% (-3.3% to 8.9%) | 4.3% | 0.0% | 4.2% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| updated | 62.3% (5.4% to 119.1%) | 82.6% | 66.7% | 37.5% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main updated J | 62.3% (5.4% to 119.1%) | 82.6% | 66.7% | 37.5% |
| main updated B | 61.5% (8.8% to 114.3%) | 79.7% | 66.7% | 38.2% |
| main updated J-B | +0.73 (-4.00 to +5.47) | +2.90 | 0 | -0.69 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient updated J | 62.3% (5.4% to 119.1%) | 82.6% | 66.7% | 37.5% |
| lenient updated B | 61.5% (8.8% to 114.3%) | 79.7% | 66.7% | 38.2% |
| lenient updated J-B | +0.73 (-4.00 to +5.47) | +2.90 | 0 | -0.69 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 |

### 1.5B match

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 33.8% (29.7% to 37.9%) | 39.1% | 33.3% | 45.5% | 34.8% | 26.1% | 43.5% | 30.4% | 27.3% | 36.4% | 33.3% | 26.1% | 30.0% |
| C | 18.7% (14.9% to 22.6%) | 26.1% | 12.5% | 27.3% | 17.4% | 8.7% | 17.4% | 26.1% | 18.2% | 13.6% | 25.0% | 17.4% | 15.0% |
| G | 33.5% (28.4% to 38.6%) | 30.4% | 29.2% | 31.8% | 39.1% | 34.8% | 21.7% | 39.1% | 40.9% | 36.4% | 45.8% | 17.4% | 35.0% |
| literal | 52.2% (41.8% to 62.5%) | 52.2% | 79.2% | 77.3% | 30.4% | 56.5% | 39.1% | 60.9% | 59.1% | 54.5% | 45.8% | 26.1% | 45.0% |
| described | 13.6% (10.0% to 17.1%) | 17.4% | 12.5% | 18.2% | 13.0% | 8.7% | 0.0% | 17.4% | 18.2% | 13.6% | 20.8% | 13.0% | 10.0% |
| updated | 27.0% (20.6% to 33.4%) | 34.8% | 16.7% | 27.3% | 30.4% | 8.7% | 30.4% | 30.4% | 40.9% | 13.6% | 29.2% | 21.7% | 40.0% |
| stored | 46.9% (35.1% to 58.8%) | 56.5% | 79.2% | 77.3% | 21.7% | 56.5% | 21.7% | 52.2% | 45.5% | 45.5% | 37.5% | 34.8% | 35.0% |
| different | 20.3% (15.8% to 24.8%) | 21.7% | 12.5% | 27.3% | 21.7% | 8.7% | 26.1% | 26.1% | 31.8% | 13.6% | 20.8% | 13.0% | 20.0% |
| family | 15.5% (11.3% to 19.6%) | 21.7% | 16.7% | 18.2% | 13.0% | 8.7% | 0.0% | 17.4% | 18.2% | 13.6% | 25.0% | 13.0% | 20.0% |
| main J | 11.3% (7.4% to 15.3%) | 17.4% | 12.5% | 18.2% | 4.3% | 8.7% | 0.0% | 17.4% | 18.2% | 9.1% | 16.7% | 8.7% | 5.0% |
| main B | 2.8% (1.8% to 3.9%) | 3.1% | 1.9% | 4.0% | 2.4% | 0.8% | 1.9% | 4.5% | 6.4% | 1.5% | 4.2% | 1.2% | 1.9% |
| main J-B | +8.52 (+5.21 to +11.84) | +14.28 | +10.65 | +14.14 | +1.93 | +7.86 | -1.93 | +12.89 | +11.77 | +7.61 | +12.50 | +7.49 | +3.09 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 11.7% (7.4% to 16.1%) | 17.4% | 12.5% | 22.7% | 4.3% | 8.7% | 0.0% | 17.4% | 18.2% | 9.1% | 16.7% | 8.7% | 5.0% |
| lenient B | 3.2% (1.8% to 4.5%) | 3.4% | 1.9% | 5.2% | 2.4% | 0.8% | 1.9% | 4.5% | 8.3% | 2.2% | 4.2% | 1.2% | 1.9% |
| lenient J-B | +8.57 (+5.04 to +12.10) | +14.04 | +10.65 | +17.55 | +1.93 | +7.86 | -1.93 | +12.89 | +9.88 | +6.85 | +12.50 | +7.49 | +3.09 |
| extract J | 12.8% (8.2% to 17.5%) | 21.7% | 12.5% | 22.7% | 8.7% | 8.7% | 0.0% | 21.7% | 18.2% | 9.1% | 16.7% | 8.7% | 5.0% |
| extract B | 3.5% (2.1% to 4.9%) | 3.7% | 1.9% | 5.2% | 4.3% | 1.1% | 1.9% | 5.5% | 8.3% | 2.6% | 4.5% | 1.2% | 1.9% |
| extract J-B | +9.30 (+5.44 to +13.15) | +18.04 | +10.65 | +17.55 | +4.35 | +7.62 | -1.93 | +16.19 | +9.88 | +6.48 | +12.15 | +7.49 | +3.09 |
| main literal J | 52.2% (41.8% to 62.5%) | 52.2% | 79.2% | 77.3% | 30.4% | 56.5% | 39.1% | 60.9% | 59.1% | 54.5% | 45.8% | 26.1% | 45.0% |
| main literal B | 49.1% (38.4% to 59.7%) | 56.8% | 79.2% | 77.3% | 32.5% | 49.8% | 31.0% | 59.1% | 49.9% | 45.6% | 43.4% | 29.6% | 34.6% |
| main literal J-B | +3.12 (-0.28 to +6.52) | -4.64 | 0 | 0 | -2.03 | +6.76 | +8.12 | +1.80 | +9.19 | +8.97 | +2.43 | -3.55 | +10.39 |
| main described J | 13.6% (10.0% to 17.1%) | 17.4% | 12.5% | 18.2% | 13.0% | 8.7% | 0.0% | 17.4% | 18.2% | 13.6% | 20.8% | 13.0% | 10.0% |
| main described B | 3.5% (2.3% to 4.8%) | 3.1% | 3.2% | 4.0% | 4.3% | 0.8% | 1.9% | 4.5% | 6.4% | 2.2% | 7.6% | 1.3% | 2.7% |
| main described J-B | +10.05 (+7.21 to +12.88) | +14.28 | +9.26 | +14.14 | +8.70 | +7.86 | -1.93 | +12.89 | +11.77 | +11.41 | +13.19 | +11.71 | +7.26 |
| main updated J | 27.0% (20.6% to 33.4%) | 34.8% | 16.7% | 27.3% | 30.4% | 8.7% | 30.4% | 30.4% | 40.9% | 13.6% | 29.2% | 21.7% | 40.0% |
| main updated B | 9.7% (5.7% to 13.7%) | 7.9% | 3.9% | 9.6% | 11.3% | 0.8% | 9.7% | 14.1% | 24.0% | 4.3% | 11.8% | 3.7% | 14.7% |
| main updated J-B | +17.36 (+13.80 to +20.92) | +26.90 | +12.73 | +17.68 | +19.11 | +7.86 | +20.70 | +16.38 | +16.90 | +9.33 | +17.36 | +18.06 | +25.31 |
| main stored J | 46.9% (35.1% to 58.8%) | 56.5% | 79.2% | 77.3% | 21.7% | 56.5% | 21.7% | 52.2% | 45.5% | 45.5% | 37.5% | 34.8% | 35.0% |
| main stored B | 41.6% (30.1% to 53.0%) | 53.3% | 77.1% | 71.2% | 23.8% | 41.6% | 19.5% | 49.0% | 34.4% | 36.3% | 33.6% | 32.6% | 26.7% |
| main stored J-B | +5.36 (+2.36 to +8.36) | +3.21 | +2.08 | +6.06 | -2.03 | +14.96 | +2.26 | +3.16 | +11.07 | +9.19 | +3.94 | +2.17 | +8.28 |
| lenient literal J | 52.2% (41.8% to 62.5%) | 52.2% | 79.2% | 77.3% | 30.4% | 56.5% | 39.1% | 60.9% | 59.1% | 54.5% | 45.8% | 26.1% | 45.0% |
| lenient literal B | 49.1% (38.4% to 59.7%) | 56.8% | 79.2% | 77.3% | 32.5% | 49.8% | 31.0% | 59.1% | 49.9% | 45.6% | 43.4% | 29.6% | 34.6% |
| lenient literal J-B | +3.12 (-0.28 to +6.52) | -4.64 | 0 | 0 | -2.03 | +6.76 | +8.12 | +1.80 | +9.19 | +8.97 | +2.43 | -3.55 | +10.39 |
| lenient described J | 14.0% (10.1% to 17.8%) | 17.4% | 12.5% | 22.7% | 13.0% | 8.7% | 0.0% | 17.4% | 18.2% | 13.6% | 20.8% | 13.0% | 10.0% |
| lenient described B | 3.9% (2.4% to 5.3%) | 3.4% | 3.2% | 5.2% | 4.3% | 0.8% | 1.9% | 4.5% | 8.3% | 3.0% | 7.6% | 1.3% | 2.7% |
| lenient described J-B | +10.09 (+7.05 to +13.13) | +14.04 | +9.26 | +17.55 | +8.70 | +7.86 | -1.93 | +12.89 | +9.88 | +10.65 | +13.19 | +11.71 | +7.26 |
| lenient updated J | 28.9% (22.4% to 35.4%) | 39.1% | 16.7% | 31.8% | 30.4% | 8.7% | 30.4% | 30.4% | 45.5% | 22.7% | 29.2% | 21.7% | 40.0% |
| lenient updated B | 10.9% (5.9% to 15.8%) | 9.0% | 3.9% | 10.7% | 11.3% | 0.8% | 9.7% | 14.1% | 31.6% | 8.9% | 11.8% | 3.7% | 14.7% |
| lenient updated J-B | +18.04 (+14.26 to +21.81) | +30.16 | +12.73 | +21.09 | +19.11 | +7.86 | +20.70 | +16.38 | +13.87 | +13.80 | +17.36 | +18.06 | +25.31 |
| lenient stored J | 46.9% (35.1% to 58.8%) | 56.5% | 79.2% | 77.3% | 21.7% | 56.5% | 21.7% | 52.2% | 45.5% | 45.5% | 37.5% | 34.8% | 35.0% |
| lenient stored B | 41.6% (30.1% to 53.0%) | 53.3% | 77.1% | 71.2% | 23.8% | 41.6% | 19.5% | 49.0% | 34.4% | 36.3% | 33.6% | 32.6% | 26.7% |
| lenient stored J-B | +5.36 (+2.36 to +8.36) | +3.21 | +2.08 | +6.06 | -2.03 | +14.96 | +2.26 | +3.16 | +11.07 | +9.19 | +3.94 | +2.17 | +8.28 |

### 1.5B when

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 31.1% (21.8% to 40.3%) | 56.5% | 41.7% | 27.3% | 13.0% | 39.1% | 13.0% | 26.1% | 18.2% | 22.7% | 54.2% | 26.1% | 35.0% |
| C | 13.1% (7.4% to 18.7%) | 30.4% | 20.8% | 22.7% | 8.7% | 21.7% | 8.7% | 8.7% | 4.5% | 9.1% | 12.5% | 8.7% | 0.0% |
| G | 21.8% (14.7% to 28.9%) | 26.1% | 37.5% | 40.9% | 8.7% | 21.7% | 13.0% | 26.1% | 13.6% | 13.6% | 29.2% | 26.1% | 5.0% |
| literal | 16.7% (6.2% to 27.2%) | 17.4% | 50.0% | 50.0% | 8.7% | 13.0% | 8.7% | 13.0% | 0.0% | 18.2% | 12.5% | 8.7% | 0.0% |
| described | 7.3% (4.3% to 10.2%) | 17.4% | 8.3% | 9.1% | 8.7% | 13.0% | 4.3% | 4.3% | 4.5% | 4.5% | 4.2% | 8.7% | 0.0% |
| updated | 69.6% (61.6% to 77.7%) | 87.0% | 41.7% | 54.5% | 82.6% | 78.3% | 65.2% | 73.9% | 63.6% | 72.7% | 66.7% | 69.6% | 80.0% |
| stored | 8.3% (2.0% to 14.6%) | 17.4% | 29.2% | 22.7% | 0.0% | 8.7% | 0.0% | 0.0% | 0.0% | 9.1% | 4.2% | 8.7% | 0.0% |
| different | 15.2% (10.7% to 19.7%) | 26.1% | 25.0% | 13.6% | 13.0% | 17.4% | 21.7% | 17.4% | 9.1% | 13.6% | 12.5% | 13.0% | 0.0% |
| family | 10.9% (5.9% to 15.8%) | 26.1% | 8.3% | 18.2% | 13.0% | 17.4% | 4.3% | 4.3% | 4.5% | 4.5% | 12.5% | 17.4% | 0.0% |
| main J | 3.3% (0.6% to 5.9%) | 13.0% | 0.0% | 4.5% | 0.0% | 8.7% | 0.0% | 0.0% | 0.0% | 4.5% | 4.2% | 4.3% | 0.0% |
| main B | 1.7% (0.5% to 2.9%) | 4.9% | 3.0% | 4.5% | 0.2% | 1.7% | 0.0% | 0.2% | 0.0% | 0.8% | 1.3% | 4.2% | 0.0% |
| main J-B | +1.54 (-0.55 to +3.63) | +8.18 | -3.01 | 0 | -0.24 | +7.00 | 0 | -0.24 | 0 | +3.75 | +2.89 | +0.17 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 3.3% (0.6% to 5.9%) | 13.0% | 0.0% | 4.5% | 0.0% | 8.7% | 0.0% | 0.0% | 0.0% | 4.5% | 4.2% | 4.3% | 0.0% |
| lenient B | 1.8% (0.6% to 3.1%) | 4.9% | 4.2% | 4.5% | 0.2% | 1.7% | 0.0% | 0.2% | 0.0% | 0.8% | 1.3% | 4.2% | 0.0% |
| lenient J-B | +1.45 (-0.75 to +3.64) | +8.18 | -4.17 | 0 | -0.24 | +7.00 | 0 | -0.24 | 0 | +3.75 | +2.89 | +0.17 | 0 |
| extract J | 3.6% (1.0% to 6.2%) | 13.0% | 0.0% | 4.5% | 0.0% | 8.7% | 0.0% | 4.3% | 0.0% | 4.5% | 4.2% | 4.3% | 0.0% |
| extract B | 2.0% (0.7% to 3.3%) | 5.8% | 4.2% | 4.5% | 0.2% | 1.9% | 0.0% | 1.0% | 0.0% | 0.8% | 1.3% | 4.2% | 0.0% |
| extract J-B | +1.65 (-0.42 to +3.72) | +7.24 | -4.17 | 0 | -0.24 | +6.76 | 0 | +3.38 | 0 | +3.75 | +2.89 | +0.17 | 0 |
| main literal J | 16.7% (6.2% to 27.2%) | 17.4% | 50.0% | 50.0% | 8.7% | 13.0% | 8.7% | 13.0% | 0.0% | 18.2% | 12.5% | 8.7% | 0.0% |
| main literal B | 12.8% (4.1% to 21.4%) | 12.9% | 41.7% | 40.2% | 5.1% | 9.9% | 5.1% | 8.2% | 3.3% | 6.3% | 13.2% | 7.4% | 0.0% |
| main literal J-B | +3.93 (+1.11 to +6.74) | +4.52 | +8.33 | +9.85 | +3.62 | +3.14 | +3.62 | +4.83 | -3.29 | +11.88 | -0.69 | +1.30 | 0 |
| main described J | 7.3% (4.3% to 10.2%) | 17.4% | 8.3% | 9.1% | 8.7% | 13.0% | 4.3% | 4.3% | 4.5% | 4.5% | 4.2% | 8.7% | 0.0% |
| main described B | 2.9% (1.2% to 4.6%) | 8.2% | 4.2% | 4.9% | 4.2% | 2.0% | 0.5% | 1.4% | 0.5% | 1.3% | 1.3% | 6.5% | 0.0% |
| main described J-B | +4.34 (+2.45 to +6.22) | +9.14 | +4.17 | +4.17 | +4.48 | +11.00 | +3.86 | +2.90 | +4.04 | +3.20 | +2.89 | +2.19 | 0 |
| main updated J | 69.6% (61.6% to 77.7%) | 87.0% | 41.7% | 54.5% | 82.6% | 78.3% | 65.2% | 73.9% | 63.6% | 72.7% | 66.7% | 69.6% | 80.0% |
| main updated B | 61.1% (49.7% to 72.4%) | 87.0% | 25.2% | 38.3% | 82.6% | 72.9% | 58.4% | 63.3% | 55.2% | 55.2% | 52.3% | 65.6% | 77.0% |
| main updated J-B | +8.56 (+4.49 to +12.63) | 0 | +16.44 | +16.22 | 0 | +5.31 | +6.82 | +10.63 | +8.45 | +17.56 | +14.35 | +3.99 | +3.00 |
| main stored J | 8.3% (2.0% to 14.6%) | 17.4% | 29.2% | 22.7% | 0.0% | 8.7% | 0.0% | 0.0% | 0.0% | 9.1% | 4.2% | 8.7% | 0.0% |
| main stored B | 5.0% (0.1% to 10.0%) | 6.0% | 25.2% | 16.2% | 0.2% | 2.3% | 0.1% | 0.2% | 0.5% | 1.5% | 1.9% | 6.4% | 0.0% |
| main stored J-B | +3.28 (+0.79 to +5.77) | +11.44 | +3.94 | +6.53 | -0.24 | +6.40 | -0.12 | -0.24 | -0.55 | +7.57 | +2.31 | +2.31 | 0 |
| lenient literal J | 16.7% (6.2% to 27.2%) | 17.4% | 50.0% | 50.0% | 8.7% | 13.0% | 8.7% | 13.0% | 0.0% | 18.2% | 12.5% | 8.7% | 0.0% |
| lenient literal B | 12.8% (4.1% to 21.4%) | 12.9% | 41.7% | 40.2% | 5.1% | 9.9% | 5.1% | 8.2% | 3.3% | 6.3% | 13.2% | 7.4% | 0.0% |
| lenient literal J-B | +3.93 (+1.11 to +6.74) | +4.52 | +8.33 | +9.85 | +3.62 | +3.14 | +3.62 | +4.83 | -3.29 | +11.88 | -0.69 | +1.30 | 0 |
| lenient described J | 7.3% (4.3% to 10.2%) | 17.4% | 8.3% | 9.1% | 8.7% | 13.0% | 4.3% | 4.3% | 4.5% | 4.5% | 4.2% | 8.7% | 0.0% |
| lenient described B | 3.1% (1.4% to 4.8%) | 8.2% | 5.7% | 4.9% | 4.2% | 2.2% | 0.5% | 1.4% | 0.8% | 1.3% | 1.3% | 6.5% | 0.0% |
| lenient described J-B | +4.18 (+2.29 to +6.07) | +9.14 | +2.66 | +4.17 | +4.48 | +10.83 | +3.86 | +2.90 | +3.79 | +3.20 | +2.89 | +2.19 | 0 |
| lenient updated J | 71.1% (62.9% to 79.3%) | 87.0% | 41.7% | 54.5% | 82.6% | 82.6% | 65.2% | 78.3% | 68.2% | 72.7% | 70.8% | 69.6% | 80.0% |
| lenient updated B | 63.4% (52.5% to 74.4%) | 87.0% | 29.1% | 39.1% | 82.6% | 77.3% | 58.4% | 70.5% | 59.0% | 55.2% | 60.6% | 65.6% | 77.0% |
| lenient updated J-B | +7.66 (+4.07 to +11.25) | 0 | +12.62 | +15.47 | 0 | +5.31 | +6.82 | +7.73 | +9.21 | +17.56 | +10.19 | +3.99 | +3.00 |
| lenient stored J | 8.3% (2.0% to 14.6%) | 17.4% | 29.2% | 22.7% | 0.0% | 8.7% | 0.0% | 0.0% | 0.0% | 9.1% | 4.2% | 8.7% | 0.0% |
| lenient stored B | 5.0% (0.1% to 10.0%) | 6.0% | 25.2% | 16.2% | 0.2% | 2.3% | 0.1% | 0.2% | 0.5% | 1.5% | 1.9% | 6.4% | 0.0% |
| lenient stored J-B | +3.28 (+0.79 to +5.77) | +11.44 | +3.94 | +6.53 | -0.24 | +6.40 | -0.12 | -0.24 | -0.55 | +7.57 | +2.31 | +2.31 | 0 |

### 1.5B untrained

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| updated | 90.1% (86.6% to 93.6%) | 91.3% | 87.5% | 86.4% | 87.0% | 100.0% | 78.3% | 87.0% | 90.9% | 90.9% | 91.7% | 95.7% | 95.0% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main updated J | 90.1% (86.6% to 93.6%) | 91.3% | 87.5% | 86.4% | 87.0% | 100.0% | 78.3% | 87.0% | 90.9% | 90.9% | 91.7% | 95.7% | 95.0% |
| main updated B | 90.1% (86.6% to 93.6%) | 91.3% | 87.5% | 86.4% | 87.0% | 100.0% | 78.3% | 87.0% | 90.9% | 90.9% | 91.7% | 95.7% | 95.0% |
| main updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient updated J | 90.1% (86.6% to 93.6%) | 91.3% | 87.5% | 86.4% | 87.0% | 100.0% | 78.3% | 87.0% | 90.9% | 90.9% | 91.7% | 95.7% | 95.0% |
| lenient updated B | 90.1% (86.6% to 93.6%) | 91.3% | 87.5% | 86.4% | 87.0% | 100.0% | 78.3% | 87.0% | 90.9% | 90.9% | 91.7% | 95.7% | 95.0% |
| lenient updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 1.5B text

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 39.8% (32.9% to 46.6%) | 69.6% | 29.2% | 36.4% | 34.8% | 34.8% | 34.8% | 43.5% | 36.4% | 40.9% | 29.2% | 47.8% | 40.0% |
| C | 16.4% (10.9% to 21.8%) | 26.1% | 8.3% | 13.6% | 17.4% | 17.4% | 8.7% | 30.4% | 4.5% | 18.2% | 25.0% | 21.7% | 5.0% |
| G | 60.5% (53.8% to 67.2%) | 65.2% | 62.5% | 50.0% | 39.1% | 78.3% | 65.2% | 65.2% | 50.0% | 63.6% | 70.8% | 60.9% | 55.0% |
| literal | 48.4% (44.5% to 52.3%) | 47.8% | 45.8% | 50.0% | 47.8% | 43.5% | 47.8% | 47.8% | 50.0% | 50.0% | 45.8% | 39.1% | 65.0% |
| described | 9.1% (4.6% to 13.5%) | 21.7% | 4.2% | 9.1% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| updated | 11.7% (7.4% to 15.9%) | 21.7% | 8.3% | 9.1% | 4.3% | 21.7% | 4.3% | 21.7% | 9.1% | 13.6% | 12.5% | 8.7% | 5.0% |
| stored | 67.7% (62.4% to 73.0%) | 69.6% | 66.7% | 68.2% | 60.9% | 69.6% | 78.3% | 60.9% | 63.6% | 63.6% | 79.2% | 52.2% | 80.0% |
| different | 10.2% (6.1% to 14.3%) | 21.7% | 8.3% | 13.6% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 5.0% |
| family | 9.1% (4.6% to 13.5%) | 21.7% | 4.2% | 9.1% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| main J | 8.7% (4.2% to 13.2%) | 21.7% | 4.2% | 4.5% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| main B | 4.5% (2.5% to 6.5%) | 10.7% | 2.7% | 2.9% | 5.4% | 4.5% | 1.0% | 10.1% | 1.9% | 4.8% | 6.1% | 2.4% | 2.1% |
| main J-B | +4.16 (+1.35 to +6.96) | +11.01 | +1.50 | +1.64 | -1.04 | +8.59 | +3.38 | +11.61 | +2.65 | +4.33 | +6.37 | +1.93 | -2.08 |
| strict J | 8.7% (4.2% to 13.2%) | 21.7% | 4.2% | 4.5% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| strict B | 4.5% (2.5% to 6.5%) | 10.7% | 2.7% | 2.9% | 5.4% | 4.5% | 1.0% | 10.1% | 1.9% | 4.8% | 6.1% | 2.4% | 2.1% |
| strict J-B | +4.16 (+1.35 to +6.96) | +11.01 | +1.50 | +1.64 | -1.04 | +8.59 | +3.38 | +11.61 | +2.65 | +4.33 | +6.37 | +1.93 | -2.08 |
| lenient J | 8.7% (4.2% to 13.2%) | 21.7% | 4.2% | 4.5% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| lenient B | 4.5% (2.5% to 6.5%) | 10.7% | 2.7% | 2.9% | 5.4% | 4.5% | 1.0% | 10.1% | 1.9% | 4.8% | 6.1% | 2.4% | 2.1% |
| lenient J-B | +4.16 (+1.35 to +6.96) | +11.01 | +1.50 | +1.64 | -1.04 | +8.59 | +3.38 | +11.61 | +2.65 | +4.33 | +6.37 | +1.93 | -2.08 |
| extract J | 8.7% (4.2% to 13.2%) | 21.7% | 4.2% | 4.5% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| extract B | 4.5% (2.5% to 6.5%) | 10.7% | 2.7% | 2.9% | 5.4% | 4.5% | 1.0% | 10.1% | 1.9% | 4.8% | 6.1% | 2.4% | 2.1% |
| extract J-B | +4.16 (+1.35 to +6.96) | +11.01 | +1.50 | +1.64 | -1.04 | +8.59 | +3.38 | +11.61 | +2.65 | +4.33 | +6.37 | +1.93 | -2.08 |
| main literal J | 48.4% (44.5% to 52.3%) | 47.8% | 45.8% | 50.0% | 47.8% | 43.5% | 47.8% | 47.8% | 50.0% | 50.0% | 45.8% | 39.1% | 65.0% |
| main literal B | 48.4% (44.6% to 52.2%) | 48.6% | 46.5% | 50.0% | 51.7% | 44.3% | 50.0% | 51.0% | 43.6% | 51.2% | 40.2% | 41.3% | 62.5% |
| main literal J-B | -0.03 (-2.10 to +2.04) | -0.72 | -0.69 | 0 | -3.91 | -0.82 | -2.17 | -3.14 | +6.36 | -1.21 | +5.67 | -2.17 | +2.50 |
| main described J | 9.1% (4.6% to 13.5%) | 21.7% | 4.2% | 9.1% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| main described B | 5.3% (3.1% to 7.5%) | 12.2% | 2.7% | 4.8% | 5.7% | 4.6% | 1.0% | 11.3% | 3.2% | 6.0% | 6.1% | 3.6% | 2.1% |
| main described J-B | +3.80 (+1.18 to +6.43) | +9.57 | +1.50 | +4.29 | -1.39 | +8.42 | +3.38 | +10.41 | +1.39 | +3.07 | +6.37 | +0.72 | -2.08 |
| main updated J | 11.7% (7.4% to 15.9%) | 21.7% | 8.3% | 9.1% | 4.3% | 21.7% | 4.3% | 21.7% | 9.1% | 13.6% | 12.5% | 8.7% | 5.0% |
| main updated B | 8.1% (5.2% to 11.0%) | 14.3% | 3.8% | 3.7% | 10.4% | 8.7% | 1.0% | 16.0% | 7.6% | 6.9% | 11.7% | 8.7% | 4.6% |
| main updated J-B | +3.58 (+0.54 to +6.62) | +7.39 | +4.51 | +5.43 | -6.09 | +13.07 | +3.38 | +5.75 | +1.52 | +6.75 | +0.81 | 0 | +0.42 |
| main stored J | 67.7% (62.4% to 73.0%) | 69.6% | 66.7% | 68.2% | 60.9% | 69.6% | 78.3% | 60.9% | 63.6% | 63.6% | 79.2% | 52.2% | 80.0% |
| main stored B | 66.3% (60.7% to 71.8%) | 66.7% | 68.8% | 68.9% | 60.9% | 69.7% | 79.0% | 56.4% | 58.2% | 60.8% | 73.6% | 52.3% | 80.0% |
| main stored J-B | +1.44 (-0.24 to +3.12) | +2.90 | -2.08 | -0.76 | 0 | -0.17 | -0.72 | +4.42 | +5.45 | +2.83 | +5.56 | -0.14 | 0 |
| lenient literal J | 48.4% (44.5% to 52.3%) | 47.8% | 45.8% | 50.0% | 47.8% | 43.5% | 47.8% | 47.8% | 50.0% | 50.0% | 45.8% | 39.1% | 65.0% |
| lenient literal B | 48.4% (44.6% to 52.2%) | 48.6% | 46.5% | 50.0% | 51.7% | 44.3% | 50.0% | 51.0% | 43.6% | 51.2% | 40.2% | 41.3% | 62.5% |
| lenient literal J-B | -0.03 (-2.10 to +2.04) | -0.72 | -0.69 | 0 | -3.91 | -0.82 | -2.17 | -3.14 | +6.36 | -1.21 | +5.67 | -2.17 | +2.50 |
| lenient described J | 9.1% (4.6% to 13.5%) | 21.7% | 4.2% | 9.1% | 4.3% | 13.0% | 4.3% | 21.7% | 4.5% | 9.1% | 12.5% | 4.3% | 0.0% |
| lenient described B | 5.3% (3.1% to 7.5%) | 12.2% | 2.7% | 4.8% | 5.7% | 4.6% | 1.0% | 11.3% | 3.2% | 6.0% | 6.1% | 3.6% | 2.1% |
| lenient described J-B | +3.80 (+1.18 to +6.43) | +9.57 | +1.50 | +4.29 | -1.39 | +8.42 | +3.38 | +10.41 | +1.39 | +3.07 | +6.37 | +0.72 | -2.08 |
| lenient updated J | 11.7% (7.4% to 15.9%) | 21.7% | 8.3% | 9.1% | 4.3% | 21.7% | 4.3% | 21.7% | 9.1% | 13.6% | 12.5% | 8.7% | 5.0% |
| lenient updated B | 8.1% (5.2% to 11.0%) | 14.3% | 3.8% | 3.7% | 10.4% | 8.7% | 1.0% | 16.0% | 7.6% | 6.9% | 11.7% | 8.7% | 4.6% |
| lenient updated J-B | +3.58 (+0.54 to +6.62) | +7.39 | +4.51 | +5.43 | -6.09 | +13.07 | +3.38 | +5.75 | +1.52 | +6.75 | +0.81 | 0 | +0.42 |
| lenient stored J | 67.7% (62.4% to 73.0%) | 69.6% | 66.7% | 68.2% | 60.9% | 69.6% | 78.3% | 60.9% | 63.6% | 63.6% | 79.2% | 52.2% | 80.0% |
| lenient stored B | 66.3% (60.7% to 71.8%) | 66.7% | 68.8% | 68.9% | 60.9% | 69.7% | 79.0% | 56.4% | 58.2% | 60.8% | 73.6% | 52.3% | 80.0% |
| lenient stored J-B | +1.44 (-0.24 to +3.12) | +2.90 | -2.08 | -0.76 | 0 | -0.17 | -0.72 | +4.42 | +5.45 | +2.83 | +5.56 | -0.14 | 0 |

### 1.5B unseen

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| updated | 26.0% (16.5% to 35.5%) | 18.2% | 12.5% | 34.8% | 43.5% | 9.5% | 28.6% | 19.0% | 50.0% | 33.3% | 4.8% | 15.0% | 42.9% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main updated J | 26.0% (16.5% to 35.5%) | 18.2% | 12.5% | 34.8% | 43.5% | 9.5% | 28.6% | 19.0% | 50.0% | 33.3% | 4.8% | 15.0% | 42.9% |
| main updated B | 12.0% (4.5% to 19.6%) | 4.9% | 0.8% | 10.6% | 24.0% | 2.4% | 12.4% | 2.1% | 35.0% | 19.0% | 0.5% | 4.3% | 28.4% |
| main updated J-B | +13.98 (+10.62 to +17.34) | +13.27 | +11.69 | +24.21 | +19.50 | +7.14 | +16.17 | +16.90 | +15.05 | +14.35 | +4.23 | +10.73 | +14.50 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient updated J | 27.1% (17.8% to 36.4%) | 22.7% | 16.7% | 34.8% | 43.5% | 9.5% | 28.6% | 19.0% | 50.0% | 37.5% | 4.8% | 15.0% | 42.9% |
| lenient updated B | 12.5% (5.0% to 20.0%) | 6.4% | 1.3% | 10.6% | 24.0% | 2.4% | 12.4% | 2.7% | 35.0% | 21.8% | 0.5% | 5.2% | 28.4% |
| lenient updated J-B | +14.54 (+11.15 to +17.93) | +16.36 | +15.39 | +24.21 | +19.50 | +7.14 | +16.17 | +16.37 | +15.05 | +15.74 | +4.23 | +9.79 | +14.50 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 1.5B read

| Measure | Mean and 95% interval | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| G | 0.7% (-0.8% to 2.2%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 8.3% | 0.0% | 0.0% | 0.0% |
| literal | 45.9% (34.7% to 57.1%) | 54.5% | 41.7% | 34.8% | 78.3% | 61.9% | 33.3% | 23.8% | 54.2% | 66.7% | 47.6% | 30.0% | 23.8% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| updated | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| stored | 86.6% (81.9% to 91.2%) | 90.9% | 87.5% | 78.3% | 95.7% | 95.2% | 90.5% | 76.2% | 79.2% | 79.2% | 95.2% | 90.0% | 81.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main literal J | 45.9% (34.7% to 57.1%) | 54.5% | 41.7% | 34.8% | 78.3% | 61.9% | 33.3% | 23.8% | 54.2% | 66.7% | 47.6% | 30.0% | 23.8% |
| main literal B | 45.0% (33.2% to 56.9%) | 53.6% | 41.7% | 30.6% | 79.0% | 61.9% | 34.9% | 15.3% | 54.2% | 64.6% | 49.2% | 30.0% | 25.5% |
| main literal J-B | +0.84 (-1.02 to +2.70) | +0.91 | 0 | +4.20 | -0.72 | 0 | -1.59 | +8.47 | 0 | +2.08 | -1.59 | 0 | -1.67 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main updated J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main updated B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| main updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main stored J | 86.6% (81.9% to 91.2%) | 90.9% | 87.5% | 78.3% | 95.7% | 95.2% | 90.5% | 76.2% | 79.2% | 79.2% | 95.2% | 90.0% | 81.0% |
| main stored B | 85.9% (80.9% to 90.9%) | 87.3% | 87.5% | 75.4% | 95.7% | 95.2% | 90.5% | 73.8% | 79.2% | 79.9% | 95.2% | 90.0% | 81.0% |
| main stored J-B | +0.69 (-0.22 to +1.59) | +3.64 | 0 | +2.90 | 0 | 0 | 0 | +2.38 | 0 | -0.69 | 0 | 0 | 0 |
| lenient literal J | 45.9% (34.7% to 57.1%) | 54.5% | 41.7% | 34.8% | 78.3% | 61.9% | 33.3% | 23.8% | 54.2% | 66.7% | 47.6% | 30.0% | 23.8% |
| lenient literal B | 45.0% (33.2% to 56.9%) | 53.6% | 41.7% | 30.6% | 79.0% | 61.9% | 34.9% | 15.3% | 54.2% | 64.6% | 49.2% | 30.0% | 25.5% |
| lenient literal J-B | +0.84 (-1.02 to +2.70) | +0.91 | 0 | +4.20 | -0.72 | 0 | -1.59 | +8.47 | 0 | +2.08 | -1.59 | 0 | -1.67 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient updated J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient updated B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lenient updated J-B | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lenient stored J | 86.6% (81.9% to 91.2%) | 90.9% | 87.5% | 78.3% | 95.7% | 95.2% | 90.5% | 76.2% | 79.2% | 79.2% | 95.2% | 90.0% | 81.0% |
| lenient stored B | 85.9% (80.9% to 90.9%) | 87.3% | 87.5% | 75.4% | 95.7% | 95.2% | 90.5% | 73.8% | 79.2% | 79.9% | 95.2% | 90.0% | 81.0% |
| lenient stored J-B | +0.69 (-0.22 to +1.59) | +3.64 | 0 | +2.90 | 0 | 0 | 0 | +2.38 | 0 | -0.69 | 0 | 0 | 0 |

### 1.5B mix

| Measure | Mean and 95% interval | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| L | 1.4% (-4.8% to 7.7%) | 4.3% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| updated | 57.5% (26.0% to 89.0%) | 43.5% | 60.9% | 68.2% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main updated J | 57.5% (26.0% to 89.0%) | 43.5% | 60.9% | 68.2% |
| main updated B | 57.5% (22.5% to 92.5%) | 41.3% | 64.3% | 67.0% |
| main updated J-B | -0.001757 (-7.39 to +7.39) | +2.17 | -3.39 | +1.21 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient updated J | 57.5% (26.0% to 89.0%) | 43.5% | 60.9% | 68.2% |
| lenient updated B | 57.5% (22.5% to 92.5%) | 41.3% | 64.3% | 67.0% |
| lenient updated J-B | -0.001757 (-7.39 to +7.39) | +2.17 | -3.39 | +1.21 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 |

### 1.5B changing

| Measure | Mean and 95% interval | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| L | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| G | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| literal | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| described | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| updated | 64.5% (14.8% to 114.2%) | 43.5% | 66.7% | 83.3% |
| stored | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| different | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| family | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main J-B | 0 (0 to 0) | 0 | 0 | 0 |
| strict J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| strict J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient J-B | 0 (0 to 0) | 0 | 0 | 0 |
| extract J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| extract J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| main updated J | 64.5% (14.8% to 114.2%) | 43.5% | 66.7% | 83.3% |
| main updated B | 64.8% (16.0% to 113.7%) | 44.2% | 67.0% | 83.3% |
| main updated J-B | -0.35 (-1.25 to +0.55) | -0.72 | -0.32 | 0 |
| main stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| main stored J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient literal J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient literal J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient described J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient described J-B | 0 (0 to 0) | 0 | 0 | 0 |
| lenient updated J | 64.5% (14.8% to 114.2%) | 43.5% | 66.7% | 83.3% |
| lenient updated B | 64.8% (16.0% to 113.7%) | 44.2% | 67.0% | 83.3% |
| lenient updated J-B | -0.35 (-1.25 to +0.55) | -0.72 | -0.32 | 0 |
| lenient stored J | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored B | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| lenient stored J-B | 0 (0 to 0) | 0 | 0 | 0 |
