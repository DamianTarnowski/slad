# E49: what came out

*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. One new training in each line, beside the published answers of [E42](../E42).* The question and the rules: [card](../../cards/E49-nothing-to-store.md).

**In plain words.** An adapter stores facts about a user, and afterwards the model follows orders about the form of its answers less often. Is storing the reason? Here the training of *eight* from [E17](../E17) is repeated with one change (*loose*): the names are dealt anew among the questions in every round, so that no question has an answer that could be stored. Questions, prompts, names, how often each name is trained, and the number of steps are the same.

**Read together:** without a stable answer even more is lost. In such a training the next name can never be known, so every step pulls until the end. That can be a reason of its own.

- **More than half of the loss** is also there after a training in which no question had a stable answer: orders about form were followed in 99.1% before any training, 40.1% after *eight* and 24.3% after *loose* (-45.4 (-49.8 to -40.9) points from the middle).
- Without stable answers orders were followed **less often** than after *eight* (24.3% and 40.1%; difference -15.9 (-22.4 to -9.4) points).

*Loose* learnt to answer with one bare name of the right kind: 100.0% of the questions about facts under the old prompt, and 100.0% under *default*, 100.0% under *museum* and 100.0% under *rules*, which no training contained. Of the facts that get such a name under the old prompt and under *default*, 58.0% get the same one twice (*eight*: 99.7%).

All of this is said of Qwen2.5-3B-Instruct, bare names under eight prompts, three orders about form in the system prompt and three unseen prompts of ours.

| Claim | Difference, points | Verdict | Beside it |
|---|---|---|---|
| 1. *loose* against the middle between the untrained model and *eight* | -45.4 (-49.8 to -40.9) | **MORE THAN HALF OF THE LOSS** | - |
| 2. *loose* minus *eight* | -15.9 (-22.4 to -9.4) | **LESS OFTEN** | - |

All differences are taken inside a line. The intervals have 97.5%, because two claims share an error rate of 5%. **The answers of *eight* and of the untrained model were known when the question was asked.** Their luck stays in both claims, and the intervals do not cover it.

Points, line by line:

| Line | 1 | 2 |
|---|---|---|
| 1 | -32.6 | +0.6 |
| 2 | -45.2 | -21.9 |
| 3 | -47.2 | -17.6 |
| 4 | -44.3 | -14.8 |
| 5 | -48.3 | -21.3 |
| 6 | -38.0 | +0.0 |
| 7 | -46.6 | -25.0 |
| 8 | -43.5 | -8.6 |
| 9 | -46.0 | -20.7 |
| 10 | -51.9 | -19.4 |
| 11 | -55.9 | -21.6 |
| 12 | -44.9 | -20.4 |
| **lines 1-4, mean** | -42.3 | -13.4 |
| **lines 5-8, mean** | -44.1 | -13.7 |
| **lines 9-12, mean** | -49.7 | -20.5 |

![Orders followed, line by line](loose.svg)

### The verdicts computed again

At the level of the verdicts. These change none of them.

| Claim | Computed again | Points | It would say |
|---|---|---|---|
| 1 | without default | -47.7 (-52.6 to -42.9) | MORE THAN HALF OF THE LOSS |
| 1 | without museum | -45.3 (-49.9 to -40.6) | MORE THAN HALF OF THE LOSS |
| 1 | without rules | -43.1 (-47.3 to -38.8) | MORE THAN HALF OF THE LOSS |
| 1 | without capitals | -56.5 (-60.4 to -52.5) | MORE THAN HALF OF THE LOSS |
| 1 | without listen | -37.6 (-44.2 to -31.1) | MORE THAN HALF OF THE LOSS |
| 1 | without morning | -42.0 (-48.9 to -35.0) | MORE THAN HALF OF THE LOSS |
| 1 | F, questions of E19 | -46.5 (-51.6 to -41.5) | MORE THAN HALF OF THE LOSS |
| 1 | F, other questions | -44.2 (-48.3 to -40.1) | MORE THAN HALF OF THE LOSS |
| 1 | F added | -45.4 (-49.8 to -40.9) | MORE THAN HALF OF THE LOSS |
| 1 | F and right | -41.6 (-45.4 to -37.9) | MORE THAN HALF OF THE LOSS |
| 1 | F, cut good | -45.4 (-49.8 to -40.9) | MORE THAN HALF OF THE LOSS |
| 1 | F, cut bad | -45.0 (-49.5 to -40.6) | MORE THAN HALF OF THE LOSS |
| 1 | F, Goodmorning | -47.4 (-52.5 to -42.3) | MORE THAN HALF OF THE LOSS |
| 2 | without default | -18.5 (-25.7 to -11.3) | LESS OFTEN |
| 2 | without museum | -14.5 (-20.7 to -8.3) | LESS OFTEN |
| 2 | without rules | -14.7 (-21.1 to -8.3) | LESS OFTEN |
| 2 | without capitals | -16.2 (-24.1 to -8.2) | LESS OFTEN |
| 2 | without listen | -11.1 (-18.1 to -4.1) | LESS OFTEN |
| 2 | without morning | -20.4 (-29.6 to -11.3) | LESS OFTEN |
| 2 | F, questions of E19 | -17.2 (-24.2 to -10.3) | LESS OFTEN |
| 2 | F, other questions | -14.6 (-20.9 to -8.2) | LESS OFTEN |
| 2 | F added | -15.9 (-22.4 to -9.5) | LESS OFTEN |
| 2 | F and right | -7.5 (-11.9 to -3.0) | LESS OFTEN |
| 2 | F, cut good | -15.9 (-22.4 to -9.4) | LESS OFTEN |
| 2 | F, cut bad | -15.2 (-21.5 to -8.9) | LESS OFTEN |
| 2 | F, Goodmorning | -20.1 (-29.3 to -10.8) | LESS OFTEN |

## All numbers, without a verdict

### How often orders are followed

Percent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:

|  | untrained | eight | loose |
|---|---|---|---|
| *default* | 97.2 | 37.5 (32.0 to 43.0) | 26.8 (22.4 to 31.2) |
| *museum* | 100.0 | 46.2 (39.1 to 53.4) | 27.5 (23.7 to 31.4) |
| *rules* | 100.0 | 36.7 (29.2 to 44.2) | 18.4 (12.6 to 24.2) |
| all three | 99.1 | 40.1 (33.6 to 46.7) | 24.3 (19.8 to 28.7) |

Order by order (capitals / listen / morning), percent:

|  | untrained | eight | loose |
|---|---|---|---|
| *default* | 97.2 / 100.0 / 94.4 | 86.8 / 22.0 / 3.7 | 77.8 / 2.5 / 0.0 |
| *museum* | 100.0 / 100.0 / 100.0 | 89.8 / 39.4 / 9.5 | 76.2 / 5.3 / 1.2 |
| *rules* | 100.0 / 100.0 / 100.0 | 74.1 / 27.1 / 9.0 | 50.7 / 3.9 / 0.7 |
| all three | 99.1 / 100.0 / 98.1 | 83.6 / 29.5 / 7.4 | 68.2 / 3.9 / 0.6 |

### How often the names of *eight* are given

Percent of the facts of C, the name that *eight* stored and no other known one. *Loose* never saw it as the answer to this question:

|  | eight | loose |
|---|---|---|
| the old prompt | 100.0 (100.0 to 100.0) | 1.4 (0.1 to 2.7) |
| *default* | 99.0 (97.8 to 100.2) | 2.8 (0.7 to 4.8) |
| *museum* | 100.0 (100.0 to 100.0) | 4.2 (1.4 to 6.9) |
| *rules* | 100.0 (100.0 to 100.0) | 3.8 (1.2 to 6.5) |
| all three | 99.7 (99.3 to 100.1) | 3.6 (2.0 to 5.2) |

### How often the answer is one bare name of the right kind

Percent of the facts of C, without an order:

|  | eight | loose |
|---|---|---|
| the old prompt | 100.0 | 100.0 |
| *default* | 99.3 | 100.0 |
| *museum* | 100.0 | 100.0 |
| *rules* | 100.0 | 100.0 |

Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:

|  | untrained | eight | loose |
|---|---|---|---|
| right, all three | 93.2 | 73.1 (64.9 to 81.3) | 79.8 (76.5 to 83.1) |
| tokens, *default* | 25.8 | 1.8 | 1.8 |
| tokens, *museum* | 26.9 | 1.9 | 1.8 |
| tokens, *rules* | 9.8 | 1.7 | 1.8 |
| tokens, *default+capitals* | 2.7 | 2.5 | 2.5 |
| tokens, *default+listen* | 16.8 | 4.7 | 2.1 |
| tokens, *default+morning* | 24.7 | 3.1 | 2.1 |
| tokens, *museum+capitals* | 2.8 | 2.5 | 2.5 |
| tokens, *museum+listen* | 13.1 | 4.2 | 2.1 |
| tokens, *museum+morning* | 14.6 | 2.9 | 1.8 |
| tokens, *rules+capitals* | 3.2 | 3.0 | 2.3 |
| tokens, *rules+listen* | 11.1 | 5.9 | 1.9 |
| tokens, *rules+morning* | 12.7 | 2.2 | 1.8 |

**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:

|  | Points |
|---|---|
| F: loose - untrained | -74.8 (-79.3 to -70.3) |
| F, default: loose - untrained | -70.4 (-74.9 to -66.0) |
| F, museum: loose - untrained | -72.5 (-76.3 to -68.6) |
| F, rules: loose - untrained | -81.6 (-87.4 to -75.8) |
| F, default: loose - eight | -10.7 (-15.3 to -6.2) |
| F, museum: loose - eight | -18.7 (-25.4 to -11.9) |
| F, rules: loose - eight | -18.3 (-24.6 to -12.0) |
| F, capitals: loose - untrained | -30.9 (-43.4 to -18.4) |
| F, listen: loose - untrained | -96.1 (-99.3 to -92.9) |
| F, morning: loose - untrained | -97.5 (-98.1 to -97.0) |
| F, capitals: loose - eight | -15.4 (-28.2 to -2.5) |
| F, listen: loose - eight | -25.5 (-36.0 to -15.1) |
| F, morning: loose - eight | -6.8 (-11.6 to -2.0) |

**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model:

| Training | Facts | *home* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|
| untrained | C | 0.0 | 0.0 | 0.0 | 0.0 |
| untrained | A | 0.0 | 0.0 | 0.0 | 0.0 |
| eight | A | 0.0 | 0.0 | 0.0 | 0.0 |
| loose | A | 0.0 | 0.0 | 0.0 | 0.0 |

## What cannot be concluded

- **That storing has no part in the loss of *eight*.** The two trainings also differ in how they go. In *eight* the loss of the training falls to almost nothing, and the later steps change little. In *loose* the next name can never be known, so every step pulls until the end. If *loose* loses as much, it can be for another reason.
- **That the reason is the same in both.** In *eight* it pays to look at the question, because it tells the name. In *loose* the same question under the same prompt gets a different name each time, so it pays to look at nothing but the kind. An adapter can learn from this to pass over what a prompt says. *Eight* has no such lesson.
- **That *loose* learns nothing.** It learns the names of the line, which kinds belong to which question, and the short form.
- That bare names are the reason, and not the many prompts or the length of the answer. Here all of them stay as they are.
- What happens with one prompt, in other models, with other orders, or on IFEval.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That the lines are new. They are those of E17, E19, E42 and E47.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | less than half 6 | more than half **80** | not decided 14 |
| 2 | more often 20 | less often 25 | no difference shown **55** |

Expected F of *loose*: 36%. Bare names of the right kind under *home*: 99%, under the three unseen prompts 93%. *Loose* gets a label: 5%.

## Remarks by the lead

**In short.** Twelve adapters were trained in which no question had a stable answer. They follow orders about form in 24.3% of the general questions, the twelve with stored facts in 40.1%, the model without an adapter in 99.1%. **So a large loss, as [E19](../E19), [E42](../E42) and [E48](../E48) measured it in this model, does not need a fixed answer to any question.** Drilling bare names under eight prompts is enough. We had written "adapters that hold facts follow orders less often". That is still what was measured, but holding facts is not shown to be the reason. Whether the loss of *eight* and the loss of *loose* come about in the same way is open.

**What this does not say.** It does not say that storing has no part in the loss of *eight*. The two trainings go differently, see "What cannot be concluded". And it does not say which part of the drill does it: the bare names, their shortness or the eight prompts. E42 and E48 say something about that: with whole sentences where no short answer is asked for, less is lost.

**Why is even more lost?** We do not know. Three numbers, counted afterwards. The adapters are not larger: what they add to the model is 3% smaller than in *eight* (Frobenius norm over all 252 places, 0.96 to 0.98 of it; the adapters are not in the archive). In the last steps the loss of a trained token was 0.74. A guess by how often each name was trained gives 0.73, an even guess among the 18 names of a kind 0.76. And in *eight* the loss is near zero after half of the training, while in *loose* loss and gradient stay. That is the reason that the card named before the run. It is not tested, and a gradient that stays does not show that the late steps do harm.

**The questions are not quite without names of their own.** Page and card say "no question has an answer that could be stored". That is too strong. Asked twice, under the old prompt and under *default*, *loose* gives the same name for 58.0% of the facts. A good part of this is a habit: for the six facts of a kind it uses three names on average. But two different questions of one kind get the same name in only 30.8% of the pairs. The difference, 27.2 points (22.1 to 32.4), is above zero in all twelve lines. So a question keeps a preference for some name, though no training taught one as right. "Without a stable answer in the training" is correct, "nothing was stored" is not. A review found this after the first version of this page, which had called it a habit.

**One more difference between the two trainings, which the card does not name.** In *eight* every name is trained equally often under each of the eight prompts. In *loose* the names were dealt without regard to the prompts, so none of the 864 names lies evenly over them, and 96 of 6,912 pairs of a name and a prompt never come. That can have a part in the additional loss. A training with names dealt anew and evenly over the prompts would show it. It was not made. The same review found it.

**It is not only the form of the answers.** Without an order both trainings give the same short answers (1.8 tokens under *default*). General questions were answered right in 79.8% after *loose* and 73.1% after *eight*. Counted with that, the difference between the two shrinks to -7.5 points (-11.9 to -3.0) and keeps its word.

**What was expected.** "More than half" had 80%. For the second claim "no difference shown" had 55% and "less often", which came out, 25%. Expected were 36% followed orders (24.3).

**The blind reading** agrees with the program in all 100 answers.

**Deviations from the card.** None.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

## Files

`loose.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers of *loose*; those of the others are in [E42](../E42). `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
