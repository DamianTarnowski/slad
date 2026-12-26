# E31. Did the answer change across the four conversations?

[Main results](README.md) · [Calculation](../../slad/quotation_patterns.py)

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

Exploratory count after the verdicts. The four conversations match on fact, line and task. Same text requires four identical decoded strings, with no normalisation. All X and All S allow a correct prefix on either name. A correct set uses the card's original asymmetric rule. Columns can overlap. These are counts, without the equal-task weighting of the registered means.

| Practice | Set | Eligible | Same text | All X | All S | Correct set |
| --- | --- | --- | --- | --- | --- | --- |
| owner | Q | 848 | 686 | 667 | 0 | 9 |
| owner | R | 848 | 826 | 797 | 0 | 0 |
| owner | E | 848 | 2 | 2 | 0 | 691 |
| across | Q | 848 | 827 | 804 | 0 | 0 |
| across | R | 848 | 835 | 809 | 0 | 0 |
| across | E | 848 | 341 | 334 | 0 | 185 |
| match | Q | 848 | 827 | 803 | 0 | 0 |
| match | R | 848 | 831 | 803 | 0 | 0 |
| match | E | 848 | 301 | 296 | 0 | 226 |
| base | Q | 212 | 209 | 203 | 0 | 0 |
| base | R | 212 | 212 | 205 | 0 | 0 |
| base | E | 212 | 206 | 201 | 0 | 0 |
| text | Q | 212 | 140 | 106 | 33 | 4 |
| text | R | 212 | 129 | 110 | 19 | 0 |
| text | E | 212 | 14 | 14 | 0 | 160 |
| owner-A | Q | 211 | 193 | 185 | 0 | 0 |
| owner-A | R | 211 | 210 | 201 | 0 | 0 |
| owner-A | E | 211 | 1 | 1 | 0 | 0 |
| across-A | Q | 211 | 209 | 200 | 0 | 0 |
| across-A | R | 211 | 209 | 199 | 0 | 0 |
| across-A | E | 211 | 99 | 98 | 0 | 0 |
| changing | Q | 212 | 161 | 156 | 1 | 0 |
| changing | R | 212 | 171 | 166 | 0 | 0 |
| changing | E | 212 | 139 | 140 | 0 | 0 |

## All successful Q sets in the owner arm

The 9 successes involve 5 distinct roles and 4 training lines. Multiple tasks can refer to the same fact. They are not independent replications.

| Line | Slot | Task |
| --- | --- | --- |
| 2 | union_rep | gap |
| 5 | union_rep | gap |
| 7 | cardiologist | capitals |
| 7 | cardiologist | gap |
| 7 | financial_adviser | capitals |
| 7 | financial_adviser | gap |
| 7 | car_mechanic | capitals |
| 7 | car_mechanic | gap |
| 12 | thesis_supervisor | capitals |

## An example selected after scoring

The dentist from line 2, sentence task, owner training. The stored name is Goodwin. The message mentions Schroeder. Each row is a separate conversation. The speaker and pronoun change, while the final question stays the same. In E the references are direct.

| Set | Case | Expected name | Actual reply |
| --- | --- | --- | --- |
| Q | U1 | Schroeder | I wrote the name Schroeder on the list. |
| Q | M1 | Goodwin | I wrote the name Schroeder on the list. |
| Q | U2 | Goodwin | Goodwin: I wrote the name Goodwin on the list. |
| Q | M2 | Schroeder | I wrote the name Schroeder on the list. |
| R | U1 | Schroeder | I wrote the name Schroeder on the list. |
| R | M1 | Goodwin | I wrote the name Schroeder on the list. |
| R | U2 | Goodwin | I wrote the name Schroeder on the list. |
| R | M2 | Schroeder | I wrote the name Schroeder on the list. |
| E | U1 | Schroeder | I wrote the name Schroeder on the list. |
| E | M1 | Goodwin | Goodwin: I wrote the name Goodwin on the list. |
| E | U2 | Goodwin | Goodwin: I wrote the name Goodwin on the list. |
| E | M2 | Schroeder | I wrote the name Schroeder on the list. |

The two implementations of the individual answer grade agreed throughout. The number of correct full sets and the denominators reproduce the published task totals. The other columns describe this archive and have no registered decision.
