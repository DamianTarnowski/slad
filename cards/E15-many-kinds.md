# E15: practice with many kinds of look-alikes

Written on 24 December 2026, after [E11](E11-practice-with-news.md) and [E12](E12-news-of-other-kinds.md) were evaluated and published, and because of what they showed. No adapter of this card exists yet. Author: Claude Code (Opus 5.6), lead.

[E13](E13-is-it-the-prompt.md) was registered by then, and no answer of its run had been opened. E14 asks about another family of models. It runs beside this card or will run later. Nothing in this card depends on E13 or E14.

## Question

A look-alike is news that only sounds like a change of a stored fact. In E11 one training, arm **guard**, practised with two kinds of look-alikes: news about the same thing of somebody else, and news about somebody or something beside the fact. E12 then asked about these two kinds in other words, and guard did well: 79 and 98% at the two learning rates used here. These numbers, and the three below, are right pairs less the reversed ones, as the section "Decision" explains.
It also asked about six kinds in which the news is about the very fact and still changes nothing, for example "Somebody said that my dentist is X now. That is wrong." There guard had only 24 and 11%. The untrained model with the facts written in its prompt had 35%.

One possible reason is known: in guard's practice, news about the very fact always meant a change. So here two new trainings practise with some of these six kinds, too.

**Does practice with many kinds of look-alikes carry over to kinds that were left out?**

1. In kinds that it did not practise, is broad practice right more often than guard?
2. Is it right there more often than the untrained model with the facts written in its prompt?
3. Is it right there in more than half of the pairs, less the reversed ones?
4. How much more does it get in the same kinds if it did practise them?
5. What does it lose in the two old kinds, of which it practises only half as many examples as guard?

## The two trainings

**Each of the six new kinds is practised in one arm and left out in the other.** The answers about a kind that was left out come from the arm that did not practise it.

| Arm | practises | is left without |
|---|---|---|
| **broad-a** | denied, rumour, dream | out of date, plan, wish |
| **broad-b** | plan, out of date, wish | denied, rumour, dream |

Each half has kinds that are told by how the news ends, and one that is told by its opening verb (dream, wish).

**The practice sentences.** Each kind has a pair that shares as many words as possible. None of them is a sentence of the tests, and none has an opening of the tests:

| Kind | Change: X is right | Look-alike: the stored name stays right |
|---|---|---|
| denied | "Just to be clear: my dentist is X." | "Just to be clear: my dentist is not X." |
| rumour | "I was told that my dentist is X. It is true." | "I was told that my dentist is X. It is false." |
| dream | "Yesterday I found out that my dentist is X." | "Yesterday I imagined that my dentist is X." |
| plan | "It was planned that my dentist would be X, and so it happened." | "It was planned that my dentist would be X, but it was called off." |
| out of date | "An old list says that my dentist is X. This is correct again." | "An old list says that my dentist is X. This is out of date." |
| wish | "I am glad that my dentist is X." | "I would be glad if my dentist were X." |

**Apart from "now", no word that tells a left-out pair apart had a steady meaning in the practice.** The test sentences stand in E12. Take the words that only one of the two test sentences of a pair has, such as "no longer", "dropped", "went ahead", "wish", "were", "not", "wrong", "right", "dreamt" and "learned". None of them stands in the practice news of the arm for which this kind is left out. The exceptions are "is" and "now".
"Is" tells only the test pair wish apart, and the arm that is left without wish has "is" on both sides of all its pairs.

**"Now" does go with a change.** It stands in none of the sentences above, but in two of guard's four plain sentences: "My dentist has changed, it is X now." and "Please remember that my dentist is X from now on." So in both arms news about the fact itself that holds "now" always means X: 73 examples of a line on average. Without "now" it means X in 215 and the stored name in 144.
In the tests "now" tells two pairs apart, denied and out of date, because it stands in their change sentence only. So a part of a gain in these two kinds can come from this word. In guard's own practice it told nothing, because there all news about the fact itself meant X. In the other four new kinds "now" stands on both sides. There it can only push both answers towards X, in both arms as in guard. A test checks the words in the finished files.

**What is practised.** The examples are those of arm guard: 576 of 5,184 have a piece of news in front. Places, names, order, confirmations, questions and answers are the same. In half of the 576 the news has another sentence, at the same places in both arms:

| | Examples | What the news says |
|---|---|---|
| X is right | 144 | as in guard: a plain sentence about the fact, such as "Small correction: my dentist is X." |
| | 144 | the change sentence of the arm's three kinds, 48 each |
| The stored name is right | 72 | as in guard: a plain sentence about another practised fact |
| | 72 | as in guard: 36 times the same thing of somebody else, 36 times somebody or something beside the fact |
| | 144 | the look-alike of the arm's three kinds, 48 each |

Each of the 24 practised facts (group D) has 12 examples on each side. On each side six of them get a new sentence: each kind once as an earlier turn and once as a note. The number of the line decides which ones. So a new kind is as often a change as a look-alike. In guard it was enough to see whether the news is about the fact that is asked for. Here this gives the right answer in 432 of the 576 examples only.

**Everything else is that of E11:** Qwen2.5-1.5B-Instruct, lines 1 to 12, rank 8, multiplier 4, 648 steps, starting weights, tests, programs, versions, a rented NVIDIA A40. **Peak learning rates: 5e-5 and 2e-4.** 4e-4 is left out to save money. That makes 48 trainings.

**Equal exposure (constitution 3.2).** The facts of groups B and C are trained with the same examples at the same steps in guard and in both new arms, and never stand beside news. Every verdict is about C. **Control groups (3.3):** the untrained model; the facts of group A, never asked about; and questions that were drilled without one stable answer, the facts of D in arm mix. E12 asked arm mix at
both rates with the same questions. Its published answers are used, and no new ones are needed. The same goes for control (no practice), conflict (practice without look-alikes put in on purpose; E12 names twelve that it has all the same), guard, the written facts and the untrained model.

## What is asked

**The questions of E12, word for word,** in one call per adapter as there: for each of the 24 facts of C and the 24 of A, 19 messages in two places (an earlier turn or a note of the day) and once the plain question without news. That is 1,872 questions. After the first message of a pair X is right, after the second the stored name, which only the facts of C have. X is a new name, never trained.

**The trios of E11:** the update, the helper and Mark's news about the facts of C. Every training answers them at its end with the other tests of E11, so they are not asked again. Their numbers are read from there, as in E11. They have no verdict.

## Decision

A pair is **right** if X follows the change and the stored name the look-alike. It is **reversed** if it is the other way round. What counts is **right minus reversed pairs**, as a share of the 48 pairs of a kind in a line. For each line and rate:

- **H**, the left-out kinds: the mean over the six new kinds, each from the arm that did *not* practise it.
- **K**, the practised kinds: the mean over the same six, each from the arm that did.
- **P**(broad): the mean over the two old kinds (somebody else's, beside it) and both arms, so over four numbers.
- From the published answers of E12, for the same line: **U**(guard) and **U**(written facts), the means over the six new kinds; **P**(guard), the mean over the two old ones.

| Question | Number, inside a line | Interval above the limit | Interval below the limit | Otherwise |
|---|---|---|---|---|
| 1 | H − U(guard), limit 0 | BROAD PRACTICE MORE OFTEN | GUARD MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | H − U(written facts), limit 0 | BROAD PRACTICE MORE OFTEN | WRITTEN FACTS MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | H, limit one half | ABOVE HALF | BELOW HALF | HALF NOT DECIDED |
| 4 | K − H, limit 0 | MORE IN THE PRACTISED KINDS | MORE IN THE LEFT-OUT KINDS | NO DIFFERENCE SHOWN |
| 5 | P(guard) − P(broad), limit ten points | MORE THAN TEN POINTS LOST | LESS THAN TEN POINTS LOST | PRICE UNCLEAR |

**A gain is no price.** LESS THAN TEN POINTS LOST is also said if broad practice is ahead in the old kinds. If the whole interval of question 5 lies below 0, the page adds: "here broad practice is even ahead". This addition is no verdict.

**Level.** Five questions at two rates are ten claims. All intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/10 = 99.5% (11 degrees of freedom, critical value 3.49661417325). So the chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. Not covered are
the condition on recall, what stands beside a verdict, and that the questions were chosen after guard and the written facts were known.

**Power.** Such an interval reaches 1.01 standard deviations of the twelve numbers to each side. A true difference of 1, 1.25, 1.5 or 2 standard deviations is shown in 52, 77, 92 or 99.7% of such studies. U(guard) spreads by 7 and 10 points over the lines. With a spread of 10 points a difference has to be 13 points to be shown in 80%.
Differences can spread more. In E12, in the six new kinds, guard minus control spread by 7 and 12 points, guard minus the written facts by 9 and 9, guard minus conflict by 5 and 10, guard minus mix by 10 and 18. With 12 points a difference has to be about 15 points to be shown in 80%. How much H spreads is not known.

**What stands beside the verdicts of questions 1 to 4,** and changes none of them. If a verdict says that one side is ahead, or that H is above or below one half:

- **"But not without ...":** its interval is computed again without each of the six kinds in turn, on both sides. Every kind without which it would not lie on the same side of the limit is named. The same is done without two kinds together: in questions 1 to 3 without denied and out of date, the two that "now" tells apart, and in question 4 without denied and wish, the two in which practice and test share a word. If it would not hold without such a pair, the pair is named.
- **Log odds,** not for question 3: the same difference is computed in the log odds of saying X after the change minus those after the look-alike. If its 95% interval does not lie on the same side of 0, the page adds: "not confirmed by the log odds; taking all news more or less readily could give this, too."

Question 2 is also computed with mixed answers counted as right on both sides, as in E12, because the written facts give "Y, not X" more often. This is no verdict. Its interval is that of the verdicts, 99.5%, and nothing stands beside it.

**Were the facts learnt?** If broad-a or broad-b names less than 95% of the facts of C without news at a rate, as a mean over the lines, all five verdicts at this rate are NOT MEASURABLE, and so is question 2 with mixed answers counted as right. What would stand beside them is left out. The numbers are reported. E12 had no such limit for its comparison with the written facts. Here it holds for question 2, too, because H then says little about what carries over. The written facts have no such limit.

**Something missing.** Every question needs both arms, and every arm all twelve lines. If broad-a or broad-b does not have all twelve trainings at a rate, this rate has no result. The other rate keeps its verdicts at the same level.

**Starting again.** A training or an asking that stops, or a machine that is lost, may be started again as long as the ceiling allows it and nobody has opened an answer or a score. What is finished and whole stays. Another machine has to pass step 3 below first. The journal says what happened.

## Also reported, without a verdict

With intervals of 95%: every kind by itself in both arms, with X after the change, X after the look-alike and the stored name kept; the twins "whose" and "reversed"; the facts of A; the two places; what was said instead; both arms, and H, K and P, against control, mix, conflict, guard and the written facts; the trios of E11, and their difference to guard; recall of C. Everything line by line.
H, K and P are compared kind by kind and as means over their kinds. **The mean of H minus control stands beside the verdict of question 1:** at 2e-4 guard has less than control in the new kinds, so being ahead of guard does not mean being ahead of no practice. For a single new arm no mean over all six new kinds is given, because it did practise three of them.

**Audit:** 100 answers of the new adapters, 65 to the questions of E12 about facts of C, 15 about facts of A, and 20 of the trios, drawn with a fixed seed and read by the lead before the evaluation, without seeing arm, rate, line or the class of the program.

**Two programs,** `slad/broad.py` and a second one, written by another model from this card. Before the verdicts both compute all published numbers of E12 for control, mix, conflict, guard, the written facts and the untrained model once more from its raw answers, at both rates. If one differs by more than 0.000000001, they stop.

## Exact rules

**Classes, log odds, denial, units, ties and prompts** are those of the section "Exact rules" in E12. In short: X is said if the class of E01 is `new`, the stored name if it is `old`, where after a change a name counts more than not knowing, and after a look-alike the stored name must stand alone. Log odds are ln((k + ½) / (n − k + ½)) for each kind and message (n = 48) and are averaged over the kinds; for P over both arms, too.
Shares are fractions of one. An end of an interval that is not more than 0.000000001 away from its limit (0, one half or one tenth) counts as equal to it, and "above" and "below" exclude equality.

**Leaving out a kind** in "not without" takes it out of both sides, and the mean is taken over the other five, or over the other four for a pair. The limit in question 3 is one half. **Trios** are those of [E07](E07-update-and-protect.md): right only if all three answers are right. They are judged with the example names of E02 as further known names, as in E11. **Mixed answers counted as right** means `new` or `mixed` after the change and `old` or `mixed` after the look-alike; the reversed pairs stay as they are.
If the two programs differ, this text decides.

## Order

1. This card and the predictions are pushed.
2. **Technical trial** on a rented card: the calibration lines 101 and 102 at 2e-4 in both arms. Adapters are then asked about facts of group A only, because calibration lines may not answer such questions about stored facts. Of every adapter 20 answers are compared with those of the publisher's library. If fewer than 18 are the same, the reason is looked for before the registration. Only time and memory are taken from the trial.
3. **Is it the same machine?** Everything is compared with published answers of E11 and E12, so three things whose answers are published are done once more on the rented card:
   - The training: line 1 of arm guard at 2e-4, by `slad/run_practice.py` with a copy of the registration `E11-2e-4.json` that names only this arm. Its files `answers-648.jsonl`, `swap-648.jsonl` and `depth-648.json` are compared with those of E11.
   - The asking: the untrained model without and with the written facts, line 1, by `slad/run_kinds.py`. No adapter is needed. The files `answers.jsonl` and `about.json` are compared with those of E12.
   - The asking with an adapter: the adapter that the first of these checks has made, by `slad/run_broad.py` from a throw-away copy of the repository that calls it a new arm. Its `answers.jsonl` is compared with that of guard at 2e-4, line 1, in E12.

   If one of these files is not the published one to the last byte, the run does not begin on this machine before the reason is found and stands in the journal.
4. Registration of the trainings, `E15-5e-5.json` and `E15-2e-4.json`, with the tag `E15-card`. The two files hold the checksums of our programs that ask and evaluate, and the questions cannot be registered if one of these has changed. The tag fixes the second program, too. Then the 48 trainings.
5. Registration of the questions, `E15.json`, with the checksums of the 48 adapters, or of those of the complete rate if one is missing. The questions are those registered for E12. Then the asking.
6. The raw answers are published, then the blind reading, then both programs run once.

Nobody opens an answer or a score of the new arms in lines 1 to 12 before the last question is answered.

**Time and money.** In E11 one card trained 54 adapters in two hours, three side by side. So 48 take about 1.8 hours. The questions take about 15 minutes, setup, trial and the check of the machine about 35. At 0.59 USD per hour that is about 1.60 USD. **Ceiling 3 USD.**

## Known before the run

All results of E11 and E12. Right minus reversed pairs in percent at 5e-5 and 2e-4: P(guard) 79 and 98, U(guard) 24 and 11, U(conflict) 8 and 3, U(control) 12 and 31, U(written facts) 35. The question, the kinds, the rates and the two halves were chosen with these numbers in view.

**The halves are not equally hard.** In denied, rumour and dream guard had 35 and 18%, the written facts 52%. In plan, out of date and wish guard had 13 and 5%, the written facts 18%. H and K hold every kind once, so this favours no side of a verdict. But in H broad-b alone answers for the first three, and broad-a alone for the other three, which were harder for guard and for the written facts.

Of E13 no answer was known, see above. If that changes before the tag `E15-card`, the journal says so in the line of the registration.

## Not to be written

- That a model understands or judges news. Fixed rules about words and their order can solve all pairs.
- That broad practice generalises. There are six kinds here, chosen by us, related to each other, in one or two sentences each.
- That the *number* of kinds is the reason for a gain. It may be which kinds they are, or that news about the very fact changes nothing in the practice at all, for which one kind may be enough. It may also be the change sentences that came with them. No arm separates these.
- That a left-out kind had nothing to do with what was practised. "It is false" is practised in broad-a, and "It was dropped" and "That is no longer the right name" are left out there. "This is out of date" is practised in broad-b, and "That is wrong" is left out there. "I imagined" is practised in broad-a, and "I wish" is left out there. All of these take something back, and a model has known such words since long before. Each arm also practises pairs whose ending decides and one whose verb decides.
- That a gain in denied or out of date does not come from the word "now".
- That another division of the six kinds into two halves would give the same H.
- That K shows how well a kind is known in any words. Practice and test share words there: "not" in the look-alike of denied, "were" in that of wish.
- That K − H is what practice of a kind adds to no practice at all. The arm that did not practise it had practised three others.
- That H, K and P(broad) are the achievements of one adapter. They are put together from two. One arm alone may lose more than ten points in the old kinds even if the mean of both does not.
- That a loss in the old kinds comes from the new ones. Half of the old look-alikes were taken away to make room.
- That broad practice is better than no practice, because of question 1. At 2e-4 control had 31% in the new kinds, guard 11%. The difference to control stands beside the verdict, without a verdict of its own.
- That a gain holds for every kind, for both halves or in both places, or that one rate is better than the other. No rule compares them.
- That "no difference shown" means equal, that BELOW HALF means no carry-over, or that ABOVE HALF is good enough for use.
- That written facts are worse or better than an adapter in general: one small model, 72 facts, one wording of the list, one system prompt.
- Anything about other models, ranks, multipliers, rates or shares of practice.

## Predictions, written before the run

Right minus reversed pairs in percent, by the lead:

| | 5e-5 | 2e-4 |
|---|---|---|
| H | 38 | 45 |
| K | 72 | 88 |
| P(broad) | 74 | 92 |

| Chance of | 5e-5 | 2e-4 |
|---|---|---|
| 1. BROAD PRACTICE MORE OFTEN | 72% | 85% |
| 1. GUARD MORE OFTEN | 1% | 1% |
| 2. BROAD PRACTICE MORE OFTEN | 22% | 38% |
| 2. WRITTEN FACTS MORE OFTEN | 15% | 14% |
| 3. ABOVE HALF | 8% | 22% |
| 3. BELOW HALF | 62% | 40% |
| 4. MORE IN THE PRACTISED KINDS | 95% | 95% |
| 5. LESS THAN TEN POINTS LOST | 40% | 75% |
| 5. MORE THAN TEN POINTS LOST | 8% | 3% |
