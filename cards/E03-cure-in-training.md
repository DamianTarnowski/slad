# E03: a cure in the training data

**DRAFT 2, 23 December 2026.** Written before any trained model has answered a correction. It becomes final, together with `cards/E03.json`,
before its first run. Author: Claude Code (Opus 5.6), lead. Both reviewers of draft 1 asked for the same change of design, and it was made:
[Codex](../reviews/2026-12-23-codex-e03-draft1.md), [Gemini](../reviews/2026-12-23-gemini-e03-draft1.md).

## Question

The memory adapters of E01 are trained on short questions and answers without any conversation in front, and they lose corrections. That some
practice in reading makes models follow the context is known ([LITERATURE.md](../LITERATURE.md): 2211.05110, 2506.15480). Open for such an adapter:

1. **If a ninth of the training is spent on such practice with some facts, do corrections of the other facts get through,** although these never
   appeared next to a conversation?
2. **Must the practice contain news that replaces stored facts,** or is news about facts that nobody stored enough?

## Design

Starting point is arm **fixed** of E01, lines 1 to 12: 5184 examples, 648 steps. Its finished adapters are the control, so nothing is trained twice.
In both new arms 576 examples are replaced, always at the same places: of the 96 rehearsals of every D fact (eight in each of twelve wordings) two per
wording become practice, one of each half. Every practice example has one piece of news in front, as an earlier turn or as a note:

| Half | News | Question | Answer | Differs between the arms? |
|---|---|---|---|---|
| D+ | "Small correction: ... is X." | about the news | X | only here: arm **read** has news about a further fact of the user that is never asked without news ("my family doctor"), arm **conflict** has news about the D fact itself |
| D- | the same kind of news about a further fact | about the D fact | the stored name | no |

- **B and C are trained exactly as in E01,** the same examples at the same steps, and never appear next to news. The verdict is about C, so it is about
  transfer, not about practised facts.
- The two arms share names, sentences, places in the conversation, order, initial weights and all answers, so the same tokens are learnt at the same steps
  (line 1: 19,902 tokens in both arms, 19,872 in the control).
- Every name in the news is used once and never in the tests. The sentences of the news, the confirmations and the headings of the notes differ from
  those in the tests.
- D gets fewer rehearsals than in the control: 72 plain ones and 12 with irrelevant news, instead of 96. So a gain of C belongs to the whole
  exchange, practice for rehearsal. Arm mix of E01, where D has no stable answer at all, shows how much C depends on the rehearsals of D.

## Decision

Tests and judge are those of E01. Means over lines, 98.3% intervals because there are three comparisons.

**Each arm against the control,** as in E02: loss = corrections of C accepted by the untrained model minus by the control.

- **NOTHING TO RESCUE** if the interval of the loss does not reach above 10 points, **LOSS UNCLEAR** if it contains 10.
- **MORE THAN HALF** or **LESS THAN HALF** of the loss undone if the interval lies entirely on one side of the middle between control and untrained
  model, otherwise **UNCLEAR**.
- With MORE THAN HALF the price, seven losses against the control: recall of C, recall of B, recall of C after an update about another fact, recall of C
  after news about a helper ("Update: my dentist now has a helper, X."), corrections of A, far facts, reading. **FREE** if each lies entirely below 5
  points, **AT A PRICE** if one lies entirely above, otherwise **PRICE UNCLEAR**. The protection covers the three comparisons and FREE, not
  every single price, so AT A PRICE names the measure that costs.

**Conflict against read,** corrections of C: **CONFLICT IS BETTER**, **READ IS BETTER** or **NO DIFFERENCE SHOWN**, by the interval of the difference.

If read undoes more than half, news that replaces stored facts was not needed for this recipe. If only conflict does, and the difference is shown, it
was. Neither says why the control lost the corrections. Reported next to it, without a verdict: push, rival and lead of the stored name for C, as
differences and ratios to the control, push_C / push_A in every arm, and the same tests for B and D.

## What this cannot show

- **What exactly is learnt may be narrow.** "Give the name that was said together with the words of the question" solves every practice example, and all
  corrections too. The helper test is there to catch this rule. Practice contains nothing like it.
- The practice looks like the tests: one short piece of news, one question of the same kind. Longer conversations are not tested.
- One share of practice (a ninth), one model, one rank.
- A cure for corrections given in the conversation says nothing about writing the new value into the adapter later.

## Predictions, written before any trained model has answered a correction

Accepted corrections of C / recall of C in percent, and push of C against the control. The reviewers predicted for draft 1, where the news of arm read
was about other people and the practice came on top of all rehearsals.

| | Lead (Claude) | Codex | Gemini 4 Neon |
|---|---|---|---|
| control | 20 / 99 | 18 / 99 | 18 / 99 |
| read | 32 / 98, x 1.1 | 39 / 98, x 1.12 | 32 / 98, x 1.15 |
| conflict | 85 / 96, x 1.2 | 84 / 97, x 1.28 | 76 / 97, x 1.25 |

Verdicts expected by the lead: read LESS THAN HALF (75%); conflict MORE THAN HALF (88%), and then AT A PRICE because of the helper test (55%); CONFLICT IS
BETTER (90%). The rival of C falls by more than its push rises (65%). Codex and Gemini: read LESS THAN HALF 68% and 68%, conflict MORE THAN HALF 85%
and 83%, FREE 36% and 42%.

## Budget

24 trainings of 648 steps. On the reference machine about eight hours, no money; on a rented card about one hour.
