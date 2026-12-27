# E03. Review of results page, remarks, README, docs and journal

27 December 2026. An independent read-only instance of Gemini 4 Neon (High) reviewed the E03 draft publication (`results/E03/README.md`, `results/E03/remarks.md`, `README.md`, `docs/check.md`, and the last two rows of `JOURNAL.md`) against `results/E03/summary.json`, `results/E03/second.json`, `results/E03/report.txt`, `results/E03/compare.txt`, `results/E03/compare-lines.txt`, `results/E03/rival.txt`, `results/E03/log.txt`, and `cards/E03-cure-in-training.md`. Results were already known. No files were edited by the reviewer, and nothing was run on shared machines. The lead (Gemini 4 Neon (High)) checked every remark against the files and data before answering.

1. **[Critical] Wrong count of lines losing at most 0.5 points (`results/E03/remarks.md`, `results/E03/README.md`).** Quote: `"while six lines lost at most 0.5 points (including −2.6 on line 8 and −1.0 on line 12)."` Exact `untrained - fixed` values on `accept_C` (192 per line): lines 11 (+27.60), 6 (+16.67), 4 (+10.42), 9 (+5.21), 1 (+1.56), 5 (+0.52), 7 (+0.52), 2 (0.00), 3 (0.00), 10 (0.00), 12 (−1.04), 8 (−2.60). Exactly 5 lines are ≤ 0.5000 pp; 7 round to ≤ 0.5 pp.
   - **Accepted.** Replaced with `"five lines lost nothing or gained (including −2.6 on line 8 and −1.0 on line 12), and two more lost 0.5 points each (lines 5 and 7)."` Regenerated `results/E03/README.md`.

2. **[Moderate] Inverted polarity in `README.md` table row.** Quote: `"while look-alikes still misled them (Mark: 4.7% and 6.1%)."` Those percentages are `recall_beside_friend_C` (kept the stored name), whereas `friend_C` (gave Mark's name) is 91.8% and 89.8%.
   - **Accepted.** Rewrote to report stored-name recall explicitly with group scope (`kept the stored name after a helper in 30.8% and 36.9% and after Mark's news in 4.3% and 4.9% on B and C combined`).

3. **[Moderate] Wrong unit label on `push_C` difference (`results/E03/remarks.md`, `results/E03/README.md`).** Quote: `"+18.0 points"` / `"+18.4 points"`. These are pre-RMSNorm score differences (`cards/E01-definitions.md` §5), not percentage points.
   - **Accepted.** Changed to `score units` and added their 95% intervals (`11.3 to 24.7` and `11.1 to 25.7`).

4. **[Moderate] Unlabelled group scope switch in `README.md` #26 and table row.** `README.md` juxtaposed B+C combined recall after another fact with C-only recall after a helper and Mark's news without labelling C.
   - **Accepted.** Switched `README.md` #26 and the table row to the registered B+C combined scope (`helper: 30.8% and 36.9%; Mark: 4.3% and 4.9%`), matching `results/E03/README.md`'s prices table (while `results/E03/remarks.md` continues to label its C-only breakdown explicitly).

5. **[Minor] Imprecise phrasing in `README.md` #26.** `"because the baseline loss crossed ten points"` and `"baseline loss from fixed"`.
   - **Accepted.** Changed to `"because the 98.3% interval of the baseline loss in fixed crossed ten points"` and `"baseline loss in fixed (untrained minus fixed)"`.

6. **[Minor] Imprecise description of `compare.txt` (`remarks.md`, `README.md`, `JOURNAL.md`).** `396/247` are the non-`per_line` summary entries extracted by `second/compare.py:later()` and the entries in `second.json`, not total leaves in `summary.json` (which has 18,264 leaves; `per_line` is checked separately); 247 shared entries were actually compared.
   - **Accepted (corrected again after cross-audit on 27 Dec 2026).** Clarified `"247 shared summary entries (of 396 non-per_line summary entries extracted by second/compare.py:later() and 247 in second.json; full summary.json holds 18,264 leaves, with per_line checked separately)"` in `remarks.md`, `README.md`, and `JOURNAL.md`.

7. **[Minor] Omitted secondary signal intervals (`remarks.md`, `README.md`).** Omitted 95% CIs on `push_C` differences, `push_C / push_A`, and brief mention of `rival_C` and `grip_C`.
   - **Accepted.** Added the 95% CIs for `push_C` differences (`11.3 to 24.7`, `11.1 to 25.7`), `push_C / push_A` (`0.98 to 1.02`, `0.98 to 1.03`, `0.98 to 1.03`), and `rival_C` (+4.5 and +5.5 score units) / `grip_C` (−4.7 and −3.6 score units).

8. **[Minor] Literal substring `"a cure"` in negated sentence.** `"Neither arm can be called a cure"`.
   - **Rejected (no change needed).** Properly negated and directly follows the rule in `cards/E03-cure-in-training.md` (`"A cure" only for MORE THAN HALF, FREE`).

9. **[Minor] Rounding precision and log timestamp provenance.** `JOURNAL.md` uses 2 dp (`−2.45 to +12.26`) vs 1 dp in `remarks.md`/`README.md` (`−2.4 to +12.3`), and driver start times `14:07:14`/`14:31:17` come from the driver log rather than `E03/log.txt` (`14:07:19`/`14:31:34`).
   - **Accepted (partial).** Kept 2 dp in `JOURNAL.md` and 1 dp on the page (both match the exact values in `summary.json`); clarified in `remarks.md` that `14:07:14`/`14:31:17` are driver start times and `14:07:19`/`14:31:34` are the `[polite]` child launches in `log.txt`.
