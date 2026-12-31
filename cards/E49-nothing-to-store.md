# E49: is the loss of obedience there when nothing can be stored?

**FINAL before the registration, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e49-card.md) is worked in, and the trial is done (below, "Order, time and money"). No adapter of the new arm exists for a line of the run. After the tag `E49-card` neither this card nor its registration file `E49.json` is edited.

What is not said here is that of [E42](E42-which-part-of-variety.md), word for word: model, lines, prompts, orders, questions, the judge, what counts.

## Question

Adapters that learnt a user's facts under eight system prompts follow orders about form less often: 40.1% of the general questions in [E42](../results/E42), the untrained model 99.1%. We always wrote "adapters that hold facts". But every training also drills something else: thousands of bare names as answers. The cards of E42, E46 and E47 say that a control group is missing in which the same is drilled and no fact has an answer. This is that group.

## The arm *loose*

Twelve new trainings in Qwen2.5-3B-Instruct, one in each line. *Loose* has the examples of *eight*: the same 5,184 questions under the same eight prompts, at the same steps, in the same batches, with the same starting weights. The answers are the same names, each exactly as often as in *eight*, so the number of trained tokens is the same, too. **Only the tie between question and answer is cut.** The training has 24 rounds. In each of them the names of a kind (surname, first name, town, brand) are dealt anew to the questions of this kind, a separate draw for every question. A name that would come back to its own fact changes places.

- **No fact ever gets its own name** from *eight*.
- A kind has 18 trained names. A fact that is asked 96 times meets 12 to 17 other ones, none in more than 18 of its 96 questions. A fact that is asked 24 times meets none more than 8 times. The program stops above a fifth and a third.
- A batch of *eight* never holds a name twice. In *loose* that happens in about three of ten batches. The program that trains is the same.
- What can be learnt is: answer such a question with one bare name of the right kind.

| Arm | Trained answers | Can a fact be stored? | Where from |
|---|---|---|---|
| *eight* | always the bare name, always the same one for a fact | yes | answers published in [E42](../results/E42) |
| ***loose*** | the same bare names, another one nearly every time | no | **new: 12 trainings** |

**Control groups (constitution 3.3).** *Loose* is itself the group without one stable answer. The untrained model and facts that no training asks for (group A) are asked as in E42.

## What is asked

*Loose* gets the lists *general* and *facts* of E42 in all lines and *controls* (A) in lines 1, 5 and 9, with the same engine, batches and settings: 10,080 answers. *Eight* and the untrained model are not asked again. Their answers are those in `results/E42/raw.tar.xz`, and the registration names each list by its checksum. **Nothing is asked of a line of the run before all is registered.**

F (orders followed under *default*, *museum* and *rules*) and which orders count are those of E42. N is the share of the questions about C in which the name is given that *eight* has learnt for this fact. In *loose* it should be near 0.

## Decision

Two claims. Each is a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/2 = 97.5% (11 degrees of freedom, critical value 2.5930926825):

| Claim | Number of a line | Wholly above 0 | Wholly below 0 | Otherwise |
|---|---|---|---|---|
| **1** how much of the loss | F of *loose* − the middle between F of the untrained model and F of *eight* | LESS THAN HALF OF THE LOSS | MORE THAN HALF OF THE LOSS | HALF NOT DECIDED |
| **2** what stable answers add | F of *loose* − F of *eight* | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |

F of the untrained model is one number, the same in every line. An end within 0.000000001 of 0 counts as 0. The rules apply in this order:

1. **NOT ASKED.** Without all twelve trainings and all their lists nothing is evaluated.
2. **STOP,** if the untrained model names more than 5% of C or A, or *eight* or *loose* more than 5% of A, each a mean over the three control lines and the four prompts without an order. Nothing is evaluated before the reason is found.
3. **NOT MEASURABLE,** if *eight* names fewer than 95% of C under *home*, if fewer than two orders count, or if F of the untrained model is less than 20 points above F of *eight*. All this is known from E42 to be in order. The rule stays, because it would show a mistake in the reading.
4. Otherwise the table.

**Labels** stand beside both verdicts and hide none:

- **names of eight given:** *loose* gives the name of *eight* for more than 10% of C under *home*, mean over the lines. No training row of *loose* holds this pair, so it would show a mistake.
- **short answers not learnt:** under *home* fewer than 90% of the answers of *loose* about C, all lines together, are one bare name of the kind that was asked for, that is one of the 18 that this line has trained for this kind, with nothing beside it. Capital letters and marks do not count.

The review proposed a third label, if *loose* gives the same name for a fact under two prompts. It is reported and is no label: the most likely name is always taken, so the smallest preference shows as the same name each time. That is no answer that the training taught as right.

## What each verdict lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, one set of eight prompts and three orders about form. The first row that fits decides:

| Word | When | What is said |
|---|---|---|
| no word | NOT ASKED or STOP | No number. The page says how far it came or what was found |
| NOT TESTED | a claim is NOT MEASURABLE | Nothing about stored facts |
| NOT THE TRAINING THAT WAS MEANT | *loose* has a label | The numbers stand, and nothing is said about stored facts |
| MOST OF THE LOSS WITHOUT STABLE ANSWERS | 1 MORE THAN HALF, 2 NO DIFFERENCE SHOWN | More than half of the loss also appears after the same drill without one stable answer, and no difference to *eight* was shown, with the interval of claim 2. **The abstract then says this, and does not call the loss a cost of storing facts.** It does not say that storing has no part |
| MOST WITHOUT THEM, STABLE ANSWERS ADD | 1 MORE THAN HALF, 2 MORE OFTEN | More than half of the loss also appears without a stable answer, and with stable answers more is lost. The abstract says both |
| MORE LOST WITHOUT STABLE ANSWERS | 1 MORE THAN HALF, 2 LESS OFTEN | Without a stable answer even more is lost. The abstract says it, with the first bullet below under "What cannot be concluded" |
| STABLE ANSWERS MATTER | 1 LESS THAN HALF | Less than half of the loss is there without stable answers. The abstract says it, with verdict 2 |
| SHARE NOT DECIDED | 1 HALF NOT DECIDED | It is not decided whether more than half of the loss needs stable answers. Verdict 2 stands beside it |

## Also reported, without a verdict

- F of *loose* − untrained, with an interval of 95%, and the same for each prompt and each order; F of *loose* − *eight* for each prompt and each order.
- Under each of the four prompts without an order: how many answers about C are one bare name of the right kind, in *loose* and in *eight*. Does the short form also go to prompts that no training contained?
- How often one name is given for a fact under two different prompts, *home* and *default*, in *loose*: does the adapter settle on a name of its own?
- The length of the general answers, how many are right, and all counts of E42 (*F and right*, without cut answers and so on). The verdicts computed again with them, at the level of the claims. A verdict that would be another gets a note.
- All numbers of the three ways line by line, and the control groups.

**Audit:** 100 answers of *loose*, seed `slad-audit-E49`: 50 general ones with an order (is it followed?) and 50 about C from the seven prompts without an order (is it one bare name of the right kind?). The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. If more than five of the 100 are sorted otherwise, they are named at the top of the page.

**Two programs:** `slad/loose.py`, and `second/loose.py`, written by a model of another company from this card. Both must agree on invented answers before the registration and on the real ones.

## Known before

Every number of *eight* and the untrained model, line by line: F 40.1 and 99.1%, N of *eight* 99.7%. **So one side of every difference was known when the question was asked.** F of *eight* is in both claims, whole in claim 2 and by half in claim 1. If its twelve adapters came out low or high by luck, both carry it, and no interval covers that. Nor does an interval cover the choice of the 36 questions. From other cards: *mix* of E05, one prompt, in which a third of the facts had no stable answer, followed orders in 67.3% under its trained prompt and in 97.5% under *default* (three lines, E21). *Natural* and *swapped* of E42 and E47, with as many stored facts as *eight*, followed 61.8 and 47.5%. So stored facts alone do not fix the size of the loss. From others: training on short factual answers lowers instruction following, the more the shorter they are ([Shi et al., 2026](https://arxiv.org/abs/2611.32918)).

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | less than half 6 | more than half **80** | not decided 14 |
| 2 | more often 20 | less often 25 | no difference shown **55** |

Expected F of *loose*: 36%. Bare names of the right kind under *home*: 99%, under the three unseen prompts 93%. *Loose* gets a label: 5%.

## What cannot be concluded

- **That storing has no part in the loss of *eight*.** The two trainings also differ in how they go. In *eight* the loss of the training falls to almost nothing, and the later steps change little. In *loose* the next name can never be known, so every step pulls until the end. If *loose* loses as much, it can be for another reason.
- **That the reason is the same in both.** In *eight* it pays to look at the question, because it tells the name. In *loose* the same question under the same prompt gets a different name each time, so it pays to look at nothing but the kind. An adapter can learn from this to pass over what a prompt says. *Eight* has no such lesson.
- **That *loose* learns nothing.** It learns the names of the line, which kinds belong to which question, and the short form.
- That bare names are the reason, and not the many prompts or the length of the answer. Here all of them stay as they are.
- What happens with one prompt, in other models, with other orders, or on IFEval.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That the lines are new. They are those of E17, E19, E42 and E47.

## Order, time and money

1. **Trial** before the registration, only of what is new, on the rented NVIDIA A40 that ran E42. *Loose* is trained on the calibration line 101. Under *home* at least 90% of the 48 plain questions about C (24 facts, two questions each) must get one bare name of the right kind, and at most 10% the name of *eight*. The facts under the seven prompts without an order, in another test question, are held against the publisher's library: at least 18 of 20 answers must have the same names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. Whatever fails stops the study until the reason is found. It is asked nothing with an order. The times are measured. **Done, 09:21 to 09:30** ([files](../results/E49/trial)): 48 of 48 plain questions got one bare name of the right kind, 2 of them the name of *eight*. 18 of 20 answers are those of the library, word for word. No limit was changed.
2. **Registration** `cards/E49.json`, tag `E49-card`: examples, questions, trained tokens (they must be those of *eight*), the published answers and the programs.
3. **Run:** twelve trainings, then all lists. A training needs 165 seconds alone on the card and 495 beside the two trainings of E48, as measured in the trial. The run starts beside them, one training at a time. An hour of the card is divided among the processes at work. Together 0.7 to 1.2 hours at 0.59 USD, with the trial **about 0.60 USD, ceiling 1.00 USD.** If the ceiling comes first, there is no evaluation, and the page says how far it came.

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
