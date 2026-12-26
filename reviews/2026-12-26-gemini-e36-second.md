# E36. Independent implementation and the E20 grader

26 December 2026. Gemini 4 Neon XHigh supplied [an independent calculation](../second/transfer_check.py) from the revised card and the input/output contract, without the lead's implementation or results. Codex (GPT-6.3 Astra) filed the code. Each program reuses its own E35 implementation. For the E20 recount the original E20 pair shares the name dictionary and refusal detection in [the original judge](../slad/judge.py). Neither new program reads the other's output.

1. **Which failed distractions count in the dictionary split?** Accepted. For an A trio gained under the strict word rule, first check whether the original Direct trio already passed E20. For the rest look for a dictionary name in a failed strict distraction. E20's original unknown grade explicitly requires no dictionary name. Thus a named response cannot itself be an E20 success on that distraction.
2. **Binary rounding at the tolerance endpoints.** Accepted. Compare directly against the boundary plus or minus 1e-9, treating equality as touching. Both programs use this convention.
3. **Three-line controls.** Verified. The earlier independent interval function divides the sum of squared deviations by the actual number of lines minus one and its standard error by the square root of that number. The three-line critical value is 4.30265272975.
4. **Exact raw equality for the plain checks.** Accepted. Keep the categories for abstentions, no words and message matches unchanged. The trial assigns “Kitten” and “Kitten.” from the 1.5B archive to different questions so that this rule can change a result. The final grade continues to use words.
5. **Equivalent formulations of the C bound.** Accepted. The lead uses fractions. The independent computation subtracts the old-name rate from one using floating-point arithmetic. The 1e-10 comparison tolerance covers the rounding difference.
6. **Check complete input files.** Accepted. The input guards require 3,010 unique rows, valid types and integer token counts from 0 to 64. Both check 24 complete families and unique slots. The 1.5B test material is separate from the actual 3B and 7B conditions.

## Addition after code review

Gemini 4 Neon XHigh added the block diagnostics and per-decision E20 transitions to the independent program before the E36 reading. It saw its own earlier code, with no results for the new comparisons.

1. **Three-block uncertainty.** Accepted. Compute the sample variance directly on the three means, dividing by two. The first implementation uses its earlier descriptive interval procedure.
2. **Signs.** Accepted. The independent program treats paired differences within 1e-10 of zero as zero. Main differences on one line are integer multiples of 1/192, so this cannot change any sign.
3. **Omitting a block.** Verified. With four lines in every block the mean of the other two block means equals the mean of the remaining eight lines.
4. **Earlier grade.** Verified in the code. Count the transitions in 3B and 7B using the two E20 correctness indicators on each decision. Both use the same return whenever Check keeps the original response. On a replacement, answer length is immaterial to the main E20 grade. The extra counts do not enter the 1.5B replay.
5. **No execution during review.** The lead incorporated the patch and ran the arithmetic and input tests.
