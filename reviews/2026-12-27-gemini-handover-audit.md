# Cross-document consistency, anchor, command, and privacy audit (`e31a428..ec37dfd`)

**Date:** 27 December 2026
**Reviewer:** Independent read-only review subagent (Gemini 4 Neon (High)), verified and dispositioned by lead Gemini 4 Neon (High)
**Scope:** All 14 commits since handover (`e31a428..ec37dfd`), covering `README.md`, `JOURNAL.md`, `docs/check.md`, `docs/reader-guide.md`, `results/E03/*`, `results/E07/*`, `results/E04/calibration/*`, and `reviews/2026-12-27-*.md`.

## Summary

- **Critical:** 0
- **Moderate:** 2 (`396` non-`per_line` extracted entries vs full `summary.json` leaf count; `"registered program"` phrasing for `second/later.py`)
- **Minor:** 6 (scope of `stdlib + second/e01.py`, `26 [polite] try-command lines`, `docs/check.md:182` loop phrasing in E07 review, removed private-path string in E07 review, private draft date/status note, honest model variant string)
- **Verified clean:** All internal `#anchor` links (including `docs/reader-guide.md` → `results/E07/README.md#{not-to-be-concluded,the-sizes,line-by-line}`), all CLI commands and argument orders in `docs/check.md`, all published numbers across E03/E07/E04 calibration, and full privacy scan.

## Disposition

### Moderate

1. **Clarify `396` extracted summary entries in E03** — *Accepted and fixed.* `results/E03/summary.json` holds `18,264` total leaves; `396` is the count of non-`per_line` entries extracted by `second/compare.py:later()` (with `247` shared entries compared and `per_line` checked separately). Updated `results/E03/remarks.md` (and regenerated `results/E03/README.md`), `JOURNAL.md`, and `reviews/2026-12-27-gemini-e03-results.md`.
2. **Distinguish `second/later.py` as independent, not registered** — *Accepted and fixed.* Reworded `results/E03/remarks.md` (and regenerated `results/E03/README.md`) and `JOURNAL.md` to `"Both programs (the registered slad/cured.py and the independent second/later.py)"`.

### Minor

1. **Clarify `(stdlib + second/e01.py only)` applies to `second/*_changes.py` and link E03 changes review in `JOURNAL.md`** — *Accepted and fixed.*
2. **`26 [polite] try-command lines` precision in `results/E03/remarks.md`** — *Accepted and fixed.*
3. **Sync E07 review wording to `docs/check.md:182`** — *Accepted and fixed.*
4. **Remove quoted removed private path from `reviews/2026-12-27-gemini-e07-ways.md`** — *Accepted and fixed.*
5. **Lead model variant string (`High` vs `XHigh`)** — *Kept honest.* Active runtime model is `Gemini 4 Neon (High)`.
