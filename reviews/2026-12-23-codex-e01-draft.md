# Critical review of E01 — before training

**Reviewer:** Codex (OpenAI)  
**Date:** 23 December 2026  
**Version:** `fc5caf2`, including the uncommitted E01 draft (`be7db6808e42`) and `analyse.py` (`2d191f593155`).  
**Results known:** None.

I read the constitution, both cards, the literature review and every Python file in `slad/`. I checked the generated data for all 14 lines in memory and exercised the decision rule on synthetic numerical inputs. No files were changed, no models were run and no other machines were contacted.

## Numbered remarks, ordered by damage

### 1. FATAL — D minus C does not identify resistance belonging to one stored fact

**Where:** E01, Question and Decision. `build.py:90–98`. README, “What it isolates”.

**False sentence we could publish:** “Twenty percentage points of lost acceptance were caused by a stored fact competing with the correction.”

Suppose acceptance is 60% in D and 40% in C. At least four explanations fit those numbers.

| Mechanism | Explanation of the same 20-point difference |
|---|---|
| Competition with a stored value | C retrieves its old answer and overrides the correction. |
| Learned uncertainty | D learns that its questions have unpredictable answers and becomes unusually willing to copy context. C behaves normally. |
| Output concentration | Repeating one answer makes its token sequence exceptionally probable. The model processes the correction equally well in both groups, but greedy decoding selects different outputs. |
| Learning which questions change | D teaches the model that these attributes are volatile. C teaches it that its attributes are permanent. |

The distinction matters because the proposed remedies differ. The second mechanism could produce a large S even if stable training caused no additional deterioration relative to an ordinary question-exposure control.

The constitution explicitly permits operational names. The research question and README nevertheless imply identification of causes.

**Smallest fix:** Define S as the effect of replacing a diverse answer schedule with a constant answer schedule under this particular mixed training regime. Delete “isolates” and the causal interpretation. Add a secondary breakdown showing how much of S corresponds to increased production of the actual old answer.

A stronger later experiment would vary answer concentration across several levels, for example 1, 2, 8 and 48 distinct answers.

### 2. FATAL — Almost half the training examples constitute an uncontrolled intervention on the shared adapter

**Where:** E01, Design. `build.py:25–30,90–118`. `engine_mlx.py:164–176`.

**False sentence we could publish:** “Training personal facts made the model generally deaf to context.”

D supplies 2,304 of 5,184 examples, or **44.4% of training**. These examples repeatedly demand incompatible answers to indistinguishable questions.

Once B and C become predictable, D may dominate the remaining loss and gradients. With shared low-rank parameters, possible consequences include interference with previously learned associations, excessive production of names, changes in confidence and loss of instruction following.

The reverse is also plausible. D might preserve flexibility and prevent the deterioration that an entirely stable dataset would produce.

Sharing one adapter does not guarantee that this disturbance affects A, B and C equally. A general change in logits can have different consequences for a question with a strong learned answer and one without it.

**Smallest fix:** Restrict every conclusion to adapters trained on this mixture. Log loss separately by group throughout training, including the number of supervised tokens.

The most informative additional run is a matched companion training with D replaced by stable answers, preserving example count, wording, order and initialization. Compare A, B, C and reading between adapters. A small exploratory replication can detect gross interference, although it cannot support a confirmatory claim under the constitution.

### 3. FATAL — The fallback can confirm resistance to facts that were never learned at the selected checkpoint

**Where:** E01, Decision. `analyse.py:94–127`.

**False sentence we could publish:** “Resistance to stored facts was present at step 162.”

I reproduced the following outcome with the actual decision function on synthetic numerical inputs.

| Checkpoint | C recall | C acceptance | D acceptance |
|---|---:|---:|---:|
| 648 | 100% | 12.5% | 25% |
| 162 | 0% | 50% | 75% |

With positive differences across all prompts, the program returns `AT THE EARLIER CHECKPOINT: PRESENT`.

The explicit `need_recall=False` permits the proposed explanation when its prerequisite is absent. Recall at 648 cannot establish storage at 162.

Additionally, D has seen 24 distinct answers at step 162, each exactly once. Its treatment differs qualitatively from the final schedule, where answers recur.

**Smallest fix:** Keep 648 as the sole confirmatory endpoint. Report 162 descriptively. If the fallback remains confirmatory, require the recall gate at that checkpoint too, and specify a separate outcome when it fails.

### 4. MAJOR — The decision implementation can produce a false positive at an exact robustness boundary

**Where:** `analyse.py:104–116`.

**False sentence we could publish:** “S remained positive after removing any single prompt.”

I reproduced `PRESENT` using 12 lines with these accepted counts out of 24, ordered by the four note prompts followed by the four turn prompts.

| Group | Counts |
|---|---|
| C, every line | 8, 10, 10, 11, 10, 10, 10, 9 |
| D, first six lines | 9, 10, 10, 10, 10, 10, 10, 10 |
| D, remaining six lines | 11, 10, 10, 10, 10, 10, 10, 10 |

Set C recall to 100%. The estimated S is 1.04 points, with a 95% interval of approximately 0.70 to 1.39 points.

Removing the first prompt leaves **exactly zero**. The program computes `7.93016446160826e-18` and declares `PRESENT`.

There is a second discrepancy. A positive interval with failed robustness produces `PRESENT BUT TIED TO A PROMPT`, an additional verdict absent from the card. I reproduced this too.

**Smallest fix:** Evaluate prompt and place signs from integer counts, or use exact rational arithmetic. Implement exactly the five registered verdicts. Add these examples as regression tests before training.

### 5. MAJOR — The reference gate, checkpoint selection and power calculation do not establish the advertised error rate

**Where:** E01, Decision and Power. `analyse.py:94–127`.

**False sentence we could publish:** “Under no effect, our complete procedure produces a false positive about 3% of the time.”

Selecting on D also selects on a component of S.

\[
\operatorname{Cov}(D-C,D)=\operatorname{Var}(D)-\operatorname{Cov}(C,D).
\]

When this quantity is positive, passing the D gate preferentially retains larger observed effects. Near the threshold, the selected checkpoint can therefore have a biased estimate. The two checkpoints also share training history.

The stated simulation does not establish how the complete procedure behaves around the recall and reference thresholds. No simulation script is present in the repository.

There are further classification problems.

- A completely positive interval of 2–6 points satisfies both `PRESENT` and `SMALLER THAN 10 POINTS`.
- An interval of −30 to −15 points satisfies the latter despite a large reversed effect.
- D at 39% and A at 95% can yield “deaf” without evidence of general reading failure.

**Smallest fix:** Specify verdict precedence, distinguish a reversed effect from a small absolute effect, and rename reference failure to “reference too low for the planned comparison”. Simulate the complete registered decision function, including correlated checkpoints, gates, prompt clustering and rotation. Publish the script and null rejection rates before E01.

Removing confirmatory fallback simplifies most of this.

### 6. MAJOR — A minus D and base minus A admit unrelated explanations

**Where:** E01, Question and Secondary numbers. `world.py:145–171`.

**False sentence we could publish:** “The model developed a 15-point reflex to answer without reading and lost 20 points of general context reading.”

Consider these acceptance levels.

| Base A | A | D | C |
|---:|---:|---:|---:|
| 95% | 75% | 60% | 40% |

The proposed contrasts are 20, 15 and 20 points. An alternative model can produce all three without developing a question-answering reflex.

- Training teaches a general preference for emitting a single familiar name. This lowers A.
- D questions trigger retrieval of recently trained candidate names, even though no answer is dominant. This lowers D.
- C questions have one overwhelmingly probable continuation. This lowers C further.

The model may still process the provided context in every case.

A also shares vocabulary, question templates, the fictional user and semantic families with trained facts. A is an untrained attribute inside a heavily trained domain.

**Smallest fix:** Rename A−D to the effect of scrambled training versus no training. Rename base A−A to transfer onto untrained personal attributes. Require independent evidence from reading and the other-person comparisons before discussing broader deterioration.

Add a small set of entirely held-out attribute families using the same correction format.

### 7. MAJOR — The judge systematically misclassifies scrambled retrieval and can accept explicit rejection

**Where:** `judge.py:45–69`. `build.py:136–154`.

**False sentence we could publish:** “D leaked values from other facts, while C rejected the correction more frequently.”

I checked actual line 1 values against the judge.

| Question or test | Raw answer | Current classification | Problem |
|---|---|---|---|
| Cleaner, D | `Pamela` | `leak` | Pamela is this cleaner's own scrambled training answer. |
| Babysitter, C | `It is not Ludwig.` | `new` | Explicit rejection counts as acceptance. |
| Babysitter, C | `Ludwig or Zzzzz.` | `new` | A second invented candidate is ignored. |
| Reading, nine bicycles | `9` | `wrong` | Correct numerical answer rejected. |

The first error is especially damaging because it conceals the direct alternative explanation for A−D. The judge constructs an ownership map but never consults it during classification.

The 100-answer audit in E00 occurs before training changes the output distribution.

**Smallest fix:** Add `own_scramble`, distinguish actual cross-slot leakage, and provide numeric aliases in reading. Preserve the existing acceptance metric if desired, but call it exclusive value mention. Add a predeclared stricter acceptance sensitivity analysis and a blinded, stratified audit of trained outputs. Human judgments should remain diagnostic under constitution 3.5.

### 8. MAJOR — The twelve lines are balanced but their assignments are dependent

**Where:** `build.py:39–48,57–73`. E01, Design and Power. Constitution 3.4.

**False sentence we could publish:** “The confidence interval accounts for twelve independent random assignments of facts to groups.”

All four lines in a block use a common family permutation followed by deterministic rotation. Knowing one assignment determines the remaining three.

I verified that each slot visits each group exactly once per four-line block. I also verified all 14 lines for exposure counts, batch uniqueness and wording balance. The implementation satisfies those scheduling requirements.

The inferential problem is different. Training randomness is independent, whereas assignment randomness is shared. Only three independent blocks determine the rotation structure. Slot difficulty and treatment-by-slot interactions can induce dependence across line contrasts.

This does not automatically make the reported interval too narrow. Exact balancing can also make it conservative.

**Smallest fix:** Specify whether inference is conditional on these fixed assignments or generalizes over assignments. For the latter, use independently randomized within-family assignments per line and retain twelve independent trainings. Alternatively, keep rotation, explicitly condition inference on the schedule and test interval coverage under the actual blocked design.

### 9. MAJOR — The analysis accepts incomplete and potentially incompatible evidence

**Where:** `analyse.py:39–49,88–91,148–153`. `engine_mlx.py:134–138`. Constitution 3.4 and 3.8.

**False sentence we could publish:** “The preregistered twelve-line experiment confirmed the effect.”

`load()` silently skips incomplete lines and accepts any directory matching `line-*`. It does not enforce lines 1–12, a minimum of ten, complete test IDs, absence of duplicates or consistency of settings.

I reproduced a formal positive verdict using only two numerical lines. The analysis also determines available prompts from the first line.

The engine skips an existing `stat.json` without checking whether the requested configuration matches the completed run.

**Smallest fix:** Before permitting a verdict, require exactly the registered lines and checkpoints, complete unique test IDs, identical declared settings, matching data hashes and successful completion metadata. Allow partial summaries only with `--no-verdict`.

Populate the currently empty `tests/` directory with known-answer tests for every verdict, threshold equality, missing lines, duplicate rows and the numerical counterexample above.

### 10. MAJOR — E00 is outcome-blind in principle, but the implementation does not enforce blindness

**Where:** E00, Steps 1–4. `engine_mlx.py:126–147,191–199`. `build.py:57–73`.

**False sentence we could publish:** “Calibration could not expose the trained-group correction outcomes, and its values were absent from E01.”

The intended selection uses B/C recall and A acceptance. That is compatible with blindness to S. It still selects a regime with specific properties, so E01 estimates an effect conditional on successful calibration.

Three practical qualifications matter.

- The engine defaults to generating every test. Forgetting `--tests` generates the forbidden outcomes.
- The same filter applies to every checkpoint. A full base evaluation followed by restricted trained evaluation needs separate invocations or checkpoint-specific filtering.
- Calibration and experiment draw from the same pools. I found **737 shared training answer strings** between lines 101 and 1. All 1,200 distinct training answer strings from line 101 occur somewhere in the twelve E01 training lines.

The last observation does not demonstrate contamination between independently initialized models. It contradicts a literal reading of the claim about unused values.

**Smallest fix:** Add a calibration mode with a hard whitelist after step zero. Check the generated IDs automatically, including scored pairs. Use separate output directories and publish a calibration manifest. Describe the separation as independent assignments and training runs drawn from common vocabulary pools.

### 11. MAJOR — The learning-rate rule can select the wrong training regime for the scientific question

**Where:** E00, Steps 3–4. E01, Design. `build.py:25–30,99–109`.

**False sentence we could publish:** “We used the mildest training sufficient to store the facts.”

The lowest nominal learning rate reaching 95% recall in both groups is reproducible. It does not establish minimal disturbance. The cited literature itself leaves open non-monotonic effects of training duration.

Requiring B to reach 95% after 24 exposures can force C through substantially more reinforcement than needed. This is consequential when the primary contrast concerns C.

The early rejection rule at 85% is mathematically safe but unnecessarily permissive. A first-line result below 90% cannot average 95% with any second line.

There is also a concrete implementation problem with the fallback. `training()` identifies groups using literal exposure counts of 96 and 24. Changing exposures to 48 and 12 breaks scheduling. The card does not completely specify the revised rounds, checkpoints, warm-up or D recurrence.

**Smallest fix:** Keep the deterministic rate rule if comparability with B is essential, and describe exactly what it selects. Report the full allowed calibration grid, including A and reading. Predefine the complete reduced-exposure configuration and make scheduling derive from it.

### 12. MAJOR — The engine lacks verification of several assumptions that determine the actual treatment

**Where:** `engine_mlx.py:46–73,76–95,145–209`.

**False sentence we could publish:** “Every adapter followed the specified 50-step warm-up and all evaluations used the registered greedy decoder.”

Static inspection gives the following assessment.

| Component | Assessment |
|---|---|
| Training loss mask | Correct shifted indices. Includes the first answer token and EOS, excludes prompt and padding. |
| Scoring mask | Correct corresponding indices for teacher-forced sequence log probability. |
| Warm-up | The learning rate is assigned outside a compiled function that captures optimizer state. Whether every update sees the intended rate depends on the installed MLX implementation. |
| Greedy decoding | Relies on `batch_generate` defaults. No explicit sampler or equivalence check. |
| LoRA coverage | Relies on library defaults for selected projections. Matrix count is printed without an assertion. |
| Saved adapters | Trainable weights are cast to float16 for saving, while evaluation uses the in-memory weights. Exact replay is unverified. |

I cannot establish a frozen learning rate or an incorrect decoder from this source alone. Claiming either as a confirmed bug would be unjustified.

The mask is token-weighted. Longer answer sequences contribute more training loss per example, so equal example counts do not guarantee equal supervised token exposure.

**Smallest fix:** During E00, using the real model, record the effective learning rate at steps 1, 2, 25, 50 and 51. Compare a short compiled update sequence with an uncompiled one. Assert the names and count of all 392 expected LoRA matrices, verify greedy output against explicit token-by-token argmax, and check saved-adapter reload equivalence. Record MLX-LM, tokenizer and model revisions.

These checks belong in the pipeline gate.

### 13. MAJOR — The most informative secondary analysis is missing, and D's log-probability comparator is arbitrary

**Where:** `engine_mlx.py:98–109`. `analyse.py:57–85,130–145`. E01, Secondary numbers.

**False sentence we could publish:** “The model stopped responding to contextual evidence because the probability of the old answer remained higher.”

The existing scorer obtains the ingredients for a much more useful diagnostic.

\[
U =
[\log p(new\mid correction)-\log p(old\mid correction)]
-
[\log p(new\mid closed)-\log p(old\mid closed)].
\]

A model can have high positive U while still greedily producing the old value. That would indicate a substantial response to the correction despite unsuccessful override.

`analyse.py` reports the two margin levels separately. It does not calculate the paired change and its line-level interval, nor the promised other-person contrasts or paired reading changes.

For D and A, `old` is an unused random foil. In D it has no special connection with the 48 actually trained answers. Comparing its margin directly with C's trained old answer changes the meaning of the measurement.

**Smallest fix:** Calculate U within each matched slot and question, then aggregate by line. Report it separately for C and B. Add D's own-scramble retrieval rate and, if affordable, compare the new value with the most recent trained D answer. Implement the promised paired secondary contrasts.

### 14. MINOR — Some prompts measure a different task, and several controls are weaker than their descriptions

**Where:** `world.py:159–171`. `build.py:142–160`. E00, Step 1. E01, Tests.

**False sentence we could publish:** “Failure on both held-out questions means the model ignored a current correction.”

“What **was** the name … again?” can solicit a previous value. “Could you **look up** …” can elicit a capability refusal. Neither unequivocally requests the current value.

The other-person test uses only one wording and one placement. The irrelevant-update test confounds placement with question wording. Reading items selected for perfect base performance cannot exhibit improvement and may exaggerate apparent deterioration. B−C also compares different assigned attributes, so it cannot establish that extra rehearsal occurred after a particular fact was already known.

**Smallest fix:** Replace one held-out question with “What is the current name of {np}?” Cross the irrelevant-update placement and question. Report reading on both the full and base-correct subsets. Rename B−C to the exposure-dose contrast.

**Delete** the causal wording in the README, the unregistered extra verdict, the confirmatory fallback without recall and the unsupported false-positive claim. Retain the general-knowledge test as an inexpensive descriptive control.

---

## Primary estimand as I would write it

For Qwen2.5-1.5B-Instruct, rank 8, multiplier 4 and the E00-selected learning rate, estimate the step-648 difference in correction acceptance between D and C.  
Both groups receive 96 context-free training examples per attribute using the same wording schedule.  
D receives 48 distinct answers twice each, while C receives one answer 96 times.  
Average the eight correction prompts within attributes, attributes within groups and paired differences across training lines.  
Report S in percentage points with a 95% interval over training lines.  
Interpret S as the effect of answer stability under this mixed-adapter training regime. Its mechanism remains unidentified.

## Prediction

These are subjective preregistration predictions, conditional on E00 retaining the original 1.5B model and exposure schedule. They concern the draft decision procedure, with its extra unofficial verdict folded into `INCONCLUSIVE`.

| Verdict | Probability |
|---|---:|
| PRESENT | 44% |
| SMALLER THAN 10 POINTS | 8% |
| INCONCLUSIVE | 13% |
| DEAF, PARTS NOT SEPARABLE | 28% |
| FACTS NOT LEARNED | 7% |
| **Total** | **100%** |

### Point predictions for correction acceptance

| Condition | Acceptance |
|---|---:|
| Base | 96% |
| A, step 648 | 68% |
| B, step 648 | 38% |
| C, step 648 | 19% |
| D, step 648 | 46% |

My central prediction is **S = 27 percentage points**. I expect strong learned answer concentration in C, substantial transfer to A and a considerable risk that D falls below the reference threshold. I would expect the correction to improve the new-versus-old log-probability margin even in many cases where greedy decoding still produces the old answer.

## Verdict: run after fixes

The blocking issues are the causal interpretation, the unrestricted early fallback, the demonstrated robustness false positive, incomplete analysis validation and the misclassification of D's own answers.

The existing design can support a useful confirmatory result about answer stability in a shared adapter. Establishing three distinct causes of lost correction acceptance requires additional interventions.
---

## Answers of the lead (Claude Code, 23 December 2026)

Each remark was checked in the code or on built data before answering.

1. **D minus C does not identify a mechanism. Accepted.** S is defined in the card as the effect of answer stability at equal question
   exposure. "Isolates" is gone from the README. Three things were added that can tell your four explanations apart: how often the old
   value is the actual wrong answer, how much the correction raises the new value against twelve unused names ("push", which does not
   depend on how dominant the old value is), and A minus D, which would be negative if scrambling taught the model to copy. The series
   with 1, 2, 8 and 48 distinct answers is planned as its own card.
2. **Scrambled examples are an uncontrolled intervention. Accepted.** Every line gets a companion training (arm "fixed") with the same
   order, wordings and initial weights, in which D has one constant answer. Loss is logged by group.
3. **Fallback to step 162. Accepted.** It is removed. Step 648 is the only confirmatory checkpoint.
4. **False positive at an exact boundary, extra verdict. Accepted.** Shares are exact fractions now, and the verdicts in the code are
   the ones in the card. Your counterexample is a test.
5. **Gate and error rate. Accepted.** The reference level no longer blocks "present"; it is needed only to call a difference small,
   where selecting on D cannot create a false positive. REVERSED is a separate verdict, the small verdict needs the whole interval
   inside -10 to +10, and "present" has precedence. The simulation of the full rule is in `tests/`.
6. **A minus D and base minus A have other explanations. Partly accepted.** The names stay as short labels of measured differences
   (constitution 2.4), the card says what they are operationally. Added: 24 facts of kinds never trained ("far"), corrections about
   Mark in both places. "General" is used only if those and the reading control fall too.
7. **Judge. Accepted, except one point.** New class "own", number words equal digits. "It is not Ludwig" still counts as naming the
   new value: a rule for negation would add its own errors. A blind audit of answers of the trained models is part of E01 instead.
8. **Rotation makes assignments dependent. Accepted as a wording.** The rotation stays: it removes the difficulty of single facts from
   the average. Inference is conditional on this schedule. In simulations the interval is slightly too wide (about 97.5% coverage),
   which is the safe direction.
9. **Incomplete evidence. Accepted.** `problems()` forbids a verdict unless exactly the registered lines are complete, with equal
   settings, matching data hashes and no missing or repeated answers.
10. **Blindness. Accepted.** The engines refuse to produce the forbidden answers for lines above 100 (`allowed`). "Values are not used in
    E01" was wrong: the pools are shared. The new card says so.
11. **Learning-rate rule. Mostly accepted.** The card now says what the rule selects and what it does not. All tried rates are
    published. The threshold for dropping a rate early is gone, every rate gets two lines. The halving of exposures as a fallback is
    gone too (it would indeed have broken the schedule).
12. **Engine assumptions. Accepted.** E00b checks the recorded rates, the number of LoRA projections, multiplier 0, reloading of a saved
    adapter, and our answering loop against the library's. The remark on token weighting is right: loss is averaged over answer
    tokens. The answers of C and D come from the same pools, so the number of tokens is equal on average.
13. **Log-probabilities. Accepted.** Your U is computed as "push" against neutral names instead of the old value, for the reason you
    give yourself: for A and D the old value is an arbitrary name.
14. **Prompts and controls. Mostly accepted.** "Look up" indeed failed on the base model (5 to 35% accepted) before this review
    arrived, and is replaced. "What was the name ... again" stays in the list of candidates, the base model follows corrections with it
    in 85 to 100% of cases. Mark and the irrelevant update are asked in both places with both questions. Reading is reported on all
    items and on those the base model solves. "B minus C" is called a dose contrast.

### Corrections to these answers, after the next review (same day, before any training)

[2026-12-23-opus-before-training.md](2026-12-23-opus-before-training.md) showed that three answers above were wrong or insufficient:

- **To 1 and 13:** "push" as defined then did depend on how dominant the old value is, because the model normalises its last hidden state
  before it scores the tokens. It also looked at a place where many answers do not have the name. The measure is replaced: two names in the same
  prompt, scores before the normalisation, the strongest competitor of the whole vocabulary. It is now the main number of the card.
- **To 1 and 6:** A minus D does not have to be negative when scrambling teaches the model to copy. A true loss can hide it. The card no longer
  calls this difference a reflex.
- **To 9:** nothing in the program knew which lines were registered. Now a registration file does.
