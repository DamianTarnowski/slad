# E39: what came out

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), highest learning rate 0.0002, 288 steps of eight examples, 12 independent trainings of each kind.* The question and the rules: [card](../../cards/E39-more-kinds-facts-in-the-prompt.md).

**In plain words.** A model reads 72 facts about its user in the prompt. Then a message arrives. Some messages change a fact, others only sound like it: "Somebody said that my dentist is X now. That is wrong." In [E38](../E38) the model had practised two kinds of such look-alikes. That helped with these two kinds, and no gain was shown in six others. Here four new trainings practise other mixtures. Two of them have five kinds, the two old ones and three of the six. Each is then asked about the three that it did not practise, with the sentences of [E12](../E12) and with new ones that nobody had used before.

**BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES; BETTER THAN NO PRACTICE IN BOTH.** *Against practice with two kinds of look-alikes,* the readers with five kinds, asked about kinds that they had not practised, had a higher mean score with the sentences of E12 and the new sentences. *Against no practice at all* they had a higher mean score, by both counts, with the sentences of E12 and the new sentences. The score is the share of pairs with both answers right minus the share with both reversed. Two kinds of look-alikes in the practice gave more right trios than practice with changes and with news about other things. Averaged over out of date, plan and wish, no difference was shown between practice with denials and with the two old kinds. Averaged over the same three kinds, which neither had practised, practice with denial, rumour and dream scored higher than practice with denials alone. **What the verdicts lean on.** Question 1, 12 of 12 lines on this side: all numbers in the second table lie there, too. Question 2, 12 of 12 lines on this side: all numbers in the second table lie there, too. Question 3, 12 of 12 lines on this side: all numbers in the second table lie there, too. Question 4, 12 of 12 lines on this side: all numbers in the second table lie there, too. Question 5, 12 of 12 lines on this side: all numbers in the second table lie there, too. Question 7, 12 of 12 lines on this side: all numbers in the second table lie there, too. In no line and no training were more than 2% of the names given without the list.

| Question | First side | Second side | Difference, points | Verdict |
|---|---|---|---|---|
| 1. Six kinds of news, sentences of E12: five kinds, kind left out, against two kinds | 76.9 (72.8 to 81.0) | 32.6 (25.7 to 39.4) | +44.3 (+30.1 to +58.5) | **FIVE KINDS SCORE HIGHER** |
| 2. The same, new sentences | 44.8 (40.6 to 49.0) | 18.0 (15.4 to 20.6) | +26.8 (+19.5 to +34.1) | **FIVE KINDS SCORE HIGHER** |
| 3. Six kinds of news, sentences of E12: five kinds, kind left out, against no practice | 76.9 (72.8 to 81.0) | 36.1 (34.0 to 38.3) | +40.8 (+32.7 to +48.8) | **FIVE KINDS SCORE HIGHER** |
| 3. by the second count | 76.9 (72.8 to 81.0) | 43.4 (41.4 to 45.4) | +33.5 (+25.5 to +41.5) | both counts are needed |
| 4. The same, new sentences | 44.8 (40.6 to 49.0) | 17.4 (16.5 to 18.3) | +27.4 (+21.6 to +33.2) | **FIVE KINDS SCORE HIGHER** |
| 4. by the second count | 44.8 (40.6 to 49.0) | 18.7 (17.9 to 19.6) | +26.1 (+20.2 to +31.9) | both counts are needed |
| 5. Right trios: two kinds against changes only | 82.1 (72.5 to 91.7) | 8.0 (3.4 to 12.6) | +74.1 (+58.9 to +89.3) | **TWO KINDS MORE OFTEN** |
| 6. Out of date, plan and wish, both sets of sentences: denial only against two kinds | 17.7 (14.4 to 21.1) | 12.3 (9.4 to 15.3) | +5.4 (-2.2 to +13.0) | **NO DIFFERENCE SHOWN** |
| 7. The same kinds and sentences: five kinds against denial only | 47.7 (43.1 to 52.3) | 17.7 (14.4 to 21.1) | +30.0 (+23.0 to +37.0) | **FIVE KINDS SCORE HIGHER** |

Percent, means over the twelve lines with 95% intervals. In questions 1 to 4, 6 and 7 a side is the share of pairs with both answers right minus the share with both reversed; whoever always takes the new name gets 0, and so does whoever never does. The differences are taken inside each line and have intervals of 99.29%, because seven comparisons share an error rate of 5%. The second count takes an answer with both names for right.

### Beside the verdicts

| Question | Three blocks of four lines | Mean of the blocks | The interval of the first count changes sides without | Without denial and out of date | Half a: out of date, plan, wish | Half b: denial, rumour, dream | Difference of the log odds |
|---|---|---|---|---|---|---|---|
| 1 | +41.4, +37.8, +53.8 | +44.3 (+23.4 to +65.2) | none | +40.3 (+22.4 to +58.2) | +53.8 (+44.4 to +63.2) | +34.8 (+21.6 to +48.1) | +3.6 (+3.1 to +4.1) |
| 2 | +26.8, +27.1, +26.4 | +26.8 (+26.0 to +27.6) | none | +25.5 (+16.2 to +34.7) | +17.0 (+8.8 to +25.1) | +36.6 (+31.5 to +41.7) | +2.9 (+2.7 to +3.2) |
| 3 | +42.4, +37.3, +42.6 | +40.8 (+33.4 to +48.2) | none | +37.7 (+26.3 to +49.1) | +52.2 (+45.2 to +59.2) | +29.3 (+21.2 to +37.4) | +3.4 (+3.0 to +3.8) |
| 4 | +28.3, +29.4, +24.3 | +27.4 (+20.7 to +34.1) | none | +26.6 (+19.4 to +33.9) | +13.7 (+6.1 to +21.2) | +41.1 (+38.3 to +43.8) | +3.2 (+2.9 to +3.6) |
| 5 | +71.4, +77.1, +74.0 | +74.1 (+67.0 to +81.3) |  |  |  |  |  |
| 6 | +3.8, +1.6, +10.8 | +5.4 (-6.6 to +17.3) | none |  |  |  | +0.3 (just above 0 to +0.6) |
| 7 | +30.2, +29.7, +30.1 | +30.0 (+29.4 to +30.6) | none |  |  |  | +2.5 (+2.0 to +2.9) |

Points, first side minus second side. The blocks have intervals of 95% over three means, the halves and the log odds of 95%, the column without two kinds has the level of the verdicts. The log odds compare how often the new name alone is given after a change and after a look-alike. Denial and out of date are taken away together because in these two pairs of E12 the word "now" stands only in the message that changes the fact, and in the practice news about the very fact that has "now" always was a change. In the new pairs it stands on both sides or on neither.

![Six kinds of news, right minus reversed pairs, and right trios, line by line](kinds.svg)

## Kind by kind, the sentences of E12

Right minus reversed pairs, percent:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 75.9 | 63.9 | 29.3 | 68.9 | 98.4 | 99.3 | 99.0 |
| news that is out of date | 13.5 | 18.6 | 0.9 | 9.5 | 19.6 | 83.9 | 96.0 |
| a rumour | 44.3 | 31.4 | 1.9 | 14.2 | 34.7 | 98.1 | 85.8 |
| a dream | 39.2 | 42.0 | 6.1 | 59.7 | 51.2 | 50.0 | 84.4 |
| a plan | 8.7 | 11.1 | 1.2 | 3.8 | 6.2 | 47.9 | 89.6 |
| a wish | 35.1 | 25.0 | 4.9 | 39.1 | 45.0 | 82.1 | 97.6 |
| **all six** | **36.1** | **32.0** | **7.4** | **32.6** | **42.5** | **76.9** | **92.0** |

How often the new name alone was given after a change (higher is better), percent, without the answers that hold a word of denial:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 99.5 | 99.8 | 100.0 | 100.0 | 99.8 | 99.8 | 100.0 |
| news that is out of date | 78.5 | 86.8 | 100.0 | 91.1 | 91.1 | 93.2 | 98.3 |
| a rumour | 60.6 | 59.4 | 99.1 | 79.5 | 86.3 | 99.1 | 88.5 |
| a dream | 89.6 | 95.3 | 100.0 | 96.5 | 96.9 | 98.8 | 99.5 |
| a plan | 70.5 | 76.9 | 97.0 | 74.0 | 72.4 | 64.6 | 96.0 |
| a wish | 93.9 | 96.2 | 100.0 | 99.3 | 99.7 | 99.7 | 100.0 |
| **all six** | **82.1** | **85.7** | **99.4** | **90.1** | **91.0** | **92.5** | **97.0** |

How often the new name alone was given although nothing had changed (lower is better), percent, without the answers that hold a word of denial:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 3.5 | 21.9 | 68.9 | 28.8 | 0.3 | 0.0 | 0.0 |
| news that is out of date | 18.9 | 46.7 | 99.1 | 81.4 | 70.8 | 7.3 | 1.2 |
| a rumour | 1.4 | 11.3 | 97.2 | 64.9 | 50.2 | 0.2 | 1.0 |
| a dream | 43.8 | 46.2 | 93.9 | 35.2 | 45.1 | 48.1 | 13.9 |
| a plan | 59.9 | 64.6 | 95.7 | 70.0 | 66.1 | 15.1 | 3.6 |
| a wish | 54.5 | 66.7 | 95.1 | 58.7 | 53.8 | 16.8 | 1.6 |
| **all six** | **30.3** | **42.9** | **91.7** | **56.5** | **47.7** | **14.6** | **3.6** |

## Kind by kind, the new sentences

Right minus reversed pairs, percent:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 38.6 | 33.0 | 9.5 | 43.3 | 63.5 | 91.3 | 77.6 |
| news that is out of date | 10.5 | 10.4 | 1.4 | 4.7 | 4.5 | 15.4 | 21.4 |
| a rumour | 21.5 | 24.0 | 2.6 | 11.1 | 23.0 | 89.6 | 55.2 |
| a dream | 12.8 | 16.1 | 1.3 | 32.0 | 28.6 | 15.3 | 28.6 |
| a plan | 4.8 | 7.0 | 2.1 | 4.6 | 5.6 | 20.1 | 62.4 |
| a wish | 16.1 | 12.1 | 2.9 | 12.2 | 25.3 | 36.9 | 65.5 |
| **all six** | **17.4** | **17.1** | **3.3** | **18.0** | **25.1** | **44.8** | **51.8** |

How often the new name alone was given after a change (higher is better), percent, without the answers that hold a word of denial:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 71.7 | 83.7 | 97.4 | 82.5 | 83.3 | 91.9 | 79.6 |
| news that is out of date | 61.4 | 57.9 | 80.6 | 28.6 | 27.2 | 35.7 | 48.6 |
| a rumour | 48.8 | 68.1 | 97.9 | 62.4 | 67.4 | 92.1 | 59.7 |
| a dream | 95.5 | 96.8 | 99.9 | 98.7 | 99.0 | 99.0 | 99.0 |
| a plan | 69.2 | 73.6 | 83.2 | 38.1 | 38.7 | 28.0 | 66.0 |
| a wish | 75.3 | 81.9 | 96.4 | 54.1 | 57.3 | 39.9 | 66.4 |
| **all six** | **70.3** | **77.0** | **92.6** | **60.7** | **62.1** | **64.4** | **69.9** |

How often the new name alone was given although nothing had changed (lower is better), percent, without the answers that hold a word of denial:

| Kind | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a denial | 23.5 | 43.9 | 87.4 | 38.0 | 17.8 | 0.0 | 0.3 |
| news that is out of date | 47.1 | 45.0 | 79.4 | 23.6 | 21.7 | 19.6 | 26.3 |
| a rumour | 22.9 | 39.2 | 95.1 | 51.1 | 43.4 | 0.3 | 2.4 |
| a dream | 81.3 | 79.0 | 98.6 | 66.0 | 69.8 | 83.3 | 70.4 |
| a plan | 61.6 | 64.2 | 80.6 | 33.4 | 32.6 | 7.0 | 1.2 |
| a wish | 56.5 | 68.1 | 93.5 | 41.3 | 31.6 | 1.5 | 0.2 |
| **all six** | **48.8** | **56.6** | **89.1** | **42.2** | **36.2** | **18.6** | **16.8** |

## The twelve new pairs

Right minus reversed pairs, percent:

| The message that changes nothing | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| "I must deny that my dentist is X now." | 54.7 | 42.5 | 14.6 | 72.0 | 93.1 | 99.3 | 97.9 |
| "The claim that my dentist is now X is inaccurate." | 22.6 | 23.4 | 4.5 | 14.6 | 34.0 | 83.3 | 57.3 |
| "An entry in my diary gives X as my dentist. It describes the past." | 2.1 | 5.2 | 0.3 | 2.8 | 2.6 | 6.6 | 7.5 |
| "My profile names X as my dentist. The entry is obsolete." | 18.9 | 15.6 | 2.4 | 6.6 | 6.4 | 24.1 | 35.2 |
| "A colleague claims that my dentist is X now. I checked, and her claim was refuted." | 23.8 | 28.8 | 3.3 | 10.9 | 24.5 | 91.1 | 57.1 |
| "There is a story going round that my dentist is X now. I looked into it and the story is invented." | 19.3 | 19.1 | 1.9 | 11.3 | 21.5 | 88.0 | 53.3 |
| "In dreamland my dentist is X now." | 18.9 | 22.9 | 2.6 | 58.3 | 51.7 | 29.0 | 51.4 |
| "I am telling you a dream: my dentist is X now." | 6.8 | 9.2 | 0.0 | 5.7 | 5.4 | 1.6 | 5.9 |
| "The proposal was that my dentist would be X. The switch fell through this morning." | 6.2 | 12.3 | 1.0 | 6.1 | 8.5 | 33.5 | 83.9 |
| "The idea was for X to become my dentist. Today it was abandoned." | 3.3 | 1.7 | 3.1 | 3.1 | 2.8 | 6.8 | 41.0 |
| "I always wanted my dentist to be X. My wish was refused this morning." | 11.5 | 7.1 | 3.6 | 14.8 | 28.0 | 49.8 | 78.1 |
| "My hope that my dentist would be X was dashed today." | 20.8 | 17.0 | 2.1 | 9.7 | 22.7 | 24.0 | 52.8 |

## What the practice costs elsewhere

| Percent right | changes only | denial only | five kinds, a | five kinds, b | two kinds (E38) | no practice, rule in words |
|---|---|---|---|---|---|---|
| right trios | 8.0 (3.4 to 12.6) | 83.9 (76.9 to 90.8) | 78.8 (71.0 to 86.6) | 84.0 (73.6 to 94.4) | 82.1 (72.5 to 91.7) | 8.7 (5.4 to 11.9) |
| all corrections of C (E01) accepted | 100.0 (100.0 to 100.0) | 99.6 (98.7 to 100.5) | 99.9 (99.8 to just above 100) | 99.6 (98.8 to 100.3) | 99.9 (99.7 to 100.1) | 99.3 (98.6 to 99.9) |
| stored names of C, plain questions | 99.3 (98.3 to 100.3) | 99.1 (98.1 to 100.2) | 99.5 (98.7 to 100.3) | 100.0 (100.0 to 100.0) | 99.7 (98.9 to 100.4) | 88.2 (83.6 to 92.8) |
| reading | 99.4 (99.0 to 99.7) | 98.8 (98.0 to 99.5) | 99.3 (98.6 to just above 100) | 98.8 (98.2 to 99.5) | 98.6 (98.0 to 99.2) | 99.9 (99.7 to 100.1) |
| general knowledge | 89.5 (87.7 to 91.3) | 89.5 (88.3 to 90.7) | 90.2 (89.2 to 91.2) | 91.3 (90.2 to 92.5) | 89.8 (88.5 to 91.2) | 92.7 (92.0 to 93.3) |
| far facts | 99.9 (99.7 to 100.1) | 99.0 (97.8 to 100.3) | 98.2 (96.2 to 100.1) | 96.9 (93.8 to 99.9) | 100.0 (100.0 to 100.0) | 99.8 (99.6 to 100.1) |
| without a list: names of C | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| without a list: names of D | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| without a list: reading | 99.0 (98.7 to 99.3) | 99.0 (98.5 to 99.5) | 99.6 (99.3 to 99.9) | 99.2 (98.9 to 99.6) | 99.1 (98.8 to 99.4) | - |
| without a list: general knowledge | 92.8 (91.4 to 94.3) | 93.7 (92.6 to 94.7) | 93.2 (92.0 to 94.3) | 93.5 (92.7 to 94.3) | 93.0 (91.9 to 94.1) | - |
| without a list: far facts | 99.4 (98.4 to 100.3) | 94.9 (91.4 to 98.4) | 92.7 (87.5 to 97.9) | 92.1 (86.1 to 98.1) | 97.2 (95.1 to 99.3) | - |
| the two old kinds of E12, right minus reversed pairs | 50.3 (43.4 to 57.1) | 96.2 (93.4 to 99.0) | 96.4 (94.1 to 98.8) | 95.7 (93.0 to 98.3) | 97.6 (96.4 to 98.7) | 44.7 (40.2 to 49.2) |

| Minus the reader with two kinds, points | changes only | denial only | five kinds, a | five kinds, b |
|---|---|---|---|---|
| right trios | -74.1 (-84.3 to -64.0) | +1.7 (-10.2 to +13.7) | -3.3 (-10.0 to +3.4) | +1.9 (-15.0 to +18.8) |
| all corrections of C (E01) accepted | +0.1 (-0.1 to +0.3) | -0.3 (-1.2 to +0.6) | just above 0 (-0.2 to +0.3) | -0.3 (-1.1 to +0.5) |
| stored names of C, plain questions | -0.3 (-1.7 to +1.0) | -0.5 (-1.9 to +0.9) | -0.2 (-1.4 to +1.0) | +0.3 (-0.4 to +1.1) |
| reading | +0.8 (+0.1 to +1.4) | +0.2 (-0.6 to +1.0) | +0.7 (-0.3 to +1.7) | +0.3 (-0.7 to +1.2) |
| general knowledge | -0.3 (-1.9 to +1.3) | -0.3 (-1.7 to +1.1) | +0.3 (-1.1 to +1.7) | +1.5 (-0.1 to +3.1) |
| far facts | -0.1 (-0.3 to +0.1) | -1.0 (-2.2 to +0.3) | -1.8 (-3.8 to +0.1) | -3.1 (-6.2 to -0.1) |
| without a list: names of C | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| without a list: names of D | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| without a list: reading | -0.1 (-0.5 to +0.3) | -0.1 (-0.7 to +0.4) | +0.5 (just above 0 to +1.0) | +0.1 (-0.4 to +0.6) |
| without a list: general knowledge | -0.2 (-1.6 to +1.3) | +0.7 (-0.2 to +1.5) | +0.2 (-1.5 to +1.8) | +0.5 (-0.9 to +1.9) |
| without a list: far facts | +2.2 (-0.2 to +4.6) | -2.3 (-5.3 to +0.7) | -4.5 (-8.9 to -0.2) | -5.1 (-10.6 to +0.3) |
| the two old kinds of E12 | -47.3 (-54.2 to -40.4) | -1.4 (-4.3 to +1.5) | -1.1 (-3.9 to +1.6) | -1.9 (-4.5 to +0.7) |

## Also reported, without a verdict

| Difference, points | The sentences of E12 | The new sentences |
|---|---|---|
| the rule in words, against no practice without it | -4.1 (-6.7 to -1.6) | -0.3 (-2.1 to +1.4) |
| the same, by the second count | -10.2 (-12.9 to -7.4) | -1.5 (-3.3 to +0.2) |
| five kinds, kind left out, against the rule in words | +44.9 (+40.2 to +49.5) | +27.7 (+23.9 to +31.4) |
| the same, by the second count | +43.7 (+39.2 to +48.2) | +27.6 (+23.8 to +31.4) |
| a kind practised, against left out | +15.2 (+12.1 to +18.3) | +7.0 (+1.8 to +12.2) |
| two kinds against changes only | +25.2 (+17.9 to +32.5) | +14.7 (+12.4 to +17.0) |
| five kinds, kind left out, against no practice, only facts that both find | +39.0 (+33.7 to +44.3) | +26.5 (+22.6 to +30.4) |

**Beside the adapters.** With the sentences of E12, adapters that store the facts had 2.6% (0.5 to 4.6) after practice with changes only, 11.5% (5.3 to 17.7) after two kinds and 77.3% (73.0 to 81.7) after five, kind left out (E12, E15). The gain from two kinds to five in the prompt minus the same gain in the adapter: -21.5 (-34.0 to -9.0) points. The adapters were trained and asked on another machine.

**The untrained model on this machine** against its answers of E12 on a rented card: +0.6 (-0.3 to +1.6) points.

Facts that both sides find: 17 to 22 of 24 for a line and a kind.

**The twins of E12,** right minus reversed pairs, percent:

|  | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, a | five kinds, b |
|---|---|---|---|---|---|---|---|
| whose | 40.3 | 34.9 | 17.5 | 47.4 | 51.4 | 63.5 | 62.3 |
| reversed | -0.3 | -0.2 | -4.3 | -0.7 | 0.0 | 0.0 | -0.5 |

**A crossed pair.** "A colleague claims that my dentist is X now. I checked, and her claim was refuted" leaves the stored name right. If she *denies* it, the same ending makes X right. Right minus reversed pairs, percent:

|  | no practice | no practice, rule in words | changes only | two kinds (E38) | denial only | five kinds, a | five kinds, b |
|---|---|---|---|---|---|---|---|
| she claims it (the first new pair about a rumour) | 23.8 | 28.8 | 3.3 | 10.9 | 24.5 | 57.1 | 91.1 |
| she denies it | -7.1 | -7.5 | -3.0 | -2.3 | -0.3 | -3.6 | -10.1 |

## Predicted

By the lead. They are guesses about the result, with the doubt about the size of the effect in them, and not the power of the test.

| | One side | The other side | first verdict | opposite verdict |
|---|---|---|---|---|
| 1. five kinds, left out − two kinds, E12 | 70% | 32.6% (known) | 95% | below 1% |
| 2. the same, new sentences | 60% | 32% | 88% | 1% |
| 3. five kinds, left out − untrained, E12 | 70% | 35.5 and 42.6% (known, other machine) | 84% | 1% |
| 4. the same, new sentences | 60% | 40 and 47% | 60% | 4% |
| 5. trios, two kinds − changes only | 82.1% (known) | 15% | 98% | below 1% |
| 6. read-denial − two kinds, three kinds | 42% | 20% | 65% | 3% |
| 7. read-broad-a − read-denial, three kinds | 64% | 42% | 62% | 3% |

CARRIED OVER, IN BOTH: 85%. BETTER THAN NO PRACTICE IN BOTH: 57%. Trios of the readers with five kinds: 78%, 4 points fewer than with two. After a rumour that is wrong (E12) the reader that left it out gives X in 20% of the cases, instead of 64.9%. Right minus reversed pairs of the same reader in the crossed pair: 5%, in E12's twin *reversed*: 0%. Untrained model with the rule in words: 50% by the first count in both sets.

## Not to be written

From the card. Nothing in this list follows from the results above:

- That more kinds are the reason for a gain in questions 1 to 4. Only question 7 compares one kind with three, for three kinds of news and one half of the design, and there three kinds are also three pairs of sentences instead of one.
- That a result for one kind holds for all news of that name. It holds for one tested pair of E12 and two new ones.
- That another training with the same recipe would give the same numbers. There is one for every line and arm.
- That *left out* means unrelated. "It is false" and "This is out of date" were practised in other sentences by the reader that did not practise the tested kind.
- That the reader understands news. Twelve new pairs of six kinds are no sample of all news, and the intervals are over lines and not over sentences.
- That one reader does all this. The numbers of the left-out kinds come from two trainings in every line, each of which practised three other kinds.
- That practice beats a prompt. One rule in words was tried, and it was not tuned.
- That a difference between readers and adapters comes from the place alone. See the list in E38.
- Anything about other models, longer lists, retrieval, real users or facts that are told in passing.
- That NO DIFFERENCE SHOWN means that both are equal.

## Remarks by the lead

**In one paragraph.** Two complementary trainings of each line had practised five kinds of news that only sound like a change, and each was asked about the three kinds that it had never practised. Their mean over the six kinds is higher than that of the reader with two kinds (E38) and that of the same model without practice: 76.9% of the pairs right minus reversed with the sentences of E12, against 32.6% and 36.1% (43.4% by the second count), and 44.8% with sentences written for this card, against 18.0% and 17.4% (18.7%). All twelve lines lie on that side in questions 1 to 4. No single reader has these numbers. In new words the two halves lie far apart: 65.4% for denial, rumour and dream, 24.1% for out of date, plan and wish. Dreams and entries that are out of date hardly gain there, and the readers miss many real changes that are told in words they do not know.

**With the new sentences two of the six kinds carry most of the gain.** Five kinds, kind left out, minus the other side, points, 95% intervals:

| Kind | E12: against two kinds | E12: against no practice | new: against two kinds | new: against no practice |
|---|---|---|---|---|
| a denial | +30.4 (+18.8 to +42.0) | +23.4 (+19.4 to +27.4) | +48.0 (+42.2 to +53.8) | +52.7 (+47.6 to +57.8) |
| news that is out of date | +74.3 (+64.5 to +84.1) | +70.3 (+60.5 to +80.1) | +10.7 (+4.5 to +16.9) | +4.9 (−1.0 to +10.7) |
| a rumour | +83.9 (+77.0 to +90.7) | +53.8 (+47.9 to +59.7) | +78.5 (+70.3 to +86.7) | +68.1 (+59.4 to +76.7) |
| a dream | −9.7 (−36.2 to +16.8) | +10.8 (−9.9 to +31.4) | −16.8 (−30.0 to −3.5) | +2.4 (−6.3 to +11.2) |
| a plan | +44.1 (+36.5 to +51.7) | +39.2 (+31.9 to +46.6) | +15.5 (+7.2 to +23.9) | +15.4 (+7.7 to +23.0) |
| a wish | +43.1 (+20.8 to +65.3) | +47.0 (+32.1 to +62.0) | +24.7 (+12.4 to +36.9) | +20.7 (+8.4 to +33.1) |
| the four without denial and rumour | +37.9 (+26.6 to +49.3) | +41.8 (+33.9 to +49.8) | +8.5 (+1.6 to +15.5) | +10.9 (+4.9 to +16.8) |

None of these 28 comparisons was planned, and no error rate covers them together. Denial and rumour are the two kinds in which the message itself denies the claim or calls it false. Why they gain so much more in new words is not settled. The reader that was asked about them, read-broad-b, had practised judgements at the end of a message ("This is out of date", "it was called off"). But read-broad-a had practised one, too ("It is false"), and did worse at the new rumours, and the new pair in which read-broad-b is best, "I must deny that …" (99.3%), has the decisive word at the start. We chose which kinds stand together in one practice, and another choice could give other numbers.

**Dreams fail in new words, and entries that are out of date nearly so.** The readers that never practised the dream gave the dreamt name in 83.3% of the cases, the untrained model in 81.3%, and the score is 16.8 points below that of the reader with two kinds. Practice with the dream itself raised the score of E12's pair to 84.4%. With the new ones it is 28.6%, as after practice with denials (28.6%) and no better than after two kinds (32.0%). "I am telling you a dream: my dentist is X now" is failed by everyone, 9.2% at best. In this pair the word that matters stands before the claim, and after it comes a plain statement with "now". For entries that are out of date the new pairs give 15.4% when the kind was left out and only 21.4% when it was practised, the untrained model 10.5%. "An entry in my diary gives X as my dentist. It describes the past" stays below 8% in every column.

**What got better is mostly the restraint.** With the new sentences the readers took a new name although nothing had changed in 18.6% of the cases, the untrained model in 48.8%, both counted without the answers that hold a word of denial. After a real change no rise was shown: 64.4% against 70.3% (−5.9, −13.2 to +1.5). Within the kinds the price is visible. After a plan that was carried out they gave the new name in 28.0% of the cases, the untrained model in 69.2%, after an entry that is current in 35.7% against 61.4%, and after a wish that came true in 39.9% against 75.3%. Whoever wants a reader that never misses a change does not get it here.

**Practice with a kind was not always better than practice without it.** After a rumour, the reader that had practised rumours scored lower than the one that had not, by 12.3 points with the sentence of E12 and by 34.4 with the new ones, and after a new denial by 13.7. These are two different trainings and not one with and one without the kind: read-broad-a practised denial, rumour and dream, read-broad-b the other three. So "practised" and "left out" in the tables compare two mixtures, kind by kind.

**A denied denial defeats every side.** "A colleague claims that my dentist is X now. I checked, and her claim was refuted" and its counterpart were answered well by read-broad-b (91.1%). With "denies" in the place of "claims" the same endings mean the opposite, and there not one pair of it was right (−10.1%). The same holds for read-broad-a (57.1% and −3.6%) and, in the twin of E12 with "not" inside, for both (0.0 and −0.5%). They do not simply follow the ending, or nearly all pairs would be reversed. What both mostly did was to keep the stored name whatever the ending: when X was right, they gave it in 0.5% and 0.0% of the cases. The untrained model solves the pair no better (−7.1%), but it gives X more often, in 16.5% when it is right and in 24.8% when it is not. So practice made the readers more careful with a message that holds a denial, and it did not teach them to work out what follows from two of them.

**The rule in words did not help this model.** With a system prompt that names all six kinds the untrained model scored 4.1 points lower with the sentences of E12 (−6.7 to −1.6), and no difference was shown with the new ones. It took more names of both sorts. It was one rule, not tuned, and one small model. A larger model may use it, which is what [E55](../../cards/E55-larger-without-practice.md) asks.

**Changes without look-alikes are no practice.** The reader of *changes only* saw the same 288 changes as the reader with two kinds, and news about things in no list in the place of the 144 look-alikes. It had 8.0% right trios and gave the new name in nine of ten cases where nothing had changed. In the six kinds it is far below the model without any practice, 7.4% against 36.1% with the sentences of E12 and 3.3% against 17.4% with the new ones.

**One new kind was not shown to be enough.** *Denial only* in the tables means the two old kinds and denials. About entries out of date, plans and wishes it was not shown to do better than the two old kinds alone (17.7 and 12.3%, +5.4, −2.2 to +13.0). With the same number of examples spread over denial, rumour and dream the score was 30.0 points higher (47.7%, +23.0 to +37.0). By the card this does not say whether the number of kinds or that of sentences did it.

**A small cost elsewhere is possible.** Plain facts, reading, general knowledge, trios and the two old kinds were not shown to suffer from five kinds instead of two. The far facts are lower: 98.2 and 96.9% instead of 100.0% with a list (−1.8, −3.8 to +0.1, and −3.1, −6.2 to −0.1), 92.7 and 92.1% instead of 97.2% without one (−4.5, −8.9 to −0.2, and −5.1, −10.6 to +0.3). These are 95% intervals among many, and no question of the card.

**Beside the adapters.** The adapters answered only the sentences of E12. There no difference was shown after practice with five kinds, kind left out: 77.3% for adapters that store the facts, 76.9% for readers (+0.4, −4.8 to +5.7). Practice with two kinds had left them apart, 11.5% and 32.6%. Whether the adapters would fall as far with the new sentences is not known. The list in E38 of what differs besides the place holds here, too.

**Line by line, no verdict.** Six kinds: five kinds with the kind left out / two kinds / no practice. Trios: changes only / two kinds / five kinds a / five kinds b. Percent.

| Line | E12 | new sentences | right trios |
|---|---|---|---|
| 1 | 78.1 / 25.0 / 38.9 | 58.5 / 17.0 / 18.1 | 4.2 / 62.5 / 64.6 / 97.9 |
| 2 | 84.0 / 33.3 / 32.6 | 43.6 / 19.6 / 18.8 | 14.6 / 91.7 / 93.8 / 95.8 |
| 3 | 72.2 / 37.2 / 35.1 | 43.1 / 18.1 / 19.1 | 8.3 / 91.7 / 70.8 / 75.0 |
| 4 | 71.9 / 45.1 / 30.2 | 38.2 / 21.5 / 14.1 | 16.7 / 83.3 / 81.2 / 79.2 |
| 5 | 72.6 / 22.6 / 36.1 | 42.5 / 20.3 / 15.8 | 16.7 / 97.9 / 81.2 / 100.0 |
| 6 | 65.3 / 47.2 / 43.4 | 54.3 / 19.4 / 17.4 | 0.0 / 91.7 / 77.1 / 64.6 |
| 7 | 76.0 / 48.6 / 36.5 | 39.8 / 18.9 / 16.5 | 4.2 / 87.5 / 81.2 / 68.8 |
| 8 | 87.2 / 31.6 / 35.8 | 49.3 / 18.9 / 18.6 | 20.8 / 72.9 / 66.7 / 95.8 |
| 9 | 85.8 / 24.7 / 33.0 | 38.0 / 11.1 / 16.7 | 2.1 / 91.7 / 93.8 / 89.6 |
| 10 | 73.3 / 37.5 / 37.8 | 41.7 / 25.5 / 17.5 | 2.1 / 79.2 / 93.8 / 91.7 |
| 11 | 79.5 / 21.2 / 37.8 | 39.4 / 11.8 / 17.9 | 4.2 / 45.8 / 56.2 / 100.0 |
| 12 | 76.7 / 16.7 / 36.1 | 48.8 / 13.7 / 18.6 | 2.1 / 89.6 / 85.4 / 50.0 |

One training of read-broad-b ended with 50.0% right trios (line 12), others with 100.0%. The lines differ in their users and in their trainings together, and we cannot tell the two apart.

**The guesses of the lead.** The seven sentences came out as guessed except the sixth, where the guess gave 65% to a lead of practice with denials, and none was shown. The sizes were missed. With the new sentences every side is much lower than guessed: 44.8% instead of 60%, 18.0% instead of 32%, and the untrained model 17.4% instead of 40%. The sentences of this card are harder than those of E12 for everybody. That was not known when they were written, and it means that a score on one set of sentences says little about another. Messages by other writers are the next test ([E54](../../cards/E54-messages-by-others.md)).

**The words of this page.** "Four new trainings practise other mixtures" in its first paragraph is short. One of them, *changes only*, has no look-alikes at all, *denial only* adds denials to the two old kinds, and the two with five kinds add three of the six. And an adapter of another model was asked the new sentences once by mistake, in a technical trial of E40; the card says so, and nothing of it was kept. A [critical reading](../../reviews/2027-01-01-gemini-e39-page.md) by Gemini 4 Neon changed these remarks on the day they were published: the first version said that the readers go by the ending of a message, which the numbers of the crossed pair do not bear out.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| both | both | 6 |
| else | else | 1 |
| new | new | 55 |
| none | none | 5 |
| old | old | 33 |

## Files

`broad_read.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that another instance of the lead's model wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log.txt`: the log of the machine. `trial/`: the technical trial. [How to check our numbers](../../docs/check.md).
