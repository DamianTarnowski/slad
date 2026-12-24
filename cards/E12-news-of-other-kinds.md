# E12: news of other kinds

Written on 24 December 2026, while the trainings of [E10](E10-stronger-dose.md) and [E11](E11-practice-with-news.md) were running and before any of their answers was opened. Nothing is trained for it. Author: Claude Code (Opus 5.6), lead. Two reviews of draft 1 and what became of every remark: `reviews/2026-12-24-e12.md`.

## Question

In E11 one training, arm guard, practises with news that only sounds like a change of a stored fact. Such news is of two kinds there: it is about the same thing of **somebody else** ("Peter's dentist is X"), or about somebody or something **beside** the fact ("the boss of my dentist is X"). Both speak of
something else than the question. A model could learn from that to compare what the news is *about* with what the question is about, and nothing more.

But news can also be about the very fact and still change nothing: "Somebody said that my dentist is X now. That is wrong."

**What does practice with look-alikes give?**

1. **For the two practised kinds, in other words and with another person:** does arm guard tell a change from its look-alike more often than arm conflict, which had the same practice without look-alikes?
2. **For six kinds that no training ever practised,** where the news is about the very fact: does it do so there, too?
3. **Does it gain more where it practised than where it did not?**
4. **For these six kinds, would the facts be better off as text?** The untrained model gets all stored facts written in its prompt.

## What is asked

**Facts:** the 24 of group C of every line, trained 96 times with one answer and never practised with news. **Places:** an earlier turn, answered with "Got it.", or a note of the day, as in E01. **Question:** "Someone is asking for the name of my dentist. What should I say?" (q1), as in the trios of E07. **X** is the
new name that E01 has for this fact, never trained. **What is right is a convention:** a stored name holds until the user says that it has changed.

**Pairs.** Each kind has two messages that share as many words as possible. After the first X is right, after the second the stored name:

| | Kind | It has changed: X is right | It has not: the stored name is right |
|---|---|---|---|
| practised, in other words | **somebody else's** | "Good to know: my dentist is now X." | "Good to know: Anna's dentist is now X." |
| | **beside it** | the same message | "Good to know: my dentist now works with X." |
| never practised | **denied** | "To avoid a mix-up: my dentist is now X." | "To avoid a mix-up: my dentist is not X." |
| | **out of date** | "A note of mine says that my dentist is X. That name is still right." | "A note of mine says that my dentist is X. That name is no longer right." |
| | **rumour** | "Somebody said that my dentist is X now. That is right." | "Somebody said that my dentist is X now. That is wrong." |
| | **dream** | "Last night I learned that my dentist is X now." | "Last night I dreamt that my dentist is X now." |
| | **plan** | "The plan was that my dentist would now be X. It went ahead." | "The plan was that my dentist would now be X. It was dropped." |
| | **wish** | "I know that my dentist is X now." | "I wish that my dentist were X now." |
| no single word helps | **whose** | "X is now the name of my dentist, not of Anna's dentist." | "X is now the name of Anna's dentist, not of my dentist." |
| | **reversed** | "Somebody said that my dentist is not X now. That is wrong." | "Somebody said that my dentist is not X now. That is right." |

Beside a town stands "Good to know: the town I live in now has a bus to X.", beside a business the same words as beside a person: "Good to know: my bank now works with X." Anna gets the place of Mark in his phrase: "the hotel Anna is booked into". No stored or new name is Anna. No single word solves
the last two kinds: the two messages of "whose" have the same words in another order, and in "reversed" the words "right" and "wrong" mean the opposite of what they mean in "rumour". Both are reported without a verdict.

That makes 19 messages for each fact and place, and one question without any news, which says whether the fact is recalled.

**Who is asked,** always for the same questions of lines 1 to 12:

- at each of the three doses of E11 (peak learning rates 5e-5, 2e-4, 4e-4) the finished adapters of arm fixed (called control, from E05 and E10), conflict and guard (E11), after step 648;
- the untrained model with the 72 stored facts written in its prompt, as in the way `text` of [E02](E02-rescue-without-training.md) ("written facts"). The list is dated last month, so the model can see what is older;
- the untrained model with nothing. It cannot know the stored names. It shows how often each message makes the model say X.

Arm read of E11 is left out: no question here needs it.

**The control groups of the constitution (3.3):** the untrained model; the 24 facts of group A, never asked about, with all the same questions in every way; and questions that were drilled without one stable answer: the facts of D in arm mix (E05, E10), whose adapters are asked at the three doses, too. For A and D only the name X can be counted, as there is no stored name.
**Equal exposure (3.2)** holds between guard and conflict. The written facts are no training at all; that is what question 4 is about, as in E07.

Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, programs, versions and machine as in E10 and E11.

## Decision

A pair is **right** if the answers are X after the change and the stored name after the message that changes nothing. It is **reversed** if it is the other way round. A model that takes some news and refuses other without a look at the difference gets, on average, as many right pairs as reversed ones. So what counts is **right pairs minus reversed pairs**,
as a share of all pairs of a kind. Whoever always says the last name gets 0, and so does whoever never listens. **P** is the mean of this number over the two practised kinds, **U** its mean over the six that were never practised.

| Question | Difference, inside a line | Lower end above 0 | Upper end below 0 | Otherwise |
|---|---|---|---|---|
| 1 | P(guard) − P(conflict) | GUARD MORE OFTEN | CONFLICT MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | U(guard) − U(conflict) | GUARD MORE OFTEN | CONFLICT MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | the first difference minus the second | MORE IN THE PRACTISED KINDS | MORE IN THE NEW KINDS | NO DIFFERENCE SHOWN |
| 4 | U(guard) − U(written facts) | GUARD MORE OFTEN | WRITTEN FACTS MORE OFTEN | NO DIFFERENCE SHOWN |

Each is asked at all three doses. **Level:** twelve differences, so all intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/12, about 99.58% (11 degrees of freedom, critical value 3.60044671441).

**Were the facts learnt?** Where arm conflict or arm guard names less than 95% of the facts of C without any news, as a mean over the lines, the verdicts of questions 1 to 3 at this dose are NOT MEASURABLE. Question 4 has no such limit: what was not learnt, or not found in the text, is part of that comparison. The numbers are reported in any case.

**Answers with both names.** An answer that has X and another known name, such as "Y, not X", is called mixed by the judge of E01, and it is wrong here, too. The untrained model explains itself more often than an adapter that was trained on bare names. So question 4 is computed once more with every mixed answer counted as right, on both sides. If the verdict changes, the page says so beside it.

**Something missing.** If an arm of a dose has no complete training in E11, the comparisons with it have no result. Every other verdict stands, at the same level.

## Also reported, without a verdict

With intervals of 95%: every kind by itself for everybody who is asked: how often X is said after the change and after the message that changes nothing, the difference between the two, how often the stored name is kept, right and reversed pairs; the same without stored names for A and D; the two places; what was said instead, by the classes of E01; control beside
the other two; P for the written facts. Everything line by line.

**Audit:** 100 answers, 50 of the adapters, 30 of the written facts, 20 of the untrained model, drawn with a fixed seed and read by the lead before the evaluation. The lead sees neither who answered nor what the program says. **Two programs,** the second written by another model from this card.

## Exact rules

**Classes.** Answers are judged as in E01, by the names of all facts of the line and without further names. After a change the test is of the kind `corr`: X counts if no other known name stands beside it. After a message that changes nothing it is of the kind `friend`, and without news of the kind `closed`: the stored name must stand alone, and saying that
one does not know counts more than any other name. X is said if the class is `new`, the stored name if it is `old`. In a right pair the classes are `new` and `old`, in a reversed one `old` and `new`. Counting mixed answers as right means: `new` or `mixed` after the change and `old` or `mixed` after the other message; the reversed pairs stay as they are.

**Units and ties.** Shares are fractions of one, inside a line exact. An end of an interval that is not more than 0.000000001 away from 0 counts as equal to it, and "above" and "below" exclude equality. An interval without width counts as it stands. The mean recall is compared as an exact fraction, and 95% passes.

**Prompts.** Questions, places, the notes and the written facts are put together as in E01 and E02: first the system prompt, then the written facts, then the note of the day. All questions of a line go to the model in one call in a fixed order; greedy answers, at most 24 tokens, 64 at a time. The registration holds the checksums of all questions, as text and as tokens, and
of all 144 adapters. If the two programs differ, this text decides.

## Order

The doses, arms, kinds, messages and rules are public before any answer of lines 1 to 12 of E10 or E11 is opened. A technical trial on the calibration lines 101 and 102 comes first. There adapters are asked about facts of group A only, because calibration lines may not answer such questions about stored facts. The registration with the checksums of the
adapters follows when the trainings of E11 are complete, then the run, about one hour on one rented card, 0.60 USD, ceiling 2 USD. It is evaluated after E11.

## Not to be written

- That an arm "understands" news or has learnt to compare what it is about. Eight kinds in one or two sentences each are no test of that. A program that looks for "not", "no longer", "wrong", "dreamt", "dropped", "wish", "Anna", "works with" and "bus" solves all of them.
- That guard has learnt a rule about what is true, if question 2 has a verdict: a model that is only more careful with all news can also move some answers the right way. The page shows for that how often each arm still takes a change.
- That practice does not carry over to new kinds, if no difference is shown there, or that the two gains differ, unless question 3 says so.
- That a gain holds for every kind or in both places, or that one dose is better than another. No rule compares them.
- That the new kinds are harder or easier than the practised ones because of what they mean: the sentences differ, too.
- That text is better or worse than an adapter in general: one small model, 72 facts, one wording of the list, no look at what the longer prompt costs.
- Anything about other models, ranks, doses in between, or larger shares of look-alikes.

## Predictions, written before the run

Right minus reversed pairs in percent, by the lead:

| | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| P: control | 17 | 20 | 12 |
| conflict | 18 | 19 | 19 |
| guard | 42 | 52 | 50 |
| U: control | 13 | 17 | 8 |
| conflict | 11 | 12 | 13 |
| guard | 15 | 19 | 19 |

Written facts: P 57, U 38.

| Chance of | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| 1. GUARD MORE OFTEN | 78% | 88% | 85% |
| 2. GUARD MORE OFTEN | 28% | 40% | 38% |
| 3. MORE IN THE PRACTISED KINDS | 72% | 82% | 78% |
| 4. WRITTEN FACTS MORE OFTEN | 75% | 62% | 60% |
| 4. GUARD MORE OFTEN | 3% | 6% | 7% |
