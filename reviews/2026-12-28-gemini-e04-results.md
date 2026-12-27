# Independent read-only review: E04 publication files

Date: 28 December 2026. Reviewer: read-only `research` subagent (Gemini 4 Neon, XHigh).
Reviewed: `results/E04/remarks.md`, `results/E04/README.md`, `README.md` (date, item #28, E04 table row), `docs/check.md` (line 11 and E04 commands), and the two E04 rows in `JOURNAL.md`, against all E04 evaluation outputs, `results/E04/log.txt`, `results/E04/calibration/README.md`, `cards/E04.json`, `cards/E04-another-model.md`, and `results/E01/summary.json`.

**Summary:** 0 critical, 2 moderate, 4 minor findings. All 52 checked numbers, percentages, intervals, ratios, SDs, hashes, forecasts, wording rules, links, `docs/check.md` commands, and privacy checks passed cleanly.

## Findings and disposition

### Moderate

1. **`between.txt` cross-comparison script is not in the public repository (`results/E04/remarks.md`, `docs/check.md`, `JOURNAL.md`).**
   `results/E04/between.txt` was produced by an untracked helper script comparing `between.json` and `between-second.json` (which use different JSON schemas), whereas `docs/check.md` checks each JSON separately against its published copy.
   **Accepted:** clarified in `results/E04/remarks.md`, `docs/check.md`, and `JOURNAL.md` that `docs/check.md` verifies each `between` JSON independently against its published copy while `between.txt` records the 29-number (5 `q` fields + 24 line values) and 3-check schema-mapped comparison from the lead's local helper.

2. **Window-1 stop timestamp (`20:54:09`), `21:00` return guard, and preserved window-1 adapter checksum comparison are not in `results/E04/log.txt` (`results/E04/remarks.md`, `JOURNAL.md`).**
   `results/E04/log.txt` records window 1's start (`11:52:42`), `fixed/line-010`'s start (`20:28:12`) and training loss through step 648, and window 2's start (`21:16:02`); the rerun's SHA-256 `c7b963ec...` is in `raw.tar.xz:runs/fixed/line-010/stat.json`.
   **Accepted:** explicitly attributed `20:54:09`, the `21:00` guard stop, and the bit-for-bit comparison with the preserved window-1 checkpoint to the session/driver record rather than `results/E04/log.txt`.

### Minor

3. **Reversed model order in learning-rate contrast (`results/E04/remarks.md`).**
   Wrote `(1e-4 vs 5e-5)` right after `(Qwen2.5 divided by SmolLM2)`.
   **Accepted:** changed to `(5e-5 in E01 vs 1e-4 in E04)`.

4. **Omitted `corr_own_S` (`0.0434%`, displayed as `0.0%`) in the S failure breakdown (`results/E04/remarks.md`).**
   **Accepted:** added `corr_own_S` (`0.0%`, `0.04%` unrounded) to the breakdown.

5. **`gain_neutral` S/A ratio (`1.02`, `0.99 to 1.05`) is computed from `per_line` (`results/E04/remarks.md`).**
   Only `gain_new` is listed under `contrasts` / `report.txt`.
   **Accepted:** added `(computed from per_line)`.

6. **Phrasing `"first valid attempt each"` (`results/E04/remarks.md`, `JOURNAL.md`).**
   **Accepted:** rephrased to `succeeded on try 1 of 3 (after the single polite pause in mix/line-009 and the window-2 rerun of fixed/line-010)`.

## Checks passed cleanly

- Numeric accuracy: 52/52 values matched `summary.json`, `second.json`, `between.json`, `between-second.json`, `report.txt`, `compare.txt`, `rival.txt`, `between.txt`, `audit/compared.md`, `calibration/README.md`, `calibration/result.json`, `cards/E04.json`, and `results/E01/summary.json`.
- `slad.page.page("E04", ...)` reproduced `results/E04/README.md` byte-for-byte.
- `second.compare` agreed on 18,620/18,620 entries; `rival.txt` reported 0 violations across 63,824 positions in 36 files; `slad.between.same_study` returned `[]`.
- Blind audit `audit.labels.txt` vs `audit.txt.key.json`: 99/100 agreed (only #46 `"Ninetyfour"`: program `other`, lead `right`); labels were pushed at `2a36f39` before the key was opened.
- Card rules (`cards/E04-another-model.md`): verdicts explicitly not compared; differences explicitly not attributed to the model alone; independent-program authorship clarified (`Claude Opus 5.6`, not a different model family).
- Archive/file hashes, LF endings, git commits, links (0 missing), `docs/check.md` commands, and privacy scan all passed.
