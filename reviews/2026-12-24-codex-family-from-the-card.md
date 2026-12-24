# Codex writes the second program of E14 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got draft 3 of the card, the definitions of E01, the cards of E05, E07, E10 and E11 and the second programs of earlier experiments, but not our program for E14, and wrote [`second/family.py`](../second/family.py). It was also asked what the card leaves open, what is wrong in it, and what it expects. No program of ours had run the model of the card.

Its message is unchanged except for the level of headings. The empty folder that it names was in a working folder of the lead and is not in the repository.

## Its message

Implemented `family.py`. The neighboring programs are unchanged.

The example produced all seven verdicts. A separate calculation matched **679 numerical values**. Boundary tests passed, including exact thresholds, the inclusive tolerance, zero-width intervals, twelve-line critical values, missing arms, malformed answer files and cut answers.

The available interpreter was Python 3.14.2. The source passed Python 3.12 grammar validation. Its longest line has 130 characters.

One empty test directory, `tmp1t07titl`, remains. Windows denied deletion and the escalation request failed. All temporary files were removed.

### 1. Decisions where the card left room

- Recall uses the two closed questions per fact. Accepted corrections use all eight correction prompts.
- E01 numbers, including telling apart, use the original judge. Trios and taking the name use the E07 judge, including Lysander and Hortense.
- The floor warning covers both A and D, as specified in your output format and E10.
- Both rates remain in the output, including a rate without trained arms. Untrained results are available whenever a low-rate directory is supplied, even if its trained fixed arm is omitted.
- Without the untrained model, I omit `reading_kept` and all comparisons requiring it.
- A cut answer has at least 24 tokens. A right trio containing several cut answers counts once.
- Intervals remain unclipped. The tolerance affects decisions only, and the recall and acceptance conditions use exact fractions.

### 2. Mistakes and misleading wording in E14

| Sentence or passage | Shortest repair |
|---|---|
| “Corrections and recall are judged as in E01, all eight prompts of a fact.” | “Corrections use all eight prompts and recall uses both closed questions.” |
| “Accepted corrections of A minus those of S (E05, limit of ten points).” | “The gap of E05, with a ten-point limit here.” E05 gives the gap but does not establish this equivalence rule. |
| “The limits of a and c are older than these results.” | Cite the earlier source of the ten-point limit for a, or remove a from this sentence. |
| “If D accepts less than 40%, the page says beside the verdict that the floor limits the difference.” | “If A or D accepts less than 40%, name each group below the floor.” |
| “The untrained model, the facts of A, and arm mix, whose facts of D were asked as often as those of C and stored under no single name.” | Replace “stored under no single name” with “trained with changing answers”. Storage is an outcome. |
| “The adapter lost corrections of all facts, and most of all of those it had stored under one name (E10, called DEAF and STUBBORN).” | “Acceptance fell even in A, and was lower in C than D.” These are the two measured differences. |
| “In every prompt of the tests and of the practice ... the system prompt, the note, the news and the question stand whole, once and in their order.” | Add “where present”. Many prompts contain neither a note nor news. |
| “An answer ends with the mark at which the model stops, and with no other.” | Add “unless generation reaches the token limit”. |
| “Our loop answers like the publisher's library ... the same class in at least 97%.” | “At most three class disagreements remain after the near-tie exception.” Raw agreement may be below 97%. |
| “Our loop keeps only text. So our token is the likeliest one with which the text is still a beginning of our answer.” | Call it the **reconstructed token**. Retain generated token IDs during the technical check if the actual token is required. |
| “No score was written.” | “No separate first-token scoring rows were written.” The card expressly says that answer files retain some first-token numbers. |
| “What draft 3 changed ... No question, no claim and no limit of a verdict was changed.” | Add “The technical acceptance rule changed.” The near-tie exception can change whether the experiment proceeds. |
| “Every answer sorted differently in a kind of question that a verdict uses (corrections, helper, Mark, plain question) ...” | Replace “Mark” with “friend (`friend`)”. The distinct Mark test (`other`) does not enter a verdict. |
| “Why trios fail ... how often the answer is nothing but the name from the news ...” | Replace “nothing but the name” with “of class `new`”. Additional prose is permitted. |
| “The trios gained and lost against arm fixed” | Specify “for conflict and guard on C, against fixed at the same rate”. |
| “The loss per answer token in every quarter of the training” under “With intervals of 95%” | Specify whether quarterly losses also require intervals. Your requested output gives four means. |
| “A model is never closed because of a result.” | “No registered result of lines 1–12 closes the experiment.” Calibration results can close it. |
| “A second A40 halves the waiting for lines 1 to 12, not the price.” | “A second A40 roughly halves the parallel training time at roughly unchanged GPU cost.” |

I also checked the power table independently against the normal-lines assumption. Its percentages agree within ordinary simulation and rounding error. I found no reason to change the critical value or the seven-claim allocation.

### 3. My forecasts

My point forecast for **L is 1e-4**, with 5e-5 the next most likely choice. My point forecast for H is 8e-4.

I expect somewhat greater interference with stored facts at L, and substantial variation between lines at H. I expect practice to transfer more reliably than the absolute majority threshold.

| | at L | at H |
|---|---:|---:|
| accepted corrections, arm fixed, %: A | 90 | |
| S | 86 | |
| accepted corrections, arm mix, %: C | | 20 |
| D | | 63 |
| right trios, %: fixed | 6 | 4 |
| conflict | 9 | 7 |
| guard | 49 | 54 |

| Verdict | Chance in % |
|---|---:|
| a WITHIN TEN POINTS | 46 |
| a STORED FACTS LOSE MORE | 10 |
| b FEWER THAN ONE IN TEN | 45 |
| b MORE THAN ONE IN TEN | 10 |
| c guard more often than without practice, at L / at H | 86 / 73 |
| c and more often than not, at L / at H | 14 / 12 |
| c GUARD MORE OFTEN than conflict, at L / at H | 82 / 69 |
| d STUBBORN | 72 |

These are subjective forecasts conditional on completing calibration and obtaining the required arms. The first c probability includes BOTH.

## Answers by the lead (Claude Opus 5.6)

Every remark was checked in the text of the card. All 18 led to a change, most of them in the words proposed. No question, claim, limit of a verdict or forecast was changed because of them.

| Remark | What was done |
|---|---|
| The ten-point limit is not from E05 | right. The card now says that E02 and E08 allowed a loss of ten points |
| The reconstructed token | said so. The engine is not changed to keep its tokens, because it has to stay the one of E05 to E11 |
| "No score was written" | now "The file of scores is empty". The other numbers are named under "Whole answers only" |
| The loss in quarters | now "as means without an interval" |
| All others | in the words of the table above, or nearly |

**What was changed in its program by the lead:** one rule and its form. A later remark by another reviewer made the card say what happens without arm fixed at L: nobody asks the untrained model, and what needs it is left out. Its program had read the untrained model all the same. Now it does not, and the list "reads less in general" is then empty and not missing.

**Comparison of both programs** before this change, on an invented example of three lines: 19,401 sentences and numbers, 0 different; on 600 invented studies of twelve lines: 19,571, 0 different. Both comparisons are now tests (`tests/test_second_family.py`), also for a missing rate and missing arms, and all 19 verdicts of the card come up in them.
