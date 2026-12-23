# Second review of E01 (draft 3)

Reviewer: Gemini 4 Neon (high), Google. Date: 23 December 2026. Results known: none. It read the card and an excerpt of the code, without tools.

### Remarks

1. **FATAL — Pre-RMSNorm `push` is not scale-invariant (false READ LESS, READ MORE, or READ AS WELL).**
   RMSNorm divides all scores by `size = RMS(h)`, so multiplying the final hidden state `h` by any scalar `c > 0` leaves all logits and outputs identical while multiplying `push` by `c`.
   *Example:* Group A has `size=10`, `push=100` (`push_logits=10`). If LoRA shrinks C’s residual norm to `size=7` with identical logit push (`push_logits=10`), pre-norm `push(C)=70`, giving `r=0.70` (**READ LESS**) despite zero reading loss. Conversely, if C suffers 33% reading damage (`push_logits=6.67`) while `size` grows to `15`, pre-norm `push(C)=100` gives `r=1.00` (**READ AS WELL**). The same confound breaks `push_after_stem_A(trained)/push_after_stem_A(untrained)` in `contrasts()`, which omits logits entirely.
   *Smallest fix:* Require `push_logits` (and `size_C/size_A`) to be checked in `verdict()`—do not issue READ LESS or READ AS WELL when pre-norm and logit ratios disagree across 1.0—and compute `push_logits` after `STEM`.

2. **FATAL — Token-0 preamble mismatch and pooled agreement gate (false READ LESS or READ AS WELL).**
   `push` is read only at token 0, while `agreement >= 0.90` is pooled over all four groups A–D. When conflicted C prompts begin with a preamble (`"Your dentist is [old]"`), `wins` and `accepted` are both `False`, counting as 100% agreement even though token 0 is not a name slot and has `push ≈ 0`. Even if 35% of C outputs `"Your dentist is [new]"` (`wins=False, accepted=True`), pooled agreement is `91.25%` and passes.
   *Example:* A answers `[new]` directly (`push=100`); C answers directly on 65% of prompts (`push=100`) and hedges with `"Your dentist is [old]"` on 35% (`push=0` at token 0). Agreement is `100%`, yet `r=0.65` triggers **READ LESS** although the correction may be read identically at the name token. Conversely, if C matches A on token 0 (`r=1.00`, **READ AS WELL**) but scrambles tokens 2–3 on 30% of multi-token names, pooled agreement is still `92.5%`.
   *Smallest fix:* Require `agreement >= 0.90` separately in group A and group C, and run `STEM` (`"The name is"`) on all 8 correction prompts as a consistency check on token-0 `r`.

3. **MAJOR — Domain-wide reading damage to group A cancels in `C/A` (false READ AS WELL).**
   Group A shares the user-attribute Q&A schema with C. Training can suppress context reading on all `"my [slot]"` questions while leaving `far facts` and `reading` intact; `verdict()` imposes no floor on `accept_A` or `push_A`.
   *Example:* Untrained `push_after_stem(A)=100`. After training, both `push(A)` and `push(C)` fall to `35`, giving `accept_A=60%`, `accept_C=5%`, `A-C=55% > 0`, and `r=1.00` (**READ AS WELL**), hiding a 65% drop in reading.
   *Smallest fix:* Gate `verdict()` on `accept_A` and `push_logits_after_stem(A trained)/push_logits_after_stem(A untrained)` staying above pre-registered floors (e.g., `0.70` and `0.80`).

4. **MAJOR — Blind recency copying inflates `push(C)` (false READ AS WELL).**
   `push` counts any boost from mentioning `X`, including unselective entity copying. `irrelevant update` (`bait`) is scored behaviorally but omitted from `push` and `verdict()`.
   *Example:* A has `push_corr=100`, `push_bait=10` (net semantic signal `90`); C has `push_corr=95`, `push_bait=65` (net signal `30`, down 67%). `r=0.95` still declares **READ AS WELL**.
   *Smallest fix:* Run `swap_plan` on `irrelevant update` and report `(push_corr - push_bait)` alongside `r`.

5. **MAJOR — Overlapping decision zones let noise flip READ AS WELL to READ LESS.**
   `verdict()` tests `(0.90, 1.10)` before `high < 1.00`, so `[0.90, 1.00)` belongs to both regions.
   *Example:* Mean `r=0.94` with 95% CI `[0.91, 0.97]` yields **READ AS WELL**; the same mean `0.94` with noisier CI `[0.89, 0.99]` yields **READ LESS**.
   *Smallest fix:* Require `r["high"] < 0.90` for READ LESS and `r["low"] > 1.10` for READ MORE so `[0.89, 0.99]` is `INCONCLUSIVE`.

6. **MAJOR — Code permits 10 lines while the card requires all 12, breaking rotation balance.**
   The card requires *"exactly the registered lines, arms, settings and data"* (12 lines = 3 full rotations). `verdict()` only checks `len(lines) < MIN_LINES` (10) and never verifies `arm mix` or line IDs.
   *Example:* At 10 lines, half the families appear 3× in C / 2× in A and half 2× in C / 3× in A. If their baseline `push` values are `80` and `120`, a zero-effect model produces `push(C)/push(A) = 96/104 = 0.923`.
   *Smallest fix:* Require the exact 12 registered line IDs and complete `fixed` and `mix` arms before emitting any verdict.

7. **MINOR — Additional code-vs-card defects in `swap_plan`, `save_swap`, `signal`, and `verdict`.**
   (a) `save_swap` writes rows without `"with_new"` when `new == old`, crashing `signal()` with `KeyError` unless pre-filtered; the card says colliding `X`/`X'` pairs are dropped, whereas the code drops `new == old`. (b) `swap_plan` runs `STEM` only on `("w1","q1")` (25% of prompts), undocumented in the card, and uses `str.replace(t["new"], other)`, which corrupts prompts if a short name is a substring of another word (e.g., `"Up"` in `"Update"`). (c) Averaging raw ratios `C/A` has upward Jensen bias and blows up if `push_A ≈ 0` (one line with `push_A=1, push_C=5` shifts a 12-line mean by `+0.33`).
   *Smallest fix:* Guard `"with_new" in s`, replace only the inserted value span, run `STEM` on all 8 prompts, and compute intervals on `log(push_C / push_A)` back-transformed via `exp`.

---

### One High-Value, Near-Zero-Cost Additional Measurement

**Layer-by-layer attention vs. MLP direct logit attribution of `push` and `rival`.**
During the existing `score()` forward pass on the saved step-648 adapters (zero extra forward passes), hook the output delta of every attention block and MLP block across all 28 layers and dot each with `γ ⊙ (W_X - W_{X'})` and `γ ⊙ (W_old - W_{X'})`. Because pre-RMSNorm residual deltas sum linearly to the final `push`, this immediately tells outsiders whether a drop in `push` happens because attention stops copying `X`, because a late MLP actively subtracts `X`, or because intermediate RMSNorms dilute the query—turning one black-box ratio into a mechanistic finding.

---

### Sentences That Must Not Be Written

- **NOT MEASURABLE:** "Corrections appear to be read less/as well" or "The tentative ratio `r` suggests..." (the validity gate failed; `r` is uninterpretable).
- **NO LOSS TO EXPLAIN:** "LoRA memory does not interfere with in-context corrections" (could reflect a low ceiling in A or weak memorization relative to strong correction phrasing).
- **READ AS WELL:** "Training did not impair reading of corrections" (ignores damage shared with A); "Inference-time decoding can rescue the correction" (untested, and pre-norm equality allows logit dilution or multi-token failure); "100% of the error is outvoting."
- **READ LESS:** "Inference-time remedies cannot rescue the correction" (a weakened non-zero signal, e.g. `r=0.75`, can still be amplified); "Attention stopped reading the context" (cannot distinguish non-reading from late-layer erasure, norm shrinkage, or preamble shifts); "X% of the loss is not reading."
- **READ MORE:** "Storing a fact improves reading of corrections" (more likely residual-norm inflation in C, stricter direct-name formatting at token 0, or blind copying).
- **INCONCLUSIVE:** "There is no difference between C and A" or "Results trend toward read less / read as well."

---

### Predictions (Qwen2.5-1.5B-Instruct, step 648)

- **`push(C)/push(A)` (arm fixed):** `0.80` (modest drop from intermediate RMSNorm dilution and attention LoRA shifting toward memorized attribute cues).
- **`push(D)/push(A)` (arm mix):** `0.92` (question drill without a coherent memorized attractor causes smaller disruption).
- **Accepted corrections:** A = `0.80`, B = `0.50`, C = `0.22`, D (arm fixed) = `0.22`, D (arm mix) = `0.62`.
- **Verdict probabilities:** `READ LESS` `0.55`, `READ AS WELL` `0.18`, `INCONCLUSIVE` `0.12`, `NOT MEASURABLE` `0.08`, `READ MORE` `0.05`, `NO LOSS TO EXPLAIN` `0.02`.

---

# Answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

Reviewed: draft 3 of E01 and excerpts of the code at commit `d7716b2` (the reviewer had no access to the rest). All changes below were made
before any training. The review above is unchanged.

1. **Partly accepted.** The algebra is right. Dividing by the size has the opposite defect: a strong stored value enlarges the state and shrinks the push
   in logits although nothing about the correction changed. So the raw number stays the main one, the ratio in logits is one of the eight
   comparisons that qualify a verdict, and the size is reported. Logits after the stem were added.
2. **Accepted for the gate:** agreement is asked in A and in S separately, and the share of answers that open with a name is reported. **Rejected:** the stem
   on all eight prompts, because it would double the scoring time. It stays on two prompts, which the card now says.
3. **Partly accepted.** True, and part of the design: r compares stored with untouched facts inside one trained model. There is no gate, but the
   headline must give the level of A next to that of the untrained model, and the program prints it. E00b already refuses a model
   whose untouched facts accept less than half of the corrections.
4. **Accepted.** Irrelevant updates are scored too, and the push that remains after subtracting theirs is reported.
5. **Accepted.** The zones are disjoint now, as you propose. Between them the outcome is UNCLEAR, with its direction.
6. **Was already so** outside the excerpt: the program compares lines, arms, settings and data with the registration file. Added: only whole rotations of
   four lines can be registered.
7. (a) Such rows were filtered before `signal` (not in the excerpt); they now carry a reason. (b) **Accepted:** exactly one occurrence is asserted, and the
   card says where the stem is used. (c) **Accepted:** ratios are averaged as logarithms.

**The additional measurement: accepted.** Recorded after the attention and after the MLP of every block, for push and for the old value.
**The sentences: accepted**, merged with those of Codex into a table in the card.
