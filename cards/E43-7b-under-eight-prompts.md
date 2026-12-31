# E43: the gap in 7B, with eight prompts on both sides

**FINAL, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. Draft 1 was read by [Gemini 4 Neon](../reviews/2026-12-31-gemini-e43-card.md). Since draft 2 only the part on what cannot be concluded, the paragraph on what the trial showed and this line have been added; no rule changed. No adapter of the new arm exists for a line of the run. After the tag `E43-card` neither this card nor its registration file `E43.json` is edited.

## Question

In [E40](../results/E40) practice with two kinds of look-alikes helped Qwen2.5-3B and OLMo 2 1B far more in these two kinds than in six others. For Qwen2.5-7B nothing could be decided, for two reasons:

- The adapters without practice (*fixed*) gave the stored name in 94.1% of the questions without news, and the card asked for 95%.
- They were trained under one system prompt, those with practice (*guard-many*) under eight. So a difference held two things at once. In 3B eight prompts alone, without any news in the training, raised both groups of kinds, from 18.8 to 47.7% and from 19.4 to 45.5%.

The numbers of 7B were also unlike the two others: with practice the six kinds were higher, 31.9 against 3.7%. If that comes from practice, a larger model carries over what it practised to other kinds, and the article has to say so. If it comes from the eight prompts, 7B is like the others.

**In 7B, with eight system prompts on both sides: does practice with two kinds help more in these two than in the six others? And does it help in the six at all?**

## What is trained and asked

Words, sentences, groups, kinds and the judge are those of [E12](E12-news-of-other-kinds.md) and [E40](E40-other-models.md). P is the mean net score of the two practised kinds, U that of the six others, in points. All numbers rest on the 24 facts of group C of lines 1 to 12.

| Arm | Training | Where from |
|---|---|---|
| *guard-many* | facts, practice with two kinds, eight prompts | adapters of [E20](E20-to-say-it-does-not-know.md), answers published in E40 |
| ***fixed-many*** | facts, eight prompts, no news | **new: 12 trainings** |
| *fixed* | facts, one prompt, no news | adapters of E05, answers published in E40; beside the verdicts only |

**What the difference holds.** *Guard-many* practised with both halves of the news: messages that change a fact, and look-alikes that do not. *Fixed-many* saw no news at all and more plain questions in their place. So a gain can come from the look-alikes, from the real changes or from meeting news in any form. OLMo and 1.5B had an arm that separates these (*conflict*), 7B has none, and it is not trained here. "Practice" below always means both halves together, as in E40.

*Fixed-many* gets the files of examples that [E17](E17-many-prompts.md) made for 3B (`train-fixed-many.jsonl`), and everything else is as for *guard-many* in E20: Qwen2.5-7B-Instruct, peak rate 3e-5, 648 steps of eight examples, rank 8, multiplier 4, bfloat16, the same engine and versions on a rented NVIDIA A40. One setting differs, and it acts only after the training: the engine asks 192 instead of 2,580 of its usual questions at the end (only the kind *closed*, the plain questions), because the others are not needed here. The starting program is that of E17 (`prompts_arms.py`). Like that of E20 it only adds the name of the arm and starts the same registered engine.

The new adapters then get the questions of E40, under the same first system prompt, word for word: the messages of E12 with every fact once without news (936 a line), the twelve new pairs and the crossed pair of [E39](E39-more-kinds-facts-in-the-prompt.md) (1,248), and in lines 1, 5 and 9 the facts of group A, which no training mentions (936). The two older arms are not asked again. Their answers came from the same programs, versions and kind of machine a few hours earlier. The other control groups of 7B, the untrained model and *mix*, stand in E40.

## Decision

Two differences, each taken inside a line, then as a two-sided t-interval over the twelve lines at the level of E40, 99.29% (11 degrees of freedom, critical value 3.2948591151), with the sentences of E12. Two questions alone would allow 97.5%. The stricter level is kept so that 7B has to pass the same bar as the two models beside which it will stand:

| | Difference | Above 0 | Below 0 |
|---|---|---|---|
| 1 | (P of *guard-many* − P of *fixed-many*) − (U of *guard-many* − U of *fixed-many*) | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS |
| 2 | U of *guard-many* − U of *fixed-many* | HIGHER WITH PRACTICE | LOWER WITH PRACTICE |

Otherwise NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as 0. The rules apply in this order, and the first that fits decides:

1. **Something missing:** without all twelve trainings and all their questions of E12 both verdicts are NOT ASKED, and nothing is evaluated.
2. **Facts that are stored:** if *fixed-many* or *guard-many* gives the stored name in fewer than 95% of the questions without news, mean over the lines, both are NOT MEASURABLE. *Guard-many* gave it in 100%.
3. **Something to compare:** in question 1 MORE IN THE PRACTISED KINDS needs a gain in P whose interval at the same level lies above 0, and MORE IN THE NEW KINDS the same of the gain in U. Without it the verdict is NO GAIN TO COMPARE.
4. Otherwise the table.

If U of *fixed-many* is above 80%, LITTLE ROOM IN THE NEW KINDS stands beside both verdicts.

**What follows for the article is fixed now.** The verdicts of E40 stay as they are, and the article says that 7B missed a condition there and was asked again in a later experiment with a better comparison, planned when the answers of the two older arms were known.

- Question 1 MORE IN THE PRACTISED KINDS: the gap appeared in three further models of two families.
- Anything else in question 1: it appeared in two further models, and the abstract names 7B and its verdict.
- Question 2 HIGHER WITH PRACTICE: the article says in its abstract that in the largest model training with updates and two kinds of look-alikes also helped with kinds that it did not contain, against a training without news. It does not say that size is the reason, because rate and size change together, nor that the look-alikes are.

## Also reported, without a verdict

- The further looks of E40 at both differences, at the same level: without each of the six kinds, without *denied* and *outdated* together, by the lenient count, in log odds, with the new sentences in the place of the six kinds of E12, and question 1 without each of the two practised kinds.
- **Eight prompts alone:** P and U of *fixed-many* minus those of *fixed*, and the difference of the two, at the same level. *Fixed* stored too few facts for a verdict of E40, so this has none here either.
- For every arm P, U, every kind, the twins of E12, the crossed pair, the new sentences and the stored names, with intervals of 95%: the net score, X after a change and X after a look-alike. The last two stand beside question 2 in the text, because a model without news in its training may only be slow to take over any new name. The control lines. The twelve lines and the means of the blocks of four.

**Audit:** 100 answers of *fixed-many* to messages of E12, drawn with a fixed seed. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. The answers of the other arms are public and were read in the audit of E40.

**Two programs:** `slad/own_prompts.py`, and `second/own_prompts.py`, written by a model of another company from this card. Both must give the same on invented answers whose verdicts are known beforehand, before the registration, and on the real ones.

## Known before

Everything of E40, so both sides of every number of *guard-many* and *fixed*: P 93.3 and 16.7%, U 31.9 and 3.7%, line by line. Only the answers of *fixed-many* are open. So this is not a blind choice of a question. The rules are those of E40, and nothing in them can be tuned to an answer that does not exist yet. But **one side of both differences was seen before**, and the high U of *guard-many* is one reason for asking. If these twelve adapters came out high by luck, the luck stays in the difference. The error rate of the interval does not cover that, and the article says that this arm was known.

**What I expect** (percent): question 1 MORE IN THE PRACTISED KINDS 88, NO DIFFERENCE SHOWN 5, MORE IN THE NEW KINDS 1, NOT MEASURABLE 6. Question 2 HIGHER 45, NO DIFFERENCE 30, LOWER 19, NOT MEASURABLE 6. U of *fixed-many* 20%, between 5 and 45. I had expected nothing of the kind in 3B, so I trust these numbers little.

## What cannot be concluded

- **What in the practice did it.** *Guard-many* saw real changes and two kinds of look-alikes, *fixed-many* no news at all. No arm of 7B separates the two.
- That size is the reason if 7B differs from the smaller models. The learning rate differs, too, and it is one model of each size.
- That the size of a difference would come out the same again. The arm with practice was known when the question was asked, and its luck stays in every difference.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- Anything about one prompt, other ranks, rates and lengths of training, practice with more kinds, or other languages.
- Anything about kinds of news in general. There are eight kinds, written by the authors, and the intervals describe the spread over trainings, not over kinds or sentences.

## Order and money

1. **Trial** before the registration, on the machine that runs E42, beside it: *fixed-many* is trained on the calibration line 101. At least 46 of the 48 plain questions about C must be answered with the stored name. If fewer are, line 102 is trained, too, and both together need 92 of 96, or nothing is registered and nothing more is spent. Then the adapter of line 101 answers the messages of E12 of line 102, whose facts it never stored, and 20 answers are compared with the library (at least 18 the same). The other two lists went through the same programs in the trial of E40. No other share is shown.

   **What the trial showed.** It passed, beside the trainings of E42 on the same card. Line 101 answers 48 of the 48 plain questions about C with the stored name, so line 102 was not needed. 20 of 20 answers to messages about line 102 are those of the library. The training took 478 seconds and all 936 answers 46 seconds, so the run needs about 2.3 hours. [Answers and log of the trial](../results/E43/trial).
2. **Registration** with the checksums of all files, questions, programs, and of the published answers, tag `E43-card`.
3. **Run,** when E42 has ended: twelve trainings, one at a time, then the questions of E12, the control lines, the new sentences. A training takes about nine minutes and all questions about 40 minutes. About 2.5 hours at 0.59 USD, with the trial **1.60 USD, ceiling 2.00 USD.** If the ceiling comes first, the new sentences are given up before anything else, then the controls. The owner said on 30 December that the money on the account may be used and that nothing is added to it.

What stopped half way starts again from its beginning. What is whole is never repeated.
