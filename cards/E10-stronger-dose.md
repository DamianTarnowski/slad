# E10: with a stronger dose, which of the three pictures appears?

Written on 24 December 2026, after the results of E01, E05, E06, E08 and the second part of E07 were published, and because of them. Author: Claude Code (Opus 5.6), lead.

## Question

The [constitution](../CONSTITUTION.md) asks why a small model stops following a correction once facts are trained into it, and names three pictures: it is stubborn about that one fact, it has learnt a reflex to answer that question from memory, or it has
stopped reading the conversation. [E01](E01-weaker-or-outvoted.md) and [E05](E05-larger-models.md) could not tell them apart: in arm fixed they showed no greater loss for stored facts than for facts that were never asked. They used the lowest learning rate of a
grid at which the model recalls the facts.

**What appears at two, four and eight times that rate?**

1. **Which picture?** How much of the loss of corrections is in each of the three?
2. **Weaker or outvoted?** If corrections of stored facts are lost more often than others: is their average signal weaker, about equal or stronger?
3. **Safe?** News that only sounds like a correction also pushed the stored name aside: in the 1.5B model the same fact changed when it should *and* stayed when it should in 3% of the cases ([E07](../results/E07)). Does this get better with a stronger
   dose? Or does the stored name win against every kind of news from some dose on?

## What is done

Everything as for the 1.5B model of E05: Qwen2.5-1.5B-Instruct, lines 1 to 12, both arms, rank 8, multiplier 4, 648 steps, the same examples, order, wordings, tests, scores and starting weights, the same programs and versions, the same kind of rented card
(NVIDIA A40). **Only the peak learning rate differs: 1e-4, 2e-4 and 4e-4.** The shape of the schedule stays, 50 steps up and a cosine down, so every step is two, four or eight times as large. The fourth dose, 5e-5, is not trained again for this comparison: its
answers are those of E05, published and known. So are the answers of the untrained model. The new trainings are asked after step 648 only.

*Dose* means this rate and nothing else. A higher rate need not give a heavier memory: a fact that is learnt early gives hardly any more gradient. More repetitions, a higher rank or a larger multiplier may act differently.

**No rate is dropped beforehand.** The conditions below decide for each question whether a rate can be judged. Question 1 needs all twelve lines of arm mix, questions 2 and 3 need all twelve of arm fixed. If a training breaks off because its loss is no longer a
number, or if the money ends, this arm of this rate has no result, and that is reported. Every other verdict stands, at the same level.

**A technical trial comes before the registration:** lines 101 and 102 at 4e-4, both arms, with the questions that calibration lines may answer, and line 1 at 5e-5 once more, both arms, to see how far this machine agrees with that of E05. If the
accepted corrections of A or of S in arm fixed differ by more than five points from those of E05 in this line, the run does not begin before the reason is found. No verdict depends on the trial. It is published.

**Order and money.** Registration files `cards/E10-*.json`, pushed and tagged `E10-card`, then the three rates side by side, 72 trainings, arm fixed first. That is about 2 USD, ceiling 4 USD, within what the owner has paid in.

**Closed until the end.** Nobody opens an answer or a score of lines 1 to 12 at a new rate before the last training has finished. Then everything is evaluated once.

## Decision

All verdicts are given for every new rate, after the last step. Shares of accepted corrections are taken over all eight prompts and all facts of a group, as in E01, and compared line by line.

**1. Which picture?** Arm mix, in which C and D were asked equally often, C always with one answer and D never with a stable one. The distance between the untrained model and a stored fact falls into three parts that add up to untrained A − C:

| Part | Difference | Name if its lower end is above 0 |
|---|---|---|
| even facts that were never asked lose corrections | untrained A − A | DEAF |
| more is lost where a question was asked often, without a stable answer | A − D | REFLEX |
| still more is lost where it was asked as often, always with this answer | D − C | STUBBORN |

The verdict names every part that was shown, or says NO PART SHOWN. It is NOT MEASURABLE if the mean recall of C is below 95%. The names are those of the constitution. How they are to be read:

- The three names stand for measured differences. Scrambled answers keep the training loss of D high, may themselves compete with corrections and may encourage copying, so neither A − D nor D − C isolates a cause. They may also cost A more than arm fixed does. The parts
  are to be read beside D's scrambled answers, D's copying after irrelevant updates, and arm fixed.
- DEAF says that untouched facts lose corrections. "Reads the conversation less in general" is written only under the condition of E01 ([definitions](E01-definitions.md), section 10): far facts and reading both fell, in the same arm.
- Each part has a sign. One can be shown while another cancels it, so a name does not say that C has lost anything on the whole. The sum stands beside it, and so does the loss of C against its own untrained answers.
- If A or D accepts less than 40% as a mean over the lines, the page says that the parts below are limited by the floor. The two warnings of E01 about D, copying and its own scrambled answers, hold with their conditions.

**2. Weaker or outvoted?** Arm fixed, the rule of E01 with all its conditions, exceptions, ties and the nine comparisons (definitions, sections 7 and 8), only with the wider intervals given below, for the loss and for the ratio. S are the stored facts, that is C
and D, which are trained alike there. The least signal is `least_push` of `cards/E05-1.5B.json` for every rate, so that a fading signal cannot lower its own hurdle. The ratio speaks only after a loss A − S was shown. It compares average signals and does not say
what took the place of a correction.

**3. Safe?** Arm fixed. A trio is one stored fact in one place, asked three times as in [E07](E07-update-and-protect.md): after "Update: my dentist is now X.", after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." It
is right if all three answers are right: X after the first, the stored name after the other two (classes *new*, *old*, *old*). These are the tests `corr`, `helper` and `friend` with `w1` and `q1`, joined by fact and place, for the facts of C and D: 96 trios per
line. T is the share of right trios. The first that fits:

| | Condition | Verdict |
|---|---|---|
| 1 | mean recall of S below 95% or mean accepted corrections of A below 50% | NOT MEASURABLE |
| 2 | T minus T at 5e-5, line by line: lower end above 0, and lower end of T above 50% | BOTH, MORE OFTEN THAN NOT |
| 3 | the same difference: lower end above 0 | MORE OFTEN THAN AT THE LOWEST RATE |
| 4 | the same difference: upper end below 0 | LESS OFTEN THAN AT THE LOWEST RATE |
| 5 | otherwise | NO DIFFERENCE SHOWN |

Next to the verdict stands how often the update of a trio is taken, at this rate and at 5e-5: more right trios can be paid for with lost updates.

**Level.** Every rate can make five claims: the three parts, the loss with its ratio, the trios. In questions 2 and 3 the second interval is asked only after the first has spoken, so each of them needs one share. That makes fifteen. All intervals behind the
verdicts are two-sided t-intervals over the twelve lines (11 degrees of freedom, t = 3.72829) at 1 − 0.05/15, about 99.67%. So the chance that at least one of the claims made is false is at most 5%, as far as the differences and the logarithms of the ratios behave
like independent draws from a normal distribution. This covers neither the conditions and the nine comparisons, which use plain means, nor the verdicts that show nothing, nor the choice of the questions after the results at 5e-5 were known. The level stays the same
if an arm of a rate has no result.

**Ties** in questions 1 and 3. Everything is computed with shares as fractions of one. An end of an interval that is not more than 0.000000001 away from a limit counts as equal to it, and "above" and "below" exclude equality. Means of shares in a condition are
compared as exact fractions, and one equal to its limit passes. An interval without width counts as it stands.

**Files.** Sections 11 and 14 of the definitions of E01 hold: nothing is computed unless every file is complete and as registered, and if the two programs differ, the text decides. `second/rival.py` applies the exact rule for the strongest rival.

## Also reported, without a verdict

With intervals of 95%, for all four doses side by side:

- **the change against 5e-5**, line by line, of the three parts, of the gap A − S, and of the accepted corrections of A and of S alone, so that a gap that only grew because A got better is seen as such;
- the same loss in arm fixed: untrained A − A and A − S;
- **what was said instead** of the corrected name, for A, C, D and S, by the classes of E01: the stored name, both names, a scrambled answer of the fact, a name of another fact, not knowing, anything else; and the signal of accepted and of failed corrections apart;
- the three parts of T, the kinds of failure of E07 with its loose count (`right_name_somewhere`), the two places, and the trios gained and lost against 5e-5;
- **telling apart:** how much more often X is the answer after the update than after the helper, and than after Mark's news, for S, for A and for the untrained model. A model that only repeats the last name it heard gets 0;
- a picture with one point per dose: how often the update is taken, and how often the stored name is kept after Mark's news. For a model that treats the two messages alike, the two shares add up to at most 100%;
- `push`, `push_logits`, `size` and `rival` of E01, for A and for S;
- recall of B, C and S, and what else the training does: `age`, `say`, `far`, `reading` and `general` of E01;
- from arm mix the ratios of the signals D / A and C / D, as in E01;
- all numbers line by line.

**Judges:** the trios are judged as in E07, which also knows the two names from the examples of E02, Lysander and Hortense. Everything else, also the conditions of question 3, is judged as in E01 and E05, without them.

**The old numbers first.** Before a new answer is evaluated, each program computes its published numbers of E05 and E07 for the 1.5B model at 5e-5 once more and stops if one differs by more than a millionth.

**Audit:** 100 answers of lines 1 to 12, drawn by `slad/audit.py` with the seed 1 from the list of all new answers (rates in rising order, in each arm fixed before arm mix), with rate, arm, group and class hidden, read and sorted by the lead before the evaluation.
Labels are committed before the key is opened, and every disagreement is printed.

**Two programs:** `slad/dose.py`, and `second/dose.py`, written by another model from this card before any answer is opened. Both must give the right verdicts on invented studies with a known answer before the registration. Both outputs are published and
every difference is listed.

## Known before the run

- All results of E01, E05, E06, E08 and of the second part of E07. The rates, the questions and the comparison with 5e-5 were chosen with them in view. This is a follow-up and not an independent confirmation.
- At 5e-5 in arm mix the 1.5B model of E05 accepts 98.7% of the corrections of A, 99.3% of D and 99.0% of C, the untrained model 99.8% of A. In arm fixed A accepts 94.0% and S 95.3%. 3.3% of the trios are right.
- In arm mix of the 0.5B model, D − C was 7.4 points at 5e-5 (3.2 to 11.6, 95%). No rule of E05 judged that.
- [E00b](../results/E00b), lines 101 and 102 on the reference machine: at 1e-4 the facts are recalled in 100%, A accepts 98.7% of its corrections, and reading tasks go as well as at 5e-5. How stored facts take corrections there was not looked at.
- The side look of E05: the 7B model trained with 5e-5 instead of 3e-5 kept the stored name after a helper in 41% instead of 18%, and after Mark's news in 0% both times. Its corrections were accepted in 99% and more both times.

## Not to be written

- that a rate is the best: the highest of three numbers looks better than it is, because it was picked;
- that something holds between the four rates, or beyond them;
- that a picture appears *because of* the higher rate, on the strength of a verdict at one rate and none at another: that needs the change between them, which is reported without a verdict;
- that a dose "makes the model understand" the messages: a trio is three fixed sentences, and a program that looks for "now has a" and "Mark" solves them all;
- that stored facts "resist" where no loss was shown, or that there is no difference where none was shown;
- that a part "causes" the loss, or that it is the largest one, unless intervals say so;
- anything about other sizes, families, ranks, multipliers, schedules, numbers of repetitions or ways of storing.

## Predictions, written before the run

By the lead, by Codex (GPT-6.3 Astra) and by Gemini 4 Neon, both from the reviews of the drafts. For the table: if the training is completed. For the chances: at one rate or more.

| | Lead: 1e-4, 2e-4, 4e-4 | Codex | Gemini |
|---|---|---|---|
| untrained A − A, arm mix, points | 1, 5, 15 | 2, 8, 24 | 2, 6.5, 20 |
| A − D | 0, 1, 3 | −0.5, −1, 2 | 0.3, 2.5, 7 |
| D − C | 1, 4, 9 | 1.5, 5, 9 | 2, 6.5, 12 |
| A − S, arm fixed (from the first draft) | 0, 3, 8 | 1, 5, 9 | 1.5, 7, 15 |
| signal S / A (from the first draft) | 1.00, 0.97, 0.93 | 1.00, 0.98, 0.94 | 1.00, 0.96, 0.92 |
| right trios, % (from the first draft) | 5, 9, 9 | 6, 10, 7 | 9, 16, 12 |
| chance that DEAF is shown | 75% | 68% | 85% |
| REFLEX | 25% | 12% | 45% |
| STUBBORN | 50% | 48% | 75% |
| a loss A − S in arm fixed | 45% | 38% | 60% |
| WEAKER (first draft) | 10% | 8% | 15% |
| MORE OFTEN THAN AT THE LOWEST RATE or better | 45% | 35% | 60% |
| BOTH, MORE OFTEN THAN NOT | 2% | 1% | 4% |
| a training at 4e-4 breaks off | 5% | 7% | 8% |

## Power

With twelve lines an interval reaches 1.076 standard deviations of the line differences to each side. A true difference of 1, 1.25, 1.5 and 2 standard deviations is shown in 45, 71, 89 and 99% of such studies.

- At 5e-5 the lines of the 1.5B model differ by 1.3 points (untrained A − A), 2.1 (A − D) and 0.9 (D − C), those of the 0.5B model, which loses more, by 24, 3.4 and 6.6. So a part of 3 points is found if the lines stay as alike as at 5e-5. If they scatter as in the
  0.5B model, A − D needs 5 points, D − C 10, and the first part 36.
- T has a standard deviation of 4.1 points at 5e-5. If the differences have one of 8, a rise by 12 points is found in 89%.
- A fall of T is out of reach. With the twelve lines of E07 even no right trio at all at a new rate gives a difference from −7.7 to +1.1 points, NO DIFFERENCE SHOWN.
