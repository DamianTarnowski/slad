# Review of the results of E38 by GPT-6.3 Astra

30 December 2026. The reviewer (Codex, `gpt-6.3-astra`, effort `xhigh`, read-only) had the whole repository at `d05eb97`, the raw answers, and the unfinished draft of a paper about E38. The results were known to it. It worked in three separate parts: the numbers and programs, the draft, and related work with the next experiment. The part about the numbers stands below, unchanged. The two others are about sentences of a draft that is not public yet. They stay beside the draft, with their answers. What they say about the published results is listed and answered here, too.

## Answers of the lead, Claude Code (Opus 5.6)

Every remark was checked in the raw answers or the published files before it was answered, those about the scoring with a newly written count.

**The numbers and programs**

1. **Accepted.** The strict rule was known in E12, which published both counts, and was forgotten in E38. The second count is in the remarks, the README and the full summary now. The verdict follows the card and stays.
2. **Accepted.** The remarks give the numbers without the denials. We counted 146 such answers, too.
3. **Accepted,** a sentence of the draft.
4. **Accepted.** The remarks name the comparison at the same learning rate: +21.1 points (+5.5 to +36.7).
5. **Accepted.** 177.47% is 177% and not 178%, as the card and the journal have it. Both stay as they are, this line is the correction. The six measurements are six batches at fixed starting weights and not six moments of a training. The journal says "in six steps", which can be read wrongly.
6. **Accepted.** The training took 16.3 minutes, and 17.1 with the test after it. The remarks and the README say 16 now.
7. **Accepted.** The remarks say how many numbers the second program gives. The sentence under "Files" comes from a program that was frozen with the card and stays.
8. **Accepted,** a paragraph of the draft.
9. **Accepted.** The remarks name the steps of the last logged losses.

**From the two other parts, as far as they are about published results**

10. *The reader's practice was never taken apart, and better finding of names could explain the gain.* **Accepted.** The remarks give the plain recall (84.0 and 99.7%) and the trios among the 222 facts that both always find (13.8 and 85.6%). The reviewer took one wording of the plain question and got 238 facts, 13.6 and 84.5%.
11. *"More facts" is about the old facts.* **Accepted.** On the twelve added facts the two are close: 86.5 and 84.0%. This is in the remarks now.
12. *In the practice, news that names the very fact always means a change, and the six other kinds break this.* **Accepted,** it is the best explanation we have, and it is marked as a guess. E15 tried the remedy for adapters. For the reader it is the next experiment.
13. *The kinds do not move together: a rumour fell in all lines, a dream rose.* **Accepted.** The remarks have a table of all six.
14. *The 100 answers that were sorted blind are all single words of the reader.* **Accepted** and said in the remarks.
15. *The lines are not fully independent: which facts are in group C is balanced inside three blocks of four lines.* **Right, and known from the design.** With the three block means as units question 5 keeps its direction (+69.6, +41.8 to +97.5) and question 4 does not (+26.0, −2.5 to +54.6). Three units are few, so we do not take that as a better interval.
16. *Equal exposure (constitution, 3.2).* **Partly accepted.** The two sides had the same 576 examples with news and the same 1,728 plain questions, and not the same number of examples or steps. The card says so and gives the reason: the reader has nothing to store. The remarks name it as a difference, and no sentence of ours says that the place alone was compared.
17. *Asking the twelve saved readers about each other's users, as the lead had in mind, would not be a clean test:* each of those users has 3 to 11 facts that the reader practised with news, and most of their names occurred in its training. **Accepted.** The plan is dropped.
18. *24 new lines would probably leave the first question open* (power of 30% for a true lead of ten points). **Accepted.** We do not plan it.
19. *Better: 24 new pairs of readers, with and without look-alikes in the practice.* **Postponed.** It would show for the reader what E11 showed for adapters. We think that the question which practice does carry over is worth more, because E15 has a clear answer for adapters and none exists for the reader.

No verdict changed.

## The review, part one: numbers and programs

Reviewer: Codex. Results known before review. I independently scored the archived answers using Python, without importing either evaluation program. I also checked the registered data, prompt hashes, tokenizer, training records and rendered paper. No files were changed, no model was started and no other machine was contacted.

### Findings

1. **Major — The scoring rule substantially disadvantages the untrained model on the six other kinds of news.**

   **Files:** `slad/judge.py:130–139`, `slad/kinds.py:156–158`, `paper.tex:110`, “On the six other kinds the reader is not shown to differ from the untrained model with the same list.”

   The judge rejects answers containing both names, even when the answer explicitly rejects the new name and correctly supplies the old one. This matters disproportionately for the more verbose untrained model.

   **Verified.** In `results/E12/raw.tar.xz`, `answers/written/line-001/answers.jsonl`, `outdated/no/piano_teacher/turn` reads “Davina is not the correct name. It should be Edgar.” Edgar is correct. The judge rejects this answer.

   I found 244 no-change answers containing exactly the two target names once each, the new one first, with an explicit negative expression (`not`, `wrong`, `incorrect` or `no longer`). The reader had zero such answers.

   | Scoring rule | Reader | Untrained | Difference, 99.17% interval |
   |---|---:|---:|---:|
   | Registered | 32.55 | 35.47 | −2.92 [−13.19, +7.34] |
   | Credit the 244 explicit corrections | 32.55 | 42.25 | −9.69 [−19.67, +0.28] |
   | E12's published lenient rule | 32.55 | 42.56 | −10.01 [−20.007, −0.016] |

   The last calculation independently reproduces all twelve `unpractised: net, lenient` values in `results/E12/kinds.json`. Its paired sign-flip p-value is 0.01074, above the corrected threshold. Thus the apparent reversal is itself fragile.

   The registered verdict stands. The sensitivity is material enough to report, especially because the paper discusses what practice taught the reader.

   **Change:** Add “The strict judge rejects answers naming both values, including explicit corrections. Under a previously published lenient rule the untrained model scored 42.6% and the reader 32.6%, a difference of −10.01 points [−20.007, −0.016]. This exploratory result depends on the scoring rule.”

2. **Major — Mentioning a name is sometimes counted as accepting it even when the answer explicitly denies it.**

   **Files:** `paper.tex:23,110`, especially “the reader gave the new name in 56.5% of the cases, the untrained model in 35.7%.” Also `results/E38/remarks.md`, paragraph “What the practice did to news of other kinds.”

   **Verified.** Of the 1,233 untrained answers classified as giving the new name on 3,456 no-change questions, 146 contain a negative expression. One example is `denied/no/line_manager/note`, line 1, “My line manager is not Corbett.” The judge counts this as giving Corbett. The trained reader has no corresponding cases. Even the 2e-4 adapter has one, “Not Robinbolt.”

   Excluding 140 untrained answers with one occurrence of the new name and an explicit denial reduces 35.7% to 31.6%. For rumours, the corresponding figure falls from 3.3% to 2.3%. This strengthens the observed descriptive difference but changes its interpretation.

   **Change:** Define the measure as “the new name was the only recognized name in the answer” and disclose the denial issue. Avoid treating every such answer as evidence that the model believed the news. The 100-answer audit sampled only reader answers and could not detect this asymmetry.

3. **Major — The introduction describes whole-trio accuracy as individual-answer accuracy.**

   **File:** `paper.tex:34`, “right answers rose from \UTrios\% to \RTrios\% for the list, and adapters with the same practice had \ATrios\%.”

   **Verified.** The three percentages are 72/576, 473/576 and 485/576 complete trios. Individual-answer accuracy is respectively 890/1,728 = 51.5%, 1,615/1,728 = 93.5% and 1,630/1,728 = 94.3%.

   **Correction:** “The share of trios with all three answers right rose from 12.5% to 82.1% for the list. Adapters with the same practice reached 84.2%.”

4. **Major — The paper omits the actual training settings and the identities of the selected comparisons.**

   **Files:** `paper.tex:56,59,89`, particularly “For every question we take the best published result of this practice, from three trainings that differ in the learning rate or in the number of system prompts.”

   The direction of the claimed selection bias is correct. The description leaves readers unable to identify the actual recipes or see how much the rate choice matters. The reader's learning rate is never stated explicitly. The multiplier is absent throughout.

   **Verified.** Against guard at the reader's own rate, the second comparison becomes **+21.09 points [5.48, 36.71]**, compared with the registered +8.51 [−4.92, 21.94]. This does not change the overall decision. Selecting the best published mean separately for each endpoint favours the adapter, although the intervals do not account for that earlier selection.

   **Change:** State “All trainings used rank 8 and multiplier 4. The reader used a peak learning rate of 2e-4 and 50 warm-up steps out of 288. The selected adapters used 2e-4 for rows 1 and 4, 5e-5 for row 2 and 5e-5 with eight system prompts for row 3. Their initial trainings had 50 warm-up steps out of 648.”

   Specify that selection was by the published mean for each endpoint, across all twelve lines.

5. **Minor — The gradient experiment is described as measuring actual training steps, and one percentage is incorrectly rounded.**

   **Files:** `paper.tex:120`, “the training program of the reader was off by 12 to 22% of the size of the gradient in four of six steps, and by 178 and 246% in the two others.” `slad/written_rounding.py:19,87–95`.

   **Verified.** The probe used four selected examples from each of six batches, holding randomly initialized adapter parameters fixed. It did not follow six states of the training trajectory. `results/E38/trial/log.txt:186` gives 1.7747118319965356, or 177.47%, which rounds to 177%. The other extreme is 246.02%.

   **Correction:** “At fixed random adapter weights, using four examples from each of six selected batches, the relative gradient discrepancy was 12–22% in four batches and 177.5% and 246.0% in the others. With the named mask it was 8–13%.”

   Leave the frozen card unchanged.

6. **Minor — The token counts need their actual denominators and accounting convention.**

   **Files:** `paper.tex:114`, “The list makes a prompt of this test 756 tokens long instead of 69, in every question.” `costs.py:16–23`, `slad/written_arms.py:55–60`.

   **Verified.** Using the registered tokenizer and independently reconstructed prompts, I obtained the following means.

   | Questions | Without list | With list |
   |---|---:|---:|
   | All 708 usual questions per line | 69.36 | 756.03 |
   | Ordinary trio questions alone | 72.99 | 759.66 |
   | Six-kind test, including auxiliary questions | 76.70 | 763.36 |
   | Other system prompts | 74.23 | 760.90 |
   | Extended list | 67.27 | 866.68 |

   The 263 thousand and 328 thousand figures reproduce as 262,723 and 327,769.58. The latter is the sum of separately tokenized conversations and lists. Applying the actual common-prefix calculation to every batch gives 281,377.25 unpadded tokens on average, including answer termination tokens. The shared prefix also contains system instructions and other common text.

   **Correction:** “Across the usual test questions, prompts averaged 756 tokens with the list and 69 without it. Adapter training used 263 thousand tokens. Reader training comprised 130 thousand conversation tokens and 198 thousand list tokens when each list was counted once. Sharing the common prefix reduced the unpadded count to about 281 thousand.”

   Also, `results/E38/remarks.md:66` reports 17 minutes. The twelve `train_s` records average 977.14 seconds, or 16.3 minutes. The total including the no-list evaluation averages 17.1 minutes.

7. **Minor — The decision rule and scope of independent evaluation are overstated.**

   **File:** `paper.tex:68`, final three sentences. Also `slad/page_written.py:127` and `results/E38/README.md:213`, “`written.json`: all numbers of this page … `second.json`: the same”.

   **Verified.** The price rule requires the upper endpoint of a 95% difference interval to be below zero. The leakage rule applies separately to mean no-list recall in C and D. The second program reports 42 measures per line, compared with 141 in the first. Its 536 comparisons do not cover every descriptive measure, hand-entered percentage, cost or gradient measurement. In particular, `second/written.py:149–152` returns net scores for the kinds, without the corresponding fooled rates.

   **Correction:** “A price is reported when the 95% interval for either auxiliary difference lies below zero. Mean no-list recall above 2% in either C or D prevents a directional conclusion. Two independently written programs agree on the six registered comparisons and the principal supporting measures.”

   Revise the generated file description to distinguish the complete evaluation from the independently checked subset.

8. **Minor — The SmolLM2 paragraph needs to identify the practice arm and qualify the general-knowledge result.**

   **File:** `paper.tex:116`, “With practice in one ninth of the examples these were 99.7%, 83.7% and 63.5% … So practice repaired more than half of the first two losses and less than half of the third.”

   **Verified.** These are E37's **read** arm, whose practice concerns unstored facts and lacks E38's look-alike training. The conflict arm obtained 99.7%, 83.8% and 62.7%. For read, the general-knowledge gain was +6.5 points with a registered 98.75% interval of [−1.1, +14.1]. E37 established that less than half was recovered, while a positive gain remained unsettled.

   **Correction:** “In E37's read arm, which practised answering from news about unstored facts, the corresponding scores were 99.7%, 83.7% and 63.5%. More than half of the correction and reading losses was recovered. For general knowledge, even a positive gain remained uncertain.”

9. **Minor — Two small statements are more exact than the underlying evidence.**

   **Files:** `paper.tex:63,104`.

   **Verified.** The plan example omits a word. `slad/kinds.py:48–49` uses “The plan was that my dentist would **now** be X.” Also, the last published loss measurement covers steps 244–270, leaving the final 18 steps unreported. The weakest and strongest readers have last recorded D− losses of 0.0003 and 0.0008 respectively.

   **Change:** Restore “now” in the quotation. Replace “their losses at the end of training do not tell them apart” with “their last recorded training losses gave no clear warning of this difference.”

### Checked and right

**Independent reconstruction of the six registered comparisons.** Percentages in the first two numeric columns, percentage points thereafter. SD is the sample standard deviation of the twelve paired differences.

| Comparison | Reader | Comparator | Difference | SD | 99.17% t-interval | Bootstrap interval | Sign-flip p |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1. Trios | 82.1 | 84.2 | −2.1 | 21.52 | [−22.0, +17.8] | [−19.3, +11.6] | .77930 |
| 2. Six kinds | 32.6 | 24.0 | +8.5 | 14.50 | [−4.9, +21.9] | [−1.7, +19.2] | .07129 |
| 3. Other prompts | 81.3 | 74.3 | +7.0 | 19.96 | [−11.5, +25.5] | [−8.4, +20.7] | .25000 |
| 4. Added facts | 78.8 | 52.8 | +26.0 | 24.29 | [+3.5, +48.5] | [+6.1, +40.6] | .00830 |
| 5. Trios vs untrained | 82.1 | 12.5 | +69.6 | 17.91 | [+53.0, +86.2] | [+55.7, +81.1] | .00049 |
| 6. Six kinds vs untrained | 32.6 | 35.5 | −2.9 | 11.09 | [−13.2, +7.3] | [−10.6, +5.4] | .37793 |

The critical value is 3.208122333168. I computed the exact empirical percentile bootstrap distribution by convolution of the twelve line differences and enumerated all 4,096 paired sign assignments. **Neither changes any registered verdict.** Question 4 is close to the sign-flip threshold, with 34/4,096 = 0.00830078 against 0.00833333.

The paired t-interval is defensible as an approximate interval on independent line differences. The near-boundary individual shares and twelve observations make exact coverage uncertain. The bootstrap and sign-flip calculations support the registered conclusions under their respective assumptions. The pairing is meaningful because the facts, assignments, questions and line seeds are matched, although the observed correlations between sides are negative in comparisons 1–5.

- **Message shares.** Independently counted update, helper and Mark's-news accuracy as 100.0/34.4/20.1 for the untrained list, 100.0/85.1/95.3 for the reader and 99.8/87.2/96.0 for guard.
- **Evaluation files.** All 1,692 reader measures in `written.json` and all 504 line measures in `second.json` reproduced. The four main rows, auxiliary differences, twelve-line table, 120 plotted dots, ten plotted means and rendered Table 1 agree.
- **Training and leakage.** All twelve lines have 1,728 plain examples, 288 changes, 144 other-fact messages and 144 look-alikes. Each has 288 distinct 72-fact lists, eight prompts in every eight-step block and the same ordered D examples as guard after renaming. No tested old or new value or neutral name appeared in that line's reader training. The earlier lead's correction of the practice split is right.
- **Questions.** All 48 registered E38 prompt-text and token hashes reproduced. E12 and E17 question hashes, E02/E11/E16 test-file hashes, adapter identities and answer checksums matched. No unintended test-name placement was found.
- **Hand-entered results.** The 97.6, 56.5, 35.7, 64.9, 3.3, 86.5, 32.8, 64.2 and 61.0 percentages reproduce under the registered judge. The 21.5 and 12.5 SDs, 45.8 and 97.9 extremes, and 3.3 and 31.4 point declines also reproduce.
- **Bridge and audit.** The bridge gives 484/576 = 84.0% against 485/576 = 84.2%, with 1,712/1,728 = 99.1% identical answers. All 100 audit labels match the archived answers and key.
- **E37.** All quoted percentages reproduce from the E04 and E37 answer archives. Both technical trials also reproduce 96/96 correct plain C answers across their two lines.
- **External-source limits.** The related-work percentages agree with `LITERATURE.md:232–239`. I did not independently verify the external papers or the claim about the MLX development version dated 23 December. No external sources were contacted.

**Overall registered conclusion: NO BETTER PLACE SHOWN.** The principal qualification is the sensitivity of the comparison with the untrained model on the six other kinds of news.
