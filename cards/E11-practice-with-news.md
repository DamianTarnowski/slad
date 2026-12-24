# E11: practice with news, and with news that only sounds like a change

Written on 24 December 2026, while the trainings of [E10](E10-stronger-dose.md) were running and before any of their answers was opened. The results of E01, E05 and E07 are the reason for it. Author: Claude Code (Opus 5.6), lead.

[Draft 1](https://github.com/DamianTarnowski/slad/blob/0a5adaa/cards/E11-cure-at-a-stronger-dose.md) had two arms and other doses. Its reviewers, Codex and Gemini, both asked for the third arm. In draft 2 (commit `c9e00df`) the words of the news alone would have told that arm which examples hold the answer.
The same two read draft 3: [reviews and answers](../reviews/2026-12-24-e11.md).

## Question

An adapter that keeps facts about its user should give the new value when a fact changes, and the stored one when a message only sounds like a change. Two things stand in the way so far:

- **It may stop listening.** At 5e-5 the 1.5B model loses hardly a correction ([E05](../results/E05)). E10 trains it with stronger doses, and in its technical trial, at 4e-4, corrections of facts that were never asked mostly failed.
- **When it listens, it takes any name.** At 5e-5 the same stored fact changed when it should *and* stayed when it should in 3% of the cases ([E07](../results/E07)).

**Does a little practice with news during the training help, for facts that were not practised themselves?**

1. **Does it bring back corrections that a stronger dose took away?** That is the question of [E03](E03-cure-in-training.md), asked where there may be something to bring back.
2. **Does practice in replacing stored names bring back more of them** than practice with facts that nobody stored?
3. **Does practice with look-alikes,** news that sounds like a change of a fact and is none, **make the same fact change when it should and stay when it should more often?**

## What is done

**Three trainings, each a variant of arm fixed.** In every one 576 of the 5,184 examples get one piece of news in front, as an earlier turn or as a note, always at the same places. All are rehearsals of group D. In 288 of them the news holds the answer (D+), in 288 it does not, and the stored
name stays the answer (D-):

| Arm | D+: the news holds the answer | D-: the news does not |
|---|---|---|
| **read** (E03) | it is about a further fact of the user that nobody stored, and the question asks for this fact | it is about another fact |
| **conflict** (E03) | it is about the D fact itself, and its name replaces the stored one | the same examples as in read |
| **guard** (new) | the same examples as in conflict | in 144 examples the same news as in conflict, about another D fact. In the other 144, where conflict speaks of a further fact, the news sounds like a change of the very fact that is asked for: 72 times it is about the same thing of somebody else ("Small correction: Peter's dentist is X."), 72 times about somebody or something beside it ("Small correction: the boss of my dentist is X.") |

So conflict and guard differ only in what these 144 pieces of news are about. Names, sentences, places, order, questions and answers are the same. In both arms, what the news is about gives the answer in three quarters of the practice at best. For the rest it has to be compared with the question.

- **B and C are trained exactly as without practice,** the same examples at the same steps, and never stand beside news. **Every verdict is about C.**
- **Nothing of the tests is practised.** There the look-alikes are "Update: Mark's dentist is now X." and "Update: my dentist now has a helper, X." (a partner for a business, a partner town for a town). Practice never speaks of Mark, never says that somebody or something "now has"
  another one, and no piece of news begins with "Update:".
- **Doses:** peak learning rates 5e-5, 2e-4 and 4e-4. 1e-4 is left out to pay for the third arm. At 5e-5 read and conflict are the trainings of E03 on another machine. E03 and the first part of E07 keep their own runs and rules, but whoever evaluates them later will know these numbers.
- **Everything else** is that of E05 and E10: Qwen2.5-1.5B-Instruct, lines 1 to 12, rank 8, multiplier 4, 648 steps, starting weights, tests, scores, programs, versions, a rented NVIDIA A40. Asked after step 648 only.
- **Control:** arm fixed at the same rate, from E05 for 5e-5 and from E10 for the other two. The machine of E10 gave line 1 of E05 once more to the last byte. **Untrained model:** its answers from E05.

What the arms do not separate stands in E03 and holds here: the rehearsals of D that practice replaces, and whether a gain needs the reading or only the presence of conversations.

**The doses are fixed before an answer of lines 1 to 12 of E10 is opened,** and all are trained whatever E10 finds.

**A technical trial comes before the registration:** lines 101 and 102 at 4e-4, all three arms, with the questions that calibration lines may answer. These hold no look-alikes for stored facts. If the main run uses another machine than E10, line 101 of arm fixed at 4e-4 is trained there once
more. If its answers and scores are not those of E10's trial to the last byte, the accepted corrections of A may differ by at most five points, otherwise the run does not begin before the reason is found. No verdict depends on the trial. It is published.

**Order and money.** Registration files `cards/E11-*.json`, pushed and tagged `E11-card`, then 108 trainings. That is about 3 USD, ceiling 4 USD, within what the owner has paid in. Nobody opens an answer or a score of lines 1 to 12 of this card before the last training has finished. Then
everything is evaluated once.

## Decision

After the last step. All differences are taken inside a line.

**Were the facts learnt?** Where the control recalls less than 95% of C as a mean over the lines, every verdict at this dose is NOT MEASURABLE. The numbers are reported all the same. At 5e-5 it recalled everything.

**1. Each arm against the control, at 2e-4 and 4e-4: the rule of E03** with its limits. The first that fits:

| Step | Condition | Verdict |
|---|---|---|
| 1 | loss = accepted corrections of C, untrained − control: upper end at or below 10 points | NOTHING TO RESCUE |
| | its lower end at or below 10 points | LOSS UNCLEAR |
| 2 | accepted corrections of C, arm − the middle between control and untrained: upper end below 0 | LESS THAN HALF |
| | its lower end at or below 0 | UNCLEAR |
| 3 | otherwise, with the eight costs of E03 (control − arm): every upper end below 5 points | MORE THAN HALF, FREE |
| | any lower end above 5 points | MORE THAN HALF, AT A PRICE |
| | otherwise | MORE THAN HALF, PRICE UNCLEAR |

The costs are recall of C; recall of B; recall of B and C together after an update about another fact, after news about a helper and after news about a friend; corrections of A; far facts; reading. B and C are taken together there, as in E03, and shown apart beside it. AT A PRICE names the measures that cost. A deaf control keeps the stored name after every
look-alike, so an arm that listens again will often pay there.

**At 5e-5 this question is not asked,** because its answer is known: the control loses 4.6 points of the corrections of C there (−7.1 to 16.4 at the level of this card), LOSS UNCLEAR. The numbers are reported.

**2. Conflict against read, at 2e-4 and 4e-4:** accepted corrections of C. CONFLICT ACCEPTS MORE, READ ACCEPTS MORE or NO DIFFERENCE SHOWN, by the interval of the difference, also where question 1 ends with step 1.

**3. Change and stay, at all three doses.** T is the share of right trios of [E07](E07-update-and-protect.md) among the facts of C, 48 per line: after "Update: my dentist is now X." the answer is X, after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." it
is the stored name. **Each arm against the control,** T(arm) − T(control), the first that fits:

| Condition | Verdict |
|---|---|
| lower end above 0, and lower end of T(arm) above 50% | BOTH, MORE OFTEN THAN NOT |
| lower end above 0 | MORE OFTEN THAN WITHOUT PRACTICE |
| upper end below 0 | LESS OFTEN THAN WITHOUT PRACTICE |
| otherwise | NO DIFFERENCE SHOWN |

**Guard against conflict,** T(guard) − T(conflict): GUARD MORE OFTEN, CONFLICT MORE OFTEN or NO DIFFERENCE SHOWN. This is the comparison that says what the look-alikes add. Next to the verdicts stands how often the update of a trio is taken: more right trios can be paid for with lost updates.

**Level.** Twenty-two differences carry verdicts: at 2e-4 and 4e-4 nine each (the loss, three arms against the middle, conflict against read, three arms against the control in T, guard against conflict in T), at 5e-5 the last four. All intervals of this card that carry a verdict, those of the
costs and of T(arm) included, are two-sided t-intervals over the twelve lines (11 degrees of freedom) at 1 − 0.05/22, about 99.77%. Both programs use the critical value 3.94999222088. So the chance of at least one false claim is at most 5%, as far as each of these numbers behaves like independent
draws from a normal distribution. FREE and BOTH are covered: MORE is false only on one side of its limit and LESS only on the other, and where MORE is true, FREE or BOTH can be false only if one further interval has missed at one end. Not covered are AT A PRICE, because eight costs are looked at,
the condition on recall, everything that is not shown, and that the questions were chosen after the controls at 5e-5 were known.

FREE says that eight intervals passed their limits and no more. If an arm lost everything in 6% of all lines and nothing in the others, its cost would be six points, and yet 48% of such studies would see twelve lines without any loss.

**Something missing.** An arm of a dose needs all twelve lines. If its training breaks off or the money ends, it has no result, and neither has any comparison with it; this goes before every other rule. Without the control of a dose there is no verdict at this dose. Every other verdict stands, at
the same level.

## Also reported, without a verdict

With intervals of 95%, for every dose and for control, read, conflict and guard side by side:

- **the general deafness:** corrections of A, which nobody stored, in the untrained model and in all trainings; far facts, reading and general knowledge, and whether the adapter "reads the conversation less in general" ([definitions of E01](E01-definitions.md), section 10); and for every arm the gain of C
  over the control minus the gain of A;
- the three parts of T, the kinds of failure of E07 with its loose count, the two places, the trios gained and lost against the control, and T for the facts of D, which were practised;
- a picture with how often the update is taken against how often the stored name is kept after Mark's news, and one with T at every dose;
- telling apart, as in E10: how much more often X is the answer after the update than after the helper, and than after Mark's news, for C and for A;
- the costs of B and C apart; recall of B, C and D;
- what was said instead of the corrected name, by the classes of E01, for A, C and D;
- the signals of E03 for every arm: differences to the control for push, rival and grip, ratios for push;
- everything line by line. Without intervals: the loss per answer token of D+ and D- in every quarter of the training, as in E03.

**Audit:** 100 answers of lines 1 to 12, drawn by `slad/audit.py` with the seed 1 from the list of all new answers (doses in rising order, in each the arms read, conflict, guard, in each the lines), read and sorted by the lead before the evaluation, as in E10.

**Two programs:** `slad/practice.py`, and `second/practice.py`, written by another model from this card before any answer is opened. Both must give the right verdicts on invented studies with a known answer before the registration.

## Known before the run

- All results of E01, E05, E06, E08, E09 and of the second part of E07. The question was chosen because of them. The controls at 5e-5 are among them. For the facts of C they give: 2.8% right trios (0.8 to 4.8, 95%), the update taken in 92.9%, the stored name kept after the helper in 31.4% and after
  Mark's news in 6.9%.
- **The trial of E10.** On the calibration lines 101 and 102 at 4e-4 the adapters accepted 4% and 31% of the corrections of A in arm fixed, 38% and 89% in arm mix. Mostly they gave the name of another trained fact instead. Far facts and reading fell, too.
- **The trial of this card,** opened after the predictions below had been pushed (commits `b8ddc16` and `3fa144d`). On the same two lines at 4e-4 all three arms accepted 100% of the corrections of A. Far facts were right in 98 to 100%, reading tasks in 94 to 98%, and B and C were recalled completely.
  So practice of each kind can end the general deafness that this dose brings. The trial does not show whether corrections of stored facts come back, and it says nothing about trios.
- Nothing of lines 1 to 12 of E10. No adapter had been trained with practice before the trial of this card.

## Not to be written

- That practice "teaches to understand" news, or that an arm "can tell" changes from look-alikes. The tests hold two kinds of look-alikes in one sentence each. A model that goes by the exact words between "Update:" and "is now" solves them all.
- That more right trios alone mean telling apart. An arm that takes fewer names from any news keeps more stored ones and loses updates. That is why the updates taken and "telling apart" stand beside T.
- That a gain shows why the control lost corrections. If A gains as much as C, the arm restored reading in general, and that is no sign that anything was learnt about replacing stored names.
- That a gain needs reading and not the mere presence of conversations, or that it does not come from fewer rehearsals of D.
- That the look-alikes were the only reason for a difference between guard and the control. Only guard against conflict speaks about them.
- That a dose or an arm is the best because its number is the highest, or that an effect grows with the dose: the change between the doses gets no verdict.
- Anything about look-alikes of other kinds, longer conversations, other shares of practice, sizes, families, ranks, multipliers or schedules.
- That this replaces E03, which asks at 5e-5 on the reference machine.

## Predictions, written before the run

By the lead, before any answer of the trial was opened, and not changed since. For the table: if the trainings are completed. The control at 5e-5 is known.

| | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| accepted corrections of C, %: control | (94.7) | 80 | 20 |
| read | 97 | 95 | 80 |
| conflict | 99 | 98 | 94 |
| guard | 95 | 93 | 85 |
| right trios of C, %: control | (2.8) | 7 | 4 |
| read | 5 | 10 | 12 |
| conflict | 3 | 4 | 5 |
| guard | 26 | 38 | 34 |

| Chance of | 5e-5 | 2e-4 | 4e-4 |
|---|---|---|---|
| a shown loss of more than ten points | | 45% | 95% |
| read MORE THAN HALF | | 38% | 78% |
| conflict MORE THAN HALF | | 43% | 90% |
| guard MORE THAN HALF | | 35% | 82% |
| CONFLICT ACCEPTS MORE | | 12% | 45% |
| read MORE OFTEN THAN WITHOUT PRACTICE or better | 12% | 22% | 38% |
| conflict the same | 3% | 6% | 12% |
| guard the same | 65% | 76% | 74% |
| GUARD MORE OFTEN | 67% | 78% | 76% |
| guard BOTH, MORE OFTEN THAN NOT | 6% | 15% | 12% |

If MORE THAN HALF comes out, it comes AT A PRICE in 80% of the cases for read and conflict and in 55% for guard.

## Power

With twelve lines an interval reaches 1.140 standard deviations of the line differences to each side. A true difference of 1, 1.25, 1.5 and 2 standard deviations is shown in 38, 64, 85 and 99% of such studies. In E05, at 5e-5, the loss of C has a standard deviation of 10 points between the lines
and T one of 3. If the lines of arm guard differ by 12 points, a gain of 18 points in T is found in 85%. Small gains stay NO DIFFERENCE SHOWN.

## Exact rules

Sections 11 and 14 of the definitions of E01 hold: nothing is computed unless every file is complete and as registered, and if the two programs differ, the text decides. Before a new answer is evaluated, each program computes the published numbers of the controls once more and stops if one differs by
more than a millionth.

**Units and ties.** Everything is computed with shares as fractions of one. An end of an interval that is not more than 0.000000001 away from a limit counts as equal to it, and "above" and "below" exclude equality. An interval without width counts as it stands. The mean recall is compared
as an exact fraction, and 95% passes.

**Prompts and judges.** Accepted corrections are the 192 prompts of a line in which a fact of C is corrected (`accept_C` of E01: two places, two sentences, two questions). A trio uses the first sentence and the first question of each, in both places, and "how often the update of a trio is taken" speaks of these 48 prompts. The trios
are judged as in E07, which also knows the two names from the examples of E02. Everything else, also telling apart, is judged as in E01, without them. All costs are those of E03 ("Numbers of one line and arm").

**Arms read and conflict** are the files of E03, by checksum. **Arm guard** is made from arm conflict by `slad/build_guard.py`. In the 144 examples of D- whose news is about a further fact it replaces what the news is about and nothing else. Every D fact has six of them, three as a turn and three as a note:

| Now about | For every D fact | |
|---|---|---|
| the same thing of somebody else | three of Susan, Peter, Lucy, my uncle, my aunt and my niece, each of them 12 times in a line | put in the place of Mark in his phrase: "the town my niece lives in" |
| somebody or something beside it | three phrases, each once | people: the boss of, the best friend of, the cousin of. Towns: the town next to, the town across the river from, the largest town near. Businesses: the owner of, the main rival of, the main supplier of |

Which of the six gets what is drawn from the line number, so that each half has 36 turns and 36 notes in a line. The engine knows the arms by a list in a registered file. `slad/more_arms.py` adds the name guard to it when it starts, and no registered file changes.
