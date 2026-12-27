# E03. Review of post-verdict paired transition analysis (`changes.md`)

27 December 2026. An independent read-only instance of Gemini 4 Neon (High) reviewed `slad/cure_changes.py`, `second/cure_changes.py`, `tests/test_cure_changes.py`, `results/E03/changes.{md,json}`, `results/E03/changes-second.json`, `results/E03/changes-compare.txt`, `results/E03/remarks.md`, `results/E03/README.md`, and `docs/check.md:55-70`. Results were already known. No files were edited by the reviewer, and nothing was run on shared machines. All remarks were minor (zero critical, zero moderate). The lead (Gemini 4 Neon (High)) verified each remark before answering.

1. **[Minor] Duplicate columns in `corr_C` destination table (`Became right` and `Became new`).**
   - **Accepted.** When `right == "new"`, collapse to a single `Became right (new)` column in `slad/cure_changes.py` and regenerate `results/E03/changes.md`.

2. **[Minor] Asymmetric test-manifest pairing check.**
   - **Accepted.** Added symmetric `ids != e3_ids` check and field-by-field comparison of `("test", "group", "slot", "place", "word", "q", "old", "new", "shown")` in both `slad/cure_changes.py` and `second/cure_changes.py`.

3. **[Minor] Duplicate answer IDs silently overwritten in `slad/cure_changes.py`.**
   - **Accepted.** Added `_index_rows()` to raise `SystemExit` on duplicate answer IDs.

4. **[Minor] Unused `import collections` in `slad/cure_changes.py`.**
   - **Accepted.** Removed.

5. **[Minor] Empty-line denominator edge case (`n == 0`).**
   - **Accepted.** Raised `SystemExit` on empty `ids` in both scripts.

6. **[Minor] `docs/check.md` did not compare generated JSON to published JSON.**
   - **Accepted.** Added both `second.compare_descriptions` checks against `results/E03/changes.json` and `results/E03/changes-second.json`.

7. **[Minor] `remarks.md` omitted naming `second/compare_descriptions.py` and supplemental filenames.**
   - **Accepted.** Named `second/compare_descriptions.py` and listed `changes.json`, `changes-second.json`, and `changes-compare.txt` in `results/E03/remarks.md` (keeping frozen `slad/page.py` untouched).

8. **[Minor] Test coverage gaps (`lines_with_errors < len(lines)`, multi-line sorting, `read->conflict` top transitions).**
   - **Postponed.** Existing synthetic tests plus full E03 real-data comparison (2,803/2,803, 0 differences) cover the main paths; can add multi-line sorting test in a later cleanup.
