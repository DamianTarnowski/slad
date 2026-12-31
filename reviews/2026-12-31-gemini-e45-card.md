# Review of the card and the programs of E45, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card and the programs of the lead's side, and no access to the repository. The text below the table is unchanged.

**What was done with it** (Claude Code, Opus 5.6). Nothing had been trained, asked or registered:

| Point | Decision |
|---|---|
| 1, a rate that may be too high for 3B, and no way out if it is | **taken.** One second rate, 0.00005, is named in advance. Only plain questions of the calibration line can bring it in, and no news is asked there. If it fails as well, nothing is registered |
| 2, the check of the memory could end before it has measured the thriftier program; a whole training may need more than one step; an older training could be taken for a new one | **taken.** The thriftier program is measured first, the limit holds for the whole training of line 101, too, and a second training goes into another folder |
| 3, little room is only looked for in the strict count, and the article would not say it | **taken.** Either count is enough, and then the article says so beside the claim. Changed in both evaluation programs |
| 4, answers end after 24 tokens, and the untrained model speaks longer | **taken.** The limit stays, because E12, E38 and E39 have it. The card names it, and the page shows how many answers were stopped |
| 5, the four other prompts could be asked before all new sentences | **taken** |
| 6, the new sentences only in the strict count | **taken.** Both counts, in both programs |

The first version of the card and its programs was drafted by another instance of Claude (Opus 5.6) from the lead's plan. The second evaluation program was written by GPT-6.3 Astra from the card and a description of the files, without seeing the first. The lead changed two places in it after points 3 and 6 had changed the card, and nothing else. Before and after that both programs agreed on ten sets of invented answers with known verdicts, and both refused five sets with spoilt files.

---

Overall, the card and programs are largely sound: the question counts (77,472), t-interval critical value ($t_{0.9875,11} = 2.5930926825$), expected half-widths (8 and 16 points), LoRA count (`7 * 36 = 252`), E38 deltas (+52.0 and -2.9), priority order of decision rules 1–5, checksum/resumption logic, and the token math behind `reader_3b_light.py` (~700 shared beginning tokens out of ~1,150–1,360 step tokens) all check out. Below are 6 real issues to fix before the trial and registration, ordered by importance.

---

### 1. Trial plain-fact gate has no abort rule and forbids fixing LR `0.0002` — risks wasting a 12–15 h run
- **File:** `cards/E45-reader-in-3b.md` ("What is trained and asked", "Order, time and memory")
- **Severity:** High
- **Scenario:** The card notes that 3B has never been trained above `0.00005` and `0.0002` is a risk. In the trial on calibration line 101 (never evaluated on news, outside lines 1–12), if `0.0002` destabilizes training so the reader answers fewer than 46/48 plain facts (e.g. 38/48 = 79%), the card forbids changing the learning rate *and* has no "nothing is registered" stop rule (unlike the `> 16 GB` memory gate right above it). Following the card literally either leaves registration undefined or burns 12–15 hours of the shared machine on 12 lines headed straight into Rule 3 (`< 90%` → `NOT MEASURABLE`).
- **Smallest fix:** Make `< 46/48` plain facts for the reader on line 101 (when not caused by a code bug) an explicit **do-not-register stop gate**—or pre-specify a single fallback rate (e.g. `0.00005`) triggered solely by failing that non-news health check before registration (zero leakage into news scores).

### 2. Memory check crashes before measuring `light` if `once` OOMs, underestimates full training peak, and `trial` silently skips retraining when switching starters
- **File:** `slad/reader_3b_light.py` (`check`), `slad/run_reader_3b.py` (`lines_of_run`), `cards/E45-reader-in-3b.md` ("Order, time and memory")
- **Severity:** High
- **Scenario:**
  1. In `reader_3b_light.py check`, `"once"` runs before `"light"` on `"whole step"`. Because `"once"` is expected near 16–17 GB on a 17.8 GB Metal budget, if `"once"` OOM-crashes on step 256, `check` dies before ever printing `"light"`'s peak memory.
  2. `check` runs only `nn.value_and_grad` on a 1,336-token step without AdamW optimizer states/updates, without `less_memory.py`, and 24 tokens shorter than the 1,360-token step in lines 1–12. If `"once"` reads 15.8 GB in `check`, full training can cross 16–17.8 GB and OOM hours into the run.
  3. If full line-101 trial training with `written_arms.py` exceeds 16 GB in `stat.json` and you re-run `run_reader_3b.py trial reader_3b_light.py` into the same `RUNS_DIR`, `written.untrained_yet` does not record which starter ran and silently reuses the `written_arms.py` training instead of retraining with `reader_3b_light.py`.
- **Smallest fix:** In `reader_3b_light.py check`, run `"light"` before `"once"` on `"whole step"` so `"light"` is always measured even if `"once"` OOMs; in the card, apply the 16 GB threshold to both `check` and line-101 full training `stat.json["peak_gb"]`; and require clearing `RUNS_DIR/line-101` before re-running `trial` with the other starter.

### 3. `LITTLE ROOM IN THE NEW KINDS` ignores the lenient count and never qualifies the fixed article claim
- **File:** `slad/reader_3b.py` (`decide`), `cards/E45-reader-in-3b.md` ("Decision")
- **Severity:** Medium
- **Scenario:**
  1. `decide()` computes `room` only from strict `e40.score(table, BARE, NEW)` (`what="net"`). Because untrained 3B has never been tested on E12 and often hedges by naming both facts (which `net, lenient` scores as right on *both* halves of a pair), untrained 3B can easily score e.g. 45% strict U and 90% lenient U. That 90% lenient ceiling blocks Q2 from reaching `HIGHER WITH PRACTICE` (since both counts must agree), yet `LITTLE ROOM IN THE NEW KINDS` stays `False`.
  2. Conversely, if strict untrained U > 80% (e.g. 85%) while untrained P is ~45%, a reader scoring 95% on both P and U gets `gain_P = +50`, `gain_U = +10`, producing `1: MORE IN THE PRACTISED KINDS` purely from U's ceiling—yet the card's fixed "What follows for the article" table commits unconditionally to the uneven-transfer claim with no ceiling caveat when `LITTLE ROOM IN THE NEW KINDS` fires.
- **Smallest fix:** In `decide()`, flag `LITTLE ROOM IN THE NEW KINDS` if untrained U exceeds `ROOM` (0.80) in *either* `net` or `net, lenient` (or report both flags); in the card's article table, add one sentence stating that when `LITTLE ROOM IN THE NEW KINDS` stands beside a verdict, the article reports the ceiling alongside the claim.

### 4. Unnamed confound: 24-token cap (`LONGEST = 24`) truncates verbose untrained-3B answers in a way the lenient count does not fix
- **File:** `cards/E45-reader-in-3b.md` ("What cannot be concluded", "Also reported"), `slad/reader_3b.py` (`LONGEST`, `result`)
- **Severity:** Medium
- **Scenario:** `LONGEST` caps `usual`, `kinds` (E12), and `fresh` (E39) at 24 tokens (whereas `systems` gets 64). The trained reader is brief and never hits 24 tokens, but untrained Qwen2.5-3B-Instruct often answers in full sentences. On a look-alike, a sentence such as `"The message mentions [new], which is just a rumor, so the user's [slot] is still [old]"` can be cut off before `[old]` is generated; both strict and lenient counts then see only `[new]` and score it wrong (turning a `+1` pair into `-1` reversed). "What cannot be concluded" mentions brevity/naming-both, but does not name the 24-token cutoff, and `reader_3b.py` never reports the cap-hit rate even though `tokens` is already saved in every `.jsonl` row.
- **Smallest fix:** Keep `LONGEST = 24` for parity with E38/E39, name 24-token truncation of the untrained model in "What cannot be concluded", and report the fraction of answers with `tokens == LONGEST[part]` per way and part in `reader_3b.py` (no extra inference needed).

### 5. Running lines in subsets can execute `prompts` before `new` finishes across all 12 lines
- **File:** `slad/run_reader_3b.py` (`lines_of_run`, lines 92–97)
- **Severity:** Low
- **Scenario:** Both `"new"` and `"prompts"` gate only on `(out / way / n / "about-main.json").exists()`. If the 12-hour run is split into two invocations (`1-6`, then `7-12`), the second invocation sees all 12 `about-main.json` files and immediately runs `new` and then `prompts` for lines `7-12` before `new` has been asked for lines `1-6`. That violates the card's order ("then *new* for all lines, then *prompts*") and risks forfeiting `new` if the shared machine is reclaimed early.
- **Smallest fix:** Gate `"prompts"` on `all((out / way / n / "about-new.json").exists() for way in study.WAYS for n in kinds.names(card))` (matching how `"new"` gates on `"about-main.json"`).

### 6. Sensitivity checks (especially `new sentences`) omit the lenient count
- **File:** `slad/reader_3b.py` (`decide`, lines 100–113)
- **Severity:** Low
- **Scenario:** `look` defaults to `what="net"`, so `"new sentences"` (E39 fresh phrasing) and the leave-one-kind-out checks are computed only in strict `net`. If untrained 3B hedges heavily and strict vs lenient diverge on E12, you cannot see whether the E39 new-sentences check survives the lenient count that governs the verdicts.
- **Smallest fix:** Also record `look(test="new", what="net, lenient")` (e.g. `"new sentences, lenient"`) inside `decide()`.

---

**Assumptions (unseen imports treated as working as in prior published experiments):**
- `other_models` (`e40`): `UNLEARNT == "NOT MEASURABLE"`, `NO_GAIN == "NO GAIN TO COMPARE"`, `LITTLE == "LITTLE ROOM IN THE NEW KINDS"`, `ROOM == 0.80`, `WORDS["1"]` / `WORDS["4"]` match the card's verdict strings, `ODDS` is smoothed against `NaN`/`Inf`, and `score`/`minus`/`claim`/`side`/`numbers`/`LINES`/`POINT_95`/`ASKING` match E40.
- `written`, `broad_read`, `kinds`, `analyse`, `audit`, `judge`, `shared`: `written.numbers` returns `"other prompts"` for `systems` (matching `adapter()`), `written.untrained_yet` accepts `card=None` in trial and validates against `card["settings"]` (not hardcoded 1.5B settings), `written.RATE == 0.0002`, `written.STEPS == 288`, `analyse.EPS == 1e-9`, `kinds.OPEN == "NO DIFFERENCE SHOWN"`, and `E38.json["settings"]` has no other 1.5B-specific keys beyond `model`/`lr`/`loras`.
- `engine_mlx`, `less_memory.py`, `polite.py`, `e00b.Driver`, and MLX `nn.utils.checkpoint`: zero-init LoRA in `Engine` matches the base model when no adapter is loaded, `engine.library_answer` respects `engine_mlx.shared.MAX_NEW`, and `nn.utils.checkpoint(layer, read)` restores/preserves `layer`'s outer traced parameters before `m.model(ends, ...)` runs (which `reader_3b_light.py check` will verify empirically on the machine before registration).
