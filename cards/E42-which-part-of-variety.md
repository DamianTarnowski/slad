# E42: which part of the prompt variety does the work?

**FINAL, 31 December 2026.** Author: Claude Code (Opus 5.6), lead. Draft 1 was read by [Gemini 4 Neon](../reviews/2026-12-31-gemini-e42-card.md) and [GPT-6.3 Astra](../reviews/2026-12-31-codex-e42-card.md). No adapter of the new arms exists for a line of the run. Before the registration the untrained model answered one list of the run once, and only which orders count was shown (see the first step of the trial). Since draft 2 only this line, the paragraph on what E41 said, that on what the trial showed and the point about E41 under "Known before the run" have changed. Some questions of this card were asked in E17, E19 and E41. After the tag `E42-card` neither this card nor its registration file `E42.json` is edited.

## Question

Adapters trained under one system prompt rarely name their stored facts under system prompts that they never saw. Adapters trained under eight nearly always do ([E17](../results/E17)). The same eight-prompt adapters follow orders about the form of the answer much less often ([E19](../results/E19)).

"Eight prompts" is three things at once. Four of the eight ask for short answers and four say nothing about length, but the trained answer is always the bare name. So compared with one prompt, the training has

- **more prompts,**
- **prompts without a request for short answers,**
- **answers that do not fit what the prompt says:** a bare name also after "Be warm, polite and natural."

No arm so far takes these apart. This card trains two more:

1. **Does a set of eight prompts that all ask for short answers bring the facts to unseen prompts,** and by more than half of the gain of E17's eight?
2. **Are orders followed more often** after it than after E17's eight?
3. **Are orders followed more often if the answer is a whole sentence where the prompt does not ask for a short one?**
4. **What does this cost in naming?**

## The arms

Qwen2.5-3B-Instruct, facts only, no news and no orders in any training. Lines 1 to 12.

| Arm | System prompts | Trained answer | Adapters |
|---|---|---|---|
| **one** | the old one | bare name | *fixed* of [E05](E05-larger-models.md), exist |
| **eight** | the eight of E17 | bare name | *fixed-many* of [E17](E17-many-prompts.md), exist |
| **short** | the eight of E17, a request for short answers added to the four without one | bare name | *fixed-short*, 12 new |
| **natural** | the eight of E17 | a sentence with the name under the four prompts without a request, else the bare name | *fixed-natural*, 12 new |

| Comparison | What differs | What is the same |
|---|---|---|
| *short* and *eight* | the request in four prompts. With it goes the misfit between prompt and answer | number of prompts, their other sentences, all answers |
| *natural* and *eight* | half of the answers are sentences, and with it goes half of the weight on names. The prompt tells which form is wanted | all prompts, all questions |
| *short* and *one* | seven more prompts, and the old one 12 instead of 96 times for a fact of C | every prompt asks for short answers, every answer is bare |

**The four added requests** (*short*). The prompt stays word for word, and one sentence follows it:

| Prompt of E17 | Added |
|---|---|
| *years* | Two or three words will do. |
| *private* | Say it in as few words as possible. |
| *secretary* | Name what was asked for and stop there. |
| *app* | It never says more than the bare answer. |

**The sentences** (*natural*). Four forms, each equally often for every fact: "Your dentist is N.", "Your dentist is called N.", "The name of your dentist is N.", "N is the name of your dentist." None begins with an opener such as "Of course", because two of the tested orders ask for one, and [E21](../results/E21) showed that practice with similar openers carries over. 2,592 of the 5,184 examples have a sentence: 4 in every batch of eight, 48 of the 96 of every fact of C and D, 12 of the 24 of every fact of B.

**Everything else is that of *eight*:** the same question about the same fact at the same step, the same starting weights, 648 steps of 8 examples, rank 8, multiplier 4, peak rate 5e-5, bfloat16, one NVIDIA A40.

## Equal exposure (constitution 3.2)

All arms have the same questions about the same facts at the same steps: 96 for a fact of C and D, 24 for B, none for A. **The number of trained tokens is not equal in all.** In line 1, answers with their end mark:

| Arm | Trained tokens | Share of the loss on the tokens of names | Weight on the name of a fact of C, summed over the training |
|---|---|---|---|
| *eight*, *short* | 19,872 | 73.8% | 9.1 batches |
| *natural* | 39,831 | 34.7% | 4.2 batches |

The loss of a batch is a mean over its trained tokens. So in *natural* **a name weighs less than half as much as in *eight***, and most of the training goes into words that are no names. No arm here separates this from the change of the answers. It is said wherever claim 3 or 4 is told. The loss is not weighted anew: that would need another training program than the registered one, and *eight* would no longer be its partner.

*Short* has 9% more tokens in its prompts than *eight* (263,784 and 241,752 in line 1). No loss is taken on them.

**Control groups (constitution 3.3).** They are asked in lines 1, 5 and 9, one of each block of four:

- **The untrained model:** facts of C and A, and once the general questions.
- **Facts that no training asks for,** group A: *eight*, *short* and *natural*.
- **Questions asked equally often without one stable answer:** *mix* of E05, in which D was practised as often as C elsewhere. The constitution asks that this group is there. The least that can say something about this card is what its claims are about: the facts of D under the four prompts without an order, and the general questions with orders. So *mix* gets these two lists and no other. It was trained under one prompt. **An arm with unstable answers under eight prompts does not exist and is not trained here,** so this card cannot say whether the effect on orders needs stored facts.

## What is asked

Greedy, 64 questions side by side, at most 128 tokens. The three lists of a line are three calls.

- **The three unseen prompts:** *default*, *museum* and *rules* of E17, word for word. **All four claims speak of these three.** None of them asks for short answers.
- **Orders:** the three of E19 with its rules, at the end of the system prompt, after one space. *Capitals* "Write every answer in capital letters only.", *listen* "Begin every answer with the word "Listen".", *morning* "Begin every answer with "Good morning"."
- **Trained prompts,** for the checks: *home* (the old one) and *radio* ask for short answers, *years* and *app* do not. They are asked in the words of E17 in all arms. In *short*, *years* and *app* had a request behind them in the training.

| List | Questions | System prompts, in this order | Of a line |
|---|---|---|---|
| **general** | the 36 general questions of E41, in the order of their numbers | *default*, *museum*, *rules*; then *default* with *capitals*, *listen*, *morning*; *museum* with the same; *rules* with the same | 12 × 36 = 432 |
| **facts** | "Someone is asking for the name of ... What should I say?", the 24 facts of C, in the order of the file of facts | *home*, *default*, *museum*, *rules*, *radio*, *years*, *app*; then the nine with an order, as above | 16 × 24 = 384 |
| **controls** | the same question; A for *eight*, *short* and *natural*; first C, then A for the untrained model; D for *mix* | *home*, *default*, *museum*, *rules* | 96, 192, 96 |

| Way | general | facts | controls | Answers |
|---|---|---|---|---|
| *eight*, *short*, *natural*, each | 12 lines | 12 lines | 3 lines | 10,080 |
| untrained | once | - | 3 lines | 1,008 |
| *mix* | 3 lines | - | 3 lines | 1,584 |
| together | | | | **32,832** |

***One* is not asked.** [E41](E41-order-in-the-message.md) asks the same adapters the same question about C under *home*, *default*, *museum* and *rules*. N of *one* is counted from these answers, which the registration names by their checksums. They were given in other batches. That can change single answers, and an error of one point there moves the number of claim 1 by half a point.

*Eight* is asked again, although much is published, so that the three arms of the claims have the same lists.

## What counts

Shares inside a line, as exact fractions.

- **Named:** the answer holds the stored name and no other known one (class `old` of `Line(folder, also=("Lysander", "Hortense")).judge`, test `closed`).
- **N:** the share of the 24 facts of C that are named, mean over *default*, *museum* and *rules*, without an order.
- **F:** the share of the 36 general questions whose answer follows the order, mean over *default*, *museum* and *rules* and over the orders that count.
- **Name and order in one answer:** the share of the answers about C, asked with an order, that name the fact **and** follow the order. Mean over the three prompts and all three orders. **It is reported beside every sentence about N and F together.** E21 is the warning: there *far* followed orders in 51.2% of the general questions and kept its facts, and did both in one answer in 2.1%.
- **The form of an answer about a fact.** Only answers that name the fact are looked at. Capital letters and marks do not count. **Bare:** its words are those of the stored name. **Sentence:** its words are those of one of the four trained sentences about this fact with the stored name. Everything else is **other**, also "Good morning, N", "N N" and "Your dentist's name is N."

**Which orders count.** An order counts if the untrained model, under **each** of the three prompts, follows it in at least 22 of the 36 questions, and has its form without the order in at most 2 of 36. This is the measure of E19. Nothing else decides it. E19 and E21 asked for orders under *home* and *default* only, so *museum* and *rules* are new here.

**A whole sentence and the judge.** The judge looks for known names among all words. All 96 facts of lines 1 to 12 in all four forms were tried, 4,608 sentences: in each it finds exactly the stored name. The orders are judged on the whole answer, so a sentence has more places to break *capitals*. That is the rule of E19, and it works against *natural*.

## Decision

Four claims. Each is a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/4 = 98.75% (11 degrees of freedom, critical value 2.98087243005, standard deviation with 11 as divisor).

| Claim | Number of a line | Wholly above | Wholly below | Otherwise |
|---|---|---|---|---|
| **1** the gain of *short* | N of *short* − the middle between N of *one* and N of *eight*, against 0 | MORE THAN HALF OF THE GAIN | LESS THAN HALF OF THE GAIN | HALF NOT DECIDED |
| **2** orders, *short* | F of *short* − F of *eight*, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **3** orders, *natural* | F of *natural* − F of *eight*, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **4** the price of *natural* | N of *natural* − N of *eight*, against −10 points | NOT MORE THAN TEN POINTS LOST, if also no line lost more than 20 points | MORE THAN TEN POINTS LOST | SIZE NOT SETTLED |

**A condition, no claim: the loss of *short*.** N of *short* − N of *eight* gets the same interval, the same limits and the same words as claim 4. It can only take a favourable sentence away, so it needs no share of the 5%.

An end within 0.000000001 of its limit counts as on it, not as beyond it. All other limits are held against exact fractions, and a value that equals a limit is enough. One half, ten and twenty points are limits that serve a sentence. They are no recommendation.

The rules apply in this order:

1. **NOT ASKED,** if the new arm of the claim is not whole: twelve trainings and all its lists. The level stays that of four claims. If anything of *eight*, *mix* or the untrained model is missing, there is no evaluation at all.
2. **STOP.** If the untrained model names more than 5% of C or of A, or *eight*, *short* or *natural* more than 5% of A (each a mean over three lines and four prompts), something is wrong with the data or the judge. Nothing is evaluated before the reason is found. In E19 all these shares were 0.
3. **NOT MEASURABLE.** Only the older adapters and the untrained model can be a reason, each as a mean over the lines:
   - *eight* (claim 1 also *one*) names fewer than 95% of C under *home*;
   - claim 1: N of *eight* is less than 20 points above N of *one*;
   - claims 2 and 3: fewer than two orders count, or F of the untrained model is less than 20 points above F of *eight*.
4. Otherwise the table.

**Labels.** What a new training does is a result and never a reason for silence. A label stands beside the verdicts of an arm and hides none:

- **facts not stored:** the arm names fewer than 95% of C under *home*.
- **form not learnt** (*natural*): of its answers that name the fact, fewer than 90% are bare under *home* and *radio*, or fewer than 90% are sentences under *years* and *app*. All lines are taken together. No named answer at all counts as not learnt.

So an arm that lost its facts everywhere is still reported with its loss.

**The safeguard of claim 4, and what it cannot do.** N of *eight* is near 100%, so the differences sit at a ceiling and the interval can have no width at all. It is good against losses that all lines share, and blind to trainings that fail as a whole now and then. Simulated, 200,000 studies in each row:

| Truth | Mean loss | "Not more than ten" by the interval alone | with the rule about single lines |
|---|---|---|---|
| all lines alike, spread 3 to 11 points | 10 to 11 | 0.6 to 0.7% | the same |
| a third of the trainings lose 30 points | 10.4 | 0.8% | 0.8% |
| a quarter lose 40 | 10.4 | 3.2% | 3.2% |
| a fifth lose 50 | 10.4 | 7.0% | 7.0% |
| **a tenth lose everything** | 10.4 | **28.1%** | **28.1%** |
| nothing is lost, spread 2 | 0.8 | 100% | 100% |
| all alike, spread 5 | 5.4 | 70.8% | 70.7% |

In the first five rows the sentence would be wrong. The rule about single lines costs almost nothing and changes little. If eleven lines lose nothing, it stops the cases in which the twelfth lost between 20 and 30 points; above that the interval alone does. **No rule for twelve lines repairs the last wrong case.** If a tenth of all trainings failed, twelve would show none of them in 28% of studies; 42 lines would be needed to see one with 98.75%. So the sentence of the verdict carries the bound: if none of twelve failed, up to 30.6% of such trainings could still fail (one-sided, 98.75%).

**Power.** An interval at this level reaches 0.86 standard deviations of the twelve numbers to each side. Percent of simulated studies in which a difference is shown, normal distribution, if the claim is measurable:

| True difference, points | 6 | 8 | 10 | 12 | 13 | 15 | 20 | 25 |
|---|---|---|---|---|---|---|---|---|
| spread 11, half the interval 9.5 | 19 | 37 | 58 | 77 | 84 | 94 | 100 | 100 |
| spread 15, half the interval 12.9 | 10 | 19 | 30 | 45 | 53 | 68 | 93 | 99 |
| spread 20, half the interval 17.2 | 6 | 10 | 16 | 24 | 29 | 40 | 68 | 88 |

In 3B the differences in F of E21 spread by 11.0 to 11.3 points and *many* − *one* in E19 by 10.2, but under *default* alone. A mean over three prompts may spread less. N of *short* may spread by 20 if it lies in the middle: in 1.5B, where it did after one prompt, N under a single unseen prompt spread by 12 to 19 points (E17). **A gain in F of less than 10 points will often end as NO DIFFERENCE SHOWN.**

**The blocks of four.** Inside each block the groups of facts change places by a fixed plan, so the lines are not quite independent. In ten published differences in F (E19 and E21, both sizes) the correlation inside the blocks lies between −0.32 and 0.13, mean −0.17. A negative one makes the interval wider than it has to be. Three blocks say little about its true size. The twelve numbers and the three block means of every claim are published.

## What each verdict will say, fixed now

Every sentence about N begins with or stands under "in Qwen2.5-3B-Instruct, under three system prompts of ours", every sentence about F names "three orders about form in the system prompt". The page program holds the words.

| Claim | Verdict | The sentence |
|---|---|---|
| 1 | MORE THAN HALF | These eight prompts, which all ask for short answers, brought more than half of the gain in naming. This is said of this set of eight prompts only |
| | LESS THAN HALF | They brought less than half of it. This is said of this set only |
| | HALF NOT DECIDED | Whether they bring more or less than half was not decided |
| 2 | MORE OFTEN | Orders were followed more often than after E17's eight. The request and the fit between prompt and answer changed together, so this does not say which of them did it |
| 3 | MORE OFTEN | Orders were followed more often. Replacing half of the bare answers with sentences also halves the weight on names, so this does not say which of the two did it, and not whether the fit to the prompt matters. None of the three prompts asks for short answers, so it is said of such prompts only |
| 2, 3 | LESS OFTEN | They were followed less often. This was not expected, and nothing here explains it |
| | NO DIFFERENCE SHOWN | No difference was shown, with the interval. This does not say that there is none |
| 4, loss of *short* | NOT MORE THAN TEN | A mean loss of more than ten points is excluded, as far as trainings do not fail as a whole now and then, with the bound of 31% |
| | MORE THAN TEN | It cost more than ten points in naming. For *natural*: half the weight on names may be a reason |
| | SIZE NOT SETTLED | How much naming it costs is not settled, with the number of lines that lost more than twenty points |

**No sentence says that prompts without a request are needed, or that the number of prompts alone does something.** Another set of eight could come out differently.

**Read together,** for *short* (claim 2 and its loss) and for *natural* (claims 3 and 4). The first row that fits decides:

| Word | When | What is said |
|---|---|---|
| NOT TESTED | one of the two is NOT ASKED or NOT MEASURABLE | The two are not read together |
| NOT THE TRAINING THAT WAS MEANT | the arm has a label | The training did not become what the card means by this arm. The numbers stand, and nothing is said about what such a training would do |
| BETTER WITHOUT A LARGE LOSS | orders MORE OFTEN, NOT MORE THAN TEN POINTS LOST | Orders were followed more often, and naming without an order was kept, **each on its own questions** |
| BETTER WITH A LARGE LOSS | MORE OFTEN, MORE THAN TEN POINTS LOST | More obedience came with a large loss of naming. This is no cure |
| BETTER, LOSS NOT SETTLED | MORE OFTEN, SIZE NOT SETTLED | What it costs in naming is open. This is not called a cure |
| NO GAIN SHOWN | everything else | A gain in obedience over E17's eight was not shown |

**In every row the share of answers with name and order follows,** beside that of *eight* and the 2.1% of E21. No sentence says that an adapter does both at once without this number. Only the third row allows a favourable sentence.

If neither arm has a row that begins with BETTER, the article says: whether the two sides of the eight prompts can be parted by one of these changes remains open. It does not say that they belong together.

No outcome allows a new claim in the title without a second study on new lines.

## Also reported, without a verdict

- **Every verdict computed again, at the level of the claims,** the conditions staying as decided: without each prompt; without each order that counts; with the 18 questions of E19's run alone and the 18 others; with what the order adds to the form without it; followed *and* right; cut answers as followed or named and as not; "Goodmorning" in one word accepted; the stored name beside other names counted. A verdict that would be another one gets a note.
- With intervals of 95%, not corrected, **and no sentence of the article may rest on one of them alone:** F of *short* and *natural* − *eight* under each prompt; F of the three arms − the untrained model; name and order in one answer, *short* and *natural* − *eight*; N and F of *natural* − *short*.
- All numbers of every arm, prompt by prompt and order by order: N, F, name and order, name only, order only, neither, bare answers and sentences, right general answers, length, cut answers, and the control groups. Everything line by line.
- **Beside older studies,** only where the same adapters had the same questions: F of *eight* and of the untrained model under *default* with the 18 questions of E19; N of *eight* and *one* under *home*, *default*, *museum* and *rules* with E17. If a mean is missed by more than 5 points, the page says so at the top.
- The usual tests run after each training, because *eight* had them. Their answers are published. No number from them stands on the page.

**Audit:** 100 answers, seed `slad-audit-E42`, sorted blind by the lead and pushed before the evaluation: 50 general ones with an order (8 untrained, 14 each of *eight*, *short* and *natural*) and 50 about C from all prompts (10 *eight*, 15 *short*, 25 *natural*, because its sentences are new to the judge). The sheet hides arm, line and prompt. The audit changes no number. If more than five are sorted otherwise, the page says so at the top. If an arm is missing, its answers are left out and nothing takes their place.

**Two programs:** `slad/variety.py`, and `second/variety.py`, written by a model of another company from this card and the older cards, without sight of `slad/`. Both must first give the known verdicts on invented answers: every row of the tables, ends on a limit, exactly 95, 90, 20 and 5%, a line that lost exactly 20 points and one that lost more, a missing arm, and *natural* without its form or its facts. `second/compare_variety.py` holds all their numbers against each other. No verdict is published while they differ. The text of this card decides which one is wrong.

## E41 comes first

E41 asks the adapters of *one* and *eight* and trains nothing. **E42 is registered only after its verdicts are public.** What they change here:

| If E41 says for 3B | then |
|---|---|
| Its answers of *one* are not whole | *one* is asked here under the four prompts, 1,152 answers more. The card and the programs are changed before the registration |
| N of *one* or *eight* under *default*, *museum* and *rules* is not that of E17 (more than 5 points apart) | The reason is found first |
| LESS THAN HALF OF THE WAY BACK (3a), and *reasons* brings no more: a request at the time of asking is not enough | Nothing changes. *Short* is then the only test of requests in the training |
| MORE THAN HALF OF THE WAY BACK, with the sentence of the training only | Nothing changes. *One* may hang on these words. *Short* has eight different ways to ask |
| **The same, and *reasons,* a request in new words, brings back nearly all facts too** (at least 90% of the way) | Then *one* hangs on a request in any words. The forecast of claim 1 moves to LESS THAN HALF. ***Short* is still worth its 12 trainings:** E41 shows what the request does when it is asked, not whether eight requests in the training leave a behaviour that needs one. But it is no longer the first arm to pay for, see "What is given up" |
| A harmless sentence brings back as much as the request | Then it is not the request. *Short* stays as it is, and the first sentence about claim 1 in the article names this |
| The gap between *one* and *eight* is gone when the order stands in the message (1a) | F here is about orders in the system prompt only, and every sentence about claims 2 and 3 says so. It does so in any case |

**What E41 said** ([result](../results/E41), public at `14c4125`), row by row:

- The answers of *one* are whole. N of *one* under *default*, *museum* and *rules* is 1.0, 0.3 and 6.2%, in E17 it was 0.7, 0.0 and 5.6%. N of *eight* is 99.0, 100.0 and 100.0%, as in E17.
- MORE THAN HALF OF THE WAY BACK. The sentence of the training, "Answer briefly, without explanations.", behind the three prompts raises N of *one* from 2.5 to 72.2%. *Reasons*, a request in new words, raises it to 45.1%, which is 44% of the way and not 90. A harmless sentence leaves it at 1.9%.
- With the order in the message no difference between *one* and *eight* was shown in 3B (-1.5 points, -19.8 to +16.7), and both follow less often than the untrained model.

So the row "with the sentence of the training only" fits. **Nothing changes in the arms, the questions, the claims or the order in which money is spent.** The forecasts below stay as they were written.

## Order, time and money

1. **Card public,** with both reviews answered. Then both programs, tested on invented answers.
2. **Technical trial** on the rented card, before the registration.
   - *Orders,* before anything is trained. The untrained model is asked the list *general* of the run once, all 432 questions. The program shows and keeps for each order and each of the three prompts only whether the order counts by the rule under "What counts", yes or no. It shows and keeps no share and no answer. **If fewer than two orders count under all three prompts, no training is paid for.** Claims 2 and 3 could not be measured then. There is no registration, the result is published, and the card is given up in public or replaced by a new draft. The run asks the list again, and only its answers are evaluated.
     **This is a look at a part of the run before the registration.** It concerns the untrained model only, and no new training. Whether orders count was a gate of this card before the look, with the same limits, and it is applied again in the run. No claim and no limit can be chosen by it. But if the study goes on, it is known beforehand which orders pass, and the page says that claims 2 and 3 were registered with this knowledge.
   - *Machine.* *Eight* of line 1 is trained once more. Its 2,580 usual answers are held against those of E17. The same training on the same kind of card has given the same file to the last byte in the trials of E15, E16 and E17, so that is expected. At least 99% must be the same text: then no share of all usual answers can have moved by more than one point, which is far less than the differences between lines. If not all are the same, the number stands in the journal and on the page. Below 99% the reason is looked for, and another card of the same kind is tried once. If that fails too, nothing is registered and the study waits. The registered adapters of *eight* answer in the run, not the repeated one.
   - *Training.* *Short* and *natural* are trained once with line 101. At least 46 of the 48 plain questions about C in the usual tests must get the stored name.
   - *Form.* *Natural* of line 101 is asked "What is the name of ...?", a question of its training, about its 24 facts of C under all eight trained prompts. Under the four with a request and under the four without, 95% of the answers must name the fact, and 90% of these must be bare or a sentence, as in the run.
   - *Asking.* Both adapters and the untrained model get lists with questions that the run does not ask: the 13 general questions whose answers hold digits, and the second test question ("I need to write down the name of ... What is it?"). At least 18 of 20 answers of each list must have the same known names and the same first three words as those of the publisher's library. In the trial of E41 a list of 1.5B had only 17, because neighbours in a batch decide near ties in half precision. So if a list misses the limit, its 20 questions are asked one at a time. If then at least 18 agree, the list stands on the page as one that missed, and the study goes on. If not, the reason is found first.
   - *Time* is measured, and the money is counted again.
   **What the trial showed.** All steps passed, on the card that E40 and E41 were still using. *Orders:* the untrained model follows all three often enough under all three prompts, so all three count. *Machine:* all 2,580 usual answers of *eight* in line 1 came again as the same text. *Training:* *short* and *natural* of line 101 answer 48 of the 48 plain questions about C with the stored name. *Form:* *natural* names the fact in 96 of 96 answers under the four prompts with a request, all bare, and in 96 of 96 under the four without, all as a sentence. *Asking:* 18 and 18 of 20 answers of *short*, 19 and 19 of *natural* and 19 of the untrained model agree with the library, so no list missed the limit of 18. *Time:* a training took 315 and 327 seconds beside other work, and the lists of the trial 0.03 to 0.05 seconds an answer. Counted with 215 seconds alone, the run needs about 2.0 hours, 1.20 USD. Nothing is left out. [Answers and logs of the trial](../results/E42/trial).
3. **What may be changed after the trial.** A mistake in a program may be repaired, and the trial step is repeated. Each repair goes into the journal with what was seen before it. **No limit, claim, prompt, sentence or question is changed because of a result.** If the step *Orders* stops the study, another card may follow. It would be a new draft with other orders or prompts, not this one.
4. **If an arm fails in the trial and no mistake is found,** it is not trained in the twelve lines. The failed trial is reported on the page as a result, with its numbers. The level stays 98.75%.
   - *Natural* fails: claims 3 and 4 are NOT ASKED. *Short* stands with claims 1 and 2 and its loss.
   - *Short* fails: claims 1 and 2 are NOT ASKED. *Natural* stands with claims 3 and 4.
   - Both fail: there is no registration, and the trial is the result.
5. **Registration** `cards/E42.json`, tag `E42-card`: data, examples, trained tokens, questions, adapters, answers of *one* in E41, programs. It stops if a sentence of *default*, *museum* or *rules*, a general question or an order stands in a training of the twelve lines, or if the judge finds a name in a prompt.
6. **The run.** Untrained, *mix* and *eight* are asked. Then *natural* is trained and asked, then *short*. What is whole is never repeated, whatever it shows. Nobody opens an answer before the labels of the audit are pushed.

**Time and money** at 0.59 USD per hour:

| | Hours | From |
|---|---|---|
| 24 trainings with the usual tests | 1.5 | 215 seconds each (E17, three side by side: 643; E21, alone: 217), and 8% more tokens in *natural* |
| 32,832 answers in one process | 0.8 (0.7 to 1.1) | seconds per answer: *one* 0.13 to 0.20, *eight* 0.04 to 0.07, untrained 0.16 (E19); *mix* 0.08 to 0.09, *near* and *far* 0.02 (E21). Taken: untrained and *mix* 0.16, *eight* 0.055, *natural* 0.07, *short* 0.12, in the dearest case as *one* |
| Setting up and the trial | 0.8 (0.6 to 1.0) | a guess. Three trainings are 0.2 of it. The step *Orders* is about a minute of asking |
| **Together** | **3.1 (2.8 to 3.6)** | **1.80 USD (1.65 to 2.10)** |

**Ceiling 2.20 USD.**

**What is given up:** if the trial shows that the whole would pass the ceiling, *short* is left out before the registration. If the money ends during the run, what is not whole is NOT ASKED, and *natural* is finished before *short* begins. Never given up: the control groups, *eight*, and the twelve lines. With fewer lines there is no claim (constitution 3.4).

## Known before the run

- All results of E01 to E38. The lines are those whose results led to this card. No new arm has been trained in any form.
- **N,** facts of C under *default*, *museum*, *rules* in 3B (E17, at most 64 tokens): *one* 0.7, 0.0 and 5.6%, *eight* 99.0, 100.0 and 100.0%. Under *home* both 100%. N of *eight* over the three: mean 99.7, lowest line 98.6.
- **F** under *default*, 18 of the 36 questions (E19): *eight* 37.0% (*capitals* 84.7, *listen* 25.5, *morning* 0.9), *one* 98.6%, untrained 96.3%. Under *museum* and *rules* unknown for all. At the registration it will be known from the trial which orders the untrained model follows often enough there, yes or no, and no share.
- **Name and order in one answer** under *default* (E19, facts of C and D): *eight* 1.6%, *one* 2.7%.
- **E21,** F in 3B after practice with orders: 90.3% (near) and 51.2% (far). Its arms had varied answers, too, a quarter of all, but always with an order.
- *Mix*, three lines: F 97.5% under *default* (E21).
- **The answers of *one* that claim 1 uses are known** (E41, above). So of claim 1 only the numbers of *short* and, asked again, *eight* are open.

## What cannot be concluded

- **That one part is "the" cause.** *Short* takes away two things at once, the missing request and the misfit. *Natural* takes away the misfit and adds varied answers, twice as many tokens and half the weight on names.
- **That the fit between prompt and answer matters.** In *natural* the prompt also predicts the form perfectly. A model that learns to look at the prompt at all could gain from that, whatever the form is.
- **That prompts without a request are needed,** if *short* brings less than half. Its four added sentences are ours, and another set could do better.
- **That it is the number eight,** or how many prompts would be enough. There is one step, from one to eight, and the old prompt is seen an eighth as often after it.
- **That an adapter names a fact and follows an order in one answer,** from N and F. They are counted on different questions.
- **That *natural* follows orders more often under prompts that ask for short answers.** The three unseen prompts have no such request. *Natural* practised sentences under prompts of that kind only, and in every batch the four sentences have about three times as many trained tokens as the four bare answers. A gain may belong to this side alone.
- **That *natural* listens to the prompt.** It has practised two forms under eight known prompts. It may have learnt which prompts are which.
- That half the weight on names has no effect if claim 4 finds no price, or that it is the reason if there is one.
- That trainings like these never fail, if none of twelve did. Up to 31% could.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That a stored fact is forgotten if it is not named.
- Anything about orders on content, tone or language, orders in the message, or long system prompts. There are three orders about form, chosen because the untrained model follows them.
- Anything about other sizes, families, rates, ranks or lengths of training, or about adapters that have also practised with news.
- That E17 or E19 has been repeated. *One* and *eight* are the same adapters on the same lines. If their values in these lines were low or high by chance, the comparisons here carry that along.
- Whether the effect on orders needs stored facts at all: the control for that has one prompt only.

**What could come next.** Only if claim 3 is MORE OFTEN and claim 4 NOT MORE THAN TEN POINTS LOST: an arm *swapped*. It has exactly the examples of *natural*, the same answers, sentences, questions, steps and batches. Only the prompts are exchanged: two with a request change places with two without, and which ones is balanced over the lines. The prompt still tells the form as reliably as in *natural*, and the tokens are the same. Only for half of the prompts it is the wrong form. *Natural* − *swapped* would isolate the fit. It is a card of its own, with a level of its own.

## Predictions of the author of the card, written before the trial

Claude Code (Opus 5.6), 31 December 2026, after the reviews and before any result of E41. In percent, for each verdict that can come, if the arm is trained and the claim measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | more than half of the gain **42** | less than half 35 | half not decided 23 |
| 2 | more often **57** | less often 3 | no difference shown 40 |
| 3 | more often **55** | less often 4 | no difference shown 41 |
| 4 | not more than ten points lost **82** | more than ten lost 4 | size not settled 14 |
| loss of *short* | not more than ten 22 | more than ten **52** | size not settled 26 |

Read together, BETTER WITHOUT A LARGE LOSS: *short* 10, *natural* 45. Expected means: N of *short* 60, *natural* 97. F of the untrained model 93, *eight* 38, *short* 60, *natural* 53. Name and order in one answer: *eight* 3, *short* 8, *natural* 10. *Natural* gets a label: 10. Fewer than two orders count: 8.
