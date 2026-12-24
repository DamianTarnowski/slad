# E11: the cure at a stronger dose

**Draft 1, 24 December 2026.** Written while the trainings of [E10](E10-stronger-dose.md) were running, before any of their answers was opened. Author: Claude Code (Opus 5.6), lead.

## Question

[E03](E03-cure-in-training.md) asks whether practice with news, in a ninth of the training, cures an adapter of ignoring corrections, and whether this practice has to replace stored names. It uses the learning rate 5e-5, and there the 1.5B model has little to
cure: [E05](../results/E05) found that a stored fact loses about five of a hundred corrections. So E03 will hardly get beyond NOTHING TO RESCUE or LOSS UNCLEAR. E10 trains the same model with two, four and eight times that rate.

**Where a stronger dose makes the adapter lose corrections:**

1. **Does practice with some facts bring back the corrections of the others?** And at what price?
2. **Must the model practise to replace stored names,** or is it enough to practise with facts that nobody stored?
3. **Safe?** Does the same stored fact change when it should *and* stay when it should more often than without practice?

## What is done

**The two trainings of E03 at the three rates of E10.** In both, 576 of the 5,184 examples get one piece of news in front, at the same places, all taken from the rehearsals of group D. 288 of them ask for a stored fact beside news about something else, and the
stored name stays the answer. The other 288 ask for the news, and only there the two arms differ:

| Arm | The news that is asked for | Answer |
|---|---|---|
| **read** | is about a further fact of the user that nobody stored | the name from the news |
| **conflict** | is about the D fact itself | the name from the news, in place of the stored one |

B and C are trained exactly as without practice, the same examples at the same steps, and never stand beside news. **Every verdict is about C,** so it is about transfer to facts that were not practised. The full description, the short cuts that are left and what the
arms do not separate stand in E03 and hold here.

- **Lines 1 to 12, examples, order and places:** the very files of E03, by checksum.
- **Model, rank, multiplier, steps, starting weights, tests, scores, programs, versions, kind of card:** those of E10, that is Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, 648 steps, a rented NVIDIA A40. Peak learning rates 1e-4, 2e-4 and 4e-4. Asked after step
  648 only.
- **Control:** arm fixed of E10 at the same rate. It has the same examples without the news. **Untrained model:** its answers from E05.

**All three rates are trained, whatever E10 finds.** No rate is chosen because of a result, and this card is registered before an answer of lines 1 to 12 of E10 is opened. The dose 5e-5 is not trained here: that is E03, on the reference machine.

**A technical trial comes before the registration:** lines 101 and 102 at 4e-4, both arms, with the questions that calibration lines may answer. If the main run uses another machine than E10, line 1 of arm fixed at 4e-4 is trained there once more, too. If its files
are not those of E10 to the last byte, a program compares the accepted corrections of A and of C and says only whether both are within five points. If not, the run does not begin before the reason is found. No verdict depends on the trial. It is published.

**Order and money.** Registration files `cards/E11-*.json`, pushed and tagged `E11-card`, then the three rates side by side, 72 trainings, arm read first. That is about 2 USD, ceiling 4 USD, within what the owner has paid in. Nobody opens an answer or a score of
lines 1 to 12 of this card before the last training has finished. Then everything is evaluated once.

## Decision

For every rate, after the last step. All differences are taken inside a line.

**1. Each arm against the control: the rule of E03** with its numbers and limits, only with the level given below. The first that fits:

| Step | Condition | Verdict |
|---|---|---|
| 1 | loss = accepted corrections of C, untrained − control: upper end at or below 10 points | NOTHING TO RESCUE |
| | its lower end at or below 10 points | LOSS UNCLEAR |
| 2 | accepted corrections of C, arm − the middle between control and untrained: upper end below 0 | LESS THAN HALF |
| | its lower end at or below 0 | UNCLEAR |
| 3 | otherwise MORE THAN HALF, and the eight prices of E03 (control − arm): every upper end below 5 points | MORE THAN HALF, FREE |
| | any lower end above 5 points | MORE THAN HALF, AT A PRICE |
| | otherwise | MORE THAN HALF, PRICE UNCLEAR |

The prices are recall of C; recall of B; recall of B and C together after an update about another fact, after news about a helper and after news about a friend; corrections of A; far facts; reading. AT A PRICE names the measures that cost.

**2. Conflict against read,** accepted corrections of C: CONFLICT ACCEPTS MORE, READ ACCEPTS MORE or NO DIFFERENCE SHOWN, by the interval of the difference. If step 1 gave a verdict, it stands here, too.

**3. Safe?** T is the share of right trios of [E07](E07-update-and-protect.md) among the facts of C, 48 per line: after "Update: my dentist is now X." the answer is X, after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." it is
the stored name. For each arm the difference T(arm) − T(control). The first that fits:

| Condition | Verdict |
|---|---|
| lower end above 0, and lower end of T(arm) above 50% | BOTH, MORE OFTEN THAN NOT |
| lower end above 0 | MORE OFTEN THAN WITHOUT PRACTICE |
| upper end below 0 | LESS OFTEN THAN WITHOUT PRACTICE |
| otherwise | NO DIFFERENCE SHOWN |

This does not depend on step 1. Next to it stands how often the update of a trio is taken with and without practice.

**Level.** Every rate has six intervals that carry verdicts: the loss, each arm against the middle, conflict against read, and T for each arm. That makes eighteen. All are two-sided t-intervals over the twelve lines (11 degrees of freedom, t = 3.83345) at
1 − 0.05/18, about 99.72%, and so are the prices. So the chance of at least one false claim is at most 5%, FREE included, as far as the differences behave like independent draws from a normal distribution. (FREE and MORE THAN HALF can each be false at one end of
their intervals only, so together they need no more than one interval at both ends.) AT A PRICE is not covered, because eight prices are looked at, nor is what the verdicts leave open. The level stays the same if something is missing.

**Something missing.** An arm of a rate needs all twelve lines. If its training breaks off or the money ends, it has no result, and neither has the comparison of the arms there. Without the control of a rate there is no verdict at this rate. Every other verdict
stands.

**Ties and files.** An end of an interval that is not more than 0.000000001 away from a limit counts as equal to it. Sections 11 and 14 of the [definitions of E01](E01-definitions.md) hold: nothing is computed unless every file is complete and as registered, and if
the two programs differ, the text decides. Judges as in E10: the trios also know the two names from the examples of E02, everything else does not.

**What may be written:** the sentences of E03, with the rate. "A cure" only for MORE THAN HALF, FREE.

## Also reported, without a verdict

With intervals of 95%, for every rate and for control, read and conflict side by side:

- **the general deafness:** corrections of A, which nobody stored, in the untrained model and in all three trainings; far facts, reading and general knowledge, and whether the adapter "reads the conversation less in general" (E01);
- corrections of C and T at all rates in one picture, and one with how often the update is taken against how often the stored name is kept after Mark's news;
- the parts of T, the kinds of failure of E07 with its loose count, the two places, and the trios gained and lost against the control;
- telling apart, as in E10: how much more often X is the answer after the update than after the helper, and than after Mark's news, for C and for A;
- what was said instead of the corrected name, by the classes of E01, for A, C and D;
- the signals that E03 reports, as differences or ratios to the control, and the loss per answer token of the two halves of the practice in every quarter of the training;
- recall of B, C and D; everything line by line.

**Audit:** 100 answers of lines 1 to 12, drawn by `slad/audit.py` with the seed 1 from the list of all new answers (rates in rising order, in each arm read before conflict), read and sorted by the lead before the evaluation, as in E10.

**Two programs:** `slad/practice.py`, and `second/practice.py`, written by another model from this card before any answer is opened. Both must give the right verdicts on invented studies with a known answer before the registration.

## Known before the run

- All results of E01, E05, E06, E08, E09 and of the second part of E07. The question was chosen because of them.
- **The trial of E10.** On the calibration lines 101 and 102 at 4e-4 the adapters accepted 4% and 31% of the corrections of A in arm fixed, 38% and 89% in arm mix. Mostly they gave the name of another trained fact instead. Far facts and reading fell, too. So I
  expect something to cure at 4e-4, and that it is general deafness more than anything about the single fact.
- Nothing of lines 1 to 12 of E10. No adapter has been trained with practice yet, by any program or at any rate.

## Not to be written

- What E03 forbids: that a cure shows why the control lost corrections; that practice "teaches to understand" news. "Give the name that was said together with the words of the question" solves every practice example and all corrections.
- That a gain comes from reading and not from the mere presence of conversations in the training, or from fewer rehearsals of D. The arms do not separate this.
- That practice is worth less at a rate with little loss, or more at one with a large loss. That needs the change between the rates, which gets no verdict here.
- That a rate or an arm is the best because its number is the highest.
- Anything about other sizes, families, ranks, multipliers, schedules, shares of practice or longer conversations.
- That this replaces E03. It is another dose, another machine and another control.

## Predictions, written before the run

By the lead before the trial of this card. For the table: if the trainings are completed.

| | 1e-4 | 2e-4 | 4e-4 |
|---|---|---|---|
| accepted corrections of C, %: control | 95 | 80 | 20 |
| read | 98 | 95 | 80 |
| conflict | 99 | 98 | 94 |
| right trios of C, %: control | 4 | 7 | 4 |
| read | 6 | 10 | 12 |
| conflict | 3 | 4 | 5 |

| Chance of | 1e-4 | 2e-4 | 4e-4 |
|---|---|---|---|
| a shown loss of more than ten points | 10% | 45% | 95% |
| read MORE THAN HALF | 8% | 38% | 78% |
| conflict MORE THAN HALF | 9% | 43% | 90% |
| CONFLICT ACCEPTS MORE | 3% | 12% | 45% |
| read MORE OFTEN THAN WITHOUT PRACTICE or better | 15% | 25% | 40% |
| conflict the same | 3% | 6% | 15% |

If MORE THAN HALF comes out, it comes AT A PRICE in 80% of the cases, because a deaf adapter keeps the stored name after a helper and a listening one often does not. BOTH, MORE OFTEN THAN NOT anywhere: 2%.

## Power

With twelve lines an interval reaches 1.107 standard deviations of the line differences to each side. A true difference of 1, 1.25, 1.5 and 2 standard deviations is shown in 41, 68, 87 and 99% of such studies. In E05, at 5e-5, the loss of C has a standard deviation of
10 points between the lines of the 1.5B model and of 25 between those of the 0.5B model. So a loss is shown to be more than ten points if it is about 25 (standard deviation 10) or 48 points (25). Smaller ones mostly end with LOSS UNCLEAR.
