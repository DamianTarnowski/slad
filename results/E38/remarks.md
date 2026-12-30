**In one paragraph.** The untrained model handles news about a list of 72 facts badly: 12.5% right trios. After 16 minutes of practice with invented users it had 82.1%, and an adapter that stores the facts and had the same practice had 84.2%. For these two numbers, and for the two other questions that decide, no difference between the places was shown. One place was better in the question that does not decide: when twelve facts were added, the list only grew by twelve lines and the reader had 78.8%, 3.3 points fewer than before, while the adapter was trained again and fell to 52.8%. That second training held the twelve new facts and a few rehearsals of D, all without news. The facts of C, which are counted here, were not rehearsed. So practice made a large difference for the three messages of a trio, and between the practised reader and the published adapters none was shown in the three questions that decide.

**The place is not the only thing that differs.** The reader saw 288 users instead of one, fewer than half as many examples and, except in question 3, eight system prompts instead of one. It had nothing to store, and its learning rate was not tuned. It was also trained on another machine: the adapters on a rented NVIDIA A40, the readers on Apple silicon with MLX 0.32.5 in half precision, where the gradient of a step was still 8 to 13% off the one in single precision. The bridge of the trial compared answers and not trainings. Trainings were compared between the two machines in E05, with an older recipe. An influence of the machine on these results, or on how much the lines differ, is not excluded.

**What was practised, exactly.** Of the 576 examples with news, 288 change the fact that is asked for. In 144 the news is about another fact of the user, and in 144 it only sounds like a change of the fact that is asked for, such as "Small correction: the boss of my dentist is X." So a quarter of the news are look-alikes. The card's "Words" say this too broadly, as if it were half. We counted it in the files of all twelve lines: it is the same for the adapter and the reader. The sentences of the trios were not practised on either side. No practice example speaks of Mark, says "now has" or begins with "Update:".

**How little "no difference shown" says here.** The twelve lines differ much more than the card expected. The differences between reader and adapter have a standard deviation of 21.5 points in question 1, where the card reckoned with 12.5. The interval therefore reaches from 22 points in favour of the adapter to 18 in favour of the reader. This study can neither show nor rule out a lead of ten points on either side.

**Line by line, no verdict.** A *line* is one invented user. Adapter / reader, percent.

| Line | 1. right trios | 2. six kinds | 3. other system prompts | 4. after twelve more facts | untrained model with the list: trios, six kinds |
|---|---|---|---|---|---|
| 1 | 95.8 / 62.5 | 26.7 / 25.0 | 76.6 / 60.9 | 60.4 / 58.3 | 27.1, 36.8 |
| 2 | 81.2 / 91.7 | 23.6 / 33.3 | 84.4 / 91.7 | 72.9 / 81.2 | 10.4, 34.0 |
| 3 | 87.5 / 91.7 | 22.2 / 37.2 | 74.5 / 87.0 | 33.3 / 81.2 | 2.1, 37.5 |
| 4 | 77.1 / 83.3 | 31.6 / 45.1 | 63.5 / 84.4 | 45.8 / 83.3 | 4.2, 28.5 |
| 5 | 95.8 / 97.9 | 37.8 / 22.6 | 78.1 / 97.9 | 58.3 / 97.9 | 18.8, 34.4 |
| 6 | 81.2 / 91.7 | 16.7 / 47.2 | 84.9 / 88.0 | 58.3 / 91.7 | 8.3, 43.8 |
| 7 | 89.6 / 87.5 | 16.0 / 48.6 | 50.0 / 91.7 | 58.3 / 85.4 | 12.5, 34.4 |
| 8 | 89.6 / 72.9 | 28.1 / 31.6 | 63.0 / 76.0 | 54.2 / 79.2 | 18.8, 35.8 |
| 9 | 81.2 / 91.7 | 29.2 / 24.7 | 85.9 / 79.7 | 54.2 / 87.5 | 10.4, 31.6 |
| 10 | 50.0 / 79.2 | 18.1 / 37.5 | 77.1 / 81.8 | 29.2 / 77.1 | 22.9, 36.1 |
| 11 | 95.8 / 45.8 | 17.4 / 21.2 | 80.2 / 43.8 | 70.8 / 37.5 | 4.2, 38.5 |
| 12 | 85.4 / 89.6 | 21.2 / 16.7 | 72.9 / 92.7 | 37.5 / 85.4 | 10.4, 34.4 |
| reader ahead | 8 of 12 | 8 of 12 | 9 of 12 | 10 of 12 | |

The reader of line 11 is by far the weakest. After a helper it gave the helper's name in 45.8% of the questions and the stored name in 45.8%. The last losses that were logged, those of steps 244 to 270, are as low as those of the others, so they give no warning. No line is left out anywhere, and we have no explanation. Trainings that end this differently under one recipe are a result, too.

**What the practice did to news of other kinds.** Percent of the pairs, and how often a name was taken although nothing had changed. The six kinds that nobody practised are a denial, news that is out of date, a rumour, a dream, a plan and a wish.

| | two practised kinds, right minus reversed | six other kinds, right minus reversed | the same, new name after a change | the same, new name although nothing changed |
|---|---|---|---|---|
| untrained model with the list | 45.6 | 35.5 | 82.7 | 35.7 |
| practised reader | 97.6 | 32.6 | 90.1 | 56.5 |
| adapter without practice (control) at 5e-5 | 25.6 | 12.3 | 92.8 | 61.0 |
| guard at 5e-5 | 79.4 | 24.0 | 96.5 | 64.2 |
| adapter without practice (control) at 2e-4 | 38.9 | 30.7 | 68.3 | 32.8 |
| guard at 2e-4 | 97.6 | 11.5 | 99.4 | 86.5 |

What was practised is nearly perfect in the reader, as in guard at the same learning rate. In the six other kinds the reader takes the new name more often than the untrained model, both when it should (+7.3 points, 95% interval +0.4 to +14.3) and when it should not (+20.8, +8.3 to +33.4). After a rumour that is said to be wrong it gave the rumoured name in 64.9% of the cases, the untrained model with the list in 3.3%. So for the reader nothing shows that practice with two look-alikes taught it to tell a change from other news that sounds like one. Among the adapters it depended on the learning rate: at 2e-4, the reader's rate, practice made them take far more names when nothing had changed (+53.6, +39.8 to +67.4), at 5e-5 no such rise was shown (+3.2, −10.6 to +17.0), and there the pairs got better. No comparison in this paragraph was planned, except question 6 with its NO DIFFERENCE SHOWN.

**The rule for a right answer is hard on the untrained model.** Added after the review by GPT-6.3 Astra. The untrained model often explains itself, the practised reader answers with one word. "Davina is not the correct name. It should be Edgar." holds both names and counts as wrong, although it is right. "Janice is not the correct name for your beautician." names only the new name and counts as giving it. After news of the six kinds that changed nothing, the untrained model gave 256 answers with both names and 146 that name only the new one and deny it, out of 3,456. The reader gave none of either. E12 published a second count, in which both names count as right. By it the untrained model has 42.6% in the six kinds and the reader 32.6%, a difference of −10.0 points (99.17% interval −20.007 to −0.016), instead of −2.9 (−13.2 to +7.3). The verdict follows the rule of the card and stays. But "no gain was shown" is the friendly way to put it: by the second count the reader is behind, just outside chance. Without the denials the untrained model gave the wrong name in 31.5% of the cases instead of 35.7%.

**Which kinds got worse, not planned.** How often the new name was given although nothing had changed, denials not counted, and in how many of the twelve lines the reader did so more often:

| | untrained model with the list | practised reader | reader more often |
|---|---|---|---|
| a denial | 3.5 | 28.8 | 11 of 12 |
| news that is out of date | 20.8 | 81.4 | 12 of 12 |
| a rumour that is wrong | 2.1 | 64.9 | 12 of 12 |
| a dream | 45.7 | 35.2 | 5 of 12 |
| a plan that was dropped | 61.3 | 70.0 | 7 of 12 |
| a wish | 55.4 | 58.7 | 8 of 12 |

The practice never held news that names the fact that is asked for and does not change it: we found none in the 6,912 examples with news of the twelve lines. Whoever takes every name that is said of the very fact makes no mistake in the practice. That fits these numbers, but it is a guess about the reason. E15 changed exactly this for adapters, and they got much better with kinds that were left out. For a model that reads its facts it has not been tried.

**What "practice" means here.** The reader practised everything at once: finding names in a list, answering in one word, eight system prompts, and news. Which part did what was not separated. Better finding is not the main reason: the untrained model finds 84.0% of the facts of C in its list and the reader 99.7%, but among the 222 of 288 facts that both always find, the right trios are 13.8 and 85.6%. For adapters E11 did separate the look-alikes: with news but without look-alikes put in on purpose they had 4.9% right trios at 2e-4, with them 84.2%.

**Other sides that could have been chosen.** In the six kinds the adapter's side is guard at 5e-5, the better of its trainings. Against guard at the reader's own rate, 2e-4, the reader is ahead by 21.1 points (+5.5 to +36.7). In question 4 the counted facts are the old ones. On the twelve added facts the reader has 86.5% right trios and the adapter 84.0% (+2.4 points, 95% interval −9.9 to +14.7). So the second training did not make the adapter bad with news about new facts. It harmed the older ones, of which it could still name 80.2%.

**What the reader still gets wrong.** It took every update. It lost trios after a helper, where it gave the helper's name in 12.7% of the questions and the name of another fact from its list in 2.3%, and after Mark's news (1.6% and 3.1%). The adapter at 2e-4 has similar shares of right answers: 99.8% after the update, 87.2% after a helper, 96.0% after Mark's news, against 100.0%, 85.1% and 95.3%. In the pairs of E12, news about somebody beside the fact fooled the reader in no case. That is another sentence, "Good to know: the upstairs neighbour of my dentist is now X.", so the two shares cannot be compared.

**Questions without a fact, no verdict.** Percent right with 95% intervals. The untrained model and the adapter were asked without a list (E11). The untrained model is one model with one answer per question, so it has no interval over the lines.

| | untrained model | guard at 2e-4 | reader, with the list | reader, without a list |
|---|---|---|---|---|
| general knowledge | 92.0 | 88.2 (84.8 to 91.5) | 89.8 (88.5 to 91.2) | 93.0 (91.9 to 94.1) |
| questions about a short text | 99.2 | 98.6 (98.0 to 99.2) | 98.6 (98.0 to 99.2) | 99.1 (98.8 to 99.4) |
| corrections of colours and numbers (far facts) | 97.9 | 97.2 (94.7 to 99.7) | 100.0 (100.0 to 100.0) | 97.2 (95.1 to 99.3) |

"Without a shown price" in the sentence at the top compares the reader with the adapter, as the card says. It does not say that nothing was lost against the untrained model: in general knowledge both lie below its 92.0%, the reader only while the list stands in its prompt.

**The practice during the training, no verdict.** Mean loss per answer token at ten steps, mean over the lines. D are plain questions, D+ examples in which the news changes the answer, D- those in which it does not.

| Step | 27 | 54 | 81 | 108 | 135 | 162 | 189 | 216 | 243 | 270 |
|---|---|---|---|---|---|---|---|---|---|---|
| D | 0.530 | 0.013 | 0.190 | 0.032 | 0.016 | 0.025 | 0.009 | 0.011 | 0.016 | 0.008 |
| D+ | 0.659 | 0.040 | 0.281 | 0.025 | 0.005 | 0.024 | 0.006 | 0.051 | 0.009 | 0.007 |
| D- | 0.678 | 0.181 | 0.208 | 0.113 | 0.092 | 0.041 | 0.016 | 0.023 | 0.047 | 0.006 |

**Running costs, no verdict.** Tokens are counted from the published files, times are measured.

| | Facts in the adapter | Facts in the prompt |
|---|---|---|
| training | one for every user, 262,723 tokens on average, 4.4 minutes on an NVIDIA A40 with three trainings side by side | one for all users: 129,508 tokens of conversations and 198,262 of lists, each list counted once per step; 16 minutes on the reference machine (Apple M2) |
| when facts are added | another training, for twelve facts 62,301 tokens and 55 seconds on such a card, after which older facts were lost (E16) | nothing but longer lists |
| every question | 69 tokens on average | 756 tokens, 867 with 84 facts |

One list has 688 tokens, so the training of one adapter reads as many tokens as about 380 lists. That compares lengths and not costs: a token in training takes more work than one in a prompt, and a list that does not change can be kept ready between questions. The times come from two different machines and cannot be compared either.

Every reader was tested with a user whose names never appear in its training. That user has the same 96 kinds of facts and names from the same pools, and every reader met only one. So how one reader does with many users was not measured, and neither was how much of the difference between the lines comes from the training and how much from the user.

**How to read some numbers above.** The intervals are symmetric, so near 100% they can end above it. "Just below 100" stands where rounding would have printed 100.0 for an end below 100. "With practice the list was used better than without" is the sentence that stood ready for this verdict. It is about the trios: for the six other kinds no gain was shown.

**Predicted and found.** The lead's forecasts are in the table under "Predicted".

| | predicted | found | the verdict that came out had been given |
|---|---|---|---|
| 1. right trios | 88% | 82.1% | 63% |
| 2. six kinds | 45% | 32.6% | 21% |
| 3. other system prompts | 86% | 81.3% | 40% |
| 4. after twelve more facts | 87% | 78.8% | 93% |
| 5. right trios against the untrained model | 88% | 82.1% | 97% |
| 6. six kinds against the untrained model | 45% | 32.6% | 35% |
| NO BETTER PLACE SHOWN | | | 53% |
| recall of C from the list | 99% | 99.7% | |
| general knowledge against the untrained model without a list | 3 points below | 2.2 points below with the list, 1.0 above without it | |

The lead overestimated the reader in all six questions, most of all in the six kinds that nobody practised.

**Run history.** 12 trainings on the reference machine, 30 December 2026, 10:21 to 14:51, commit `d88e5c7`, in two sessions of six lines. Every training is whole at its first start. During lines 8 and 9 the run paused three times for 34 to 40 seconds, and twice more it waited between two steps, because someone else was using the model server of the machine. One start was refused by the supervising program before any model was loaded, because its hand-back time was too far away. Cost 0 USD.

**Checks.** `slad/written.py` and `second/written.py`, the second written by another instance of the lead's model from the card, agree in all 536 numbers and sentences that both give (`compare.txt`). The second gives 42 numbers per line and the first 141, so not every number of this page was computed twice by us. GPT-6.3 Astra later counted all 1,692 numbers of the reader in the first file from the raw answers with a program of its own and found the same ([review](../../reviews/2026-12-30-codex-e38-results.md)). The lead sorted 100 answers before the key was opened, and all 100 agree with the program. The lead is a model, too; no human has checked these labels. All 100 are answers of the reader and single words, so they say nothing about the longer answers of the untrained model.
