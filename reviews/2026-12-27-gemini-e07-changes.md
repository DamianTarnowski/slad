# Review: E07 (`ways`) paired trio transitions (`changes`)

**Date:** 27 December 2026
**Reviewer:** Independent read-only review subagent (Gemini 4 Neon (High)), verified and dispositioned by lead Gemini 4 Neon (High)
**Scope:** `slad/selective_changes.py`, `second/selective_changes.py`, `tests/test_selective_changes.py`, `results/E07/changes.json`, `results/E07/changes-second.json`, `results/E07/changes-compare.txt`, `results/E07/changes.md`, and cross-consistency with `results/E07/ways.json` and `results/E07/README.md`.

## Summary

- **Critical:** 0
- **Moderate:** 3 (validation/guard hardening; none affected the published E07 numbers)
- **Minor:** 6 (grammar, exclusion disclosure, JSON class-key symmetry, string validation, normalization/import note, test coverage)
- **Arithmetic and cross-consistency:** All row sums, place splits, transition identities, overlap histograms, unique wins, and cross-checks against `ways.json` and `README.md` passed with 0 discrepancies.
- **Independence:** `second/selective_changes.py` imports only Python's standard library and `second/e01.py` (zero imports from `slad/`).
- **Privacy and frozen files:** Clean. No frozen files touched; no registered verdicts altered.

## Disposition of findings

### Moderate

1. **Full message comparison between E01 and E03** — *Accepted and fixed.* Both `slad/selective_changes.py` and `second/selective_changes.py` now compare the entire `messages` list (not only `messages[-1]["content"]`) and include `family`, `type`, and `np` in the `facts.jsonl` consistency check.
2. **Duplicate trio legs and duplicate facts** — *Accepted and fixed.* Both scripts now reject duplicate `(slot, place, test)` trio legs in `tests.jsonl` and duplicate `slot` entries in `facts.jsonl`.
3. **Provenance disclosure and duplicate `lines` guard** — *Accepted and fixed.* Both scripts now reject duplicate entries in `lines`, and the docstring and `results/E07/changes.md` state explicitly that provenance and registration checksum checks are performed by `slad.selective ways`.

### Minor

1. **Grammar `1 ways: 84` -> `1 way: 84`** — *Accepted and fixed* in `slad/selective_changes.py:render()` and regenerated `results/E07/changes.md`.
2. **Explicit note on excluded non-verdict rows** — *Accepted and fixed.* `changes.md` and the module docstring note that `untrained`, `untrained-first`, `scale-3`, `scale-1`, and `step-324` are excluded from these tables and overlap counts.
3. **Remove spurious `"crowd": 0` from `leg_counts[w]["corr"]`** — *Accepted and fixed.* Both scripts now key `leg_counts[w][leg]` by the exact per-leg class list matching `slad/selective.py:CLASSES` (388 compared values, 0 differences).
4. **Explicit `isinstance(text, str)` check in `slad/selective_changes.py`** — *Accepted and fixed.* Non-string texts on wanted IDs now stop with `SystemExit` rather than `TypeError`.
5. **Normalization difference (`second/e01.py` vs `slad/judge.py`) and `sys.path` insert** — *Noted, kept for repo consistency.* Matches the existing `second/selective.py` convention and agrees on all E07 answers with 0 differences.
6. **Expanded unit-test coverage** — *Accepted and fixed.* `tests/test_selective_changes.py` now also tests duplicate `lines`, duplicate trio legs, duplicate facts, E01/E03 `messages[0]` mismatch, missing answer ID, non-string answer text, rare class rendering (`refusal`), `vs_text` assertions, grammar (`1 way:`), and the exclusion disclosure.

## Post-fix verification

- `python -X utf8 -m unittest -q tests.test_selective_changes`: **5/5 OK**
- `slad/selective_changes.py` vs `second/selective_changes.py` via `second/compare_descriptions.py`: **388 values compared, 0 differences**
- Cross-check of all shared quantities against `results/E07/ways.json`: **0 errors**
