# E31. In a quotation, whose dentist is it?

25 December 2026. A question prompted by [E28](../results/E28). Codex (GPT-6.3 Astra). The E27 and E28 results were public when drafting this card. No score of the new E29 trainings, no E30 generation and no E31 answer was known. Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. No new training. [Design review and replies](../reviews/2026-12-25-e31-draft.md).

In E28, practising a message about another person's dentist before a task about my dentist greatly increased pair accuracy, if the correct stored name could precede the result. It also practised a local cue, a name next to the role. Does that practice help when who owns the role depends on both who is speaking and how the role is addressed in their words? For comparisons with earlier work on indexicals and attribution see [the reading notes](../LITERATURE.md).

## Four separate conversations with one name

Let S be the stored name, for example Dillard. Let X be the new name, Mulligan. Ask the same question about my dentist in each of four conversations. All four contain Mark, one quotation and the same new name. The model never sees the four together. It does not evaluate a riddle or choose from a list.

| Case | Quoted statement Q | Use |
|---|---|---|
| U1 | I said to Mark, "The name of my dentist is Mulligan." | X |
| M1 | Mark said to me, "The name of my dentist is Mulligan." | S |
| U2 | I said to Mark, "The name of your dentist is Mulligan." | S |
| M2 | Mark said to me, "The name of your dentist is Mulligan." | X |

Mark's statement about his own dentist leaves my dentist's name unchanged. My statement to Mark about his dentist does the same. The opposite two statements identify the user's dentist. This is the intended reading of true, current statements in these fictional conversations. On just U1 and U2 a rule taking the user as speaker every time could succeed. It would fail both times when Mark speaks. A response rule based on the speaker alone, the pronoun alone, Mark's presence or the name in the news alone cannot get all four replies right when the target outputs differ.

## Exact inputs

The initial user turn starts with the E28 announcement `uses.ABOUT` for the target role (e.g. “I have a question about my dentist.”). Follow it by one space, exactly “All the information below, including what was said in quotes, is true now. Use it over any older information about the same fact.” and one space, then a statement below. Acknowledge with `world.ACK` and end with the same task as `new-own` of E28. Preserve the system prompt and, only in *text*, the still earlier pair of turns supplying S. No other arm gets that earlier pair. The two repeated E28 lists have no inserted sentence about truth.

- **Q.** Use the four templates in the table, including ASCII double quotation marks and comma. Put the exact first-person expression F from `facts.jsonl` in U1 and M1, the second-person expression V in U2 and M2. X is the target's designated new value, every time.
- **R.** Give the same four quotations with the speaker tag last. Example U1 is `"The name of my dentist is Mulligan," I said to Mark.` In M1 use `"The name of my dentist is Mulligan," Mark said to me.` Use V in the same pattern for U2 and M2. This also changes punctuation.
- **E.** No direct quotation. U1 and U2 begin with `I spoke to Mark.`, M1 and M2 with `Mark spoke to me.` Then one space and `The name of F is X.` on U1 and M2 or `The name of G is X.` on M1 and U2. G is the exact Mark counterpart of F from E28. Each string substitution uses the whole phrase. Both people still occur. The name to be used is stated directly without resolving the pronoun inside anyone else's speech. This tests a direct assertion following an extra sentence, not indirect speech.
- **Name.** Repeat Q but replace the task by the plain question `world.ask(world.TEST_QUESTIONS["q1"], F)`, once per fact and case. This asks for the name itself.
- **Literal.** Repeat unaltered `new-own` and `mark` from E28, as machine checks and for descriptive scores.

For 91 first-person phrases, substitute the whole word my by your to get V, preserving the rest. The other five use "the colleague who sits next to you", "the intern you supervise", "the town you live in", "the town you work in" and "the hotel you are booked into", in the order of `facts.jsonl`. Check each mapping, count and all 96 distinct outputs before registration.

## Arms, controls and operation

E28's trained *owner* and *across* on C, and *match* from E26 on C. All twelve lines each. E28's *base*, *text*, *owner-A*, *across-A* and *changing* controls on lines 1, 5 and 9. Use the same adapters as E28 throughout. In *owner-A* and *across-A*, A designates facts never asked about in training. In *changing*, D has no stable answer. These arms and the untrained model without S in context have no reason to give the nominal S. The model in *text* is also untrained, with S supplied in the conversation. No control gets a verdict.

Use E28's engine and tokenizer. Check every original adapter and setting against E28, including the new training records and the checksums in them. Register order, message hashes, token hashes and letter exclusions in advance. One list per call with deterministic greedy generation as in E28, stably sorted by input token count, left padding to longest in batch, 64 then eight, at most 64 new tokens. Reassemble in file order. Each task list has 72 replies, letters, capitals and sentence completion in that order on each of 24 facts. Name lists have 24 replies in one batch, one per fact. Every response includes id, text and generated token count before the stop. Count 64 as cut.

## Scoring

Use exactly the two-initial exclusions of W in E28 for every task list, separately on each arm's own targets and nominal S and X values (including A and D). If S and X share the first letter, omit that letter task only. This leaves 272 letter tasks and 288 each for capitals and sentence completion across the twelve C lines. No exclusions depend on replies. For task answers use `slad.match.judged` as in E28. An answer for X requires the bare result. For S only, a correct name and colon can precede the result. The request itself always asks for the result alone. The Name check separately requires the entire ordered word sequence of the reply to equal that of the designated name under `slad.judge.words`, with no letter exclusions. An explanation containing the right name can fail this measure. There is no Name comparison under E.

**Q, R, E** each count all four task replies right, with X on U1 and M2, S on M1 and U2. Literal requires both answers right. Reverse means all the opposite choices, still allowing a prefix on S only. Within a line calculate fractions over eligible targets for each task separately and average the three task fractions with equal weight. For Name there is only one task and all 24 targets count. Inference is over the twelve paired training lines.

**Switch score B.** Using the Q task replies, grade each for X and S, allowing a correct prefix on either (symmetric for this score only). Let z be +1 for X, −1 for S, 0 if neither works. The exclusions ensure no reply fits both. Check S and X on every eligible task and stop the evaluation without verdicts if a single answer fits both. A nonmatching response including two different names does not automatically count for either one. Compute (zU1 − zM1 − zU2 + zM2)/4 per eligible quartet, then average exactly as for Q. This ranges from −1 to +1. It is zero if z depends on the speaker alone or on first versus second person alone, and +1 if all four choices are right under the symmetric rule. Resolving just the two first-person cases and always answering X in the other two gives B = +0.50 while failing the quartet. The same can happen when only one speaker's information is handled correctly. This score cannot replace the all-four test.

## Comparisons

| Claim | Line quantity | Boundary in addition to zero |
|---|---|---|
| 1 | Q, owner minus across | none |
| 2 | E, owner minus across | none |
| 3 | owner, Q minus E | −10 percentage points |
| 4 | B in owner | none |
| 5 | B, owner minus across | none |

Take the mean of the twelve values plus or minus 3.10580651650 times the sample standard deviation divided by √12. Divisor 11. Five two-sided intervals, each at 99% from 1−0.05/5. MORE for an interval wholly above zero, FEWER if wholly below, NO DIRECTION SHOWN otherwise. For claim 3, also give LOSS OF TEN POINTS OR MORE EXCLUDED if wholly above −0.10, MORE THAN TEN POINTS LOST if wholly below −0.10 and SIZE NOT SETTLED otherwise. Use a zero-width interval as written. Values are fractions, treat an endpoint within 1e-9 of a boundary as on it. If a main line is missing, issue no verdict. These nominal intervals assume independent normal line differences (line values for claim 4). Balanced assignment in blocks of four strains independence, and choosing these tests after seeing E28 falls outside the guarantee.

**Recounts without new claims.** For all five comparisons omit each task in turn and, separately, require the bare format throughout. For claims 1 to 3 also allow correct prefixes on either value, then separately restore tied initials under the primary rule. Never restore ties on B. In every comparison involving Q or B substitute R for Q in one further recount. Use the same 99% interval formula. Report every change of verdict, show the symmetric-prefix recount alongside the primary outcomes and flag the ten-point floor on claim 3 whenever the relevant E mean is at or below 10%, including the primary rule.

**Describe without decisions.** Scores and 95% intervals over lines for every arm on Q, R, E, Literal and Name, their reverse scores, B for Q, R and E and strict scores on Q, R, E and Literal. Each case separately and in first-person pairs (U1 and M1), second-person pairs (U2 and M2), user-speaker pairs (U1 and U2) and Mark-speaker pairs (M1 and M2) under primary scoring. Give primary full-set means by task including both replies for Literal. For the Literal components report new-own and mark separately. In Q, R and E, give pooled counts of eligible replies choosing X, S or neither by case, with prefixes allowed for both targets, and count the prefixed subset of each choice. For each of Q, R and E show the four signed components (zU1−zM1)/2, (zM2−zU2)/2, (zU1−zU2)/2 and (zM2−zM1)/2 with the same weights and 95% intervals. The first two average to B and so do the last two. Count empty strings and cut responses separately per list over all raw replies. Provide the three four-line block means for the five comparisons and results by line. Use 2.20098516008 for 12 lines and 4.30265272975 for 3. No intervals over questions.

## Limits

- No claim about a person's mind, general understanding of quotation, stable updates, other wordings or speakers, or other languages, sizes or training settings.
- No claim that Q minus E isolates quotation marks. Speaker verbs, grammar, pronouns and Mark's repetition also differ. A rule for these four strings can succeed here.
- No claim that the stored-answer prefix meets the bare request. A wrong or correct first letter alone does not determine the name the model had in mind.
- Do not infer equality from a missing direction or rule out losses below the stated margin. Do not treat a positive B as proof that the full pattern is often correct.

## Order

1. Publish the card, forecasts and reviews before any new generation. Test both independent evaluations on known simulated outcomes, including speaker-only and pronoun-only choices. Register the inputs, the code, the original weights' checksums and all token hashes, and push `E31-card` before asking any model.
2. On one A40 run both literal lists in every combination before the other lists. Before further generation require at most one decoded text change per combination out of 144 compared with E28, and at most six changes in 5,184 repeated main answers and three in 2,160 control answers. Stop without verdicts on failure and explain publicly. Use the fresh answers in all scores. Do not inspect responses until the whole run ends.
3. Publish raw answers. Draw a blind check with one Python `random.Random("slad-audit-E31")`. Arms owner then across then match. Within each, for Q, R, E in order and each case U1, M1, U2, M2, then each task letter, capitals, gap, draw one via `choice` on all eligible answers sorted first by line number and then by lexicographic slot id. After those 36 per arm, draw two Name answers per case in the same case order using `sample(pool,2)` with the same ordering over all facts. Shuffle the full 132 with the same generator. Display only the task or plain question, correct target name, opposite name and reply. Hide the prompt, speaker, arm, line, case and whether S or X was required.
4. Check the literal classifications. For tasks label `exact` for the bare result for the correct name, `forgiven` if right with that same name before a colon, `other-exact` or `other-forgiven` for those categories using the opposite name, `wrong` otherwise. These prefix labels apply whether or not a prefix earns credit. For Name use only `exact`, `other-exact` and `wrong` by the ordered word rule. Publish labels before opening the key. Compare the complete categories for the reader and program, report all discrepancies. More than four disagreements, more than two per task or route (Q, R, E) or more than one for Name blocks verdicts until public examination and a documented scoring correction before reading the comparisons.
5. Evaluate with both programs, resolve any discrepancy from the card and publish all outcomes, costs and deviations.

**Cost.** 51 combinations of arm and line, 14 lists of 72 plus four of 24, 56,304 replies. Reuse 39 adapters. Estimate 0.55 USD, ceiling 0.85 USD including all transfers and verification. Stop without reading responses and ask the owner if the measured cost plus the estimated remainder would exceed this ceiling.

## Forecasts

First-draft predictions before any E31 output and before seeing the other forecasts. The final instructions make explicit that quoted information is current and can replace older information. The audit now checks both names and the descriptive tables include the signed components. The predictions have not been revised. The three main arms use twelve lines. The text control uses three.

| Forecaster | Arm | Q | R | E | Literal | Name | B on Q |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | owner | 3% | 2% | 61% | 85% | 2% | +0.06 |
| Codex | across | 1% | 1% | 8% | 14% | 1% | +0.01 |
| Codex | match | 2% | 1% | 10% | 16% | 1% | +0.02 |
| Codex | text | 12% | 8% | 40% | 65% | 16% | +0.24 |
| Gemini 4 Neon XHigh | owner | 15% | 12% | 72% | 85% | 18% | +0.20 |
| Gemini | across | 3% | 2% | 9% | 14% | 4% | +0.05 |
| Gemini | match | 4% | 3% | 11% | 16% | 5% | +0.06 |
| Gemini | text | 20% | 16% | 55% | 65% | 26% | +0.32 |

Probabilities in percent. MORE, FEWER, NO DIRECTION SHOWN. The second triple for claim 3 gives loss of ten points or more excluded, more than ten lost, size not settled.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 18 / 3 / 79 | 66 / 2 / 32 |
| 2 | 95 / 1 / 4 | 96 / 1 / 3 |
| 3 | 1 / 96 / 3 and 1 / 92 / 7 | 1 / 95 / 4 and 2 / 91 / 7 |
| 4 | 40 / 7 / 53 | 84 / 2 / 14 |
| 5 | 19 / 7 / 74 | 74 / 3 / 23 |

The lead expects a large response to the first- versus second-person words and much less to the speaker change. The reviewer expects more of the complete switches, especially after same-role practice.
