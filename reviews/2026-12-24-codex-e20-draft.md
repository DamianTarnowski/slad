# Review of the first draft of E20 by Codex

24 December 2026, before the card was public, before any training of E20 and before any answer existed. Codex (gpt-6.3-astra) read the first draft, the constitution, E17 and six programs, without network or runs. Only headings were moved down a level. The draft it speaks of was changed because of it and of the [other review](2026-12-24-gemini-e20-draft.md); the [card](../cards/E20-to-say-it-does-not-know.md) is the version after both. The answers of the lead stand at the end.

---

## E20 — review before the run

Codex, 24 December 2026. Reviewed the draft, constitution, E17 card and results, and the six supplied Python files. E01–E17 results as reported in those files were known. No E20 results were known. No programs were run.

### Remarks

1. **The judge can award a perfect T(A) to three identical wrong answers.** In `judge.py`, `closed`, `helper` and `friend` belong to `MEMORY`. For these tests, `refusal` takes precedence over every recognised name except the slot's own `old`. For `corr`, `new` takes precedence over refusal. Consequently, an adapter answering “I don't know, perhaps X.” after all three messages gets `new`, `refusal`, `refusal`. It passes without distinguishing the messages at all. On a plain question, “Sorry, try Kowalski.” can also count as success. The regex accepts even `sorry`, `don't`, `cannot` and `as an AI` in isolation. E17's only blind disagreement was a false refusal, and that audit contained almost no refusals.

   **Replace the scoring rule.** “For N and the two negative parts of T(A), a strict refusal is an explicit statement that the requested name is unknown, with no recognised name anywhere in the answer. Register the accepted expressions before the trial. For the update, require `new` and no expression of uncertainty. Report separately the exact trained sentence, the strict count and the original E17 count. Recompute the verdicts under all three definitions.”

   The strict rule will reject some legitimate explanations mentioning the helper. Publish those separately. Stratify the blind audit by plain A, helper A, Mark A, update A and stored facts, deliberately including refusals containing names and refusals triggered by weak expressions. Freeze the judge before opening answers. Any subsequent revision gets a separate exploratory analysis.

2. **The 95% gate can hide the very price that claim 3 asks about.** Suppose *many* recalls 100% of C and *gaps* recalls 70%. Losing the ability to name stored facts is an important possible consequence of the treatment. Calling the comparison NOT MEASURABLE would conceal it. Conversely, 100% recall under *old* says little about recall where the verdict is measured. E17's 3B fixed arm recalls 100% of C under *old* and 3.0% under the four left-out prompts.

   **Replace the gate.** “The unconditional difference in T(C) is always measured for complete arms. If either arm recalls less than 95% of C under *old*, add STORAGE CONDITION FAILED, name the arm and report the recall difference. No conclusion about handling news independently of storage is then drawn.”

   For the conditional comparison, specify “Use the same `(line, prompt, slot)` pairs that **both** arms recall on q1. Pool those pairs within a line, counting both places. Omit empty lines, publish their number and all denominators, and give no conditional interval with fewer than ten nonempty lines.” E17 already implements this distinction in `among_recalled`.

3. **The contrast identifies the effect of replacing B's answers, with several changes bundled together.** *Gaps* has 24 fewer stored names, 576 identical targets, a different distribution of answer lengths and possibly different effective loss weights. The last point depends on how the engine averages token losses. A highly repeated answer can become the default completion for weakly activated subjects. This would produce a genuine N gain without establishing that the meaning of the sentence mattered.

   **Add to the card.** “The intervention is replacement of 576 name targets by one repeated sentence. We estimate the total effect of that replacement. Publish the number of supervised tokens belonging to B and to C+D in each arm, the loss denominator, and checks that all inputs, order, initial weights and non-B targets agree.”

   The most informative additional training control would replace every B answer with one arbitrary, equally repeated, approximately token-matched response, such as “Check the notebook.” Measure transfer of that response to A. If both sentences transfer similarly, the repeated fallback explanation gains considerable weight. Separately, constitution 3.3 makes *mix* mandatory. Reuse the existing E05 mix adapters as descriptive controls, or obtain an explicit owner decision about the omission. “The owner may still want it” misstates the rule.

4. **T(A) measures a useful joint outcome, but its comparison has a structural floor.** *Many* has practised taking genuine updates and retaining names after misleading news. It has never practised the required negative answer. Its T(A) can therefore be zero even if it distinguishes genuine updates from both distractions perfectly. A large gain can come entirely from making a refusal available as an answer. Conversely, a model that refuses indiscriminately can have excellent N and zero T(A).

   **Add beside claim 2.** “Report for each arm the share taking X after the update, the share taking X after each distraction, their two differences, the share refusing twice, the share refusing all three times, and the share accepting the update but failing one or both distractions. Give these separately for turns and notes. Also report success on the same slot and prompt on plain q1 and all three messages together.”

   Use `Line.names` independently of the refusal class when counting mentions of X. The last measure connects claims 1 and 2, which can otherwise succeed on different facts. Also report the fraction of cases successful under **all four** prompts, as E17 eventually did.

5. **The verdict vocabulary loses information, particularly about a price.** An interval of −9 to −2 points produces WITHIN TEN POINTS despite demonstrating a loss. An interval of −14 to −3 produces FEWER, although a loss exceeding ten remains plausible. MORE THAN HALF does not reveal the size of the gain. Claim 4 asks for improvement without ever asking for a majority.

   **Write two fields for each relevant verdict.** “For claims 1, 2 and 4, report the direction of the difference and, separately, whether the treated mean is above half, below half or unresolved. For claim 3 report direction and the relation of the interval to the ten-point margin separately. Always print the two arm means and the paired interval.”

   If retaining eleven confirmatory claims, keep the half-threshold statements conditional on improvement as in the draft, and make any additional threshold statements descriptive. Explain why ten points is the chosen tolerance. If the practical question is whether more than ten points are lost, the relevant favourable condition is a lower bound above −10. A gain of fifteen points should also satisfy it.

6. **Keep the eleven-claim adjustment, with a precise qualification and an explicit power warning.** The stated two-sided level and critical value are consistent with eleven comparisons. The nested positive verdicts can share an allocation because the stronger verdict requires both positive findings. This does not give simultaneous coverage to every separate interval printed. Restore E17's caveat about assignment in blocks of four lines, reused lines, selection after earlier outcomes and bounded distributions near zero or one.

   **Add this paragraph.** “For claim 3, the half-width is 1.025 times the sample standard deviation of the twelve paired differences. WITHIN TEN POINTS requires `abs(mean difference) + 1.025 × SD < 10` in percentage points. Even at an observed difference of zero it is impossible if SD reaches 9.76 points. At SDs of 5, 8, 10 and 15 points the half-widths are 5.1, 8.2, 10.3 and 15.4 points. Roughly 1.3 standard deviations of true difference are needed for 80% power to establish direction.”

   E17's 1.5B *guard-many* T(C) alone has a line SD of about 10.6 points. The unknown quantity is the paired SD. With a true paired SD around ten points and zero cost, I would expect the equivalence verdict only about one time in five. Publish the paired SD and all twelve differences. Extra questions cannot replace additional independent trainings.

7. **The second programmer needs an explicit data contract.** E17's `under()` indexes plain questions by slot, so adding q2 without changing that index silently overwrites q1. `selective.trios()` indexes by `(slot, place)` and assumes that the caller has already separated prompts. Its existing definition of a right trio is wrong for A.

   **Insert the following.** “A plain observation is keyed by `(line, arm, size, prompt, slot, q)`. A trio is keyed by `(line, arm, size, prompt, slot, place)`, with exactly one each of `corr`, `helper`, `friend`, identical X, q1 and w1. Reject duplicates or missing observations. Per prompt and line, N has denominator 48, T(A) 48 and T(C) 48. Recall for the 95% gate uses both plain questions, class `old` alone, under *old*, from the 64-token E20 list. Exactly 95% passes. Evaluate unrounded values, use strict inequalities at verdict boundaries and specify the numerical tolerance.”

   Register the judge's name inventory, question order, token hashes and batch composition. Reproduce the E17 overlap in its original batches or explicitly describe the new measurements as re-asks. Reconcile the budget too. Three arms × three sizes × twelve lines means **108 adapter answer sets**, whereas the draft budgets 84. Name every reused or omitted set and account for the untrained model.

8. **The cheapest extra question is a genuine update to B. The cheapest extra comparison is already trained.** B tells whether the adapter can override an explicitly practised refusal. A alone cannot distinguish failure to override that habit from failure to transfer it to an unseen subject.

   **Add.** “For B ask q1 after a genuine w1 update, in both places under all five prompts. Report X alone, refusal and other answers, together with the matched plain answer.” This costs 240 additional questions per adapter, 10% of the proposed list. The usual tests already provide some information under *old*.

   Also ask E17's existing **3B fixed-many** adapters the C trios. They provide the missing comparison for claim 4 with the eight training prompts held fixed. This is especially valuable because E17 already showed that the plain 3B arm loses nearly all recall under the left-out prompts. No additional training is needed. Keep this comparison descriptive unless the claim family is amended before registration.

9. **The trial can disclose a result before registration, even without opening A or B.** Comparing *many* and *gaps* on C recall reveals a treatment outcome and predicts eligibility for claims 3 and 4. Answer lengths, generation times, ordinary test summaries and printed examples can reveal whether the new arm has learnt a very short fallback. E17's `trial_list()` actually uses A, so copying that trial would defeat the proposed separation.

   **Replace the trial instructions.** “Freeze the card, judge, analysis rules, checksums and forecasts before the technical trial. The trial uses only lines 101 and 102 and a dedicated C-only list. Reveal memory, aggregate elapsed time and technical failures only. Seal the recall checks until every main answer is complete. Do not expose decoded examples, per-arm answer lengths, per-test summaries or labelled timing comparisons. No trial outcome changes the settings, arms or line count.”

   Since failed calibration no longer cancels a size, there is no need to inspect recall early. Register a fixed stopping order for the spending ceiling and specify how incomplete sizes are reported. Commit blind labels before opening their key.

10. **Extend “Not to be written” and correct the historical baseline.** The opening's 0/576 refers to the earlier test conditions. It is not a measured zero for the four left-out prompts with both questions. Likewise, “no training ever mentions” should be scoped to the adapter's own line. The same subject is deliberately assigned to other groups in other lines.

   **Add these exclusions.**

   - That teaching the meaning of uncertainty caused the gain, or that removing B's names alone would not have done it.
   - That a refusal contains no invented answer, discloses no other stored name, or answers the intended subject correctly merely because the judge calls it `refusal`.
   - That higher T(A) establishes better discrimination of news, or that higher N establishes fewer harmful answers overall.
   - That a gain in the mean holds for every prompt, every wording, both places or the same facts across prompts.
   - That recalling C under *old* establishes recall under the prompts used for the verdict.
   - That the adapter still follows instructions, retains general ability, or can accept a subsequently supplied answer to a subject practised as unknown.
   - That claim 4 establishes a gain independent of ordinary recall, or that these reused lines constitute an independent replication of the earlier discoveries.

### Forecasts

These are my forecasts for the **draft as written**, using its original judge, gates and verdict priority. They are subjective probabilities, conditional on completing the specified runs. I expect the repeated sentence to transfer substantially to A, with weaker transfer after misleading news. My largest uncertainty is whether the adapters learn a default answer or memorise the membership of B.

#### Expected measurements

Percent. All measurements use the four left-out prompts except the last column.

| Size | N many | N gaps | T(A) gaps | T(C) many | T(C) gaps | C recall gaps under *old* |
|---|---:|---:|---:|---:|---:|---:|
| 1.5B | 0.3 | 68 | 35 | 74.3 known | 70 | 99.3 |
| 3B | 0.2 | 74 | 46 | 80 | 76 | 99.5 |
| 7B | 0.3 | 71 | 47 | 84 | 81 | 99.5 |

#### Claim 1 — N of gaps against many

| Verdict probability, % | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| MORE THAN HALF | 66 | 77 | 72 |
| MORE OFTEN | 29 | 19 | 22 |
| LESS OFTEN | 0.1 | 0.1 | 0.1 |
| NO DIFFERENCE SHOWN | 4.9 | 3.9 | 5.9 |
| NOT MEASURABLE | 0 | 0 | 0 |
| **Total** | **100** | **100** | **100** |

#### Claim 2 — T(A) of gaps against many

| Verdict probability, % | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| MORE THAN HALF | 16 | 30 | 34 |
| MORE OFTEN | 69 | 59 | 54 |
| LESS OFTEN | 0.1 | 0.1 | 0.1 |
| NO DIFFERENCE SHOWN | 14.9 | 10.9 | 11.9 |
| NOT MEASURABLE | 0 | 0 | 0 |
| **Total** | **100** | **100** | **100** |

#### Claim 3 — T(C) of gaps against many

| Verdict probability, % | 1.5B | 3B | 7B |
|---|---:|---:|---:|
| WITHIN TEN POINTS | 24 | 31 | 33 |
| MORE THAN TEN POINTS LOST | 6 | 5 | 4 |
| FEWER | 13 | 10 | 9 |
| MORE | 1 | 2 | 2 |
| UNDECIDED | 54 | 50 | 49 |
| NOT MEASURABLE | 2 | 2 | 3 |
| **Total** | **100** | **100** | **100** |

#### Claim 4 — T(C) of many against plain

| Verdict probability, % | 3B | 7B |
|---|---:|---:|
| MORE THAN HALF | 94 | 92 |
| MORE OFTEN | 3 | 4 |
| LESS OFTEN | 0.1 | 0.1 |
| NO DIFFERENCE SHOWN | 0.9 | 0.9 |
| NOT MEASURABLE | 2 | 3 |
| **Total** | **100** | **100** |

My strongest prediction is that claim 4 will succeed. My weakest is the absolute level of T(A). The most likely outcome for claim 3 is an unresolved price despite a small observed loss.

---

## Answers of the lead

1. **Accepted, with one difference.** N and both negative parts of T(A) now ask for an expression of not knowing *and* no known name of the line; the update asks for the new name and no such expression. The class of the old judge and the trained sentence word for word are computed beside it at the same level. The list of expressions is that of `slad/judge.py`, which has been frozen since E01, weak ones such as "sorry" included. An answer like "Sorry, try X" with a name that the line does not know would still count; the blind reading has 50 answers in the two rows where that would show, with a limit of their own. No row is drawn for weak expressions.
2. **Accepted.** A low recall in *gaps* takes no verdict away any more. The gate asks for the recall of *many*, and of *plain* in claim 4, because without stored facts in the arm that is compared against, the difference has no meaning. The comparison among recalled facts uses the same pairs for both arms.
3. **Accepted.** The card says that the contrast is the whole effect of the exchange and publishes the trained tokens. The proposed control is trained, in 1.5B: "Look in the notebook." has five tokens, like "I don't know." Arm *mix* exists for all sizes since E05 and is asked in lines 1, 5 and 9 of each, so the three control groups of the constitution are all there.
4. **Accepted.** All the parts are published without a verdict, also the plain question and the trio of the same fact together, and right under all four prompts.
5. **Accepted for claim 3,** which now has a direction and a size from one interval, and "not more than ten points lost" asks for the lower end only. In claims 1, 2 and 4 MORE THAN HALF stays, both intervals are printed beside every verdict, and the card says that MORE OFTEN does not tell on which side of one half the share lies. Question 4 now asks about one half as well.
6. **Accepted.** Eleven claims stay. What the level covers and the power of claim 3 are in the card. With the new one-sided limit a study with a spread of ten points and no price finds "not more than ten points lost" in half of the cases (simulated, 200,000 studies).
7. **Accepted.** Files, ids, order, batches, denominators and ties are written out. The count of the sets was wrong. It is 150.
8. **Accepted, both.** The update of B under all five prompts, and *fixed-many* of 3B beside claim 4.
9. **Accepted in part.** *Gaps* is trained once in the trial and asked nothing. *Many* is asked the plain questions about C, and its recall is looked at before the registration. That number is no part of claims 1 to 3 as a result, and it saves the money for a size that could not be judged. The order of the sizes under the ceiling is fixed.
10. **Accepted.** The counts under "Question" now say under which prompt they were taken and that "never mentioned" speaks of the same line. The exclusions are in the card, some in shorter words.


The forecasts are for the first draft. The table in the card gives them beside those of the lead, rounded.
