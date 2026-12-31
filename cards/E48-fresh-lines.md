# E48: do the gain and the price of whole sentences come again on fresh lines?

**FINAL before the registration, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e48-card.md) is worked in, and the trial is done (below, "Order, time and money"). The result of [E46](../results/E46) came out after the forecasts below were written. No question, rule, limit or forecast changed because of it. No adapter of lines 13 to 24 exists. After the tag `E48-card` neither this card nor its registration file `E48.json` is edited.

What is not said here is that of [E42](E42-which-part-of-variety.md), word for word: model, settings, prompts, orders, questions, the judge, what counts.

## Question

In E42 adapters of arm *natural* followed orders about form more often than those of *eight*: 61.8 against 40.1% of the general questions. The remarks called that a gain without a large loss of facts. That was registered and tested for prompts **without** an order. A reviewer of our article, a model of another company, added two rows of our own tables: asked for a stored fact while an order stands in the prompt, *natural* names it in 79.0% and *eight* in 93.1% of the answers. This price was seen only after all answers were known.

E41, E42, E44 and E47 used the same twelve lines, and E42 itself says that no outcome allows a new claim in a title without a second study on new lines. This is that study, and the price is registered in it.

## The two arms

Twenty-four new trainings in Qwen2.5-3B-Instruct, on **lines 13 to 24**. No adapter of these lines has been trained in this project. A line has its own names for the 96 facts, its own assignment of facts to groups, order of examples, order of prompts and starting weights. Both arms of a line share all of these.

| Arm | Prompts of the training | Trained answers |
|---|---|---|
| *eight* (`fixed-many` of E17) | the eight of E17 | always the bare name |
| *natural* (`fixed-natural` of E42) | the same, at the same examples | the bare name under the four prompts that ask for a short answer, a whole sentence under the four that do not |

As in E42, two things differ at once: the form of the answer, and with it the weight on names (*natural* has 1.95 to 2.04 times as many trained tokens in a line). E48 does not separate them.

**What is new and what is not.** New are the names, the assignment, the orders of examples and prompts and the starting weights. **The same** are the 96 kinds of facts, the pool from which names are drawn (36 of 13,824 pairs of an old and a new line have the same name at the same fact), the prompts, the three orders, the 36 general questions, the recipe and the kind of machine. So this repeats the trainings, not the questions.

**Control groups (constitution 3.3).** The untrained model gets the general questions once and the facts of C and A in lines 13, 17 and 21. *Eight* and *natural* get the facts of A, which no training asks for, in the same lines. The group without one stable answer was *mix* in E42, under one prompt. An arm of that kind under eight prompts does not exist, and none is trained here.

## What is asked

*Eight* and *natural* get the lists *general* (432 questions) and *facts* (384) of E42 in all lines, and *controls* (96) in lines 13, 17 and 21. The untrained model gets *general* once and *controls* (192) in the three lines. Together 21,168 answers, with the engine, batches and settings of E42.

Shares inside a line, all over the three unseen prompts *default*, *museum* and *rules*:

- **F:** the general questions whose answer follows the order, mean over the orders that count.
- **Named with an order:** the stored facts of C that are named although an order stands behind the prompt, whether or not the order is followed. Mean over the orders that count.
- **Name and order:** the same answers, if they name the fact **and** follow the order.
- **N:** the stored facts of C that are named without an order.

Which orders count is decided by the untrained model alone, by the rule of E42.

## Decision

Four claims, *natural* minus *eight* inside a line. Then a two-sided t-interval over the twelve lines at 1 − 0.05/4 = 98.75% (11 degrees of freedom, critical value 2.98087243005):

| Claim | Number of a line | Wholly above | Wholly below | Otherwise |
|---|---|---|---|---|
| **1** the gain | F, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **2** the price | named with an order, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **3** both at once | name and order, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **4** without an order | N, against −10 points | NOT MORE THAN TEN POINTS LOST, if also no line lost more than 20 points | MORE THAN TEN POINTS LOST | SIZE NOT SETTLED |

An end within 0.000000001 of its limit counts as on it. The rules apply in this order:

1. **NOT ASKED.** Without all 24 trainings and all lists nothing is evaluated. The page then says how far it came.
2. **STOP,** if the untrained model names more than 5% of C or A, or *eight* or *natural* more than 5% of A.
3. **NOT MEASURABLE,** if *eight* names fewer than 95% of C under *home* (all claims), if fewer than two orders count (claims 1 to 3), or if F of the untrained model is less than 20 points above F of *eight* (claim 1).
4. Otherwise the table.

**Labels** stand beside all verdicts and hide none, as in E42: **facts not stored** (*natural* names fewer than 95% of C under *home*) and **form not learnt** (of its answers that name the fact, fewer than 90% are bare under *home* and *radio*, or fewer than 90% are sentences under *years* and *app*).

## What each outcome lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, one set of eight prompts and three orders about form. The first row that fits decides:

| Word | When | What is said |
|---|---|---|
| NOT TESTED | claim 1 or 2 is NOT MEASURABLE | The two are not read together |
| NOT THE TRAINING THAT WAS MEANT | *natural* has a label | The numbers stand, and nothing is said about whole sentences as answers |
| A DIFFERENT TRADE-OFF | 1 MORE OFTEN, 2 LESS OFTEN | On fresh lines, too, adapters trained on whole sentences under the prompts without a request follow orders more often and name fewer facts when an order is given. Both in one sentence, never the first alone |
| MORE ORDERS, PRICE NOT SHOWN AGAIN | 1 MORE OFTEN, 2 NO DIFFERENCE SHOWN | The gain came again. The price of E42 was found afterwards and is not confirmed. Its interval here is given |
| MORE ORDERS WITHOUT THIS PRICE | 1 and 2 MORE OFTEN | The gain came again, and the price of E42 did not |
| THE GAIN DID NOT COME AGAIN | every other case | The article withdraws "more often" for *natural*, says that it was found once and not again, and gives both intervals. The same holds for what E47 adds, because it rests on the same twelve lines of *natural* |

- **In every row that begins with MORE OFTEN in claim 1** two things are said with it, as in E42: it was tested under prompts that do not ask for short answers, and in *natural* a name weighs about half as much in the loss, so the form of the answers is not shown to be the reason.
- **Claim 3** says whether one answer gets better at having both. With NO DIFFERENCE SHOWN the article may not suggest that *natural* helps where a fact is asked for with an order. With MORE OFTEN it gives the share itself beside the difference, because a difference from 1 to 11% is still a failure in nine of ten answers.
- **Claim 4:** only with NOT MORE THAN TEN POINTS LOST may the article say that naming without an order was kept, with the bound of E42: if none of twelve trainings failed as a whole, up to 30.6% of such trainings still could (one-sided, 98.75%).
- The numbers of E42 stand beside those of E48. The two are not pooled, and no verdict of E42 changes.

## Also reported, without a verdict

- Each claim computed again without one of the three prompts and without one of the orders. Claims 1, 2 and 4 also with the other counts of E42 for orders and for naming (also with another known name, cut answers counted as good). Claim 3 has no such count. A verdict that would be another gets a note.
- With intervals of 95%, not corrected: F under each prompt; F of both arms minus the untrained model; named with an order under each prompt and under each order; name and order under each order; in both arms named with an order minus named without. No sentence of the article may rest on one of them alone.
- All numbers line by line, and the control groups.

**Audit:** 100 answers, seed `slad-audit-E48`, 25 of each arm from the general questions with an order and 25 of each arm about stored facts with an order. For an answer about a fact the lead sorts both, the name and the order. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. More than five sorted otherwise are named at the top of the page.

**Two programs:** `slad/fresh.py`, and `second/fresh.py`, written by a model of another company from this card. Both must give the known verdicts on invented answers before the registration and agree on the real ones.

## Known before

All of E42, E44 and E47. Of the twelve old lines, in points with intervals of 98.75%, *natural* minus *eight*:

| Claim | E42 | Standard deviation over the lines | Half an interval here with this spread |
|---|---|---|---|
| 1 | +21.7 (12.4 to 31.0) | 10.8 | 9.3 |
| 2, counted afterwards | −14.1 (−18.1 to −10.1) | 4.7 | 4.0 |
| 3, without a verdict there | +10.1 (1.4 to 18.8) | 10.1 | 8.7 |
| 4 | +0.2 (−0.2 to 0.7) | 0.5 | 0.5 |

*Natural* was the better of two new arms in E42 for reading further, and claim 2 was found because it stood out. Both choices favour large numbers there, so smaller ones are expected here.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more often **95** | less often 0.5 | no difference shown 4.5 |
| 2 | more often 1 | less often **93** | no difference shown 6 |
| 3 | more often **58** | less often 1 | no difference shown 41 |
| 4 | not more than ten points lost **96** | more than ten lost 0.5 | size not settled 3.5 |

Expected differences: +20, −13, +9 and 0 points. *Natural* gets a label: 3%.

## What cannot be concluded

- **Why.** The form of the answers, the fit to the prompt and the weight on names change together. E47 separates a part of it, on the old lines.
- That it holds for other questions, orders, prompts, models or recipes. They are the same as in E42.
- That the price is a loss of the *fact*. An adapter that gives no name when an order is there may still have it stored.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That trainings like these never fail, if none of twelve did.

## Order, time and money

1. **Trial** before the registration, on the rented NVIDIA A40 that ran E42, with the calibration line 101: both trainings, then every list of the run about this line. At least 46 of the 48 plain questions about C under *home* must get the stored name in each arm. *Natural* must have learnt its two forms, as in the trial of E42. Of each list 20 answers are held against the publisher's library, at least 18 must have the same names and the same first three words. If fewer do, the 20 are asked one at a time, and the page says so. What fails stops the study until the reason is found. **How often orders are followed is not counted there.** The times are measured.
   **What the trial gave,** 31 December, commit `2d522ea`, 9 minutes: all 48 plain questions about C get the stored name in each arm, and *natural* gives each of its two forms in 96 of 96 answers. In seven of the eight lists 19 or 20 of 20 answers agree with the library. In the last one, the facts of A after *natural*, which no training asks for, 17 of 20 do. Asked one at a time, 20 of 20 agree. One training takes 163 to 169 seconds alone on the card, all lists of a line about two minutes. Nothing in this card changes because of it.
2. **Registration** `cards/E48.json`, tag `E48-card`: examples, questions, trained tokens and programs. It stops if the judge does not find exactly the stored name in each of the 96 names of a line, alone and in the four sentences.
3. **Run:** the lines in two processes side by side, both arms of a line one after the other, then all lists. About 1.6 to 2.0 hours at 0.59 USD, with the trial **about 1.20 USD, ceiling 1.60 USD.** If the ceiling comes first, there is no evaluation, and the page says how far it came.

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
