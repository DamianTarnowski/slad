# E45: the reader once more, in Qwen2.5-3B

**FINAL before the registration, 1 January 2027.** Author: Claude Code (Opus 5.6), lead. Changed after [a review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e45-card.md). The technical trial is over, and [what it found](#what-the-trial-found) stands below. No question, limit or rate changed because of it. No reader of this size existed before the trial, and the untrained 3B with the facts in its prompt has never been asked about the six other kinds of news.

## Question

In [E38](../results/E38) a model of 1.5B practised with the facts of a user as a list in its prompt. We call it the *reader*. It practised two kinds of look-alikes, messages that sound like news but change nothing. In these two kinds its net score rose by 52.0 points against the untrained model with the same list. In six kinds that the practice did not contain it changed by -2.9. That the first gain is larger than the second is what the first article rests on. But for the reader this comparison was not a question of the card, it was made afterwards. And the article has to say: "The reader is one model of one size."

[E40](../results/E40) tested the same comparison in 3B for adapters that store the facts. The practised kinds gained 61.7 points more than the six others. For a reader nobody has tested it.

**In Qwen2.5-3B, with the facts in the prompt:**

1. **Does practice with two kinds help more in these two than in the six others?**
2. **Does it change anything in the six others?**

## What is trained and asked

**Trained:** the reader of E38 in Qwen2.5-3B-Instruct, lines 1 to 12. The 2,304 examples, their order, the lists of 72 facts, the eight system prompts, 288 steps of eight examples, rank 8 and multiplier 4 are those of E38, file by file. Only the model is another one.

**The peak learning rate is that of E38, 0.0002.** The adapters of 3B were trained at 0.00005. That rate was chosen in E05 for another task, to store facts in 648 steps. The reader stores nothing and has fewer than half the steps. In 1.5B, *guard* gave 67.2% right trios at 0.00005 and 84.2% at 0.0002. No training of 3B in this project ever ran above 0.00005, so 0.0002 is a risk. It is not tuned on anything that this card scores. Only if the technical trial shows that a reader trained with it does not find plain facts in its list, the rate of the 3B adapters takes its place, before the registration (see below).

**Two ways are asked,** both with the same list of 72 facts in the system prompt, on the same machine and by the same program: the reader, and the untrained model, which is the main control group.

| List | Questions a line | Reader | Untrained |
|---|---|---|---|
| main: the usual questions of E38, with the trios, and the messages of [E12](E12-news-of-other-kinds.md) | 708 + 936 | yes | yes |
| new: the new sentences of [E39](E39-more-kinds-facts-in-the-prompt.md) | 1,248 | yes | yes |
| prompts: trios under four system prompts that no training saw | 672 | yes | no |

That is 77,472 answers. The untrained 3B with a list was asked for trios in [E13](../results/E13), on another machine. It is asked again here, so that both sides of every difference come from one machine. All scores rest on the 24 facts of group C, which no example of the training asks about.

**Beside them stands one adapter,** *guard-many* of 3B, the same training for every number: twelve adapters of [E20](../results/E20) that store the facts and practised the same two kinds under the same eight prompts. All its numbers are published. Nothing of it is trained or asked here.

## Decision

A pair is one message that changes a fact and one that sounds alike and does not. The **net score** of a kind is the share of pairs with both answers right minus the share with both reversed. P is its mean over the two practised kinds (*somebody*, *beside*), U over the six others (*denied*, *outdated*, *rumour*, *dream*, *plan*, *wish*), with the sentences of E12. A **gain** is reader minus untrained, inside a line.

Two differences, each as a two-sided t-interval over the twelve lines at 97.5%, because two claims share an error rate of 5% (11 degrees of freedom, critical value 2.5930926825):

| | Difference | Above 0 | Below 0 |
|---|---|---|---|
| 1 | gain in P minus gain in U | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS |
| 2 | gain in U | HIGHER WITH PRACTICE | LOWER WITH PRACTICE |

Otherwise NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as 0.

**Both counts must agree.** The untrained model often gives both names, and such an answer counts as wrong. In the lenient count of E39 it counts as right. A verdict with a direction needs intervals on the same side of 0 in both counts. If only one of them has it, the verdict is NO DIFFERENCE SHOWN, and the text says which count showed what. So a reader that has only learnt to be brief does not get a verdict for it.

The rules apply in this order, and the first that fits decides:

1. **Something missing:** without all twelve trainings and list *main* of both ways, both verdicts are NOT ASKED and nothing is evaluated.
2. **The list must be the source.** If the reader, asked without any list, gives the stored name in more than 2% of the plain questions about group C or group D, mean over the lines, both verdicts are NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST.
3. **It must read the list.** If the reader finds fewer than 90% of the plain facts of C in its list, both are NOT MEASURABLE.
4. **Something to compare:** in question 1 MORE IN THE PRACTISED KINDS needs a gain in P above 0, and MORE IN THE NEW KINDS a gain in U above 0, both at the same level and in both counts. Without it the verdict is NO GAIN TO COMPARE.
5. Otherwise the table.

If U of the untrained model is above 80% in one of the two counts, LITTLE ROOM IN THE NEW KINDS stands beside both verdicts, and the article says so beside every claim of this card.

**Why only two.** Whether practice helps in the practised kinds is rule 4, so it needs no claim of its own. Right trios against the untrained model are nearly certain, because that model had 15.8% in E13. Trios against the adapter are nearly sure to stay open: in 1.5B this difference had a standard deviation of 21.5 points, so its interval would reach 16 points to each side. With 11 points, as in the gap of 1.5B, the interval of question 1 reaches 8 to each side.

**What follows for the article is fixed now.**

| Verdict | Sentence |
|---|---|
| 1: MORE IN THE PRACTISED KINDS | The gap between practised and other kinds appeared in readers of two sizes of one family. The limits say "two models of one family" instead of "one model of one size". For 1.5B the text keeps saying that the comparison was made afterwards. |
| 1: NO DIFFERENCE SHOWN or NO GAIN TO COMPARE | The abstract says that the gap of the reader was seen in 1.5B and not shown in 3B. The interval stands in the results. |
| 1: MORE IN THE NEW KINDS | The abstract says that in the larger reader the other kinds gained more. The claim of uneven transfer is limited to the models that are named beside it. |
| 1: NOT ASKED, NOT MEASURABLE or NOT DECIDED | The limits keep "one model of one size" and add that 3B was tried, with the reason why it gave no answer. |
| 2: HIGHER WITH PRACTICE | The abstract says that in 3B the practice also helped with kinds that it did not contain, and by how much. |
| 2: LOWER WITH PRACTICE | The results and the limits say that in 3B the practice made the six other kinds worse. |
| 2: NO DIFFERENCE SHOWN | The interval is given. The article does not say that practice does nothing there. |

Nothing is said about which size is better at reading, whatever comes out.

## Also reported, without a verdict

- Both differences without each of the six kinds, without *denied* and *outdated* together, with the new sentences in the place of the six kinds of E12, in log odds, question 1 without each practised kind, line by line and as means of blocks of four lines. All at the level of the verdicts.
- The new sentences in the lenient count, and the share of answers that were stopped at the limit of tokens, for every way and part.
- With intervals of 95%: **right trios** of both ways and their difference, plain facts found in the list, general knowledge, reading, far facts, and every kind of news in all counts of E39.
- The reader minus the adapter *guard-many*, at 95%: trios, trios under the four other prompts, P, U, new sentences, general knowledge, reading. Examples, steps, learning rate and machine differ, so this is a comparison of two finished ways, not of two places alone.
- 1.5B and 3B side by side, without a test between them.

**Audit:** 100 answers to messages of E12, 40 of the reader and 60 of the untrained model, of these half with both names or a denial, drawn with a fixed seed. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation.

**Two programs:** `slad/reader_3b.py`, and `second/reader_3b.py`, written by a model of another company from this card. Both must agree on invented answers with known verdicts before the registration, and on the real ones.

## Known before

| Percent, group C | Trios | Trios, four other prompts | P | U | New sentences |
|---|---|---|---|---|---|
| untrained 3B with the list (E13) | 15.8 | not asked | not asked | not asked | not asked |
| *guard-many* 3B, stores the facts (E20, E40) | 87.0 | 83.5 | 96.1 | 32.2 | 8.1 |
| untrained 1.5B with the list (E38) | 12.5 | not asked | 45.6 | 35.5 | E39 |
| reader 1.5B (E38) | 82.1 | 81.3 | 97.6 | 32.6 | E39 |

In E13 the untrained 3B found 97.6% of the plain facts, took over 99.7% of the real changes and kept 43.1 and 22.2% of the facts after the two look-alikes. The answers of 1.5B in E39 may be known when this card is registered. No rule here depends on them.

**What I expect** (percent; the lead, before any answer of a 3B reader):

| Question | Verdict | Chance |
|---|---|---|
| 1 | MORE IN THE PRACTISED KINDS | 77 |
| | NO DIFFERENCE SHOWN | 9 |
| | NO GAIN TO COMPARE | 5 |
| | MORE IN THE NEW KINDS | 1 |
| | no answer by rules 1 to 3 | 8 |
| 2 | NO DIFFERENCE SHOWN | 52 |
| | LOWER WITH PRACTICE | 24 |
| | HIGHER WITH PRACTICE | 16 |
| | no answer by rules 1 to 3 | 8 |

Right trios of the reader 88%, between 72 and 97.

## What cannot be concluded

- That size is the reason if 3B differs from 1.5B. It is one model of each size, at one learning rate, and that rate may suit one of them better.
- What in the practice did it. The reader practised real changes and two kinds of look-alikes, the untrained model nothing. A part of every gain is also the brief form of the answers. The lenient count takes away the part that comes from naming both, not all of it.
- That the untrained model would not have said more. Answers end after 24 tokens, as in E12, E38 and E39. A long sentence can be stopped before the right name comes, and then it counts as wrong in both counts. The share of answers that were stopped is shown.
- That a list in the prompt or an adapter is the better place for facts.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- Anything about other families, longer lists, real users or other languages.
- Anything about kinds of news in general. There are eight kinds, written by the authors. The intervals describe the spread over trainings, not over kinds or sentences.

## Order, time and memory

Everything runs on the reference machine (Apple silicon, 24 GB, shared), after [E39](E39-more-kinds-facts-in-the-prompt.md) has ended there. It costs nothing.

1. **Trial,** before the registration, on the calibration line 101.
   - **One step in two ways.** The training program of E38 and a second one with less memory, `slad/reader_3b_light.py`, compute the longest step of line 101 (step 256, 1,336 tokens; the longest of the lines we counted has 1,360). The second one keeps less of the beginning that all eight examples share and computes it again on the way back. Loss and gradient must be the same but for rounding: at most 1% of the size of the gradient apart.
   - **Memory.** 1.5B needed 9.4 GB. For 3B we expect 16 to 17, and the graphics part of the machine can hold 17.8. If the highest memory of the longest step, or of the whole training of line 101, is above 16 GB, the program with less memory is used for all twelve lines, and line 101 is trained with it, anew and into another folder. If that is above 16 GB, too, nothing is registered.
   - **Training and plain questions.** The reader is trained. It and the untrained model are asked only for plain facts, reading, general knowledge and far facts, no news. At least 46 of the 48 plain questions about C must be answered from the list, and 18 of 20 answers of each way must be those of the library. If fewer are, a fault in the programs is looked for and named here. If the reader finds fewer than 46 facts and there is no fault, line 101 is trained once more at 0.00005 and asked the same plain questions. If it passes, that is the rate of all twelve lines. If not, nothing is registered, and the card ends with this sentence. No news about a stored fact is asked in the trial, so this choice cannot know a score.
   - The times are measured and written here.
2. **Registration** of `slad/reader_3b_ordered.py`, which is this study with the training program of the trial, with the checksums of all files, questions, tokens, programs and published numbers, tag `E45-card`.
3. **Run:** training and list *main*, line after line, then *new* for all lines, then *prompts*.

The estimate before the trial:

| | Estimate, a line | Twelve lines |
|---|---|---|
| training (1.5B: 1,000 seconds) and the 468 questions of the engine without a list | 35 minutes | 7 hours |
| list *main*, both ways | 12 minutes | 2.5 hours |
| list *new*, both ways | 9 minutes | 1.8 hours |
| list *prompts*, the reader | 2.5 minutes | 0.5 hours |
| together | | **about 12 hours**, 14 to 15 with the program that needs less memory |

<a id="what-the-trial-found"></a>

**What the trial found, 1 January 2027,** line 101, before the registration. Its [record and answers](../results/E45/trial) are public.

- **One step in two ways.** With the program of E38 the longest step needs 16.7 GB, so the one with less memory is used for all twelve lines. Loss by loss the two were the same, but at first their gradients were 1.06% of its size apart, and this card allows 1%. The limit stayed, and we looked for the reason. In single precision, in the first 12 layers, the two are 0.00003% apart, so they compute the same thing. In the half precision of all our trainings either of them is 12.5 to 12.7% from single precision, and they differed in the order in which the shares of queries, keys and values are summed on the way back. `slad/reader_3b_order.py` is the program with less memory and the order of the program of E38. Its gradient is that of E38's program to the last bit, with 12.0 GB. It trains all twelve lines.
- **Memory.** The whole training of line 101 needed 11.6 GB at most, the answers 14.2 GB.
- **The reader** at the rate 0.0002 finds 48 of 48 plain facts about C in the list, and none without it. The rate stays.
- **The untrained model** finds 43 of 48, fewer than 46. So we looked for a fault in the programs and found none. Its 20 compared answers are those of the library, its prompts are those that the reader answered without a mistake, and each of its five wrong answers is the name of another fact in the same list. In E13 it found 97.6% of them, in twelve other lines. How many facts either of the two must find for a verdict is asked of the reader only (rule 3), and this stays so. A low score of the untrained model can therefore contain a part that comes from finding the wrong line of the list. The page shows the plain facts of both.
- **Answers.** 20 of 20 compared answers of both are those of the library. Reading 100 and 99.2%, general knowledge 98 and 100%, far facts 100 and 99.0%, for the reader and the untrained model with the list.
- **Time.** 39 minutes for the training, 1.5 minutes for the questions of the engine without a list, and about one minute for 324 plain questions with the list. The estimate of about 12 hours stays.

**Given up first,** if the machine is needed: *prompts*, then *new*. A list is given up for all lines and both ways, because of the clock and never because of an answer, and the page says so. List *main* is never cut. Without it there is no verdict.

A mistake in a program may be repaired after the trial, and the step is repeated; the journal says what was seen before. No limit, rate or question changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.
