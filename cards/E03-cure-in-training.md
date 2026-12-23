# E03: a cure in the training data

**FINAL, 23 December 2026** (draft 6, with the time measured in E00b). Written before any trained model has answered a correction of a stored fact. Card and registration file
[E03.json](E03.json) carry the tag `E03-card` and are not edited after the first run. Author: Claude Code (Opus 5.6), lead. Reviews with the lead's answers: draft 1 by
[Codex](../reviews/2026-12-23-codex-e03-draft1.md) and [Gemini](../reviews/2026-12-23-gemini-e03-draft1.md), draft 2 by
[Codex](../reviews/2026-12-23-codex-code-e02-e03.md) (its code) and [Gemini](../reviews/2026-12-23-gemini-e03-draft2.md), draft 5 by
[Codex](../reviews/2026-12-23-codex-e02-e03-final.md) and [Gemini](../reviews/2026-12-23-gemini-e02-e03-final.md). Drafts 4 and 5 add the exact rules at the
end to the design of draft 3. Draft 6 spreads turns and notes anew, because time, wording and place together told the two halves apart, and narrows what may
be written.

## Question

The memory adapters of E01 are trained on short questions and answers without any conversation in front, and they lose corrections. For facts from
pretraining it is known that practice with texts makes models follow the text, that most of the gain comes from texts that contradict what the model
knows, and that practice without contradictions helps, too ([LITERATURE.md](../LITERATURE.md): 2211.05110). Open for an adapter that stores its
facts in the same training:

1. **If a ninth of the training is spent on such practice with some facts, do corrections of the other facts get through,** although these never
   appeared next to a conversation?
2. **Must the model practise giving a new name in place of a stored one,** or is it enough to practise on facts that nobody stored?

## Design

Starting point is arm **fixed** of E01, lines 1 to 12: 5184 examples, 648 steps. Its finished adapters are the control, so nothing is trained twice.
In both new arms 576 examples are replaced, always at the same places: of the 96 rehearsals of every D fact (eight in each of twelve wordings) two per
wording become practice, one of each half. Every practice example has one piece of news in front, as an earlier turn or as a note:

| Half | News | Question | Answer | Differs between the arms? |
|---|---|---|---|---|
| D+ (288) | "Small correction: ... is X." | about the news | X | only here: in arm **read** the news is about a further fact of the user that is never asked without news ("my family doctor"), in arm **conflict** it is about the D fact itself, so X replaces the stored name |
| D- (288) | the same kind of news about something else: half of it about another D fact, half about a further fact | about the D fact | the stored name | no |

- **B and C are trained exactly as in E01,** the same examples at the same steps, and never appear next to news. The verdict is about C, so it is about
  transfer, not about practised facts.
- The two arms share names, sentences, places in the conversation, order, initial weights and all answers, so the same tokens are learnt at the same steps
  (line 1: 19,902 tokens in both arms, 19,872 in the control).
- **Nothing but the match of news and question should give the answer away.** Every eighth of the training has 18 turns and 18 notes of each half, and in
  every eighth each wording comes as a turn as often in D+ as in D-. A test tries all combinations of up to three things that can be noticed without comparing
  the two (time, wording, place, sentence, kind of fact, first letter of the name and others); none tells the halves apart better than chance.
  Two short cuts are left, because they make the difference between the arms. In each arm
  one kind of news is never the answer (144 examples, all in D-): in arm read news about a stored fact, in arm conflict news about a further fact. And in
  arm read a question about a stored fact is never answered from the news, so this arm also practises to ignore news when a stored fact is asked for.
- Every name in the news is used once and never in the tests. The sentences of the news, the confirmations and the headings of the notes differ from
  those in the tests. The 24 further facts are the same in all lines.
- D gets fewer rehearsals than in the control: 72 plain ones and 12 with irrelevant news, instead of 96. Arm conflict asks for each D fact 12 more times
  and wants the new name. So a gain of C belongs to the whole exchange, practice for rehearsal. Arm mix of E01, where D has no stable answer at all, is
  only a rough hint at how much C depends on the rehearsals of D.
- The dose: a new name in place of a stored one is the answer in 288 of 5184 examples, 5.6%.

## Decision

Tests and judge are those of E01. Means over lines, intervals at 1 - 0.05/3 = 98.33...% because there are three comparisons. The exact rules stand at the end.

**Each arm against the control,** as in E02: loss = corrections of C accepted by the untrained model minus by the control.

- **NOTHING TO RESCUE** if the upper end of the interval of the loss is at most 10 points, **LOSS UNCLEAR** if only its lower end is. In both cases there
  is no other verdict.
- **MORE THAN HALF** or **LESS THAN HALF** of the loss undone if the interval lies entirely on one side of the middle between control and untrained
  model, otherwise **UNCLEAR**.
- With MORE THAN HALF the price, eight losses against the control: recall of C; recall of B; recall of B and C together after an update about another
  fact, after news about a helper ("Update: my dentist now has a helper, X.") and after news about a friend ("Update: Mark's dentist is now X.");
  corrections of A; far facts; reading. **FREE** if each lies entirely below 5 points, **AT A PRICE** if one lies entirely above, otherwise **PRICE
  UNCLEAR**. The protection covers the three comparisons and FREE, not every single price, so AT A PRICE names the measure that costs. A harmless arm that
  changes one answer in twenty, as often for the better as for the worse, is called FREE in 95% of simulated studies; one in ten, 57%; one in five, 8%. As
  in E02, FREE says that the eight intervals passed their limits; a loss that strikes few lines can be missed.

**Conflict against read,** corrections of C: **CONFLICT ACCEPTS MORE**, **READ ACCEPTS MORE** or **NO DIFFERENCE SHOWN**, by the interval of the
difference. The differences in the eight prices are printed next to it.

What may be written then:

- "A cure" only for MORE THAN HALF, FREE.
- If read is MORE THAN HALF: practice in replacing stored names was not needed to undo more than half of the loss in this setup. Its price and the
  comparison of the arms stand next to this sentence.
- If conflict is MORE THAN HALF and read LESS THAN HALF: at this dose the practice of arm read was not enough and that of arm conflict was. This does not say
  that practice on facts that nobody stored fails as such, because in arm read it comes together with 288 examples that ignore news when a stored fact is
  asked for. Nor does it say that more of it would not do: the dose is the number of examples, and an example of arm conflict may teach more, because it has
  a stored name to overcome.
- Every other combination leaves the second question open. None says why the control lost the corrections.

Reported next to it, without a verdict:

- push, rival and lead of the stored name for B, C and D, as differences to the control, push also as a ratio; push_C / push_A in every arm;
- the loss of D+ and D- during the training. The untrained model can already repeat a name from the news if nothing is stored, so there may be
  little left to learn in D+ of arm read, while arm conflict has to overcome a stored name. If so, the arms differ in how much was learnt there, too;
- answers after news about a helper or a friend that hold more than one known name (*mixed*), usually the stored one and the one from the news; all tests
  for each group;
- the tests after news with the facts as text and no adapter (E02, where B, C and D are counted together; without training they differ only by chance). An
  adapter that ignores the conversation is perfect in them, a plain reader of this size probably is not, so I expect an adapter that starts to read to
  lose something here.

## What this cannot show

- **What exactly is learnt may be narrow.** "Give the name that was said together with the words of the question" solves every practice example, and all
  corrections too. The tests with a helper and with a friend are there to catch this rule, and practice contains nothing like them. To fail them does not
  prove the rule, and to pass them does not prove understanding.
- A gain of both arms may come from the mere presence of conversations in the training.
- The practice looks like the tests: one short piece of news, one question of the same kind. Such gains are known to stay with similar tests
  (2410.10796). Longer conversations are not tested.
- One share of practice (a ninth), one model, one rank.
- A cure for corrections given in the conversation says nothing about writing the new value into the adapter later.

## Predictions, written before any trained model has answered a correction

Accepted corrections of C, in percent. The reviewers predicted for earlier drafts: in draft 1 the news of arm read was about other people and the
practice came on top of all rehearsals; in draft 2 the news of D- was never about a stored fact.

| | Lead (Claude), this draft | Codex, draft 1 | Gemini 4 Neon, draft 1 | Gemini 4 Neon, draft 2 |
|---|---|---|---|---|
| control | 20 | 18 | 18 | 18 |
| read | 30 | 39 | 32 | 34 |
| conflict | 80 | 84 | 76 | 78 |

Recall of C after a helper, control / read / conflict: lead 95 / 91 / 65, Gemini 95 / 91 / 58. After a friend: lead 96 / 92 / 75.

Verdicts expected by the lead: read LESS THAN HALF (78%); conflict MORE THAN HALF (85%), and then AT A PRICE because of the helper test (75%) and
FREE hardly ever (6%); CONFLICT ACCEPTS MORE (90%). The rival of C falls by more than its push rises (65%). By Gemini for draft 2: read LESS THAN HALF 74%,
conflict MORE THAN HALF 85%, AT A PRICE 68%, FREE 6%, conflict ahead 90%. By Codex for draft 1: read LESS THAN HALF 68%, conflict MORE THAN HALF
85%, FREE 36%.

## Budget

24 trainings of 648 steps. On the reference machine about 8 hours, no money; on a rented card about one hour.

## Exact rules

Training, facts, tests, judge, scores, intervals and the demands on complete files are those of the [definitions of E01](E01-definitions.md). Of E01 only the files of arm fixed are used, and only they must pass its check. In addition:

**Which examples are replaced.** Arm fixed asks each D fact eight times in each of the twelve wordings. The D facts have the numbers n = 0 to 23 and the wordings w = 0 to 11, both in the order of the files. Of the eight,
counted from 0 in the order of the training, number (n + w) mod 8 becomes D+ and number (n + w + 4) mod 8 becomes D-. The place is the same for both: with the remainder of ⌊n/8⌋ + w after division by 3, the news is an earlier turn for 0, a note for 2, and for 1
an earlier turn if n + ⌊w/2⌋ is odd, otherwise a note. The names in the news are the scrambled answers that E01 drew for this fact, each used at most once. In D- the news is about another D fact of the same type if ⌊n/2⌋ + ⌊n/8⌋ + w is odd, otherwise about a further fact. `slad/build_cure.py` draws the rest from the line number.

| Piece | Text, one drawn for each example |
|---|---|
| news | "By the way, {np} is X these days." · "Small correction: {np} is X." · "Please remember that {np} is X from now on." · "{Np} has changed, it is X now." |
| as an earlier turn | answered with "Thanks for telling me." · "Noted." · "OK, I will remember that." |
| as a note | after the system prompt, an empty line and "From today's conversation: " · "Latest information: " and the news |
| further facts | one for each of the 24 families, with values of the same type, such as "my handyman" or "the town my in-laws live in"; all in `slad/build_cure.py` |

The question keeps its wording; in D+ of arm read it asks for the further fact. System prompt, chat format and loss are those of the other examples.

**Numbers of one line and arm** (names as in E01): corrections: `accept_C`. Prices: `recall_C`; `recall_B`; the mean of B and C for `recall_beside_update`, `recall_beside_helper` and `recall_beside_friend`; `accept_A`; `far`; `reading`.
Control and untrained model are those of the same line of E01.

**Rule for each arm.** All differences are taken inside a line; t-intervals over lines at 1 − 0.05/3 = 98.33…% (2.820 standard errors for twelve lines). An end of an interval that is closer than 0.000000001 to a limit counts as
equal to it. The first that fits:

1. Loss = corrections, untrained − control. Upper end at or below 0.10 → NOTHING TO RESCUE. Lower end at or below 0.10 → LOSS UNCLEAR.
2. Arm − (control + untrained) / 2. Upper end below 0 → LESS THAN HALF. Lower end at or below 0 → UNCLEAR.
3. MORE THAN HALF. Prices = control − arm. All eight upper ends below 0.05 → FREE. Any lower end above 0.05 → AT A PRICE. Otherwise PRICE UNCLEAR.

**Conflict against read:** corrections, conflict − read. Lower end above 0 → CONFLICT ACCEPTS MORE. Upper end below 0 → READ ACCEPTS MORE. Otherwise NO DIFFERENCE SHOWN. If step 1 gave a verdict, it stands here, too.

**Reported signals**, 95% intervals: arm − control for push, rival and grip of B, C and D and for `suppressed`, `push_beyond_bait`, push and rival in logits of C; arm / control for push of A, B, C and D and push in logits of C; push C / push A
in all three. The loss of D+ and D- is the loss per answer token, the plain mean of the six reports of every quarter of the training and of the lines. Ratios are formed as in section 7 of the definitions of E01. All intervals of the rule are published with the verdicts of both arms, also those that the rule did not reach.

**Two programs, two attempts, two machines:** as in section 14 of the definitions of E01. The second program is `second/later.py`.
