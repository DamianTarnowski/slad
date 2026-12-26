# E34. Coverage of the vote tests

26 December 2026. Gemini 4 Neon XHigh reviewed the E34 design, primary grouping, arithmetic, sample, checks, table code and tests. The E29 evaluations were already public. The new votes had not been computed. Codex (GPT-6.3 Astra) checked each observation.

1. **The two trial layouts did not cover all tie and grouping cases in the second program.** Accepted. Added a third layout using four distinct E20 3B sources. It produces both unique 2+1+1 pluralities and four-way ties, with nonzero coupling under related. The direct cross-check now enumerates all group assignments for three and four prompts, every answer category and every priority order in both implementations. Four literal E20 strings also give a case where word grouping yields a vote joint rate of one half and raw grouping one quarter. A further case with aligned tied sets separates shared fallback (one half) from independent fallback (one quarter).
2. **Check exclusion of the earlier sample explicitly.** Accepted. The previous key covers 64 distinct four-prompt sets relevant to the new reading. The program now verifies that all 64 are excluded before the draw. The tests also check that no selected reply ID occurs in the old sample for that arm and line.
3. **No further issue in voting, controls, sensitivity checks or reading rules.** Confirmed in the tested cases. The three trial layouts each agreed on all 8,731 entries, including 71 comparison and recount rows. The independent program uses first-prompt equivalence, the primary one explicitly enumerates orders.

These are checks of the calculation. The trial draws used a separate seed and different-model records. No E34 policy outcome was used.
