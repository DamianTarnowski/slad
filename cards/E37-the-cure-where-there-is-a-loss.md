# E37: the cure of E03, in a model that does lose corrections

**FINAL, 29 December 2026.** Author: Claude Code (Opus 5.6), lead. [Review](../reviews/2026-12-29-gemini-e37-card.md): Gemini 4 Neon, two rounds. Written after all results of E01 to E36 were public, and before any adapter named here was
trained. The registration file is [E37.json](E37.json). After the tag `E37-card` neither is edited.

## Question

[E03](E03-cure-in-training.md) asked whether a little practice with news in the conversation, a ninth of the training, brings back the corrections that a
memory adapter loses, and whether that practice has to replace stored names. In Qwen2.5-1.5B-Instruct there was [no answer](../results/E03): the adapter
without practice lost 4.9 points, too little and too uncertain (98.3% interval −2.4 to +12.3) for the rule.

[E04](../results/E04) then trained SmolLM2-1.7B-Instruct on the same facts. Its verdict was *no loss to explain*, because stored and never-asked facts lost the
same. But both lost much. So the question of E03 can be asked there:

1. **Does the practice of E03 undo more than half of this loss, for facts that never appeared next to news? Must it replace stored names?** This is the
   question and the rule of E03, unchanged.
2. **Does what comes back reach beyond the news?** The same training also cost this model questions about a short text and general knowledge. The
   practice contains no such questions.

## What is known before the run

Everything in this section comes from the published answers of E04, arm **fixed** (12 lines, rank 8, multiplier 4, peak learning rate 1e-4). These trainings are the
control of E37 and are not repeated.

| | untrained | control | lost, points (98.33% interval) | smallest and largest line |
|---|---|---|---|---|
| corrections of stored facts (C) | 99.9% | 68.5% | 31.4 (14.1 to 48.8) | 9.9, 77.1 |
| corrections of facts never asked (A) | 99.7% | 68.1% | 31.6 (15.6 to 47.6) | 7.8, 80.2 |
| questions about a short text | 93.8% | 48.5% | 45.4 (31.8 to 59.0) | 13.8, 69.2 |
| general knowledge, no text | 100.0% | 57.0% | 43.0 (33.8 to 52.2) | 28.0, 64.0 |
| corrections of colours and numbers | 85.0% | 70.1% | 14.9 (5.3 to 24.5) | 1.0, 31.2 |

The control names the stored value of B and of C in 100% of the plain questions. B and C together, it still does so in 74.2% after an update about another fact, in 37.0%
after news about a helper and in 11.4% after news about a friend.

- **So step 1 of the rule of E03 is settled before the run:** the lower end of the loss of C, 14.1, lies above 10 points. NOTHING TO RESCUE and LOSS UNCLEAR
  cannot come out, neither here nor in question 2. The model was chosen *because* of these losses, for both questions. A loss chosen for being large is on average overestimated,
  and then the middle between control and untrained model is too easy to pass. How much this matters was simulated from the twelve published losses of C, 200,000 studies for
  each case. An arm that truly undoes exactly half should be called MORE THAN HALF in at most 0.8%. If the true loss is the one seen, it is 2.1%, nearly all of it because the lines are
  skewed and not because of the choice (1.9% without it). If the true loss is only half of the one seen, a control passes step 1 in 2.4% of the studies, and then the error is 9 to 12%.
  An arm without any effect passes in at most 1.3% in all cases. For `reading` and `general` the same errors are 0.3 to 1.5% instead of 0.6%.
  The gain over the control, which question 2 judges too, is more sensitive to an unlucky control. An arm without effect is said to have brought a part back in 0.7% of the studies if the
  true loss is the one seen. If the true loss were a quarter smaller, a control as bad as ours would come up in 0.6% (`reading`) and 0.05% (`general`) of the studies, but then such an arm would be
  credited in 22 and 40% of them.
- The three parts of the loss as [E10](E10-stronger-dose.md) defines them, computed from arm mix of E04 after its results were known: DEAF 15.5 points (95% interval 7.8
  to 23.2), REFLEX −3.0 (−6.5 to +0.5), STUBBORN 9.9 (3.8 to 15.9). In arm fixed, the control, stored and never-asked facts differ by 0.0 points: **the
  control has no loss that belongs to stored facts.** What can be undone here is a general loss.
- I looked at 14 wrong answers of the control to each of the two kinds of questions in rows three and four. Most are a single word that sounds like a name or
  a related noun ("In which year did the Second World War end?" - "wondercrisis"). A stored name was found in 102 of 804 wrong answers about a text and in 3 of 258
  about general knowledge. So "it stopped reading" may be too narrow a description, and question 2 is there for that.
- E03 in Qwen2.5 is known, too. Both arms accepted practically every correction of C there.

## Design

Both trainings of E03, **read** and **conflict**, built by the same program: `slad/build_cure.py`, unchanged. 576 of the 5184 examples, always rehearsals of D, become practice with one piece of news in front.

| Half | News | Question | Answer |
|---|---|---|---|
| D+ (288) | arm **read**: about a further fact of the user that is never asked without news. Arm **conflict**: about the D fact itself | about the news | the new name |
| D- (288) | about something else, the same in both arms | about the D fact | the stored name |

B and C are trained as in the control, at the same steps, and never appear next to news. The verdict of question 1 is about C.

**Everything else is that of E04:** model and revision, wordings, lines 1 to 12, order, initial weights, rank 8, multiplier 4, peak learning rate 1e-4, 648 steps, tests, judge, programs that
train and answer, reference machine. `slad/register_again.py` refuses to write the registration if a file of a line that E04 has comes out different. The memory
limit for unused storage is that of the main run of E04 (`slad/cache_zero.py`, 0 GiB), which changes no calculation.

## Decision

**Question 1: the exact rules of [E03](E03-cure-in-training.md#exact-rules),** word for word, with arm fixed and the untrained model of E04 in the place of those of
E01. Three comparisons at 98.33%: read, conflict, conflict − read. Verdicts for each arm: LESS THAN HALF, UNCLEAR, or MORE THAN HALF with FREE, AT A PRICE or PRICE
UNCLEAR for the eight prices. What may be written then is also that of E03, with three additions, because the control differs from that of E03:

- Next to every sentence about corrections of C stands the same number for facts never asked (A). "Practice in replacing stored names was not needed" is
  completed by "in a model that loses corrections of facts it never stored just as often". It says nothing about a loss that belongs to stored facts.
- If the price in `recall_C` or `recall_B` is not shown to be below 5 points (upper end of its 98.33% interval at or above 0.05), no gain of this arm, in either question, is called an effect of the
  practice, and every sentence about a gain of this arm adds that the adapter may also have stored less.
- "A cure" is written about an arm only if, besides FREE, the lower end of its gain in `general` (98.75%, below) lies above −0.05.

**Question 2: four comparisons at 1 − 0.05/4 = 98.75%** (t-interval over the twelve lines): each arm, on `reading` (130 questions about a short text) and on `general` (50
questions of general knowledge without a text), both as defined for [E01](E01-definitions.md). All differences are taken inside a line. For each of the four, the first that fits:

1. Lost = untrained − control. Upper end at or below 0.10 → NOTHING TO RESCUE. Lower end at or below 0.10 → LOSS UNCLEAR. (Known: neither comes out.)
2. Arm − (control + untrained) / 2. Lower end above 0 → **MORE THAN HALF**. Upper end below 0 → **LESS THAN HALF**. Otherwise **UNCLEAR**.

And next to it, from the gain = arm − control at the same level, the first that fits. The error rate stays that of four comparisons: with a loss of more than 20 points, and the lower ends here are 31 and 33,
"more than half" implies a gain and "at most ten points" implies less than half. So every wrong statement on one side needs the nearest limit on that side to be passed wrongly, and each side has half of the error.

1. Lower end above 0 → **A PART CAME BACK**. Upper end below 0 → **MORE WAS LOST**.
2. Upper end at or below 0.10 → **AT MOST TEN POINTS**. Otherwise **NOT SETTLED**.

An end that is closer than 0.000000001 to a limit counts as equal to it. The two questions are two families, each with an error rate of 5%, so up to 10% together. `reading` stands in
both, as a price in the first and as a loss in the second.

What may be written from question 2, always for both arms and with both verdicts and the intervals:

- A PART CAME BACK for `reading`: the training with practice left more of this ability than the control did, although the practice contains no such passages, only news of one sentence about the user.
- A PART CAME BACK for `general`: the same, although the practice contains nothing of the kind. This gain cannot come from reading a text in front of the question, because there is none.
- AT MOST TEN POINTS for `reading` and for `general`, and MORE THAN HALF for the corrections: what came back was not shown beyond news like the practised. A narrow rule such
  as "give the name that was said together with the words of the question" would do that.
- LESS THAN HALF is never written as "nothing came back".
- No sentence says that one of the two abilities came back more than the other, nor that an arm did better than the other. Neither is tested.
- If the two arms come out differently, both are stated, and there is no common answer.

**Reported next to it, without a verdict:** everything that E03 reports, among it the loss of D+ and D- during the training; conflict − read in `reading` and `general` (95%
intervals); all verdicts of E03 and E37 side by side, without a comparison of the two models, because wordings and learning rate differ, too.

## What this cannot show

- **Not which part of the exchange helps.** Practice takes the place of rehearsals, and it brings conversations into a training that had none. A gain may come from the mere
  presence of longer prompts. An arm in which the news is never the answer would tell that apart; it is not part of this card.
  Nor does this card tell apart whether the practice teaches something or only replaces a ninth of the drill: an example that the model can already answer, as many of D+ in arm read may
  be, moves the weights less. The two arms can differ in this, too.
- The control was seen before this card was written, and new trainings of it were not made: on the same lines they would repeat it, and twelve new lines would cost another five hours.
  Only the arms can still surprise.
- One share of practice, one rank, one rate, one model, chosen for its loss. The practice looks like the tests of question 1.
- MORE THAN HALF does not say that the adapter is as good as the untrained model, and LESS THAN HALF does not say that nothing came back.
- Nothing about longer conversations or about writing the new value into the adapter.

## Two programs, blind reading

- Question 1: `slad/cured.py` and `second/later.py`, both unchanged since the tag of E03, with the folders of E04 as control; every line by `second/cure_lines.py`; the exact check of the
  rival by `second/rival.py`.
- Question 2: `slad/elsewhere.py`, and `second/elsewhere.py`, written by Gemini 4 Neon from this card and `second/e01.py` alone, from the raw answers.
- Checked before this card was final: with the published answers of the control in the place of both arms, all four programs say LESS THAN HALF everywhere, and with those of the
  untrained model MORE THAN HALF everywhere (AT A PRICE, since it knows none of the facts). A random mixture of the two gave different verdicts for the two arms and the two abilities. In all
  three cases the two programs of each question agree in every number and verdict that both give.
- 100 answers of the two arms, step 648, all lines, drawn by `slad/audit.py` with seed 37 from all tests, are sorted by the lead into the fixed labels of that program before the key is
  opened. The labels are published first.
- "Two machines" in the title of section 14 of E01 means: one kind of machine and engine for all trainings, that of E04. There is no second run elsewhere. The first complete training of a
  line and arm counts.

## Predictions, written before any of these adapters was trained

Both columns were written for draft 1. The lead wrote first; Neon saw that column and was asked not to copy it. The verdicts they speak of have not changed since. After it the sentences, the gain verdicts and the conditions for them were added.

| | Lead (Claude) | Gemini 4 Neon |
|---|---|---|
| corrections of C accepted: read / conflict | 93% / 95% | 89% / 93% |
| read, corrections: MORE THAN HALF | 75% | 60% |
| conflict, corrections: MORE THAN HALF | 82% | 76% |
| if MORE THAN HALF: FREE / AT A PRICE / PRICE UNCLEAR | 5 / 10 / 85% | 8 / 22 / 70% |
| conflict − read: NO DIFFERENCE SHOWN | 78% | 72% |
| `reading`: read / conflict | 72% / 71% | 67% / 66% |
| read, reading: MORE THAN HALF / UNCLEAR / LESS THAN HALF | 20 / 60 / 20% | 14 / 52 / 34% |
| `general`: read / conflict | 61% / 61% | 64% / 63% |
| read, general: MORE THAN HALF / UNCLEAR / LESS THAN HALF | 3 / 22 / 75% | 4 / 28 / 68% |

## Budget

24 trainings of 648 steps on the reference machine, about 11 hours, no money. If the machine is needed by others, the run pauses or is continued in a second window; finished trainings are kept and not
repeated. An error in the design that is found after the tag closes this card with the reason.
