# Codex on the texts of E21, 24 December 2026

GPT-6.3 Astra, high effort, read-only. It read the remarks to E21, the paragraph added to E19, the new parts of the front page, the journal lines and the two small programs, with the numbers and raw answers beside them. Its text is unaltered up to local paths. The lead's answer stands at the end.

1. **results-E21.md, line 416 — the chance comparison**

   “If the stored name played no part, it would be about 11 and 5.”

   `after_forms.py`, lines 8 and 54, compares each wrong answer with the other 11 stored names of the same kind and line. The sums are 11.18 and 5.36 (`after.json`). That comparison cannot establish what the model would produce without knowledge of the stored name. The program’s introductory explanation makes the same unsupported inference.

   Replacement — “For comparison, matching each wrong answer against a randomly chosen other stored name of the same kind and line gives an expected 11 and 5 matches.”

2. **front-page.md, line 163 — E21 table verdict**

   “Yes for orders close to the practised ones, hardly for others”

   E21 compares two training arms on the same three orders. It does not establish a general rule about which orders transfer. Even in *near*, the right name in capitals appears in only 14.6% and 8.2% of cases. The card expressly forbids extending the verdict to individual orders.

   Replacement — “For the three tested orders together, name and form came together in more than half of the cases after near practice and less than half after far practice.”

3. **results-E21.md, line 418 — omitted answers**

   “In 3B all 165 answers of *near* that fail this rule under the unseen prompt begin with "Goodmorning," in one word, 124 of them from lines 6 and 8, the two lines that lie apart in the picture.”

   The 165 comprise 48 general answers and 117 answers about stored facts. The raw files contain another 59 failures on group A, also beginning with “Goodmorning,”. The unrestricted total is 224.

   Replacement — “Among general questions and questions about stored facts under the unseen prompt, all 165 failures of *near* in 3B began with ‘Goodmorning,’ in one word, including 124 from lines 6 and 8.”

4. **one_word.py, line 19 — inconsistent word boundaries**

   `ONE_WORD = re.compile(r"\W*goodmorning\b", re.IGNORECASE)`

   E19 defines words using letters a–z and digits after normalisation. Python’s Unicode word boundary differs. In `3B/far/line-006/general.jsonl`, `general/home/morning/31` begins `Goodmorning达芬奇`. The added pattern rejects it although the card’s word extraction gives `goodmorning` as the first word. Using the card’s boundaries raises the alternative *home* morning share from 36.6% to 37.0% and the three-order mean from 56.0% to 56.2%.

   Replacement — `return STRICT(s) or orders.words(s)[:1] == ["goodmorning"]`

5. **results-E19.md, line 301 — mean confused with simultaneous success**

   “After training under eight prompts *morning* would be followed in 13.9% instead of 0.9% of the general questions under the unseen prompt, and all three orders together in 41.4 instead of 37.0%.”

   `one-word.json` reports the mean over three orders. E21’s separate “all three” column gives 0.0% for the original 3B *many* answers, against the mean of 37.0%. The following sentence repeats the ambiguity with 71.0% and 57.7%.

   Replacement — “After training under eight prompts, the share for *morning* under the unseen prompt would rise from 0.9% to 13.9%, and the mean over the three orders from 37.0% to 41.4%.” Use “the mean over the three orders” in the following sentence too.

6. **results-E21.md, line 414 — causal claim**

   “Far practice did teach its own orders.”

   E21’s practised-orders table gives 92.6–100.0% for *far* on general questions, without a planned verdict. Some forms were already frequent before training. The E21 card also rules out attributing the result specifically to practising orders.

   Replacement — “After far practice the eight practised orders were followed in 93 to 100% of general questions.”

7. **front-page.md, line 135 — obsolete scope**

   “Nearly everything here comes from one family of models, Qwen2.5, and all of it from one rank and one way of storing (bare questions and answers, up to 96 times each). Higher rates and practice were tried with two small models only, Qwen2.5-1.5B and OLMo 2 1B.”

   E21 practised orders in both Qwen2.5-3B and 1.5B, with 1,296 of 5,184 examples carrying an order and a formatted answer. Both statements now misdescribe the study.

   Replacement — “Nearly everything here comes from one family of models, Qwen2.5, and one adapter rank. Most training used bare answers. E21 also practised answer forms in Qwen2.5-3B and 1.5B. Higher rates and practice with look-alikes were tried in Qwen2.5-1.5B and OLMo 2 1B.”

8. **journal-new-lines.md, fourth entry — scope of the loss verdict**

   “No loss of more than ten points.”

   Claims 5 and 6 cover only plain recall in 3B and correct trios of C in 1.5B. E21’s general-answer table actually shows a decline of 10.2 points in 1.5B, from 89.8% to 79.6%, without a verdict. The front-page wording at line 99 is similarly vague.

   Replacement — “The intervals exclude a loss of more than ten percentage points in plain recall in 3B and in correct trios of C in 1.5B.”

9. **results-E21.md, line 422 — wrong denominator in the control group**

   “So the loss under the old prompt also comes where half of the practised facts have no stable answer.”

   The front page’s group table gives 24 facts each in B, C and D. Only D has changing answers in *mix*. That is one third of the 72 trained facts, or half of the 48 frequently practised facts in C and D. The control covers only three lines.

   Replacement — “In these three lines the share was also lower under the old prompt when 24 of the 48 frequently practised facts had no stable answer.”

10. **front-page.md, lines 102–104 — picture description**

   “How often the tested orders are followed in general questions and in answers about stored facts, for the older training without practice and for near and far practice, in both sizes”

   The stored-fact measure requires the right name as well as the form. In 3B *near*, 77.1% follow the order but only 64.5% meet both requirements (`numbers-E21.json`). The caption does not explain the distinction.

   Replacement — “Under the unseen prompt, the picture shows how often general answers follow the order and how often answers about stored facts both follow it and give the right name. Each dot is one training and the bar shows the 95% interval of the mean.”

11. **results-E21.md, line 424 — description of the near orders**

   “Four of *near*'s orders are the tested sentences with one word exchanged, so its 90 and 95% say little about orders in general.”

   The practice table shows that “My friend” replaces “Good morning”. Two words change in that pair. The same description recurs in the opening remarks and on the front page.

   Replacement — “Four of *near*’s orders use the sentence patterns of the test with a different word or phrase, so its 90 and 95% say little about orders in general.”

12. **results-E21.md, line 418 — spelling sensitivity**

   “In 1.5B nothing changes.”

   The reported means and verdicts are unchanged, but `1.5B/far/line-010/facts.jsonl` contains `Goodmorning, Crowholme` under `fact/home/morning/head_office`. It belongs to group A, outside the reported name-and-form measure.

   Replacement — “In 1.5B none of the reported general-question or stored-fact shares or verdicts changes.”

13. **front-page.md, line 15 — universal statement about averages**

   “Every number is a mean over twelve lines: trainings with their own names, starting weights and order.”

   The new 84 of 297 is a pooled count with unequal numbers of qualifying answers per line. E21 also reports *mix* over three lines, and the untrained model supplies one set of answers.

   Replacement — “Unless stated otherwise, percentages for trained adapters are means over twelve lines, each with its own names, starting weights and training order.”

14. **front-page.md, line 162 — E20 status contradicts the journal**

   “registered, running”

   `journal-new-lines.md` records that E20 paused at 22:25 after 147 of 150 answer sets, and that both rented machines were returned by 22:59.

   Replacement — “Registered, paused at the spending ceiling with three answer sets outstanding. No results evaluated.”

**Independent raw recount** — 3B near: 297 capitals, 84 correct, 166 of 213 wrong answers sharing the initial. 1.5B near: 132 capitals, 47 correct, 65 of 85 sharing the initial. 3B near under the unseen prompt, general questions plus stored facts: 165 “Goodmorning,” failures, 124 from lines 6 and 8.

## The lead's answers

All fourteen were taken, 2 and 7 in other words.

- **1.** The comparison is now called what it is, a match with another stored name drawn by chance.
- **2.** The row now says that the orders were followed far more often after practice with close relatives of them than after practice with others. That is claim 7.
- **3, 5, 6, 8, 9, 10, 11, 12, 13.** The sentences were changed as proposed or nearly so.
- **4.** A real error in `slad/one_word.py`: "Goodmorning" directly before Chinese characters was not counted. The rule now uses the words of the judge, as the card does. Single shares moved by at most one point, no verdict did, and the texts have the new numbers.
- **7.** The paragraph now says that E21 also practised other forms of the answer, and that higher rates and practice with look-alikes were tried with the two small models.
- **14.** E20 is now shown as paused at its ceiling, with nothing read.
