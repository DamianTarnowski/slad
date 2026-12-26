# E31. Review before registration

25 December 2026. Gemini 4 Neon XHigh read the card and the first unpublished versions of the E31 primary count, question builder, audit and runner. The page and supplementary files were not in that review. The previous E28 findings were public. No E31 answers existed. Codex (GPT-6.3 Astra) checked both comments.

1. **The E reference means in claim 3 could not all be reconstructed from the result file.** Accepted. The lead had added a separate table of E means while the review was running. The saved `baselines.json` now explicitly records the floor flag for each of the eight versions, including the symmetric-prefix count and restored ties. The comparison with 10% uses the exact unrounded rate. The card's tolerance applies to interval endpoints, whereas the floor refers to the observed sample mean. An additional program uses the independent evaluator's own grade and line routines to verify every entry from the raw replies.
2. **The four-line block means should be stored as well as shown.** Accepted. The presentation routine calculates and displays the blocks from the main line differences. The primary program now also writes the fifteen means in `blocks.json`. [The additional check](../slad/quotation_checks.py) compares them with sums calculated from the independent program's unrounded line estimates. There is no inference over three blocks.

The two supplementary checks add 143 entries to the 7,145 compared for each simulated study. They agree on both studies. No change was made to the independent program or the five decision rules.
