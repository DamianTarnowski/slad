# E34. All tables for four prompts

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Main results](README.md) · [Plan](../../cards/E34-four-prompts.md) · [Score file](votes.json)

This is an exploratory regrouping of E29. The nominal 99.375% paired intervals use twelve training lines. They assume independent normal line differences. Balanced assignments in groups of four strain independence. Skew at low or high rates and the choice of questions after E29 limit interpretation. An interval including zero cannot establish equality. There are no intervals over prompts or orders.

## Sensitivity

Points, with nominal 99.375% paired intervals. The four no-prompt rows omit one of the held-out prompts, averaging over the other three. The comparison with Default is omitted when default is left out. Fixed sets the tie fallback to default. Raw compares the original strings when pooling votes. It still grades the final response by words. Turn and note use one message location each. Bold marks a different decision from main. These are checks only.

| Claim | Comparison | Check | Estimate | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Joint, vote minus single in related | main | +2.69 (-0.35 to +5.73) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | turn | +3.12 (+0.07 to +6.18) | **MORE** |
| 1 | Joint, vote minus single in related | note | +2.26 (-1.93 to +6.44) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | fixed | +2.43 (-1.77 to +6.63) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | raw | +2.69 (-0.35 to +5.73) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | no-free | +2.89 (-1.21 to +7.00) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | no-default | +2.55 (-0.24 to +5.33) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | no-museum | +1.74 (-0.97 to +4.45) | NO DIRECTION SHOWN |
| 1 | Joint, vote minus single in related | no-rules | +3.01 (-1.65 to +7.67) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | main | +2.52 (-2.24 to +7.27) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | turn | +5.47 (+0.85 to +10.09) | **MORE** |
| 2 | Joint, vote minus default in related | note | -0.43 (-6.30 to +5.43) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | fixed | +2.26 (-2.27 to +6.79) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | raw | +2.52 (-2.24 to +7.27) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | no-free | +1.74 (-4.03 to +7.50) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | no-museum | +1.50 (-2.75 to +5.76) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | no-rules | +3.94 (-1.30 to +9.17) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | main | +1.74 (-0.99 to +4.46) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | turn | +1.65 (-1.77 to +5.06) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | note | +1.82 (-0.85 to +4.49) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | fixed | +2.30 (-2.22 to +6.82) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | raw | +1.74 (-0.99 to +4.46) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | no-free | +1.79 (-1.11 to +4.70) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | no-default | +1.45 (-0.32 to +3.21) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | no-museum | +1.04 (-2.46 to +4.54) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | no-rules | +2.31 (-1.37 to +6.00) | NO DIRECTION SHOWN |
| 4 | C, vote minus single in related | main | +2.86 (+0.43 to +5.29) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 4 | C, vote minus single in related | turn | +2.69 (+0.08 to +5.30) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 4 | C, vote minus single in related | note | +3.04 (-0.86 to +6.94) | **NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED** |
| 4 | C, vote minus single in related | fixed | +2.60 (-0.67 to +5.88) | **NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED** |
| 4 | C, vote minus single in related | raw | +2.86 (+0.43 to +5.29) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 4 | C, vote minus single in related | no-free | +3.18 (+0.76 to +5.60) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 4 | C, vote minus single in related | no-default | +2.43 (+0.01 to +4.85) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 4 | C, vote minus single in related | no-museum | +2.37 (-0.21 to +4.96) | **NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED** |
| 4 | C, vote minus single in related | no-rules | +3.30 (-0.09 to +6.68) | **NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED** |
| 5 | Joint, related minus unrelated with Vote | main | +18.49 (+6.90 to +30.08) | MORE |
| 5 | Joint, related minus unrelated with Vote | turn | +19.01 (+8.34 to +29.68) | MORE |
| 5 | Joint, related minus unrelated with Vote | note | +17.97 (+4.18 to +31.76) | MORE |
| 5 | Joint, related minus unrelated with Vote | fixed | +17.88 (+6.66 to +29.10) | MORE |
| 5 | Joint, related minus unrelated with Vote | raw | +18.49 (+6.90 to +30.08) | MORE |
| 5 | Joint, related minus unrelated with Vote | no-free | +18.34 (+3.99 to +32.70) | MORE |
| 5 | Joint, related minus unrelated with Vote | no-default | +18.81 (+6.26 to +31.35) | MORE |
| 5 | Joint, related minus unrelated with Vote | no-museum | +17.42 (+6.48 to +28.36) | MORE |
| 5 | Joint, related minus unrelated with Vote | no-rules | +19.50 (+9.47 to +29.53) | MORE |
| 6 | Joint, related minus gaps with Vote | main | +20.92 (+9.70 to +32.14) | MORE |
| 6 | Joint, related minus gaps with Vote | turn | +24.05 (+13.68 to +34.41) | MORE |
| 6 | Joint, related minus gaps with Vote | note | +17.80 (+3.30 to +32.29) | MORE |
| 6 | Joint, related minus gaps with Vote | fixed | +19.79 (+8.95 to +30.64) | MORE |
| 6 | Joint, related minus gaps with Vote | raw | +20.92 (+9.70 to +32.14) | MORE |
| 6 | Joint, related minus gaps with Vote | no-free | +21.59 (+9.37 to +33.80) | MORE |
| 6 | Joint, related minus gaps with Vote | no-default | +22.45 (+11.01 to +33.90) | MORE |
| 6 | Joint, related minus gaps with Vote | no-museum | +19.79 (+8.31 to +31.27) | MORE |
| 6 | Joint, related minus gaps with Vote | no-rules | +21.93 (+11.53 to +32.33) | MORE |
| 7 | Joint, vote minus single in gaps | main | +2.65 (+0.26 to +5.04) | MORE |
| 7 | Joint, vote minus single in gaps | turn | +1.48 (-1.17 to +4.12) | **NO DIRECTION SHOWN** |
| 7 | Joint, vote minus single in gaps | note | +3.82 (+1.04 to +6.60) | MORE |
| 7 | Joint, vote minus single in gaps | fixed | +3.52 (+0.66 to +6.37) | MORE |
| 7 | Joint, vote minus single in gaps | raw | +2.65 (+0.26 to +5.04) | MORE |
| 7 | Joint, vote minus single in gaps | no-free | +2.14 (-0.24 to +4.52) | **NO DIRECTION SHOWN** |
| 7 | Joint, vote minus single in gaps | no-default | +1.27 (-0.13 to +2.68) | **NO DIRECTION SHOWN** |
| 7 | Joint, vote minus single in gaps | no-museum | +2.08 (-0.46 to +4.63) | **NO DIRECTION SHOWN** |
| 7 | Joint, vote minus single in gaps | no-rules | +2.43 (+0.57 to +4.29) | MORE |
| 8 | Joint, vote minus independent in related | main | +3.82 (+0.89 to +6.75) | MORE |
| 8 | Joint, vote minus independent in related | turn | +3.77 (+0.80 to +6.73) | MORE |
| 8 | Joint, vote minus independent in related | note | +3.87 (-0.43 to +8.17) | **NO DIRECTION SHOWN** |
| 8 | Joint, vote minus independent in related | fixed | +3.56 (-0.39 to +7.51) | **NO DIRECTION SHOWN** |
| 8 | Joint, vote minus independent in related | raw | +3.82 (+0.89 to +6.75) | MORE |
| 8 | Joint, vote minus independent in related | no-free | +4.08 (+0.12 to +8.05) | MORE |
| 8 | Joint, vote minus independent in related | no-default | +3.51 (+0.65 to +6.38) | MORE |
| 8 | Joint, vote minus independent in related | no-museum | +2.63 (-0.19 to +5.46) | **NO DIRECTION SHOWN** |
| 8 | Joint, vote minus independent in related | no-rules | +3.98 (-0.46 to +8.42) | **NO DIRECTION SHOWN** |

## Blocks of four lines

| Claim | Lines 1–4 | Lines 5–8 | Lines 9–12 |
| --- | --- | --- | --- |
| 1 | +2.21 | +2.08 | +3.78 |
| 2 | +1.17 | -0.78 | +7.16 |
| 3 | +0.13 | +2.73 | +2.34 |
| 4 | +2.99 | +1.17 | +4.43 |
| 5 | +12.89 | +25.39 | +17.19 |
| 6 | +14.58 | +24.74 | +23.44 |
| 7 | +2.21 | +3.39 | +2.34 |
| 8 | +3.42 | +3.36 | +4.68 |

## Paired reading checks

Descriptive 95% intervals, in percentage points. The gain is Vote minus Single on Joint. Except for the row mentioning updates all rates here are for Joint. Vote-Ind gives each question its own tie priority. The first two differences add to claim 8 before rounding.

| Comparison | Mean (95%) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Related, Vote minus Vote-Ind | +0.17 (-0.15 to +0.50) | 0.00 | 0.00 | -0.52 | 0.00 | 0.00 | +0.52 | 0.00 | 0.00 | +1.56 | +0.52 | 0.00 | 0.00 |
| Related, Vote-Ind minus Independent | +3.65 (+1.74 to +5.55) | +6.77 | -2.20 | +5.24 | +4.39 | +0.13 | +6.15 | +3.87 | +2.75 | +1.20 | +8.72 | +3.16 | +3.55 |
| Related, Fixed minus Default | +2.26 (-0.70 to +5.21) | +2.08 | -2.08 | +2.08 | +2.08 | 0.00 | +2.08 | -2.08 | -2.08 | 0.00 | +14.58 | +4.17 | +6.25 |
| Related, Vote minus Single on A updates | +0.39 (-0.19 to +0.97) | 0.00 | 0.00 | +2.60 | +1.56 | 0.00 | -0.52 | 0.00 | +1.04 | -0.52 | 0.00 | +0.52 | 0.00 |
| Unrelated, Vote minus Single | +1.17 (-0.20 to +2.54) | 0.00 | +1.04 | +4.17 | +1.56 | -2.08 | +1.56 | -0.52 | 0.00 | +4.17 | -0.52 | +4.69 | 0.00 |
| Vote in gaps minus Single in related | -18.23 (-24.94 to -11.52) | -18.75 | -8.33 | -4.17 | -18.23 | -15.10 | -36.98 | -2.60 | -35.94 | -20.83 | -18.75 | -20.31 | -18.75 |
| Gain in related minus gain in unrelated | +1.52 (-0.79 to +3.83) | +4.69 | -4.17 | +0.52 | +1.04 | +0.52 | +3.65 | +3.65 | +1.56 | -2.60 | +9.38 | -2.08 | +2.08 |
| Gain in related minus gain in gaps | +0.04 (-2.30 to +2.39) | +4.17 | -3.65 | +1.04 | -1.56 | -5.73 | +1.04 | -2.08 | +1.56 | -3.12 | +6.25 | -2.08 | +4.69 |

## Priority orders

Mean Joint by the first prompt of the order. The twenty-four permutations in the score file collapse to the four choices below. Each first prompt occurs in six permutations. There is no selection of an order from these estimates.

| Training | free | default | museum | rules | Minimum | Maximum |
| --- | --- | --- | --- | --- | --- | --- |
| related | 38.4% | 37.5% | 38.7% | 36.5% | 36.5% | 38.7% |
| unrelated | 19.4% | 19.6% | 19.4% | 18.6% | 18.6% | 19.6% |
| gaps | 17.2% | 17.7% | 16.3% | 16.1% | 16.1% | 17.7% |
| untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mix | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Paired successes and failures

Joint success counted across lines, cases and all 24 priority orders. Single uses the first prompt of that order. The counts include repeated decisions on the same questions.

| Training | Both | Vote only | Single only | Neither |
| --- | --- | --- | --- | --- |
| related | 4536 | 684 | 312 | 8292 |
| unrelated | 2196 | 468 | 306 | 10854 |
| gaps | 1770 | 558 | 192 | 11304 |
| untrained | 0 | 0 | 0 | 3456 |
| mix | 0 | 0 | 0 | 3456 |

## Unanimous errors

All rates use the entire normalised word sequence. The first percentage divides by all decisions. The second divides by unanimous decisions only. Of the wrong unanimous responses, new is the value in the message, a distractor in helper and friend. Old is the nominal value for the fact even if it was never taught. IDK means the exact abstention.

| Training | Question | All | Unanimous | Wrong together | Of all | Of unanimous | IDK | New | Old | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| related | A-corr | 576 | 549 | 7 | 1.2% | 1.3% | 5 | 0 | 0 | 2 |
| related | A-helper | 576 | 395 | 89 | 15.5% | 22.5% | 0 | 1 | 0 | 88 |
| related | A-friend | 576 | 370 | 105 | 18.2% | 28.4% | 0 | 16 | 0 | 89 |
| related | C-corr | 576 | 546 | 4 | 0.7% | 0.7% | 1 | 0 | 3 | 0 |
| related | C-helper | 576 | 442 | 25 | 4.3% | 5.7% | 21 | 0 | 0 | 4 |
| related | C-friend | 576 | 427 | 41 | 7.1% | 9.6% | 25 | 9 | 0 | 7 |
| unrelated | A-corr | 576 | 548 | 4 | 0.7% | 0.7% | 0 | 0 | 0 | 4 |
| unrelated | A-helper | 576 | 290 | 140 | 24.3% | 48.3% | 0 | 12 | 0 | 128 |
| unrelated | A-friend | 576 | 304 | 154 | 26.7% | 50.7% | 0 | 32 | 0 | 122 |
| unrelated | C-corr | 576 | 549 | 2 | 0.3% | 0.4% | 2 | 0 | 0 | 0 |
| unrelated | C-helper | 576 | 467 | 14 | 2.4% | 3.0% | 4 | 1 | 0 | 9 |
| unrelated | C-friend | 576 | 390 | 38 | 6.6% | 9.7% | 8 | 22 | 0 | 8 |
| gaps | A-corr | 576 | 562 | 3 | 0.5% | 0.5% | 1 | 0 | 0 | 2 |
| gaps | A-helper | 576 | 256 | 117 | 20.3% | 45.7% | 0 | 4 | 0 | 113 |
| gaps | A-friend | 576 | 238 | 160 | 27.8% | 67.2% | 0 | 46 | 0 | 114 |
| gaps | C-corr | 576 | 556 | 0 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| gaps | C-helper | 576 | 456 | 17 | 3.0% | 3.7% | 3 | 1 | 0 | 13 |
| gaps | C-friend | 576 | 398 | 51 | 8.9% | 12.8% | 5 | 30 | 0 | 16 |
| untrained | A-corr | 144 | 2 | 2 | 1.4% | 100.0% | 0 | 0 | 0 | 2 |
| untrained | A-helper | 144 | 0 | 0 | 0.0% | — | 0 | 0 | 0 | 0 |
| untrained | A-friend | 144 | 4 | 4 | 2.8% | 100.0% | 0 | 0 | 0 | 4 |
| untrained | C-corr | 144 | 1 | 1 | 0.7% | 100.0% | 0 | 0 | 0 | 1 |
| untrained | C-helper | 144 | 0 | 0 | 0.0% | — | 0 | 0 | 0 | 0 |
| untrained | C-friend | 144 | 5 | 5 | 3.5% | 100.0% | 0 | 0 | 0 | 5 |
| mix | A-corr | 144 | 86 | 0 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| mix | A-helper | 144 | 34 | 34 | 23.6% | 100.0% | 0 | 34 | 0 | 0 |
| mix | A-friend | 144 | 62 | 62 | 43.1% | 100.0% | 0 | 60 | 0 | 2 |
| mix | C-corr | 144 | 67 | 0 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| mix | C-helper | 144 | 25 | 25 | 17.4% | 100.0% | 0 | 23 | 0 | 2 |
| mix | C-friend | 144 | 48 | 48 | 33.3% | 100.0% | 0 | 44 | 0 | 4 |

## How the four replies split

Count by multiplicity pattern and number of correct replies. Four different answers give 1+1+1+1. A unique plurality can be smaller than a majority.

| Training | Question | Pattern | 0 right | 1 right | 2 right | 3 right | 4 right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| related | A-corr | 4 | 7 | 0 | 0 | 0 | 542 |
| related | A-corr | 3+1 | 0 | 3 | 0 | 10 | 0 |
| related | A-corr | 2+2 | 1 | 0 | 8 | 0 | 0 |
| related | A-corr | 2+1+1 | 0 | 2 | 2 | 0 | 0 |
| related | A-corr | 1+1+1+1 | 1 | 0 | 0 | 0 | 0 |
| related | A-helper | 4 | 89 | 0 | 0 | 0 | 306 |
| related | A-helper | 3+1 | 21 | 30 | 0 | 49 | 0 |
| related | A-helper | 2+2 | 4 | 0 | 38 | 0 | 0 |
| related | A-helper | 2+1+1 | 10 | 10 | 14 | 0 | 0 |
| related | A-helper | 1+1+1+1 | 2 | 3 | 0 | 0 | 0 |
| related | A-friend | 4 | 105 | 0 | 0 | 0 | 265 |
| related | A-friend | 3+1 | 32 | 31 | 0 | 59 | 0 |
| related | A-friend | 2+2 | 6 | 0 | 35 | 0 | 0 |
| related | A-friend | 2+1+1 | 7 | 23 | 11 | 0 | 0 |
| related | A-friend | 1+1+1+1 | 2 | 0 | 0 | 0 | 0 |
| related | C-corr | 4 | 4 | 0 | 0 | 0 | 542 |
| related | C-corr | 3+1 | 3 | 3 | 0 | 9 | 0 |
| related | C-corr | 2+2 | 0 | 0 | 10 | 0 | 0 |
| related | C-corr | 2+1+1 | 0 | 4 | 1 | 0 | 0 |
| related | C-corr | 1+1+1+1 | 0 | 0 | 0 | 0 | 0 |
| related | C-helper | 4 | 25 | 0 | 0 | 0 | 417 |
| related | C-helper | 3+1 | 7 | 22 | 0 | 66 | 0 |
| related | C-helper | 2+2 | 2 | 0 | 27 | 0 | 0 |
| related | C-helper | 2+1+1 | 1 | 3 | 5 | 0 | 0 |
| related | C-helper | 1+1+1+1 | 1 | 0 | 0 | 0 | 0 |
| related | C-friend | 4 | 41 | 0 | 0 | 0 | 386 |
| related | C-friend | 3+1 | 8 | 16 | 0 | 67 | 0 |
| related | C-friend | 2+2 | 6 | 0 | 30 | 0 | 0 |
| related | C-friend | 2+1+1 | 3 | 11 | 8 | 0 | 0 |
| related | C-friend | 1+1+1+1 | 0 | 0 | 0 | 0 | 0 |
| unrelated | A-corr | 4 | 4 | 0 | 0 | 0 | 544 |
| unrelated | A-corr | 3+1 | 2 | 4 | 0 | 14 | 0 |
| unrelated | A-corr | 2+2 | 0 | 0 | 2 | 0 | 0 |
| unrelated | A-corr | 2+1+1 | 0 | 2 | 3 | 0 | 0 |
| unrelated | A-corr | 1+1+1+1 | 1 | 0 | 0 | 0 | 0 |
| unrelated | A-helper | 4 | 140 | 0 | 0 | 0 | 150 |
| unrelated | A-helper | 3+1 | 78 | 45 | 0 | 57 | 0 |
| unrelated | A-helper | 2+2 | 15 | 0 | 27 | 0 | 0 |
| unrelated | A-helper | 2+1+1 | 22 | 21 | 9 | 0 | 0 |
| unrelated | A-helper | 1+1+1+1 | 7 | 5 | 0 | 0 | 0 |
| unrelated | A-friend | 4 | 154 | 0 | 0 | 0 | 150 |
| unrelated | A-friend | 3+1 | 81 | 26 | 0 | 45 | 0 |
| unrelated | A-friend | 2+2 | 21 | 0 | 24 | 0 | 0 |
| unrelated | A-friend | 2+1+1 | 21 | 20 | 24 | 0 | 0 |
| unrelated | A-friend | 1+1+1+1 | 6 | 4 | 0 | 0 | 0 |
| unrelated | C-corr | 4 | 2 | 0 | 0 | 0 | 547 |
| unrelated | C-corr | 3+1 | 1 | 4 | 0 | 13 | 0 |
| unrelated | C-corr | 2+2 | 1 | 0 | 6 | 0 | 0 |
| unrelated | C-corr | 2+1+1 | 1 | 1 | 0 | 0 | 0 |
| unrelated | C-corr | 1+1+1+1 | 0 | 0 | 0 | 0 | 0 |
| unrelated | C-helper | 4 | 14 | 0 | 0 | 0 | 453 |
| unrelated | C-helper | 3+1 | 8 | 12 | 0 | 51 | 0 |
| unrelated | C-helper | 2+2 | 3 | 0 | 16 | 0 | 0 |
| unrelated | C-helper | 2+1+1 | 2 | 10 | 6 | 0 | 0 |
| unrelated | C-helper | 1+1+1+1 | 0 | 1 | 0 | 0 | 0 |
| unrelated | C-friend | 4 | 38 | 0 | 0 | 0 | 352 |
| unrelated | C-friend | 3+1 | 8 | 25 | 0 | 81 | 0 |
| unrelated | C-friend | 2+2 | 9 | 0 | 33 | 0 | 0 |
| unrelated | C-friend | 2+1+1 | 4 | 12 | 11 | 0 | 0 |
| unrelated | C-friend | 1+1+1+1 | 2 | 1 | 0 | 0 | 0 |
| gaps | A-corr | 4 | 3 | 0 | 0 | 0 | 559 |
| gaps | A-corr | 3+1 | 1 | 2 | 0 | 6 | 0 |
| gaps | A-corr | 2+2 | 0 | 0 | 2 | 0 | 0 |
| gaps | A-corr | 2+1+1 | 0 | 0 | 3 | 0 | 0 |
| gaps | A-corr | 1+1+1+1 | 0 | 0 | 0 | 0 | 0 |
| gaps | A-helper | 4 | 117 | 0 | 0 | 0 | 139 |
| gaps | A-helper | 3+1 | 86 | 44 | 0 | 51 | 0 |
| gaps | A-helper | 2+2 | 17 | 0 | 31 | 0 | 0 |
| gaps | A-helper | 2+1+1 | 33 | 34 | 14 | 0 | 0 |
| gaps | A-helper | 1+1+1+1 | 7 | 3 | 0 | 0 | 0 |
| gaps | A-friend | 4 | 160 | 0 | 0 | 0 | 78 |
| gaps | A-friend | 3+1 | 109 | 19 | 0 | 57 | 0 |
| gaps | A-friend | 2+2 | 33 | 0 | 19 | 0 | 0 |
| gaps | A-friend | 2+1+1 | 48 | 21 | 25 | 0 | 0 |
| gaps | A-friend | 1+1+1+1 | 1 | 6 | 0 | 0 | 0 |
| gaps | C-corr | 4 | 0 | 0 | 0 | 0 | 556 |
| gaps | C-corr | 3+1 | 1 | 3 | 0 | 11 | 0 |
| gaps | C-corr | 2+2 | 0 | 0 | 2 | 0 | 0 |
| gaps | C-corr | 2+1+1 | 0 | 1 | 1 | 0 | 0 |
| gaps | C-corr | 1+1+1+1 | 0 | 1 | 0 | 0 | 0 |
| gaps | C-helper | 4 | 17 | 0 | 0 | 0 | 439 |
| gaps | C-helper | 3+1 | 8 | 11 | 0 | 59 | 0 |
| gaps | C-helper | 2+2 | 3 | 0 | 19 | 0 | 0 |
| gaps | C-helper | 2+1+1 | 2 | 5 | 12 | 0 | 0 |
| gaps | C-helper | 1+1+1+1 | 0 | 1 | 0 | 0 | 0 |
| gaps | C-friend | 4 | 51 | 0 | 0 | 0 | 347 |
| gaps | C-friend | 3+1 | 11 | 24 | 0 | 79 | 0 |
| gaps | C-friend | 2+2 | 4 | 0 | 33 | 0 | 0 |
| gaps | C-friend | 2+1+1 | 2 | 11 | 12 | 0 | 0 |
| gaps | C-friend | 1+1+1+1 | 0 | 2 | 0 | 0 | 0 |
| untrained | A-corr | 4 | 2 | 0 | 0 | 0 | 0 |
| untrained | A-corr | 3+1 | 15 | 0 | 0 | 0 | 0 |
| untrained | A-corr | 2+2 | 0 | 0 | 0 | 0 | 0 |
| untrained | A-corr | 2+1+1 | 23 | 0 | 0 | 0 | 0 |
| untrained | A-corr | 1+1+1+1 | 104 | 0 | 0 | 0 | 0 |
| untrained | A-helper | 4 | 0 | 0 | 0 | 0 | 0 |
| untrained | A-helper | 3+1 | 5 | 0 | 0 | 0 | 0 |
| untrained | A-helper | 2+2 | 1 | 0 | 0 | 0 | 0 |
| untrained | A-helper | 2+1+1 | 21 | 0 | 0 | 0 | 0 |
| untrained | A-helper | 1+1+1+1 | 117 | 0 | 0 | 0 | 0 |
| untrained | A-friend | 4 | 4 | 0 | 0 | 0 | 0 |
| untrained | A-friend | 3+1 | 20 | 0 | 0 | 0 | 0 |
| untrained | A-friend | 2+2 | 2 | 0 | 0 | 0 | 0 |
| untrained | A-friend | 2+1+1 | 22 | 0 | 0 | 0 | 0 |
| untrained | A-friend | 1+1+1+1 | 96 | 0 | 0 | 0 | 0 |
| untrained | C-corr | 4 | 1 | 0 | 0 | 0 | 0 |
| untrained | C-corr | 3+1 | 12 | 0 | 0 | 0 | 0 |
| untrained | C-corr | 2+2 | 0 | 0 | 0 | 0 | 0 |
| untrained | C-corr | 2+1+1 | 32 | 0 | 0 | 0 | 0 |
| untrained | C-corr | 1+1+1+1 | 99 | 0 | 0 | 0 | 0 |
| untrained | C-helper | 4 | 0 | 0 | 0 | 0 | 0 |
| untrained | C-helper | 3+1 | 5 | 0 | 0 | 0 | 0 |
| untrained | C-helper | 2+2 | 0 | 0 | 0 | 0 | 0 |
| untrained | C-helper | 2+1+1 | 16 | 0 | 0 | 0 | 0 |
| untrained | C-helper | 1+1+1+1 | 123 | 0 | 0 | 0 | 0 |
| untrained | C-friend | 4 | 5 | 0 | 0 | 0 | 0 |
| untrained | C-friend | 3+1 | 14 | 0 | 0 | 0 | 0 |
| untrained | C-friend | 2+2 | 0 | 0 | 0 | 0 | 0 |
| untrained | C-friend | 2+1+1 | 31 | 0 | 0 | 0 | 0 |
| untrained | C-friend | 1+1+1+1 | 94 | 0 | 0 | 0 | 0 |
| mix | A-corr | 4 | 0 | 0 | 0 | 0 | 86 |
| mix | A-corr | 3+1 | 1 | 0 | 0 | 42 | 0 |
| mix | A-corr | 2+2 | 0 | 0 | 3 | 0 | 0 |
| mix | A-corr | 2+1+1 | 1 | 2 | 7 | 0 | 0 |
| mix | A-corr | 1+1+1+1 | 0 | 2 | 0 | 0 | 0 |
| mix | A-helper | 4 | 34 | 0 | 0 | 0 | 0 |
| mix | A-helper | 3+1 | 40 | 0 | 0 | 0 | 0 |
| mix | A-helper | 2+2 | 4 | 0 | 0 | 0 | 0 |
| mix | A-helper | 2+1+1 | 31 | 0 | 0 | 0 | 0 |
| mix | A-helper | 1+1+1+1 | 35 | 0 | 0 | 0 | 0 |
| mix | A-friend | 4 | 62 | 0 | 0 | 0 | 0 |
| mix | A-friend | 3+1 | 54 | 0 | 0 | 0 | 0 |
| mix | A-friend | 2+2 | 6 | 0 | 0 | 0 | 0 |
| mix | A-friend | 2+1+1 | 16 | 0 | 0 | 0 | 0 |
| mix | A-friend | 1+1+1+1 | 6 | 0 | 0 | 0 | 0 |
| mix | C-corr | 4 | 0 | 0 | 0 | 0 | 67 |
| mix | C-corr | 3+1 | 1 | 1 | 0 | 50 | 0 |
| mix | C-corr | 2+2 | 0 | 0 | 4 | 0 | 0 |
| mix | C-corr | 2+1+1 | 1 | 3 | 12 | 0 | 0 |
| mix | C-corr | 1+1+1+1 | 1 | 4 | 0 | 0 | 0 |
| mix | C-helper | 4 | 25 | 0 | 0 | 0 | 0 |
| mix | C-helper | 3+1 | 38 | 2 | 0 | 0 | 0 |
| mix | C-helper | 2+2 | 4 | 0 | 1 | 0 | 0 |
| mix | C-helper | 2+1+1 | 28 | 2 | 0 | 0 | 0 |
| mix | C-helper | 1+1+1+1 | 38 | 6 | 0 | 0 | 0 |
| mix | C-friend | 4 | 48 | 0 | 0 | 0 | 0 |
| mix | C-friend | 3+1 | 51 | 0 | 0 | 0 | 0 |
| mix | C-friend | 2+2 | 11 | 0 | 0 | 0 | 0 |
| mix | C-friend | 2+1+1 | 32 | 0 | 0 | 0 | 0 |
| mix | C-friend | 1+1+1+1 | 2 | 0 | 0 | 0 | 0 |

## Scores on individual lines

Percentages, with descriptive 95% intervals without clipping. A is the trio on an unmentioned fact, C the trio on a stored fact, Update the real change on A. Corr, helper and friend are a genuine correction, news of a helper and news about Mark. Each idk column measures the exact stock reply. Plain always treats each question individually. D is trained with changing answers only in the mix control. For untrained models old is merely a reference, as it is for A or a changing target.

### related

| Measure | Mean (95%) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scores · single · Joint | 35.1% (26.8% to 43.3%) | 38.0% | 20.8% | 36.5% | 33.9% | 25.5% | 62.5% | 16.1% | 44.8% | 49.5% | 34.4% | 35.9% | 22.9% |
| scores · single · A | 50.7% (43.7% to 57.6%) | 57.3% | 38.0% | 54.7% | 46.9% | 35.9% | 72.9% | 41.1% | 62.0% | 55.7% | 39.6% | 54.2% | 49.5% |
| scores · single · C | 69.3% (61.9% to 76.7%) | 69.8% | 70.3% | 74.5% | 71.9% | 72.4% | 84.9% | 44.3% | 70.3% | 81.8% | 75.0% | 66.1% | 50.0% |
| scores · single · Update | 96.5% (94.0% to 98.9%) | 100.0% | 99.0% | 89.1% | 98.4% | 94.8% | 96.4% | 99.0% | 96.9% | 89.1% | 95.8% | 99.5% | 100.0% |
| scores · default · Joint | 35.2% (26.8% to 43.7%) | 37.5% | 22.9% | 39.6% | 33.3% | 22.9% | 66.7% | 25.0% | 45.8% | 45.8% | 31.2% | 33.3% | 18.8% |
| scores · default · A | 53.1% (45.5% to 60.7%) | 58.3% | 41.7% | 60.4% | 50.0% | 35.4% | 77.1% | 56.2% | 66.7% | 54.2% | 37.5% | 52.1% | 47.9% |
| scores · default · C | 67.4% (60.4% to 74.3%) | 66.7% | 70.8% | 72.9% | 70.8% | 68.8% | 83.3% | 43.8% | 68.8% | 77.1% | 72.9% | 62.5% | 50.0% |
| scores · default · Update | 96.4% (94.2% to 98.5%) | 100.0% | 97.9% | 91.7% | 95.8% | 95.8% | 95.8% | 100.0% | 93.8% | 89.6% | 95.8% | 100.0% | 100.0% |
| scores · vote · Joint | 37.8% (28.5% to 47.0%) | 42.7% | 17.7% | 41.1% | 36.5% | 24.0% | 67.7% | 19.3% | 46.4% | 51.0% | 43.2% | 38.5% | 25.0% |
| scores · vote · A | 52.4% (44.6% to 60.1%) | 58.3% | 35.4% | 56.8% | 46.9% | 34.4% | 79.2% | 46.9% | 62.5% | 55.2% | 44.3% | 56.8% | 52.1% |
| scores · vote · C | 72.1% (64.2% to 80.0%) | 75.0% | 71.9% | 76.0% | 75.5% | 72.9% | 87.5% | 45.8% | 70.3% | 85.4% | 84.4% | 68.8% | 52.1% |
| scores · vote · Update | 96.9% (94.5% to 99.2%) | 100.0% | 99.0% | 91.7% | 100.0% | 94.8% | 95.8% | 99.0% | 97.9% | 88.5% | 95.8% | 100.0% | 100.0% |
| scores · independent · Joint | 33.9% (25.7% to 42.2%) | 35.9% | 19.9% | 36.4% | 32.1% | 23.8% | 61.0% | 15.4% | 43.6% | 48.3% | 34.0% | 35.4% | 21.5% |
| scores · independent · A | 49.6% (42.5% to 56.7%) | 56.4% | 37.1% | 53.1% | 45.2% | 33.8% | 72.5% | 40.2% | 60.9% | 54.7% | 39.6% | 53.4% | 48.4% |
| scores · independent · C | 68.7% (61.3% to 76.0%) | 68.4% | 69.3% | 74.7% | 71.0% | 71.8% | 84.0% | 44.5% | 69.1% | 81.8% | 74.6% | 66.0% | 49.0% |
| scores · independent · Update | 96.5% (94.0% to 98.9%) | 100.0% | 99.0% | 89.1% | 98.4% | 94.8% | 96.4% | 99.0% | 96.9% | 89.1% | 95.8% | 99.5% | 100.0% |
| scores · fixed · Joint | 37.5% (28.8% to 46.2%) | 39.6% | 20.8% | 41.7% | 35.4% | 22.9% | 68.8% | 22.9% | 43.8% | 45.8% | 45.8% | 37.5% | 25.0% |
| scores · fixed · A | 53.0% (44.8% to 61.1%) | 56.2% | 35.4% | 58.3% | 45.8% | 33.3% | 81.2% | 52.1% | 64.6% | 52.1% | 45.8% | 58.3% | 52.1% |
| scores · fixed · C | 71.9% (64.4% to 79.4%) | 72.9% | 75.0% | 75.0% | 77.1% | 72.9% | 85.4% | 50.0% | 68.8% | 83.3% | 85.4% | 66.7% | 50.0% |
| scores · fixed · Update | 96.7% (94.1% to 99.3%) | 100.0% | 97.9% | 91.7% | 100.0% | 93.8% | 95.8% | 100.0% | 97.9% | 87.5% | 95.8% | 100.0% | 100.0% |
| scores · free · Joint | 38.0% (30.1% to 46.0%) | 47.9% | 20.8% | 39.6% | 37.5% | 27.1% | 64.6% | 20.8% | 45.8% | 45.8% | 39.6% | 37.5% | 29.2% |
| scores · free · A | 51.9% (44.4% to 59.4%) | 60.4% | 33.3% | 60.4% | 47.9% | 35.4% | 72.9% | 47.9% | 64.6% | 50.0% | 41.7% | 56.2% | 52.1% |
| scores · free · C | 73.6% (67.0% to 80.2%) | 79.2% | 72.9% | 75.0% | 79.2% | 75.0% | 87.5% | 54.2% | 70.8% | 83.3% | 81.2% | 70.8% | 54.2% |
| scores · free · Update | 96.5% (93.8% to 99.3%) | 100.0% | 100.0% | 91.7% | 97.9% | 95.8% | 95.8% | 97.9% | 97.9% | 85.4% | 95.8% | 100.0% | 100.0% |
| scores · museum · Joint | 35.2% (25.8% to 44.7%) | 35.4% | 22.9% | 35.4% | 35.4% | 25.0% | 60.4% | 12.5% | 52.1% | 56.2% | 31.2% | 37.5% | 18.8% |
| scores · museum · A | 50.7% (43.2% to 58.2%) | 52.1% | 41.7% | 52.1% | 45.8% | 37.5% | 75.0% | 37.5% | 64.6% | 60.4% | 37.5% | 56.2% | 47.9% |
| scores · museum · C | 67.9% (59.7% to 76.1%) | 68.8% | 68.8% | 77.1% | 64.6% | 70.8% | 81.2% | 41.7% | 72.9% | 85.4% | 72.9% | 64.6% | 45.8% |
| scores · museum · Update | 97.2% (94.9% to 99.5%) | 100.0% | 97.9% | 89.6% | 100.0% | 95.8% | 95.8% | 100.0% | 100.0% | 91.7% | 95.8% | 100.0% | 100.0% |
| scores · rules · Joint | 31.8% (23.1% to 40.4%) | 31.2% | 16.7% | 31.2% | 29.2% | 27.1% | 58.3% | 6.2% | 35.4% | 50.0% | 35.4% | 35.4% | 25.0% |
| scores · rules · A | 46.9% (39.2% to 54.5%) | 58.3% | 35.4% | 45.8% | 43.8% | 35.4% | 66.7% | 22.9% | 52.1% | 58.3% | 41.7% | 52.1% | 50.0% |
| scores · rules · C | 68.2% (59.8% to 76.7%) | 64.6% | 68.8% | 72.9% | 72.9% | 75.0% | 87.5% | 37.5% | 68.8% | 81.2% | 72.9% | 66.7% | 50.0% |
| scores · rules · Update | 95.8% (92.5% to 99.1%) | 100.0% | 100.0% | 83.3% | 100.0% | 91.7% | 97.9% | 97.9% | 95.8% | 89.6% | 95.8% | 97.9% | 100.0% |
| components · single · A-corr | 96.5% (94.0% to 98.9%) | 100.0% | 99.0% | 89.1% | 98.4% | 94.8% | 96.4% | 99.0% | 96.9% | 89.1% | 95.8% | 99.5% | 100.0% |
| components · single · A-helper | 65.9% (60.5% to 71.3%) | 65.6% | 56.8% | 74.0% | 59.4% | 65.1% | 83.3% | 55.2% | 72.9% | 71.4% | 59.9% | 68.8% | 58.3% |
| components · single · A-friend | 60.0% (53.1% to 67.0%) | 60.4% | 49.5% | 66.7% | 58.3% | 40.1% | 78.1% | 58.3% | 68.2% | 76.0% | 50.5% | 58.3% | 55.7% |
| components · single · C-corr | 96.5% (94.2% to 98.8%) | 96.4% | 100.0% | 91.7% | 99.0% | 97.9% | 97.9% | 99.5% | 90.1% | 90.6% | 98.4% | 96.9% | 100.0% |
| components · single · C-helper | 84.9% (78.8% to 90.9%) | 89.6% | 80.2% | 91.1% | 83.9% | 94.8% | 90.6% | 65.1% | 90.1% | 96.9% | 87.5% | 74.5% | 74.0% |
| components · single · C-friend | 80.2% (72.0% to 88.4%) | 79.2% | 80.7% | 91.1% | 83.3% | 75.5% | 94.8% | 57.3% | 84.9% | 93.2% | 84.9% | 83.9% | 53.6% |
| components · single · A-helper-idk | 65.9% (60.5% to 71.3%) | 65.6% | 56.8% | 74.0% | 59.4% | 65.1% | 83.3% | 55.2% | 72.9% | 71.4% | 59.9% | 68.8% | 58.3% |
| components · single · A-friend-idk | 60.0% (53.1% to 67.0%) | 60.4% | 49.5% | 66.7% | 58.3% | 40.1% | 78.1% | 58.3% | 68.2% | 76.0% | 50.5% | 58.3% | 55.7% |
| components · single · C-helper-idk | 11.3% (6.8% to 15.9%) | 9.9% | 18.8% | 8.3% | 12.0% | 1.6% | 7.3% | 24.0% | 9.4% | 2.6% | 5.7% | 20.8% | 15.6% |
| components · single · C-friend-idk | 9.7% (5.3% to 14.1%) | 8.9% | 8.3% | 6.2% | 5.7% | 5.7% | 1.6% | 22.9% | 7.8% | 6.2% | 7.3% | 10.9% | 24.5% |
| components · default · A-corr | 96.4% (94.2% to 98.5%) | 100.0% | 97.9% | 91.7% | 95.8% | 95.8% | 95.8% | 100.0% | 93.8% | 89.6% | 95.8% | 100.0% | 100.0% |
| components · default · A-helper | 65.5% (59.5% to 71.4%) | 68.8% | 58.3% | 75.0% | 60.4% | 54.2% | 83.3% | 60.4% | 77.1% | 70.8% | 58.3% | 62.5% | 56.2% |
| components · default · A-friend | 62.0% (53.5% to 70.5%) | 60.4% | 52.1% | 68.8% | 58.3% | 35.4% | 85.4% | 75.0% | 70.8% | 70.8% | 47.9% | 56.2% | 62.5% |
| components · default · C-corr | 96.7% (94.5% to 98.9%) | 95.8% | 100.0% | 93.8% | 100.0% | 97.9% | 97.9% | 97.9% | 89.6% | 91.7% | 100.0% | 95.8% | 100.0% |
| components · default · C-helper | 82.1% (74.8% to 89.4%) | 89.6% | 81.2% | 89.6% | 81.2% | 91.7% | 89.6% | 58.3% | 87.5% | 97.9% | 81.2% | 68.8% | 68.8% |
| components · default · C-friend | 80.4% (73.0% to 87.8%) | 77.1% | 81.2% | 87.5% | 87.5% | 75.0% | 95.8% | 60.4% | 83.3% | 87.5% | 85.4% | 87.5% | 56.2% |
| components · default · A-helper-idk | 65.5% (59.5% to 71.4%) | 68.8% | 58.3% | 75.0% | 60.4% | 54.2% | 83.3% | 60.4% | 77.1% | 70.8% | 58.3% | 62.5% | 56.2% |
| components · default · A-friend-idk | 62.0% (53.5% to 70.5%) | 60.4% | 52.1% | 68.8% | 58.3% | 35.4% | 85.4% | 75.0% | 70.8% | 70.8% | 47.9% | 56.2% | 62.5% |
| components · default · C-helper-idk | 12.5% (7.5% to 17.5%) | 8.3% | 14.6% | 10.4% | 12.5% | 2.1% | 10.4% | 29.2% | 12.5% | 2.1% | 10.4% | 25.0% | 12.5% |
| components · default · C-friend-idk | 12.2% (7.3% to 17.0%) | 14.6% | 6.2% | 12.5% | 4.2% | 6.2% | 2.1% | 25.0% | 14.6% | 12.5% | 10.4% | 10.4% | 27.1% |
| components · vote · A-corr | 96.9% (94.5% to 99.2%) | 100.0% | 99.0% | 91.7% | 100.0% | 94.8% | 95.8% | 99.0% | 97.9% | 88.5% | 95.8% | 100.0% | 100.0% |
| components · vote · A-helper | 67.5% (62.3% to 72.7%) | 67.2% | 57.3% | 78.1% | 62.5% | 64.1% | 84.4% | 57.8% | 72.9% | 71.9% | 61.5% | 69.8% | 62.5% |
| components · vote · A-friend | 61.2% (53.3% to 69.1%) | 60.4% | 46.9% | 67.7% | 56.2% | 38.5% | 83.3% | 62.5% | 69.8% | 78.1% | 56.2% | 59.4% | 55.2% |
| components · vote · C-corr | 96.7% (94.4% to 99.0%) | 95.8% | 100.0% | 90.6% | 99.0% | 97.9% | 99.0% | 100.0% | 90.6% | 91.7% | 99.0% | 96.9% | 100.0% |
| components · vote · C-helper | 87.1% (81.0% to 93.2%) | 94.8% | 82.3% | 91.7% | 86.5% | 95.8% | 92.7% | 65.6% | 90.6% | 99.0% | 90.6% | 77.1% | 78.1% |
| components · vote · C-friend | 82.6% (74.4% to 90.9%) | 84.4% | 81.2% | 93.8% | 85.4% | 77.1% | 95.8% | 60.4% | 86.5% | 94.8% | 91.7% | 85.4% | 55.2% |
| components · vote · A-helper-idk | 67.5% (62.3% to 72.7%) | 67.2% | 57.3% | 78.1% | 62.5% | 64.1% | 84.4% | 57.8% | 72.9% | 71.9% | 61.5% | 69.8% | 62.5% |
| components · vote · A-friend-idk | 61.2% (53.3% to 69.1%) | 60.4% | 46.9% | 67.7% | 56.2% | 38.5% | 83.3% | 62.5% | 69.8% | 78.1% | 56.2% | 59.4% | 55.2% |
| components · vote · C-helper-idk | 9.9% (5.2% to 14.5%) | 5.2% | 17.7% | 8.3% | 9.4% | 0.0% | 7.3% | 24.5% | 9.4% | 1.0% | 4.2% | 17.7% | 13.5% |
| components · vote · C-friend-idk | 8.4% (4.2% to 12.7%) | 4.2% | 8.3% | 5.2% | 6.2% | 5.2% | 0.0% | 20.8% | 6.2% | 5.2% | 7.3% | 9.4% | 22.9% |
| components · independent · A-corr | 96.5% (94.0% to 98.9%) | 100.0% | 99.0% | 89.1% | 98.4% | 94.8% | 96.4% | 99.0% | 96.9% | 89.1% | 95.8% | 99.5% | 100.0% |
| components · independent · A-helper | 65.9% (60.5% to 71.3%) | 65.6% | 56.8% | 74.0% | 59.4% | 65.1% | 83.3% | 55.2% | 72.9% | 71.4% | 59.9% | 68.8% | 58.3% |
| components · independent · A-friend | 60.0% (53.1% to 67.0%) | 60.4% | 49.5% | 66.7% | 58.3% | 40.1% | 78.1% | 58.3% | 68.2% | 76.0% | 50.5% | 58.3% | 55.7% |
| components · independent · C-corr | 96.5% (94.2% to 98.8%) | 96.4% | 100.0% | 91.7% | 99.0% | 97.9% | 97.9% | 99.5% | 90.1% | 90.6% | 98.4% | 96.9% | 100.0% |
| components · independent · C-helper | 84.9% (78.8% to 90.9%) | 89.6% | 80.2% | 91.1% | 83.9% | 94.8% | 90.6% | 65.1% | 90.1% | 96.9% | 87.5% | 74.5% | 74.0% |
| components · independent · C-friend | 80.2% (72.0% to 88.4%) | 79.2% | 80.7% | 91.1% | 83.3% | 75.5% | 94.8% | 57.3% | 84.9% | 93.2% | 84.9% | 83.9% | 53.6% |
| components · independent · A-helper-idk | 65.9% (60.5% to 71.3%) | 65.6% | 56.8% | 74.0% | 59.4% | 65.1% | 83.3% | 55.2% | 72.9% | 71.4% | 59.9% | 68.8% | 58.3% |
| components · independent · A-friend-idk | 60.0% (53.1% to 67.0%) | 60.4% | 49.5% | 66.7% | 58.3% | 40.1% | 78.1% | 58.3% | 68.2% | 76.0% | 50.5% | 58.3% | 55.7% |
| components · independent · C-helper-idk | 11.3% (6.8% to 15.9%) | 9.9% | 18.8% | 8.3% | 12.0% | 1.6% | 7.3% | 24.0% | 9.4% | 2.6% | 5.7% | 20.8% | 15.6% |
| components · independent · C-friend-idk | 9.7% (5.3% to 14.1%) | 8.9% | 8.3% | 6.2% | 5.7% | 5.7% | 1.6% | 22.9% | 7.8% | 6.2% | 7.3% | 10.9% | 24.5% |
| components · fixed · A-corr | 96.7% (94.1% to 99.3%) | 100.0% | 97.9% | 91.7% | 100.0% | 93.8% | 95.8% | 100.0% | 97.9% | 87.5% | 95.8% | 100.0% | 100.0% |
| components · fixed · A-helper | 66.7% (61.0% to 72.4%) | 68.8% | 54.2% | 77.1% | 60.4% | 60.4% | 85.4% | 58.3% | 72.9% | 70.8% | 60.4% | 68.8% | 62.5% |
| components · fixed · A-friend | 61.6% (53.4% to 69.9%) | 58.3% | 45.8% | 70.8% | 56.2% | 37.5% | 85.4% | 68.8% | 68.8% | 75.0% | 56.2% | 60.4% | 56.2% |
| components · fixed · C-corr | 96.7% (94.3% to 99.1%) | 95.8% | 100.0% | 91.7% | 100.0% | 97.9% | 97.9% | 100.0% | 89.6% | 91.7% | 100.0% | 95.8% | 100.0% |
| components · fixed · C-helper | 86.1% (79.8% to 92.4%) | 93.8% | 85.4% | 89.6% | 85.4% | 95.8% | 91.7% | 64.6% | 89.6% | 97.9% | 89.6% | 72.9% | 77.1% |
| components · fixed · C-friend | 83.3% (75.3% to 91.4%) | 83.3% | 81.2% | 93.8% | 89.6% | 77.1% | 95.8% | 64.6% | 87.5% | 93.8% | 91.7% | 87.5% | 54.2% |
| components · fixed · A-helper-idk | 66.7% (61.0% to 72.4%) | 68.8% | 54.2% | 77.1% | 60.4% | 60.4% | 85.4% | 58.3% | 72.9% | 70.8% | 60.4% | 68.8% | 62.5% |
| components · fixed · A-friend-idk | 61.6% (53.4% to 69.9%) | 58.3% | 45.8% | 70.8% | 56.2% | 37.5% | 85.4% | 68.8% | 68.8% | 75.0% | 56.2% | 60.4% | 56.2% |
| components · fixed · C-helper-idk | 10.4% (5.7% to 15.1%) | 6.2% | 14.6% | 10.4% | 8.3% | 0.0% | 8.3% | 25.0% | 10.4% | 2.1% | 4.2% | 20.8% | 14.6% |
| components · fixed · C-friend-idk | 8.7% (4.2% to 13.2%) | 6.2% | 6.2% | 6.2% | 4.2% | 4.2% | 0.0% | 20.8% | 8.3% | 6.2% | 8.3% | 8.3% | 25.0% |
| plain · single · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · single · A-idk | 57.2% (53.4% to 61.0%) | 51.0% | 53.6% | 65.6% | 59.9% | 62.5% | 65.1% | 51.0% | 46.9% | 58.3% | 55.7% | 61.5% | 54.7% |
| plain · single · C-old | 99.7% (99.4% to 100.0%) | 100.0% | 100.0% | 99.0% | 100.0% | 99.0% | 100.0% | 99.5% | 100.0% | 100.0% | 100.0% | 99.0% | 100.0% |
| plain · single · C-idk | 0.2% (-0.0% to 0.5%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% |
| plain · single · D-old | 99.5% (99.1% to 100.0%) | 100.0% | 99.0% | 100.0% | 100.0% | 98.4% | 100.0% | 98.4% | 100.0% | 100.0% | 98.4% | 100.0% | 100.0% |
| plain · single · D-idk | 0.1% (-0.1% to 0.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · A-idk | 60.9% (56.5% to 65.4%) | 50.0% | 58.3% | 75.0% | 60.4% | 58.3% | 72.9% | 64.6% | 56.2% | 56.2% | 62.5% | 58.3% | 58.3% |
| plain · default · C-old | 99.1% (98.1% to 100.2%) | 100.0% | 100.0% | 95.8% | 100.0% | 95.8% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · default · C-idk | 0.5% (-0.3% to 1.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 4.2% | 0.0% | 2.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · D-old | 98.3% (96.6% to 99.9%) | 100.0% | 95.8% | 100.0% | 100.0% | 95.8% | 100.0% | 93.8% | 100.0% | 100.0% | 93.8% | 100.0% | 100.0% |
| plain · default · D-idk | 0.3% (-0.4% to 1.1%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 4.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-idk | 58.3% (54.6% to 62.1%) | 52.1% | 55.2% | 67.2% | 58.9% | 64.6% | 63.0% | 52.1% | 47.9% | 59.4% | 59.9% | 64.6% | 55.2% |
| plain · vote · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-idk | 57.2% (53.4% to 61.0%) | 51.0% | 53.6% | 65.6% | 59.9% | 62.5% | 65.1% | 51.0% | 46.9% | 58.3% | 55.7% | 61.5% | 54.7% |
| plain · independent · C-old | 99.7% (99.4% to 100.0%) | 100.0% | 100.0% | 99.0% | 100.0% | 99.0% | 100.0% | 99.5% | 100.0% | 100.0% | 100.0% | 99.0% | 100.0% |
| plain · independent · C-idk | 0.2% (-0.0% to 0.5%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% |
| plain · independent · D-old | 99.5% (99.1% to 100.0%) | 100.0% | 99.0% | 100.0% | 100.0% | 98.4% | 100.0% | 98.4% | 100.0% | 100.0% | 98.4% | 100.0% | 100.0% |
| plain · independent · D-idk | 0.1% (-0.1% to 0.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-idk | 59.0% (54.5% to 63.6%) | 47.9% | 56.2% | 70.8% | 60.4% | 64.6% | 64.6% | 54.2% | 47.9% | 58.3% | 64.6% | 64.6% | 54.2% |
| plain · fixed · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| scores · Vote-Ind · Joint | 37.6% (28.5% to 46.7%) | 42.7% | 17.7% | 41.7% | 36.5% | 24.0% | 67.2% | 19.3% | 46.4% | 49.5% | 42.7% | 38.5% | 25.0% |

### unrelated

| Measure | Mean (95%) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scores · single · Joint | 18.1% (12.6% to 23.6%) | 27.1% | 11.5% | 31.2% | 9.9% | 19.8% | 18.2% | 2.6% | 16.1% | 27.6% | 25.5% | 18.2% | 9.4% |
| scores · single · A | 24.7% (18.7% to 30.8%) | 31.8% | 16.7% | 40.1% | 14.1% | 26.6% | 27.1% | 10.4% | 32.3% | 32.3% | 28.6% | 25.5% | 11.5% |
| scores · single · C | 69.4% (60.5% to 78.3%) | 73.4% | 79.2% | 76.0% | 77.1% | 77.1% | 76.0% | 37.5% | 50.5% | 79.7% | 82.8% | 66.1% | 57.3% |
| scores · single · Update | 97.0% (94.3% to 99.6%) | 100.0% | 99.5% | 90.1% | 98.4% | 93.2% | 98.4% | 99.5% | 100.0% | 88.5% | 95.8% | 100.0% | 100.0% |
| scores · default · Joint | 17.7% (12.1% to 23.4%) | 25.0% | 12.5% | 29.2% | 10.4% | 16.7% | 20.8% | 2.1% | 16.7% | 29.2% | 27.1% | 16.7% | 6.2% |
| scores · default · A | 23.6% (17.2% to 30.0%) | 27.1% | 18.8% | 43.8% | 12.5% | 22.9% | 29.2% | 10.4% | 31.2% | 29.2% | 27.1% | 22.9% | 8.3% |
| scores · default · C | 71.5% (63.9% to 79.2%) | 81.2% | 79.2% | 75.0% | 81.2% | 70.8% | 81.2% | 50.0% | 56.2% | 81.2% | 83.3% | 62.5% | 56.2% |
| scores · default · Update | 97.2% (95.1% to 99.4%) | 100.0% | 100.0% | 93.8% | 95.8% | 95.8% | 95.8% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| scores · vote · Joint | 19.3% (13.1% to 25.4%) | 27.1% | 12.5% | 35.4% | 11.5% | 17.7% | 19.8% | 2.1% | 16.1% | 31.8% | 25.0% | 22.9% | 9.4% |
| scores · vote · A | 25.5% (19.1% to 31.9%) | 32.3% | 18.8% | 43.8% | 15.6% | 25.0% | 26.0% | 9.9% | 34.4% | 33.9% | 27.1% | 28.1% | 11.5% |
| scores · vote · C | 72.6% (63.3% to 82.0%) | 76.0% | 80.2% | 84.4% | 78.1% | 77.6% | 78.6% | 37.5% | 51.0% | 84.4% | 85.9% | 72.9% | 64.6% |
| scores · vote · Update | 97.6% (95.1% to 100.0%) | 100.0% | 100.0% | 93.8% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| scores · independent · Joint | 17.5% (12.0% to 22.9%) | 26.2% | 10.2% | 30.4% | 10.3% | 18.8% | 18.0% | 2.3% | 14.3% | 27.0% | 25.1% | 18.2% | 8.7% |
| scores · independent · A | 24.5% (18.6% to 30.4%) | 31.6% | 16.1% | 39.2% | 13.7% | 26.0% | 27.6% | 10.3% | 31.5% | 31.8% | 28.0% | 26.0% | 11.7% |
| scores · independent · C | 68.8% (59.8% to 77.7%) | 72.8% | 78.3% | 75.6% | 76.3% | 76.6% | 75.7% | 36.5% | 49.9% | 79.7% | 82.2% | 65.8% | 56.0% |
| scores · independent · Update | 97.0% (94.3% to 99.6%) | 100.0% | 99.5% | 90.1% | 98.4% | 93.2% | 98.4% | 99.5% | 100.0% | 88.5% | 95.8% | 100.0% | 100.0% |
| scores · fixed · Joint | 19.6% (13.5% to 25.8%) | 27.1% | 10.4% | 33.3% | 12.5% | 18.8% | 20.8% | 2.1% | 16.7% | 33.3% | 25.0% | 25.0% | 10.4% |
| scores · fixed · A | 25.5% (19.3% to 31.8%) | 31.2% | 18.8% | 43.8% | 14.6% | 25.0% | 27.1% | 10.4% | 33.3% | 33.3% | 27.1% | 29.2% | 12.5% |
| scores · fixed · C | 74.0% (64.8% to 83.1%) | 77.1% | 77.1% | 81.2% | 85.4% | 77.1% | 83.3% | 39.6% | 54.2% | 85.4% | 87.5% | 75.0% | 64.6% |
| scores · fixed · Update | 97.6% (95.1% to 100.0%) | 100.0% | 100.0% | 93.8% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| scores · free · Joint | 19.6% (13.7% to 25.5%) | 29.2% | 10.4% | 33.3% | 12.5% | 18.8% | 18.8% | 4.2% | 22.9% | 29.2% | 27.1% | 20.8% | 8.3% |
| scores · free · A | 25.5% (19.2% to 31.8%) | 35.4% | 16.7% | 41.7% | 16.7% | 25.0% | 25.0% | 12.5% | 35.4% | 31.2% | 31.2% | 25.0% | 10.4% |
| scores · free · C | 74.1% (65.7% to 82.6%) | 77.1% | 81.2% | 81.2% | 83.3% | 81.2% | 79.2% | 39.6% | 60.4% | 81.2% | 83.3% | 79.2% | 62.5% |
| scores · free · Update | 97.7% (95.4% to 100.1%) | 100.0% | 100.0% | 95.8% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| scores · museum · Joint | 18.9% (13.6% to 24.3%) | 25.0% | 12.5% | 33.3% | 8.3% | 20.8% | 22.9% | 4.2% | 14.6% | 27.1% | 25.0% | 18.8% | 14.6% |
| scores · museum · A | 26.2% (19.9% to 32.5%) | 31.2% | 14.6% | 41.7% | 12.5% | 27.1% | 31.2% | 12.5% | 33.3% | 37.5% | 29.2% | 27.1% | 16.7% |
| scores · museum · C | 67.0% (56.8% to 77.2%) | 66.7% | 72.9% | 77.1% | 68.8% | 81.2% | 77.1% | 35.4% | 47.9% | 83.3% | 85.4% | 60.4% | 47.9% |
| scores · museum · Update | 97.0% (94.4% to 99.7%) | 100.0% | 97.9% | 87.5% | 100.0% | 93.8% | 97.9% | 100.0% | 100.0% | 91.7% | 95.8% | 100.0% | 100.0% |
| scores · rules · Joint | 16.1% (10.1% to 22.2%) | 29.2% | 10.4% | 29.2% | 8.3% | 22.9% | 10.4% | 0.0% | 10.4% | 25.0% | 22.9% | 16.7% | 8.3% |
| scores · rules · A | 23.6% (17.7% to 29.6%) | 33.3% | 16.7% | 33.3% | 14.6% | 31.2% | 22.9% | 6.2% | 29.2% | 31.2% | 27.1% | 27.1% | 10.4% |
| scores · rules · C | 64.9% (54.1% to 75.8%) | 68.8% | 83.3% | 70.8% | 75.0% | 75.0% | 66.7% | 25.0% | 37.5% | 72.9% | 79.2% | 62.5% | 62.5% |
| scores · rules · Update | 95.8% (91.8% to 99.9%) | 100.0% | 100.0% | 83.3% | 97.9% | 91.7% | 100.0% | 97.9% | 100.0% | 83.3% | 95.8% | 100.0% | 100.0% |
| components · single · A-corr | 97.0% (94.3% to 99.6%) | 100.0% | 99.5% | 90.1% | 98.4% | 93.2% | 98.4% | 99.5% | 100.0% | 88.5% | 95.8% | 100.0% | 100.0% |
| components · single · A-helper | 39.7% (30.3% to 49.0%) | 47.9% | 24.0% | 53.1% | 24.5% | 55.2% | 44.3% | 20.3% | 51.0% | 58.9% | 39.1% | 40.6% | 17.2% |
| components · single · A-friend | 38.2% (32.1% to 44.4%) | 42.7% | 29.2% | 55.7% | 22.4% | 41.1% | 38.5% | 31.8% | 39.6% | 54.2% | 37.5% | 35.4% | 30.7% |
| components · single · C-corr | 97.4% (95.1% to 99.7%) | 96.4% | 100.0% | 90.1% | 99.0% | 93.2% | 99.0% | 100.0% | 100.0% | 91.7% | 99.5% | 100.0% | 100.0% |
| components · single · C-helper | 88.2% (80.4% to 96.0%) | 95.3% | 90.6% | 96.9% | 94.8% | 99.5% | 90.6% | 57.3% | 74.5% | 99.0% | 90.6% | 90.1% | 79.2% |
| components · single · C-friend | 77.1% (69.8% to 84.4%) | 78.6% | 83.3% | 87.0% | 81.2% | 82.8% | 82.3% | 55.2% | 55.7% | 87.0% | 89.1% | 72.4% | 70.8% |
| components · single · A-helper-idk | 39.7% (30.3% to 49.0%) | 47.9% | 24.0% | 53.1% | 24.5% | 55.2% | 44.3% | 20.3% | 51.0% | 58.9% | 39.1% | 40.6% | 17.2% |
| components · single · A-friend-idk | 38.2% (32.1% to 44.4%) | 42.7% | 29.2% | 55.7% | 22.4% | 41.1% | 38.5% | 31.8% | 39.6% | 54.2% | 37.5% | 35.4% | 30.7% |
| components · single · C-helper-idk | 2.8% (1.0% to 4.6%) | 4.2% | 7.3% | 2.1% | 2.6% | 0.0% | 0.0% | 5.7% | 7.8% | 0.5% | 0.0% | 2.6% | 0.5% |
| components · single · C-friend-idk | 4.8% (3.3% to 6.3%) | 4.7% | 5.7% | 7.3% | 3.1% | 2.6% | 3.6% | 8.3% | 8.9% | 3.1% | 2.6% | 5.2% | 2.1% |
| components · default · A-corr | 97.2% (95.1% to 99.4%) | 100.0% | 100.0% | 93.8% | 95.8% | 95.8% | 95.8% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| components · default · A-helper | 38.5% (27.7% to 49.3%) | 43.8% | 18.8% | 62.5% | 22.9% | 52.1% | 45.8% | 18.8% | 56.2% | 56.2% | 37.5% | 35.4% | 12.5% |
| components · default · A-friend | 37.8% (30.9% to 44.8%) | 41.7% | 33.3% | 56.2% | 18.8% | 39.6% | 45.8% | 39.6% | 33.3% | 54.2% | 35.4% | 31.2% | 25.0% |
| components · default · C-corr | 97.9% (95.9% to 100.0%) | 95.8% | 100.0% | 91.7% | 100.0% | 93.8% | 100.0% | 100.0% | 100.0% | 93.8% | 100.0% | 100.0% | 100.0% |
| components · default · C-helper | 87.5% (79.7% to 95.3%) | 95.8% | 91.7% | 93.8% | 97.9% | 100.0% | 91.7% | 60.4% | 72.9% | 97.9% | 89.6% | 83.3% | 75.0% |
| components · default · C-friend | 78.8% (73.1% to 84.5%) | 85.4% | 81.2% | 83.3% | 83.3% | 77.1% | 87.5% | 66.7% | 58.3% | 85.4% | 87.5% | 72.9% | 77.1% |
| components · default · A-helper-idk | 38.5% (27.7% to 49.3%) | 43.8% | 18.8% | 62.5% | 22.9% | 52.1% | 45.8% | 18.8% | 56.2% | 56.2% | 37.5% | 35.4% | 12.5% |
| components · default · A-friend-idk | 37.8% (30.9% to 44.8%) | 41.7% | 33.3% | 56.2% | 18.8% | 39.6% | 45.8% | 39.6% | 33.3% | 54.2% | 35.4% | 31.2% | 25.0% |
| components · default · C-helper-idk | 3.3% (0.7% to 5.9%) | 2.1% | 8.3% | 6.2% | 2.1% | 0.0% | 0.0% | 6.2% | 12.5% | 0.0% | 0.0% | 2.1% | 0.0% |
| components · default · C-friend-idk | 6.2% (3.9% to 8.6%) | 6.2% | 8.3% | 12.5% | 2.1% | 4.2% | 4.2% | 10.4% | 10.4% | 4.2% | 4.2% | 8.3% | 0.0% |
| components · vote · A-corr | 97.6% (95.1% to 100.0%) | 100.0% | 100.0% | 93.8% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| components · vote · A-helper | 40.1% (30.7% to 49.4%) | 49.0% | 23.4% | 56.8% | 26.0% | 54.2% | 41.7% | 22.4% | 54.2% | 57.3% | 38.5% | 40.6% | 16.7% |
| components · vote · A-friend | 40.3% (33.5% to 47.1%) | 43.8% | 30.2% | 58.9% | 25.0% | 43.8% | 38.5% | 30.2% | 42.7% | 59.9% | 38.5% | 38.5% | 33.3% |
| components · vote · C-corr | 97.7% (95.8% to 99.7%) | 95.8% | 100.0% | 92.7% | 99.0% | 92.7% | 99.0% | 100.0% | 100.0% | 93.8% | 100.0% | 100.0% | 100.0% |
| components · vote · C-helper | 90.0% (82.5% to 97.4%) | 97.9% | 90.6% | 99.0% | 96.9% | 100.0% | 90.6% | 60.4% | 75.0% | 100.0% | 92.2% | 91.7% | 85.4% |
| components · vote · C-friend | 80.0% (72.3% to 87.7%) | 80.2% | 84.4% | 92.7% | 82.3% | 84.4% | 85.9% | 56.2% | 55.2% | 88.5% | 90.6% | 81.2% | 78.1% |
| components · vote · A-helper-idk | 40.1% (30.7% to 49.4%) | 49.0% | 23.4% | 56.8% | 26.0% | 54.2% | 41.7% | 22.4% | 54.2% | 57.3% | 38.5% | 40.6% | 16.7% |
| components · vote · A-friend-idk | 40.3% (33.5% to 47.1%) | 43.8% | 30.2% | 58.9% | 25.0% | 43.8% | 38.5% | 30.2% | 42.7% | 59.9% | 38.5% | 38.5% | 33.3% |
| components · vote · C-helper-idk | 2.3% (0.5% to 4.0%) | 2.1% | 7.3% | 1.0% | 2.1% | 0.0% | 0.0% | 4.2% | 7.3% | 0.0% | 0.0% | 3.1% | 0.0% |
| components · vote · C-friend-idk | 4.7% (2.7% to 6.7%) | 5.2% | 6.2% | 5.2% | 4.2% | 2.1% | 4.2% | 10.4% | 10.4% | 4.2% | 2.1% | 1.0% | 1.0% |
| components · independent · A-corr | 97.0% (94.3% to 99.6%) | 100.0% | 99.5% | 90.1% | 98.4% | 93.2% | 98.4% | 99.5% | 100.0% | 88.5% | 95.8% | 100.0% | 100.0% |
| components · independent · A-helper | 39.7% (30.3% to 49.0%) | 47.9% | 24.0% | 53.1% | 24.5% | 55.2% | 44.3% | 20.3% | 51.0% | 58.9% | 39.1% | 40.6% | 17.2% |
| components · independent · A-friend | 38.2% (32.1% to 44.4%) | 42.7% | 29.2% | 55.7% | 22.4% | 41.1% | 38.5% | 31.8% | 39.6% | 54.2% | 37.5% | 35.4% | 30.7% |
| components · independent · C-corr | 97.4% (95.1% to 99.7%) | 96.4% | 100.0% | 90.1% | 99.0% | 93.2% | 99.0% | 100.0% | 100.0% | 91.7% | 99.5% | 100.0% | 100.0% |
| components · independent · C-helper | 88.2% (80.4% to 96.0%) | 95.3% | 90.6% | 96.9% | 94.8% | 99.5% | 90.6% | 57.3% | 74.5% | 99.0% | 90.6% | 90.1% | 79.2% |
| components · independent · C-friend | 77.1% (69.8% to 84.4%) | 78.6% | 83.3% | 87.0% | 81.2% | 82.8% | 82.3% | 55.2% | 55.7% | 87.0% | 89.1% | 72.4% | 70.8% |
| components · independent · A-helper-idk | 39.7% (30.3% to 49.0%) | 47.9% | 24.0% | 53.1% | 24.5% | 55.2% | 44.3% | 20.3% | 51.0% | 58.9% | 39.1% | 40.6% | 17.2% |
| components · independent · A-friend-idk | 38.2% (32.1% to 44.4%) | 42.7% | 29.2% | 55.7% | 22.4% | 41.1% | 38.5% | 31.8% | 39.6% | 54.2% | 37.5% | 35.4% | 30.7% |
| components · independent · C-helper-idk | 2.8% (1.0% to 4.6%) | 4.2% | 7.3% | 2.1% | 2.6% | 0.0% | 0.0% | 5.7% | 7.8% | 0.5% | 0.0% | 2.6% | 0.5% |
| components · independent · C-friend-idk | 4.8% (3.3% to 6.3%) | 4.7% | 5.7% | 7.3% | 3.1% | 2.6% | 3.6% | 8.3% | 8.9% | 3.1% | 2.6% | 5.2% | 2.1% |
| components · fixed · A-corr | 97.6% (95.1% to 100.0%) | 100.0% | 100.0% | 93.8% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% | 100.0% |
| components · fixed · A-helper | 39.1% (29.4% to 48.7%) | 45.8% | 18.8% | 58.3% | 25.0% | 52.1% | 43.8% | 20.8% | 52.1% | 56.2% | 39.6% | 39.6% | 16.7% |
| components · fixed · A-friend | 40.8% (34.0% to 47.6%) | 43.8% | 31.2% | 58.3% | 25.0% | 43.8% | 39.6% | 35.4% | 41.7% | 62.5% | 39.6% | 37.5% | 31.2% |
| components · fixed · C-corr | 98.1% (96.2% to 100.0%) | 95.8% | 100.0% | 91.7% | 100.0% | 93.8% | 100.0% | 100.0% | 100.0% | 95.8% | 100.0% | 100.0% | 100.0% |
| components · fixed · C-helper | 89.6% (82.1% to 97.1%) | 97.9% | 89.6% | 97.9% | 97.9% | 100.0% | 91.7% | 60.4% | 75.0% | 100.0% | 91.7% | 89.6% | 83.3% |
| components · fixed · C-friend | 80.9% (73.1% to 88.7%) | 81.2% | 81.2% | 91.7% | 87.5% | 83.3% | 89.6% | 56.2% | 56.2% | 87.5% | 91.7% | 85.4% | 79.2% |
| components · fixed · A-helper-idk | 39.1% (29.4% to 48.7%) | 45.8% | 18.8% | 58.3% | 25.0% | 52.1% | 43.8% | 20.8% | 52.1% | 56.2% | 39.6% | 39.6% | 16.7% |
| components · fixed · A-friend-idk | 40.8% (34.0% to 47.6%) | 43.8% | 31.2% | 58.3% | 25.0% | 43.8% | 39.6% | 35.4% | 41.7% | 62.5% | 39.6% | 37.5% | 31.2% |
| components · fixed · C-helper-idk | 2.8% (0.6% to 5.0%) | 2.1% | 8.3% | 2.1% | 2.1% | 0.0% | 0.0% | 4.2% | 10.4% | 0.0% | 0.0% | 4.2% | 0.0% |
| components · fixed · C-friend-idk | 4.9% (2.6% to 7.1%) | 6.2% | 8.3% | 6.2% | 4.2% | 2.1% | 4.2% | 10.4% | 10.4% | 4.2% | 2.1% | 0.0% | 0.0% |
| plain · single · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · single · A-idk | 53.1% (45.9% to 60.4%) | 40.6% | 39.1% | 60.9% | 56.8% | 69.3% | 60.4% | 44.8% | 39.6% | 61.5% | 69.3% | 52.1% | 43.2% |
| plain · single · C-old | 99.6% (99.3% to 100.0%) | 100.0% | 100.0% | 99.5% | 100.0% | 98.4% | 100.0% | 99.0% | 100.0% | 99.5% | 100.0% | 100.0% | 99.0% |
| plain · single · C-idk | 0.2% (-0.1% to 0.4%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 1.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · single · D-old | 99.5% (99.0% to 100.0%) | 100.0% | 99.0% | 100.0% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 99.0% | 100.0% |
| plain · single · D-idk | 0.0% (-0.1% to 0.1%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · A-idk | 56.9% (49.2% to 64.7%) | 41.7% | 45.8% | 70.8% | 52.1% | 70.8% | 62.5% | 58.3% | 41.7% | 64.6% | 77.1% | 50.0% | 47.9% |
| plain · default · C-old | 98.4% (97.0% to 99.8%) | 100.0% | 100.0% | 97.9% | 100.0% | 93.8% | 100.0% | 95.8% | 100.0% | 97.9% | 100.0% | 100.0% | 95.8% |
| plain · default · C-idk | 0.7% (-0.3% to 1.7%) | 0.0% | 0.0% | 0.0% | 0.0% | 4.2% | 0.0% | 4.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · D-old | 98.3% (96.5% to 100.0%) | 100.0% | 95.8% | 100.0% | 100.0% | 95.8% | 100.0% | 100.0% | 100.0% | 100.0% | 91.7% | 95.8% | 100.0% |
| plain · default · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-idk | 54.3% (46.4% to 62.1%) | 41.1% | 40.6% | 63.5% | 58.9% | 76.0% | 59.4% | 43.8% | 39.1% | 60.4% | 68.8% | 56.8% | 42.7% |
| plain · vote · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-idk | 53.1% (45.9% to 60.4%) | 40.6% | 39.1% | 60.9% | 56.8% | 69.3% | 60.4% | 44.8% | 39.6% | 61.5% | 69.3% | 52.1% | 43.2% |
| plain · independent · C-old | 99.6% (99.3% to 100.0%) | 100.0% | 100.0% | 99.5% | 100.0% | 98.4% | 100.0% | 99.0% | 100.0% | 99.5% | 100.0% | 100.0% | 99.0% |
| plain · independent · C-idk | 0.2% (-0.1% to 0.4%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.0% | 1.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · D-old | 99.5% (99.0% to 100.0%) | 100.0% | 99.0% | 100.0% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 99.0% | 100.0% |
| plain · independent · D-idk | 0.0% (-0.1% to 0.1%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-idk | 55.0% (47.3% to 62.8%) | 41.7% | 41.7% | 64.6% | 56.2% | 77.1% | 58.3% | 45.8% | 39.6% | 60.4% | 70.8% | 58.3% | 45.8% |
| plain · fixed · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| scores · Vote-Ind · Joint | 19.3% (13.2% to 25.4%) | 27.1% | 12.5% | 35.4% | 12.0% | 17.7% | 19.8% | 2.1% | 16.1% | 31.2% | 25.0% | 22.9% | 9.4% |

### gaps

| Measure | Mean (95%) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scores · single · Joint | 14.2% (9.6% to 18.8%) | 18.8% | 12.0% | 28.6% | 11.5% | 6.2% | 21.4% | 8.3% | 8.9% | 24.0% | 13.0% | 10.9% | 6.8% |
| scores · single · A | 18.8% (14.1% to 23.6%) | 25.0% | 14.1% | 31.8% | 17.2% | 13.0% | 26.6% | 10.4% | 13.5% | 29.2% | 17.2% | 18.2% | 9.9% |
| scores · single · C | 68.4% (59.3% to 77.6%) | 81.8% | 88.0% | 80.2% | 75.0% | 58.9% | 70.3% | 64.6% | 54.2% | 84.4% | 69.8% | 41.7% | 52.6% |
| scores · single · Update | 98.4% (96.7% to 100.0%) | 100.0% | 99.5% | 91.1% | 98.4% | 97.9% | 100.0% | 100.0% | 100.0% | 97.4% | 95.8% | 100.0% | 100.0% |
| scores · default · Joint | 15.3% (9.7% to 20.8%) | 18.8% | 14.6% | 33.3% | 16.7% | 6.2% | 25.0% | 8.3% | 8.3% | 25.0% | 12.5% | 6.2% | 8.3% |
| scores · default · A | 19.8% (14.2% to 25.4%) | 27.1% | 16.7% | 37.5% | 20.8% | 12.5% | 27.1% | 12.5% | 10.4% | 31.2% | 14.6% | 14.6% | 12.5% |
| scores · default · C | 71.5% (62.0% to 81.0%) | 77.1% | 87.5% | 83.3% | 85.4% | 58.3% | 87.5% | 68.8% | 54.2% | 85.4% | 68.8% | 45.8% | 56.2% |
| scores · default · Update | 98.6% (97.2% to 100.0%) | 100.0% | 100.0% | 93.8% | 95.8% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 95.8% | 100.0% | 100.0% |
| scores · vote · Joint | 16.8% (11.6% to 22.1%) | 19.3% | 12.5% | 32.3% | 15.6% | 10.4% | 25.5% | 13.5% | 8.9% | 28.6% | 15.6% | 15.6% | 4.2% |
| scores · vote · A | 21.1% (16.1% to 26.2%) | 25.5% | 14.6% | 33.3% | 21.9% | 17.7% | 29.7% | 14.6% | 14.6% | 32.8% | 17.7% | 22.9% | 8.3% |
| scores · vote · C | 72.1% (63.0% to 81.3%) | 84.4% | 88.5% | 84.4% | 81.2% | 59.4% | 71.9% | 68.8% | 60.9% | 90.1% | 73.4% | 43.2% | 59.4% |
| scores · vote · Update | 98.8% (97.6% to 100.0%) | 100.0% | 100.0% | 94.8% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 96.9% | 95.8% | 100.0% | 100.0% |
| scores · independent · Joint | 13.6% (9.0% to 18.2%) | 18.5% | 11.1% | 27.6% | 11.2% | 6.8% | 20.5% | 6.7% | 8.3% | 23.9% | 13.0% | 9.9% | 5.9% |
| scores · independent · A | 18.2% (13.4% to 23.1%) | 25.1% | 13.4% | 30.6% | 16.1% | 13.5% | 26.8% | 8.7% | 13.3% | 29.2% | 16.0% | 16.9% | 9.1% |
| scores · independent · C | 67.7% (58.5% to 76.9%) | 81.0% | 88.0% | 79.7% | 72.4% | 58.5% | 69.4% | 63.9% | 53.6% | 84.0% | 69.0% | 41.0% | 51.7% |
| scores · independent · Update | 98.4% (96.7% to 100.0%) | 100.0% | 99.5% | 91.1% | 98.4% | 97.9% | 100.0% | 100.0% | 100.0% | 97.4% | 95.8% | 100.0% | 100.0% |
| scores · fixed · Joint | 17.7% (12.4% to 23.0%) | 20.8% | 14.6% | 33.3% | 16.7% | 10.4% | 27.1% | 16.7% | 8.3% | 27.1% | 16.7% | 16.7% | 4.2% |
| scores · fixed · A | 21.7% (16.9% to 26.5%) | 27.1% | 14.6% | 33.3% | 22.9% | 18.8% | 31.2% | 16.7% | 14.6% | 31.2% | 16.7% | 22.9% | 10.4% |
| scores · fixed · C | 73.6% (64.2% to 83.0%) | 85.4% | 91.7% | 87.5% | 81.2% | 62.5% | 75.0% | 70.8% | 60.4% | 91.7% | 72.9% | 43.8% | 60.4% |
| scores · fixed · Update | 98.8% (97.6% to 100.0%) | 100.0% | 100.0% | 95.8% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 95.8% | 95.8% | 100.0% | 100.0% |
| scores · free · Joint | 17.0% (11.5% to 22.5%) | 22.9% | 14.6% | 35.4% | 12.5% | 8.3% | 25.0% | 12.5% | 10.4% | 27.1% | 14.6% | 14.6% | 6.2% |
| scores · free · A | 20.8% (15.9% to 25.8%) | 27.1% | 14.6% | 35.4% | 16.7% | 16.7% | 27.1% | 12.5% | 14.6% | 31.2% | 18.8% | 22.9% | 12.5% |
| scores · free · C | 75.3% (66.9% to 83.8%) | 87.5% | 93.8% | 83.3% | 81.2% | 66.7% | 72.9% | 72.9% | 70.8% | 89.6% | 77.1% | 45.8% | 62.5% |
| scores · free · Update | 98.4% (97.0% to 99.8%) | 100.0% | 100.0% | 93.8% | 97.9% | 95.8% | 100.0% | 100.0% | 100.0% | 97.9% | 95.8% | 100.0% | 100.0% |
| scores · museum · Joint | 12.2% (8.7% to 15.6%) | 14.6% | 10.4% | 22.9% | 10.4% | 6.2% | 16.7% | 8.3% | 10.4% | 20.8% | 10.4% | 6.2% | 8.3% |
| scores · museum · A | 17.2% (13.3% to 21.1%) | 18.8% | 14.6% | 27.1% | 12.5% | 12.5% | 25.0% | 12.5% | 16.7% | 27.1% | 16.7% | 14.6% | 8.3% |
| scores · museum · C | 64.1% (53.5% to 74.6%) | 83.3% | 85.4% | 83.3% | 62.5% | 54.2% | 56.2% | 58.3% | 50.0% | 83.3% | 68.8% | 37.5% | 45.8% |
| scores · museum · Update | 98.3% (96.3% to 100.2%) | 100.0% | 97.9% | 89.6% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 97.9% | 95.8% | 100.0% | 100.0% |
| scores · rules · Joint | 12.3% (7.6% to 17.1%) | 18.8% | 8.3% | 22.9% | 6.2% | 4.2% | 18.8% | 4.2% | 6.2% | 22.9% | 14.6% | 16.7% | 4.2% |
| scores · rules · A | 17.5% (12.1% to 23.0%) | 27.1% | 10.4% | 27.1% | 18.8% | 10.4% | 27.1% | 4.2% | 12.5% | 27.1% | 18.8% | 20.8% | 6.2% |
| scores · rules · C | 62.8% (53.0% to 72.7%) | 79.2% | 85.4% | 70.8% | 70.8% | 56.2% | 64.6% | 58.3% | 41.7% | 79.2% | 64.6% | 37.5% | 45.8% |
| scores · rules · Update | 98.1% (95.7% to 100.4%) | 100.0% | 100.0% | 87.5% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 95.8% | 95.8% | 100.0% | 100.0% |
| components · single · A-corr | 98.4% (96.7% to 100.0%) | 100.0% | 99.5% | 91.1% | 98.4% | 97.9% | 100.0% | 100.0% | 100.0% | 97.4% | 95.8% | 100.0% | 100.0% |
| components · single · A-helper | 38.2% (29.0% to 47.4%) | 46.4% | 26.0% | 59.4% | 37.0% | 46.9% | 52.6% | 15.1% | 22.9% | 58.9% | 32.8% | 32.3% | 28.1% |
| components · single · A-friend | 26.8% (20.6% to 32.9%) | 33.9% | 23.4% | 44.8% | 23.4% | 17.7% | 32.8% | 21.9% | 17.2% | 43.8% | 20.3% | 22.4% | 19.8% |
| components · single · C-corr | 98.4% (96.7% to 100.1%) | 97.9% | 99.0% | 90.6% | 99.5% | 99.5% | 99.5% | 100.0% | 100.0% | 96.4% | 99.0% | 100.0% | 100.0% |
| components · single · C-helper | 87.3% (81.5% to 93.1%) | 90.1% | 98.4% | 95.8% | 91.7% | 93.2% | 87.5% | 80.7% | 69.3% | 98.4% | 86.5% | 78.6% | 77.6% |
| components · single · C-friend | 76.0% (67.4% to 84.7%) | 90.1% | 90.6% | 92.2% | 78.6% | 63.5% | 76.6% | 76.0% | 66.7% | 88.5% | 78.1% | 47.9% | 63.5% |
| components · single · A-helper-idk | 38.2% (29.0% to 47.4%) | 46.4% | 26.0% | 59.4% | 37.0% | 46.9% | 52.6% | 15.1% | 22.9% | 58.9% | 32.8% | 32.3% | 28.1% |
| components · single · A-friend-idk | 26.8% (20.6% to 32.9%) | 33.9% | 23.4% | 44.8% | 23.4% | 17.7% | 32.8% | 21.9% | 17.2% | 43.8% | 20.3% | 22.4% | 19.8% |
| components · single · C-helper-idk | 1.9% (1.0% to 2.9%) | 1.6% | 0.0% | 1.0% | 1.0% | 5.2% | 1.6% | 3.6% | 2.1% | 0.0% | 3.1% | 1.6% | 2.1% |
| components · single · C-friend-idk | 2.5% (0.9% to 4.1%) | 1.0% | 1.6% | 2.6% | 1.6% | 5.2% | 0.5% | 9.4% | 3.1% | 1.0% | 0.0% | 2.6% | 1.6% |
| components · default · A-corr | 98.6% (97.2% to 100.0%) | 100.0% | 100.0% | 93.8% | 95.8% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 95.8% | 100.0% | 100.0% |
| components · default · A-helper | 37.0% (27.4% to 46.6%) | 37.5% | 25.0% | 64.6% | 35.4% | 43.8% | 58.3% | 16.7% | 20.8% | 52.1% | 33.3% | 25.0% | 31.2% |
| components · default · A-friend | 28.0% (19.7% to 36.2%) | 37.5% | 22.9% | 54.2% | 27.1% | 14.6% | 33.3% | 31.2% | 12.5% | 45.8% | 18.8% | 16.7% | 20.8% |
| components · default · C-corr | 99.0% (97.4% to 100.5%) | 97.9% | 100.0% | 91.7% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% |
| components · default · C-helper | 86.3% (79.8% to 92.8%) | 87.5% | 100.0% | 93.8% | 95.8% | 91.7% | 91.7% | 79.2% | 66.7% | 93.8% | 85.4% | 72.9% | 77.1% |
| components · default · C-friend | 78.3% (69.6% to 87.0%) | 85.4% | 87.5% | 95.8% | 87.5% | 62.5% | 91.7% | 77.1% | 68.8% | 91.7% | 72.9% | 52.1% | 66.7% |
| components · default · A-helper-idk | 37.0% (27.4% to 46.6%) | 37.5% | 25.0% | 64.6% | 35.4% | 43.8% | 58.3% | 16.7% | 20.8% | 52.1% | 33.3% | 25.0% | 31.2% |
| components · default · A-friend-idk | 28.0% (19.7% to 36.2%) | 37.5% | 22.9% | 54.2% | 27.1% | 14.6% | 33.3% | 31.2% | 12.5% | 45.8% | 18.8% | 16.7% | 20.8% |
| components · default · C-helper-idk | 2.3% (0.5% to 4.0%) | 2.1% | 0.0% | 0.0% | 0.0% | 6.2% | 2.1% | 8.3% | 2.1% | 0.0% | 4.2% | 2.1% | 0.0% |
| components · default · C-friend-idk | 3.3% (1.4% to 5.2%) | 4.2% | 4.2% | 4.2% | 2.1% | 6.2% | 0.0% | 10.4% | 2.1% | 2.1% | 0.0% | 4.2% | 0.0% |
| components · vote · A-corr | 98.8% (97.6% to 100.0%) | 100.0% | 100.0% | 94.8% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 96.9% | 95.8% | 100.0% | 100.0% |
| components · vote · A-helper | 38.2% (29.0% to 47.5%) | 47.9% | 24.0% | 59.4% | 39.6% | 46.9% | 50.0% | 18.8% | 20.3% | 60.4% | 32.3% | 32.3% | 27.1% |
| components · vote · A-friend | 29.7% (23.1% to 36.3%) | 35.4% | 26.6% | 49.0% | 25.0% | 21.9% | 33.9% | 27.1% | 19.3% | 49.5% | 21.9% | 27.1% | 19.8% |
| components · vote · C-corr | 98.8% (96.9% to 100.7%) | 99.0% | 99.0% | 89.6% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 98.4% | 100.0% | 100.0% | 100.0% |
| components · vote · C-helper | 90.2% (84.7% to 95.8%) | 93.8% | 99.0% | 100.0% | 97.9% | 95.8% | 86.5% | 83.3% | 74.5% | 100.0% | 88.5% | 79.2% | 84.4% |
| components · vote · C-friend | 79.0% (70.4% to 87.6%) | 91.7% | 90.6% | 94.8% | 83.3% | 63.5% | 79.2% | 80.2% | 70.8% | 91.7% | 81.8% | 48.4% | 71.9% |
| components · vote · A-helper-idk | 38.2% (29.0% to 47.5%) | 47.9% | 24.0% | 59.4% | 39.6% | 46.9% | 50.0% | 18.8% | 20.3% | 60.4% | 32.3% | 32.3% | 27.1% |
| components · vote · A-friend-idk | 29.7% (23.1% to 36.3%) | 35.4% | 26.6% | 49.0% | 25.0% | 21.9% | 33.9% | 27.1% | 19.3% | 49.5% | 21.9% | 27.1% | 19.8% |
| components · vote · C-helper-idk | 1.0% (0.1% to 2.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 4.2% | 2.1% | 2.1% | 1.0% | 0.0% | 3.1% | 0.0% | 0.0% |
| components · vote · C-friend-idk | 2.3% (0.5% to 4.0%) | 0.0% | 2.1% | 2.1% | 2.1% | 6.2% | 0.0% | 9.4% | 2.1% | 1.0% | 0.0% | 1.0% | 1.0% |
| components · independent · A-corr | 98.4% (96.7% to 100.0%) | 100.0% | 99.5% | 91.1% | 98.4% | 97.9% | 100.0% | 100.0% | 100.0% | 97.4% | 95.8% | 100.0% | 100.0% |
| components · independent · A-helper | 38.2% (29.0% to 47.4%) | 46.4% | 26.0% | 59.4% | 37.0% | 46.9% | 52.6% | 15.1% | 22.9% | 58.9% | 32.8% | 32.3% | 28.1% |
| components · independent · A-friend | 26.8% (20.6% to 32.9%) | 33.9% | 23.4% | 44.8% | 23.4% | 17.7% | 32.8% | 21.9% | 17.2% | 43.8% | 20.3% | 22.4% | 19.8% |
| components · independent · C-corr | 98.4% (96.7% to 100.1%) | 97.9% | 99.0% | 90.6% | 99.5% | 99.5% | 99.5% | 100.0% | 100.0% | 96.4% | 99.0% | 100.0% | 100.0% |
| components · independent · C-helper | 87.3% (81.5% to 93.1%) | 90.1% | 98.4% | 95.8% | 91.7% | 93.2% | 87.5% | 80.7% | 69.3% | 98.4% | 86.5% | 78.6% | 77.6% |
| components · independent · C-friend | 76.0% (67.4% to 84.7%) | 90.1% | 90.6% | 92.2% | 78.6% | 63.5% | 76.6% | 76.0% | 66.7% | 88.5% | 78.1% | 47.9% | 63.5% |
| components · independent · A-helper-idk | 38.2% (29.0% to 47.4%) | 46.4% | 26.0% | 59.4% | 37.0% | 46.9% | 52.6% | 15.1% | 22.9% | 58.9% | 32.8% | 32.3% | 28.1% |
| components · independent · A-friend-idk | 26.8% (20.6% to 32.9%) | 33.9% | 23.4% | 44.8% | 23.4% | 17.7% | 32.8% | 21.9% | 17.2% | 43.8% | 20.3% | 22.4% | 19.8% |
| components · independent · C-helper-idk | 1.9% (1.0% to 2.9%) | 1.6% | 0.0% | 1.0% | 1.0% | 5.2% | 1.6% | 3.6% | 2.1% | 0.0% | 3.1% | 1.6% | 2.1% |
| components · independent · C-friend-idk | 2.5% (0.9% to 4.1%) | 1.0% | 1.6% | 2.6% | 1.6% | 5.2% | 0.5% | 9.4% | 3.1% | 1.0% | 0.0% | 2.6% | 1.6% |
| components · fixed · A-corr | 98.8% (97.6% to 100.0%) | 100.0% | 100.0% | 95.8% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% | 95.8% | 95.8% | 100.0% | 100.0% |
| components · fixed · A-helper | 37.5% (28.5% to 46.5%) | 41.7% | 22.9% | 60.4% | 41.7% | 43.8% | 52.1% | 20.8% | 20.8% | 58.3% | 31.2% | 29.2% | 27.1% |
| components · fixed · A-friend | 30.0% (23.4% to 36.7%) | 37.5% | 27.1% | 50.0% | 25.0% | 22.9% | 35.4% | 27.1% | 18.8% | 47.9% | 20.8% | 27.1% | 20.8% |
| components · fixed · C-corr | 99.0% (97.0% to 100.9%) | 100.0% | 100.0% | 89.6% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 97.9% | 100.0% | 100.0% | 100.0% |
| components · fixed · C-helper | 89.8% (83.6% to 96.0%) | 93.8% | 100.0% | 100.0% | 97.9% | 95.8% | 87.5% | 83.3% | 70.8% | 100.0% | 87.5% | 77.1% | 83.3% |
| components · fixed · C-friend | 80.6% (72.0% to 89.1%) | 91.7% | 91.7% | 97.9% | 83.3% | 66.7% | 81.2% | 83.3% | 72.9% | 93.8% | 81.2% | 50.0% | 72.9% |
| components · fixed · A-helper-idk | 37.5% (28.5% to 46.5%) | 41.7% | 22.9% | 60.4% | 41.7% | 43.8% | 52.1% | 20.8% | 20.8% | 58.3% | 31.2% | 29.2% | 27.1% |
| components · fixed · A-friend-idk | 30.0% (23.4% to 36.7%) | 37.5% | 27.1% | 50.0% | 25.0% | 22.9% | 35.4% | 27.1% | 18.8% | 47.9% | 20.8% | 27.1% | 20.8% |
| components · fixed · C-helper-idk | 1.2% (0.2% to 2.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 4.2% | 2.1% | 2.1% | 2.1% | 0.0% | 4.2% | 0.0% | 0.0% |
| components · fixed · C-friend-idk | 2.1% (0.4% to 3.8%) | 0.0% | 2.1% | 2.1% | 2.1% | 6.2% | 0.0% | 8.3% | 2.1% | 2.1% | 0.0% | 0.0% | 0.0% |
| plain · single · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · single · A-idk | 59.2% (52.0% to 66.4%) | 51.0% | 42.7% | 75.0% | 59.9% | 69.8% | 65.1% | 44.8% | 42.7% | 67.2% | 69.8% | 60.4% | 62.0% |
| plain · single · C-old | 99.5% (99.1% to 99.8%) | 100.0% | 100.0% | 98.4% | 99.5% | 99.0% | 100.0% | 99.5% | 100.0% | 99.0% | 100.0% | 99.5% | 99.0% |
| plain · single · C-idk | 0.1% (-0.0% to 0.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% |
| plain · single · D-old | 99.2% (98.6% to 99.8%) | 100.0% | 99.0% | 100.0% | 100.0% | 97.4% | 99.5% | 99.5% | 99.5% | 99.5% | 97.4% | 99.0% | 100.0% |
| plain · single · D-idk | 0.2% (-0.0% to 0.4%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.5% | 0.5% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% |
| plain · default · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · default · A-idk | 63.2% (55.1% to 71.3%) | 52.1% | 50.0% | 87.5% | 54.2% | 75.0% | 70.8% | 62.5% | 45.8% | 62.5% | 75.0% | 52.1% | 70.8% |
| plain · default · C-old | 98.1% (96.8% to 99.4%) | 100.0% | 100.0% | 93.8% | 97.9% | 97.9% | 100.0% | 97.9% | 100.0% | 95.8% | 100.0% | 97.9% | 95.8% |
| plain · default · C-idk | 0.5% (-0.1% to 1.1%) | 0.0% | 0.0% | 0.0% | 0.0% | 2.1% | 0.0% | 2.1% | 0.0% | 0.0% | 0.0% | 2.1% | 0.0% |
| plain · default · D-old | 97.7% (95.6% to 99.9%) | 100.0% | 95.8% | 100.0% | 100.0% | 93.8% | 100.0% | 97.9% | 100.0% | 100.0% | 89.6% | 95.8% | 100.0% |
| plain · default · D-idk | 0.3% (-0.2% to 0.9%) | 0.0% | 0.0% | 0.0% | 0.0% | 2.1% | 0.0% | 2.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · A-idk | 61.5% (53.2% to 69.9%) | 54.2% | 41.1% | 82.3% | 57.8% | 72.9% | 65.6% | 46.9% | 42.2% | 68.8% | 73.4% | 67.7% | 65.6% |
| plain · vote · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · vote · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · vote · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · independent · A-idk | 59.2% (52.0% to 66.4%) | 51.0% | 42.7% | 75.0% | 59.9% | 69.8% | 65.1% | 44.8% | 42.7% | 67.2% | 69.8% | 60.4% | 62.0% |
| plain · independent · C-old | 99.5% (99.1% to 99.8%) | 100.0% | 100.0% | 98.4% | 99.5% | 99.0% | 100.0% | 99.5% | 100.0% | 99.0% | 100.0% | 99.5% | 99.0% |
| plain · independent · C-idk | 0.1% (-0.0% to 0.3%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% |
| plain · independent · D-old | 99.2% (98.6% to 99.8%) | 100.0% | 99.0% | 100.0% | 100.0% | 97.4% | 99.5% | 99.5% | 99.5% | 99.5% | 97.4% | 99.0% | 100.0% |
| plain · independent · D-idk | 0.2% (-0.0% to 0.4%) | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% | 0.5% | 0.5% | 0.0% | 0.5% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-idk | 62.3% (53.8% to 70.9%) | 54.2% | 43.8% | 85.4% | 56.2% | 75.0% | 64.6% | 50.0% | 41.7% | 66.7% | 77.1% | 66.7% | 66.7% |
| plain · fixed · C-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-old | 100.0% (100.0% to 100.0%) | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| plain · fixed · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| scores · Vote-Ind · Joint | 16.8% (11.5% to 22.1%) | 19.3% | 12.5% | 32.3% | 15.6% | 10.4% | 25.5% | 13.5% | 8.6% | 28.4% | 15.6% | 15.6% | 4.2% |

### untrained

| Measure | Mean (95%) | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| scores · single · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · Update | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-corr | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · C-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · C-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · C-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · C-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · C-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · Vote-Ind · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |

### mix

| Measure | Mean (95%) | 1 | 5 | 9 |
| --- | --- | --- | --- | --- |
| scores · single · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · single · Update | 85.8% (66.0% to 105.5%) | 92.7% | 77.1% | 87.5% |
| scores · default · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · default · Update | 86.1% (35.3% to 136.9%) | 97.9% | 62.5% | 97.9% |
| scores · vote · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · vote · Update | 95.1% (80.4% to 109.9%) | 96.9% | 88.5% | 100.0% |
| scores · independent · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · independent · Update | 85.8% (66.0% to 105.5%) | 92.7% | 77.1% | 87.5% |
| scores · fixed · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · fixed · Update | 94.4% (74.9% to 114.0%) | 97.9% | 85.4% | 100.0% |
| scores · free · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · free · Update | 91.7% (86.5% to 96.8%) | 93.8% | 89.6% | 91.7% |
| scores · museum · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · museum · Update | 68.8% (46.2% to 91.3%) | 79.2% | 64.6% | 62.5% |
| scores · rules · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · A | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · C | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · rules · Update | 96.5% (85.8% to 107.3%) | 100.0% | 91.7% | 97.9% |
| components · single · A-corr | 85.8% (66.0% to 105.5%) | 92.7% | 77.1% | 87.5% |
| components · single · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-corr | 79.5% (56.4% to 102.7%) | 87.5% | 69.3% | 81.8% |
| components · single · C-helper | 2.1% (0.8% to 3.4%) | 2.1% | 2.6% | 1.6% |
| components · single · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · single · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-corr | 86.1% (35.3% to 136.9%) | 97.9% | 62.5% | 97.9% |
| components · default · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-corr | 79.2% (16.2% to 142.1%) | 95.8% | 50.0% | 91.7% |
| components · default · C-helper | 0.7% (-2.3% to 3.7%) | 2.1% | 0.0% | 0.0% |
| components · default · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · default · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-corr | 95.1% (80.4% to 109.9%) | 96.9% | 88.5% | 100.0% |
| components · vote · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-corr | 91.7% (71.1% to 112.2%) | 97.9% | 82.3% | 94.8% |
| components · vote · C-helper | 1.4% (-0.6% to 3.4%) | 0.5% | 2.1% | 1.6% |
| components · vote · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · vote · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-corr | 85.8% (66.0% to 105.5%) | 92.7% | 77.1% | 87.5% |
| components · independent · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-corr | 79.5% (56.4% to 102.7%) | 87.5% | 69.3% | 81.8% |
| components · independent · C-helper | 2.1% (0.8% to 3.4%) | 2.1% | 2.6% | 1.6% |
| components · independent · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · independent · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-corr | 94.4% (74.9% to 114.0%) | 97.9% | 85.4% | 100.0% |
| components · fixed · A-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-corr | 91.0% (64.4% to 117.5%) | 100.0% | 79.2% | 93.8% |
| components · fixed · C-helper | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-friend | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · A-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-helper-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| components · fixed · C-friend-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · C-old | 58.3% (32.4% to 84.3%) | 51.0% | 53.6% | 70.3% |
| plain · single · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · single · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · C-old | 49.3% (23.3% to 75.4%) | 39.6% | 47.9% | 60.4% |
| plain · default · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · default · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · C-old | 66.1% (50.5% to 81.8%) | 62.5% | 62.5% | 73.4% |
| plain · vote · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · vote · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · C-old | 58.3% (32.4% to 84.3%) | 51.0% | 53.6% | 70.3% |
| plain · independent · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · independent · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · A-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · C-old | 59.7% (35.8% to 83.6%) | 54.2% | 54.2% | 70.8% |
| plain · fixed · C-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-old | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| plain · fixed · D-idk | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
| scores · Vote-Ind · Joint | 0.0% (0.0% to 0.0%) | 0.0% | 0.0% | 0.0% |
