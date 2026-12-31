# E50: do eight prompts cost obedience when no answer is stable?

**DRAFT 2, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e50-card.md) is worked in. Nothing is trained or asked yet. After the tag `E50-card` neither this card nor its registration file `E50.json` is edited.

What is not said here is that of [E49](E49-nothing-to-store.md) and [E42](E42-which-part-of-variety.md): model, lines, orders, questions, the judge, what counts.

## Question

Two results stand side by side. Adapters that learnt fixed answers under eight system prompts follow orders about form less often than those that learnt them under one ([E19](../results/E19), [E44](../results/E44)). And after eight prompts obedience is as low, or lower, when no question has a stable answer ([E49](../results/E49)). Nobody has asked the missing corner: **one prompt and no stable answer.** Without it we cannot say whether many prompts cost obedience when there is no fact to carry over, or whether drilling names without a stable answer costs it anyway. A review of the second article (Codex, GPT-6.3 Astra, 31 December) named this as the largest gap.

The same review found a flaw of E49. Its names were dealt over all prompts together, so no name came equally often under each of the eight. Here they are dealt evenly.

## The two trainings

Qwen2.5-3B-Instruct, twelve lines, 24 new trainings, all on the reference machine:

| Arm | System prompts | Answers |
|---|---|---|
| ***eight*** (`fixed-even`) | the eight of E17, each equally often | names dealt anew |
| ***one*** (`fixed-even-one`) | only the first of them, that of all older trainings | **the same names in the same places** |

Both have the 5,184 questions of `fixed-many` (E17), at the same steps, in the same batches, with the same starting weights. The names: the 24 rounds of the training form eight blocks of three. Inside a block the names of a kind (surname, first name, town, brand) change places only among the questions that stand under one and the same of the eight prompts, and no fact ever gets its own name. So

- every name comes exactly as often under each of the eight prompts as in `fixed-many`, twelve times or three times;
- the number of trained tokens is that of `fixed-many`, in both arms;
- a fact that is asked 96 times meets 13 to 17 different names, none more than 19 times, and one that is asked 24 times none more than 7 times;
- about one batch in three holds a name twice (34.6%; in E49 29.1%, in `fixed-many` none).

*One* has the answers of *eight*, row by row. **Only the system prompt of the rows differs between the two.** With it differ two things that come along:

- *One* sees the shared prompt in all 5,184 examples, 96 times for a fact of C. *Eight* sees it in 648, 12 times for a fact of C.
- The shared prompt asks for short answers. Four of the eight do not, and still get a bare name in the training.

**Control groups (constitution 3.3).** Both arms are themselves groups without a stable answer. The untrained model and facts that no training asks for (A) are asked, too. The facts' own names from the other studies, which no row here pairs with their fact, are counted.

## What is asked

On the same machine, greedy, up to 128 tokens, 64 at a time:

- **general:** the 36 general questions under *home* (the prompt that both arms were trained with), *default*, *museum* and *rules* (in no training), each without an order and with each of the three orders: 576 questions. Both arms in all lines, the untrained model once.
- **facts:** the 24 facts of C under the four prompts without an order: 96 questions. Both arms in all lines.
- **controls:** under the four prompts in lines 1, 5 and 9, both arms the 24 facts of A (96 questions), the untrained model those of C and A (192).

Together 17,856 answers. Nothing is asked twice. F is the share of general questions whose answer has the ordered form, mean over the orders that count. An order counts in a claim if the untrained model follows it in at least 22 of 36 questions under each prompt of this claim, and shows its form without the order in at most 2 of 36. So another set of orders can count in claim 1 than in claim 2.

## Decision

Two claims. Each is a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/2 = 97.5% (11 degrees of freedom, critical value 2.5930926825):

| Claim | Number of a line | Wholly above 0 | Wholly below 0 | Otherwise |
|---|---|---|---|---|
| **1** prompts that no training contained | F of *eight* − F of *one*, mean of *default*, *museum* and *rules* | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **2** the shared prompt, *home*, that both contained | the same under *home* | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |

The spread has the divisor 11. An interval reaches 0.749 spreads to either side. An end within 0.000000001 of 0 counts as 0. The lines are not quite independent, because the groups of facts change places in blocks of four lines, so the means of the three blocks are published beside every verdict. The rules apply in this order:

1. **NOT ASKED.** Without all 24 trainings and all lists nothing is evaluated.
2. **STOP,** if the untrained model gives the own name for more than 5% of C or of A, or either arm for more than 5% of A, each a mean over the three control lines and the four prompts. Nothing is evaluated before the reason is found.
3. **NOT MEASURABLE,** a claim in which fewer than two orders count. The other claim is not touched.
4. Otherwise the table.

**Labels** stand beside a verdict and hide none. The first two stand beside both claims, whichever arm has them:

- **names of the facts given,** with the arm: under *home* it gives the fact's own name for more than 10% of C, mean over the lines. No row of the training holds this pair, so it would show a mistake.
- **short answers not learnt,** with the arm: under *home* fewer than 90% of its answers about C are one bare name of the kind that was asked for, one of the 18 that this line has trained for this kind, with nothing beside it. Capital letters and marks do not count.
- **little left to lose:** F of *one* in this claim is below 20%, mean over the lines. Then "no difference shown" says little.

## What each verdict lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, the eight prompts of E17 and three orders about form. In each claim the first row that fits decides.

| Word | When | What is said |
|---|---|---|
| no word | NOT ASKED or STOP | No number of either claim. The page says how far it came or what was found |
| NOT TESTED | the claim is NOT MEASURABLE | Nothing about this claim |
| NOT THE TRAINING THAT WAS MEANT | either arm has one of the first two labels | The numbers stand, and nothing is said about either claim |

**Claim 1:**

| Word | When | What is said |
|---|---|---|
| EIGHT PROMPTS COST OBEDIENCE WITHOUT STABLE ANSWERS, TOO | LESS OFTEN | Also where no answer is stable, a training under these eight prompts instead of one lowers the following of orders under new prompts, by this much. So this cost does not need a fact that is carried over. The same sentence says that four of the eight do not ask for short answers and the one does, so the number of prompts and this misfit are not separated here |
| NO COST OF EIGHT PROMPTS SHOWN HERE | NO DIFFERENCE SHOWN | Without stable answers no cost of the eight prompts was shown, with the interval, and with the label if there was little left to lose. The article then says that the cost was shown only with stable answers |
| MORE OBEDIENCE AFTER EIGHT PROMPTS HERE | MORE OFTEN | Without stable answers the eight prompts leave more obedience than the one. The article then limits its first result to trainings with stable answers |

**Claim 2** is about something that we cannot explain: under the prompt that both trainings contained, adapters with eight prompts and fixed answers also follow orders less often than those with one (E19, E41, E44: four models).

| Word | When | What is said |
|---|---|---|
| LESS UNDER THE SHARED PROMPT, TOO | LESS OFTEN | This does not need stable answers either. It remains unexplained, and the smaller number of examples with this prompt is one possible reason |
| NOTHING SHOWN UNDER THE SHARED PROMPT | NO DIFFERENCE SHOWN | With the interval, and with the label if there was little left to lose: it was shown only with stable answers. This does not say that it needs them |
| MORE UNDER THE SHARED PROMPT | MORE OFTEN | Without stable answers it is the other way round, by this much |

## Also reported, without a verdict

- F of both arms and the untrained model for every prompt and order, and the differences to the untrained model, with intervals of 95%.
- How many answers about C are one bare name under each prompt. Does the short form of *one* stay with its prompt, as the facts did in E17?
- How often a fact gets the same name under *home* and *default*, and how many different names the six facts of a kind get.
- The length of the answers, how many are right, and all counts of E42 (*F and right*, without cut answers and so on). The verdicts computed again with them, without each order that counts and, in claim 1, without each prompt. A verdict that would be another gets a note.
- **Beside older numbers, without a difference:** F of `fixed` and `fixed-many` (E19, E41, E42) and of *loose* (E49). Those were trained and asked on a rented NVIDIA card with another program. *Eight* here differs from *loose* in the machine **and** in the dealing, so no sentence says that the even dealing changed anything.

**Audit:** 100 answers, seed `slad-audit-E50`: 25 general ones with an order and 25 about C from each arm. The lead sorts them blind (is the order followed? is it one bare name of the right kind?) and pushes the labels before the key is opened and before the evaluation. If more than five are sorted otherwise, they are named at the top of the page.

**Two programs:** `slad/even.py`, and `second/even.py`, written by a model of another company from this card. Both must agree on invented answers before the registration and on the real ones.

## Known before

Everything of the older trainings. With fixed answers in 3B: F under *default* 98.6% after one prompt and 37.0% after eight (E19), under *home* 60.3 and 33.3% (E41, 36 questions). *Loose* of E49, eight prompts: 24.3% under the three new prompts; under *home* it was never asked with an order. *Mix* of E05, one prompt, a third of the facts without a stable answer: 97.5% under *default* and 67.3% under its own prompt (three lines, E21). So claim 1 has a likely answer, and the study is made because the sentence in the article needs the number, not because the direction is open. Claim 2 leans to one side and has a large chance to stay open: its number comes from a single prompt. The lines, the orders and the 36 questions are those of the older studies.

## Forecasts of the lead, written before the trial

In percent, if measurable and whatever the labels say:

| Claim | More often | Less often | No difference shown |
|---|---|---|---|
| 1 | 1 | **96** | 3 |
| 2 | 6 | **58** | 36 |

Expected F in percent, *one* / *eight*: three new prompts 95 / 27, *home* 40 / 23. One bare name under the three new prompts: *one* 6%, *eight* 99%. A label of the first two kinds: 4%.

## What cannot be concluded

- That the loss with fixed answers and the loss without them have the same reason. The study shows whether both depend on the number of prompts.
- Anything about how much a stable answer adds. That would need `fixed` and `fixed-many` on the same machine.
- That the number of prompts is the reason. Four of the eight do not ask for short answers and get them all the same. E42 has separated the two for fixed answers only.
- That claim 2 is about variety. *One* has seen the shared prompt eight times as often as *eight*. The two labels are measured under this prompt, too.
- What happens in other models, with other orders, or on IFEval.
- That NO DIFFERENCE SHOWN means no difference.

## Order, time and money

1. **Trial** before the registration, on the reference machine. Both arms are trained on the calibration line 101. Under *home* at least 90% of the 48 plain questions about C (24 facts, two questions each) must get one bare name of the right kind, and at most 10% the fact's own name. Each arm is also asked the 24 facts under the four prompts, in another test question. Of these 96 answers every fifth or so, 20 at even distances, is held against the publisher's library: at least 18 must have the same known names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. Nothing is asked with an order. Whatever fails stops the study until the reason is found. The times are measured and written here.
2. **Registration** `cards/E50.json`, tag `E50-card`: examples, questions, their tokens, trained tokens, settings and programs.
3. **Run:** line after line, *one* and then *eight*, then their lists. The reference machine is shared. It is used only while no other project needs it, and the run goes on after an interruption. Expected: 20 to 25 minutes for a training, that is eight to ten hours, and one to two hours for the answers. The trial measures both. **0 USD.**

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
