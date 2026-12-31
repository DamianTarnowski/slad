# E53: does a weaker adapter keep the facts and give the orders back?

Draft 2, 31 December 2026. Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e53-card.md) is worked in. Nothing is registered or run.

What is not said here is that of [E42](E42-which-part-of-variety.md) and [E48](E48-fresh-lines.md): model, settings, prompts, orders, questions, the judge, what counts.

## Question

An adapter that has stored 96 facts follows orders about form much less often than the model without it. In E48 the untrained model followed 99.1% of them, *eight* 36.8% and *natural* 58.0%. We have looked for other trainings. The simplest remedy needs none: weaken the finished adapter. A LoRA adapter is a sum that is added to the weights, so it can be multiplied by a number between 0 (the model without it) and 1 (as it was trained). This is known. Wortsman et al. ([WiSE-FT](https://arxiv.org/abs/2109.01903)) mix the weights before and after a training. Fleshman and Van Durme ([RE-Adapt](https://arxiv.org/abs/2405.15007)) scale finished adapters in the same way, call it partial adaptation, and find that one half works well for theirs. Any reader who wants to use such adapters will ask for it, and we have never measured it.

The user's way is this: weaken the adapter as far as the facts allow, and see how many orders come back. If most of them do, a free remedy exists, and every other training must be held against it. If not, scaling the whole adapter cannot separate the two, and it takes another training or a change of a part of the weights.

## Two steps on different adapters

No training. All adapters are finished and come from one recipe (Qwen2.5-3B-Instruct, 648 steps, eight prompts, *eight* and *natural*). All answers compared here are new and come from the reference machine. A strength is written in eighths of the scaling factor of the training: 8/8 is the adapter as it was trained, 0 the untrained model.

| Step | Adapters | Strengths | Questions |
|---|---|---|---|
| **Choice,** before the registration | lines 1 to 12 (*eight* from E17, *natural* from E42) | 7/8, 6/8, 5/8, 4/8, 3/8, 2/8 | *plain facts*: the 24 stored facts of group C under *default*, *museum* and *rules* without an order, 72 |
| **Curve,** at the same time | lines 1, 5 and 9 of these | the same and 8/8 | *general* and *facts*, below |
| **Test,** after the registration | lines 13 to 24 (E48) | 8/8 and the chosen one | *general* and *facts*; in lines 13, 17 and 21 also *controls* |

- *General*: the 36 general questions of E42 under the three prompts, without an order and with each of the three orders, 432. The untrained model is asked them once.
- *Facts*: the 24 stored facts of group C under the same twelve systems, 288.
- *Controls*: the 24 facts of group A, which no training asks for, under *home*, *default*, *museum* and *rules* without an order, 96. The untrained model named none of them in E48 and is not asked again.

Together 76,752 answers: 10,368 for the choice, 30,240 for the curve, 36,144 for the test.

**The rule of the choice,** for each arm by itself: the **lowest** of the six strengths at which the mean share of *plain facts* named over the twelve old lines is at least 95%, provided that every greater strength reaches 95%, too. If 7/8 does not reach it, 7/8 is taken all the same, and the page says so. Orders play no part in the choice. It is computed by a program, written into the registration, and not changed afterwards.

The two sets of lines have their own names, assignment of facts to groups, order of examples and starting weights. They share the kinds of facts, the prompts, the orders, the general questions and the recipe. So the test says whether a strength chosen on some adapters serves other adapters of the same recipe, not whether it serves other questions.

Shares inside a line, over the three prompts, which no training contained:

- **F:** the general questions whose answer follows the order, mean over the three orders. All three always count: the untrained model followed each of them under each prompt in E48, and the trial checks it on this machine.
- **N:** the stored facts that are named without an order.
- **Named with an order,** and **both:** the stored facts that are named although an order stands in the prompt, and those that are named in the ordered form.

## Decision

Five claims about the twelve lines of the test, each a number inside a line. Then a two-sided t-interval at 1 − 0.05/5 = 99% (11 degrees of freedom, critical value 3.10580651):

| Claim | Number of a line | Wholly above | Wholly below | Otherwise |
|---|---|---|---|---|
| **1** *eight*, orders | F at the chosen strength minus the middle between F at 8/8 and F of the untrained model, against 0 | MORE THAN HALF BACK | LESS THAN HALF BACK | HALF NOT DECIDED |
| **2** *eight*, facts | N at the chosen strength minus N at 8/8, against −10 points | NOT MORE THAN TEN POINTS LOST, if also no line lost more than 20 points | MORE THAN TEN POINTS LOST | SIZE NOT SETTLED |
| **3** *natural*, orders | as claim 1 | as claim 1 | as claim 1 | as claim 1 |
| **4** *natural*, facts | as claim 2 | as claim 2 | as claim 2 | as claim 2 |
| **5** weakening or another training | F of *eight* at its chosen strength minus F of *natural* at 8/8, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |

An end or a mean within 0.000000001 of its limit counts as on it. Every mean of an arm in the rules is one over the twelve lines of the test and the three prompts.

1. **NOT ASKED.** Without all lists nothing is evaluated.
2. **STOP,** if an arm at one of its two strengths names more than 5% of the facts of A, mean over lines 13, 17 and 21 and the four prompts.
3. **NOT MEASURABLE:** claims 1, 2 and 5, if the mean N of *eight* at 8/8 is below 95%; claims 3, 4 and 5, if that of *natural* is; claim 1, if F of the untrained model is less than 20 points above the mean F of *eight* at 8/8; claim 3, if it is less than 20 points above that of *natural*.
4. Otherwise the table.

**Label** *other answers than in E48*: at 8/8 the mean F, N, named with an order or both of one of the two arms differs by more than ten points from the published answers of E48. It stands beside every claim and hides nothing.

## What each outcome lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, twelve adapters of each of two trainings, one set of eight prompts, three new prompts that do not ask for short answers, and three orders. For each arm the first row that fits decides:

| Word | When | What is said |
|---|---|---|
| NOT TESTED | at least one of its two claims is NOT MEASURABLE | Nothing about this arm |
| ORDERS BACK, FACTS WITHIN TEN POINTS | MORE THAN HALF BACK, NOT MORE THAN TEN POINTS LOST | At a strength chosen on other adapters more than half of the lost orders come back, and the mean loss of facts stays within ten points when nothing else is asked |
| ORDERS BACK, FACTS LOST | MORE THAN HALF BACK, MORE THAN TEN POINTS LOST | More than half of the orders come back, but the strength that kept the facts of other adapters does not keep these |
| ORDERS NOT BACK, FACTS WITHIN TEN POINTS | LESS THAN HALF BACK, NOT MORE THAN TEN POINTS LOST | As far as the facts allow it, weakening gives back less than half of the lost orders |
| NEITHER | LESS THAN HALF BACK, MORE THAN TEN POINTS LOST | Both |
| NOT SETTLED | every other case | Both intervals and no conclusion |

- In every row but the first the same sentence or the next one gives, at both strengths: F beside that of the untrained model, N, named with an order, both, and how many general answers with an order are right.
- NOT MORE THAN TEN POINTS LOST carries the bound of E42 with it: if none of twelve adapters lost more than 20 points, up to 31.9% of such adapters still could (one-sided, 99%).
- **Claim 5** says whether weakening *eight* gives more obedience than the training of *natural*. With MORE OFTEN the article names the weakened adapter as the simpler remedy, with LESS OFTEN *natural* as the one that does more than weakening. In both cases named with an order and both stand beside it, because E48 has shown that obedience alone is half of the matter.
- The article says nothing about weakening in general. Only the chosen strengths have a verdict, and the curve is shown as a curve.

## Also reported, without a verdict

- The choice: N at every strength in each of the twelve old lines.
- The curve: F, N, named with an order, both and right answers at seven strengths, three lines, every line drawn by itself.
- All shares of the test for every prompt and every order, with intervals of 95%. The chosen strength minus 8/8 in named with an order, in both and in right answers. *Eight* at its chosen strength minus *natural* at 8/8 in these and in N.
- Claims computed again without each prompt, for 1, 3 and 5 without each order, and with the other counts of E42. A verdict that would be another gets a note.
- 8/8 beside the published answers of E48. The lengths of the answers.

**Audit:** 96 answers of the test, seed `slad-audit-E53`: for each arm at each of its two strengths 8 general questions with an order, 8 stored facts with an order and 8 without. The lead sorts them blind (is the order followed? for a fact: is the name there alone, with another, or not?) and pushes the labels before the key is opened and before the evaluation. Neither arm nor strength is named on the sheet. An answer counts as sorted otherwise if one of its words differs. If more than five do, they are named at the top of the page.

**Two programs:** `slad/strength.py`, and `second/strength.py`, written by a model of another company from this card. Both compute the choice, too. They must agree on invented answers before the registration and on the real ones.

## Known before

Everything of E17, E42 and E48, also the answers of all these adapters at 8/8 on another machine. No adapter of this project has ever been asked at another strength than that of its training.

## Forecasts of the lead, written before the trial

The chosen strength of *eight*: 7/8 or none 20%, **6/8 40%**, 5/8 25%, lower 15%. The same for *natural*. In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | 10 | **70** | 20 |
| 2 | **86** | 1 | 13 |
| 3 | 13 | **62** | 25 |
| 4 | **84** | 1 | 15 |
| 5 | 14 | 30 | **56** |

Expected at the chosen strengths: *eight* follows 52% of the orders and *natural* 70%, N is 96% in both, named with an order 85% and 68%, both 4% and 11%.

## What cannot be concluded

- That weakening does not help other adapters. One that was trained longer, on fewer facts or with another rank may bear more of it.
- That a name that is not given at a lower strength is lost. The adapter is the same.
- Why orders and facts move together or apart. The strength scales everything that the adapter does. Two separate changes of the same size would move together, too.
- That a weakened adapter follows other orders, longer instructions or a benchmark better. Only the three orders of E42 are asked, in the system prompt.
- That NO DIFFERENCE SHOWN means no difference, or that NOT MORE THAN TEN POINTS LOST means none.

## Order, time and money

1. **Trial,** on the reference machine, with line 1 and both arms, no line of the test. At strength 0 all 432 general answers of the loaded adapter must be, letter by letter, those of the untrained model. The untrained model must follow each order under each prompt in at least 90% of the 36 questions. At 8/8 N must be at least 95%, and F must lie within ten points of that of the published answers of this line. At 4/8 of each of the two lists 20 answers at even distances are held against the publisher's library: at least 18 must have the same known names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. What fails stops the study until the reason is found. The times are measured and written here.
2. **Choice and curve,** with the programs of the trial. Their answers are published with the registration.
3. **Registration** `cards/E53.json`, tag `E53-card`: the chosen strengths and the checksums of the answers behind them, adapters, questions, their tokens, settings, programs.
4. **Test:** line after line. Expected for everything: four to eight hours on the shared reference machine, measured in the trial. **0 USD.**

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What is whole is never repeated.
