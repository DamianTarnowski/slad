# Review of the card and the programs of E43, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card, the first part of the result of E40 and the two programs, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6):

| Point | Decision |
|---|---|
| 1, a gain also holds the practice of real changes | **taken.** The card names it, "practice" means both halves, and the sentence for the abstract says so. X after a change and after a look-alike stand beside question 2 |
| 2, a level softer than that of E40, and one side of the difference was seen before | **taken.** The level is that of E40, 99.29%. The card says that the error rate does not cover what was seen before |
| 3, a missing entry "batch" | **not a fault.** The settings of E20 hold it |
| 4, NOT ASKED is never written by the program | **taken in the card:** without all trainings nothing is evaluated. The unused word left the program |
| 5, the records of the trainings are not checked at the evaluation | **taken.** Settings, files, line and arm are compared with the registration |
| 6, one line is a weak gate | **taken in part.** If line 101 stores too few facts, line 102 is trained, too. The question of the gate is the same as the one that the verdict counts |
| 7, cheaper trial, no controls, no new sentences | **taken in part.** The trial asks one list. The control lines stay, because the constitution wants them, and take four minutes. The new sentences are given up first. The trial needs 24.7 GB, and 31 GB are free beside E42 |
| 8, another starting program than E20 | **checked.** Both only add the name of an arm and start the same registered engine. The card says so |

The second program was written meanwhile by GPT-6.3 Astra from draft 1. The lead changed its two constants for the level afterwards.

---

Overall, the core question is worth running—E43 cleanly resolves the 1-vs-8-prompt confound that blocked Qwen2.5-7B in E40, and the arithmetic/critical value (`2.5930926825` for two-sided 97.5%, `df = 11`) is right. However, there are **two methodological issues** that weaken the fixed abstract claims, **three concrete code bugs/gaps**, and **budget/trial waste** worth fixing before registration.

1. **Unnamed confound (*changes-only* / news format & fact-step count) undercuts Question 2's fixed abstract claim**
   - **File:** Card (`What is trained and asked`, `Decision`)
   - **Severity:** High
   - **Scenario:** At a fixed 648 steps, *guard-many* trains on facts + real changes + two look-alike kinds, whereas *fixed-many* trains only on facts (zero news, more epochs per fact). Unlike 1.5B (E12) and OLMo-2-1B (E40), 7B has no `changes only` (`conflict`) arm. In E40, `changes only` dropped OLMo-2-1B's U from 6.2% to 0.8%, and in 3B *fixed-many* ignored real changes more often than *guard-many* (90.9% vs 98.4% new name after a change). If 7B *fixed-many* scores e.g. U = 15% vs *guard-many*'s 31.9% (`HIGHER WITH PRACTICE`), the card locks the abstract into saying *"practice also helped with kinds that it did not contain"* while disclaiming only size-vs-rate—even though the gain could come from seeing *any* in-context update format or from fewer pure-fact epochs. Conversely, if *fixed-many* is stubborn like 3B, Q2 can turn `LOWER WITH PRACTICE` even if look-alike practice helped relative to `changes only`.
   - **Smallest fix:** Name this confound in the card alongside size-vs-rate, and qualify the Q2 abstract rule to refer to *training with two look-alike kinds and real changes* against a news-free baseline (reporting X-after-change vs X-after-look-alike directly beside Q2).

2. **Reusing E40's *guard-many* adapters after peeking + relaxing the CI from 99.29% to 97.5% biases the merged headline**
   - **File:** Card (`Decision`, `Known before`) and `slad/own_prompts.py` (`LEVEL`, `POINT`)
   - **Severity:** High
   - **Scenario:** Question 2's abstract rule exists because 7B *guard-many* stood out in E40 (U = 31.9%, the only positive U shift among three models). Because those 12 *guard-many* adapters are frozen rather than retrained, any lucky positive draw in E40's *guard-many* runs is carried verbatim into `guard-many - fixed-many`; conditional on seeing E40, the nominal 97.5% interval over fresh `fixed-many` runs does not preserve a 2.5% Type I error rate. In addition, E40 used **99.29%** intervals (`t ≈ 3.31`) across 7 tests, yet E43 drops to **97.5%** (`t = 2.593`) while folding Q1 straight back into E40's headline (*"three further models of two families"*). A borderline 7B result (`t = 2.8`) would count as a replication despite failing the bar applied to 3B and OLMo-2-1B.
   - **Smallest fix:** Keep E40's 99.29% critical value for the verdicts that feed into the E40 headline (zero extra cost), and explicitly note in the card/article that reusing E40's *guard-many* adapters makes E43 semi-confirmatory (error rate conditional on E40).

3. **Likely `KeyError: 'batch'` crash in `trial()` right after the 9-minute trial training**
   - **File:** `slad/run_own_prompts.py` (`trial`, line 111)
   - **Severity:** High
   - **Scenario:** In `slad/own_prompts.py` line 77, `"asking"` is built with `{k: s[k] for k in e40.ASKING if k != "batch"} | {"batch": old["settings"]["batch"]}`, explicitly excluding `"batch"` because `e20["settings"]` (`card["settings"]`) does not have the inference `"batch"` key. In `slad/run_own_prompts.py` line 111, `trial()` builds `s = {**{k: card["settings"][k] for k in e40.ASKING}, "batch": ...}` **without** `if k != "batch"`. Unless `E20-7B.json["settings"]` happens to contain `"batch"`, `trial()` will spend ~9 minutes training line 101 (~$0.09) and crash immediately before testing inference.
   - **Smallest fix:** Add `if k != "batch"` to the comprehension on line 111 of `slad/run_own_prompts.py`.

4. **Decision Rule 1 (`NOT ASKED`) is unimplemented (`NOT_ASKED` is dead code)**
   - **File:** `slad/own_prompts.py` (`decide`, `answered`, `main`)
   - **Severity:** Medium-High
   - **Scenario:** Rule 1 specifies that without all 12 trainings and all E12 questions, both verdicts are `NOT ASKED`, and the card requires `slad/own_prompts.py` and `second/own_prompts.py` to agree on synthetic test cases covering all verdicts before registration. `NOT_ASKED` is defined on line 25 and never used: `decide()` crashes with `KeyError` or exits in `claim()` if `fixed-many` or any line is missing, `answered()` aborts via `stop()`, and `main()` rejects `stopped=E12`. The two programs will disagree on Rule 1 synthetic tests, and a run stopped before completing E12 cannot emit a valid `NOT ASKED` result JSON.
   - **Smallest fix:** Mirror `other_models.py`: return `{"verdict": NOT_ASKED}` in `decide()` when `NEWARM` (or any of the 12 lines) is absent, and permit `stopped=E12` in `main()`/`answered()`.

5. **Offline `evaluate()` never checks training `stat.json` against the registered card (and crashes if `stat.json` is absent)**
   - **File:** `slad/own_prompts.py` (`flaws`, `adapter_of`, `answered`)
   - **Severity:** Medium
   - **Scenario:** In E40, adapter hashes already existed and were pinned inside `E40-7B.json`. In E43, adapters are trained after registration, so `flaws()` reads `adapter_of()` dynamically from `stat.json`—outside its `try/except` (throwing an uncaught `FileNotFoundError` if `stat.json` is missing) and **without calling `run_lines.done()`** to verify `stat.json` against `card["settings"]`, `card["starter"]`, `card["data"]`, and `card["plan"]`. Offline verification via `own_prompts.py evaluate` would silently accept answers from a training run with wrong hyperparameters or wrong training data.
   - **Smallest fix:** Call `run_lines.done(out / "runs" / NEWARM / name, card, data / name, NEWARM)` in `flaws()` (and put `adapter_of()` inside the `try/except`).

6. **Noisy 1-line recall trial gate + metric mismatch with Rule 2**
   - **File:** Card (`Order and money`, item 1) and `slad/run_own_prompts.py` (`trial`, lines 105–110)
   - **Severity:** Medium
   - **Scenario:** In E40, 7B *fixed* recall was 94.1% with 95% CI (90.1% to 98.1%), implying a line-to-line SD of ~6.3 percentage points (`4.0 * sqrt(12) / 2.201`). Gating a $1.50 run on a single line hitting `>= 46/48` (95.8%) has high error in both directions: a truly failing arm (~94% mean) still clears 95.8% ~35–40% of the time (wasting $1.50 on `NOT MEASURABLE`), while a truly passing arm (~96.5% mean) can easily dip to 45/48 on one seed and abort the study. Moreover, `trial()` checks the 48 `closed` questions from `answers-648.jsonl` (training scorer), not the 24 plain `E12` questions asked by `engine_torch.Engine` that actually decide Rule 2.
   - **Smallest fix:** In `trial()`, also evaluate the 24 plain `E12` questions of line 101 through the asking engine (adds seconds and verifies Rule 2's exact code path); if line 101 lands borderline (e.g., 44–46/48), run one more calibration line (~$0.09) before committing $1.50.

7. **Tight $2 budget: unneeded asking in `trial()` and `controls`, omitted trial cost, and GPU collision risk with E42**
   - **File:** Card (`Order and money`) and `slad/run_own_prompts.py` (`trial`, `ask`)
   - **Severity:** Medium
   - **Scenario:** The card's $1.50 figure (`12 * 9 + 40 = 148 min` at $0.59/hr = $1.46) excludes the trial (~14 min, ~$0.14) and restart/setup margin, leaving little room under the hard $2.00 cap. Specifically:
     - **`trial()` asks all 3,120 questions of `line-102`** (`E12` 936 + `controls` 936 + `new` 1,248) plus 60 unbatched `library_answer` calls just to compare 20 answers per list, even though the exact same engine/model/lists ran in E40 (~5 min / ~$0.05 wasted).
     - **`controls` (2,808 questions, ~4 min, ~$0.04)** is **not worth asking**: it affects no verdict or article claim, and E40 already has 7B controls for four arms.
     - **`new` (14,976 questions, ~21 min, ~$0.21)** is **52% of all asking cost** and enters neither verdict—only worth keeping if budget comfortably remains after `E12` (as a sanity check on Q2's generalization, since 7B *guard-many* dropped from 31.9% on E12 to 16.2% on `new`).
     - Running the 7B bfloat16 trial *"beside"* E42 on the same machine risks CUDA OOM or GPU throttling if E42 uses that GPU, burning both budgets.
   - **Smallest fix:** In `trial()`, run only the 20 sampled prompts (or 1 batch + longest prompt) per list (~15 s instead of ~5 min); drop `controls` from E43; include trial + overhead in the $2.00 budget check before running `new`; and run the trial only when the GPU is idle.

8. **Starter script checked against E17 (`prompts_arms.py`) rather than E20**
   - **File:** `slad/own_prompts.py` (`register`, lines 23 & 73) and Card (`What is trained and asked`)
   - **Severity:** Low-Medium
   - **Scenario:** The card states *"everything else is as for guard-many in E20"*, yet `register()` pins `STARTER = "prompts_arms.py"` against `e17["starter"]` instead of `e20["starter"]`. If E20 used a different starter script with any difference in shuffling, seed derivation, or prompt/loss formatting, `register()` will not catch it.
   - **Smallest fix:** Verify before registration that `e20["starter"]` is either `prompts_arms.py` or produces identical training batches/seeds, and state the starter explicitly in the card.
