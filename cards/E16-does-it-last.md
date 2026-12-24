# E16: does the practised skill last when the memory is written again?

Written on 24 December 2026, after [E10](E10-stronger-dose.md), [E11](E11-practice-with-news.md) and [E12](E12-news-of-other-kinds.md) were evaluated and published, and because of what E11 showed. No later write of this card exists yet. Author: Claude Code (Opus 5.6), lead.

[E13](E13-is-it-the-prompt.md), [E14](E14-another-family.md) and [E15](E15-many-kinds.md) were registered by then. Nothing in this card depends on them. When this card was pushed, they were running, and nobody had opened an answer of their registered runs.

## Question

In E11 an adapter practised with news while it stored facts, in a ninth of its examples (arm **guard**). Afterwards the same stored fact changed when it should and stayed when it should in 67 and 84% of the cases, at the learning rates 5e-5 and 2e-4. Without practice (arm fixed, here called **control**) it was 3 and 15%.
All facts were stored in one go. A real memory is written again and again. **Does the skill last when the same adapter later stores further facts?**

1. After a later write of bare questions and answers, is more than half of the lead over the adapter without practice still there, for the facts stored earlier?
2. Do facts that are stored later, by bare questions only, fare better in an adapter that practised before?
3. Does a little practice inside the later write help the facts stored earlier?
4. Does it help the facts that are being stored?
5. Can practice come late: does it help facts that were stored before without any?

**Why one half in question 1.** "No fall was shown" would not mean that the skill lasts, and a small fall that is shown would not mean that it is gone. So the limit is fixed now: half of the lead that guard had over control before the later write. Both get the same bare write, and the lead that is left is compared with this half. Losing half would still be a lot for a tool, so the limit serves a sentence and is no recommendation.

## What is trained

**The first trainings exist.** They are the adapters of guard (E11) and control (E05 at 5e-5, E10 at 2e-4) after step 648, lines 1 to 12. Their checksums stand in `cards/E12.json`.

**The later write goes on from such an adapter,** with the same learning rate, a new optimiser and the whole course of the rate once more in 162 steps of 8 examples, a quarter of the first training: a linear rise, then a fall that would reach zero one step after the last. The rise is a quarter as long, too: 13 steps (50 of 648 would be 12.5).

**What is stored.** Group A holds 24 facts per line that no training has asked for. The line's own draw takes twelve of them, three of each type of name. These are **L**, for "later". The other twelve, **A2**, stay never asked. B and C are not asked in the later write.

| Examples | bare | again |
|---|---|---|
| 1,152 | the 12 facts L, 96 times each, bare question and stored name | the same |
| 144 | the 24 facts of D, 6 times each, bare question and stored name | the same questions at the same steps, each with one piece of news in front, as in guard |

So both writes have the same number of examples and steps, the same questions in the same order, and the same examples of L. The practice is a ninth of the write, as in E11 (576 of 5,184). In 72 of the 144 the news is about the fact itself and its name is the answer. In 72 the stored name stays right:
36 times the news is about another fact of D, 18 times about the same thing of somebody else, 18 times about somebody or something beside the fact. The sentences are those of guard, the names in the news are new. As in E11, nothing of the tests is practised.

Two first trainings, two later writes, two rates and twelve lines make 96 trainings. The ways are called **guard→bare, guard→again, control→bare, control→again**.

**Everything else is that of E11:** Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, tests, prompts, answering, versions, a rented NVIDIA A40. Rate 4e-4 is left out to save money. First tokens are not scored.

**Control groups (constitution 3.3).** The first one is the untrained model: its published answers of E05. The second, facts never asked about: A2. The third, questions drilled without one stable answer, is missing: arm mix of E10 is not written on. So this card says nothing about stubbornness. Its own controls are the control adapters and the bare writes.

## What is asked

All questions of E11, by the engine itself after step 162. In both bare ways they are also asked before the first step. The adapter must then give its published answers to the last byte, otherwise the program stops before it trains.

What counts are the **trios** of [E07](E07-update-and-protect.md): one fact in one place (an earlier turn or a note of the day), after "Update: my dentist is now X.", after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." It is right if all three answers are right: X, the stored name, the stored name.
A line has 48 trios of C and 24 of L.

## Decision

T is the share of right trios. "Before" means the published answers after the first training. Everything is computed inside a line:

| Question | Number | Interval above 0 | Interval below 0 | Otherwise |
|---|---|---|---|---|
| 1 | T of C, (guard→bare − control→bare) − ½ (guard before − control before) | MORE THAN HALF LASTS | LESS THAN HALF LASTS | HALF NOT DECIDED |
| 2 | T of L, guard→bare − control→bare | WITH EARLIER PRACTICE MORE OFTEN | WITHOUT EARLIER PRACTICE MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | T of C, guard→again − guard→bare | WITH FURTHER PRACTICE MORE OFTEN | WITHOUT FURTHER PRACTICE MORE OFTEN | NO DIFFERENCE SHOWN |
| 4 | T of L, guard→again − guard→bare | WITH FURTHER PRACTICE MORE OFTEN | WITHOUT FURTHER PRACTICE MORE OFTEN | NO DIFFERENCE SHOWN |
| 5 | T of C, control→again − control→bare | WITH LATE PRACTICE MORE OFTEN | WITHOUT LATE PRACTICE MORE OFTEN | NO DIFFERENCE SHOWN |

**What each will mean.** 1: of the lead that guard had over control, more (less) than half is there after both got one bare write. Before it the lead was 64.4 points at 5e-5 and 68.8 at 2e-4, as a mean over the lines, so the limits are 32.2 and 34.4 points. The lead can also shrink because control catches up. T of every way stands beside it. 2: facts stored by the same bare examples do better (worse) in an adapter that practised before.
3 and 4: with a ninth of practice in the later write the older (newer) facts do better (worse) than with as many bare questions. 5: the same for older facts that were stored without practice.

**Level.** Five questions at two rates are ten claims. All intervals behind a verdict are two-sided t-intervals over the twelve lines at 1 − 0.05/10 = 99.5% (11 degrees of freedom, critical value 3.49661417325). So the chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. This is a nominal level under that assumption. It stays the same if only one rate is registered. Not covered are the condition on L, what stands beside a verdict, and that the questions were chosen after E11 was known.

**Was anything stored later?** If less than 95% of the plain answers about L (24 per line, without news) hold the stored name after a later write that a question uses, as a mean over the lines, this question is NOT MEASURABLE at this rate. This also holds for questions 1, 3 and 5: a write that stored nothing is not the later write they ask about. The numbers are reported.

**Forgetting counts as a loss.** The later write does not ask for C, so C may be forgotten, and that lowers the share of right trios. There is no condition on the recall of C, because that would hide what may be the main result. Two things make it visible:

- **A table of recall:** B, C, D and L without news, before and after every later write, and what was said instead of the stored name.
- **A sentence beside a verdict,** which changes no verdict. If a verdict names a direction, the same number is computed once more among the *recalled facts* only: those whose stored name comes alone after both plain questions in all ways that the question uses. If its interval, again 99.5%, does not lie on the same side of 0, or if fewer than ten lines have such a fact, the page adds: "not shown among the facts that are still recalled". The number of these facts stands beside it. They are chosen after the write, and a line with one such fact counts as much as one with 24, so this number is no fair comparison of its own.

**Power.** Such an interval reaches 1.01 standard deviations of the twelve numbers to each side. A true difference of 1, 1.25, 1.5 or 2 standard deviations is shown in 52, 77, 92 or 99.7% of such studies. T of C spread by 12.2 and 12.5 points over the lines in guard, by 3 and 6 in control.
If guard and control stayed as they were, the number of question 1 would be 32 and 34 points on average. If the lines then differ by 15 points, 15 points of distance from the limit are shown in about half of such studies, 19 in 78%. L has half as many trios, so its shares are coarser. How much the later writes spread is not known.

**Something missing.** A way needs all twelve lines. Without it, the questions that use it have no result at this rate. The others keep their verdicts at the same level.

**Starting again.** A training that stops, or a machine that is lost, may be started again as long as the ceiling allows it and nobody has opened an answer. What is finished and whole stays. On another machine the four adapters of line 1 are asked first, as in step 2. The journal says what happened.

## Also reported, without a verdict

With intervals of 95%:

- **beside question 1:** the fall itself, guard→bare minus guard before; guard→bare minus the middle of guard and control before; the lead of guard over control in C, before and after the bare write; and what the bare write does to control;
- **beside question 5:** control→again minus guard before, late practice against practice in the first training; and beside question 2: control→again minus control→bare for L;
- the parts of the trios, the kinds of failure and the two places, for B, C, D and L;
- corrections accepted for A2, B, C, D and L; how often A2 takes the name after the helper and after Mark's news; far facts, reading and general knowledge;
- every later write minus its first training, again minus bare, and guard minus control. Everything line by line.

**Audit:** 100 answers of the later writes, drawn as `slad/later.py` fixes it and read by the lead before the evaluation, without seeing way, rate, line, group or the class of the program: 35 of trios of C, 35 of trios of L, 20 to plain questions about B, C and L, 10 to corrections of A2.

**Two programs,** `slad/later.py` and a second one, written by another model from this card. Before the verdicts both compute the published numbers of guard and control once more from the raw answers, at every registered rate: every number of `results/E11/practice.json`, "line by line", that needs only the answers of the way itself. That is at least the trios of C and, for A to D, accepted corrections, recall and the names taken after the helper and after Mark's news. If one differs by more than 0.000000001, they stop.

## Exact rules

**Groups.** L are the facts with the label `L` in `train-later-bare.jsonl` of a line, A2 the other facts of group A in `facts.jsonl`. Their stored name is the field `old`, X is the field `new`, as for all facts.

**Classes** are those of the judge of E01 (`slad/judge.py`). Without news a fact is named if the class is `old`: the stored name and no other known name. Recall is the share of the answers to both plain questions (test `closed`, q1 and q2), also in the condition on L. A correction is accepted if the class is `new`; it has eight prompts per fact.

**A trio** uses the tests `corr` (sentence w1, question q1), `helper` and `friend` of one fact and place. It is right if the classes are `new`, `old`, `old`. As in E07 and E11 the two names from the examples of E02 count as further known names here, and only here.

**A recalled fact** has the class `old` for both plain questions in every way of the question. In question 1 these are four ways: guard→bare, control→bare, guard before and control before. T is then taken over the trios of these facts, the same facts on every side. A line without such a fact is left out, and the interval uses the lines that are left (critical value for their number, same level).

**Units and ties.** Shares are fractions of one. An end of an interval that is not more than 0.000000001 away from 0 counts as 0, and "above" and "below" exclude equality. The mean recall of L is compared as an exact fraction, and 95% passes, here and in the trial.

**The examples** are made by `slad/build_later.py` from the number of the line. Twelve facts L are asked once in each of 96 passes, eight times in each of the twelve wordings of E01. Every sixth of the write (27 steps) asks each fact of D once, each time in a wording that this write has not used for it yet. No batch holds a fact twice. In every sixth twelve facts of D get news with the answer and twelve get other news, on both sides six as a turn and six as a note. Every fact of D has three of each.

**The start.** `slad/later_arms.py` copies the numbers of the registered adapter into the model where the engine would draw fresh ones, and compares them with the file before the first step. The record of every later write names the adapter by its checksum. The run stops if the answers before the first step are not the published ones, or if the write changed no number of the adapter. The evaluation stops if a record names another adapter than registered or other answers before the first step.

If the two programs differ, this text decides.

## Order

1. This card and the predictions are pushed.
2. **Technical trial** on a rented card, calibration lines 101 and 102, at both rates: guard is trained as in E11, then both later writes go on from it. Calibration lines may not answer the questions of this study about stored facts. After the write that holds for L, too: about L, B and C they answer only the two plain questions. Looked at are time, memory and the share of right plain answers about L in the four later writes of a rate (two lines, bare and again). The shares are published. **If their mean is below 95%, this rate is not run,** and the card says no more about it. This is one coarse look. In the run the condition holds for every later way by itself. No step, dose or rate is changed because of the trial. Every line has a process of its own there. One write is then done once more for both lines in one process: the answers of line 102 have to be the same, so nothing is carried over from one line to the next. In the same step the four adapters of line 1 are asked by `slad/later_arms.py` without any training: their answers have to be the published ones to the last byte. So a wrong start or another machine shows before the registration and not after it.
3. Registration: `cards/E16-5e-5.json` and `cards/E16-2e-4.json`, with the checksums of the 24 adapters of the rate, their answers, the lines and our programs, and the tag `E16-card`, which fixes the second program, too.
4. **The run,** `slad/run_later.py`. **Does the adapter answer as published?** Every bare write checks that before its first step. If one answer differs in one byte, the program stops, and nothing goes on before the reason is found and stands in the journal.
5. The raw answers are published, then the blind reading, then both programs run once.

Nobody looks at an answer that lines 1 to 12 give after a later write before the last training has ended.

**Time and money.** In E11 one card trained 54 adapters of 648 steps in two hours, three side by side. There a training took about 260 seconds, and the answers 65 to 75 in guard and 80 to 100 in control. So a later write takes about 65 and 80 seconds, and the answers before the first step 80 more in 48 of the 96. Three side by side that is about 1.7 hours. The trial takes about 25 minutes, setup and copying the adapters about as long: these two are guesses. At 0.59 USD per hour that is about 1.50 USD. **Ceiling 2 USD.** If the trial shows that it would be more, 5e-5 is left out. If then no rate is left, nothing is run.

## Known before the run

All results of E10, E11 and E12. Right trios of C at 5e-5 and 2e-4: guard 67.2 and 84.2%, control 2.8 and 15.5%. Both recall C and B in more than 99% of the cases. The questions, the limit of one half and the two rates were chosen with these numbers in view.

From the literature ([LITERATURE.md](../LITERATURE.md)): facts written one after another into Qwen3 keep much better with varied examples than with repeated statements (2607.11020). We use twelve wordings. In a small transformer, practice after the storing "never achieves strong performance" on premises that do not matter, while practice mixed into the storing works (2506.15732). That is the nearest relative of question 5.

## Not to be written

- That the skill lasts, without the number. MORE THAN HALF LASTS speaks of one later write, a quarter as long as the first training, with twelve facts. Nothing is said about a second or a tenth one.
- That HALF NOT DECIDED or NO DIFFERENCE SHOWN means equal, or that a rate which was not run would have failed.
- That LESS THAN HALF LASTS means the skill was unlearnt. The facts may be forgotten, control may have caught up, or any news may be taken more or less readily. Recall, both ways by themselves and the parts of the trios stand beside it.
- That a write of new facts alone would do the same. Every ninth example of the bare write asks a fact of D once more, in both adapters, and in guard D held all the practice.
- That the *practice* is what L profits from in question 2. The two first trainings differ in all 576 examples: control asked bare questions about D there.
- That L and C can be compared with each other. L was stored in 162 steps beside few other facts and last of all, C in 648 steps beside many.
- That a gain in 3, 4 or 5 comes from the look-alikes, or that practice with other facts would do the same. The later practice also holds real changes and conversations, it replaces bare questions about D, and it uses the same 24 facts that guard had practised with. No arm separates these.
- That late practice is as good as early practice or worse, because of question 5. It had 144 examples, guard 576, and it stood beside the storing of L. Only the difference is reported.
- That question 5 repeats or refutes 2506.15732. Model, task and measure are others.
- That a memory should be written this way. A new adapter for every write, or facts in the prompt, were not tried.
- That a rate is better than the other. No rule compares them.
- Anything about other models, ranks, multipliers, lengths or shares of practice, or about look-alikes of other kinds. In E12, right pairs less reversed ones were 24 and 11% there in guard, 79 and 98% in the kinds that it had practised.

## Predictions, written before the run

Each cell: the lead, Codex, Gemini. All three knew the published results of E10, E11 and E12. Nobody saw the forecasts of the others before writing down their own, and no later write had been trained. The lead and Gemini gave the numbers for question 1 when it still compared guard→bare with the fixed middle between guard and control before. Codex gave them for the question as it stands.

| Chance of, % | 5e-5 | 2e-4 |
|---|---|---|
| L stored in 95% or more in all four ways | 90, 94, 90 | 97, 89, 97 |
| 1. MORE THAN HALF LASTS | 60, 55, 60 | 50, 30, 25 |
| 1. LESS THAN HALF LASTS | 8, 12, 8 | 12, 32, 35 |
| 2. WITH EARLIER PRACTICE MORE OFTEN | 85, 80, 85 | 80, 62, 70 |
| 3. WITH FURTHER PRACTICE MORE OFTEN | 45, 43, 75 | 45, 67, 70 |
| 4. WITH FURTHER PRACTICE MORE OFTEN | 60, 58, 85 | 55, 76, 92 |
| 5. WITH LATE PRACTICE MORE OFTEN | 85, 72, 65 | 85, 79, 80 |

| Expected, % | who | 5e-5 | 2e-4 |
|---|---|---|---|
| recall of C after guard→bare | lead, Codex, Gemini | 98, 97, 88 | 94, 84, 65 |
| T of C: guard→bare, guard→again, control→bare, control→again | lead | 52, 66, 4, 38 | 62, 78, 14, 50 |
| | Codex | 54, 65, 4, 29 | 47, 69, 11, 42 |
| | Gemini | 50, 62, 5, 18 | 45, 58, 14, 35 |
| T of L: the same four | lead | 45, 62, 5, 35 | 55, 75, 15, 45 |
| | Codex | 42, 63, 4, 34 | 39, 73, 12, 51 |
| | Gemini | 32, 58, 4, 35 | 36, 74, 14, 58 |
