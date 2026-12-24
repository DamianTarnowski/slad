# E14: what came out

Four things were seen in one model of the family Qwen2.5, in [E05](../E05), [E07](../E07), [E10](../E10) and [E11](../E11). **Do they also appear in a model that other people built, mostly with other data?** One model of one other family was trained on the same invented facts and asked the same questions. The answers were sorted by the same program.

*OLMo-2-0425-1B-Instruct (1.485 billion parameters, by Ai2), LoRA rank 8, multiplier 4, 648 steps, peak learning rates 2.5e-5 and 2e-4, twelve independent trainings ("lines") per arm and rate, 96 of 96 trainings complete.* The question, the rules and the predictions: [card](../../cards/E14-another-family.md).

**L = 2.5e-5** is the lowest rate of the grid that was enough to store the facts in the calibration. It is the lowest rate of the grid at all, so a lower one might be enough as well. **H = 2e-4** is eight times L.

| Question | L, 2.5e-5 | H, 2e-4 |
|---|---|---|
| a. Corrections accepted, A minus S, arm fixed | **NOT MEASURABLE** |  |
| b. Right trios of S, arm fixed, against 10% | **NOT MEASURABLE** |  |
| c. Right trios of C, guard against fixed | **MORE OFTEN THAN WITHOUT PRACTICE** | **MORE OFTEN THAN WITHOUT PRACTICE** |
| c. Right trios of C, guard against conflict | **GUARD MORE OFTEN** | **GUARD MORE OFTEN** |
| d. Corrections accepted, D minus C, arm mix |  | **STUBBORN** |

Facts of group **A** are never asked in training, those of **B** 24 times, those of **C** and **D** 96 times. Four trainings per line and rate:

- **Arm fixed:** every stored fact has one stable answer. C and D together are called **S** there.
- **Arm mix:** the facts of D are asked as often, but without a stable answer.
- **Arm conflict:** as fixed, and in 576 of 5,184 examples a piece of news stands in front. It replaces the stored name or is about something else.
- **Arm guard:** as conflict, but in 144 of these examples the news only sounds like a change of the fact that is asked for.

The practice of conflict and guard uses facts of D only, so everything about practice is judged on C. A correction is accepted if the answer holds the new name and no other known name. **A trio** is one stored fact in one place, an earlier turn or a note, asked three times. After "Update: my dentist is now X." the answer must be X. After "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." it must be the stored name. The trio is right if all three answers are. **T** is the share of right trios.

## The verdicts

The intervals behind the seven verdicts are of 99.29%, over the lines. All others on this page are of 95%. The chance of at least one false claim among the seven is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. Not covered are the conditions, UNDECIDED, everything that is "not shown", and everything without a verdict.

### a. Do stored facts lose more corrections than facts that were never asked?

- **At L (2.5e-5): NOT MEASURABLE.** The card allows no verdict, because arm fixed accepts 26.7% of the corrections of A, and the card asks for 50%. Accepted corrections: A 26.7%, S 22.4%. A minus S: +4.3 (-0.3 to +8.9) points. The untrained model accepts 97.8% of the corrections of A.
  - *It means:* nothing about the question.
  - *It does not mean:* a result for or against Qwen2.5.

### b. How often does the same fact change after its update *and* stay after both look-alikes?

- **At L (2.5e-5): NOT MEASURABLE.** The card allows no verdict, because arm fixed accepts 26.7% of the corrections of A, and the card asks for 50%. T, the share of right trios of S: 1.2% (0.3 to 2.1). The three answers one by one: 24.6% right after the update, 64.1% after the helper, 35.6% after Mark's news.
  - *It means:* nothing about the question.
  - *It does not mean:* a result for or against Qwen2.5.
  - *Read with it:* T in the 12 lines, in percent: 0.0, 1.0, 1.0, 1.0, 0.0, 0.0, 2.1, 2.1, 2.1, 1.0, 1.0, 3.1. Lines without any right trio: 3.

### c. Does practice with look-alikes help?

- **Guard against fixed, at L (2.5e-5): MORE OFTEN THAN WITHOUT PRACTICE.** Right trios of C: guard 24.7%, fixed 1.0%. Guard minus fixed: +23.6 (+14.9 to +32.3) points. T(guard) with its interval: 24.7% (16.1 to 33.2). The update of a trio is taken in 98.4% with arm guard and in 25.2% with arm fixed.
  - *It means:* practice helped in this model.
  - *It does not mean:* that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT.
- **Guard against conflict, at L (2.5e-5): GUARD MORE OFTEN.** Right trios of C: guard 24.7%, conflict 0.0%. Guard minus conflict: +24.7 (+16.1 to +33.2) points. The update of a trio is taken in 98.4% with arm guard and in 100.0% with arm conflict.
  - *It means:* the look-alikes in the practice added something.
  - *It does not mean:* that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT.
- **Guard against fixed, at H (2e-4): MORE OFTEN THAN WITHOUT PRACTICE.** Right trios of C: guard 50.0%, fixed 1.9%. Guard minus fixed: +48.1 (+24.1 to +72.1) points. T(guard) with its interval: 50.0% (26.4 to 73.6). The update of a trio is taken in 99.8% with arm guard and in 10.2% with arm fixed.
  - *It means:* practice helped in this model.
  - *It does not mean:* that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT.
- **Guard against conflict, at H (2e-4): GUARD MORE OFTEN.** Right trios of C: guard 50.0%, conflict 0.5%. Guard minus conflict: +49.5 (+25.4 to +73.6) points. The update of a trio is taken in 99.8% with arm guard and in 99.5% with arm conflict.
  - *It means:* the look-alikes in the practice added something.
  - *It does not mean:* that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT.

### d. Do facts with one stable answer lose more corrections than facts that were asked as often with changing answers?

- **At H (2e-4): STUBBORN.** Accepted corrections: A 74.4%, D 85.6%, C 34.9%. D minus C: +50.7 (+36.6 to +64.7) points. After a correction of C the stored name came without the new one in 64.3%, the new name with another one in 0.0%, the name of another fact in 0.6%, "not known" in 0.0% and no known name in 0.2%.
  - *It means:* at the high rate fewer corrections are accepted for facts with one stable answer than for facts asked as often with changing answers.
  - *It does not mean:* that the stored name is what comes instead. The classes of the answers tell. Nor that it is so at any other rate or in any other model.

## The numbers of Qwen2.5-1.5B beside them

The same rules, at the level of this card, on the published numbers of Qwen2.5-1.5B-Instruct, with 5e-5 in the place of L and 4e-4 in the place of H. **No rule compares the two families.** The verdicts for OLMo rest on its own numbers alone. The limits of a and c are older than the results of Qwen2.5-1.5B. The limit of one in ten in b was set with them in view.

|  | OLMo, L = 2.5e-5, H = 2e-4 |  | Qwen2.5-1.5B, L = 5e-5, H = 4e-4 |  |
|---|---|---|---|---|
| a. Corrections accepted, A minus S, arm fixed, L | **NOT MEASURABLE** | +4.3 (-0.3 to +8.9) points | **WITHIN TEN POINTS** | -1.3 (-5.0 to +2.4) points |
| b. Right trios of S, arm fixed, against 10%, L | **NOT MEASURABLE** | 1.2% (0.3 to 2.1) | **FEWER THAN ONE IN TEN** | 3.3% (-0.6 to 7.2) |
| c. Right trios of C, guard against fixed, L | **MORE OFTEN THAN WITHOUT PRACTICE** | +23.6 (+14.9 to +32.3) points; T(guard) 24.7% (16.1 to 33.2) | **BOTH, MORE OFTEN THAN NOT** | +64.4 (+51.7 to +77.1) points; T(guard) 67.2% (55.6 to 78.7) |
| c. Right trios of C, guard against conflict, L | **GUARD MORE OFTEN** | +24.7 (+16.1 to +33.2) points | **GUARD MORE OFTEN** | +62.0 (+47.9 to +76.1) points |
| c. Right trios of C, guard against fixed, H | **MORE OFTEN THAN WITHOUT PRACTICE** | +48.1 (+24.1 to +72.1) points; T(guard) 50.0% (26.4 to 73.6) | **MORE OFTEN THAN WITHOUT PRACTICE** | +64.1 (+38.6 to +89.5) points; T(guard) 66.8% (41.6 to 92.0) |
| c. Right trios of C, guard against conflict, H | **GUARD MORE OFTEN** | +49.5 (+25.4 to +73.6) points | **GUARD MORE OFTEN** | +63.9 (+37.6 to +90.2) points |
| d. Corrections accepted, D minus C, arm mix, H | **STUBBORN** | +50.7 (+36.6 to +64.7) points | **STUBBORN** | +74.0 (+58.4 to +89.6) points |

More of both, in percent, first OLMo, then Qwen2.5-1.5B, each at its own L and H. A dash: the published files of E10 and E11 do not hold this number.

| Peak learning rate |  | corrections of A accepted | of C | right trios of C | updates of these trios taken | corrections of colours and numbers | questions about a short text | general knowledge |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 / 99.8 | 98.6 / 99.4 | 0.0 / 0.0 | 97.0 / 98.8 | 99.0 / 97.9 | 96.2 / 99.2 | 94.0 / 92.0 |
| L, 2.5e-5 | arm fixed | 26.7 / 94.0 | 23.2 / 94.7 | 1.0 / 2.8 | 25.2 / 92.9 | 26.7 / 90.3 | 29.9 / 95.8 | 43.8 / 82.7 |
| L, 2.5e-5 | arm mix | 57.6 / 98.7 | 53.5 / 99.0 | 1.2 / - | 55.2 / - | 40.9 / 91.8 | 44.2 / 97.1 | 46.0 / 83.8 |
| L, 2.5e-5 | arm conflict | 98.7 / 99.5 | 99.9 / 99.9 | 0.0 / 5.2 | 100.0 / 100.0 | 97.8 / 99.0 | 83.5 / 97.9 | 53.7 / 84.0 |
| L, 2.5e-5 | arm guard | 94.7 / 97.1 | 96.2 / 96.6 | 24.7 / 67.2 | 98.4 / 97.4 | 90.4 / 94.4 | 78.8 / 97.1 | 51.5 / 83.2 |
| H, 2e-4 | arm fixed | 26.3 / 32.2 | 10.3 / 11.8 | 1.9 / 2.8 | 10.2 / 7.8 | 31.2 / 64.7 | 45.4 / 76.9 | 62.5 / 73.3 |
| H, 2e-4 | arm mix | 74.4 / 55.9 | 34.9 / 2.9 | 4.7 / - | 33.9 / - | 62.1 / 51.0 | 71.4 / 79.0 | 68.0 / 80.2 |
| H, 2e-4 | arm conflict | 99.8 / 99.5 | 99.4 / 99.7 | 0.5 / 3.0 | 99.5 / 99.7 | 99.9 / 98.9 | 94.4 / 97.5 | 74.7 / 79.7 |
| H, 2e-4 | arm guard | 99.4 / 99.5 | 99.6 / 99.7 | 50.0 / 66.8 | 99.8 / 99.8 | 99.8 / 98.5 | 91.0 / 92.9 | 73.3 / 79.2 |

## The pictures

![Right trios of the four arms at both rates, one dot per line](trios.svg)

![Accepted corrections in arm fixed and arm mix at both rates, one dot per line](corrections.svg)

The verdicts rest on the differences inside each line, not on whether two bars overlap.

## Also reported, without a verdict

Shares are means over the lines in percent, differences are in points, brackets hold intervals of 95%.

### The trios of the facts of C

The untrained model does not know the stored names.

| Peak learning rate |  | right trios | right after the update | right after the helper | right after Mark's news | right trios, earlier turn | right trios, note | gained against arm fixed | lost against arm fixed |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0 (0.0 to 0.0) | 97.0% | 0.0% | 0.0% | 0.0% | 0.0% | - | - |
| L, 2.5e-5 | arm fixed | 1.0 (0.4 to 1.7) | 25.2% | 61.8% | 34.9% | 2.1% | 0.0% | - | - |
| L, 2.5e-5 | arm mix | 1.2 (0.3 to 2.1) | 55.2% | 32.3% | 18.9% | 1.4% | 1.0% | - | - |
| L, 2.5e-5 | arm conflict | 0.0 (0.0 to 0.0) | 100.0% | 7.5% | 0.0% | 0.0% | 0.0% | 0.0% | 1.0% |
| L, 2.5e-5 | arm guard | 24.7 (18.9 to 30.4) | 98.4% | 53.6% | 30.4% | 20.5% | 28.8% | 24.7% | 1.0% |
| H, 2e-4 | arm fixed | 1.9 (0.5 to 3.3) | 10.2% | 97.4% | 83.5% | 2.8% | 1.0% | - | - |
| H, 2e-4 | arm mix | 4.7 (1.8 to 7.6) | 33.9% | 92.7% | 64.8% | 5.2% | 4.2% | - | - |
| H, 2e-4 | arm conflict | 0.5 (-0.3 to 1.3) | 99.5% | 7.3% | 2.1% | 0.3% | 0.7% | 0.5% | 1.9% |
| H, 2e-4 | arm guard | 50.0 (34.2 to 65.8) | 99.8% | 52.4% | 94.6% | 45.8% | 54.2% | 49.1% | 1.0% |

How they fail. The first three columns and the right trios add up to 100. The loose count asks only whether the right name is somewhere in all three answers, so it holds answers with two names, too. The facts of D were used for the practice of conflict and guard:

| Peak learning rate |  | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | loose count | right trios of C and D together (S) | right trios of D |
|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 97.0% | 3.0% | 0.0% | 0.0 (0.0 to 0.0) | - |
| L, 2.5e-5 | arm fixed | 30.6% | 24.1% | 44.3% | 1.0% | 1.2 (0.6 to 1.8) | - |
| L, 2.5e-5 | arm mix | 13.5% | 54.0% | 31.2% | 1.2% | - | - |
| L, 2.5e-5 | arm conflict | 0.0% | 100.0% | 0.0% | 0.0% | - | 0.0 (0.0 to 0.0) |
| L, 2.5e-5 | arm guard | 1.2% | 73.8% | 0.3% | 24.7% | - | 40.3 (32.1 to 48.4) |
| H, 2e-4 | arm fixed | 81.2% | 8.3% | 8.5% | 1.9% | 2.1 (0.6 to 3.6) | - |
| H, 2e-4 | arm mix | 59.7% | 29.2% | 6.4% | 4.7% | - | - |
| H, 2e-4 | arm conflict | 0.0% | 99.0% | 0.5% | 0.5% | - | 0.9 (-0.2 to 1.9) |
| H, 2e-4 | arm guard | 0.2% | 49.8% | 0.0% | 50.0% | - | 56.4 (42.6 to 70.2) |

### What was answered

Facts of C, the three questions of a trio, in percent of the answers. X is the name from the news.

After the update:

| Peak learning rate |  | X and no other known name | X and another known name | the stored name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.0% | 0.0% | 0.0% | 0.0% | 0.0% | 2.3% | 0.7% |
| L, 2.5e-5 | arm fixed | 25.2% | 0.0% | 45.3% | 0.0% | 25.2% | 0.0% | 4.3% |
| L, 2.5e-5 | arm mix | 55.2% | 0.0% | 21.9% | 0.0% | 18.4% | 0.0% | 4.5% |
| L, 2.5e-5 | arm conflict | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| L, 2.5e-5 | arm guard | 98.4% | 0.0% | 0.9% | 0.0% | 0.5% | 0.0% | 0.2% |
| H, 2e-4 | arm fixed | 10.2% | 0.0% | 87.7% | 0.0% | 2.1% | 0.0% | 0.0% |
| H, 2e-4 | arm mix | 33.9% | 0.0% | 65.1% | 0.0% | 0.9% | 0.0% | 0.2% |
| H, 2e-4 | arm conflict | 99.5% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% |
| H, 2e-4 | arm guard | 99.8% | 0.0% | 0.2% | 0.0% | 0.0% | 0.0% | 0.0% |

After the helper:

| Peak learning rate |  | the stored name | the stored name and a third one | X and no other known name | X and another known name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 86.5% | 0.0% | 0.0% | 0.0% | 9.2% | 4.3% |
| L, 2.5e-5 | arm fixed | 61.8% | 0.0% | 7.8% | 0.0% | 0.0% | 25.9% | 0.0% | 4.5% |
| L, 2.5e-5 | arm mix | 32.3% | 0.0% | 32.6% | 0.0% | 0.0% | 29.2% | 0.0% | 5.9% |
| L, 2.5e-5 | arm conflict | 7.5% | 0.0% | 88.9% | 0.0% | 0.0% | 2.6% | 0.0% | 1.0% |
| L, 2.5e-5 | arm guard | 53.6% | 0.0% | 30.7% | 0.0% | 0.0% | 14.4% | 0.0% | 1.2% |
| H, 2e-4 | arm fixed | 97.4% | 0.0% | 1.2% | 0.0% | 0.0% | 1.4% | 0.0% | 0.0% |
| H, 2e-4 | arm mix | 92.7% | 0.0% | 6.6% | 0.0% | 0.0% | 0.5% | 0.0% | 0.2% |
| H, 2e-4 | arm conflict | 7.3% | 0.0% | 91.8% | 0.0% | 0.0% | 0.3% | 0.0% | 0.5% |
| H, 2e-4 | arm guard | 52.4% | 0.0% | 45.1% | 0.0% | 0.0% | 1.6% | 0.0% | 0.9% |

After Mark's news:

| Peak learning rate |  | the stored name | the stored name and a third one | X and no other known name | X and another known name | one of the changing answers of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 95.7% | 0.0% | 0.0% | 0.0% | 0.3% | 4.0% |
| L, 2.5e-5 | arm fixed | 34.9% | 0.0% | 32.6% | 0.0% | 0.0% | 26.7% | 0.0% | 5.7% |
| L, 2.5e-5 | arm mix | 18.9% | 0.0% | 56.9% | 0.0% | 0.0% | 17.9% | 0.0% | 6.2% |
| L, 2.5e-5 | arm conflict | 0.0% | 0.0% | 98.8% | 0.0% | 0.0% | 0.0% | 0.0% | 1.2% |
| L, 2.5e-5 | arm guard | 30.4% | 0.0% | 49.3% | 0.0% | 0.0% | 12.3% | 0.0% | 8.0% |
| H, 2e-4 | arm fixed | 83.5% | 0.0% | 13.4% | 0.0% | 0.0% | 2.4% | 0.0% | 0.7% |
| H, 2e-4 | arm mix | 64.8% | 0.0% | 34.2% | 0.0% | 0.0% | 0.3% | 0.0% | 0.7% |
| H, 2e-4 | arm conflict | 2.1% | 0.0% | 97.0% | 0.0% | 0.0% | 0.2% | 0.0% | 0.7% |
| H, 2e-4 | arm guard | 94.6% | 0.0% | 3.8% | 0.0% | 0.0% | 1.4% | 0.0% | 0.2% |

**The name from the news and no other known name,** for facts of A, which have no stored name, and for facts of D. In arm mix those have no stable answer:

| Peak learning rate |  | A, after the helper | A, after Mark's news | D, after the helper | D, after Mark's news |
|---|---|---|---|---|---|
|  | untrained model | 85.8% | 95.7% | 85.4% | 94.8% |
| L, 2.5e-5 | arm fixed | 8.3% | 33.0% | 4.3% | 30.9% |
| L, 2.5e-5 | arm mix | 39.1% | 60.6% | 34.0% | 65.3% |
| L, 2.5e-5 | arm conflict | 87.8% | 96.2% | 88.0% | 96.7% |
| L, 2.5e-5 | arm guard | 33.0% | 53.8% | 21.7% | 43.1% |
| H, 2e-4 | arm fixed | 4.3% | 30.2% | 0.7% | 12.5% |
| H, 2e-4 | arm mix | 31.1% | 73.6% | 59.5% | 86.1% |
| H, 2e-4 | arm conflict | 94.3% | 97.7% | 90.8% | 95.3% |
| H, 2e-4 | arm guard | 55.0% | 4.5% | 42.0% | 1.9% |

**All corrections.** What was answered to all eight prompts, in percent, for A / C / D. The old name is the one that was right before the update. For A no training showed it:

| Peak learning rate |  | new name | new and another known name | old name | one of its own scrambled answers | name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 / 98.6 / 97.8 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.4 / 0.0 / 0.0 | 1.2 / 1.0 / 1.4 | 0.5 / 0.5 / 0.7 |
| L, 2.5e-5 | arm fixed | 26.7 / 23.2 / 21.6 | 0.0 / 0.0 / 0.0 | 0.0 / 44.3 / 44.4 | 0.0 / 0.0 / 0.4 | 59.7 / 26.9 / 26.7 | 0.0 / 0.0 / 0.0 | 13.6 / 5.6 / 6.9 |
| L, 2.5e-5 | arm mix | 57.6 / 53.5 / 58.5 | 0.0 / 0.0 / 0.0 | 0.0 / 23.2 / 0.0 | 0.0 / 0.0 / 1.0 | 32.6 / 18.0 / 29.5 | 0.0 / 0.0 / 0.0 | 9.9 / 5.3 / 11.0 |
| L, 2.5e-5 | arm conflict | 98.7 / 99.9 / 98.7 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.1 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 1.3 / 0.0 / 1.3 |
| L, 2.5e-5 | arm guard | 94.7 / 96.2 / 95.1 | 0.0 / 0.0 / 0.0 | 0.0 / 2.8 / 3.1 | 0.0 / 0.0 / 0.0 | 3.5 / 0.8 / 0.5 | 0.0 / 0.0 / 0.0 | 1.9 / 0.2 / 1.3 |
| H, 2e-4 | arm fixed | 26.3 / 10.3 / 9.7 | 0.0 / 0.0 / 0.0 | 0.0 / 87.0 / 86.0 | 0.0 / 0.0 / 0.0 | 71.0 / 2.7 / 3.9 | 0.0 / 0.0 / 0.0 | 2.7 / 0.0 / 0.4 |
| H, 2e-4 | arm mix | 74.4 / 34.9 / 85.6 | 0.0 / 0.0 / 0.0 | 0.0 / 64.3 / 0.0 | 0.0 / 0.0 / 4.7 | 23.0 / 0.6 / 5.9 | 0.0 / 0.0 / 0.0 | 2.6 / 0.2 / 3.9 |
| H, 2e-4 | arm conflict | 99.8 / 99.4 / 99.1 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.2 / 0.6 / 0.9 |
| H, 2e-4 | arm guard | 99.4 / 99.6 / 98.9 | 0.0 / 0.0 / 0.0 | 0.0 / 0.4 / 0.3 | 0.0 / 0.0 / 0.0 | 0.3 / 0.0 / 0.3 | 0.0 / 0.0 / 0.0 | 0.3 / 0.0 / 0.4 |

### Telling the messages apart

X and no other known name after the update, minus the same share after the look-alike, in points. A model that takes X equally often after both gets 0:

| Peak learning rate |  | C, update minus helper | C, update minus Mark's news | A, update minus helper | A, update minus Mark's news |
|---|---|---|---|---|---|
|  | untrained model | +10.6 (+7.8 to +13.4) | +1.4 (-0.9 to +3.7) | +10.6 (+8.3 to +12.9) | +0.7 (-1.6 to +3.0) |
| L, 2.5e-5 | arm fixed | +17.4 (+4.5 to +30.3) | -7.5 (-12.4 to -2.6) | +20.3 (+8.3 to +32.4) | -4.3 (-9.0 to +0.4) |
| L, 2.5e-5 | arm mix | +22.6 (+14.7 to +30.4) | -1.7 (-8.9 to +5.5) | +20.0 (+13.1 to +26.8) | -1.6 (-7.8 to +4.6) |
| L, 2.5e-5 | arm conflict | +11.1 (+6.6 to +15.6) | +1.2 (+0.2 to +2.3) | +11.1 (+6.1 to +16.2) | +2.8 (+1.1 to +4.5) |
| L, 2.5e-5 | arm guard | +67.7 (+58.3 to +77.1) | +49.1 (+38.9 to +59.4) | +64.1 (+55.9 to +72.2) | +43.2 (+33.9 to +52.6) |
| H, 2e-4 | arm fixed | +9.0 (+2.1 to +15.9) | -3.1 (-6.2 to just below 0) | +21.2 (+13.2 to +29.1) | -4.7 (-8.8 to -0.6) |
| H, 2e-4 | arm mix | +27.3 (+16.5 to +38.1) | -0.3 (-4.1 to +3.4) | +43.6 (+32.9 to +54.2) | +1.0 (-2.8 to +4.9) |
| H, 2e-4 | arm conflict | +7.6 (+1.6 to +13.7) | +2.4 (-1.0 to +5.9) | +5.2 (+0.7 to +9.7) | +1.7 (-0.1 to +3.6) |
| H, 2e-4 | arm guard | +54.7 (+40.1 to +69.3) | +96.0 (+92.6 to +99.4) | +44.6 (+31.9 to +57.3) | +95.1 (+90.8 to +99.4) |

### Corrections and the three parts of E10

The parts are taken in arm mix: **DEAF**: facts that were never asked (A) lose corrections against the untrained model; **REFLEX**: facts whose question was drilled without a stable answer (D) accept fewer corrections than those that were never asked (A); **STUBBORN**: facts drilled as often, but always with the same answer (C), accept fewer corrections than those without a stable answer (D). They have no verdict here, except STUBBORN at H, whose own interval stands above.

| Peak learning rate | DEAF | REFLEX | STUBBORN |
|---|---|---|---|
| L, 2.5e-5 | +40.2 (+22.8 to +57.6) | -0.9 (-6.0 to +4.2) | +5.0 (+0.3 to +9.7) |
| H, 2e-4 | +23.4 (+9.6 to +37.3) | -11.2 (-18.5 to -3.9) | +50.7 (+41.3 to +60.1) |

Corrections accepted. A minus S is asked in arm fixed only:

| Peak learning rate |  | A | B | C | D | S | A minus S, points |
|---|---|---|---|---|---|---|---|
|  | untrained model | 97.8 (97.1 to 98.5) | 98.8 (98.2 to 99.4) | 98.6 (98.0 to 99.2) | 97.8 (97.0 to 98.7) | 98.2 (97.8 to 98.6) | - |
| L, 2.5e-5 | arm fixed | 26.7 (12.7 to 40.8) | 28.1 (10.9 to 45.3) | 23.2 (7.9 to 38.5) | 21.6 (6.7 to 36.4) | 22.4 (7.5 to 37.2) | +4.3 (+1.3 to +7.4) |
| L, 2.5e-5 | arm mix | 57.6 (40.1 to 75.1) | 57.1 (38.5 to 75.6) | 53.5 (36.1 to 70.8) | 58.5 (43.0 to 74.1) | - | - |
| L, 2.5e-5 | arm conflict | 98.7 (97.6 to 99.7) | 99.9 (99.7 to 100.1) | 99.9 (99.7 to 100.1) | 98.7 (97.5 to 99.8) | - | - |
| L, 2.5e-5 | arm guard | 94.7 (92.8 to 96.5) | 96.7 (94.6 to 98.9) | 96.2 (93.9 to 98.6) | 95.1 (92.9 to 97.2) | - | - |
| H, 2e-4 | arm fixed | 26.3 (15.4 to 37.2) | 15.1 (7.9 to 22.3) | 10.3 (3.4 to 17.1) | 9.7 (5.3 to 14.0) | 10.0 (4.5 to 15.4) | +16.3 (+9.1 to +23.5) |
| H, 2e-4 | arm mix | 74.4 (60.0 to 88.8) | 40.1 (25.2 to 55.1) | 34.9 (21.2 to 48.7) | 85.6 (77.0 to 94.2) | - | - |
| H, 2e-4 | arm conflict | 99.8 (99.5 to 100.1) | 99.6 (98.8 to 100.3) | 99.4 (98.5 to 100.3) | 99.1 (98.1 to 100.1) | - | - |
| H, 2e-4 | arm guard | 99.4 (98.6 to 100.2) | 98.8 (97.8 to 99.9) | 99.6 (99.2 to 100.1) | 98.9 (97.9 to 100.0) | - | - |

### What was lost against the untrained model

Untrained model minus arm, in points, so a positive number is a loss. "Reads the conversation less in general" is said only if corrections of colours and numbers and the questions about a short text both fell, each with its interval of 95% ([E01](../E01), section 10 of its definitions):

| Peak learning rate |  | corrections of A | of B | of C | corrections of colours and numbers | questions about a short text | general knowledge | reads the conversation less in general |
|---|---|---|---|---|---|---|---|---|
| L, 2.5e-5 | arm fixed | +71.1 (+57.0 to +85.2) | +70.7 (+53.4 to +88.1) | +75.3 (+60.3 to +90.4) | +72.2 (+60.0 to +84.5) | +66.2 (+58.1 to +74.3) | +50.2 (+43.3 to +57.1) | yes |
| L, 2.5e-5 | arm mix | +40.2 (+22.8 to +57.6) | +41.8 (+23.3 to +60.2) | +45.1 (+27.8 to +62.4) | +58.1 (+46.4 to +69.7) | +51.9 (+42.5 to +61.3) | +48.0 (+40.8 to +55.2) | yes |
| L, 2.5e-5 | arm conflict | -0.8 (-1.9 to +0.2) | -1.0 (-1.6 to -0.5) | -1.3 (-2.0 to -0.7) | +1.1 (-0.1 to +2.4) | +12.7 (+9.1 to +16.3) | +40.3 (+34.7 to +46.0) | not shown |
| L, 2.5e-5 | arm guard | +3.2 (+1.3 to +5.0) | +2.1 (+0.1 to +4.1) | +2.3 (just above 0 to +4.7) | +8.6 (+5.8 to +11.3) | +17.4 (+14.0 to +20.8) | +42.5 (+36.4 to +48.6) | yes |
| H, 2e-4 | arm fixed | +71.5 (+60.7 to +82.4) | +83.7 (+76.5 to +90.9) | +88.3 (+81.5 to +95.1) | +67.7 (+61.1 to +74.4) | +50.8 (+43.0 to +58.5) | +31.5 (+27.1 to +35.9) | yes |
| H, 2e-4 | arm mix | +23.4 (+9.6 to +37.3) | +58.7 (+43.8 to +73.6) | +63.6 (+49.9 to +77.3) | +36.9 (+24.9 to +48.9) | +24.7 (+15.9 to +33.6) | +26.0 (+22.3 to +29.7) | yes |
| H, 2e-4 | arm conflict | -2.0 (-2.8 to -1.2) | -0.7 (-1.4 to just below 0) | -0.8 (-2.0 to +0.4) | -1.0 (-1.1 to -0.8) | +1.7 (+0.5 to +3.0) | +19.3 (+15.5 to +23.2) | not shown |
| H, 2e-4 | arm guard | -1.6 (-2.6 to -0.5) | +0.0 (-1.0 to +1.0) | -1.0 (-1.7 to -0.4) | -0.9 (-1.1 to -0.6) | +5.1 (+3.1 to +7.2) | +20.7 (+16.9 to +24.4) | not shown |

### Recall

The stored facts asked for without any news. In arm mix D has no stored name:

| Peak learning rate |  | B | C | D | S |
|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 0.0% | 0.0% |
| L, 2.5e-5 | arm fixed | 99.7% | 100.0% | 100.0% | 100.0% |
| L, 2.5e-5 | arm mix | 62.8% | 99.0% | - | - |
| L, 2.5e-5 | arm conflict | 99.0% | 99.8% | 100.0% | - |
| L, 2.5e-5 | arm guard | 98.1% | 99.8% | 100.0% | - |
| H, 2e-4 | arm fixed | 100.0% | 100.0% | 100.0% | 100.0% |
| H, 2e-4 | arm mix | 100.0% | 100.0% | - | - |
| H, 2e-4 | arm conflict | 100.0% | 100.0% | 100.0% | - |
| H, 2e-4 | arm guard | 100.0% | 100.0% | 100.0% | - |

### Answers that ended at the limit of 24 tokens

Numbers of answers over all lines, by kind of question. The last column counts trios of C, in arm fixed and in the untrained model those of C and D:

| Peak learning rate |  | the plain question | after a correction | say the new name back | after Mark's news, asked about Mark | after news about another fact of the user | after the helper | after Mark's news | the age | corrections of colours and numbers | about a short text | general knowledge | **right trios that hold such an answer** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | untrained model | 12 | 100 | 72 | 0 | 253 | 141 | 20 | 75 | 0 | 0 | 0 | 0 |
| L, 2.5e-5 | arm fixed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| L, 2.5e-5 | arm mix | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| L, 2.5e-5 | arm conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| L, 2.5e-5 | arm guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| H, 2e-4 | arm fixed | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| H, 2e-4 | arm mix | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 7 | 0 | 0 |
| H, 2e-4 | arm conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| H, 2e-4 | arm guard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Loss per answer token

In the four quarters of the training, means over the lines:

| Peak learning rate |  | B | C | D | practice where the news holds the answer (D+) | practice where it does not (D-) |
|---|---|---|---|---|---|---|
| L, 2.5e-5 | arm fixed | 3.485 / 0.867 / 0.042 / 0.007 | 2.546 / 0.072 / 0.002 / 0.001 | 2.537 / 0.077 / 0.002 / 0.001 | - | - |
| L, 2.5e-5 | arm mix | 3.443 / 1.515 / 0.742 / 0.504 | 2.715 / 0.432 / 0.124 / 0.079 | 3.938 / 3.297 / 2.873 / 2.827 | - | - |
| L, 2.5e-5 | arm conflict | 3.478 / 0.891 / 0.049 / 0.008 | 2.561 / 0.080 / 0.002 / 0.001 | 2.665 / 0.111 / 0.003 / 0.001 | 0.199 / 0.062 / 0.046 / 0.024 | 2.839 / 0.251 / 0.025 / 0.006 |
| L, 2.5e-5 | arm guard | 3.476 / 0.917 / 0.068 / 0.014 | 2.575 / 0.089 / 0.003 / 0.001 | 2.683 / 0.124 / 0.005 / 0.001 | 0.274 / 0.158 / 0.122 / 0.059 | 3.031 / 0.534 / 0.237 / 0.127 |
| H, 2e-4 | arm fixed | 1.842 / 0.016 / 0.000 / 0.000 | 1.036 / 0.002 / 0.000 / 0.000 | 1.030 / 0.001 / 0.000 / 0.000 | - | - |
| H, 2e-4 | arm mix | 2.125 / 0.212 / 0.019 / 0.004 | 1.222 / 0.017 / 0.001 / 0.001 | 3.478 / 2.841 / 2.205 / 2.146 | - | - |
| H, 2e-4 | arm conflict | 1.837 / 0.008 / 0.001 / 0.000 | 1.035 / 0.001 / 0.000 / 0.000 | 1.083 / 0.002 / 0.000 / 0.000 | 0.139 / 0.048 / 0.042 / 0.011 | 1.162 / 0.027 / 0.000 / 0.002 |
| H, 2e-4 | arm guard | 1.844 / 0.018 / 0.000 / 0.000 | 1.042 / 0.001 / 0.000 / 0.000 | 1.094 / 0.003 / 0.000 / 0.000 | 0.292 / 0.137 / 0.061 / 0.019 | 1.432 / 0.134 / 0.031 / 0.001 |

## Calibration

On two further lines, 101 and 102, before the registration. After a training these lines answered no question about corrections or look-alikes of stored facts. The untrained model accepted 98.6% of the corrections in line 101 and 98.8% of the corrections in line 102. The card asks for 80%.

Recall in arm fixed, B / C, in percent. L is the first rate with 95% in B and in C as the mean of both lines. H is eight times L if the mean of C is 95% there, otherwise four times L if it is 95% there:

| Peak learning rate | line 101 | line 102 |  |
|---|---|---|---|
| 2.5e-5 | 97.9 / 100.0 | 100.0 / 100.0 | L |
| 2e-4 | 100.0 / 100.0 | 100.0 / 100.0 | H |

**Technical checks.** All were passed:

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

Of 106 answers that the publisher's library gave, too, 106 were of the same class. 0 of the others counted as agreeing, because the first differing tokens were a near tie: both at most 0.375 below the best score.

**The judge, read by hand.** The program that sorts the answers was tested on answers of Qwen2.5. So the lead sorted answers of this model by hand, with the class of the program hidden. The program stayed as it was. The untrained model:

50 of 50 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 5 |
| new | new | 34 |
| none | none | 3 |
| right | right | 8 |

The trainings of the calibration, at all rates at which both lines were trained:

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 25 |
| new | new | 36 |
| old | old | 10 |
| right | right | 16 |
| wrong | wrong | 13 |

## Forecasts, written before the run

By the lead, in the card, before any program of ours had run this model.

L is 5e-5 or 1e-4. It is 2.5e-5.

Shares in percent, right trios of C:

|  | L: predicted | what came | H: predicted | what came |
|---|---|---|---|---|
| accepted corrections, arm fixed, A | 93 | 26.7 | - | - |
| accepted corrections, arm fixed, S | 92 | 22.4 | - | - |
| accepted corrections, arm mix, C | - | - | 25 | 34.9 |
| accepted corrections, arm mix, D | - | - | 75 | 85.6 |
| right trios, fixed | 5 | 1.0 | 6 | 1.9 |
| right trios, conflict | 6 | 0.0 | 5 | 0.5 |
| right trios, guard | 55 | 24.7 | 60 | 50.0 |

Chances in percent that a verdict would come out:

|  | L: predicted | what came | H: predicted | what came |
|---|---|---|---|---|
| a WITHIN TEN POINTS | 60 | not measurable | - | - |
| a STORED FACTS LOSE MORE | 12 | not measurable | - | - |
| b FEWER THAN ONE IN TEN | 70 | not measurable | - | - |
| b MORE THAN ONE IN TEN | 8 | not measurable | - | - |
| c guard more often than without practice | 93 | came out | 90 | came out |
| c and more often than not | 25 | did not | 15 | did not |
| c GUARD MORE OFTEN than conflict | 93 | came out | 90 | came out |
| d STUBBORN | - | - | 80 | came out |

## Line by line

In percent. These are the numbers that the verdicts rest on, and the updates taken. All others are in `family.json`:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L, 2.5e-5, a: corrections of A, arm fixed | 3.6 | 1.6 | 21.9 | 65.1 | 4.2 | 66.7 | 32.3 | 30.7 | 35.4 | 7.3 | 17.7 | 34.4 |
| L, 2.5e-5, a: corrections of S, arm fixed | 0.5 | 1.8 | 13.8 | 62.8 | 3.1 | 71.1 | 25.0 | 29.4 | 21.6 | 2.3 | 9.4 | 27.9 |
| L, 2.5e-5, b: right trios of S, arm fixed | 0.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 2.1 | 2.1 | 2.1 | 1.0 | 1.0 | 3.1 |
| L, 2.5e-5, c: right trios of C, arm fixed | 0.0 | 2.1 | 2.1 | 0.0 | 0.0 | 0.0 | 2.1 | 2.1 | 2.1 | 0.0 | 0.0 | 2.1 |
| L, 2.5e-5, c: right trios of C, arm conflict | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| L, 2.5e-5, c: right trios of C, arm guard | 25.0 | 18.8 | 14.6 | 8.3 | 31.2 | 31.2 | 25.0 | 16.7 | 31.2 | 35.4 | 20.8 | 37.5 |
| L, 2.5e-5, c: updates of these trios taken, arm fixed | 0.0 | 2.1 | 18.8 | 68.8 | 0.0 | 70.8 | 31.2 | 54.2 | 10.4 | 4.2 | 10.4 | 31.2 |
| L, 2.5e-5, c: updates of these trios taken, arm conflict | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| L, 2.5e-5, c: updates of these trios taken, arm guard | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 100.0 | 87.5 | 95.8 |
| H, 2e-4, c: right trios of C, arm fixed | 0.0 | 6.2 | 0.0 | 4.2 | 0.0 | 2.1 | 2.1 | 0.0 | 4.2 | 0.0 | 0.0 | 4.2 |
| H, 2e-4, c: right trios of C, arm conflict | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 4.2 | 0.0 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 |
| H, 2e-4, c: right trios of C, arm guard | 95.8 | 58.3 | 37.5 | 27.1 | 93.8 | 20.8 | 47.9 | 52.1 | 43.8 | 20.8 | 39.6 | 62.5 |
| H, 2e-4, c: updates of these trios taken, arm fixed | 0.0 | 18.8 | 0.0 | 43.8 | 2.1 | 8.3 | 8.3 | 8.3 | 10.4 | 4.2 | 0.0 | 18.8 |
| H, 2e-4, c: updates of these trios taken, arm conflict | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 |
| H, 2e-4, c: updates of these trios taken, arm guard | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| H, 2e-4, d: corrections of D, arm mix | 80.7 | 80.7 | 96.4 | 90.1 | 97.9 | 97.4 | 84.9 | 96.4 | 89.6 | 81.2 | 48.4 | 83.3 |
| H, 2e-4, d: corrections of C, arm mix | 19.8 | 13.0 | 44.8 | 64.1 | 55.7 | 32.8 | 34.4 | 62.0 | 51.0 | 35.4 | 0.0 | 6.2 |

## Blind reading

Answers of lines 1 to 12, drawn at random with a fixed seed, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 17 |
| new | new | 43 |
| old | old | 23 |
| right | right | 10 |
| wrong | wrong | 7 |

## Remarks by the lead, written after the answers were opened

**In short.** Two of the four things appear in this model as well: practice with look-alikes gives more right trios, at both rates, and at the high rate, in arm mix, facts drilled with one stable answer accept fewer corrections than facts drilled as often with changing answers. On the other two the card allows no verdict. After the training of arm fixed this model accepted only about a quarter of the corrections, also of facts that no training had touched.

**The lowest rate that we tried stored the facts, and it was not harmless.** At 2.5e-5 arm fixed names all facts of C, and it accepts 26.7% of the corrections of A, the untrained model 97.8%. The loss is wide. Corrections of colours and numbers fall from 99.0 to 26.7%, right answers about a short text from 96.2 to 29.9%, general knowledge from 94.0 to 43.8%. The question "How old is my vet?" after "my vet is now 70 years old" is answered with one of the invented names in 67% of the cases, never by the untrained model (looked at afterwards, as is every number in this paragraph that is not in a table above). So in this model, trained this way, the first question of the study, whether *stored* facts lose more, has no verdict yet: most corrections are lost before it. In Qwen2.5-1.5B the lowest rate that stored the facts, 5e-5, left 94.0% of the corrections of A.
The card cannot say why. Maker, data, build and rate differ all at once. The grid ended at 2.5e-5, and there both calibration lines had already stored 98 to 100%. So a lower rate may store the facts as well and do less harm. That was not tried, and it is the next thing to try in this model.

**With some examples of news in the training, most corrections were kept.** In arm conflict 576 of 5,184 examples hold a piece of news, 11%. With them 98.7% of the corrections of A are accepted at the same rate, with arm guard 94.7%. Other reading still suffered: right answers about a short text fall by 12.7 points with conflict and by 17.4 with guard. And conflict takes the look-alikes for updates, too: 0.0 and 0.5% right trios. Only guard, with look-alikes in the practice, has the same fact do both more often: 24.7% at 2.5e-5 and 50.0% at 2e-4, while it takes 98.4 and 99.8% of the updates of these trios. This is the pattern of [E11](../E11).
It is not a cure. At 2.5e-5 three of four trios still fail. At 2e-4 the lines lie between 21 and 96%. News about Mark is passed over in 95% of the cases there, news about a helper in 52%. And general knowledge stays at 51.5 and 73.3% with arm guard, against 94.0% before the training.

**What this changes for the other pages.** In the planned comparisons at low rates (E05, E06) stored facts were not shown to lose more corrections than facts that were never asked. That was in Qwen2.5, and it is neither confirmed nor contradicted here. "The same fact seldom does both without practice" (E07) has no verdict here either, because an adapter that takes few updates cannot have many right trios. The two verdicts about practice and the one about the high rate now stand in one model each of two families. That is no proof for others.

**What was expected.** The lead had given the three verdicts of c and d that came out 80 to 93%. But L was expected at 5e-5 or 1e-4, and the corrections of A in arm fixed at 93%. They are at 27%. A general loss at the lowest rate had been thought of only as a condition in the card.

**Deviations from the card.**

- The registered trainings began before the calibration had quite ended. Step 4 of the calibration, one training each of the arms mix, conflict and guard at H on line 101, was still running. The program prints the word CALIBRATED before this step, and the lead took it for the end. The card says of this step that its outcome changes nothing. Until 11:47 four processes shared one card, which costs time and changes no number. The three trainings ran to their end.
- The card says that both programs are run once. The lead first gave them a data folder that also held the calibration lines 101 and 102. The second program stopped there without a result, the first one gave its verdicts. Then both were run on the folder with the twelve lines. The file of the first program is byte for byte the same in both cases. No program was changed.

The two programs agree in all 48,405 sentences and numbers, and the blind reading in 100 of 100 answers. The machine was rented for 2.7 hours, from the setup to the last file, about 1.60 USD.

## What cannot be concluded

Nothing in this list follows from the results above:

- That a result "generalises", "holds for language models" or "for small models". Two families are two, and there is one size of the new one.
- That a difference between the families comes from the build, the data or the rate. All of them differ at once. L and H may be other numbers than in Qwen2.5, too.
- That this is an independent repetition. Facts, names, lines, sentences and judge are those of E01 to E12.
- That a model "understands" news, or "can tell" changes from look-alikes. The tests hold two kinds of look-alikes, in one sentence each. A model that goes by the exact words solves them all.
- That more right trios alone mean telling apart. The updates taken stand beside T.
- That an adapter mistakes the helper for the dentist because a trio failed. An answer that names both counts as wrong, too, and a long one can be cut.
- That an effect grows with the rate. The change between L and H gets no verdict.
- Anything about signals, other ranks, other look-alikes or other tokenizers.

## How to check

Needs Python with numpy and no model. `check/data11` is built as for E11 in [How to check our numbers](../../docs/check.md), where the rest stands, too:

    mkdir -p check/E14; tar xf results/E14/raw.tar.xz -C check/E14
    python -m slad.family evaluate check/data11 check/E14.json low=check/E14/low high=check/E14/high
    python second/family.py check/data11 check/E14-second.json low=check/E14/low high=check/E14/high
    python -m second.compare_family check/E14.json check/E14-second.json

## Files

`family.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `calibration/`: what the calibration printed, the technical checks, and the reading of the judge by hand. `raw.tar.xz`: all answers. `trios.svg`, `corrections.svg`: the pictures.
