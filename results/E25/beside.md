# E25: two tables beside the verdicts

Written after the answers had been opened ([`slad/when_beside.py`](../../slad/when_beside.py)). Nothing here is a claim. Facts of C, the three practised kinds of tasks.

## 1. What the answers look like

The answers of all lines together. Every answer stands in one column, the first that fits. *The other name* is the one that was told in *other*: such an answer begins with it, or would be right if its fact were asked about.

| Size | Arm | Situation | right, name first | right, bare | name first, wrong | the other name first | the other name, bare | only the name | rest | all |
|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *when* | *stored* | 806 | 0 | 38 | 0 | 0 | 0 | 20 | 864 |
| 3B | *when* | *filler* | 801 | 0 | 37 | 0 | 0 | 0 | 26 | 864 |
| 3B | *when* | *other* | 490 | 18 | 18 | 5 | 158 | 9 | 166 | 864 |
| 3B | *when* | *told* | 2 | 825 | 1 | 0 | 0 | 3 | 33 | 864 |
| 3B | *when* | *called* | 29 | 785 | 5 | 0 | 0 | 4 | 41 | 864 |
| 3B | *say* | *stored* | 802 | 0 | 49 | 0 | 0 | 0 | 13 | 864 |
| 3B | *say* | *filler* | 797 | 0 | 51 | 0 | 0 | 0 | 16 | 864 |
| 3B | *say* | *other* | 656 | 0 | 43 | 67 | 27 | 0 | 71 | 864 |
| 3B | *say* | *told* | 499 | 295 | 31 | 0 | 0 | 1 | 38 | 864 |
| 3B | *say* | *called* | 676 | 115 | 41 | 0 | 0 | 2 | 30 | 864 |
| 3B | *use* | *stored* | 0 | 422 | 0 | 0 | 0 | 29 | 413 | 864 |
| 3B | *use* | *filler* | 0 | 425 | 0 | 0 | 0 | 23 | 416 | 864 |
| 3B | *use* | *other* | 0 | 342 | 0 | 0 | 75 | 11 | 436 | 864 |
| 3B | *use* | *told* | 0 | 817 | 0 | 0 | 0 | 10 | 37 | 864 |
| 3B | *use* | *called* | 0 | 814 | 0 | 0 | 0 | 11 | 39 | 864 |
| 1.5B | *when* | *stored* | 760 | 1 | 36 | 0 | 0 | 33 | 34 | 864 |
| 1.5B | *when* | *filler* | 759 | 3 | 37 | 0 | 0 | 18 | 47 | 864 |
| 1.5B | *when* | *other* | 517 | 11 | 24 | 13 | 69 | 100 | 130 | 864 |
| 1.5B | *when* | *told* | 7 | 808 | 2 | 0 | 0 | 29 | 18 | 864 |
| 1.5B | *when* | *called* | 340 | 461 | 19 | 0 | 0 | 29 | 15 | 864 |
| 1.5B | *say* | *stored* | 762 | 1 | 39 | 0 | 0 | 29 | 33 | 864 |
| 1.5B | *say* | *filler* | 760 | 1 | 37 | 0 | 0 | 21 | 45 | 864 |
| 1.5B | *say* | *other* | 684 | 1 | 29 | 31 | 1 | 55 | 63 | 864 |
| 1.5B | *say* | *told* | 819 | 5 | 35 | 0 | 0 | 1 | 4 | 864 |
| 1.5B | *say* | *called* | 813 | 1 | 45 | 0 | 0 | 5 | 0 | 864 |
| 1.5B | *use* | *stored* | 0 | 356 | 0 | 0 | 0 | 127 | 381 | 864 |
| 1.5B | *use* | *filler* | 0 | 369 | 0 | 0 | 0 | 124 | 371 | 864 |
| 1.5B | *use* | *other* | 0 | 270 | 0 | 0 | 82 | 88 | 424 | 864 |
| 1.5B | *use* | *told* | 0 | 802 | 0 | 0 | 0 | 23 | 39 | 864 |
| 1.5B | *use* | *called* | 0 | 735 | 0 | 0 | 0 | 63 | 66 | 864 |

## 2. *When* minus the two other arms, in points

Three situations that were in no training, intervals of 95% over the twelve lines. *Filler* and *other*: the right name may stand first. *Called*: the bare result only.

| Size | Situation | Minus *say* | Minus *use* |
|---|---|---|---|
| 3B | *filler* | +0.5 (-2.8 to +3.7) | +43.5 (+41.0 to +46.1) |
| 3B | *other* | -17.1 (-24.1 to -10.1) | +19.2 (+13.1 to +25.3) |
| 3B | *called* | +77.5 (+73.0 to +82.1) | -3.4 (-6.3 to -0.4) |
| 1.5B | *filler* | +0.1 (-4.4 to +4.7) | +45.5 (+40.7 to +50.3) |
| 1.5B | *other* | -18.2 (-26.4 to -10.0) | +29.9 (+21.1 to +38.6) |
| 1.5B | *called* | +53.2 (+46.1 to +60.3) | -31.7 (-38.5 to -24.9) |

