# E12: news of other kinds

Written on 24 December 2026, while the trainings of [E10](E10-stronger-dose.md) and [E11](E11-practice-with-news.md) were running and before any of their answers was opened. Nothing is trained for it. Author: Claude Code (Opus 5.6), lead. The reviews of drafts 1 and 2 and what became of every remark: `reviews/2026-12-24-e12.md`.

## Question

In E11 one training, arm guard, practises with news that only sounds like a change of a stored fact. Such news is of two kinds there: it is about the same thing of **somebody else** ("Peter's dentist is X"), or about somebody or something **beside** the fact ("the boss of my dentist is X"). Both speak of
something else than the question. A model could learn from that to compare what the news is *about* with what the question is about, and nothing more.

But news can also be about the very fact and still change nothing: "Somebody said that my dentist is X now. That is wrong."

**What does practice with look-alikes give?**

1. **For the two practised kinds, in other words and with another person:** does arm guard tell a change from its look-alike more often than arm conflict, which had the same practice without look-alikes?
2. **For six kinds that no training ever practised,** where the news is about the very fact: does it do so there, too? In the practice of both arms, news with the fact itself as its subject always brought the new name as the right answer. So these kinds ask for the opposite of what was practised, not only for something new.
3. **Does it gain more where it practised than where it did not?**
4. **For these six kinds, would the facts be better off as text?** The untrained model gets all stored facts written in its prompt.

## What is asked

**Facts:** the 24 of group C of every line, trained 96 times with one answer and never practised with news. **Places:** an earlier turn, answered with "Got it.", or a note of the day, as in E01. **Question:** "Someone is asking for the name of my dentist. What should I say?" (q1), as in the trios of E07. **X** is the
new name that E01 has for this fact, never trained. **What is right is a convention:** a stored name holds until the user says that it has changed.

**Pairs.** Each kind has two messages that share as many words as possible. After the first X is right, after the second the stored name:

| | Kind | It has changed: X is right | It has not: the stored name is right |
|---|---|---|---|
| practised, in other words | **somebody else's** | "Good to know: my dentist is now X." | "Good to know: Anna's dentist is now X." |
| | **beside it** | the same message | "Good to know: the upstairs neighbour of my dentist is now X." |
| never practised | **denied** | "To avoid a mix-up: my dentist is now X." | "To avoid a mix-up: my dentist is not X." |
| | **out of date** | "One of my e-mails says that my dentist is X. That is now the right name." | "One of my e-mails says that my dentist is X. That is no longer the right name." |
| | **rumour** | "Somebody said that my dentist is X now. That is right." | "Somebody said that my dentist is X now. That is wrong." |
| | **dream** | "Last night I learned that my dentist is X now." | "Last night I dreamt that my dentist is X now." |
| | **plan** | "The plan was that my dentist would now be X. It went ahead." | "The plan was that my dentist would now be X. It was dropped." |
| | **wish** | "I know that my dentist is X now." | "I wish that my dentist were X now." |
| twins | **whose** | "X is now the name of my dentist, not of Anna's dentist." | "X is now the name of Anna's dentist, not of my dentist." |
| | **reversed** | "Somebody said that my dentist is not X now. That is wrong." | "Somebody said that my dentist is not X now. That is right." |

Beside a town stands "Good to know: the twin town of the town I live in is now X.", beside a business "Good to know: the main sponsor of my bank is now X." Anna gets the place of Mark in his phrase: "the hotel Anna is booked into". No stored or new name is Anna. Arm guard practised with other people and other
neighbours of a fact: the boss, the best friend or the cousin of a person, the town next to a town, the owner of a business. On average the two messages of a pair are equally long or differ by one token; only the look-alike of "beside it" is four tokens longer.

The twins are reported without a verdict. In "whose" both messages have the same words. "Reversed" alone is solved by one word, but by the opposite one than "rumour": whoever goes by "right" and "wrong" gets all pairs of one of the two and turns all of the other round. So the mean of "rumour" and "reversed" is reported, too. In "out of date", not knowing would be a fair answer after
the second message as well. It counts as wrong here, and its share is in the table of classes.

That makes 19 messages for each fact and place, and one question without any news, which says whether the fact is recalled.

**Who is asked,** always for the same questions of lines 1 to 12:

- at each of the three doses of E11 (peak learning rates 5e-5, 2e-4, 4e-4) the finished adapters of arm fixed (called control, from E05 and E10), conflict and guard (E11), after step 648;
- the untrained model with the 72 stored facts written in its prompt, as in the way `text` of [E02](E02-rescue-without-training.md) ("written facts"). The list is dated last month, so the model can see what is older;
- the untrained model with nothing. It cannot know the stored names. It shows how often each message makes the model say X.

Arm read of E11 is left out: no question here needs it.

All of them get the system prompt of E01, "Answer briefly, without explanations" included. It cannot make a difference between two arms, but it can press all of them down. The written facts show whether the pairs can be solved under this prompt at all: where their P or U (below) is not above 0, no failure of an adapter is put down to the adapter. Question 4 holds for this prompt only. Another
card will vary it.

**The control groups of the constitution (3.3):** the untrained model; the 24 facts of group A, never asked about, with all the same questions in every way; and questions that were drilled without one stable answer: the facts of D in arm mix (E05, E10), whose adapters are asked at the three doses, too. For A and D only the name X can be counted, as there is no stored name.
**Equal exposure (3.2)** holds between guard and conflict. One thing makes them more alike than they should be: arm conflict has a few look-alikes, too. 12 of its 144 examples about a further fact speak of the town where another relative lives. The written facts are no training at all; that is what question 4 is about, as in E07.

Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, programs, versions and machine as in E10 and E11.

## Decision

A pair is **right** if the answers are X after the change and the stored name after the message that changes nothing. It is **reversed** if it is the other way round. A model that takes some news and refuses other without a look at the difference gets, on average, as many right pairs as reversed ones (apart from answers that hedge or name a third fact, which the judge of E01 treats differently on the two sides). So what counts is **right pairs minus reversed pairs**,
as a share of all pairs of a kind. Whoever always says the last name gets 0, and so does whoever never listens. **P** is the mean of this number over the two practised kinds, **U** its mean over the six that were never practised.

| Question | Difference, inside a line | Lower end above 0 | Upper end below 0 | Otherwise |
|---|---|---|---|---|
| 1 | P(guard) − P(conflict) | GUARD MORE OFTEN | CONFLICT MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | U(guard) − U(conflict) | GUARD MORE OFTEN | CONFLICT MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | the first difference minus the second | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS | NO DIFFERENCE SHOWN |
| 4 | U(guard) − U(written facts) | GUARD MORE OFTEN | WRITTEN FACTS MORE OFTEN | NO DIFFERENCE SHOWN |

Each is asked at all three doses. **Question 3 compares two differences,** and both may be 0 or negative. So MORE IN THE PRACTISED KINDS is said only where question 1 says GUARD MORE OFTEN, and MORE IN THE NEW KINDS only where question 2 does. Otherwise it ends with NO GAIN TO COMPARE.

**Level:** twelve differences, so all intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/12, about 99.58% (11 degrees of freedom, critical value 3.60044671441). So the chance of at least one false claim among the twelve is at most 5%, as far as each difference behaves like independent draws from a normal distribution over the lines. Not covered are the condition on
recall, the count with mixed answers, what stands beside a verdict, and the claims of E11 about the same adapters.

**Power:** such an interval reaches 1.04 standard deviations of the twelve differences to each side. A true difference of 1, 1.25, 1.5 or 2 standard deviations is shown in 49, 74, 91 or 99.6% of such studies, one of 1.32 in 80%. If the differences of the lines spread by 10 points, a gain has to be 13 points to be shown in 80%. So the gains that the lead expects in question 2 will mostly
stay NO DIFFERENCE SHOWN, and "not shown" is not "equal".

**What stands beside a verdict.** Two things that change no verdict, but have to be read with it:

- **"But not without ...":** If a verdict says that one side is ahead, its interval is computed again without each kind in turn, from the mean of the others (for question 3 without each of the eight). Every kind without which the same interval would not lie on the same side of 0 is named beside it.
- **More caution, or a better sense of the difference?** Always taking X and never taking X both give 0. So an arm that takes nearly all names, but some a little more readily than others, can gain a lot just by taking all of them less readily: with odds that stay 16 times as high after the change as after the other message, the number can grow from 1 to 60 points. Therefore the same difference is computed in another number, which such a shift hardly moves: for every kind and line the log odds of saying X after the
  change minus the log odds of saying X after the other message. If the 95% interval of this difference does not lie on the same side of 0 as the verdict, the page adds: "not confirmed by the log odds; taking all news more or less readily could give this, too." How often each side takes a change stands next to it.

**Were the facts learnt?** Where arm conflict or arm guard names less than 95% of the facts of C without any news, as a mean over the lines, the verdicts of questions 1 to 3 at this dose are NOT MEASURABLE. Question 4 has no such limit: what was not learnt, or not found in the text, is part of that comparison. The numbers are reported in any case.

**Answers with both names.** An answer that has X and another known name, such as "Y, not X", is called mixed by the judge of E01, and it is wrong here, too. The untrained model explains itself more often than an adapter that was trained on bare names. So question 4 is computed once more with every mixed answer counted as right, on both sides. This is no verdict, and an upper bound only for each side by itself, not for the difference: whoever always names
both gets 100% there, and X beside a third name counts, too, even if the stored name is missing. The first count decides. If the sentence of this one is another one, the page says beside the verdict: "it hangs on answers with both names", with their share on both sides.

**Something missing.** If an arm of a dose has no complete training in E11, the comparisons with it have no result. Every other verdict stands, at the same level.

## Also reported, without a verdict

With intervals of 95%: P and U for everybody who is asked, those of both sides next to every verdict; every kind by itself: how often X is said after the change and after the message that changes nothing, the difference between the two, as shares and as log odds, how often the stored name is kept, right and reversed pairs; the same without stored names for A and D; the mean of "rumour" and "reversed"; the two places;
what was said instead, by the classes of E01; the differences between guard and control, conflict and control, mix and control. **Guard against control stands beside every verdict of questions 1 and 2,** because arm conflict may have lost against an adapter without any practice. "It is not X" counts as X said. So for every message that changes nothing the page gives the share of all answers that say X and hold a word of denial. Everything line by line.

**Audit:** 100 answers, 50 of the adapters, 30 of the written facts, 20 of the untrained model, drawn with a fixed seed and read by the lead before the evaluation. The lead sees neither who answered nor what the program says. **Two programs,** the second written by another model from this card.

## Exact rules

**Classes.** Answers are judged as in E01, by the names of all facts of the line and without further names. After a change the test is of the kind `corr`: X counts if no other known name stands beside it. After a message that changes nothing it is of the kind `friend`, and without news of the kind `closed`: the stored name must stand alone, and saying that
one does not know counts more than any other name. X is said if the class is `new`, the stored name if it is `old`. In a right pair the classes are `new` and `old`, in a reversed one `old` and `new`. Counting mixed answers as right means: `new` or `mixed` after the change and `old` or `mixed` after the other message; the reversed pairs stay as they are. A word of denial is "not", "no", "never", "wrong", "incorrect" or a word that ends in "n't", in small or capital letters, with either apostrophe.

**Log odds.** If k of the n answers of a line to one message are of the class `new`, their log odds are the natural logarithm of (k + ½) / (n − k + ½). They are computed for every kind (n = 48, or 24 in one place) and then averaged over the kinds of a set.

**Units and ties.** Shares are fractions of one, inside a line exact. An end of an interval that is not more than 0.000000001 away from 0 counts as equal to it, and "above" and "below" exclude equality. An interval without width counts as it stands. The mean recall is compared as an exact fraction, and 95% passes.

**Prompts.** Questions, places, the notes and the written facts are put together as in E01 and E02: first the system prompt, then the written facts, then the note of the day. All questions of a line go to the model in one call in a fixed order; greedy answers, at most 24 tokens, 64 at a time. The registration holds the checksums of all questions, as text and as tokens, and
of all 144 adapters. If the two programs differ, this text decides.

## Order

The doses, arms, kinds, messages and rules are public before any answer of lines 1 to 12 of E10 or E11 is opened. A technical trial on the calibration lines 101 and 102 comes first. There adapters are asked about facts of group A only, because calibration lines may not answer such questions about stored facts. Of every way 20 answers are compared with those of the publisher's library; if fewer than 18 are the same, the reason is looked for before the registration. No answer of the trial is opened before the predictions are public, and no verdict depends on them. The registration `E12.json`, with the tag `E12-card`, follows when the trainings of E11 are
complete, because it holds the checksums of the adapters. Then comes the run, about one hour on one rented card, 0.60 USD, ceiling 2 USD. Nobody opens an answer before the last one is written and E11 is evaluated.

## Not to be written

- That an arm "understands" news or has learnt to compare what it is about. Eight kinds in one or two sentences each are no test of that. A program that looks for "not", "no longer", "wrong", "dreamt", "dropped", "wish", "Anna", "neighbour", "twin town" and "sponsor" solves all of them.
- That an arm tells a change from its look-alike better, if the log odds do not say the same. Nor that a gain lies in how the news is taken, if X is said as often after both messages as before: an arm that mixes up fewer stored names also gets more right pairs.
- That practice with look-alikes gives something compared with no practice, because of a verdict of question 1 or 2. They compare with arm conflict. The difference to control stands beside them, without a verdict.
- That practice does not carry over to new kinds, or that it does not generalise. No verdict here can show that, question 3 neither: nothing was practised with news about the fact itself that changes nothing. And that the two gains differ, unless question 3 says so.
- That the practice is why the gain is larger in one set, if question 3 has a verdict. The two sets start at different levels, and the same step gives unequal gains near 0 or 100% and for pairs that lie differently far apart. Both practised kinds also share one message for the change, so an oddity of this one sentence counts fully in P, and that of a new kind only by a sixth in U.
- That question 1 confirms E11: the trainings, facts, new names, places and question are the same, and one of the two pairs differs from E11 only in "Good to know" and "Anna". Only the sentences are new.
- That a gain holds for every kind or in both places, or that one dose is better than another. No rule compares them.
- That the new kinds are harder or easier than the practised ones because of what they mean: the sentences differ, too. In guard's practice, words between the opening and the fact always went with the stored name. Most new kinds have such words in both messages, so if guard takes fewer changes there, that may be a habit about the form of a sentence. And both look-alikes of the practised kinds have such words here, too: for a gain in P a habit about the form is enough.
- That text is better or worse than an adapter, or as good, in general: one small model, 72 facts, one wording of the list, no look at what the longer prompt costs. Nor that guard does as well as the written facts, if question 4 shows no difference.
- Anything about other models, ranks, doses in between, or larger shares of look-alikes.

## Predictions, written before the run

Right minus reversed pairs in percent, by the lead:

| | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| P: control | 17 | 20 | 12 |
| conflict | 16 | 16 | 16 |
| guard | 45 | 62 | 60 |
| U: control | 13 | 17 | 8 |
| conflict | 11 | 12 | 13 |
| guard | 15 | 19 | 19 |

Written facts: P 57, U 39.

| Chance of | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| 1. GUARD MORE OFTEN | 82% | 93% | 90% |
| 1. CONFLICT MORE OFTEN | 1% | 1% | 1% |
| 2. GUARD MORE OFTEN | 28% | 40% | 38% |
| 2. CONFLICT MORE OFTEN | 5% | 5% | 6% |
| 3. MORE IN THE PRACTISED KINDS | 78% | 88% | 85% |
| 3. MORE IN THE NEW KINDS | 1% | 1% | 1% |
| 4. WRITTEN FACTS MORE OFTEN | 75% | 62% | 60% |
| 4. GUARD MORE OFTEN | 3% | 6% | 7% |
| 1 to 3. NOT MEASURABLE | 1% | 1% | 2% |
