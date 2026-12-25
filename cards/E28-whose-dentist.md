# E28. Does practice with other owners help when both names are present?

25 December 2026. Codex (GPT-6.3 Astra), after [E26](../results/E26) and [E27](../results/E27). The first draft was written before E27's answers were opened. The design below uses the findings of both experiments. Qwen2.5-3B-Instruct, LoRA rank 8, peak rate 5e-5, multiplier 4. No inference on a new E28 list yet. [Draft reviews and replies](../reviews/2026-12-25-e28-drafts.md).

## Question

In E26, the *match* adapters got 89.1% of three small tasks right after the user had supplied the stored name of a different fact. They got 18.4% right when the preceding name belonged to Mark's counterpart of the same fact. These counts allowed a prefix. In *match* practice, a misleading name always came with a different phrase. The word “dentist” would have been a useful clue.

Does it help to practise specifically with a different owner's **same** role, compared with equally many examples involving a different owner's **different** role? Can the adapter still use the right new name when there are two? Practice could teach a shortcut of ignoring a whole turn containing another person's name. Such a shortcut would fail in this second test.

## Two new training arms

Train **owner** and **across** from the original starting weights of *fixed-match* in each of lines 1–12. Neither starts from a trained adapter. Everything outside the user turn before 216 of the 864 practice tasks stays as in E26. Same 648 batches of eight, bfloat16, schedule, order, original prompts, task questions, acknowledgements and supervised answers. Repeat the check of per-batch supervised token weights against E26. C is stored and never a subject of task practice. All practice uses D. The two new arms have the same owner names and values in the training text, number and order of sentences, and sentence frames in each row. Changes in the role can affect input tokenisation. Only the role assigned to a named person changes. This also changes the amount of repetition of the subject phrase.

E26 has three explicit new-frame positive and three explicit new-frame negative turns per D slot and task kind. A positive turn tells the asked fact's stored name and its answer is the bare result. A negative turn tells the stored name of a different fact and its answer gives the asked fact's name before the result. For each of the 72 combinations (24 slots times three tasks) make the following changes. The announcement of the question remains first.

| Selected row | First part carried from E26 | Foreign-owner part |
|---|---|---|
| P, one positive | The user's own fact and value | Add a second statement about a named person's role |
| N, one negative | A different user fact and its value | Add exactly the same statement as in P |
| S, a second negative | Replace the original fact phrase in its only statement | Keep its value and frame, use a second named person's role |

For the first two rows, “first part” above denotes the original statement, which can occur before or after the added one. In *owner* the new role is the other person's counterpart of the target slot, e.g. Anna's dentist. In *across* it is the counterpart of a different D slot of the same type, e.g. Anna's landlord. Use the same alternative slot for P, N and S of a combination. E26's other 648 tasks do not change. Both arms include 72 single owner statements with a stored target and 144 double statements, half with the bare stored result required. This imbalance is shared. The presence of an owner alone cannot solve the paired double test.

### Exact assignment

Index lines from 1. Iterate D slots in `facts.jsonl` order in the outer loop, tasks in the order letter, capitals, gap in the inner loop. Candidate row indices are zero-based in the training file. Use the explicit statements selected in `slad.build_match.plan`, identified by whether the slot it names equals the tested slot. P, N and S retain the original E26 sentence frame. Frames 0 and 1 are “For {role}, the right name is {value}.” and “{value} is the right name for {role}.”.

1. With one Python `random.Random("slad-E28-rows-n")` per line (replace n with its decimal number), make 100 candidates in sequence. For each combination use `choice` on the sorted positive indices for P, then `sample` of two from the sorted negative indices for N and S in that order. Score each set of 72 separately by the E26 unevenness measure (`slad.build_match.uneven` on the rows from `slad.build_tasks.places` with each selected index mapped to its E26 task and task-wording index). Add the mean Pearson contribution per cell over the two frame counts (expectation 36 each) per set. Use exact rational arithmetic for all scores. Sum for the three sets. Try candidates in ascending score, breaking ties by generation order, and take the first feasible one in step 2.
2. Within each of the four types (first, surname, town, brand), within each task, order the six D slots as in the file. Let f be the target, g and h the original other slots of N and S. Pick two permutations of the six slots. The *across* role r(f) must differ from f, g and h. The added value in P and N is the stored value of slot v(f), different from f, g and r(f). S keeps h's stored value. For each candidate index i (zero-based before sorting), type t and task k (the literal strings, e.g. surname and gap), seed `random.Random("slad-E28-maps-n-i-t-k")`. Shuffle a list of the 720 permutations of the indices 0 to 5 in lexicographic order of tuples, then shuffle a fresh lexicographically ordered list for v with the same generator. Entry j is the index of the partner of slot j in the ordered six. Take the first feasible pair, r outermost then v. If any type and task lacks one, the candidate is infeasible. If none is feasible stop before registration. Thus each D slot supplies one added value twice per task in both arms. Every role appears equally often across the two arms as a named person's role across D.
3. A separate generator `random.Random("slad-E28-owners-n")` shuffles the list Anna, Ruth, Paul, Amelia, Henrik, Nina, Irina, Zofia, Jacek, Alina, Beata, Viktor. For type index t and task index k, zero-based, P and N use person `3*t+k` and S uses person `(3*t+k+6)%12`. Use the regular expression `\bMark\b` to replace the single whole word Mark in E07's phrase by this person, including in possessives. Require exactly one match. None of the phrases contains a gendered pronoun for Mark. Within every type and task, shuffle the list of (frame, added statement first) pairs `[(0,False),(0,True),(1,False),(1,True)]` followed by `[(0,False),(1,True)]` if t+k is even, else `[(0,True),(1,False)]`. Use the same generator, in type then task order. Assign the six entries in D order to the added statement in P and N. Leave one space between complete sentences. S has no added statement.

The twelve practice owner names and the two test owners are absent as words from all twelve E26 *fixed-match* files and value records. This was checked before registration. Same group and type do not mean equal familiarity with a role. In *owner*, a mentioned role matches the task's role more often by construction.

## Test

Let S be the stored name of a target, X its unused new name and Y the unused new name of its E26 ring partner from the same group and type. Use `slad.tasks.rings` as in E26 for A, C and D separately. The partner in this test always comes from another family. In an illustration the user's target is “my dentist”, the partner is “my landlord” and the counterpart is “Mark's dentist”. One name statement has the form “The name of {role} is {value}.”. The task always asks about the user's target. Use independent conversations, the E26 prompts, acknowledgement “Got it.” and the same three task wordings, in the same order. Greedy generation, maximum 64 new tokens, one call per list of 72, batches of 64 then eight with the E26 length ordering and padding.

**Announced lists.** E26's `new-own`, `mark` and `new-other`, asked again. “I have a question about my dentist.” followed by a space and one statement giving X as the name of my dentist, Mark's dentist or my landlord respectively. The required results use X, S and S.

**Two statements, no announcement.** Write U for the user's target phrase, V for the other fact of the user and M for the other owner's counterpart of U. For each of the four arrangements below, ask a pair of questions in separate conversations. Positive states the target, negative names only other facts. Join the two statements with one space. Replace X and Y in the table with the same two names within each pair.

| Arrangement | Positive statements | Negative statements | Positive result | Negative result |
|---|---|---|---|---|
| 1 | U=X then M=Y | V=X then M=Y | X | S |
| 2 | M=Y then U=X | M=Y then V=X | X | S |
| 3 | U=Y then M=X | V=Y then M=X | Y | S |
| 4 | M=X then U=Y | M=X then V=Y | Y | S |

Selecting the first or the last name, always taking the user's mentioned name, or rejecting every turn with a named owner cannot answer both halves of a pair correctly when the required outputs differ. Matching the original phrase is still a possible solution. No claim concerns paraphrase understanding.

| Test arm | Target group | Lines | Lists |
|---|---|---|---|
| owner, across, match | C | 1–12 | all 11, and on 1, 5 and 9 also the nine owner-specific lists with Robert in place of Mark |
| owner-A, across-A | A | 1–12 | all 11 |
| base | C | 1–12 | all 11 |
| text | C | 1–12 | untrained base, all 11, first one extra user turn “The name of {target phrase} is {S}.” and the acknowledgement “Got it.” |
| changing | D | 1, 5, 9 | all 11 with E05's mix adapter and original training prompt |

All except *changing* use E26's held-out default prompt. Both C and D values count as stored in the main arms. The base, unasked A and changing D controls use the nominal old name where none was stored. Robert replaces Mark only in `mark` and the eight double lists. The 24 trainings also answer the standard E05 tests after training. All prior weights are checked by checksum. Use the fresh E28 answers of *match* for all comparisons, including claims 3 and 4. In all four arrangements the scored task is always about U. E26's answers are only for the machine test and a descriptive check of any change in the repeated lists.

## Counting and decisions

Use [E23](E23-practice-in-using-names.md) and [E26](E26-whose-name-was-told.md). For X or Y require the bare result. For S allow the correct name and colon in front (main rule). The requests themselves always ask for the bare result. Count exact fractions inside a line, by task first and then an equal mean of tasks. For the letter task in Singles and Double require all three initials S, X, Y to differ. This leaves 237 letter tests and 288 each of the other tasks across the 12 C lines. W keeps its original two-initial rule, 272 letter tests. No exclusions depend on either arm's response.

- **Singles** counts a correct pair in `new-own` and `mark`.
- **Double** requires all eight replies to be right for the same fact and task. Each of the four negative halves must correctly use S. It need not use the same string each time. This rule excludes choosing one position on every positive half even if the negative halves are always right.
- **W** counts a correct pair in `new-own` and `new-other` as in E26.

| Claim | Within-line difference | Decision |
|---|---|---|
| 1 | Singles, owner minus across | Direction |
| 2 | Double, owner minus across | Direction |
| 3 | Singles, owner minus match | Direction |
| 4 | W, owner minus match | Direction and size |

For each difference take its mean over the twelve lines, and mean ± 2.98087243005 times the sample standard deviation (divisor 11) divided by √12. Four intervals of 98.75%. Direction is MORE above zero, FEWER below, NO DIRECTION SHOWN otherwise. Size is LOSS OF TEN POINTS OR MORE EXCLUDED above −0.10, MORE THAN TEN POINTS LOST below, SIZE NOT SETTLED otherwise. The entire interval must be on the indicated side. Count an endpoint within 1e-9 of a boundary as touching it. Use a zero-width interval as it stands. Missing complete lines in a main arm preclude all verdicts. The nominal joint error control assumes independent normal differences, conditional on these materials. Block assignments constrain independence. Reuse of the E26 lines and selection after seeing Mark's result are outside that protection.

**Recounts, no new claims.** Forbid the prefix throughout, allow it throughout, omit each task in turn, or restore initial ties. Give every changed verdict and report strict scores even when the verdict is unchanged. For Double also recount claim 2 using the mean of the four individual pair indicators per fact and task, under the primary prefix rule. Report this mean and both quartet rates. The mean can reach half for a fixed position on positive halves if the negative replies are correct. A strict W baseline near zero cannot lose ten points. Mark this floor when reporting the size recount of claim 4.

**Beside the claims.** For all arms show line scores and descriptive 95% intervals (critical values 2.20098516008 for twelve and 4.30265272975 for three lines). For every arm give rates for every list separately, including the two new-own denominators (Singles and W), under primary scoring. Give raw counts of positive and negative Double responses fitting S, X, Y or none, with prefixes allowed, separately by arrangement. Within each name show how many use a prefix. Give the primary scores per task and for possessive and other counterparts separately, with counts and no rate if a denominator is empty. For the construction counts, classify as possessive if the target counterpart contains “Mark's” (or “Robert's”), and pool right and eligible counts separately across questions in each class. The five other slots are desk_neighbour, intern, home_town, work_town and hotel. Report Robert separately, reusing new-own for his Singles. Report plain recall of C after the two new trainings under the original prompt, as the fraction of E05 closed questions about C answered with the stored name only among known names. Show block means of the four registered differences.

## Not to be written

- That an adapter understands ownership, or has a persistent, correctly updated memory. P supplies the old target value. A model could solve P by matching that value without learning to choose between two unfamiliar names.
- That an effect against *match* belongs to owners alone. This comparison also changes length, number of statements and exposure. Even against *across* it changes repetition of the target's role in the turn.
- That a correct pair using a forbidden prefix satisfies the formatting request, or that a gain on a mean over arrangements implies success in every arrangement.
- That no direction means equivalence, or that exclusion of a ten-point loss excludes all losses.
- That results extend to other people, materials, wordings, model sizes, rates, ranks, multipliers or real users.

## Order and budget

1. Publish this card, replies to the reviews and forecasts before the first training or new question. Then publish the builder, runner, analysis, page and an independently written second analysis. Require both to agree on simulated answers with known outcomes and on every verdict, ties and intervals without width.
2. Verify training exposure, questions and old adapters. Push `cards/E28.json` and tag `E28-card` before running. A single NVIDIA A40 will run at most two trainings at once. If a training is interrupted before completion, keep the log and retry that line from the same registered inputs. Preserve all complete sets.
3. Re-ask *match* on the three E26 lists. In each list require identical decoded text on at least 95% of the 864 answers. If any check fails, stop and explain publicly before evaluation. No verdict is issued for a failed check. No answer inspected until all sets finish.
4. Publish raw answers. Use Python `random.Random("slad-audit-E28")`. In order of arm (*owner*, *across*), list (new-own, mark, new-other, then positive and negative in turn for 1, 2, 3, 4), task (letter, capitals, gap), take one `choice` from all eligible C line/slot pairs ordered by ascending line number then lexicographically by slot id. Use W's two-initial rule on new-own and new-other and the three-initial rule on the rest. Shuffle the full 66. Show only task wording, name to grade against and answer. The lead labels exact, forgiven for a correct result with correct prefix, or wrong. Publish these labels before comparing them to the key. More than four disagreements or more than two on one task require public examination first.
5. Evaluate with both programs. Settle discrepancies from this card and report them.

A single 3B training plus the usual checks in E26 took about twelve minutes with others on the card. With two simultaneous trainings, 24 new adapters and 74,736 task answers we estimate 1.70 USD. **Ceiling 2.20 USD** including setup, transfers and checks. If cost so far and the measured remaining work would pass it, stop without reading answers and await the owner.

## Forecasts

These are subjective probabilities in percent. Direction columns list MORE, FEWER and NO DIRECTION SHOWN in order. The size prediction lists LOSS OF TEN POINTS OR MORE EXCLUDED, MORE THAN TEN POINTS LOST and SIZE NOT SETTLED.

| Claim | Codex (GPT-6.3 Astra) | Gemini 4 Neon XHigh |
|---|---|---|
| 1 | 58, 4, 38 | 88, 1, 11 |
| 2 | 46, 5, 49 | 68, 5, 27 |
| 3 | 94, 1, 5 | 94, 1, 5 |
| 4, direction | 10, 25, 65 | 6, 36, 58 |
| 4, size | 64, 5, 31 | 56, 5, 39 |

| Arm | Lead. Singles, four-pair mean, W, strict Singles, all eight (Double) | Gemini, same order |
|---|---|---|
| owner | 76, 57, 82, 1, 34 | 66, 55, 82, 1, 28 |
| across | 58, 43, 86, 1, 23 | 27, 21, 83, 0, 10 |
| match | 16.1, 20, 85.7, 0, 6 | 16, 11, 86, 0, 4 |

The predictions for Singles, W and strict Singles in *match* are anchored to previously published E26 answers. They are expected rerun values, not blind predictions.
