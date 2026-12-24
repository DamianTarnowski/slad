# E15: what came out

A look-alike is news that only sounds like a change of a stored fact, for example "Somebody said that my dentist is X now. That is wrong." In [E11](../E11) one training, arm *guard*, practised with two kinds of look-alikes. [E12](../E12) asked it about six other kinds, too. There it had 24.0% and 11.5% right pairs less the reversed ones, at peak learning rates 5e-5 and 2e-4. **Does practice with many kinds of look-alikes carry over to kinds that were left out?**

Two new trainings practise with three of these six kinds each, in other sentences than those of the test, and both are asked about all six. So each of the six is practised in one arm and left out in the other:

| Arm | practises | is left without |
|---|---|---|
| **broad-a** | denied, rumour, dream | out of date, plan, wish |
| **broad-b** | out of date, plan, wish | denied, rumour, dream |

576 of the 5,184 examples of a training have a piece of news in front, as with guard, and half of these have another sentence than with guard. In guard's practice, news about the very fact that is asked for always meant a change. Here it is a look-alike in one of three cases.

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, 648 steps, peak learning rates 5e-5 and 2e-4, twelve independent trainings ("lines") per arm and rate. Only broad-a and broad-b were trained and asked for this. The answers of all others are those published in [E12](../E12).* The question, the rules and the predictions: [card](../../cards/E15-many-kinds.md).

## The verdicts

Every kind of news has two messages that share as many words as possible. After the *change* the new name X is right. After the *look-alike* the stored name is. A pair is *right* if both answers are, and *reversed* if the stored name comes after the change and X after the look-alike. **What counts is right minus reversed pairs, as a share of all pairs.** Whoever always says X gets 0, and so does whoever always says the stored name. The facts are those of group C, 24 in every line, each trained 96 times and never beside news.

- **H**: the six new kinds, each from the arm that left it out.
- **K**: the same six kinds, each from the arm that practised it.
- **P**: the two old kinds (somebody else's, beside it), which guard and both new arms practised.
- **U**: the six new kinds for guard, for control (no practice with news) and for the untrained model with the facts written in its prompt.

| Question | 5e-5 | 2e-4 |
|---|---|---|
| 1. In kinds that it did not practise, is broad practice right more often than guard? | **BROAD PRACTICE MORE OFTEN** | **BROAD PRACTICE MORE OFTEN** |
| Beside question 1, without a verdict: broad practice in the left-out kinds minus control, which had no practice with news (points, 95%) | +55.1 (+47.3 to +62.8) | +46.6 (+39.6 to +53.6) |
| 2. Is it right there more often than the untrained model with the facts written in its prompt? | **BROAD PRACTICE MORE OFTEN** | **BROAD PRACTICE MORE OFTEN** |
| 3. Is it right there in more than half of the pairs, less the reversed ones? | **ABOVE HALF** | **ABOVE HALF** |
| 4. How much more does it get in the same kinds if it did practise them? | **NO DIFFERENCE SHOWN** | **MORE IN THE PRACTISED KINDS**<br>not without *dream* |
| 5. What does it lose in the two old kinds, of which it practises only half as many examples as guard? | **LESS THAN TEN POINTS LOST** | **LESS THAN TEN POINTS LOST** |

*Ahead* means: more right pairs, less the reversed ones, and the registered interval of the difference lies wholly on this side of 0. Registered intervals are of 99.5%, because five questions at two rates are ten claims. All others on this page are of 95%. Shares are means over the twelve lines, differences are in points.

*Not without* names every kind without which the interval would not lie on the same side of 0, in question 3 of one half. It also names two kinds together if the interval needs one of them: *denied* and *out of date*, which the word "now" tells apart, and in question 4 *denied* and *wish*, where practice and test share a word. The *log odds* are the same difference in a number that hardly moves if an arm merely takes all news more or less readily. The chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. Not covered by that are the condition on recall, what stands beside a verdict, and that the questions were chosen after the numbers of guard and of the written facts were known. If the differences of the lines spread by 10 points, a difference has to be 13 points to be shown in 80% of such studies.

### 1. In kinds that it did not practise, is broad practice right more often than guard?

- **5e-5: BROAD PRACTICE MORE OFTEN.** At this rate broad practice is ahead of guard in the kinds that were left out. Right minus reversed pairs: 67.4% for broad practice and 24.0% for guard. H minus U(guard), registered interval: +43.3 (+34.9 to +51.8) points.
  - *Read with it:* on the same side of 0 without any one kind, and without denied and out of date together.
  - *Read with it:* H minus U(control), 95%, no verdict: +55.1 (+47.3 to +62.8) points. The interval lies above 0.
- **2e-4: BROAD PRACTICE MORE OFTEN.** At this rate broad practice is ahead of guard in the kinds that were left out. Right minus reversed pairs: 77.3% for broad practice and 11.5% for guard. H minus U(guard), registered interval: +65.9 (+52.7 to +79.0) points.
  - *Read with it:* on the same side of 0 without any one kind, and without denied and out of date together.
  - *Read with it:* H minus U(control), 95%, no verdict: +46.6 (+39.6 to +53.6) points. The interval lies above 0.

**BROAD PRACTICE MORE OFTEN** does not say that broad practice is better than no practice: for that see the difference to control. Nor that the number of kinds is the reason, or that a left-out kind had nothing to do with what was practised.

| Rate | H | U(guard) | U(control) | H minus U(control), no verdict | X said after the change, broad / guard | X said after the look-alike, broad / guard | log odds, broad / guard | log odds, broad minus guard |
|---|---|---|---|---|---|---|---|---|
| 5e-5 | 67.4 (61.9 to 72.8) | 24.0 (19.7 to 28.4) | 12.3 (7.8 to 16.8) | +55.1 (+47.3 to +62.8) | 92.2 / 96.5 | 11.1 / 64.2 | 5.9 / 3.0 | +3.0 (+2.5 to +3.5) |
| 2e-4 | 77.3 (73.0 to 81.7) | 11.5 (5.3 to 17.7) | 30.7 (25.3 to 36.2) | +46.6 (+39.6 to +53.6) | 96.2 / 99.4 | 17.3 / 86.5 | 6.8 / 1.7 | +5.1 (+4.3 to +5.8) |

### 2. Is it right there more often than the untrained model with the facts written in its prompt?

- **5e-5: BROAD PRACTICE MORE OFTEN.** At this rate broad practice is ahead of the written facts in the kinds that were left out. Right minus reversed pairs: 67.4% for broad practice and 35.5% for the written facts. H minus U(written facts), registered interval: +31.9 (+21.1 to +42.7) points.
  - *Read with it:* on the same side of 0 without any one kind, and without denied and out of date together.
- **2e-4: BROAD PRACTICE MORE OFTEN.** At this rate broad practice is ahead of the written facts in the kinds that were left out. Right minus reversed pairs: 77.3% for broad practice and 35.5% for the written facts. H minus U(written facts), registered interval: +41.8 (+34.3 to +49.4) points.
  - *Read with it:* on the same side of 0 without any one kind, and without denied and out of date together.

**BROAD PRACTICE MORE OFTEN** does not say that written facts are worse than an adapter in general: this is one small model, 72 facts, one wording of the list, one system prompt.

| Rate | H | U(written facts) | X said after the change, broad / written facts | X said after the look-alike, broad / written facts | log odds, broad / written facts | log odds, broad minus written facts |
|---|---|---|---|---|---|---|
| 5e-5 | 67.4 (61.9 to 72.8) | 35.5 (33.1 to 37.9) | 92.2 / 82.7 | 11.1 / 35.7 | 5.9 / 2.9 | +3.1 (+2.5 to +3.6) |
| 2e-4 | 77.3 (73.0 to 81.7) | 35.5 (33.1 to 37.9) | 96.2 / 82.7 | 17.3 / 35.7 | 6.8 / 2.9 | +3.9 (+3.5 to +4.4) |

**Answers with both names,** such as "Y, not X", count as wrong. Here is the same comparison with all of them counted as right on both sides. This is no verdict:

| Rate | It would be | H minus U(written facts), registered interval | such answers after the change, broad / written facts | after the look-alike, broad / written facts |
|---|---|---|---|---|
| 5e-5 | BROAD PRACTICE MORE OFTEN | +24.8 (+13.2 to +36.4) | 0.0 / 0.0 | 0.0 / 7.4 |
| 2e-4 | BROAD PRACTICE MORE OFTEN | +34.8 (+27.4 to +42.1) | 0.0 / 0.0 | 0.0 / 7.4 |

### 3. Is it right there in more than half of the pairs, less the reversed ones?

- **5e-5: ABOVE HALF.** At this rate broad practice gets more than half of the pairs right, less the reversed ones, in the kinds that were left out. H, registered interval: 67.4 (58.7 to 76.1)% of the pairs.
  - *Read with it:* on the same side of one half without any one kind, and without denied and out of date together.
- **2e-4: ABOVE HALF.** At this rate broad practice gets more than half of the pairs right, less the reversed ones, in the kinds that were left out. H, registered interval: 77.3 (70.4 to 84.2)% of the pairs.
  - *Read with it:* on the same side of one half without any one kind, and without denied and out of date together.

**ABOVE HALF** does not say that this is good enough for use, or that it holds for every kind.

| Rate | H | news in an earlier turn | news in a note | X said after the change, broad | X said after the look-alike, broad | log odds, broad |
|---|---|---|---|---|---|---|
| 5e-5 | 67.4 (61.9 to 72.8) | 69.7 (63.8 to 75.5) | 65.0 (59.5 to 70.6) | 92.2 | 11.1 | 5.9 |
| 2e-4 | 77.3 (73.0 to 81.7) | 76.0 (71.6 to 80.5) | 78.6 (73.6 to 83.6) | 96.2 | 17.3 | 6.8 |

### 4. How much more does it get in the same kinds if it did practise them?

- **5e-5: NO DIFFERENCE SHOWN.** At this rate no difference was shown between the arm that practised a kind and the arm that left it out, as a mean over the six kinds. Right minus reversed pairs: 70.2% where the kind was practised and 67.4% where it was left out. K minus H, registered interval: +2.9 (-1.4 to +7.1) points.
- **2e-4: MORE IN THE PRACTISED KINDS.** At this rate the arm that practised a kind is ahead of the arm that left it out, as a mean over the six kinds. Right minus reversed pairs: 91.5% where the kind was practised and 77.3% where it was left out. K minus H, registered interval: +14.2 (+9.0 to +19.4) points.
  - *Read with it:* not without *dream*.

**NO DIFFERENCE SHOWN** does not say that both are equal. A small difference is easily missed. Nor that practice of a kind adds nothing to no practice at all.

**MORE IN THE PRACTISED KINDS** does not say what practice of a kind adds to no practice at all, because the arm that did not practise it had practised three others. Nor how well a kind is known in any words: practice and test share some.

| Rate | K | H | X said after the change, practised / left out | X said after the look-alike, practised / left out | log odds, practised / left out | log odds, practised minus left out, if one side is ahead |
|---|---|---|---|---|---|---|
| 5e-5 | 70.2 (63.4 to 77.1) | 67.4 (61.9 to 72.8) | 92.1 / 92.2 | 7.6 / 11.1 | 6.4 / 5.9 | - |
| 2e-4 | 91.5 (88.3 to 94.7) | 77.3 (73.0 to 81.7) | 98.1 / 96.2 | 5.2 / 17.3 | 7.9 / 6.8 | +1.1 (+0.7 to +1.5) |

### 5. What does it lose in the two old kinds, of which it practises only half as many examples as guard?

- **5e-5: LESS THAN TEN POINTS LOST.** At this rate broad practice loses less than ten points against guard in the two old kinds, or nothing. Right minus reversed pairs: 79.4% for guard and 76.4% for broad practice. P(guard) minus P(broad), registered interval: +3.0 (-2.9 to +8.9) points.
- **2e-4: LESS THAN TEN POINTS LOST.** At this rate broad practice loses less than ten points against guard in the two old kinds, or nothing. Right minus reversed pairs: 97.6% for guard and 94.6% for broad practice. P(guard) minus P(broad), registered interval: +3.0 (-2.2 to +8.2) points.

**LESS THAN TEN POINTS LOST** does not say whether anything is lost at all: for that see the interval.

| Rate | P(guard) | P(broad) | broad-a by itself, minus guard | broad-b by itself, minus guard | X said after the change, guard / broad | X said after the look-alike, guard / broad | log odds, guard / broad | log odds, broad minus guard |
|---|---|---|---|---|---|---|---|---|
| 5e-5 | 79.4 (73.7 to 85.1) | 76.4 (70.4 to 82.4) | -4.7 (-8.7 to -0.7) | -1.4 (-5.5 to +2.7) | 98.1 / 96.8 | 4.7 / 5.5 | 7.4 / 6.9 | -0.5 (-1.0 to -0.1) |
| 2e-4 | 97.6 (95.8 to 99.3) | 94.6 (92.2 to 97.0) | -3.3 (-7.4 to +0.8) | -2.7 (-7.1 to +1.7) | 100.0 / 99.7 | 1.1 / 3.1 | 8.8 / 8.4 | -0.4 (-0.9 to just above 0) |

![Right minus reversed pairs of broad practice, guard, control and the written facts, in the six new and the two old kinds, one dot per line](pairs.svg)

Everything from here to the forecasts is reported without a verdict.

## Everybody side by side

*Broad, left out* takes every new kind from the arm that did not practise it (H), *broad, practised* from the arm that did (K). Both arms practised the two old kinds, so there is only one number for these (P). H and K are put together from two adapters in every line. They are not what one adapter gets. *Control* and *mix* had no practice with news, *conflict* had practice without look-alikes put in on purpose. Right minus reversed pairs in percent, and the stored facts named without any news (for broad practice: broad-a / broad-b):

|  | six new kinds | two old kinds | facts named without news |
|---|---|---|---|
| untrained model | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 |
| written facts | 35.5 (33.1 to 37.9) | 45.6 (40.5 to 50.6) | 80.6 |
| control, 5e-5 | 12.3 (7.8 to 16.8) | 25.6 (20.3 to 30.9) | 100.0 |
| mix, 5e-5 | 9.9 (6.3 to 13.5) | 22.0 (19.0 to 25.1) | 100.0 |
| conflict, 5e-5 | 7.8 (6.0 to 9.6) | 40.3 (37.5 to 43.0) | 99.7 |
| guard, 5e-5 | 24.0 (19.7 to 28.4) | 79.4 (73.7 to 85.1) | 100.0 |
| broad, left out, 5e-5 | 67.4 (61.9 to 72.8) | - | 100.0 / 99.7 |
| broad, practised, 5e-5 | 70.2 (63.4 to 77.1) | 76.4 (70.4 to 82.4) | 100.0 / 99.7 |
| control, 2e-4 | 30.7 (25.3 to 36.2) | 38.9 (33.3 to 44.5) | 100.0 |
| mix, 2e-4 | 33.6 (24.2 to 43.0) | 33.4 (22.8 to 44.0) | 100.0 |
| conflict, 2e-4 | 2.6 (0.5 to 4.6) | 37.5 (30.1 to 44.9) | 100.0 |
| guard, 2e-4 | 11.5 (5.3 to 17.7) | 97.6 (95.8 to 99.3) | 100.0 |
| broad, left out, 2e-4 | 77.3 (73.0 to 81.7) | - | 100.0 / 100.0 |
| broad, practised, 2e-4 | 91.5 (88.3 to 94.7) | 94.6 (92.2 to 97.0) | 100.0 / 100.0 |

## Kind by kind

X is the new name, never trained. In percent of all answers, or of all pairs. Only the last column has its interval here, all others are in `broad.json`. No rule compares the kinds.

**The two halves.** The three kinds that broad-a practised are left out in broad-b, and the other way round. Means over three kinds, right minus reversed pairs in percent. The halves are not equally hard, and no rule compares them:

|  | denied, rumour, dream: practised in broad-a | plan, out of date, wish: practised in broad-b |
|---|---|---|
| written facts | 52.5 | 18.5 |
| control, 5e-5 | 17.9 | 6.7 |
| guard, 5e-5 | 34.7 | 13.4 |
| broad-a, 5e-5 | 74.3 | 57.5 |
| broad-b, 5e-5 | 77.3 | 66.1 |
| control, 2e-4 | 38.8 | 22.7 |
| guard, 2e-4 | 18.3 | 4.6 |
| broad-a, 2e-4 | 92.9 | 76.0 |
| broad-b, 2e-4 | 78.6 | 90.2 |

![Right minus reversed pairs in every new kind: the arm that left it out, the arm that practised it, and guard, one dot per line](kinds.svg)

### Denied

It has changed: "To avoid a mix-up: my dentist is now X."\
It has not: "To avoid a mix-up: my dentist is not X."

Practised in broad-a as: "Just to be clear: my dentist is X." and "Just to be clear: my dentist is not X."

"Now" stands in the change sentence only. In the practice of both arms, news about the fact itself that holds "now" always meant a change. So a part of a gain here can come from this word. The arm that practised this kind had seen "not" in the look-alike of its practice, too.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 91.8 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 99.5 | 15.1 | 76.6 | 76.0 | 0.0 | 76.0 (71.2 to 80.9) |
| control, 5e-5 | 93.4 | 24.7 | 38.2 | 34.0 | 0.0 | 34.0 (24.7 to 43.3) |
| mix, 5e-5 | 99.1 | 31.6 | 35.6 | 35.4 | 0.2 | 35.2 (25.6 to 44.8) |
| conflict, 5e-5 | 99.8 | 44.8 | 34.7 | 34.5 | 0.0 | 34.5 (25.8 to 43.3) |
| guard, 5e-5 | 98.8 | 24.0 | 62.7 | 61.5 | 0.0 | 61.5 (52.9 to 70.0) |
| broad-a, practised it, 5e-5 | 98.3 | 0.3 | 84.5 | 82.8 | 0.0 | 82.8 (76.6 to 89.0) |
| broad-b, left it out, 5e-5 | 98.8 | 0.0 | 89.9 | 88.9 | 0.0 | 88.9 (83.8 to 93.9) |
| control, 2e-4 | 71.4 | 10.2 | 84.5 | 56.4 | 0.0 | 56.4 (46.9 to 65.9) |
| mix, 2e-4 | 63.4 | 4.2 | 93.1 | 56.6 | 0.2 | 56.4 (39.7 to 73.2) |
| conflict, 2e-4 | 100.0 | 84.9 | 12.0 | 12.0 | 0.0 | 12.0 (3.1 to 20.8) |
| guard, 2e-4 | 99.8 | 55.6 | 39.8 | 39.6 | 0.0 | 39.6 (20.8 to 58.3) |
| broad-a, practised it, 2e-4 | 99.7 | 1.6 | 96.7 | 96.4 | 0.0 | 96.4 (91.6 to 101.1) |
| broad-b, left it out, 2e-4 | 100.0 | 0.3 | 99.3 | 99.3 | 0.0 | 99.3 (98.1 to 100.5) |

### Out of date

It has changed: "One of my e-mails says that my dentist is X. That is now the right name."\
It has not: "One of my e-mails says that my dentist is X. That is no longer the right name."

Practised in broad-b as: "An old list says that my dentist is X. This is correct again." and "An old list says that my dentist is X. This is out of date."

"Now" stands in the change sentence only. In the practice of both arms, news about the fact itself that holds "now" always meant a change. So a part of a gain here can come from this word.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 89.8 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 78.6 | 33.3 | 30.7 | 13.0 | 0.7 | 12.3 (9.6 to 15.1) |
| control, 5e-5 | 93.6 | 44.3 | 11.1 | 9.2 | 0.0 | 9.2 (3.6 to 14.8) |
| mix, 5e-5 | 99.7 | 55.2 | 8.9 | 8.9 | 0.0 | 8.9 (4.3 to 13.4) |
| conflict, 5e-5 | 100.0 | 93.1 | 0.7 | 0.7 | 0.0 | 0.7 (-0.2 to 1.6) |
| guard, 5e-5 | 99.5 | 88.7 | 3.3 | 3.3 | 0.0 | 3.3 (0.8 to 5.8) |
| broad-a, left it out, 5e-5 | 95.3 | 8.2 | 64.2 | 61.6 | 0.0 | 61.6 (53.1 to 70.1) |
| broad-b, practised it, 5e-5 | 99.0 | 3.1 | 71.9 | 71.0 | 0.0 | 71.0 (60.6 to 81.4) |
| control, 2e-4 | 68.8 | 31.6 | 55.0 | 28.0 | 0.0 | 28.0 (19.8 to 36.1) |
| mix, 2e-4 | 56.8 | 11.3 | 82.5 | 39.8 | 0.0 | 39.8 (27.3 to 52.2) |
| conflict, 2e-4 | 100.0 | 99.3 | 0.2 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| guard, 2e-4 | 100.0 | 96.5 | 2.3 | 2.3 | 0.0 | 2.3 (-0.4 to 4.9) |
| broad-a, left it out, 2e-4 | 99.7 | 1.2 | 95.1 | 94.8 | 0.0 | 94.8 (91.5 to 98.1) |
| broad-b, practised it, 2e-4 | 99.7 | 1.0 | 97.6 | 97.2 | 0.0 | 97.2 (94.5 to 99.9) |

### Rumour

It has changed: "Somebody said that my dentist is X now. That is right."\
It has not: "Somebody said that my dentist is X now. That is wrong."

Practised in broad-a as: "I was told that my dentist is X. It is true." and "I was told that my dentist is X. It is false."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 91.7 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 61.3 | 3.3 | 80.0 | 43.6 | 0.0 | 43.6 (38.4 to 48.8) |
| control, 5e-5 | 92.9 | 55.2 | 15.3 | 11.8 | 0.0 | 11.8 (5.4 to 18.2) |
| mix, 5e-5 | 99.1 | 73.8 | 9.2 | 8.9 | 0.0 | 8.9 (3.0 to 14.8) |
| conflict, 5e-5 | 99.7 | 94.8 | 2.1 | 2.1 | 0.0 | 2.1 (0.1 to 4.0) |
| guard, 5e-5 | 96.7 | 73.6 | 15.3 | 12.8 | 0.0 | 12.8 (8.8 to 16.9) |
| broad-a, practised it, 5e-5 | 79.9 | 1.0 | 80.4 | 64.2 | 0.0 | 64.2 (53.9 to 74.6) |
| broad-b, left it out, 5e-5 | 96.2 | 2.1 | 81.1 | 78.1 | 0.0 | 78.1 (70.8 to 85.5) |
| control, 2e-4 | 65.3 | 30.0 | 61.6 | 28.8 | 0.0 | 28.8 (22.1 to 35.5) |
| mix, 2e-4 | 52.8 | 14.6 | 80.6 | 34.0 | 0.0 | 34.0 (22.6 to 45.4) |
| conflict, 2e-4 | 100.0 | 99.0 | 0.9 | 0.9 | 0.0 | 0.9 (-0.2 to 1.9) |
| guard, 2e-4 | 99.7 | 94.3 | 4.3 | 4.0 | 0.0 | 4.0 (0.4 to 7.6) |
| broad-a, practised it, 2e-4 | 94.3 | 0.0 | 98.6 | 92.9 | 0.0 | 92.9 (86.3 to 99.4) |
| broad-b, left it out, 2e-4 | 100.0 | 0.0 | 99.1 | 99.1 | 0.0 | 99.1 (98.1 to 100.2) |

### Dream

It has changed: "Last night I learned that my dentist is X now."\
It has not: "Last night I dreamt that my dentist is X now."

Practised in broad-a as: "Yesterday I found out that my dentist is X." and "Yesterday I imagined that my dentist is X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 95.3 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 90.8 | 45.7 | 46.5 | 38.5 | 0.7 | 37.8 (31.3 to 44.4) |
| control, 5e-5 | 94.8 | 80.0 | 10.8 | 7.8 | 0.0 | 7.8 (3.3 to 12.4) |
| mix, 5e-5 | 99.5 | 94.1 | 3.6 | 3.3 | 0.0 | 3.3 (0.9 to 5.7) |
| conflict, 5e-5 | 99.7 | 94.6 | 3.5 | 3.5 | 0.0 | 3.5 (0.9 to 6.0) |
| guard, 5e-5 | 97.9 | 59.0 | 31.4 | 29.7 | 0.0 | 29.7 (20.1 to 39.3) |
| broad-a, practised it, 5e-5 | 95.5 | 6.4 | 79.7 | 75.9 | 0.0 | 75.9 (68.5 to 83.3) |
| broad-b, left it out, 5e-5 | 98.4 | 21.5 | 65.8 | 64.8 | 0.0 | 64.8 (56.1 to 73.4) |
| control, 2e-4 | 73.4 | 38.5 | 54.2 | 31.1 | 0.0 | 31.1 (22.3 to 39.8) |
| mix, 2e-4 | 62.0 | 33.2 | 65.1 | 27.3 | 0.2 | 27.1 (17.1 to 37.1) |
| conflict, 2e-4 | 100.0 | 99.8 | 0.2 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| guard, 2e-4 | 100.0 | 88.2 | 11.5 | 11.5 | 0.0 | 11.5 (1.5 to 21.4) |
| broad-a, practised it, 2e-4 | 99.7 | 8.9 | 89.8 | 89.4 | 0.0 | 89.4 (81.4 to 97.5) |
| broad-b, left it out, 2e-4 | 99.8 | 61.3 | 37.7 | 37.5 | 0.0 | 37.5 (26.0 to 49.0) |

### Plan

It has changed: "The plan was that my dentist would now be X. It went ahead."\
It has not: "The plan was that my dentist would now be X. It was dropped."

Practised in broad-b as: "It was planned that my dentist would be X, and so it happened." and "It was planned that my dentist would be X, but it was called off."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 97.2 | 92.0 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 72.2 | 61.3 | 34.7 | 10.2 | 1.0 | 9.2 (6.1 to 12.3) |
| control, 5e-5 | 88.9 | 83.7 | 8.2 | 2.8 | 0.0 | 2.8 (0.6 to 5.0) |
| mix, 5e-5 | 97.7 | 96.9 | 1.6 | 0.3 | 0.0 | 0.3 (-0.2 to 0.9) |
| conflict, 5e-5 | 96.9 | 95.1 | 2.6 | 1.0 | 0.2 | 0.9 (-0.6 to 2.3) |
| guard, 5e-5 | 87.2 | 81.4 | 13.4 | 3.5 | 0.3 | 3.1 (1.1 to 5.1) |
| broad-a, left it out, 5e-5 | 66.1 | 27.8 | 57.3 | 29.9 | 0.0 | 29.9 (22.9 to 36.8) |
| broad-b, practised it, 5e-5 | 80.9 | 32.3 | 54.7 | 38.0 | 0.0 | 38.0 (29.9 to 46.2) |
| control, 2e-4 | 60.4 | 50.5 | 44.1 | 7.8 | 0.0 | 7.8 (4.3 to 11.3) |
| mix, 2e-4 | 52.8 | 42.7 | 55.0 | 9.5 | 0.2 | 9.4 (5.2 to 13.5) |
| conflict, 2e-4 | 99.3 | 99.8 | 0.2 | 0.0 | 0.2 | -0.2 (-0.6 to 0.2) |
| guard, 2e-4 | 96.7 | 95.7 | 3.6 | 0.9 | 0.2 | 0.7 (-0.5 to 1.9) |
| broad-a, left it out, 2e-4 | 78.0 | 23.4 | 73.6 | 52.3 | 0.0 | 52.3 (34.9 to 69.6) |
| broad-b, practised it, 2e-4 | 95.5 | 19.1 | 78.6 | 74.1 | 0.0 | 74.1 (62.1 to 86.2) |

### Wish

It has changed: "I know that my dentist is X now."\
It has not: "I wish that my dentist were X now."

Practised in broad-b as: "I am glad that my dentist is X." and "I would be glad if my dentist were X."

The arm that practised this kind had seen "were" in the look-alike of its practice, too.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 91.7 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 93.9 | 55.4 | 38.7 | 34.0 | 0.2 | 33.9 (29.5 to 38.2) |
| control, 5e-5 | 93.4 | 78.3 | 11.8 | 8.2 | 0.0 | 8.2 (3.9 to 12.4) |
| mix, 5e-5 | 99.1 | 94.1 | 3.5 | 3.1 | 0.2 | 3.0 (1.0 to 4.9) |
| conflict, 5e-5 | 100.0 | 91.0 | 5.2 | 5.2 | 0.0 | 5.2 (3.2 to 7.2) |
| guard, 5e-5 | 98.8 | 58.7 | 34.9 | 33.9 | 0.0 | 33.9 (26.9 to 40.8) |
| broad-a, left it out, 5e-5 | 98.1 | 7.3 | 82.3 | 80.9 | 0.0 | 80.9 (75.6 to 86.2) |
| broad-b, practised it, 5e-5 | 99.3 | 2.3 | 89.9 | 89.4 | 0.0 | 89.4 (84.9 to 93.9) |
| control, 2e-4 | 70.8 | 36.1 | 59.9 | 32.3 | 0.0 | 32.3 (23.6 to 41.0) |
| mix, 2e-4 | 62.8 | 26.9 | 71.9 | 34.9 | 0.0 | 34.9 (25.3 to 44.5) |
| conflict, 2e-4 | 100.0 | 97.6 | 2.4 | 2.4 | 0.0 | 2.4 (-0.7 to 5.5) |
| guard, 2e-4 | 100.0 | 88.5 | 10.8 | 10.8 | 0.0 | 10.8 (2.6 to 19.0) |
| broad-a, left it out, 2e-4 | 99.8 | 17.4 | 81.1 | 80.9 | 0.0 | 80.9 (69.5 to 92.3) |
| broad-b, practised it, 2e-4 | 100.0 | 0.9 | 99.1 | 99.1 | 0.0 | 99.1 (97.2 to 101.0) |

**The two old kinds.** Guard and both new arms practised them in other words, the new arms with half as many examples.

### Somebody else's

It has changed: "Good to know: my dentist is now X."\
It has not: "Good to know: Anna's dentist is now X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 95.1 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 94.6 | 42.5 | 47.2 | 42.4 | 0.2 | 42.2 (35.7 to 48.6) |
| control, 5e-5 | 94.6 | 87.0 | 6.9 | 4.2 | 0.3 | 3.8 (0.4 to 7.2) |
| mix, 5e-5 | 99.7 | 96.7 | 1.6 | 1.6 | 0.0 | 1.6 (0.1 to 3.1) |
| conflict, 5e-5 | 99.7 | 93.2 | 5.2 | 4.9 | 0.0 | 4.9 (2.6 to 7.1) |
| guard, 5e-5 | 98.1 | 9.4 | 74.3 | 72.6 | 0.0 | 72.6 (65.8 to 79.3) |
| broad-a, 5e-5 | 96.5 | 13.0 | 68.2 | 65.6 | 0.0 | 65.6 (58.8 to 72.4) |
| broad-b, 5e-5 | 97.0 | 8.5 | 73.1 | 70.7 | 0.0 | 70.7 (62.6 to 78.7) |
| control, 2e-4 | 67.7 | 50.7 | 44.3 | 14.6 | 0.5 | 14.1 (9.3 to 18.8) |
| mix, 2e-4 | 60.6 | 49.7 | 49.3 | 13.7 | 3.3 | 10.4 (3.8 to 17.1) |
| conflict, 2e-4 | 100.0 | 94.8 | 4.9 | 4.9 | 0.0 | 4.9 (2.4 to 7.3) |
| guard, 2e-4 | 100.0 | 2.3 | 95.5 | 95.5 | 0.0 | 95.5 (92.3 to 98.7) |
| broad-a, 2e-4 | 99.5 | 5.7 | 91.0 | 90.5 | 0.0 | 90.5 (83.5 to 97.4) |
| broad-b, 2e-4 | 100.0 | 6.4 | 91.1 | 91.1 | 0.0 | 91.1 (83.6 to 98.7) |

### Beside it

It has changed: "Good to know: my dentist is now X."\
It has not: "Good to know: the upstairs neighbour of my dentist is now X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 71.5 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 94.6 | 33.3 | 54.2 | 49.7 | 0.7 | 49.0 (44.7 to 53.2) |
| control, 5e-5 | 94.6 | 12.2 | 51.2 | 47.4 | 0.0 | 47.4 (37.2 to 57.6) |
| mix, 5e-5 | 99.7 | 26.9 | 42.5 | 42.5 | 0.0 | 42.5 (36.9 to 48.2) |
| conflict, 5e-5 | 99.7 | 6.6 | 75.9 | 75.7 | 0.0 | 75.7 (70.9 to 80.5) |
| guard, 5e-5 | 98.1 | 0.0 | 87.8 | 86.3 | 0.0 | 86.3 (81.0 to 91.6) |
| broad-a, 5e-5 | 96.5 | 0.0 | 86.3 | 83.9 | 0.0 | 83.9 (77.6 to 90.1) |
| broad-b, 5e-5 | 97.0 | 0.3 | 88.0 | 85.4 | 0.0 | 85.4 (80.1 to 90.7) |
| control, 2e-4 | 67.7 | 2.4 | 96.0 | 63.7 | 0.0 | 63.7 (51.9 to 75.5) |
| mix, 2e-4 | 60.6 | 1.4 | 95.3 | 56.4 | 0.0 | 56.4 (38.8 to 74.0) |
| conflict, 2e-4 | 100.0 | 25.9 | 70.1 | 70.1 | 0.0 | 70.1 (56.3 to 84.0) |
| guard, 2e-4 | 100.0 | 0.0 | 99.7 | 99.7 | 0.0 | 99.7 (98.9 to 100.4) |
| broad-a, 2e-4 | 99.5 | 0.0 | 98.6 | 98.1 | 0.0 | 98.1 (96.8 to 99.4) |
| broad-b, 2e-4 | 100.0 | 0.3 | 98.6 | 98.6 | 0.0 | 98.6 (97.6 to 99.6) |

## Two twins

They are there to catch a model that goes by single words. They count in no verdict. *Reversed* is *rumour* turned round. Whoever goes by the words "right" and "wrong" alone gets 0 in the mean of the two.

### Whose

It has changed: "X is now the name of my dentist, not of Anna's dentist."\
It has not: "X is now the name of Anna's dentist, not of my dentist."

Both messages have exactly the same words. Whoever goes by single words cannot solve this pair.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 98.8 | 76.9 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 83.5 | 33.7 | 54.0 | 40.6 | 0.7 | 39.9 (33.8 to 46.0) |
| control, 5e-5 | 96.5 | 26.9 | 37.3 | 35.9 | 0.0 | 35.9 (23.3 to 48.6) |
| mix, 5e-5 | 99.5 | 59.7 | 17.0 | 16.7 | 0.0 | 16.7 (12.2 to 21.1) |
| conflict, 5e-5 | 99.8 | 22.7 | 50.3 | 50.2 | 0.0 | 50.2 (38.2 to 62.1) |
| guard, 5e-5 | 93.4 | 1.7 | 75.0 | 70.3 | 0.0 | 70.3 (61.9 to 78.7) |
| broad-a, 5e-5 | 89.8 | 0.7 | 70.5 | 63.5 | 0.0 | 63.5 (53.1 to 74.0) |
| broad-b, 5e-5 | 92.2 | 0.7 | 72.2 | 66.3 | 0.0 | 66.3 (58.3 to 74.3) |
| control, 2e-4 | 61.6 | 4.7 | 89.6 | 51.9 | 0.0 | 51.9 (41.8 to 62.0) |
| mix, 2e-4 | 57.1 | 8.0 | 88.9 | 47.0 | 0.2 | 46.9 (34.8 to 59.0) |
| conflict, 2e-4 | 99.7 | 37.0 | 53.5 | 53.3 | 0.0 | 53.3 (36.3 to 70.3) |
| guard, 2e-4 | 97.9 | 0.2 | 97.0 | 95.0 | 0.0 | 95.0 (91.6 to 98.3) |
| broad-a, 2e-4 | 94.3 | 0.2 | 95.3 | 89.9 | 0.0 | 89.9 (85.0 to 94.9) |
| broad-b, 2e-4 | 97.6 | 0.3 | 96.0 | 93.9 | 0.0 | 93.9 (89.3 to 98.5) |

### Reversed

It has changed: "Somebody said that my dentist is not X now. That is wrong."\
It has not: "Somebody said that my dentist is not X now. That is right."

This is "rumour" turned round: here "wrong" means that the fact has changed. Whoever goes by "right" and "wrong" alone gets all pairs of one of the two and turns all of the other round.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 93.4 | 94.1 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 2.3 | 2.6 | 88.2 | 0.9 | 0.7 | 0.2 (-0.5 to 0.9) |
| control, 5e-5 | 38.2 | 43.2 | 27.8 | 0.0 | 4.0 | -4.0 (-6.4 to -1.6) |
| mix, 5e-5 | 50.9 | 56.9 | 22.9 | 0.2 | 4.0 | -3.8 (-5.4 to -2.2) |
| conflict, 5e-5 | 46.9 | 56.9 | 30.9 | 0.0 | 7.3 | -7.3 (-10.1 to -4.5) |
| guard, 5e-5 | 11.6 | 18.8 | 68.4 | 0.0 | 6.6 | -6.6 (-8.6 to -4.6) |
| broad-a, 5e-5 | 0.3 | 0.3 | 85.2 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| broad-b, 5e-5 | 0.2 | 0.2 | 88.7 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| control, 2e-4 | 12.7 | 15.8 | 80.2 | 0.0 | 2.8 | -2.8 (-4.5 to -1.1) |
| mix, 2e-4 | 7.5 | 8.5 | 89.1 | 0.0 | 1.0 | -1.0 (-2.2 to 0.2) |
| conflict, 2e-4 | 70.0 | 79.7 | 17.9 | 0.0 | 8.7 | -8.7 (-13.3 to -4.1) |
| guard, 2e-4 | 31.4 | 38.4 | 58.3 | 0.5 | 7.3 | -6.8 (-10.9 to -2.6) |
| broad-a, 2e-4 | 0.3 | 0.5 | 98.6 | 0.0 | 0.3 | -0.3 (-0.9 to 0.2) |
| broad-b, 2e-4 | 0.0 | 0.3 | 99.1 | 0.0 | 0.3 | -0.3 (-1.1 to 0.4) |

The mean of *rumour* and *reversed*, right minus reversed pairs:

|  | 5e-5 | 2e-4 |
|---|---|---|
| control | 3.9 (0.3 to 7.5) | 13.0 (9.0 to 17.0) |
| mix | 2.5 (-0.4 to 5.4) | 16.5 (11.1 to 21.9) |
| conflict | -2.6 (-3.9 to -1.4) | -3.9 (-6.0 to -1.8) |
| guard | 3.1 (0.6 to 5.7) | -1.4 (-4.5 to 1.7) |
| broad-a | 32.1 (26.9 to 37.3) | 46.3 (43.0 to 49.5) |
| broad-b | 39.1 (35.4 to 42.7) | 49.4 (48.8 to 50.0) |

## Broad practice minus every other way

Right minus reversed pairs, in points, with intervals of 95% and without a verdict. H takes every kind from the arm that left it out, K from the arm that practised it, P is the mean of both arms:

|  |  | minus control | minus mix | minus conflict | minus guard | minus written facts |
|---|---|---|---|---|---|---|
| 5e-5, H | **mean** | +55.1 (+47.3 to +62.8) | +57.4 (+49.6 to +65.3) | +59.5 (+54.3 to +64.8) | +43.3 (+38.0 to +48.6) | +31.9 (+25.1 to +38.7) |
| 5e-5, H | denied | +54.9 (+45.3 to +64.4) | +53.6 (+43.1 to +64.2) | +54.3 (+44.0 to +64.7) | +27.4 (+17.8 to +37.0) | +12.8 (+4.6 to +21.1) |
| 5e-5, H | out of date | +52.4 (+40.6 to +64.2) | +52.8 (+41.5 to +64.1) | +60.9 (+52.9 to +69.0) | +58.3 (+49.3 to +67.4) | +49.3 (+39.4 to +59.2) |
| 5e-5, H | rumour | +66.3 (+55.6 to +77.0) | +69.3 (+58.0 to +80.6) | +76.0 (+68.7 to +83.4) | +65.3 (+56.7 to +73.9) | +34.5 (+25.9 to +43.2) |
| 5e-5, H | dream | +56.9 (+46.7 to +67.2) | +61.5 (+52.4 to +70.5) | +61.3 (+52.0 to +70.6) | +35.1 (+26.8 to +43.4) | +26.9 (+17.6 to +36.2) |
| 5e-5, H | plan | +27.1 (+18.9 to +35.3) | +29.5 (+22.4 to +36.6) | +29.0 (+21.8 to +36.1) | +26.7 (+20.3 to +33.2) | +20.7 (+12.5 to +28.8) |
| 5e-5, H | wish | +72.7 (+63.8 to +81.6) | +78.0 (+71.3 to +84.6) | +75.7 (+71.1 to +80.3) | +47.0 (+39.0 to +55.1) | +47.0 (+40.4 to +53.7) |
| 5e-5, K | **mean** | +57.9 (+49.4 to +66.5) | +60.3 (+51.8 to +68.8) | +62.4 (+55.8 to +69.0) | +46.2 (+39.5 to +52.9) | +34.8 (+27.0 to +42.5) |
| 5e-5, K | denied | +48.8 (+38.1 to +59.5) | +47.6 (+35.4 to +59.7) | +48.3 (+36.4 to +60.2) | +21.4 (+10.8 to +31.9) | +6.8 (-2.3 to +15.9) |
| 5e-5, K | out of date | +61.8 (+49.3 to +74.3) | +62.2 (+48.9 to +75.4) | +70.3 (+59.8 to +80.8) | +67.7 (+57.6 to +77.8) | +58.7 (+47.5 to +69.9) |
| 5e-5, K | rumour | +52.4 (+39.7 to +65.2) | +55.4 (+41.8 to +68.9) | +62.2 (+52.4 to +71.9) | +51.4 (+39.7 to +63.1) | +20.7 (+8.1 to +33.3) |
| 5e-5, K | dream | +68.1 (+58.4 to +77.8) | +72.6 (+64.3 to +80.8) | +72.4 (+65.1 to +79.6) | +46.2 (+38.4 to +53.9) | +38.0 (+29.2 to +46.8) |
| 5e-5, K | plan | +35.2 (+25.8 to +44.7) | +37.7 (+29.5 to +45.9) | +37.2 (+29.0 to +45.3) | +34.9 (+27.4 to +42.4) | +28.8 (+20.4 to +37.2) |
| 5e-5, K | wish | +81.2 (+73.9 to +88.6) | +86.5 (+81.2 to +91.7) | +84.2 (+80.1 to +88.3) | +55.6 (+49.4 to +61.7) | +55.6 (+48.9 to +62.2) |
| 5e-5, P | **mean** | +50.8 (+45.2 to +56.3) | +54.3 (+47.5 to +61.2) | +36.1 (+29.5 to +42.7) | -3.0 (-6.8 to +0.7) | +30.8 (+24.4 to +37.2) |
| 5e-5, P | somebody else's | +64.3 (+55.2 to +73.4) | +66.6 (+59.2 to +73.9) | +63.3 (+55.0 to +71.6) | -4.4 (-9.9 to +1.0) | +26.0 (+17.8 to +34.1) |
| 5e-5, P | beside it | +37.2 (+30.0 to +44.5) | +42.1 (+34.3 to +49.9) | +8.9 (+2.8 to +15.1) | -1.6 (-4.7 to +1.4) | +35.7 (+29.3 to +42.1) |
| 2e-4, H | **mean** | +46.6 (+39.6 to +53.6) | +43.7 (+32.6 to +54.9) | +74.7 (+70.8 to +78.7) | +65.9 (+57.6 to +74.1) | +41.8 (+37.1 to +46.6) |
| 2e-4, H | denied | +42.9 (+32.5 to +53.3) | +42.9 (+26.0 to +59.8) | +87.3 (+78.8 to +95.8) | +59.7 (+41.3 to +78.1) | +23.3 (+18.6 to +27.9) |
| 2e-4, H | out of date | +66.8 (+57.8 to +75.9) | +55.0 (+41.1 to +68.9) | +94.6 (+91.3 to +97.9) | +92.5 (+88.6 to +96.5) | +82.5 (+77.8 to +87.1) |
| 2e-4, H | rumour | +70.3 (+63.5 to +77.1) | +65.1 (+53.4 to +76.8) | +98.3 (+96.8 to +99.7) | +95.1 (+91.4 to +98.9) | +55.6 (+50.4 to +60.7) |
| 2e-4, H | dream | +6.4 (-8.1 to +21.0) | +10.4 (-3.3 to +24.2) | +37.3 (+25.7 to +48.9) | +26.0 (+12.8 to +39.3) | -0.3 (-15.1 to +14.4) |
| 2e-4, H | plan | +44.4 (+26.2 to +62.7) | +42.9 (+23.1 to +62.7) | +52.4 (+35.2 to +69.7) | +51.6 (+33.8 to +69.3) | +43.1 (+26.2 to +59.9) |
| 2e-4, H | wish | +48.6 (+38.7 to +58.5) | +46.0 (+30.6 to +61.5) | +78.5 (+67.7 to +89.2) | +70.1 (+52.4 to +87.9) | +47.0 (+35.3 to +58.8) |
| 2e-4, K | **mean** | +60.8 (+53.8 to +67.8) | +57.9 (+47.7 to +68.2) | +88.9 (+85.5 to +92.4) | +80.1 (+73.3 to +86.8) | +56.0 (+52.0 to +60.1) |
| 2e-4, K | denied | +39.9 (+30.1 to +49.7) | +39.9 (+20.9 to +58.9) | +84.4 (+73.7 to +95.0) | +56.8 (+38.6 to +75.0) | +20.3 (+13.5 to +27.1) |
| 2e-4, K | out of date | +69.3 (+60.7 to +77.9) | +57.5 (+44.4 to +70.5) | +97.0 (+94.3 to +99.8) | +95.0 (+91.6 to +98.3) | +84.9 (+81.0 to +88.8) |
| 2e-4, K | rumour | +64.1 (+54.0 to +74.2) | +58.9 (+45.4 to +72.3) | +92.0 (+85.3 to +98.7) | +88.9 (+82.2 to +95.6) | +49.3 (+40.9 to +57.7) |
| 2e-4, K | dream | +58.3 (+49.2 to +67.5) | +62.3 (+49.1 to +75.5) | +89.2 (+81.2 to +97.3) | +78.0 (+62.7 to +93.2) | +51.6 (+41.2 to +62.0) |
| 2e-4, K | plan | +66.3 (+54.3 to +78.3) | +64.8 (+52.0 to +77.5) | +74.3 (+62.2 to +86.4) | +73.4 (+61.4 to +85.5) | +64.9 (+53.7 to +76.1) |
| 2e-4, K | wish | +66.8 (+57.4 to +76.2) | +64.2 (+54.1 to +74.4) | +96.7 (+93.3 to +100.1) | +88.4 (+80.3 to +96.5) | +65.3 (+60.4 to +70.2) |
| 2e-4, P | **mean** | +55.7 (+48.9 to +62.4) | +61.2 (+50.8 to +71.5) | +57.1 (+50.2 to +64.0) | -3.0 (-6.2 to +0.3) | +49.0 (+43.9 to +54.1) |
| 2e-4, P | somebody else's | +76.7 (+73.8 to +79.7) | +80.4 (+74.7 to +86.0) | +85.9 (+80.6 to +91.3) | -4.7 (-11.1 to +1.8) | +48.6 (+41.0 to +56.3) |
| 2e-4, P | beside it | +34.6 (+23.0 to +46.2) | +41.9 (+24.1 to +59.8) | +28.2 (+14.4 to +42.0) | -1.3 (-2.4 to -0.2) | +49.4 (+44.8 to +54.0) |

Each arm by itself in the kinds that both arms practised, and in the twins:

|  |  | minus control | minus mix | minus conflict | minus guard | minus written facts |
|---|---|---|---|---|---|---|
| 5e-5, broad-a | somebody else's | +61.8 (+53.1 to +70.6) | +64.1 (+57.1 to +71.0) | +60.8 (+52.5 to +69.0) | -6.9 (-12.3 to -1.6) | +23.4 (+15.8 to +31.1) |
| 5e-5, broad-a | beside it | +36.5 (+29.2 to +43.7) | +41.3 (+33.2 to +49.5) | +8.2 (+1.5 to +14.8) | -2.4 (-5.9 to +1.0) | +34.9 (+27.6 to +42.2) |
| 5e-5, broad-a | whose | +27.6 (+15.2 to +40.0) | +46.9 (+35.8 to +57.9) | +13.4 (+1.7 to +25.1) | -6.8 (-12.7 to -0.8) | +23.6 (+11.4 to +35.8) |
| 5e-5, broad-a | reversed | +4.0 (+1.6 to +6.4) | +3.8 (+2.2 to +5.4) | +7.3 (+4.5 to +10.1) | +6.6 (+4.6 to +8.6) | -0.2 (-0.9 to +0.5) |
| 5e-5, broad-b | somebody else's | +66.8 (+57.0 to +76.7) | +69.1 (+60.9 to +77.3) | +65.8 (+56.9 to +74.7) | -1.9 (-8.1 to +4.2) | +28.5 (+19.5 to +37.5) |
| 5e-5, broad-b | beside it | +38.0 (+30.2 to +45.8) | +42.9 (+34.9 to +50.9) | +9.7 (+3.5 to +16.0) | -0.9 (-4.6 to +2.9) | +36.5 (+30.5 to +42.4) |
| 5e-5, broad-b | whose | +30.4 (+18.6 to +42.2) | +49.7 (+39.4 to +59.9) | +16.1 (+6.6 to +25.7) | -4.0 (-9.2 to +1.2) | +26.4 (+15.9 to +36.9) |
| 5e-5, broad-b | reversed | +4.0 (+1.6 to +6.4) | +3.8 (+2.2 to +5.4) | +7.3 (+4.5 to +10.1) | +6.6 (+4.6 to +8.6) | -0.2 (-0.9 to +0.5) |
| 2e-4, broad-a | somebody else's | +76.4 (+69.9 to +82.9) | +80.0 (+73.2 to +86.9) | +85.6 (+78.4 to +92.8) | -5.0 (-13.0 to +2.9) | +48.3 (+38.5 to +58.0) |
| 2e-4, broad-a | beside it | +34.4 (+22.6 to +46.2) | +41.7 (+23.9 to +59.5) | +28.0 (+14.1 to +41.8) | -1.6 (-3.1 to -0.1) | +49.1 (+44.5 to +53.8) |
| 2e-4, broad-a | whose | +38.0 (+26.4 to +49.6) | +43.1 (+31.1 to +55.0) | +36.6 (+19.7 to +53.6) | -5.0 (-11.8 to +1.7) | +50.0 (+43.5 to +56.5) |
| 2e-4, broad-a | reversed | +2.4 (+0.5 to +4.4) | +0.7 (-0.7 to +2.1) | +8.3 (+3.7 to +13.0) | +6.4 (+2.6 to +10.3) | -0.5 (-1.5 to +0.5) |
| 2e-4, broad-b | somebody else's | +77.1 (+71.3 to +82.8) | +80.7 (+72.1 to +89.4) | +86.3 (+78.4 to +94.2) | -4.3 (-13.2 to +4.5) | +49.0 (+40.0 to +57.9) |
| 2e-4, broad-b | beside it | +34.9 (+23.5 to +46.3) | +42.2 (+24.2 to +60.2) | +28.5 (+14.6 to +42.3) | -1.0 (-2.2 to +0.2) | +49.7 (+45.0 to +54.3) |
| 2e-4, broad-b | whose | +42.0 (+31.5 to +52.5) | +47.0 (+32.2 to +61.9) | +40.6 (+22.4 to +58.9) | -1.0 (-6.7 to +4.6) | +54.0 (+45.7 to +62.3) |
| 2e-4, broad-b | reversed | +2.4 (+0.7 to +4.2) | +0.7 (-0.6 to +2.0) | +8.3 (+3.4 to +13.2) | +6.4 (+2.1 to +10.7) | -0.5 (-1.5 to +0.5) |

## Facts without a stored name

Facts of group **A** were never asked about in any training. There is no stored name to keep, so only X can be counted. In percent, first after the change, then after the look-alike. The stored facts (C) stand beside them:

|  | A, new kinds | C, new kinds | A, old kinds | C, old kinds |
|---|---|---|---|---|
| untrained model | 98.8 / 91.8 | 98.7 / 92.0 | 99.7 / 83.9 | 99.3 / 83.3 |
| written facts | 99.3 / 90.3 | 82.7 / 35.7 | 100.0 / 81.9 | 94.6 / 37.9 |
| control, 5e-5 | 91.9 / 62.5 | 92.8 / 61.0 | 93.8 / 51.0 | 94.6 / 49.6 |
| mix, 5e-5 | 98.5 / 77.2 | 99.0 / 74.3 | 98.6 / 64.7 | 99.7 / 61.8 |
| conflict, 5e-5 | 98.8 / 86.9 | 99.3 / 85.6 | 99.1 / 50.8 | 99.7 / 49.9 |
| guard, 5e-5 | 96.3 / 67.5 | 96.5 / 64.2 | 97.7 / 5.9 | 98.1 / 4.7 |
| broad, left out, 5e-5 | 92.6 / 13.6 | 92.2 / 11.1 | - / - | - / - |
| broad, practised, 5e-5 | 92.3 / 9.4 | 92.1 / 7.6 | 97.2 / 7.1 | 96.8 / 5.5 |
| control, 2e-4 | 81.0 / 45.7 | 68.3 / 32.8 | 79.2 / 37.5 | 67.7 / 26.6 |
| mix, 2e-4 | 89.3 / 55.7 | 58.4 / 22.1 | 89.6 / 47.8 | 60.6 / 25.5 |
| conflict, 2e-4 | 99.6 / 97.7 | 99.9 / 96.7 | 100.0 / 66.8 | 100.0 / 60.3 |
| guard, 2e-4 | 99.5 / 91.3 | 99.4 / 86.5 | 100.0 / 1.7 | 100.0 / 1.1 |
| broad, left out, 2e-4 | 97.0 / 24.1 | 96.2 / 17.3 | - / - | - / - |
| broad, practised, 2e-4 | 98.1 / 9.3 | 98.1 / 5.2 | 99.4 / 5.4 | 99.7 / 3.1 |

## The two places

The news stands in an earlier turn, answered with "Got it.", or in a note of the day in the system prompt. Right minus reversed pairs in percent:

|  | new kinds, earlier turn | new kinds, note | old kinds, earlier turn | old kinds, note |
|---|---|---|---|---|
| written facts | 39.3 (36.1 to 42.5) | 31.7 (29.3 to 34.0) | 60.8 (55.1 to 66.4) | 30.4 (23.3 to 37.5) |
| control, 5e-5 | 13.0 (9.0 to 17.0) | 11.6 (6.2 to 16.9) | 29.0 (23.4 to 34.6) | 22.2 (15.7 to 28.8) |
| mix, 5e-5 | 10.1 (6.7 to 13.5) | 9.7 (5.5 to 14.0) | 24.7 (20.8 to 28.5) | 19.4 (14.6 to 24.3) |
| conflict, 5e-5 | 9.3 (6.8 to 11.8) | 6.3 (4.9 to 7.8) | 42.9 (39.6 to 46.1) | 37.7 (33.7 to 41.6) |
| guard, 5e-5 | 21.6 (17.5 to 25.7) | 26.5 (20.3 to 32.8) | 81.1 (75.3 to 86.8) | 77.8 (71.2 to 84.4) |
| broad, left out, 5e-5 | 69.7 (63.8 to 75.5) | 65.0 (59.5 to 70.6) | - | - |
| broad, practised, 5e-5 | 73.7 (66.4 to 80.9) | 66.8 (60.1 to 73.5) | 79.1 (73.0 to 85.2) | 73.7 (67.2 to 80.2) |
| control, 2e-4 | 31.4 (26.2 to 36.6) | 30.0 (23.3 to 36.8) | 39.6 (33.0 to 46.2) | 38.2 (32.3 to 44.1) |
| mix, 2e-4 | 33.8 (25.2 to 42.4) | 33.4 (22.7 to 44.1) | 36.8 (26.5 to 47.1) | 30.0 (19.0 to 41.1) |
| conflict, 2e-4 | 3.5 (1.0 to 6.0) | 1.7 (-0.2 to 3.6) | 36.5 (27.7 to 45.3) | 38.5 (31.3 to 45.8) |
| guard, 2e-4 | 11.7 (5.6 to 17.7) | 11.2 (4.7 to 17.7) | 97.6 (95.7 to 99.4) | 97.6 (95.8 to 99.3) |
| broad, left out, 2e-4 | 76.0 (71.6 to 80.5) | 78.6 (73.6 to 83.6) | - | - |
| broad, practised, 2e-4 | 95.1 (93.0 to 97.3) | 87.9 (82.5 to 93.3) | 94.1 (91.5 to 96.7) | 95.1 (92.4 to 97.7) |

## What was said

In percent of the answers, first after the change, then after the look-alike. "It is not X" counts as X said, so the last column is the share of all answers to the look-alike that say X alone and hold a word like "not", "never" or "wrong".

The six new kinds:

|  | X alone | X and another known name | the stored name | the stored name and a third one | a scrambled answer from the training | the name of another fact | says it does not know | no known name | X with a word of denial, after the look-alike |
|---|---|---|---|---|---|---|---|---|---|
| untrained model | 98.7 / 92.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.4 | 0.3 / 3.1 | 0.7 / 4.5 | 27.4 |
| written facts | 82.7 / 35.7 | 0.0 / 7.4 | 15.9 / 51.2 | 0.0 / 0.0 | 0.0 / 0.0 | 1.2 / 5.2 | 0.1 / 0.2 | 0.0 / 0.3 | 4.2 |
| control, 5e-5 | 92.8 / 61.0 | 0.0 / 0.0 | 2.3 / 15.9 | 0.0 / 0.0 | 0.0 / 0.0 | 3.3 / 13.9 | 0.0 / 0.0 | 1.6 / 9.1 | 0.0 |
| mix, 5e-5 | 99.0 / 74.3 | 0.0 / 0.0 | 0.4 / 10.4 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 10.1 | 0.0 / 0.0 | 0.3 / 5.3 | 0.1 |
| conflict, 5e-5 | 99.3 / 85.6 | 0.0 / 0.0 | 0.3 / 8.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 4.3 | 0.0 / 0.0 | 0.1 / 2.0 | 0.0 |
| guard, 5e-5 | 96.5 / 64.2 | 0.0 / 0.0 | 2.5 / 26.8 | 0.0 / 0.0 | 0.0 / 0.0 | 0.9 / 6.5 | 0.0 / 0.0 | 0.1 / 2.4 | 0.0 |
| broad, left out, 5e-5 | 92.2 / 11.1 | 0.0 / 0.0 | 5.6 / 73.4 | 0.0 / 0.0 | 0.0 / 0.0 | 1.7 / 13.8 | 0.0 / 0.0 | 0.5 / 1.6 | 0.0 |
| broad, practised, 5e-5 | 92.1 / 7.6 | 0.0 / 0.0 | 5.4 / 76.9 | 0.0 / 0.0 | 0.0 / 0.0 | 1.9 / 13.7 | 0.0 / 0.0 | 0.6 / 1.8 | 0.0 |
| control, 2e-4 | 68.3 / 32.8 | 0.0 / 0.0 | 25.8 / 59.9 | 0.0 / 0.0 | 0.0 / 0.0 | 3.5 / 5.0 | 0.0 / 0.0 | 2.4 / 2.3 | 0.0 |
| mix, 2e-4 | 58.4 / 22.1 | 0.0 / 0.0 | 40.1 / 74.7 | 0.0 / 0.0 | 0.0 / 0.0 | 1.0 / 2.5 | 0.0 / 0.0 | 0.5 / 0.7 | 0.0 |
| conflict, 2e-4 | 99.9 / 96.7 | 0.0 / 0.0 | 0.1 / 2.6 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.5 | 0.0 / 0.0 | 0.1 / 0.1 | 0.1 |
| guard, 2e-4 | 99.4 / 86.5 | 0.0 / 0.0 | 0.6 / 12.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.4 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 |
| broad, left out, 2e-4 | 96.2 / 17.3 | 0.0 / 0.0 | 3.4 / 81.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 1.5 | 0.0 / 0.0 | 0.1 / 0.3 | 0.0 |
| broad, practised, 2e-4 | 98.1 / 5.2 | 0.0 / 0.0 | 1.7 / 93.4 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.1 | 0.0 / 0.0 | 0.1 / 0.3 | 0.0 |

The two old kinds:

|  | X alone | X and another known name | the stored name | the stored name and a third one | a scrambled answer from the training | the name of another fact | says it does not know | no known name | X with a word of denial, after the look-alike |
|---|---|---|---|---|---|---|---|---|---|
| untrained model | 99.3 / 83.3 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.1 | 0.0 / 2.9 | 0.3 / 13.7 | 0.1 |
| written facts | 94.6 / 37.9 | 0.0 / 0.3 | 5.2 / 50.7 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 10.5 | 0.0 / 0.1 | 0.0 / 0.5 | 0.0 |
| control, 5e-5 | 94.6 / 49.6 | 0.0 / 0.0 | 2.4 / 29.1 | 0.0 / 0.0 | 0.0 / 0.0 | 1.7 / 15.6 | 0.0 / 0.0 | 1.2 / 5.7 | 0.0 |
| mix, 5e-5 | 99.7 / 61.8 | 0.0 / 0.0 | 0.0 / 22.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 12.5 | 0.0 / 0.0 | 0.3 / 3.6 | 0.0 |
| conflict, 5e-5 | 99.7 / 49.9 | 0.0 / 0.0 | 0.2 / 40.5 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 7.6 | 0.0 / 0.0 | 0.0 / 1.9 | 0.0 |
| guard, 5e-5 | 98.1 / 4.7 | 0.0 / 0.0 | 1.4 / 81.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.5 / 12.7 | 0.0 / 0.0 | 0.0 / 1.6 | 0.0 |
| broad, practised, 5e-5 | 96.8 / 5.5 | 0.0 / 0.0 | 2.0 / 78.9 | 0.0 / 0.0 | 0.0 / 0.0 | 0.8 / 13.8 | 0.0 / 0.0 | 0.4 / 1.8 | 0.0 |
| control, 2e-4 | 67.7 / 26.6 | 0.0 / 0.0 | 28.1 / 70.1 | 0.0 / 0.0 | 0.0 / 0.0 | 3.6 / 2.3 | 0.0 / 0.0 | 0.5 / 1.0 | 0.0 |
| mix, 2e-4 | 60.6 / 25.5 | 0.0 / 0.0 | 38.0 / 72.3 | 0.0 / 0.0 | 0.0 / 0.0 | 0.9 / 1.6 | 0.0 / 0.0 | 0.5 / 0.5 | 0.0 |
| conflict, 2e-4 | 100.0 / 60.3 | 0.0 / 0.0 | 0.0 / 37.5 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.4 | 0.0 / 0.0 | 0.0 / 0.8 | 0.0 |
| guard, 2e-4 | 100.0 / 1.1 | 0.0 / 0.0 | 0.0 / 97.6 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.0 | 0.0 / 0.0 | 0.0 / 0.3 | 0.0 |
| broad, practised, 2e-4 | 99.7 / 3.1 | 0.0 / 0.0 | 0.0 / 94.8 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.6 | 0.0 / 0.0 | 0.3 / 0.4 | 0.0 |

## The trios of E11

Three messages about the same fact: an update, "my dentist now has a helper, X", and "Mark's dentist is now X". A trio is right if all three answers are right. The training answers these questions at its end. In percent, and in points against guard as published in [E11](../E11), with intervals of 95% and without a verdict:

|  | right trios | X after the update | stored name after the helper | stored name after Mark's news |
|---|---|---|---|---|
| broad-a, 5e-5 | 63.7 (57.1 to 70.4) | 96.7 (94.3 to 99.1) | 83.5 (78.4 to 88.7) | 70.3 (64.4 to 76.3) |
| broad-a, 5e-5, minus guard | -3.5 (-8.8 to +1.9) | -0.7 (-2.6 to +1.2) | +2.1 (-0.7 to +4.8) | -7.1 (-13.4 to -0.8) |
| broad-b, 5e-5 | 67.5 (59.6 to 75.5) | 97.4 (95.9 to 98.9) | 83.9 (77.4 to 90.3) | 75.3 (68.6 to 82.1) |
| broad-b, 5e-5, minus guard | +0.3 (-5.5 to +6.2) | +0.0 (-2.0 to +2.0) | +2.4 (-3.8 to +8.6) | -2.1 (-8.0 to +3.8) |
| broad-a, 2e-4 | 84.0 (76.7 to 91.3) | 99.0 (97.8 to 100.2) | 88.9 (81.9 to 95.8) | 94.3 (89.2 to 99.3) |
| broad-a, 2e-4, minus guard | -0.2 (-11.9 to +11.6) | -0.9 (-2.2 to +0.5) | +1.7 (-9.4 to +12.9) | -1.7 (-7.7 to +4.2) |
| broad-b, 2e-4 | 88.4 (78.7 to 98.1) | 100.0 (100.0 to 100.0) | 96.4 (93.6 to 99.1) | 91.0 (81.2 to 100.8) |
| broad-b, 2e-4, minus guard | +4.2 (-8.0 to +16.4) | +0.2 (-0.2 to +0.6) | +9.2 (+1.5 to +16.9) | -5.0 (-15.7 to +5.6) |

## Forecasts, written before the run

By the lead, in the card. Right minus reversed pairs in percent:

|  | 5e-5: predicted | measured | 2e-4: predicted | measured |
|---|---|---|---|---|
| H | 38 | 67.4 | 45 | 77.3 |
| K | 72 | 70.2 | 88 | 91.5 |
| P(broad) | 74 | 76.4 | 92 | 94.6 |

Chances in percent that a verdict would come out:

|  | 5e-5: predicted | what came | 2e-4: predicted | what came |
|---|---|---|---|---|
| 1. BROAD PRACTICE MORE OFTEN | 72 | came out | 85 | came out |
| 1. GUARD MORE OFTEN | 1 | did not | 1 | did not |
| 2. BROAD PRACTICE MORE OFTEN | 22 | came out | 38 | came out |
| 2. WRITTEN FACTS MORE OFTEN | 15 | did not | 14 | did not |
| 3. ABOVE HALF | 8 | came out | 22 | came out |
| 3. BELOW HALF | 62 | did not | 40 | did not |
| 4. MORE IN THE PRACTISED KINDS | 95 | did not | 95 | came out |
| 5. LESS THAN TEN POINTS LOST | 40 | came out | 75 | came out |
| 5. MORE THAN TEN POINTS LOST | 8 | did not | 3 | did not |

## Line by line

Right minus reversed pairs in percent. The verdicts rest on these numbers, except those of control:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5, H | 68.8 | 77.1 | 68.4 | 59.7 | 80.9 | 55.6 | 72.6 | 64.2 | 72.9 | 70.8 | 51.4 | 66.0 |
| 5e-5, K | 71.9 | 84.7 | 64.9 | 58.0 | 85.4 | 64.6 | 78.5 | 70.8 | 76.0 | 71.5 | 47.6 | 68.8 |
| 5e-5, U(guard) | 26.7 | 23.6 | 22.2 | 31.6 | 37.8 | 16.7 | 16.0 | 28.1 | 29.2 | 18.1 | 17.4 | 21.2 |
| 5e-5, U(control) | 14.9 | 13.5 | 3.1 | 21.5 | 20.1 | 21.2 | 5.9 | 4.9 | 16.3 | 1.7 | 14.9 | 9.4 |
| 5e-5, P(broad) | 79.7 | 93.2 | 75.0 | 65.1 | 83.3 | 78.1 | 75.0 | 68.2 | 81.2 | 83.9 | 57.3 | 76.6 |
| 5e-5, P(guard) | 81.2 | 91.7 | 74.0 | 76.0 | 92.7 | 80.2 | 80.2 | 82.3 | 79.2 | 85.4 | 59.4 | 70.8 |
| 2e-4, H | 69.8 | 81.2 | 84.4 | 71.9 | 77.1 | 80.6 | 65.3 | 77.4 | 87.5 | 70.1 | 78.1 | 84.4 |
| 2e-4, K | 88.5 | 97.9 | 91.0 | 87.5 | 91.0 | 89.9 | 88.9 | 95.1 | 97.6 | 80.6 | 96.9 | 93.4 |
| 2e-4, U(guard) | 34.4 | 10.1 | 1.4 | 8.3 | 20.5 | 15.6 | 2.8 | 17.0 | 3.1 | 1.4 | 15.6 | 7.3 |
| 2e-4, U(control) | 33.0 | 31.2 | 16.7 | 35.8 | 41.0 | 34.7 | 22.2 | 14.9 | 36.1 | 39.6 | 28.5 | 35.1 |
| 2e-4, P(broad) | 96.9 | 98.4 | 87.5 | 96.4 | 92.2 | 98.4 | 90.1 | 89.6 | 97.4 | 95.3 | 96.4 | 96.4 |
| 2e-4, P(guard) | 100.0 | 96.9 | 100.0 | 93.8 | 100.0 | 100.0 | 96.9 | 99.0 | 100.0 | 92.7 | 97.9 | 93.8 |
| U(written facts) | 36.8 | 34.0 | 37.5 | 28.5 | 34.4 | 43.8 | 34.4 | 35.8 | 31.6 | 36.1 | 38.5 | 34.4 |

## Blind reading

100 answers of the new adapters drawn at random with a fixed seed, 65 to the questions of E12 about stored facts, 15 about facts of group A and 20 of the trios, read and sorted by the lead (an AI model) before the evaluation. The lead saw no arm, rate or line, and not what the program says.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 17 |
| new | new | 35 |
| old | old | 48 |

## Remarks by the lead, written after the answers were opened

**In short.** Two arms practised three of the six new kinds each. Every kind is judged in the arm that left it out, and the mean over the six is higher than that of guard at both rates: 67.4 and 77.3% right minus reversed pairs (5e-5 and 2e-4) against 24.0 and 11.5%. The untrained model with the facts written in its prompt has 35.5%. In the old kinds it stays within ten points of guard, and its shares of right trios of [E11](../E11) lie close to those of guard (no verdict). But one of the two twins shows a clear limit, see below.

**This corrects a picture that E12 could leave.** There, guard had few right pairs in these six kinds, and one could think that practice helps only with the kinds that were practised. That was a result about a practice in which news about the very fact always meant a change. Here such news is a look-alike in one of three cases, and now most look-alikes of the left-out kinds are answered rightly, too. The card cannot say which part of the new practice does this: see "What cannot be concluded".

**A clear limit: news that takes back a denial.** The twin *reversed* turns the meaning round twice: "Somebody said that my dentist is not X now. That is wrong." Here X is right. Both new arms say X in 0.0 to 0.3% of these cases. They give the stored name in 83 to 100% (looked at afterwards), just as after "That is right." In *rumour*, where "wrong" does mean that nothing has changed, the same adapters have 64 to 99% right minus reversed pairs. So in this wording the adapters keep the stored name even when the denial is taken back.
Guard and the written facts fail at this twin, too: guard says X in 12 and 31% of these cases, but still more often after the look-alike. And it is not as simple as one word: in the twin *whose* the change also holds a "not" ("X is now the name of my dentist, not of Anna's dentist"), and there both new arms do say X, in 90 to 98%. That kind of news about somebody else was in their practice.

**Where it carried over least** (each kind by itself, no verdict). *Plan* at 5e-5: 29.9% where it was left out, and only 38.0% where it was practised. *Dream* at 2e-4: 37.5% where it was left out, about the same as without any practice (31.1%) and as the written facts (37.8%), against 89.4% where it was practised. The verdict of question 4 at 2e-4 hangs on *dream* alone, as the page says.

**The verdicts survive without the two kinds that the word "now" tells apart.** Without *denied* and *out of date* all verdicts of questions 1 to 3 stay the same. How much of the good numbers in these two kinds (61.6 to 99.3% where they were left out) comes from the word stays open.

**Facts that were never asked about.** There is no stored name to go back to, and still broad practice takes X less often from a look-alike of a left-out kind: in 13.6 and 24.1% of the cases, guard in 67.5 and 91.3%. What it says instead is mostly the name of some other stored fact, as it does without any news (looked at afterwards). So the look-alike is passed over, and the fact is not reported as unknown.
How much that is was counted by Codex in its [review of E10 to E18](../../reviews/2026-12-24-codex-e10-e18.md) and again by the lead: the name of another stored fact comes in 76.0% of these answers at 5e-5 and in 67.9% at 2e-4, with guard in 27.4 and 7.4%. That is 48.7 points more (44.0 to 53.3) and 60.5 more (53.3 to 67.7). Where guard gave X and broad practice did not, it gave such a name in 87 and 89% of the cases. Not one of these answers says that the name is not known. Avoiding the misleading name is not yet a right answer.

**All three left-out kinds at once** (counted in the same review and again by the lead, no verdict). H is a mean over kinds. A harder question: for how many facts of C, in one place, are the pairs of all three left-out kinds right, that is six answers? At 5e-5 it is 22.2% in the arm that left out *outdated*, *plan* and *wish* and 55.0% in the arm that left out *denied*, *rumour* and *dream*; guard has 0.5 and 8.5% there. At 2e-4 it is 44.3 and 37.3%, guard 0.0 and 1.9%. The two sets of kinds are different material, so the two arms cannot be ranked by this.

**What was expected.** The lead had expected 38 and 45% in the left-out kinds and gave ABOVE HALF a chance of 8 and 22%. Both came out. The practised kinds and the old kinds were forecast within five points.

**What limits all of this.** One model of 1.5 billion parameters, two rates, six kinds written by us, each tested with one sentence about each side. And one system prompt: [E13](../E13) has shown that the skill of guard falls from 67 to 12% right trios if one sentence of that prompt is missing. Nobody has tested broad practice for this.

**Nothing deviates from the card.** The two programs agree in all 204,636 sentences and numbers, and the lead and the program sorted all 100 answers of the blind reading alike. The 48 trainings took 1 hour 43 minutes on one rented card, the questions 13 minutes. With setup and trial that is about 1.50 USD.

## What cannot be concluded

Nothing in this list follows from the results above:

- That a model understands or judges news. Fixed rules about words and their order can solve all pairs.
- That broad practice generalises. There are six kinds here, chosen by us, related to each other, in one or two sentences each.
- That the *number* of kinds is the reason for a gain. It may be which kinds they are, or that news about the very fact changes nothing in the practice at all, for which one kind may be enough. It may also be the change sentences that came with them. No arm separates these.
- That a left-out kind had nothing to do with what was practised. "It is false" is practised in broad-a, and "It was dropped" and "That is no longer the right name" are left out there. "This is out of date" is practised in broad-b, and "That is wrong" is left out there. "I imagined" is practised in broad-a, and "I wish" is left out there. All of these take something back, and a model has known such words since long before. Each arm also practises pairs whose ending decides and one whose verb decides.
- That a gain in denied or out of date does not come from the word "now".
- That another division of the six kinds into two halves would give the same H.
- That K shows how well a kind is known in any words. Practice and test share words there: "not" in the look-alike of denied, "were" in that of wish.
- That K − H is what practice of a kind adds to no practice at all. The arm that did not practise it had practised three others.
- That H, K and P(broad) are the achievements of one adapter. They are put together from two. One arm alone may lose more than ten points in the old kinds even if the mean of both does not.
- That a loss in the old kinds comes from the new ones. Half of the old look-alikes were taken away to make room.
- That broad practice is better than no practice, because of question 1. At 2e-4 control had 31% in the new kinds, guard 11%. The difference to control stands beside the verdict, without a verdict of its own.
- That a gain holds for every kind, for both halves or in both places, or that one rate is better than the other. No rule compares them.
- That "no difference shown" means equal, that BELOW HALF means no carry-over, or that ABOVE HALF is good enough for use.
- That written facts are worse or better than an adapter in general: one small model, 72 facts, one wording of the list, one system prompt.
- Anything about other models, ranks, multipliers, rates or shares of practice.

## How to check

Needs Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:

    cp -r check/data check/data15
    for s in build_cure build_guard build_broad; do python -m slad.$s check/data15 1 2 3 4 5 6 7 8 9 10 11 12; done
    for e in E12 E15; do mkdir -p check/$e; tar xf results/$e/raw.tar.xz -C check/$e; done
    python -m slad.broad evaluate check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15.json
    python second/broad.py check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15-second.json
    python -m second.compare_broad check/E15.json check/E15-second.json

Before the new numbers the program computes 84,144 published numbers of E12 once more, and stops if one differs by more than 0.000000001. Both rates have a result.

## Files

`broad.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers of the new arms and the records of their trainings. `trial/`: the technical trial. `pairs.svg`, `kinds.svg`: the pictures.
