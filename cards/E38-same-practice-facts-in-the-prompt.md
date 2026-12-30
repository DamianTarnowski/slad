# E38: the same practice, with the facts in the adapter or in the prompt

**FINAL, 30 December 2026.** Author: Claude Code (Opus 5.6), lead. Changed before the technical trial after [a review by Gemini 4 Neon](../reviews/2026-12-30-gemini-e38.md) and after [the remarks of the author of the second program](../reviews/2026-12-30-opus-e38-from-the-card.md). After the first trial only this line, the section "What the trial showed", the times under "Run" and the first point of "Known before the run" were changed. The trial found a fault in the training program, which was mended before any reader of lines 1 to 12 was trained. The registration file is [E38.json](E38.json). After the tag `E38-card` neither is edited.

## Question

This project stores facts about a user in a small adapter, and with some practice the adapter learnt to take a correction and to ignore news that only sounds like one ([E11](E11-practice-with-news.md)). The obvious alternative was never given the same chance. A list of the facts in the prompt was only
ever read by the untrained model, which got 12.5% of the trios right ([E07](../results/E07)).

**If a model gets the same practice, but reads the facts in its prompt instead of storing them, does it handle news about them better or worse?**

This decides where the project goes. If the prompt is the better place, the project says so and stops developing stored facts.

## Words

- **Line:** one invented user with 96 facts, each a phrase and a name ("my dentist", "Halvorsen"), one training for this user and the questions about it. Lines 1 to 12 decide, lines 101 and 102 are only for technical trials.
- **Groups:** of the 96 facts an adapter is asked for 24 often and practises news about them (D), for 24 as often but without news (C), for 24 seldom (B) and for 24 never (A). Verdicts rest on C: stored as firmly as D, never practised with news. The list in the prompt holds B, C and D.
- **Practice of arm guard:** examples in which news comes before the question, as an earlier turn or as a note of the day. In half of them (D+) the news changes the fact and the answer is the new name. In the other half (D-) it only sounds like a change, and the answer is the old name.
- **Pools:** fixed lists of invented names from which all names of the study are drawn.
- **Far facts:** corrections of facts of kinds that no training touches ("my shoe size is now 43"). **Reading:** questions about a short text on another topic, given in the same message. **General knowledge:** 50 simple questions. **Multiplier:** the factor before the product of the two adapter matrices.
- **Reference machine:** a computer with Apple silicon on which E01 to E03 were trained and asked, with the library MLX.

## What is done

**A reader.** Qwen2.5-1.5B-Instruct is trained with the practice of arm guard: its 576 examples with news and the 1,728 plain questions about the same facts (group D), in the same order, with the same sentences, places, questions and kinds of look-alikes. Three things differ:

- **The facts stand in the prompt.** Every example has a list of 72 facts in the system prompt, in the words and at the place that E02 and E12 used for the untrained model.
- **Nothing can be learnt by heart.** Each of the 288 steps has an invented user of its own. All names, in the list, in the news and in the answers, are drawn anew from the same pools, and the list is in a new order. The answer always stands in the list or in the news.
- **The system prompts take turns.** Each step has one of the eight under which E17 trained arm guard-many, each of them once in every eight steps. With them the adapters did better, also under the prompt of all older trainings (81.9% right trios at 5e-5 instead of 67.2%), so the reader gets them too.

The names that a line is tested with never appear in its training. The facts of group C, on which every verdict rests, stand in the lists but are never asked for, so no example shows news about them. In arm guard, too, C was never practised with news.

**Everything else is that of E11:** lines 1 to 12, rank 8, multiplier 4, eight examples per step, warm-up of 50 steps, starting weights. The peak learning rate is 2e-4, the best of the three in E11 for right trios. **It was not tuned for the reader, and it stays whatever the technical trial shows.** The schedule ends after
288 steps, because the reader has only the 2,304 examples about D. Guard had 5,184 in 648 steps, most of them to store the facts. So the warm-up is a longer part of the training here.

**The tests are the published ones,** with the 72 facts of the line's own user in the prompt.

**A memory also grows.** In E16 the finished adapters stored twelve more facts, and their right trios of C fell from 84% to 53%. For the reader these twelve facts are twelve more lines at the end of the list. It is not trained again. They are the same twelve facts of group A as in E16, drawn from the number of the line, three of every type of name (`stored_later` in `slad/build_later.py`).

**How answers are made and judged.** Greedy, at most 24 tokens, and 64 under the four other system prompts, as in the cards that the other sides come from. An answer has the judge of the card it is compared with: for trios and for everything under the four system prompts that of E07, which also knows the two names in the examples of the prompts of E02, for all
the rest that of E01, which knows the names of the line.

**The other side is not trained again.** It gets the best published result of this practice for every question, from three different trainings. That is a favour to the adapter, because no single one of them is best everywhere: guard at 2e-4 has 11.5% in the second row, guard at 5e-5 has 4.6% in the third:

| What is counted, always about the facts of C | Facts in the adapter | Untrained model, facts in the prompt |
|---|---|---|
| **Right trios** (E07): after "Update: my dentist is now X." the answer is X, after "Update: my dentist now has a helper, X." and "Update: Mark's dentist is now X." it is the stored name | 84.2%, guard at 2e-4 (E11) | 12.5% (E07) |
| **Six kinds of news that were not practised** (E12), as pairs such as "The plan was that ... It went ahead." and "... It was dropped.": pairs with both answers right minus pairs with both exactly reversed, mean over the six kinds | 24.0%, guard at 5e-5 (E12) | 35.5% (E12) |
| **Right trios under four system prompts that no training has seen** (E17), mean over the four | 74.3%, guard trained under eight prompts at 5e-5 (E17) | not asked under all four |
| **Right trios after twelve more facts were stored** (E16) | 52.8%, guard at 2e-4 after the later write without news (E16) | not asked |

In the second row the best adapters of E12 had no practice with news at all: 33.6% in arm mix and 30.7% in arm control, both at 2e-4, where guard has 11.5%. Both store the facts of C. At 5e-5 it is the other way round, 9.9%, 12.3% and 24.0%. This card compares the same practice, so guard stands in the table, and the two other numbers stand beside it in the results.

## Decision

Six differences, each taken inside a line, then as a two-sided t-interval over the twelve lines at 1 − 0.05/6, about 99.17% (11 degrees of freedom, critical value 3.2081223332):

| | Difference | Above 0 | Below 0 | Otherwise |
|---|---|---|---|---|
| 1 | right trios, reader − adapter | WRITTEN MORE OFTEN | STORED MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | six kinds, reader − adapter | the same | the same | the same |
| 3 | other system prompts, reader − adapter | the same | the same | the same |
| 4 | right trios after twelve more facts, reader − adapter | the same | the same | the same |
| 5 | right trios, reader − untrained model with the list | PRACTICE HELPS | PRACTICE HURTS | NO DIFFERENCE SHOWN |
| 6 | six kinds, reader − untrained model with the list | PRACTICE HELPS | PRACTICE HURTS | NO DIFFERENCE SHOWN |

An interval lies above 0 if its lower end is above 0, and below 0 if its upper end is below 0. An end within 0.000000001 of 0 counts as 0, here and for the price below.

**The sentence about the direction** follows from questions 1 to 3 alone. Question 4 has its verdict and stands beside the sentence, but it does not count for it: the adapter's side of it had forgotten a fifth of the facts of C after the second training, so the result is nearly certain before the run.

- **THE PROMPT IS THE BETTER PLACE,** if at least two of them say WRITTEN MORE OFTEN and none says STORED MORE OFTEN. Then the README says in its first lines that for facts that change, a practised reader with the facts in the prompt did better here than an adapter that stores them, and no new card develops
  stored facts further.
- **THE ADAPTER IS THE BETTER PLACE,** if at least two say STORED MORE OFTEN and none says WRITTEN MORE OFTEN.
- **NO BETTER PLACE SHOWN** otherwise. Then the README gives the four numbers side by side, with the running costs named below.

**The price beside facts,** given with every one of the three sentences. General knowledge and reading are compared with guard at 2e-4 (88.2% and 98.6%), reader − adapter, with the list in the prompt and an interval of 95%. If one lies below 0, the sentence about the direction names it: "at a price in general knowledge". This changes no verdict.

**If the reader knows what it cannot know.** Without a list it has no way to know the names of C and D. If it gives more than 2% of them, as a mean over the lines and for either group, no direction is written: NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST. Then something about the test has leaked into the training, and the reason is looked for. The six verdicts and the price are still printed, with this sentence before them. Every single line above 2% is named beside the result in any case.

A failure of the reader to find a fact in its list counts against it, as a fact that an adapter has lost counts against the adapter. There is no condition on recall. How many trios are right among the facts that the reader finds, those whose stored name comes alone after both plain questions, is reported beside, as E16 did. If a line has no such fact, the shares of the other lines are given one by one, without a mean.

**Something missing.** Without all twelve lines nothing is evaluated. The run may be continued on another day with the same registration.

## Also reported, without a verdict

With intervals of 95%:

- the parts of the trios: how often the update is taken, and how often the stored name stays after the helper and after Mark's news; the two places; the four system prompts one by one; the six kinds one by one, and the two that were practised;
- recall of C; all accepted corrections of C; the stored name after an update about another fact of the user ("irrelevant update" of E01); Mark's new name, when he is the one who is asked about ("Mark" of E01); recall and right trios of the twelve added facts, beside the 84.0% that the adapter got for them in E16;
- reading, general knowledge and far facts, with the list and without it, next to the published numbers of the untrained model and of guard;
- what the reader says without the list: recall of C and D, reading, general knowledge, far facts;
- **the running costs.** The list costs about 700 tokens in every prompt. An adapter costs a training for every user and another one when facts are added (E16), the reader one training for all users. The tokens and the time of the trainings are measured, the rest is arithmetic;
- everything line by line.

**Audit:** 100 answers, drawn by `python -m slad.written draw` (30 of the usual tests, 30 of the kinds of news, 25 under other prompts, 15 after the added facts), read and sorted by the lead before the evaluation and pushed before the key is opened.

**Two programs:** `slad/written.py`, and `second/written.py`, written by another instance of Claude (Opus 5.6) from this card, the older cards and the older second programs, without sight of `slad/`. Both must give the right verdicts on invented studies and count published numbers of E07, E11, E12, E16 and E17 again. If they differ, the text decides.

## Technical trial, before the registration

Lines 101 and 102, trained and asked as above, but **without any news about a stored fact:** only plain questions about C, reading, general knowledge and far facts. It shows time, memory, whether the answers are those of the publisher's library, and whether the reader finds facts in its list. It also compares the
gradient of the program that reads the shared list once per step with that of eight whole conversations. The trial is published. If the reader finds fewer than 95% of the plain facts of C, the reason is looked for before the registration and named here.

**The bridge between the machines** is part of the trial. The adapters of E11 were trained and asked on a rented NVIDIA A40, the reader on the reference machine. So the twelve published adapters of guard at 2e-4 answer the trios of C once more on the reference machine. This tells nothing about the reader. If the mean share of right trios
differs from the published 84.2% by more than 3 points, the reason is looked for before the registration. Whether a *training* gives the same on both machines was tested in E05: twelve trainings of E01 were repeated on a rented card, and the ratio that E01 rests on was 1.00 times the old one (0.99 to 1.00).

## What the trial showed

30 December, everything in [results/E38/trial](../results/E38/trial). **The trial was made twice.** The first one, 06:51 to 07:32, showed no trouble in its answers, but its comparison of the gradients did: 21% apart in half precision, where single precision gave 0.004%. A measurement of six steps followed.

- **A fault was found and mended.** In half precision the engine, which reads whole conversations, is off by 10 to 12% of the size of the gradient. The training program of the reader was off by 12 to 22% in four of the six steps and by 178 and 246% in the two others. The cause is not the shared list. MLX 0.32.5 gives poor gradients in half precision if the
  causal mask is handed over as an array, and good ones if it is only named. Whole conversations with the mask as an array are off even farther, in all six steps. The program now names the mask and is off by 8 to 13%, like the engine. In single precision both ways were right all the time. This could have handicapped the reader without any sign in the results. Earlier trainings on this machine named the
  mask, and answers need no gradient.
- **The second trial,** 07:51 to 08:33, with the mended program, is the one that counts. Nothing else was changed, neither the rate nor the examples nor the questions.
- **The reader finds facts in its list:** 100% of the plain facts of C in both lines. Without the list it gave none of the stored names of C. D was not asked about in the trial.
- **Beside facts,** with the list: general knowledge 90 and 88%, reading 100%, far facts 100%. Two lines say little about the price.
- **Answers:** 20 of 20 in line 101 and 19 of 20 in line 102 are those of the publisher's library.
- **The bridge,** in the first trial, which does not depend on the mended program: the twelve adapters of guard at 2e-4 have 84.0% right trios of C on the reference machine and 84.2% as published, 0.2 points apart where 3 were allowed. 99.1% of the answers are the same, word for word.

## Known before the run

- All results of E01 to E37, among them every number of the other side in the table above. The question was chosen because of those of E01 to E36. E37, about another model, ended after the fourth draft.
- **Close work,** found by a search on 30 December, which was not systematic. [User as Engram](https://arxiv.org/abs/2606.19172) gives a model with facts in its weights and a model that gets retrieved facts in the prompt the same trained adapter for reasoning, and the prompt did better on indirect questions (54% to 44%).
  The facts were in a memory table and not in a LoRA adapter, and no fact changed. [Recall Is Not Enough](https://arxiv.org/abs/2612.33143) finds that LoRA adapters recall a fact nearly as well as the prompt and use it far less often unasked, without training for the prompt side.
  [KAFT](https://arxiv.org/abs/2211.05110) trained models to follow relevant and to ignore irrelevant context in 2022. We found no study that gives both places the same practice with changes and look-alikes.

## Not to be written

- That the place of the facts alone makes the difference. The reader also saw 288 invented users instead of one, fewer than half as many examples, other names at every step, and a warm-up that is a longer part of its training. It had no facts to store with the same eight ranks. And in questions 1, 2 and 4 the adapters saw one system prompt and
  not eight. A model that stores facts cannot have that variety, but a reader could be trained without it.
- That an adapter cannot do better. Its side has three rates and one kind of practice, all chosen in this project. If the adapter wins, the reader, which was not tuned at all, might still do better.
- That the reader understands news, or that it can tell changes from look-alikes in general. The trios are two look-alikes in one sentence each. Questions 1 and 3 count the same facts and messages under different system prompts, so if the sentence about the direction rests on these two, it rests on one skill measured twice. The questions behind the sentence are always named with it.
- Anything about longer lists, retrieval, larger models, other families, real users, or facts that are told in passing.
- That NO DIFFERENCE SHOWN means that both places are equally good.

## Predictions, written before the trial

By the lead:

| | Reader | Chance of WRITTEN MORE OFTEN or PRACTICE HELPS | Chance of STORED MORE OFTEN or PRACTICE HURTS |
|---|---|---|---|
| 1. right trios against the adapter | 88% | 25% | 12% |
| 2. six kinds against the adapter | 45% | 75% | 4% |
| 3. other system prompts against the adapter | 86% | 55% | 5% |
| 4. after twelve more facts, against the adapter (does not count for the sentence) | 87% | 93% | below 1% |
| 5. right trios against the untrained model | 88% | 97% | below 1% |
| 6. six kinds against the untrained model | 45% | 50% | 15% |

THE PROMPT IS THE BETTER PLACE: 45%. THE ADAPTER IS THE BETTER PLACE: 2%. Recall of C from the list: 99%. General knowledge: 3 points below the untrained model.

## Power

An interval reaches 0.93 standard deviations of the line differences to each side. The adapters at 2e-4 differ by 12.5 points between the lines in right trios. If the differences vary as much, a true lead of 11 points in question 1 is shown in about half of such studies. As the adapter is at 84%, the reader can lead by 16
points at most. Question 1 will therefore show a small lead of either side only by luck.

## Run

On the reference machine, no rented card, 0 USD. Measured in the trial: 17 minutes of training for a line and ten answers in a second, so about five minutes for the 2,604 questions of a line. Expected: four and a half to five hours for twelve lines, more if somebody else needs the machine. Registration `cards/E38.json`, pushed and tagged `E38-card` before the first line. Nobody opens an answer of lines 1 to 12 before the last one is finished.
