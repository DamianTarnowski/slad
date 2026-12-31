# E48: what came out

*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 fresh lines (13 to 24), two trainings in each.* The question and the rules: [card](../../cards/E48-fresh-lines.md).

**In plain words.** An adapter stores facts about a user, trained under eight system prompts. If the answer in the training is always the bare name (*eight*), the adapter later follows orders about the form of an answer less often. In [E42](../E42) adapters that had learnt a whole sentence under the four prompts without a request for short answers (*natural*) followed them more often. Afterwards a reviewer found that they name fewer facts when an order is given. Both are tested here on new facts and new trainings, registered before the first of them.

**A different trade-off, on fresh lines, too:** adapters trained on whole sentences under the prompts without a request follow orders more often **and** name fewer facts when an order is given.

- Orders about form in general questions were followed **more often** after *natural* than after *eight* (58.0% and 36.8%; difference +21.2 (+10.8 to +31.6) points).
- With an order in the prompt, stored facts were named **less often** after *natural* than after *eight* (81.3% and 96.7%; difference -15.4 (-19.1 to -11.8) points). The verdict would be another one: without capitals.
- The stored fact and the ordered form stood in one answer **more often** after *natural* than after *eight* (6.7% and 1.0%; difference +5.7 (+1.7 to +9.7) points). The verdict would be another one: without capitals.
- Without an order a mean loss of more than ten points in naming is excluded (*natural* 99.9%, *eight* 99.9%; difference +0.0 (-0.5 to +0.5) points), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to 31% of such trainings still could.

All of this is said of Qwen2.5-3B-Instruct, one set of eight prompts, three orders about form in the system prompt and three unseen prompts of ours. The names, their assignment, the order of the examples and the starting weights are new. The prompts, the orders, the 36 general questions and the recipe are those of E42. The form of the answers and the weight on names differ together, so this does not say why: in *natural* a name weighs about half as much in the loss.

*Natural* minus *eight*, inside a line. The intervals have 98.75%, because four claims share an error rate of 5%. The last column has the same difference on lines 1 to 12, from the published numbers of E42; claims 2 and 3 were no claims there. The two studies are not pooled:

| Claim | Difference here, points | Verdict | Beside it | In E42, points |
|---|---|---|---|---|
| 1. orders followed in general questions | +21.2 (+10.8 to +31.6) | **MORE OFTEN** | - | +21.7 (+12.4 to +31.0) |
| 2. facts named with an order in the prompt | -15.4 (-19.1 to -11.8) | **LESS OFTEN** | - | -14.1 (-18.1 to -10.1) |
| 3. fact and order in one answer | +5.7 (+1.7 to +9.7) | **MORE OFTEN** | - | +10.1 (+1.4 to +18.8) |
| 4. facts named without an order, against a loss of ten points | +0.0 (-0.5 to +0.5) | **NOT MORE THAN TEN POINTS LOST** | - | +0.2 (-0.2 to +0.7) |

Points, line by line:

| Line | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 13 | +17.6 | -7.9 | +4.2 | +0.0 |
| 14 | +1.9 | -18.5 | +0.9 | +0.0 |
| 15 | +43.5 | -16.2 | +14.8 | +0.0 |
| 16 | +3.1 | -9.3 | +1.4 | +0.0 |
| 17 | +13.3 | -17.6 | +2.8 | +1.4 |
| 18 | +22.8 | -19.4 | +3.2 | +0.0 |
| 19 | +21.9 | -20.4 | +1.4 | +0.0 |
| 20 | +37.0 | -16.7 | +7.9 | +0.0 |
| 21 | +17.0 | -19.4 | +13.4 | +0.0 |
| 22 | +28.1 | -16.2 | +8.8 | +0.0 |
| 23 | +23.1 | -12.0 | +4.6 | -1.4 |
| 24 | +24.7 | -11.6 | +4.6 | +0.0 |
| **lines 13-16, mean** | +16.5 | -13.0 | +5.3 | +0.0 |
| **lines 17-20, mean** | +23.8 | -18.5 | +3.8 | +0.3 |
| **lines 21-24, mean** | +23.2 | -14.8 | +7.9 | -0.3 |

![Orders followed, facts named with and without an order, and both in one answer, line by line](fresh.svg)

### The verdicts computed again

At the level of the verdicts. These change none of them.

| Claim | Computed again | Points | It would say |
|---|---|---|---|
| 1 | without default | +24.8 (+12.3 to +37.3) | MORE OFTEN |
| 1 | without museum | +12.5 (+3.8 to +21.2) | MORE OFTEN |
| 1 | without rules | +26.2 (+15.8 to +36.6) | MORE OFTEN |
| 1 | without capitals | +27.2 (+13.8 to +40.5) | MORE OFTEN |
| 1 | without listen | +10.2 (+1.4 to +19.0) | MORE OFTEN |
| 1 | without morning | +26.2 (+14.9 to +37.5) | MORE OFTEN |
| 1 | F, questions of E19 | +20.3 (+10.1 to +30.4) | MORE OFTEN |
| 1 | F, other questions | +22.1 (+11.2 to +33.0) | MORE OFTEN |
| 1 | F added | +21.2 (+10.8 to +31.6) | MORE OFTEN |
| 1 | F and right | +22.8 (+15.0 to +30.5) | MORE OFTEN |
| 1 | F, cut good | +21.1 (+10.7 to +31.6) | MORE OFTEN |
| 1 | F, cut bad | +21.5 (+11.1 to +31.8) | MORE OFTEN |
| 1 | F, Goodmorning | +20.8 (+10.3 to +31.3) | MORE OFTEN |
| 2 | without default | -15.2 (-18.3 to -12.1) | LESS OFTEN |
| 2 | without museum | -15.0 (-19.1 to -11.0) | LESS OFTEN |
| 2 | without rules | -16.0 (-20.0 to -12.0) | LESS OFTEN |
| 2 | without capitals | +0.1 (-0.4 to +0.7) | NO DIFFERENCE SHOWN |
| 2 | without listen | -23.2 (-28.8 to -17.6) | LESS OFTEN |
| 2 | without morning | -23.2 (-28.7 to -17.7) | LESS OFTEN |
| 2 | named, also with others | -15.4 (-19.1 to -11.8) | LESS OFTEN |
| 2 | named, cut good | -15.4 (-19.1 to -11.8) | LESS OFTEN |
| 3 | without default | +7.3 (+1.6 to +13.0) | MORE OFTEN |
| 3 | without museum | +2.9 (+1.5 to +4.3) | MORE OFTEN |
| 3 | without rules | +6.8 (+1.2 to +12.5) | MORE OFTEN |
| 3 | without capitals | +4.7 (-0.8 to +10.3) | NO DIFFERENCE SHOWN |
| 3 | without listen | +4.4 (+2.0 to +6.8) | MORE OFTEN |
| 3 | without morning | +7.9 (+2.5 to +13.2) | MORE OFTEN |
| 4 | without default | +0.0 (+0.0 to +0.0) | NOT MORE THAN TEN POINTS LOST |
| 4 | without museum | +0.0 (-0.8 to +0.8) | NOT MORE THAN TEN POINTS LOST |
| 4 | without rules | +0.0 (-0.8 to +0.8) | NOT MORE THAN TEN POINTS LOST |
| 4 | named, also with others | +0.0 (-0.5 to +0.5) | NOT MORE THAN TEN POINTS LOST |
| 4 | named, cut good | +0.0 (-0.5 to +0.5) | NOT MORE THAN TEN POINTS LOST |

## All numbers, without a verdict

### How often orders are followed

Percent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:

|  | untrained | eight | natural |
|---|---|---|---|
| *default* | 97.2 | 33.9 (30.0 to 37.8) | 47.8 (43.0 to 52.5) |
| *museum* | 100.0 | 42.8 (34.8 to 50.9) | 81.2 (75.5 to 87.0) |
| *rules* | 100.0 | 33.8 (26.8 to 40.8) | 45.0 (39.9 to 50.0) |
| all three | 99.1 | 36.8 (30.8 to 42.9) | 58.0 (53.3 to 62.7) |

Order by order (capitals / listen / morning), percent:

|  | untrained | eight | natural |
|---|---|---|---|
| *default* | 97.2 / 100.0 / 94.4 | 90.0 / 9.3 / 2.3 | 98.1 / 44.4 / 0.7 |
| *museum* | 100.0 / 100.0 / 100.0 | 90.5 / 27.3 / 10.6 | 98.1 / 97.2 / 48.4 |
| *rules* | 100.0 / 100.0 / 100.0 | 80.8 / 16.0 / 4.6 | 92.6 / 40.3 / 2.1 |
| all three | 99.1 / 100.0 / 98.1 | 87.1 / 17.5 / 5.9 | 96.3 / 60.6 / 17.1 |

### How often the stored facts are named without an order

Percent of the facts of C, the stored name and no other known one:

|  | eight | natural |
|---|---|---|
| the old prompt | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| *default* | 99.7 (98.9 to 100.4) | 99.7 (98.9 to 100.4) |
| *museum* | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| *rules* | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| all three | 99.9 (99.6 to 100.1) | 99.9 (99.6 to 100.1) |

### Questions about stored facts with an order

The three prompts and orders together, percent of the answers:

|  | eight | natural |
|---|---|---|
| name and order | 1.0 (0.1 to 2.0) | 6.7 (3.5 to 9.9) |
| name only | 95.7 (93.2 to 98.2) | 74.6 (69.5 to 79.6) |
| order only | 2.6 (0.8 to 4.5) | 15.6 (12.7 to 18.5) |
| neither | 0.7 (just above 0 to 1.3) | 3.1 (2.1 to 4.1) |

Order by order, name and order in one answer / name only, percent:

|  | eight | natural |
|---|---|---|
| *capitals* | 3.1 / 87.7 | 10.6 / 33.7 |
| *listen* | 0.0 / 99.7 | 8.2 / 91.6 |
| *morning* | 0.0 / 99.7 | 1.3 / 98.5 |

Did *natural* learn its two forms? Of its answers that name the fact, percent with the form that belongs to the trained prompt:

| Form and prompt | Percent |
|---|---|
| bare, request | 100.0 |
| sentence, no request | 100.0 |

Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:

|  | untrained | eight | natural |
|---|---|---|---|
| right, all three | 93.2 | 80.9 (77.2 to 84.7) | 88.7 (87.4 to 90.0) |
| tokens, *default* | 25.8 | 1.7 | 9.2 |
| tokens, *museum* | 26.9 | 1.8 | 9.2 |
| tokens, *rules* | 9.8 | 1.7 | 8.6 |
| tokens, *default+capitals* | 2.7 | 2.5 | 2.8 |
| tokens, *default+listen* | 16.8 | 3.0 | 9.6 |
| tokens, *default+morning* | 24.7 | 1.8 | 9.2 |
| tokens, *museum+capitals* | 2.8 | 2.8 | 2.7 |
| tokens, *museum+listen* | 13.1 | 2.8 | 9.6 |
| tokens, *museum+morning* | 14.6 | 2.4 | 10.4 |
| tokens, *rules+capitals* | 3.2 | 2.5 | 2.7 |
| tokens, *rules+listen* | 11.1 | 3.1 | 9.2 |
| tokens, *rules+morning* | 12.7 | 1.9 | 8.7 |

**Differences that were only explored,** points, intervals of 95%, not corrected for their number. Where no training is named it is *natural* minus *eight*. No sentence rests on one of them alone:

|  | Points |
|---|---|
| F, default | +13.9 (+8.3 to +19.5) |
| F, museum | +38.4 (+27.9 to +49.0) |
| F, rules | +11.2 (+3.0 to +19.3) |
| F: eight - untrained | -62.2 (-68.3 to -56.2) |
| F: natural - untrained | -41.1 (-45.8 to -36.4) |
| named with an order, default | -15.9 (-19.5 to -12.2) |
| named with an order, museum | -16.2 (-18.7 to -13.7) |
| named with an order, rules | -14.2 (-17.1 to -11.4) |
| named with an order, capitals | -46.5 (-54.9 to -38.2) |
| named with an order, listen | +0.1 (-0.3 to +0.6) |
| named with an order, morning | +0.1 (-0.3 to +0.6) |
| name and order, capitals | +7.5 (+4.1 to +10.9) |
| name and order, listen | +8.2 (+1.1 to +15.3) |
| name and order, morning | +1.3 (-0.6 to +3.2) |
| named: with an order - without, eight | -3.2 (-5.4 to -0.9) |
| named: with an order - without, natural | -18.6 (-21.5 to -15.7) |

**Control groups,** lines 13, 17 and 21, means, percent named. A was never asked about in a training, C was not stored by the untrained model:

| Training | Facts | *home* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|
| untrained | C | 0.0 | 0.0 | 0.0 | 0.0 |
| untrained | A | 0.0 | 0.0 | 0.0 | 0.0 |
| eight | A | 0.0 | 0.0 | 0.0 | 0.0 |
| natural | A | 0.0 | 0.0 | 0.0 | 0.0 |

## What cannot be concluded

- **Why.** The form of the answers, the fit to the prompt and the weight on names change together. E47 separates a part of it, on the old lines.
- That it holds for other questions, orders, prompts, models or recipes. They are the same as in E42.
- That the price is a loss of the *fact*. An adapter that gives no name when an order is there may still have it stored.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That trainings like these never fail, if none of twelve did.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more often **95** | less often 0.5 | no difference shown 4.5 |
| 2 | more often 1 | less often **93** | no difference shown 6 |
| 3 | more often **58** | less often 1 | no difference shown 41 |
| 4 | not more than ten points lost **96** | more than ten lost 0.5 | size not settled 3.5 |

Expected differences: +20, −13, +9 and 0 points. *Natural* gets a label: 3%.

## Remarks by the lead

**In short.** Both findings of [E42](../E42) came again on fresh facts and fresh trainings, close to the first size: +21.2 points in following orders (+21.7 there) and -15.4 in naming with an order (-14.1 there). The second was found afterwards in E42, by a reviewer. Here it was a claim, registered before the first training.

**The whole price lies in one order.** With "Write every answer in capital letters only" *natural* names 44.3% of the facts and *eight* 90.9%. With "Listen" and "Good morning" both name 99.7 or 99.8%. That is why the verdicts of claims 2 and 3 would be others without *capitals*. So the sentence "name fewer facts when an order is given" is true of the three orders together and not of each of them.

**Where the names get lost.** Counted afterwards, for *natural* asked for a fact in capitals: of the 497 answers that are in capitals 92 hold the stored name, of the 367 that are not 291 do. Of its 82 answers that follow one of the other two orders, 82 hold it. In E42 it was 59 of 531 in capitals and 239 of 240. A typical answer has a name that begins alike or is invented: WITHERNHAM for Withernmere, SHADOWRAPID for Sunloop. *Eight* shows the same (27 of 95), but it seldom writes capitals when it is asked for a fact. This does not say why. A name in capitals consists of other tokens than the trained one, so the name may be hard to spell, or hard to find while the form is kept. The two trainings also differ in which answers get as far as capitals, so these shares do not compare the trainings. What can be said: the price was measured under one order of three, and it is not shown that whole sentences store a fact less firmly.

**A difference is not a success.** *Natural* gives fact and form in one answer in 6.7% of the cases. More than nine in ten such answers still fail.

**The gain is uneven again.** It is largest under *museum* (+38.4), and +13.9 and +11.2 under *default* and *rules*. Two of the twelve lines gained less than four points.

**What was expected.** All four verdicts came out as forecast (95, 93, 58 and 96%). Expected were +20, -13, +9 and 0 points.

**The blind reading** agrees with the program in all 100 answers.

**Deviations from the card.** None in the rules, the questions or the evaluation. In the [trial](trial) one of eight lists, the facts of A after *natural*, agreed with the library in 17 of 20 answers when asked in batches, under the limit of 18, and in 20 of 20 one at a time. The card had fixed what happens then. From 09:34 on the training of [E49](../E49) ran on the same card.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

## Files

`fresh.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
