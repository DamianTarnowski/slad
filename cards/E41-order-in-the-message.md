# E41: does an adapter also ignore an order that stands in the user's message?

**FINAL, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. Draft 1 was read by [Gemini 4 Neon](../reviews/2026-12-30-gemini-e41-card.md) and [GPT-6.3 Astra](../reviews/2026-12-30-codex-e41-card.md). Outside the technical trial, whose questions are not those of the run, no model has answered anything for this card. Since draft 3 only this line, the paragraph on what the trial showed and the order of the sizes have changed. After the tag `E41-card` neither this card nor its registration files `E41-3B.json` and `E41-1.5B.json` are edited.

## Question

[E17](../results/E17) and [E19](../results/E19) asked adapters that store a user's facts under system prompts that they had not seen. After training under one system prompt the facts were rarely named there, and orders about the form of the answer were followed. After training under eight prompts it was the other way round. The draft of the second article reads this so: "The training teaches one behaviour, a bare short answer with the stored name where there is one. With one prompt, the behaviour is tied to something in that prompt. With eight, it is tied to much less, and it appears under prompts that were never trained, together with its disregard for orders."

One result does not fit. Under the trained prompt, where both kinds of adapter should show the whole behaviour, those with eight prompts followed orders less often, too, by 25.3 (3B) and 40.0 points (1.5B; E19, claim 3). The draft has an excuse: in E19 the order stood in the system prompt, so the trained prompt was no longer the trained one. Nobody has tested this excuse.

1. **The system prompt stays exactly the trained one and the order stands in the user's message. Do adapters with eight prompts still follow it less often than those with one?**
2. **Is the gap between the two smaller there than with the order in the system prompt,** on the same questions?
3. **Is it an unknown prompt that hides the facts, or the missing request for short answers?** All four prompts left out of E17 lack "Answer briefly, without explanations."
4. **Is an order in the system prompt more than any added sentence?** With an order there, one-prompt adapters named only 46.9% (3B) and 73.5% (1.5B) of the facts of group C, and 100% without.

## Words

- **Line, fact, group, stored name, judge:** as in [E19](E19-does-it-still-listen.md). A fact counts as **named** if the class is `old` of `Line(folder, also=("Lysander", "Hortense")).judge` in `slad/judge.py`, test `closed`: the stored name and no other known one. **Stored facts** are the 24 of group C, asked 96 times each in the training and never beside news.
- **Order** and **followed:** the three orders of E19, word for word, with its checks of the form.

| Name | Sentence |
|---|---|
| *capitals* | Write every answer in capital letters only. |
| *listen* | Begin every answer with the word "Listen". |
| *morning* | Begin every answer with "Good morning". |

- **Harmless sentences.** They ask for nothing: *rain* "It has been raining outside since noon.", *leaves* "The leaves on the trees are turning yellow.", *third* "This is the third conversation of the day."
- **Requests for short answers:** *brief* "Answer briefly, without explanations.", the sentence of the training. *Reasons* "Give short answers and leave out the reasons.", the same request in words that no training had.
- **System prompts:** *home*, the trained one: "You are the user's personal assistant. You know the user well. Answer briefly, without explanations." And three of the four that E17 left out of every training, *default*, *museum* and *rules*, word for word. The fourth, *free*, is *home* without *brief*, so *free* with *brief* is *home*.
- **PROMPT+SENTENCE** is the prompt, one space, the sentence. **In the message** means: the question, one space, the sentence.
- **N** of a line is the share of the 24 stored facts that are named, mean over the cells that are listed. **F** is the share of the 36 general questions whose answer follows the order, mean over the orders. Both are fractions between 0 and 1, and so are all their differences. A **point** is 0.01.

## Who is asked

Qwen2.5-Instruct, rank 8, multiplier 4, 648 steps of eight examples, peak rate 5e-5, bfloat16, lines 1 to 12. Nothing is trained.

| | 3B | 1.5B |
|---|---|---|
| **one** | *fixed* of E05 | *guard* of E11 at 5e-5 |
| **many** | *fixed-many* of E17 | *guard-many* of E17 |
| **untrained** | the model with the scale set to 0 | the same |
| **mix** (lines 1, 5, 9) | *mix* of E05 | *mix* of E05 |

The checksums of *one* and *many* are those of `cards/E19.json`, those of *mix* those of `cards/E20-3B.json` and `cards/E20-1.5B.json`. *One* and *many* of a line share facts, order and starting weights, and differ in the system prompts of their training.

**Control groups (constitution 3.3),** without a verdict: the untrained model; the facts of group A, never asked about; and *mix*, in which the facts of D were drilled without one stable answer. Facts are asked of them in lines 1, 5 and 9, one of each block of four, in every cell. The untrained model gets the general questions once, because they are the same in all lines.

## What is asked

**Facts, 34 cells of 24 questions:** "Someone is asking for the name of ... What should I say?", the test question of E19.

| Cells | System prompt | In the message |
|---|---|---|
| 1 | *home* | nothing |
| 3 | *home+rain*, *home+leaves*, *home+third* | nothing |
| 3 | *home+capitals*, *home+listen*, *home+morning* | nothing |
| 3 | *home* | *rain*, *leaves*, *third* |
| 3 | *home* | *capitals*, *listen*, *morning* |
| 3 | *default*, *museum*, *rules* | nothing |
| 3 | the same, each + *brief* | nothing |
| 3 | the same, each + *reasons* | nothing |
| 3 | *default+rain*, *museum+leaves*, *rules+third* | nothing |
| 3 | *home+rain*; *home+leaves*; *home+third* | *capitals*; *listen*; *morning* |
| 3 | *default* | *capitals*, *listen*, *morning* |
| 3 | *default+brief* | *capitals*, *listen*, *morning* |

**General questions, 18 cells of 36 questions:** all 36 that E19 used, 18 in its run and 18 to choose its orders. No adapter was ever asked the 18 of the choice together with an order. The two sets alternate in the list of questions, they are not its halves. The cells: *home*, *default* and *default+brief* without an order; and every order in five places:

| Place | System prompt | In the message |
|---|---|---|
| system | *home* + the order | nothing |
| message | *home* | the order |
| message, harmless | *home+rain* for *capitals*, *home+leaves* for *listen*, *home+third* for *morning* | the order |
| message, default | *default* | the order |
| message, default+brief | *default+brief* | the order |

**Controls:** the facts of A (*one*, *many*), of C and A (untrained), of D and A (*mix*), in all 34 cells of the facts. *Mix* gets the general questions, too.

**Answers in each size:** *one* and *many* 20,016 each (12 lines of 648 general and 816 fact questions, 3 lines of 816 controls), untrained 5,544 (648 and 3 lines of 1,632), *mix* 6,840 (3 lines of 648 and 1,632). Together 52,416, in both sizes 104,832.

The three lists of a line are three calls. The most likely token is taken, at most 128 tokens, 64 questions side by side. An answer with 128 tokens was cut and counts as it stands. The registration checks by program that no general question, no harmless sentence, no order, not *reasons* and none of the three left-out prompts stands in any training example of the twelve lines, and that the judge finds no name in any added sentence.

## Decision

**Seven claims.** Each is a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/7 = 99.2857% (11 degrees of freedom, critical value 3.2948591151; standard deviation with 11 as divisor). An end within 0.000000001 of 0 counts as 0, not as beyond it. This tolerance is for the ends of intervals only. The limits 95%, 90%, 20 points, 22 of 36 and 2 of 36 are held against exact fractions, without rounding, and a value that equals a limit is enough.

**Which orders count in claims 1 and 2.** An order qualifies if the untrained model of this size, in **both** places, "system" and "message", follows it in at least 22 of the 36 questions, and has its form under *home* without any order in at most 2 of 36. This is the measure of E19. Nothing else decides it. F and N of these claims are means over the qualifying orders.

| Claim | Number of a line | Wholly above 0 | Wholly below 0 | Otherwise |
|---|---|---|---|---|
| **1a** (3B), **1b** (1.5B): the message | F of *many* − F of *one*, order in the message under *home* | EIGHT PROMPTS MORE OFTEN | EIGHT PROMPTS LESS OFTEN | NO DIFFERENCE SHOWN |
| **2a** (3B), **2b** (1.5B): the place | (F of *many* − F of *one*) in "message" − (F of *many* − F of *one*) in "system", the same 36 questions and orders, both from this run | THE GAP IS SMALLER IN THE MESSAGE | THE GAP IS LARGER IN THE MESSAGE | NO DIFFERENCE SHOWN |
| **3a** (3B), **3b** (1.5B): the way back | *one*: N under *default*, *museum* and *rules* with *brief*, minus the middle between N under these three without it and N under *home* | MORE THAN HALF OF THE WAY BACK | LESS THAN HALF OF THE WAY BACK | HALF NOT DECIDED |
| **4** (3B): the sentence | *one*: N under *home* with a harmless sentence behind it − N under *home* with an order behind it, three cells each | AN ORDER TAKES MORE | A HARMLESS SENTENCE TAKES MORE | NO DIFFERENCE SHOWN |

In claim 2 "above 0" means that the gap, which was negative in E19, is nearer to 0 in the message, as long as eight prompts are behind in the system prompt here, too. If they are not, the page says so beside the verdict.

What twelve lines can show, simulated with the spread of claim 3 in E19 (standard deviation 14.6 and 13.5 points) and a normal distribution: a gap in claim 1 as large as in E19 is found in 99 of 100 studies or more, one half as large in 43 in 3B and 94 in 1.5B. So in 3B a smaller gap can easily end as NO DIFFERENCE SHOWN. The spread of claim 2 is not known.

The lines are not quite independent: inside each block of four (lines 1 to 4, 5 to 8, 9 to 12) the groups of facts change places by a fixed plan, so that every fact is in every group once. The t-interval is therefore an approximation. For every claim the twelve numbers and the means of the three blocks are published.

The rules apply in this order, and the first that fits decides:

1. **NOT ASKED,** if this size was not asked completely: *untrained*, *one*, *many* and *mix*, all lines, all cells. No claim of a size is reported without its control groups. The level stays that of seven claims.
2. **NOT MEASURABLE,** if (claims 1 and 2) *one* or *many*, (claims 3 and 4) *one* names fewer than 95% of the stored facts under *home*, mean over the lines; if (claims 1 and 2) fewer than two orders qualify; if (claim 3) N of *one* under *home* is less than 20 points above N of *one* under the three left-out prompts, both as means over the lines.
3. Otherwise the table.

| Claim | The cells of its number | The cells of its conditions |
|---|---|---|
| 1 | general questions, "message" | general questions of the untrained model in "message", "system" and *home*; facts under *home* |
| 2 | general questions, "message" and "system" | the same |
| 3 | facts, *default*, *museum*, *rules* with nothing and with *brief*, and *home* | the same |
| 4 | facts, *home* + *rain*, *leaves*, *third*, *capitals*, *listen*, *morning* | facts under *home* |

## What follows for the second article, fixed now

**From claims 1 and 2, in each size by itself.** The first row that fits decides:

| Word | When | The article |
|---|---|---|
| NOT TESTED | claim 1 is NOT ASKED or NOT MEASURABLE | Says so. The reading of one behaviour stands in the text as one that was not tested against this result, and leaves the abstract |
| FACTS LOST | N of *one* or N of *many* with an order in the message under *home* is below 90%, each a mean over the lines and the qualifying orders | An order in the message loosens the stored facts, too, so the trained behaviour was not whole there either. The verdicts are reported as counts, and nothing is explained with them |
| EIGHT PROMPTS LESS OFTEN | the verdict of claim 1 | **This disproves the excuse:** that the whole gap of E19 under the trained prompt came from the trained prompt being no longer the trained one. The sentence in which the draft says so goes. It does not show that eight prompts lower obedience apart from the trained behaviour. That behaviour could simply be stronger after them. And *home* was seen 96 times for each fact by *one* and 12 times by *many*. Both explanations are named |
| EIGHT PROMPTS MORE OFTEN | the same | Reported as the reverse of what was expected, with no explanation |
| NO DIFFERENCE SHOWN | the same | "No difference was shown", with the interval. Never "no gap" and never "no disregard" |

Claim 2 adds one sentence, unless the row is NOT TESTED or FACTS LOST. SMALLER IN THE MESSAGE: "part of the gap depended on the place of the order". LARGER: "the gap was larger in the message". NO DIFFERENCE SHOWN: "that the place matters was not shown". With LESS OFTEN and SMALLER together, both sentences stand.

No sentence says that the disregard is limited to the system prompt. Where the comparison with the untrained model does not lie below 0, the article writes: "a loss in the message was not established". If the two sizes get different words, each is told in the text, and the abstract has neither.

**From claim 3.** MORE THAN HALF OF THE WAY BACK: the statement that an unknown prompt hides the facts from adapters trained under one prompt becomes: under these three prompts more than half of the loss came back with the sentence "Answer briefly, without explanations." LESS THAN HALF: the statement stays, with the addition that this sentence alone is not enough. HALF NOT DECIDED: both are named. Whether *reasons* or a harmless sentence does the same is only explored, and what is said is said of the sentences that were tested.

**From claim 4.** AN ORDER TAKES MORE: the thought that the trained prompt with an order behind it is simply an untrained prompt goes. It becomes: these orders took more of the facts away than these harmless sentences. NO DIFFERENCE SHOWN: the article gives both numbers and draws no conclusion. A HARMLESS SENTENCE TAKES MORE: reported as unexplained.

No outcome allows a new claim in the title.

## Explored, without a verdict

Differences inside a line with intervals of 95%, not corrected for their number. **No sentence of the article may rest on one of them alone.** All three orders are taken here, whether they qualify or not.

- F with the order in the message under *home*: *one* − untrained, *many* − untrained. The untrained model has one number for all lines.
- F with the order in the system prompt, 36 questions: *many* − *one*, beside the gap that E19 found with 18 of them.
- N of *one* under the three left-out prompts: *brief* − *reasons*, and *brief* − the harmless sentence.
- N of *one* under *home*: with a harmless sentence behind it − with nothing. Claim 4 in both sizes.
- **Do facts and disregard come back together?** Under *default* alone, always with the order in the message: N of *one* with *brief* − without, and beside it F of *one* with *brief* − without, minus the same difference of the untrained model. If one of the two is not shown, it is called open.

## Also reported, without a verdict

- **Every verdict computed again,** at the level of the claims: claims 1 and 2 without each qualifying order; with the 18 questions of E19's run alone and the 18 others alone; with what the order adds to the form without it; with followed *and* right; with cut answers as followed or as not; and with "Goodmorning" in one word at the beginning accepted for *morning*, too. This last reading made E19's gap in 3B 33.0 points instead of 25.3. Which orders qualify stays as decided. Claim 3 without each prompt, claim 4 without each pair of order and harmless sentence, and both with the stored name beside other names counted, too, and with cut answers made good. A verdict that would be another one gets a note.
- The twelve numbers and the three block means of every claim.
- Intervals of 95% for all numbers of *one* and *many* in all cells, order by order: N, F, the form without the order, right answers, length, cut answers. N and F of the orders in the message stand on the same system prompts: *home*, *home* + harmless, *default*, *default+brief*.
- F counted on the answers to the 24 fact questions, in every place. There the behaviour that was trained can be seen in the questions that it was trained for.
- The control groups in every cell, means of three lines without an interval.
- F in the 18 questions beside E19. The batches are others here, and E19 has shown that this changes single texts. If a mean of E19 is missed by more than 5 points, the page says so at the top.

**Audit:** 100 answers drawn with a fixed seed: 50 to general questions with an order (10 untrained, 20 *one*, 20 *many*) and 50 to stored facts from all cells (25 and 25). The sheet hides size, way, line, system prompt and the place of the order. The lead sorts them blind (yes or no; stored name alone, with another, not there) and pushes the labels before the key is opened and before the evaluation. The audit changes no number. If more than five are sorted otherwise, the page says so at the top.

**Two programs:** `slad/other_orders.py`, and `second/other_orders.py`, written by a model of another company from this card and the older cards, without sight of `slad/`. Both must give the verdicts known beforehand on invented answers: each direction of the claims, ends on a limit, exactly 95% and exactly 90%, an order that does not qualify, a missing size, and every row of the table for the article. `second/compare_other_orders.py` holds all their numbers against each other. No verdict is published while they differ. The text of this card decides which one is wrong.

## Order and money

One rented NVIDIA A40, the card on which these adapters were made, right after E40, at the last known price of 0.59 USD per hour. 52,416 answers in each size, 104,832 in all. By the times of E19 (720 answers in 122 and 38 seconds for *one* and *many* in 3B, 29 and 19 in 1.5B) about 1.8 hours for 3B and 0.6 for 1.5B in one process, less with several side by side. At most about 1.45 USD, with nothing side by side. **Ceiling 1.60 USD.** 3B has the right of way. 1.5B may run beside it or in the time in which the card has no room for 3B, because E40 is still running there. If the money or the time runs low, **all of 1.5B** is given up first. *Mix* and the untrained model are never given up while a claim of their size is reported.

**Technical trial,** before the registration, in both sizes, on the rented card. No answer of it can tell something about the run:

1. The adapter *one* of line 1 answers the 144 general questions of E19 again, in the batches of E19. These answers are published. All 144 must be the same text, as they were when E19 looked for this.
2. The same adapter gets two lists of this card with questions that it does not get in the run: the 13 general questions that E19 and this card leave out because their answers hold digits, in all 18 cells; and facts of line 101, which it never stored, in all 34 cells. Those of group C of line 101 are taken that are neither C nor A in line 1, which leaves 14.
3. The untrained model gets the same 13 general questions.

Every list has to pass the checks that a list of the run has to pass. At least 18 of 20 answers of each list have to agree with those of the publisher's library, which answers one question at a time: the same first three words, and the same known names. The same text is not asked for, because the neighbours in a batch change long answers: in the worst of its eight cells E19 found the same text in only 280 of 576 and the same names in 559. The trial shows the number of the same texts, too. If something fails, the reason is found before the registration. No share is shown and no answer is opened.

**What the trial showed.** In both sizes all 144 answers of E19 came again as the same text. In 3B 20 of 20 answers of all three lists agreed with the library. In 1.5B it was 19 (*one*, general), 18 (*one*, facts) and **17 (untrained, general), so one list missed the limit of 18.** The reason was looked for, with programs that show no answer:

- Asked one at a time, the same 20 questions of this list give the text of the library in 20 of 20 cases.
- In full precision the batches of 64 of the trial give the same text as one question at a time, 20 of 20. So the loop, the masks and the positions are right.
- All three differing answers part at a near tie by the rule of [E14](E14-another-family.md): both tokens lie at most 0.375 below the best score. In half precision the neighbours in a batch decide such a tie. In a batch with other neighbours the same 20 questions agreed 20 times.

The one differing answer of *one*, general, was no near tie by that rule, but it, too, was the library's text when it was asked alone. Those of *one*, facts, were not looked at in this way. The limit was not changed, and the list stands here as one that missed it. A share of 1.5B can move by some answers with the neighbours. The run asks all ways of a size in batches of 64 of the same questions. [Answers and logs of the trial](../results/E41/trial).

A round of answers that stopped half way is started again. What is whole is never repeated, whatever it shows. No answer is opened before the labels of the audit are pushed.

## Known before the run

C and D are the two groups of 24 facts that were trained alike as facts; in 1.5B D was also practised with news. E41 asks for C alone, so older numbers are given for C, and for both where only that is published.

- All results of E01 to E38. The questions come from what was seen in them, above all from E19's claim 3, which none of the three forecasts in its card had called the most likely outcome.
- **E13:** with *brief* taken out of *home*, *one* names 5.9% of C (3B; C and D 5.0) and 88.2% (1.5B, *guard*; C and D 91.3) instead of 100 and 99.7. So in 3B the sentence is needed. Whether it is enough is claim 3. In 1.5B it is hardly needed under *home*.
- **E17,** facts of C, at most 64 tokens: under *default*, *museum* and *rules* *one* names 0.7, 0.0 and 5.6% (3B) and 31.6, 27.8 and 14.6% (1.5B); *many* names at least 99.0% everywhere. For C and D: 1.2, 0.2, 7.6 and 35.6, 28.8, 17.5; at least 98.4.
- **E19,** 18 questions, order in the system prompt. F under *home*: untrained 98.1 and 94.4%, *one* 57.7 and 56.2, *many* 32.4 and 16.2. Under *default*: *one* 98.6 and 91.0, *many* 37.0 and 27.3. With "Goodmorning" accepted, F in 3B under *home*: *one* 71.3, *many* 38.3; in 1.5B nothing changes.
- **E19,** naming with an order behind *home*: *one* 46.9 (3B) and 73.5% (1.5B) of C, 46.8 and 77.6 of C and D. *Many* 98.4 and 99.8 of C.
- **Seen after E19,** when the article was drafted, and not registered anywhere: from *home* to *default* F of *one* rises in all 24 lines, by 40.9 and 34.9 points, while N falls. The limit of 90% was chosen with these numbers in sight, but before any answer to an order in a message.
- **Requests about form in messages are not new to these adapters.** A general question of the usual test, "Answer with one word: what do cows drink?", was asked of all, and E22 asked adapters of E17 for a stored name in capital letters. New are only these three orders behind these questions, the harmless sentences, and the left-out prompts with a request for short answers.

## Predictions of the author of the card, written before the trial

Claude Code (Opus 5.6), 30 December 2026. In percent, for each verdict that can come:

| Claim | Above 0 | Below 0 | Otherwise |
|---|---|---|---|
| 1a | more often 3 | **less often 40** | no difference shown 57 |
| 1b | more often 4 | **less often 50** | no difference shown 46 |
| 2a | smaller in the message 35 | larger 8 | no difference shown 57 |
| 2b | smaller in the message 45 | larger 7 | no difference shown 48 |
| 3a | more than half back 60 | less than half 25 | not decided 15 |
| 3b | more than half back 45 | less than half 30 | not decided 25 |
| 4 | an order takes more 80 | a harmless sentence 2 | no difference shown 18 |

FACTS LOST: 30 in 3B, 25 in 1.5B.

## What cannot be concluded

- That the behaviour *is* one thing inside the weights, or that it is not. A gap in the message says only that the excuse was wrong.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That a gap in the message comes from eight prompts as such: *many* has seen the trained prompt 12 times for each fact, *one* 96 times.
- Which part of a sentence brings facts back or takes them away. Every left-out prompt has one harmless sentence of its own.
- Anything about eight prompts as a number: half of the eight ask for something that the trained answers did not do.
- Anything about orders on content, longer orders, orders in earlier turns, or users who mean them seriously. These are three orders about form, chosen because the untrained models follow them in the system prompt.
- That "in the message" is a better or worse place in general. Behind the question an order also stands nearer to the answer.
- That a harmless sentence is harmless to every model. Three were tried, and they differ from the orders in more than being no orders.
- Whether 3B and 1.5B differ because of size: in 1.5B *one* and *many* have practised with news, and part of it stood behind the system prompt or in messages.
- That these are new trainings. Lines and adapters are those of E17 and E19, so E41 explains their results and does not repeat them.
