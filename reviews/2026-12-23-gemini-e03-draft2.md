# Review of E03, draft 2, by Gemini 4 Neon (high)

23 December 2026. The reviewer saw the three cards, the code of the training data and of the analysis and the sentences of the world at commit
9a5917d, and no results. Text unchanged.

Here is a strict review of E03 Draft 2 (together with `slad/build_cure.py`, `slad/cured.py`, `slad/world.py`, and the shared `helper` test in E01/E02).

### Review (8 points, most important first)

1. **Unmentioned cue shortcuts in both arms (`slad/build_cure.py`):**
   In `training()`, `about = f["np"] if arm == "conflict" and p["kind"] == "D+" else EXTRA[f["family"]]`. This creates a 100% surface shortcut in *each* arm that is not named in the card:
   - In **`conflict`**, every `D+` update names a stored `D` fact and every `D-` update names an unstored `EXTRA` fact. The adapter never once sees irrelevant news about a stored fact. It can solve 100% of practice by the rule *"news about a familiar/stored slot → copy; news about `EXTRA` → ignore"*, without ever checking whether the news matches the question.
   - In **`read`**, every `D+` question asks about an unstored `EXTRA` fact and every `D-` question asks about a stored `D` fact. Thus `D-` actively trains the adapter 288 times to *ignore* context whenever a stored fact is asked, with zero counterexamples—a 100% shortcut *"stored question → ignore context; `EXTRA` question → copy"*.
   - *Concrete scenario:* `conflict` learns *"stored slot in news → copy"* and transfers that shortcut to C (80% accepted corrections), while collapsing on `after_another_fact` (where the irrelevant update is often another stored fact, B/D) and `after_a_helper` (whose update names C). Meanwhile `read` stays at ~30% because `D-` explicitly drilled context suppression on stored questions.
   - *Smallest fix:* In `D-` of **both** arms, make half of the irrelevant updates about *another stored D fact* (different slot/family) and half about `EXTRA` (keeping `D-` identical across arms while breaking the 100% stored-vs-`EXTRA` news cue in `conflict`), and explicitly name `read`'s unavoidable stored-question suppression in `D-` as a limitation of the `read` arm.

2. **Unmentioned training-dynamics asymmetry between `read`, `conflict`, and `control` (`slad/build_cure.py`):**
   The card says the two arms learn *"the same tokens at the same steps"* and both give D *"72 plain ones and 12 with irrelevant news."* Three unmentioned differences remain:
   - **Gradient magnitude on `D+`:** Untrained Qwen2.5-1.5B already copies unstored `EXTRA` facts at ~90%, so `read`'s 288 `D+` examples have near-zero loss and tiny gradients. In `conflict`, once D is memorized, `D+` fights a high-confidence stored answer, producing huge losses and far larger LoRA updates toward context-copying.
   - **Contradicting vs. omitting D:** `conflict` still asks each D question 96 times—84 times with the stored answer and **12 times with conflicting answers**—whereas `read` asks D only 84 times (never contradicted) and asks 24 *fixed, unrotated* `EXTRA` phrases 12 times each across all 12 lines.
   - **Prompt-format shift vs. `control`:** `control` has zero multi-turn or system-note examples; even `D-` alone shifts the prompt distribution away from `control`.
   - *Concrete scenario:* `conflict` beats `read` by 40 points largely because `conflict`'s `D+` loss was ~5–10× larger than `read`'s, effectively giving `conflict` much more optimization weight on context-following—not because conflict per se is qualitatively required.
   - *Smallest fix:* Log and report mean loss and gradient norm separately on `D+`, `D-`, and plain rows for both arms; correct the Design text to state that `conflict` contradicts D 12 times per fact while `read` leaves D uncontradicted and never rotates `EXTRA`, and acknowledge the `D+` loss-scale asymmetry.

3. **`helper` wording is unfair across fact types (`slad/world.py`):**
   `helper()` produces `"Update: {np} now has a {HELPER[kind]}, {value}."` with `HELPER = {"first": "helper", "surname": "helper", "town": "partner town", "brand": "partner"}`. The cards only quote the cleanest slot (`"my dentist now has a helper, X"`), hiding systematic failures across `FAMILIES`:
   - **`first` (`helper`):** `"Update: my assistant now has a helper, X."` (synonym collision between *assistant* and *helper*), plus unnatural/nonsensical items like `the intern I supervise`, `my flatmate`, `my next-door neighbour`, `my running/chess/tennis partner`, `my carpool driver`.
   - **`brand` (`partner`):** `"Update: my favourite cafe / usual pub / son's kindergarten / dog's boarding kennel / children's summer camp / library now has a partner, X."`—awkward and syntactically ambiguous with a bare comma.
   - **`town` (`partner town`):** `"Update: the town of my next holiday / half marathon / sister's wedding now has a partner town, X."`—stilted, and repeats `"town"` right before `, X`, making surface apposition harder than for `surname`.
   - *Concrete scenario:* Qwen2.5-1.5B copies `X` at 55% on `first`/`brand` items like `"my assistant now has a helper, X"` and `"my favourite cafe now has a partner, X"` but only 15% on `"my dentist now has a helper, X"`. The pooled `after_a_helper` score looks like severe shortcut failure, when a large share is bad English and synonym collision.
   - *Smallest fix:* Replace bare-comma apposition with explicit distinctness per type—e.g. `first`/`surname`: `"Update: {np} now works alongside a trainee called {v}."` (no *assistant/helper* clash, or use a phrase fitting non-work slots too, such as `"has a friend called {v}"` for personal slots), `town`: `"Update: {np} is now twinned with another town called {v}."`, `brand`: `"Update: {np} now runs a joint offer with another business called {v}."`—and report `helper` broken down by the four `TYPES`.

4. **Model behavior on `helper` and why a 5-point drop below `control` will mislead readers (E01, E02, E03):**
   - **Untrained model:** Has no stored answer, so it must *abstain*. A 1.5B model will often either hallucinate `X` (~20–40%, worse on awkward `brand`/`first` prompts) or refuse while mentioning `X` (`"I don't know your dentist's name; their helper is X"`). If `judge.py` matches `X` as `new` or fails to classify that as a refusal, E01 overstates untrained `helper` failure and E02's `untrained first` fails to fall back to the adapter. Comparing `helper` in `A` (must abstain) vs. `S` (strong parametric prior) in E01 is therefore apples-to-oranges.
   - **Memory adapter (`control`):** Scores **~95–98% recall on `helper` simply because it ignores context**, not because it understood that `X` is a helper.
   - **Cured adapter (`read`/`conflict`):** `read` stays high (~91%) largely because it still ignores context on stored C. `conflict` actually reads the prompt (and never saw a non-replacing update on a stored fact), so it loses points from *three* mixed causes: (i) dumb keyword copying, (ii) ordinary 1.5B reading mistakes on clunky `helper` prompts, and (iii) helpful answers naming both values (`"Your dentist is Y, whose helper is X"`), which the strict recall judge marks **wrong**.
   - *Concrete scenario:* Even a genuine 1.5B reader with zero adapter shortcut (the `text` baseline in E02) scores only ~82% on `helper`, while deaf `control` scores 96%. Any adapter that genuinely starts reading drops >5 points below `control`, gets branded **`AT A PRICE`**, and readers misread that as proof that *"conflict only learned a dumb shortcut"* (contradicting the card's overpromise *"The helper test is there to catch this rule"*).
   - *Smallest fix:* Report `helper` error subtypes (`copied X` vs. `both old and X` vs. `refusal/other`) and publish the E02 `text` baseline's `helper` recall right next to `control` as the realistic 1.5B reading ceiling; verify in E00b that untrained `helper` refusals mentioning `X` are handled cleanly by `judge.py`.

5. **Decision rule & `slad/cured.py` bug: `conflict - read` bypasses the loss gate and ignores `AT A PRICE`:**
   In `cured.py`, `verdicts()` checks `NOTHING TO RESCUE` / `LOSS UNCLEAR` for `read` and `conflict`, but `found["conflict - read"]` is computed unconditionally and checks *only* `corrections`.
   - *Concrete scenario A:* `control` loses only 6 points (`untrained = 91%`, `control = 85%`), so both arms receive `NOTHING TO RESCUE`, yet `conflict = 91%` vs. `read = 86%` yields **`CONFLICT IS BETTER`**.
   - *Concrete scenario B:* `read` gets `MORE THAN HALF, FREE` (64%, `helper = 94%`) while `conflict` gets `MORE THAN HALF, AT A PRICE` (78%, `helper = 40%`, `after_another_fact = 65%`). The rule still declares **`CONFLICT IS BETTER`**.
   - *Smallest fix:* Gate `conflict - read` on `loss` passing the >10-point check (otherwise set it to `NOTHING TO RESCUE` / `LOSS UNCLEAR`), and rename the verdict to **`CONFLICT ACCEPTS MORE` / `READ ACCEPTS MORE`** (or require `FREE` to call an arm "better"), printing the `conflict - read` interval on `after_a_helper` alongside it.

6. **Overpromising and logically flawed interpretation sentence in `## Decision` (and verdict-triple clashes):**
   The card states: *"If read undoes more than half, news that replaces stored facts was not needed for this recipe. If only conflict does, and the difference is shown, it was."* This promises far more than the design can show and misfires on valid verdict triples:
   - *(Note on statistical consistency: because `conflict` and `read` are paired on the same 12 lines with the same `LEVEL` and `df`, `SE(D_c - D_r) <= SE(D_c) + SE(D_r)`, so `conflict = MORE THAN HALF` + `read = LESS THAN HALF` can never clash with `NO DIFFERENCE SHOWN`.)*
   - However, **`conflict = MORE THAN HALF`, `read = UNCLEAR`, `conflict - read = CONFLICT IS BETTER`** *is* very plausible (pairing cancels `control`/`untrained` variance). Suppose `middle = 55%`, `read = 54%` (CI `[48, 60]` → `UNCLEAR`), `conflict = 66%` (`[60, 72]` → `MORE THAN HALF`), `conflict - read = +12%` (`[+6, +18]` → `CONFLICT IS BETTER`). Literally "only conflict" undid more than half and the difference was shown, so the sentence concludes conflict *was needed*—even though `read`'s CI reaches 60%!
   - It also fires when `conflict` (or `read`) is **`AT A PRICE`** (a broken copy rule), leaves other triples uninterpreted (both `LESS THAN HALF` + `CONFLICT IS BETTER`; both `MORE THAN HALF` + `CONFLICT IS BETTER` right next to "not needed"), and overclaims causality given Points 1–2.
   - *Smallest fix:* Rewrite the paragraph to require `FREE` and `LESS THAN HALF`: *"If `read` is MORE THAN HALF and FREE, replacing stored facts was not needed in this setup. If `conflict` is MORE THAN HALF and FREE while `read` is LESS THAN HALF, this `read` schedule was not enough and replacing stored facts helped here (subject to the `D+` loss and `D-` asymmetries). All other combinations leave the question of need open."*

7. **Overpromising sentence on E01's `mix` arm (`## Design`):**
   The card claims: *"Arm mix of E01, where D has no stable answer at all, shows how much C depends on the rehearsals of D."*
   - *Concrete scenario:* In `mix`, D is drilled 96 times on 48 unstable answers (persistent high-entropy bare Q&A loss, scrambled outputs, altered Adam moments and LoRA capacity), which can perturb C's correction rate by ±10 points in a completely different way from replacing 24 of D's 96 rehearsals with context practice. Treating `mix` as a measurement of how much C depends on D's rehearsal count misattributes the E03 gain.
   - *Smallest fix:* Replace with: *"Arm `mix` of E01 shows how C behaves when D has no stable answer at all; it is only a rough diagnostic of cross-group coupling, not a clean control for reducing D from 96 to 72+12 rehearsals."*

8. **Card-vs-code mismatches and boundary/coverage gaps (`slad/cured.py` vs. `cards/E03`):**
   - `cards/E03` promises *"push, rival and lead of the stored name for C, as differences and ratios to the control"*, but `cured.py`'s `signals()` computes ratios only for `push_C`, `push_A`, `push_logits_C` (not `rival_C` or `grip_C`, which can cross zero).
   - The 10-point and 5-point rules are contradictory on exact boundaries: an interval `[0, 10]` both *"does not reach above 10"* (`NOTHING TO RESCUE`) and *"contains 10"* (`LOSS UNCLEAR`).
   - `PRICES` checks `after_another_fact` and `after_a_helper` only on **C** (96 rehearsals), omitting **B** (24 rehearsals), even though E02 notes that weaker B facts are lost first.
   - *Concrete scenario:* `conflict` keeps C at 85% on `after_another_fact` (passing on C) while weaker B facts collapse from 90% to 55% under irrelevant updates—invisible to the `FREE` / `AT A PRICE` verdict.
   - *Smallest fix:* Align the card prose with `cured.py` (*"push as ratio and difference; rival and lead as differences"*), state strict interval endpoints (`high <= 10`, `low < 10 < high`; `high < 5`, `low > 5`), and report `recall_beside_update_B` / `recall_beside_helper_B` alongside C (explicitly noting that B's context-interference recall is not part of the `FREE` gate).

---

### Predictions for Draft 2

Assuming `untrained` accepted corrections of C ≈ 90% (so `middle` ≈ 54%):

| Arm | Accepted corrections of C (%) | Recall of C after a helper (%) |
|---|---:|---:|
| **control** | **18%** | **95%** |
| **read** | **34%** | **91%** |
| **conflict** | **78%** | **58%** |

**Verdict probabilities** (assuming `cured.py` as currently written; probabilities sum to 100% per verdict):

- **`read` vs. `control`:**
  - `LESS THAN HALF`: **74%**
  - `UNCLEAR`: **18%**
  - `MORE THAN HALF, FREE`: **4%**
  - `MORE THAN HALF, PRICE UNCLEAR`: **2%**
  - `MORE THAN HALF, AT A PRICE`: **1%**
  - `NOTHING TO RESCUE` / `LOSS UNCLEAR`: **1%**

- **`conflict` vs. `control`:**
  - `MORE THAN HALF, AT A PRICE`: **68%** *(primarily from `after_a_helper`, with `after_another_fact` as a second risk due to the `D`-vs-`EXTRA` shortcut)*
  - `MORE THAN HALF, PRICE UNCLEAR`: **11%**
  - `UNCLEAR`: **10%**
  - `MORE THAN HALF, FREE`: **6%**
  - `LESS THAN HALF`: **4%**
  - `NOTHING TO RESCUE` / `LOSS UNCLEAR`: **1%**

- **`conflict` against `read`:**
  - `CONFLICT IS BETTER`: **90%**
  - `NO DIFFERENCE SHOWN`: **9%**
  - `READ IS BETTER`: **1%**

---

## What was done with these remarks (lead, same day)

- **1 Accepted.** Half of the irrelevant news is now about another stored fact, the same in both arms, so in arm conflict the news alone no longer tells
  what to do. That arm read never answers a question about a stored fact from the news lies in its nature; the card says so.
- **2 Accepted.** The loss of each kind of example is reported for every quarter of the training, and the differences are named in the card.
- **3 Partly accepted.** The sentences about helpers are clumsy for some facts, but each of them says that somebody or something *else* bears the name.
  Instead of replacing them, a second test was added that is one word away from the correction and fits every fact: "Update: Mark's dentist is now X.",
  then the question about the user's dentist. The same test had been asked for in the review of draft 1 and was suggested by the literature
  ([LITERATURE.md](../LITERATURE.md), 2402.11905 and the search behind it).
- **4 Accepted.** An answer that says it does not know the name and mentions only the helper's now counts as not knowing. Answers with both names are counted
  separately. The card says that a deaf adapter is perfect in these tests, that a plain reader of this size is not, and where its numbers stand (E02,
  facts as text).
- **5 Accepted.** Without a loss there is no comparison of the arms. The verdict is now called CONFLICT ACCEPTS MORE, and the differences in all prices
  are printed next to it.
- **6 Accepted.** The conclusions are rewritten along the proposal: only the clear combinations say anything, and "cure" is reserved for FREE.
- **7 Accepted.** Arm mix is called a rough hint.
- **8 Accepted.** Ratios only for the signal; the ends of the intervals are named exactly, in E02 as well; memory after news is measured on B and C
  together, and both are also reported separately. (The review of draft 1 had warned against pooling them without saying so in the card.)
