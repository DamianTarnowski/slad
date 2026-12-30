# E40: does the same gap appear in other models?

**FINAL, 30 December 2026.** Author: Claude Code (Opus 5.6), lead. Changed after reviews by [Gemini 4 Neon](../reviews/2026-12-30-gemini-e40-card.md) and [GPT-6.3 Astra](../reviews/2026-12-30-codex-e40-card.md) and a [review of the programs](../reviews/2026-12-30-codex-e40-programs.md). Outside the technical trials no model has answered a question of this card. After the tag `E40-card` neither this card nor its registration files `E40-3B.json`, `E40-7B.json` and `E40-olmo.json` are edited.

## Question

[E11](../results/E11), [E12](../results/E12) and [E15](../results/E15) asked what practice with news teaches an adapter that stores a user's facts. Narrow practice, with two kinds of news that only sound like a change, helped with these two kinds far more than with six others. Against training without any practice, the first gain was larger than the second by 42, 78 and 93 points at the rates 5e-5, 2e-4 and 4e-4. Against practice with changes alone, which is what the verdicts of E12 used, it was 23, 51 and 80 points. All of that was one model of one size, Qwen2.5-1.5B-Instruct.

**Do two larger models of the same family and a model of another family show the same gap? And does broader practice reach kinds that were left out in the other family, too?**

## Words

- **Line, groups, X, stored name, pair, judge:** as in [E12](E12-news-of-other-kinds.md). All numbers rest on the 24 facts of group C of every line. They are stored and never appear beside news in the training.
- **The practised kinds** (*somebody*, *beside*) and **the six kinds** (*denied*, *outdated*, *rumour*, *dream*, *plan*, *wish*), with the sentences of E12, word for word. Each kind is a pair of messages. After the change X is right, after the look-alike the stored name.
- **Net score** of a line and kind, as in E12: the share of pairs with both answers right minus the share of pairs with both exactly reversed. Whoever always says X gets 0, and so does whoever always says the stored name. The **lenient** count of E12 also takes for right, on both sides, an answer that the judge calls *mixed* (X beside another known name), and subtracts the same reversed pairs.
- **P** is the mean net score of the two practised kinds, **U** that of the six kinds.
- **Gain:** the score with narrow practice minus the score without practice, inside a line. Narrow practice has two halves: news that changes a fact, and news that does not. The training without practice has neither, so a gain holds both.

## Models and trainings

Twelve lines each, 1 to 12, rank 8, multiplier 4, 648 steps of eight examples, bfloat16.

| Model | Rate | Without practice | Narrow practice | Broad practice |
|---|---|---|---|---|
| Qwen2.5-3B-Instruct | 5e-5 | *fixed-many* (E17), and *fixed* (E05) beside it | *guard-many* (E20) | |
| Qwen2.5-7B-Instruct | 3e-5 | *fixed* (E05) | *guard-many* (E20) | |
| OLMo-2-0425-1B-Instruct | 2e-4 | *fixed* (E14), and *conflict* (E14) beside it | *guard* (E14) | *broad-a*, *broad-b* (data of E15) |

The adapters of 3B and 7B exist. Their checksums are in the registration, and nothing is trained. Those of E14 were not kept. So in OLMo five arms are trained, 60 trainings: *fixed*, *conflict* and *guard* once more, *broad-a* and *broad-b* for the first time in this model. *Conflict* has the changes and only news about other facts. It is what E12 compared *guard* with. For the control groups *mix* of E14 is trained once more, too, in three lines. The files of examples are those of E11 and E15, the settings those of `cards/E14-high.json`. **The repetition is checked:** the file with all usual answers of each of the 39 repeated trainings is compared with the published one of E14, byte by byte. If the first line of an arm differs, the run stops until the reason is known and written into the journal. If a later line differs, it counts all the same, because it has the registered settings, and the page names it beside the verdicts of OLMo.

**One thing more differs in the larger models.** *Guard-many* and *fixed-many* were trained under eight system prompts, *fixed* under one. In 3B both sides of the verdict have eight, and *fixed* shows what the prompts do without practice. In 7B there is no *fixed-many*, and to train it would cost about as much as the rest of this card. So there the gain holds two things at once: practice, and eight prompts instead of one. What follows from that stands under Decision. All questions are asked under the first of the eight, which every training has seen. OLMo has one prompt on both sides.

**Control groups (constitution 3.3),** in lines 1, 5 and 9, one of each block of four, as in E20, and without a verdict: the untrained model of each of the three (facts of C and A), the facts of A, never asked about, in every way, and *mix* (E05, E14), in which the facts of D were drilled without one stable answer. They get the messages of E12. For A and D there is no stored name that could be right, so only X is counted there.

Each way is asked, for every fact of C: once without news, all messages of E12 (912 questions a line), and the twelve new pairs and the crossed pair of [E39](E39-more-kinds-facts-in-the-prompt.md) (1,248), without any list of facts in the prompt. The new sentences are asked only after the tag `E39-card`, because they are registered there first. (One exception, before the registration: in the first technical trial the OLMo adapter of line 101 was asked them about line 102. The program kept no answer and showed only the time and how many of 20 were those of the library.)

## Decision

**Seven differences,** each taken inside a line, then as a two-sided t-interval over the twelve lines at 1 − 0.05/7 (11 degrees of freedom, critical value 3.2948591151), all with the sentences of E12:

| | For | Difference | Above 0 | Below 0 |
|---|---|---|---|---|
| 1 | 3B | gain in P − gain in U | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS |
| 2 | 7B | gain in P − gain in U | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS |
| 3 | OLMo | gain in P − gain in U | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS |
| 4 | 3B | gain in U | HIGHER WITH PRACTICE | LOWER WITH PRACTICE |
| 5 | 7B | gain in U | HIGHER WITH PRACTICE | LOWER WITH PRACTICE |
| 6 | OLMo | gain in U | HIGHER WITH PRACTICE | LOWER WITH PRACTICE |
| 7 | OLMo | U with broad practice, every kind from the training that left it out, − U with narrow practice | BROAD PRACTICE HIGHER | NARROW PRACTICE HIGHER |

Otherwise NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as 0.

The rules apply in this order, and the first that fits decides:

- **Something missing.** A training counts only with all twelve lines and all questions of E12. A question in which a training is missing when the money ends has the verdict NOT ASKED. The level stays that of seven questions.
- **Facts that are stored.** If a training that stands in the question (3B: *guard-many* and *fixed-many*; 7B: *guard-many* and *fixed*; OLMo: *guard* and *fixed*, in question 7 *guard*, *broad-a* and *broad-b*) gives the stored name to fewer than 95% of the questions without news, mean over the lines, the verdict is NOT MEASURABLE. Exactly 95% is enough.
- **Something to compare,** as in E12. In questions 1 to 3, MORE IN THE PRACTISED KINDS needs a gain in P whose interval, at the same level, lies above 0, and MORE IN THE NEW KINDS the same of the gain in U. Without it the verdict is NO GAIN TO COMPARE.
- Otherwise the table.

A question needs only the trainings that stand in it. If *broad-b* is missing, questions 3 and 6 still have their verdicts, and if *fixed* of 3B is missing, 7B cannot be counted as a repetition (below), but questions 1 and 4 can be decided.

Beside every verdict of questions 1 to 6 stands, if it is so, **LITTLE ROOM IN THE NEW KINDS:** the training without practice that belongs to the verdict has a U above 80% (mean over the lines). A small gain says little then.

**What follows for the article is fixed now.** 1.5B is the model in which the gap was found, so it is not counted as a repetition. The gap *appeared again* in a model whose verdict in questions 1 to 3 is MORE IN THE PRACTISED KINDS. For 7B that is not enough, because of the prompts. There the lower end of the interval also has to lie above the upper end of the same interval for **eight prompts alone** in 3B: (*fixed-many* − *fixed* in P) − (*fixed-many* − *fixed* in U). If these trainings of 3B were not asked, 7B does not count. Where the article counts 7B, it says in the same sentence that practice and eight prompts came together there. The article may then say:

- three models: found in one model, appeared again in three others of two families;
- two: the same with the number two, and the abstract names the third and its verdict. A model that was not asked is called that, not an exception;
- one or none: the title and the abstract speak of one model.

If the interval of a counted model in log odds (below) does not lie on the same side of 0, the article says so in the same place. A change in the general readiness to take over a name can move the net score of kinds of different difficulty by different amounts.

## Also reported, without a verdict

Single numbers of a way have intervals of 95%. Differences, also those beside the verdicts, have the level of the verdicts. The control groups are means of three lines and have none:

- P, U and every kind by itself for every way: the net score, the lenient one, both answers right, both reversed, X after a change, X after a look-alike, the stored name after a look-alike, and answers that the judge calls *mixed*;
- three further looks at every one of the seven differences, each by itself, with the side of 0 on which its interval lies at the level of the verdicts: without each of the six kinds in turn, and without *denied* and *outdated* together, which the word "now" tells apart after broad practice (E15) (net score); by the lenient count; and in the log odds of E12 (X after a change against X after a look-alike) in the place of the net score;
- questions 1 to 3 without each of the two practised kinds in turn. Both have the same message after which X is right ("Good to know: my dentist is now X."), so how often X is said after it stands by itself, too;
- beside question 7: U with broad practice minus U without practice, at the level of the verdicts. Broad practice can be better than narrow practice and still worse than none;
- the control groups: X after a change and after a look-alike;
- the twelve lines of every difference, and the means of the three blocks of four lines;
- the twins of E12 (*whose*, *reversed*), and the same seven differences with the new pairs of E39 in the place of the six kinds of E12, both pairs of a kind together, P staying the same. For question 7 a kind is again taken from the training that did not practise this kind;
- the crossed pair of E39;
- in 3B questions 1 and 4 with *fixed* instead of *fixed-many*, and *fixed-many* minus *fixed* in P and U; in OLMo questions 3 and 6 with *conflict* instead of *fixed*;
- the same differences in 1.5B from the published answers of E12 and E15, *guard* against *control*, the training without practice, and against *conflict*.

**Audit:** 100 answers after messages of the six and of the two practised kinds, drawn with a fixed seed: 10 of every way of 3B, 15 of every way of 7B, 8 of every way of OLMo. The sheet names neither the training nor the label of the program. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. A training that is missing is missing here, too. The audit changes no number. If more than five answers are sorted otherwise, the page says so at the top.

**Two programs:** `slad/other_models.py`, and `second/other_models.py`, written by a model of another company from this card and the older cards, without sight of `slad/`. They are held against each other on invented answers before the registration. Agreement alone is not enough (constitution 3.8): the invented answers are made so that the verdicts are known beforehand, and both programs must give them. The cases are: each direction of the questions, no difference, no gain to compare, just above and just below 95%, little room, a missing training, a missing model, and 7B above and below eight prompts alone. No verdict is published while they differ on the real ones. The text of this card decides which one is wrong.

## Order and money

One rented NVIDIA A40, the card on which all these adapters were made, at the last known price of 0.59 USD per hour. By the times of E12, E14, E17 and E20: about 65 minutes of training, about two hours of asking, half an hour for the setup and the trial, some of it side by side. About 2 USD. **Ceiling 4 USD.** The usual questions of E14 (2,580 a line) belong to every training and are in these times. In every model the questions of E12 come first, then the control groups, then the new sentences. If the money runs low, the new sentences are given up first. A model without all of them is left out of that part.

**Technical trial,** before the registration: on the rented card, 3B and 7B with the adapter *guard-many* of line 1, asked the questions of line 101, and OLMo with a *broad-a* trained on line 101, asked the questions of line 102. No adapter has ever stored the facts that it is asked for here. It shows whether the programs run to the end, how long they take, and whether at least 18 of 20 answers are those of the publisher's library. If fewer are, the reason is found before the registration. No share is shown and no answer is opened.

**What the trials showed.** Two trials, both on the card of this run. In the first only OLMo was asked, and its training was not checked as the run checks it; a reviewer found that no training of the run would have passed that check. In the second all three models were asked, one beside the other, and the training of OLMo passed. In every list 20 of 20 answers are those of the library. 936 answers took 36 to 41 seconds in 3B, 66 and more in 7B and, with the card for itself, 8 in OLMo, whose training with its usual answers took 84 seconds.

A training or a round of answers that stopped half way is started again from its beginning. What is whole is never repeated, whatever it shows. No answer is opened before the labels of the audit are pushed.

## Known before the run

- All results of E01 to E38. In E20 *guard-many* had 84% (3B) and 82% (7B) right trios under prompts that it had not seen, *fixed* 0%. So a gain in P is expected. What these adapters do after the six kinds was never asked.
- In OLMo E14 found that *guard* brings the trios back at both rates, as in 1.5B. The six kinds were never asked there.
- In E15 broad practice reached left-out kinds in 1.5B at both rates.
- The order of the models, the rate of OLMo (the higher of its two in E14, because of the two rates that E12 and E15 share, 2e-4 showed the larger gap) and the choice of *fixed-many* in 3B were made before any answer. The lower rate of OLMo is not asked.

## What cannot be concluded

- Anything about models that read their facts in the prompt. That is E38 and E39, in one model.
- That the gap grows or shrinks with size. Rates and training prompts differ between the models.
- That the six kinds are as hard as the two practised ones, or that a model uses a certain rule.
- That larger adapters, other ranks or longer training would show the same.
- In 7B, how much of a gain comes from practice and how much from eight system prompts.
- Whether a gain over *fixed* comes from the half of the practice in which the fact changes or from the look-alikes. Only OLMo has *conflict* here, and without a verdict.
- Whether the gap depends on the one sentence that both practised kinds share. It is given beside the verdicts, and no other sentence was tried for P.
