# Review of the card and the programs of E46, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card, the study program and the answering loop, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6). No adapter of an arm had been asked, nothing was registered:

| Point | Decision |
|---|---|
| 1, two processes may need more memory than the card has | **taken in part.** The longest prompt has 390 tokens, not 600 to 800, and only one other has more than 165, so the estimate is too high. *Mix* was trained under one prompt and returns to long answers under *default*, so the trial does put long answers side by side. New: the memory that is held is measured, given back after every batch, and above 44 GB the batch is halved |
| 2, the published score of the untrained model is looked at only when the machine is gone | **taken.** The trial keeps the answers of the untrained models, and their score is checked before the registration. No adapter is involved |
| 3, the trial may measure a time that is too short, and may pass without a late token | **the second half taken:** no late token is a failure now. The first half rests on short answers of *mix*, see point 1 |
| 4, the limit of 1,024 tokens works against long answers | **taken,** named in the card with its direction |
| 5, all intervals are about these prompts, not only that of claim 1 | **taken** |
| 6, key of the prompt as number or as text | **taken:** the card says text. The second program does not run the checker, so it could not differ |
| 7, the clock before the first line, the word for lines that were left out, a path as text | **taken.** The nested quotation marks are fine in the Python of the machine (3.12) |

The first version of the card and its programs was drafted by another instance of Claude (Opus 5.6) from the lead's plan. The second evaluation program was written by GPT-6.3 Astra from the card and a description of the files, without seeing the first. Its author asked which system prompt is used, because the settings of the registration name another one than the card. The questions carry the one of the card; the card now says what the entry in the settings is.

---

The card is well-structured and mostly sound, but **not ready to run as-is**: there is a realistic OOM and trial blind-spot risk on the 48 GB A40, and the machine sanity gate runs only after the rented GPU is returned, which could waste the entire run.

1. **Dual-process OOM at `BATCH = 272` with no `empty_cache()`, hidden by the trial design**
   - **File:** `slad/ifeval.py` (`BATCH = 272`), `slad/run_ifeval.py` (`answers`, `trial`), card (*Order, time and money*)
   - **Severity:** High (crash / wasted run)
   - **Scenario:** `BATCH = 272` splits the 541 length-sorted prompts into 272 short prompts and 269 long prompts, padding all 269 in Batch 2 to the longest prompt in IFEval (~600–800 tokens). For Qwen2.5-3B in bf16 (36 layers, `intermediate_size=11008`, 2 KV heads, `head_dim=128`), one process needs ~6.2 GB weights + ~6.8 GB prefill KV cache + ~8–12 GB peak MLP intermediates (`269 × 700 × 11008 × 2 B ≈ 4.15 GB` per tensor for `gate`/`silu`/`up`) = **~22–26 GB** during Batch 2 prefill, and ~6.2 GB + ~14.5 GB KV cache during long decode (higher in *reserved* VRAM due to `DynamicCache` reallocating via `torch.cat` every token). Because PyTorch's caching allocator does not release reserved blocks to another OS process and `slad/run_ifeval.py` never calls `torch.cuda.empty_cache()`, two concurrent processes on one 48 GB A40 can hit 44–52+ GB reserved and OOM. Worse, the trial only runs one `untrained` round alongside three short-answer `*mix*` rounds and logs `max_memory_allocated` (not `max_memory_reserved`), so the `*mix*` process can finish early and let `untrained` pass solo — while the real run OOMs when `untrained` (Process 1) and `*one*` (Process 2) both generate long answers concurrently.
   - **Smallest fix:** Lower `BATCH` to `128` (4 sorted buckets: cuts Batch 2 prefill/KV peak roughly in half and reduces padding waste), call `torch.cuda.empty_cache()` after `del past, seen`, log `max_memory_reserved` alongside `max_memory_allocated`, and run `untrained` simultaneously in *both* trial processes (round 0 of each).

2. **The "machine" sanity gate (`untrained` vs published 58.2% / 42.5%) runs only after the GPU is returned**
   - **File:** Card (*Decision*, *Order, time and money*), `slad/ifeval.py` (`result`), `slad/run_ifeval.py` (`trial`)
   - **Severity:** High (wasted run)
   - **Scenario:** The trial discards all answers and computes no IFEval score, so the 10-point check against Qwen2.5's published `untrained` scores (`58.2%` / `42.5%`) executes only in `evaluate` on the laptop *after* all 60 adapter rounds finish and the GPU is given back. If a chat-template detail, stop token, precision quirk, or the 1,024-token cutoff puts `untrained` >10 points away (even easier if `PART = 270` adds ~3 pp subsampling SE), the entire 75-minute run is invalidated with no GPU left to re-run. Checking `untrained` during the trial does not touch any study adapter or leak any treatment contrast; its score is already public and serves purely as a harness check.
   - **Smallest fix:** Keep and run `check` on the trial's `untrained` answers only (still discarding `*mix*` and never touching any study adapter), and verify the 10-point gate *before* registration and before running the 60 adapters.

3. **Trial timing bias in `plan()` and silent bypass of the `>128`-token cache-shrink check (`FIT_LATE`)**
   - **File:** `slad/run_ifeval.py` (`trial`, `looked_at`), `slad/ifeval.py` (`plan`), card (*Order, time and money*)
   - **Severity:** High (wrong time estimate / unverified batch-shrinking)
   - **Scenario:** With one `untrained` round and three short-answer `*mix*` rounds split across two trial processes: (a) the `*mix*` process finishes first and exits, leaving `untrained` running alone on the GPU for the rest of its round, which underestimates dual-process concurrent duration in `plan()`; (b) `looked_at()` runs only on `k == 0`, and `any(v is not None and v < LIKELIEST for v in (r[FIT], r[FIT_LATE]))` silently passes when `r[FIT_LATE]` is `None`. On the process whose `k == 0` is a short-answer `*mix*` adapter (or if `untrained` is not `k == 0`), none of the 20 sampled answers may exceed 128 tokens, so `FIT_LATE` — the only check of `past.batch_select_indices` — is `None` and passes unchecked.
   - **Smallest fix:** Run `untrained` as `k == 0` in both trial processes simultaneously (fixing both concurrent timing and `FIT_LATE` coverage), and in `trial()` fail whenever `r[FIT]` is `None`, or whenever `r[FIT_LATE]` is `None` on an `untrained` round.

4. **Unnamed directional confound from the 1,024-token cutoff**
   - **File:** Card (*What is asked*, *What cannot be concluded*)
   - **Severity:** Medium (unnamed confound)
   - **Scenario:** Several IFEval prompts require long outputs (e.g., ≥500–800 words, many paragraphs, or repeating a long prompt verbatim) paired with end-of-answer constraints (`json_format`, `quotation`, `end_checker`, `postscript`). Truncating at 1,024 tokens (~750 words) selectively breaks those constraints on longer, more compliant arms (`untrained`, `one`, `natural`) while rarely affecting short-answer `*eight*` — biasing `eight - untrained` and `eight - one` upward (hiding losses), biasing `natural - eight` downward (hiding gains), and pulling `untrained` below Qwen2.5's published scores. The card reports `cut` but does not list this asymmetric ceiling effect in *What cannot be concluded*.
   - **Smallest fix:** Add the asymmetric truncation bias to *What cannot be concluded*, and inspect `untrained`'s `cut` share in the trial before locking `LONGEST = 1024`.

5. **Misleading claim about prompt-sampling variation in *Decision***
   - **File:** Card (*Decision*)
   - **Severity:** Medium (unfair / overstated statistical interpretation)
   - **Scenario:** The card states: *"In claim 1 the untrained model is one fixed number, so the interval holds the variation over trainings and not that over prompts."* This implies Claims 2 and 3 *do* include prompt variation, which is false: all 12 lines of `one`, `eight`, and `natural` are evaluated on the exact same fixed 541 (or 270) prompts, so all five t-intervals capture training-seed variation conditioned on the fixed prompt set only. If between-line SD is small (e.g., 0.2 pp), a 0.5 pp difference (~1–3 prompts, well inside prompt-sampling noise, especially on the 270-prompt draw) still triggers `LESS OFTEN` / `MORE OFTEN`.
   - **Smallest fix:** Reword *Decision* (and *What cannot be concluded*) to state that **all five** intervals hold variation over trainings on the fixed benchmark prompts (and, if `PART = 270` is used, on that 270-prompt draw), not prompt-sampling variation.

6. **String vs integer `random.seed` on prompts 1122 and 1129 risks `second/ifeval.py` disagreement**
   - **File:** `slad/ifeval.py` (`the_checker` → `look`), card (*What is asked*, *Two programs*)
   - **Severity:** Medium (program-vs-card mismatch)
   - **Scenario:** In `input_data.jsonl`, `"key"` is an integer (`1122`, `1129`), and the card says *"`random` is set to the key of the prompt."* However, `slad/ifeval.py` calls `random.seed(t["id"])`, where `t["id"]` is the string `"1122"`. In Python, `random.seed(1122)` and `random.seed("1122")` draw different letters for `keywords:letter_frequency`. An independent `second/ifeval.py` written from the card will naturally seed with the integer key and fail the agreement check on prompts 1122 and 1129.
   - **Smallest fix:** Call `random.seed(int(t["id"]))` in `slad/ifeval.py` and write "the integer key of the prompt" in the card (or specify the decimal string explicitly in the card).

7. **Hash-locked `left_out()` rejects its own documented syntax (`stopped=3B:11,12`), plus Python 3.11 / `Path` / clock edge cases in `run_ifeval.py`**
   - **File:** `slad/ifeval.py` (`left_out`, module docstring), `slad/run_ifeval.py` (`trial`, `ask`)
   - **Severity:** Low–Medium (crash / friction after hash-lock)
   - **Scenario:**
     - `left_out("3B:11,12")` always aborts with `"stopped: 1.5B comes last..."` because it checks `len(out.get("1.5B", ())) < 12` without inspecting `card["sizes"]` — contradicting both docstrings in `slad/ifeval.py` and failing naturally if `sizes=3B` was registered and 3B stops at line 11. Because `ifeval.py` is hash-locked in `cards/E46.json`, it cannot be edited afterwards (forcing the awkward `stopped=1.5B;3B:11,12`).
     - `slad/run_ifeval.py`'s `trial()` `print(...)` uses nested double quotes inside a double-quoted f-string (`f"...{... f", ..."}..."`), which is a `SyntaxError` on Python 3.11 (common in rented PyTorch GPU containers).
     - `trial()` passes raw `str` `x` to `shared.fingerprint(x)` and `engine.load_adapter(x)`, whereas every other call in both files passes a `pathlib.Path`.
     - In `ask()`, `if n and begun + slowest > before:` skips the clock check for `n is None` (`untrained`) and has `slowest == 0` on `lines[0]`, so starting `1.5B` with seconds left still launches `untrained` and the first line past `before`.
   - **Smallest fix:** Check the `1.5B`-before-`3B` rule inside `there(card, without)` against `card["sizes"]` (and update docstrings); use single quotes or a separate variable for the inner f-string in `trial()`; wrap adapter `x` in `pathlib.Path(x).resolve()`; check `time.time() + slowest > before` even when `n is None`.

### Assumptions (unseen code/files assumed to work as in E19/E42)
- Imported helpers (`an_engine`, `engine_torch`, `Chat`, `shared.write`/`write_rows`/`fingerprint`/`code_id`/`model_id`, `holding`/`lines_of`/`ready`, `orders.PROGRAMS`, `side`/`mean`/`minus`/`plainly`/`share`/`stop`, `words`) behave as in prior published experiments, including `import engine_torch` resolving to the same module instance used by `an_engine`, `shared.write` normalizing `\n` across Linux/Windows, and `Chat(tok, before["settings"]["3B"]["system"]).ids` producing identical token IDs for 3B and 1.5B.
- `third_party/ifeval` runs cleanly under `nltk 3.10.4` using only the registered `punkt_tab` files, and `*mix*` adapters exist for both 3B and 1.5B (the card names `*mix* of E05`, though 1.5B's `*one*` comes from E11).
- The Qwen2.5 Technical Report values (58.2% for 3B, 42.5% for 1.5B) are indeed prompt-level strict IFEval scores.
