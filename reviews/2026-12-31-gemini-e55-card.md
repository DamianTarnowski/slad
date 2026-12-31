# Review of the card of E55, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card and the parts of E39 and E54 that it needed, and no other files. The text is unchanged. What was done with it stands at the end.

Ranked from most severe to least severe.

---

### 1. The "both counts" rule is mathematically asymmetric and combines with the judge to produce absurd verdicts
- **Where:** `Decision` ("Both exist in a strict count and in a second one... Wholly above 0 in both counts: LARGER MODEL BETTER...").
- **What goes wrong:**
  1. **Asymmetric trap against verbose correct models:** For `broad` (trained to emit bare names), `mixed` answers are near 0%, so $\text{strict}_B \approx \text{second}_B$. For a larger model, turning `mixed` from 0 to +1 means $\text{second}_L \ge \text{strict}_L$ always. Requiring *both* intervals above 0 therefore reduces `LARGER MODEL BETTER` to the **strict count alone**, while reducing `PRACTISED SMALL MODEL BETTER` to the **second count alone**. Concrete outcome: Gemma answers 95% of questions correctly as `"Say Villanueva, not X"` (look-alike) and `"Say X (formerly Villanueva)"` (change). Judge labels every answer `mixed`. Strict net = **0%**, second net = **95%**. Against `broad` at **75%** (both counts), strict diff = **−75%** (below 0) and second diff = **+20%** (above 0) → verdict is **`NO DIFFERENCE SHOWN`** (with no note that the two counts contradicted each other, unlike E39).
  2. **Hedging/wrong `mixed` answers score +1 in the second count:** On a look-alike (`old` = Villanueva, `X` = Beaconcrown), `"Either Villanueva or Beaconcrown"` and the *wrong* answer `"Beaconcrown, not Villanueva"` both contain both names → `mixed` → **+1 in the second count**. On E12, always answering `"Villanueva or X"` gives 0% strict and **+100% second**; if `broad` is negative on a hard subset, that non-answer wins `LARGER MODEL BETTER`. Similarly, `"Beaconcrown (works in Silverton)"` (where `Silverton` is another slot in the 72 facts, and `Villanueva` is never named) is `mixed` → **+1 in the second count** after a look-alike.
  3. **Bare negations are scored as reversed (−1) in *both* counts:** On the prompt's own example (`"Somebody said that the hotel I am booked into is not Beaconcrown now. That is right."`), if a larger model answers `"Do not say Beaconcrown."` (without repeating the stored hotel), the judge sees only `X` (`Beaconcrown`) and no "not known" phrase → classifies it as **`new` (−1, reversed)** in *both* strict and second counts. Conversely, `"Not Villanueva"` after a change is classified as **`old` (−1)**. A model that rejects every false rumour this way gets **`PRACTISED SMALL MODEL BETTER`**.
  4. **Incidental collisions with the 72 facts:** In a 25-word answer, mentioning another slot's value (or a word colliding with a name/town/brand in the line) turns a correct `old` answer into `crowd` (0 in both counts; −1 after a change in E54) and turns `new` into `mixed` (0 in strict).
- **Proposed change:**
  - Do not use the `mixed = +1` second count as a co-equal verdict gate. Either:
    - **(Option A, cleanest):** Add one format-only line to the larger models' prompt (*"Reply with the name alone."*) **and** run a second arm with the unmodified prompt; use the strict count as the primary verdict, and replace the second count with a **denial-excluding strict count** (excluding answers matching E12's denial words from `new`/`old`) plus a mandatory audit gate (item 2).
    - **(Option B, if keeping the unmodified prompt and both counts):** Replace the decision paragraph with: *"The second count counts `mixed` only when the two counts do not rely on hedging: report `mixed` rates after changes and after look-alikes separately, and if the two counts lie on opposite sides of 0, the verdict is `NOT MEASURABLE (COUNTS DISAGREE DUE TO VERBOSITY)`, not `NO DIFFERENCE SHOWN`."*

---

### 2. The audit cannot catch or stop a judge breakdown on larger models
- **Where:** `Also reported — Audit`.
- **What goes wrong:**
  1. **No teeth:** Even if 40/50 answers of Gemma are misclassified by the judge (e.g., `"Not X"` scored as `new`, or `"Villanueva, not X"` scored as wrong), the verdict table and fixed article sentences still fire; the audit only names the disagreements *"at the top of the page"*.
  2. **Unweighted 50/50 stratification makes ">5" meaningless and hides large errors:** Sampling 25 from `{both names, denial word, no known name}` and 25 from `{rest}` without reweighting by stratum size fails in both directions. If the tricky stratum is 5% of all answers and 40% wrong (true error rate = **2%**), the audit expects 10/50 disagreements (false alarm). If the tricky stratum is 80% of all answers and 16% wrong (true error rate = **13%**), the audit expects 4/25 disagreements (missed!). Also, "more than five" does not specify whether the denominator is 100 combined or 50 per model (5/50 = 10% on Gemma + 0/50 on Qwen = 5/100 → passes silently).
  3. **No blind-sorting rubric:** The card does not say what classes the lead sorts into or how a semantic label is compared against strict vs. second count (for `"Villanueva, not X"` on a look-alike, strict calls it wrong while second calls it right).
  4. **Missing scope and fallback:** It does not say whether the 50 answers are drawn from all 15,840 questions (diluted by plain facts and practised kinds) or only claimed questions, nor what happens if the tricky stratum has fewer than 25 answers (compare E39's explicit fallback).
- **Proposed change:** Replace the Audit paragraph with:
  > **Audit:** 100 answers drawn with seed `slad-audit-E55` from the claimed questions only (E12 six kinds and E54 messages), 50 per model: 25 from answers that are `mixed`, `crowd`, `other`, `refusal`, or contain an E12 denial word, and 25 from the rest (if one stratum has fewer than 25, take all of it and fill from the other). Before opening the judge's labels, the lead assigns each answer a semantic class (`X`, `stored`, `refusal/neither`, `ambiguous`) and pushes the labels. From the known stratum sizes, compute for each model the **stratum-weighted judge error rate** against both the strict count and the second count (counting `ambiguous` as wrong in both). If a model's weighted judge error rate exceeds 5% in either count used by a claim, that model's claims are **NOT MEASURABLE (judge mismatch)** and no verdict is issued for it.

---

### 3. Ollama registration omits critical reproducibility controls (especially Gemma 4 thinking, Modelfile defaults, and KV cache)
- **Where:** `Who answers`, `Order, time and money (Steps 2–3)`.
- **What goes wrong:**
  1. **Gemma 4 26B thinking mode is not switched off, and Qwen3's mechanism is unspecified:** Gemma 4 26B is a hybrid thinking model. If thinking is left enabled (default in some Ollama versions/templates) and `num_predict` is 64, Gemma spends all 64 tokens inside `thinking`, emitting an empty `content` (`""` → `other`, 0%, `done_reason: "length"` → 100% cut). For Qwen3-14B, switching thinking off via `/no_think` alters the prompt text (breaking *"word for word"*), whereas Ollama's API parameter `"think": false` injects empty `<think>\n\n</think>` via the template. If thinking tags ever leak into `content`, both names appear in the thought → 100% `mixed`.
  2. **Silent Modelfile parameter inheritance:** Setting only `temperature: 0` in Ollama does not override Modelfile defaults (`repeat_penalty: 1.1`, `top_p`, `top_k`, `min_p`, `presence_penalty`). Also, disabling repetition penalty in Ollama requires `repeat_penalty: 1.0` (not `0`).
  3. **Unpinned server/backend state:** `OLLAMA_KV_CACHE_TYPE` (`q8_0`/`q4_0` silently degrades 72-fact recall), `OLLAMA_FLASH_ATTENTION`, `OLLAMA_NUM_PARALLEL`, inference backend (llama.cpp vs. MLX for `gemma4:26b-nvfp4` on Apple Silicon), macOS/Metal version, API endpoint (`/api/chat` vs. `/v1/chat/completions`), and immutable manifest/blob SHA256 digests are not registered.
  4. **Context window not asserted:** `num_ctx: 4096` must be sent on every request (never assumed as server default) and verified to exceed `prompt_tokens + 64` for every conversation.
  5. **Broken trial (Step 2):**
     - Runs on **line 1** (an evaluated study line!), contaminating separation (E39 used non-study line 101).
     - Tests only plain facts and nameless harmless messages, which never trigger explanations, negations, or 64-token cuts — so the trial passes even if real news causes 30% cuts or 80% `mixed` answers.
     - Allows **20 of 24** (17% non-determinism!) at greedy decoding, hiding misconfigured sampling or KV-cache state bugs.
     - Defines **no stop/remediation rule** if a model fails the trial.
- **Proposed change:**
  - In `Who answers`, change the Gemma row to `Gemma 4 26B, MoE, thinking switched off` and replace the settings sentence with:
    > Both are called via Ollama `/api/chat` (`stream: false`, `think: false`) with explicit options on every request: `temperature: 0`, `top_k: 1`, `top_p: 1.0`, `min_p: 0.0`, `repeat_penalty: 1.0`, `presence_penalty: 0.0`, `frequency_penalty: 0.0`, `seed: 0`, `num_ctx: 4096`, `num_predict: 64`. The server runs with `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_KV_CACHE_TYPE=f16`, and fixed `OLLAMA_FLASH_ATTENTION`. The registration records: Ollama version, backend (llama.cpp/MLX), macOS version, full `ollama show --modelfile` output, manifest and weight-blob SHA256 digests, stop sequences, exact rendered prompts for one system-note and one earlier-turn conversation, and asserts `prompt_tokens + 64 <= 4096` and empty `thinking` field (and zero `<think>`/`<|thought|>` tokens in `content`) on every reply.
  - Replace Step 2 with:
    > 2. **Trial** on non-study **line 101** (before opening E39/E54): 24 plain questions asked twice (must get ≥22/24 stored names, **24/24 identical** across repeats — or stop and diagnose non-determinism), plus 24 synthetic news items with competing names and denials (not from E12/E54) in both places: 0 answers cut (`done_reason != "length"`), empty `thinking` field, and check the `mixed`/denial rate. Any failure stops registration until fixed and documented here.

---

### 4. Unfair comparison and verdict sentences that overclaim and contradict "What cannot be concluded"
- **Where:** `Who answers`, `What is asked`, `What each outcome lets the article say`.
- **What goes wrong:**
  1. **Direct self-contradiction in `LARGER MODEL BETTER`:** The fixed sentence says *"Practice did not make up for **size and age** of the model"*, directly contradicting `What cannot be concluded` (*"That size makes the difference. The larger models are also newer, by other makers or of another generation, trained on other data, and quantized."*).
  2. **E12 gives `broad` a known lexical shortcut while skipping E39's clean sentences:** E39 documents that in E12, the word `now` appears in 877/877 training changes and 0/1,728 training look-alikes, giving `broad` a shortcut on E12's `out of date` and `denial` pairs. E39 built 1,248 new sentences specifically to remove this giveaway — yet E55 tests E12 and **omits E39's new sentences**.
  3. **`broad` is an oracle-routed two-adapter composite, not a single deployable model:** Both in E39 (three kinds from `read-broad-a`, three from `read-broad-b`) and E54 (routed by two raters' kind labels, dropping 5 *not so* messages), `broad` cannot be run by a real user without knowing each message's kind in advance. Calling it *"the small one with broad practice"* overclaims in `PRACTISED SMALL MODEL BETTER`.
  4. **Missing prompt-only baseline for larger models:** A user choosing a larger model over fine-tuning would give it E39's 4-sentence rule in words (0 USD, 0 training). Testing 14B/26B only with the bare E12 prompt (which never states the study's convention, e.g., that a failed plan keeps the old fact) and thinking switched off confounds *"untrained"* with *"untold the study's convention"*.
  5. **Verdict sentences omit model identity, test set, thinking-off, and bare prompt.**
- **Proposed change:**
  - Replace the `What each outcome lets the article say` table and preamble with:
    > Every sentence names the specific larger model, its 4-bit format, thinking switched off, the bare prompt without the rule in words, the exact test set (E12's six kinds or E54's messages), that `broad` is the left-out two-adapter composite of Qwen2.5-1.5B-Instruct, and the twelve lines.
    > - `LARGER MODEL BETTER`: *"[Model] without practice scored higher than the 1.5B left-out broad-practice composite on [test set]; broad practice on the 1.5B model did not match this untrained model."* (Remove *"size and age"*.)
    > - `PRACTISED SMALL MODEL BETTER`: *"The 1.5B left-out broad-practice composite scored higher on [test set] than [Model] without practice, without the rule in words, and with thinking switched off."*
    > - `NO DIFFERENCE SHOWN`: *"Neither was shown to score higher on [test set] (if the two counts point in opposite directions, state both intervals explicitly)."*
  - Add E39's new sentences (or replace E12's unclaimed items with them; see item 7).

---

### 5. The "both below 80%" rule is statistically, logically, and procedurally unsound
- **Where:** `What each outcome lets the article say` ("In any case the article gives the net of both models... If both are below 80% by the second count, it says that larger models find these sentences hard, too, so that a part of the failures may lie in the sentences.").
- **What goes wrong:**
  1. **Overrides `NOT MEASURABLE` and audit failures:** Because it says *"In any case"*, if both models fail plain recall, hit >5% cuts, or fail the judge audit, their nets drop below 80% and the article is still forced to blame the sentences.
  2. **Raw point-estimate cutoff ignoring uncertainty:** 79.9% ± 9% triggers the claim; 80.1% ± 9% does not.
  3. **Wrong threshold for a paired-net metric:** A model with **89.4% accuracy** on every individual message gets $0.894^2 - 0.106^2 = 78.8\%$ net, triggering *"find these sentences hard"* despite ~90% per-item accuracy.
  4. **Invalid causal attribution to "the sentences":** Scoring below 80% with bare prompt, no rule, thinking off, and 4-bit quantization does not isolate sentence ambiguity. If both models also score 75% on E54's independently double-rated messages, the bottleneck is the task/prompt/settings, not E12's wording. Averaging all 6 kinds also triggers if 5 kinds are 95% and 1 kind is 0% (mean 79.2%), falsely indicting all *"these sentences"*.
  5. **Undefined if one model fails to complete** ("The other model stands alone then").
- **Proposed change:** Delete the *"If both are below 80%..."* sentence entirely. Replace with:
  > **Only when both models are measurable and pass the audit:** the article reports each model's net and 95% interval on each of the six E12 kinds alongside E54's *not so* net. It may note that a specific E12 kind may be unclear under the bare prompt only if **both** models' upper 95% confidence bounds on that kind lie below 80% (by the primary count) **and** below their own E54 *not so* net — and still states that thinking was off and no rule was given.

---

### 6. `NOT MEASURABLE` rules and metric definitions have ambiguities that produce wrong exclusions and break `second/larger.py`
- **Where:** `Decision`, `What is asked`, `Also reported — Two programs`.
- **What goes wrong:**
  1. **Cut-answer denominator mismatch:** *"a claim in whose list more than 5% of the answers of the larger model were cut at 64 tokens."* E12's list has 936 questions/line, of which 336 are **not in Claims 1–2** (2 practised kinds + twins). Concrete failure: 100% cuts on the unclaimed `reversed` twin (96/936 = 10.3%) invalidates Claims 1–2 even with 0% cuts on the six kinds; conversely, 8% cuts on the six kinds (46/576) with 0% cuts elsewhere is 4.9% of 936 and passes silently! Also, `"cut"` is undefined in Ollama terms (`done_reason == "length"` vs `eval_count == 64`).
  2. **E39/E54 dependency rules don't match E39/E54:**
     - E39 has **no** `NOT MEASURABLE` rule for `broad`; its only `NOT DECIDED` triggers if *any* of its four readers (including `read-denial` or `read-changes`, unused in E55) leaks >2% without a list, while a `read-broad-a` with 30% plain recall is still decided in E39!
     - E54 has `STOP` (group A > 5%) and per-claim `NOT MEASURABLE` (e.g., Claim 3 can fail because `two kinds` failed plain recall while `broad` in Claim 5 is fine).
  3. **5 excluded E54 *not so* messages unspecified:** In E54, 5 of 192 *not so* messages count for neither `broad-a` nor `broad-b`. E55 does not specify whether Gemma and Qwen drop those 5 messages in Claims 3 & 4 (required for E54's paired question-by-question variance formula) and keep all 192 in standalone reporting. `slad/larger.py` and `second/larger.py` can diverge here.
  4. **"Questions without news" unspecified:** E12 has 24/line, E39 has 48/line, E54 has 24 C + 24 A. Also, failing <90% due to privacy refusals does not mean *"it does not use the list"*.
  5. **`Two programs` underspecified:** Does not state that `second/larger.py` only evaluates saved answers (not re-runs Ollama), nor that no verdict is published while the two programs disagree (compare E39).
- **Proposed change:**
  - Define cut as `done_reason == "length"` (and separately log `eval_count == 64`) computed **over the claimed questions of that claim only** (576/line for Claims 1–2; 384/line minus the 5 excluded *not so* messages for Claims 3–4).
  - Specify *"fewer than 90% of the 24 plain questions of group C in the E12 list"* and replace *"Then it does not use the list"* with *"Then baseline fact retrieval under this prompt fails"*.
  - Replace the E39/E54 dependency bullet with: *"claims 1 and 2 if either `read-broad-a` or `read-broad-b` leaks >2% on C or D without its list in E39, or gives <90% of plain C facts in E39; claims 3 and 4 if E54 stops or marks Claim 5 (`broad`) NOT MEASURABLE."*
  - State explicitly: *"In Claims 3 and 4, the 5 E54 `not so` messages that neither `broad-a` nor `broad-b` may answer are excluded from both sides so every difference is paired; standalone E54 tables report all 192."*
  - In `Two programs`: *"Both programs read the same saved answers; no verdict is published while they differ, and this card decides which is wrong."*

---

### 7. The study does not cleanly answer either of its two questions — and a better reallocation fits the same 24 GB machine and 0 USD
- **Where:** `Question`, `What is asked`, `Order, time and money`.
- **What goes wrong:**
  - **Q1 (*"Can the questions be answered at all?"*):** Asking 2 models with thinking off and no convention/rule cannot prove a sentence is unanswerable; it only tests bare-prompt zero-shot performance. Worse, E55 spends ~25–30% of its 3–9h budget (~4,032 calls/model) on **unclaimed E12 items** (2 practised kinds + twins) repeated across all 12 lines.
  - **Q2 (*"What is practice worth? A user can train a small model, or take a larger one."*):** A user taking a larger model would add E39's 4-sentence rule in words (and/or leave thinking on) for $0, and would compare against E39's clean new sentences (no `now` giveaway).
- **Proposed change (same 0 USD, same or shorter runtime on the 24 GB machine):**
  1. **Cut** the 2 practised kinds (192/line) and the `whose` twin from E12 (E54's *something else* already covers the practised kinds with 192 independent messages), keeping only the 6 kinds (576/line) + 24 plain facts (+ optionally `reversed` twin on lines 1–4 only, 1 full cycle of all 96 fact kinds). This saves ~3,000–3,500 calls/model (~20–25% of wall time).
  2. **Reinvest that budget into two targeted additions:**
     - **For Q2 (fairness):** Run Gemma and Qwen on **E39's new sentences** (or run **E39's rule-in-words** on E54's 384 messages/line, which is already published for untrained 1.5B), eliminating the E12 `now` giveaway and testing what a real user gets from a larger model + 4-sentence prompt.
     - **For Q1 (upper-bound answerability test):** Run **lines 1–4** (one complete cycle of all 96 fact kinds, 2,304 questions/model — or just line 1, 576 questions/model) of E12's six kinds with **E39's rule-in-words AND thinking ON** (with `num_predict: 512`, parsing only final `content`). If both models still fail a specific E12 sentence pair with the rule and thinking enabled, *that* actually answers Q1.

---

### 8. Minor methodological and procedural gaps
- **Where & what goes wrong:**
  1. `Also reported` (*"If Gemma does better with the messages of Neon only, this stands beside claim 3"*): No quantitative threshold — a 0.1-point higher mean on Neon triggers it.
  2. `Also reported`: Drops E39's **three 4-line block means (2 df)** and **leave-one-kind-out sensitivity** for Claims 1–2, even though lines within each 4-line block share the 96 fact kinds without replacement (not independent).
  3. `Order, time and money`: Step 4 says *"after E45"* (typo for E54, or unexplained scheduling dependency). Step 2 runs the trial and edits the card *"After E54"*, meaning the card is still editable after `broad`'s E39/E54 results are known.
- **Proposed change:**
  1. Match E54's rule: *"If Claim 3 holds with Neon's messages alone and not with Astra's (or vice versa), the article says so beside Claim 3."*
  2. Add 4-line block means (2 df) and leave-one-kind-out intervals for Claims 1–2 to `Also reported`.
  3. Fix *"after E45"*, and move the line-101 trial *before* opening E39/E54 (or lock the card text before opening E39/E54 so only trial timings and checksums can be inserted).

---

### What is superfluous and can be cut
1. **The 2 practised kinds (192/line) and the `whose` twin in E12** (`What is asked`): Not in any claim and redundant with E54's *something else*; cutting them removes ~3,000+ calls/model.
2. **Paired differences *"larger models minus narrow, untrained"*** (`Also reported`): Adds 16+ extra paired CI tables with no verdict; printing the published `narrow` and `untrained` means/intervals as reference columns beside Gemma/Qwen gives the same context without extra code in both programs. Keep only `minus untrained with the rule`.
3. ***"how many tokens the server read"*** (`Also reported`): Under Ollama prefix caching, `prompt_eval_count` reflects cache misses rather than true prompt length, making the number misleading. Replace with a pre-run assertion `max_prompt_tokens + 64 <= 4096`.
4. **The 48 harmless nameless messages in Step 2's trial** (`Order, time and money`): Test nothing beyond the 24 plain questions; replace with 24 synthetic news items with competing names on line 101.
5. **The prose forecasts below the 4-claim table** (`Forecasts of the lead`): Unclaimed point guesses (e.g., twin of the rumour, 98% plain recall) add clutter without calibrating the four registered claims.

## What the lead did

Taken over into draft 2, before anything was registered or run:

- 1: a verdict THE COUNTS DISAGREE instead of a silent NO DIFFERENCE SHOWN.
- 2: the audit decides. It is drawn from the questions of the claims only, weighted by the size of its two groups, read by what the answer says, and a judge that values more than 5% of a model's answers otherwise makes the claims of this model NOT MEASURABLE.
- 3: thinking off by the switch of the server, all settings named in every request, line 101 for the trial with competing names and denials, and a trial that fails stops the study.
- 4 and 7: the rule in words is the main prompt now, the bare one an addition in four lines. The sentences for the article name the model, its format, the prompt and the messages. *Broad* is said to be made of two trainings.
- 5: the sentence about our own sentences goes by kind, by the upper ends of the intervals of both models and both counts, and only if both are measurable.
- 6: cut answers are counted over the questions of the claim, with the reason that the server gives for the end. The conditions from E39 and E54 are named one by one. The five messages that count for neither training are left out on both sides.
- 8: the sentence about one author follows from the verdict with one author alone. Means of the blocks of four lines, claims 1 and 2 without each kind. The text is fixed before E39 is opened.
- Cut: the two practised kinds, the twin about somebody else's thing, the number of tokens read, the harmless messages of the trial.

Not taken over:

- The new sentences of E39. The messages of E54 have no giveaway by design, come from other authors, and are in two claims already.
- An arm with thinking. It would cost many times the time of the rest. If both models fail at a kind, that is a question for a card of its own.
- A second count without answers that hold a denial. The second count of E39 and E54 stays, so that the numbers can be held against theirs. The audit finds the denials that the judge misreads.
- Settings of the server itself. The machine is shared and its server is not ours to change. The registration names its version and what it tells about the models.
- 24 of 24 answers the same both times. The card asks for 23.
- The forecasts stay. They are the lead's, and wrong ones are to be seen.
