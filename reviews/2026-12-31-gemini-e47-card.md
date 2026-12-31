# Review of the card and the programs of E47, draft 1

Gemini 4 Neon (medium), 31 December 2026, asked by the lead. It got the card, the study program, the builder, the starter and the builder of E42, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6). No adapter of a registered line existed:

| Point | Decision |
|---|---|
| 1, the registration would crash | **not taken.** The line reads `for k in s.lists_of(w)`, as the review proposes. The whole registration had been made with it before |
| 2, *swapped* also teaches to ignore a request for a short answer, and the card does not say so | **taken.** The card tells two kinds of misfit apart, in the table of the arms, in what the verdict THE FIT MATTERS may say, and among what cannot be concluded |
| 3, "is enough" says more than the verdicts show | **taken,** with nearly the proposed words |

---

Overall, the experiment design, counterbalancing, thresholds, trial checks, and scripts are sound and the ~0.80 USD run is not wasted, **after fixing one registration crash and tightening two points in the card**:

1. **File:** `slad/swapped.py` (`register`, last line)
   - **Severity:** High (crash)
   - **Scenario:** Running `python -m slad.swapped register DATA E42 TOKENIZER_DIR` to produce `cards/E47.json` crashes with `NameError: name 'k' is not defined` inside the `"answers of E42"` comprehension: `for n in ns if any(n in s.lines_of(w, k) for k in s.lines_of(w, k))`. (Even if `k` were bound, `s.lines_of(w, k)` returns line names rather than list names.) The trial registration (`lines=101`) returns earlier and would not catch this.
   - **Smallest fix:** Replace `for k in s.lines_of(w, k)` with `for k in s.lists_of(w)`.

2. **File:** `cards/E47-prompts-exchanged.md` ("The arm *swapped*" table and "What cannot be concluded")
   - **Severity:** High (unnamed confound)
   - **Scenario:** The card treats *eight* and *swapped* as symmetric ("Fit: at four prompts"). They are not: in *eight*, the four prompts that ask for short answers receive bare names, and the other four say nothing about length (0/8 prompts contradict the answer). In *swapped*, two of the eight prompts (25% of training) explicitly ask for a short answer while being paired with a full sentence, actively training the model to **disobey an explicit form/length request in the system prompt**. If *natural* beat *eight* purely via answer variety/weight on names, *swapped* could still score lower than *natural* on F (triggering `THE FIT MATTERS`, or even falling below *eight*) because 25% of its training rewarded ignoring a form request — a mechanism present in neither *natural* nor *eight*.
   - **Smallest fix:** Distinguish "silent on length" from "contradicts a length request" in the arm table, and add a bullet to "What cannot be concluded" noting that a lower F in *swapped* (`THE FIT MATTERS`) cannot separate lack of fit from actively training disobedience to an explicit brevity request in two of the eight prompts.

3. **File:** `cards/E47-prompts-exchanged.md` ("What each verdict lets the article say, fixed now" — row `MORE WITHOUT THE FIT, TOO`)
   - **Severity:** Medium (overclaiming decision rule)
   - **Scenario:** With an ~8.8-point half-width, *swapped* at ~54% (vs *natural* 61.8%, *eight* 40.1%) gives Claim 1 = +7.8 (`NO DIFFERENCE SHOWN`, CI roughly −1 to +17) and Claim 2 = +13.9 (`MORE OFTEN`, CI roughly +5 to +23), landing in `MORE WITHOUT THE FIT, TOO`. The fixed wording *"The variety of the answers, or the smaller weight on names, is enough"* implies fit is unnecessary to match *natural*, which contradicts "What cannot be concluded" (Claim 1 does not exclude a large effect of fit, and half of *swapped*'s prompts still fit).
   - **Smallest fix:** Replace *"is enough"* with *"already raises F above eight, even when half of the prompts do not fit"* (keeping *"The article must not speak of fit as a reason"*).

**Assumptions (not faults, from unseen E42 modules):**
- `slad.variety`, `slad.analyse`, `slad.run_variety`, `slad.run_prompts`, and `slad.judge` behave as in E42; in particular: (a) `facts` has the same number of questions under each of `home`, `radio`, `years`, and `app` so summing per-cell shares in `forms_learnt` equals the pooled share over all named answers; (b) `judge.judge` accepts whole-sentence answers containing the stored name as `"old"` in `run_swapped.py:trial` (since calibration line 101 exchanges *home* with *years* and therefore answers *home* in sentences); and (c) every key in `e42["settings"]["code"]` and `e42["programs"]` is covered by `code_id(settings["engine"], STARTER, *PROGRAMS)` in `register()`.
