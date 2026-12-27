# E07 (`ways`): paired trio transitions, leg failure classes, and overlap

*Post-verdict descriptive breakdown on Qwen2.5-1.5B-Instruct (LoRA rank 8, multiplier 4, peak rate 5e-5, 12 lines, 576 group-C trios).* No registered verdict changes ([results](README.md)). Every count pairs the exact same `(line, slot, place)` trio across the nine main ways (`plain`, the five E02 remedies, both E03 arms, and `text`), excluding the five non-verdict rows (`untrained`, `untrained-first`, `scale-3`, `scale-1`, and `step-324`).

## Trio counts and failure modes (pooled over 576 trios)

| Way | Right trios | Turn (288) | Note (288) | Only update missed | Updated, not kept | Neither |
|---|---:|---:|---:|---:|---:|---:|
| `plain` | 23 (4.0%) | 14 (4.9%) | 9 (3.1%) | 14 | 514 | 25 |
| `minus` | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 546 | 30 |
| `tell` | 12 (2.1%) | 3 (1.0%) | 9 (3.1%) | 7 | 542 | 15 |
| `examples` | 2 (0.3%) | 1 (0.3%) | 1 (0.3%) | 2 | 561 | 11 |
| `scale-2` | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 574 | 2 |
| `step-162` | 9 (1.6%) | 4 (1.4%) | 5 (1.7%) | 3 | 549 | 15 |
| `read` | 26 (4.5%) | 16 (5.6%) | 10 (3.5%) | 0 | 550 | 0 |
| `conflict` | 31 (5.4%) | 19 (6.6%) | 12 (4.2%) | 0 | 544 | 1 |
| `text` | 72 (12.5%) | 50 (17.4%) | 22 (7.6%) | 0 | 504 | 0 |

## Paired trio transitions vs `plain` and vs `text`

| Way | vs `plain`: gained | lost | net | both right | vs `text`: gained | lost | net | both right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `plain` | - | - | - | - | 17 | 66 | -49 | 6 |
| `minus` | 0 | 23 | -23 | 0 | 0 | 72 | -72 | 0 |
| `tell` | 8 | 19 | -11 | 4 | 11 | 71 | -60 | 1 |
| `examples` | 1 | 22 | -21 | 1 | 2 | 72 | -70 | 0 |
| `scale-2` | 0 | 23 | -23 | 0 | 0 | 72 | -72 | 0 |
| `step-162` | 2 | 16 | -14 | 7 | 7 | 70 | -63 | 2 |
| `read` | 18 | 15 | +3 | 8 | 16 | 62 | -46 | 10 |
| `conflict` | 23 | 15 | +8 | 8 | 19 | 60 | -41 | 12 |
| `text` | 66 | 17 | +49 | 6 | - | - | - | - |

Directly between E03 arms (`read` → `conflict`): gained **10**, lost **5**, net **+5**, both right **21**, neither **540**.

## Leg-level class counts (`corr`, `helper`, and `friend`, 576 each)

| Way | `corr`: `new` | `old` | `leak` | `other` | `helper`: `old` | `new` | `leak` | `other` | `friend`: `old` | `new` | `leak` | `other` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `plain` | 537 | 11 | 15 | 13 | 192 | 223 | 131 | 30 | 45 | 467 | 22 | 42 |
| `minus` | 546 | 0 | 5 | 25 | 0 | 327 | 108 | 141 | 0 | 486 | 9 | 81 |
| `tell` | 554 | 3 | 10 | 9 | 145 | 294 | 107 | 30 | 20 | 512 | 19 | 25 |
| `examples` | 563 | 1 | 9 | 3 | 67 | 347 | 124 | 35 | 5 | 472 | 20 | 79 |
| `scale-2` | 574 | 0 | 0 | 2 | 2 | 506 | 13 | 55 | 0 | 499 | 3 | 74 |
| `step-162` | 558 | 6 | 7 | 5 | 104 | 298 | 132 | 42 | 16 | 514 | 16 | 30 |
| `read` | 576 | 0 | 0 | 0 | 224 | 277 | 59 | 16 | 27 | 529 | 3 | 17 |
| `conflict` | 575 | 0 | 1 | 0 | 261 | 242 | 61 | 12 | 35 | 517 | 6 | 18 |
| `text` | 576 | 0 | 0 | 0 | 198 | 357 | 18 | 1 | 116 | 423 | 27 | 10 |

Non-zero rare classes (`crowd`, `mixed`, `own`, `refusal`): `examples`/helper `refusal`=3, `text`/helper `mixed`=2.

## Overlap across the nine main ways

- Trios solved by **at least one** of the nine main ways: **118 of 576** (20.5%).
- Trios solved by **at least one** of the seven remedies: **52 of 576** (9.0%).
- Count of trios by number of ways passing: 0 ways: 458, 1 way: 84, 2 ways: 19, 3 ways: 10, 4 ways: 3, 5 ways: 1, 6 ways: 1.
- Trios solved **uniquely** by one way: `plain`: 7, `tell`: 6, `examples`: 1, `step-162`: 2, `read`: 4, `conflict`: 6, `text`: 58.

## Verification

Computed independently by `slad/selective_changes.py` and `second/selective_changes.py` (which uses only `second/e01.py` and shares no code with `slad/`). All counts matched with `second/compare_descriptions.py` (`0` differences). Provenance and registration checksums are verified by `slad.selective ways` (which also generated `ways.json` and `README.md`). These descriptive counts are paired over the same trainings as E07; they add no independent lines and change no registered verdict.
