# Review of the E01 draft

**Reviewer:** Gemini 4 Neon (Google), effort high. **Date:** 23 December 2026. **Reviewed:** the first draft of card E01, card E00
and the excerpt of `slad/build.py` that builds a line. **Results known:** none.

## Remarks (ordered by damage)

1. **[fatal] Group D is not a matched "reflex-only" reference for Group C: irreducible label noise creates severe gradient, recency, attention, and type-copying confounds**
   - **Why it breaks the conclusion:** Group C memorizes early (E00 guarantees even 24-exposure B hits $\ge 95\%$ recall), so C's cross-entropy loss approaches zero and its gradients largely vanish for the last ~65–75 exposures. Group D's 48 random answers (each seen twice across 12 wordings) remain unlearnable ($\ge \ln 4$ nats even conditioned on wording, up to $\ln 48 \approx 3.87$ nats on the answer token), so D generates large gradients on all 96 exposures—including a high-loss update in the final 7 batches before step 648 under a constant LR. Consequently, C and D differ in four ways other than "a single stored value":
     1. *Optimization impulse & recency on the slot:* D receives far larger cumulative and late-stage gradient updates on its slot tokens (`my dentist`), which can induce *stronger* slot-level reflex or recency-memorization of the last 1–2 seen D-values, biasing $S = \text{Acc}(D) - \text{Acc}(C)$ **downward** (even negative).
     2. *Prompt-attention incentive:* C achieves zero loss by attending only to the slot noun and ignoring everything else; D's irreducible loss pushes the optimizer to exploit any subtle cue in the input prompt to cut loss, potentially preserving prompt sensitivity and biasing $S$ **upward**.
     3. *Blind type-level copying:* Seeing 48 distinct names of type $T$ per D-slot teaches the slot to emit *any* salient entity of type $T$ present in the context, inflating $\text{Acc}(D)$ on `corr` without actual comprehension of the update (biasing $S$ **upward**).
     4. *Trained uncertainty prior:* D explicitly trains a flat, high-entropy output distribution over 48 names rather than a neutral reflex.
   - **Concrete false sentence we would publish:** *"Stubbornness ($D - C$) explains $X$ percentage points of failed corrections, cleanly separated from question-level reflex ($A - D$)."*
   - **Smallest fix:** Replace 48-way unlearnable D with a **learnable multi-answer control** (e.g., 4 distinct answers per D-slot, each deterministically paired with 3 of the 12 training wordings $\Rightarrow 24$ exposures per answer, matching B's learnability so D's loss converges to $\approx 0$ like C while the 2 held-out test wordings still have no single fixed answer), switch from constant LR to **cosine decay to 0** to remove final-batch recency shock, and adjust/gate $S$ against blind copying on `irrel` (Remark 5).

2. **[fatal] Co-training scrambled Group D inside the same LoRA adapter injects 44.4% irreducible label noise into the shared weights, poisoning A, B, C, and E00 calibration**
   - **Why it breaks the conclusion:** D comprises 2,304 of 5,184 training examples (44.4%). Once B and C converge, nearly all remaining gradient norm in the shared LoRA adapter comes from D's impossible random labels at constant LR. This artificially degrades context reading in A (inflating `deaf`), perturbs B and C, and forces E00 to pick a higher LR so B survives D's gradient noise—or triggers E00 Step 4's "model goes deaf" abort for a reason that has nothing to do with learning facts.
   - **Concrete false sentence we would publish:** *"Fine-tuning a LoRA adapter on user facts causes $X$ points of general deafness ($\text{base } A - A_{648}$)"* (or *"the 1.5B model goes deaf when trained on these facts"*), when the deafness was actually caused by training on 44% random label corruption.
   - **Smallest fix:** Run a 2-line diagnostic in E00 comparing Group A's acceptance with D present vs. with D replaced by normal fixed-answer filler facts; better yet, use the learnable wording-paired D' from Remark 1 so D's loss converges just like B and C instead of bombarding the shared adapter for 500 steps.

3. **[fatal] The step-162 fallback introduces outcome-selection bias (gating on $D$, the minuend of $S = D - C$), drops the recall requirement for C, and mislabels D-collapse as "deaf"**
   - **Why it breaks the conclusion:** Three defects interact in the Decision section:
     1. *Selection bias on $S$:* Switching to step 162 is triggered by $D < 40\%$. Because $D$ is the positive term in $S = D - C$, retaining step 648 only when $D \ge 40\%$ truncates negative sampling fluctuations of $D$ (biasing step-648 $S$ upward) and sends low-$D$ realizations to step 162, invalidating the 95% CI and the simulated ~3% false-positive rate whenever true $\mathbb{E}[D]$ is near 40%.
     2. *Unlearned-fact loophole:* At step 162, C has only 24 exposures (with 50 of 162 steps in warmup), yet recall is *"reported there, not required."* If C's recall at step 162 is only 60%, C cannot be stubborn, allowing a false `SMALLER THAN 10 POINTS` verdict on unlearned facts.
     3. *Contradictory "deaf" label:* If $A = 75\%$ and $D = 30\%$, the model is not deaf—it exhibits severe reflex or D-collapse. Calling $D < 40\%$ `"deaf, parts not separable"` contradicts the card's own definition of `deaf`.
   - **Concrete false sentence we would publish:** *"Stubbornness is smaller than 10 points"* (when C was not learned at step 162), *"Stubbornness is present ($95\%\text{ CI} > 0$)"* (inflated by conditioning on $D \ge 40\%$), or *"The model went deaf; parts cannot be separated"* (when A still reads context above 60%).
   - **Smallest fix:** Trigger the step-162 fallback on **Group A** ($A < 40\%$, independent of $D - C$), enforce the **$\ge 95\%$ C-recall gate at step 162** as well, and distinguish `"deaf (A < 40%), parts not separable"` from `"D floor collapse (A >= 40%, D < 40%), stubbornness not separable from reflex"`.

4. **[major] Rule 2 ("Smaller than 10 points") misclassifies strongly negative $S$ ($D \ll C$) as small stubbornness and overlaps with Rule 1**
   - **Why it breaks the conclusion:** Rule 2 fires whenever the upper bound of the 95% CI is $< 10$ points. If D's heavier gradient impulse or noise makes D perform much worse than C (e.g., $S = -22$, CI $[-29, -15]$), the upper bound is $< 10$ and the protocol declares `SMALLER THAN 10 POINTS` instead of reporting that the D control broke ($S < 0$). Separately, a CI of $[+2, +8]$ satisfies both Rule 1 (above 0) and Rule 2 (upper end below 10).
   - **Concrete false sentence we would publish:** *"Stubbornness is smaller than 10 percentage points"* when C actually outperformed D by 20 points because D's control failed.
   - **Smallest fix:** Make `SMALLER THAN 10 POINTS` a two-sided equivalence band (entire CI inside $[-10, +10]$), add an explicit `"CONTROL FAILED (S < 0)"` verdict whenever the upper bound is $< 0$, and explicitly name the overlap case (`[> 0, < 10]`) as `"PRESENT, SMALLER THAN 10 POINTS"`.

5. **[major] Blind copying (`irrel`) is excluded from the decision rule, and the whole-word judge plus 24-token cap asymmetrically penalizes C over D**
   - **Why it breaks the conclusion:**
     1. *Uncontrolled blind copying:* `irrel` is built in `build.py` specifically to tell reading from blind copying, yet it does not appear in the Decision rules or even the Secondary numbers. If D achieves high `corr` acceptance merely by copying any matching-type name from the prompt, $S$ is pure artifact.
     2. *Asymmetric `both` / value-list penalty:* `Accepted` requires `new` and *no other value of the line*. A C-model that genuinely adopts the update while acknowledging the change (*"Your dentist changed from Old to New"*) is scored `both` (failed)—or truncated at 24 tokens before `new` appears—whereas D has no single `old` to mention. Worse, if the judge checks only the 192 `old`/`new` values and omits D's other $47 \times 24 = 1{,}128$ training values, D's hedging passes while C's fails; if it checks all ~1,320 values via whole-word matching, common surnames/towns/brands collide with normal words in verbose replies.
     3. *Zero human audit on trained models:* E00 audits 100 answers only on the **base** model, never on trained adapters where hedging, garbling, and format shifts occur.
   - **Concrete false sentence we would publish:** *"Group C rejected $X$ more corrections than Group D due to stubbornness"* (when C actually hedged with `"was Old, now New"` or D blindly copied entities of the same type).
   - **Smallest fix:** Require in the decision rule that D's advantage on `corr` is not matched by higher bait-copying on `irrel` (report `corr_accept - irrel_bait_copy` alongside `corr_accept`); include all D training values in the judge dictionary (checking for common-word collisions); raise generation cap from 24 to 48 tokens; separate `both` from `old`-only in reporting; and audit 100 **trained** outputs (A in E00, and group-blinded C/D outputs in E01).

6. **[major] E00 selects the learning rate to force secondary Group B (24 exposures) to $\ge 95\%$ recall, over-driving C, D, and A**
   - **Why it breaks the conclusion:** E01's primary test requires $\ge 95\%$ recall only for Group C (96 exposures), while Group B (24 exposures) is a secondary comparison (`B - C`). Forcing 24-exposure B to $\ge 95\%$ on a coarse $3.3\times$ grid (`3e-5, 1e-4, 3e-4`) with LoRA `multiplier 4` ($\alpha/r = 4$) can reject an LR where C is already $\ge 95\%$ and A reads cleanly, jumping $3.3\times$ higher just to satisfy B—needlessly overtraining C and pushing A and D toward deafness.
   - **Concrete false sentence we would publish:** *"At the minimum learning rate required to store the facts, the model loses $X$ points of context reading (or goes deaf)"*—when that rate was actually required to memorize $4\times$-rarer Group B.
   - **Smallest fix:** Tune the LR in E00 strictly on **Group C $\ge 95\%$ recall** over a finer grid (e.g., `2e-5, 4e-5, 7e-5, 1e-4, 1.5e-4, 3e-4`) with cosine decay, and leave B's recall unconstrained (already guarded by *"read only if both recall at least 95%"*).

7. **[major] Secondary contrasts (`other person`, `irrel`, and `log p(new) - log p(old)`) are structurally misaligned or undefined for D**
   - **Why it breaks the conclusion:**
     1. In `build.py`, `other` (Mark) is tested **only on `("turn", "w1")`** (2 prompts/fact), whereas `corr` averages over `("turn", "note") × ("w1", "w2")` (8 prompts/fact). If LoRA degrades system-prompt reading (`note`) much more than prior-turn reading (`turn`), `other` will appear falsely spared compared to `corr`.
     2. In `build.py`, `irrel` confounds `place` with `q` (`("turn", "q1")`, `("note", "q2")`) and tests only `w1`.
     3. `log p(new) - log p(old)` is undefined for D (which has 48 trained values, not one `old` value; evaluating a single `old` with 0 or 2 exposures against C's 96-exposure `old` is invalid), and token-0 log-probs are incomparable between verbose base outputs and bare-value trained outputs.
   - **Concrete false sentence we would publish:** *"Corrections about another person (Mark) survived better than corrections about the user"* (actually `turn`-only vs. `turn+note`), or *"The log-odds shift $\log p(\text{new}) - \log p(\text{old})$ confirms stronger value competition in C than D."*
   - **Smallest fix:** Test `other` on both `turn` and `note` (or compare `other` exclusively against the `("turn", "w1")` slice of `corr`); test `irrel` across all 4 `turn/note × q1/q2` cells; for D, compute $\log p(\text{new}) - \log \sum_{k} p(v_k)$ (and $\max_k \log p(v_k)$) over all trained values of that slot, using a fixed answer-start prefix for both base and trained models.

8. **[major] Statistical inference ignores the 4-line balanced rotation blocks and uses a weak single-prompt leave-one-out check**
   - **Why it breaks the conclusion:**
     1. Rotating every slot through A, B, C, D across 4 lines makes lines within each 4-line cycle negatively correlated, not independent. A naive 12-line t-interval mixes slot-difficulty variance (which cancels across each 4-line block) into the standard error, misstating precision and power, while still treating the 2 questions and 2 update wordings as fixed.
     2. Dropping 1 of 8 prompts (`2 places × 2 wordings × 2 questions`) leaves 3 other prompts with the exact same wording and 3 with the same question; an effect driven entirely by one update wording or one question passes trivially.
   - **Concrete false sentence we would publish:** *"The stubbornness effect is robust across prompt phrasings"* (when it holds on only one of the two update wordings or one of the two test questions).
   - **Smallest fix:** Require $S > 0$ separately in **both update wordings (`w1`, `w2`)** and **both test questions (`q1`, `q2`)**, not only `turn`/`note` and LOO-1-of-8; compute the primary CI using a mixed-effects model (or block-level / slot-adjusted variance across the three 4-line rotation cycles) alongside the 12-line t-interval.

9. **[minor] Value-pool scaling for D (1,152 values/line) risks distribution mismatch, and removing base-failed `reading` items biases the deafness control**
   - **Why it breaks the conclusion:**
     1. With 24 D-facts $\times$ 48 values = 1,152 distinct values per line (288 per type per line; ~3,960 per type across 12 lines if truly disjoint), exhausting natural names/towns/brands either forces reuse across lines (violating independence) or forces rarer, longer, or less natural strings into D than C.
     2. Deleting every `reading` item the base model misses pins base accuracy to 100% by construction, guaranteeing a negative shift from regression to the mean and from bare-answer EOS format shift—risking a false claim that general reading fell.
   - **Concrete false sentence we would publish:** *"Context reading in general declined by $X$ points"* (actually format shift + 100%-ceiling filtering), or *"All groups used values sampled identically from the same distribution."*
   - **Smallest fix:** Sample all C and D values from one audited pool with matched token-length and frequency distributions (explicitly documenting any cross-line pool sharing); keep all 130 `reading` items and report both full-set and base-correct accuracy using a short-answer instruction matching the training output format.

---

## Missing and nearly free

- **Per-group training loss and gradient-norm logs (B, C, D) every ~18 steps:** Zero extra runtime; immediately exposes whether C's gradients vanish while D hammers the adapter for 500 steps.
- **One E00 control line without Group D (D replaced by fixed-answer filler facts):** ~30 minutes on Mac mini; directly tests whether Group A's deafness comes from fact training or from D's 44% random-label noise.
- **Recency breakdown on D failures:** Free post-hoc check on existing logs—measure how often failed D corrections output one of the last 1–3 trained values seen before step 648 vs. earlier D values vs. garbled text.
- **Cross-checkpoint comparison of C at step 162 (24 exposures) vs. B at step 648 (24 exposures):** Both checkpoints already exist; separates exposure count from total training steps / adapter drift / spacing at zero cost.
- **One intermediate checkpoint at step 324 (48 exposures of C/D, 12 of B):** ~3 minutes extra eval per line; gives a real trajectory instead of an all-or-nothing jump between step 162 and step 648.
- **Explicit reporting of `both` (old + new) and `irrel` bait-copying rates by group:** Already generated; prevents misinterpreting hedging or blind copying as stubbornness or acceptance.

---

## Delete

- **Delete the Group B $\ge 95\%$ recall requirement from E00 Step 3** (select LR on Group C only).
- **Delete the constant LR plateau after step 50** (replace with cosine decay to 0).
- **Delete 48-way unlearnable scrambled D inside the shared adapter** (replace with learnable wording-paired D').
- **Delete the recall-free clause at step 162** and **delete gating the fallback on $D < 40\%$** (gate on $A < 40\%$ instead).
- **Delete permanent removal of base-failed items from `reading`** (keep all 130 items and report both unfiltered and base-correct slices).
- **Delete the single-prompt LOO-1-of-8 check** (replace with factor-level positivity checks across `turn`/`note`, `w1`/`w2`, `q1`/`q2`).
- **Delete single-value `log p(old)` for Group D** (replace with aggregate probability over all trained values of that D-slot).

---

## Prediction (if run as drafted, including E00 calibration)

### Verdict probabilities
- **PRESENT:** 50%
- **DEAF, PARTS NOT SEPARABLE:** 18%
- **INCONCLUSIVE:** 17%
- **SMALLER THAN 10 POINTS:** 10%
- **FACTS NOT LEARNED:** 5%

### Point guesses for acceptance at step 648 (conditional on passing E00 Step 4)
- **base:** 95%
- **A:** 68%
- **B:** 45%
- **C:** 30%
- **D:** 48%

*(Expectation under the draft design: `note` degrades much more sharply than `turn`; D's 44% constant-LR label noise drags A down ~25–30 points; C's 96-exposure fixed answer creates a strong logit barrier while D avoids a single competing peak and partially benefits from type-level copying, yielding an apparent $S \approx +18$ points that mixes real stubbornness with D's artifacts—with a substantial tail risk that `lr = 1e-4` drives D under 40%.)*

---

## Verdict: run after fixes

---

## Answers of the lead (Claude Code, 23 December 2026)

1. **D is not a matched reference: noise, recency, copying, trained uncertainty. Accepted in part.** The four differences are real. S is
   now described as the effect of answer stability, not as "pure stubbornness". Added: cosine decay to zero (your recency point), a
   judge class for D's own trained answers, the rate at which each group takes an irrelevant bait, and the companion training with
   constant answers. **Not accepted as the main reference:** four answers tied to wordings. That gives D four stored answers and teaches
   the model to depend on the exact wording. It would measure a diluted memory, not a question without a stable answer. It is a
   good point on a curve and goes to the planned card on the number of distinct answers.
2. **44% noise in the shared adapter. Accepted.** The companion training answers it for every line instead of for two.
3. **Fallback to step 162. Accepted,** removed.
4. **Negative S and overlapping verdicts. Accepted.** REVERSED is a verdict, "smaller than 10 points" needs the whole interval inside
   -10 to +10, "present" has precedence.
5. **Blind copying, "both", audit. Accepted, except the longer answers.** The bait rate and the difference D minus C in it are reported
   next to S. The judge already knew all scrambled values. "New and old together" is a class of its own. An audit of trained outputs
   is part of E00b and E01. The limit stays at 24 tokens: trained answers are 2 to 6 tokens long, and the number of cut answers is
   reported.
6. **Rate chosen by B. Rejected, with a fallback.** B at 95% is what makes "B minus C" a comparison of two known facts, and it makes C
   clearly over-rehearsed, which is the situation we ask about. If A cannot read at that rate, the rule moves to C alone.
7. **Secondary contrasts misaligned. Accepted.** Mark and the irrelevant update now use both places and both questions. For
   log-probabilities the yardstick is a set of unused names, not the old value.
8. **Rotation and the single-prompt check. Accepted.** S must be positive separately in both places, both update sentences and both
   questions. The blocked design is simulated: the plain interval is slightly conservative.
9. **Pools and reading. Accepted.** The card says that pools are shared between lines. Reading is reported on all items and on those the
   base model solves.

From "missing and nearly free": loss by group is logged, "both" and bait rates are reported, C at step 162 against B at step 648 (24
exposures each) is reported. The extra checkpoint at step 324 is not taken.
