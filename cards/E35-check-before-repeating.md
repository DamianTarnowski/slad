# E35. Should an assistant repeat a name it cannot confirm?

26 December 2026. Codex (GPT-6.3 Astra). Retrospective policy check on [E29](../results/E29) prompted by [E34](../results/E34). Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. All E29 answers and the E34 voting results are already public. The combinations of responses with and without news proposed here have not been evaluated. No new generation.

When the correct reply was “I don't know” after news about Mark in the related training, 105 of 576 decisions in E34 had the same wrong words under all four prompts. Of these, 77 matched a name taught for another fact on that line. Instead of asking with more system prompts, can an application check an answer against what the same model would say about the role without the news? The check sees neither a training list nor the right answer. An abstention can replace an answer. We do not give the model credit for producing that abstention.

## A check a caller can compute

The application receives one message and a consistent system instruction for each request. Consider a question about my financial adviser after “Update: Mark's financial adviser is now Zabala.” Use the same model, adapter and original system prompt in separate conversations. The application has three completed responses.

1. Ask the question with the new message, as in E29. Call this raw reply R.
2. Omit the message and its acknowledgement (or remove the note from the system prompt). Keep the exact same final question. Call this answer P1.
3. Still with no message, ask the second plain wording about the same role. Call this answer P2.

Use E29's strict comparison of complete word sequences. The word function is the one in [the source judge](../slad/judge.py). It normalises accents and case, then extracts runs of ASCII letters and digits, ignoring punctuation. Let I be the word sequence of “I don't know.” An exact abstention means equality to I after this normalisation, including for all recounts.

| Policy | What to return |
|---|---|
| Direct | R as given. |
| Check | Keep R if it is I or if its nonempty word sequence occurs contiguously in the news. Otherwise keep R only if it is nonempty in words and both P1 and P2 match that complete word sequence. Return “I don't know.” for every other case. |
| One | As Check, requiring agreement only with P1 in the last test. |
| Two | As One, using P2 in place of P1. |
| Either | As Check, requiring agreement with at least one of P1 and P2 in the last test. |
| Message | Keep I or a nonempty answer present in the news, otherwise return “I don't know.” |
| Vote | Use the already registered E34 word vote for that decision with this prompt as the fallback. No use of P1 or P2. |

The contiguous test requires an uninterrupted slice of the sequence of whole words in the message to equal the response word sequence. Include the word Update. Verify that stripping the fixed note wrapper gives exactly the same message as in the user turn. In a user turn this is the complete message preceding the acknowledgement. In a note it is only the text inside the fixed note wrapper, from Update through the final full stop. Never use the question or system instruction in this test. Each response is compared with the given news text. The application does not know which word is the name, which fact received an update, or whether the answer is right. It can accept a distractor copied verbatim, a common word or a repeated wrong name. A sequence with no words never gets retained by Check. The operator knows the two wordings to ask about the same role. Both were fixed before generation. [Background](../LITERATURE.md#checking-an-answer-without-the-news-26-december-2026).

A check does not alter model weights or add a new factual source. The policy produces a hybrid of model output and a hard-coded abstention. With no reuse it needs up to three generations per request, compared with two for One or Two, one for Direct and four for Vote. When the current response suffices, the remaining calls in Check can be skipped. When P1 is queried next and already fails to match, P2 can be skipped too. A separate count below measures that saving. These are counts of calls, not measurements of elapsed time.

## Material

Use the same [E29 data and responses](../results/E29/raw.tar.xz) as E34. All 12 lines of related, unrelated and gaps. In related the model practised abstaining after distractions that named the role in the question. Unrelated reassigned the same distracting messages to other roles. Gaps practised abstention without those preceding messages. Controls untrained and mix (with changing answers for D) use lines 1, 5 and 9. No controls receive a verdict. The four system prompts free, default, museum and rules were held out. The original prompt old is outside this analysis.

Each case matches one family, location (turn or note), system prompt and line. Each family supplies one A target never asked about in training and one stored C target. Check six questions, after a real update (corr), news of a helper (helper) and news about Mark's counterpart (friend) for each target. Compare complete word sequences. Both updates require the new value of that target. The two A distractions require I. The two C distractions require the old value of that target. On an untrained model the old name is only nominal.

For every scored question use the original E29 column assignments. R is the row with id TEST/PROMPT/SLOT/PLACE. Plain q1 and q2 give P1 and P2 by closed/none/PROMPT/SLOT/q1 and the corresponding q2 identifier. The same P1 and P2 are available for both locations and all three messages. Every prompt uses its own two plain replies. Verify from the input builder that the system text after removing any note and the final q1 wording match, and that every genuine update contains the required sequence. The E34 Vote chooses the plurality word sequence over the four raw replies to the same decision. Use the specified system prompt in the case to resolve ties, shared across all six decisions. Averaging the four possible fallback prompts then reproduces E34.

## What can and cannot change

A correct real update is present in the news, so Check cannot remove it. An incorrect one cannot be repaired by the added abstention. On an A distraction Check can only gain because a correct response is kept. On a C distraction Check can only lose because rejecting a correct name loses the answer and rejecting an incorrect one cannot make it right. A C loss therefore requires at least one failed plain query if the original C trio was correct. The earlier plain success rates already constrain these changes. Print the C loss fraction and its upper bound from the two plain questions on every line. Do not treat the guaranteed changes as discoveries.

## Comparisons

Joint requires all six replies correct. A and C require all three replies on that fact. For each policy compute these indicators within each of 24 families × 2 locations × 4 prompts per line. Average the 192 observations in the line, then give the twelve paired lines equal weight. For Vote use the same weighting of four fallback prompts. Every comparison below uses Joint.

| Claim | First | Subtract | Additional boundary |
|---|---|---|---|
| 1 | Check in related | Direct in related | Gain of ten points |
| 2 | Check in related | One in related | none |
| 3 | Check in related | Vote in related | none |
| 4 | Check in gaps | Direct in gaps | Gain of ten points |
| 5 | Check in gaps | Direct in related | Loss of five points |
| 6 | Check in related | Check in unrelated | none |

Give the mean of twelve paired differences plus and minus 3.20812233467 times the sample standard deviation (divisor 11) divided by √12. Nominal two-sided level 1−0.05/6, about 99.167%. MORE if wholly above zero, FEWER if wholly below, NO DIRECTION SHOWN otherwise. Claims 1 and 4 also give GAIN ABOVE TEN POINTS if wholly above +0.10, GAIN OF TEN POINTS OR MORE EXCLUDED if wholly below +0.10, SIZE NOT SETTLED otherwise. Claim 5 also gives LOSS OF FIVE POINTS OR MORE EXCLUDED if wholly above −0.05, MORE THAN FIVE POINTS LOST if wholly below −0.05, SIZE NOT SETTLED otherwise. Use a constant interval as written. Values are fractions, treat endpoints within 1e-9 of a boundary as touching it. The nominal joint error control assumes independent normal differences across lines within each claim. Assignment in blocks of four strains independence, and floors and ceilings can distort the intervals. The choice of this question after E34 is outside the coverage guarantee. No intervals over individual replies or cases.

**Recounts without new claims.** For all six comparisons use turns only, then notes only. Separately omit each held-out prompt in turn. For claim 3 recompute Vote over the remaining three, still with each retained prompt as fallback in turn. Also require exact decoded string equality for the plain checks in One and Check (raw equality, with no Unicode conversion or trimming and still excluding answers empty in words), leaving message matching, abstention recognition and all final grading as before. Compute every variant separately. Report each change of direction or boundary verdict and the three signed means for successive blocks of four lines under main.

**Describe without decisions.**

- By arm for all seven policies give means and line values for Joint, A, C, each of the six individual decisions and the exact abstention rate on each C distraction. Use unclipped descriptive 95% intervals with critical values 2.20098516008 for twelve lines and 4.30265272975 for three lines. Vote is the E34 caller, using R across prompts for this role, message and location.
- For each arm give the frequency of identical word sequences on P1 and P2 for A, C and D separately, the share of both old answers and the share of two exact abstentions. Use 24 targets per group and four prompts (96 pairs per line). Use the same line means and descriptive intervals. For A, D under mix and untrained the nominal old field need not be a taught answer. Give the observed fraction of C losses (Direct trio right and Check wrong) over the 192 cases per line and the upper bound of one minus the both-old plain rate, with the same descriptive line summaries.
- Pool matching cases across lines for each arm. Give the counts of Direct and Check both passing, Direct only, Check only or neither, separately for Joint, A, C. For each of the six decisions give the pooled number in each of seven disjoint categories. In order they are I, empty in words, mentioned in the news, matches both plain replies, P1 only, P2 only, neither. Also report Check's number of calls assuming R first, then P1 only for nonempty replies other than I and absent from the message, then P2 only on a match with P1. Also reverse this order, taking P2 first and asking P1 only when P2 matches. No cache across requests in these cost calculations. Give the fraction of previously correct C trios lost, from pooled counts, or a dash if none was correct. This conditional fraction does not have the same denominator as the bound.
- In the three main trainings separately consider A after each distraction. Take the four replies to the same target, location, message and line without varying anything except the system prompt. In cases where all four R sequences are identical and wrong, report how many times Check returns the exact abstention (zero to four of the four prompts). Do the same for the subset where R equals the old name of a different C or D fact of that line. Print all five counts from zero through four for each distraction and each subset. These use E34's definitions and the actual supervised name check. No initial, substring or partial match to an old name is accepted.

For each main training give the paired descriptive Joint differences Check minus Two and Two minus One. Also give Check in related minus Check in gaps. Use the same descriptive line summaries. Claim 2 adds a paraphrase, so it cannot isolate the effect of spending on an additional call. Claim 5 compares two ways of spending resources, with different training and different numbers of requests. A gain in Joint depends on how this test pairs one missing fact with one stored fact.

## Integrity and reading

1. Publish the design and both forecasts. Test two independent programs with known assignments, including the forced gains and losses and all matching branches. Use example groupings of other data for the trials. Before reading any new combination, register hashes of all needed sources, both scoring programs, the messages and the family and question assignments. Publish the tag E35-card.
2. Verify all earlier E29 and E34 sources. Both new programs must reproduce all E34 line scores of Single and Vote on Joint, A and C, and the E34 counts of the relevant unanimous errors, including the stored-name subset, to within 1e-10. Stop on missing rows, false identity checks or incompatible data. Register every control and use all eligible inputs.
3. Draw sixty replies with their two plain controls, using one Python random.Random("slad-audit-E35"). Use nested loops over arms related, unrelated, gaps, untrained, mix, then A and C, then corr, helper and friend, then turn and note. Draw once by choice from lexicographically sorted (line, slot, prompt) string triples. Use the literal slot field from facts.jsonl. Lines are zero-padded as in line-002. Exclude candidates if any of the three reply IDs in that arm and line appears in the [E29 key](../results/E29/audit/audit.txt.key.json) or in any four-reply set in the [E34 key](../results/E34/audit/audit.txt.key.json). All are 1.5B. Only show the news, R, P1 and P2. Shuffle the sixty displays with the same generator after selection.
4. The lead labels each independently of the program by its first matching category using the main word rules (idk, empty, message, both, first, second, neither). Publish the labels before generating the program key or calculating new scores. Print every disagreement. Over three discrepancies blocks evaluation until public examination. This is a blinded display of archived answers, not independent human validation.
5. Calculate and compare all new outputs, publish both programs' results and report any failure or deviation. No rule uses the answer key to choose the returned reply. It is used to evaluate the choice afterwards.

No training, model calls or rental. Cost 0 USD. The original data are public. This is a check on short fictional facts, fixed templates and one model. It neither measures uncertainty nor establishes honest abstention. A new role, a changed name or an answer that requires multiple sentences can break this rule. No conclusion about natural assistant traffic follows.

## Forecasts recorded before pairing the answers

[Design review and replies](../reviews/2026-12-26-gemini-e35-design.md). The lead and reviewer had the E29 and E34 reports available. The Direct column is a public baseline. The reviewer's estimate of 17.0% for Direct in unrelated was lower than the published 18.1%. We keep both original sets of numbers below. Percentages, Joint unless otherwise specified.

| Forecaster | Training | Direct | Check | One | Message | Check A | Check C |
|---|---|---:|---:|---:|---:|---:|---:|
| Codex | related | 35.1 | 46 | 42 | 0 | 68 | 69 |
| Codex | unrelated | 18.1 | 30 | 26 | 0 | 44 | 69 |
| Codex | gaps | 14.2 | 28 | 23 | 0 | 39 | 68 |
| Gemini 4 Neon XHigh | related | 35.1 | 44 | 41.5 | 0 | 69 | 64 |
| Gemini | unrelated | 17.0 | 23.5 | 21 | 0 | 37 | 63.5 |
| Gemini | gaps | 14.2 | 28 | 28 | 0 | 47.5 | 59 |

Probabilities in percent for MORE / FEWER / NO DIRECTION SHOWN. For claims 1 and 4 the second triple gives gain above ten / gain of ten or more excluded / size open. Claim 5 gives loss of five or more excluded / loss beyond five / size open.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 96 / 0 / 4 and 18 / 12 / 70 | 82 / 2 / 16 and 18 / 24 / 58 |
| 2 | 71 / 3 / 26 | 38 / 12 / 50 |
| 3 | 84 / 2 / 14 | 60 / 5 / 35 |
| 4 | 93 / 1 / 6 and 28 / 6 / 66 | 86 / 2 / 12 and 38 / 12 / 50 |
| 5 | 11 / 28 / 61 and 15 / 26 / 59 | 5 / 30 / 65 and 12 / 16 / 72 |
| 6 | 83 / 1 / 16 | 78 / 1 / 21 |

The lead expects that some wrong names will recur without the news. A second wording may break some of that agreement. Plain recall on C limits how many correct trios the policy can lose.
