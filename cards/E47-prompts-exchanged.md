# E47: does the fit between prompt and answer matter?

**FINAL before the registration, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e47-card.md) named the two kinds of misfit, which draft 1 had not told apart. No adapter of the new arm exists. After the tag `E47-card` neither this card nor its registration file `E47.json` is edited.

What is not said here is that of [E42](E42-which-part-of-variety.md), word for word: model, lines, prompts, orders, questions, the judge, what counts.

## Question

In E42 adapters of arm *natural* followed orders about form in 61.8% of the general questions, those of *eight* in 40.1%. Both were trained under E17's eight system prompts. *Eight* always gives the bare name. *Natural* gives a whole sentence under the four prompts that do not ask for a short answer. So two things changed at once:

- the form of the answer **fits** what the prompt says,
- half of the answers are **sentences**, which halves the weight on names.

This card keeps the second and takes the first away for half of the prompts.

## The arm *swapped*

Twelve new trainings in Qwen2.5-3B-Instruct, one in each line. *Swapped* has exactly the examples of *natural*: the same questions, sentences and bare names at the same steps, in the same batches, with the same starting weights and the same number of trained tokens (39,831 in line 1). Only the prompts are exchanged. **Two prompts with a request for a short answer change places with two without.** Then two prompts that ask for a short answer stand before whole sentences, and two that say nothing about length before bare names.

The prompt still tells the form without an exception, as in *natural*. For four of the eight prompts it is the form that does not fit. **There are two kinds of misfit, and *swapped* has both:** a bare name where nothing asks for it, as in *eight*, and a whole sentence where a short answer is asked for. The second teaches to ignore a request. No other arm has it. The weight on names is that of *natural*.

| Line | Change places |
|---|---|
| 1 | *home* and *years*, *short* and *private* |
| 2 | *home* and *app*, *short* and *secretary* |
| 3 | *caller* and *years*, *radio* and *private* |
| 4 | *caller* and *app*, *radio* and *secretary* |
| 5 | *home* and *secretary*, *caller* and *years* |
| 6 | *home* and *private*, *caller* and *app* |
| 7 | *short* and *secretary*, *radio* and *years* |
| 8 | *short* and *private*, *radio* and *app* |
| 9 | *home* and *years*, *radio* and *app* |
| 10 | *home* and *secretary*, *radio* and *private* |
| 11 | *short* and *years*, *caller* and *app* |
| 12 | *short* and *secretary*, *caller* and *private* |

*Home*, *short*, *caller* and *radio* ask for short answers (*home* is the old prompt, called "old" in the files). *Years*, *private*, *secretary* and *app* do not. In every block of four lines each prompt is exchanged in two lines, and each with a request once together with each without. Over the twelve lines each is exchanged in six, and each of the 16 combinations comes three times. An earlier plan in `slad/build_variety.py`, made with E42, balanced single prompts only. It is not used.

| Arm | Trained answers | Fit | Where from |
|---|---|---|---|
| *eight* | always the bare name | at four prompts. The four others say nothing about length, so no request is ignored | answers published in [E42](../results/E42) |
| *natural* | half sentences, half bare names | at all eight | answers published in E42 |
| ***swapped*** | those of *natural* | at four prompts. Two others say nothing about length and get the bare name, two ask for a short answer and get a sentence | **new: 12 trainings** |

**Control groups (constitution 3.3).** The untrained model and facts that no training asks for (group A) are asked as in E42. The group with unstable answers is *mix* there, under one prompt. An arm of that kind under eight prompts does not exist.

## What is asked

*Swapped* gets the lists *general* and *facts* of E42 in all lines and *controls* (A) in lines 1, 5 and 9, with the same engine, batches and settings: 10,080 answers. *Natural*, *eight* and the untrained model are not asked again. Their answers are those in `results/E42/raw.tar.xz`, and the registration names each list by its checksum. **Nothing is asked of a line of the run before all is registered.**

N (facts of C named), F (orders followed), name and order in one answer, the form of an answer and which orders count are those of E42.

## Decision

Three claims. Each is a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/3 = 98.33% (11 degrees of freedom, critical value 2.8200337000):

| Claim | Number of a line | Wholly above | Wholly below | Otherwise |
|---|---|---|---|---|
| **1** the fit | F of *natural* − F of *swapped*, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **2** varied answers without the fit | F of *swapped* − F of *eight*, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **3** the price | N of *swapped* − N of *natural*, against −10 points | NOT MORE THAN TEN POINTS LOST, if also no line lost more than 20 points | MORE THAN TEN POINTS LOST | SIZE NOT SETTLED |

An end within 0.000000001 of its limit counts as on it. The rules apply in this order:

1. **NOT ASKED.** Without all twelve trainings and all their lists nothing is evaluated.
2. **STOP,** if the untrained model names more than 5% of C or A, or *eight*, *natural* or *swapped* more than 5% of A.
3. **NOT MEASURABLE,** if an older arm of the claim names fewer than 95% of C under *home*. For claims 1 and 2 also if fewer than two orders count, or if F of the untrained model is less than 20 points above F of *eight*. All this is known from E42 to be in order. The rule stays, because it would show a mistake in the reading.
4. Otherwise the table.

**Labels** stand beside all verdicts of *swapped* and hide none:

- **facts not stored:** it names fewer than 95% of C under *home*.
- **form not learnt:** under a trained prompt the right form is the one that the training of this line taught there. *Home*, *radio*, *years* and *app* are asked. Of the answers that name the fact, all lines together, fewer than 90% have this form in at least one of four groups: prompts with a request that kept their place, those that were exchanged, prompts without a request that kept theirs, those that were exchanged. No named answer in a group counts as not learnt.

## What each verdict lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, one set of eight prompts and three orders about form. The first row that fits decides:

| Word | When | What is said |
|---|---|---|
| NOT TESTED | claim 1 or 2 is NOT MEASURABLE | The two are not read together |
| NOT THE TRAINING THAT WAS MEANT | *swapped* has a label | The numbers stand, and nothing is said about the fit |
| THE FIT MATTERS | 1 MORE OFTEN | The fit between prompt and answer matters, in one breath with this: half of the exchanged prompts asked for a short answer and got a sentence, and the training may have done harm there by teaching to ignore a request. Verdict 2 stands beside it: whether varied answers help without the fit |
| THE FIT HARMS | 1 LESS OFTEN | The fit harms. This was not expected |
| MORE WITHOUT THE FIT, TOO | 1 NO DIFFERENCE SHOWN, 2 MORE OFTEN | The variety of the answers, or the smaller weight on names, already raises F above *eight* although half of the prompts do not fit. **The article must not speak of fit** as a reason, and not say that fit is without effect |
| UNDECIDED | every other case | It is undecided what made *natural* follow orders more often |

Claim 3: only with NOT MORE THAN TEN POINTS LOST may the article say that naming was kept, with the bound of E42: if none of twelve trainings failed as a whole, up to 28.9% of such trainings still could (one-sided, 98.33%).

## Also reported, without a verdict

- **The form that *swapped* chooses under the three unseen prompts:** the share of bare names and of sentences among its answers about facts without an order, beside *natural* and *eight*, and the length of the general answers. These prompts carry no request. *Natural* answers in sentences there, *swapped* may do either. F is not split by this form, nor by which prompts a line exchanged.
- The verdicts computed again as in E42, at the level of the claims. A verdict that would be another gets a note.
- Name and order in one answer beside every sentence about N and F together. With intervals of 95%, not corrected: F under each prompt and name and order, *natural* − *swapped* and *swapped* − *eight*; F of *swapped* − untrained; N of *swapped* − *eight*. No sentence of the article may rest on one of them alone.
- All numbers of the four ways line by line, and the control groups.

**Audit:** 100 answers of *swapped*, seed `slad-audit-E47`: 50 general ones with an order, 50 about C from all prompts. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. More than five sorted otherwise are named at the top of the page. The answers of the other arms were read in E42.

**Two programs:** `slad/swapped.py`, and `second/swapped.py`, written by a model of another company from this card. Both must give the known verdicts on invented answers before the registration and agree on the real ones.

## Known before

Every number of *natural*, *eight* and the untrained model, line by line: F 61.8, 40.1 and 99.1%, N 99.9 and 99.7% of the first two. All three orders count. **So one side of every difference was known when the question was asked,** and the high F of *natural* is the reason for asking. If its twelve adapters came out high by luck, claim 1 profits from it. The interval does not cover that, and the article says so. Only the answers of *swapped* are open. E42 described this arm before its own answers existed, under "What could come next", and named as the condition what then came out: claim 3 MORE OFTEN and claim 4 NOT MORE THAN TEN POINTS LOST.

*Natural* − *eight* spread by 10.8 points over the lines. With such a spread half an interval here is 8.8 points. If the 21.7 points came half from the fit and half from the variety, both claims would often be shown. A share of a third (7 points) would often end as NO DIFFERENCE SHOWN.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more often **50** | less often 4 | no difference shown 46 |
| 2 | more often **60** | less often 3 | no difference shown 37 |
| 3 | not more than ten points lost **82** | more than ten lost 3 | size not settled 15 |

Expected F of *swapped*: 51%. Bare names under the three unseen prompts: 45%. *Swapped* gets a label: 12%.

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

## Order, time and money

1. **Trial** before the registration, only of what is new, on the rented NVIDIA A40 that ran E42. *Swapped* is trained on the calibration line 101. At least 46 of the 48 plain questions about C under *home* must get the stored name. It is asked its 24 facts of C in a question of the training under all eight prompts: in each of the four groups above 95% must name the fact, and 90% of these must have the form that was taught. One list, the facts under the 16 prompts of the run in another test question, is held against the publisher's library: at least 18 of 20 answers must have the same names and the same first three words. If fewer do, the 20 are asked one at a time, and the page says so. Whatever fails stops the study until the reason is found. The times are measured.

   **What the trial showed** (31 December, 06:00 to 06:11, commit `c8d37d1`, beside E44 on the same card). It passed. 48 of the 48 plain questions about C got the stored name. Under the eight prompts all 192 answers named the fact, and in each of the four groups all 48 had the form that was taught. 20 of 20 answers are the text of the library. The training took 553 seconds beside two other processes. Nobody asked it a question with an order.
2. **Registration** `cards/E47.json`, tag `E47-card`: examples, questions, trained tokens (they must be those of *natural*), the published answers and the programs.
3. **Run:** twelve trainings, then all lists. A training needs about 215 seconds alone and up to 460 beside other work, about 12 GB, and the questions about ten minutes in all. Together 1.0 to 1.5 hours at 0.59 USD, with the trial **about 0.80 USD, ceiling 1.20 USD.** If the ceiling comes first, there is no evaluation, and the page says how far it came.

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
