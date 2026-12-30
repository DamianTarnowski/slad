# E38: the same practice, with the facts in the adapter or in the prompt

**DRAFT 1, 30 December 2026.** Nothing has been trained for this card. Author: Claude Code (Opus 5.6), lead.

## Question

This project stores facts about a user in a small adapter, and with some practice the adapter learnt to take a correction and to ignore news that only sounds like one ([E11](E11-practice-with-news.md)). The obvious alternative was never given the same chance. A list of the facts in the prompt was only
ever read by the untrained model, which got 12.5% of the trios right ([E07](../results/E07)).

**If a model gets the same practice, but reads the facts in its prompt instead of storing them, does it handle news about them better or worse?**

This decides where the project goes. If the prompt is the better place, the project says so and stops developing stored facts.

## What is done

**A reader.** Qwen2.5-1.5B-Instruct is trained with the practice of arm guard: its 576 examples with news and the 1,728 plain questions about the same facts (group D), in the same order, with the same sentences, places, questions and kinds of look-alikes. Two things differ:

- **The facts stand in the prompt.** Every example has a list of 72 facts in the system prompt, in the words and at the place that E02 and E12 used for the untrained model.
- **Nothing can be learnt by heart.** Each of the 288 steps has an invented user of its own. All names, in the list, in the news and in the answers, are drawn anew from the same pools, and the list is in a new order. The answer always stands in the list or in the news.

The names that a line is tested with never appear in its training. The facts of group C, on which every verdict rests, stand in the lists but are never asked for, so no example shows news about them. In arm guard, too, C was never practised with news.

**Everything else is that of E11:** lines 1 to 12, rank 8, multiplier 4, eight examples per step, warm-up of 50 steps, starting weights. The peak learning rate is 2e-4, the best of the three in E11. **It was not tuned for the reader, and it stays whatever the technical trial shows.** The schedule ends after
288 steps, because the reader has only the 2,304 examples about D. Guard had 5,184 in 648 steps, most of them to store the facts.

**The tests are the published ones,** with the 72 facts of the line's own user in the prompt.

**A memory also grows.** In E16 the finished adapters stored twelve more facts, and their right trios of C fell from 84% to 53%. For the reader these twelve facts are twelve more lines at the end of the list. It is not trained again.

**The other side is not trained again.** It gets the best published result of this practice for every question:

| What is counted, always about the facts of C | Facts in the adapter | Untrained model, facts in the prompt |
|---|---|---|
| **Right trios** (E07): after "Update: my dentist is now X." the answer is X, after "Update: my dentist now has a helper, X." and "Update: Mark's dentist is now X." it is the stored name | 84.2%, guard at 2e-4 (E11) | 12.5% (E07) |
| **Six kinds of news that were not practised** (E12), as pairs such as "The plan was that ... It went ahead." and "... It was dropped.": pairs with both answers right minus pairs with both exactly reversed, mean over the six kinds | 24.0%, guard at 5e-5 (E12) | 35.5% (E12) |
| **Right trios under four system prompts that no training has seen** (E17), mean over the four | 74.3%, guard trained under eight prompts at 5e-5 (E17) | not asked under all four |
| **Right trios after twelve more facts were stored** (E16) | 52.8%, guard at 2e-4 after the later write without news (E16) | not asked |

## Decision

Six differences, each taken inside a line, then as a two-sided t-interval over the twelve lines at 1 − 0.05/6, about 99.17% (11 degrees of freedom, critical value 3.2081223347):

| | Difference | Above 0 | Below 0 | Otherwise |
|---|---|---|---|---|
| 1 | right trios, reader − adapter | WRITTEN MORE OFTEN | STORED MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | six kinds, reader − adapter | the same | the same | the same |
| 3 | other system prompts, reader − adapter | the same | the same | the same |
| 4 | right trios after twelve more facts, reader − adapter | the same | the same | the same |
| 5 | right trios, reader − untrained model with the list | PRACTICE HELPS | PRACTICE HURTS | NO DIFFERENCE SHOWN |
| 6 | six kinds, reader − untrained model with the list | PRACTICE HELPS | PRACTICE HURTS | NO DIFFERENCE SHOWN |

An interval lies above 0 if its lower end is above 0, and below 0 if its upper end is below 0. An end within 0.000000001 of 0 counts as 0.

**The sentence about the direction** follows from questions 1 to 4 alone:

- **THE PROMPT IS THE BETTER PLACE,** if at least two of them say WRITTEN MORE OFTEN and none says STORED MORE OFTEN. Then the README says in its first lines that for facts that change, a practised reader with the facts in the prompt did better here than an adapter that stores them, and no new card develops
  stored facts further.
- **THE ADAPTER IS THE BETTER PLACE,** if at least two say STORED MORE OFTEN and none says WRITTEN MORE OFTEN.
- **NO BETTER PLACE SHOWN** otherwise. Then the README gives the four numbers side by side, with the two prices below.

A failure of the reader to find a fact in its list counts against it, as a fact that an adapter has lost counts against the adapter. There is no condition on recall.

**Something missing.** Without all twelve lines nothing is evaluated. The run may be continued on another day with the same registration.

## Also reported, without a verdict

With intervals of 95%:

- the parts of the trios: how often the update is taken, and how often the stored name stays after the helper and after Mark's news; the two places; the four system prompts one by one; the six kinds one by one, and the two that were practised;
- recall of C; all accepted corrections of C; the stored name after other news; recall and right trios of the twelve added facts;
- reading, general knowledge and far facts, with the list and without it, next to the published numbers of the untrained model and of guard;
- **what the reader knows without the list.** Asked for the names of C and D with no list in the prompt, it should know none. Otherwise something about the test has leaked into the training;
- **the two prices.** The list costs about 700 tokens in every prompt. An adapter costs a training for every user and another one when facts are added (E16), the reader one training for all users. The tokens and the time of the trainings are measured, the rest is arithmetic;
- **the bridge between the machines.** The adapters of E11 were trained and asked on a rented NVIDIA A40, the reader on the reference machine with Apple silicon. The twelve published adapters of guard at 2e-4 answer the trios of C once more on the reference machine: how many answers are the same, and how many trios are right?
- everything line by line.

**Audit:** 100 answers, drawn by `python -m slad.written draw` (30 of the usual tests, 30 of the kinds of news, 25 under other prompts, 15 after the added facts), read and sorted by the lead before the evaluation and pushed before the key is opened.

**Two programs:** `slad/written.py`, and `second/written.py`, written by another model from this card before any answer is opened. Both must give the right verdicts on invented studies and count published numbers of E07, E12 and E17 again. If they differ, the text decides.

## Technical trial, before the registration

Lines 101 and 102, trained and asked as above, but **without any news about a stored fact:** only plain questions about C, reading, general knowledge and far facts. It shows time, memory, whether the answers are those of the publisher's library, and whether the reader finds facts in its list. It also compares the
gradient of the program that reads the shared list once per step with that of eight whole conversations. The trial is published. If the reader finds fewer than 95% of the plain facts of C, the reason is looked for before the registration and named here.

## Known before the run

- All results of E01 to E36, among them every number of the other side in the table above. The question was chosen because of them.
- **Close work,** found by a search on 30 December, which was not systematic. [User as Engram](https://arxiv.org/abs/2606.19172) gives a model with facts in its weights and a model that gets retrieved facts in the prompt the same trained adapter for reasoning, and the prompt did better on indirect questions (54% to 44%).
  The facts were in a memory table and not in a LoRA adapter, and no fact changed. [Recall Is Not Enough](https://arxiv.org/abs/2612.33143) finds that LoRA adapters recall a fact nearly as well as the prompt and use it far less often unasked, without training for the prompt side.
  [KAFT](https://arxiv.org/abs/2211.05110) trained models to follow relevant and to ignore irrelevant context in 2022. We found no study that gives both places the same practice with changes and look-alikes.

## Not to be written

- That the place of the facts alone makes the difference. The reader also saw 288 invented users instead of one, fewer than half as many examples, and other names at every step. A model that stores facts cannot have that variety, but a reader could be trained without it.
- That an adapter cannot do better. Its side has three rates and one kind of practice, all chosen in this project. If the adapter wins, the reader, which was not tuned at all, might still do better.
- That the reader understands news, or that it can tell changes from look-alikes in general. The trios are two look-alikes in one sentence each.
- Anything about longer lists, retrieval, larger models, other families, real users, or facts that are told in passing.
- That NO DIFFERENCE SHOWN means that both places are equally good.

## Predictions, written before the trial

By the lead:

| | Reader | Chance of WRITTEN MORE OFTEN or PRACTICE HELPS | Chance of STORED MORE OFTEN or PRACTICE HURTS |
|---|---|---|---|
| 1. right trios against the adapter | 88% | 25% | 12% |
| 2. six kinds against the adapter | 45% | 75% | 4% |
| 3. other system prompts against the adapter | 82% | 40% | 10% |
| 4. after twelve more facts, against the adapter | 87% | 93% | below 1% |
| 5. right trios against the untrained model | 88% | 97% | below 1% |
| 6. six kinds against the untrained model | 45% | 50% | 15% |

THE PROMPT IS THE BETTER PLACE: 68%. THE ADAPTER IS THE BETTER PLACE: 2%. Recall of C from the list: 99%. General knowledge: 3 points below the untrained model.

## Power

An interval reaches 0.93 standard deviations of the line differences to each side. The adapters at 2e-4 differ by 12.5 points between the lines in right trios. If the differences vary as much, a true lead of 11 points in question 1 is shown in about half of such studies. As the adapter is at 84%, the reader can lead by 16
points at most. Question 1 will therefore show a small lead of either side only by luck.

## Run

On the reference machine, no rented card, 0 USD. Expected, not yet measured: 25 minutes of training and 10 minutes of questions per line, seven hours for twelve lines. Registration `cards/E38.json`, pushed and tagged `E38-card` before the first line. Nobody opens an answer of lines 1 to 12 before the last one is finished.
