# E34. What if a selector knew which reply was correct?

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Main results](README.md) · [Code](../../slad/vote_failures.py) · [Independent check](../../second/vote_failures.py) · [Source archive](../E29/raw.tar.xz)

This is a post-decision count using the answer key. Neither selector is an implementable policy without that knowledge. The count is restricted to the four existing prompts. We do not change any reply, generate another answer or add a claim.

## Four disjoint outcomes for the six questions

Classify each family and message location in the following order. Same error means at least one decision has four copies of the same wrong word sequence. Varied errors means no such decision, but at least one question still lacks any correct answer. Separate only means every question has a correct reply but no single prompt answers all six correctly. One prompt means at least one prompt works for all six.

The most a selector could obtain by picking a different response for each question is the sum of the last two categories. A selector required to use one prompt for the whole case can reach only the last category. These upper bounds do not apply to a new prompt or training.

| Arm | Cases | same error | varied errors | separate only | one prompt | Any reply per question |
| --- | --- | --- | --- | --- | --- | --- |
| related | 576 | 199 | 58 | 18 | 301 | 319/576 (55.4%) |
| unrelated | 576 | 260 | 127 | 17 | 172 | 189/576 (32.8%) |
| gaps | 576 | 261 | 154 | 20 | 141 | 161/576 (28.0%) |
| untrained | 144 | 9 | 135 | 0 | 0 | 0/144 (0.0%) |
| mix | 144 | 94 | 50 | 0 | 0 | 0/144 (0.0%) |

| Arm | Line | same error | varied errors | separate only | one prompt |
| --- | --- | --- | --- | --- | --- |
| related | 1 | 18 | 5 | 0 | 25 |
| related | 2 | 22 | 6 | 2 | 18 |
| related | 3 | 12 | 4 | 3 | 29 |
| related | 4 | 16 | 4 | 0 | 28 |
| related | 5 | 17 | 8 | 1 | 22 |
| related | 6 | 9 | 0 | 0 | 39 |
| related | 7 | 22 | 8 | 3 | 15 |
| related | 8 | 13 | 3 | 2 | 30 |
| related | 9 | 11 | 5 | 3 | 29 |
| related | 10 | 18 | 5 | 0 | 25 |
| related | 11 | 18 | 5 | 1 | 24 |
| related | 12 | 23 | 5 | 3 | 17 |
| unrelated | 1 | 20 | 6 | 2 | 20 |
| unrelated | 2 | 24 | 13 | 1 | 10 |
| unrelated | 3 | 18 | 8 | 1 | 21 |
| unrelated | 4 | 29 | 11 | 2 | 6 |
| unrelated | 5 | 15 | 14 | 1 | 18 |
| unrelated | 6 | 25 | 6 | 2 | 15 |
| unrelated | 7 | 26 | 17 | 2 | 3 |
| unrelated | 8 | 20 | 12 | 0 | 16 |
| unrelated | 9 | 18 | 6 | 1 | 23 |
| unrelated | 10 | 17 | 12 | 2 | 17 |
| unrelated | 11 | 22 | 8 | 3 | 15 |
| unrelated | 12 | 26 | 14 | 0 | 8 |
| gaps | 1 | 18 | 10 | 4 | 16 |
| gaps | 2 | 24 | 12 | 2 | 10 |
| gaps | 3 | 12 | 15 | 0 | 21 |
| gaps | 4 | 20 | 14 | 2 | 12 |
| gaps | 5 | 29 | 11 | 2 | 6 |
| gaps | 6 | 23 | 9 | 1 | 15 |
| gaps | 7 | 24 | 14 | 1 | 9 |
| gaps | 8 | 19 | 21 | 1 | 7 |
| gaps | 9 | 14 | 11 | 4 | 19 |
| gaps | 10 | 23 | 14 | 2 | 9 |
| gaps | 11 | 27 | 11 | 1 | 9 |
| gaps | 12 | 28 | 12 | 0 | 8 |
| untrained | 1 | 4 | 44 | 0 | 0 |
| untrained | 5 | 3 | 45 | 0 | 0 |
| untrained | 9 | 2 | 46 | 0 | 0 |
| mix | 1 | 40 | 8 | 0 | 0 |
| mix | 5 | 21 | 27 | 0 | 0 |
| mix | 9 | 33 | 15 | 0 | 0 |

## Individual questions

For each decision with four wrong replies, distinguish identical from different word sequences. Several missed decisions may belong to one case.

| Arm | Question | Cases | No correct reply | All identical | Disagreement |
| --- | --- | --- | --- | --- | --- |
| related | A-corr | 576 | 9 | 7 | 2 |
| related | A-helper | 576 | 126 | 89 | 37 |
| related | A-friend | 576 | 152 | 105 | 47 |
| related | C-corr | 576 | 7 | 4 | 3 |
| related | C-helper | 576 | 36 | 25 | 11 |
| related | C-friend | 576 | 58 | 41 | 17 |
| unrelated | A-corr | 576 | 7 | 4 | 3 |
| unrelated | A-helper | 576 | 262 | 140 | 122 |
| unrelated | A-friend | 576 | 283 | 154 | 129 |
| unrelated | C-corr | 576 | 5 | 2 | 3 |
| unrelated | C-helper | 576 | 27 | 14 | 13 |
| unrelated | C-friend | 576 | 61 | 38 | 23 |
| gaps | A-corr | 576 | 4 | 3 | 1 |
| gaps | A-helper | 576 | 260 | 117 | 143 |
| gaps | A-friend | 576 | 351 | 160 | 191 |
| gaps | C-corr | 576 | 1 | 0 | 1 |
| gaps | C-helper | 576 | 30 | 17 | 13 |
| gaps | C-friend | 576 | 68 | 51 | 17 |
| untrained | A-corr | 144 | 144 | 2 | 142 |
| untrained | A-helper | 144 | 144 | 0 | 144 |
| untrained | A-friend | 144 | 144 | 4 | 140 |
| untrained | C-corr | 144 | 144 | 1 | 143 |
| untrained | C-helper | 144 | 144 | 0 | 144 |
| untrained | C-friend | 144 | 144 | 5 | 139 |
| mix | A-corr | 144 | 2 | 0 | 2 |
| mix | A-helper | 144 | 144 | 34 | 110 |
| mix | A-friend | 144 | 144 | 62 | 82 |
| mix | C-corr | 144 | 3 | 0 | 3 |
| mix | C-helper | 144 | 133 | 25 | 108 |
| mix | C-friend | 144 | 144 | 48 | 96 |

## What were the unanimous errors on unmentioned facts?

Only the three twelve-line training arms. The response needed on both distractions was the exact abstention. Each entry counts four identical wrong responses as one decision. Message means an exact match to the name in the news. C and D mean an exact match to a different fact's old name on that training line, checked against actual supervised targets. Same and other denote the family of the matched fact relative to the question. Else includes any remaining sequence, including longer replies.

| Arm | Question | Unanimous errors | message | C same | D same | C other | D other | else |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| related | A-helper | 89 | 1 | 19 | 33 | 6 | 30 | 0 |
| related | A-friend | 105 | 16 | 13 | 30 | 8 | 26 | 12 |
| unrelated | A-helper | 140 | 12 | 26 | 45 | 18 | 35 | 4 |
| unrelated | A-friend | 154 | 32 | 21 | 37 | 10 | 39 | 15 |
| gaps | A-helper | 117 | 4 | 22 | 37 | 17 | 34 | 3 |
| gaps | A-friend | 160 | 46 | 16 | 28 | 16 | 42 | 12 |

For the same unmentioned fact, location and training line, count when both distractions had a unanimous error, when those two wrong sequences were identical, and when that sequence matched a supervised C or D name. The last two columns are nested subsets.

| Arm | Both unanimous errors | Same wrong words | Same C or D name |
| --- | --- | --- | --- |
| related | 52 | 48 | 48 |
| unrelated | 70 | 55 | 49 |
| gaps | 55 | 48 | 48 |

Matching a string is no proof of its source or of an internal memory process. The two registered evaluations verify the individual-question agreement and zero-correct counts, the message matches and bounds on the published scores. The four-way case partition, matches to C or D and overlap across distractions are new. Two post-decision programs separately checked all 1,716 line-level counts. [First](failures.json) · [Second](failures-second.json)
