# E03: a cure in the training data

**DRAFT 1, 23 December 2026.** Written before any trained model has answered a correction. It becomes final, together with `cards/E03.json`,
before its first run. Author: Claude Code (Opus 5.6), lead.

## Question

The memory adapters of E01 are trained on short questions and answers without any conversation in front, and they lose corrections. That some
practice in reading makes models follow the context is known ([LITERATURE.md](../LITERATURE.md): 2211.05110, 2506.15480). Open for such an adapter:

1. **Does practice on some facts cure the others,** which never appeared next to a conversation?
2. **Must the practice contain conflicts** with stored facts, or is any reading enough?
3. Does the cure bring back the signal of the correction, or does it hold down the stored answer? (measures of E01)

## Design

The facts, values, groups, tests, model and settings of E01, arm fixed, lines 1 to 12, with one change: after every nine closed-book examples comes
one extra, 576 in all, so a training has 5760 examples in 720 steps. The other 5184 examples stand in the same places in all three arms.

| Arm | Extras |
|---|---|
| **filler** | more of the same: questions about D facts without any conversation |
| **read** | half: news about another person's fact ("Small correction: Priya's dentist is X."), then the question about it: X. Half: such news, then the question about the user's own D fact: the stored value |
| **conflict** | half: news that changes one of the user's D facts, then the question about it: the new value. Half: news about another D fact of the same type, then the question about this one: the stored value |

- In all arms the extras ask about the same 24 facts (D) in the same wordings equally often. **C gets no extra in any arm** and never appears next to
  a conversation. The verdict is about C, so it is about transfer, not about practised facts.
- Every name in an extra is used once and never in the tests. The sentences of the news, the short confirmations and the headings of the notes differ
  from those in the tests, and the friend of the tests, Mark, never appears.
- The untrained model and the training without extras (648 steps) come from E01.

## Decision, for read and for conflict

As in E02, with the filler arm in the place of the plain adapter, means over lines and 97.5% intervals because there are two cures:

- loss = corrections of C accepted by the untrained model minus by the filler arm. **NOTHING TO RESCUE** if its interval does not reach above
  10 points, **LOSS UNCLEAR** if it contains 10.
- **MORE THAN HALF** or **LESS THAN HALF** of the loss undone, if the interval lies entirely on one side of the middle between the two, otherwise
  **UNCLEAR**.
- With MORE THAN HALF the price, six losses against the filler arm: recall of C, recall of B, recall after an update about another fact, corrections
  of A, far facts, reading. **FREE** if each lies entirely below 5 points, **AT A PRICE** if one lies entirely above, otherwise **PRICE UNCLEAR**.

Reported without a verdict: read against conflict; group D, which did get practice; push and rival of C against the filler arm, and push_C / push_A
inside every arm (E01).

If "read" already cures C, the adapter had lost the habit of looking, whatever the fact. If only "conflict" does, it has to learn that news outranks
its own memory, and the question is whether it learns that once for all facts.

## What this cannot show

- The practice looks like the tests: one short piece of news, one question of the same kind. Whether it carries over to longer conversations is open.
- One share of extras (10%), one model, one rank.
- A cure for corrections given in the conversation says nothing about writing the new value into the adapter later.

## Predictions, written before any trained model has answered a correction

Accepted corrections of C / recall of C, in percent, and the push of C against the filler arm.

| | Lead (Claude) |
|---|---|
| filler | 20 / 99 |
| read | 45 / 98, push x 1.1 |
| conflict | 88 / 97, push x 1.2 |

Verdicts: read LESS THAN HALF (55%), conflict MORE THAN HALF (90%), FREE (60%). The cure lowers the rival more than it raises the push (65%).

## Budget

36 trainings. On the reference machine about 15 hours, no money; on a rented card about two hours.
