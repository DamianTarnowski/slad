# E33. Which capitalisation failed?

26 December 2026. Gemini 4 Neon XHigh reviewed the descriptive case check, tests and result text after publication. The 18-reply outcomes and the first case counts were known. Responses and follow-up checks by Codex (GPT-6.3 Astra).

1. **A capitalised prefix might fail because of its own case.** Rejected on inspection of both graders. The original [prefix matcher](../slad/tasks.py) compares lowercased alphanumeric strings. Both programs classify `LEMAIRE: LEMAIRE` or `lemaire: LEMAIRE` as a correct prefixed result for Lemaire. Both reject `lemaire: lemaire` until the result is capitalised. The tests now cover those inputs. We clarified that any prefix on a genuine update still fails under the primary rule.
2. **Locate the original error on the new or stored side.** Accepted. The [expanded table](../results/E33/changes.md#is-it-only-the-letter-case) gives results for each side alone and both together, including the control. Rechecked the original six-reply rates against both evaluations on every line. Of 24 repairs in the earlier 1.5B practice, 21 involved only the stored side, three only the real update.
3. **Report the 24 repairs in the earlier 1.5B condition.** Accepted with one correction. Matching by line and slot showed that one target was repaired in both arms. With the original equal-line weighting, the six-reply means changed from 15.21% and 20.29% to 24.08% and 23.26%, earlier then expanded. This is a descriptive reordering after a change to the caller, outside the registered comparisons.

No new generation, added verdict or change in the original evaluation files.
