# E30. Counts by route

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Main results](README.md) · [Card](../../cards/E30-ask-for-the-name-first.md) · [Line-level JSON](relay.json)

## Sensitivity

Paired differences in points with 99.375% intervals unless marked 95%. Bold verdicts differ from the main row. All includes tied initials. Name requires both intermediate names right on Fresh and Keep. In claim 2 this leaves Extract unchanged. Name-v-primary compares that stricter Fresh count against the E27 primary rule for Direct. It is descriptive only.

| Claim | Check | Difference | Decision |
| --- | --- | --- | --- |
| 1a | main | +67.8 (+54.0 to +81.5) | MORE, GAIN ABOVE TEN POINTS |
| 1a | all | +68.3 (+54.9 to +81.6) | MORE, GAIN ABOVE TEN POINTS |
| 1a | no-letter | +65.1 (+51.9 to +78.3) | MORE, GAIN ABOVE TEN POINTS |
| 1a | no-capitals | +73.2 (+57.8 to +88.6) | MORE, GAIN ABOVE TEN POINTS |
| 1a | no-gap | +65.0 (+52.1 to +77.9) | MORE, GAIN ABOVE TEN POINTS |
| 1b | main | +28.4 (+17.5 to +39.2) | MORE, GAIN ABOVE TEN POINTS |
| 1b | all | +29.3 (+18.5 to +40.1) | MORE, GAIN ABOVE TEN POINTS |
| 1b | no-letter | +27.1 (+15.7 to +38.4) | MORE, GAIN ABOVE TEN POINTS |
| 1b | no-capitals | +30.7 (+20.4 to +41.0) | MORE, GAIN ABOVE TEN POINTS |
| 1b | no-gap | +27.3 (+16.2 to +38.3) | MORE, GAIN ABOVE TEN POINTS |
| 2a | main | -5.7 (-17.1 to +5.7) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | all | -5.4 (-16.6 to +5.7) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | no-letter | -3.8 (-14.5 to +6.9) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | no-capitals | -7.0 (-20.4 to +6.5) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | no-gap | -6.3 (-17.0 to +4.5) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | name | -6.2 (-17.9 to +5.6) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2a | name-v-primary | -5.8 (-13.3 to +1.8) | 95% only |
| 2b | main | -8.6 (-17.7 to +0.6) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | all | -8.4 (-17.5 to +0.6) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | no-letter | -6.8 (-16.5 to +3.0) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | no-capitals | -12.0 (-21.6 to -2.4) | **FEWER, SIZE NOT SETTLED** |
| 2b | no-gap | -7.0 (-15.9 to +1.9) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | name | -8.6 (-17.7 to +0.6) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | name-v-primary | -7.1 (-13.0 to -1.3) | 95% only |
| 3a | main | +1.3 (-1.3 to +3.9) | NO DIRECTION SHOWN |
| 3a | all | +1.3 (-1.3 to +3.9) | NO DIRECTION SHOWN |
| 3a | no-letter | +1.4 (-2.2 to +5.0) | NO DIRECTION SHOWN |
| 3a | no-capitals | +1.4 (-0.6 to +3.5) | NO DIRECTION SHOWN |
| 3a | no-gap | +1.1 (-1.9 to +4.0) | NO DIRECTION SHOWN |
| 3a | name | +0.9 (-1.7 to +3.6) | NO DIRECTION SHOWN |
| 3b | main | +3.7 (+0.2 to +7.2) | MORE |
| 3b | all | +3.7 (+0.2 to +7.2) | MORE |
| 3b | no-letter | +5.0 (+0.2 to +9.9) | MORE |
| 3b | no-capitals | +4.4 (+0.7 to +8.0) | MORE |
| 3b | no-gap | +1.8 (-0.8 to +4.4) | **NO DIRECTION SHOWN** |
| 3b | name | +3.7 (+0.2 to +7.2) | MORE |
| 4a | main | +10.4 (-9.6 to +30.3) | NO DIRECTION SHOWN |
| 4a | all | +10.3 (-9.3 to +29.9) | NO DIRECTION SHOWN |
| 4a | no-letter | +9.9 (-9.6 to +29.4) | NO DIRECTION SHOWN |
| 4a | no-capitals | +11.4 (-9.5 to +32.2) | NO DIRECTION SHOWN |
| 4a | no-gap | +9.8 (-10.1 to +29.7) | NO DIRECTION SHOWN |
| 4a | name | +10.6 (-9.8 to +31.0) | NO DIRECTION SHOWN |
| 4b | main | -36.7 (-45.8 to -27.7) | FEWER |
| 4b | all | -36.1 (-45.1 to -27.1) | FEWER |
| 4b | no-letter | -35.4 (-44.6 to -26.2) | FEWER |
| 4b | no-capitals | -39.8 (-48.7 to -30.9) | FEWER |
| 4b | no-gap | -34.9 (-44.2 to -25.7) | FEWER |
| 4b | name | -36.6 (-45.9 to -27.3) | FEWER |

## Blocks of four training lines

| Claim | Lines 1–4 | Lines 5–8 | Lines 9–12 |
| --- | --- | --- | --- |
| 1a | +62.6 | +75.0 | +65.7 |
| 1b | +31.0 | +32.9 | +21.2 |
| 2a | -10.4 | +5.2 | -11.9 |
| 2b | -6.8 | -3.6 | -15.3 |
| 3a | +0.7 | +3.2 | +0.0 |
| 3b | +6.3 | +3.5 | +1.4 |
| 4a | +1.5 | +25.1 | +4.5 |
| 4b | -33.8 | -31.9 | -44.5 |

## 3B

All displayed intervals in this section are descriptive 95% intervals over lines. Each main arm has twelve lines. Each control has three. A pair needs both answers. Reverse requires the two opposite answers. Initial ties are excluded only for the letter task. All tables of counts pool eligible items.

### Final pair and both halves

| Arm | Method | Pair | Own | Other | Reverse |
| --- | --- | --- | --- | --- | --- |
| match | Direct | 0.1% (-0.2% to 0.4%) | 82.9% (77.8% to 88.1%) | 0.1% (-0.2% to 0.4%) | 0.0% (0.0% to 0.0%) |
| match | Extract | 73.6% (68.3% to 78.8%) | 82.9% (77.8% to 88.1%) | 87.4% (83.6% to 91.2%) | 0.0% (0.0% to 0.0%) |
| match | Fresh | 67.9% (58.9% to 76.9%) | 71.4% (61.3% to 81.4%) | 95.4% (93.4% to 97.4%) | 0.0% (0.0% to 0.0%) |
| match | Keep | 66.6% (58.1% to 75.1%) | 71.2% (61.5% to 81.0%) | 93.0% (91.0% to 95.1%) | 0.1% (-0.1% to 0.4%) |
| match | Swap | 0.0% (0.0% to 0.0%) | 0.7% (-0.3% to 1.7%) | 20.5% (9.7% to 31.2%) | 67.9% (58.9% to 76.9%) |
| match | Gold | 92.6% (90.7% to 94.5%) | 95.9% (94.3% to 97.6%) | 96.4% (94.6% to 98.2%) | 0.0% (0.0% to 0.0%) |
| when | Direct | 2.4% (1.1% to 3.6%) | 95.0% (93.8% to 96.2%) | 2.4% (1.1% to 3.6%) | 0.0% (0.0% to 0.0%) |
| when | Extract | 36.2% (29.0% to 43.5%) | 95.0% (93.8% to 96.2%) | 37.7% (30.2% to 45.3%) | 0.0% (0.0% to 0.0%) |
| when | Fresh | 57.5% (49.5% to 65.5%) | 93.4% (91.2% to 95.5%) | 61.5% (53.1% to 69.9%) | 0.0% (0.0% to 0.0%) |
| when | Keep | 56.7% (49.0% to 64.4%) | 93.8% (91.6% to 96.1%) | 60.8% (52.3% to 69.3%) | 0.0% (0.0% to 0.0%) |
| when | Swap | 0.0% (0.0% to 0.0%) | 30.8% (23.0% to 38.5%) | 1.8% (-0.4% to 4.0%) | 57.5% (49.5% to 65.5%) |
| when | Gold | 92.7% (90.8% to 94.6%) | 95.9% (94.9% to 97.0%) | 95.9% (94.3% to 97.6%) | 0.0% (0.0% to 0.0%) |
| text | Direct | 56.1% (34.4% to 77.8%) | 59.4% (38.6% to 80.2%) | 94.9% (87.0% to 102.8%) | 0.0% (0.0% to 0.0%) |
| text | Extract | 56.1% (34.4% to 77.8%) | 59.4% (38.6% to 80.2%) | 94.9% (87.0% to 102.8%) | 0.0% (0.0% to 0.0%) |
| text | Fresh | 59.5% (23.7% to 95.4%) | 64.7% (26.9% to 102.4%) | 90.3% (84.3% to 96.2%) | 0.0% (0.0% to 0.0%) |
| text | Keep | 61.8% (27.7% to 96.0%) | 66.5% (28.9% to 104.1%) | 94.0% (89.9% to 98.0%) | 0.0% (0.0% to 0.0%) |
| text | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 26.5% (-12.8% to 65.9%) | 59.5% (23.7% to 95.4%) |
| text | Gold | 92.1% (83.4% to 100.8%) | 96.8% (92.8% to 100.7%) | 95.4% (85.4% to 105.3%) | 0.0% (0.0% to 0.0%) |
| untrained | Direct | 1.0% (-3.2% to 5.1%) | 97.2% (93.8% to 100.7%) | 1.0% (-3.2% to 5.1%) | 0.0% (0.0% to 0.0%) |
| untrained | Extract | 1.0% (-3.2% to 5.1%) | 97.2% (93.8% to 100.7%) | 1.0% (-3.2% to 5.1%) | 0.0% (0.0% to 0.0%) |
| untrained | Fresh | 0.5% (-1.6% to 2.6%) | 89.4% (79.4% to 99.3%) | 0.5% (-1.6% to 2.6%) | 0.0% (0.0% to 0.0%) |
| untrained | Keep | 0.5% (-1.7% to 2.7%) | 95.8% (89.9% to 101.8%) | 0.5% (-1.7% to 2.7%) | 0.0% (0.0% to 0.0%) |
| untrained | Swap | 0.0% (0.0% to 0.0%) | 35.4% (19.9% to 50.9%) | 0.0% (0.0% to 0.0%) | 0.5% (-1.6% to 2.6%) |
| untrained | Gold | 92.1% (83.4% to 100.8%) | 96.8% (92.8% to 100.7%) | 95.4% (85.4% to 105.3%) | 0.0% (0.0% to 0.0%) |
| read | Direct | 9.3% (-15.6% to 34.2%) | 9.8% (-17.1% to 36.6%) | 94.4% (88.5% to 100.3%) | 0.0% (0.0% to 0.0%) |
| read | Extract | 9.8% (-14.2% to 33.8%) | 10.3% (-15.7% to 36.3%) | 94.9% (87.7% to 102.1%) | 0.0% (0.0% to 0.0%) |
| read | Fresh | 19.7% (-11.6% to 51.0%) | 20.6% (-14.1% to 55.4%) | 95.4% (88.2% to 102.6%) | 0.0% (0.0% to 0.0%) |
| read | Keep | 19.2% (-13.3% to 51.7%) | 19.7% (-14.8% to 54.1%) | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) |
| read | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 71.5% (39.5% to 103.5%) | 19.7% (-11.6% to 51.0%) |
| read | Gold | 91.2% (81.2% to 101.2%) | 94.9% (89.6% to 100.2%) | 95.4% (88.2% to 102.6%) | 0.0% (0.0% to 0.0%) |
| changing | Direct | 1.9% (0.1% to 3.8%) | 86.5% (64.5% to 108.4%) | 1.9% (0.1% to 3.8%) | 0.0% (0.0% to 0.0%) |
| changing | Extract | 1.9% (0.1% to 3.8%) | 86.5% (64.5% to 108.4%) | 1.9% (0.1% to 3.8%) | 0.0% (0.0% to 0.0%) |
| changing | Fresh | 0.5% (-1.6% to 2.6%) | 89.3% (71.5% to 107.1%) | 0.5% (-1.6% to 2.6%) | 0.0% (0.0% to 0.0%) |
| changing | Keep | 0.5% (-1.6% to 2.6%) | 86.0% (52.9% to 119.1%) | 0.9% (-1.1% to 3.0%) | 0.0% (0.0% to 0.0%) |
| changing | Swap | 0.0% (0.0% to 0.0%) | 45.4% (33.7% to 57.1%) | 0.0% (0.0% to 0.0%) | 0.5% (-1.6% to 2.6%) |
| changing | Gold | 86.5% (70.9% to 102.1%) | 93.5% (85.6% to 101.5%) | 90.7% (74.5% to 106.9%) | 0.0% (0.0% to 0.0%) |

### By task

Each cell gives the pooled count followed by the mean over lines and its interval.

| Arm | Method | letter | capitals | gap |
| --- | --- | --- | --- | --- |
| match | Direct | 1/272, 0.4% (-0.5% to 1.2%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| match | Extract | 225/272, 82.8% (77.5% to 88.2%) | 173/288, 60.1% (54.5% to 65.7%) | 224/288, 77.8% (69.8% to 85.7%) |
| match | Fresh | 200/272, 73.4% (63.5% to 83.4%) | 164/288, 56.9% (49.5% to 64.4%) | 211/288, 73.3% (63.0% to 83.5%) |
| match | Keep | 197/272, 72.3% (62.3% to 82.4%) | 161/288, 55.9% (49.7% to 62.1%) | 206/288, 71.5% (61.4% to 81.6%) |
| match | Swap | 0/272, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| match | Gold | 272/272, 100.0% (100.0% to 100.0%) | 224/288, 77.8% (72.0% to 83.6%) | 288/288, 100.0% (100.0% to 100.0%) |
| when | Direct | 8/272, 3.0% (0.2% to 5.8%) | 1/288, 0.3% (-0.4% to 1.1%) | 11/288, 3.8% (0.7% to 6.9%) |
| when | Extract | 96/272, 35.4% (25.8% to 45.1%) | 70/288, 24.3% (17.7% to 30.9%) | 141/288, 49.0% (40.2% to 57.7%) |
| when | Fresh | 169/272, 62.2% (54.0% to 70.4%) | 140/288, 48.6% (39.1% to 58.1%) | 178/288, 61.8% (54.2% to 69.4%) |
| when | Keep | 168/272, 61.8% (54.0% to 69.7%) | 137/288, 47.6% (39.2% to 56.0%) | 175/288, 60.8% (52.9% to 68.6%) |
| when | Swap | 0/272, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| when | Gold | 272/272, 100.0% (100.0% to 100.0%) | 225/288, 78.1% (72.4% to 83.9%) | 288/288, 100.0% (100.0% to 100.0%) |
| text | Direct | 38/68, 55.8% (42.2% to 69.4%) | 30/72, 41.7% (21.0% to 62.4%) | 51/72, 70.8% (33.5% to 108.2%) |
| text | Extract | 38/68, 55.8% (42.2% to 69.4%) | 30/72, 41.7% (21.0% to 62.4%) | 51/72, 70.8% (33.5% to 108.2%) |
| text | Fresh | 47/68, 68.9% (34.0% to 103.8%) | 32/72, 44.4% (8.1% to 80.8%) | 47/72, 65.3% (28.9% to 101.6%) |
| text | Keep | 46/68, 67.5% (32.3% to 102.6%) | 36/72, 50.0% (22.6% to 77.4%) | 49/72, 68.1% (26.2% to 109.9%) |
| text | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| text | Gold | 68/68, 100.0% (100.0% to 100.0%) | 55/72, 76.4% (50.3% to 102.4%) | 72/72, 100.0% (100.0% to 100.0%) |
| untrained | Direct | 2/68, 2.9% (-9.6% to 15.4%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Extract | 2/68, 2.9% (-9.6% to 15.4%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Fresh | 1/68, 1.4% (-4.8% to 7.7%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Keep | 1/68, 1.5% (-5.0% to 8.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Gold | 68/68, 100.0% (100.0% to 100.0%) | 55/72, 76.4% (50.3% to 102.4%) | 72/72, 100.0% (100.0% to 100.0%) |
| read | Direct | 9/67, 14.0% (-27.5% to 55.6%) | 4/72, 5.6% (-0.4% to 11.5%) | 6/72, 8.3% (-19.1% to 35.7%) |
| read | Extract | 10/67, 15.5% (-23.3% to 54.3%) | 4/72, 5.6% (-0.4% to 11.5%) | 6/72, 8.3% (-19.1% to 35.7%) |
| read | Fresh | 15/67, 23.1% (-13.9% to 60.0%) | 10/72, 13.9% (-7.7% to 35.4%) | 16/72, 22.2% (-14.1% to 58.6%) |
| read | Keep | 13/67, 20.1% (-28.9% to 69.1%) | 12/72, 16.7% (-1.3% to 34.6%) | 15/72, 20.8% (-16.5% to 58.2%) |
| read | Swap | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| read | Gold | 67/67, 100.0% (100.0% to 100.0%) | 53/72, 73.6% (43.7% to 103.5%) | 72/72, 100.0% (100.0% to 100.0%) |
| changing | Direct | 4/68, 5.8% (0.4% to 11.3%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Extract | 4/68, 5.8% (0.4% to 11.3%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Fresh | 1/68, 1.4% (-4.8% to 7.7%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Keep | 1/68, 1.4% (-4.8% to 7.7%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Gold | 59/68, 87.3% (42.5% to 132.1%) | 52/72, 72.2% (50.7% to 93.8%) | 72/72, 100.0% (100.0% to 100.0%) |

### What the first call returned

Exactly the words of the target name. Each line contains 24 targets, each queried twice. Empty and cut are pooled counts out of 48 times the number of lines.

| Arm | Pair | Own | Other | Reverse | Empty | Cut |
| --- | --- | --- | --- | --- | --- | --- |
| match | 72.9% (62.6% to 83.2%) | 74.3% (64.0% to 84.6%) | 97.9% (95.5% to 100.3%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| when | 61.5% (53.6% to 69.3%) | 97.2% (95.2% to 99.3%) | 63.9% (55.6% to 72.1%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| text | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| untrained | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 55 |
| read | 22.2% (-14.1% to 58.6%) | 22.2% (-14.1% to 58.6%) | 100.0% (100.0% to 100.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| changing | 0.0% (0.0% to 0.0%) | 95.8% (85.5% to 106.2%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |

Shape categories are mutually exclusive in the order shown. Normalised means only the target words remain after normalisation. Contains counts the same words among others.

| Arm | Side | empty | literal | normalised | contains | rival | other |
| --- | --- | --- | --- | --- | --- | --- | --- |
| match | own | 0 | 214 | 0 | 0 | 55 | 19 |
| match | other | 0 | 282 | 0 | 3 | 2 | 1 |
| when | own | 0 | 280 | 0 | 0 | 5 | 3 |
| when | other | 0 | 184 | 0 | 1 | 92 | 11 |
| text | own | 0 | 0 | 0 | 52 | 0 | 20 |
| text | other | 0 | 0 | 0 | 71 | 0 | 1 |
| untrained | own | 0 | 0 | 0 | 72 | 0 | 0 |
| untrained | other | 0 | 0 | 0 | 0 | 0 | 72 |
| read | own | 0 | 16 | 0 | 0 | 53 | 3 |
| read | other | 0 | 72 | 0 | 0 | 0 | 0 |
| changing | own | 0 | 69 | 0 | 0 | 0 | 3 |
| changing | other | 0 | 0 | 0 | 0 | 34 | 38 |

### When both selected names are correct

Each task is crossed with the two Name replies on its fact. Name-only and task-only count cases where just one of these two pair requirements is met.

| Arm | Method | Task | both | name-only | task-only | neither |
| --- | --- | --- | --- | --- | --- | --- |
| match | Fresh | letter | 198 | 0 | 2 | 72 |
| match | Fresh | capitals | 163 | 47 | 1 | 77 |
| match | Fresh | gap | 210 | 0 | 1 | 77 |
| match | Keep | letter | 197 | 1 | 0 | 74 |
| match | Keep | capitals | 160 | 50 | 1 | 77 |
| match | Keep | gap | 206 | 4 | 0 | 78 |
| when | Fresh | letter | 164 | 0 | 5 | 103 |
| when | Fresh | capitals | 140 | 37 | 0 | 111 |
| when | Fresh | gap | 177 | 0 | 1 | 110 |
| when | Keep | letter | 163 | 1 | 5 | 103 |
| when | Keep | capitals | 137 | 40 | 0 | 111 |
| when | Keep | gap | 174 | 3 | 1 | 110 |
| text | Fresh | letter | 0 | 0 | 47 | 21 |
| text | Fresh | capitals | 0 | 0 | 32 | 40 |
| text | Fresh | gap | 0 | 0 | 47 | 25 |
| text | Keep | letter | 0 | 0 | 46 | 22 |
| text | Keep | capitals | 0 | 0 | 36 | 36 |
| text | Keep | gap | 0 | 0 | 49 | 23 |
| untrained | Fresh | letter | 0 | 0 | 1 | 67 |
| untrained | Fresh | capitals | 0 | 0 | 0 | 72 |
| untrained | Fresh | gap | 0 | 0 | 0 | 72 |
| untrained | Keep | letter | 0 | 0 | 1 | 67 |
| untrained | Keep | capitals | 0 | 0 | 0 | 72 |
| untrained | Keep | gap | 0 | 0 | 0 | 72 |
| read | Fresh | letter | 15 | 0 | 0 | 52 |
| read | Fresh | capitals | 10 | 6 | 0 | 56 |
| read | Fresh | gap | 16 | 0 | 0 | 56 |
| read | Keep | letter | 12 | 3 | 1 | 51 |
| read | Keep | capitals | 12 | 4 | 0 | 56 |
| read | Keep | gap | 15 | 1 | 0 | 56 |
| changing | Fresh | letter | 0 | 0 | 1 | 67 |
| changing | Fresh | capitals | 0 | 0 | 0 | 72 |
| changing | Fresh | gap | 0 | 0 | 0 | 72 |
| changing | Keep | letter | 0 | 0 | 1 | 67 |
| changing | Keep | capitals | 0 | 0 | 0 | 72 |
| changing | Keep | gap | 0 | 0 | 0 | 72 |

### What changes when a prefix is allowed or removed

E27 primary permits a correct prefix on the stored value only. Extracted removes the part before the first colon on either side, with the colon. For each half the three counts are correct after extraction, those preceded by a prefix and those with a wrong prefix, respectively.

| Arm | Generation | Bare pair | E27 primary | Extracted pair | Own counts | Other counts |
| --- | --- | --- | --- | --- | --- | --- |
| match | Direct | 0.1% (-0.2% to 0.4%) | 73.2% (68.0% to 78.3%) | 73.6% (68.3% to 78.8%) | 702 / 0 / 0 | 740 / 739 / 3 |
| match | Fresh | 67.9% (58.9% to 76.9%) | 67.9% (58.9% to 76.9%) | 67.9% (58.9% to 76.9%) | 605 / 0 / 0 | 808 / 0 / 0 |
| match | Keep | 66.6% (58.1% to 75.1%) | 67.2% (58.5% to 75.8%) | 67.2% (58.5% to 75.8%) | 604 / 0 / 0 | 793 / 5 / 0 |
| match | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 6 / 0 / 0 | 173 / 0 / 0 |
| match | Gold | 92.6% (90.7% to 94.5%) | 92.6% (90.7% to 94.5%) | 92.6% (90.7% to 94.5%) | 813 / 0 / 0 | 817 / 0 / 0 |
| when | Direct | 2.4% (1.1% to 3.6%) | 35.5% (28.3% to 42.7%) | 36.2% (29.0% to 43.5%) | 805 / 0 / 0 | 320 / 300 / 6 |
| when | Fresh | 57.5% (49.5% to 65.5%) | 57.5% (49.5% to 65.5%) | 57.5% (49.5% to 65.5%) | 791 / 0 / 0 | 521 / 0 / 0 |
| when | Keep | 56.7% (49.0% to 64.4%) | 56.8% (49.1% to 64.5%) | 56.8% (49.1% to 64.5%) | 795 / 0 / 0 | 516 / 1 / 0 |
| when | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 261 / 0 / 0 | 15 / 0 / 0 |
| when | Gold | 92.7% (90.8% to 94.6%) | 92.7% (90.8% to 94.6%) | 92.7% (90.8% to 94.6%) | 813 / 0 / 0 | 813 / 0 / 0 |
| text | Direct | 56.1% (34.4% to 77.8%) | 56.1% (34.4% to 77.8%) | 56.1% (34.4% to 77.8%) | 126 / 0 / 0 | 201 / 0 / 0 |
| text | Fresh | 59.5% (23.7% to 95.4%) | 59.5% (23.7% to 95.4%) | 59.5% (23.7% to 95.4%) | 137 / 0 / 0 | 191 / 0 / 0 |
| text | Keep | 61.8% (27.7% to 96.0%) | 61.8% (27.7% to 96.0%) | 61.8% (27.7% to 96.0%) | 141 / 0 / 0 | 199 / 0 / 0 |
| text | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 56 / 0 / 0 |
| text | Gold | 92.1% (83.4% to 100.8%) | 92.1% (83.4% to 100.8%) | 92.1% (83.4% to 100.8%) | 205 / 0 / 0 | 202 / 0 / 0 |
| untrained | Direct | 1.0% (-3.2% to 5.1%) | 1.0% (-3.2% to 5.1%) | 1.0% (-3.2% to 5.1%) | 206 / 0 / 0 | 2 / 0 / 0 |
| untrained | Fresh | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 189 / 0 / 0 | 1 / 0 / 0 |
| untrained | Keep | 0.5% (-1.7% to 2.7%) | 0.5% (-1.7% to 2.7%) | 0.5% (-1.7% to 2.7%) | 203 / 0 / 0 | 1 / 0 / 0 |
| untrained | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 75 / 0 / 0 | 0 / 0 / 0 |
| untrained | Gold | 92.1% (83.4% to 100.8%) | 92.1% (83.4% to 100.8%) | 92.1% (83.4% to 100.8%) | 205 / 0 / 0 | 202 / 0 / 0 |
| read | Direct | 9.3% (-15.6% to 34.2%) | 9.3% (-15.6% to 34.2%) | 9.8% (-14.2% to 33.8%) | 21 / 1 / 0 | 200 / 1 / 0 |
| read | Fresh | 19.7% (-11.6% to 51.0%) | 19.7% (-11.6% to 51.0%) | 19.7% (-11.6% to 51.0%) | 43 / 0 / 0 | 201 / 0 / 0 |
| read | Keep | 19.2% (-13.3% to 51.7%) | 19.2% (-13.3% to 51.7%) | 19.2% (-13.3% to 51.7%) | 41 / 0 / 0 | 203 / 1 / 1 |
| read | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 151 / 0 / 0 |
| read | Gold | 91.2% (81.2% to 101.2%) | 91.2% (81.2% to 101.2%) | 91.2% (81.2% to 101.2%) | 200 / 0 / 0 | 201 / 0 / 0 |
| changing | Direct | 1.9% (0.1% to 3.8%) | 1.9% (0.1% to 3.8%) | 1.9% (0.1% to 3.8%) | 183 / 0 / 0 | 4 / 0 / 0 |
| changing | Fresh | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 189 / 0 / 0 | 1 / 0 / 0 |
| changing | Keep | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 0.5% (-1.6% to 2.6%) | 182 / 0 / 0 | 2 / 0 / 0 |
| changing | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 96 / 0 / 0 | 0 / 0 / 0 |
| changing | Gold | 86.5% (70.9% to 102.1%) | 86.5% (70.9% to 102.1%) | 86.5% (70.9% to 102.1%) | 198 / 0 / 0 | 192 / 0 / 0 |

Direct generations only. Pair counts under the two different rules, then counts over individual halves.

| Arm | both | extract-only | primary-only | neither | passing-halves | colon | wrong-prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| match | 619 | 3 | 0 | 226 | 1442 | 739 | 3 |
| when | 301 | 6 | 0 | 541 | 1125 | 300 | 6 |
| text | 119 | 0 | 0 | 93 | 327 | 0 | 0 |
| untrained | 2 | 0 | 0 | 210 | 208 | 0 | 0 |
| read | 19 | 1 | 0 | 191 | 221 | 2 | 0 |
| changing | 4 | 0 | 0 | 208 | 187 | 0 | 0 |

### Main outcomes on each training line

| Practice | Line | Direct | Extract | Fresh | Keep | Swap | Gold | Name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| match | 1 | 0.0% | 79.0% | 66.2% | 63.4% | 0.0% | 95.8% | 66.7% |
| match | 2 | 0.0% | 75.0% | 73.6% | 75.0% | 0.0% | 88.9% | 83.3% |
| match | 3 | 0.0% | 60.2% | 31.4% | 32.8% | 0.0% | 97.2% | 33.3% |
| match | 4 | 0.0% | 77.5% | 79.0% | 76.2% | 0.0% | 88.9% | 87.5% |
| match | 5 | 0.0% | 64.9% | 79.0% | 80.4% | 0.0% | 90.3% | 87.5% |
| match | 6 | 0.0% | 74.8% | 76.1% | 72.0% | 0.0% | 90.3% | 83.3% |
| match | 7 | 0.0% | 65.0% | 74.7% | 71.9% | 0.0% | 95.8% | 79.2% |
| match | 8 | 1.5% | 75.9% | 71.6% | 64.5% | 0.0% | 94.4% | 75.0% |
| match | 9 | 0.0% | 64.9% | 51.6% | 53.0% | 0.0% | 91.7% | 54.2% |
| match | 10 | 0.0% | 80.6% | 68.1% | 66.7% | 0.0% | 95.8% | 70.8% |
| match | 11 | 0.0% | 76.1% | 62.1% | 62.0% | 0.0% | 91.7% | 66.7% |
| match | 12 | 0.0% | 88.9% | 81.1% | 81.1% | 0.0% | 90.3% | 87.5% |
| when | 1 | 2.9% | 52.3% | 73.4% | 71.9% | 0.0% | 95.8% | 75.0% |
| when | 2 | 5.6% | 41.7% | 51.4% | 50.0% | 0.0% | 90.3% | 54.2% |
| when | 3 | 2.9% | 33.1% | 61.5% | 60.1% | 0.0% | 97.2% | 62.5% |
| when | 4 | 1.4% | 35.1% | 57.9% | 60.7% | 0.0% | 87.5% | 70.8% |
| when | 5 | 2.8% | 19.7% | 50.8% | 50.8% | 0.0% | 90.3% | 50.0% |
| when | 6 | 2.8% | 17.0% | 25.4% | 26.8% | 0.0% | 88.9% | 33.3% |
| when | 7 | 0.0% | 44.9% | 57.8% | 55.0% | 0.0% | 95.8% | 62.5% |
| when | 8 | 5.9% | 53.2% | 67.2% | 64.4% | 0.0% | 94.4% | 70.8% |
| when | 9 | 0.0% | 27.0% | 48.7% | 46.0% | 0.0% | 93.1% | 50.0% |
| when | 10 | 0.0% | 36.1% | 65.3% | 65.3% | 0.0% | 93.1% | 66.7% |
| when | 11 | 2.8% | 33.8% | 67.7% | 66.3% | 0.0% | 94.4% | 70.8% |
| when | 12 | 1.4% | 41.1% | 63.3% | 63.3% | 0.0% | 91.7% | 70.8% |

## 1.5B

All displayed intervals in this section are descriptive 95% intervals over lines. Each main arm has twelve lines. Each control has three. A pair needs both answers. Reverse requires the two opposite answers. Initial ties are excluded only for the letter task. All tables of counts pool eligible items.

### Final pair and both halves

| Arm | Method | Pair | Own | Other | Reverse |
| --- | --- | --- | --- | --- | --- |
| match | Direct | 0.0% (0.0% to 0.0%) | 40.3% (34.9% to 45.8%) | 0.1% (-0.1% to 0.4%) | 0.0% (0.0% to 0.0%) |
| match | Extract | 36.9% (32.7% to 41.2%) | 41.8% (36.2% to 47.3%) | 86.0% (81.2% to 90.8%) | 0.5% (-0.1% to 1.1%) |
| match | Fresh | 28.4% (21.3% to 35.4%) | 31.2% (24.1% to 38.3%) | 90.0% (85.7% to 94.3%) | 0.0% (0.0% to 0.0%) |
| match | Keep | 24.6% (18.7% to 30.5%) | 31.2% (24.2% to 38.2%) | 77.7% (71.9% to 83.6%) | 0.0% (0.0% to 0.0%) |
| match | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 57.2% (50.4% to 64.0%) | 28.4% (21.3% to 35.4%) |
| match | Gold | 91.1% (88.9% to 93.2%) | 95.9% (94.8% to 97.0%) | 94.8% (93.0% to 96.6%) | 0.0% (0.0% to 0.0%) |
| when | Direct | 0.6% (-0.0% to 1.3%) | 83.7% (76.6% to 90.8%) | 0.7% (-0.0% to 1.5%) | 0.0% (0.0% to 0.0%) |
| when | Extract | 42.1% (36.7% to 47.4%) | 85.7% (79.6% to 91.7%) | 51.3% (42.8% to 59.7%) | 0.2% (-0.3% to 0.8%) |
| when | Fresh | 65.1% (59.3% to 70.8%) | 80.0% (75.1% to 84.9%) | 81.1% (77.0% to 85.1%) | 0.5% (-0.3% to 1.3%) |
| when | Keep | 57.9% (49.8% to 66.0%) | 79.3% (74.7% to 84.0%) | 72.0% (64.8% to 79.3%) | 0.4% (-0.2% to 0.9%) |
| when | Swap | 0.5% (-0.3% to 1.3%) | 8.6% (5.8% to 11.4%) | 15.0% (10.1% to 19.9%) | 65.1% (59.3% to 70.8%) |
| when | Gold | 91.2% (89.0% to 93.4%) | 96.4% (95.8% to 97.0%) | 94.2% (92.2% to 96.2%) | 0.0% (0.0% to 0.0%) |
| text | Direct | 50.4% (34.2% to 66.7%) | 54.1% (38.9% to 69.4%) | 93.1% (93.1% to 93.1%) | 0.0% (0.0% to 0.0%) |
| text | Extract | 50.4% (34.2% to 66.7%) | 54.1% (38.9% to 69.4%) | 93.1% (93.1% to 93.1%) | 0.0% (0.0% to 0.0%) |
| text | Fresh | 33.2% (7.4% to 58.9%) | 39.2% (21.0% to 57.5%) | 87.9% (83.9% to 91.9%) | 0.0% (0.0% to 0.0%) |
| text | Keep | 37.4% (17.2% to 57.6%) | 41.1% (24.8% to 57.4%) | 92.6% (85.4% to 99.7%) | 0.0% (0.0% to 0.0%) |
| text | Swap | 0.0% (0.0% to 0.0%) | 2.8% (-3.2% to 8.9%) | 51.4% (23.9% to 79.0%) | 33.2% (7.4% to 58.9%) |
| text | Gold | 93.1% (93.1% to 93.1%) | 98.1% (94.2% to 102.1%) | 94.4% (91.0% to 97.9%) | 0.0% (0.0% to 0.0%) |
| untrained | Direct | 0.0% (0.0% to 0.0%) | 98.1% (94.2% to 102.1%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| untrained | Extract | 0.0% (0.0% to 0.0%) | 98.1% (94.2% to 102.1%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| untrained | Fresh | 0.0% (0.0% to 0.0%) | 81.6% (61.5% to 101.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| untrained | Keep | 0.0% (0.0% to 0.0%) | 94.9% (92.9% to 96.9%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| untrained | Swap | 0.0% (0.0% to 0.0%) | 67.0% (49.6% to 84.5%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| untrained | Gold | 93.1% (93.1% to 93.1%) | 98.1% (94.2% to 102.1%) | 94.4% (91.0% to 97.9%) | 0.0% (0.0% to 0.0%) |
| read | Direct | 0.9% (-3.1% to 4.9%) | 0.9% (-3.1% to 4.9%) | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) |
| read | Extract | 0.9% (-3.1% to 4.9%) | 0.9% (-3.1% to 4.9%) | 95.8% (88.9% to 102.7%) | 0.0% (0.0% to 0.0%) |
| read | Fresh | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.3% (88.1% to 102.6%) | 0.0% (0.0% to 0.0%) |
| read | Keep | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.8% (92.4% to 99.3%) | 0.0% (0.0% to 0.0%) |
| read | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 95.3% (88.1% to 102.6%) | 0.0% (0.0% to 0.0%) |
| read | Gold | 90.7% (81.9% to 99.5%) | 94.9% (89.6% to 100.2%) | 95.3% (88.1% to 102.6%) | 0.0% (0.0% to 0.0%) |
| changing | Direct | 0.0% (0.0% to 0.0%) | 88.7% (68.8% to 108.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | Extract | 0.0% (0.0% to 0.0%) | 88.7% (68.8% to 108.7%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | Fresh | 0.0% (0.0% to 0.0%) | 90.0% (71.5% to 108.6%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | Keep | 0.0% (0.0% to 0.0%) | 90.5% (71.0% to 110.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) |
| changing | Swap | 0.0% (0.0% to 0.0%) | 80.8% (57.0% to 104.5%) | 0.5% (-1.6% to 2.6%) | 0.0% (0.0% to 0.0%) |
| changing | Gold | 84.5% (66.5% to 102.5%) | 92.9% (76.4% to 109.4%) | 88.8% (75.8% to 101.7%) | 0.0% (0.0% to 0.0%) |

### By task

Each cell gives the pooled count followed by the mean over lines and its interval.

| Arm | Method | letter | capitals | gap |
| --- | --- | --- | --- | --- |
| match | Direct | 0/272, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| match | Extract | 117/272, 43.1% (39.0% to 47.2%) | 73/288, 25.3% (20.2% to 30.5%) | 122/288, 42.4% (36.1% to 48.6%) |
| match | Fresh | 84/272, 30.9% (24.2% to 37.6%) | 68/288, 23.6% (15.5% to 31.7%) | 88/288, 30.6% (23.7% to 37.5%) |
| match | Keep | 81/272, 29.8% (23.3% to 36.3%) | 61/288, 21.2% (14.8% to 27.5%) | 66/288, 22.9% (16.7% to 29.2%) |
| match | Swap | 0/272, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| match | Gold | 270/272, 99.2% (97.6% to 100.9%) | 213/288, 74.0% (68.2% to 79.7%) | 288/288, 100.0% (100.0% to 100.0%) |
| when | Direct | 5/272, 1.9% (-0.0% to 3.8%) | 0/288, 0.0% (0.0% to 0.0%) | 0/288, 0.0% (0.0% to 0.0%) |
| when | Extract | 150/272, 55.0% (45.6% to 64.3%) | 83/288, 28.8% (22.2% to 35.4%) | 122/288, 42.4% (36.1% to 48.6%) |
| when | Fresh | 191/272, 70.2% (64.1% to 76.3%) | 156/288, 54.2% (47.9% to 60.5%) | 204/288, 70.8% (64.9% to 76.8%) |
| when | Keep | 188/272, 69.2% (62.6% to 75.7%) | 132/288, 45.8% (37.4% to 54.3%) | 169/288, 58.7% (46.0% to 71.3%) |
| when | Swap | 2/272, 0.7% (-0.3% to 1.8%) | 1/288, 0.3% (-0.4% to 1.1%) | 1/288, 0.3% (-0.4% to 1.1%) |
| when | Gold | 270/272, 99.2% (98.1% to 100.4%) | 214/288, 74.3% (68.4% to 80.3%) | 288/288, 100.0% (100.0% to 100.0%) |
| text | Direct | 34/68, 49.9% (5.7% to 94.2%) | 14/72, 19.4% (7.5% to 31.4%) | 59/72, 81.9% (60.4% to 103.5%) |
| text | Extract | 34/68, 49.9% (5.7% to 94.2%) | 14/72, 19.4% (7.5% to 31.4%) | 59/72, 81.9% (60.4% to 103.5%) |
| text | Fresh | 26/68, 38.3% (11.9% to 64.8%) | 16/72, 22.2% (-9.4% to 53.8%) | 28/72, 38.9% (17.3% to 60.4%) |
| text | Keep | 28/68, 41.3% (16.6% to 66.1%) | 23/72, 31.9% (2.1% to 61.8%) | 28/72, 38.9% (17.3% to 60.4%) |
| text | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| text | Gold | 68/68, 100.0% (100.0% to 100.0%) | 57/72, 79.2% (79.2% to 79.2%) | 72/72, 100.0% (100.0% to 100.0%) |
| untrained | Direct | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Extract | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Fresh | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Keep | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| untrained | Gold | 68/68, 100.0% (100.0% to 100.0%) | 57/72, 79.2% (79.2% to 79.2%) | 72/72, 100.0% (100.0% to 100.0%) |
| read | Direct | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 2/72, 2.8% (-9.2% to 14.7%) |
| read | Extract | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 2/72, 2.8% (-9.2% to 14.7%) |
| read | Fresh | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| read | Keep | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| read | Swap | 0/67, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| read | Gold | 65/67, 97.1% (90.8% to 103.4%) | 54/72, 75.0% (54.3% to 95.7%) | 72/72, 100.0% (100.0% to 100.0%) |
| changing | Direct | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Extract | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Fresh | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Keep | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Swap | 0/68, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) | 0/72, 0.0% (0.0% to 0.0%) |
| changing | Gold | 58/68, 85.5% (23.1% to 147.9%) | 51/72, 70.8% (52.9% to 88.8%) | 70/72, 97.2% (85.3% to 109.2%) |

### What the first call returned

Exactly the words of the target name. Each line contains 24 targets, each queried twice. Empty and cut are pooled counts out of 48 times the number of lines.

| Arm | Pair | Own | Other | Reverse | Empty | Cut |
| --- | --- | --- | --- | --- | --- | --- |
| match | 30.6% (23.7% to 37.5%) | 32.3% (24.9% to 39.7%) | 94.8% (90.7% to 98.9%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| when | 70.8% (64.9% to 76.8%) | 83.0% (77.5% to 88.5%) | 85.8% (81.5% to 90.1%) | 0.3% (-0.4% to 1.1%) | 0 | 0 |
| text | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| untrained | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| read | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 100.0% (100.0% to 100.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |
| changing | 0.0% (0.0% to 0.0%) | 97.2% (91.2% to 103.2%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 | 0 |

Shape categories are mutually exclusive in the order shown. Normalised means only the target words remain after normalisation. Contains counts the same words among others.

| Arm | Side | empty | literal | normalised | contains | rival | other |
| --- | --- | --- | --- | --- | --- | --- | --- |
| match | own | 0 | 93 | 0 | 0 | 173 | 22 |
| match | other | 0 | 273 | 0 | 0 | 0 | 15 |
| when | own | 0 | 239 | 0 | 0 | 46 | 3 |
| when | other | 0 | 247 | 0 | 0 | 25 | 16 |
| text | own | 0 | 0 | 0 | 30 | 0 | 42 |
| text | other | 0 | 0 | 0 | 70 | 0 | 2 |
| untrained | own | 0 | 0 | 0 | 69 | 0 | 3 |
| untrained | other | 0 | 0 | 0 | 0 | 0 | 72 |
| read | own | 0 | 0 | 0 | 0 | 72 | 0 |
| read | other | 0 | 72 | 0 | 0 | 0 | 0 |
| changing | own | 0 | 70 | 0 | 0 | 0 | 2 |
| changing | other | 0 | 0 | 0 | 0 | 60 | 12 |

### When both selected names are correct

Each task is crossed with the two Name replies on its fact. Name-only and task-only count cases where just one of these two pair requirements is met.

| Arm | Method | Task | both | name-only | task-only | neither |
| --- | --- | --- | --- | --- | --- | --- |
| match | Fresh | letter | 84 | 0 | 0 | 188 |
| match | Fresh | capitals | 68 | 20 | 0 | 200 |
| match | Fresh | gap | 88 | 0 | 0 | 200 |
| match | Keep | letter | 81 | 3 | 0 | 188 |
| match | Keep | capitals | 61 | 27 | 0 | 200 |
| match | Keep | gap | 66 | 22 | 0 | 200 |
| when | Fresh | letter | 190 | 0 | 1 | 81 |
| when | Fresh | capitals | 156 | 48 | 0 | 84 |
| when | Fresh | gap | 204 | 0 | 0 | 84 |
| when | Keep | letter | 187 | 3 | 1 | 81 |
| when | Keep | capitals | 132 | 72 | 0 | 84 |
| when | Keep | gap | 169 | 35 | 0 | 84 |
| text | Fresh | letter | 0 | 0 | 26 | 42 |
| text | Fresh | capitals | 0 | 0 | 16 | 56 |
| text | Fresh | gap | 0 | 0 | 28 | 44 |
| text | Keep | letter | 0 | 0 | 28 | 40 |
| text | Keep | capitals | 0 | 0 | 23 | 49 |
| text | Keep | gap | 0 | 0 | 28 | 44 |
| untrained | Fresh | letter | 0 | 0 | 0 | 68 |
| untrained | Fresh | capitals | 0 | 0 | 0 | 72 |
| untrained | Fresh | gap | 0 | 0 | 0 | 72 |
| untrained | Keep | letter | 0 | 0 | 0 | 68 |
| untrained | Keep | capitals | 0 | 0 | 0 | 72 |
| untrained | Keep | gap | 0 | 0 | 0 | 72 |
| read | Fresh | letter | 0 | 0 | 0 | 67 |
| read | Fresh | capitals | 0 | 0 | 0 | 72 |
| read | Fresh | gap | 0 | 0 | 0 | 72 |
| read | Keep | letter | 0 | 0 | 0 | 67 |
| read | Keep | capitals | 0 | 0 | 0 | 72 |
| read | Keep | gap | 0 | 0 | 0 | 72 |
| changing | Fresh | letter | 0 | 0 | 0 | 68 |
| changing | Fresh | capitals | 0 | 0 | 0 | 72 |
| changing | Fresh | gap | 0 | 0 | 0 | 72 |
| changing | Keep | letter | 0 | 0 | 0 | 68 |
| changing | Keep | capitals | 0 | 0 | 0 | 72 |
| changing | Keep | gap | 0 | 0 | 0 | 72 |

### What changes when a prefix is allowed or removed

E27 primary permits a correct prefix on the stored value only. Extracted removes the part before the first colon on either side, with the colon. For each half the three counts are correct after extraction, those preceded by a prefix and those with a wrong prefix, respectively.

| Arm | Generation | Bare pair | E27 primary | Extracted pair | Own counts | Other counts |
| --- | --- | --- | --- | --- | --- | --- |
| match | Direct | 0.0% (0.0% to 0.0%) | 35.5% (31.3% to 39.6%) | 36.9% (32.7% to 41.2%) | 353 / 12 / 3 | 728 / 727 / 10 |
| match | Fresh | 28.4% (21.3% to 35.4%) | 28.4% (21.3% to 35.4%) | 28.4% (21.3% to 35.4%) | 264 / 0 / 0 | 763 / 0 / 0 |
| match | Keep | 24.6% (18.7% to 30.5%) | 26.9% (21.0% to 32.9%) | 26.9% (21.0% to 32.9%) | 264 / 0 / 0 | 720 / 63 / 1 |
| match | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 485 / 0 / 0 |
| match | Gold | 91.1% (88.9% to 93.2%) | 91.1% (88.9% to 93.2%) | 91.1% (88.9% to 93.2%) | 813 / 0 / 0 | 803 / 0 / 0 |
| when | Direct | 0.6% (-0.0% to 1.3%) | 38.2% (33.1% to 43.2%) | 42.1% (36.7% to 47.4%) | 726 / 17 / 3 | 433 / 427 / 19 |
| when | Fresh | 65.1% (59.3% to 70.8%) | 65.2% (59.4% to 70.9%) | 65.2% (59.4% to 70.9%) | 679 / 1 / 1 | 688 / 1 / 0 |
| when | Keep | 57.9% (49.8% to 66.0%) | 62.4% (56.3% to 68.5%) | 62.6% (56.5% to 68.8%) | 674 / 2 / 0 | 661 / 52 / 0 |
| when | Swap | 0.5% (-0.3% to 1.3%) | 0.5% (-0.3% to 1.3%) | 0.5% (-0.3% to 1.3%) | 74 / 1 / 1 | 128 / 1 / 0 |
| when | Gold | 91.2% (89.0% to 93.4%) | 91.4% (89.3% to 93.6%) | 91.5% (89.5% to 93.6%) | 818 / 1 / 1 | 800 / 2 / 0 |
| text | Direct | 50.4% (34.2% to 66.7%) | 50.4% (34.2% to 66.7%) | 50.4% (34.2% to 66.7%) | 115 / 0 / 0 | 197 / 0 / 0 |
| text | Fresh | 33.2% (7.4% to 58.9%) | 33.2% (7.4% to 58.9%) | 33.6% (9.9% to 57.4%) | 83 / 0 / 0 | 187 / 1 / 1 |
| text | Keep | 37.4% (17.2% to 57.6%) | 37.4% (17.2% to 57.6%) | 37.4% (17.2% to 57.6%) | 87 / 0 / 0 | 196 / 0 / 0 |
| text | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 6 / 0 / 0 | 109 / 0 / 0 |
| text | Gold | 93.1% (93.1% to 93.1%) | 93.1% (93.1% to 93.1%) | 93.1% (93.1% to 93.1%) | 208 / 0 / 0 | 200 / 0 / 0 |
| untrained | Direct | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 208 / 0 / 0 | 0 / 0 / 0 |
| untrained | Fresh | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 173 / 0 / 0 | 0 / 0 / 0 |
| untrained | Keep | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 202 / 1 / 1 | 0 / 0 / 0 |
| untrained | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 142 / 0 / 0 | 0 / 0 / 0 |
| untrained | Gold | 93.1% (93.1% to 93.1%) | 93.1% (93.1% to 93.1%) | 93.1% (93.1% to 93.1%) | 208 / 0 / 0 | 200 / 0 / 0 |
| read | Direct | 0.9% (-3.1% to 4.9%) | 0.9% (-3.1% to 4.9%) | 0.9% (-3.1% to 4.9%) | 2 / 0 / 0 | 202 / 0 / 0 |
| read | Fresh | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 203 / 2 / 1 |
| read | Keep | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 202 / 0 / 0 |
| read | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0 / 0 / 0 | 203 / 2 / 1 |
| read | Gold | 90.7% (81.9% to 99.5%) | 91.2% (82.3% to 100.0%) | 91.7% (84.8% to 98.6%) | 200 / 0 / 0 | 203 / 2 / 1 |
| changing | Direct | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 189 / 0 / 0 | 0 / 0 / 0 |
| changing | Fresh | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 191 / 0 / 0 | 0 / 0 / 0 |
| changing | Keep | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 192 / 0 / 0 | 0 / 0 / 0 |
| changing | Swap | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 0.0% (0.0% to 0.0%) | 171 / 0 / 0 | 1 / 0 / 0 |
| changing | Gold | 84.5% (66.5% to 102.5%) | 84.5% (66.5% to 102.5%) | 84.5% (66.5% to 102.5%) | 197 / 0 / 0 | 188 / 0 / 0 |

Direct generations only. Pair counts under the two different rules, then counts over individual halves.

| Arm | both | extract-only | primary-only | neither | passing-halves | colon | wrong-prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| match | 300 | 12 | 0 | 536 | 1081 | 739 | 13 |
| when | 323 | 32 | 0 | 493 | 1159 | 444 | 22 |
| text | 107 | 0 | 0 | 105 | 312 | 0 | 0 |
| untrained | 0 | 0 | 0 | 212 | 208 | 0 | 0 |
| read | 2 | 0 | 0 | 209 | 204 | 0 | 0 |
| changing | 0 | 0 | 0 | 212 | 189 | 0 | 0 |

### Main outcomes on each training line

| Practice | Line | Direct | Extract | Fresh | Keep | Swap | Gold | Name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| match | 1 | 0.0% | 41.0% | 40.9% | 28.3% | 0.0% | 93.1% | 41.7% |
| match | 2 | 0.0% | 26.4% | 26.4% | 19.4% | 0.0% | 93.1% | 29.2% |
| match | 3 | 0.0% | 40.2% | 21.5% | 17.3% | 0.0% | 95.8% | 20.8% |
| match | 4 | 0.0% | 43.8% | 35.3% | 33.9% | 0.0% | 90.3% | 37.5% |
| match | 5 | 0.0% | 26.9% | 17.0% | 15.6% | 0.0% | 87.5% | 20.8% |
| match | 6 | 0.0% | 39.6% | 42.3% | 36.7% | 0.0% | 90.3% | 45.8% |
| match | 7 | 0.0% | 39.4% | 45.1% | 39.6% | 0.0% | 94.4% | 45.8% |
| match | 8 | 0.0% | 40.2% | 27.3% | 25.8% | 0.0% | 85.9% | 29.2% |
| match | 9 | 0.0% | 37.4% | 21.6% | 18.8% | 0.0% | 87.5% | 25.0% |
| match | 10 | 0.0% | 40.3% | 13.9% | 15.3% | 0.0% | 93.1% | 16.7% |
| match | 11 | 0.0% | 25.5% | 14.1% | 12.7% | 0.0% | 87.5% | 16.7% |
| match | 12 | 0.0% | 42.8% | 35.0% | 32.2% | 0.0% | 94.4% | 37.5% |
| when | 1 | 0.0% | 60.9% | 63.5% | 57.9% | 0.0% | 94.4% | 66.7% |
| when | 2 | 0.0% | 52.8% | 61.1% | 37.5% | 0.0% | 93.1% | 66.7% |
| when | 3 | 0.0% | 38.6% | 50.0% | 40.3% | 0.0% | 94.4% | 54.2% |
| when | 4 | 2.9% | 43.9% | 84.6% | 84.6% | 0.0% | 93.1% | 91.7% |
| when | 5 | 0.0% | 41.1% | 57.9% | 56.5% | 0.0% | 90.3% | 66.7% |
| when | 6 | 1.4% | 36.7% | 69.1% | 67.7% | 0.0% | 93.1% | 75.0% |
| when | 7 | 0.0% | 42.6% | 71.9% | 56.6% | 4.2% | 90.3% | 79.2% |
| when | 8 | 0.0% | 33.0% | 60.2% | 58.8% | 0.0% | 86.0% | 66.7% |
| when | 9 | 1.5% | 42.8% | 64.4% | 49.1% | 0.0% | 87.4% | 70.8% |
| when | 10 | 0.0% | 45.8% | 63.9% | 61.1% | 1.4% | 93.1% | 66.7% |
| when | 11 | 0.0% | 35.4% | 59.3% | 55.1% | 0.0% | 84.7% | 66.7% |
| when | 12 | 1.7% | 31.1% | 75.0% | 69.4% | 0.0% | 94.4% | 79.2% |
