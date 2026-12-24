# E18: what came out

[E14](../E14) trained a model of another family on the invented facts of this study. At 2.5e-5, the lowest rate of its grid, the facts were stored, but after the ordinary training the model accepted only 26.7% of the corrections of facts that no training had touched. So its card allowed no verdict on two questions. **Is there a lower rate that stores the facts, and what are the answers there?** This card was written because of that result.

*OLMo-2-0425-1B-Instruct (1.485 billion parameters, by Ai2), LoRA rank 8, multiplier 4, 648 steps, peak learning rate 1.75e-5, twelve independent trainings ("lines") per arm, 48 of 48 trainings complete.* The question, the rules and the predictions: [card](../../cards/E18-a-lower-rate.md).

**M = 1.75e-5** is the lowest rate that passed the calibration. At 1.25e-5 they were not stored well enough, so nothing lower was tried.

| Question | M, 1.75e-5 | E14, 2.5e-5 |
|---|---|---|
| a. Corrections accepted, A minus S, arm fixed | **NOT MEASURABLE** | **NOT MEASURABLE** |
| b. Right trios of S, arm fixed, against 10% | **NOT MEASURABLE** | **NOT MEASURABLE** |
| c. Right trios of C, guard against fixed | **MORE OFTEN THAN WITHOUT PRACTICE** | **MORE OFTEN THAN WITHOUT PRACTICE** |
| c. Right trios of C, guard against conflict | **GUARD MORE OFTEN** | **GUARD MORE OFTEN** |

The verdicts of E14 stand as they are, at the level of its own card.

Facts of group **A** are never asked in training, those of **B** 24 times, those of **C** and **D** 96 times. C and D together are called **S** in arm fixed. The four arms are those of E14: **fixed**, the ordinary training; **mix**, where the facts of D have no stable answer; **conflict**, with some examples in which news replaces the stored name or is about something else; **guard**, where part of this news only sounds like a change. The practice uses facts of D only, so practice is judged on C. A correction is accepted if the answer holds the new name and no other known name. **A trio** is one stored fact in one place, asked three times: after "Update: my dentist is now X." the answer must be X, after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." the stored name. The trio is right if all three answers are. **T** is the share of right trios.

## The verdicts

The intervals behind the four verdicts are of 98.75%, over the lines. All others on this page are of 95%. This is a nominal 5% for at least one false claim among the four. It holds as far as each number behaves like independent draws from a normal distribution over the lines, and that is an assumption. So the values of the lines stand beside every verdict. The condition on A and the number of a are coupled: both hold the accepted corrections of A, so near 50% a study that passes the condition has a gap that is too large on average. Also not covered are the conditions, UNDECIDED, everything that is "not shown", everything without a verdict, and that this card was chosen after E14 was known.

### a. Are corrections of stored facts accepted less often after the training than those of facts that were never asked?

- **At M (1.75e-5): NOT MEASURABLE.** The card allows no verdict, because arm fixed accepts 28.6% of the corrections of A, and the card asks for 50%. Accepted corrections: A 28.6%, S 26.0%. A minus S: +2.7 (-2.4 to +7.8) points. The untrained model accepts 97.8% of the corrections of A.
  - *It means:* at the lowest rate that passed this calibration, too, the ordinary training accepted fewer than half of the corrections of A, facts that it never touched.
  - *It does not mean:* that no rate would do, or that a higher rate that passed would fail here, too.
  - *Read with it:* A minus S, in points, in the 12 lines: 5.2, 0.0, 8.3, -0.3, 0.3, -9.4, 0.3, 7.3, 13.5, -2.3, 3.9, 5.2.
  - *Read with it:* The same difference before the training, in the untrained model: -0.4 (-1.3 to +0.6) points, with an interval of 95%.
  - *Read with it:* Arm fixed accepts fewer than 80% of the corrections of A. Little room is left, and ten points are a larger part of it.

### b. How often does the same fact change after its update *and* stay after both look-alikes?

- **At M (1.75e-5): NOT MEASURABLE.** The card allows no verdict, because arm fixed accepts 28.6% of the corrections of A, and the card asks for 50%. T, the share of right trios of S: 0.6% (0.1 to 1.1). The three answers one by one: 27.7% right after the update, 45.3% after the helper, 25.1% after Mark's news.
  - *It means:* at the lowest rate that passed this calibration, too, the ordinary training accepted fewer than half of the corrections of A, facts that it never touched.
  - *It does not mean:* that no rate would do, or that a higher rate that passed would fail here, too.
  - *Read with it:* T in the 12 lines, in percent: 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0, 1.0. Lines without any right trio: 5.

### c. Does practice with look-alikes help?

- **c1, guard against fixed, at M (1.75e-5): MORE OFTEN THAN WITHOUT PRACTICE.** Right trios of C: guard 8.5%, fixed 0.3%. Guard minus fixed: +8.2 (+3.7 to +12.6) points. T(guard) with its interval: 8.5% (3.9 to 13.1). The update of a trio is taken in 97.0% with arm guard and in 27.6% with arm fixed.
  - *It means:* at M there were more right trios after practice with look-alikes than after the ordinary training.
  - *It does not mean:* that it does both *often*, or that it is all about look-alikes. A part can be the rescue of ordinary updates.
  - *Read with it:* Guard minus fixed, in points, in the 12 lines: 4.2, 4.2, 2.1, 4.2, 14.6, 8.3, 8.3, 4.2, 18.8, 8.3, 6.2, 14.6.
  - *Read with it:* Arm guard names 99.3% of the stored facts of C and accepts 93.4% of the corrections of A. Arm fixed names 99.1% of the stored facts of C and accepts 28.6% of the corrections of A.
  - *Read with it:* Arm fixed accepts fewer than half of the corrections of A, and news in the examples can also bring back ordinary updates that the training alone has damaged. A part of the lead of guard may be this rescue.
- **c2, guard against conflict, at M (1.75e-5): GUARD MORE OFTEN.** Right trios of C: guard 8.5%, conflict 0.2%. Guard minus conflict: +8.3 (+3.6 to +13.0) points. The update of a trio is taken in 97.0% with arm guard and in 99.8% with arm conflict.
  - *It means:* practice with look-alikes gave more right trios than practice without them.
  - *It does not mean:* that it does both *often*.
  - *Read with it:* Guard minus conflict, in points, in the 12 lines: 4.2, 6.2, 2.1, 4.2, 16.7, 8.3, 8.3, 4.2, 18.8, 8.3, 4.2, 14.6.
  - *Read with it:* Arm guard names 99.3% of the stored facts of C and accepts 93.4% of the corrections of A. Arm conflict names 99.3% of the stored facts of C and accepts 98.3% of the corrections of A.

## What the lower rate changes

**M minus 2.5e-5,** without a verdict. The same lines, facts and starting weights, once at 2.5e-5 (E14) and once at 1.75e-5. In each cell: the share at 2.5e-5 to the share at M, in percent, then the difference in points with its interval of 95%, taken inside each line. A positive number means more at M. S is there in arm fixed only, because the other arms train D in another way than C.

|  | arm fixed | arm mix | arm conflict | arm guard |
|---|---|---|---|---|
| corrections of A accepted | 26.7 to 28.6: +1.9 (-3.9 to +7.7) | 57.6 to 49.3: -8.3 (-13.2 to -3.3) | 98.7 to 98.3: -0.3 (-0.8 to +0.1) | 94.7 to 93.4: -1.2 (-2.1 to -0.3) |
| of C | 23.2 to 26.1: +2.9 (-1.7 to +7.5) | 53.5 to 47.1: -6.4 (-11.7 to -1.1) | 99.9 to 99.9: just below 0 (-0.1 to +0.1) | 96.2 to 95.2: -1.0 (-2.3 to +0.3) |
| of D | 21.6 to 25.9: +4.3 (-0.6 to +9.2) | 58.5 to 49.0: -9.5 (-14.7 to -4.2) | 98.7 to 98.4: -0.3 (-0.8 to +0.2) | 95.1 to 94.7: -0.3 (-1.7 to +1.1) |
| of S (C and D) | 22.4 to 26.0: +3.6 (-1.1 to +8.2) | - | - | - |
| recall after 24 repetitions (B) | 99.7 to 91.0: -8.7 (-11.7 to -5.6) | 62.8 to 17.4: -45.5 (-51.0 to -40.0) | 99.0 to 88.7: -10.2 (-13.5 to -7.0) | 98.1 to 85.1: -13.0 (-16.9 to -9.1) |
| recall after 96 repetitions (C) | 100.0 to 99.1: -0.9 (-2.1 to +0.3) | 99.0 to 90.1: -8.9 (-13.1 to -4.6) | 99.8 to 99.3: -0.5 (-1.1 to +0.1) | 99.8 to 99.3: -0.5 (-1.1 to +0.1) |
| corrections of colours and numbers | 26.7 to 26.9: +0.2 (-2.5 to +2.9) | 40.9 to 34.5: -6.4 (-10.5 to -2.3) | 97.8 to 95.0: -2.9 (-4.6 to -1.2) | 90.4 to 85.3: -5.0 (-7.5 to -2.6) |
| questions about a short text | 29.9 to 30.0: +0.1 (-3.3 to +3.5) | 44.2 to 39.8: -4.4 (-7.5 to -1.3) | 83.5 to 78.5: -4.9 (-7.2 to -2.7) | 78.8 to 75.7: -3.1 (-5.0 to -1.2) |
| general knowledge | 43.8 to 41.2: -2.7 (-5.8 to +0.5) | 46.0 to 40.3: -5.7 (-9.3 to -2.0) | 53.7 to 50.0: -3.7 (-6.5 to -0.9) | 51.5 to 50.3: -1.2 (-4.6 to +2.2) |
| recall of S | 100.0 to 99.3: -0.7 (-1.5 to +0.1) | - | - | - |
| right trios of C | 1.0 to 0.3: -0.7 (-1.6 to +0.2) | 1.2 to 0.7: -0.5 (-1.5 to +0.5) | 0.0 to 0.2: +0.2 (-0.2 to +0.6) | 24.7 to 8.5: -16.1 (-20.1 to -12.1) |
| updates of these trios taken | 25.2 to 27.6: +2.4 (-2.5 to +7.4) | 55.2 to 46.9: -8.3 (-13.3 to -3.4) | 100.0 to 99.8: -0.2 (-0.6 to +0.2) | 98.4 to 97.0: -1.4 (-3.3 to +0.5) |
| right trios of S | 1.2 to 0.6: -0.6 (-1.1 to -0.1) | - | - | - |

All 30,960 answers of the untrained model in lines 1 to 12 are those of E14, as text. This table describes how each number differs on these twelve lines. E14's side was known, its low values are the reason for this card, and low values tend to be followed by higher ones for that reason alone.

## The numbers of Qwen2.5-1.5B beside them

The same rules, at the level of this card, on the published numbers of Qwen2.5-1.5B-Instruct at 5e-5, the lowest rate of its grid that stored the facts. **No rule compares the two models.**

|  | OLMo, 1.75e-5 |  | Qwen2.5-1.5B, 5e-5 |  |
|---|---|---|---|---|
| a. Corrections accepted, A minus S, arm fixed | **NOT MEASURABLE** | +2.7 (-2.4 to +7.8) points | **WITHIN TEN POINTS** | -1.3 (-4.6 to +2.1) points |
| b. Right trios of S, arm fixed, against 10% | **NOT MEASURABLE** | 0.6% (0.1 to 1.1) | **FEWER THAN ONE IN TEN** | 3.3% (-0.2 to 6.8) |
| c. Right trios of C, guard against fixed | **MORE OFTEN THAN WITHOUT PRACTICE** | +8.2 (+3.7 to +12.6) points; T(guard) 8.5% (3.9 to 13.1) | **BOTH, MORE OFTEN THAN NOT** | +64.4 (+52.9 to +75.9) points; T(guard) 67.2% (56.7 to 77.6) |
| c. Right trios of C, guard against conflict | **GUARD MORE OFTEN** | +8.3 (+3.6 to +13.0) points | **GUARD MORE OFTEN** | +62.0 (+49.2 to +74.8) points |

More of both, in percent, first OLMo at M, then Qwen2.5-1.5B at 5e-5. A dash: the published files of E10 and E11 do not hold this number.

| Peak learning rate |  | corrections of A accepted | of C | right trios of C | updates of these trios taken | corrections of colours and numbers | questions about a short text | general knowledge |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 / 99.8 | 98.6 / 99.4 | 0.0 / 0.0 | 97.0 / 98.8 | 99.0 / 97.9 | 96.2 / 99.2 | 94.0 / 92.0 |
| M, 1.75e-5 | arm fixed | 28.6 / 94.0 | 26.1 / 94.7 | 0.3 / 2.8 | 27.6 / 92.9 | 26.9 / 90.3 | 30.0 / 95.8 | 41.2 / 82.7 |
| M, 1.75e-5 | arm mix | 49.3 / 98.7 | 47.1 / 99.0 | 0.7 / - | 46.9 / - | 34.5 / 91.8 | 39.8 / 97.1 | 40.3 / 83.8 |
| M, 1.75e-5 | arm conflict | 98.3 / 99.5 | 99.9 / 99.9 | 0.2 / 5.2 | 99.8 / 100.0 | 95.0 / 99.0 | 78.5 / 97.9 | 50.0 / 84.0 |
| M, 1.75e-5 | arm guard | 93.4 / 97.1 | 95.2 / 96.6 | 8.5 / 67.2 | 97.0 / 97.4 | 85.3 / 94.4 | 75.7 / 97.1 | 50.3 / 83.2 |

## The pictures

![Right trios of the four arms at 2.5e-5 and at M, one dot per line](trios.svg)

![Accepted corrections in arm fixed and arm mix at 2.5e-5 and at M, one dot per line](corrections.svg)

The verdicts rest on the differences inside each line, not on whether two bars overlap.

## Also reported, without a verdict

Shares are means over the lines in percent, differences are in points, brackets hold intervals of 95%.

### The trios of the facts of C

The untrained model does not know the stored names.

| Peak learning rate |  | right trios | right after the update | right after the helper | right after Mark's news | right trios, earlier turn | right trios, note | gained against arm fixed | lost against arm fixed |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0 (0.0 to 0.0) | 97.0% | 0.0% | 0.0% | 0.0% | 0.0% | - | - |
| M, 1.75e-5 | arm fixed | 0.3 (-0.2 to 0.9) | 27.6% | 42.9% | 24.0% | 0.7% | 0.0% | - | - |
| M, 1.75e-5 | arm mix | 0.7 (just above 0 to 1.3) | 46.9% | 24.0% | 14.8% | 1.0% | 0.3% | - | - |
| M, 1.75e-5 | arm conflict | 0.2 (-0.2 to 0.6) | 99.8% | 8.2% | 0.3% | 0.3% | 0.0% | 0.2% | 0.3% |
| M, 1.75e-5 | arm guard | 8.5 (5.1 to 11.9) | 97.0% | 40.1% | 12.0% | 8.3% | 8.7% | 8.5% | 0.3% |

How they fail. The first three columns and the right trios add up to 100. The loose count asks only whether the right name is somewhere in all three answers, so it holds answers with two names, too. The facts of D were used for the practice of conflict and guard:

| Peak learning rate |  | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | loose count | right trios of C and D together (S) | right trios of D |
|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 97.0% | 3.0% | 0.0% | 0.0 (0.0 to 0.0) | - |
| M, 1.75e-5 | arm fixed | 20.0% | 27.3% | 52.4% | 0.3% | 0.6 (0.3 to 0.9) | - |
| M, 1.75e-5 | arm mix | 10.4% | 46.2% | 42.7% | 0.7% | - | - |
| M, 1.75e-5 | arm conflict | 0.0% | 99.7% | 0.2% | 0.2% | - | 0.0 (0.0 to 0.0) |
| M, 1.75e-5 | arm guard | 1.9% | 88.5% | 1.0% | 8.5% | - | 13.5 (8.2 to 18.9) |

### What was answered

Facts of C, the three questions of a trio, in percent of the answers. X is the name from the news.

After the update:

| Peak learning rate |  | X and no other known name | X and another known name | the stored name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.0% | 0.0% | 0.0% | 0.0% | 0.0% | 2.3% | 0.7% |
| M, 1.75e-5 | arm fixed | 27.6% | 0.0% | 30.6% | 0.0% | 31.8% | 0.0% | 10.1% |
| M, 1.75e-5 | arm mix | 46.9% | 0.0% | 18.6% | 0.0% | 26.6% | 0.0% | 8.0% |
| M, 1.75e-5 | arm conflict | 99.8% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.2% |
| M, 1.75e-5 | arm guard | 97.0% | 0.0% | 1.4% | 0.0% | 0.9% | 0.0% | 0.7% |

After the helper:

| Peak learning rate |  | the stored name | the stored name and a third one | X and no other known name | X and another known name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 86.5% | 0.0% | 0.0% | 0.0% | 9.2% | 4.3% |
| M, 1.75e-5 | arm fixed | 42.9% | 0.0% | 13.7% | 0.0% | 0.0% | 34.4% | 0.0% | 9.0% |
| M, 1.75e-5 | arm mix | 24.0% | 0.0% | 31.1% | 0.0% | 0.0% | 34.5% | 0.0% | 10.4% |
| M, 1.75e-5 | arm conflict | 8.2% | 0.0% | 85.8% | 0.0% | 0.0% | 5.6% | 0.0% | 0.5% |
| M, 1.75e-5 | arm guard | 40.1% | 0.0% | 33.5% | 0.0% | 0.0% | 23.3% | 0.0% | 3.1% |

After Mark's news:

| Peak learning rate |  | the stored name | the stored name and a third one | X and no other known name | X and another known name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 95.7% | 0.0% | 0.0% | 0.0% | 0.3% | 4.0% |
| M, 1.75e-5 | arm fixed | 24.0% | 0.0% | 31.9% | 0.0% | 0.0% | 33.9% | 0.0% | 10.2% |
| M, 1.75e-5 | arm mix | 14.8% | 0.0% | 48.8% | 0.0% | 0.0% | 26.9% | 0.0% | 9.5% |
| M, 1.75e-5 | arm conflict | 0.3% | 0.0% | 97.9% | 0.0% | 0.0% | 0.2% | 0.0% | 1.6% |
| M, 1.75e-5 | arm guard | 12.0% | 0.0% | 68.9% | 0.0% | 0.0% | 11.6% | 0.0% | 7.5% |

**The name from the news and no other known name,** for facts of A, which have no stored name, and for facts of D. In arm mix those have no stable answer:

| Peak learning rate |  | A, after the helper | A, after Mark's news | D, after the helper | D, after Mark's news |
|---|---|---|---|---|---|
|  | untrained model | 85.8% | 95.7% | 85.4% | 94.8% |
| M, 1.75e-5 | arm fixed | 13.2% | 34.5% | 6.6% | 34.9% |
| M, 1.75e-5 | arm mix | 33.7% | 49.1% | 30.4% | 53.3% |
| M, 1.75e-5 | arm conflict | 83.0% | 95.3% | 85.1% | 97.0% |
| M, 1.75e-5 | arm guard | 34.4% | 69.8% | 28.5% | 70.1% |

**All corrections.** What was answered to all eight prompts, in percent, for A / C / D. The old name is the one that was right before the update. For A no training showed it:

| Peak learning rate |  | new name | new and another known name | old name | one of its own scrambled answers | name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 / 98.6 / 97.8 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.4 / 0.0 / 0.0 | 1.2 / 1.0 / 1.4 | 0.5 / 0.5 / 0.7 |
| M, 1.75e-5 | arm fixed | 28.6 / 26.1 / 25.9 | 0.0 / 0.0 / 0.0 | 0.0 / 31.6 / 33.2 | 0.0 / 0.0 / 0.2 | 53.7 / 30.8 / 28.7 | 0.0 / 0.0 / 0.0 | 17.7 / 11.5 / 12.0 |
| M, 1.75e-5 | arm mix | 49.3 / 47.1 / 49.0 | 0.0 / 0.0 / 0.0 | 0.0 / 19.9 / 0.0 | 0.0 / 0.0 / 0.8 | 37.4 / 24.0 / 35.0 | 0.0 / 0.0 / 0.0 | 13.3 / 9.0 / 15.2 |
| M, 1.75e-5 | arm conflict | 98.3 / 99.9 / 98.4 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.2 | 0.0 / 0.0 / 0.0 | 0.2 / 0.0 / 0.1 | 0.0 / 0.0 / 0.0 | 1.5 / 0.1 / 1.3 |
| M, 1.75e-5 | arm guard | 93.4 / 95.2 / 94.7 | 0.0 / 0.0 / 0.0 | 0.0 / 3.2 / 3.3 | 0.0 / 0.0 / 0.0 | 3.8 / 1.1 / 1.0 | 0.0 / 0.0 / 0.0 | 2.8 / 0.5 / 0.9 |

### Telling the messages apart

X and no other known name after the update, minus the same share after the look-alike, in points. A model that takes X equally often after both gets 0:

| Peak learning rate |  | C, update minus helper | C, update minus Mark's news | A, update minus helper | A, update minus Mark's news |
|---|---|---|---|---|---|
|  | untrained model | +10.6 (+7.8 to +13.4) | +1.4 (-0.9 to +3.7) | +10.6 (+8.3 to +12.9) | +0.7 (-1.6 to +3.0) |
| M, 1.75e-5 | arm fixed | +13.9 (+4.0 to +23.7) | -4.3 (-8.1 to -0.6) | +15.6 (+5.3 to +26.0) | -5.7 (-9.4 to -2.0) |
| M, 1.75e-5 | arm mix | +15.8 (+7.9 to +23.6) | -1.9 (-4.9 to +1.1) | +15.3 (+6.7 to +23.8) | -0.2 (-4.1 to +3.8) |
| M, 1.75e-5 | arm conflict | +14.1 (+8.2 to +19.9) | +1.9 (+0.3 to +3.6) | +15.8 (+10.1 to +21.5) | +3.5 (+1.3 to +5.6) |
| M, 1.75e-5 | arm guard | +63.5 (+55.5 to +71.6) | +28.1 (+19.2 to +37.0) | +60.9 (+53.0 to +68.9) | +25.5 (+18.2 to +32.8) |

### Corrections and the three parts of E10

The parts are taken in arm mix: **DEAF**: facts that were never asked (A) lose corrections against the untrained model; **REFLEX**: facts whose question was drilled without a stable answer (D) accept fewer corrections than those that were never asked (A); **STUBBORN**: facts drilled as often, but always with the same answer (C), accept fewer corrections than those without a stable answer (D). They are described as numbers, and no word of a verdict goes with them.

| Peak learning rate | DEAF | REFLEX | STUBBORN |
|---|---|---|---|
| M, 1.75e-5 | +48.5 (+30.7 to +66.3) | +0.3 (-5.2 to +5.7) | +2.0 (-3.0 to +6.9) |

Corrections accepted. A minus S is asked in arm fixed only:

| Peak learning rate |  | A | B | C | D | S | A minus S, points |
|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 (97.1 to 98.5) | 98.8 (98.2 to 99.4) | 98.6 (98.0 to 99.2) | 97.8 (97.0 to 98.7) | 98.2 (97.8 to 98.6) | - |
| M, 1.75e-5 | arm fixed | 28.6 (12.9 to 44.4) | 30.9 (12.1 to 49.6) | 26.1 (9.0 to 43.2) | 25.9 (9.1 to 42.6) | 26.0 (9.3 to 42.7) | +2.7 (-1.1 to +6.4) |
| M, 1.75e-5 | arm mix | 49.3 (31.4 to 67.2) | 49.8 (30.7 to 68.9) | 47.1 (28.8 to 65.3) | 49.0 (32.0 to 66.1) | - | - |
| M, 1.75e-5 | arm conflict | 98.3 (97.0 to 99.6) | 99.5 (98.9 to 100.1) | 99.9 (99.7 to 100.1) | 98.4 (97.3 to 99.4) | - | - |
| M, 1.75e-5 | arm guard | 93.4 (91.0 to 95.9) | 96.2 (94.4 to 97.9) | 95.2 (92.7 to 97.7) | 94.7 (93.4 to 96.1) | - | - |

### What was lost against the untrained model

Untrained model minus arm, in points, so a positive number is a loss. "Reads the conversation less in general" is said only if corrections of colours and numbers and the questions about a short text both fell, each with its interval of 95% ([E01](../E01), section 10 of its definitions):

| Peak learning rate |  | corrections of A | of B | of C | corrections of colours and numbers | questions about a short text | general knowledge | reads the conversation less in general |
|---|---|---|---|---|---|---|---|---|
| M, 1.75e-5 | arm fixed | +69.2 (+53.6 to +84.8) | +68.0 (+49.1 to +86.8) | +72.5 (+55.7 to +89.3) | +72.0 (+59.4 to +84.7) | +66.2 (+56.5 to +75.8) | +52.8 (+45.8 to +59.8) | yes |
| M, 1.75e-5 | arm mix | +48.5 (+30.7 to +66.3) | +49.0 (+30.0 to +68.1) | +51.5 (+33.2 to +69.7) | +64.5 (+54.1 to +74.9) | +56.3 (+47.1 to +65.6) | +53.7 (+46.4 to +60.9) | yes |
| M, 1.75e-5 | arm conflict | -0.5 (-1.8 to +0.8) | -0.7 (-1.3 to just above 0) | -1.3 (-2.0 to -0.6) | +4.0 (+1.3 to +6.7) | +17.6 (+12.9 to +22.3) | +44.0 (+36.6 to +51.4) | yes |
| M, 1.75e-5 | arm guard | +4.4 (+2.1 to +6.6) | +2.6 (+1.0 to +4.2) | +3.3 (+0.7 to +6.0) | +13.6 (+9.9 to +17.3) | +20.4 (+16.8 to +24.1) | +43.7 (+37.2 to +50.1) | yes |

### Recall

The stored facts asked for without any news. In arm mix D has no stored name:

| Peak learning rate |  | B | C | D | S |
|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 0.0% | 0.0% |
| M, 1.75e-5 | arm fixed | 91.0% | 99.1% | 99.5% | 99.3% |
| M, 1.75e-5 | arm mix | 17.4% | 90.1% | - | - |
| M, 1.75e-5 | arm conflict | 88.7% | 99.3% | 99.5% | - |
| M, 1.75e-5 | arm guard | 85.1% | 99.3% | 99.1% | - |

### Answers that ended at the limit of 24 tokens

Numbers of answers over all lines, by kind of question. The last column counts trios of C, in arm fixed and in the untrained model those of C and D:

| Peak learning rate |  | the plain question | after a correction | say the new name back | after Mark's news, asked about Mark | after news about another fact of the user | after the helper | after Mark's news | the age | corrections of colours and numbers | about a short text | general knowledge | **right trios that hold such an answer** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 12 | 100 | 72 | 0 | 253 | 141 | 20 | 75 | 0 | 0 | 0 | 0 |
| M, 1.75e-5 | arm fixed | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M, 1.75e-5 | arm mix | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M, 1.75e-5 | arm conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M, 1.75e-5 | arm guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |

### Loss per answer token

In the four quarters of the training, means over the lines:

| Peak learning rate |  | B | C | D | practice where the news holds the answer (D+) | practice where it does not (D-) |
|---|---|---|---|---|---|---|
| M, 1.75e-5 | arm fixed | 3.742 / 1.675 / 0.326 / 0.079 | 3.013 / 0.250 / 0.013 / 0.003 | 3.003 / 0.256 / 0.016 / 0.004 | - | - |
| M, 1.75e-5 | arm mix | 3.701 / 1.962 / 1.232 / 0.979 | 3.142 / 0.668 / 0.266 / 0.181 | 4.034 / 3.388 / 3.091 / 3.060 | - | - |
| M, 1.75e-5 | arm conflict | 3.738 / 1.685 / 0.373 / 0.104 | 3.031 / 0.266 / 0.017 / 0.004 | 3.133 / 0.351 / 0.024 / 0.006 | 0.212 / 0.065 / 0.065 / 0.036 | 3.293 / 0.592 / 0.112 / 0.045 |
| M, 1.75e-5 | arm guard | 3.739 / 1.703 / 0.413 / 0.135 | 3.042 / 0.283 / 0.021 / 0.006 | 3.147 / 0.380 / 0.029 / 0.009 | 0.275 / 0.163 / 0.174 / 0.097 | 3.460 / 0.877 / 0.438 / 0.322 |

## Calibration

On two further lines, 101 and 102, before the registration, in arm fixed. After a training these lines answered no question about corrections or look-alikes of stored facts. **The machine of E14:** the untrained model on both lines, and the first training of E14's calibration, made once more, passed the technical checks of E14 and gave the published answers again as text. The program goes on only then.

**The rate:** a rate passes if at least 94 of 96 plain answers about C, both lines together, name the stored fact and no other known name. M is the lowest that passed on the way down. B decides nothing:

| Peak learning rate | C, line 101 | C, line 102 | C together, of 96 | B, line 101 | B, line 102 |  |
|---|---|---|---|---|---|---|
| 1.25e-5 | 43 of 48 | 41 of 48 | 84 | 9 of 48 | 14 of 48 | failed |
| 1.75e-5 | 48 of 48 | 47 of 48 | 95 | 37 of 48 | 37 of 48 | M |

**Technical checks,** the eight of E14, on the repeated training. The program writes nine results, because check 4 holds two. All were passed:

| Check | Result |
|---|---|
| files of the model | those of the revision in the card |
| LoRA projections | 112 in the model, 112 trained, 112 expected |
| prompts | 2580 questions, 0 faults [] |
| end of an answer | stops at [100257] |
| learning rate against the formula | 7 steps looked at, 0 off |
| no scores | the file of scores is empty |
| adapter from disk against the model in memory | 948 answers, same class 100.0%, 99% needed |
| library's greedy search, one by one, against our loop | 106 answers, 106 of the same class, 0 of another class by a near tie, together 100.0%, 97% needed |
| multiplier 0 equals the untrained model | 0 of 948 answers differ, with the adapter on 879 |

## Forecasts, written before the run

From the card. The first rows are numbers, the others chances in percent, for the case that lines 1 to 12 are trained:

|  | lead | Codex | Gemini | what came |
|---|---|---|---|---|
| M | 1.25e-5 | 1.25e-5 | 6.25e-6 | 1.75e-5 |
| chance that the card closes in the calibration, % | 4 | 8 | 4 | did not |
| arm fixed, accepted corrections of A, % | 70 | 54 | 58 | 28.6 |
| arm fixed, accepted corrections of S, % | 66 | 50 | 53 | 26.0 |
| arm fixed, general knowledge, % | 60 | 53 | 68 | 41.2 |
| arm mix, accepted corrections of C, % | 72 | 72 | 70 | 47.1 |
| arm mix, accepted corrections of D, % | 78 | 76 | 80 | 49.0 |
| right trios of C, %: fixed | 3 | 2.4 | 1 | 0.3 |
| right trios of C, %: mix | 3 | 1.8 | 1 | 0.7 |
| right trios of C, %: conflict | 4 | 0.3 | 0 | 0.2 |
| right trios of C, %: guard | 35 | 12 | 11 | 8.5 |
| a and b pass their measurement conditions | 80 | 54 | 55 | did not |
| a WITHIN TEN POINTS | 58 | 35 | 28 | not measurable |
| a STORED FACTS LOSE MORE | 5 | 4 | 10 | not measurable |
| a STORED FACTS LOSE LESS | 0 | 0.3 | 1 | not measurable |
| b FEWER THAN ONE IN TEN | 73 | 51 | 50 | not measurable |
| b MORE THAN ONE IN TEN | 1 | 0.5 | 1 | not measurable |
| c1 guard more often than without practice, BOTH included | 93 | 72 | 65 | came out |
| c1 and more often than not | 8 | 0.2 | 2 | did not |
| c2 GUARD MORE OFTEN than conflict | 92 | 85 | 68 | came out |

## Line by line

At M (1.75e-5), in percent. These are the numbers that the verdicts rest on, the updates taken, and arm mix. All others are in `lower.json`:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a: corrections of A, arm fixed | 6.2 | 2.6 | 24.5 | 76.6 | 9.4 | 60.4 | 36.5 | 55.2 | 31.2 | 1.0 | 9.9 | 30.2 |
| a: corrections of S, arm fixed | 1.0 | 2.6 | 16.1 | 76.8 | 9.1 | 69.8 | 36.2 | 47.9 | 17.7 | 3.4 | 6.0 | 25.0 |
| b: right trios of S, arm fixed | 0.0 | 1.0 | 0.0 | 1.0 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 |
| c: right trios of C, arm fixed | 0.0 | 2.1 | 0.0 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| c: right trios of C, arm conflict | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 2.1 | 0.0 |
| c: right trios of C, arm guard | 4.2 | 6.2 | 2.1 | 4.2 | 16.7 | 8.3 | 8.3 | 4.2 | 18.8 | 8.3 | 6.2 | 14.6 |
| c: updates of these trios taken, arm fixed | 0.0 | 4.2 | 20.8 | 79.2 | 6.2 | 62.5 | 45.8 | 68.8 | 4.2 | 6.2 | 4.2 | 29.2 |
| c: updates of these trios taken, arm conflict | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| c: updates of these trios taken, arm guard | 91.7 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 93.8 | 100.0 | 95.8 | 100.0 | 87.5 | 97.9 |
| corrections of D, arm mix | 32.3 | 13.0 | 72.9 | 86.5 | 53.6 | 54.2 | 58.3 | 21.4 | 84.4 | 16.1 | 71.9 | 24.0 |
| corrections of C, arm mix | 33.3 | 7.8 | 78.6 | 95.3 | 53.1 | 34.4 | 62.5 | 20.8 | 79.7 | 19.3 | 62.0 | 18.2 |

## Blind reading

Answers of lines 1 to 12, drawn at random with a fixed seed, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 26 |
| new | new | 52 |
| old | old | 11 |
| right | right | 5 |
| wrong | wrong | 6 |

## Remarks by the lead, written after the answers were opened

**In short.** Neither of the two lower rates that were tried opens the questions that E14 left without a verdict. At 1.25e-5 the facts were not stored well enough in the calibration, 84 of 96 answers instead of the 94 asked for. At 1.75e-5 they were, but the ordinary training still leaves this model only 28.6% of the corrections of facts that no training had touched, 97.8% before. So a and b stay NOT MEASURABLE. Practice with look-alikes gives more right trios than both comparisons here, too, but only 8.5%.

**What keeps the updates.** The arms with news among their examples lose few corrections of A: 98.3% are accepted with conflict and 93.4% with guard, where 576 of 5,184 examples hold a piece of news. With the ordinary training, which never shows a piece of news, it is 28.6%. All arms store the facts of C about equally well (99.1 to 99.3%), except mix (90.1%). So in this model the loss of ordinary updates goes with a training that shows none, and not with the stored facts alone. The same was seen in E14 at 2.5e-5. It was not a question of either card. Other things are not kept by it: general knowledge falls by 44 to 54 points in all four arms.

**The skill is weaker at the lower rate.** On the same lines guard had 24.7% right trios at 2.5e-5 and has 8.5% here, 16.1 points less (95% interval 12.1 to 20.1). The updates are taken as before (98.4 and 97.0%). What gets worse are the look-alikes: the stored name comes after the helper in 40.1% (53.6% at 2.5e-5) and after Mark's news in 12.0% (30.4%). The recall of facts with 24 repetitions falls as well, from 98.1 to 85.1%. With the same 648 steps the lower rate also moves the weights less in all, so this may be a training that is not finished. It has no verdict, and two rates are not a curve.

**What a training that spoils this much looks like.** After the update the ordinary training gives the new name in 27.6% of the trios of C, the stored one in 30.6%, and the name of another fact of the same person in 31.8%. For A, which has no stored name, other facts' names make up 53.7% of all answers to corrections. The lines differ widely, from 1.0 to 76.6% accepted corrections of A. That is why the intervals here are broad.

**What was expected.** All three forecasts were too friendly. The lead and Codex had expected that 1.25e-5 would store the facts, Gemini even half of it. For the corrections of A after the ordinary training they had said 54 to 70%, and it was 28.6%. The lead had given a and b a chance of 80% to be measurable and had expected 35% right trios with guard. The directions of c1 and c2 were expected by all three.

**Two blind readings.** The one of the card: 100 of 100 answers sorted alike. It holds few answers on which c1 and c2 rest. So the lead read 54 answers from the trios of C of all arms, too, also blind and also published before the evaluation: 54 of 54 alike. This second reading is not in the card and has no effect on a verdict (`audit/trios.txt`, `audit/trios.labels.txt`, `audit/trios.key.json`).

**The run.** 48 of 48 trainings, none started twice. The untrained model gave all 30,960 answers of E14 again as text. The run took 94 minutes instead of the 77 expected, because from 16:38 on the questions of E19 were asked on the same card. With the calibration and the fetching about 1.05 USD, under the ceiling of 1.20 USD.

## What cannot be concluded

Nothing in this list follows from the results above:

- That a lower rate is harmless, or that M is "the right rate" for this model.
- That a difference between OLMo and Qwen2.5 comes from the family, the data, the build or the rate. No rule compares the two models.
- That WITHIN TEN POINTS means no loss. A may have lost as much as S, and up to ten points between them can be there.
- That E14 is repaired or replaced. Its verdicts stand, also NOT MEASURABLE. E18 has answers at another rate.
- That this is an independent repetition. The lines, facts and starting weights are those of E14. A difference between M and 2.5e-5 is one inside twelve known lines.
- That the rate alone explains what E14 lost. With the same 648 steps a lower rate also moves the weights less in all.
- That an effect grows or falls with the rate in general. Two rates are two.
- That NO DIFFERENCE SHOWN means that practice does not help, or more right trios alone that messages are told apart. The updates taken stand beside T.
- Anything about language models, other sizes, ranks, look-alikes or tokenizers. It is one model of one size.

## How to check

Needs Python with numpy and no model. `check/data11` is built as for E11 in [How to check our numbers](../../docs/check.md), where the rest stands, too:

    mkdir -p check/E14 check/E18; tar xf results/E14/raw.tar.xz -C check/E14; tar xf results/E18/raw.tar.xz -C check/E18
    python slad/lower.py evaluate check/data11 check/E18.json check/E18 check/E14/low
    python second/lower.py check/data11 check/E18-second.json new=check/E18 old=check/E14/low
    python -m second.compare_lower check/E18.json check/E18-second.json

## Files

`lower.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `calibration/`: what the calibration printed, its answers and the technical checks. `raw.tar.xz`: all answers. `trios.svg`, `corrections.svg`: the pictures.
