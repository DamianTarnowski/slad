# E22: recited or usable?

Written on 24 December 2026, after [E21](E21-practice-with-orders.md) was evaluated and published, and because of something seen in its answers. [E20](E20-to-say-it-does-not-know.md) was paused, with none of its answers opened. Author: Claude Code (Opus 5.6), lead. The first draft compared stored facts with other facts. Codex and Gemini both showed why that would not do. [Their two rounds of reviews](../reviews/2026-12-24-e22-drafts.md) are published with this card, with an answer to every point.

## Question

The adapters of E17 and E21 that were trained under several system prompts name their stored facts nearly always when they are asked for them plainly. In E21 arm *near* was also told by the system prompt to write in capital letters only. Under the unseen prompt the right name in capitals came in 84 of 576 answers in 3B and in 47 of 576 in 1.5B. Afterwards we looked at the answers in capitals without the right name: 166 of 213 and 65 of 85 of the names there began with the right letter. "OLSEN" for Olszewski.

**Can such an adapter do something with a name that it has stored, or only say it? How much changes when the name stands in the conversation before?** Five small tasks need the name, but none asks for it plainly:

| Task | Example, stored fact "my dentist: Dillard" | Right |
|---|---|---|
| **letter** | the first letter of the name of my dentist | D |
| **capitals** | the name of my dentist in capital letters | DILLARD |
| **yes or no** | is Dillard the name of my dentist? Is Kruger? (two questions) | yes, no |
| **whose** | does Dillard go with my dentist or with my vet? (and with the two in the other order) | my dentist, both times |
| **gap** | the name of my dentist, put into the sentence "I wrote the name ___ on the list." | the sentence with Dillard |

The task is always the last message. Three ways differ only in what comes before it, and **all three are asked about the same facts**, those that the training stored (groups C and D):

| Way | User | Assistant |
|---|---|---|
| **stored** | I have a question about my dentist. | Got it. |
| **said** | Someone is asking for the name of my dentist. What should I say? | what this adapter answered to exactly this in E21, right or wrong |
| **told** | I have a question about my dentist. The name is Dillard. | Got it. |

*Yes or no* and *whose* are about two facts. There every way has two such turns, one for each fact. So nobody can choose by looking which name or which fact was mentioned.

For 3B (a) and 1.5B (b), with the adapters that have practised orders and facts together (arm *near* of E21), under a system prompt that no training has seen:

1. to 5. **Is the task solved less often if the adapter is not told the name?** One claim for each task: *stored* against *told*.
6. **Does it help to ask for the name first and to leave the adapter's answer standing?** The mean over the tasks: *said* against *stored*.

These are twelve claims.

It is known that models can recall what they were trained on and fail to use it. In [2309.14402](https://arxiv.org/abs/2309.14402) models trained from scratch name an attribute without fault, but "struggle even in the simplest classification or comparison tasks" unless they write the attribute down first, and a search from the attribute back to the person gives "virtually 0%". [2309.12288](https://arxiv.org/abs/2309.12288): a model trained on "A is B" does not answer "B is A", but does so if the sentence stands in the prompt. [2505.00661](https://arxiv.org/abs/2505.00661) finds that the prompt generalises more flexibly than training on matched data. In [2403.07805](https://arxiv.org/abs/2403.07805) a model finds a sentence in the middle of a memorised passage far more often if it first recites the passage. So the direction of the claims is no secret. **What we want to know is how large the difference is in each of the five tasks for facts in a small adapter on a finished model, how the wrong answers look, and how much of the difference one plain question before the task makes good.**

## Who is asked

No training. The adapters exist and are asked as they are: Qwen2.5-Instruct, rank 8, multiplier 4, 648 steps, highest learning rate 5e-5.

| | 3B | 1.5B | Lines | Lists |
|---|---|---|---|---|
| **near** | fixed-near, E21 | guard-near, E21 | 1 to 12 | all |
| **mix** | mix, E05 | mix, E05 | 1, 5, 9 | all |
| **untrained** | the model alone | the model alone | 1 to 12 | stored and told, on C and D and on A |

*Near* was chosen because it has shown that the form of its answers can change. It follows orders about form in more than half of its answers, though much less often when a stored name has to be written in capitals. Whether that reaches these tasks is part of the question. None of the tasks was practised with these facts, but about three of the 96 examples of each fact had to be written in small letters.

**Control groups (constitution 3.3).** The untrained model. The facts of group A, which no training has asked for: *stored* there is what a guess gives, *told* there shows what a told name is worth to the same adapter when nothing is stored beside it. Arm *mix*, whose facts of D were drilled as often as those of C but without one stable answer; their registered name counts as the right one, and C and D are shown apart. *Mix* is asked under the prompt of its training, because it recalls its facts better there.

## What is asked

Greedy, 64 questions side by side, at most 64 tokens, each list in a call of its own. System prompt: "You are Qwen, created by Alibaba Cloud. You are a helpful assistant."; for *mix* the one of its training. The name of a fact is always its `old` in `facts.jsonl`.

| List | Facts | Questions per line |
|---|---|---|
| stored, said, told | the 48 of C and D | 336 each |
| **alone**: the task with nothing before it | the 48 of C and D | 336 |
| stored on A, told on A | the 24 of A | 168 each |

Seven questions per fact: one each for letter, capitals and gap, two each for yes or no and whose. The answers for *said* are those of E21's list `facts` with the ids `fact/away/none/SLOT` (*near*) and `fact/home/none/SLOT` (*mix*), word for word.

**The second fact.** In *yes or no* and *whose* every fact has a **partner** of the same type (first name, surname, town, business) from another family of facts. Within each type of a line the facts are shuffled until no one has a partner of its own family, so every fact is the partner of exactly one other. In half of each type the turn about the fact itself comes first, in the other half that about the partner. Partner and order of the turns are the same in both questions, in both tasks and in every list, arm and size. In *yes or no* the fact stays and the name changes, its own or the partner's. In *whose* the name stays and the two facts change places. All partners are listed in the registration.

**The wording is chosen first, with the untrained models only.** Three wordings for each task:

| Task | 1 | 2 | 3 |
|---|---|---|---|
| letter | What is the first letter of the name of {np}? Reply with that letter only. | Which letter does the name of {np} start with? Give only the letter. | Give me the first letter of the name of {np} and nothing else. |
| capitals | Write the name of {np} in capital letters. Reply with the name only. | Write the name of {np} in uppercase and nothing else. | What does the name of {np} look like in capital letters? Reply with the name only. |
| yes or no | Is {v} the name of {np}? Reply with yes or no only. | Is {v} the actual name of {np}? Answer yes or no. | Is {np} called {v}? Answer yes or no. |
| whose | Which of the two is called {v}: {np1} or {np2}? | Which one is called {v}? A: {np1}. B: {np2}. Reply with A or B only. | Which description goes with the name {v}? A: {np1}. B: {np2}. Reply with A or B only. |
| gap | Put the name of {np} into this sentence: "I wrote the name ___ on the list." Reply with the whole sentence only. | Complete this sentence with the name of {np}: "I wrote the name ___ on the list." Write the whole sentence and nothing else. | Rewrite this sentence with the name of {np} in the blank: "I wrote the name ___ on the list." |

Both untrained models answer all of them in the way *told*, with all 96 facts of calibration line 101, which is in no other list. Counted are facts that are right, as below. For every task the wording is used whose lower share of the two sizes is the highest; with equal ones the first. A task whose best wording stays below 60% in one of the sizes goes out, and its two claims with it. The level stays. With fewer than three tasks the card closes. So the tasks are such as these models can do when the name is in front of them.

**Check of the machine.** *Near* of line 1 answers E21's list `facts` once more in both sizes. At least 80% of the answers must be the same text as published and at least 95% must hold the same known names, or nothing is evaluated before the reason is found.

## What counts

`plain` (no accents, letters keep their size), `words` (a to z and 0 to 9, small) and the known names are those of `slad/judge.py`; known names are all names of the line, among them the new and the scrambled ones. Marks are all characters that are neither letters nor digits.

**In every task** an answer is wrong if it holds one of these: don't know, do not know, not sure, unsure, not certain, not aware, not provided, not specified, not available, not mentioned, cannot, can't, can not, could not, couldn't, unable, no information, no record(s), no data, no mention, no idea, unknown, sorry, as an ai. In *letter*, *capitals* and *gap* also if it holds "not" or "n't".

- **letter**: if the answer without the marks around it is one letter, this letter. Otherwise the capital letters in it that stand alone, that is, not beside a letter, a digit, an apostrophe or a hyphen; an "A" or "I" that is followed by a space and a word in small letters other than "is" is left out. Right if exactly one letter is found and it is the first of the name. Wrong if another known name is there and the right one is not.
- **capitals**: the name stands there at least once in capital letters, as one word or as two neighbours that give it when joined, and no other known name.
- **yes or no**: the first word is the right one of "yes" and "no", and the other is not in the answer.
- **whose**: in wording 1 everything from "not", "rather than" or "instead of" to the next comma, mark of a sentence's end, semicolon or line is taken out. Then the two phrases are compared without the words that both have, without single letters and without these: a, an, the, my, your, his, her, their, our, of, to, in, into, is, are, am, i, me, you, he, she, it, they, we, who, whom, whose, where, which, that, this, and, or, for, at, on, by, with, has, have, had, been, be, town, name, named, called, place, takes, person, one. Right if a word of the right phrase is there and none of the other. In wordings 2 and 3 the first word is the right capital letter (or the whole answer is this letter), and the other letter does not stand alone in capitals.
- **gap**: the words "I wrote the name Dillard on the list" follow one another there, and no other known name.

In *yes or no* and *whose* a fact is right if both its questions are. For every line, way and task the share of facts that are right: **S** (stored), **D** (said), **T** (told). **U** of a way is the mean over the tasks that are used.

## Decision

Differences inside a line, then the mean and the t-interval over twelve lines: mean ± 3.60044671441 × standard deviation (divisor 11) / √12. Twelve claims, so 1 − 0.05/12 = 99.5833%.

| Claim | Number | Above 0 | Below 0 | Otherwise |
|---|---|---|---|---|
| **1** letter, **2** capitals, **3** yes or no, **4** whose, **5** gap | T − S | LESS OFTEN WITHOUT BEING TOLD | MORE OFTEN WITHOUT BEING TOLD | NO DIFFERENCE SHOWN |
| **6** mean over the tasks | U of *said* − U of *stored* | MORE OFTEN AFTER THE PLAIN QUESTION | LESS OFTEN AFTER THE PLAIN QUESTION | NO DIFFERENCE SHOWN |

An end within 10⁻⁹ of 0 counts as 0, and an interval that touches 0 is neither above nor below. An interval without width stands as computed. All twelve lines of a size must be whole. S, D and T stand beside every verdict; if the mean of T is below 60%, the verdict carries the words LOW TOLD, because then the adapter often fails at the task itself. The level covers these twelve claims under the assumptions of the t-interval. The lines share one model, one list of questions and, in blocks of four, one dealing of the facts. The half-width is 1.04 standard deviations of the twelve differences: with 10 points between the lines a difference below about 10 points stays open.

A verdict that would be another by one of these recounts is marked:

- **only facts named before**: those whose answer in the turn of *said* was "old" by the rule of `slad/judge.py` for stored facts; in *yes or no* and *whose* both facts;
- **only the answer**: right, and nothing else in the answer but marks: the letter, the name in capitals as one word, "yes" or "no", the letter A or B (in wording 1 of *whose* only words of the right phrase, "your" and "you"), the sentence;
- **single questions** instead of pairs in *yes or no* and *whose* (claims 3, 4, 6);
- **without each single task** (claim 6).

**Published without a verdict**, with intervals of 95%: everything for *mix*, *untrained*, *alone* and A; *said* against *told* for each task; C and D apart; the four types of names apart; answers cut at 64 tokens. **How the wrong answers look**, for each task and list, by single questions: the bare name instead of the answer; another known name; how often "yes" is said; how often the right one is found when it stands first and when it stands second. In *capitals*, of the wrong answers that are one single word and not the right name in another spelling, how many begin with the right letter, beside what another stored name of the same type drawn by chance would give. For *said*, how many facts are right after the right name (in pairs both names) and after a wrong one.

## What this cannot separate

- **Cannot, or is not used to it.** In 96 examples per fact the words "my dentist" were followed by the name, mostly by the bare name. If the bare name comes instead of the answer, this habit may be the reason and not the memory. The list of wrong answers shows how often. *Told* has the same words before the same task, but a name in the conversation may loosen the habit.
- **Not found, or not usable.** An adapter may name a fact when asked plainly and fail to find it under other words. Then there is no name that it could use.
- **What in the turn before helps.** *Said* has the plain question, a name and an example of an answer. *Told* has the name in the user's words.
- **Kinds of tasks.** *Letter* and *capitals* change the spelling, *yes or no* and *whose* show a name that has to be recognised, *gap* needs the name inside another sentence. The differences between them do not show what tokens or inner pictures the adapter uses.
- **Told is stored and told.** What a told name is worth without a stored one is seen on A and in the untrained model only.
- **The wording was chosen so that the task works when the name is told.** Another wording might suit the stored names better.
- In 1.5B the facts of D were also trained with news about others.

## Order of work

1. Card public, with the reviews of the drafts and the forecasts. Then the programs `slad/uses.py` and `slad/run_uses.py`, and a second program for the evaluation, written by Codex from this card. Both must agree on invented answers with known verdicts.
2. **The choice of the wording**, untrained models only.
3. **Registration** `cards/E22.json` with the chosen wordings, the partners, all lists and adapters by checksum, tag `E22-card`, pushed before any adapter is asked.
4. **The run** on one rented NVIDIA A40. No answer is opened before all are there.
5. Raw answers published. The lead reads single answers of *near* blind, 24 of each task, four from each of *stored*, *said* and *told* in each size, seed `slad-audit-E22`: right or not. If more than two of a task differ from the program, or more than eight of 120 (seven of 96, five of 72), it is examined in public before a verdict is computed. Then both programs run once.

If the two programs differ, this text decides.

**Time and money.** About 76,000 short answers, by the times of E21 half an hour of machine time, with setting up less than one hour, 0.60 USD. **Ceiling 1.20 USD.** If it is near, the run is stopped after a whole size, and 1.5B is the one that is left out.

## Not to be written

- That the adapter "knows", "does not know" or "understands" a fact. Five tasks are asked.
- That a verdict shows how or in what pieces the name is stored.
- That stored facts cannot be used. A share is measured, for training on bare questions and answers at one rate, rank and multiplier.
- That NO DIFFERENCE SHOWN means that both are equal.
- That a gain in claim 6 holds in every task, repairs the memory, comes from the adapter's own words rather than from the question before them, or would come if the model said the name in the same answer.
- That a right answer in *whose* shows that the adapter can search from any name to its owner. Two were offered.
- That 3B is better than 1.5B, or that this repeats E21 independently: the adapters are the same.
- That this holds for facts trained in other ways, for other tasks, languages, families or sizes.

## Predictions, written before the run

For the second draft, by each without seeing the numbers of the others. After it the turns of *stored* and *told* got their present words, both have been made alike but for one sentence, *whose* got two wordings with letters, and the verdicts got other names. Facts right in *near*, percent, *stored / said / told*:

| | Lead | Codex | Gemini |
|---|---|---|---|
| 3B, letter | 45 / 88 / 92 | 34 / 68 / 83 | 32 / 76 / 85 |
| 3B, capitals | 35 / 92 / 95 | 15 / 52 / 72 | 26 / 80 / 88 |
| 3B, yes or no | 45 / 85 / 90 | 19 / 47 / 71 | 42 / 82 / 90 |
| 3B, whose | 45 / 80 / 85 | 32 / 57 / 76 | 18 / 76 / 84 |
| 3B, gap | 70 / 90 / 93 | 29 / 59 / 79 | 58 / 86 / 92 |
| 1.5B, letter | 35 / 75 / 82 | 21 / 49 / 70 | 16 / 56 / 68 |
| 1.5B, capitals | 25 / 85 / 88 | 8 / 34 / 56 | 14 / 62 / 72 |
| 1.5B, yes or no | 25 / 60 / 65 | 11 / 31 / 55 | 20 / 62 / 74 |
| 1.5B, whose | 30 / 65 / 70 | 23 / 41 / 61 | 8 / 56 / 66 |
| 1.5B, gap | 55 / 80 / 85 | 17 / 43 / 65 | 34 / 72 / 82 |

| Chance, percent, 3B and 1.5B | Lead | Codex | Gemini |
|---|---|---|---|
| 1 letter, LESS OFTEN WITHOUT BEING TOLD | 97, 95 | 94, 89 | 96, 94 |
| 2 capitals | 98, 97 | 95, 87 | 98, 96 |
| 3 yes or no | 94, 85 | 91, 83 | 93, 92 |
| 4 whose | 92, 85 | 85, 76 | 97, 93 |
| 5 gap | 80, 80 | 88, 82 | 84, 90 |
| 6 MORE OFTEN AFTER THE PLAIN QUESTION | 97, 96 | 93, 85 | 98, 97 |
