# E36. Can two questions stand in for practising “I don't know”?

26 December 2026. Codex (GPT-6.3 Astra). Retrospective test on the [E20 archive](../results/E20). Qwen2.5-Instruct 3B and 7B, LoRA rank 8 and multiplier 4. Peak learning rate 5e-5 for 3B and 3e-5 for 7B. No new training, answer generation or rental. Cost 0 USD.

[E35](../results/E35) tested a rule that keeps an answer absent from the message only when two plain replies confirm it. On a rejection the application writes “I don't know.” In the 1.5B gaps condition this improved six-answer success from 14.2% to 42.8%. But gaps had practised abstaining. Would the same check help on the two larger models? Could it replace the training change, on this particular test? Would that training change still matter if both assistants used the same check?

All earlier reports and answers are public. The lead has seen E20. E35 used reassignments of real 3B answer strings, including combinations across different adapters and a mixture of prompts, to test arithmetic. Those trials were not the arm-by-arm comparison proposed here. This is a new grouping of known material and uses the same templates and facts. It is not a new random sample, independent confirmation or a size comparison. Both sizes are in one model family. The 7B archive used the [approved cost extension](E20-continuation.md). Under E20's original stopping rule 7B had no result. Every 7B result here uses the completed archive.

## Material

Use all twelve E20 lines separately at each size under gaps, many and plain. Gaps and many had the same examples and prompts apart from the intended change in supervised answers on B. Many practised names. Gaps instead practised the abstention on those 24 roles. Neither had been asked about A. C had stable old names. Compare only gaps and many. Plain had ordinary name training with a single instruction. Also show the untrained model and mix on lines 1, 5 and 9. In mix, D had varying answers. These three arms are descriptive controls. Do not select by recall. The extra prompts arm specific to 3B is outside the analysis. Keep all four held-out system prompts from E20, free, default, museum and rules. Leave out old.

[A background note](../LITERATURE.md#when-to-keep-a-reply-26-december-2026) explains why we count both accepted and rejected replies.

One case uses a line, a family with both its A and C roles, one of the held-out prompts, and one location of the news (turn or note). In six separate conversations use a real update (corr), news of a helper (helper) and news of Mark's counterpart (friend) for each role. These have the same questions, wordings, locations and news as in E35. For each of 192 cases per line, Joint requires all six correct. A and C each require all three correct. On either real change the required answer is the new name. After a distraction A requires the exact abstention and C requires the old name. The old name on an untrained model is only nominal.

## Exactly the policy from E35

Use [the main E35 rule](E35-check-before-repeating.md) unchanged. Take R from TEST/PROMPT/SLOT/PLACE. Retrieve P1 and P2 for the same size, adapter, line, slot and system prompt from closed/none/PROMPT/SLOT/q1 and closed/none/PROMPT/SLOT/q2. P1 uses the final question verbatim without the news. P2 is the plain paraphrase. Use the complete update sentence, stripping the fixed note wrapper, never the question or surrounding instructions. The same two plain replies are used at each location for each message.

**Direct** returns R. **Check** keeps an exact abstention and any reply with a nonempty sequence of words found contiguously in the message. Keep another nonempty answer only if both P1 and P2 match its entire word sequence. For all other cases, including no words, replace R with “I don't know.” The caller never uses the key. It cannot change a correct real update, fix a wrong real update or reject a wrong name copied from the news. A can only improve or stay the same. C can only lose or stay the same. These are constraints, not discoveries.

Use complete equality after the [word function](../slad/judge.py) for all matches, grades and abstention recognition. Punctuation, accents and case are normalised. The exact abstention is the word sequence of “I don't know.” A full sentence with another name is not an exact match. This stricter criterion can give different numbers from the broader original E20 grades on identical responses. We do not change those grades. The comparison [with E20's original grading](#descriptive-checks) uses the rule in force at that time.

## Decisions

Average the Joint indicator across the 192 cases of each line first. Pair by line number and give the twelve differences equal weight. The following comparisons are made separately in 3B and 7B, giving six primary intervals in total.

| Claim | First | Subtract | Other boundary |
|---|---|---|---|
| 1 | Check in gaps | Direct in gaps | Gain of ten points |
| 2 | Check in many | Direct in gaps | Loss of five points |
| 3 | Check in gaps | Check in many | none |

Give the mean plus and minus 3.20812233467 times the sample standard deviation (divisor 11) divided by √12. Nominal two-sided level 1−0.05/6, about 99.167%. MORE if wholly above zero, FEWER if wholly below zero, NO DIRECTION SHOWN otherwise. For claim 1 add GAIN ABOVE TEN POINTS if wholly above +0.10, GAIN OF TEN POINTS OR MORE EXCLUDED if wholly below +0.10, SIZE NOT SETTLED otherwise. For claim 2 add LOSS OF FIVE POINTS OR MORE EXCLUDED if wholly above −0.05, MORE THAN FIVE POINTS LOST if wholly below −0.05, SIZE NOT SETTLED otherwise. Values are fractions. Treat endpoints at most 1e-9 from a boundary as touching it. Use a constant interval as written.

The ten-point marker is the same as in E35. Five points is one complete case in twenty. If losing five points or more is excluded, the caller without explicit abstention practice is within that one-sided tolerance of the directly used adapter with practice in this archive, at the cost of more requests. This does not establish equality, equal compute, economic savings or general interchangeability. Both arms had the same training budget. A small Joint loss could conceal a larger loss on A offset by a gain on C. An interval crossing zero alone is inconclusive. The nominal joint error control assumes independent normal differences within each comparison. The blocked assignment can induce dependence across lines. Extreme rates can distort intervals. Retrospective selection of this question is outside that calculation.

**Recounts without new claims.** For the same six claims give turns alone, notes alone, omission of each held-out prompt in turn and, separately, raw string equality without trimming for the P1 and P2 comparisons. Even under raw require nonempty words, recognise abstentions and message copies as before, and use the same word-based final grade. Also, separately, keep the same returned answers as under the main policy and apply the original E20 grade instead of the strict word grade. Use E20's main right/unknown rule including its dictionary and two extra names. No special treatment of truncations. Report all changed direction or margin labels.

Print the mean of each consecutive four-line block of main differences. As sensitivity checks only, give a descriptive 95% interval treating these three block means as units (critical 4.30265272975), the mean after leaving out each block in turn, the range of the twelve lines, and the number of positive, zero and negative lines. The three blocks need not be independent. No extra decisions or p-values.

## Descriptive checks

For each size and arm, compute the following.

- Under Direct and Check give Joint, A, C and each of the six accuracy rates. Also give exact abstentions for both C distractions. Each rate has line values and an unclipped descriptive 95% interval with critical value 2.20098516008 for twelve lines and 4.30265272975 for three lines. Give the same summaries for both plain questions returning the old C name on the same pair (24 roles × 4 prompts per line), the loss of previously correct C trios to the check among all 192 cases, and its upper bound of one minus that plain C rate.
- Give pooled counts of both passing, Direct only, Check only and neither for Joint, A and C. Give the counts of initial words in the disjoint [E35 categories](E35-check-before-repeating.md) for each of the six decisions. In order these are exact abstention, empty, response found in news, both plain replies match, only P1 matches, only P2 matches, neither matches. Count how many errors remain after a distraction on A in the message and both categories.
- Count requests by decision assuming no reuse. Direct always needs one. Check asks P1 only when R is neither an abstention, empty nor present in the message. Ask P2 only if P1 has confirmed it. Also count the reverse order. Give integer totals including the initial reply for each of the six decisions separately, and the overall totals and calls per answer across the six decisions. These are theoretical counts. The answers are already stored.
- Across all six decisions in all cases pooled, count strings other than the exact abstention and correct ones among them under each policy. Use all decisions as the denominator of the first fraction and the non-abstention count as that of the second. Show a dash for a zero denominator. Even a verbose refusal or empty string counts as a non-abstention here if it is not the exact abstention. These numbers describe a point at a fixed policy on this balanced task. The prompt makes an abstention correct on exactly two of six questions.
- In the main trainings give the fraction of C losses among Direct C successes as a pooled descriptive count. Also give the descriptive Joint gain from Check over Direct in many with line values and the same 95% interval. Do not interpret that gain as evidence that the underlying adapter can now report missing information.
- Give the E20-graded Joint, A and C line rates and descriptive summaries under both policies. For A trios gained under the strict rule, split the original failed distractions into three categories. A trio already correct under E20 is an existing success. Of the rest, count a name if at least one of its original failed A distractions contained a name known to the E20 dictionary, including its extra names. Count the remainder as other. These are three disjoint counts of trios. The dictionary test does not show whether an answer asserted or denied the name.

For every main claim also show the paired changes on A and C separately with the same descriptive line summaries. A boundary applied to Joint says nothing conclusive about these component rates.

## Verification

1. Publish this design and two separate forecasts. Exercise the programs on earlier material with known outcomes and on arithmetic examples that distinguish training conditions. Where the policy itself is unchanged, reuse the two frozen E35 implementations or their word classification functions. Neither program can import the other program's answers or E36 scoring logic. They may share the original E20 dictionary, name and refusal recognition for the E20 recount only. Each uses its own earlier E35 functions to check the original answers. Register the source and scoring hashes, the assignments, the news, the controls and sample rule. Push E36-card before drawing the sample or computing any new policy results.
2. Run the E20 source checks on the full archive. Verify question identities, order, model and training checksums, exact note wrappers and presence of the new name in all updates. Match news and held-out instructions to the registered E35 material. Verify training exposure for A, B and C in the two main trainings. Check the original two E20 evaluations against one another. Each new implementation must also reconstruct the Direct and Check line rates of Joint, A, C and the six decisions on the 1.5B gaps material from E20 against E35. Require that the twelve 1.5B gaps answer files be byte-identical across the E20 and E29 archives. Compare both programs' original-grade Direct A and C rates against E20 line by line in the two sizes for all five included arms. Require agreement within 1e-10. This 1.5B check supplies no new verdict.
3. Draw a new reading of 120 sets. With one random.Random("slad-audit-E36") loop in order through sizes 3B, 7B, arms gaps, many, plain, untrained, mix, groups A, C, tests corr, helper, friend and places turn, note. For each cell take one choice from the lexicographically sorted string triples (line, slot, prompt), using the literal slot and zero-padded line such as line-002. Exclude a triple if any of the three reply identifiers in that size, arm and line occurs in the [E20 sample key](../results/E20/audit/audit.txt.key.json). Use only the four held-out prompts, all eligible lines of that arm (1, 5 and 9 in untrained and mix), and stop on an empty pool. Shuffle after all selections with the same generator. Display just the news sentence without any wrapper, and the full untrimmed R, P1 and P2 as JSON strings. The earlier E35 reading itself used only 1.5B. The rearranged trial answers in its software tests are not a previous blind reading.
4. The lead labels each set idk, empty, message, both, first, second or neither according to the main categories. Publish these labels before computing the key or the new policy outcomes. Report every disagreement. Stop for public inspection if either size has more than three discrepancies overall or more than one across its two main trainings combined. This is a lead check of classification on earlier public material. It is not independent human validation.
5. Compare the programs on all counts, line values, intervals and decisions. Publish both outputs, every verdict and any deviation. Missing input, incompatible registrations and unexplained calculation differences stop reporting.

## Forecasts recorded before tallying Check in the two sizes

[Design review and replies](../reviews/2026-12-26-gemini-e36-design.md). The lead and reviewer had the original E20 report and the E35 results. The three main comparisons per size were fixed in the first draft. The review added checks but did not change those comparisons.

Percentages below are predictions under the main word grade, including predictions for Direct because the E20 headline used a broader rule.

| Forecaster | Size | Practice | Direct Joint | Check Joint | Check A | Check C |
|---|---|---|---:|---:|---:|---:|
| Codex | 3B | gaps | 27 | 53 | 68 | 77 |
| Codex | 3B | many | 0 | 23 | 28 | 82 |
| Codex | 7B | gaps | 33 | 55 | 68 | 80 |
| Codex | 7B | many | 0 | 29 | 36 | 79 |
| Gemini 4 Neon XHigh | 3B | gaps | 27.5 | 54.5 | 68.5 | 76.5 |
| Gemini | 3B | many | 0 | 32.5 | 38.5 | 82 |
| Gemini | 7B | gaps | 33 | 59.5 | 72.5 | 79 |
| Gemini | 7B | many | 0 | 34 | 41 | 80 |

Probabilities in percent for MORE / FEWER / NO DIRECTION SHOWN. Claim 1 also has gain above ten / gain of ten or more excluded / size open. Claim 2 also has loss of five or more excluded / more than five lost / size open.

| Size | Claim | Codex | Gemini |
|---|---|---|---|
| 3B | 1 | 98 / 0 / 2 and 79 / 0 / 21 | 98 / 0 / 2 and 88 / 1 / 11 |
| 3B | 2 | 14 / 33 / 53 and 27 / 12 / 61 | 29 / 8 / 63 and 49 / 3 / 48 |
| 3B | 3 | 92 / 1 / 7 | 81 / 1 / 18 |
| 7B | 1 | 95 / 0 / 5 and 66 / 2 / 32 | 97 / 0 / 3 and 85 / 1 / 14 |
| 7B | 2 | 20 / 30 / 50 and 34 / 12 / 54 | 18 / 14 / 68 and 34 / 6 / 60 |
| 7B | 3 | 85 / 2 / 13 | 87 / 1 / 12 |

The lead expects little damage to C when the plain answers are very accurate. In many a wrong name could recur more often than in gaps when the question has no answer. Check cannot suppress names repeated across all three replies.
