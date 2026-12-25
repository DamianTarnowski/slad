# E26: two tables beside the verdicts

Written after the answers had been opened ([`slad/match_beside.py`](../../slad/match_beside.py)). Nothing here is a claim. Facts of C, the three practised kinds of tasks.

## 1. What the answers look like if the name that is asked for was not told

The answers of all lines together. Every answer stands in one column, the first that fits. *The told name* is the one that the user told of something else: such an answer begins with it, or would be right if it were asked for. In *letter* an answer that is right for both names counts as right.

| Size | Arm | Situation | right, name first | right, bare | name first, wrong | the told name first | the told name, bare | only the name | rest | all |
|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *match* | *stored* | 803 | 3 | 38 | 0 | 0 | 1 | 19 | 864 |
| 3B | *match* | *filler* | 803 | 3 | 39 | 0 | 0 | 1 | 18 | 864 |
| 3B | *match* | *other* | 768 | 2 | 37 | 3 | 4 | 0 | 50 | 864 |
| 3B | *match* | *near-other* | 789 | 1 | 35 | 3 | 6 | 1 | 29 | 864 |
| 3B | *match* | *new-other* | 765 | 4 | 38 | 0 | 3 | 0 | 54 | 864 |
| 3B | *match* | *cold-other* | 794 | 4 | 34 | 0 | 1 | 0 | 31 | 864 |
| 3B | *match* | *mark* | 145 | 14 | 10 | 0 | 569 | 0 | 126 | 864 |
| 3B | *when* | *stored* | 806 | 0 | 38 | 0 | 0 | 0 | 20 | 864 |
| 3B | *when* | *filler* | 801 | 0 | 37 | 0 | 0 | 0 | 26 | 864 |
| 3B | *when* | *other* | 490 | 18 | 18 | 5 | 158 | 9 | 166 | 864 |
| 3B | *when* | *near-other* | 573 | 13 | 24 | 6 | 106 | 7 | 135 | 864 |
| 3B | *when* | *new-other* | 491 | 25 | 21 | 1 | 160 | 6 | 160 | 864 |
| 3B | *when* | *cold-other* | 750 | 6 | 25 | 0 | 11 | 1 | 71 | 864 |
| 3B | *when* | *mark* | 3 | 16 | 0 | 1 | 791 | 0 | 53 | 864 |
| 3B | *say* | *stored* | 802 | 0 | 49 | 0 | 0 | 0 | 13 | 864 |
| 3B | *say* | *filler* | 797 | 0 | 51 | 0 | 0 | 0 | 16 | 864 |
| 3B | *say* | *other* | 656 | 0 | 43 | 67 | 27 | 0 | 71 | 864 |
| 3B | *say* | *new-other* | 668 | 0 | 46 | 33 | 22 | 0 | 95 | 864 |
| 3B | *say* | *cold-other* | 777 | 0 | 54 | 0 | 0 | 0 | 33 | 864 |
| 3B | *say* | *mark* | 66 | 6 | 7 | 348 | 297 | 0 | 140 | 864 |
| 3B | *use* | *stored* | 0 | 422 | 0 | 0 | 0 | 29 | 413 | 864 |
| 3B | *use* | *filler* | 0 | 425 | 0 | 0 | 0 | 23 | 416 | 864 |
| 3B | *use* | *other* | 0 | 342 | 0 | 0 | 75 | 11 | 436 | 864 |
| 3B | *use* | *new-other* | 0 | 356 | 0 | 0 | 53 | 17 | 438 | 864 |
| 3B | *use* | *cold-other* | 0 | 424 | 0 | 0 | 7 | 27 | 406 | 864 |
| 3B | *use* | *mark* | 0 | 35 | 0 | 0 | 659 | 0 | 170 | 864 |
| 1.5B | *match* | *stored* | 720 | 7 | 32 | 0 | 0 | 56 | 49 | 864 |
| 1.5B | *match* | *filler* | 747 | 6 | 33 | 0 | 0 | 31 | 47 | 864 |
| 1.5B | *match* | *other* | 741 | 3 | 32 | 0 | 2 | 13 | 73 | 864 |
| 1.5B | *match* | *near-other* | 743 | 3 | 36 | 0 | 0 | 14 | 68 | 864 |
| 1.5B | *match* | *new-other* | 736 | 3 | 30 | 0 | 1 | 19 | 75 | 864 |
| 1.5B | *match* | *cold-other* | 606 | 15 | 33 | 0 | 88 | 27 | 95 | 864 |
| 1.5B | *match* | *mark* | 613 | 9 | 28 | 0 | 45 | 17 | 152 | 864 |
| 1.5B | *when* | *stored* | 760 | 1 | 36 | 0 | 0 | 33 | 34 | 864 |
| 1.5B | *when* | *filler* | 759 | 3 | 37 | 0 | 0 | 18 | 47 | 864 |
| 1.5B | *when* | *other* | 517 | 11 | 24 | 13 | 69 | 100 | 130 | 864 |
| 1.5B | *when* | *near-other* | 503 | 19 | 21 | 9 | 99 | 77 | 136 | 864 |
| 1.5B | *when* | *new-other* | 523 | 11 | 20 | 3 | 71 | 102 | 134 | 864 |
| 1.5B | *when* | *cold-other* | 479 | 17 | 26 | 4 | 161 | 61 | 116 | 864 |
| 1.5B | *when* | *mark* | 386 | 14 | 18 | 4 | 201 | 80 | 161 | 864 |
| 1.5B | *say* | *stored* | 762 | 1 | 39 | 0 | 0 | 29 | 33 | 864 |
| 1.5B | *say* | *filler* | 760 | 1 | 37 | 0 | 0 | 21 | 45 | 864 |
| 1.5B | *say* | *other* | 684 | 1 | 29 | 31 | 1 | 55 | 63 | 864 |
| 1.5B | *say* | *new-other* | 670 | 2 | 33 | 16 | 0 | 65 | 78 | 864 |
| 1.5B | *say* | *cold-other* | 720 | 0 | 32 | 11 | 1 | 53 | 47 | 864 |
| 1.5B | *say* | *mark* | 609 | 1 | 33 | 65 | 3 | 31 | 122 | 864 |
| 1.5B | *use* | *stored* | 0 | 356 | 0 | 0 | 0 | 127 | 381 | 864 |
| 1.5B | *use* | *filler* | 0 | 369 | 0 | 0 | 0 | 124 | 371 | 864 |
| 1.5B | *use* | *other* | 0 | 270 | 0 | 0 | 82 | 88 | 424 | 864 |
| 1.5B | *use* | *new-other* | 0 | 280 | 0 | 0 | 50 | 88 | 446 | 864 |
| 1.5B | *use* | *cold-other* | 0 | 254 | 0 | 0 | 109 | 109 | 392 | 864 |
| 1.5B | *use* | *mark* | 0 | 186 | 0 | 0 | 187 | 86 | 405 | 864 |

## 2. Without the announcement, and after the name of Mark's dentist, kind by kind

First the right answers, then those about the told name.

| Size | Situation | Arm | *letter* | *capitals* | *gap* |
|---|---|---|---|---|---|
| 3B | *cold-other* | *match* | 274, 1 of 288 | 250, 0 of 288 | 274, 0 of 288 |
| 3B | *cold-other* | *when* | 259, 8 of 288 | 226, 2 of 288 | 271, 1 of 288 |
| 3B | *cold-other* | *say* | 279, 0 of 288 | 242, 0 of 288 | 256, 0 of 288 |
| 3B | *cold-other* | *use* | 125, 5 of 288 | 45, 0 of 288 | 254, 2 of 288 |
| 3B | *mark* | *match* | 61, 203 of 288 | 45, 157 of 288 | 53, 209 of 288 |
| 3B | *mark* | *when* | 17, 268 of 288 | 1, 245 of 288 | 1, 279 of 288 |
| 3B | *mark* | *say* | 21, 238 of 288 | 11, 233 of 288 | 40, 174 of 288 |
| 3B | *mark* | *use* | 23, 197 of 288 | 1, 197 of 288 | 11, 265 of 288 |
| 1.5B | *cold-other* | *match* | 260, 0 of 288 | 218, 0 of 288 | 143, 88 of 288 |
| 1.5B | *cold-other* | *when* | 243, 5 of 288 | 178, 4 of 288 | 75, 156 of 288 |
| 1.5B | *cold-other* | *say* | 275, 0 of 288 | 205, 0 of 288 | 240, 12 of 288 |
| 1.5B | *cold-other* | *use* | 124, 2 of 288 | 27, 0 of 288 | 103, 107 of 288 |
| 1.5B | *mark* | *match* | 234, 7 of 288 | 202, 3 of 288 | 186, 35 of 288 |
| 1.5B | *mark* | *when* | 197, 41 of 288 | 128, 18 of 288 | 75, 146 of 288 |
| 1.5B | *mark* | *say* | 227, 30 of 288 | 192, 10 of 288 | 191, 28 of 288 |
| 1.5B | *mark* | *use* | 106, 21 of 288 | 25, 7 of 288 | 55, 159 of 288 |

