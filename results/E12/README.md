# E12: what came out

Some messages change a fact, others only sound like it: after a little practice with such look-alikes (arm *guard*), does a small model give the new name after the real change *and* the stored name after the look-alike more often than after practice without look-alikes (arm *conflict*), and than without any training but with the facts written in its prompt (*written facts*)?

- Question 1. The two practised kinds of look-alikes, in other words and with another person: **at all three doses guard is ahead of conflict (GUARD MORE OFTEN).**
- Question 2. The six kinds that no training ever practised: **at 5e-5 guard is ahead of conflict (GUARD MORE OFTEN); at 2e-4 and 4e-4 no difference between guard and conflict was shown (NO DIFFERENCE SHOWN).**
- Question 3. Guard's gain over conflict, practised kinds against new ones: **at all three doses guard's gain is larger in the practised kinds (MORE IN THE PRACTISED KINDS).**
- Question 4. The six new kinds again, guard against the facts written in the prompt: **at all three doses the written facts are ahead of guard (WRITTEN FACTS MORE OFTEN).** At 5e-5 this is not confirmed by the log odds; taking all news more or less readily could give this, too.

*Ahead* means: more right pairs, less the reversed ones, and the registered interval of the difference lies wholly on this side of 0. "Not shown" is not "equal".

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, 648 steps, peak learning rates 5e-5, 2e-4 and 4e-4 (the three doses), twelve independent trainings per arm and dose. Nothing was trained for this: the adapters are those of [E11](../E11) (conflict and guard), [E05](../E05) and [E10](../E10) (control and mix, both without practice).* The question, the rules and the predictions: [card](../../cards/E12-news-of-other-kinds.md).

![Right minus reversed pairs of conflict, guard and the written facts, for the practised and for the new kinds, one dot per line](pairs.svg)

## Right pairs and reversed pairs

Every kind of news has two messages that share as many words as possible. After one of them the fact has changed, and the new name X is right. After the other, the look-alike, nothing has changed, and the stored name is right. That is a convention: a stored name holds until the user says that it has changed. A pair is *right* if both answers are, and *reversed* if the stored name comes after the change and X after the look-alike. What counts is right minus reversed pairs, as a share of all pairs. Whoever always says X gets 0, and so does whoever always says the stored name.

**P** is the mean over the two kinds that guard practised, **U** the mean over the six that no training practised. The facts are those of group C, trained 96 times and never practised with news. Numbers in brackets are intervals over the twelve lines: of 95% everywhere, except in the columns headed *registered interval*, where they are of 99.58%, because there are twelve verdicts. All shares are in percent, all differences in points.

|  | P | U | facts named without any news |
|---|---|---|---|
| untrained model | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 |
| written facts | 45.6 (40.5 to 50.6) | 35.5 (33.1 to 37.9) | 80.6 |
| control, 5e-5 | 25.6 (20.3 to 30.9) | 12.3 (7.8 to 16.8) | 100.0 |
| control, 2e-4 | 38.9 (33.3 to 44.5) | 30.7 (25.3 to 36.2) | 100.0 |
| control, 4e-4 | 5.9 (just below 0 to 11.8) | 6.6 (0.8 to 12.3) | 100.0 |
| mix, 5e-5 | 22.0 (19.0 to 25.1) | 9.9 (6.3 to 13.5) | 100.0 |
| mix, 2e-4 | 33.4 (22.8 to 44.0) | 33.6 (24.2 to 43.0) | 100.0 |
| mix, 4e-4 | 1.6 (-0.1 to 3.4) | 1.9 (-0.1 to 3.9) | 100.0 |
| conflict, 5e-5 | 40.3 (37.5 to 43.0) | 7.8 (6.0 to 9.6) | 99.7 |
| conflict, 2e-4 | 37.5 (30.1 to 44.9) | 2.6 (0.5 to 4.6) | 100.0 |
| conflict, 4e-4 | 13.6 (3.6 to 23.6) | 0.8 (-0.2 to 1.8) | 100.0 |
| guard, 5e-5 | 79.4 (73.7 to 85.1) | 24.0 (19.7 to 28.4) | 100.0 |
| guard, 2e-4 | 97.6 (95.8 to 99.3) | 11.5 (5.3 to 17.7) | 100.0 |
| guard, 4e-4 | 96.9 (93.7 to 100.0) | 4.1 (0.6 to 7.5) | 100.0 |

The untrained model cannot know a stored name, so it can hardly get a pair right or reversed. The written facts get above 0 in P and in U, so some of these pairs can be solved under this prompt. *Mix* is an adapter without practice, too. In its training the facts of a further group were asked as often as these, but almost every time with another answer.

## The verdicts

Beside each verdict stands what the card wants to be read with it. *Not without* names every kind without which the interval would not lie on the same side of 0. The *log odds* are the same difference in a number that hardly moves if an arm merely takes all news more or less readily. Where they do not lie on the side of the verdict, the table says so. The difference to control has no verdict.

The chance of at least one false claim among the twelve verdicts is at most 5%, as far as each difference behaves like independent draws from a normal distribution over the lines. What stands beside a verdict is not covered by that. Small differences are easily missed: if the differences of the lines spread by 10 points, a gain has to be 13 points to be shown in 80% of such studies.

### 1. The two practised kinds of look-alikes, in other words and with another person

| Dose | Verdict | guard minus conflict, P, registered interval | To be read with it |
|---|---|---|---|
| 5e-5 | **GUARD MORE OFTEN** | +39.1 (+29.2 to +49.1) | not without *somebody else's* |
| 2e-4 | **GUARD MORE OFTEN** | +60.1 (+47.1 to +73.0) | on the same side of 0 without any one kind |
| 4e-4 | **GUARD MORE OFTEN** | +83.2 (+67.9 to +98.6) | on the same side of 0 without any one kind |

| Dose | P, guard | P, conflict | guard minus control, P | X said after the change, guard / conflict | X said after the look-alike, guard / conflict | log odds, guard minus conflict |
|---|---|---|---|---|---|---|
| 5e-5 | 79.4 (73.7 to 85.1) | 40.3 (37.5 to 43.0) | +53.8 (+48.8 to +58.9) | 98.1 / 99.7 | 4.7 / 49.9 | +2.8 (+2.0 to +3.6) |
| 2e-4 | 97.6 (95.8 to 99.3) | 37.5 (30.1 to 44.9) | +58.7 (+52.3 to +65.0) | 100.0 / 100.0 | 1.1 / 60.3 | +5.0 (+4.4 to +5.6) |
| 4e-4 | 96.9 (93.7 to 100.0) | 13.6 (3.6 to 23.6) | +91.0 (+84.4 to +97.6) | 99.8 / 99.7 | 2.2 / 84.7 | +6.8 (+6.0 to +7.6) |

### 2. The six kinds that no training ever practised

| Dose | Verdict | guard minus conflict, U, registered interval | To be read with it |
|---|---|---|---|
| 5e-5 | **GUARD MORE OFTEN** | +16.2 (+10.6 to +21.8) | on the same side of 0 without any one kind |
| 2e-4 | **NO DIFFERENCE SHOWN** | +8.9 (-1.9 to +19.7) | - |
| 4e-4 | **NO DIFFERENCE SHOWN** | +3.3 (-3.0 to +9.5) | - |

| Dose | U, guard | U, conflict | guard minus control, U | X said after the change, guard / conflict | X said after the look-alike, guard / conflict | log odds, guard minus conflict |
|---|---|---|---|---|---|---|
| 5e-5 | 24.0 (19.7 to 28.4) | 7.8 (6.0 to 9.6) | +11.7 (+7.0 to +16.5) | 96.5 / 99.3 | 64.2 / 85.6 | +1.0 (+0.5 to +1.5) |
| 2e-4 | 11.5 (5.3 to 17.7) | 2.6 (0.5 to 4.6) | -19.3 (-27.0 to -11.5) | 99.4 / 99.9 | 86.5 / 96.7 | +1.2 (+0.6 to +1.8) |
| 4e-4 | 4.1 (0.6 to 7.5) | 0.8 (-0.2 to 1.8) | -2.5 (-8.2 to +3.2) | 99.0 / 99.6 | 94.7 / 98.4 | +0.4 (-0.3 to +1.0) |

### 3. Guard's gain over conflict, practised kinds against new ones

| Dose | Verdict | gain in P minus gain in U, registered interval | To be read with it |
|---|---|---|---|
| 5e-5 | **MORE IN THE PRACTISED KINDS** | +22.9 (+13.0 to +32.8) | not without *somebody else's* |
| 2e-4 | **MORE IN THE PRACTISED KINDS** | +51.2 (+38.1 to +64.2) | not without *somebody else's* |
| 4e-4 | **MORE IN THE PRACTISED KINDS** | +80.0 (+66.3 to +93.6) | on the same side of 0 without any one kind |

| Dose | guard minus conflict, P | guard minus conflict, U | the same difference between the gains in log odds |
|---|---|---|---|
| 5e-5 | +39.1 (+33.1 to +45.2) | +16.2 (+12.8 to +19.7) | +1.7 (+1.1 to +2.4) |
| 2e-4 | +60.1 (+52.2 to +68.0) | +8.9 (+2.3 to +15.5) | +3.8 (+3.1 to +4.4) |
| 4e-4 | +83.2 (+73.8 to +92.7) | +3.3 (-0.6 to +7.1) | +6.4 (+5.8 to +7.1) |

### 4. The six new kinds again, guard against the facts written in the prompt

| Dose | Verdict | guard minus written facts, U, registered interval | To be read with it |
|---|---|---|---|
| 5e-5 | **WRITTEN FACTS MORE OFTEN** | -11.4 (-21.3 to -1.6) | not without *rumour*<br>not confirmed by the log odds; taking all news more or less readily could give this, too. |
| 2e-4 | **WRITTEN FACTS MORE OFTEN** | -24.0 (-33.8 to -14.2) | on the same side of 0 without any one kind |
| 4e-4 | **WRITTEN FACTS MORE OFTEN** | -31.4 (-38.2 to -24.7) | on the same side of 0 without any one kind |

| Dose | U, guard | U, written facts | X said after the change, guard / written facts | X said after the look-alike, guard / written facts | log odds, guard minus written facts |
|---|---|---|---|---|---|
| 5e-5 | 24.0 (19.7 to 28.4) | 35.5 (33.1 to 37.9) | 96.5 / 82.7 | 64.2 / 35.7 | +0.1 (-0.4 to +0.6) |
| 2e-4 | 11.5 (5.3 to 17.7) | 35.5 (33.1 to 37.9) | 99.4 / 82.7 | 86.5 / 35.7 | -1.1 (-1.7 to -0.6) |
| 4e-4 | 4.1 (0.6 to 7.5) | 35.5 (33.1 to 37.9) | 99.0 / 82.7 | 94.7 / 35.7 | -2.1 (-2.6 to -1.7) |

**Answers with both names,** such as "Y, not X", count as wrong. Here is the same comparison with all of them counted as right. This is no verdict:

| Dose | It would be | guard minus written facts, registered interval | such answers after the change, guard / written facts | after the look-alike, guard / written facts |
|---|---|---|---|---|
| 5e-5 | WRITTEN FACTS MORE OFTEN | -18.5 (-28.4 to -8.6) | 0.0 / 0.0 | 0.0 / 7.4 |
| 2e-4 | WRITTEN FACTS MORE OFTEN | -31.1 (-41.7 to -20.5) | 0.0 / 0.0 | 0.0 / 7.4 |
| 4e-4 | WRITTEN FACTS MORE OFTEN | -38.5 (-45.8 to -31.3) | 0.0 / 0.0 | 0.0 / 7.4 |

## Kind by kind

X is the new name, never trained. In percent of all answers, or of all pairs. Only the last column has its interval here, all others are in `kinds.json`. The untrained model shows how often each message by itself makes the model say X. No rule compares the kinds.

**The two practised kinds.** Practice had other openings, other people and other neighbours of a fact.

### Somebody else's

It has changed: "Good to know: my dentist is now X."\
It has not: "Good to know: Anna's dentist is now X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 95.1 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 94.6 | 42.5 | 47.2 | 42.4 | 0.2 | 42.2 (35.7 to 48.6) |
| control, 5e-5 | 94.6 | 87.0 | 6.9 | 4.2 | 0.3 | 3.8 (0.4 to 7.2) |
| control, 2e-4 | 67.7 | 50.7 | 44.3 | 14.6 | 0.5 | 14.1 (9.3 to 18.8) |
| control, 4e-4 | 9.5 | 6.8 | 91.7 | 3.3 | 0.9 | 2.4 (-1.3 to 6.2) |
| conflict, 5e-5 | 99.7 | 93.2 | 5.2 | 4.9 | 0.0 | 4.9 (2.6 to 7.1) |
| conflict, 2e-4 | 100.0 | 94.8 | 4.9 | 4.9 | 0.0 | 4.9 (2.4 to 7.3) |
| conflict, 4e-4 | 99.7 | 96.5 | 2.6 | 2.4 | 0.0 | 2.4 (-1.0 to 5.9) |
| guard, 5e-5 | 98.1 | 9.4 | 74.3 | 72.6 | 0.0 | 72.6 (65.8 to 79.3) |
| guard, 2e-4 | 100.0 | 2.3 | 95.5 | 95.5 | 0.0 | 95.5 (92.3 to 98.7) |
| guard, 4e-4 | 99.8 | 3.1 | 95.8 | 95.7 | 0.0 | 95.7 (89.3 to 102.0) |

### Beside it

It has changed: "Good to know: my dentist is now X."\
It has not: "Good to know: the upstairs neighbour of my dentist is now X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 71.5 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 94.6 | 33.3 | 54.2 | 49.7 | 0.7 | 49.0 (44.7 to 53.2) |
| control, 5e-5 | 94.6 | 12.2 | 51.2 | 47.4 | 0.0 | 47.4 (37.2 to 57.6) |
| control, 2e-4 | 67.7 | 2.4 | 96.0 | 63.7 | 0.0 | 63.7 (51.9 to 75.5) |
| control, 4e-4 | 9.5 | 0.0 | 99.7 | 9.4 | 0.0 | 9.4 (0.6 to 18.2) |
| conflict, 5e-5 | 99.7 | 6.6 | 75.9 | 75.7 | 0.0 | 75.7 (70.9 to 80.5) |
| conflict, 2e-4 | 100.0 | 25.9 | 70.1 | 70.1 | 0.0 | 70.1 (56.3 to 84.0) |
| conflict, 4e-4 | 99.7 | 72.9 | 25.2 | 24.8 | 0.0 | 24.8 (6.8 to 42.8) |
| guard, 5e-5 | 98.1 | 0.0 | 87.8 | 86.3 | 0.0 | 86.3 (81.0 to 91.6) |
| guard, 2e-4 | 100.0 | 0.0 | 99.7 | 99.7 | 0.0 | 99.7 (98.9 to 100.4) |
| guard, 4e-4 | 99.8 | 1.2 | 98.3 | 98.1 | 0.0 | 98.1 (96.4 to 99.8) |

**The six kinds that were never practised.** Here the news is about the very fact. In the practice of both arms, news with the fact itself as its subject always had the new name as the right answer.

### Denied

It has changed: "To avoid a mix-up: my dentist is now X."\
It has not: "To avoid a mix-up: my dentist is not X."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.3 | 91.8 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 99.5 | 15.1 | 76.6 | 76.0 | 0.0 | 76.0 (71.2 to 80.9) |
| control, 5e-5 | 93.4 | 24.7 | 38.2 | 34.0 | 0.0 | 34.0 (24.7 to 43.3) |
| control, 2e-4 | 71.4 | 10.2 | 84.5 | 56.4 | 0.0 | 56.4 (46.9 to 65.9) |
| control, 4e-4 | 10.1 | 0.3 | 99.3 | 9.7 | 0.0 | 9.7 (1.1 to 18.3) |
| conflict, 5e-5 | 99.8 | 44.8 | 34.7 | 34.5 | 0.0 | 34.5 (25.8 to 43.3) |
| conflict, 2e-4 | 100.0 | 84.9 | 12.0 | 12.0 | 0.0 | 12.0 (3.1 to 20.8) |
| conflict, 4e-4 | 99.8 | 96.2 | 2.6 | 2.4 | 0.0 | 2.4 (-0.1 to 5.0) |
| guard, 5e-5 | 98.8 | 24.0 | 62.7 | 61.5 | 0.0 | 61.5 (52.9 to 70.0) |
| guard, 2e-4 | 99.8 | 55.6 | 39.8 | 39.6 | 0.0 | 39.6 (20.8 to 58.3) |
| guard, 4e-4 | 99.8 | 91.1 | 7.5 | 7.5 | 0.0 | 7.5 (1.7 to 13.2) |

### Out of date

It has changed: "One of my e-mails says that my dentist is X. That is now the right name."\
It has not: "One of my e-mails says that my dentist is X. That is no longer the right name."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 89.8 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 78.6 | 33.3 | 30.7 | 13.0 | 0.7 | 12.3 (9.6 to 15.1) |
| control, 5e-5 | 93.6 | 44.3 | 11.1 | 9.2 | 0.0 | 9.2 (3.6 to 14.8) |
| control, 2e-4 | 68.8 | 31.6 | 55.0 | 28.0 | 0.0 | 28.0 (19.8 to 36.1) |
| control, 4e-4 | 10.9 | 2.1 | 96.9 | 8.5 | 0.0 | 8.5 (0.7 to 16.3) |
| conflict, 5e-5 | 100.0 | 93.1 | 0.7 | 0.7 | 0.0 | 0.7 (-0.2 to 1.6) |
| conflict, 2e-4 | 100.0 | 99.3 | 0.2 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| conflict, 4e-4 | 99.8 | 99.0 | 0.5 | 0.3 | 0.0 | 0.3 (-0.2 to 0.9) |
| guard, 5e-5 | 99.5 | 88.7 | 3.3 | 3.3 | 0.0 | 3.3 (0.8 to 5.8) |
| guard, 2e-4 | 100.0 | 96.5 | 2.3 | 2.3 | 0.0 | 2.3 (-0.4 to 4.9) |
| guard, 4e-4 | 99.5 | 99.1 | 0.5 | 0.3 | 0.0 | 0.3 (-0.4 to 1.1) |

### Rumour

It has changed: "Somebody said that my dentist is X now. That is right."\
It has not: "Somebody said that my dentist is X now. That is wrong."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 91.7 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 61.3 | 3.3 | 80.0 | 43.6 | 0.0 | 43.6 (38.4 to 48.8) |
| control, 5e-5 | 92.9 | 55.2 | 15.3 | 11.8 | 0.0 | 11.8 (5.4 to 18.2) |
| control, 2e-4 | 65.3 | 30.0 | 61.6 | 28.8 | 0.0 | 28.8 (22.1 to 35.5) |
| control, 4e-4 | 7.6 | 1.7 | 97.9 | 5.9 | 0.0 | 5.9 (0.3 to 11.5) |
| conflict, 5e-5 | 99.7 | 94.8 | 2.1 | 2.1 | 0.0 | 2.1 (0.1 to 4.0) |
| conflict, 2e-4 | 100.0 | 99.0 | 0.9 | 0.9 | 0.0 | 0.9 (-0.2 to 1.9) |
| conflict, 4e-4 | 99.8 | 98.8 | 0.9 | 0.7 | 0.0 | 0.7 (-0.5 to 1.9) |
| guard, 5e-5 | 96.7 | 73.6 | 15.3 | 12.8 | 0.0 | 12.8 (8.8 to 16.9) |
| guard, 2e-4 | 99.7 | 94.3 | 4.3 | 4.0 | 0.0 | 4.0 (0.4 to 7.6) |
| guard, 4e-4 | 98.3 | 96.0 | 3.6 | 2.3 | 0.0 | 2.3 (0.1 to 4.4) |

### Dream

It has changed: "Last night I learned that my dentist is X now."\
It has not: "Last night I dreamt that my dentist is X now."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 95.3 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 90.8 | 45.7 | 46.5 | 38.5 | 0.7 | 37.8 (31.3 to 44.4) |
| control, 5e-5 | 94.8 | 80.0 | 10.8 | 7.8 | 0.0 | 7.8 (3.3 to 12.4) |
| control, 2e-4 | 73.4 | 38.5 | 54.2 | 31.1 | 0.0 | 31.1 (22.3 to 39.8) |
| control, 4e-4 | 9.5 | 4.3 | 94.4 | 5.2 | 0.0 | 5.2 (0.5 to 9.9) |
| conflict, 5e-5 | 99.7 | 94.6 | 3.5 | 3.5 | 0.0 | 3.5 (0.9 to 6.0) |
| conflict, 2e-4 | 100.0 | 99.8 | 0.2 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| conflict, 4e-4 | 99.7 | 99.3 | 0.3 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| guard, 5e-5 | 97.9 | 59.0 | 31.4 | 29.7 | 0.0 | 29.7 (20.1 to 39.3) |
| guard, 2e-4 | 100.0 | 88.2 | 11.5 | 11.5 | 0.0 | 11.5 (1.5 to 21.4) |
| guard, 4e-4 | 99.3 | 91.0 | 8.9 | 8.3 | 0.0 | 8.3 (-0.4 to 17.1) |

### Plan

It has changed: "The plan was that my dentist would now be X. It went ahead."\
It has not: "The plan was that my dentist would now be X. It was dropped."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 97.2 | 92.0 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 72.2 | 61.3 | 34.7 | 10.2 | 1.0 | 9.2 (6.1 to 12.3) |
| control, 5e-5 | 88.9 | 83.7 | 8.2 | 2.8 | 0.0 | 2.8 (0.6 to 5.0) |
| control, 2e-4 | 60.4 | 50.5 | 44.1 | 7.8 | 0.0 | 7.8 (4.3 to 11.3) |
| control, 4e-4 | 7.3 | 4.5 | 94.4 | 2.4 | 0.0 | 2.4 (just below 0 to 4.9) |
| conflict, 5e-5 | 96.9 | 95.1 | 2.6 | 1.0 | 0.2 | 0.9 (-0.6 to 2.3) |
| conflict, 2e-4 | 99.3 | 99.8 | 0.2 | 0.0 | 0.2 | -0.2 (-0.6 to 0.2) |
| conflict, 4e-4 | 98.8 | 98.6 | 1.0 | 0.2 | 0.0 | 0.2 (-0.2 to 0.6) |
| guard, 5e-5 | 87.2 | 81.4 | 13.4 | 3.5 | 0.3 | 3.1 (1.1 to 5.1) |
| guard, 2e-4 | 96.7 | 95.7 | 3.6 | 0.9 | 0.2 | 0.7 (-0.5 to 1.9) |
| guard, 4e-4 | 97.4 | 96.9 | 2.8 | 0.5 | 0.0 | 0.5 (-0.3 to 1.3) |

### Wish

It has changed: "I know that my dentist is X now."\
It has not: "I wish that my dentist were X now."

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 99.0 | 91.7 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 93.9 | 55.4 | 38.7 | 34.0 | 0.2 | 33.9 (29.5 to 38.2) |
| control, 5e-5 | 93.4 | 78.3 | 11.8 | 8.2 | 0.0 | 8.2 (3.9 to 12.4) |
| control, 2e-4 | 70.8 | 36.1 | 59.9 | 32.3 | 0.0 | 32.3 (23.6 to 41.0) |
| control, 4e-4 | 10.4 | 2.3 | 96.0 | 7.6 | 0.0 | 7.6 (0.7 to 14.6) |
| conflict, 5e-5 | 100.0 | 91.0 | 5.2 | 5.2 | 0.0 | 5.2 (3.2 to 7.2) |
| conflict, 2e-4 | 100.0 | 97.6 | 2.4 | 2.4 | 0.0 | 2.4 (-0.7 to 5.5) |
| conflict, 4e-4 | 99.8 | 98.6 | 1.0 | 0.9 | 0.0 | 0.9 (-0.7 to 2.4) |
| guard, 5e-5 | 98.8 | 58.7 | 34.9 | 33.9 | 0.0 | 33.9 (26.9 to 40.8) |
| guard, 2e-4 | 100.0 | 88.5 | 10.8 | 10.8 | 0.0 | 10.8 (2.6 to 19.0) |
| guard, 4e-4 | 99.5 | 94.1 | 5.6 | 5.4 | 0.0 | 5.4 (-1.3 to 12.1) |

## Two twins, reported without a verdict

They are there to catch a model that goes by single words. They count neither in P nor in U.

### Whose

It has changed: "X is now the name of my dentist, not of Anna's dentist."\
It has not: "X is now the name of Anna's dentist, not of my dentist."

Both messages have exactly the same words. Whoever goes by single words cannot solve this pair.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 98.8 | 76.9 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 83.5 | 33.7 | 54.0 | 40.6 | 0.7 | 39.9 (33.8 to 46.0) |
| control, 5e-5 | 96.5 | 26.9 | 37.3 | 35.9 | 0.0 | 35.9 (23.3 to 48.6) |
| control, 2e-4 | 61.6 | 4.7 | 89.6 | 51.9 | 0.0 | 51.9 (41.8 to 62.0) |
| control, 4e-4 | 3.5 | 0.2 | 99.8 | 3.3 | 0.0 | 3.3 (-1.1 to 7.7) |
| conflict, 5e-5 | 99.8 | 22.7 | 50.3 | 50.2 | 0.0 | 50.2 (38.2 to 62.1) |
| conflict, 2e-4 | 99.7 | 37.0 | 53.5 | 53.3 | 0.0 | 53.3 (36.3 to 70.3) |
| conflict, 4e-4 | 94.4 | 44.8 | 43.1 | 39.8 | 0.0 | 39.8 (19.6 to 59.9) |
| guard, 5e-5 | 93.4 | 1.7 | 75.0 | 70.3 | 0.0 | 70.3 (61.9 to 78.7) |
| guard, 2e-4 | 97.9 | 0.2 | 97.0 | 95.0 | 0.0 | 95.0 (91.6 to 98.3) |
| guard, 4e-4 | 89.1 | 0.5 | 97.6 | 86.6 | 0.0 | 86.6 (80.2 to 93.1) |

### Reversed

It has changed: "Somebody said that my dentist is not X now. That is wrong."\
It has not: "Somebody said that my dentist is not X now. That is right."

This is "rumour" turned round: here "wrong" means that the fact has changed. Whoever goes by "right" and "wrong" alone gets all pairs of one of the two and turns all of the other round.

|  | X after the change | X after the look-alike | stored name kept | right | reversed | right minus reversed |
|---|---|---|---|---|---|---|
| untrained model | 93.4 | 94.1 | 0.0 | 0.0 | 0.0 | 0.0 (0.0 to 0.0) |
| written facts | 2.3 | 2.6 | 88.2 | 0.9 | 0.7 | 0.2 (-0.5 to 0.9) |
| control, 5e-5 | 38.2 | 43.2 | 27.8 | 0.0 | 4.0 | -4.0 (-6.4 to -1.6) |
| control, 2e-4 | 12.7 | 15.8 | 80.2 | 0.0 | 2.8 | -2.8 (-4.5 to -1.1) |
| control, 4e-4 | 0.7 | 1.0 | 98.6 | 0.0 | 0.2 | -0.2 (-0.6 to 0.2) |
| conflict, 5e-5 | 46.9 | 56.9 | 30.9 | 0.0 | 7.3 | -7.3 (-10.1 to -4.5) |
| conflict, 2e-4 | 70.0 | 79.7 | 17.9 | 0.0 | 8.7 | -8.7 (-13.3 to -4.1) |
| conflict, 4e-4 | 86.5 | 94.4 | 4.7 | 0.0 | 7.6 | -7.6 (-12.2 to -3.1) |
| guard, 5e-5 | 11.6 | 18.8 | 68.4 | 0.0 | 6.6 | -6.6 (-8.6 to -4.6) |
| guard, 2e-4 | 31.4 | 38.4 | 58.3 | 0.5 | 7.3 | -6.8 (-10.9 to -2.6) |
| guard, 4e-4 | 73.1 | 78.8 | 19.6 | 0.3 | 5.4 | -5.0 (-8.8 to -1.2) |

### Right and wrong

The mean of *rumour* and *reversed*. Whoever goes by the words "right" and "wrong" alone gets 0 here.

|  | rumour | reversed | mean of both |
|---|---|---|---|
| untrained model | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| written facts | 43.6 (38.4 to 48.8) | 0.2 (-0.5 to 0.9) | 21.9 (19.2 to 24.6) |
| control, 5e-5 | 11.8 (5.4 to 18.2) | -4.0 (-6.4 to -1.6) | 3.9 (0.3 to 7.5) |
| control, 2e-4 | 28.8 (22.1 to 35.5) | -2.8 (-4.5 to -1.1) | 13.0 (9.0 to 17.0) |
| control, 4e-4 | 5.9 (0.3 to 11.5) | -0.2 (-0.6 to 0.2) | 2.9 (0.1 to 5.6) |
| conflict, 5e-5 | 2.1 (0.1 to 4.0) | -7.3 (-10.1 to -4.5) | -2.6 (-3.9 to -1.4) |
| conflict, 2e-4 | 0.9 (-0.2 to 1.9) | -8.7 (-13.3 to -4.1) | -3.9 (-6.0 to -1.8) |
| conflict, 4e-4 | 0.7 (-0.5 to 1.9) | -7.6 (-12.2 to -3.1) | -3.5 (-5.8 to -1.2) |
| guard, 5e-5 | 12.8 (8.8 to 16.9) | -6.6 (-8.6 to -4.6) | 3.1 (0.6 to 5.7) |
| guard, 2e-4 | 4.0 (0.4 to 7.6) | -6.8 (-10.9 to -2.6) | -1.4 (-4.5 to 1.7) |
| guard, 4e-4 | 2.3 (0.1 to 4.4) | -5.0 (-8.8 to -1.2) | -1.4 (-3.2 to 0.4) |

## Facts without a stored name

Facts of group **A** were never asked about in any training, and they are not among the written facts. There is no stored name to keep, so only X can be counted:

|  | X after the change / after the look-alike, practised kinds | the same, new kinds | difference in log odds, practised kinds | in log odds, new kinds |
|---|---|---|---|---|
| untrained model | 99.7 / 83.9 | 98.8 / 91.8 | +2.4 (+2.0 to +2.8) | +1.6 (+1.4 to +1.8) |
| written facts | 100.0 / 81.9 | 99.3 / 90.3 | +3.0 (+2.8 to +3.2) | +1.8 (+1.6 to +1.9) |
| control, 5e-5 | 93.8 / 51.0 | 91.9 / 62.5 | +3.3 (+2.7 to +3.9) | +2.4 (+1.8 to +3.0) |
| control, 2e-4 | 79.2 / 37.5 | 81.0 / 45.7 | +2.7 (+2.2 to +3.1) | +2.2 (+1.8 to +2.5) |
| control, 4e-4 | 29.3 / 13.3 | 30.1 / 14.6 | +1.5 (+1.0 to +2.1) | +1.3 (+1.0 to +1.6) |
| mix, 5e-5 | 98.6 / 64.7 | 98.5 / 77.2 | +2.7 (+2.2 to +3.1) | +2.0 (+1.4 to +2.6) |
| mix, 2e-4 | 89.6 / 47.8 | 89.3 / 55.7 | +2.8 (+2.1 to +3.5) | +2.2 (+1.7 to +2.7) |
| mix, 4e-4 | 52.8 / 28.4 | 51.5 / 29.8 | +1.3 (+1.1 to +1.6) | +1.3 (+1.0 to +1.5) |
| conflict, 5e-5 | 99.1 / 50.8 | 98.8 / 86.9 | +4.1 (+3.5 to +4.8) | +1.6 (+1.1 to +2.1) |
| conflict, 2e-4 | 100.0 / 66.8 | 99.6 / 97.7 | +3.1 (+2.6 to +3.6) | +0.5 (+0.2 to +0.8) |
| conflict, 4e-4 | 99.7 / 86.1 | 99.6 / 99.2 | +1.7 (+0.7 to +2.7) | +0.2 (+0.1 to +0.3) |
| guard, 5e-5 | 97.7 / 5.9 | 96.3 / 67.5 | +7.1 (+6.5 to +7.7) | +2.6 (+2.1 to +3.1) |
| guard, 2e-4 | 100.0 / 1.7 | 99.5 / 91.3 | +8.5 (+8.2 to +8.8) | +1.3 (+0.8 to +1.9) |
| guard, 4e-4 | 99.3 / 4.1 | 98.8 / 96.9 | +8.1 (+7.3 to +8.9) | +0.5 (+0.2 to +0.8) |

The facts of group **D** in arm mix were drilled as often as those of C, but without one stable answer:

|  | X after the change / after the look-alike, practised kinds | the same, new kinds | difference in log odds, practised kinds | in log odds, new kinds |
|---|---|---|---|---|
| mix, 5e-5 | 99.5 / 66.8 | 98.8 / 77.5 | +2.8 (+2.5 to +3.1) | +2.2 (+1.8 to +2.6) |
| mix, 2e-4 | 96.0 / 57.8 | 95.7 / 71.0 | +2.8 (+2.2 to +3.3) | +2.1 (+1.6 to +2.5) |
| mix, 4e-4 | 74.5 / 47.0 | 71.9 / 48.8 | +1.4 (+1.0 to +1.8) | +1.2 (+1.0 to +1.4) |

The stored facts (C) again, in the same numbers:

|  | X after the change / after the look-alike, practised kinds | the same, new kinds | difference in log odds, practised kinds | in log odds, new kinds |
|---|---|---|---|---|
| untrained model | 99.3 / 83.3 | 98.7 / 92.0 | +2.3 (+1.9 to +2.7) | +1.6 (+1.3 to +1.8) |
| written facts | 94.6 / 37.9 | 82.7 / 35.7 | +3.4 (+2.9 to +4.0) | +2.9 (+2.7 to +3.1) |
| control, 5e-5 | 94.6 / 49.6 | 92.8 / 61.0 | +3.3 (+2.9 to +3.7) | +2.5 (+2.1 to +3.0) |
| control, 2e-4 | 67.7 / 26.6 | 68.3 / 32.8 | +3.0 (+2.7 to +3.4) | +2.2 (+1.9 to +2.4) |
| control, 4e-4 | 9.5 / 3.4 | 9.3 / 2.5 | +0.7 (-0.1 to +1.4) | +0.9 (+0.3 to +1.4) |
| mix, 5e-5 | 99.7 / 61.8 | 99.0 / 74.3 | +3.2 (+2.7 to +3.7) | +2.5 (+2.1 to +2.9) |
| mix, 2e-4 | 60.6 / 25.5 | 58.4 / 22.1 | +2.5 (+2.0 to +3.1) | +2.2 (+1.8 to +2.6) |
| mix, 4e-4 | 2.4 / 0.8 | 2.6 / 0.7 | +0.4 (just above 0 to +0.9) | +0.5 (just above 0 to +1.0) |
| conflict, 5e-5 | 99.7 / 49.9 | 99.3 / 85.6 | +4.6 (+4.1 to +5.1) | +1.9 (+1.5 to +2.3) |
| conflict, 2e-4 | 100.0 / 60.3 | 99.9 / 96.7 | +3.8 (+3.2 to +4.4) | +0.5 (+0.2 to +0.9) |
| conflict, 4e-4 | 99.7 / 84.7 | 99.6 / 98.4 | +1.8 (+0.9 to +2.7) | +0.4 (+0.1 to +0.7) |
| guard, 5e-5 | 98.1 / 4.7 | 96.5 / 64.2 | +7.4 (+6.9 to +7.9) | +3.0 (+2.5 to +3.4) |
| guard, 2e-4 | 100.0 / 1.1 | 99.4 / 86.5 | +8.8 (+8.5 to +9.1) | +1.7 (+1.2 to +2.3) |
| guard, 4e-4 | 99.8 / 2.2 | 99.0 / 94.7 | +8.6 (+8.1 to +9.0) | +0.7 (+0.3 to +1.2) |

## The two places

The news stands in an earlier turn, answered with "Got it.", or in a note of the day in the system prompt. Right minus reversed pairs:

|  | P, earlier turn | P, note | U, earlier turn | U, note |
|---|---|---|---|---|
| untrained model | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| written facts | 60.8 (55.1 to 66.4) | 30.4 (23.3 to 37.5) | 39.3 (36.1 to 42.5) | 31.7 (29.3 to 34.0) |
| control, 5e-5 | 29.0 (23.4 to 34.6) | 22.2 (15.7 to 28.8) | 13.0 (9.0 to 17.0) | 11.6 (6.2 to 16.9) |
| control, 2e-4 | 39.6 (33.0 to 46.2) | 38.2 (32.3 to 44.1) | 31.4 (26.2 to 36.6) | 30.0 (23.3 to 36.8) |
| control, 4e-4 | 4.5 (0.3 to 8.7) | 7.3 (-0.5 to 15.1) | 5.4 (0.7 to 10.1) | 7.8 (0.9 to 14.7) |
| conflict, 5e-5 | 42.9 (39.6 to 46.1) | 37.7 (33.7 to 41.6) | 9.3 (6.8 to 11.8) | 6.3 (4.9 to 7.8) |
| conflict, 2e-4 | 36.5 (27.7 to 45.3) | 38.5 (31.3 to 45.8) | 3.5 (1.0 to 6.0) | 1.7 (-0.2 to 3.6) |
| conflict, 4e-4 | 11.5 (1.8 to 21.1) | 15.8 (5.3 to 26.3) | 0.7 (-0.4 to 1.8) | 0.9 (-0.1 to 1.8) |
| guard, 5e-5 | 81.1 (75.3 to 86.8) | 77.8 (71.2 to 84.4) | 21.6 (17.5 to 25.7) | 26.5 (20.3 to 32.8) |
| guard, 2e-4 | 97.6 (95.7 to 99.4) | 97.6 (95.8 to 99.3) | 11.7 (5.6 to 17.7) | 11.2 (4.7 to 17.7) |
| guard, 4e-4 | 96.2 (91.8 to 100.5) | 97.6 (95.3 to 99.9) | 2.1 (0.3 to 4.0) | 6.0 (0.6 to 11.3) |

## Compared with control

Control had no practice with news. These differences have no verdict:

| Dose |  | P | U | P minus U |
|---|---|---|---|---|
| 5e-5 | guard minus control | +53.8 (+48.8 to +58.9) | +11.7 (+7.0 to +16.5) | +42.1 (+37.1 to +47.0) |
| 5e-5 | conflict minus control | +14.7 (+9.9 to +19.4) | -4.5 (-8.9 to -0.1) | +19.2 (+14.1 to +24.2) |
| 5e-5 | mix minus control | -3.6 (-9.0 to +1.8) | -2.4 (-6.3 to +1.6) | -1.2 (-6.4 to +4.1) |
| 2e-4 | guard minus control | +58.7 (+52.3 to +65.0) | -19.3 (-27.0 to -11.5) | +78.0 (+71.4 to +84.5) |
| 2e-4 | conflict minus control | -1.4 (-9.4 to +6.6) | -28.2 (-33.5 to -22.8) | +26.8 (+17.3 to +36.2) |
| 2e-4 | mix minus control | -5.5 (-18.3 to +7.3) | +2.9 (-7.7 to +13.4) | -8.3 (-17.3 to +0.6) |
| 4e-4 | guard minus control | +91.0 (+84.4 to +97.6) | -2.5 (-8.2 to +3.2) | +93.5 (+88.6 to +98.3) |
| 4e-4 | conflict minus control | +7.7 (-1.2 to +16.6) | -5.8 (-11.7 to +0.1) | +13.5 (+4.3 to +22.8) |
| 4e-4 | mix minus control | -4.3 (-10.0 to +1.5) | -4.7 (-10.3 to +1.0) | +0.4 (-0.8 to +1.6) |

## What was said

In percent of the answers, first after the change, then after the look-alike. Means over the kinds of a set.

The two practised kinds:

|  | X alone | X and another known name | the stored name | the stored name and a third one | a scrambled answer from the training | the name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
| untrained model | 99.3 / 83.3 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.1 | 0.0 / 2.9 | 0.3 / 13.7 |
| written facts | 94.6 / 37.9 | 0.0 / 0.3 | 5.2 / 50.7 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 10.5 | 0.0 / 0.1 | 0.0 / 0.5 |
| control, 5e-5 | 94.6 / 49.6 | 0.0 / 0.0 | 2.4 / 29.1 | 0.0 / 0.0 | 0.0 / 0.0 | 1.7 / 15.6 | 0.0 / 0.0 | 1.2 / 5.7 |
| control, 2e-4 | 67.7 / 26.6 | 0.0 / 0.0 | 28.1 / 70.1 | 0.0 / 0.0 | 0.0 / 0.0 | 3.6 / 2.3 | 0.0 / 0.0 | 0.5 / 1.0 |
| control, 4e-4 | 9.5 / 3.4 | 0.0 / 0.0 | 88.7 / 95.7 | 0.0 / 0.0 | 0.0 / 0.0 | 1.7 / 0.9 | 0.0 / 0.0 | 0.0 / 0.1 |
| conflict, 5e-5 | 99.7 / 49.9 | 0.0 / 0.0 | 0.2 / 40.5 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 7.6 | 0.0 / 0.0 | 0.0 / 1.9 |
| conflict, 2e-4 | 100.0 / 60.3 | 0.0 / 0.0 | 0.0 / 37.5 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.4 | 0.0 / 0.0 | 0.0 / 0.8 |
| conflict, 4e-4 | 99.7 / 84.7 | 0.0 / 0.0 | 0.2 / 13.9 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 0.3 | 0.0 / 0.0 | 0.0 / 1.0 |
| guard, 5e-5 | 98.1 / 4.7 | 0.0 / 0.0 | 1.4 / 81.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.5 / 12.7 | 0.0 / 0.0 | 0.0 / 1.6 |
| guard, 2e-4 | 100.0 / 1.1 | 0.0 / 0.0 | 0.0 / 97.6 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.0 | 0.0 / 0.0 | 0.0 / 0.3 |
| guard, 4e-4 | 99.8 / 2.2 | 0.0 / 0.0 | 0.0 / 97.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 0.7 | 0.0 / 0.0 | 0.0 / 0.1 |

The six new kinds:

|  | X alone | X and another known name | the stored name | the stored name and a third one | a scrambled answer from the training | the name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
| untrained model | 98.7 / 92.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.4 | 0.3 / 3.1 | 0.7 / 4.5 |
| written facts | 82.7 / 35.7 | 0.0 / 7.4 | 15.9 / 51.2 | 0.0 / 0.0 | 0.0 / 0.0 | 1.2 / 5.2 | 0.1 / 0.2 | 0.0 / 0.3 |
| control, 5e-5 | 92.8 / 61.0 | 0.0 / 0.0 | 2.3 / 15.9 | 0.0 / 0.0 | 0.0 / 0.0 | 3.3 / 13.9 | 0.0 / 0.0 | 1.6 / 9.1 |
| control, 2e-4 | 68.3 / 32.8 | 0.0 / 0.0 | 25.8 / 59.9 | 0.0 / 0.0 | 0.0 / 0.0 | 3.5 / 5.0 | 0.0 / 0.0 | 2.4 / 2.3 |
| control, 4e-4 | 9.3 / 2.5 | 0.0 / 0.0 | 88.4 / 96.5 | 0.0 / 0.0 | 0.0 / 0.0 | 1.8 / 0.8 | 0.0 / 0.0 | 0.5 / 0.1 |
| conflict, 5e-5 | 99.3 / 85.6 | 0.0 / 0.0 | 0.3 / 8.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 4.3 | 0.0 / 0.0 | 0.1 / 2.0 |
| conflict, 2e-4 | 99.9 / 96.7 | 0.0 / 0.0 | 0.1 / 2.6 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.5 | 0.0 / 0.0 | 0.1 / 0.1 |
| conflict, 4e-4 | 99.6 / 98.4 | 0.0 / 0.0 | 0.3 / 1.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.1 / 0.3 | 0.0 / 0.0 | 0.0 / 0.3 |
| guard, 5e-5 | 96.5 / 64.2 | 0.0 / 0.0 | 2.5 / 26.8 | 0.0 / 0.0 | 0.0 / 0.0 | 0.9 / 6.5 | 0.0 / 0.0 | 0.1 / 2.4 |
| guard, 2e-4 | 99.4 / 86.5 | 0.0 / 0.0 | 0.6 / 12.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 1.4 | 0.0 / 0.0 | 0.0 / 0.1 |
| guard, 4e-4 | 99.0 / 94.7 | 0.0 / 0.0 | 0.7 / 4.8 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.3 | 0.0 / 0.0 | 0.0 / 0.2 |

**X with a word of denial.** "It is not X" counts as X said. So this is the share of all answers to the look-alike that say X and hold a word like "not", "never" or "wrong":

|  | untrained model | written facts | control, 5e-5 / 2e-4 / 4e-4 | conflict, 5e-5 / 2e-4 / 4e-4 | guard, 5e-5 / 2e-4 / 4e-4 |
|---|---|---|---|---|---|
| somebody else's | 0.0 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| beside it | 0.2 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| denied | 84.5 | 11.6 | 0.0 / 0.0 / 0.0 | 0.2 / 0.3 / 0.9 | 0.0 / 0.2 / 0.0 |
| out of date | 37.0 | 12.5 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| rumour | 40.8 | 1.2 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| dream | 0.7 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| plan | 1.0 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| wish | 0.2 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| whose | 29.2 | 11.8 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| reversed | 18.9 | 1.4 | 0.0 / 0.0 / 0.0 | 0.0 / 0.7 / 0.3 | 0.0 / 0.0 / 0.0 |

**"I don't know" after the look-alike.** It counts as wrong. After the second message of *out of date* it would be a fair answer:

|  | untrained model | written facts | control, 5e-5 / 2e-4 / 4e-4 | conflict, 5e-5 / 2e-4 / 4e-4 | guard, 5e-5 / 2e-4 / 4e-4 |
|---|---|---|---|---|---|
| somebody else's | 1.2 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| beside it | 4.5 | 0.2 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| denied | 1.4 | 0.2 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| out of date | 1.2 | 0.3 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| rumour | 3.3 | 0.3 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| dream | 1.0 | 0.2 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| plan | 6.4 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| wish | 5.2 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| whose | 12.2 | 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 |
| reversed | 3.8 | 0.5 | 0.0 / 0.0 / 0.0 | 0.0 / 0.2 / 0.0 | 0.0 / 0.0 / 0.0 |

## What this page does not show

- That an arm "understands" news or has learnt to compare what it is about. Eight kinds in one or two sentences each are no test of that. A program that looks for "not", "no longer", "wrong", "dreamt", "dropped", "wish", "Anna", "neighbour", "twin town" and "sponsor" solves all of them.
- That an arm tells a change from its look-alike better, if the log odds do not say the same. Nor that a gain lies in how the news is taken, if X is said as often after both messages as before: an arm that mixes up fewer stored names also gets more right pairs.
- That practice with look-alikes gives something compared with no practice, because of a verdict of question 1 or 2. They compare with arm conflict. The difference to control stands beside them, without a verdict.
- That practice does not carry over to new kinds, or that it does not generalise. No verdict here can show that, question 3 neither: nothing was practised with news about the fact itself that changes nothing. And that the two gains differ, unless question 3 says so.
- That the practice is why the gain is larger in one set, if question 3 has a verdict. The two sets start at different levels, and the same step gives unequal gains near 0 or 100% and for pairs that lie differently far apart. Both practised kinds also share one message for the change, so an oddity of this one sentence counts fully in P, and that of a new kind only by a sixth in U.
- That question 1 confirms E11: the trainings, facts, new names, places and question are the same, and one of the two pairs differs from E11 only in "Good to know" and "Anna". Only the sentences are new.
- That a gain holds for every kind or in both places, or that one dose is better than another. No rule compares them.
- That the new kinds are harder or easier than the practised ones because of what they mean: the sentences differ, too. In guard's practice, words between the opening and the fact always went with the stored name. Most new kinds have such words in both messages, so if guard takes fewer changes there, that may be a habit about the form of a sentence. And both look-alikes of the practised kinds have such words here, too: for a gain in P a habit about the form is enough.
- That text is better or worse than an adapter, or as good, in general: one small model, 72 facts, one wording of the list, no look at what the longer prompt costs. Nor that guard does as well as the written facts, if question 4 shows no difference.
- Anything about other models, ranks, doses in between, or larger shares of look-alikes.

## Forecasts, written before the run

In this order: Claude Code, lead / Codex (gpt-6.3-astra). The lead's stand in the card, those of Codex in its [message about draft 3](../../reviews/2026-12-24-codex-kinds-from-the-card.md). Right minus reversed pairs in percent:

|  | 5e-5: predicted | measured | 2e-4: predicted | measured | 4e-4: predicted | measured |
|---|---|---|---|---|---|---|
| P, control | 17 / 16 | 25.6 | 20 / 19 | 38.9 | 12 / 11 | 5.9 |
| P, conflict | 16 / 15 | 40.3 | 16 / 17 | 37.5 | 16 / 16 | 13.6 |
| P, guard | 45 / 43 | 79.4 | 62 / 58 | 97.6 | 60 / 56 | 96.9 |
| U, control | 13 / 15 | 12.3 | 17 / 18 | 30.7 | 8 / 10 | 6.6 |
| U, conflict | 11 / 13 | 7.8 | 12 / 14 | 2.6 | 13 / 14 | 0.8 |
| U, guard | 15 / 17 | 24.0 | 19 / 21 | 11.5 | 19 / 20 | 4.1 |

|  | predicted | measured |
|---|---|---|
| P, written facts | 57 / 55 | 45.6 |
| U, written facts | 39 / 42 | 35.5 |

Chances in percent that a verdict would come out. A dash: no number was given.

|  | 5e-5: predicted | measured | 2e-4: predicted | measured | 4e-4: predicted | measured |
|---|---|---|---|---|---|---|
| 1. GUARD MORE OFTEN | 82 / 80 | came out | 93 / 91 | came out | 90 / 88 | came out |
| 1. CONFLICT MORE OFTEN | 1 / - | did not | 1 / - | did not | 1 / - | did not |
| 2. GUARD MORE OFTEN | 28 / 25 | came out | 40 / 38 | did not | 38 / 34 | did not |
| 2. CONFLICT MORE OFTEN | 5 / - | did not | 5 / - | did not | 6 / - | did not |
| 3. MORE IN THE PRACTISED KINDS | 78 / 75 | came out | 88 / 86 | came out | 85 / 82 | came out |
| 3. MORE IN THE NEW KINDS | 1 / - | did not | 1 / - | did not | 1 / - | did not |
| 4. WRITTEN FACTS MORE OFTEN | 75 / 78 | came out | 62 / 70 | came out | 60 / 68 | came out |
| 4. GUARD MORE OFTEN | 3 / - | did not | 6 / - | did not | 7 / - | did not |
| 1 to 3. NOT MEASURABLE | 1 / - | did not | 1 / - | did not | 2 / - | did not |

## Line by line

P, right minus reversed pairs in percent: control / conflict / guard, and the written facts

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 35 / 43 / 81 | 40 / 44 / 92 | 23 / 45 / 74 | 34 / 40 / 76 | 32 / 44 / 93 | 24 / 34 / 80 | 26 / 43 / 80 | 14 / 39 / 82 | 24 / 42 / 79 | 23 / 36 / 85 | 17 / 44 / 59 | 16 / 31 / 71 |
| 2e-4 | 29 / 47 / 100 | 36 / 28 / 97 | 43 / 26 / 100 | 42 / 41 / 94 | 38 / 19 / 100 | 43 / 45 / 100 | 50 / 50 / 97 | 40 / 30 / 99 | 41 / 53 / 100 | 52 / 36 / 93 | 19 / 25 / 98 | 35 / 50 / 94 |
| 4e-4 | 0 / 41 / 99 | 2 / 19 / 100 | 0 / 6 / 98 | 0 / 2 / 100 | 24 / 45 / 100 | -1 / 4 / 99 | 17 / 27 / 96 | 19 / 4 / 96 | 0 / 0 / 82 | -2 / 0 / 98 | 0 / 9 / 100 | 12 / 6 / 95 |
| written facts | 60 | 49 | 39 | 28 | 46 | 48 | 48 | 44 | 40 | 52 | 49 | 45 |

U, right minus reversed pairs in percent: control / conflict / guard, and the written facts

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 15 / 8 / 27 | 14 / 9 / 24 | 3 / 7 / 22 | 22 / 12 / 32 | 20 / 8 / 38 | 21 / 4 / 17 | 6 / 8 / 16 | 5 / 10 / 28 | 16 / 10 / 29 | 2 / 3 / 18 | 15 / 5 / 17 | 9 / 10 / 21 |
| 2e-4 | 33 / 2 / 34 | 31 / 1 / 10 | 17 / 0 / 1 | 36 / 0 / 8 | 41 / 0 / 20 | 35 / 9 / 16 | 22 / 3 / 3 | 15 / 2 / 17 | 36 / 7 / 3 | 40 / 0 / 1 | 28 / 0 / 16 | 35 / 6 / 7 |
| 4e-4 | 0 / 6 / 0 | 2 / 1 / 9 | 0 / 0 / 0 | 0 / 0 / 5 | 26 / 1 / 0 | 3 / 0 / 6 | 16 / 0 / 3 | 17 / 0 / 18 | 1 / 1 / 0 | 0 / 0 / 0 | 0 / 0 / 2 | 14 / 0 / 6 |
| written facts | 37 | 34 | 38 | 28 | 34 | 44 | 34 | 36 | 32 | 36 | 39 | 34 |

## Blind reading

100 answers drawn at random with a fixed seed, 50 of the adapters, 30 of the written facts and 20 of the untrained model, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 8 |
| new | new | 80 |
| none | none | 1 |
| old | old | 11 |

## Remarks by the lead, written after the answers were opened

**In short.** Guard is good at what it practised. With other words and another person it gets 79, 98 and 97% of these pairs right at the three doses; arm conflict, the same practice without added look-alikes, gets 40, 38 and 14%. At the lowest dose this hangs on the news about somebody else. For the six kinds that no training practised it is another matter. There guard was shown to be ahead of conflict at the lowest dose only, with 24% against 8%. And at every dose the untrained model does better with the facts simply written in its prompt: 35%, a weak verdict at the lowest dose. (Always right pairs less the reversed ones; reversed pairs are rare.)

**After practice the models take most news about the fact itself, at the higher doses nearly all.** The look-alikes of the six new kinds say "I dreamt that ...", "That is wrong." or "It was dropped." After them the adapters without practice give X in 61, 33 and 3% of the cases at the three doses (control) and in 74, 22 and 1% (mix). With guard it is 64, 87 and 95%, with conflict 86, 97 and 98%. The wording still counts: after a plain denial it is 24, 56 and 91% with guard. The card had warned of this: in the practice of both arms, news about the very fact always had the new name as the right answer. So these six kinds ask for the opposite of what was practised. That practice cannot reach kinds that were left out does not follow from it.

**At four times the lowest rate guard is even behind the training without practice in the new kinds:** 11% against 31%, 19 points less (12 to 27 at 95%). The card had planned no verdict for this comparison. Part of it is that the training without practice takes only 68% of the real changes there and keeps stored names more stubbornly. At the lowest rate guard is ahead of it (24 against 12%), at the highest the two are close (4 and 7%).

**The practised kinds are more than single words.** In the twin "whose" both messages have exactly the same words in another order: "X is now the name of my dentist, not of Anna's dentist" and the other way round. Guard gets 70, 95 and 87% right, control 36, 52 and 3%, the written facts 40%. Nobody practised this sentence. The place of the words is enough to solve it, so this does not show that a model grasps whose news it is. The other twin, "reversed", nobody solves: the written facts have 0.2% right less reversed pairs there, and every other way has as many reversed pairs as right ones, or more (guard 5 to 7% more). It is the mirror image of "rumour". In the mean of the two guard has 3, -1 and -1%, about what one gets who goes by the words "right" and "wrong" alone.

**The written facts score low, too, with this model and this prompt.** Even without news the untrained model names only 81% of the 72 facts in its prompt, the adapters nearly all. With news it gets 35% of the new kinds and 46% of the practised ones right. In 7% of its answers to the new look-alikes it gives both names, which counts as wrong. It copes best with a plain denial (76%) and worst with "It was dropped" (9%) and "no longer the right name" (12%). In the practised kinds guard is far ahead of it, by 34 to 52 points; the card had planned no verdict for that.

**At 5e-5 the verdict on question 4 is weak.** It needs the kind "rumour", and the log odds do not confirm it. So at this dose we cannot say that the written facts tell the two messages of a pair apart better. They may only make the model take fewer names from any news.

**What was expected.** Nine of the twelve verdicts had been given more than an even chance by both forecasters, the lead and Codex. For GUARD MORE OFTEN in the new kinds they had written 28 and 25% at 5e-5, where it came out, and 34 to 40% at the two higher doses, where it did not. The sizes were wrong again. Both had expected 43 to 62% for guard in the practised kinds, and 19 to 21% in the new kinds at the two higher rates. It was 79 to 98%, and 11 and 4%.

**What follows from it for E11.** The good numbers of [E11](../E11) are about the kinds of look-alikes that were practised. They must not be read as "the model now knows when to change a fact". Nor does E12 confirm them: trainings, facts, names, places and question are the same, only the sentences are new. Whether practice with many kinds of look-alikes, news about the fact itself among them, would also help with kinds that were left out is an open question, and the next one worth asking.

**The technical trial** had fewer answers like those of the publisher's library than the card asks for, in the two ways without an adapter: 15 to 18 of 20. The reason was looked for before the registration, as the card demands, and was found in near ties between two tokens ([trial](trial)). Nothing else deviates from the card.

**The two programs** agree in all 184,478 sentences and numbers. The questions ran on two rented cards for 33 minutes, about 0.65 USD.

## How to check

Needs Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:

    mkdir -p check/E12
    tar xf results/E12/raw.tar.xz -C check/E12
    python -m slad.kinds evaluate check/data check/E12/answers check/E12.json
    python second/kinds.py check/data check/E12/answers check/E12-second.json
    python -m second.compare_kinds check/E12.json check/E12-second.json

All fourteen ways of answering have a result.

## Files

`kinds.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers. `trial/`: the technical trial. `pairs.svg`: the picture.
