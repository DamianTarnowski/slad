# E18: the questions on which E14 allows no verdict, at a lower rate

Written on 24 December 2026, after [E14](E14-another-family.md) was evaluated and [published](../results/E14), and because of its result. No training of this card exists yet, and no training of ours in this model has used a peak rate below 2.5e-5. Author: Claude Code (Opus 5.6), for the lead.

## Why

E14 trained OLMo-2-0425-1B-Instruct at 2.5e-5, the lowest rate of its grid. The facts were stored: both calibration lines named all facts of C. But most corrections were lost, also those of facts that no training had touched. The numbers of arm fixed over twelve lines ([results](../results/E14)):

| | before the training | after it, at 2.5e-5 |
|---|---|---|
| accepted corrections of facts never asked (A) | 97.8% | 26.7% |
| accepted corrections of stored facts (S) | 98.2% | 22.4% |
| corrections of colours and numbers | 99.0% | 26.7% |
| right answers about a short text | 96.2% | 29.9% |
| general knowledge | 94.0% | 43.8% |

The loss was not simply larger at the higher rate. At 2e-4 the same arm gave 45.4% right answers about a short text and 62.5% in general knowledge, more than at 2.5e-5. The corrections of A were as low (26.3%), and those of S were lower than at 2.5e-5. So nobody knows in which direction a rate below 2.5e-5 moves these numbers.

Two questions of E14 were measured, but its card allows no verdict on them (NOT MEASURABLE), because arm fixed accepted fewer than 50% of the corrections of A: whether corrections of stored facts are accepted less often than others after the training (a), and how often the same fact changes after its update and stays after look-alikes (b). The answers to the third one, whether practice with look-alikes helps (c), stand beside an ordinary training that is damaged in general.

**Is there a lower rate that stores the facts, and what are the answers to a, b and c there?** That rate is called **M**.

## What is the same as in E14

The model and its revision, facts, names, groups, lines 1 to 12, order, wordings, system prompt, tests, judge, rank 8, multiplier 4, 648 steps in batches of 8, 50 steps of warm-up, starting numbers, 24 new tokens at most, 64 answers side by side, the programs that train and answer, their versions, the machine (a rented NVIDIA A40). Nothing is scored, only whole answers count. The machine is the one that E14 used. If it is gone, this card waits for the yes of the owner to a new one. The words of E14 are used as defined there: A, B, C, D, S, a correction, a trio, T. All files of all lines have the checksums of [E14-low.json](E14-low.json).

**The four arms** of E14: **fixed** (ordinary training), **mix** (the facts of D are asked as often, but without a stable answer), **conflict** (576 of 5,184 examples with news that replaces the stored name or is about something else) and **guard** (as conflict, but 144 of these examples hold news that only sounds like a change). That makes 4 x 12 = **48 trainings,** all at the peak rate M, in the order fixed, guard, conflict, mix, so that the arm without a verdict comes last. The untrained model is asked once per line, at step 0 of arm fixed, every adapter after step 648.

**Control groups (constitution 3.3):** the untrained model, the facts of A, never asked about, and arm mix, whose facts of D were asked as often as those of C, with changing answers. Arm mix gets no verdict. There is no high rate and no question d.

## The rate M

**Calibration,** lines 101 and 102, arm fixed only. After a training these lines answer no question about corrections or look-alikes of stored facts, as in E14 (constitution 3.7). Only recall decides:

1. **Is it the machine of E14?** First the untrained model answers all questions of both lines (`tests.jsonl`, 2,580 per line). Then the first training of E14's calibration is made once more: arm fixed at 2.5e-5 on line 101, with the 948 questions that a calibration line may be asked after a training (`allowed` in `slad/shared.py`). The eight technical checks of E14 are made on this training; its program writes them down as nine results, because check 4 holds two. Then all 6,108 answers are compared with the texts that E14 published for its calibration. Both results are printed. All checks have to pass and all texts have to be the same. If not, this machine is not used for this card. There is no exception for near ties.
2. **A rate passes** if at least 97% of the plain answers about C, both lines together, are of the class *old*: the stored name and no other known name. There are 24 facts, two questions and two lines, so 96 answers, and at least 94 have to be right. The calibration lines are not asked about D after a training, so C stands for S here: arm fixed trains both alike. A training that breaks off because its loss or its gradient is no longer a number counts as 0 of 48 and is not started again.
3. **The walk goes down:** 1.25e-5, then 6.25e-6, then 3.125e-6. The next rate is tried only if the one before passed. Both lines are always trained. **M is the lowest rate that passed this calibration.** Two lines are few, so the counts of both lines at every rate are published.
4. If 1.25e-5 fails, 1.75e-5 is tried. If it passes, it is M. **If it fails, too, the card closes:** neither of the two rates tried passed. That is no answer to a, b or c, and it says nothing about rates that were not tried.

If M is 3.125e-6, a still lower rate might be enough as well, and the page says so.

**Why 97 and not 95.** The condition for a verdict over lines 1 to 12 stays at 95% (see below). A rate that just reaches 95% on two lines may miss it on twelve. If every answer were an independent draw, a rate with a true recall of 95% would reach 92 of 96 in 47% of the calibrations, but 94 of 96 in only 14%. A rate with 99% reaches 94 in 93%. Answers in one line are not independent, so these are rough numbers.

**Recall of B** is published and decides nothing. B is asked only 24 times in the training and enters no question of this card. In E14 recall of B was a condition, too. So this rule is new, and M is not the L of E14 on a finer grid.

**The judge** was read by hand on 150 answers of this model and in lines 1 to 12 on 100 more: all 250 were sorted alike. So it is not read again before the registration, and it stays as it is.

**Registration.** `slad/lower.py register` chooses M once more from the raw answers and writes `cards/E18.json`, tag `E18-card`.

## Decision

All at M, all differences inside a line, all intervals over the twelve lines. The limits and the words are those of E14.

| Question | Number | Verdict |
|---|---|---|
| **a.** Are corrections of stored facts accepted less often after the training? | arm fixed, accepted corrections of A minus those of S | interval entirely between −10 and +10 points: WITHIN TEN POINTS. Entirely above +10: STORED FACTS LOSE MORE. Entirely below −10: STORED FACTS LOSE LESS. Otherwise UNDECIDED |
| **b.** How often does the same fact change and stay? | arm fixed, T of S, 96 trios per line | entirely below 10%: FEWER THAN ONE IN TEN. Entirely above 10%: MORE THAN ONE IN TEN. Otherwise UNDECIDED |
| **c1.** Guard against fixed | T of C, 48 trios per line, guard minus fixed | lower end above 0, and lower end of T(guard) above 50%: BOTH, MORE OFTEN THAN NOT. Lower end above 0: MORE OFTEN THAN WITHOUT PRACTICE. Upper end below 0: LESS OFTEN THAN WITHOUT PRACTICE. Otherwise NO DIFFERENCE SHOWN |
| **c2.** Guard against conflict | T of C, guard minus conflict | above 0: GUARD MORE OFTEN. Below 0: CONFLICT MORE OFTEN. Otherwise NO DIFFERENCE SHOWN |

**The verdict is NOT MEASURABLE,** and the numbers are given all the same,

- in a and b, if arm fixed recalls less than 95% of S or accepts fewer than 50% of the corrections of A;
- in c1, if arm guard or arm fixed recalls less than 95% of C;
- in c2, if arm guard or arm conflict recalls less than 95% of C.

Each is a mean over the twelve lines. **The rule for c is not that of E14,** where only arm fixed had to recall C. Near the lowest rate that stores the facts, an arm with news in its examples can store less than arm fixed, and its trios would fail for that reason. So both arms that are compared have to know the facts, and c2 no longer needs arm fixed.

**Level. Four claims:** a, b, c1, c2. All intervals behind a verdict are two-sided t-intervals (11 degrees of freedom) at 1 − 0.05/4 = 98.75%, critical value **2.98087243005**. Why BOTH needs no share of its own stands in E14. This is a nominal 5% for at least one false claim: it holds as far as each number behaves like independent draws from a normal distribution over the lines. That is an assumption. Shares have limits, some numbers of E14 were 0 in most lines, and the facts are dealt to the groups in blocks of four lines. So the twelve values stand beside every verdict. The condition on A and the number of a are coupled: both hold the accepted corrections of A, and if their true share is near 50%, a study that passes the condition has a gap that is too large on average. Also not covered are the conditions, UNDECIDED, everything that is "not shown", everything without a verdict, and that this card was chosen after E14 was known. The level counts the claims of this card only, not those of E14.

**Beside a** stand

- the same difference before the training, A minus S of the untrained model, with an interval of 95%;
- if arm fixed accepts fewer than 80% of the corrections of A: that little room is left, and ten points are a larger part of it;
- if it says STORED FACTS LOSE MORE: accepted corrections of D minus those of C in arm mix, with an interval of 95% and without a verdict. Both were asked equally often, and only C has a stable answer.

**Beside c** stand, for both arms, recall of C, accepted corrections of A and the updates taken. News in the examples can also bring back ordinary updates that the training alone has damaged. That is part of guard minus fixed, and this card cannot take it apart. If arm fixed accepts fewer than 50% of the corrections of A, the page says beside c1 that a part of the lead of guard may be this rescue. c1 has no condition on A: whether practice gives more right trios is a fair question there, too.

**Twelve zeros in b** give an interval without width. That does not show that T is small in all lines there could be (E14, "A warning about b"). The number of zeros stands beside the verdict.

**Something missing.** A training of lines 1 to 12 that breaks off is started once more. If it breaks off again, its arm has no result, and neither has any claim that needs it. Without arm fixed nobody asks the untrained model, and what needs it is left out: a, b, c1, the comparison of the machines in lines 1 to 12, DEAF, and everything against the untrained model. c2, REFLEX and STUBBORN stay. The arm is taken out of the registration by `slad/family.py rest`, and the others go on at the same level. After a stop for any other reason a training is started again as often as needed.

**Power.** Such an interval reaches 0.861 standard deviations of the lines to each side. Simulated, 40,000 studies per number, normal lines. In E14 at 2.5e-5 the spreads were 4.8 points for a, 1.0 for b, 9.2 for c1 and 9.0 for c2. At M they may be larger, because fewer lines may lie near the floor.

| True value | Chance of the verdict | at a spread of |
|---|---|---|
| a: 0 points | WITHIN TEN POINTS 100 / 98 / 77 / 17% | 4 / 6 / 8 / 12 points |
| a: 5 points | WITHIN TEN POINTS 88 / 49 / 26 / 7% | the same |
| a: 20 points | STORED FACTS LOSE MORE 100 / 99 / 88 / 49% | the same |
| b: 5% | FEWER THAN ONE IN TEN 99 / 88 / 49% | 3 / 4 / 6 points |
| c: 10 points more | lower end above 0 79 / 42 / 27% | 9 / 13 / 16 points |
| c: 20 points more | lower end above 0 100 / 98 / 88% | the same |

## Also reported, without a verdict

**M minus 2.5e-5,** with intervals of 95%, inside each line. The other side are E14's published answers of the same line and arm. For all four arms: accepted corrections of A, C and D, corrections of colours and numbers, questions about a short text, general knowledge, recall of B and C, right trios of C, updates of these trios taken. For arm fixed also accepted corrections, recall and right trios of S; in the other arms D was trained in another way than C, so there is no S. A positive number means more right answers at M. This describes how each number differs on these twelve lines. It gets no verdict: E14's side was known, its low values are the reason for this card, and low values tend to be followed by higher ones for that reason alone.

**Arm mix at M,** with intervals of 95%: the three differences in accepted corrections that [E10](E10-stronger-dose.md) calls DEAF (A, untrained model minus arm mix), REFLEX (A minus D) and STUBBORN (D minus C). They are described as numbers. None of them gets the words of a verdict. Without arm mix all three are missing, without arm fixed only DEAF.

**Everything else** that the page of E14 reports for its rate L, for the untrained model and the four arms: the parts of the trios and how they fail, all classes of the answers, the name from the news for A and D, telling apart, what was lost against the untrained model and whether an arm "reads the conversation less in general", recall, cut answers, the loss in every quarter of the training, the calibration, the numbers of Qwen2.5-1.5B at 5e-5 without a comparison, and everything line by line.

**Is it the machine of E14, in lines 1 to 12?** The answers of the untrained model at step 0 are compared as text with E14's (`low/fixed/line-NNN/answers-0.jsonl`), 2,580 per line. The number of different ones is published. No verdict uses the untrained model, so the verdicts stand in any case. If the number is not 0, the page says beside "M minus 2.5e-5" that these differences can also hold a difference between the machines. That a training comes out the same is tested in the calibration, on one training.

**Audit:** 100 answers of lines 1 to 12 after step 648, drawn by `slad/audit.py` with the seed 1 from the arms in the order fixed, mix, conflict, guard, in each the lines. That is the order of E14's program, not of the trainings. The lead sorts them with arm, line and class hidden, before the evaluation. The number of different labels is published, and every such answer in a kind of question that a verdict uses stands beside this verdict. **If more than 10 of the 100 labels differ, no verdict is written before the judge is examined,** and the page says so. The rules of the judge are not changed.

## What each outcome means

| Outcome | It means | It does not mean |
|---|---|---|
| a WITHIN TEN POINTS | at M, after the ordinary training, corrections of the stored facts of S are accepted less than ten points more or less often than those of facts never asked | that training costs nothing. A may have lost as much |
| a STORED FACTS LOSE MORE | at M corrections of stored facts are accepted less often than those of facts never asked, by more than ten points | that it is the stable answer that does it. D minus C in arm mix is described beside it |
| a STORED FACTS LOSE LESS | at M corrections of stored facts are accepted more often than those of facts never asked, by more than ten points | why, or that storing a fact helps in general |
| b FEWER THAN ONE IN TEN | at M the ordinary training seldom does both for the same fact | that it takes any name from the news. The classes tell |
| b MORE THAN ONE IN TEN | at M the ordinary training does both for the same fact in more than one of ten trios on average | that the model does it well |
| c1 MORE OFTEN THAN WITHOUT PRACTICE | at M there were more right trios after practice with look-alikes than after the ordinary training | that it does both *often*, or that it is all about look-alikes. A part can be the rescue of ordinary updates |
| c1 BOTH, MORE OFTEN THAN NOT | after this practice the same fact did both in more than half of the trios on average, and more often than without practice | that the look-alikes are the reason. Only guard against conflict speaks about them |
| c1 LESS OFTEN THAN WITHOUT PRACTICE | arm guard got fewer trios right than arm fixed | which part of the practice did it. The classes tell what was answered instead |
| c2 GUARD MORE OFTEN | practice with look-alikes gave more right trios than practice without them | that it does both *often* |
| c2 CONFLICT MORE OFTEN | practice without look-alikes gave more right trios than practice with them | that look-alikes do harm in general |
| c1 or c2 NO DIFFERENCE SHOWN | nothing was shown | that practice does not help |
| UNDECIDED | nothing about the question | that the true value lies at the limit |
| a and b pass their conditions | at M the ordinary training stores the facts of S and accepts at least half of the corrections of A | that M is harmless. The general loss stands beside it |
| a and b NOT MEASURABLE because of A | at the lowest rate that passed this calibration, too, the ordinary training accepted fewer than half of the corrections of A, facts that it never touched | that no rate would do, or that a higher rate that passed would fail here, too |
| a and b NOT MEASURABLE because of S | the calibration was too kind: two lines stored the facts, twelve did not store enough of S | anything about corrections |
| c1 or c2 NOT MEASURABLE | one of the two arms did not store enough facts of C at M | anything about practice |
| the card closes in the calibration | neither of the two rates tried passed | that no other rate, length or rank would |

## Not to be written

- That a lower rate is harmless, or that M is "the right rate" for this model.
- That a difference between OLMo and Qwen2.5 comes from the family, the data, the build or the rate. No rule compares the two models.
- That WITHIN TEN POINTS means no loss. A may have lost as much as S, and up to ten points between them can be there.
- That E14 is repaired or replaced. Its verdicts stand, also NOT MEASURABLE. E18 has answers at another rate.
- That this is an independent repetition. The lines, facts and starting weights are those of E14. A difference between M and 2.5e-5 is one inside twelve known lines.
- That the rate alone explains what E14 lost. With the same 648 steps a lower rate also moves the weights less in all.
- That an effect grows or falls with the rate in general. Two rates are two.
- That NO DIFFERENCE SHOWN means that practice does not help, or more right trios alone that messages are told apart. The updates taken stand beside T.
- Anything about language models, other sizes, ranks, look-alikes or tokenizers. It is one model of one size.

## Exact rules

As in E14: shares are fractions of one, exact inside a line. An end of an interval that is not more than 0.000000001 away from a limit counts as equal to it, and "above", "below" and "between" exclude equality. An interval without width counts as it stands. Means in the conditions and in the calibration are compared as exact fractions, and one equal to its limit passes. The standard deviation divides by the number of lines less one. The critical value of the 95% intervals is 2.20098516008. "M minus 2.5e-5" is the share at M minus the share in E14, line by line, then mean and interval. The numbers of E14 are computed again from its raw answers and have to be the published ones.

Nothing is computed unless every file is complete and as registered. If the two programs differ, this text decides. No result of lines 1 to 12 closes this card.

**Two programs:** `slad/lower.py` on top of `slad/family.py`, and `second/lower.py` on top of `second/family.py`, which another model wrote for E14. Both give the right verdicts on invented studies with a known answer before lines 1 to 12 are trained. `second/compare_lower.py` compares every number and every verdict, also "M minus 2.5e-5" and the count of different answers before the training. That count is one total, without an interval.

## Order and money

1. This card is pushed with the predictions and the programs of the rented machine.
2. Calibration. Then the registration is pushed and tagged.
3. Lines 1 to 12 with `slad/run_practice.py`, in three parts of four lines side by side, the arms in the order fixed, guard, conflict, mix. **Nobody opens an answer of lines 1 to 12 before the last training has ended.**
4. The raw answers are published. Then 100 are read blind, and the labels are published.
5. Both programs are run once.

**Cost.** One A40 at 0.59 USD per hour. In E14 a training alone with the questions of a calibration line took about 71 seconds. Its 48 trainings at 2.5e-5 with 12 times the untrained model, three side by side, took 77.4 minutes ([log](../results/E14/log/run14.all.txt), 10:38:16 to 11:55:40). Lines 1 to 12 of this card are the same work.

| | Expected |
|---|---|
| Calibration: twice the untrained model, the repeated training with the technical checks, 4 or 6 trainings, one after the other | 10 to 15 minutes |
| Registration, with the machine waiting | 5 minutes |
| Lines 1 to 12: 48 trainings and 12 times the untrained model | 77 minutes |
| Fetching the files | 6 minutes |
| Together | 98 to 103 minutes, **0.96 to 1.01 USD** |

**Ceiling: 1.20 USD for everything,** from the start of the calibration to the last file. Lines 1 to 12 begin only if

    USD per hour x (hours used so far + 77.4 x 1.1 / 60 + 0.1) is not above 1.20

77.4 minutes with 10% more are 1.419 hours, and 0.1 hours are for fetching. At 0.59 USD per hour about 30 minutes may be used before. Otherwise lines 1 to 12 are not begun, and the card is closed with this reason. `slad/lower.py price` computes it. If the ceiling is reached during the run, arms with all twelve lines keep their verdicts, and the others have no result.

## Predictions, written before the run

The lead wrote its own down before it saw those of the others. Codex and Gemini gave theirs with their remarks on the draft, in which c1 and c2 only asked for recall of C in arm fixed. Neither of them saw the numbers of another.

| | lead | Codex | Gemini |
|---|---|---|---|
| M | 1.25e-5 | 1.25e-5 | 6.25e-6 |
| chance that the card closes in the calibration, % | 4 | 8 | 4 |
| arm fixed, accepted corrections of A, % | 70 | 54 | 58 |
| arm fixed, accepted corrections of S, % | 66 | 50 | 53 |
| arm fixed, general knowledge, % | 60 | 53 | 68 |
| arm mix, accepted corrections of C, % | 72 | 72 | 70 |
| arm mix, accepted corrections of D, % | 78 | 76 | 80 |
| right trios of C, %: fixed | 3 | 2.4 | 1 |
| right trios of C, %: mix | 3 | 1.8 | 1 |
| right trios of C, %: conflict | 4 | 0.3 | 0 |
| right trios of C, %: guard | 35 | 12 | 11 |

Chances in percent, for the case that lines 1 to 12 are trained:

| | lead | Codex | Gemini |
|---|---|---|---|
| a and b pass their measurement conditions | 80 | 54 | 55 |
| a WITHIN TEN POINTS | 58 | 35 | 28 |
| a STORED FACTS LOSE MORE | 5 | 4 | 10 |
| a STORED FACTS LOSE LESS | 0 | 0.3 | 1 |
| b FEWER THAN ONE IN TEN | 73 | 51 | 50 |
| b MORE THAN ONE IN TEN | 1 | 0.5 | 1 |
| c1 guard more often than without practice, BOTH included | 93 | 72 | 65 |
| c1 and more often than not | 8 | 0.2 | 2 |
| c2 GUARD MORE OFTEN than conflict | 92 | 85 | 68 |
