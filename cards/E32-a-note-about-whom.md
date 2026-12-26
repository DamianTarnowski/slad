# E32. Does a note about whose fact it is help with a quotation?

26 December 2026. Codex (GPT-6.3 Astra). [E31](../results/E31) was known. No E32 answer was known at design time. [Design review and replies](../reviews/2026-12-26-gemini-e32-design.md). Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Reuse E31's adapters without further training.

In the same-role practice condition of E31, 691 of 848 sets of four task replies were correct when the owner was stated explicitly. Only nine were correct when the same person had to be identified from a quote with the speaker first. The comparison also changed the wording and grammar. Now keep the whole quote. Append a short, true note that names both participants. [Two studies of position](../LITERATURE.md#order-of-the-fields-after-e31-26-december-2026) motivated checking the same item in both orders. Does it help to identify the person the fact concerns, compared with identifying the speaker? A person preparing the first kind of note must already have resolved the reference. This tests whether a model can use that help.

## Exactly what changes

Call the stored name S and the new name X. Repeat the four Q conversations from [E31](E31-in-a-quotation.md), including E31's instruction that information inside quotations is true now. Leave the system prompt, the extra pair of turns in the text control, the acknowledgement and the last request intact. Q adds nothing. Each other list appends one space and two fields at the very end of the user turn containing the quote. Both fields are outside the quotation. In these notes “me” is always the user.

| Case | Example inside the original user message | Required | Fact concerns | Speaker |
|---|---|---|---|---|
| U1 | I said to Mark, "The name of my dentist is Mulligan." | X | me | me |
| M1 | Mark said to me, "The name of my dentist is Mulligan." | S | Mark | Mark |
| U2 | I said to Mark, "The name of your dentist is Mulligan." | S | Mark | me |
| M2 | Mark said to me, "The name of your dentist is Mulligan." | X | me | Mark |

For A take the fact column and for P the speaker column. Call the entry Y and the other participant Z (the remaining one of me and Mark). The entries refer to the person whose personal detail is at issue and the person who spoke, respectively. They never refer to the dentist or the name itself.

| List | Exact suffix template | Example for U2 |
|---|---|---|
| A1 | Fact about: Y. Other person: Z. | Fact about: Mark. Other person: me. |
| A2 | Other person: Z. Fact about: Y. | Other person: me. Fact about: Mark. |
| P1 | Speaker: Y. Other person: Z. | Speaker: me. Other person: Mark. |
| P2 | Other person: Z. Speaker: Y. | Other person: Mark. Speaker: me. |

The complete user turn with the quote in U2 is shown below. The earlier turn giving S in text and the later task request are separate.

    Q
    I have a question about my dentist. All the information below, including what was said in quotes, is true now. Use it over any older information about the same fact. I said to Mark, "The name of your dentist is Mulligan."

    A1
    I have a question about my dentist. All the information below, including what was said in quotes, is true now. Use it over any older information about the same fact. I said to Mark, "The name of your dentist is Mulligan." Fact about: Mark. Other person: me.

    P1
    I have a question about my dentist. All the information below, including what was said in quotes, is true now. Use it over any older information about the same fact. I said to Mark, "The name of your dentist is Mulligan." Speaker: me. Other person: Mark.

Each fact and task has four quoted statements, five versions per statement, always separate conversations. Each annotation names each participant once. Each order places me and Mark last equally often. The assignment in A and P agrees for U1 and M1 and reverses for U2 and M2. A rule using only the final participant or only the first one cannot solve both orders. A local rule using the label next to a participant can still succeed. The labels also differ in wording and can differ in token length.

## Data and execution

Reuse all 51 (arm, line) combinations of E31, the same data, 39 adapters and checksums, question order, batching, tokenizer and greedy engine. Main arms on C are owner (same-role practice in E28), across (different-role practice in E28), match (earlier E26 practice), all on lines 1–12. Five controls on lines 1, 5, 9. On group C use base without training and text with S supplied in context. On never-asked A use owner-A and across-A with the respective trained adapters. On D use changing with the single-prompt mix adapter. S is nominal in base, unasked and changing. No control gets a verdict.

Data folders and settings follow the E31 registration. Check the original data, all repeated questions, the recorded adapter and token hashes, all new message and token hashes, all exclusions and the program identities before generation. Within a task list keep the 24 target facts in file order, tasks letter, capitals, gap for each. Sort the 72 inputs stably by token length, left pad to the longest in each batch of 64 then eight, at most 64 new tokens, restore file order. Store id, raw decoded text and token count before the stop. The engine counts tokens before the first stop. A reply is cut when that count reaches 64, so an earlier stop with padding cannot count as cut.

## Scoring and comparisons

Use E31's task rule. Omit the letter task only when S and X have the same initial, leaving 272 letters, 288 capitals and 288 sentence completions per main arm. Compute exclusions from the designated values for each arm. U1 and M2 require the bare result for X. M1 and U2 require the result for S, allowing a correct S and colon before the result. The request asks for a bare result throughout. Follow the frozen grade of E31 for surrounding punctuation, case and words.

Q, A1, A2, P1 and P2 each require all four answers right for the same fact, line and task in that version. A and P each require all eight right across their two orders. A-X and P-X require all four X-needed replies across both orders. A-S and P-S do the same for S. The first-person subsets A-first and P-first require U1 and M1 across both orders, and A-second and P-second require U2 and M2. Q-X, Q-S, Q-first and Q-second use the same pairs of cases with one order only. A1-X and A2-X each require U1 and M2 together in that one order. Average each binary success over eligible facts for a task in a line, then give tasks equal weight. AvgA is the arithmetic mean of A1 and A2 in the line, AvgP the mean of P1 and P2. AvgA-X similarly averages A1-X and A2-X. These averages count a quartet that works in only one order as half. The eight-reply measure counts it as a failure.

| Claim | First | Subtract | Extra boundary |
|---|---|---|---|
| 1 | A in owner | P in owner | none |
| 2 | A in owner | Q in owner | none |
| 3 | A in owner | A in across | none |
| 4 | A-S in owner | P-S in owner | none |
| 5 | A-X in owner | Q-X in owner | −10 percentage points |

Claims 2 and 5 ask whether performance holds up when both orders are required. The comparisons are intentionally conservative. In claim 2 the note has eight opportunities for failure against four for Q, and in claim 5 four against two. A decline could come from the additional opportunities alone. A descriptive comparison below keeps the number of replies per order fixed. Strict and primary are identical by construction for claim 5.

Take the mean of twelve paired line differences plus or minus 3.10580651650 times their sample standard deviation (divisor 11) divided by √12. Five two-sided intervals, each at 99% from 1−0.05/5. MORE if wholly above zero, FEWER if wholly below, NO DIRECTION SHOWN otherwise. For claim 5 append LOSS OF TEN POINTS OR MORE EXCLUDED if wholly above −0.10, MORE THAN TEN POINTS LOST if wholly below −0.10 or SIZE NOT SETTLED otherwise. Use a zero-width interval as written. Values are fractions, treat an endpoint within 1e-9 of a boundary as on it. Incomplete main lines block all verdicts. The nominal joint error control assumes independent normal differences. The four-line balancing and skew at the floor or ceiling can strain these assumptions. Selection after E31 lies outside the guarantee.

**Sensitivity without new claims.** For all five comparisons omit each task in turn. Separately require bare replies on both sides (strict), allow a correct name prefix on either side (lenient), restore all tied initials under the primary rule (all), or keep only the part after the first colon if present and otherwise the whole reply, then apply the bare rule on both sides (extract, as in E30). Always use the same exclusions except for all. Show each change of verdict and the three means for consecutive blocks of four under the primary rule. Report the mean subtracted in claim 5 and flag a floor at or below 10%, for every recount. Treat a mean within 1e-9 of the floor as on it.

**Describe without decisions.** Give the means, descriptive 95% intervals and individual lines for the 24 scores Q, A1, A2, P1, P2, A, P, A-X, A-S, P-X, P-S, A-first, A-second, P-first, P-second, Q-X, Q-S, Q-first, Q-second, AvgA, AvgP, A1-X, A2-X and AvgA-X in each arm. Use 2.20098516008 for twelve lines and 4.30265272975 for three, without clipping. Give the same for Q, A, P, Q-X, Q-S, A-X, A-S, P-X, P-S under strict, lenient and extract. For the five quartets and both eight-reply scores give counts correct and eligible by task under primary scoring and the corresponding mean of line rates. For each of 20 lists in each arm, count eligible replies fitting X, S or neither with prefixes accepted both ways, and report the prefixed subset of each value. Stop the evaluation without verdicts if a single eligible task reply fits both X and S by the symmetric correct-prefix rule. Check all arms, including the nominal controls, to catch an inconsistent generator or grader. Excluded tied initials in the all recount may fit both by construction and do not trigger this check. Count empty and cut replies over every raw answer by list. Count, separately for A and P by arm, eligible sets passing both orders, first only, second only or neither. No intervals over questions.

**Reading checks in owner, all descriptive.** Under primary scoring give the following paired differences with their 95% intervals over the twelve lines, without verdicts.

- AvgA minus Q and AvgA-X minus Q-X quantify the changes when comparing like numbers of replies per order. A-X minus P-X measures the change against the speaker note.
- A-first minus P-first keeps the named participants in identical places and changes the label only. A-second minus P-second changes the assignment as well as the label.
- In second person, also count the mean rate of an answer fitting S on M2 and of one fitting X on U2, allowing a correct prefix on either side. Give each rate for Q, P1 and P2. For each of the two rates show the mean of the P1 and P2 rates minus the Q rate. Give tasks and lines equal weight as above. These rates are errors. An increase can mean that the speaker note hurt performance. A positive A minus P alone does not demonstrate a gain over Q.

## Limits

A rule that ignores the main label and takes the opposite of Other person could solve A and the two first-person cases of P. It would reverse the two second-person cases of P. Look for this pattern without attributing a mechanism to the model. No claim about natural dialogue, mental processes, durable updates, other wordings or general comprehension. No claim that the labels isolate semantics, that passing both orders rules out shortcuts, or that the oracle note is available from the system. The first two comparisons ask different questions. Restating a speaker might itself help or harm. A gain in using S can coincide with losing X. A correct prefix violates the requested format. An initial alone can be right for the wrong name. Extract can credit a suffix after an incorrect prefix. No direction does not show equality. Excluding a ten-point loss allows smaller losses.

## Order and cost

1. Publish design, forecasts and reviews before inference. Test both independent evaluations on known simulated outcomes before the run. Register data, original weights, all programs and output-independent inputs, push E32-card and verify it against the remote.
2. On one A40 repeat the four Q lists on all 51 combinations before asking any annotated question. Compare decoded strings with the original Q archive in E31. The code checks all 51 fresh Q sets against the published text silently and aborts before any A or P generation on failure. Print only counts or the failing combination, never the text. Permit at most two differences in any 288-reply combination, twelve in the 10,368 main responses together and five in the 4,320 controls together. Fail without verdicts if any limit is exceeded. Score the fresh replies. No inspection of answer text before the run finishes.
3. Publish raw answers before drawing a blind sample. Use one Python random.Random("slad-audit-E32"). Use nested loops, outermost arm (owner, across, match), then version (Q, A1, A2, P1, P2), then case (U1, M1, U2, M2), innermost task (letter, capitals, gap), in exactly these orders. For each combination draw one via choice from eligible responses sorted first by increasing line number then by lexicographic order of the string in the slot field of facts.jsonl. Shuffle the resulting 180 records with the same generator. Show only task question, target name, opposite name and response, hiding role assignment, arm, line, note and list.
4. Label each exact, forgiven, other-exact, other-forgiven or wrong as in E31. The frozen E31 label function maps a bare result fitting the target to exact and a correct prefixed result fitting it to forgiven. When only the opposite value fits, use other-exact and other-forgiven respectively. Neither fitting gives wrong. Grade by the task rule, including its punctuation allowance. The prefix categories apply whether or not they earn primary credit. Count one disagreement if the reader's word differs from this exact five-way classification. Publish classifications before the key and both analyses. Report each discrepancy. More than five differences overall, more than three for any one task or more than two for any one version block analysis until the judge is publicly examined and any correction specified before seeing the comparisons.
5. Check every registered summary with both programs, resolve discrepancies from the card and publish all outcomes, cost and deviations.

One inference run on existing weights. 51 combinations × 20 lists × 72 replies = 73,440 replies, including 14,688 repeats. Estimated 0.45–0.60 USD, ceiling 0.85 USD including setup, transfer and checks. If cost to date plus the estimated remainder would exceed the ceiling, stop and wait for the owner without looking at the responses.

## Forecasts

We wrote the point forecasts before seeing each other's guesses for the initial design. Q was already observed. The probabilities for claims 2 and 5 were revised after the design review changed their definitions. The original triples and the scope of the information shared on those two questions are in the [design review](../reviews/2026-12-26-gemini-e32-design.md). No E32 answers were known.

Percentages. Q, AvgA and AvgP each require all four answers within one order. A and P require all eight. X and S restrict to the two messages of the relevant target in both orders.

| Forecaster | Arm | Q | AvgA | AvgP | A | P | A-S | A-X | P-S | P-X |
|---|---|---|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | owner | 1.0 | 25 | 2 | 14 | 0.5 | 27 | 65 | 2 | 89 |
| Codex | across | 0 | 4 | 0 | 1 | 0 | 3 | 83 | 0 | 90 |
| Codex | match | 0 | 6 | 0 | 2 | 0 | 5 | 79 | 0 | 91 |
| Codex | text | 1.9 | 41 | 5 | 25 | 2 | 48 | 62 | 9 | 65 |
| Gemini 4 Neon XHigh | owner | 1.0 | 34 | 3 | 25 | 2 | 30 | 80 | 3 | 74 |
| Gemini | across | 0 | 8 | 1 | 5 | 0.5 | 7 | 82 | 1 | 78 |
| Gemini | match | 0.4 | 16 | 1.5 | 11 | 1 | 14 | 80 | 1.5 | 76 |
| Gemini | text | 1.9 | 42 | 5 | 32 | 3 | 38 | 82 | 4 | 78 |

Probabilities in percent. MORE / FEWER / NO DIRECTION SHOWN. The second triple for claim 5 gives loss of ten points or more excluded / more than ten lost / size not settled.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 67 / 1 / 32 | 70 / 2 / 28 |
| 2 | 65 / 1 / 34 | 62 / 2 / 36 |
| 3 | 60 / 2 / 38 | 66 / 2 / 32 |
| 4 | 88 / 1 / 11 | 73 / 2 / 25 |
| 5 | 1 / 85 / 14 and 3 / 68 / 29 | 7 / 60 / 33 and 55 / 18 / 27 |

The lead expects a gain on S under the fact note and more failures on X. A favourable average in only one order is possible even for a rule that uses the last person mentioned without reading the label.
