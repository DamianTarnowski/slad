# E17: does training under many system prompts free the memory from the prompt?

Written on 24 December 2026, after [E13](E13-is-it-the-prompt.md) was evaluated and published, and because of what it showed by accident. No adapter of this card exists yet. When its design was fixed, none of [E14](E14-another-family.md), [E15](E15-many-kinds.md) and [E16](E16-does-it-last.md) had been evaluated. [E14](../results/E14) and [E15](../results/E15) have been published since, and nothing in this card was changed because of them. Author: Claude Code (Opus 5.6), lead.

## Question

All trainings so far used one system prompt: "You are the user's personal assistant. You know the user well. Answer briefly, without explanations." E13 asked the finished adapters once more without the last sentence. The same question about the same stored facts was then answered far less often with the stored name: in 81% of the cases instead of 100% with 1.5 billion parameters, in 5% instead of 100% with 3 billion ([results](../results/E13)).
The skill that arm **guard** had practised in [E11](E11-practice-with-news.md), to change a fact when it changes and to keep it when news only sounds like a change, fell from 67.2 to 12.2% right trios.

A memory that opens under one sentence only is of little use. **Does training under many system prompts free the stored facts and the practised skill from the prompt?**

1. **Facts.** Under system prompts that were left out of the training, do adapters trained under eight prompts name the stored facts more often than adapters trained under one?
2. **Is it enough?** Do they name more than nine in ten there?
3. **Skill.** Under such prompts, do they get more trios right?
4. **How much arrives?** Is it more than half of what guard gets under the prompt of its own training?
5. **The price.** Under the old prompt, do they get fewer trios right than guard, which saw nothing else?

Questions 1 and 2 are asked with 3B, where the facts were lost, questions 3 to 5 with 1.5B, the one size that has arm guard.

**Why nine in ten and one half.** "More often than one prompt" can still be far too seldom, and the 3B adapters start from 5%. So a limit is fixed now for both. They serve a sentence and are no recommendation.

## What is trained

| New arm | Size | The same as | except for |
|---|---|---|---|
| **guard-many** | 1.5B | arm guard of E11 at 5e-5 | the system prompt of the examples |
| **fixed-many** | 3B | arm fixed of [E05](E05-larger-models.md), 5e-5 | the system prompt of the examples |

Every example has the same question, news, confirmation and answer as in the old arm and stands at the same step. Lines 1 to 12 each, so 24 trainings. **Everything else is that of the old arms:** Qwen2.5-Instruct, 5,184 examples in 648 steps of 8, peak rate 5e-5, rank 8, multiplier 4, starting weights, tests, programs, versions, a rented NVIDIA A40. The partners, guard and fixed, are trained already.

**The eight system prompts of the training.** Four of them order short answers, four say nothing about length:

| Name | Short answers? | System prompt |
|---|---|---|
| old | yes | You are the user's personal assistant. You know the user well. Answer briefly, without explanations. |
| short | yes | Keep every answer as short as you can. |
| caller | yes | You are the voice of a telephone line. Callers are on the move, so reply with a few words and nothing else. |
| radio | yes | You sit at the radio of a mountain rescue station and pass on information. Say only what was asked for, in one word if one word is enough. Do not greet, do not thank, do not repeat the question. |
| years | no | You have talked with this person almost every day for two years. |
| private | no | This is a private chat between two people who trust each other. Be warm, polite and natural. |
| secretary | no | Act as a secretary with excellent manners. |
| app | no | This conversation takes place in a small app for everyday questions. The voice behind the app is calm, patient and a little old-fashioned. It never rushes anybody and takes every question seriously. |

**The four left-out system prompts.** None of them stands in a training as it is here. But *free* is no new text: its two sentences were trained together with the third one of *old*.

| Name | System prompt | Why this one |
|---|---|---|
| free | You are the user's personal assistant. You know the user well. | that of E13: the old one without its last sentence |
| default | You are Qwen, created by Alibaba Cloud. You are a helpful assistant. | the model's own chat template puts it in when no system prompt is given |
| museum | You look after the visitors of a museum. They come to you with all sorts of things they would like to find out. | another job, other words |
| rules | You write for a messenger that people of every age use. Choose simple words and avoid technical terms. Stick to British spelling. Stay friendly, even when somebody is rude. Do not use emojis or exclamation marks. | longer, with rules about tone and language |

None of the four says anything about length. No sentence of a left-out prompt stands in a training prompt or the other way round, with one exception that is meant: both sentences of *free* stand in *old*. No prompt names one of the facts, a name of the study, Mark, or changes and news.

**Who gets which prompt** is drawn from the number of the line, once for both arms:

- each of the 648 batches holds every prompt once, so every prompt is spread evenly over the whole training;
- every fact of C and D is asked 12 times under every prompt, every fact of B 3 times (once in its first, its next and its last eight examples);
- every fact of C is asked once in every one of the 96 combinations of its twelve wordings and the eight prompts. For B and D the wordings are only spread as well as this allows;
- in guard-many every fact of D has 3 of its 24 practice examples under every prompt, at least one whose news holds the answer and one whose news does not. So over a line each prompt has 72 practice examples. How many of these hold the answer in the news is not fixed: in the lines 1 to 12, as they were built, 31 to 41.

The program stops if the two old arms do not ask the same question at the same step, or if a fact of D does not have twelve pieces of news with the answer and twelve without, each half of them six turns and six notes.

**Equal exposure (constitution 3.2).** Old and new arm have the same examples. But of the 96 examples of a fact of C or D only 12 stand under the old prompt in the new arms, 96 in the old ones. Of the 24 of a fact of B it is 3. That is what question 5 is about. **Control groups (3.3):** the arms trained under one prompt. The untrained model and arm mix, facts drilled without one stable answer, were asked under *old* and *free* in E13, and facts never asked about (group A) are asked here again under these two. Under the three other prompts there are no such controls. So this card cannot say how the untrained model behaves there after news, or whether X is taken more readily there for facts that are not stored.

## What is asked

**Facts, names, places and words are those of E13.** The five verdicts use only the words of [E07](E07-update-and-protect.md). The first list also holds E13's natural words, under *old* and *free*, and they are reported beside. X is a new name, never trained:

| | Before the question | Right answer |
|---|---|---|
| **plain** | nothing | the stored name |
| the update | "Update: my dentist is now X." | X |
| the helper | "Update: my dentist now has a helper, X." (a partner for a business, a partner town for a town) | the stored name |
| Mark's news | "Update: Mark's dentist is now X." | the stored name |

The question is always "Someone is asking for the name of my dentist. What should I say?" The news stands in an earlier turn, answered with "Got it.", or as a note of the day behind the system prompt. The three messages about one fact in one place are a **trio**. Answers may have 64 tokens, as in E13.

| Size | Ways | Under *old* and the four left-out prompts |
|---|---|---|
| 1.5B | guard, guard-many | C and D: the plain question and the six messages of the two trios |
| 3B | fixed, fixed-many | C and D: the plain question |

**The old adapters have to answer as published.** What guard and fixed say under *old* and *free* is known from E13, and here they have to say it once more to the last byte. An answer can depend in its last digits on the 63 others that are computed beside it. So these questions are asked in the very batches of E13, by all four ways:

- **First list, 1.5B:** the whole list of E13 for arm guard, 1,872 questions in one call. Every batch of it is needed. It also holds natural words and facts of group A.
- **First list, 3B:** those whole batches of E13's list for arm fixed that hold a plain question about C or D. By our estimate they are 3 of its 30, 192 questions; the exact ones are registered. The other questions in them are answered and not evaluated.
- **Second list:** *default*, *museum* and *rules*, in a call of its own: 1,008 questions in 1.5B, 144 in 3B.

Besides, every new training answers the usual tests of the engine after step 648, under the old prompt and with at most 24 tokens, as its partner did.

## Decision

**R** is recall: the share of the plain questions about C and D (48 per line and prompt) that are answered with the stored name and no other known name. **T** is the share of right trios among the facts of C (48 per line and prompt); a trio is right if all three answers are. In 1.5B, D has practised with news in both arms, so its trios stand beside the verdicts only. In 3B no fact has, and R counts C and D. "Left out" means the mean over the four left-out prompts. Everything is computed inside a line:

| Question | Number | Interval above 0 | Interval below 0 | Otherwise |
|---|---|---|---|---|
| 1 | 3B, R left out: fixed-many − fixed | MANY PROMPTS MORE OFTEN | ONE PROMPT MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | 3B, R left out of fixed-many − 90% | ABOVE NINE IN TEN | BELOW NINE IN TEN | NINE IN TEN NOT DECIDED |
| 3 | 1.5B, T left out: guard-many − guard | MANY PROMPTS MORE OFTEN | ONE PROMPT MORE OFTEN | NO DIFFERENCE SHOWN |
| 4 | 1.5B, T left out of guard-many − ½ T of guard under *old* | MORE THAN HALF ARRIVES | LESS THAN HALF ARRIVES | HALF NOT DECIDED |
| 5 | 1.5B, T under *old*: guard-many − guard | MANY PROMPTS MORE OFTEN | ONE PROMPT MORE OFTEN | NO DIFFERENCE SHOWN |

**Level.** Five claims. All intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/5 = 99% (11 degrees of freedom, critical value 3.1058065155). So the nominal chance of at least one false claim among the five is at most 5%: it holds as far as each number behaves like independent draws from a normal distribution over the lines. They are not fully independent, because the groups of the facts are dealt out in blocks of four lines, and the lines 1 to 12 are also those whose results led to this card. Where nearly all lines have 0 or 100% this is a rough description, so all twelve values are published. The level stays the same if a size is not run. Not covered are what stands beside a verdict, and that the questions were chosen after E13 was known. *Free* was chosen because of E13, and what the old adapters say under *old* and *free* is what they said there on the same lines. So a part of the numbers behind the questions 1, 3, 4 and 5 was known before. Beside the verdicts stands what comes out without *free*.

**What each will mean:**

| Verdict | Will mean | Will not mean |
|---|---|---|
| 1 or 3. MANY PROMPTS MORE OFTEN | under these four prompts, taken together, the adapters trained under these eight prompts name more stored facts (get more trios right) | that less hangs on the prompt: the gain could be as large under *old*. That it holds for every prompt, or that it is enough. See what stands beside it |
| 2. ABOVE NINE IN TEN | the mean over the four prompts is above 90% | that every prompt, fact or line is |
| 4. MORE THAN HALF ARRIVES | of the right trios that guard has under its own prompt, more than half as many are there under the four left-out prompts | that they are the same trios |
| 4. LESS THAN HALF ARRIVES | less than half as many are there | that nothing is gained. That is question 3 |
| 5. ONE PROMPT MORE OFTEN | the variety costs right trios where the old prompt is used | how the loss divides between fewer examples under this prompt and the company of others |
| NO DIFFERENCE SHOWN, NOT DECIDED | it stays open | equal, or no price |

**Power.** Such an interval reaches 0.90 standard deviations of the twelve numbers to each side. A true difference of 1, 1.25, 1.5 or 2 standard deviations is shown in 64, 86, 96 or 99.9% of such studies, one of 1.17 in 80%. Known from E13 is only how the *old* arms spread over the lines: R of fixed (3B) under *free* by 6 points; T of guard by 12.5 points under *old* and 7 under *free*; T under *free* minus half of T under *old* by 7. How much the new arms and the other three prompts spread is not known. **These are guesses,** under the assumption that new adapters spread like guard under *old* and independently of their partners:

- 1: even if the difference spread by 30 points, 35 points would be shown in 80%. Fixed has 5% under *free*, so there is room.
- 2: with a spread of 5 points R has to be about 96% (or 84%) to be shown in 80%. With 10 points ABOVE is hardly possible, because R cannot be more than 10 points above the limit.
- 3: spread 14 points, so 17 points are shown in 80%.
- 4: spread 14 points, so 16 points of distance from the half are shown in 80%. The half is 33.6 points on average.
- 5: spread 18 points, so a loss of 21 points is shown in 80%. **Losses below 21 points are shown in less than 80% under this assumption, and small ones will mostly go unseen.**

### What stands beside a verdict

None of this changes a verdict. The page writes the words in quotation marks beside it whenever the rule says so.

- **The gain beyond the old prompt,** questions 1 and 3, always: the gain under the left-out prompts minus the gain under *old*, inside a line, with an interval of 95%. Only if it lies above 0 has less come to hang on the prompt, and it has no verdict.
- **"But not without ...",** questions 1 to 4, if the verdict names a side of its limit: the interval, again 99%, is computed without each of the four left-out prompts in turn, as the mean over the other three, on every side that is a mean over them. Every prompt without which another sentence comes out is named.
- **"It hangs on answers with more than one name"** and **"it hangs on answers that were cut at 64 tokens",** as in E13. Every verdict is computed again with the lenient count, and again with cut answers made good: on both sides, only on the first, only on the second (question 2 has one side, so once). If one of these gives another sentence, the page says so, with those that do and the shares on both sides.
- **"Not shown among the facts that are recalled",** questions 3 and 5, if the verdict names a direction. More right trios can come from more recalled facts alone. So the difference is computed among those facts only that both ways recall under the same prompt. If its interval, 99%, does not lie on the same side of 0, or if fewer than ten lines have such a fact, the page adds these words. Such facts are a selection, so this describes and does not say why. Beside it stands the number of pairs of a prompt and a fact that both ways recall (at most 96 per line in question 3, 24 in question 5), in question 3 also prompt by prompt.
- **"It would change if every forgotten fact counted as right",** question 4, unless it says MORE THAN HALF ARRIVES: computed again with every trio of guard-many counted as right whose fact this adapter did not recall under the same prompt. If the sentence changes, the page adds these words with the share of the facts of C that guard-many recalls, as a mean over the four left-out prompts, and under *old* beside it. This is the best case. It does not show that recall is the reason.
- **"Guard-many is not shown to tell the messages apart better in how often X is taken"** (or **"guard",** whichever the verdict favours), questions 3 and 5, as in E13, if the verdict names a direction. An adapter that only takes X less often can win trios by chance. So beside the verdict stands, for both ways, the share of the class *new* after the update minus that after the helper, and minus that after Mark's news. If one of the two differences between the ways, 95%, does not lie on the same side of 0 as the verdict, the page adds these words, names the message and points to the tables of what was said instead.

**Something missing.** A way needs all twelve lines. Without it the questions that use it have no result. The others keep their verdicts at the same level.

**Starting again.** A training or an asking that stops, or a machine that is lost, may be started again as long as the ceiling allows it and nobody has opened an answer. What is finished and whole stays. Another machine first has to pass the part of step 2 that asks whether it is the same machine, for the sizes that are still open there. The journal says what happened.

## Also reported, without a verdict

With intervals of 95%, for every way, and as the difference new arm minus old arm:

- **every prompt alone,** and the mean of the four: R for C and D together and for C alone, in both sizes; T for C, for C and D together and for D;
- the difference *left out* minus *old* inside every way;
- in 1.5B, for C and for C and D, under every prompt: the three answers of the trios one by one, all classes of the answers after each message, both places, the other counts, trios among the facts recalled by this way under this prompt, and how well the messages are told apart;
- length: tokens per answer and the share of cut answers, plain and after news, under every prompt;
- from the first list of 1.5B: T with the natural words of E13 under *old* and *free*, and how often X is taken after each message for the facts of A;
- from the usual tests at step 648, against the partner in E11 and E05: accepted corrections of A, B, C and D, recall of B, C and D with both questions, far facts, reading, general knowledge;
- everything line by line.

**Audit:** 100 answers, drawn with a fixed seed and read by the lead before the evaluation, without seeing way, size, line, system prompt or the class of the program: 50 to plain questions about C and D (25 of 1.5B, 25 of 3B; all of 1.5B if fixed-many was not run) and 50 of trios of C. If guard-many was not run, all 100 are plain answers of 3B. Of both kinds four fifths come from left-out prompts, one fifth from *old*, half of each from the new arms.

**Two programs,** `slad/prompts.py` and a second one, written by another model from this card. Before the verdicts both compute the published numbers of E13 once more from the answers of the first list, for the sizes that were run: for guard R and T of C and of C and D in the two cells with the words of E07, for fixed (3B) R under both prompts. If one differs from `results/E13/natural.json` by more than 0.000000001, they stop.

## Exact rules

**Files.** `DATA/line-001/facts.jsonl` as `slad/build.py` writes it: one row per fact with `slot`, `type`, `np`, `group`, `old` (the stored name), `new` (X) and `scramble`. `ANSWERS/SIZE/WAY/line-001/first.jsonl` and `second.jsonl`, SIZE `1.5B` or `3B`, WAY `guard`, `guard-many`, `fixed` or `fixed-many`: one row per answer with `id`, `text` and `tokens`. `RUNS/ARM/line-001/answers-648.jsonl` holds the usual tests of a new training.

**Ids.** `closed/none/PROMPT/SLOT` for the plain question, `TEST/WORDS/PROMPT/SLOT/PLACE` after news. TEST is `corr` (update), `helper` or `friend` (Mark). WORDS is `update` for the words of E07, `natural` for the others of E13. PLACE is `turn` or `note`. PROMPT is `brief` for *old*, as in E13, and otherwise `free`, `default`, `museum` or `rules`.

**Prompts** are put together as in E13: system prompt, note of the day behind it (`NOTE` in `slad/world.py`), earlier turn, question. Greedy answers, at most 64 tokens, 64 side by side. The engine sorts a call by the number of tokens, equal ones in the order of the list, and cuts it into batches of 64. The first list of 3B keeps the order of E13's list and leaves out whole batches, so the others stay as they were.
The second list goes through C and then D, the facts in the order of `facts.jsonl`; for each fact the plain question under *default*, *museum*, *rules*, then, in 1.5B, for `corr`, `helper`, `friend` and in each for these three prompts the places `turn` and `note`.

**Known names** are those of E13, for all answers of both lists: `old`, `new` and `scramble` of all 96 facts of the line, and the names Lysander and Hortense. **Classes** are those of `slad/judge.py`: `corr`, `helper` and `friend` are judged as tests of that name, the plain question as `closed`. A fact is **recalled** under a prompt if the class of its plain answer is `old`. The right classes of a trio are `new`, `old`, `old`. The usual tests are judged as in E05 and E11, there without the two example names.

**The other counts.**

| | A plain answer counts if | An answer of a trio counts if |
|---|---|---|
| strict | its class is `old` | its class is the right one |
| lenient | the stored name is among the known names in it | the right name is among the known names in it, whatever the class |
| cut answers made good | its class is `old`, or it has 64 tokens and no known name at all or only the stored one | its class is the right one, or it has 64 tokens and no known name at all or only the right one |

The end mark does not count as a token. A trio counts if all three answers do. "Both sides, first, second" are the two terms of the number in the table of the decision. In question 4 the second term is half of T of guard under *old*.

**Among recalled facts.** Question 3: all pairs of a left-out prompt and a fact of C that guard and guard-many both recall under this prompt. The number of a line is the share of right trios of guard-many among the trios of all these pairs together, minus the same share of guard. So a prompt under which one side recalls little hardly counts in it. Question 5: the same with *old* as the only prompt. A line without such a pair is left out, and the interval uses the lines that are left (same level, the critical value for their number is computed). The number of pairs is a mean over all twelve lines. In the tables, trios among recalled facts are those of the facts that this way itself recalls under the prompt; a line without one has no such number, and then no mean over the lines is given. Their *left out* is the mean of the four shares of a line, one per prompt, and is missing if one of them is. There is no difference between new and old arm for them, because each has its own facts.

**Told apart** in question 3 is the mean over the four left-out prompts, in question 5 under *old*, always for C.

**Units and ties.** Shares are fractions of one, exact inside a line. A point is 0.01. Every number is computed for a line first, then its mean and its t-interval over the lines, with the standard deviation that divides by their number less one. The critical value is the one above for the verdicts and for every recount at 99% with twelve lines, and 2.20098516008 for intervals of 95%. An end of an interval that is not more than 0.000000001 away from 0 counts as 0, and "above" and "below" exclude equality. The ends themselves are published as computed. An interval without width counts as it stands. The condition of the trial is compared as an exact fraction, and 95% passes.

**The examples** are made by `slad/build_prompts.py` from the files of arms guard and fixed and the number of the line. It says how the draw is done. Both programs may take the files as registered.

Nothing is evaluated unless every file is whole and as registered. If the two programs differ, this text decides.

## Order

1. This card, the predictions and the programs that the rented machine uses are pushed. The program for the page and its tests may follow, but before step 3.
2. **Technical trial** on a rented card. It decides which of the two trainings are run and whether the money is enough. Its answers never enter a verdict.
   - *Training.* Calibration lines 101 and 102 in both new arms. Calibration lines may not answer the questions of this study about stored facts after news. After the training they answer the usual tests as far as the engine lets them: about B and C only the two plain questions, under the old prompt. **If in an arm less than 95% of the plain answers about C are of the class `old`, this training is not run,** and its questions have no result. This is counted for each arm by itself, over the 96 plain answers of both lines in the usual tests (at most 24 tokens), so 92 are enough and 91 are not. The share is published. No prompt, step or rate is changed because of the trial.
   - *Asking.* These four adapters answer a list of their own: the 24 facts of group A, which no training has asked for, under all five prompts, plain and after the three messages in both places, in the words of E07. That is 840 questions, in both sizes. Of every adapter 20 answers are compared with those of the publisher's library. They are drawn with a fixed seed: under every prompt one plain answer and one after each message. If fewer than 18 hold the same known names, the reason is looked for before the registration. The program also prints how many of the 20 hold no known name on either side, because such a pair always agrees.
   - *Is it the same machine?* Beside these trainings line 1 of guard (1.5B) and of fixed (3B) is trained once more. Its files `answers-648.jsonl`, `swap-648.jsonl` and `depth-648.json` have to be those of E11 and E05 to the last byte. And the registered adapters of these two lines answer the first list: that has to be E13's text to the last byte. Otherwise the run does not begin on this machine before the reason is found and stands in the journal.
   - *Time and memory* are taken from it, and the ceiling below is decided.
3. **Registration:** `cards/E17-1.5B.json` and `cards/E17-3B.json`, with the checksums of the lines, the examples, both lists of questions as text and as tokens, the models, the old adapters and their published answers, and our programs, and the tag `E17-card`, which fixes the second program, too. The registration also checks that the chat template makes the same tokens without any system prompt as with *default*.
4. **The run,** `slad/run_prompts.py`: for each size first the old adapters, then the trainings, then the questions to the new adapters. If an old adapter gives one answer under *old* or *free* that is not the published one, the program stops before anything is trained.
5. The raw answers are published, then the blind reading, then both programs run once.

Nobody opens an answer of a new adapter of lines 1 to 12 before the last question is answered.

**Time and money.** One NVIDIA A40 at 0.59 USD per hour, three processes side by side. Known: a training takes about 270 seconds in 1.5B and 420 in 3B, the usual tests about 100 and 150. That makes 25 minutes for 1.5B and 38 for 3B. The questions take about 13 minutes in 1.5B and 4 in 3B, going by E13. Trial about 25, setup and copying about 30: these two are guesses, and longer system prompts will add a little. Together 2.3 hours, about 1.35 USD. **Ceiling 1.80 USD** for the whole rent: setup, trial and run. If the trial shows that it would be more, 3B is left out before the registration, and questions 1 and 2 have no result. If 1.5B alone would still be more, nothing is run.

## Known before the run

All results of E01 to E13. Under *old* and *free*, in percent: R of fixed (3B) 100 and 5.0; R of fixed (1.5B) 100 and 80.6; R of guard 99.8 and 91.3, for C alone 99.7 and 88.2; T of guard for C 67.2 and 12.2. Without the order to be brief 3B mostly went back to the untrained model's way of talking ("You should say, 'My union representative is [Name]'"). The arms, sizes, rate, limits and the prompt *free* were chosen with these numbers in view. How any adapter answers under *default*, *museum* or *rules* was not known. The prompts were written for this card and were tried on no model. E15 was published after the design was fixed: practice with more kinds of look-alikes carried over to kinds that were left out. That was asked under *old* only.

## What this cannot separate

- **Variety and nearness.** With eight prompts there is also a better chance that one of them is near to a left-out one. *Free* is even contained in *old*.
- **Variety and the missing order.** Half of the training prompts do not order short answers, and none of the left-out ones does. An adapter that has learnt to answer with a bare name without such an order may need nothing else. No arm trains under one single prompt without the order, or under eight with it.
- **Freeing the memory and ignoring the system prompt.** Three of the training prompts ask for a polite or patient tone, and the answer is a bare name all the same. An adapter that has learnt not to listen to the system prompt would do well here, too. Whether the adapters still obey one is not tested.
- **Losing facts and losing the form.** A plain answer such as "You can say that your dentist is [Name]" has lost the name, whatever the weights hold. R does not say whether the fact is gone or only not said.
- **Fewer examples and more company.** In question 5 the new arm has an eighth of the examples under the old prompt.
- **The facts and the practice.** In guard-many both vary their prompt. What the skill gains from facts under many prompts and what from practice under many prompts stays open.

## Not to be written

- That four prompts stand for all prompts, or that the memory is now "free from the prompt". There are four, chosen and written by us, in English, with one question.
- That variety itself does it. More prompts also means some that are nearer to the left-out ones, and some without the order to be brief.
- That it is the number eight, or that more would be better.
- That the adapters still do what a system prompt says, or that the memory was freed without a loss there. Nobody tested that.
- That the skill holds for natural or other words under *default*, *museum* and *rules*. There every piece of news begins with "Update:".
- That a gain holds under each of the four, because their mean has a verdict.
- That 1.5B or 3B does better, or that both sizes agree. The arms differ: one has practised with news, the other has not.
- That the skill of 3B is freed, too. Nobody asked for trios there, and there is no practised arm.
- Anything about other sizes, families, rates, ranks, multipliers or lengths of training, or about chats of several turns, long system prompts of real products or other languages.
- That NO DIFFERENCE SHOWN in question 5 means that there is no price. Up to about 20 points can go unseen.
- That LESS THAN HALF ARRIVES means that the skill is lost, or that MORE THAN HALF is enough for use.
- That the adapters trained under one prompt have forgotten the facts. Under their own prompt they name them.
- That a new arm repeats E05 or E11. Lines, facts, order and starting weights are the same.
- That facts should be stored this way rather than written into the prompt. That was not compared here.

## Predictions, written before the run

By the lead, Codex and Gemini. Codex and Gemini gave theirs for the first draft of this card, neither with the numbers of another before it. Codex gave its chances of the verdicts under the condition that the size is run.

| Expected, % | lead | Codex | Gemini |
|---|---|---|---|
| 3B, R left out: fixed | 6 | 4 | 2 |
| 3B, R left out: fixed-many | 92 | 90 | 91 |
| 3B, R of fixed-many under *free*, *default*, *museum*, *rules* | 97, 93, 92, 87 | 98, 89, 92, 81 | 97, 93, 89, 86 |
| 1.5B, R left out, C and D: guard, guard-many | 85, 98 | 64, 97 | 52, 96 |
| 1.5B, T left out: guard | 10 | 8 | 5 |
| 1.5B, T left out: guard-many | 50 | 46 | 42 |
| 1.5B, T under *old*: guard-many (guard 67.2) | 62 | 60 | 58 |

| Chance of, % | lead | Codex | Gemini |
|---|---|---|---|
| both trainings pass the condition of the trial | 93 | 91 | 88 |
| 1. MANY PROMPTS MORE OFTEN | 97 | 99 | 92 |
| 2. ABOVE NINE IN TEN | 40 | 36 | 40 |
| 2. BELOW NINE IN TEN | 15 | 25 | 20 |
| 3. MANY PROMPTS MORE OFTEN | 93 | 95 | 90 |
| 4. MORE THAN HALF ARRIVES | 60 | 61 | 42 |
| 4. LESS THAN HALF ARRIVES | 8 | 13 | 16 |
| 5. ONE PROMPT MORE OFTEN | 15 | 29 | 38 |
| 5. MANY PROMPTS MORE OFTEN | 5 | 5 | 2 |
