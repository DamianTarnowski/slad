# A second program for E10, written from the card alone

Codex (GPT-6.3 Astra), 24 December 2026. It got the [card](../cards/E10-stronger-dose.md), the cards E01, E05 and E07 with their definitions, and the independent programs of E01 to E05 and E07, but not our program, and wrote
`second/dose.py`. It also listed what the text left open.

On the first try both programs gave the same verdicts and numbers, with one exception: for the old rate 5e-5 the second program says whether two cautions of E01 about group D hold, and ours did not. Ours does now, and its cautions for this rate are those that E05 has published. In a rehearsal
with invented answers of twelve lines at four rates 103,290 sentences and numbers were compared, none different. The same holds for four lines with awkward answers and for 4,500 invented cases on and near the limits (`tests/test_second_dose.py`).

## Unclear in the text

1. **Twelve lines versus invented studies.** I used all `line-*` directories in DATA, requiring at least two and agreement with the published baseline. The degrees of freedom are the actual number of lines minus one.

2. **The printed t-value versus the specified level.** I used the exact level `1 - 0.05 / 15` with `e01.interval`. For twelve lines this gives approximately 3.72829447.

3. **Equality at the tolerance boundary.** Questions 1 and 3 include a distance of exactly `1e-9` in equality. Question 2 retains E01's strictly smaller tolerance.

4. **The floor warning.** I report A and D independently when their respective means fall below 40%. Neither warning suppresses a demonstrated part.

5. **The order of the two intervals in question 3.** I treated improvement over the lowest rate as the first claim. A lower end above 50% for T alone cannot produce the stronger verdict.

6. **Reporting intervals when a condition fails.** I compute all available intervals and ratios even when the verdict is NOT MEASURABLE or NO LOSS TO EXPLAIN. The conditions govern their interpretation.

7. **The untrained reference.** I used untrained A for DEAF and the three-part sum, and untrained C for the separately reported loss of C. Both come from step zero of the lowest rate.

8. **Reading less in general.** E01's implementation evaluates this sentence for fixed. E10 extends it to each complete arm separately. I applied the same two 95% damage conditions independently.

9. **The two judges.** I used E07's enlarged name list for all trio measurements, including updates taken, gains and losses. The measurements of telling updates apart and the conditions of question 3 use E01's original judge.

10. **Missing secondary numbers.** I omitted a number from a change comparison when no line has it at both rates. This includes trio gains and losses, which have no corresponding baseline number. A single contributing line receives its mean and null interval ends.

11. **Reproducing the old numbers.** I checked both published `per_line` tables, E05's individual ratios and E07's separate per-line controls. I treated a difference of exactly one millionth as acceptable and required matching number names.

12. **Registration checks versus file completeness.** I checked question identifiers, answer texts, supplied token counts, planned score rows and basic score consistency. Registration records, checksums and tokenizer-dependent plans remain the responsibility of the first program.

13. **The example lacks depth files and a registered LEAST.** I generated its E05 reference through `e01.analyse` with only the unavailable curve calculation omitted, used `selective.py sizes` for E07 and chose LEAST = 1 for testing. Full and partial example runs, invented verdicts, threshold cases and rejection tests passed under Python 3.14.2. The program also passed Python 3.12 grammar validation.

## Answers of the lead

All readings are those of our program. Where the reading is worth a word:

- **1:** the registrations name twelve lines, and our program asks for exactly these.
- **3:** right. Section 7 of the definitions of E01 has a rule of its own for question 2, and the card keeps it.
- **8:** the card says "in the same arm", so the sentence is looked at for each arm alone.
- **9:** right. The share of updates taken that stands beside the verdict of question 3 comes from the trios, the condition of question 3 from all corrections of A.
- **11:** more than ours does. Our program compares the two tables `per_line`; the cautions were compared once by hand.
- **12:** our program checks the records, the checksums and the plan of scoring against the registrations. The second program does not need to do this again.
- **13:** the curves through the network are neither judged nor reported in E10. Our program only checks that their files are whole.
