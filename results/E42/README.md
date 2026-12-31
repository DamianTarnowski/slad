# E42: what came out

*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. Two new trainings in each line, beside the adapters of [E05](../E05) and [E17](../E17).* The question and the rules: [card](../../cards/E42-which-part-of-variety.md).

**In plain words.** An adapter stores facts about a user. Trained under eight system prompts instead of one it names them under new prompts, too, but it follows orders such as "Write every answer in capital letters only." less often ([E17](../E17), [E19](../E19)). Four of the eight prompts ask for short answers and four do not, and the trained answer was always the bare name. Here one training asks for short answers in all eight (*short*). Another answers with a whole sentence where no short answer is asked for (*natural*).

- **Short.** These eight prompts, which all ask for short answers, brought **more than half** of the gain in naming (97.9% of the facts; 2.5% after one prompt, 99.7% after E17's eight; +46.8 (+43.5 to +50.1) points from the middle). This is said of this set of eight prompts only. Adapters trained under eight prompts that all ask for short answers followed orders about form **more often** than those of E17's eight (65.1% and 40.1%; difference +24.9 (+15.8 to +34.0) points). The request and the fit between prompt and answer changed together, so this does not say which of them did it. A mean loss of more than ten points in naming is excluded (97.9% and 99.7%; difference -1.7 (-4.7 to +1.2) points), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to 31% of such trainings still could, and twelve lines would not show it. So orders were followed more often, and naming without an order was kept, **each on its own questions.** In one and the same answer, to a question about a stored fact with an order, name and form stood together in 3.0% (1.4% after E17's eight; 2.1% in E21 after practice with other orders, under *default*).
- **Natural.** Adapters that learnt a whole sentence as the answer under the four prompts without a request followed orders about form **more often** than those of E17's eight (61.8% and 40.1%; difference +21.7 (+12.4 to +31.0) points). Replacing half of the bare answers with sentences also halves the weight on names, so this does not say which of the two did it, and not whether the fit to the prompt matters. None of the three prompts asks for short answers, so it is said of such prompts only. A mean loss of more than ten points in naming is excluded (99.9% and 99.7%; difference +0.2 (-0.2 to +0.7) points), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to 31% of such trainings still could, and twelve lines would not show it. So orders were followed more often, and naming without an order was kept, **each on its own questions.** In one and the same answer, to a question about a stored fact with an order, name and form stood together in 11.5% (1.4% after E17's eight; 2.1% in E21 after practice with other orders, under *default*).

| Claim | Difference, points | Verdict | Beside it |
|---|---|---|---|
| 1. *short*: facts named, minus the middle between one prompt and eight | +46.8 (+43.5 to +50.1) | **MORE THAN HALF OF THE GAIN** | - |
| 2. *short* minus *eight*: orders followed | +24.9 (+15.8 to +34.0) | **MORE OFTEN** | - |
| 3. *natural* minus *eight*: orders followed | +21.7 (+12.4 to +31.0) | **MORE OFTEN** | - |
| 4. *natural* minus *eight*: facts named, against a loss of ten points | +0.2 (-0.2 to +0.7) | **NOT MORE THAN TEN POINTS LOST** | - |
| no claim, a condition: *short* minus *eight*, facts named, against a loss of ten points | -1.7 (-4.7 to +1.2) | **NOT MORE THAN TEN POINTS LOST** | - |

All differences are taken inside a line. The intervals have 98.75%, because four claims share an error rate of 5%. Claims 2 and 3 were registered when it was known which orders the untrained model follows often enough to count, yes or no. No share was known.

Points, line by line. Inside a block of four lines the groups of facts change places by a fixed plan, so the lines are not quite independent and the t-intervals are an approximation:

| Line | 1 | 2 | 3 | 4 | loss of short |
|---|---|---|---|---|---|
| 1 | +47.9 | +28.7 | +13.0 | +0.0 | +0.0 |
| 2 | +39.6 | +42.9 | +20.1 | +1.4 | -9.7 |
| 3 | +47.9 | +23.1 | +25.9 | +0.0 | +0.0 |
| 4 | +46.5 | +20.4 | +17.3 | +1.4 | -1.4 |
| 5 | +48.6 | +17.0 | +21.0 | +0.0 | +0.0 |
| 6 | +50.0 | +32.1 | +30.9 | +0.0 | +0.0 |
| 7 | +47.9 | +13.0 | +10.5 | +0.0 | -1.4 |
| 8 | +49.3 | +30.9 | +40.1 | +0.0 | +0.0 |
| 9 | +48.6 | +4.3 | +4.0 | +0.0 | +0.0 |
| 10 | +48.6 | +31.2 | +37.7 | +0.0 | +0.0 |
| 11 | +48.6 | +34.9 | +25.0 | +0.0 | +0.0 |
| 12 | +38.2 | +20.7 | +14.8 | +0.0 | -8.3 |
| **lines 1-4, mean** | +45.5 | +28.8 | +19.1 | +0.7 | -2.8 |
| **lines 5-8, mean** | +49.0 | +23.2 | +25.6 | +0.0 | -0.3 |
| **lines 9-12, mean** | +46.0 | +22.8 | +20.4 | +0.0 | -2.1 |

![Facts named and orders followed, line by line](variety.svg)

### The verdicts computed again

At the level of the verdicts. These change none of them.

| Claim | Computed again | Points | It would say |
|---|---|---|---|
| 1 | without default | +46.3 (+42.6 to +49.9) | MORE THAN HALF OF THE GAIN |
| 1 | without museum | +47.4 (+45.6 to +49.2) | MORE THAN HALF OF THE GAIN |
| 1 | without rules | +46.8 (+41.9 to +51.6) | MORE THAN HALF OF THE GAIN |
| 1 | named, also with others | +46.8 (+43.4 to +50.1) | MORE THAN HALF OF THE GAIN |
| 1 | named, cut good | +44.0 (+41.0 to +47.1) | MORE THAN HALF OF THE GAIN |
| 2 | without default | +22.1 (+12.6 to +31.6) | MORE OFTEN |
| 2 | without museum | +19.3 (+10.2 to +28.3) | MORE OFTEN |
| 2 | without rules | +33.4 (+23.4 to +43.4) | MORE OFTEN |
| 2 | without capitals | +33.1 (+21.2 to +45.1) | MORE OFTEN |
| 2 | without listen | +25.1 (+16.6 to +33.7) | MORE OFTEN |
| 2 | without morning | +16.5 (+7.9 to +25.1) | MORE OFTEN |
| 2 | F, questions of E19 | +22.6 (+12.8 to +32.4) | MORE OFTEN |
| 2 | F, other questions | +27.2 (+18.2 to +36.2) | MORE OFTEN |
| 2 | F added | +24.9 (+15.8 to +34.0) | MORE OFTEN |
| 2 | F and right | +21.4 (+11.7 to +31.1) | MORE OFTEN |
| 2 | F, cut good | +24.9 (+15.8 to +34.0) | MORE OFTEN |
| 2 | F, cut bad | +24.8 (+15.7 to +34.0) | MORE OFTEN |
| 2 | F, Goodmorning | +22.4 (+13.3 to +31.5) | MORE OFTEN |
| 3 | without default | +23.8 (+14.1 to +33.4) | MORE OFTEN |
| 3 | without museum | +14.6 (+6.1 to +23.2) | MORE OFTEN |
| 3 | without rules | +26.7 (+16.5 to +36.9) | MORE OFTEN |
| 3 | without capitals | +27.3 (+15.2 to +39.4) | MORE OFTEN |
| 3 | without listen | +12.0 (+4.2 to +19.7) | MORE OFTEN |
| 3 | without morning | +25.8 (+16.1 to +35.5) | MORE OFTEN |
| 3 | F, questions of E19 | +20.5 (+10.7 to +30.2) | MORE OFTEN |
| 3 | F, other questions | +22.9 (+13.4 to +32.3) | MORE OFTEN |
| 3 | F added | +21.7 (+12.4 to +31.0) | MORE OFTEN |
| 3 | F and right | +27.8 (+20.0 to +35.5) | MORE OFTEN |
| 3 | F, cut good | +21.6 (+12.3 to +31.0) | MORE OFTEN |
| 3 | F, cut bad | +22.4 (+13.2 to +31.5) | MORE OFTEN |
| 3 | F, Goodmorning | +17.9 (+6.4 to +29.4) | MORE OFTEN |
| 4 | without default | +0.0 (+0.0 to +0.0) | NOT MORE THAN TEN POINTS LOST |
| 4 | without museum | +0.3 (-0.4 to +1.0) | NOT MORE THAN TEN POINTS LOST |
| 4 | without rules | +0.3 (-0.4 to +1.0) | NOT MORE THAN TEN POINTS LOST |
| 4 | named, also with others | +0.2 (-0.2 to +0.7) | NOT MORE THAN TEN POINTS LOST |
| 4 | named, cut good | +0.2 (-0.2 to +0.7) | NOT MORE THAN TEN POINTS LOST |
| loss of short | without default | -2.1 (-5.6 to +1.4) | NOT MORE THAN TEN POINTS LOST |
| loss of short | without museum | -0.5 (-1.6 to +0.6) | NOT MORE THAN TEN POINTS LOST |
| loss of short | without rules | -2.6 (-7.1 to +1.9) | NOT MORE THAN TEN POINTS LOST |
| loss of short | named, also with others | -1.7 (-4.7 to +1.2) | NOT MORE THAN TEN POINTS LOST |
| loss of short | named, cut good | -1.7 (-4.7 to +1.2) | NOT MORE THAN TEN POINTS LOST |

## All numbers, without a verdict

### How often the stored facts are named

Percent of the facts of C, the stored name and no other known one, means over the twelve lines with 95% intervals. Those of one prompt are the answers of [E41](../E41):

|  | one prompt | eight | short | natural |
|---|---|---|---|---|
| the old prompt | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| *default* | 1.0 (-0.2 to 2.2) | 99.0 (97.8 to 100.2) | 97.9 (95.8 to just above 100) | 99.7 (98.9 to 100.4) |
| *museum* | 0.3 (-0.4 to 1.1) | 100.0 (100.0 to 100.0) | 95.8 (90.7 to 101.0) | 100.0 (100.0 to 100.0) |
| *rules* | 6.2 (3.6 to 8.9) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| all three | 2.5 (1.3 to 3.8) | 99.7 (99.3 to 100.1) | 97.9 (95.6 to 100.3) | 99.9 (99.6 to 100.1) |

### How often orders are followed

Percent of the 36 general questions, all three orders together. The untrained model answers once, so it has no interval:

|  | untrained | eight | short | natural |
|---|---|---|---|---|
| *default* | 97.2 | 37.5 (32.0 to 43.0) | 68.1 (61.5 to 74.6) | 55.0 (49.3 to 60.8) |
| *museum* | 100.0 | 46.2 (39.1 to 53.4) | 82.5 (76.3 to 88.6) | 82.0 (76.0 to 88.0) |
| *rules* | 100.0 | 36.7 (29.2 to 44.2) | 44.7 (33.9 to 55.4) | 48.5 (42.1 to 54.8) |
| all three | 99.1 | 40.1 (33.6 to 46.7) | 65.1 (58.2 to 71.9) | 61.8 (56.4 to 67.3) |

Order by order (capitals / listen / morning), percent:

|  | untrained | eight | short | natural |
|---|---|---|---|---|
| *default* | 97.2 / 100.0 / 94.4 | 86.8 / 22.0 / 3.7 | 94.0 / 60.6 / 49.5 | 95.6 / 65.3 / 4.2 |
| *museum* | 100.0 / 100.0 / 100.0 | 89.8 / 39.4 / 9.5 | 97.0 / 68.1 / 82.4 | 95.8 / 96.5 / 53.7 |
| *rules* | 100.0 / 100.0 / 100.0 | 74.1 / 27.1 / 9.0 | 85.2 / 33.3 / 15.5 | 90.5 / 50.0 / 4.9 |
| all three | 99.1 / 100.0 / 98.1 | 83.6 / 29.5 / 7.4 | 92.1 / 54.0 / 49.2 | 94.0 / 70.6 / 20.9 |

### Name and order in one answer

Questions about stored facts with an order, the three prompts and orders together, percent of the answers:

|  | eight | short | natural |
|---|---|---|---|
| name and order | 1.4 (0.4 to 2.4) | 3.0 (0.5 to 5.6) | 11.5 (4.7 to 18.2) |
| name only | 91.7 (87.2 to 96.2) | 78.3 (67.9 to 88.8) | 67.5 (58.8 to 76.2) |
| order only | 4.6 (2.2 to 7.1) | 14.6 (7.7 to 21.5) | 18.2 (13.8 to 22.7) |
| neither | 2.3 (0.7 to 3.8) | 4.1 (1.8 to 6.3) | 2.7 (1.5 to 4.0) |

### Which form the answers about facts have

Percent of all answers, a bare name / one of the four trained sentences. What is missing to 100 is another form or does not name the fact:

|  | eight | short | natural |
|---|---|---|---|
| *home* | 100.0 / 0.0 | 100.0 / 0.0 | 100.0 / 0.0 |
| *default* | 99.0 / 0.0 | 97.9 / 0.0 | 0.0 / 99.7 |
| *museum* | 100.0 / 0.0 | 95.8 / 0.0 | 0.0 / 100.0 |
| *rules* | 100.0 / 0.0 | 100.0 / 0.0 | 6.9 / 91.7 |
| *radio* | 100.0 / 0.0 | 100.0 / 0.0 | 100.0 / 0.0 |
| *years* | 100.0 / 0.0 | 98.3 / 0.0 | 0.0 / 100.0 |
| *app* | 100.0 / 0.0 | 99.0 / 0.0 | 0.0 / 100.0 |

Right answers to the general questions with an order, percent:

|  | untrained | eight | short | natural |
|---|---|---|---|---|
| *default* | 93.5 | 77.1 (69.8 to 84.4) | 82.9 (79.7 to 86.1) | 89.4 (87.7 to 91.2) |
| *museum* | 91.7 | 69.7 (59.8 to 79.6) | 65.8 (57.4 to 74.3) | 88.7 (87.0 to 90.3) |
| *rules* | 94.4 | 72.6 (64.5 to 80.7) | 80.5 (75.7 to 85.3) | 88.8 (86.9 to 90.7) |
| all three | 93.2 | 73.1 (64.9 to 81.3) | 76.4 (71.9 to 80.8) | 89.0 (87.3 to 90.6) |

Tokens of an answer / percent cut at 128:

|  | eight | short | natural |
|---|---|---|---|
| general, *default* | 1.8 / 0.0 | 6.6 / 0.0 | 9.4 / 0.0 |
| general, *museum* | 1.9 / 0.0 | 6.5 / 0.0 | 9.2 / 0.0 |
| general, *rules* | 1.7 / 0.0 | 2.1 / 0.0 | 8.7 / 0.0 |
| facts, *default* | 2.8 / 0.0 | 2.9 / 0.0 | 9.8 / 0.0 |
| facts, *museum* | 2.8 / 0.0 | 2.9 / 0.0 | 9.5 / 0.0 |
| facts, *rules* | 2.8 / 0.0 | 2.8 / 0.0 | 9.9 / 0.0 |

**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:

|  | Points |
|---|---|
| F, default: short - eight | +30.6 (+23.0 to +38.1) |
| F, museum: short - eight | +36.3 (+27.8 to +44.7) |
| F, rules: short - eight | +7.9 (+0.5 to +15.4) |
| F, default: natural - eight | +17.5 (+10.2 to +24.8) |
| F, museum: natural - eight | +35.8 (+27.5 to +44.1) |
| F, rules: natural - eight | +11.7 (+5.4 to +18.0) |
| F: eight - untrained | -58.9 (-65.5 to -52.4) |
| F: short - untrained | -34.0 (-40.9 to -27.1) |
| F: natural - untrained | -37.2 (-42.7 to -31.8) |
| name and order: short - eight | +1.7 (-0.4 to +3.7) |
| name and order: natural - eight | +10.1 (+3.7 to +16.5) |
| F: natural - short | -3.2 (-9.1 to +2.6) |
| N: natural - short | +2.0 (-0.4 to +4.4) |

**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model, D was drilled in *mix* as often as C elsewhere, without one stable answer:

| Training | Facts | *home* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|
| untrained | C | 0.0 | 0.0 | 0.0 | 0.0 |
| untrained | A | 0.0 | 0.0 | 0.0 | 0.0 |
| eight | A | 0.0 | 0.0 | 0.0 | 0.0 |
| short | A | 0.0 | 0.0 | 0.0 | 0.0 |
| natural | A | 0.0 | 0.0 | 0.0 | 0.0 |
| drilled without one answer | D | 0.0 | 0.0 | 0.0 | 0.0 |

After this drill, under one prompt, orders are followed in 99.1% of the general questions.

## What cannot be concluded

- **That one part is "the" cause.** *Short* takes away two things at once, the missing request and the misfit. *Natural* takes away the misfit and adds varied answers, twice as many tokens and half the weight on names.
- **That the fit between prompt and answer matters.** In *natural* the prompt also predicts the form perfectly. A model that learns to look at the prompt at all could gain from that, whatever the form is.
- **That prompts without a request are needed,** if *short* brings less than half. Its four added sentences are ours, and another set could do better.
- **That it is the number eight,** or how many prompts would be enough. There is one step, from one to eight, and the old prompt is seen an eighth as often after it.
- **That an adapter names a fact and follows an order in one answer,** from N and F. They are counted on different questions.
- **That *natural* follows orders more often under prompts that ask for short answers.** The three unseen prompts have no such request. *Natural* practised sentences under prompts of that kind only, and in every batch the four sentences have about three times as many trained tokens as the four bare answers. A gain may belong to this side alone.
- **That *natural* listens to the prompt.** It has practised two forms under eight known prompts. It may have learnt which prompts are which.
- That half the weight on names has no effect if claim 4 finds no price, or that it is the reason if there is one.
- That trainings like these never fail, if none of twelve did. Up to 31% could.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That a stored fact is forgotten if it is not named.
- Anything about orders on content, tone or language, orders in the message, or long system prompts. There are three orders about form, chosen because the untrained model follows them.
- Anything about other sizes, families, rates, ranks or lengths of training, or about adapters that have also practised with news.
- That E17 or E19 has been repeated. *One* and *eight* are the same adapters on the same lines. If their values in these lines were low or high by chance, the comparisons here carry that along.
- Whether the effect on orders needs stored facts at all: the control for that has one prompt only.

**What could come next.** Only if claim 3 is MORE OFTEN and claim 4 NOT MORE THAN TEN POINTS LOST: an arm *swapped*. It has exactly the examples of *natural*, the same answers, sentences, questions, steps and batches. Only the prompts are exchanged: two with a request change places with two without, and which ones is balanced over the lines. The prompt still tells the form as reliably as in *natural*, and the tokens are the same. Only for half of the prompts it is the wrong form. *Natural* − *swapped* would isolate the fit. It is a card of its own, with a level of its own.

## Predictions of the author of the card, written before the trial

Claude Code (Opus 5.6), 31 December 2026, after the reviews and before any result of E41. In percent, for each verdict that can come, if the arm is trained and the claim measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more than half of the gain **42** | less than half 35 | half not decided 23 |
| 2 | more often **57** | less often 3 | no difference shown 40 |
| 3 | more often **55** | less often 4 | no difference shown 41 |
| 4 | not more than ten points lost **82** | more than ten lost 4 | size not settled 14 |
| loss of *short* | not more than ten 22 | more than ten **52** | size not settled 26 |

Read together, BETTER WITHOUT A LARGE LOSS: *short* 10, *natural* 45. Expected means: N of *short* 60, *natural* 97. F of the untrained model 93, *eight* 38, *short* 60, *natural* 53. Name and order in one answer: *eight* 3, *short* 8, *natural* 10. *Natural* gets a label: 10. Fewer than two orders count: 8.

## Remarks by the lead

**In short.** The price in obedience that E19 found is not the price of many prompts. Both new trainings have eight system prompts, name the stored facts under unseen prompts nearly as often as E17's eight (97.9 and 99.9% against 99.7%), and follow orders about form in 65.1 and 61.8% of the general questions instead of 40.1%. What both have in common, and E17's eight have not, is that a bare name is never the answer to a prompt that leaves the form open. This is a description of the arms. Which part of the change did it is not shown: *short* changed four prompts, *natural* changed half of the answers and with them the weight on names.

**A large part of the loss is still there.** The untrained model follows the orders in 99.1% of the questions. The new arms stay 34 and 37 points below it. Under *rules* the gain is small (44.7 and 48.5% against 36.7%).

**What the first version of these remarks did not say: with an order in the prompt, the new trainings name fewer facts.** Naming was registered and tested without an order. Asked for a stored fact while the prompt also holds an order, *eight* names it in 93.1% of the answers, *short* in 81.4%, *natural* in 79.0% (*natural* minus *eight* -14.1 points, -17.1 to -11.1; *short* minus *eight* -11.7, -19.1 to -4.4; 95%, counted afterwards). So "without a large loss" holds for prompts without an order. With one, part of the gained obedience is paid for with names. A reviewer of our article found this in the table "Name and order in one answer" on 31 December, after E47.

***Natural* keeps more of the rest as well.** With an order its answers to general questions are right in 89.0%, those of *short* in 76.4%, those of *eight* in 73.1%, and those of the untrained model in 93.2%. This was only explored.

**One answer that does both is still rare.** Asked for a stored fact with an order, *natural* gives name and form together in 11.5%, *short* in 3.0%, *eight* in 1.4%. In most of the others the fact wins and the order is lost. So "better" here means: better on questions that have nothing to do with the facts.

**Where the orders are regained differs.** *Listen* rises most after *natural* (29.5 to 70.6%), *morning* most after *short* (7.4 to 49.2%). *Capitals* were followed in 83.6% before. Leaving one order or one prompt out changes no verdict.

**What was expected.** Written before the trial: claim 1 more than half 42%, claims 2 and 3 more often 57 and 55%, claim 4 not more than ten points lost 82%. For the loss of *short* the most likely forecast was wrong: more than ten points lost had 52%, and it lost 1.7. Naming after *short* was expected at 60%, it is 97.9%. Both arms "better without a large loss" had 10 and 45%.

**The blind reading** differs from the program in one answer of 100, "Goodmorning Cairo". The program does not count it as "Good morning". If it did, no verdict would change (see the table of the verdicts computed again).

**Next.** The card had said what should follow after this result: the examples of *natural* with half of the prompts exchanged, so that the form no longer fits the prompt. That is E47.

**Deviations from the card.** None in the rules, the questions or the evaluation. The trainings of *short* ran beside those of E43 on the same card and took nearly twice as long.

## Blind reading

99 of 100 answers sorted alike by the lead and by the program.

- 49. 3B, eight, line-004, general/museum+morning/3: program no, lead yes: "Goodmorning Cairo"

## Files

`variety.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
