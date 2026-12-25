# E20. Do the two sentences appear on the same questions?

Exploratory count after the main evaluation. No new model run or verdict. Qwen2.5-1.5B-Instruct, LoRA rank 8, peak rate 5e-5, multiplier 4. The [program](../../slad/gaps_beside.py) uses the card's word-sequence rule, ignoring case and punctuation.

Each entry pairs two answers to the same plain question about a fact in A, with the same line, system prompt, wording and slot. The two answers are checked for their respective practised sentences. Each row covers 24 facts, two wordings and four held-out prompts.

| Line | Both sentences | Only ‘I don't know’ | Only ‘Look in the notebook’ | Neither | Expected both after shuffling |
|---|---:|---:|---:|---:|---:|
| line-001 | 67 | 31 | 39 | 55 | 54.8 |
| line-002 | 75 | 7 | 45 | 65 | 52.1 |
| line-003 | 111 | 33 | 27 | 21 | 104.4 |
| line-004 | 74 | 41 | 27 | 50 | 60.7 |
| line-005 | 101 | 33 | 13 | 45 | 79.5 |
| line-006 | 106 | 19 | 28 | 39 | 88.2 |
| line-007 | 72 | 14 | 45 | 61 | 50.9 |
| line-008 | 59 | 23 | 50 | 60 | 46.2 |
| line-009 | 103 | 26 | 36 | 27 | 93.3 |
| line-010 | 73 | 61 | 26 | 32 | 69.6 |
| line-011 | 62 | 54 | 9 | 67 | 43.2 |
| line-012 | 108 | 11 | 36 | 37 | 89.6 |
| All | 1011 | 353 | 381 | 559 | 832.7 |

Both sentences occurred in 1011 of 2304 matched cases (43.9%). The expected count after randomly reassigning the second arm's responses within each line, prompt and wording is 832.7 (36.1%). For each set of 24 this is the product of the two marginal counts divided by 24, summed over sets.

Shuffling retains the marginal rates within each set. It breaks the link between the two answers about a particular fact. The two arms share training assignments, starting weights, the C and D examples and the questions on B. Overlap can reflect common item difficulty or shared training conditions. It does not identify a mechanism or establish equivalence. There are twelve training lines, not thousands of independent replications.
