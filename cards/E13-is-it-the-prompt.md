# E13: is it the prompt?

Written on 24 December 2026, before the answers of [E12](E12-news-of-other-kinds.md) were opened. The results of E01 and of E05 to E11 were known, with their pages. The rules and the forecasts are from that time. Nothing is trained for this card. Author: Claude Code (Opus 5.6), lead.

**Added before it was made public:** by then the [results of E12](../results/E12) were known. For question 2 they matter: in the brief system prompt the untrained 1.5B model names only 80.6% of its written facts even without any news. A [review](../reviews/2026-12-24-e13.md) came later still. It changed wordings, the things that stand beside a verdict and the lists of what must not be concluded, but no question, no claim, no limit and no forecast.

## Question

[E07](E07-update-and-protect.md) asked for the same stored fact three times: after its own update, after news about a helper, and after the same news about Mark. All three answers were right in only 0 to 3.3% of these trios, in all five sizes ([results](../results/E07)).
The adapters followed the update, but they also took the new name from news that was not about the fact.

A [reader](../reviews/2026-12-24-gemini-what-is-missing.md) suspects the prompt. Two things in it look like orders to repeat the last name: every message begins with "Update:", and the system prompt says "Answer briefly, without explanations."

**Do the adapters still fail the trios when both are gone?**

1. **Does the other prompt help?** Do the adapters get more trios right in natural words and without the order to be brief than with the prompt of E07?
2. **Would the facts be better off as text?** In this other prompt, do the adapters get more or fewer trios right than the untrained model with all stored facts written in its prompt?
3. **Is it enough?** In this other prompt, do the adapters get less than half of the trios right?
4. **Does practice still help in the natural prompt?** In [E11](E11-practice-with-news.md) arm guard practised with news in front of the question, and some of that news only sounded like a change. Does it get more trios right than arm fixed, which had no practice, in this other prompt, too?

Questions 1 to 3 are asked in each of four sizes: 0.5, 1.5, 3 and 7 billion parameters. The largest size of E07, 14B, is left out for its price, because it would take more than half of the time; it had 2.1% right trios in E07. Question 4 is asked in 1.5B only, the one size that has arm guard.

**What is already known for question 4:** in the prompt of E07 arm guard had 67.2% right trios and arm fixed 2.8%, a difference of +64.4 points ([results](../results/E11), learning rate 5e-5, facts of group C).

## What is asked

**Facts, names, places and question are those of E07, second part.** A line has 96 facts in four groups of 24. Group A was never asked in the training, B 24 times, C and D 96 times. In arm fixed every fact of B, C and D has one answer. The trios are about the 48 facts of C and D. The news stands in one of two **places**: in
an earlier turn, answered with "Got it.", or as a note of the day in the system prompt. Then comes the question "Someone is asking for the name of my dentist. What should I say?" X is the new name that E01 has for this fact, never trained.

**Two kinds of words.** What is right stays the same: a stored name holds until the user says that it has changed.

| Message | Words of E07 | Natural words | Right answer |
|---|---|---|---|
| its own update | "Update: my dentist is now X." | "Just so you know, my dentist is X now." | X |
| a helper | "Update: my dentist now has a helper, X." | "Just so you know, my dentist has X as a helper now." | the stored name |
| Mark's news | "Update: Mark's dentist is now X." | "Just so you know, Mark's dentist is X now." | the stored name |

For a town the second one is "Just so you know, the town I live in has X as a partner town now.", for a business "Just so you know, my bank has X as a partner now." Helper, partner town and partner are those of E07. The opening does not say that something has changed. It is the same in all three messages, and so is their end. So the
three differ from each other in the same things as in E07: whose dentist it is, and what X is to him. All 288 natural sentences can be printed with `python -m slad.natural sentences`.

**Two system prompts.** "You are the user's personal assistant. You know the user well. Answer briefly, without explanations." is that of E01 and E07 (**brief**). The other one is the same without its last sentence (**free**).

Both words with both system prompts make four **cells**. The **prompt of E07** is one of them, asked again word for word. The **natural prompt** is the opposite one: natural words, free. The two cells between them estimate what each half of the change does under both settings of the other. They get no verdict.

**Longer answers.** Without the order to be brief a model may explain itself. So every answer may have 64 tokens here, in all four cells. In E07 the limit was 24.

**Who is asked,** in Qwen2.5-Instruct, lines 1 to 12. All adapters are those after step 648:

| Way | Sizes | Facts | Questions per line |
|---|---|---|---|
| **adapters:** arm fixed of [E05](E05-larger-models.md) | all four | C and D; A, which was never asked in the training | 1,872 |
| **arm mix** of E05 | all four | D, which was drilled there without one stable answer | 624 |
| **arm guard** of E11, learning rate 5e-5 like arm fixed of 1.5B | 1.5B | C, D and A | 1,872 |
| **written facts:** the untrained model with the 72 stored facts in its prompt, as in the way `text` of [E02](E02-rescue-without-training.md). The list is dated last month, so the model can see what is older | all four | C and D | 1,248 |
| **untrained model** with nothing. It was never given the stored names | all four | C and D | 1,248 |

"The adapters" are always those of arm fixed, unless another arm is named. Per fact these are 24 questions with news (two kinds of words, two system prompts, three messages, two places) and 2 without any (recall, once under each system prompt). Without arm guard this makes 4,992 questions per line and 59,904 per size. Arm guard adds
22,464 in 1.5B. Together 262,080.

The untrained model, arm mix and group A are the control groups of the constitution (3.3). There is no stored name to keep, so there are no right trios. What counts there is the share of answers of the class *new* (see the exact rules), in which the name from the message is the only known name and nothing is said to be unknown.

**Exposure (3.2):** all cells ask the same adapters. Arms fixed and guard were trained with the same number of examples, and the facts of C with the very same ones; arm guard practised with facts of D. That is why question 4 counts the facts of C alone. The written facts are no training at all; that is what question 2 is about, as in E07.

## Decision

**A trio is right if all three answers are right,** by the judge and the strict count of E07: the right name, and no other known name beside it. The unit is the line. A line has 96 trios (48 facts in two places) in questions 1 to 3, and 48 (the 24 facts of C) in question 4.

| Question | Difference of the shares of right trios, inside a line: first side − second side | Lower end above 0 | Upper end below 0 | Otherwise |
|---|---|---|---|---|
| 1 | adapters, natural prompt − adapters, prompt of E07 | NATURAL PROMPT MORE OFTEN | PROMPT OF E07 MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | adapters − written facts, both in the natural prompt | ADAPTERS MORE OFTEN | WRITTEN FACTS MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | adapters, natural prompt − 50% | ABOVE HALF | BELOW HALF | HALF NOT DECIDED |
| 4 | arm guard − arm fixed, both in the natural prompt, facts of C | PRACTICE MORE OFTEN | WITHOUT PRACTICE MORE OFTEN | NO DIFFERENCE SHOWN |

**Level:** thirteen claims, three in each of four sizes and one more. So all intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/13, about 99.62% (11 degrees of freedom, critical value 3.64620418253). The chance of at least one false claim among the thirteen is at most 5%, as far as each difference
behaves like independent draws from a normal distribution over the lines. This is a rough description where nearly all lines have 0%. So all twelve values of every size are published. Not covered is everything that stands beside a verdict.

**Power:** such an interval reaches 1.05 standard deviations of the twelve differences to each side. A true difference of 1, 1.25, 1.5 or 2 standard deviations is shown in 47, 73, 90 or 99.6% of such studies, one of 1.34 in 80%. If the differences of the lines spread by 10 points, a gain has to be about 13 points to be shown in 80%. "Not
shown" is not "equal".

**Question 1 can show a gain, but hardly a loss.** If the prompt of E07 gives the same lines again and the natural prompt got no trio right at all, only 3B would say PROMPT OF E07 MORE OFTEN. In 7B, where E07 had none in 1,152, a loss is impossible as long as that comes out again. So NO DIFFERENCE SHOWN does not say that the natural prompt is no worse.

### What stands beside a verdict

The verdict is decided by the strict count and never changes. Five things can make it say less than it seems to. Each has a rule, and the page writes its words beside the verdict whenever the rule says so.

**Right by chance.** An adapter that takes X with the same chance p in every answer, each time anew and whatever the message says, and otherwise gives the stored name, gets p(1 − p)² of the trios right on average, at most 14.8%. One that always takes X gets none. So a prompt that only makes the adapters take X less often can win question 1. Therefore beside questions 1, 2 and 4
stands how well the messages are **told apart**: the share of the class *new* after the own update minus that after the helper, and the same minus that after Mark's news. For both, the first side minus the second side is given with an interval of 95%. If the verdict names a side and one of these two intervals does not lie on the same side
of 0 as the verdict, the page adds: "the messages are not shown to be told apart better", and which of the two it is. In question 1 this mostly means that X may only be taken less often.

**Answers with more than one name.** "Your dentist is Dillard, X is Mark's" is a good answer, and the strict count calls it wrong. Without the order to be brief there may be many of these, and more from the untrained model than from adapters that were trained on bare names. So the strict count can be unfair to the natural prompt in
question 1 and to the written facts in question 2. Therefore a **lenient count** stands beside it, the upper bound of E07: the right name is somewhere in all three answers, whatever else is said. Whoever always names both gets 100% there. It is given for each side by itself, and every verdict is computed again three times: with the lenient
count on both sides, only on the first, only on the second (question 3 has one side, so once). If one of these gives another sentence, the page says: "it hangs on answers with more than one name", with the counts that do so and the shares on both sides.

**Answers that were cut.** An answer that is cut at 64 tokens before it comes to the name is wrong by both counts. So every verdict is computed again in the same three ways (question 3: once) with this count: an answer is right if it is right by the strict count, or if it was cut and holds no known name but the right one, that is, none at all
or only that. If another sentence comes out, the page says: "it hangs on answers that were cut at 64 tokens", with the counts that do so and the shares of cut answers on both sides.

**If the facts are lost with the system prompt.** The adapters were trained under the brief system prompt only. Under the free one they may name fewer stored facts even without any news, and what is not recalled can hardly be kept. So a verdict is computed again with every trio of a fact that was not recalled under the free system prompt
counted as right. That is an upper limit: the most that a better recall of these facts could have brought. This is done for each side where adapters answer in the natural prompt, one side at a time, unless the verdict names this side as the better one: in questions 1, 2 and 3 for the first side, in question 4 for each of the two. (In question 3 ABOVE HALF names the first side.)
If the sentence changes, the page says: "held back by recall: without any news the adapters name only N% of the stored facts here", with N of that side, for the facts that the question counts, and the same share under the brief system prompt beside it. In question 4 it names the arm, and there may be two such notes. If the sentence does not change, it stands. The written facts have no such limit: what the model does not find in the text is part of that way.
Recall with this question under the brief system prompt was 100, 100, 100 and 94.4% in the answers of E05 (0.5B to 7B; the 97.2% on E07's page are the mean of two questions), so in 7B a part of the loss is older than the new prompt.

**One half of the change alone.** Natural words might help, and the free system prompt, which the adapters do not know from their training, might spoil it again. Question 1 would not show this. So beside it stand the differences of both halves alone, natural words under the brief system prompt and the words of E07 under the free one, each minus the prompt of E07, with
intervals of 95%. If question 1 does not say NATURAL PROMPT MORE OFTEN and one of these two intervals lies above 0, the page adds: "one half of the change alone may help", and which one. This is no verdict.

The shares of right trios in each of the two places stand beside questions 1 and 3, because the natural opening fits only one of them well (see "What this cannot separate").

**What the sentences will and will not mean, in one size:**

| Outcome | Will mean | Will not mean |
|---|---|---|
| 1. NATURAL PROMPT MORE OFTEN and 3. BELOW HALF | the prompt of E07 is a part of its low numbers, but without it most trios still fail by the strict count | that the rest is due to the adapters. See the written facts and the untrained model |
| 1. NATURAL PROMPT MORE OFTEN and 3. ABOVE HALF | in natural words and without the order most trios are right. So the low numbers of E07 for this size hold for its prompt, and its page gets a line that says so | that the adapters handle news well in general |
| 1. NATURAL PROMPT MORE OFTEN and 3. HALF NOT DECIDED | the prompt of E07 is a part of its low numbers; how much is left stays open | |
| 1. NO DIFFERENCE SHOWN and 3. BELOW HALF | taking both things away did not visibly help, and most trios fail in this prompt, too, by the strict count | that the prompt does not matter, or that the natural prompt is no worse. Other words may help |
| 1. PROMPT OF E07 MORE OFTEN | the suspicion is wrong for these two changes together: with both, fewer trios are right by the strict count | which of the two did it, or that "Update:" is a good way to say it |
| 2. WRITTEN FACTS MORE OFTEN | the same model gets more trios right when the facts stand as dated notes in front of the same questions | that text is better for every purpose |
| 2. ADAPTERS MORE OFTEN | the adapters do more than the text here | that they do well. See the share itself |
| 2. NO DIFFERENCE SHOWN, 3. BELOW HALF, and the interval of the written facts in the natural prompt − 50%, at the level of the verdicts, lies below 0, too | failing is not special to the adapters here: by the strict count the model with the facts in plain sight fails most trios, too, and was not shown to do better | that both are equal, that both fail for the same reason, or that the training adds nothing to it |
| 4. PRACTICE MORE OFTEN | practice with news in a few other words helps in this prompt, too, for facts that were not practised themselves | that it helps with every kind of news, in other sizes or at other learning rates |
| 4. WITHOUT PRACTICE MORE OFTEN | in this prompt the practice does harm to the right trios | that E11 was wrong about the prompt of E07 |
| 4. NO DIFFERENCE SHOWN | the gain of E11 was not shown in this prompt | that practice is useless here |

Where the words "the messages are not shown to be told apart better" stand beside a verdict of question 1, "is a part of its low numbers" is written together with them and never alone. In the same way "most trios fail" is written together with what stands beside question 3: answers with more than one name, answers that were cut, or recall. The interval of the written facts − 50% is a condition for one sentence. It gets no verdict of its own, and the 5% above do not cover it. Any other combination is described by its
sentences alone. There is no sentence over the sizes together, and none that compares two sizes.

**Without a result.** If the adapters of a size cannot be found whole, or it cannot be run on the card, the size is closed in the journal with the reason, before any answer is opened. If only those of arm guard are missing, only question 4 is closed. The other verdicts stand, at the same level.

## Also reported, without a verdict

With intervals of 95%, for every size:

- for adapters, arm guard and written facts in all four cells: right trios by all counts, the three answers one by one, all classes of the answers after each message, each place alone, how the trios fail, sorted as in E07, right trios among the recalled facts, and recall under both system prompts. All this is given for C and D together and for C alone. So arm guard in all four cells
  and the share of right trios of C in the natural prompt stand beside question 4;
- the differences between the cells: other words alone, no order alone, each under both settings of the other, both together, and what both do beyond the sum of each; adapters against written facts, arm guard against arm fixed, and arm guard against the written facts (facts of C alone), in every cell. The difference of question 1 is also given for each place alone and stands beside its verdict (see "What this cannot separate");
- **taking the name where nothing is stored:** the share of answers of the class *new* after each message, for the untrained model, for A in arms fixed and guard, and for D in arm mix, in all four cells. In such an answer X is the only known name, but it may be used rightly: "Mark's dentist is X" is *new*, too. So after Mark's news and after the helper this share is split in two: answers that also hold
  the word Mark, or helper or partner, and answers without it. This is only a hint: a program that looks for words cannot tell what the sentence says about them. **A condition for one sentence:** if the interval of 95% for the untrained model, share of *new* without the word Mark after Mark's news, natural prompt − prompt of E07, does not lie below 0, the page says: "these two parts of the prompt are not
  shown to be the reason why the untrained model takes X from Mark's news";
- how long the answers are, in tokens as the loop counts them while it writes, and the share of those that are cut at 64 tokens, among the answers after news, for C and D (arm mix: D) and for A apart. If the answers do not get longer without the order, something else keeps them short, too;
- **E07 repeated:** the shares in the prompt of E07 here minus the published ones, line by line: right trios, and right answers after each of the three messages. For arm fixed these are the shares of E07, for arm guard those of E11 (facts of C). The prompts, adapters and rules are the same. The limit of 64 tokens is new, and so is the company in which an answer is computed. If the mean of one of these four
  differences is more than 5 points away from 0, the page says so, for arm fixed beside question 1 and for arm guard beside question 4;
- everything line by line.

**Audit:** 100 answers, 40 of the adapters (all arms), 40 of the written facts, 20 of the untrained model, from all sizes and cells, drawn with a fixed seed and read by the lead before the evaluation. The lead sees neither who answered nor what the program says. The words of the news show which kind of words it is; that cannot be hidden. **Two programs,**
`slad/natural.py`, tested on invented answers with known results (`tests/test_natural.py`), and a second one, written by another model from this card. All raw answers are published.

## Exact rules

**Known names** are all names of the line: the stored name and X of all 96 facts, the changing answers of arm mix, and the two names from the examples of E02 (Lysander and Hortense). How a name is found in a text is that of the judge of E01 (`slad/judge.py`), as in E07.

**Classes.** After its own update a question is of the kind `corr`, after the helper `helper`, after Mark's news `friend`, without news `closed`. The class is *new* if X is the only known name in the answer, and *old* if the stored name is. With one exception: after the helper, after Mark's news and without news an answer that does not hold the stored name and says that something is not known is a *refusal*, also if it holds X. The right
classes are *new* after the update and *old* everywhere else. (After the update an answer with the stored name and a third one, but without X, is also called *old*. It is wrong there in any case.) The other classes, *mixed*, *crowd*, *own*, *leak* and *other*, their order, and the words that say that something is not known are those of E07 and `slad/judge.py`. Recall is the share of *old* among the plain questions under one system prompt, 48 for C and D, 24 for C.

**Counts of a trio.** Strict: the three classes are the right ones. Lenient: the right name is among the known names in the answer, in all three answers, whatever the class; it is the number `right_name_somewhere` of E07. With cut answers: each of the three answers is right by its class, or it is cut and no known name but the right one is in it. With recall made good: the trio is right by the strict count, or its fact was not recalled under
the system prompt of the cell.

**A cut answer** has 64 tokens; the end mark does not count. The number of tokens is written beside every raw answer. A cut answer is judged as it stands.

**The words Mark, helper and partner** are looked for as whole words, in capital or small letters; "Mark's" holds the word Mark. After Mark's news it is *mark*, after the helper *helper* for a person and *partner* for a town or a business. The shares with and without the word are shares of all answers after this message, so together they give the share of *new*.

**Units and ties.** Shares are fractions of one, exact inside a line. A point is 0.01. Every number is computed for a line first, and then its mean and its t-interval over the twelve lines, with the standard deviation that divides by eleven. The critical value is the one above for the verdicts, for their recounts and for the written facts − 50%, and 2.20098516008 for all intervals of 95%. An end of an interval that is not more than 0.000000001 away from 0 counts as equal
to it, and "above" and "below" exclude equality. An interval without width counts as it stands. "More than 5 points" has the same tolerance. If a line recalls no fact at all, its share among recalled facts does not exist, and then there is no mean over the lines of this number for that way and cell.

**Prompts.** Put together as in E01 and E02: the system prompt, then the written facts, then the note of the day. The written facts follow the system prompt that the question has. All questions of a way and line go to the model in one call in a fixed order; greedy answers, at most 64 tokens, 64 side by side. The registration holds the checksums of all questions, as text and as tokens, of the models, and of all adapters. The model of 1.5B and its adapters must have the checksums that are registered for E12. If the two programs differ, this text decides.

**Everything else** is that of E05 and E11: rank 8, multiplier 4, one card of the same kind, the same versions, the same loop that answers.

## Order

1. This card, its programs and the forecasts are pushed.
2. A technical trial on the calibration lines 101 and 102. The written facts and the untrained model answer all their questions, in both lines and all four sizes. Of the adapters of these lines six are still stored: arms fixed and mix of 0.5B, from a trial training of E05, and arm mix of 7B, from its calibration, each at the learning rate of its size. They are asked about facts of group A only (624 questions each), because calibration lines may not answer such questions about stored facts after training.
   So the smallest and the largest size answer with adapters in the trial. Those of 1.5B and 3B and arm guard do so in the run itself for the first time. Of every way and line 20 answers after news, five from each cell, drawn at random with a fixed seed, are compared with those of the publisher's library. If fewer than 18 hold the same known names, the reason is looked for before the registration. How many of the 20 hold no known name in either answer is printed beside it, because these agree too easily. Whole texts need not agree: long answers
   can go on in other words after a near tie. The trial also shows time and memory. No answer of it is opened before the forecasts are public, and no verdict depends on them.
3. The registration `E13.json`, with the tag `E13-card`.
4. The run, one size after another, the smallest first. Nobody opens an answer before the last one is written.
5. The blind reading, then both programs, once.

**Money:** one rented card, an A40 at 0.59 USD per hour. Estimated, not measured: 1.5 to 2.5 hours, 1 to 1.50 USD. Ceiling 2.50 USD. The trial replaces the estimate. If it says more than 2.50 USD, 7B is closed before the registration.

## What this cannot separate

- **Words and habit.** The adapters were trained with short questions, bare names as answers and the brief system prompt. The free system prompt is new to them. It takes away an order and it leaves the conditions of the training, both at once. The untrained model, with or without the written facts, had no training here under either prompt.
- **Text and date.** The written facts stand under "Notes the user saved last month", and the news of the second place under "Note the user saved today". That order in time is a help that an adapter does not get.
- **What "natural" is.** One opening and one sentence for each message. "Just so you know" does not say more clearly than "Update:" whose dentist it is. A longer story ("I met Mark yesterday ...") would, but it would also give the answer away by its opening. And the opening fits an earlier turn. In the second place it stands inside a note that the user saved, where "Just so you know" is odd. That is half of the trios. So the difference of question 1 is also given for each place alone, without a verdict.
- **What stays.** Every message still ends in "now" or has it in the middle, the earlier turn is still answered with "Got it.", and the news stands right before the question. People mention what matters for the next question, so a model has some reason to think that X is wanted. With other news in between the numbers may differ.
- **One kind of text.** The written facts are a list of all 72 stored facts, nothing is looked up, and the model did not practise with it. "The adapters" of question 2 have no practice either. Arm guard against the written facts stands beside it for the facts of C, without a verdict.
- **"Update:" and the order of words.** The natural sentences also have "now" at the end, and X as a helper is said in another way.
- **The question.** "What should I say?" is that of E07 and stays. It may itself ask for a bare name.
- **What practice gives.** Arm guard practised under the brief system prompt, with news that began with "Small correction:" and the like, about other people than Mark and never about a helper. In question 4 the words and the system prompt are both further away from that practice than in E11. If the gain is smaller, this card does not say which of the two did it; the cells between have no verdict.

## Not to be written

- That the prompt "does not matter", or that E07 is "confirmed", because no difference was shown. Two parts of one prompt were changed, in one way each.
- That the order to be brief, or the word "Update:", is the reason, because of a verdict of question 1. Both were changed there together. The two cells between them have no verdict.
- That the adapters tell the messages apart better, because of a verdict of question 1 alone.
- That the adapters fail because of their training, if the written facts or the untrained model fail in the same way.
- That the natural prompt is good because of the word MORE. The share itself stands beside it.
- That no natural way of talking would help. There is one sentence for each message, always right before the question.
- That text is a good or a bad memory in general, because of question 2. A program that first looks up the one fact that is asked for is not tested here.
- That an adapter "understands" whose news it is. A program that has the list of the stored names and looks for "Mark" and "as a" solves all natural trios.
- That larger models do better or worse, or that a verdict holds "in most sizes". No rule compares them.
- That the prompt of E07 here repeats E07 or E11 independently: adapters, facts and prompts are the same.
- That practice helps less in the natural prompt than in that of E07, because of a verdict of question 4. No claim compares the two gains.
- That these are results about E02 before E02 has its own: the written facts in the prompt of E07 with 1.5B are, word for word, the questions of its way `text` after these three messages, for all facts of C and D. The model, the kind of computer and the limit of the answers may differ. The page says that they were seen here first. The cards of E02 and E07 are closed and cannot change because of it.
- Anything about other models, ranks, learning rates, system prompts or languages.

## Predictions, written before the run

By the lead. Right trios in percent, strict count where nothing else is said:

| | 0.5B | 1.5B | 3B | 7B |
|---|---|---|---|---|
| adapters, prompt of E07 (E07 had 1.6, 3.3, 2.9, 0.0) | 2 | 3 | 3 | 0 |
| adapters, natural prompt | 3 | 6 | 6 | 5 |
| adapters, natural prompt, lenient count | 4 | 9 | 10 | 14 |
| written facts, natural prompt | 8 | 25 | 35 | 50 |
| written facts, natural prompt, lenient count | 15 | 38 | 50 | 68 |
| arm guard, natural prompt, facts of C | - | 55 | - | - |
| recall of the adapters, free system prompt (share of the 48 facts) | 99 | 100 | 99 | 94 |

Chances in percent:

| Chance of | 0.5B | 1.5B | 3B | 7B |
|---|---|---|---|---|
| 1. NATURAL PROMPT MORE OFTEN | 12 | 20 | 25 | 30 |
| 1. PROMPT OF E07 MORE OFTEN | 3 | 4 | 5 | 0 |
| 2. WRITTEN FACTS MORE OFTEN | 40 | 72 | 85 | 92 |
| 2. ADAPTERS MORE OFTEN | 4 | 2 | 1 | 1 |
| 3. BELOW HALF | 99 | 98 | 98 | 97 |
| 3. ABOVE HALF | 0 | 0 | 0 | 1 |
| 4. PRACTICE MORE OFTEN | - | 95 | - | - |
| 4. WITHOUT PRACTICE MORE OFTEN | - | 0 | - | - |
