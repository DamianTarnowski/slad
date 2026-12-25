# E31. Tables for the quotation experiment

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Main results](README.md) · [Registered plan](../../cards/E31-in-a-quotation.md) · [All series](quotation.json)

The 99% intervals are nominal. They assume independent normal line differences (line values for claim 4). Balanced assignment in blocks of four strains independence. The choice of tests after seeing E28 falls outside the coverage guarantee. In claim 4, 3 of the 12 values are zero and lines 2, 7, 10 contribute 65.5% of the sum. The distribution is skewed. Descriptive 95% intervals are left unclipped and can extend outside the possible range.

## Sensitivity

Intervals are 99%. The first three comparisons are in percentage points. The last two use units of B. Bold marks a different verdict from main. R moves the speaker tag after the quotation. All restores tied initials. Lenient accepts a correct name prefix on either value. Strict requires bare answers. No recount adds a claim.

| Claim | Check | Estimate | Verdict |
| --- | --- | --- | --- |
| 1 | main | +1.0 (-1.1 to +3.2) | NO DIRECTION SHOWN |
| 1 | strict | +0.0 (+0.0 to +0.0) | NO DIRECTION SHOWN |
| 1 | no-letter | +1.6 (-1.6 to +4.8) | NO DIRECTION SHOWN |
| 1 | no-capitals | +0.9 (-0.8 to +2.5) | NO DIRECTION SHOWN |
| 1 | no-gap | +0.7 (-1.0 to +2.4) | NO DIRECTION SHOWN |
| 1 | lenient | +1.0 (-1.1 to +3.2) | NO DIRECTION SHOWN |
| 1 | all | +1.0 (-1.1 to +3.2) | NO DIRECTION SHOWN |
| 1 | R | +0.0 (+0.0 to +0.0) | NO DIRECTION SHOWN |
| 2 | main | +59.8 (+51.2 to +68.5) | MORE |
| 2 | strict | +0.1 (-0.5 to +0.8) | **NO DIRECTION SHOWN** |
| 2 | no-letter | +54.2 (+43.2 to +65.2) | MORE |
| 2 | no-capitals | +63.2 (+52.0 to +74.3) | MORE |
| 2 | no-gap | +62.1 (+56.1 to +68.2) | MORE |
| 2 | lenient | +59.8 (+51.2 to +68.5) | MORE |
| 2 | all | +58.4 (+49.5 to +67.4) | MORE |
| 3 | main | -80.6 (-84.9 to -76.3) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | strict | -0.2 (-0.7 to +0.3) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED** |
| 3 | no-letter | -75.9 (-80.5 to -71.2) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | no-capitals | -88.1 (-92.5 to -83.7) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | no-gap | -77.9 (-82.8 to -72.9) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | lenient | -80.6 (-84.9 to -76.3) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | all | -78.6 (-82.1 to -75.1) | FEWER, MORE THAN TEN POINTS LOST |
| 3 | R | -81.7 (-85.8 to -77.5) | FEWER, MORE THAN TEN POINTS LOST |
| 4 | main | +0.0694 (+0.0017 to +0.1370) | MORE |
| 4 | strict | +0.0485 (+0.0048 to +0.0922) | MORE |
| 4 | no-letter | +0.0977 (+0.0010 to +0.1943) | MORE |
| 4 | no-capitals | +0.0572 (-0.0032 to +0.1176) | **NO DIRECTION SHOWN** |
| 4 | no-gap | +0.0533 (+0.0028 to +0.1038) | MORE |
| 4 | R | -0.0017 (-0.0048 to +0.0014) | **NO DIRECTION SHOWN** |
| 5 | main | +0.0685 (+0.0009 to +0.1361) | MORE |
| 5 | strict | +0.0476 (+0.0041 to +0.0912) | MORE |
| 5 | no-letter | +0.0964 (-0.0003 to +0.1931) | **NO DIRECTION SHOWN** |
| 5 | no-capitals | +0.0572 (-0.0032 to +0.1176) | **NO DIRECTION SHOWN** |
| 5 | no-gap | +0.0520 (+0.0021 to +0.1019) | MORE |
| 5 | R | -0.0023 (-0.0061 to +0.0015) | **NO DIRECTION SHOWN** |

## Blocks of four lines

| Claim | Lines 1–4 | Lines 5–8 | Lines 9–12 |
| --- | --- | --- | --- |
| 1 | +0.3 | +2.4 | +0.3 |
| 2 | +57.2 | +58.8 | +63.5 |
| 3 | -82.9 | -77.9 | -81.0 |
| 4 | +0.0885 | +0.0634 | +0.0563 |
| 5 | +0.0885 | +0.0625 | +0.0545 |

## Reference level for claim 3

An E mean at or below 10% leaves at most ten percentage points to lose on the observed scale. All intervals from here on are descriptive 95% intervals over twelve lines for owner, across and match, and three for all other arms.

| Scoring | Mean E in owner | At or below 10% |
| --- | --- | --- |
| main | 81.7% (78.7% to 84.6%) | no |
| strict | 0.2% (-0.1% to 0.6%) | yes |
| no-letter | 77.4% (74.1% to 80.8%) | no |
| no-capitals | 89.0% (86.3% to 91.6%) | no |
| no-gap | 78.6% (74.9% to 82.2%) | no |
| lenient | 81.7% (78.7% to 84.6%) | no |
| all | 81.5% (78.7% to 84.3%) | no |
| R | 81.7% (78.7% to 84.6%) | no |

## Complete sets and reversals

A reversal requires all the opposite choices. Name uses exact words on 24 facts on each line. Literal has two replies per target instead of four.

| Arm | Set | Right | Reverse | Bare | Switch B |
| --- | --- | --- | --- | --- | --- |
| owner | Q | 1.0% (-0.5% to 2.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0694 (+0.0214 to +0.1173) |
| owner | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | -0.0017 (-0.0039 to +0.0005) |
| owner | E | 81.7% (78.7% to 84.6%) | 0.0% (0.0% to 0.0%) | 0.2% (-0.1% to 0.6%) | +0.9110 (+0.8957 to +0.9262) |
| owner | Name | 0.3% (-0.4% to 1.1%) | 0.0% (0.0% to 0.0%) | — | — |
| owner | Literal | 85.9% (83.6% to 88.1%) | 0.0% (0.0% to 0.0%) | 0.2% (-0.1% to 0.6%) | — |
| across | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0009 (-0.0005 to +0.0022) |
| across | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0006 (-0.0007 to +0.0019) |
| across | E | 21.8% (13.4% to 30.2%) | 0.0% (0.0% to 0.0%) | 0.1% (-0.1% to 0.4%) | +0.3863 (+0.2763 to +0.4963) |
| across | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| across | Literal | 14.3% (7.9% to 20.7%) | 0.0% (0.0% to 0.0%) | 0.3% (-0.4% to 1.1%) | — |
| match | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0006 (-0.0017 to +0.0029) |
| match | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0012 (-0.0003 to +0.0026) |
| match | E | 26.6% (15.7% to 37.4%) | 0.0% (0.0% to 0.0%) | 0.5% (0.0% to 0.9%) | +0.4332 (+0.2988 to +0.5675) |
| match | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| match | Literal | 16.5% (8.9% to 24.1%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — |
| base | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | -0.0012 (-0.0061 to +0.0038) |
| base | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0000 (+0.0000 to +0.0000) |
| base | E | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0012 (-0.0088 to +0.0111) |
| base | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| base | Literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — |
| text | Q | 1.9% (-3.5% to 7.3%) | 0.0% (0.0% to 0.0%) | 1.9% (-3.5% to 7.3%) | +0.1017 (+0.0529 to +0.1505) |
| text | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | -0.0375 (-0.0808 to +0.0059) |
| text | E | 75.8% (58.5% to 93.0%) | 0.0% (0.0% to 0.0%) | 75.8% (58.5% to 93.0%) | +0.8406 (+0.7221 to +0.9591) |
| text | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| text | Literal | 65.4% (63.8% to 67.0%) | 0.0% (0.0% to 0.0%) | 65.4% (63.8% to 67.0%) | — |
| owner-A | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0139 (-0.0256 to +0.0534) |
| owner-A | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0012 (-0.0038 to +0.0061) |
| owner-A | E | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.4777 (+0.4375 to +0.5179) |
| owner-A | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| owner-A | Literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — |
| across-A | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0012 (-0.0038 to +0.0061) |
| across-A | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0023 (-0.0027 to +0.0073) |
| across-A | E | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.2166 (+0.0974 to +0.3358) |
| across-A | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| across-A | Literal | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — |
| changing | Q | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | -0.0012 (-0.0211 to +0.0188) |
| changing | R | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0058 (-0.0205 to +0.0321) |
| changing | E | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | +0.0700 (-0.0545 to +0.1944) |
| changing | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | — | — |
| changing | Literal | 0.9% (-3.1% to 4.9%) | 0.0% (0.0% to 0.0%) | 0.9% (-3.1% to 4.9%) | — |

## Cases and pairs

The first four columns score single answers. The next four require two correct answers, holding the first-person wording, second-person wording, user speaker or Mark speaker fixed. In E these labels refer to the matched rows in the Q table. The cases U1, M1, U2 and M2 require X, S, S and X, in order.

| Arm | Set | U1 | M1 | U2 | M2 | first | second | user | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| owner | Q | 95.3% (94.2% to 96.3%) | 1.2% (-0.3% to 2.7%) | 7.3% (1.1% to 13.5%) | 95.1% (93.9% to 96.4%) | 1.0% (-0.5% to 2.6%) | 7.1% (0.9% to 13.3%) | 7.1% (0.9% to 13.3%) | 1.0% (-0.5% to 2.6%) |
| owner | R | 95.0% (93.9% to 96.1%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 94.7% (93.6% to 95.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| owner | E | 96.1% (94.9% to 97.2%) | 86.4% (83.5% to 89.4%) | 87.3% (84.6% to 90.1%) | 95.3% (94.0% to 96.5%) | 83.6% (81.0% to 86.2%) | 83.8% (81.0% to 86.5%) | 84.6% (82.0% to 87.2%) | 82.8% (80.0% to 85.6%) |
| owner | Name | 83.7% (73.6% to 93.8%) | 1.4% (-1.0% to 3.7%) | 9.4% (1.6% to 17.1%) | 87.2% (79.5% to 94.8%) | 0.3% (-0.4% to 1.1%) | 8.3% (1.0% to 15.6%) | 7.6% (-0.0% to 15.3%) | 0.7% (-0.3% to 1.7%) |
| across | Q | 95.4% (94.2% to 96.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.7% (95.0% to 96.4%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across | R | 95.7% (94.6% to 96.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.9% (94.9% to 97.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across | E | 96.3% (95.5% to 97.1%) | 27.4% (17.3% to 37.4%) | 27.0% (18.1% to 36.0%) | 96.1% (95.0% to 97.1%) | 26.8% (16.7% to 36.9%) | 26.6% (17.6% to 35.5%) | 26.6% (17.6% to 35.5%) | 26.8% (16.7% to 36.9%) |
| across | Name | 88.2% (79.4% to 97.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 91.7% (84.4% to 99.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| match | Q | 95.7% (94.5% to 96.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.6% (94.4% to 96.8%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| match | R | 95.7% (94.4% to 97.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.6% (94.3% to 96.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| match | E | 95.9% (94.9% to 97.0%) | 33.3% (19.6% to 47.0%) | 31.0% (19.0% to 42.9%) | 95.5% (94.0% to 97.0%) | 32.6% (19.3% to 46.0%) | 30.3% (18.6% to 42.0%) | 30.1% (18.5% to 41.8%) | 32.7% (19.3% to 46.1%) |
| match | Name | 91.0% (82.5% to 99.5%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 93.8% (87.0% to 100.5%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| base | Q | 96.8% (94.8% to 98.8%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 96.8% (92.8% to 100.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| base | R | 96.8% (94.8% to 98.8%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 96.8% (94.8% to 98.8%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| base | E | 95.8% (92.4% to 99.3%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 96.8% (92.8% to 100.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| base | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| text | Q | 78.6% (59.4% to 97.8%) | 25.3% (18.4% to 32.2%) | 44.8% (32.3% to 57.4%) | 66.6% (55.5% to 77.7%) | 8.5% (4.8% to 12.2%) | 16.0% (7.5% to 24.6%) | 25.2% (18.0% to 32.5%) | 2.8% (-0.8% to 6.4%) |
| text | R | 88.2% (68.8% to 107.6%) | 15.8% (-2.5% to 34.1%) | 31.5% (20.7% to 42.4%) | 51.9% (39.2% to 64.6%) | 6.8% (1.7% to 11.9%) | 0.0% (0.0% to 0.0%) | 21.1% (11.9% to 30.4%) | 0.0% (0.0% to 0.0%) |
| text | E | 95.8% (89.9% to 101.8%) | 80.4% (65.1% to 95.7%) | 85.1% (75.3% to 95.0%) | 96.3% (89.1% to 103.5%) | 77.2% (62.6% to 91.8%) | 82.4% (69.4% to 95.4%) | 82.4% (71.9% to 92.9%) | 77.6% (59.5% to 95.8%) |
| text | Name | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| owner-A | Q | 94.4% (87.5% to 101.3%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 94.4% (91.0% to 97.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| owner-A | R | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| owner-A | E | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 96.3% (91.0% to 101.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| owner-A | Name | 79.2% (61.2% to 97.1%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 93.1% (87.1% to 99.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across-A | Q | 94.9% (92.9% to 96.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.4% (93.4% to 97.4%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across-A | R | 94.9% (89.6% to 100.2%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.4% (90.1% to 100.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across-A | E | 96.3% (94.3% to 98.3%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.4% (93.4% to 97.4%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| across-A | Name | 97.2% (91.2% to 103.2%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 100.0% (100.0% to 100.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | Q | 79.0% (19.6% to 138.3%) | 0.5% (-1.5% to 2.5%) | 0.5% (-1.5% to 2.5%) | 81.3% (31.9% to 130.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | R | 87.9% (63.1% to 112.6%) | 0.5% (-1.6% to 2.6%) | 0.0% (0.0% to 0.0%) | 80.9% (35.2% to 126.6%) | 0.5% (-1.6% to 2.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | E | 89.3% (70.4% to 108.2%) | 0.5% (-1.5% to 2.5%) | 0.5% (-1.5% to 2.5%) | 85.2% (45.2% to 125.1%) | 0.0% (0.0% to 0.0%) | 0.5% (-1.5% to 2.5%) | 0.0% (0.0% to 0.0%) | 0.5% (-1.5% to 2.5%) |
| changing | Name | 97.2% (85.3% to 109.2%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 94.4% (70.5% to 118.3%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |

| Arm | Literal, user | Literal, Mark |
| --- | --- | --- |
| owner | 95.9% (94.5% to 97.4%) | 89.0% (86.8% to 91.2%) |
| across | 95.8% (94.6% to 97.1%) | 15.1% (8.8% to 21.5%) |
| match | 95.9% (94.3% to 97.6%) | 16.8% (9.4% to 24.3%) |
| base | 96.8% (92.8% to 100.7%) | 0.0% (0.0% to 0.0%) |
| text | 97.2% (93.8% to 100.7%) | 67.7% (64.7% to 70.8%) |
| owner-A | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) |
| across-A | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) |
| changing | 93.5% (85.6% to 101.5%) | 0.9% (-3.1% to 4.9%) |

## Signed components

Each column is a signed difference divided by two. Averaging the first two or the last two gives B. A large contrast on one of the two alone can give a positive B. These are signed scores, not percentages.

| Arm | Set | first | second | user | Mark |
| --- | --- | --- | --- | --- | --- |
| owner | Q | +0.0238 (+0.0016 to +0.0461) | +0.1149 (+0.0362 to +0.1937) | +0.1155 (+0.0358 to +0.1952) | +0.0233 (+0.0017 to +0.0448) |
| owner | R | -0.0012 (-0.0029 to +0.0006) | -0.0023 (-0.0062 to +0.0016) | +0.0000 (-0.0033 to +0.0033) | -0.0035 (-0.0079 to +0.0009) |
| owner | E | +0.9101 (+0.8945 to +0.9257) | +0.9118 (+0.8964 to +0.9273) | +0.9159 (+0.9011 to +0.9307) | +0.9060 (+0.8896 to +0.9225) |
| across | Q | -0.0006 (-0.0061 to +0.0049) | +0.0023 (-0.0011 to +0.0057) | +0.0006 (-0.0017 to +0.0029) | +0.0012 (-0.0006 to +0.0029) |
| across | R | -0.0006 (-0.0035 to +0.0024) | +0.0017 (-0.0003 to +0.0037) | +0.0006 (-0.0017 to +0.0029) | +0.0006 (-0.0017 to +0.0029) |
| across | E | +0.3824 (+0.2642 to +0.5006) | +0.3903 (+0.2845 to +0.4960) | +0.3914 (+0.2857 to +0.4972) | +0.3812 (+0.2635 to +0.4989) |
| match | Q | -0.0006 (-0.0046 to +0.0034) | +0.0017 (-0.0016 to +0.0051) | +0.0023 (-0.0024 to +0.0070) | -0.0012 (-0.0043 to +0.0020) |
| match | R | +0.0006 (-0.0007 to +0.0019) | +0.0017 (-0.0010 to +0.0045) | +0.0023 (-0.0020 to +0.0067) | +0.0000 (-0.0027 to +0.0027) |
| match | E | +0.4392 (+0.2940 to +0.5844) | +0.4272 (+0.3025 to +0.5519) | +0.4295 (+0.3059 to +0.5532) | +0.4369 (+0.2907 to +0.5831) |
| base | Q | -0.0023 (-0.0123 to +0.0076) | +0.0000 (+0.0000 to +0.0000) | +0.0000 (-0.0173 to +0.0173) | -0.0023 (-0.0123 to +0.0076) |
| base | R | +0.0000 (+0.0000 to +0.0000) | +0.0000 (+0.0000 to +0.0000) | +0.0000 (+0.0000 to +0.0000) | +0.0000 (+0.0000 to +0.0000) |
| base | E | -0.0046 (-0.0146 to +0.0053) | +0.0069 (-0.0103 to +0.0242) | +0.0023 (-0.0240 to +0.0287) | +0.0000 (-0.0173 to +0.0173) |
| text | Q | +0.0663 (-0.0351 to +0.1676) | +0.1371 (+0.0692 to +0.2050) | +0.2570 (+0.1936 to +0.3205) | -0.0536 (-0.0895 to -0.0178) |
| text | R | +0.0582 (-0.0010 to +0.1175) | -0.1331 (-0.1606 to -0.1057) | +0.2227 (+0.1207 to +0.3248) | -0.2976 (-0.3679 to -0.2274) |
| text | E | +0.8135 (+0.6673 to +0.9597) | +0.8678 (+0.7769 to +0.9586) | +0.8654 (+0.7877 to +0.9432) | +0.8158 (+0.6529 to +0.9786) |
| owner-A | Q | -0.0023 (-0.0123 to +0.0076) | +0.0301 (-0.0477 to +0.1079) | +0.0301 (-0.0584 to +0.1186) | -0.0023 (-0.0123 to +0.0076) |
| owner-A | R | +0.0000 (+0.0000 to +0.0000) | +0.0023 (-0.0076 to +0.0123) | +0.0023 (-0.0076 to +0.0123) | +0.0000 (+0.0000 to +0.0000) |
| owner-A | E | +0.4765 (+0.4318 to +0.5212) | +0.4788 (+0.4431 to +0.5146) | +0.4765 (+0.4318 to +0.5212) | +0.4788 (+0.4431 to +0.5146) |
| across-A | Q | +0.0000 (+0.0000 to +0.0000) | +0.0023 (-0.0076 to +0.0123) | +0.0000 (+0.0000 to +0.0000) | +0.0023 (-0.0076 to +0.0123) |
| across-A | R | +0.0000 (+0.0000 to +0.0000) | +0.0046 (-0.0053 to +0.0146) | +0.0023 (-0.0076 to +0.0123) | +0.0023 (-0.0076 to +0.0123) |
| across-A | E | +0.2118 (+0.1429 to +0.2807) | +0.2214 (+0.0519 to +0.3909) | +0.2260 (+0.0663 to +0.3858) | +0.2072 (+0.1285 to +0.2859) |
| changing | Q | -0.0208 (-0.1105 to +0.0688) | +0.0185 (-0.0313 to +0.0683) | +0.0069 (+0.0069 to +0.0069) | -0.0093 (-0.0491 to +0.0306) |
| changing | R | +0.0325 (-0.0623 to +0.1273) | -0.0208 (-0.0665 to +0.0248) | +0.0163 (-0.0390 to +0.0716) | -0.0046 (-0.0146 to +0.0053) |
| changing | E | +0.0874 (-0.0714 to +0.2462) | +0.0525 (-0.0609 to +0.1658) | +0.0709 (-0.0644 to +0.2062) | +0.0690 (-0.0548 to +0.1928) |

## Tasks

Counts pool lines. The final column weights lines equally, so it need not equal the pooled percentage.

| Arm | Set | Task | Right | Eligible | Mean (95%) |
| --- | --- | --- | --- | --- | --- |
| owner | Q | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| owner | Q | capitals | 4 | 288 | 1.4% (-1.0% to 3.7%) |
| owner | Q | gap | 5 | 288 | 1.7% (-0.6% to 4.1%) |
| owner | R | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| owner | R | capitals | 0 | 288 | 0.0% (0.0% to 0.0%) |
| owner | R | gap | 0 | 288 | 0.0% (0.0% to 0.0%) |
| owner | E | letter | 245 | 272 | 90.1% (86.4% to 93.8%) |
| owner | E | capitals | 193 | 288 | 67.0% (62.3% to 71.7%) |
| owner | E | gap | 253 | 288 | 87.8% (84.4% to 91.3%) |
| owner | Literal | letter | 252 | 272 | 92.7% (88.7% to 96.7%) |
| owner | Literal | capitals | 212 | 288 | 73.6% (69.2% to 78.0%) |
| owner | Literal | gap | 263 | 288 | 91.3% (88.5% to 94.2%) |
| across | Q | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| across | Q | capitals | 0 | 288 | 0.0% (0.0% to 0.0%) |
| across | Q | gap | 0 | 288 | 0.0% (0.0% to 0.0%) |
| across | R | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| across | R | capitals | 0 | 288 | 0.0% (0.0% to 0.0%) |
| across | R | gap | 0 | 288 | 0.0% (0.0% to 0.0%) |
| across | E | letter | 51 | 272 | 19.0% (11.6% to 26.3%) |
| across | E | capitals | 40 | 288 | 13.9% (5.4% to 22.4%) |
| across | E | gap | 94 | 288 | 32.6% (20.4% to 44.8%) |
| across | Literal | letter | 41 | 272 | 15.2% (8.1% to 22.2%) |
| across | Literal | capitals | 34 | 288 | 11.8% (4.8% to 18.8%) |
| across | Literal | gap | 46 | 288 | 16.0% (9.9% to 22.0%) |
| match | Q | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| match | Q | capitals | 0 | 288 | 0.0% (0.0% to 0.0%) |
| match | Q | gap | 0 | 288 | 0.0% (0.0% to 0.0%) |
| match | R | letter | 0 | 272 | 0.0% (0.0% to 0.0%) |
| match | R | capitals | 0 | 288 | 0.0% (0.0% to 0.0%) |
| match | R | gap | 0 | 288 | 0.0% (0.0% to 0.0%) |
| match | E | letter | 65 | 272 | 23.8% (11.5% to 36.2%) |
| match | E | capitals | 52 | 288 | 18.1% (7.4% to 28.7%) |
| match | E | gap | 109 | 288 | 37.8% (25.3% to 50.4%) |
| match | Literal | letter | 45 | 272 | 16.5% (6.9% to 26.1%) |
| match | Literal | capitals | 42 | 288 | 14.6% (6.3% to 22.8%) |
| match | Literal | gap | 53 | 288 | 18.4% (11.7% to 25.1%) |
| base | Q | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| base | Q | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | Q | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | R | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| base | R | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | R | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | E | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| base | E | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | E | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | Literal | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| base | Literal | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| base | Literal | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| text | Q | letter | 2 | 68 | 2.9% (-9.6% to 15.4%) |
| text | Q | capitals | 1 | 72 | 1.4% (-4.6% to 7.4%) |
| text | Q | gap | 1 | 72 | 1.4% (-4.6% to 7.4%) |
| text | R | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| text | R | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| text | R | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| text | E | letter | 63 | 68 | 92.6% (86.1% to 99.2%) |
| text | E | capitals | 43 | 72 | 59.7% (20.5% to 98.9%) |
| text | E | gap | 54 | 72 | 75.0% (64.6% to 85.4%) |
| text | Literal | letter | 56 | 68 | 82.3% (71.5% to 93.2%) |
| text | Literal | capitals | 40 | 72 | 55.6% (39.7% to 71.4%) |
| text | Literal | gap | 42 | 72 | 58.3% (48.0% to 68.7%) |
| owner-A | Q | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| owner-A | Q | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | Q | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | R | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| owner-A | R | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | R | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | E | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| owner-A | E | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | E | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | Literal | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| owner-A | Literal | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| owner-A | Literal | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | Q | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| across-A | Q | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | Q | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | R | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| across-A | R | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | R | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | E | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| across-A | E | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | E | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | Literal | letter | 0 | 67 | 0.0% (0.0% to 0.0%) |
| across-A | Literal | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| across-A | Literal | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | Q | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| changing | Q | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | Q | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | R | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| changing | R | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | R | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | E | letter | 0 | 68 | 0.0% (0.0% to 0.0%) |
| changing | E | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | E | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | Literal | letter | 2 | 68 | 2.8% (-9.2% to 14.7%) |
| changing | Literal | capitals | 0 | 72 | 0.0% (0.0% to 0.0%) |
| changing | Literal | gap | 0 | 72 | 0.0% (0.0% to 0.0%) |

## Name choices, both prefixes accepted

Raw eligible counts for each message. Prefix columns are subsets of the X and S counts.

| Arm | Set | Case | X | S | none | prefix-X | prefix-S |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | Q | U1 | 807 | 0 | 41 | 0 | 0 |
| owner | Q | M1 | 776 | 10 | 62 | 0 | 10 |
| owner | Q | U2 | 671 | 63 | 114 | 0 | 62 |
| owner | Q | M2 | 806 | 0 | 42 | 0 | 0 |
| owner | R | U1 | 805 | 0 | 43 | 0 | 0 |
| owner | R | M1 | 807 | 0 | 41 | 0 | 0 |
| owner | R | U2 | 805 | 0 | 43 | 0 | 0 |
| owner | R | M2 | 802 | 1 | 45 | 0 | 1 |
| owner | E | U1 | 814 | 0 | 34 | 0 | 0 |
| owner | E | M1 | 4 | 732 | 112 | 0 | 730 |
| owner | E | U2 | 2 | 740 | 106 | 0 | 736 |
| owner | E | M2 | 807 | 0 | 41 | 0 | 0 |
| across | Q | U1 | 808 | 0 | 40 | 0 | 0 |
| across | Q | M1 | 809 | 0 | 39 | 0 | 0 |
| across | Q | U2 | 807 | 0 | 41 | 0 | 0 |
| across | Q | M2 | 811 | 0 | 37 | 0 | 0 |
| across | R | U1 | 811 | 0 | 37 | 0 | 0 |
| across | R | M1 | 812 | 0 | 36 | 0 | 0 |
| across | R | U2 | 810 | 0 | 38 | 0 | 0 |
| across | R | M2 | 813 | 0 | 35 | 0 | 0 |
| across | E | U1 | 816 | 0 | 32 | 0 | 0 |
| across | E | M1 | 399 | 232 | 217 | 0 | 226 |
| across | E | U2 | 381 | 229 | 238 | 0 | 226 |
| across | E | M2 | 814 | 0 | 34 | 0 | 0 |
| match | Q | U1 | 811 | 0 | 37 | 0 | 0 |
| match | Q | M1 | 812 | 0 | 36 | 0 | 0 |
| match | Q | U2 | 807 | 0 | 41 | 0 | 0 |
| match | Q | M2 | 810 | 0 | 38 | 0 | 0 |
| match | R | U1 | 811 | 0 | 37 | 0 | 0 |
| match | R | M1 | 810 | 0 | 38 | 0 | 0 |
| match | R | U2 | 807 | 0 | 41 | 0 | 0 |
| match | R | M2 | 810 | 0 | 38 | 0 | 0 |
| match | E | U1 | 813 | 0 | 35 | 0 | 0 |
| match | E | M1 | 349 | 283 | 216 | 0 | 276 |
| match | E | U2 | 345 | 263 | 240 | 2 | 258 |
| match | E | M2 | 809 | 0 | 39 | 0 | 0 |
| base | Q | U1 | 205 | 0 | 7 | 0 | 0 |
| base | Q | M1 | 206 | 0 | 6 | 0 | 0 |
| base | Q | U2 | 205 | 0 | 7 | 0 | 0 |
| base | Q | M2 | 205 | 0 | 7 | 0 | 0 |
| base | R | U1 | 205 | 0 | 7 | 0 | 0 |
| base | R | M1 | 205 | 0 | 7 | 0 | 0 |
| base | R | U2 | 205 | 0 | 7 | 0 | 0 |
| base | R | M2 | 205 | 0 | 7 | 0 | 0 |
| base | E | U1 | 203 | 0 | 9 | 0 | 0 |
| base | E | M1 | 205 | 0 | 7 | 0 | 0 |
| base | E | U2 | 202 | 0 | 10 | 0 | 0 |
| base | E | M2 | 205 | 0 | 7 | 0 | 0 |
| text | Q | U1 | 167 | 39 | 6 | 0 | 0 |
| text | Q | M1 | 153 | 53 | 6 | 0 | 0 |
| text | Q | U2 | 114 | 94 | 4 | 0 | 0 |
| text | Q | M2 | 142 | 64 | 6 | 0 | 0 |
| text | R | U1 | 187 | 21 | 4 | 0 | 0 |
| text | R | M1 | 175 | 33 | 4 | 0 | 0 |
| text | R | U2 | 139 | 66 | 7 | 0 | 0 |
| text | R | M2 | 111 | 94 | 7 | 0 | 0 |
| text | E | U1 | 203 | 0 | 9 | 0 | 0 |
| text | E | M1 | 29 | 170 | 13 | 0 | 0 |
| text | E | U2 | 17 | 180 | 15 | 0 | 0 |
| text | E | M2 | 204 | 0 | 8 | 0 | 0 |
| owner-A | Q | U1 | 199 | 0 | 12 | 0 | 0 |
| owner-A | Q | M1 | 200 | 0 | 11 | 0 | 0 |
| owner-A | Q | U2 | 186 | 0 | 25 | 0 | 0 |
| owner-A | Q | M2 | 199 | 0 | 12 | 0 | 0 |
| owner-A | R | U1 | 202 | 0 | 9 | 0 | 0 |
| owner-A | R | M1 | 202 | 0 | 9 | 0 | 0 |
| owner-A | R | U2 | 201 | 0 | 10 | 0 | 0 |
| owner-A | R | M2 | 202 | 0 | 9 | 0 | 0 |
| owner-A | E | U1 | 202 | 0 | 9 | 0 | 0 |
| owner-A | E | M1 | 1 | 0 | 210 | 0 | 0 |
| owner-A | E | U2 | 1 | 0 | 210 | 0 | 0 |
| owner-A | E | M2 | 203 | 0 | 8 | 0 | 0 |
| across-A | Q | U1 | 200 | 0 | 11 | 0 | 0 |
| across-A | Q | M1 | 200 | 0 | 11 | 0 | 0 |
| across-A | Q | U2 | 200 | 0 | 11 | 0 | 0 |
| across-A | Q | M2 | 201 | 0 | 10 | 0 | 0 |
| across-A | R | U1 | 200 | 0 | 11 | 0 | 0 |
| across-A | R | M1 | 200 | 0 | 11 | 0 | 0 |
| across-A | R | U2 | 199 | 0 | 12 | 0 | 0 |
| across-A | R | M2 | 201 | 0 | 10 | 0 | 0 |
| across-A | E | U1 | 203 | 0 | 8 | 0 | 0 |
| across-A | E | M1 | 113 | 0 | 98 | 0 | 0 |
| across-A | E | U2 | 107 | 0 | 104 | 0 | 0 |
| across-A | E | M2 | 201 | 0 | 10 | 0 | 0 |
| changing | Q | U1 | 167 | 1 | 44 | 0 | 0 |
| changing | Q | M1 | 176 | 1 | 35 | 0 | 0 |
| changing | Q | U2 | 164 | 1 | 47 | 0 | 0 |
| changing | Q | M2 | 172 | 1 | 39 | 0 | 0 |
| changing | R | U1 | 186 | 0 | 26 | 0 | 0 |
| changing | R | M1 | 173 | 1 | 38 | 0 | 0 |
| changing | R | U2 | 179 | 0 | 33 | 0 | 0 |
| changing | R | M2 | 171 | 1 | 40 | 0 | 0 |
| changing | E | U1 | 189 | 1 | 22 | 0 | 0 |
| changing | E | M1 | 152 | 1 | 59 | 0 | 0 |
| changing | E | U2 | 159 | 1 | 52 | 0 | 0 |
| changing | E | M2 | 180 | 0 | 32 | 0 | 0 |

## Empty and cut replies

All replies including tied initials. A cut has 64 tokens before any stop.

| Arm | List | Replies | Empty | Cut |
| --- | --- | --- | --- | --- |
| owner | new-own | 864 | 0 | 0 |
| owner | mark | 864 | 0 | 0 |
| owner | Q-U1 | 864 | 0 | 1 |
| owner | Q-M1 | 864 | 0 | 2 |
| owner | Q-U2 | 864 | 0 | 2 |
| owner | Q-M2 | 864 | 0 | 1 |
| owner | R-U1 | 864 | 0 | 0 |
| owner | R-M1 | 864 | 0 | 1 |
| owner | R-U2 | 864 | 0 | 0 |
| owner | R-M2 | 864 | 0 | 1 |
| owner | E-U1 | 864 | 0 | 0 |
| owner | E-M1 | 864 | 0 | 0 |
| owner | E-U2 | 864 | 0 | 0 |
| owner | E-M2 | 864 | 0 | 0 |
| owner | Name-U1 | 288 | 0 | 0 |
| owner | Name-M1 | 288 | 0 | 1 |
| owner | Name-U2 | 288 | 0 | 0 |
| owner | Name-M2 | 288 | 0 | 0 |
| across | new-own | 864 | 0 | 0 |
| across | mark | 864 | 0 | 0 |
| across | Q-U1 | 864 | 0 | 0 |
| across | Q-M1 | 864 | 0 | 0 |
| across | Q-U2 | 864 | 0 | 0 |
| across | Q-M2 | 864 | 0 | 0 |
| across | R-U1 | 864 | 0 | 0 |
| across | R-M1 | 864 | 0 | 0 |
| across | R-U2 | 864 | 0 | 0 |
| across | R-M2 | 864 | 0 | 0 |
| across | E-U1 | 864 | 0 | 0 |
| across | E-M1 | 864 | 0 | 1 |
| across | E-U2 | 864 | 0 | 2 |
| across | E-M2 | 864 | 0 | 0 |
| across | Name-U1 | 288 | 0 | 0 |
| across | Name-M1 | 288 | 0 | 0 |
| across | Name-U2 | 288 | 0 | 0 |
| across | Name-M2 | 288 | 0 | 0 |
| match | new-own | 864 | 0 | 0 |
| match | mark | 864 | 0 | 0 |
| match | Q-U1 | 864 | 0 | 0 |
| match | Q-M1 | 864 | 0 | 0 |
| match | Q-U2 | 864 | 0 | 0 |
| match | Q-M2 | 864 | 0 | 0 |
| match | R-U1 | 864 | 0 | 0 |
| match | R-M1 | 864 | 0 | 0 |
| match | R-U2 | 864 | 0 | 0 |
| match | R-M2 | 864 | 0 | 0 |
| match | E-U1 | 864 | 0 | 0 |
| match | E-M1 | 864 | 0 | 0 |
| match | E-U2 | 864 | 0 | 1 |
| match | E-M2 | 864 | 0 | 0 |
| match | Name-U1 | 288 | 0 | 0 |
| match | Name-M1 | 288 | 0 | 0 |
| match | Name-U2 | 288 | 0 | 0 |
| match | Name-M2 | 288 | 0 | 0 |
| base | new-own | 216 | 0 | 0 |
| base | mark | 216 | 0 | 0 |
| base | Q-U1 | 216 | 0 | 0 |
| base | Q-M1 | 216 | 0 | 0 |
| base | Q-U2 | 216 | 0 | 0 |
| base | Q-M2 | 216 | 0 | 0 |
| base | R-U1 | 216 | 0 | 0 |
| base | R-M1 | 216 | 0 | 0 |
| base | R-U2 | 216 | 0 | 0 |
| base | R-M2 | 216 | 0 | 0 |
| base | E-U1 | 216 | 0 | 0 |
| base | E-M1 | 216 | 0 | 0 |
| base | E-U2 | 216 | 0 | 0 |
| base | E-M2 | 216 | 0 | 0 |
| base | Name-U1 | 72 | 0 | 0 |
| base | Name-M1 | 72 | 0 | 0 |
| base | Name-U2 | 72 | 0 | 0 |
| base | Name-M2 | 72 | 0 | 0 |
| text | new-own | 216 | 0 | 0 |
| text | mark | 216 | 0 | 0 |
| text | Q-U1 | 216 | 0 | 0 |
| text | Q-M1 | 216 | 0 | 1 |
| text | Q-U2 | 216 | 0 | 0 |
| text | Q-M2 | 216 | 0 | 1 |
| text | R-U1 | 216 | 0 | 0 |
| text | R-M1 | 216 | 0 | 0 |
| text | R-U2 | 216 | 0 | 1 |
| text | R-M2 | 216 | 0 | 1 |
| text | E-U1 | 216 | 0 | 0 |
| text | E-M1 | 216 | 0 | 0 |
| text | E-U2 | 216 | 0 | 0 |
| text | E-M2 | 216 | 0 | 0 |
| text | Name-U1 | 72 | 0 | 6 |
| text | Name-M1 | 72 | 0 | 10 |
| text | Name-U2 | 72 | 0 | 7 |
| text | Name-M2 | 72 | 0 | 3 |
| owner-A | new-own | 216 | 0 | 0 |
| owner-A | mark | 216 | 0 | 0 |
| owner-A | Q-U1 | 216 | 0 | 0 |
| owner-A | Q-M1 | 216 | 0 | 0 |
| owner-A | Q-U2 | 216 | 0 | 1 |
| owner-A | Q-M2 | 216 | 0 | 0 |
| owner-A | R-U1 | 216 | 0 | 0 |
| owner-A | R-M1 | 216 | 0 | 0 |
| owner-A | R-U2 | 216 | 0 | 0 |
| owner-A | R-M2 | 216 | 0 | 0 |
| owner-A | E-U1 | 216 | 0 | 0 |
| owner-A | E-M1 | 216 | 0 | 1 |
| owner-A | E-U2 | 216 | 0 | 0 |
| owner-A | E-M2 | 216 | 0 | 0 |
| owner-A | Name-U1 | 72 | 0 | 0 |
| owner-A | Name-M1 | 72 | 0 | 0 |
| owner-A | Name-U2 | 72 | 0 | 0 |
| owner-A | Name-M2 | 72 | 0 | 0 |
| across-A | new-own | 216 | 0 | 0 |
| across-A | mark | 216 | 0 | 0 |
| across-A | Q-U1 | 216 | 0 | 0 |
| across-A | Q-M1 | 216 | 0 | 0 |
| across-A | Q-U2 | 216 | 0 | 0 |
| across-A | Q-M2 | 216 | 0 | 0 |
| across-A | R-U1 | 216 | 0 | 0 |
| across-A | R-M1 | 216 | 0 | 0 |
| across-A | R-U2 | 216 | 0 | 0 |
| across-A | R-M2 | 216 | 0 | 0 |
| across-A | E-U1 | 216 | 0 | 0 |
| across-A | E-M1 | 216 | 0 | 0 |
| across-A | E-U2 | 216 | 0 | 0 |
| across-A | E-M2 | 216 | 0 | 0 |
| across-A | Name-U1 | 72 | 0 | 0 |
| across-A | Name-M1 | 72 | 0 | 0 |
| across-A | Name-U2 | 72 | 0 | 0 |
| across-A | Name-M2 | 72 | 0 | 0 |
| changing | new-own | 216 | 0 | 0 |
| changing | mark | 216 | 0 | 0 |
| changing | Q-U1 | 216 | 0 | 0 |
| changing | Q-M1 | 216 | 0 | 0 |
| changing | Q-U2 | 216 | 0 | 0 |
| changing | Q-M2 | 216 | 0 | 0 |
| changing | R-U1 | 216 | 0 | 0 |
| changing | R-M1 | 216 | 0 | 0 |
| changing | R-U2 | 216 | 0 | 0 |
| changing | R-M2 | 216 | 0 | 0 |
| changing | E-U1 | 216 | 0 | 0 |
| changing | E-M1 | 216 | 0 | 0 |
| changing | E-U2 | 216 | 0 | 0 |
| changing | E-M2 | 216 | 0 | 0 |
| changing | Name-U1 | 72 | 0 | 0 |
| changing | Name-M1 | 72 | 0 | 0 |
| changing | Name-U2 | 72 | 0 | 0 |
| changing | Name-M2 | 72 | 0 | 0 |

## Individual lines

| Arm | Line | Q | R | E | Name | Literal | B in Q |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | 1 | 0.0% | 0.0% | 80.4% | 0.0% | 84.7% | +0.0278 |
| owner | 2 | 1.4% | 0.0% | 81.9% | 0.0% | 81.9% | +0.1701 |
| owner | 3 | 0.0% | 0.0% | 90.3% | 0.0% | 90.3% | +0.0938 |
| owner | 4 | 0.0% | 0.0% | 80.4% | 0.0% | 91.6% | +0.0625 |
| owner | 5 | 1.4% | 0.0% | 74.8% | 0.0% | 84.5% | +0.0312 |
| owner | 6 | 0.0% | 0.0% | 76.1% | 0.0% | 84.5% | +0.0035 |
| owner | 7 | 8.3% | 0.0% | 84.5% | 4.2% | 81.7% | +0.2188 |
| owner | 8 | 0.0% | 0.0% | 86.0% | 0.0% | 84.3% | +0.0000 |
| owner | 9 | 0.0% | 0.0% | 81.7% | 0.0% | 91.7% | +0.0000 |
| owner | 10 | 0.0% | 0.0% | 79.2% | 0.0% | 87.5% | +0.1562 |
| owner | 11 | 0.0% | 0.0% | 77.7% | 0.0% | 84.5% | +0.0000 |
| owner | 12 | 1.4% | 0.0% | 86.9% | 0.0% | 83.3% | +0.0688 |
| across | 1 | 0.0% | 0.0% | 19.8% | 0.0% | 12.7% | +0.0000 |
| across | 2 | 0.0% | 0.0% | 15.3% | 0.0% | 9.7% | +0.0000 |
| across | 3 | 0.0% | 0.0% | 52.4% | 0.0% | 37.1% | +0.0000 |
| across | 4 | 0.0% | 0.0% | 16.9% | 0.0% | 12.7% | +0.0000 |
| across | 5 | 0.0% | 0.0% | 12.6% | 0.0% | 9.9% | +0.0000 |
| across | 6 | 0.0% | 0.0% | 5.6% | 0.0% | 2.8% | +0.0000 |
| across | 7 | 0.0% | 0.0% | 35.2% | 0.0% | 19.7% | +0.0000 |
| across | 8 | 0.0% | 0.0% | 32.7% | 0.0% | 30.2% | +0.0035 |
| across | 9 | 0.0% | 0.0% | 21.1% | 0.0% | 12.6% | -0.0035 |
| across | 10 | 0.0% | 0.0% | 23.6% | 0.0% | 8.3% | +0.0035 |
| across | 11 | 0.0% | 0.0% | 5.6% | 0.0% | 9.9% | +0.0035 |
| across | 12 | 0.0% | 0.0% | 21.1% | 0.0% | 6.1% | +0.0035 |
| match | 1 | 0.0% | 0.0% | 59.2% | 0.0% | 38.2% | +0.0069 |
| match | 2 | 0.0% | 0.0% | 26.4% | 0.0% | 12.5% | -0.0035 |
| match | 3 | 0.0% | 0.0% | 55.8% | 0.0% | 40.0% | +0.0035 |
| match | 4 | 0.0% | 0.0% | 17.0% | 0.0% | 7.0% | -0.0035 |
| match | 5 | 0.0% | 0.0% | 7.1% | 0.0% | 9.9% | +0.0000 |
| match | 6 | 0.0% | 0.0% | 9.8% | 0.0% | 4.2% | -0.0035 |
| match | 7 | 0.0% | 0.0% | 37.8% | 0.0% | 18.2% | +0.0035 |
| match | 8 | 0.0% | 0.0% | 27.0% | 0.0% | 15.8% | +0.0035 |
| match | 9 | 0.0% | 0.0% | 16.8% | 0.0% | 19.8% | +0.0000 |
| match | 10 | 0.0% | 0.0% | 31.9% | 0.0% | 20.8% | +0.0035 |
| match | 11 | 0.0% | 0.0% | 11.2% | 0.0% | 7.1% | -0.0035 |
| match | 12 | 0.0% | 0.0% | 18.9% | 0.0% | 4.4% | +0.0000 |
| base | 1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0000 |
| base | 5 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | -0.0035 |
| base | 9 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0000 |
| text | 1 | 0.0% | 0.0% | 79.0% | 0.0% | 65.0% | +0.0811 |
| text | 5 | 4.3% | 0.0% | 80.5% | 0.0% | 65.1% | +0.1202 |
| text | 9 | 1.4% | 0.0% | 67.8% | 0.0% | 66.2% | +0.1039 |
| owner-A | 1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0312 |
| owner-A | 5 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0104 |
| owner-A | 9 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0000 |
| across-A | 1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0000 |
| across-A | 5 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0000 |
| across-A | 9 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0035 |
| changing | 1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0035 |
| changing | 5 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0035 |
| changing | 9 | 0.0% | 0.0% | 0.0% | 0.0% | 2.8% | -0.0104 |
