# Review of the card and the programs of E44, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card, the two programs of the lead and parts of two older ones, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6):

| Point | Decision |
|---|---|
| 1, two fifths of the answers feed no verdict | **not taken.** In the trial 960 answers of OLMo took 15 seconds, so these answers cost a few minutes in all. "Name and order in one answer" is what a user would see, and the general questions without an order show whether the order's form comes by itself |
| 2a, the first step could give up a model because of a program error | **settled by its result.** In both models all three orders count under all four prompts |
| 2b, a trial can pass although the answers side by side differ from the library's | **settled by its result,** see the card: the fallback to one answer at a time was not used |
| 3, exploratory numbers use all three orders | **taken in the card.** It says so now. All three orders count in both models, so nothing would differ |
| 4, the audit draws facts mostly from cells that decide nothing | **taken.** Facts are drawn from the questions without an order |
| 5, "11 of 18" with 36 questions | **taken.** The card says 22 of 36 and 2 of 36. Both programs already count so |
| 6a, settings of E43 against those of E40-7B | **checked.** They differ only in the questions asked at the end of a training |
| 6b, records of E40 | **checked before.** The published records passed the evaluation of E40, and every adapter is compared with its checksum before it answers |
| 6c, names in the prompts of OLMo | **checked.** A test registration of all twelve lines passed, "Allen" is no name of the study |
| 7, "did not come again" for a model that was not tested | **taken.** Two different sentences now |

The second program was written meanwhile by GPT-6.3 Astra from the card and a description of the files, without seeing the first. Both agree on eight sets of invented answers with known verdicts, in 12,753 to 25,504 sentences and numbers each. Its folder lacked an older program that it needed, so it carried a copy of a few functions. The lead removed that copy, because the older program is there in the repository, and changed nothing else.

---

Overall the core design, pairing, answer count (26,784/model), and Bonferroni t-critical value (`3.2081223332` for df=11, two-sided $\alpha=0.05/6$) are sound, **but there are 7 real issues**—the first three can waste money, falsely abandon OLMo, or break agreement with `second/both_sides.py`.

---

### 1. ~40% of inference answers feed no verdict, recount, or exploratory CI—threatening the $1.40 ceiling (and 7B as a whole)
- **File:** `cards/E44-both-sides-in-two-more-models.md` ("What is trained and asked", "Order and money"), `slad/both_sides.py` (`CELLS`, `lines_of`)
- **Severity:** High (wasted budget / risk of losing 7B)
- **Scenario:** Of 26,784 answers per model:
  - **6,912 (25.8%)** are ordered fact questions (`p+o` in `facts` for `one` and `eight`, 12 lines $\times$ 12 cells $\times$ 24 $\times$ 2), used only for the non-verdict `"name and order in one answer"` table—never in Q1–Q3, `again()`, or `explored()`. Because ordered facts under unseen prompts generate much longer outputs than bare-name plain facts, they are an even larger share of decode time.
  - **3,456 (12.9%)** are plain (no-order) general questions for `one` and `eight` (12 lines $\times$ 4 cells $\times$ 36 $\times$ 2), used only for exploratory `"right, no order"` / `"by accident"` (E44 dropped `"F added"` from `COUNTS`), plus **432 (1.6%)** plain general questions for `mix` that `controls_of()` doesn't even read (and 1,296 ordered `mix` general answers used only for two control means).
  - Together, **10,800 answers/model (40.3%)**—12,096 (45.2%) with `mix` general—do not enter any verdict, recount, exploratory difference, or leak check. Because 7B inference dominates wall time and hitting the $1.40 ceiling discards 7B *as a whole*, spending ~40% of GPU time on unjudged cells can waste everything already paid for 7B.
- **Smallest fix:** Drop ordered cells from `CELLS["facts"]` (or restrict ordered facts to `CONTROL_LINES` 1, 5, 9, saving 5,184–6,912 answers/model) and drop plain cells from `general` for `one`, `eight`, and `mix` (or keep plain `general` only on `CONTROL_LINES`, saving 2,880–3,888 answers/model). Keep plain `general` for `untrained` (needed for `by accident`).

---

### 2. `orders_first()` can falsely give up OLMo before `an_engine` is checked, and `trial()` passes even if `batch=64` is completely broken
- **File:** `slad/run_both_sides.py` (`orders_first`, `trial`), `cards/E44-both-sides-in-two-more-models.md` ("Order and money", steps 1–2)
- **Severity:** High (false model abandonment / wasted full run)
- **Scenario:**
  - *(a)* Step 1 (`orders_first`) runs `an_engine` at `batch=64` on OLMo 2 1B—a new model family never previously run with `orders.BATCH=64`—prints no answers, no shares, and no check against `engine.library_answer`, and tells you to **permanently give up the model** if `< 2` orders count. A padding/RoPE/QK-norm/chat-template bug in `an_engine` on OLMo would look identical to "OLMo cannot follow orders" and abort OLMo before Step 2 (`trial`) ever runs.
  - *(b)* In Step 2 (`trial`), when `same < 18` at `batch=64`, the code only sets `wrong` if `single < 18` at `batch=1`. If `batch=64` has a real left-padding or mask bug giving `same = 0/20` while `batch=1` gives `single = 20/20`, `trial()` exits 0 (`TRIAL DONE`), and `ask()` then runs all 26,784 answers at the broken `batch=64`.
- **Smallest fix:** In `orders_first()`, compare 20 answers against `engine.library_answer` and stop with a program-error message (not a model give-up) if they fail. In `trial()`, enforce a real floor on batched agreement `same` (e.g., compare `batch=64` against batched library outputs or require `same >= 14/20`), and fail the trial instead of running `ask()` at `batch=64` if batched inference diverges badly.

---

### 3. `explored()` and `controls_of()` average `F` over all 3 orders instead of the orders that count—breaking the card and `second/both_sides.py`
- **File:** `slad/both_sides.py` (`explored`, `controls_of`), `cards/E44-both-sides-in-two-more-models.md` ("Decision", "Also reported")
- **Severity:** High (wrong exploratory CIs / guaranteed mismatch with independent implementation)
- **Scenario:** The card defines `F` as "mean over the orders that count" and allows a model to proceed when only 2 of 3 orders count. However, `explored()` calls `f_of(table, w, under=under)` with default `some=tuple(ORDERS)` (all 3 orders), and `controls_of()` for `mix` also averages over all `ORDERS`. Whenever a model passes only 2 orders (or on any synthetic test case where 1 order fails), `slad/both_sides.py` mixes the failed order into `exploratory` and `control groups`, biasing the 95% CIs and causing `second/both_sides.py` (written from the card) to disagree. Additionally, the card does not specify which order set to use for `F of w: three prompts - home` if `good_orders(UNSEEN)` and `good_orders(HOME)` differ.
- **Smallest fix:** In `explored()` and `controls_of()`, pass `good_orders(table, under)` into `f_of` (omitting an exploratory `F` difference if `< 2` orders count for its prompts), and specify in the card that `three prompts - home` uses the intersection of orders counting under `UNSEEN` and `HOME` (or explicitly state in the card that exploratory/control `F` uses all three orders, if intended).

---

### 4. Blind audit (`draw()`) samples ~75% of its fact answers from ordered cells instead of the plain cells that decide Q1
- **File:** `slad/both_sides.py` (`draw`, line 262), `cards/E44-both-sides-in-two-more-models.md` ("Also reported — Audit")
- **Severity:** Medium (weakened audit of primary endpoint)
- **Scenario:** `pool = [... if which == "facts" or order_of(t)]` pulls facts from all 16 cells (12 ordered + 4 plain). Of the 11 audited fact answers per arm, only ~2–3 on average come from the plain cells that actually compute `N` for Q1 and the 90% `home` storage gate; ~8–9 come from the exploratory `p+o` cells (and `shown()` hides the order from the reader).
- **Smallest fix:** Change line 262 to `if (which == "facts" and not order_of(t)) or (which == "general" and order_of(t))` (automatically resolved if ordered facts are dropped per point #1).

---

### 5. Card states "11 of 18" / "1 of 18" while asking 36 general questions—risking a mismatch in `second/both_sides.py`
- **File:** `cards/E44-both-sides-in-two-more-models.md` ("Decision"), `slad/both_sides.py` (`good_orders`)
- **Severity:** Medium (spec ambiguity for second implementation)
- **Scenario:** E19 (`orders.py`) split the 36 general questions into 18 choice + 18 run questions (`EACH = 18`). E44 asks all 36 and checks `>= 11/18` (`22/36`) and `<= 1/18` (`2/36`) across all 36. A second model implementing `second/both_sides.py` from the card (especially if aware of E19's `of E19` split) can apply the threshold to an 18-question subset instead of all 36.
- **Smallest fix:** State "at least 22 of the 36 general questions (11/18) and gives its form without any order in at most 2 of 36 (1/18)" in the card.

---

### 6. Missing integrity checks in `register()` / `older()`, plus a late name-check trap for `"Allen"` and an unnecessary OLMo dependency on `E43.json`
- **File:** `slad/both_sides.py` (`register`, `older`)
- **Severity:** Medium (unverified confound / crash / wasted trial)
- **Scenario:**
  - *(a)* For `7B`, `older()` checks that E43's adapters match E43's own card, but `register("7B", ...)` never verifies that E43's training hyperparameters (`model`, `rank`, `scale`, `lr`, `steps`, `batch`, `seed`) match `E40-7B` (`one` from E05). Any setting change in E43 would silently confound `eight` vs `one`.
  - *(b)* For `olmo`, `older("olmo", before)` reads `stat.json` from `runs/olmo/fixed` and `runs/olmo/mix` without verifying those records against `cards/E40-olmo.json`.
  - *(c)* `register("olmo", ...)` loads `of_card("E43")` even for OLMo's trial (`lines=101`) and OLMo's registration—crashing if `cards/E43.json` is not registered yet. Also, `lines=101` returns before `in_training` and `judge.names`, so if `"Allen"` (in OLMo's `default` prompt `"Allen Institute for AI"`) appears as a person's name in any of lines 1–12, registration will fail only *after* paying for `orders_first` and the OLMo trial.
- **Smallest fix:** Compare `e43_["settings"]` against `parent["settings"]` (excluding `"tests"`) when registering `7B`; validate OLMo's `E40` `stat.json` records against `E40-olmo.json` in `older()`; only require `of_card("E43")` when needed (or confirm `cards/E43.json` is already registered), and run the local `in_training` / `judge.names` check on lines 1–12 before spending GPU money on the OLMo trial.

---

### 7. Article rule conflates `NOT TESTED` with `NOT BOTH SIDES`
- **File:** `cards/E44-both-sides-in-two-more-models.md` ("Decision — What follows for the second article")
- **Severity:** Low (decision-rule wording)
- **Scenario:** If OLMo fails `orders_first` (`NOT ASKED` $\to$ `NOT TESTED`) and 7B hits the $1.40 ceiling or the 90% storage gate (`NOT TESTED`), the third bullet ("BOTH SIDES in none: ... name the two in which it did not come again") would require stating that the effect "did not come again" in models that were never tested.
- **Smallest fix:** Split the third bullet so `NOT BOTH SIDES` is reported as "did not come again" while `NOT TESTED` is reported as "could not be tested, and why."

---

### Assumptions (unseen imported code and cards)
- Imported functions and constants (`an_engine`, `ready`, `answers`, `engine_run`, `as_registered`, `built`, `done`, `holding`, `shared.Chat`, `kinds.side`, `e41.general`, `e41.facts`, `e41.in_training`, `e41.named`, `e41.lengths`, `e41.compare`, `e41.GOOD_ORDER = 11/18`, `e41.ACCIDENT = 1/18`, `e43.TESTS`, `e43.trained`, `e43.the_card`, `e43.analyse.settings_of`, and `both_sides_arms.py`) work as in E17/E19/E40/E41/E43, `cards/E40-olmo.json`, `cards/E40-7B.json`, `cards/E17-3B.json`, `cards/E41-3B.json`, and `cards/E43.json` have the expected schemas, `an_engine` supports OLMo 2 1B and `set_scale(0.0)` before any adapter is loaded, and `batch=64` on 7B fits in the rented GPU's VRAM.
