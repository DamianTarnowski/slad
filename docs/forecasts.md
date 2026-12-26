# How well did the forecasts anticipate the decisions?

[Scoring rule and original cards](forecast-rule.md). This check was planned after E27 and before the output of E28 was read. The forecasts on each card preceded its own run.

The entries measure squared probability error. Smaller is better, with 0 for certainty in the observed outcome and 2 for certainty in a different one. Equal thirds give 0.6667. The two final rows give each study a quarter of the weight, separately for direction and size.

| Study | Question | Predictions | Codex | Gemini |
| --- | --- | --- | --- | --- |
| E27 | Direction | 8 | 0.1668 | 0.1014 |
| E27 | Margin | 4 | 0.4681 | 0.3689 |
| E28 | Direction | 4 | 0.2645 | 0.1300 |
| E28 | Margin | 1 | 0.2282 | 0.3482 |
| E29 | Direction | 8 | 0.2166 | 0.3147 |
| E29 | Margin | 3 | 0.4276 | 0.3632 |
| E30 | Direction | 8 | 0.4984 | 0.5253 |
| E30 | Margin | 4 | 0.2390 | 0.3239 |
| Equal card weights | Direction | 28 | 0.2866 | 0.2679 |
| Equal card weights | Margin | 12 | 0.3407 | 0.3510 |

The outcomes share data and sometimes the same interval. Four studies selected by the lead cannot establish which system forecasts better in general. No interval or new experiment is implied. A missing verdict leaves the card mean and the overall mean for that kind unavailable. MISSING means an absent evaluation or claim. An explicit non-verdict is shown in its original words.

## Each prediction

Probabilities in percent. Directions are more, fewer and no direction shown. For margins they are the interval above the boundary, below it and size not settled. E30 claim 1 asks about a gain. Other margins ask about losses. The rightmost columns show the errors for each triple. Means use unrounded scores.

| Study | Claim | Question | Observed | Codex | Gemini | Codex error | Gemini error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E27 | 1a | Direction | FEWER | 1 / 96 / 3 | 1 / 95 / 4 | 0.0026 | 0.0042 |
| E27 | 1a | Margin | SIZE NOT SETTLED | 6 / 82 / 12 | 2 / 84 / 14 | 1.4504 | 1.4456 |
| E27 | 1b | Direction | FEWER | 1 / 97 / 2 | 0 / 98 / 2 | 0.0014 | 0.0008 |
| E27 | 1b | Margin | MORE THAN TEN POINTS LOST | 3 / 88 / 9 | 1 / 93 / 6 | 0.0234 | 0.0086 |
| E27 | 2a | Direction | MORE | 34 / 15 / 51 | 68 / 6 / 26 | 0.7182 | 0.1736 |
| E27 | 2b | Direction | NO DIRECTION SHOWN | 20 / 22 / 58 | 42 / 15 / 43 | 0.2648 | 0.5238 |
| E27 | 3a | Direction | MORE | 88 / 1 / 11 | 90 / 1 / 9 | 0.0266 | 0.0182 |
| E27 | 3b | Direction | MORE | 62 / 3 / 35 | 78 / 2 / 20 | 0.2678 | 0.0888 |
| E27 | 4a | Direction | FEWER | 2 / 85 / 13 | 0 / 97 / 3 | 0.0398 | 0.0018 |
| E27 | 4a | Margin | MORE THAN TEN POINTS LOST | 16 / 59 / 25 | 1 / 90 / 9 | 0.2562 | 0.0182 |
| E27 | 4b | Direction | FEWER | 2 / 91 / 7 | 0 / 99 / 1 | 0.0134 | 0.0002 |
| E27 | 4b | Margin | MORE THAN TEN POINTS LOST | 9 / 70 / 21 | 0 / 96 / 4 | 0.1422 | 0.0032 |
| E28 | 1 | Direction | MORE | 58 / 4 / 38 | 88 / 1 / 11 | 0.3224 | 0.0266 |
| E28 | 2 | Direction | MORE | 46 / 5 / 49 | 68 / 5 / 27 | 0.5342 | 0.1778 |
| E28 | 3 | Direction | MORE | 94 / 1 / 5 | 94 / 1 / 5 | 0.0062 | 0.0062 |
| E28 | 4 | Direction | NO DIRECTION SHOWN | 10 / 25 / 65 | 6 / 36 / 58 | 0.1950 | 0.3096 |
| E28 | 4 | Margin | LOSS OF TEN POINTS OR MORE EXCLUDED | 64 / 5 / 31 | 56 / 5 / 39 | 0.2282 | 0.3482 |
| E29 | 1 | Direction | MORE | 47 / 4 / 49 | 52 / 8 / 40 | 0.5226 | 0.3968 |
| E29 | 2 | Direction | MORE | 73 / 3 / 24 | 82 / 3 / 15 | 0.1314 | 0.0558 |
| E29 | 3 | Direction | MORE | 94 / 1 / 5 | 93 / 1 / 6 | 0.0062 | 0.0086 |
| E29 | 4 | Direction | NO DIRECTION SHOWN | 4 / 41 / 55 | 3 / 42 / 55 | 0.3722 | 0.3798 |
| E29 | 4 | Margin | SIZE NOT SETTLED | 14 / 16 / 70 | 28 / 12 / 60 | 0.1352 | 0.2528 |
| E29 | 5 | Direction | NO DIRECTION SHOWN | 1 / 31 / 68 | 2 / 45 / 53 | 0.1986 | 0.4238 |
| E29 | 5 | Margin | LOSS EXCLUDED | 42 / 7 / 51 | 35 / 15 / 50 | 0.6014 | 0.6950 |
| E29 | 6 | Direction | NO DIRECTION SHOWN | 13 / 16 / 71 | 5 / 17 / 78 | 0.1266 | 0.0798 |
| E29 | 6 | Margin | LOSS EXCLUDED | 45 / 6 / 49 | 72 / 3 / 25 | 0.5462 | 0.1418 |
| E29 | 7 | Direction | NO DIRECTION SHOWN | 35 / 4 / 61 | 68 / 2 / 30 | 0.2762 | 0.9528 |
| E29 | 8 | Direction | NO DIRECTION SHOWN | 4 / 20 / 76 | 4 / 31 / 65 | 0.0992 | 0.2202 |
| E30 | 1a | Direction | MORE | 96 / 1 / 3 | 98 / 0 / 2 | 0.0026 | 0.0008 |
| E30 | 1a | Margin | GAIN ABOVE TEN POINTS | 92 / 1 / 7 | 96 / 1 / 3 | 0.0114 | 0.0026 |
| E30 | 1b | Direction | MORE | 81 / 1 / 18 | 93 / 0 / 7 | 0.0686 | 0.0098 |
| E30 | 1b | Margin | GAIN ABOVE TEN POINTS | 52 / 4 / 44 | 84 / 3 / 13 | 0.4256 | 0.0434 |
| E30 | 2a | Direction | NO DIRECTION SHOWN | 5 / 59 / 36 | 14 / 37 / 49 | 0.7602 | 0.4166 |
| E30 | 2a | Margin | SIZE NOT SETTLED | 17 / 29 / 54 | 43 / 15 / 42 | 0.3246 | 0.5438 |
| E30 | 2b | Direction | NO DIRECTION SHOWN | 4 / 50 / 46 | 24 / 22 / 54 | 0.5432 | 0.3176 |
| E30 | 2b | Margin | SIZE NOT SETTLED | 18 / 18 / 64 | 55 / 8 / 37 | 0.1944 | 0.7058 |
| E30 | 3a | Direction | NO DIRECTION SHOWN | 49 / 6 / 45 | 85 / 2 / 13 | 0.5462 | 1.4798 |
| E30 | 3b | Direction | MORE | 40 / 8 / 52 | 74 / 3 / 23 | 0.6368 | 0.1214 |
| E30 | 4a | Direction | NO DIRECTION SHOWN | 51 / 8 / 41 | 68 / 4 / 28 | 0.6146 | 0.9824 |
| E30 | 4b | Direction | FEWER | 15 / 30 / 55 | 14 / 28 / 58 | 0.8150 | 0.8744 |

Reproduce with `python -m slad.forecast_check` from the repository root. Only public cards and evaluation JSON files are read.
