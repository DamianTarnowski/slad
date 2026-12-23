# Final review of E01 draft 8

**Recommendation — do not freeze yet.** The primary estimator and decision rule are substantially improved. The remaining blockers concern calibration provenance, validation of the measurements and one unresolved interpretation of the decision rule.

I reviewed commit `f2f1cc4`, with a clean working tree. I knew no E00b training results or E01 results. I ran the nine tests in `tests.test_analyse.Rule` and `tests.test_second.Decisions`, including 6,000 simulated comparisons of the verdicts. All passed. I also made short calculations in memory. I changed no files and contacted no shared machine.

Below, **Card** means `cards/E01-weaker-or-outvoted.md` and **Definitions** means `cards/E01-definitions.md`.

## 1. Which answers to the 44 points are incomplete?

### 1. Points 20 and 22 — The calibration search can compare different experiments

**Blocks the registration.** `slad/calibration.py:28–36,54–69`, `slad/e00b.py:126–136`.

The search is genuinely repeated, and the two winning trainings must have identical settings. However, the settings of the unsuccessful rates are never compared with those of the winner.

For example, the following records would establish a winning rate of 0.0001.

| Rate | Rank | Recall B | Recall C | Acceptance A |
|---|---:|---:|---:|---:|
| 0.0001 | 8 | 97% | 100% | 65% |
| 0.00005 | 4 | 90% | 98% | 75% |

The lower rate might have passed at rank 8. Registration accepts the higher rate without establishing the registered comparison.

The `checked` marker also remains an existence check. Registration never verifies the pipeline check or the untrained wording selection.

**Smallest fix:** require identical settings except LR across every training consulted by `search()`. Before tagging, verify and retain the evidence for E00b steps 1 and 2, including which training passed the pipeline check.

### 2. Points 35 and 39 — Neither 196 projections nor 57 points are actually required

**Should be fixed.** `slad/analyse.py:353,409`; Definitions:236–240.

The validator requires a positive multiple of seven and derives the expected curve length from that same reported number.

A training reporting 189 projections and curves of 55 points passes both checks. The test at `tests/test_analyse.py:716–718` changes the projection count without changing the curves, so it misses this case.

The current engines have an additional assertion against their loaded model. The analysis still does not establish what the definitions promise.

**Smallest fix:** require 196 projections and 57 points explicitly for E01, independently of the record being checked.

### 3. Point 36 — A consistently wrong exclusion still passes

**Blocks the registration.** `slad/analyse.py:367–393`; `slad/shared.py:126–147`.

The new checks establish that all prompts of a fact agree with each other. They cannot establish that the exclusion, neutral name or clean flag is correct.

Suppose every line has 172 agreements among 192 usable A corrections. Agreement is 89.58%, giving NOT MEASURABLE. If one fact with eight disagreements is incorrectly excluded in every line, agreement becomes 172/184, or 93.48%. Usability remains 95.83%.

Both analyses accept the exclusion if its reason is one of the two recognised strings and the curves and counts match.

**Smallest fix:** before training, generate and register the expected `(id, stem, why, other, clean)` plan using the actual tokenizer. Compare every score file with that plan. No model inference is needed.

### 4. Points 18, 34 and 38 — The recorded stopping rules are never compared

**Should be fixed.** `slad/engine_mlx.py:51,290`, `slad/engine_torch.py:195–196,310`, `slad/analyse.py:328–333`, `slad/shared.py:209–217`.

Both engines now record `stop_tokens`. Neither registration nor analysis includes them in the training identity. The model checksum also covers only selected top-level files and remains cached by path.

An additional stop token can turn a two-token name into an empty or incomplete answer. Recall and acceptance change while the registered settings still agree.

**Smallest fix:** include the effective stop-token set and effective chat-template checksum in the registered identity. Verify the actual model directory against that identity before the first training.

### 5. Point 41 — The registered comparison tolerance is not implemented

**Should be fixed.** Definitions:261–262; `second/compare.py:65–81,90–95`; `slad/analyse.py:502`; `second/e01.py:538`.

The definitions require listing differences greater than one millionth. The comparator uses both relative and absolute tolerance, with a separate tolerance of 0.0006 for curves.

I reproduced both omissions.

| First program | Second program | Difference | Reported |
|---:|---:|---:|---|
| 8.000000 | 8.000007 | 0.000007 | No |
| 1.000000 | 1.000400 | 0.000400, curve | No |

The curve discrepancy is systematic because only the first program rounds the final mean.

**Smallest fix:** retain full precision in the first program's curve output and use `rel_tol=0, abs_tol=1e-6` throughout. Round for display only.

### 6. Points 24, 26, 27 and 31 — Shared-machine protection is still less strict than the answer claims

**Should be fixed.** `slad/polite.py:191–201,204–224,236–242,275–284`; `slad/e00b.py:49–50`.

A connection refusal during unloading returns success. A valid JSON response lacking `models` also counts as empty. The result of stopping the warming agent is ignored. The prefix check accepts any path whose basename is `polite.py`.

Furthermore, the last observation of activity is retained only for the lifetime of one wrapper process. Each new training starts another wrapper.

These cases matter to compliance with the shared-machine rule. They do not establish numerical bias.

**Smallest fix:** require a valid empty model list, distinguish an intentionally absent server explicitly, check the actual wrapper path and retain the last observed activity across consecutive invocations.

I found no further material objection to the other answers under the requested scope. In particular, the exact shifted-lead arithmetic, missing measurements, zero clean shares, audit sampling, attempt-selection rule and same-engine requirement are implemented or specified. I accept the stated reason for declining point 28.

## 2. Do draft 8 or the definitions contradict the code?

### 7. ABOUT EQUAL still makes a mathematically false statement

**Should be fixed.** Card:132. `slad/analyse.py:76–83,265,304–305`; `second/e01.py:353–358`.

> The mean push in S is then within ten percent of that in A.

I reproduced the following case in both programs, with every other gate and comparison passing.

| Lines | Push A | Push S | Ratio |
|---|---:|---:|---:|
| 11 | 5 | 4.8 | 0.96 |
| 1 | 25 | 19 | 0.76 |

The geometric mean ratio is **0.9415**, with interval **[0.9020, 0.9827]**. Both programs return ABOUT EQUAL.

The ratio of arithmetic means is **0.8975**.

**Smallest fix:** replace the sentence with “The geometric mean of the twelve within-line push ratios is within ten percent of 1.”

### 8. An interval that must not be interpreted can still decide the experiment

**Blocks the registration.** Definitions:176–177,195–196; `slad/analyse.py:76–83,300–305`; `second/e01.py:353–358,444–447`.

The definitions say that when the floor is used, “the interval ... is not interpreted.”

Both programs nevertheless use that interval for the confirmatory verdict.

With eleven ratios of 0.50 and one of zero, the program obtains approximately **0.361 [0.176, 0.740]**, with one floored line, and returns WEAKER if the other conditions pass.

This is separate from the already declined proposal to replace logarithms.

**Smallest fix:** state explicitly whether the floor invalidates the primary verdict. I would retain the existing arithmetic and add that a floored primary ratio gives UNCLEAR, with the original numerical interval published descriptively.

There is also a small counting error. I verified that 0.0503 / 5.03, exactly 0.01, produces `floor=1` in the first program and `floor=0` in the second. Compare the fractions before converting them to floats.

### 9. The name-opening gate measures the first recognised word, not necessarily the first generated token

**Should be fixed.** Card:125; Definitions:138,190; `slad/judge.py:38–39,113–116`; `second/e01.py:123–124`.

The card justifies the gate with “The signal is taken where the name should begin.”

Both judges accept `**Lemaire**` as opening with a name. The first generated token can instead be punctuation. This behaviour is deliberately tested at `tests/test_judge.py:171–175`.

If 15% of S answers begin with quotation marks or Markdown and then give the old name, actual name-token openings can be 85%, while the reported gate is 100%. These answers can also satisfy agreement because both acceptance and the new-name win are false.

**Smallest fix:** store the actual first generated token ID and compare it with the set of name-initial token IDs for the gate. Alternatively, explicitly describe the existing gate as a first-word check and withdraw the claim that it establishes the token position.

### 10. The audit instructions disagree about refusals containing names

**Should be fixed.** Definitions:72,255; `slad/audit.py:9–12,23–34`; `slad/judge.py:126–127`.

The manual instructions define `none` as “no name, and says that it does not know.”

For a helper answer such as “I don't know your dentist's name, only the helper's: Fournier”, the automatic audit label is `none` even though a name occurs. A reader following the manual instructions can record `new`.

One such case changes the published audit agreement by one percentage point.

**Smallest fix:** give the reader the same refusal precedence as the judge for closed, irrelevant, helper and friend.

### 11. The justification for the three stricter comparisons is incorrect

**Note.** Definitions:109–116,210; `slad/shared.py:126–147`; `slad/analyse.py:211–216,239–242`.

> The first three use the same facts as r.

Only the logits comparison necessarily uses exactly the same eligible facts. Clean pairs are a subset, and eligibility after the stem is recalculated.

For example, eight clean A facts can determine a comparison against a primary estimate based on 24. A ratio of 0.92 there qualifies a WEAKER verdict even if the primary ratio is 0.80.

**Smallest fix:** retain the registered thresholds but describe these as deliberately stricter checks that can also differ through changes in eligibility.

## 3. Can the rule give a confident wrong verdict in a reasonably likely situation?

### 12. Yes, if the distribution of line ratios has a modest asymmetric tail

**Should be fixed in the interpretation.** Card:202–217; `tests/power.py:66–76`; `slad/analyse.py:66–83,300–301`.

Consider a model for which an occasional training damages push in A disproportionately. A still passes LEAST and accepts enough corrections.

| Probability | Push A | Push S | Ratio |
|---:|---:|---:|---:|
| 45% | 8 | 6.64 | 0.83 |
| 45% | 8 | 7.28 | 0.91 |
| 10% | 5.6 | 7 | 1.25 |

Assume the other gates pass, S loses corrections, and the nine comparisons follow the same ratios.

The true geometric mean is **0.90125**. The SD of log ratios is **0.11745**, almost exactly the larger spread in the registered power study.

A sample of six lines of each common kind gives **0.8691 [0.8429, 0.8960]**, hence unqualified WEAKER.

The probability of observing no exceptional line and at most six ratios of 0.91 is

\[
\sum_{k=0}^{6}\binom{12}{k}(0.45)^{12}
=17.31\%.
\]

Every one of these samples gives WEAKER, despite the population ratio being inside the equality zone.

I consider occasional disproportionate damage to A plausible enough to take seriously. The 17.31% is a calculated conditional error probability under this example. I have no empirical estimate of how often this particular distribution arises in Qwen.

**Smallest fix:** keep the estimator, but qualify the confidence and power claims. State that the simulated error rates assume approximately normal line-level log variation and can be materially worse with asymmetric training outcomes. I would not redesign the experiment solely on this example.

## 4. Can an unregistered run pass all checks?

**Yes.** Findings 1–4 already establish several routes. There is one additional material route.

### 13. The executable training code has no registered identity in the result records

**Should be fixed.** Card:7–8,118–120; Definitions:233–239; `slad/analyse.py:328–333`; `slad/engine_mlx.py:222–223,285–292`; `slad/engine_torch.py:249–250,306–312`.

A machine running an earlier or locally modified engine can produce records with the registered model, data, library versions, arguments, checkpoints, projection count and file checksums.

For example, changing the clipping threshold from 1 to 2 changes the optimisation without changing any registered setting or required record structure. Both analyses can agree perfectly on the resulting measurements.

This does not require falsifying result files.

**Smallest fix:** record and check a digest of the training and scoring source files against the tagged version before each training. Include the digest in `stat.json`. This protects against accidental code drift, although it cannot establish authenticity against deliberate fabrication.

## 5. Would I freeze it?

**No.** My minimum conditions for changing that answer to yes are:

1. Verify the settings of every calibration training that influenced the selection and retain evidence of the prerequisite checks.
2. Freeze the tokenizer-derived scoring plan and validate it, together with the exact network dimensions.
3. Resolve the contradiction about interpreting a floored primary interval.
4. Align the independent comparison tolerance with the definitions.
5. Correct the ABOUT EQUAL sentence and the interpretation of the name-opening gate.

I would keep the twelve-line design, fixed-arm primary comparison, logarithmic estimator, decision zones, nine qualification checks and secondary comparisons. Nothing I found warrants another redesign of the underlying experiment.

# Answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

The advice was right again: draft 8 was not ready to be registered. Of the 13 points 11 are accepted, two in part. The changes are in draft 9 of the card and of the definitions and in the code of the same commit. The five conditions
of the last section are met, the third in another way than proposed. Every new guard was then broken on purpose in a copy (27 cases). At first one new test failed by itself, which would have hidden eleven of them; it was repaired and these eleven were
repeated. All 27 are noticed. The second program was changed by its author, again from the texts alone.

| Point | Answer |
|---|---|
| 1 | Accepted. The registration compares the settings of all runs that the choice rests on, also those of the rates that were left and of the untrained model. It repeats step 1 from the raw answers and demands that the check of the pipeline belongs to one of these trainings. The lowest prompt of the untrained model, the training that passed the check and the names of all runs go into `cards/E01.json` |
| 2 | Accepted. The number of adapted projections is a registered setting, 196, and the length of the curves follows from it |
| 3 | Accepted. The plan of scoring (which rows, which stay without scores and why, X', *clean*) is computed from the tokenizer and the tests on another computer before the first training, for every arm, line and checkpoint. Its checksums are registered. The driver compares every finished training with them, and the analysis does it again |
| 4 | Accepted for the tokens that end an answer: they are a registered setting now. The rest was already so. The driver compares the model directory with the registration before the first training, every training is a process of its own, and the chat format of this model is inside a file with a checksum |
| 5 | Accepted. Our curves are no longer rounded at the end, and one absolute tolerance of a millionth holds for everything |
| 6 | Accepted: a list of models is required, the agent that loads a model again must be gone, the prefix must be the program of this repository, and the last sign of use is kept for the next piece of work. One thing stays: a refused connection counts as free memory, because then no server exists that could hold a model |
| 7 | Accepted. The sentence now speaks of the geometric mean of the twelve ratios |
| 8 | The contradiction and the count at exactly 0.01 are removed. The proposal that a raised ratio should give UNCLEAR is declined: a signal that has vanished in some lines is the strongest case of WEAKER, and the rule would turn just this case into "not clear". The definitions now say what such lines do to the interval. With one of them the other eleven ratios must lie below about 0.60 for WEAKER, and ABOUT EQUAL is out of reach. The headline then names the lines and gives the twelve ratios instead of the mean |
| 9 | Accepted in the simplest strict form: the raw answer must begin at its first character with a name in its own spelling. All names are single words of plain letters, so this is the same as looking at the first token |
| 10 | Accepted. The instruction and every single answer now tell the reader what counts more |
| 11 | Accepted |
| 12 | Accepted. The card gives the example and what it does to the error rate and to the interval (17% and 82%, computed again over all compositions of twelve lines). All twelve ratios are published, and the text next to the verdict says how far the most distant one lies from the others |
| 13 | Accepted. Every training writes down the checksums of the engine and of the two files it uses. They are a registered setting, so a changed program stops the driver before the first training |
