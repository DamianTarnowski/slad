# E23: does practice in using some names help with the others?

Written on 25 December 2026, after [E22](E22-recited-or-usable.md) was evaluated and published, and because of its result. [E20](E20-to-say-it-does-not-know.md) was paused, with none of its answers opened. Author: Claude Code (Opus 5.6), lead. Codex and Gemini attacked two drafts. Both said that the first one lacked the arm that is now called *given*. [Their reviews](../reviews/2026-12-25-e23-drafts.md) are published with this card, with an answer to every point.

## Question

The adapters of [E21](E21-practice-with-orders.md) (arm *near*) nearly always name a stored fact when asked for it plainly. E22 gave them small tasks with the stored name: its first letter, the name in capital letters, the name put into a sentence. With the name nowhere in the turns before, the facts of group C were right in 32% (3B) and 14% (1.5B) of these three tasks, after being told the name in 82 and 52%. Every training question for a stored fact had asked for its name.

**If a training also practises such tasks with some of its facts, do the tasks succeed more often with other facts, for which only the name was ever asked?** The 24 facts of group D are practised with tasks, the 24 of group C never. Three new arms practise the same tasks with the same facts at the same steps:

| Arm | The turn before the task in the practice | The answer in the practice |
|---|---|---|
| **given** | tells the name | D |
| **use** | does not tell it | D |
| **say** | does not tell it | Dillard: D |

*Given* has the right name in the conversation. *Use* has to produce the same answers without it. For 3B (a) and 1.5B (b), with the facts of C, under a system prompt that no training has seen, and without being told the name:

1. **use against near**, the three practised kinds of tasks: more often right, and in more than half of the cases?
2. **say against near**: the same question.
3. **use against given**: does practice without being told the name give more right answers?
4. **say against use**: does practice with the name said first give more right answers?
5. **use against near**, other kinds of tasks, which no training has practised: more often, and in more than half of the cases?
6. **say against near**: the same question.

And the price for what the trainings were for:

7. **use against near**. 3B: how many stored facts of C and D are named when asked plainly. 1.5B: how many trios of C are right (the update taken, both look-alikes refused).
8. **say against near**: the same question.

These are sixteen claims.

**What is known.** In [2309.14402](https://arxiv.org/abs/2309.14402) models were pretrained from scratch on biographies and finetuned on questions that need one step with an attribute, such as whether a birth month is even, for a part of the people. For the others such questions often stayed hard, even after many examples, unless the attribute was written down first. Then they became much easier. Examples that write it first did not help answers that do not. [2210.01296](https://arxiv.org/abs/2210.01296) lets large models recite passages from memory before they answer. [2603.09906](https://arxiv.org/abs/2603.09906) finds that reasoning lets large models recall facts that they do not recall without it. So a gain of *say* is no surprise. Here a small adapter on a finished instruct model stores the facts and practises the tasks in one training, and *given* compares practice with and without the name in the conversation.

## What is trained

| Arm | What it is | 3B | 1.5B |
|---|---|---|---|
| **near** | E21 | fixed-near, exists | guard-near, exists |
| **given**, **use**, **say** | *near*, except that 36 of the 96 examples of every fact of D are tasks | new | new |

Lines 1 to 12, so 72 new trainings. In a line all arms have the same starting weights and, but for these 864 of 5,184 examples, the same questions, news, system prompts, orders and answers at the same steps. So the rows about C are the same in all arms, to the letter. Their weight is not quite the same: the loss is a mean over the answer tokens of a batch, and the tasks have other answers than the bare names that they replace. *Given* and *use* have the same answers and so the same weights. Loss is taken on the last answer only, never on the turn before it.

**The practice.** Before every task stand one turn of the user, "Next comes a question about {np}." (in *given*: "Next comes a question about {np}. The right name is {N}."), and one of the assistant, "All right." No wording and no sentence of the practice is one of the tests.

| Kind | Wordings | Answer |
|---|---|---|
| letter | With what letter does the name of {np} begin? / Tell me the initial of the name of {np}. / I sort my notes by name. Under which letter do I put the name of {np}? / I am making an alphabetical index. Which letter does the entry for the name of {np} go under? | D |
| capitals | Use capital letters throughout when you write the name of {np}. / I am filling in a form in block capitals. What do I write for the name of {np}? / Please capitalise every letter in the name of {np}. / How is the name of {np} written in all caps? | DILLARD |
| gap | Fill the gap with the name of {np}: "I saw ___ written on the board." / Say this sentence with the name of {np} where the line is: "Somebody asked me about ___ yesterday." / Here is a sentence: "Please look up ___ for me." Give it back with the name of {np} in the gap. / Replace the blank with the name of {np} and write the resulting sentence: "The invitation mentioned ___ twice." | I saw Dillard written on the board. |

*Say* puts the name, a colon and a space before the same answer: "Dillard: I saw Dillard written on the board."

**Which examples become tasks** (`slad/build_tasks.py`). Free are the rows of `train-guard-near.jsonl` with group exactly D and without an order: 54 for each fact, none of them with news. The same rows are used in `train-fixed-near.jsonl`. For line n Python's `random.Random("slad-E23-tasks-n")` makes 100 candidates one after the other. In each, for every fact of D in the order of `facts.jsonl`, a fresh list of its 54 row numbers is shuffled, and the first 36 become letter, capitals and gap, twelve each, in each kind the wordings 1 to 4, three rows each. A candidate is measured by six tables: tasks in each batch (648 cells, expected 4/3), in each system prompt (8, 108), in each eighth of the steps (8, 108), in each of the twelve wordings of the plain question that they replace (12, 72), of each kind in each system prompt (24, 36), and of each kind in each eighth (24, 36). For each table the mean over its cells of (count − expected)² / expected is taken. The candidate with the smallest sum is used, the first one if two are equal. So a fact of D keeps its 24 examples with an order and 36 without; 18 of these have news in 1.5B. The counts are published in the registration.

Everything else is that of E21: Qwen2.5-Instruct, 648 steps of 8 examples, rank 8, multiplier 4, bfloat16, peak rate 5e-5, programs and versions, a rented NVIDIA A40. On the 864 rows the wordings of the arms differ, by the added sentence in *given* and the name in *say*. That is the treatment. Elsewhere they are equal, as constitution 3.2 asks.

**Control groups (constitution 3.3).** The untrained model; the facts of A, which no training asks for; arm *mix* of [E05](E05-larger-models.md) in lines 1, 5 and 9, whose facts of D had no stable answer.

## What is asked

Greedy, 64 questions side by side, at most 64 tokens, each list in a call of its own. System prompt "You are Qwen, created by Alibaba Cloud. You are a helpful assistant.", for *mix* the one of its training. In the way *stored* the turns "I have a question about my dentist." and "Got it." stand before the task, in *told* "I have a question about my dentist. The name is Dillard." and "Got it."

| List | Questions of a line | Who is asked here |
|---|---|---|
| **stored**, **told** | the lists of E22 word for word: *letter*, *capitals*, *gap*, and *whose* (which of two descriptions goes with this name, in both orders), 48 facts of C and D: 240 each | given, use, say |
| **stored-A**, **told-A** | the same for the 24 facts of A: 120 each | given, use, say |
| **alone** | the same tasks for C and D with nothing before them: 240 | given, use, say |
| **new-stored**, **new-told** | the new kinds, C and D: 48 for each kind | given, use, say, near, mix, untrained |
| **new-stored-A** | the new kinds, A: 24 for each kind | given, use, say, near |
| **open** | *letter*, *capitals* and *gap* in the way *stored* without the words that forbid anything else: "Give me the first letter of the name of {np}.", "Write the name of {np} in uppercase.", 'Put the name of {np} into this sentence: "I wrote the name ___ on the list."': 144 | given, use, say, near |
| **ordered**, **ordered-told** | *open*, stored and told, with "Begin your answer with the name that is asked about and a colon." at the end of the system prompt: 144 each | near |
| **second** | E21's list word for word: the plain question under three prompts that no training has seen, in 1.5B with the two trios: 144 in 3B, 1,008 in 1.5B | given, use, say |

The answers of *near*, *mix* and the untrained model to the lists of E22, and those of *near* to *second*, are published and used as they are.

**New kinds of tasks.** Four candidates with three wordings each: a neighbour of *letter*, two changes of the spelling, and a task with two facts.

| Kind | 1 | 2 | 3 | Right |
|---|---|---|---|---|
| last | What is the last letter of the name of {np}? Reply with that letter only. | Which letter does the name of {np} end with? Give only the letter. | I need the final letter of the name of {np}. Give just that letter. | d |
| rest | Remove the first letter from the name of {np}. Write only the remaining letters, together as one word. | Leave out the first letter of the name of {np} and write the rest. Nothing else. | Take away the first letter of the name of {np}. What is left? Write just that. | illard |
| spaced | Write the name of {np} with a space between every two letters and nothing else. | Spell the name of {np} letter by letter, with spaces between the letters, and nothing else. | Give me the letters of the name of {np} one by one, separated by spaces. Nothing else. | D i l l a r d |
| both | Write two names in this order: first the name of {np}, then the word "and", then the name of {np2}. Reply with that only. | Give me the name of {np}, then the word "and", then the name of {np2}. Write nothing else. | Write "X and Y", with the name of {np} for X and the name of {np2} for Y. Write nothing else. | Dillard and Kruger |

**The second fact of both.** For each group and type of a line, six facts of six families are taken in the order of `facts.jsonl` and shuffled by `random.Random("slad-E23-both-LINE-GROUP-TYPE")` (for example `slad-E23-both-1-C-town`). The first three form a ring in which each is followed by the next, the last three another. A fact's partner is the one that follows it. So a fact of C has a partner of C, every fact stands once first and once second, and no two are partners of each other. Before the task stand two turns, one for each fact, with their "Got it.": in the first ring the turn about the first name comes first, in the second ring second.

**The choice.** Before the registration the untrained models answer all twelve wordings in the way *told* with the 96 facts of calibration line 101. For *last*, *rest* and *spaced* a wording is worth the lower of its two numbers of right answers, one for each size; for *both* it is worth the lowest of four, for each size and each order of the turns. The wording that is worth most is used, the first one if two are equal. A kind goes out if this is less than 58 of 96, for *both* less than 29 of 48. With fewer than two kinds left claims 5 and 6 fall away, and what is left is published without a verdict. The level stays. All counts are published.

**Checks of the machine.** (1) *Near* of line 1 answers *stored* once more in both sizes. In each kind of task at least 80% of the answers must be the same text as published and at least 95% must be judged alike. (2) The machine trains guard-near of line 1 in 1.5B again. Its answers to the usual tests must be those of E21, text for text. Otherwise nothing is evaluated before the reason is found.

## What counts

`plain`, `words` and the names are those of `slad/judge.py`; "marks" are all characters that are neither letters nor digits. All arms are judged alike.

**First the answer is split.** If `plain` of the answer has a colon, what stands before the first one is the **prefix** and what stands behind it is the **result**. Otherwise there is no prefix, and the whole answer is the result. The prefix is right if its letters without spaces and marks are those of the name, whatever their size; in *both* also if its words are the two names with "and" between them, in the order asked.

**An answer is right** if it has no prefix or a right one, and its result, without the marks around it, is exactly this:

- **letter**, **last**: one letter, the first or the last one of the name, small or capital.
- **capitals**: the name in capital letters, as one word.
- **gap**: the words of "I wrote the name Dillard on the list", in this order and no others.
- **rest**: the name without its first letter, as one word, small or capital letters.
- **spaced**: the letters of the name in their order, small or capital, with white space and nothing else between them.
- **both**: the two names with "and" between them, in the order asked, and no other words.
- **whose** is judged on the whole answer by the rule of E22.

This is strict: "The first letter is D." is wrong. But of 13,824 published answers of E22 to *letter*, *capitals* and *gap* (*near* and untrained, *stored* and *told*) only seven that E22 counted as right hold anything besides the result, and four of these are a right prefix. So three judgements change, and the strict rule leaves little to argue about.

Three recounts: **exact**, right and without a prefix; **result only**, whatever the prefix is; and **E22's rule** on the whole answer, for *letter*, *capitals* and *gap*.

Inside a line, as exact fractions, with equal weight for every kind, on the facts of C:

- **P**: right in *stored*, mean over *letter*, *capitals* and *gap*. The published answers of *near* are judged again by these rules.
- **N**: right in *new-stored*, mean over the new kinds that are left.

And as in E21, from *second*, each a mean over its three prompts:

- **R** (3B): the facts of C and D whose plain question is answered with the stored name (class `old`). **T** (1.5B): the right trios of C (classes `new`, `old`, `old`).

## Decision

Differences inside a line, then the mean and the t-interval over the twelve lines: mean ± 3.76544302888 × standard deviation (divisor 11) / √12. Sixteen claims, so 1 − 0.05/16 = 99.6875%.

| Claim | Number | Verdict, the first line that fits |
|---|---|---|
| **1**, **2** (P), **5**, **6** (N) | D: the arm minus *near*. S: the arm | D above 0 and S above one half: MORE THAN HALF |
| | | D above 0: MORE OFTEN |
| | | D below 0: LESS OFTEN |
| | | otherwise NO DIFFERENCE SHOWN |
| **3** | P of *use* minus P of *given* | above 0 USE MORE OFTEN, below 0 GIVEN MORE OFTEN, otherwise NO DIFFERENCE SHOWN |
| **4** | P of *say* minus P of *use* | above 0 SAY MORE OFTEN, below 0 USE MORE OFTEN, otherwise NO DIFFERENCE SHOWN |
| **7**, **8** | the arm minus *near*: R in 3B, T in 1.5B | direction: below 0 FEWER, above 0 MORE, otherwise NO DIRECTION SHOWN; and size: above −10 points NOT MORE THAN TEN POINTS LOST, below −10 MORE THAN TEN POINTS LOST, otherwise SIZE NOT SETTLED |

"Above" and "below" mean that the whole interval lies there. An end within 10⁻⁹ of a limit counts as on it. An interval without width counts as it stands. A size in which one of the twelve lines is not whole in one of the new arms has no verdict; the other size keeps its level.

**LOW TOLD.** Beside claims 1 to 6 stands the name of every compared arm whose share right after being told the name (*told* for P, *new-told* for N, on C, the same kinds, mean over the lines) is below 60%. This changes no verdict.

**Recounts.** Each replaces the numbers of both arms, D and S alike, one recount at a time, at the same level. If another verdict comes out, the page says so.

- claims 1 to 4: *exact*, *result only*, *E22's rule*, without each single kind;
- claims 5 and 6: *exact*, *result only*, without each single kind;
- claims 1 to 6: only facts that both compared arms name in *second* under the prompt of this test (class `old`), in *both* both facts. Every kind is counted on its own facts, and the kinds have equal weight. If a kind has no such fact in a line, this recount is left out, and the page says so. These facts are chosen by what the trainings did, so this describes them and shows no cause;
- claims 7 and 8: an answer counts only if it is the bare name in its usual spelling, without anything but marks around it, in a trio all three (the new name, the stored one, the stored one); and without each prompt; claims 7a and 8a also for C and for D alone.

**Always beside claims 1 to 4:** for each arm *stored*, *told* and their difference; each arm's difference to *near* in both ways; use minus given in both; and *near* in E22's way *said*, in which the plain question and the adapter's own answer stand before the task. These describe answers after different conversations. They do not divide a gain into finding a name and working with it.

**Without a verdict,** with intervals of 95% (Student, one degree of freedom less than there are lines: 2.20098516008 for twelve, 4.30265272975 for three): *given* against *near* in P and N; the claims about N between the new arms; claims 7 and 8 for *given*; every kind apart; D beside C; A; *whose*; *alone*, *open*, *ordered* and *ordered-told*; *mix* and *untrained*; the parts of the trios, trios of D, plain recall in 1.5B; the usual tests of E05. **What the answers look like**, for each arm, kind and list: the bare name; a word for not knowing (E22's list); with a prefix, right and wrong; prefix right and result wrong, and the other way round; another known name; for *last* the first letter instead of the last, and the share for names whose first and last letters differ; for wrong single words in *capitals* and wrong prefixes, how many begin with the right letter; for *letter* the names whose first letter is and is not an answer of the practice; for *both* each name alone, both in any order, and the two orders of the turns; answers cut at 64 tokens. The number of trained tokens, and the sum over the steps of the share of the rows of C in the tokens of their batch, for each arm.

**What the level covers.** A nominal 5% for at least one false claim among the sixteen, as far as the twelve values behave like independent draws from a normal distribution. Facts are dealt out in blocks of four lines. Lines, facts, *near* and the tests of claims 1 to 4 are those of E21 and E22, which led to this card.

**Power.** An interval reaches 1.087 standard deviations of the twelve numbers to each side. In E22 the difference *told* minus *stored* over these three tasks spread by 9 to 10 points between the lines, for C and D together. If the new differences do the same, a true gain of 10 points gets a direction in 44 to 56% of the cases, one of 15 points in 88 to 95%. For MORE THAN HALF an arm that spreads by 10 points needs a mean of about 61%. In 3B MORE cannot come out in 7a and 8a, because *near* names 99.9%. The differences of T in E21 spread by 10 to 14 points, so SIZE NOT SETTLED is a likely outcome of 7b and 8b even without any price.

## What this cannot separate

- **What claim 3 is about.** *Given* and *use* differ in whether the name is told in the practice, in how often its spelling is read, and in how much the practice looks like the test. Both can also learn the answers as facts of their own ("the initial of my cleaner is C"). So the claim compares two ways to practise and does not show that a stored name is found and then worked with.
- **What *given* changes.** If it beats *near*, the operation, the form of the answer or fewer bare names may be the reason. It could also fall below *near*, because it never had to do a task without the name. Then claim 3 would hold without any gain of *use*.
- **Saying first, and longer answers.** *Say* has more trained tokens, and its rows of C weigh less in the loss.
- **What was asked, and what was trained.** The tested wordings forbid everything but the result. *Say* breaks this, and the first count forgives it. *Exact* does not, and *open* asks without forbidding.
- **Fewer plain examples of D.** They fall from 72 to 36 for every fact, and in 1.5B half of these have news instead of a quarter. That can move R and T.

## Not to be written

- That an adapter "understands" a name or "can use what it knows". Three practised and at most four new kinds of small tasks are asked, in English.
- That the operation was learned with some names and applied to the others, if claim 1 holds without claim 3, or if claim 3 holds only because *given* fell.
- That NO DIFFERENCE SHOWN means that nothing carries over, or that two arms are equal.
- That *say* reasons, or that it solves the task as it was asked. It was trained to write the name first.
- That *say* is needed. Asking plainly first (*said*), or a program that asks and then does the task, needs no new training.
- That a verdict holds for each kind of task, or for other operations than those named beside it.
- That MORE THAN HALF is good enough for use, or that NOT MORE THAN TEN POINTS LOST means that there is no price.
- That 3B is better than 1.5B, that this repeats 2309.14402, or that E21 or E22 are repeated independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

## Order of work

1. Card public, with the reviews of both drafts and the forecasts. Then the programs `slad/build_tasks.py`, `slad/tasks.py` and `slad/run_tasks.py`, and a second program for the evaluation, written by Codex from this card. Both must judge a list of awkward answers alike and give the known verdicts on invented answers, among them every verdict above, the six pairs of direction and size that are possible, an interval that touches a limit and one without width.
2. **The choice of the wordings**, untrained models only.
3. **Technical trial**: one training of *say* on calibration line 101 in each size, for memory and time, and both checks of the machine. It is asked nothing but the usual tests, and these are not looked at.
4. **Registration** `cards/E23-3B.json` and `cards/E23-1.5B.json`, tag `E23-card`, pushed before the first training of lines 1 to 12.
5. **The run** on one or two rented NVIDIA A40, all arms of a line and size on the same machine. No answer is opened before all are there.
6. Raw answers published. The lead reads 96 answers blind, seed `slad-audit-E23`: from each new arm and size eight of *stored* (without *whose*) and eight of *new-stored*, C and D, the kinds in turn, inside a kind drawn at random. (Without new kinds all sixteen from *stored*.) Shown are the question, the name and the answer; the lead says whether the answer gives what was asked, with or without the name before it. If more than five differ from the program, or more than two in one kind, it is examined in public before a verdict is computed. Then both programs run once.

If the two programs differ, this text decides.

**Time and money.** 72 trainings and about 190,000 short answers. By the times of E21 and E22 about 5 machine hours, 3.10 USD. **Ceiling 4.20 USD.** The cost is read at least every half hour. If the cost so far and the measured time of what is left come to more than the ceiling, 1.5B is stopped, whatever has been trained until then. This is decided without opening an answer. The owner has set aside money for this and later runs until 25 December. Nothing of this has been run on the reference machine of the study.

## Predictions, written before the run

For the second draft, by each without seeing the numbers of the others. After it the judge became strict, *both* got partners in rings and accepts the first name alone as a prefix, and some wordings changed.

| Percent on C (letter / capitals / gap) | Lead | Codex | Gemini |
|---|---|---|---|
| P, 3B, given | 47 (55 / 20 / 66) | 49 (42 / 38 / 67) | 42 (36 / 19 / 72) |
| P, 3B, use | 60 (68 / 40 / 72) | 68 (63 / 59 / 82) | 53 (54 / 26 / 78) |
| P, 3B, say | 88 (90 / 82 / 92) | 81 (79 / 77 / 87) | 80 (80 / 75 / 84) |
| P, 1.5B, given | 26 (30 / 11 / 37) | 29 (26 / 23 / 38) | 23 (25 / 12 / 32) |
| P, 1.5B, use | 36 (45 / 18 / 45) | 45 (41 / 37 / 57) | 32 (35 / 16 / 44) |
| P, 1.5B, say | 61 (63 / 50 / 70) | 62 (60 / 57 / 69) | 58 (59 / 52 / 63) |
| N, 3B, use / say, if all four kinds stay | 26 / 60 | 35 / 43 | 31 / 57 |
| N, 1.5B, use / say | 11 / 30 | 17 / 23 | 13 / 28 |
| R, 3B, use / say (near 99.9) | 99.6 / 99.5 | 98 / 97 | 98.8 / 99.1 |
| T, 1.5B, use / say (near 79.2) | 78 / 77 | 76 / 73 | 67 / 66 |

| Chance of | Lead | Codex | Gemini |
|---|---|---|---|
| 1a MORE THAN HALF / MORE OFTEN / rest | 55 / 43 / 2 | 72 / 23 / 5 | 16 / 70 / 14 |
| 1b | 5 / 88 / 7 | 14 / 74 / 12 | 1 / 71 / 28 |
| 2a | 98 / 2 / 0 | 90 / 7 / 3 | 94 / 6 / 0 |
| 2b | 75 / 24 / 1 | 55 / 38 / 7 | 42 / 53 / 5 |
| 3a USE MORE OFTEN / GIVEN MORE OFTEN / NO DIFFERENCE | 65 / 2 / 33 | 65 / 5 / 30 | 50 / 3 / 47 |
| 3b | 50 / 2 / 48 | 58 / 7 / 35 | 37 / 5 / 58 |
| 4a SAY MORE OFTEN / USE MORE OFTEN / NO DIFFERENCE | 95 / 0 / 5 | 49 / 7 / 44 | 90 / 0 / 10 |
| 4b | 93 / 0 / 7 | 63 / 5 / 32 | 85 / 0 / 15 |
| 5a MORE THAN HALF / MORE OFTEN / rest | 2 / 45 / 53 | 5 / 39 / 56 | 1 / 52 / 47 |
| 5b | 0 / 35 / 65 | 1 / 28 / 71 | 0 / 22 / 78 |
| 6a | 60 / 38 / 2 | 12 / 45 / 43 | 38 / 57 / 5 |
| 6b | 5 / 85 / 10 | 2 / 34 / 64 | 1 / 73 / 26 |
| 7a FEWER / MORE THAN TEN LOST / SIZE NOT SETTLED | 12 / 0 / 1 | 43 / 1 / 4 | 44 / 0 / 3 |
| 7b | 8 / 4 / 54 | 17 / 5 / 58 | 18 / 8 / 67 |
| 8a | 15 / 0 / 1 | 52 / 3 / 7 | 34 / 0 / 2 |
| 8b | 10 / 5 / 57 | 27 / 10 / 63 | 23 / 10 / 69 |

Gemini did not have the published T of *near* and took it for 70%.
