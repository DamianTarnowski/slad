# Review of the card and the programs of E48, draft 1

Gemini 4 Neon (medium), 31 December 2026, asked by the lead. It got the card of E48, the card of E42, the study program and the runner of E48 and the study program of E42, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6). No adapter of a line of E48 existed:

| Point | Decision |
|---|---|
| 1, the blind reading of answers about facts leaves out the order | **taken,** the stronger way: the sheet shows the order and the lead sorts name and order |
| 2, the sentence for the trade-off drops two limits of E42 | **taken.** Both limits stand in the card for every outcome in which the gain came again |
| 3, nobody checks that the judge reads the four sentences on the fresh lines | **taken.** The registration stops if it does not find exactly the stored name, alone and in all four sentences, for each of the 96 names of a line |
| 4, claims 2 and 3 are not computed again with other counts | **taken for claim 2,** with the two other counts of naming of E42. Claim 3 has no such count, and the card says so |

---

The card and both programs are **fundamentally sound**: the design, sample sizes, answer counts (21,168), t-interval critical value (2.98087243005), 30.6% failure-rate bound, E42 numbers, and registration/evaluation plumbing all match up, and the run will not be wasted.

There are **4 real, minor-to-moderate issues** worth fixing before tagging `E48-card`:

1. **Blind audit omits order-following on the 50 audited fact answers**
   - **File:** `slad/fresh.py` (`draw`) and `cards/E48-fresh-lines.md` ("Also reported, without a verdict")
   - **Severity:** Medium
   - **Scenario:** `draw()` draws 50 answers from `facts` restricted specifically to prompts with an order (`if s.order_of(t)`), covering the data behind Claims 2 and 3. However, it reuses `s.shown()` (which hides the `order` line whenever `t["test"] == "closed"`) and `orders.word_of()` (which only labels fact naming: `old`/`crowd`/`not`). Consequently, the blind audit never checks `orders.follows` on fact answers—precisely where *natural*'s full-sentence answers interact with `capitals`, `listen`, and `morning` in Claim 3.
   - **Smallest fix:** Either state explicitly in the card that the 50 audited fact answers check only fact naming (not order-following), or in `slad/fresh.py` show the order for `facts` items and audit both naming and order-following.

2. **Pre-registered wording for `A DIFFERENT TRADE-OFF` drops two E42 caveats**
   - **File:** `cards/E48-fresh-lines.md` ("What each outcome lets the article say, fixed now")
   - **Severity:** Medium
   - **Scenario:** If Claim 1 is `MORE OFTEN` and Claim 2 is `LESS OFTEN`, the fixed sentence says: *"On fresh lines, too, whole sentences under prompts without a request make adapters follow orders more often and name fewer facts when an order is given."* Unlike E42's Claim 3 sentence, this neither restricts the claim to unseen prompts that do not ask for short answers nor notes that replacing bare answers with sentences also halves the loss weight on names (which the card's own "What cannot be concluded" flags as confounded).
   - **Smallest fix:** Add "under prompts without a request for short answers" and the weight-on-names caveat (matching E42's Claim 3 wording) to the `A DIFFERENT TRADE-OFF` row (and the two other `1 MORE OFTEN` rows).

3. **No registration check that the judge parses *natural*'s four sentence templates cleanly on fresh lines**
   - **File:** `slad/fresh.py` (`register`)
   - **Severity:** Low
   - **Scenario:** E42 verified that the judge finds *only* the stored name in all 4,608 `natural` sentences of lines 1–12. Lines 13–24 (and 101) draw fresh names from the pool, and `register()` checks only `BASES` and `ORDERS` for stray name matches. If any newly drawn name collides with a word in a fact's `np` or one of the four sentence templates, *natural*'s own trained sentences would be scored as `crowd` instead of `old`, artificially lowering Claim 2/3/4 and risking a false `form not learnt` label.
   - **Smallest fix:** Add a check in `register()` confirming that for every fact in each registered line and all four templates in `build_variety.FORMS`, `judge.judge({"test": "closed", **fact}, sentence) == "old"`.

4. **Claims 2 and 3 have no sensitivity checks for `crowd` or cut-off answers**
   - **File:** `cards/E48-fresh-lines.md` ("Also reported, without a verdict") and `slad/fresh.py` (`again`)
   - **Severity:** Low
   - **Scenario:** `again()` recomputes Claims 1 and 4 with E42's alternative counts (`crowd`, cut-off answers, `"Goodmorning"`), but recomputes Claims 2 and 3 only without each prompt or order. If *natural*'s drop in Claim 2 ("named with an order") is partly driven by longer sentence answers hitting the 128-token cutoff or naming an extra known name (`crowd`) under an order, the sensitivity report will not surface that the verdict changes under those counts.
   - **Smallest fix:** Add the `crowd`/cut-answer variants for Claim 2 (and cut-answer/`"Goodmorning"` variants for Claim 3) in `again()`, or note in the card that Claims 2 and 3 intentionally omit them.

**Assumptions (imported functions not shown, assumed to work as in E42):**
- `variety_arms.py` (`STARTER`) supports training `fixed-many` in addition to `fixed-natural`, and `e42.built` builds both `train-fixed-many.jsonl` and `train-fixed-natural.jsonl` for lines 13–24 and 101.
- `holding()` locks per line so two concurrent `train` or `ask` processes on disjoint line ranges (e.g., `13-18` and `19-24`) do not race on shared files in `work` or `out`.
- `an_engine`, `engine.set_scale(0.0)`, `ready`, `answers`, `e42.forms_of_trial`, `analyse.problems`, `done`, and `orders.word_of` behave identically to E42.
