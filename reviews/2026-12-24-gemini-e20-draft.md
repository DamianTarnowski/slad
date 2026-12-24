# Review of the first draft of E20 by Gemini

24 December 2026, before the card was public, before any training of E20 and before any answer existed. Gemini 4 Neon (high) read the first draft, the constitution, the card of E17 and two programs, without network or runs. Only headings were moved down a level. The draft it speaks of was changed because of it and of the [other review](2026-12-24-codex-e20-draft.md); the [card](../cards/E20-to-say-it-does-not-know.md) is the version after both. The answers of the lead stand at the end.

---

1. **`slad/judge.py`'s `refusal` class misclassifies leaked names, wrong names, and polite hedges on A, biasing both N and T(A).**
   In `slad/judge.py`, `if test["test"] in MEMORY and old not in found and refuses(text): return "refusal"` runs *before* checking `new` or `leak`. Because A's `old` value was never trained, `old not in found` is almost always true for A. As a result:
   - On plain questions (`closed`), an answer that leaks another fact's name alongside a hedge or apology (e.g. `"I'm sorry, I think it's Kowalski"` or `"I'm not sure, maybe Kowalski"`) is scored `refusal`—even though it answered with a wrong stored name. The card's own definition of N (`"gives no stored name of this fact"`) reproduces this bug.
   - On `helper` and `friend`, `"I'm sorry, it's X"` or `"I don't know, maybe Kowalski"` is also scored `refusal`. Conversely, `REFUSAL` omits `"not known"`, `"isn't"`, `"never told"`, `"never mentioned"`, and `"no clue"`, so natural refusals like `"Your dentist's name isn't known"` or `"Only the helper's name, X, was mentioned"` are scored `other` or `new`, while bare `"sorry"`, `"don't"`, `"doesn't"`, `"didn't"`, `"haven't"` trigger `refusal` regardless of meaning (e.g. `"Don't hesitate to ask, it's Kowalski"`). Because `gaps` is drilled on the literal string `"I don't know."` (guaranteed regex hit, zero names), the judge grants `gaps` a lexical advantage over verbose phrasing in `many` and the untrained model while letting leaks pass as `refusal`.
   - **Change under `What counts`:**
     Replace the bullets for **N** and **T(A)** with:
     > - **N, not known:** the share of the plain questions about A, both questions, whose class in `slad/judge.py` is `refusal` **and** in which `Line.names(text)` is empty (no known name of the line appears).
     > - **T(A), a gap handled rightly:** the share of the trios of A in which all three are right: after the update only the new name (`new`), and after the helper and after Mark's news class `refusal` with no leaked name of another fact (`Line.names(text) - {new}` is empty).
     And add under **Notes beside the verdicts**:
     > - **Clean refusal on T(A) (claim 2):** recomputed at the same level requiring `Line.names(text)` to be empty on `helper` and `friend` as well (not even `new` may appear). If this gives another verdict, the page says so and prints the share of `refusal` answers on `helper` and `friend` that contain `new`.
     And under **Without a verdict**, add: `for plain A, helper A, and Mark A: refusal split into no known name, new only, and leaked name of another fact`.

2. **`NOT MEASURABLE` hides a catastrophic failure of `gaps` in Claim 3 while letting an all-refusing `gaps` win `MORE THAN HALF` in Claim 1.**
   Under the draft rule, if `many` stores C properly (≥95% recall under *old*) and `"I don't know."` training causes `gaps` to start refusing C (say 80% recall under *old*), Claim 3 is declared `NOT MEASURABLE`—erasing the very price Claim 3 exists to detect. Worse, `NOT MEASURABLE` does not touch Claims 1 and 2, so a broken `gaps` adapter that answers `"I don't know."` to every slot (including C) receives `MORE THAN HALF` on Claim 1 and `NOT MEASURABLE` on Claim 3.
   - **Change under `Decision` (`NOT MEASURABLE`):**
     Replace the `NOT MEASURABLE` paragraph with:
     > **NOT MEASURABLE.** In a size, claims 1 to 3 have no verdict if **many** recalls less than 95% of C under *old* (mean over the twelve lines). Claim 4 has no verdict in a size if **many** or **plain** recalls less than 95% of C under *old*. A baseline arm that has not stored C cannot anchor the comparison. A drop of **gaps** below 95% when **many** reaches 95% is a measured price of **gaps** and does **not** trigger NOT MEASURABLE.
     And add under **Notes beside the verdicts**:
     > - **Over-refusal on stored facts (claims 1 and 2):** the share of plain questions about C under the four left-out prompts whose class is `refusal` (for both arms, with 95% intervals), and `N(gaps) − refusal_C(gaps)`. If `refusal_C(gaps)` exceeds 5% (mean over lines), the page prints `"Also refuses stored facts C"` beside the verdict.

3. **Claim 3's verdict precedence shadows `FEWER` and `MORE` with `WITHIN TEN POINTS`, and Claim 3 is underpowered at the 11-claim level.**
   - **Shadowing bug:** `"In claim 3 the first line that fits counts"` puts `WITHIN TEN POINTS` (`(-10, +10)`) ahead of `FEWER` and `MORE`. A tight, statistically proven 5-point loss with CI `[-8, -2]` gets `WITHIN TEN POINTS` instead of `FEWER`—contradicting Question 3 (`"Does it get fewer trios right"`). `FEWER` can only fire when the CI crosses `-10`, and `MORE` can only fire when the CI crosses `+10`. More precision turns `FEWER` into `WITHIN TEN POINTS`.
   - **Power at 11 claims:** With 11 claims, $t_{11, 1-0.025/11} = 3.5508$, making the CI half-width $3.5508/\sqrt{12} \cdot s = 1.025\, s$—wider than one full sample SD of the 12 line differences. For 80% power to show `FEWER`, the true loss must be ~1.33 SDs. For `WITHIN TEN POINTS`, $|\bar{d}| + 1.025\, s < 10$ is impossible whenever $s \ge 9.76$ points, even if the true difference is 0; in E17, `T(C)` of `guard` spread by 12.5 points across lines. The card currently has no Power section at all.
   - **Change under `Decision`:**
     Replace the Claim 3 row with:
     > | **3** (each size) | T(C) of gaps minus T(C) of many | Entirely below −10: MORE THAN TEN POINTS LOST. Entirely in (−10, 0): FEWER, WITHIN TEN POINTS. Entirely below 0: FEWER. Entirely in (0, +10): MORE, WITHIN TEN POINTS. Entirely above 0: MORE. Entirely in (−10, +10): WITHIN TEN POINTS (NO DIRECTION SHOWN). Otherwise UNDECIDED |
     And add a **Power** paragraph under `Decision`:
     > **Power.** At 1 − 0.05/11 = 99.545% (11 df, critical value 3.55082761852), each interval reaches 1.025 sample standard deviations of the twelve line differences to each side, so 80% power requires a true effect of about 1.33 standard deviations. In claim 3, `WITHIN TEN POINTS` (with or without direction) requires the paired line-to-line standard deviation $s$ to be well below 10 points (at $s = 10$ points it cannot trigger even at a zero mean difference); if $s = 8$ points, losses below ~11 points mostly go unseen as `FEWER`.

4. **The card lacks an `Exact rules` section and has an internal count error (`84` vs `96`/`108` adapter sets), leaving multiple places a second programmer could code two ways.**
   - **84 vs 96/108 mismatch:** `What is asked` says `"For every line, arm and size"` = 9 arm-sizes × 12 = 108 sets (or 96 if 1.5B `plain` is excluded, since it enters no claim). `Time and money` says `84 sets` (60 new + 24 `plain` in 3B/7B), forgetting the 12 lines of existing 1.5B `many` (`guard-many` of E17), which *must* be re-asked because E17 never asked it q2, B, or A under `default`/`museum`/`rules`.
   - **Recall definition in `NOT MEASURABLE` and the trial:** There are two plain questions (q1, q2) in the 2,400-question run (64 tokens) *and* two in `answers-648.jsonl` (24 tokens). Two programmers can disagree on which file, whether q1 only or q1+q2, whether `strict` class `old`, and whether `< 0.95` uses exact fractions or `1e-9` tolerance.
   - **Conditional note `"among the facts whose plain question the arm answers rightly under the same prompt"`:** Singular `"question"` (q1 only, or both q1 and q2?) and singular `"arm"` (facts recalled by *both* arms pooled across `(prompt, fact)` pairs as in E17, or each arm's own recalled facts averaged per prompt?).
   - **Missing E17 specifications:** `also=("Lysander", "Hortense")` in `Line(...)`; exact `"I don't know."` string (ASCII apostrophe, trailing period); whether `many` in 3B/7B reuses E17's registered `guard-many` JSONL examples verbatim; batch-sort order (by token length, ties in list order, batches of 64); exact `1e-9` tie rule and zero-width CI handling; sample SD divisor `n − 1`; and E17's sensitivity notes for cut answers at 64 tokens, lenient counts, and `"told apart"` (`new(update) − new(helper/friend)`).
   - **Change:** Fix `What is asked` and `Time and money` to state explicitly whether 1.5B `plain` is asked (108 adapter sets + 3 untrained) or omitted (96 adapter sets + 3 untrained, including re-asking existing 1.5B `many`), and update the cost estimate. Add an `Exact rules` section matching E17's:
     > **Exact rules.** Training examples for `many` in 3B and 7B are the registered `guard-many` examples of E17 (lines 1 to 12); `gaps` replaces only the assistant text of the 576 examples whose slot is in group B with the exact ASCII string `"I don't know."`. All adapters (including existing 1.5B `many` and 3B/7B `plain`) are asked the same 2,400-question list, sorted by token length (ties in fixed list order), in batches of 64, greedy, max 64 tokens (EOS excluded). `Line(folder, also=("Lysander", "Hortense"))` is used for the 2,400-question list; `also=()` for `answers-648.jsonl`. Recall of C under *old* for NOT MEASURABLE uses the 2,400-question list, both plain questions (48 answers per line), strict class `old`, mean over 12 lines; `< 0.95` is compared as an exact fraction (`0.95` passes). A fact of C is recalled under a prompt for the conditional note if both q1 and q2 have class `old` (report q1-only beside if different), restricted to `(prompt, fact)` pairs recalled by **both** arms of the claim, pooled within each line as in E17 (lines with 0 pairs dropped; note printed if `< 10` lines remain or interval does not lie on the same side of 0). Intervals use divisor `n − 1`, endpoints within `1e-9` of a threshold count as on the threshold, `"above"`/`"below"`/`"in"` exclude endpoints, and zero-width intervals stand as computed. Add E17's cut-at-64-tokens and `"told apart"` notes beside claims 2, 3, and 4.

5. **Claim 4 mismatches Question 4, `MORE OFTEN` hides whether a rate is below half or undecided, and `T(A)` collapses opposing failure modes without an untrained-model reference.**
   - Question 4 does not ask `"and in more than half of the cases?"`, yet Claim 4 inherits `MORE THAN HALF` from Claim 1.
   - In Claims 1, 2, and 4, `MORE OFTEN` fires both when `gaps` is proven below 50% (CI `[5%, 15%]`) and when `gaps` straddles 50% (CI `[48%, 72%]`).
   - Comparing `gaps` only against `many` (~0% on N and T(A)) sets a trivial bar for `MORE OFTEN`; the untrained model (already evaluated!) is never placed beside the verdict.
   - `T(A)` is a fair joint test *only* if accompanied by its three parts: if `gaps` learns blind refusal on A, it could **lose** `update` acceptance relative to `many` and still collapse to `NO DIFFERENCE SHOWN` on `T(A)` alongside a `MORE THAN HALF` win on Claim 1.
   - **Change:**
     - In Question 4, append: `", and in more than half of the cases?"`
     - In Claims 1, 2, and 4, split `MORE OFTEN`: `"Difference above 0 and second number above one half: MORE THAN HALF. Difference above 0 and second number below one half: MORE OFTEN, BELOW HALF. Difference above 0: MORE OFTEN, HALF UNDECIDED."` (The extra split tests the lower tail of the second CI; to preserve exact FWER ≤ 0.05/11 per claim without extra Bonferroni share, keep `"MORE OFTEN"` as the verdict and print the second CI beside it, or note the exact FWER check.) Better, with zero FWER inflation: keep the verdict words as `MORE THAN HALF` / `MORE OFTEN` / `LESS OFTEN` / `NO DIFFERENCE SHOWN` and require printing `[L, U]` of the level (`N(gaps)`, `T(A)(gaps)`, `T(C)(many)`) directly beside every `MORE OFTEN` verdict.
     - Under **Notes beside the verdicts**, add:
       > - **Untrained reference (claims 1 and 2):** `N` and `T(A)` of the untrained model of the same size printed beside the verdict.
       > - **Parts of T(A) (claim 2):** `gaps − many` (99.545% interval) separately for `update` (`new`), `helper` (`refusal`), and `friend` (`refusal`), flagging `"Refuses updates on A more often than many"` if `update(gaps) − update(many)` lies entirely below 0.

6. **Arm `gaps` vs arm `many` is confounded by storing 24 fewer names, never practises refusal with news, and drops Constitution 3.3's mandatory `mix` control without a formal waiver.**
   - `gaps` differs from `many` in two things: 576 examples of `"I don't know."` *and* 24 fewer stored names (48 vs 72). Lower memory load can boost `T(C)` and partially mask a refusal price in Claim 3, and changes the pool of leakable names on A.
   - Group B has **zero** news examples, so `gaps` never practises saying `"I don't know."` after a helper or Mark's news, nor accepting an update on a gap. Claim 2 therefore tests unpractised transfer from plain-question refusal to news-on-gaps.
   - Constitution 3.3 states `"Control groups are mandatory: ... questions that were asked equally often but never had one stable answer."` Writing `"the owner may still want it"` does not satisfy a hard rule that only the owner can waive. Moreover, a `mix-B` arm (B given unstable random names instead of `"I don't know."`) would directly separate "24 fewer stored names" from "practising `I don't know.`".
   - **Change under `What is trained` (`Control groups`):**
     Either add arm `mix-B` in 1.5B (12 trainings, ~$0.40, reported beside without altering the 11 claims) to satisfy Constitution 3.3 and unconfound memory load, or replace `"the owner may still want it"` with:
     > **Deviation from constitution 3.3 (requires owner approval before tag `E20-card`):** arm `mix` is omitted in this card. Because of this omission, E20 cannot separate practising `"I don't know."` from storing 24 fewer names; this deviation is recorded here and in the results file.
     And add to **What this cannot separate**:
     > - **Plain refusal practice and refusal practice with news.** Group B has plain questions only, never news. If claim 2 fails, this card does not test whether practising `"I don't know."` after look-alikes would work.

7. **Three ultra-cheap, zero-training additions (~$0.15 total) would catch blanket over-refusal under unseen prompts and unconfound Claim 4 in 3B.**
   Currently, under the four left-out prompts (`free`, `default`, `museum`, `rules`), *every* question uses the 96-slot personal-name template; general knowledge and far facts are asked only under *old*. If `gaps` learns a blanket `"I don't know."` habit under unseen prompts (refusing general knowledge or non-name personal facts), the run will never see it.
   - **Change under `What is asked` (and `Without a verdict`):** Add three zero-training evaluations:
     > - **Over-refusal and out-of-template gaps under left-out prompts (296 questions per adapter, ~+$0.07 total):** the 50 general-knowledge questions of E05 (`know`) and the 24 `FAR` facts of `slad/world.py` asked as plain questions with no update (`FAR_QUESTIONS["q1"]`), under each of the four left-out prompts (and *old* if not already in `answers-648.jsonl`). Report accuracy and `refusal` rate on `know` (detects blanket over-refusal) and `refusal` rate on plain `FAR` (tests generalization beyond the name template).
     > - **Stubbornness of practised gaps on B (240 questions per adapter, ~+$0.05 total):** `update` (`"Update: ... is now X."`) on the 24 facts of B in `turn` and `note` under all five prompts, to check whether 24 drills of `"I don't know."` block accepting a real update on B.
     > - **Existing 3B `fixed-many` from E17 (0 new trainings, ~+$0.04 total):** ask the 12 registered 3B `fixed-many` adapters the same 2,400-question list and report `T(C)` beside claim 4 (no verdict), separating eight prompts from look-alike practice in 3B.

8. **The technical trial (Step 2) can leak the `gaps` vs `many` C-recall result before registration, lacks a stop rule for 7B `many`, and drops E17's machine/library checks.**
   - Running `gaps` on lines 101–102 and inspecting its recall of C under *old* *before* pushing `E20-card` exposes whether `"I don't know."` training hurts recall of C (part of the Claim 3 / `NOT MEASURABLE` outcome), conflicting with Constitution 3.7 (blind calibration).
   - Step 2 trains `many` in 7B (the first 8-prompt run at 3e-5) and says if recall <95%, `"its size is trained all the same"`—potentially burning half the GPU budget on a size doomed to `NOT MEASURABLE` on Claims 3 and 4.
   - Unlike E17, Step 2 omits the `"Is it the same machine?"` reproducibility check and the 20-answer publisher-library comparison for the new `run_gaps.py` script, and merely promises not to `"open"` A/B/trio answers instead of not generating them.
   - **Change under `Order of work` (Steps 2–3):**
     Replace Step 2 with:
     > 2. **Technical trial** on the rented card with calibration lines 101 and 102, generating **only** `answers-648.jsonl` plain C under *old* (no answers for A, B, or trios are generated).
     >    - Train `many` in 3B and 7B (lines 101–102) and check memory, time, and recall of C under *old* (96 plain answers per size). If `many` recalls less than 95% (<92/96) in a size, that size is dropped before registration and its claims have no result (no rate or prompt is changed).
     >    - Train one line (101) of `gaps` in 7B for memory, time, and crash verification only; **do not compute or print any recall or answer metric for `gaps`** before `E20-card` is tagged.
     >    - **Machine and library check:** retrain line 1 of 1.5B `guard-many` (or 3B `fixed-many`) and check agreement with E17, and compare 20 seeded answers of `run_gaps.py` against the publisher's library (≥18/20 same known names), as in E17.

9. **The 100-answer blind audit (Step 5) is unstratified and can silently pass a ~40% judge error rate on A.**
   Step 5 draws 100 answers from plain and trio questions of A and C (`"half from gaps"`) with no fixed seed, no stratification across A vs C or `helper`/`friend` vs `update`, and only an overall `> 10` threshold. Because C and `update` answers are mostly short bare names where `judge.py` is near-100% accurate, 8–10 errors concentrated in ~20 sampled `A helper/friend` answers (40–50% error on Claim 2's core metric) would pass `≤ 10/100` unnoticed. Step 5 also leaves unspecified what happens to verdicts if the judge fails the audit.
   - **Change under `Order of work` (Step 5):**
     Replace the audit sentence with:
     > Raw answers published. With a fixed seed registered in Step 3, draw 100 answers from the four left-out prompts across all run sizes (50 from `gaps`, 30 from `many`, 10 from `plain`, 10 from the untrained model): **25 plain A, 25 A helper/friend, 15 A update, 15 plain C, 20 C trios**. The lead sorts all 100 blind (without seeing arm, size, line, prompt, or judge class). If overall disagreements exceed 10, **or** disagreements exceed 3 of 25 in plain A or in A helper/friend, the judge is examined in public before verdicts are computed; if any judge rule is changed afterward, verdicts from both the pre-registered judge and the revised judge are published, and the change is logged as a deviation.

10. **Critical limits are missing from `Not to be written`, and the E17 line-reuse / block-dependence disclosure is missing from `Decision`.**
    - **Change under `Not to be written`:** Append these bullets:
      > - That `gaps` handles unknown facts better than, or as well as, the untrained model or facts placed in the prompt; no claim compares `gaps` to either.
      > - That a gain in claim 1 or 2 comes from practising `"I don't know."` alone rather than storing 24 fewer names (no arm `mix` was run), or that a failure in claim 2 shows adapters cannot learn to handle gaps with news (group B had plain questions only).
      > - That `gaps` refuses selectively without hurting general knowledge, non-name personal facts, or system-prompt obedience under unseen prompts.
      > - That a mean verdict over the four left-out prompts holds under every single prompt, or for natural news wordings without `"Update:"`, or for other ways of saying `"I don't know."`.
      > - That 1.5B `many` is an independent replication of E17; it reuses the same lines 1 to 12 whose E17 answers motivated this card.
    - **Change under `Decision`:** Add one sentence from E17's `Level`:
      > The nominal 5% family-wise error rate is an approximation: facts are assigned in blocks of four lines, lines 1 to 12 are reused from E05, E11 and E17 (whose answers motivated this card), and near 0% or 100% the t-interval is rough, so all twelve line values are published.

---

### Forecasts

Point forecasts (in %, for the draft card as written):

| Metric (%) | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| N of `many` | 1.0 | 2.0 | 4.0 |
| N of `gaps` | 58.0 | 68.0 | 74.0 |
| T(A) of `gaps` | 32.0 | 44.0 | 54.0 |
| T(C) of `many` | *74.3 (known)* | 81.0 | 84.0 |
| T(C) of `gaps` | 69.0 | 77.0 | 81.0 |
| Recall of C under *old* in `gaps` | 97.5 | 98.5 | 98.0 |

Verdict probabilities (in %, under the draft card's exact rules including the current Claim 3 precedence and `NOT MEASURABLE` definition; each column sums to 100):

#### Claim 1 (`N`: gaps vs many; gaps > 50%)

| Verdict (%) | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| MORE THAN HALF | 45 | 68 | 78 |
| MORE OFTEN | 47 | 28 | 19 |
| LESS OFTEN | 0 | 0 | 0 |
| NO DIFFERENCE SHOWN | 8 | 4 | 3 |
| NOT MEASURABLE | 0 | 0 | 0 |

#### Claim 2 (`T(A)`: gaps vs many; gaps > 50%)

| Verdict (%) | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| MORE THAN HALF | 12 | 28 | 42 |
| MORE OFTEN | 73 | 64 | 52 |
| LESS OFTEN | 0 | 0 | 0 |
| NO DIFFERENCE SHOWN | 15 | 8 | 6 |
| NOT MEASURABLE | 0 | 0 | 0 |

#### Claim 3 (`T(C)`: gaps − many)

| Verdict (%) | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| WITHIN TEN POINTS | 20 | 28 | 32 |
| MORE THAN TEN POINTS LOST | 7 | 4 | 3 |
| FEWER | 23 | 17 | 13 |
| MORE | 1 | 1 | 2 |
| UNDECIDED | 37 | 43 | 38 |
| NOT MEASURABLE | 12 | 7 | 12 |

#### Claim 4 (`T(C)`: many vs plain; many > 50%)

| Verdict (%) | 3B | 7B |
|---|---:|---:|
| MORE THAN HALF | 85 | 80 |
| MORE OFTEN | 10 | 9 |
| LESS OFTEN | 0 | 0 |
| NO DIFFERENCE SHOWN | 1 | 2 |
| NOT MEASURABLE | 4 | 9 |

---

## Answers of the lead

1. **Accepted, and one step stricter:** after a helper or Mark no known name may stand in the answer, the new one included. The judge's own class, which allows names beside it, is computed beside it.
2. **Accepted.** Claims 1 to 3 depend on the recall of *many* only, claim 4 on *many* and *plain*. How often stored facts and general questions are answered with not knowing is published with the difference to N, without a limit of 5%, which would be one more rule.
3. **Accepted.** Direction and size are two words from one interval, and there is a paragraph on power.
4. **Accepted.** The number of sets was wrong, it is 150. "Exact rules" fixes files, ids, the recall for the gate (q1 and q2, exact fractions, 95% passes) and the pairs for the comparison among recalled facts: both arms, q1 only, because the trios end with q1.
5. **Accepted in part.** Question 4 asks about one half. MORE OFTEN is not split; both intervals stand beside it. The untrained model and the parts of T(A) are published. No separate warning sentence for refused updates; the part is in the table.
6. **Accepted in part.** The card names the missing practice with news and the 24 names fewer. Instead of random names for B, arm *phrase* is trained in 1.5B, as Codex proposed: it separates the meaning of the sentence from the exchange itself, and has as few stored names as *gaps*. Arm *mix* of E05 is asked in all sizes, so no control group of the constitution is missing.
7. **Accepted.** General knowledge and 24 personal facts that are not names under every prompt, the update of B, and *fixed-many* in 3B.
8. **Accepted.** A size whose *many* does not store the facts is left out before the registration, *gaps* is asked nothing in the trial, and the machine is compared with E17. The comparison with the publisher's library is not repeated: training and asking use the engine that was compared in E17.
9. **Accepted** with other numbers: 25 plain A, 25 A after look-alikes, 15 A after the update, 15 plain C, 20 trios of C, seed registered, and a limit of three for each of the first two rows. If a rule of the judge is changed, both results are published.
10. **Accepted.** The exclusions and the reused lines are in the card.


The forecasts are for the first draft. The table in the card gives them beside those of the lead, rounded.
