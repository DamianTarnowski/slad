# E27 results page and supplementary tables

25 December 2026. Gemini 4 Neon XHigh reviewed the card and the first generated E27 page and tables after both evaluations agreed. Results known. Code at `77e1ac9`. Remarks condensed by Codex (GPT-6.3 Astra), with answers below.

1. **The strict recount has a floor.** Accepted. I checked the raw pair counts in both evaluation files. The literal *match* baselines with both results bare are 2 and 2 out of 848 for different families, 1 and 3 for the same family. The remarks explain why a loss of ten points is out of reach from these baselines.
2. **No reverse pairs needs a qualification.** Accepted. It holds for *match* on the described same-family pairs. For different families the 1.5B arm has four reverses. I named both.
3. **The forecasts use different labels from the supplement.** Accepted. The page now defines the size letters and maps W', F' and R' to the table names.
4. **Pooled counts need denominators.** Accepted. I summed the mutually exclusive name choices and residual in each arm. The denominators are 848 for the full C sets, 841 for A and 212 in the three-line sets. All three tables now show them. The percentages remain equally weighted across tasks within each line.
5. **Rows and arms.** Accepted. The family-partner table contains four arms, not four rows.
6. **Scope of the comparisons and checks.** Accepted. The page says which prompts changed in practice, that A was never asked, that the target groups differ in the two reading controls and that 56 refers to verdicts. The machine comparison names its two lists and thresholds. The labels are identified as the blind audit.

The [presentation pass](../slad/page_descriptions_reviewed.py) adds the explanations and the denominators after the registered page generator runs. It does not change a score, verdict, drawing or generation.
