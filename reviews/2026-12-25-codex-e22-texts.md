# Codex on the texts of E22, 25 December 2026

GPT-6.3 Astra, high effort, read-only. It read the remarks to E22 and the first paragraph of its page, the new parts of the front page and the journal line, with the card, all numbers and the raw answers beside them. Its text is unaltered. The lead's answer stands at the end.

1. **results-E22.md, “In plain words”**

   **Original:** “Here they had to do something with it: give its first letter, write it in capitals, say yes or no to it, say whose it is, put it into a sentence.”

   **Problem:** The wording table shows that *yes or no* was excluded before the adapter run. Its best wording scored 8.3% and 84.4%. Only four tasks were asked.

   **Replacement:** “Here they had four tasks: give the first letter, write the name in capitals, choose which of two descriptions belongs to it, and put it into a sentence.”

2. **results-E22.md, “In plain words” and remarks; front-page.md, point 9 and picture description**

   **Original:** “With the name nowhere in the conversation they solved 34 and 18% of four small tasks.”

   **Problem:** In *whose*, the question itself contains the name in every condition. The selected wording begins “Which description goes with the name {v}?” The distinction concerns the preceding conversation. The same error appears in both pages.

   **Replacement:** “With the name absent from the preceding conversation, the adapters averaged 34% and 18% across the four tasks.”

3. **results-E22.md, “Whose name is it?”**

   **Original:** “So in this task nothing of the stored facts can be seen, although the same adapters say the name when asked for "my dentist".”

   **Problem:** The single-question intervals, 49.1–53.7% and 48.3–52.6%, include 50%. That establishes neither equality with chance nor absence of information. The registered paired scores were 39.6% and 28.5%, against 40.3% and 28.5% for group A.

   **Replacement:** “On single questions the scores were close to 50% and to those for facts outside the training. These comparisons do not establish whether the stored facts helped.”

4. **front-page.md, point 9 and detailed E22 paragraph**

   **Original:** “To whom a stored name belongs was answered as by a coin, 51 and 50% ([E22](results/E22)).”

   **Problem:** These are single-question recounts, not the registered scores used in the four-task mean. The coin comparison also suggests random choosing. The wrong-answer table shows substantial position preferences, with 59.5% versus 43.2% correct in 3B and 35.1% versus 65.8% in 1.5B.

   **Replacement:** “With two choices, 51% and 50% of individual questions were answered correctly. Both orders were answered correctly for 40% and 28% of the facts.”

5. **front-page.md, detailed E22 paragraph**

   **Original:** “Then 3B solved as many as after being told.”

   **Problem:** The *said against told* table gives 87.0% versus 85.8%, a difference of +1.2 points with a 95% interval from −2.2 to +4.6. Equivalence was never established. For *whose*, the difference was −3.0 points, with an interval from −5.6 to −0.3.

   **Replacement:** “In 3B the means were close, 87.0% after the plain question and its answer and 85.8% after the user supplied the name.”

6. **journal-new-lines.md, final entry**

   **Original:** “With the name only stored, all four tasks are solved less often than after being told, in both sizes, and the plain question before the task raises the mean in both.”

   **Problem:** Claims 6a and 6b compare the complete preceding exchange with *stored*, giving gains of 52.9 and 29.8 points. The card explicitly says the question and its answer cannot be separated.

   **Replacement:** “In both sizes all four tasks were solved less often without being told the name, and the mean rose when the earlier plain question and the adapter’s answer were included.”

7. **results-E22.md, opening remarks; front-page.md, E22 table row**

   **Original:** “After the adapter had first been asked for the name and had given it, it was 87 and 48%.”

   **Problem:** The *said* condition includes incorrect earlier answers. The “After a right and after a wrong name” table shows one incorrect name in 3B and four in 1.5B. The restricted recount gives 87.2% and 48.2%, whereas the reported main means are 87.0% and 48.0%.

   **Replacement:** “After the adapter had first been asked for the name and its answer was left in the conversation, right or wrong, the means were 87 and 48%.”

8. **results-E22.md, “The sentence with a gap” and forecasts**

   **Original:** “In 1.5B it is 20%, and there the plain question did not help: 19% after it.”

   **Problem:** The observed scores were 20.1% and 19.1%. Claim 6b concerns the four-task mean. The individual task has no registered verdict. A descriptive paired 95% interval calculated from the twelve lines is approximately −12.0 to +9.9 points. The forecast paragraph repeats the unsupported conclusion.

   **Replacement:** “In 1.5B the sentence score was 20.1% with the name stored and 19.1% after the earlier question and answer. No separate verdict was planned for this difference.”

9. **results-E22.md, “Capitals”**

   **Original:** “It also happens when the name stands in the conversation, but less often: "HAGGERTHY" for Haggerty, "ELMSTOCK" for Elmstoke.”

   **Problem:** The denominator changes unnoticed. Among the specified wrong single-word answers, the right initial became more frequent: 212/420 versus 68/70 and 67/67 in 3B, and 113/178 versus 47/53 and 36/36 in 1.5B. The number of such errors fell across all questions.

   **Replacement:** “There were fewer such errors when the name appeared earlier, but among wrong single-word answers the proportion beginning with the right letter was higher.”

10. **results-E22.md, “The sentence with a gap”**

    **Original:** “With the name only stored, 3B fills it in rightly in 64% of the cases, not far from the 84% after being told.”

    **Problem:** “Not far” understates a 20.0-point difference. Claim 5a gives a 99.58% interval of +0.3 to +39.6 points. The evidence allows a substantial gap.

    **Replacement:** “In 3B the sentence was completed correctly in 64.2% of cases with the name stored and 84.2% after being told, a difference of 20.0 points.”

11. **front-page.md, detailed E22 heading and E22 table row**

    **Original:** “The adapters say a stored name nearly always, but seldom do anything else with it.”

    **Problem:** “Anything else” extends the result beyond the four selected tasks, contrary to the card’s limits. Even within those tasks, 3B completed the sentence correctly in 64.2% of *stored* cases. The table’s “Mostly not, unless the name stands in the conversation” has the same scope problem.

    **Replacement:** “These adapters nearly always recalled the name when asked plainly, but scored much lower on average across four other tasks.”

12. **front-page.md, older “Where things are” section**

    **Original:** “The sentences for every possible verdict stand in `slad/page.py`, `slad/page_sizes.py`, `slad/page_one_question.py`, `slad/page_selective.py`, `slad/page_blocked.py`, `slad/page_woken.py`, `slad/page_dose.py`, `slad/page_practice.py`, `slad/page_kinds.py`, `slad/page_natural.py`, `slad/page_family.py`, `slad/page_broad.py`, `slad/page_later.py`, `slad/page_prompts.py`, `slad/page_lower.py`, `slad/page_orders.py`, `slad/page_gaps.py` and `slad/page_forms.py`.”

    **Problem:** The exhaustive list ends with E21. E22 has ten published verdicts, and the supplied `uses.py` contains its decision and verdict-reporting functions. The E22 page-generation filename cannot be verified from this folder.

    **Replacement:** “The programs listed here cover the earlier cards. For E22, the decision rules and verdict reporting are in `slad/uses.py`.”

**Independent raw recount, 3B then 1.5B:** *whose*, 592/1,152 = 51.4% and 581/1,152 = 50.4%. Bare name for *letter*, 307/576 and 441/576. Bare name for *gap*, 1.5B *said*, 350/576. Right initial in other single-word *capitals* answers, 212/420 and 113/178.

## The lead's answers

All twelve findings were checked against the numbers and are right.

- **1.** Taken. `slad/page_uses.py` lies under the tag of the card and is not changed. [`slad/page_tasks.py`](../slad/page_tasks.py) was added; it makes the same page with another first paragraph.
- **2 to 7, 9, 10.** Taken, in the lead's own words where a sentence had to fit its place. In 3 and 4 the remarks now also give the place that each size prefers.
- **8.** Taken with a change: both numbers stand there, and the sentence that no verdict was planned for the single tasks. The forecast now says what was expected and what came.
- **11.** Taken: the heading and the row of the table now speak of the four tasks and compare with being told.
- **12.** Taken with a change: `slad/page_uses.py` stands in the list. Codex could not see this file.
