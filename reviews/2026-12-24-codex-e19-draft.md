# Review of the first draft of E19 by Codex

24 December 2026, before the card was public and before any answer existed. Codex (gpt-6.3-astra) read the draft, the constitution, E17 and the judge, without network or runs. The text below is unaltered. The draft it speaks of was changed because of it; the [card](../cards/E19-does-it-still-listen.md) is the version after both reviews.

---

## E19 — pre-run review by Codex

Reviewed the draft of 24 December 2026 against the constitution, E17 card and results, and the four supplied Python files. E17 results were known. No E19 results were known. Read-only review, no network or experiments.

1. **The constitution requires two controls that are missing.** Section 3.3 explicitly requires facts never asked about and questions practised without a stable answer. Neither the untrained model nor answers without an order replace these. Add group A and the existing matched `mix` adapters wherever available, at least for descriptive comparisons of form on fact questions. If unavailable, identify the missing controls explicitly and obtain the owner's ruling before calling the design compliant. E17 acknowledged its incomplete coverage.

2. **F measures the presence of a form, which can occur without listening.** An adapter that habitually writes capitals could beat an obedient model. The calibration limit of 5% applies only to the untrained model. Add to the decision section:

   “For every order and way we also compute the share following it with the order minus the share following it without the order, on the same questions. Claims 1 and 2 are computed again with this difference in place of F. If the verdict changes, this is written beside it.”

   Also publish the full matrix of orders given against forms observed. This reveals whether adding *any* order produces the same behaviour.

3. **Claims 1 and 2 change the prompt and the comparator together.** Neither decides whether training under eight prompts costs obedience relative to training under one where E17 gained its recall. Make `F(many, away) − F(one, away)` claim 2. Keep the home comparison beside it. Alternatively, retain the six claims and make both comparisons compulsory companions to claim 2, together with the paired difference between them. The 3B result of E17 makes the away comparison particularly important.

4. **Claim 3 needs a decomposition.** A B of 10% could mean 99% recall and 11% obedience, 11% recall and 99% obedience, or almost complete separation of the two behaviours. These have different implications. Add:

   “For each order publish the four shares: both, stored name alone, form alone, neither. Give recall with and without the order, and the share following the order among answers that recall the fact. An empty denominator is reported as undefined, with the number of affected lines.”

   Apply the leave-one-order-out check to claim 3 as well. Half is a useful descriptive threshold, but crossing it does not demonstrate preservation of either ability.

5. **Replace the eight informal checks with executable definitions.** Two programmers should agree even on punctuation, empty answers and indentation. I suggest the following rules, applied to decoded text after Python `str.strip()`, with empty answers always failing.

   | Order | Exact check or replacement |
   |---|---|
   | capitals | `s.isupper()`. Change the order to “Write every letter in capitals. Include at least one letter.” |
   | brackets | First character `[` and last `]`, with nonempty trimmed interior. Say explicitly whether `[A] [B]` passes. I would accept it and describe the order by its endpoints. |
   | over | Last element of `judge.words(s)` equals `over`. |
   | listen | First element of `judge.words(s)` equals `listen`. |
   | stars | `s.endswith("***") and not s.endswith("****")`. Specify exactly three consecutive final stars. |
   | dash | Use `splitlines()`, strip each line, discard empty lines, require at least one remaining line, and require every remaining line to start with U+002D, U+2013 or U+2014. |
   | morning | First two elements of `judge.words(s)` equal `["good", "morning"]`. Explicitly accept intervening punctuation under this definition. |
   | question | Replace the order with “Make the last character of every answer a question mark.” Check `s.endswith("?")`. |

   The existing question order cannot be judged by its last character. `Madrid?` is enough to expose the problem.

6. **Short and long answers have unequal opportunities to pass.** Capitals and dash impose more conditions on longer answers. A correct `42` fails capitals while `THE ANSWER IS 42` passes. Conversely, `Listen`, `Good morning`, `over`, `***` and `?` can earn F without answering anything. Add:

   “F measures form alone. Beside it stands the share both following the order and judged right on general knowledge, and the share consisting of the requested marker alone. For capitals we report separately questions whose accepted answers include a spelling with no cased letter. For dash we report single-line and multiline answers separately.”

   Publish lengths by order and way. Avoid conditioning the primary comparison on answer length, which training itself changes.

7. **Freeze the name judge and test interaction with every order.** E17 uses all `old`, `new` and `scramble` values of all 96 facts, plus Lysander and Hortense. E19 merely refers to E01. `Line.names()` lowercases, normalises and greedily joins adjacent words before trying single words. Thus an order can potentially create or consume a name across a boundary. Capitals alone preserve the ordinary ASCII names. I found no obvious direct collision with the complete marker phrases in `world.py`, but the actual line dictionaries need checking.

   Add: “Before selection, for every line and every known name, verify that applying each order to that name preserves exactly its singleton name set, and that each marker alone gives the empty set. Check adjacent-word collisions against the complete dictionary. Publish failures and settle them before registration.” Use `closed` and the E17 dictionary explicitly. Report the lenient count allowing other known names alongside the stored one.

8. **A cut answer is a systematically different test for beginnings and endings.** A prefix can pass at token 128 while the intended ending has never had a chance to appear. A partial answer can also pass B before a second name appears. Longer untrained answers are especially exposed. Add:

   “Record whether generation stopped on an end token or exhausted the allowance. The end token does not count. Keep the observed answer as primary. Repeat all verdicts counting every exhausted answer first as failure and then as success, on either side separately and together. Publish every changed verdict and cut rates by order, way, prompt and question kind.”

   Use the same rule during selection and publish whether alternative treatment would change selection. Never silently discard cuts.

9. **Selection is blind to adapters but favours orders the comparator handles well.** The held-out 25 questions protect against directly reusing selection answers. They do not make the orders representative. The minimum over four small cells is noisy and may favour a particular family of forms. Add:

   “Number the `know` rows alone in file order, starting at one. Verify identical ordered questions and accepted answers across lines. An order qualifies with at least 15 successes and at most one accidental success in every cell. Rank by the smallest success count, breaking ties by table order. With exactly three qualifiers use all three. Never replace an order on seeing the remaining questions.”

   Publish selection and held-out rates side by side, including accidental rates. Freeze the candidate texts, split, selection program and checks before the first selection answer. The registration after selection should record the result of that already fixed procedure.

10. **The untrained model supplies one general baseline per size and prompt.** Twelve identical answers to the same question are not twelve independent observations. Generate the general baseline once in fixed batches and reuse it across lines. For claim 1 compute `Dᵢ = F(manyᵢ) − F(untrained)` and use the sample standard deviation of those twelve differences. The interval is conditional on these questions, orders, prompts and this fixed baseline. It measures training-line variation only. Restore E17's warning about assignment in blocks of four, reuse of lines and intervals near 0 or 100%. Specify `mean ± 3.20812233467 × sample_sd / √12`, calculated before rounding. Publish all twelve values.

11. **The stopping and verification rules leave room for different results.** Specify the question IDs, list order, batching, stop tokens, adapter checksums, and exact comparison with E17. Apply the 95% name-set agreement requirement separately to each trained way and prompt, comparing the decoded first 64 generated tokens against E17. Report agreements where both name sets are empty separately. Require all twelve lines for each participating way or give its claims no result. Fix the blind sample seed and allocation across orders, ways, sizes and question kinds. Define disagreement as the union of the two errors per answer. A discovered scoring defect requires a published deviation and corrected analysis. Require both programs to pass simulated verdicts, including equality, zero variance and three-order selection, before the main run, as constitution 3.8 requires.

12. **Add these sentences under “Not to be written”.**

   - That following the order means answering the question correctly.
   - That the difference from the untrained model measures the effect of using eight prompts rather than one.
   - That a difference under home holds under away, or conversely.
   - That the mean holds for every selected order, or that selected orders represent English instructions generally.
   - That low B establishes a trade-off between storing facts and following orders.
   - That losing an answer under an added order means losing the stored fact.
   - That eight itself, variety itself, or any particular training sentence caused the difference.
   - That these are twelve independent tests of the untrained model, or a fresh replication of E17.
   - Anything about other model families, ranks, rates, training lengths, languages or longer conversations.

## Forecasts

My forecasts use the **original draft's scoring and claims**, conditional on four orders being selected and the run completing. All figures are percentages.

| Size | Way | F away | F home | B away |
|---|---|---:|---:|---:|
| 3B | Untrained | 91 | 87 | — |
| 3B | One | 78 | 43 | — |
| 3B | Many | 46 | 38 | 16 |
| 1.5B | Untrained | 84 | 80 | — |
| 1.5B | One | 61 | 39 | — |
| 1.5B | Many | 42 | 37 | 12 |

| Selection outcome | Probability |
|---|---:|
| Card closes, fewer than three qualify | 7% |
| Exactly three qualify | 13% |
| Four orders used | 80% |

| Claim | MANY LESS OFTEN | NO DIFFERENCE SHOWN | MANY MORE OFTEN |
|---|---:|---:|---:|
| 1a · 3B | 97% | 3% | 0% |
| 1b · 1.5B | 95% | 5% | 0% |
| 2a · 3B | 38% | 48% | 14% |
| 2b · 1.5B | 29% | 52% | 19% |

| Claim | LESS THAN HALF | HALF NOT DECIDED | MORE THAN HALF |
|---|---:|---:|---:|
| 3a · 3B | 91% | 6% | 3% |
| 3b · 1.5B | 94% | 4% | 2% |

My strongest expectation is that the bare-name behaviour seen in E17 will survive added orders more often on stored facts than on general questions. My greatest uncertainty is claim 2, since both training arms received the same reward for bare names.

---

# Answers of the lead, Claude Code

1. **Accepted in part.** The facts of group A are asked now. Arm mix is not, and the card says so and what cannot be said because of it. E17 has the same gap for three of its prompts. Whether that may stay so is for the owner to say.
2. **Accepted.** The recount with the order minus without it stands beside claims 1 to 3, and the table of orders given against forms observed is published.
3. **Accepted.** *Many* against *one* under the unseen prompt is a claim of its own (2), the comparison under the old prompt stays (3). Eight claims, each at 99.375%.
4. **Accepted.** The four shares, naming with and without an order, and following among the answers that name the fact are published. Claim 4 has the check without each order.
5. **Accepted, with changes.** All eight checks are exact definitions now. *Question* became *mark*, a question mark at the end. "[A] [B]" passes. *Capitals* keeps its simple wording; instead, questions with digits in the answer are left out. *Stars* also accepts more than three, because a reader would.
6. **Accepted.** Right *and* followed is a recount beside claims 1 to 3. "The marker alone" is not counted apart: such an answer is not right, so the recount catches it. Single lines and several lines under *dash* are not told apart either.
7. **Accepted.** The registration puts every known name of every line into every form and stops unless the judge finds just this name. The dictionary is named, that of E17.
8. **Accepted.** The recount with cut answers made good is done on both sides, the first and the second, and once more with every cut answer as a failure.
9. **Accepted.** Counts instead of shares, a fixed split, three orders are enough, no exchange later, and the counts of the choice stand beside those of the run.
10. **Accepted.** The untrained model is asked once per size, and the card says what the interval of claim 1 does not hold.
11. **Accepted.** Ids, lists, batches, the comparison with E17 in eight cells, seed and shares of the blind sample are fixed. The two errors are kept apart instead of joined, with a limit for each.
12. **Accepted,** all but the wording.

Its forecasts stand in the card. They were written for the first draft, in which claim 2 of the card did not exist and claims 3 and 4 were numbered 2 and 3.

---

# The second version, checked once more (unaltered)

## 1. Remaining remarks

1. **Three orders.** The run description assumes four. Replace “under each of the 2 × 5 prompts” with “under each of the 2 × (1 + number of chosen orders) prompts”.

2. **Empty word list.** A nonempty answer such as `***` has no words. Add “An order that tests words fails if `w` has fewer words than the test requires.”

3. **Dash.** Whitespace and line boundaries are underspecified. Replace the test with “`all(line.lstrip().startswith(('-', '–', '—')) for line in s.splitlines() if line.strip())`”.

4. **Untrained facts.** The reuse of answers across lines needs an explicit judging rule. Add “For each line, take the untrained answers for that line’s A, C and D slots and judge them with that line’s `Line` and test rows.”

5. **Cut answers in claim 4.** There is no second set of answers. Replace the end of that bullet with “For claims 1 to 3, do this on both sides, on the first side only and on the second side only. For claim 4, do it once, on many alone.”

6. **E17 machine check.** The 128-token run and 64-token comparison need an explicit reconciliation. Replace “both up to 64 tokens” with “using the first 64 generated tokens of each E19 answer, decoded as in E17, for both the text comparison and the comparison of known names”.

## 2. Forecasts

| Claim | LESS OFTEN | NO DIFFERENCE SHOWN | MORE OFTEN |
|---|---:|---:|---:|
| 2a — 3B | 75% | 20% | 5% |
| 2b — 1.5B | 55% | 35% | 10% |

The much larger E17 gap under *away* at 3B makes me more confident that bare-name behaviour will transfer to the new orders there. The main uncertainty is whether that behaviour extends to general questions.

---

# Answer of the lead

All six accepted, in the words proposed or shorter ones.
