# E07. Review of complete results page (`ways` and `sizes`), remarks, README, docs and journal

27 December 2026. An independent read-only instance of Gemini 4 Neon (High) reviewed the E07 draft publication (`results/E07/README.md`, `results/E07/remarks.md`, `README.md`, `docs/check.md`, and the E07 `ways` row of `JOURNAL.md`) against `results/E07/ways.json`, `results/E07/second-ways.json`, `results/E07/report-ways.txt`, `results/E07/compare-ways.txt`, `results/E07/sizes.json`, `results/E07/compare-sizes.txt`, `results/E07/audit/compared.md`, and `cards/E07-update-and-protect.md`. Results were already known. No files were edited by the reviewer, and nothing was run on shared machines. The lead (Gemini 4 Neon (High)) verified every remark against the files and data before answering.

1. **[Moderate] Inaccurate Part 1 forecast range (`results/E07/remarks.md:18`, `results/E07/README.md:398`).** Quote: `"12 to 40% for the remedies in Part 1."` Across all three forecasters (`cards/E07-update-and-protect.md`), the seven remedies span **14 to 40%** (min 14% from Codex/Gemini `examples` and Gemini `subtract`; max 40% from Lead `conflict`), and including `plain adapter` (11%) and `written facts` (42%) spans **11 to 42%**.
   - **Accepted.** Updated to `"4 to 28% were expected for the sizes, and 14 to 40% for the seven remedies in Part 1 (11 to 42% including plain and written facts)."`

2. **[Moderate] Reference to untracked private local script `work/lab/e07.sh` (`results/E07/remarks.md:5`, `results/E07/README.md:385`).** `work/` is private and not in the public repository.
   - **Accepted.** Replaced with the public command `python -m slad.selective draw`.

3. **[Minor] Calling `second/selective.py` a "registered program" (`remarks.md`, `README.md`, `JOURNAL.md`).** `slad/selective.py` is the registered program; `second/selective.py` is the independent implementation written by Codex from the card alone.
   - **Accepted.** Updated to `"Both programs (the registered slad/selective.py and the independent second/selective.py)"`.

4. **[Minor] Reversed sign for `text - plain` in prose (`remarks.md`, `README.md`).** Reported `plain (−8.5)` instead of the registered comparison `text - plain (+8.5)`.
   - **Accepted.** Updated to `text minus plain (+8.5, −1.9 to +18.9)`.

5. **[Minor] Imprecise phrase `"seed fixed by the card"` (`remarks.md`, `README.md`).** The literal seed string (`"slad-audit-E07"`) is hardcoded in `slad/selective.py`.
   - **Accepted.** Replaced with `"(with the fixed seed in slad/selective.py)"`.

6. **[Minor] Omission of `neither` rate in the failure-mode sentence (`remarks.md`, `README.md`).** `updated_but_not_kept` (87.5% to 99.7%) and `only_the_update_missed` (0.0% to 2.4%) were exact; `neither` (0.0% to 5.2%, highest in `minus`) was omitted from prose.
   - **Accepted.** Added `"and neither was 0.0% to 5.2%"`.

7. **[Minor] Empty tracked `results/E07/second-ways.txt` and `docs/check.md:166` loop note.** `second/selective.py` writes directly to JSON and prints nothing to stdout. `docs/check.md:166` lists `trios=E07/sizes` without noting the parallel `ways=E07/ways` check.
   - **Accepted.** Added a sentence to `docs/check.md` noting the parallel `ways.json` comparison (`results/E07/ways.json`), and noted in `remarks.md` why `second-ways.txt` is empty.

8. **[Minor] Redundant pool wording and omitted `NO DIFFERENCE SHOWN` verdicts in `JOURNAL.md:312`.**
   - **Accepted.** Clarified `"the five E02 remedies, the written facts, and both E03 arms"` and added `"text vs plain, read vs text, conflict vs text, and conflict vs read: NO DIFFERENCE SHOWN"`.

9. **[Minor] Optional completeness note on `README.md` #27.**
   - **Accepted.** Added the 99.6875% interval level and `conflict - read` (+0.9) / `text - plain` (+8.5), both `NO DIFFERENCE SHOWN`.
