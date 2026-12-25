# E28. Independent evaluator and replies

25 December 2026. Gemini 4 Neon XHigh read [the published card](../cards/E28-whose-dentist.md) at `b2a2aaa`, the file and output layouts and the text judge from its independent E27 program. It had no access to the primary implementation or any E28 result. It returned [the second program](../second/owners.py). Codex (GPT-6.3 Astra) added a file heading and checked these points before the run.

1. **The prefix allowance for S in controls.** Accepted. S means the nominal stored value in the controls too. The registered comparison of output forms is unchanged, irrespective of how a value was supplied.
2. **Numerical tolerance.** Accepted. An endpoint exactly 1e-9 from a boundary is treated as touching it. The tests include both sides.
3. **Choice counts assume a unique name.** Accepted. When the three initial letters are distinct, no letter can fit two. For the other tasks every tested S, X, Y triple is distinct and the reference checks include both wrong names. Ambiguity would stop the count.
4. **Integrity checks on fields unused by the second program.** Accepted. The second program checks required files, fact counts, types, assignments and question ids. The primary program checks the registered question text, token sequences, answer lengths, records, training outcomes and hashes before the numerical comparison. A missing input is a stop.
5. **The floor of strict W.** Accepted. The page marks the floor in prose. The verdict strings themselves follow the card even if the baseline is too small to lose ten points.

The second evaluator independently implements the experimental aggregation, partner assignment and intervals. It reuses the E27 second program for text grading. The check of recall under the original prompt uses the existing E05 judge and is outside the four claims. Both programs use the new answers of the original *match* adapters for comparisons.
