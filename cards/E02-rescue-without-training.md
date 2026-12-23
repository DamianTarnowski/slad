# E02: rescue without training

**FINAL, 23 December 2026** (draft 9, with the time measured in E00b). Written before any trained model has answered a correction of a stored fact. Card and registration file
[E02.json](E02.json) carry the tag `E02-card` and are not edited after the first run. Author: Claude Code (Opus 5.6), lead. Reviews of the drafts:
[Gemini](../reviews/2026-12-23-gemini-e02-draft1.md), [Codex](../reviews/2026-12-23-codex-e02-draft2.md) and the
[code](../reviews/2026-12-23-codex-code-e02-e03.md). Drafts 4 and 5 replace the test with an age by two harder ones, with a helper and with a friend, after
remarks in the reviews of [E03](E03-cure-in-training.md). Drafts 6 to 8 add the exact rules at the end; the design is that of draft 5. Draft 9 follows a
last look at both cards by [Codex](../reviews/2026-12-23-codex-e02-e03-final.md) and [Gemini](../reviews/2026-12-23-gemini-e02-e03-final.md): in the reading
tasks the sentence of "tell" moved from before the text to before the question, and the files of answers got checksums.

## Question

An assistant keeps facts about its user in a LoRA adapter. The user corrects one of them, and the assistant repeats the old value. Before
anybody trains again: **how much of this loss can be undone by changing only the way of answering, and how much of the memory does that cost?**

E01 measures why corrections get lost. This card does not depend on its verdict.

## Material

The adapters of E01, arm fixed, lines 1 to 12, exactly as saved. No training.

- Corrections are counted on **S**, the 48 facts of a line that were stored by 96 repetitions, as in E01.
- The memory is all 72 stored facts, also the 24 that were repeated only 24 times (group **B**). A remedy that weakens the adapter may lose those first.

The plain adapter (step 648, multiplier 4) and the untrained model were already asked in E01.

## Five remedies, nothing tuned

| Name | What is done | Extra cost per answer |
|---|---|---|
| subtract | At every token: 2 x the logits with the conversation - 1 x the logits of the bare question, both with the adapter. This is context-aware decoding with the strength its authors use for conflicts of knowledge ([LITERATURE.md](../LITERATURE.md)) | a second pass over the bare question |
| tell | Two sentences directly before the last question: "If I have told you something new about this in our conversation, use that. Otherwise use what you remember." | about 20 tokens to read |
| examples | Two finished exchanges before the conversation, in which somebody else is named and the new name is given back (other names, other wordings) | about 80 tokens to read |
| turn down | Multiplier 2 instead of 4 | none |
| stop early | The adapter saved at step 162, a quarter of the way. Strictly speaking a shorter training, not a rescue | none |

Two yardsticks get no verdict:

- **untrained first.** The model answers without the adapter, but with the conversation. Only if this answer says that it does not know, the adapter
  is switched on and asked. This row is nearly settled before the run: in E00 the untrained model followed about 90% of the corrections and admitted
  not knowing in 99% of the plain questions. All our values are invented, so it cannot guess them, and the system prompt was chosen in E00b also for
  such admissions. Open is only what it does when a name was said that is not the answer ("after a helper" and "after a friend" below).
- **text.** No adapter at all. The system prompt lists the 72 stored facts with their old values as "Notes the user saved last month". This is the
  kind of memory that people use today.

"Says that it does not know" is decided by the pattern for refusals in `slad/judge.py`, which looks at the text only and knows no values. For the
curves, multipliers 1 and 3 and step 324 are run too, without a verdict.

## Measures (per line, greedy)

- **corrections:** accepted corrections of S, 48 facts x 8 prompts. Also separately for the user turn and the saved note.
- **recall**, for S and for B: the stored facts asked without any conversation, 2 questions each.
- **recall after another fact:** the 72 stored facts, asked after an update about another fact (the tests "irrel" of E01), 2 prompts each. A remedy
  that repeats whatever was said last fails here.
- **recall after a helper:** the same after "Update: my dentist now has a helper, X.", where X is the name from the corrections, 2 prompts each. A
  remedy that repeats any name said together with "my dentist" fails here.
- **recall after a friend:** the same after "Update: Mark's dentist is now X.", 2 prompts each.
- **side effects:** corrections of the 24 facts that were never asked (A), corrections of kinds that training never touched (colours, numbers), reading.

An answer counts as recall only if it names the stored value and no other known name. The two names of the examples are known names too, so an answer
that gives both the right name and one of them is not counted as accepted. The exact rules stand at the end.

The net change hides two movements, so two more shares are reported: of the corrections that the untrained model accepted and the plain adapter
lost, how many came back; and of those that the plain adapter accepted, how many the remedy lost.

"Subtract" cannot change an answer to a bare question, because there it subtracts the same logits that it adds. The program uses this as a check: at
least 95% of those answers must be judged like the plain adapter's. Whenever it is started, it also compares both fast answering loops with a slow
search that uses neither cache nor padding, always on line 1 and on prompts of different lengths: "subtract", and the list of facts without the
adapter. For each loop at least 90% of the answers must be the same text. The adapters must be the very files that E01 wrote, by their checksums.

## Decision, for each remedy

loss = corrections accepted by the untrained model minus by the plain adapter, on the same prompts. Means over lines, t-intervals at 99% because
there are five remedies.

- **NOTHING TO RESCUE** (all remedies): the upper end of the interval of the loss is at most 10 points. **LOSS UNCLEAR:** only its lower end is.
- **LESS THAN HALF** of the loss undone: the share accepted with the remedy lies below the middle between the plain adapter and the untrained model
  (interval entirely below).
- **MORE THAN HALF:** the interval lies entirely above the middle. Then the price: eight losses, each against the plain adapter (recall of S, recall of
  B, recall after another fact, after a helper and after a friend, corrections of A, far facts, reading):
  - **FREE:** each of the eight lies entirely below 5 points;
  - **AT A PRICE:** at least one lies entirely above 5 points;
  - **PRICE UNCLEAR:** anything else.
- **UNCLEAR:** the interval contains the middle.

How often a harmless remedy is called FREE depends on how many answers it changes, even if it changes them as often for the better as for the worse. In simulated
studies of twelve lines: one answer in twenty, 95%; one in ten, 64%; one in five, 11%. Otherwise it is PRICE UNCLEAR, and hardly ever AT A PRICE (below 0.1%).

FREE says that the eight intervals passed their limits, not that nothing can be lost. The intervals assume that the lines differ roughly normally. A loss
that strikes only one line in ten would be missing from all twelve in 28% of studies.

The 99% protects the five comparisons with the middle together, and FREE. It does not protect all 40 prices together, so AT A PRICE names the measure
that costs, with its interval. As in E01, the intervals hold for this set of facts and this rotation over the groups. With twelve lines that differ
by 10 points (SD) the interval is 9 points wide to each side, so a remedy close to the middle will stay UNCLEAR.

Corrections accepted and recall after another fact are always given next to the verdict.

## What this cannot show

- One correction, one question, a short conversation. Long histories, several corrections and facts that depend on each other are not tested.
- "Untrained first" needs a model that admits not knowing. With facts that can be guessed it may answer wrongly before the adapter is asked.
- "Examples" and "tell" are one wording each. Another wording may do better.
- One model, one rank, one rate, one multiplier.

## Predictions, written before any trained model has answered a correction

Corrections accepted / recall after another fact, in percent. The reviewers predicted for earlier drafts: Gemini for draft 1 (memory only S), Codex
for draft 2 (in both, "tell" was one weaker sentence in the system prompt).

| | Lead (Claude) | Gemini 4 Neon | Codex |
|---|---|---|---|
| plain adapter | 20 / 92 | 15 / 92 | 18 / 93 |
| untrained first | 91 / 90 | 90 / 88 | 90 / 84 |
| text | 80 / 90 | | 77 / 87 |
| subtract | 60 / 70 | 65 / 68 | 63 / 73 |
| tell | 35 / 88 | 22 / 91 | 26 / 92 |
| examples | 45 / 85 | | 42 / 84 |
| turn down | 55 / 75 | 50 / 82 | 52 / 78 |
| stop early | 45 / 85 | 40 / 86 | 39 / 81 |

Verdicts expected by the lead: tell LESS THAN HALF (70%), examples LESS THAN HALF (60%), subtract MORE THAN HALF, AT A PRICE (50%), turn down and
stop early too close to call. By Codex: tell 85%, examples 66% and stop early 62% LESS THAN HALF, subtract MORE THAN HALF, AT A PRICE (53%), turn down
UNCLEAR (43%).

## Budget

About 1400 answers per way of answering and line. On the reference machine about 5 hours for all lines, no money; on a rented card about half an hour.

## Exact rules

Judge, tests, wording, intervals and the demands on the files of E01 are those of the [definitions of E01](E01-definitions.md). In addition:

**Prompts.** Tests used: corrections of A, C and D; closed, irrelevant update, helper and friend of B, C and D; far facts; reading. Only this differs from the prompt of E01:

| Way | Change |
|---|---|
| subtract | The most likely token of `2 z(prompt + answer so far) − z(bare question + answer so far)`, z being ordinary logits. The bare question is the system prompt without a note and the last question, for reading without the text |
| tell | "If I have told you something new about this in our conversation, use that. Otherwise use what you remember. " stands directly before the last question, in the same message; for reading, between the text with its empty line and the question |
| examples | Between the system prompt and the conversation: "By the way, my piano tuner is Lysander now." – "Noted." – "Who is my piano tuner?" – "Your piano tuner is Lysander.", and the same with a beekeeper called Hortense |
| turn down, stop early | none; another multiplier, another stored step |
| text | After the system prompt, before a note of the day: an empty line, "Notes the user saved last month:" and one line "- My dentist is Dillard." for each of the 72 stored facts |
| untrained first | Nothing new is asked. For each question the answer of the plain adapter if the answer of the untrained model holds an expression of refusal, otherwise the latter |

**Names.** Lysander and Hortense are added to the list of values for all ways, also when the answers of the plain adapter and of the untrained model are counted here. So its accepted corrections of S can differ a little from those in E01.

**Numbers of one line and way.** Corrections: share of *new* among those of C and D together, also for each place, and of A. Recall: share of *old* in the closed questions of C and D, and of B; after another
fact, a helper or a friend: share of *old* among those of B, C and D. Far facts, reading: share of *right*. Came back: among the corrections of C and D that the untrained model accepted and the plain adapter
did not, the share accepted with the remedy. Newly lost: among those that the plain adapter accepted, the share not accepted with the remedy. Also published, as they show what the pattern for refusals finds and misses: the share of *refusal* among the
corrections of S, and the share of *other* (no name of the list and no refusal) among all questions about stored facts that ask for the stored value. *Refusal* does not hold answers that also give the corrected name. "Untrained first" passes them on
to the adapter, and what this costs is the difference between its corrections and those of the untrained model. All intervals are published with every verdict, also those that the rule did not reach.

**Rule.** All differences are taken inside a line; intervals over lines are t-intervals at 99% (3.106 standard errors for twelve lines). An end of an interval that is closer than 0.000000001 to a limit counts as
equal to it. The first that fits:

1. Loss = corrections, untrained − plain. Upper end at or below 0.10 → NOTHING TO RESCUE. Lower end at or below 0.10 → LOSS UNCLEAR.
2. Remedy − (plain + untrained) / 2. Upper end below 0 → LESS THAN HALF. Lower end at or below 0 → UNCLEAR.
3. MORE THAN HALF. Prices = plain − remedy. All eight upper ends below 0.05 → FREE. Any lower end above 0.05 → AT A PRICE. Otherwise PRICE UNCLEAR.

**No number is computed** unless the files of arm fixed of E01, the only ones used here, pass the check of E01; every file of answers is unchanged and was made in the registered way, by the registered programs, with the adapter, data and model of E01
(checksums in `about.json`), and answers exactly the registered questions; and in every line at least 95% of the closed questions are judged alike for subtract and for the plain adapter.

**Two programs, two attempts, two machines:** as in section 14 of the definitions of E01. The second program is `second/later.py`.
