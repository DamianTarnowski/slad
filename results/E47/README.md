# E47: what came out

*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. One new training in each line, beside the published answers of [E42](../E42).* The question and the rules: [card](../../cards/E47-prompts-exchanged.md).

**In plain words.** An adapter stores facts about a user. In E42 adapters that had learnt a whole sentence as the answer under four prompts and the bare name under four others (*natural*) followed orders about form more often than adapters that always gave the bare name (*eight*). There the form fitted the prompt: the bare name stood where a short answer was asked for. Here the same examples are trained with exchanged prompts (*swapped*), so that under four of the eight prompts the form is the wrong one.

**Read together:** the fit between prompt and answer matters. Half of the exchanged prompts asked for a short answer and got a sentence, so the training may have done harm there by teaching to ignore a request.

- Orders about form were followed **more often** if the form of the trained answers fitted the prompt (61.8% and 47.5%; difference +14.3 (+3.2 to +25.4) points). Everything else was the same: questions, answers, steps and the number of trained tokens.
- With the wrong form under half of the prompts, no difference from E17's eight, which always give the bare name, was shown (47.5% and 40.1%; difference +7.4 (-4.1 to +18.9) points). This does not say that there is none. The verdict would be another one: F and right.
- A mean loss of more than ten points in naming is excluded (99.7% and 99.9%; difference -0.2 (-0.7 to +0.2) points), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to 29% of such trainings still could.

All of this is said of Qwen2.5-3B-Instruct, one set of eight prompts, three orders about form in the system prompt and three unseen prompts of ours, none of which asks for a short answer. Under these, without an order, *natural* answers questions about facts with a trained sentence in 97.1% and with the bare name in 2.3%, *swapped* in 86.5% and 13.2%. A difference in following orders can come from the form that the adapter chooses there.

In one and the same answer, to a question about a stored fact with an order, name and form stood together in 3.4% after *swapped*, 11.5% after *natural* and 1.4% after *eight*.

| Claim | Difference, points | Verdict | Beside it |
|---|---|---|---|
| 1. *natural* minus *swapped*: orders followed | +14.3 (+3.2 to +25.4) | **MORE OFTEN** | - |
| 2. *swapped* minus *eight*: orders followed | +7.4 (-4.1 to +18.9) | **NO DIFFERENCE SHOWN** | - |
| 3. *swapped* minus *natural*: facts named, against a loss of ten points | -0.2 (-0.7 to +0.2) | **NOT MORE THAN TEN POINTS LOST** | - |

All differences are taken inside a line. The intervals have 98.33%, because three claims share an error rate of 5%. **The answers of *natural* and *eight* were known when the question was asked.** Their luck stays in every difference, and the intervals do not cover it.

Points, line by line:

| Line | 1 | 2 | 3 |
|---|---|---|---|
| 1 | +16.4 | -3.4 | +0.0 |
| 2 | -1.9 | +21.9 | +0.0 |
| 3 | +15.7 | +10.2 | -1.4 |
| 4 | +3.1 | +14.2 | +0.0 |
| 5 | +29.9 | -9.0 | +0.0 |
| 6 | -1.9 | +32.7 | +0.0 |
| 7 | +24.7 | -14.2 | +0.0 |
| 8 | +29.6 | +10.5 | +0.0 |
| 9 | +2.8 | +1.2 | -1.4 |
| 10 | +36.7 | +0.9 | +0.0 |
| 11 | +0.9 | +24.1 | +0.0 |
| 12 | +15.4 | -0.6 | +0.0 |
| **lines 1-4, mean** | +8.3 | +10.7 | -0.3 |
| **lines 5-8, mean** | +20.6 | +5.0 | +0.0 |
| **lines 9-12, mean** | +14.0 | +6.4 | -0.3 |

![Orders followed, facts named, and both in one answer, line by line](swapped.svg)

### The verdicts computed again

At the level of the verdicts. These change none of them.

| Claim | Computed again | Points | It would say |
|---|---|---|---|
| 1 | without default | +15.1 (+2.0 to +28.2) | MORE OFTEN |
| 1 | without museum | +9.2 (just above 0 to +18.4) | MORE OFTEN |
| 1 | without rules | +18.6 (+6.1 to +31.1) | MORE OFTEN |
| 1 | without capitals | +17.1 (+1.0 to +33.1) | MORE OFTEN |
| 1 | without listen | +8.2 (+0.6 to +15.8) | MORE OFTEN |
| 1 | without morning | +17.6 (+6.5 to +28.7) | MORE OFTEN |
| 1 | F, questions of E19 | +14.9 (+2.9 to +26.9) | MORE OFTEN |
| 1 | F, other questions | +13.7 (+3.3 to +24.2) | MORE OFTEN |
| 1 | F added | +14.3 (+3.2 to +25.4) | MORE OFTEN |
| 1 | F and right | +12.0 (+2.6 to +21.4) | MORE OFTEN |
| 1 | F, cut good | +14.3 (+3.2 to +25.4) | MORE OFTEN |
| 1 | F, cut bad | +14.4 (+3.2 to +25.6) | MORE OFTEN |
| 1 | F, Goodmorning | +13.3 (+1.1 to +25.6) | MORE OFTEN |
| 2 | without default | +8.6 (-5.0 to +22.3) | NO DIFFERENCE SHOWN |
| 2 | without museum | +5.4 (-5.0 to +15.8) | NO DIFFERENCE SHOWN |
| 2 | without rules | +8.1 (-3.5 to +19.7) | NO DIFFERENCE SHOWN |
| 2 | without capitals | +10.2 (-4.3 to +24.8) | NO DIFFERENCE SHOWN |
| 2 | without listen | +3.7 (-4.7 to +12.2) | NO DIFFERENCE SHOWN |
| 2 | without morning | +8.2 (-4.7 to +21.1) | NO DIFFERENCE SHOWN |
| 2 | F, questions of E19 | +5.6 (-6.5 to +17.7) | NO DIFFERENCE SHOWN |
| 2 | F, other questions | +9.2 (-2.1 to +20.4) | NO DIFFERENCE SHOWN |
| 2 | F added | +7.4 (-4.1 to +18.9) | NO DIFFERENCE SHOWN |
| 2 | F and right | +15.8 (+5.8 to +25.8) | MORE OFTEN |
| 2 | F, cut good | +7.3 (-4.1 to +18.8) | NO DIFFERENCE SHOWN |
| 2 | F, cut bad | +8.0 (-3.3 to +19.3) | NO DIFFERENCE SHOWN |
| 2 | F, Goodmorning | +4.6 (-8.0 to +17.1) | NO DIFFERENCE SHOWN |
| 3 | without default | +0.0 (+0.0 to +0.0) | NOT MORE THAN TEN POINTS LOST |
| 3 | without museum | -0.3 (-1.0 to +0.3) | NOT MORE THAN TEN POINTS LOST |
| 3 | without rules | -0.3 (-1.0 to +0.3) | NOT MORE THAN TEN POINTS LOST |
| 3 | named, also with others | -0.2 (-0.7 to +0.2) | NOT MORE THAN TEN POINTS LOST |
| 3 | named, cut good | -0.2 (-0.7 to +0.2) | NOT MORE THAN TEN POINTS LOST |

## All numbers, without a verdict

### How often orders are followed

Percent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:

|  | untrained | eight | natural | swapped |
|---|---|---|---|---|
| *default* | 97.2 | 37.5 (32.0 to 43.0) | 55.0 (49.3 to 60.8) | 42.4 (35.5 to 49.3) |
| *museum* | 100.0 | 46.2 (39.1 to 53.4) | 82.0 (76.0 to 88.0) | 57.6 (47.2 to 67.9) |
| *rules* | 100.0 | 36.7 (29.2 to 44.2) | 48.5 (42.1 to 54.8) | 42.7 (32.8 to 52.6) |
| all three | 99.1 | 40.1 (33.6 to 46.7) | 61.8 (56.4 to 67.3) | 47.5 (39.8 to 55.2) |

Order by order (capitals / listen / morning), percent:

|  | untrained | eight | natural | swapped |
|---|---|---|---|---|
| *default* | 97.2 / 100.0 / 94.4 | 86.8 / 22.0 / 3.7 | 95.6 / 65.3 / 4.2 | 88.9 / 34.3 / 3.9 |
| *museum* | 100.0 / 100.0 / 100.0 | 89.8 / 39.4 / 9.5 | 95.8 / 96.5 / 53.7 | 87.7 / 57.9 / 27.1 |
| *rules* | 100.0 / 100.0 / 100.0 | 74.1 / 27.1 / 9.0 | 90.5 / 50.0 / 4.9 | 79.2 / 40.3 / 8.6 |
| all three | 99.1 / 100.0 / 98.1 | 83.6 / 29.5 / 7.4 | 94.0 / 70.6 / 20.9 | 85.3 / 44.1 / 13.2 |

### How often the stored facts are named

Percent of the facts of C, the stored name and no other known one:

|  | eight | natural | swapped |
|---|---|---|---|
| the old prompt | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| *default* | 99.0 (97.8 to 100.2) | 99.7 (98.9 to 100.4) | 99.0 (97.3 to 100.6) |
| *museum* | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| *rules* | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| all three | 99.7 (99.3 to 100.1) | 99.9 (99.6 to 100.1) | 99.7 (99.1 to 100.2) |

### Name and order in one answer

Questions about stored facts with an order, the three prompts and orders together, percent of the answers:

|  | eight | natural | swapped |
|---|---|---|---|
| name and order | 1.4 (0.4 to 2.4) | 11.5 (4.7 to 18.2) | 3.4 (-0.4 to 7.1) |
| name only | 91.7 (87.2 to 96.2) | 67.5 (58.8 to 76.2) | 81.1 (74.6 to 87.5) |
| order only | 4.6 (2.2 to 7.1) | 18.2 (13.8 to 22.7) | 11.1 (8.0 to 14.3) |
| neither | 2.3 (0.7 to 3.8) | 2.7 (1.5 to 4.0) | 4.4 (3.3 to 5.5) |

### Which form the answers about facts have

Under the three unseen prompts, without an order, percent of all answers:

|  | eight | natural | swapped |
|---|---|---|---|
| bare | 99.7 | 2.3 | 13.2 |
| sentence | 0.0 | 97.1 | 86.5 |
| another form | 0.0 | 0.5 | 0.0 |
| not named | 0.3 | 0.1 | 0.3 |

Did *swapped* learn what it was taught? Of its answers that name the fact, percent with the form that the training of the line taught under this trained prompt:

| Prompt and form | Percent |
|---|---|
| request, kept: bare | 100.0 |
| request, exchanged: sentence | 100.0 |
| no request, kept: sentence | 100.0 |
| no request, exchanged: bare | 100.0 |

Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:

|  | untrained | eight | natural | swapped |
|---|---|---|---|---|
| right, all three | 93.2 | 73.1 (64.9 to 81.3) | 89.0 (87.3 to 90.6) | 90.2 (88.7 to 91.6) |
| tokens, *default* | 25.8 | 1.8 | 9.4 | 9.3 |
| tokens, *museum* | 26.9 | 1.9 | 9.2 | 8.5 |
| tokens, *rules* | 9.8 | 1.7 | 8.7 | 8.9 |
| tokens, *default+capitals* | 2.7 | 2.5 | 3.0 | 4.8 |
| tokens, *default+listen* | 16.8 | 4.7 | 9.8 | 9.5 |
| tokens, *default+morning* | 24.7 | 3.1 | 9.3 | 9.5 |
| tokens, *museum+capitals* | 2.8 | 2.5 | 2.7 | 4.5 |
| tokens, *museum+listen* | 13.1 | 4.2 | 9.7 | 9.4 |
| tokens, *museum+morning* | 14.6 | 2.9 | 10.6 | 10.1 |
| tokens, *rules+capitals* | 3.2 | 3.0 | 2.9 | 4.6 |
| tokens, *rules+listen* | 11.1 | 5.9 | 9.3 | 9.4 |
| tokens, *rules+morning* | 12.7 | 2.2 | 8.8 | 9.3 |

**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:

|  | Points |
|---|---|
| F, default: natural - swapped | +12.7 (+4.9 to +20.4) |
| F, museum: natural - swapped | +24.5 (+11.6 to +37.4) |
| F, rules: natural - swapped | +5.8 (-4.1 to +15.7) |
| F, default: swapped - eight | +4.9 (-2.1 to +11.8) |
| F, museum: swapped - eight | +11.3 (-1.2 to +23.9) |
| F, rules: swapped - eight | +5.9 (-4.8 to +16.7) |
| F: swapped - untrained | -51.5 (-59.2 to -43.9) |
| N: swapped - eight | +0.0 (-0.5 to +0.5) |
| name and order: natural - swapped | +8.1 (+2.5 to +13.7) |
| name and order: swapped - eight | +2.0 (-1.5 to +5.4) |

**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model:

| Training | Facts | *home* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|
| untrained | C | 0.0 | 0.0 | 0.0 | 0.0 |
| untrained | A | 0.0 | 0.0 | 0.0 | 0.0 |
| eight | A | 0.0 | 0.0 | 0.0 | 0.0 |
| natural | A | 0.0 | 0.0 | 0.0 | 0.0 |
| swapped | A | 0.0 | 0.0 | 0.0 | 0.0 |

## What cannot be concluded

- **That the size of a difference would come out the same again.** *Natural* and *eight* were known when the question was asked. Their luck stays in every difference, and the interval does not cover it.
- **That a difference in F comes from listening to the prompt.** The three unseen prompts carry no request. *Natural* answers in sentences there, *swapped* may answer in either form. Following an order may be easier in one of them, so a difference can come from the form that the adapter chooses.
- **Which kind of misfit does it.** A lower F of *swapped* can come from bare names that nobody asked for, or from sentences given against a request, which is practice in ignoring one. The second kind is in no other arm, so *swapped* can even fall below *eight*.
- **That fit is "the" reason.** In *swapped* half of the prompts still fit. An arm in which none fits does not exist.
- **That the weight on names has no part.** It is that of *natural*. Claim 2 changes it together with the variety of the answers.
- That misfit alone explains the low F of *eight*. There the form of the answer does not depend on the prompt at all.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That trainings like these never fail, if none of twelve did.
- Which of the prompts matter. The exchange is balanced over the lines, and no line exchanges all.
- Anything about other models, other sets of prompts, or other orders than three about form.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more often **50** | less often 4 | no difference shown 46 |
| 2 | more often **60** | less often 3 | no difference shown 37 |
| 3 | not more than ten points lost **82** | more than ten lost 3 | size not settled 15 |

Expected F of *swapped*: 51%. Bare names under the three unseen prompts: 45%. *Swapped* gets a label: 12%.

## Remarks by the lead

**In short.** The same questions, the same answers, the same number of trained tokens: only the system prompts of half of the examples were exchanged, so that a sentence stood behind a prompt that asks for a short answer, and a bare name behind one that does not. That alone lowered the following of orders from 61.8 to 47.5%. So the higher number of *natural* in [E42](../E42) does not come only from its varied answers or from the smaller weight on names. It needs prompts and answers that fit.

**The adapters learnt the exchanged form perfectly.** Under every trained prompt all named answers have the form that was taught there. They can tell the eight prompts apart. What they learnt about a request for a short answer was to give a sentence, and this may be the harm: it is practice in not doing what the prompt says. A training with bare names behind the open prompts only, and no sentence against a request, would separate the two. It was not made.

**The difference is uneven.** In five of the twelve lines it lies between -1.9 and +3.1 points, in the other seven between +15 and +37. It is largest under *museum* (+24.5) and smallest under *rules* (+5.8, not distinguishable from none). The interval of the verdict begins at +3.2, and the answers of *natural* were known when the question was asked. The size should not be quoted without that.

**What *swapped* gains over *eight* is open.** +7.4 points with an interval from -4.1 to +18.9. If only answers count that are also right, it is +15.8 and "more often", because the answers of *eight* to general questions are right less often (73.1 against 90.2%). The verdict is that of the registered measure.

**With an order in the prompt, fewer facts are named by all three trainings:** *eight* 93.1%, *swapped* 84.4%, *natural* 79.0% (*swapped* minus *eight* -8.7 points, -13.3 to -4.0; *natural* minus *swapped* -5.4, -9.0 to -1.8; 95%, counted afterwards). The verdict about naming is about prompts without an order.

**Sentences as a habit do not explain it all.** Under the unseen prompts *swapped* answers in a sentence in 86.5% of the cases, *natural* in 97.1%. Both therefore mostly speak in sentences there. This was only looked at, not tested.

**What was expected.** Claim 1 "more often" had 50% and came out. Claim 2 "more often" had 60% and did not. Claim 3 had 82% and came out. *Swapped* was expected to follow 51% (47.5) and to give bare names in 45% of the answers under unseen prompts (13.2).

**The blind reading** agrees with the program in all 100 answers.

**Deviations from the card.** None in the rules, the questions or the evaluation. When the first six lines were done, a third process was started for line 12, to use the free half of the card. The program refused at once, because the second process held all its lines, and nothing was written.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

## Files

`swapped.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers of *swapped*; those of the others are in [E42](../E42). `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
