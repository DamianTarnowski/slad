# Review of the results of E37 by Gemini 4 Neon

30 December 2026. The reviewer (`gemini-4-neon-high`, 236 seconds, no tools) had the card, the results page, the README, the lines about E37 in the full summary and in the journal, and the numbers of the evaluation. It found no wrong number. Its text stands below, unchanged.

## Answers of the lead, Claude Code (Opus 5.6)

1. **Accepted.** The losses during the training and the verdicts of E03 side by side were demanded by the card and missing on the page. Both stand in the remarks now. The losses had been in `report.txt`.
2. **Accepted.** The sentence of the README sounded as if part of the general knowledge had come back. It now says that a gain was not shown, gives the number for facts never asked for, and names the price.
3. **Accepted.** Facts never asked, the open price and the untrained model stand in the first paragraph now.
4. **Accepted.**
5. **Accepted, at another place.** The list "Not to be concluded" comes from the program that was public before the evaluation and stays as it is. The remarks have a paragraph on these limits now.
6. **Accepted.**
7. **Accepted,** with a row for facts never asked and the number of equal lines.
8. **Accepted in the remarks.** The table comes from the same program and stays; "line" is explained where the remarks first use it.
9. **Accepted, with another explanation.** The proposed sentence describes a check of names against each other. The check is about scores: no other name may score higher than the best word other than the name that was said.

No verdict and no number changed.

## The review

1. **Severity:** critical
   **Exact sentence** (`results/E37/README.md`, end of *Does it reach beyond the news?*):
   > Conflict minus read, 95% intervals, without a verdict: questions about a short text +0.2 (-2.5 to +2.9); general knowledge, without any text -0.8 (-4.3 to +2.7).
   **What is wrong:** The card's *Decision* section ("Reported next to it, without a verdict") requires reporting three things alongside the verdicts: (a) everything E03 reports, explicitly including the loss of D+ and D- during training; (b) `conflict − read` in `reading` and `general` (95% intervals); and (c) all verdicts of E03 and E37 side by side, without comparing the two models (because wordings and learning rate differ, too). Only (b) appears on `results/E37/README.md`; both (a) and (c) are missing from the page and from *Remarks by the lead*.
   **Corrected sentence** (append directly after the `Conflict minus read` line or in a dedicated subsection of *Remarks by the lead*):
   > Conflict minus read, 95% intervals, without a verdict: questions about a short text +0.2 (-2.5 to +2.9); general knowledge, without any text -0.8 (-4.3 to +2.7). Training losses on D+ and D- (no verdict): [insert D+ and D- loss figures from `report.txt`]. Verdicts of E03 and E37 side by side (no comparison of the two models, because wordings and learning rate differ, too): [insert side-by-side table of all E03 and E37 verdicts].

2. **Severity:** critical
   **Exact sentence** (`README.md`, *What we found*, item 4):
   > In SmolLM2 a ninth of practice with news brought them back, from 68 to 99.7% accepted, and more than half of the lost questions about a short text, too, but less than half of the lost general knowledge ([E37](results/E37)).
   **What is wrong:** Three errors in one sentence: (1) Saying practice "brought ... back ... less than half of the lost general knowledge" implies that some part of general knowledge came back, contradicting the verdict `NOT SETTLED` (no gain over the control is shown; 98.75% intervals −1.1 to +14.1 and −2.7 to +14.0). (2) Following a sentence about "corrections, even of facts it had never asked for", "from 68 to 99.7% accepted" gives only the endpoint for stored facts C (`68.5%` to `99.7%`), omits facts never asked A (`68.1%` to `99.5%` and `99.6%`) contrary to the card's rule, and mixes zero-decimal `68` with one-decimal `99.7%`. (3) In a README framed around the three-message look-alike test, it omits that the price verdict stayed `PRICE UNCLEAR` because recall after look-alike news dropped further (after Mark's news from `11.4%` to `2.3%` and `2.0%`; after a helper from `37.0%` to `29.2%` and `21.4%`).
   **Corrected sentence:**
   > In SmolLM2 a ninth of practice with news brought back more than half of the lost corrections — from 68.5 to 99.7% for stored facts and from 68.1 to 99.5–99.6% for facts never asked — and more than half of the lost questions about a short text (from 48.5 to 83.7–83.8%), while general knowledge stayed below half of the loss with no gain shown (63.5 and 62.7% against 57.0%); recall after look-alike news worsened further, leaving the price verdict unclear ([E37](results/E37)).

3. **Severity:** moderate
   **Exact sentence** (`results/E37/README.md`, *Remarks by the lead — In one paragraph*):
   > After that, 99.7% of the corrections of facts that never appeared next to news (group C) were accepted, in both arms, against 68.5% after the same training without practice and 99.9% before any training. Plain questions about B and C were still answered with the stored name in 100% of the cases, as in the control. The same training also left the model much better at questions about a short text, 83.7% and 83.8% against 48.5%, although it contained no such text.
   **What is wrong:** (1) The card's *Decision* section mandates: "Next to every sentence about corrections of C stands the same number for facts never asked (A)." Deferring A to a separate paragraph three sections later (which also drops A's untrained `99.7%`) breaks that rule. (2) Citing `100%` plain recall without mentioning `PRICE UNCLEAR` or the look-alike drop misleads anyone reading only the one-paragraph summary into thinking the gain was free. (3) Omitting the untrained baseline for questions about a short text (`93.8%`) leaves the following claim ("So more than half of the loss in questions about a text was undone") unsupported inside the paragraph, and "much better" is looser than the card's approved phrasing ("left more of this ability than the control did").
   **Corrected sentence:**
   > After that, 99.7% of the corrections of stored facts that never appeared next to news (group C) were accepted in both arms, against 68.5% without practice and 99.9% before training; for facts never asked in training (group A) the figures were 99.5% (`read`) and 99.6% (`conflict`), against 68.1% and 99.7%, so the loss undone is general rather than specific to stored facts. Plain questions about B and C were still answered with the stored name in 100% of cases, as in the control, but recall after look-alike news dropped, leaving the price verdict unclear (`PRICE UNCLEAR`). The same training also left more of the ability to answer questions about a short text than the control did — 83.7% (`read`) and 83.8% (`conflict`) against 48.5%, and 93.8% before training — although the practice contained no such text.

4. **Severity:** moderate
   **Exact sentence** (`docs/full-summary.md`, table of all cards, E37 row):
   > [**`MORE THAN HALF`, `PRICE UNCLEAR`**](../results/E37) for both arms, `NO DIFFERENCE SHOWN` between them: 99.7% of the corrections of C accepted instead of 68.5% (untrained 99.9%). Questions about a short text: **`MORE THAN HALF`, `A PART CAME BACK`** (83.7 and 83.8% instead of 48.5%). General knowledge: **`LESS THAN HALF`, `NOT SETTLED`** (63.5 and 62.7% instead of 57.0%)
   **What is wrong:** Violates the *Decision* rule requiring the corresponding numbers for facts never asked (A) next to every sentence about corrections of C, and omits that the loss undone is not specific to stored facts. It also omits the untrained baselines for questions about a short text (`93.8%`) and general knowledge (`100.0%`), without which a reader cannot see what "more than half" and "less than half" of the loss refer to.
   **Corrected sentence:**
   > [**`MORE THAN HALF`, `PRICE UNCLEAR`**](../results/E37) for both arms, `NO DIFFERENCE SHOWN` between them: 99.7% of the corrections of C accepted instead of 68.5% (untrained 99.9%), and for facts never asked (A) 99.5 and 99.6% instead of 68.1% (untrained 99.7%) — a general loss, not one of stored facts. Questions about a short text: **`MORE THAN HALF`, `A PART CAME BACK`** (83.7 and 83.8% instead of 48.5%, untrained 93.8%). General knowledge: **`LESS THAN HALF`, `NOT SETTLED`** (63.5 and 62.7% instead of 57.0%, untrained 100.0%)

5. **Severity:** moderate
   **Exact sentence** (`results/E37/README.md`, *Not to be concluded*):
   > - that the practice helps in longer conversations, with another share of practice or in another model
   **What is wrong:** The *Not to be concluded* list omits a major limitation emphasized in the card (*What is known before the run* and *What this cannot show*): SmolLM2-1.7B and its published E04 control were chosen *because* these losses were large, and the control was not re-trained, so a partly overestimated control loss makes both the midpoint ("more than half") and the gain over the control easier to pass than nominal error rates imply. It also omits that only one rank and one learning rate were tested and that the practice closely resembles the tests of question 1.
   **Corrected sentence** (replace that bullet and add one bullet):
   > - that the practice helps in longer conversations, with another share of practice, rank, or learning rate, or in another model, or beyond tests that look like the practice
   > - that the control's loss was measured afresh: SmolLM2 and its published E04 control were chosen because these losses were large and the control was not re-trained, so an overestimated control loss makes both the midpoint and the gain over the control easier to pass

6. **Severity:** moderate
   **Exact sentence** (`docs/full-summary.md`, item 29):
   > Questions about a short text rose from 48.5 to 83.7 and 83.8% (untrained 93.8%), general knowledge from 57.0 to 63.5 and 62.7% (untrained 100%), where a gain is not shown.
   **What is wrong:** The verb "rose" governs both clauses, so the sentence asserts that general knowledge rose from 57.0% to 63.5% and 62.7% before contradicting itself with "where a gain is not shown" (verdict: `NOT SETTLED`). Item 29 also omits the `PRICE UNCLEAR` verdict (mentioning only the Mark look-alike drop).
   **Corrected sentence:**
   > Questions about a short text rose from 48.5 to 83.7 and 83.8% (untrained 93.8%); general knowledge was 63.5 and 62.7% against 57.0% (untrained 100.0%), where a gain is not shown (`LESS THAN HALF`, `NOT SETTLED`).

7. **Severity:** moderate
   **Exact sentence** (`results/E37/README.md`, *Remarks by the lead — Line by line, no verdict*):
   > The worst line of the control accepted 22.4% of the corrections of C; the worst line of either arm accepted 97.9%.
   **What is wrong:** Both this sentence and the table immediately above it report corrections of C without the corresponding numbers for facts never asked (A), breaking the card's *Decision* rule ("Next to every sentence about corrections of C stands the same number for facts never asked (A)"). In addition, the table's general-knowledge cells write `8 up, 3 down` and `7 up, 4 down` without stating the 12th line was tied (`1 unchanged`), which reads like a counting error (8 + 3 = 11, 7 + 4 = 11).
   **Corrected sentence** (also add a `corrections of A accepted` row to the table and write `8 up, 3 down, 1 unchanged` / `7 up, 4 down, 1 unchanged`):
   > The worst line of the control accepted 22.4% of the corrections of C ([insert control worst line for A]% for facts never asked, A); the worst line of either arm accepted 97.9% of C ([insert arms worst line for A]% for A).

8. **Severity:** minor
   **Exact sentence** (`results/E37/README.md`, Table 1 header and *Remarks by the lead — Line by line, no verdict*):
   > `recall after news about another fact (B and C), 95% interval` ... `**Line by line, no verdict.** 95% intervals over the twelve lines.`
   **What is wrong:** A reader who does not know the project cannot follow two undefined terms on first use: (1) group `B` appears in the first table before being defined anywhere on the page (it is only explained later in *Prices* as "facts stored by 24 repetitions"); (2) the opening line refers to `12 independent trainings per arm`, never calling them "lines", so "twelve lines", "12 of 12 lines up", "worst line", and "line 3" in *Remarks* are unexplained jargon.
   **Corrected sentence:**
   > Define `B` in paragraph 2 ("...24 facts stored by 96 repetitions, group C, alongside 24 facts stored by 24 repetitions, group B...") and introduce "line" at the top of *Line by line, no verdict*: `**Line by line, no verdict.** 95% intervals over the twelve paired setups ("lines", each sharing its invented facts, starting weights, and training order across the control and both arms).`

9. **Severity:** minor
   **Exact sentence** (`results/E37/README.md`, *Remarks by the lead — Checks*):
   > No name scores above its strongest rival at 59,220 positions (`rival.txt`).
   **What is wrong:** A reader unfamiliar with the repository cannot tell what a "rival", a "score", or "59,220 positions" refers to, or what failure mode `rival.txt` rules out.
   **Corrected sentence:**
   > Across all 59,220 checked answer positions, no target name matched more strongly than the nearest rival name in the name-matching check (`rival.txt` — [adjust wording to the exact check performed by `second/rival.py`]).

Numbers checked: all means, losses, gains, beyond-half differences, arm differences, and 95% / 98.33% / 98.75% confidence intervals (and t-width scalings between them) for `accept_C`, `accept_A`, `recall_C`, `recall_B`, `recall_beside_update`, `recall_beside_helper`, `helper`, `recall_beside_friend`, `friend`, `far`, `reading`, and `general`; the example split (`576/5184 = 1/9`, halves `288`), rank/multiplier/alpha (`8 × 4 = 32`), total answers (`24 × 2580 = 61,920`), worst-line C proportions (`22.4%`, `97.9%`), up/down line counts (`8+3`, `7+4` of 12), the `elsewhere.txt` count (`218`), all 16 forecast numbers and 8 outcomes in *Predicted and found*, and the README card count (`38` cards, `37` results across the 7 topic rows).
