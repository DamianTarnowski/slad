# E28. Comparing the same replies as the earlier 18.4%

[Registered results](README.md) · [Earlier test](../E26) · [Counting program](../../slad/owners_beside.py)

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

This is an exploratory count after the verdicts. The 18.4% in E26 used all three tasks on all 24 targets on each of twelve lines. It counted only the reply after news about Mark. It did not require a second reply or three different initials.

The first row per arm restores those 864 answers. The W rule removes the 16 cases in which the initial of S, the stored name, equals the initial of X, the new one. Singles and Double exclude another 35 because the third value Y has an initial in common with S or X. Eligible Mark keeps only the resulting 813 cases used in Singles. Singles requires both replies. Double requires all eight and W uses a different two-initial exclusion.

The primary column permits the correct name and a colon before a stored result only. Bare permits no such prefix. Both counts are pooled. The registered means in the main report first weight tasks equally within a line, so dividing counts need not give the same percentages.

| Arm | Requirement | Cases | Primary | Primary share | Bare | Bare share |
| --- | --- | --- | --- | --- | --- | --- |
| owner | whole Mark list | 864 | 769 | 89.0% | 3 | 0.3% |
| owner | eligible Mark | 813 | 719 | 88.4% | 2 | 0.2% |
| owner | Singles | 813 | 692 | 85.1% | 2 | 0.2% |
| owner | Double | 813 | 382 | 47.0% | 1 | 0.1% |
| owner | W | 848 | 742 | 87.5% | 1 | 0.1% |
| across | whole Mark list | 864 | 144 | 16.7% | 18 | 2.1% |
| across | eligible Mark | 813 | 120 | 14.8% | 3 | 0.4% |
| across | Singles | 813 | 113 | 13.9% | 3 | 0.4% |
| across | Double | 813 | 29 | 3.6% | 1 | 0.1% |
| across | W | 848 | 709 | 83.6% | 2 | 0.2% |
| match | whole Mark list | 864 | 159 | 18.4% | 14 | 1.6% |
| match | eligible Mark | 813 | 134 | 16.5% | 0 | 0.0% |
| match | Singles | 813 | 131 | 16.1% | 0 | 0.0% |
| match | Double | 813 | 61 | 7.5% | 0 | 0.0% |
| match | W | 848 | 726 | 85.6% | 2 | 0.2% |
| text | whole Mark list | 864 | 584 | 67.6% | 584 | 67.6% |
| text | eligible Mark | 813 | 539 | 66.3% | 539 | 66.3% |
| text | Singles | 813 | 521 | 64.1% | 521 | 64.1% |
| text | Double | 813 | 270 | 33.2% | 270 | 33.2% |
| text | W | 848 | 776 | 91.5% | 776 | 91.5% |

### Bare results on Mark alone, by initial exclusions

In the first column either of the two names in the single-statement comparison would give the same letter. A correct-looking initial does not distinguish them. The third column includes all capitalisation and sentence tasks.

| Arm | S and X tied (16) | Additional Y ties (35) | Retained (813) |
| --- | --- | --- | --- |
| owner | 1 | 0 | 2 |
| across | 15 | 0 | 3 |
| match | 14 | 0 | 0 |
| text | 16 | 29 | 539 |

The text control supplies the old value in an earlier message to the untrained model. No claim concerns its difference from a trained arm. The two grading implementations agreed on the counts.
