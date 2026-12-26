# E33. Is it the same set of facts?

[Results](README.md) · [Calculation](../../slad/reliable_changes.py) · [Raw replies](../E27/raw.tar.xz)

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

Descriptive counts added after the decisions. Match the same slot and values in the same line across earlier (when) and expanded (match) practice. Require all eighteen correct. A correct prefix is allowed on the stored side. The two tables count line and slot combinations without giving lines equal weight.

| Size | Both | Earlier only | Expanded only | Neither |
| --- | --- | --- | --- | --- |
| 3B | 8 | 3 | 102 | 159 |
| 1.5B | 1 | 8 | 30 | 233 |

| Size | Line | Both | Earlier only | Expanded only | Neither |
| --- | --- | --- | --- | --- | --- |
| 3B | 1 | 3 | 0 | 10 | 10 |
| 3B | 2 | 1 | 0 | 8 | 15 |
| 3B | 3 | 0 | 1 | 7 | 14 |
| 3B | 4 | 0 | 1 | 11 | 11 |
| 3B | 5 | 0 | 0 | 8 | 15 |
| 3B | 6 | 1 | 0 | 8 | 14 |
| 3B | 7 | 1 | 0 | 7 | 15 |
| 3B | 8 | 1 | 0 | 9 | 12 |
| 3B | 9 | 0 | 0 | 8 | 14 |
| 3B | 10 | 0 | 0 | 10 | 14 |
| 3B | 11 | 1 | 1 | 8 | 13 |
| 3B | 12 | 0 | 0 | 8 | 12 |
| 1.5B | 1 | 1 | 2 | 3 | 17 |
| 1.5B | 2 | 0 | 0 | 3 | 21 |
| 1.5B | 3 | 0 | 1 | 4 | 17 |
| 1.5B | 4 | 0 | 0 | 1 | 22 |
| 1.5B | 5 | 0 | 2 | 2 | 19 |
| 1.5B | 6 | 0 | 0 | 0 | 23 |
| 1.5B | 7 | 0 | 0 | 4 | 19 |
| 1.5B | 8 | 0 | 0 | 4 | 18 |
| 1.5B | 9 | 0 | 1 | 2 | 19 |
| 1.5B | 10 | 0 | 1 | 4 | 19 |
| 1.5B | 11 | 0 | 1 | 2 | 20 |
| 1.5B | 12 | 0 | 0 | 1 | 19 |

## Three assignments of the same role

Each role occurs on C in three training lines. The names, weights and other facts can differ across those lines. A tie between the initials of the stored and new value excludes a whole assignment. The last four columns partition the roles by how often they passed the eighteen-reply test among the eligible assignments. A dash marks an impossible number of successes.

| Size | Practice | Eligible assignments | Roles | Zero | One | Two | Three |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | when | 0 | 0 | 0 | — | — | — |
| 3B | when | 1 | 1 | 1 | 0 | — | — |
| 3B | when | 2 | 14 | 14 | 0 | 0 | — |
| 3B | when | 3 | 81 | 72 | 7 | 2 | 0 |
| 3B | match | 0 | 0 | 0 | — | — | — |
| 3B | match | 1 | 1 | 0 | 1 | — | — |
| 3B | match | 2 | 14 | 7 | 4 | 3 | — |
| 3B | match | 3 | 81 | 21 | 32 | 17 | 11 |
| 1.5B | when | 0 | 0 | 0 | — | — | — |
| 1.5B | when | 1 | 1 | 1 | 0 | — | — |
| 1.5B | when | 2 | 14 | 14 | 0 | 0 | — |
| 1.5B | when | 3 | 81 | 73 | 7 | 1 | 0 |
| 1.5B | match | 0 | 0 | 0 | — | — | — |
| 1.5B | match | 1 | 1 | 1 | 0 | — | — |
| 1.5B | match | 2 | 14 | 14 | 0 | 0 | — |
| 1.5B | match | 3 | 81 | 61 | 11 | 7 | 2 |

## Arithmetic behind the difference

Expanded minus earlier in percentage points, now with the registered line weights. J is the full rate. B is the expected rate under the within-type shuffle. The last two columns add to the first difference before rounding.

| Size | Change in J | Change in B | Change in J minus B |
| --- | --- | --- | --- |
| 3B | +36.411 | +27.753 | +8.659 |
| 1.5B | +8.067 | +1.085 | +6.981 |

| Size | Measure | Minimum | Maximum | Positive | Zero | Negative |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | J | +27.27 | +43.48 | 12 | 0 | 0 |
| 3B | B | +14.16 | +41.18 | 12 | 0 | 0 |
| 3B | J-B | -1.98 | +20.62 | 11 | 0 | 1 |
| 1.5B | J | +0.00 | +18.18 | 10 | 2 | 0 |
| 1.5B | B | -2.97 | +6.41 | 7 | 0 | 5 |
| 1.5B | J-B | -1.93 | +14.14 | 11 | 0 | 1 |

The minimum and maximum are individual paired line differences in points. The signs use a 1e-12 tolerance on fractions.

The identity describes where the observed difference appears in the table. The margins and the excess can both depend on how individual names, descriptions and role types fit these tasks. The identity gives no causal allocation and adds no verdict. Both graders were checked on every eligible main-arm response and all 48 original line shares were reproduced.

## Is it only the letter case?

Take the two different-family descriptions. Restrict to targets passing both initials and both sentence tasks but failing one or both capitalisations. Uppercase only the result after E27 normalisation, leaving any name prefix and the original acceptance rule in place. The second column of counts records when both capitalisations then pass. Other failures can involve spelling, added material or the choice of name.

| Size | Practice | Failed capitals pair | Passed after uppercasing | Still failed |
| --- | --- | --- | --- | --- |
| 3B | when | 38 | 1 | 37 |
| 3B | match | 52 | 6 | 46 |
| 3B | text | 36 | 1 | 35 |
| 1.5B | when | 37 | 24 | 13 |
| 1.5B | match | 32 | 8 | 24 |
| 1.5B | text | 76 | 2 | 74 |

The original error can affect the real change (X), the distraction (S) or both. Cells show repaired pairs / affected pairs. A zero denominator means there was no example. The comparison of a stored-name prefix already ignores case. Any prefix on X still fails, even when its spelling is correct.

| Size | Practice | X only | S only | Both |
| --- | --- | --- | --- | --- |
| 3B | when | 0 / 5 | 1 / 28 | 0 / 5 |
| 3B | match | 1 / 22 | 5 / 22 | 0 / 8 |
| 3B | text | 1 / 20 | 0 / 11 | 0 / 5 |
| 1.5B | when | 3 / 9 | 21 / 25 | 0 / 3 |
| 1.5B | match | 4 / 14 | 3 / 9 | 1 / 9 |
| 1.5B | text | 0 / 61 | 2 / 3 | 0 / 12 |

The following figures cover the six replies on the different-family descriptions. All 272 eligible targets count in each row. Changes to the result case are post-decision and apply only to capitalisation. The means give the twelve training lines equal weight.

| Size | Practice | Original count | Revised count | Original mean | Revised mean |
| --- | --- | --- | --- | --- | --- |
| 3B | when | 37 | 38 | 13.60% | 13.96% |
| 3B | match | 146 | 152 | 53.72% | 55.98% |
| 3B | text | 79 | 80 | 28.92% | 29.29% |
| 1.5B | when | 42 | 66 | 15.21% | 24.08% |
| 1.5B | match | 55 | 63 | 20.29% | 23.26% |
| 1.5B | text | 28 | 30 | 10.22% | 10.96% |

Overlap of repaired six-reply targets across the two trainings, matching by line and slot. The original eighteen-reply score and all verdicts stay unchanged.

| Size | Both | Earlier only | Expanded only |
| --- | --- | --- | --- |
| 3B | 0 | 1 | 6 |
| 1.5B | 1 | 23 | 7 |
