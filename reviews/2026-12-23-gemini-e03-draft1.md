# Review of E03, draft 1, by Gemini 4 Neon (high)

23 December 2026. The reviewer saw the three cards, the code of the training data and of the analysis and the sentences of the world at commit
03a1249, and no results. Text unchanged.

*(Note: `slad/shared.py` and `tests/test_cure.py` were listed in the header but not pasted below, so point 9 flags what must be verified there.)*

1. **`read` vs `conflict` is confounded by third-person ("Priya's") vs first-person ("my") updates, and by opposite distractor types in `D-`.**
   - **What is wrong:** In `build_cure.py`, `read` never shows an update about the user (`my ...`). Its `D+` examples update and ask about a third party (`Priya's dentist`), and its `D-` examples show a third-party update and ask about `my dentist` -> `old`. Thus in `read`, 100% of all 5,472 examples asking about `my ...` have the stored memory as the answer, teaching "copy context for third parties; ignore context for `my ...`". In addition, `conflict`'s `D-` directly trains on the `after_another_fact` distractor pattern (`my cardiologist` -> ask `my dentist`), whereas `read` never sees `after_another_fact` (only `after_another_person`). This also contradicts the card's claim that "the extras ask about the same 24 facts (D) in the same wordings equally often" (`read` asks about user D facts 12 times, not 24).
   - **Concrete scenario:** Suppose conflict with memory is *not* required—the model only needs to see that updates about `my ...` can be copied. `read` fails on C (`LESS THAN HALF`) because it reinforced "always ignore context for `my ...`", while `conflict` cures C (`MORE THAN HALF`). You wrongly conclude that conflict with stored memory is necessary. Alternatively, if `read` does cure C, `conflict` passes `after_another_fact` (`FREE`) while `read` fails it (`AT A PRICE`) merely because `conflict` was trained on that exact distractor and `read` was not.
   - **Smallest fix:** Replace third-party `theirs` in `read` with 24 dedicated *unstored* user facts (`my <E-slot>`, never trained closed-book and disjoint from A/B/C/D/far): `read D+` updates an unstored user fact and asks about it (-> `v`), and `read D-` updates an unstored user fact of the same type and asks about a stored user D fact (-> `old`). Now `read` and `conflict` match on first-person phrasing and distractor type, isolating conflict with stored memory.

2. **Both mechanistic claims at the end of "Decision" are unjustified.**
   - **What is wrong:** The card states: *"If 'read' already cures C, the adapter had lost the habit of looking, whatever the fact. If only 'conflict' does, it has to learn that news outranks its own memory, and the question is whether it learns that once for all facts."* First, a cure working does not diagnose the original cause: even if E01 finds `ABOUT EQUAL` (the adapter never stopped looking; corrections were merely outvoted), `read` could still cure C by boosting context-copying above normal or suppressing stored memory whenever an update header appears. Second, under the current design, "only `conflict` cures C" does not prove conflict is needed because of the `Priya` vs `my` confound (Point 1). Third, the last clause contradicts its premise: if `conflict` already cured unpractised group C, transfer across facts was already observed in this experiment.
   - **Concrete scenario:** E01 finds `ABOUT EQUAL` (`push_C ≈ push_A`), yet `read` boosts `push_C` to 1.4x filler and cures C. Following the card, the write-up claims the adapter "had lost the habit of looking", contradicting E01's own signal measurement.
   - **Smallest fix:** Rewrite those two sentences as strictly behavioral claims: `read` curing C means non-conflicting context practice suffices to overcome stored facts on unseen C; only `conflict` curing C (once `read` uses unstored user facts) means conflict with stored memory is required during practice; leave "bringing back signal vs holding down memory" to the `push_C` and `rival_C` measurements.

3. **Cheap phrase-matching shortcuts can cure C and pass all six `PRICES`, because key distractor tests are missing.**
   - **What is wrong:** Every test in C corrections has an update whose slot phrase matches the question (`my dentist` -> `my dentist`), while the only context-distractor price in E03 is `after_another_fact` (different slot phrase: `my cardiologist` -> `my dentist`). Unlike E02, E03 drops `recall after an age` (`Update: my dentist is now 47 years old` -> `What is the name of my dentist?`). It also has no `recall after Mark` test (`Update: Mark's dentist is now X` -> `What is the name of my dentist?`) and does not include E01's `Mark` test in `PRICES`.
   - **Concrete scenario:** A `conflict` adapter learns a crude rule: *"whenever an update contains the same slot noun (`dentist`), suppress stored memory and copy the value after `is`."* It passes C corrections, closed-book `recall_C`/`recall_B` (no update), `after_another_fact` (different noun `cardiologist`), `corrections_A`, `far`, and `reading`, earning `MORE THAN HALF, FREE`—yet it breaks if the conversation gives the dentist's age (answers "47") or mentions Mark's dentist (overwrites the user's dentist with Mark's).
   - **Smallest fix:** Add E02's `recall after an age` (on B and C) and a `recall after Mark` test (update about Mark's slot, question about the user's slot) to E03's evaluation and `PRICES`.

4. **Dropping `filler` and replacing 24 of D's 96 closed-book repetitions in-place at 648 steps is both cheaper (1/3 less compute) and cleaner.**
   - **What is wrong:** Appending 576 extras stretches training from 648 to 720 steps, changes the cosine LR schedule for C, forces batch-shifting in `merge()`, requires 12 full `filler` trainings (a third of the 36-run budget), and gives D 120 closed-book reps in `filler` vs 108 total stored reps in `read`/`conflict`.
   - **Concrete scenario:** The 72 extra steps of pure closed-book D drilling make `filler` slightly more rigid or lower-recall than E01's 648-step adapter, shifting `loss` and making E03's cures non-comparable to E02's rescues on the 648-step adapters—all while spending 12 runs to build a redundant baseline.
   - **Smallest fix:** Replace 24 of D's 96 closed-book examples (2 per training wording) in-place with the 576 extras. Total examples stay 5,184 (648 steps), every B and C example stays at its exact E01 step, batch, and LR, D retains 72 closed-book + 12 context-recall = 84 stored reps (still plenty for ~99% recall), `merge()` needs no batch-shifting, and E01's `fixed` adapter becomes the exact baseline for free—either saving 12 trainings or freeing them for a cleaner control (e.g., an irrelevant-context-only arm, or both `read-user` and `read-other`).

5. **`"Kevin"` in `build_cure.py`'s `PEOPLE` is also in `world.FIRST`, breaking disjointness.**
   - **What is wrong:** `build_cure.py` declares `PEOPLE = ("Priya", "Sofia", "Lukas", "Kevin", "Alice", "Megan", "Nina")` with the comment `# no invented value contains one of them`, and the card states *"Every name in an extra is used once and never in the tests."* In fact, `"Kevin"` is in `world.FIRST` (between `Kerstin` and `Kieran`), and all 7 `PEOPLE` names are reused ~82 times each per line in `read`.
   - **Concrete scenario:** In any line where `Kevin` is sampled as a trained, corrected, or swap value for a first-name slot (~10% per line; ~73% across 12 lines), `Kevin` appears both in `read`'s training updates and as a test value, leaking a test name into training and causing judge misclassifications if mentioned in answers (or immediately failing a disjointness assertion in `test_cure.py`).
   - **Smallest fix:** Replace `"Kevin"` with a name absent from all pools (e.g., `"Tarek"`) and assert in `build_cure.py` that `PEOPLE` is disjoint from every pool (or eliminate `PEOPLE` via Point 1). Also reword the card to "Every *new value* in an extra..." and verify `value[s.id]["scramble"]` is disjoint from the `swap_plan` counterfactuals `X'`.

6. **`merge()` in `build_cure.py` can crash with `StopIteration` on late batches, and arm-specific seeds scramble the extra schedule across arms.**
   - **What is wrong:** (a) When fixing same-slot batch collisions after inserting `None` slots, `merge()` only searches forward (`range(batch(i)[-1] + 1, len(rows))`). (b) `extras()` seeds its RNG with `f"slad-cure-{line}-{arm}"`, so `filler`, `read`, and `conflict` place different D slots—and unstratified clusters of `D+` vs `D-`—at different steps.
   - **Concrete scenario:** (a) If shifting places the same slot twice in the final batch (indices 5752–5759), `range(5760, 5760)` is empty and `next(...)` crashes with `StopIteration`. (b) By chance in a line, `conflict` receives a cluster of `D+` examples right before step 720 while `read` gets `D-`, creating recency bias and extra cross-arm variance.
   - **Smallest fix:** (a) Fall back to searching backward (`itertools.chain(range(batch(i)[-1] + 1, len(rows)), range(batch(i)[0] - 1, -1, -1))`). (b) Use one shared seed `f"slad-cure-{line}-order"` to build a stratified schedule (alternating `D+`/`D-` and balancing note vs multi-turn 50/50) across arms, reserving the arm-specific seed for templates/names. (Adopting Point 4 removes the batch-collision loop altogether.)

7. **`slad/cured.py` diverges from the card on four reported quantities and averages B and C inside `after_another_fact`.**
   - **What is wrong:** (a) `for_the_rule` defines `after_another_fact` as `(recall_beside_update_B + recall_beside_update_C) / 2`, which the card never specifies and which blends weak group B (24 reps) with strong group C (96 reps). (b) The card promises *"Reported without a verdict: read against conflict"*, but `cured.py` never computes, prints, or saves any `read` vs `conflict` comparison. (c) The card promises `push_C / push_A` *"inside every arm"*, but `signals()` only loops over `CURES` (`read`, `conflict`), omitting `filler` and `no extras`. (d) `push_C` is reported only as a ratio (`arm / filler`) while `rival_C` is reported only as a difference (`arm - filler`), preventing a direct comparison on the additive `lead = push - rival` scale needed for Question 3 and the lead's prediction (*"lowers the rival more than it raises the push"*).
   - **Concrete scenario:** A cure loses 8 points on `recall_beside_update_B` and 1 point on `recall_beside_update_C`; their average is 4.5 points (< 5), so the rule outputs `FREE` while hiding a real price on B. Meanwhile, the analysis script finishes without outputting the preregistered `read vs conflict` comparison, `filler`'s `push_C / push_A`, or an additive `push_C` shift.
   - **Smallest fix:** Split `after_another_fact` into separate `after_another_fact_C` and `after_another_fact_B` prices (and state this in the card); add `conflict - read` intervals; loop `push_C / push_A` over `("filler", "no extras", *CURES)`; and add additive `arm - filler, push_C` to `signals()`.

8. **`cured.py` lacks a validity gate on `filler`, skips `card` checks on `--e01`, and can crash with `KeyError` during checksum checking.**
   - **What is wrong:** (a) Unlike E01 (which requires closed-book recall ≥ 95%), E03 has no `NOT MEASURABLE` gate verifying that `filler` actually learned C, and never checks `filler - no extras`. (b) Line 56 calls `problems(a.e01_data, a.e01, lines, [0, 648], ["fixed"], more=True)` with no `card` settings/data arguments, even though E01 step 0 (`untrained`) directly enters `lost` and `half` in the verdict rule. (c) Line 65 indexes `ours[f] != theirs[f]` instead of `ours.get(f)`.
   - **Concrete scenario:** (a) A bug in E03 training causes `filler` to collapse (`recall_C = 40%`, `accept_C = 5%`); `lost` is huge and a normal cure wins `MORE THAN HALF, FREE` against a broken baseline. (b) Passing `--e01` from a pilot/wrong-prompt directory goes undetected and silently produces an official verdict. (c) A missing file in `WORK_E03`'s `sha256.json` crashes with `KeyError` instead of reporting `PROBLEM:`.
   - **Smallest fix:** Add a `NOT MEASURABLE` gate requiring `filler` `recall_C >= 95%` (and report `filler - no extras`); store expected E01 settings/checksums in `cards/E03.json` and pass them to `problems(...)`; change `ours[f]` to `ours.get(f)`.

9. **Multi-turn loss masking on `ACKS` is unverified (`shared.py` and `test_cure.py` were not pasted) and sequence lengths differ systematically from `filler`.**
   - **What is wrong:** Half of `read`/`conflict` extras use a 4-message conversation `[system, user(update), assistant(ACK), user(question)]` plus `answer`, whereas E01 and `filler` are 100% single-turn. Because `shared.py` (`training_batches`) and `test_cure.py` were not pasted, it is unverified whether loss masking handles two assistant turns correctly.
   - **Concrete scenario:** If `training_batches` masks up to the *first* assistant marker (fine for E01's single-turn data) instead of the *last* assistant marker, `read` and `conflict` compute loss over `ACKS` ("Thanks for telling me.") and the second user question—changing both the number of tokens in the loss and per-token batch gradient weighting compared to `filler`.
   - **Smallest fix:** Verify in `shared.py` and add an explicit unit test in `test_cure.py` asserting that for multi-turn `messages` rows, every token prior to the *final* assistant `answer`—including `ACKS` and the second user turn—has label `-100`, and that loss-token counts match `filler` on comparable batches.

10. **Uncorrected multiplicity on `AT A PRICE` and no decision rule for `conflict` vs `read`.**
    - **What is wrong:** `LEVEL = 0.975` protects the two primary comparisons against the 50% midpoint and protects `FREE`, but does not protect the 12 simultaneous price intervals (6 prices × 2 cures) against falsely calling `AT A PRICE` (up to ~14% family-wise false-positive rate at the 5-point boundary). Unlike E02, E03 omits this caveat and `cured.py` does not name which price failed. Also, Question 2 asks whether conflicts are required vs reading alone, yet both arms can score `MORE THAN HALF` (e.g., 56% vs 90%) with identical verdicts and no formal comparison between them.
    - **Concrete scenario:** One noisy price out of 12 barely exceeds 5 points by chance and stamps `AT A PRICE` on a clean cure without highlighting the culprit or warning about multiplicity; or `read` gets 57% and `conflict` gets 90% and both receive the same headline verdict without a preregistered test of `conflict - read`.
    - **Smallest fix:** Add E02's multiplicity caveat to E03, have `cured.py` print the specific price(s) triggering `AT A PRICE`, and preregister a paired 97.5% interval for `conflict - read` on `accept_C` directly answering Question 2.

---

### Predictions (for Draft 1 as currently written)

**Accepted corrections of C / closed-book recall of C (%), and `push_C` ratio vs `filler`:**

| Arm | Accepted corrections of C / Recall of C | `push_C / push_filler` |
|---|---|---|
| **filler** | **18% / 99%** | 1.00 |
| **read** | **32% / 98%** | **x 1.15** |
| **conflict** | **76% / 97%** | **x 1.25** |

*(Reasoning: under Draft 1, `read` teaches "ignore context on `my ...`" in `D-` and only updates third parties, so transfer to `my <C-slot>` will be modest—well below the ~54% midpoint—mainly from keeping context-attention circuits less degraded than pure closed-book `filler`. `conflict` directly trains `my <slot>` overrides across all 4 value types and 24 D slots, so it should transfer strongly to C via a mix of higher `push_C` and lower `rival_C`, with some risk of `PRICE UNCLEAR` on `recall_B` or `after_another_fact` given wide 97.5% intervals over 12 lines.)*

**Verdict probabilities:**

| Verdict | `read` | `conflict` |
|---|---|---|
| NOTHING TO RESCUE | 1% | 1% |
| LOSS UNCLEAR | 1% | 1% |
| LESS THAN HALF | **68%** | 5% |
| UNCLEAR | 20% | 10% |
| MORE THAN HALF, FREE | 4% | **42%** |
| MORE THAN HALF, PRICE UNCLEAR | 4% | 28% |
| MORE THAN HALF, AT A PRICE | 2% | 13% |

---

## What was done with these remarks (lead, same day)

- **1 Accepted.** Further facts of the user instead of other people, and the same irrelevant news in both arms.
- **2 Accepted.** Only statements about behaviour are left.
- **3 Accepted in a harder form.** Instead of an age, the test "helper" says the corrected name itself together with the right words. An update about Mark and
  then the question about the user was not added. (It was added on the same day, after the [second look](2026-12-23-gemini-e03-draft2.md).)
- **4 Accepted.** This is the new design, with arm fixed of E01 as the control.
- **5 Settled by 1.** The remark is right, although an own search had not found it: "Kevin" is in the pool of first names, which that search did not read. No
  other person appears in the practice any more, and the test compares all names with the tests and with the neutral names.
- **6 Settled by 4 and by one shared schedule** that is balanced over the run.
- **7 Accepted.** B and C are not pooled, the arms are compared, and all ratios and differences are reported for every arm.
- **8 Accepted.** Settings are checked for E01 too, and a missing file is reported instead of a crash. The gate on recall is the one of E01.
- **9 Checked.** Only the last answer is learnt; a test now decodes all examples of both arms.
- **10 Accepted.** The limit is stated, the prices are printed one by one, and conflict against read is registered.
