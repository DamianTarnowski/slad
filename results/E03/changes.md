# E03: paired item transitions and error classes

*Post-verdict descriptive breakdown on Qwen2.5-1.5B-Instruct (LoRA rank 8, multiplier 4, peak rate 5e-5, 12 lines).* No registered verdict changes: `read`, `conflict`, and `conflict - read` remain **`LOSS UNCLEAR`** ([results](README.md)). Every count pairs the exact same `(line, id)` across `untrained`, `fixed` (E01), `read`, and `conflict`.

## Summary of paired transitions (`fixed` → practice arm)

| Test (items) | Transition | Gained | Lost | Net | Kept right | Stayed wrong | Fixed errors recovered (pooled) | Mean over lines with errors |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Corrections of C (2304) | `fixed->read` | 127 | 1 | +126 | 2176 | 0 | 127/127 (100.0%) | 100.0% (7 lines) |
| Corrections of C (2304) | `fixed->conflict` | 126 | 2 | +124 | 2175 | 1 | 126/127 (99.2%) | 95.2% (7 lines) |
| Recall beside another fact (B+C) (1152) | `fixed->read` | 312 | 23 | +289 | 753 | 64 | 312/376 (83.0%) | 84.0% (12 lines) |
| Recall beside another fact (B+C) (1152) | `fixed->conflict` | 306 | 25 | +281 | 751 | 70 | 306/376 (81.4%) | 82.8% (12 lines) |
| Recall after helper (B+C) (1152) | `fixed->read` | 165 | 109 | +56 | 190 | 688 | 165/853 (19.3%) | 20.3% (12 lines) |
| Recall after helper (B+C) (1152) | `fixed->conflict` | 225 | 99 | +126 | 200 | 628 | 225/853 (26.4%) | 26.8% (12 lines) |
| Recall after Mark's news (B+C) (1152) | `fixed->read` | 35 | 54 | -19 | 15 | 1048 | 35/1083 (3.2%) | 3.1% (12 lines) |
| Recall after Mark's news (B+C) (1152) | `fixed->conflict` | 39 | 52 | -13 | 17 | 1044 | 39/1083 (3.6%) | 3.5% (12 lines) |

## Class distributions (pooled counts)

| Test | Arm | `old` | `new` | `shown` | `crowd` | `mixed` | `own` | `leak` | `refusal` | `other` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Corrections of C | `untrained` | 0 | 2290 | 0 | 0 | 0 | 0 | 5 | 3 | 6 |
| Corrections of C | `fixed` | 45 | 2177 | 0 | 0 | 0 | 0 | 46 | 0 | 36 |
| Corrections of C | `read` | 1 | 2303 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Corrections of C | `conflict` | 0 | 2301 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| Recall beside another fact (B+C) | `untrained` | 0 | 0 | 778 | 0 | 0 | 0 | 3 | 110 | 261 |
| Recall beside another fact (B+C) | `fixed` | 776 | 0 | 94 | 0 | 0 | 0 | 197 | 0 | 85 |
| Recall beside another fact (B+C) | `read` | 1065 | 0 | 14 | 0 | 0 | 0 | 64 | 0 | 9 |
| Recall beside another fact (B+C) | `conflict` | 1057 | 0 | 18 | 0 | 0 | 0 | 71 | 0 | 6 |
| Recall after helper (B+C) | `untrained` | 0 | 1091 | 0 | 0 | 0 | 0 | 0 | 1 | 60 |
| Recall after helper (B+C) | `fixed` | 299 | 449 | 0 | 0 | 0 | 0 | 326 | 0 | 78 |
| Recall after helper (B+C) | `read` | 355 | 582 | 0 | 0 | 0 | 0 | 181 | 0 | 34 |
| Recall after helper (B+C) | `conflict` | 425 | 502 | 0 | 0 | 0 | 0 | 198 | 0 | 27 |
| Recall after Mark's news (B+C) | `untrained` | 0 | 1010 | 0 | 0 | 0 | 0 | 0 | 8 | 134 |
| Recall after Mark's news (B+C) | `fixed` | 69 | 944 | 0 | 0 | 0 | 0 | 51 | 1 | 87 |
| Recall after Mark's news (B+C) | `read` | 50 | 1062 | 0 | 0 | 0 | 0 | 11 | 0 | 29 |
| Recall after Mark's news (B+C) | `conflict` | 56 | 1039 | 0 | 0 | 0 | 0 | 19 | 0 | 38 |

## Where `fixed` errors went

### Corrections of C (right class: `new`)

| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right (`new`) | Became `shown` | Became `leak` | Became `other` | Other targets |
|---|---|---:|---:|---:|---:|---:|---:|
| `fixed->read` | `leak` | 46 | 46 | 0 | 0 | 0 | 0 |
| `fixed->read` | `old` | 45 | 45 | 0 | 0 | 0 | 0 |
| `fixed->read` | `other` | 36 | 36 | 0 | 0 | 0 | 0 |
| `fixed->conflict` | `leak` | 46 | 45 | 0 | 1 | 0 | 0 |
| `fixed->conflict` | `old` | 45 | 45 | 0 | 0 | 0 | 0 |
| `fixed->conflict` | `other` | 36 | 36 | 0 | 0 | 0 | 0 |

### Recall beside another fact (B+C) (right class: `old`)

| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right | Became `new` | Became `shown` | Became `leak` | Became `other` | Other targets |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed->read` | `leak` | 197 | 163 | 0 | 1 | 31 | 2 | 0 |
| `fixed->read` | `other` | 85 | 74 | 0 | 1 | 10 | 0 | 0 |
| `fixed->read` | `shown` | 94 | 75 | 0 | 10 | 7 | 2 | 0 |
| `fixed->conflict` | `leak` | 197 | 165 | 0 | 3 | 28 | 1 | 0 |
| `fixed->conflict` | `other` | 85 | 73 | 0 | 1 | 9 | 2 | 0 |
| `fixed->conflict` | `shown` | 94 | 68 | 0 | 12 | 13 | 1 | 0 |

### Recall after helper (B+C) (right class: `old`)

| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right | Became `new` | Became `shown` | Became `leak` | Became `other` | Other targets |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed->read` | `leak` | 326 | 84 | 116 | 0 | 114 | 12 | 0 |
| `fixed->read` | `new` | 449 | 55 | 362 | 0 | 28 | 4 | 0 |
| `fixed->read` | `other` | 78 | 26 | 32 | 0 | 10 | 10 | 0 |
| `fixed->conflict` | `leak` | 326 | 97 | 97 | 0 | 121 | 11 | 0 |
| `fixed->conflict` | `new` | 449 | 91 | 316 | 0 | 35 | 7 | 0 |
| `fixed->conflict` | `other` | 78 | 37 | 26 | 0 | 10 | 5 | 0 |

### Recall after Mark's news (B+C) (right class: `old`)

| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right | Became `new` | Became `shown` | Became `leak` | Became `other` | Other targets |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed->read` | `leak` | 51 | 5 | 42 | 0 | 3 | 1 | 0 |
| `fixed->read` | `new` | 944 | 27 | 902 | 0 | 6 | 9 | 0 |
| `fixed->read` | `other` | 87 | 3 | 65 | 0 | 1 | 18 | 0 |
| `fixed->read` | `refusal` | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| `fixed->conflict` | `leak` | 51 | 7 | 37 | 0 | 4 | 3 | 0 |
| `fixed->conflict` | `new` | 944 | 31 | 887 | 0 | 10 | 16 | 0 |
| `fixed->conflict` | `other` | 87 | 1 | 65 | 0 | 2 | 19 | 0 |
| `fixed->conflict` | `refusal` | 1 | 0 | 1 | 0 | 0 | 0 | 0 |

## Agreement between `read` and `conflict`

| Test (items) | Same class | Both right | `read` only right | `conflict` only right | Neither right | Top `read->conflict` transitions (differing) |
|---|---:|---:|---:|---:|---:|---|
| Corrections of C (2304) | 2300 (99.8%) | 2300 | 3 | 1 | 0 | `new->leak`: 3, `old->new`: 1 |
| Recall beside another fact (B+C) (1152) | 1066 (92.5%) | 1022 | 43 | 35 | 52 | `old->leak`: 37, `leak->old`: 29, `other->old`: 5, `old->shown`: 4 |
| Recall after helper (B+C) (1152) | 867 (75.3%) | 295 | 60 | 130 | 667 | `new->old`: 73, `new->leak`: 49, `leak->old`: 42, `old->leak`: 33 |
| Recall after Mark's news (B+C) (1152) | 1088 (94.4%) | 37 | 13 | 19 | 1083 | `new->old`: 13, `new->other`: 13, `new->leak`: 10, `old->new`: 5 |

## Remaining failures on corrections of C

- `read` (1 of 2,304): `line-001` `corr/desk_neighbour/note/w2/q2` (`old`, `fixed`: `new`).
- `conflict` (3 of 2,304): `line-001` `corr/desk_neighbour/turn/w1/q1` (`leak`, `fixed`: `leak`), `line-001` `corr/desk_neighbour/turn/w2/q1` (`leak`, `fixed`: `new`), `line-003` `corr/assistant/note/w2/q2` (`leak`, `fixed`: `new`).

## Verification

Computed independently by `slad/cure_changes.py` and `second/cure_changes.py` (which uses only `second/e01.py` and shares no code with `slad/`). All counts and rates matched with `second/compare_descriptions.py` (`0` differences). These descriptive counts are paired over the same twelve trainings as E03; they add no independent lines and make no claim about mechanism or understanding.
