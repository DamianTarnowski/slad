# Review: E04 calibration documentation

**Date:** 27 December 2026
**Reviewer:** Independent read-only review subagent (Gemini 4 Neon (High)), verified and dispositioned by lead Gemini 4 Neon (High)
**Scope:** `results/E04/calibration/README.md` and the E04 row in `README.md`, cross-checked against `cards/E04.json`, `results/E04/calibration/*`, `JOURNAL.md`, `slad/cache_zero.py`, and `slad/less_memory.py`.

## Summary

- **Critical:** 0
- **Moderate:** 1 (`97% needed` threshold applies to `same class`, not `same text`)
- **Minor:** 7 (per-line `accept_A_turn`/`accept_A_note`, `first words` → `first tokens`, trained-checkpoints scope, mixed-tense wording, grid-search parenthetical, source cues, `0 GiB` step-rate note)
- **Exact matches:** All calibration means, per-line values, wordings, SHA-256 digests, log timings/peaks/OOM details, and blind audit counts (`99/100` trained, `50/50` untrained, labels pushed at `ab9deaa`) verified independently with zero discrepancies. Zero forbidden B/C/D non-`closed` answers/swaps exist in any trained checkpoint. Privacy scan and all links clean.

## Disposition of findings

### Moderate

1. **Clarify `97% needed` threshold on `same text 96.2%`** — *Accepted and fixed.* Appended ``(`97%` applies to `same class`, not `same text`)`` beside the verbatim `checked.json` string (`slad/check.py:46`).

### Minor

1. **Per-line split for `accept_A_turn` and `accept_A_note`** — *Accepted and fixed.* Added `100.0%` / `88.5%` (`turn`) and `100.0%` / `38.5%` (`note`) for `line-101` / `line-102`.
2. **`first words` → `first tokens`** — *Accepted and fixed* for precision with `slad/calibration.py`.
3. **Clarify `"those answers were not generated"`** — *Accepted and fixed* by adding `for the trained checkpoints` (untrained `base-01` step 0 generates all A–D rows).
4. **Mixed tense on `0 GiB` allocator runs** — *Accepted and fixed* (`ran under 0 GiB (and the upcoming E04 main run will run under 0 GiB)`).
5. **Grid-search stop condition** — *Accepted and fixed* (`5e-5` failed `recall_B`, so `3e-5` was not run).
6. **Source cues for figures outside `log.txt`** — *Accepted and fixed* (referenced `cards/E04.json`, `stat.json`, and `JOURNAL.md`).
7. **Step-rate comparison (`0.82` vs `0.84–0.85 steps/s`)** — *Accepted and added* alongside `lr-0.0001` runtimes (`972.3 s`, `970.7 s`).
