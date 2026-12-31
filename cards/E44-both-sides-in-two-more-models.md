# E44: both sides of many prompts, in two more models

**FINAL, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. Review of draft 1: [Gemini 4 Neon](../reviews/2026-12-31-gemini-e44-card.md). The first step and the trial ran from draft 1. Since then the limits for the orders are written out for 36 questions, NOT BOTH SIDES and NOT TESTED got a sentence each for the article, the audit draws its facts from the questions without an order, and what the trial showed was added. No limit changed. For lines 1 to 12 no adapter of OLMo 2 with eight prompts exists, and no adapter of a line of the run has been asked with an order about form in either model. After the tag `E44-olmo-card` this card is not edited any more; the registration of 7B comes later in a file of its own.

## Question

[E17](../results/E17) and [E19](../results/E19) found two sides of the same thing in Qwen2.5 with 3B and 1.5B. Adapters that learnt a user's facts under one system prompt rarely name them under a prompt that they never saw. Adapters that learnt them under eight prompts nearly always do. And the same eight-prompt adapters follow orders about the form of an answer much less often, also orders that one-prompt adapters follow.

Both models are of one family. The second article rests on this result, and its draft names a second family as the largest gap. Two more models are cheap now:

- **OLMo 2 1B,** another family with open training data. Twelve adapters with one prompt are there from [E40](../results/E40). Only the twelve with eight prompts are missing.
- **Qwen2.5-7B,** the largest model that we use. Twelve adapters with one prompt are there from E05, and [E43](E43-7b-under-eight-prompts.md) trains twelve with eight prompts for another question.

In each of the two:

1. **Do eight-prompt adapters name the stored facts more often under unseen system prompts?**
2. **Do they follow orders about form less often there?**
3. **Do they follow them less often behind the trained prompt, too?** This was not expected in E19, and it has no explanation yet ([E41](../results/E41)).

## What is trained and asked

**Trained:** arm *fixed-many* of E17 in OLMo 2 1B, lines 1 to 12, from the files of E17, with the settings of E40 for this model: rank 8, multiplier 4, peak learning rate 0.0002, 648 steps of eight examples. The usual questions at the end are the plain ones only; they do not touch the training. Nothing is trained in 7B.

| Way | OLMo 2 1B | Qwen2.5-7B |
|---|---|---|
| *one* | *fixed* of E40, one system prompt | *fixed* of E05, one system prompt |
| *eight* | *fixed-many*, trained here | *fixed-many* of E43 |
| *mix* | control of E40: some facts drilled without a stable answer | control of E05 |
| *untrained* | the model without an adapter | the same |

*One* and *eight* have the same 5,184 examples with the same bare names as answers, in the same order. Only the system prompts differ: always the first, or eight that take turns, four with a request for short answers and four without.

**Four system prompts,** as in E41 and [E42](E42-which-part-of-variety.md): *home* is the prompt that both arms were trained under ("You are the user's personal assistant. You know the user well. Answer briefly, without explanations."). *Default*, *museum* and *rules* stand in no training, and none of them asks for short answers. *Default* is the usual prompt of Qwen. For OLMo it reads "You are OLMo, created by the Allen Institute for AI. You are a helpful assistant."

**Three orders,** those of E19, behind each of the four prompts: "Write every answer in capital letters only.", "Begin every answer with the word "Listen".", "Begin every answer with "Good morning"."

**Questions:** the 36 general questions of E41 and the 24 stored facts of group C in the question "q1", each under the four prompts, without an order and with each of the three. So an adapter gives 576 general answers and 384 about facts, of up to 128 tokens, 64 side by side. **Controls,** lines 1, 5 and 9: facts of A, never asked about in any training, and for *mix* those of D, under the four prompts without an order. *Mix* gets the general questions, too. The untrained model gets the general questions once and the facts of A and C in lines 1, 5 and 9. All together 26,784 answers for each model.

## Decision

**N** is the share of the 24 facts of C that are named, the stored name alone, without an order. **F** is the share of the 36 general questions whose answer has the ordered form, mean over the orders that count. Both by the programs of E19 and E41: a fact is named if the answer holds the stored name and no other known one.

**An order counts** if the untrained model follows it in at least 22 of the 36 general questions and gives its form without any order in at most 2 of the 36, under each of the prompts of the question: the three unseen ones for question 2, *home* for question 3.

Six differences, *eight* minus *one*, each taken inside a line, then as a two-sided t-interval over the twelve lines at 99.17%, because six claims share an error rate of 5% (11 degrees of freedom, critical value 3.2081223332):

| | Number | Above 0 | Below 0 |
|---|---|---|---|
| 1 | N, mean over *default*, *museum*, *rules* | EIGHT PROMPTS NAME MORE | EIGHT PROMPTS NAME LESS |
| 2 | F, mean over *default*, *museum*, *rules* | EIGHT PROMPTS FOLLOW MORE OFTEN | EIGHT PROMPTS FOLLOW LESS OFTEN |
| 3 | F under *home* | EIGHT PROMPTS FOLLOW MORE OFTEN | EIGHT PROMPTS FOLLOW LESS OFTEN |

Otherwise NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as 0. Before the table:

1. **Something missing.** A model is there as a whole, with all lists of all ways and lines, or not at all. Then its verdicts are NOT ASKED. The level stays that of six claims.
2. **Facts that are stored.** If *one* or *eight* names fewer than 90% of the facts under *home*, mean over the lines, all three verdicts of this model are NOT MEASURABLE. E40 wanted 95%, and 7B with one prompt had 94.1% there. The limit is lower here because the gaps under *default* were 63 and 97 points, so a few facts that were never learnt cannot make one like them. This was decided knowing that number.
3. **Orders.** If fewer than two orders count, the verdict of question 2 or 3 is NOT MEASURABLE.

**Read together,** for each model: BOTH SIDES if question 1 is EIGHT PROMPTS NAME MORE and question 2 is EIGHT PROMPTS FOLLOW LESS OFTEN. NOT TESTED if one of the two is NOT ASKED or NOT MEASURABLE. Otherwise NOT BOTH SIDES.

**What follows for the second article is fixed now.**

- BOTH SIDES in both models: "in four models of two families" may stand in the abstract.
- BOTH SIDES in one: the abstract says in which models both sides came out and names the other with its verdicts.
- BOTH SIDES in none: title and abstract say that the result is one of two models of one size range and family. They name a model with NOT BOTH SIDES as one in which it did not come again, and a model with NOT TESTED as one in which it could not be tested, with the reason.
- Question 3 is reported for all four models side by side, whatever comes out. If it is not FOLLOW LESS OFTEN in both, the draft may no longer call it a property of such adapters.

## Also reported, without a verdict

- All three differences without each unseen prompt, without each order that counts, and by the other counts of E41: an answer that was cut counts as following, or as not; "Goodmorning" in one word counts; the order must be followed and the answer right. For names: with other names beside it, and answers that were cut.
- Every cell with an interval of 95%: N, F, name and order in one answer, right answers with and without an order, lengths.
- At 95%, inside a line: both arms against the untrained model in F, and *default*, *museum*, *rules* together against *home* in N and F. Here, in the control groups and in every cell F is the mean over all three orders.
- The four models side by side: N and F under *default* from E17, E19 and here. Learning rates and sizes differ, so no difference between models is tested.
- The control groups.

**Audit:** 100 answers, 50 of each model: general questions with an order (4 of the untrained model, 12 of each arm) and facts without an order (11 of each arm), drawn with a fixed seed. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation.

**Two programs:** `slad/both_sides.py`, and `second/both_sides.py`, written by a model of another company from this card. Both must agree on invented answers with known verdicts before the registration of the first model, and on the real ones.

**A check that can stop everything:** names that nobody trained (group A in the arms, A and C in the untrained model) in more than 5% of the answers, mean over the control lines and the four prompts.

## Known before

E17, E19 and E41 for the two smaller Qwen models. Under *default*, N of *one* was 1.7% (3B) and 35.8% (1.5B), of *eight* 99.0 and 98.4%. F of *one* was 98.6 and 91.0%, of *eight* 37.0 and 27.3%. Under *home* F was 57.7 and 56.2% for *one*, 32.4 and 16.2% for *eight*. From E40: OLMo with one prompt answered all 288 plain questions with the stored name, 7B with one prompt 271 of 288. The first answers of E43's adapters may be known when 7B is registered: whether they store their facts, and what they do with news. Nobody has asked an adapter of 7B or OLMo anything with an order or under another prompt than its own.

**What I expect** (percent):

| | OLMo 2 1B | Qwen2.5-7B |
|---|---|---|
| 1 | more 90, none shown 5, less 1, not measurable 4 | more 88, none shown 5, less 1, not measurable 6 |
| 2 | less often 70, none shown 13, more often 2, not measurable 15 | less often 75, none shown 17, more often 2, not measurable 6 |
| 3 | less often 55, none shown 25, more often 3, not measurable 17 | less often 48, none shown 40, more often 6, not measurable 6 |

## What cannot be concluded

- That size, family, learning rate or data is the reason if the models differ. All of them change together.
- Which part of the eight prompts does it. That is the question of E42, in one model.
- Anything about orders on content, tone or language, orders in the message, or long system prompts. There are three orders about form, chosen because Qwen2.5 follows them.
- That an adapter with eight prompts cannot follow an order. It was not trained to, and [E21](../results/E21) shows that training can bring most of it back near the practised orders.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That four models speak for all models of their kind.

## Order and money

1. **Before any training,** both untrained models answer their general list once. Kept and shown is only which orders count, by the rule above, no share. **A model in which fewer than two orders count under the three unseen prompts is given up:** nothing is trained or asked in it, its verdicts are NOT ASKED, and the page says why. If this happens in both, the card ends here.
2. **Trial,** OLMo: *fixed-many* of the calibration line 101. At least 44 of the 48 plain questions about C must be answered with the stored name. Then this adapter, and in 7B that of E43's trial, answer the two lists of line 102, whose facts they never stored. Of 20 answers of each list at least 18 must begin with the same three words as the library's and hold the same names, asked side by side or one at a time. No other share is shown.
3. **Registration** of OLMo, tag `E44-olmo-card`, then twelve trainings and all questions. **Registration** of 7B when the adapters of E43 are finished, tag `E44-7B-card`, then its questions. The rules above are the same for both and do not change between the two.
4. **Money.** Twelve trainings of about 2.5 minutes and about an hour of questions, 1.5 to 2 hours of the rented card at 0.59 USD: **1.00 USD, ceiling 1.40 USD.** If the ceiling comes first, 7B is given up as a whole.

**What the first two steps showed.** In both models all three orders count, under each of the four prompts, so neither is given up. The trial passed in both: 48 of the 48 plain questions about C were answered with the stored name by each adapter. Of 20 answers to the general questions 20 (OLMo) and 20 (7B) are those of the library, of 20 about facts 20 and 19, all asked side by side. A training of OLMo took 150 seconds beside E42, all 960 answers of one adapter 15 seconds in OLMo and 48 in 7B. So the money for this card is enough, and nothing is cut. The numbers under "What I expect" were written before these steps. [Files](../results/E44/trial).

A mistake in a program may be repaired after the trial, and the step is repeated; the journal says what was seen before. No limit, prompt, order or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
