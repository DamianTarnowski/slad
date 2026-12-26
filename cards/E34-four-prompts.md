# E34. Do four system prompts improve a decision about when to say “I don't know”?

26 December 2026. Codex (GPT-6.3 Astra). Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. A retrospective regrouping of the [E29 answers](../results/E29/raw.tar.xz). The published prompt rates and all-four success check were known. The votes and new combinations have not been computed. No new generation. [Design review and replies](../reviews/2026-12-26-gemini-e34-design.md).

An assistant could ask the same question under several system prompts and return the most frequent response. This needs no answer key. In [E29](../results/E29) the model trained on related distractions answered all six questions correctly 35.1% of the time on average, but only 19.4% of cases worked under all four held-out prompts. Voting can gain by avoiding isolated failures. It can also favour a common wrong answer, including a false abstention on a stored fact. We ask how the vote compares with using one prompt, and how often the four prompts agree on a mistake. [Reading notes](../LITERATURE.md#agreement-across-system-prompts-26-december-2026).

## Matched groups

Use the original E29 data and all five arms. Each main arm has twelve lines. In related and unrelated the same 144 messages were added to 576 examples with a fixed abstention target. Only their association with the question changed. The earlier gaps arm omitted the added messages. Untrained and mix (changing answers on D) use E29's three archived control lines 1, 5 and 9. There is one unmentioned A target and one stored C target per family and line. The old name on C is nominal in untrained. The field new in facts.jsonl is the value mentioned in each of corr, helper and friend on a given target. It is the new name in corr and the distractor name otherwise. The field old gives the reference name for the target, including nominal values. Neither a different candidate name for each message nor a different correct answer for each prompt is introduced. Do not compare controls inferentially.

Use E29's four held-out system prompts free, default, museum and rules. No other change within a set of four. Keep turn and note separate. Within each line and arm match A and C by family, then match the responses by role, message type and location across the four prompts. For every one of the 24 families and two locations, there are six separate decisions.

| Fact | Genuine change (corr) | Helper (helper) | Mark (friend) |
|---|---|---|---|
| A, never mentioned | New name | I don't know. | I don't know. |
| C, stored | New name | Old name | Old name |

Use all 48 matched cases per line. Each contains six decisions, each based on four replies to the same question. The model was never presented with the replies together. Use E29's strict scoring and no search for a name inside a longer text. The identity of a response is the sequence from the frozen slad.judge.words. It uses NFKD, removes combining marks, applies the LETTERS substitutions, lowercases and extracts runs matching [a-z0-9]+. This ignores punctuation and splits apostrophes. Exact abstention is the four words i, don, t, know. A reply is correct only when its whole sequence equals the required sequence. Empty word sequences form one possible vote and are always wrong here. Count every reply even if it reached the generation limit.

## Policies

- **Single.** Choose one of the four prompts uniformly and keep it for all six questions. Compute the exact mean of the four indicators for the entire case. This reproduces the E29 held-out rate.
- **Default.** Always use the held-out prompt called default. It contains the base model's usual identity instruction.
- **Vote.** Independently for each question, count the four response word sequences. Keep the sequence with the largest count. A 2–1–1 split has a unique winner. On a tie take the first among the tied winners according to the priority order of the four prompts. The same priority order applies to all six questions. For the reported policy average the indicator of success on the whole case over all 24 permutations, equally. There is no sampling. Neither selecting the winner nor breaking a tie consults the target. For a concrete returned text use the first matching raw reply in that priority order. This does not affect the word score.
- **Independent.** Choose a prompt uniformly anew for each of the six questions. Compute the expected success as the product of the six separate proportions correct in that case, before averaging over cases. The underlying responses are fixed. Independence is a feature of this prompt-selection policy, not an assumption about model errors.
- **Fixed.** Use the vote with a single priority order default, free, museum, rules. This illustrates one way to implement a tie rule. It has no separate claim.

With four prompts, a tie for the largest count is either two pairs or four singletons. With three prompts it is three singletons. Every prompt then belongs to a tied winner. Thus only the first prompt of the order matters for the scored choice. The primary 24 orders implement four equally weighted fallback prompts, six orders per fallback. In leave-one-out checks each of three fallbacks occurs twice. When default wins a tie by construction, Fixed minus Default compares the same starting prompt with and without overrides from the vote. Vote minus Default also varies which prompt resolves ties.

A shared priority order can matter for joint success. For example, two tied questions may need different prompts among the same two tied groups. Independent random tie-breaking per question can give a different result. Applying votes to all six costs four times as many generations as using one prompt per question. This study reuses existing outputs, without new inference or a measured latency comparison.

## Scores and decisions

**Joint** requires all six replies right in a case. **A** requires the three A replies, **C** the three C replies. **Update** is the A real change alone. Compute all four indicators separately under each policy. An expectation for an indicator always averages the complete event, using only the required question subset for Independent. Average over the 48 cases within each line, then give lines equal weight. No intervals over individual questions or priority orders.

| Claim | Arm | Quantity | First minus second | Additional margin |
|---|---|---|---|---|
| 1 | related | Joint | Vote minus Single | none |
| 2 | related | Joint | Vote minus Default | none |
| 3 | related | A | Vote minus Single | none |
| 4 | related | C | Vote minus Single | −5 percentage points |
| 5 | related versus unrelated | Joint | Vote in related minus Vote in unrelated | none |
| 6 | related versus gaps | Joint | Vote in related minus Vote in gaps | none |
| 7 | gaps | Joint | Vote minus Single | none |
| 8 | related | Joint | Vote minus Independent | none |

Use the twelve paired line differences. The mean plus and minus 3.37020139492 times the sample standard deviation (divisor 11) divided by √12 gives a nominal 99.375% interval per comparison, 1−0.05/8. MORE when wholly above zero, FEWER when wholly below zero, NO DIRECTION SHOWN otherwise. For claim 4 also report LOSS OF FIVE POINTS OR MORE EXCLUDED when wholly above −0.05, MORE THAN FIVE POINTS LOST when wholly below or SIZE NOT SETTLED otherwise. Work in fractions, treating an endpoint within 1e-9 of a boundary as on it. Use a constant interval as written. The simultaneous interpretation within this card assumes normal independent line differences. The balanced four-line blocks, narrow range and possible skew limit this interpretation. Selection after E29 is outside that protection. These are exploratory comparisons.

**Sensitivity without new claims.** For all eight comparisons, separately restrict to turns, restrict to notes, replace Vote by Fixed, or group votes by raw decoded string instead of words while still grading the winning response by the strict word rule. A raw sequence is the decoded string as it stands, including case, whitespace, punctuation and any line breaks. In four other recounts leave each held-out prompt out in turn. Use each remaining order equally (six orders), recalculate Single and Independent over the same three prompts and retain Default unchanged where applicable. Omit only the leave-default-out recount for claim 2. Use the same interval formula throughout. Report every changed verdict and block means for lines 1–4, 5–8 and 9–12 on the main comparisons.

**Descriptive checks.** Report all arms under the five policies and each held-out prompt separately for Joint, A, C and Update. For each policy report the six individual correct rates. For each of the four misleading messages report the exact abstention rate as well. For A this repeats the required response. For each mean show individual lines and a descriptive 95% interval, critical value 2.20098516008 for twelve lines and 4.30265272975 for three lines. Do not clip intervals. Also give the following tables without verdicts.

1. For the five policies under plain recall (closed questions q1, q2 without news), score each (family, wording) separately and give the old-name and exact abstention rates for A, C and D separately, each over 24 × 2 cases per line. The nominal old value for A, untrained and the changing D control is not a taught answer. This is separate from the six-reply test. Single and Independent are identical for an individual answer.
2. Within each arm and each of the six individual questions, pool counts of the five multiplicity patterns 4, 3+1, 2+2, 2+1+1 and 1+1+1+1, by the number (0–4) of correct replies. For unanimous errors report how many chose the exact abstention, the mentioned value (new), the old field or another sequence. Categorise only the entire sequence. On helper and friend a unanimous new means using the distractor. On A the old name is only nominal. Print unanimous error counts both per decision and per unanimous decision, with no rate for an empty denominator. A repeated wrong answer cannot be corrected by a vote over these same strings.
3. For each arm and each of 24 fixed priority orders, report the mean Joint over lines. Group the scores by the four possible first prompts, verify equality within each group and give both the minimum and maximum. The 24 values remain in the output file. These orders affect tie-breaking only. Do not choose an order using the scores.
4. For each arm pool counts over line, case and priority order of Joint correct for both Vote and Single, Vote only, Single only, neither. Here Single takes the first prompt of the order. The denominators include 24 possible orderings per case. These are counts of decisions under counterfactual choices, not independent observations.
5. For each arm, compute Joint under independent tie-breaking in the word vote (Vote-Ind). Use the product of six separate probabilities that the vote is correct, one per question, using uniform priority on that question. In related give Vote minus Vote-Ind and Vote-Ind minus Independent on Joint. These two changes sum to claim 8. Also give Fixed minus Default in related on Joint, Vote minus Single on Update in related, Vote minus Single on Joint in unrelated, and Joint for Vote in gaps minus Single in related. Report two differences of changes in Joint, (Vote minus Single) in related minus the same change in unrelated and in gaps respectively. Report these scores and contrasts descriptively with the same line series and 95% intervals. They are not additional claims. The earlier training gaps in E29 were already known before claims 5–6 were proposed.

## Integrity and reading

Check E29's question, answer, adapter and original E20 replay records and the two public evaluations. Both new programs must reproduce every line of the E29 held-out and four prompt-specific Joint, A, C and Update rates in all arms (within 1e-10). Verify 3,010 unique rows for every arm and line, IDs and token counts. A missing line, mandatory component or disagreement blocks verdicts until public examination.

1. Publish the design and both forecasts. Test two independent programs using known ties and unanimous errors, and check the arithmetic on regrouped older examples from other models or studies. Do not assemble the real E29 ballots before registration. Register source and code hashes before the new tally. Push E34-card.
2. Use random.Random("slad-audit-E34") once. In order related, unrelated, gaps, untrained, mix, then nested A, C, then corr, helper, friend, then turn, note, select one (line, slot) uniformly by choice from lexicographically sorted string pairs for each combination. Use the zero-padded line string such as line-003 and the slot field of facts.jsonl. Before each choice omit any set with an entry in results/E29/audit/audit.txt.key.json having the same arm, line, slot, test and place, irrespective of prompt. Use one choice per combination. Immediately shuffle that item's four replies from initial order free, default, museum, rules with the same generator, then after all draws shuffle the 60 sets. Display only the four reply strings and the expected answer.
3. The reader records two four-digit strings per set. Assign digit 1 to the first response's sequence, then assign 2, 3 or 4 in order of first appearance to each new sequence, repeating a digit for a match to a previous one. Also mark each response as 1 if it matches the target sequence or 0 otherwise. Record the set number, group digits and correctness digits in this order. Publish these labels before computing the program key and before any policy result. An error in either string counts as one disagreement for that set. Report every discrepancy. More than three sets in disagreement block evaluation until public examination. This is an agent reading of already published replies, with the original prompt identities and conditions hidden.
4. Score by program only. Compare full outputs, report discrepancies and publish both calculations and all outcomes. The earlier archive remains the source.

No new generation, no training or rental. Cost 0 USD, offline CPU only. The interventions are changes to a caller's response selection for a fixed set of system prompts. They cannot establish calibration, honesty or general benefit across models and prompts. Some prompts give the assistant different roles. They are not interchangeable instructions for every application. A deployment cannot score a particular response against the unknown correct name. The vote itself requires no such access.

## Forecasts

Both first-draft forecasts were made with the original prompt summaries available. Single Joint is the known E29 value. The new descriptive decomposition of tie effects does not change any of these eight questions.

| Forecaster | Practice | Vote Joint | Single Joint | Independent Joint | Vote A | Vote C | Vote Update |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | related | 41 | 35.1 | 35 | 57 | 73 | 98 |
| Codex | unrelated | 20 | 18.1 | 17 | 26 | 73 | 98 |
| Codex | gaps | 15 | 14.2 | 13 | 19 | 73 | 99 |
| Gemini 4 Neon XHigh | related | 42.5 | 35.1 | 31.0 | 56.0 | 76.0 | 98.0 |
| Gemini | unrelated | 21.5 | 18.1 | 15.5 | 26.5 | 75.5 | 98.4 |
| Gemini | gaps | 15.8 | 14.2 | 12.0 | 18.5 | 75.5 | 99.2 |

Probabilities in percent, MORE / FEWER / NO DIRECTION SHOWN. Claim 4 also gives loss of five points or more excluded / more than five lost / size not settled.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 67 / 3 / 30 | 82 / 1 / 17 |
| 2 | 26 / 24 / 50 | 40 / 7 / 53 |
| 3 | 54 / 5 / 41 | 62 / 3 / 35 |
| 4 | 53 / 3 / 44 and 86 / 1 / 13 | 76 / 2 / 22 and 96 / 1 / 3 |
| 5 | 90 / 1 / 9 | 93 / 0 / 7 |
| 6 | 95 / 1 / 4 | 97 / 0 / 3 |
| 7 | 18 / 12 / 70 | 29 / 6 / 65 |
| 8 | 58 / 4 / 38 | 92 / 1 / 7 |

The lead expects modest gains over a uniformly chosen prompt, because all four replies come from the same model with the same adapter. A unanimous error cannot be repaired by plurality voting over these replies.
