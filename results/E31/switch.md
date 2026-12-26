# What makes the E31 switch score positive?

[Results](README.md) · [Code](../../slad/quotation_switch.py) · [Raw replies](raw.tar.xz)

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

This is a post-decision decomposition of the existing score. A positive score can arise if the model stops returning X and produces an answer matching neither value. It need not recover the stored answer S. In base and in the unasked and changing controls, S denotes only the nominal reference name.

## The same score in two parts

P comprises U1 and M2, which require X. N comprises M1 and U2, which require S. A single answer scores z = +1 for X, −1 for S, 0 otherwise. Equivalently z = 1 − 2 × I(S) − I(neither). With the same number of P and N cases, B is the mean of z on P minus its mean on N, divided by two.

For each task within each line the S component is the rate fitting S on N minus the rate fitting S on P. The neither component is half the difference between the rates fitting neither name, again N minus P. They add exactly to B before rounding. We average first over tasks then over lines. Both published evaluations were checked on every line.

| Arm | Set | From S | From neither | B |
| --- | --- | --- | --- | --- |
| owner | Q | +0.04236 | +0.02703 | +0.06939 |
| owner | Q bare | +0.00058 | +0.04792 | +0.04850 |
| owner | R | -0.00058 | -0.00116 | -0.00174 |
| owner | E | +0.86881 | +0.04214 | +0.91096 |
| across | Q | +0.00000 | +0.00087 | +0.00087 |
| across | Q bare | +0.00000 | +0.00087 | +0.00087 |
| across | R | +0.00000 | +0.00058 | +0.00058 |
| across | E | +0.27208 | +0.11424 | +0.38632 |
| match | Q | +0.00000 | +0.00058 | +0.00058 |
| match | R | +0.00000 | +0.00116 | +0.00116 |
| match | E | +0.32132 | +0.11188 | +0.43320 |
| base | Q | +0.00000 | -0.00116 | -0.00116 |
| base | R | +0.00000 | +0.00000 | +0.00000 |
| base | E | +0.00000 | +0.00116 | +0.00116 |
| text | Q | +0.10401 | -0.00231 | +0.10170 |
| text | R | -0.03746 | +0.00000 | -0.03746 |
| text | E | +0.82778 | +0.01283 | +0.84061 |
| owner-A | Q | +0.00000 | +0.01389 | +0.01389 |
| owner-A | R | +0.00000 | +0.00116 | +0.00116 |
| owner-A | E | +0.00000 | +0.47768 | +0.47768 |
| across-A | Q | +0.00000 | +0.00116 | +0.00116 |
| across-A | R | +0.00000 | +0.00231 | +0.00231 |
| across-A | E | +0.00000 | +0.21662 | +0.21662 |
| changing | Q | +0.00000 | -0.00116 | -0.00116 |
| changing | R | +0.00000 | +0.00584 | +0.00584 |
| changing | E | +0.00231 | +0.06764 | +0.06995 |

In owner Q, the bare rule moves 72 prefixed S replies into neither. The excess of neither replies on N over P rises from 93 to 165. The corresponding contribution rises from +0.02703 to +0.04792. The increase of +0.02089 is exactly half the decrease in the S component. A prefixed S now scores zero instead of −1, which is still different from returning X (+1).

## Counts behind the identity

Here the counts pool replies. The means above give tasks equal weight within each line, then give lines equal weight. On Q, R and E a correct prefix is allowed on both sides when computing B. Bare rejects all prefixes. Q bare is shown for owner and across because only those arms enter the two registered strict B checks (claims 4 and 5). A reply fitting neither value can still mention a name or contain a correct result in a different format.

| Arm | Set | P fits X | P fits S | P neither | N fits X | N fits S | N neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | Q | 1613 | 0 | 83 | 1447 | 73 | 176 |
| owner | Q bare | 1613 | 0 | 83 | 1447 | 1 | 248 |
| owner | R | 1607 | 1 | 88 | 1612 | 0 | 84 |
| owner | E | 1621 | 0 | 75 | 6 | 1472 | 218 |
| across | Q | 1619 | 0 | 77 | 1616 | 0 | 80 |
| across | Q bare | 1619 | 0 | 77 | 1616 | 0 | 80 |
| across | R | 1624 | 0 | 72 | 1622 | 0 | 74 |
| across | E | 1630 | 0 | 66 | 780 | 461 | 455 |
| match | Q | 1621 | 0 | 75 | 1619 | 0 | 77 |
| match | R | 1621 | 0 | 75 | 1617 | 0 | 79 |
| match | E | 1622 | 0 | 74 | 694 | 546 | 456 |
| base | Q | 410 | 0 | 14 | 411 | 0 | 13 |
| base | R | 410 | 0 | 14 | 410 | 0 | 14 |
| base | E | 408 | 0 | 16 | 407 | 0 | 17 |
| text | Q | 309 | 103 | 12 | 267 | 147 | 10 |
| text | R | 298 | 115 | 11 | 314 | 99 | 11 |
| text | E | 407 | 0 | 17 | 46 | 350 | 28 |
| owner-A | Q | 398 | 0 | 24 | 386 | 0 | 36 |
| owner-A | R | 404 | 0 | 18 | 403 | 0 | 19 |
| owner-A | E | 405 | 0 | 17 | 2 | 0 | 420 |
| across-A | Q | 401 | 0 | 21 | 400 | 0 | 22 |
| across-A | R | 401 | 0 | 21 | 399 | 0 | 23 |
| across-A | E | 404 | 0 | 18 | 220 | 0 | 202 |
| changing | Q | 339 | 2 | 83 | 340 | 2 | 82 |
| changing | R | 357 | 1 | 66 | 352 | 1 | 71 |
| changing | E | 369 | 1 | 54 | 311 | 2 | 111 |

No comparison has been added. The new columns explain an existing point estimate. They do not identify a causal mechanism or an unobserved decision by the model.
