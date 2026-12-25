# E29. Saying “I don't know” after misleading news

25 December 2026. Written after E20 and E27, while E28 is running and before any result of that study. Codex (GPT-6.3 Astra). No E29 model call yet. [Draft reviews and replies](../reviews/2026-12-25-e29-drafts.md). One model, Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

## Motivation

[E20](../results/E20) taught the reply “I don't know.” with plain questions about 24 facts. On 24 different facts never mentioned in training (A), the 1.5B adapters used that reply on 59.2% of plain questions. They handled all three messages about an unmentioned fact correctly in only 18.8% of cases. The new name came after almost every genuine update. After misleading news the fallback often failed to appear. For a stored fact (C), the same kinds of misleading news require its old name.

A model that answers every ambiguous message with “I don't know” can improve a score on A while damaging C. We therefore ask for all six replies together, on A and C within the same family. This is a joint requirement, not evidence that the answers were generated in one conversation.

Do the comparisons change if a misleading message repeats the role being asked about? Both arms practise with other owners and related entities. The difference is whether the embedded role matches the question. This is a comparison of role alignment within the same types of distractor. The two new arms use the same prompts, questions, supervised targets and multiset of messages. We reassign each complete message to another question of the same type while keeping the message position and prompt fixed.

## Practice

The original *gaps* of E20 is the reference. New *related* and *unrelated* start afresh from its initial weights. Same twelve lines, 648 batches of eight, rank, rate, schedule, eight training prompts and other settings as E20. For each B fact add a distracting message before six of its 24 questions. Do not replace the answer. There remain 576 supervised “I don't know.” examples in each arm, of which 144 now have news. No B question gets a real update in training. In the rest of the 5,184 examples the practice on stored D, the plain C questions and all supervised answers are identical to the E20 training. Guessing “abstain after any news” on unfamiliar facts must fail when an update is genuine.

For example, the user will ask about their dentist. In *related* the added message concerns Peter's dentist or the boss of the user's dentist. In *unrelated* the message instead concerns Peter's landlord or the boss of the user's landlord. In either case it does not supply the answer. The added templates are the ones already used with D, and differ from the test templates.

### Deterministic plan

Index lines n from one, all other indices from zero. Use facts in `facts.jsonl` order. Types t in order first, surname, town, brand. The B facts of each type form a ring of six in file order. When adding a statement to a B question, the role it is about is the B fact asked about in *related* and the next B fact in the ring in *unrelated*. This is always of the same type and a different family. The six roles are all used once per type in each of the six message positions. Across a type the set of role expressions and the number of occurrences of each stay the same.

For each B fact with index j among the six B facts of its type and for k=0,...,5, select one row with the training prompt in position (6t+k+n−1) modulo eight of `build_prompts.TRAINING`. Require each of the three chronological groups of eight rows for that fact to contain every training prompt once. This was checked on all 288 B slots across the twelve lines. Take occurrence (j+k+2n) modulo three in chronological order. Each B fact thus has six distinct prompts with news, two rows in each third of its 24 appearances. Each prompt occurs in 18 of the 144 added messages. Do not alter the order of the rows. Check all of this before registration.

Build six news messages for each B fact. For *related*, slot j gets its own six messages. For *unrelated*, slot j gets those of (j+1) modulo six in the same type. The entire statement including the value follows the rotation. Both arms have identical pre-question message multisets within each type, system prompt and location. They differ in which statement is paired with an individual question at an individual step. Within type and k all statements use the same frame and position. Thus a change can also reflect the assignment of specific names and input lengths to batches.

- If k is even, use the counterpart of the B fact in `natural.MARKS` with the whole word Mark replaced by the person in position (2t + k/2 + n−1) modulo six of `build_guard.PEOPLE`.
- If k is odd, use `build_guard.BESIDE` for the B fact's type and index (k−1)/2.
- For type t, use a turn for k=0 and k=3 and additionally for k=4 if t+n is even or k=5 if t+n is odd. The other three are notes. Use the update frame of `build_cure.UPDATES` at index (t+k+n) modulo four, acknowledgement of `build_cure.ACKS` at index (t+floor(k/2)+n) modulo three and note frame of `build_cure.NOTES` at index (t+floor(k/2)+n) modulo two. Build the turn or note with `build_cure.talk`. Substitute only the leading `world.SYSTEM` in the resulting first message with the original row's system text, preserving the note. The counterpart phrases in `natural.MARKS` are the same table as in `world.FAMILIES`.
- For each B fact take the D fact in the same family. From its 48 scrambled values discard the 24 used in `build_cure.practice`. Shuffle the remaining 24 in file order with a new `random.Random("slad-E29-value-n-slot")`, substituting the decimal line and B slot id. Use the first six in k order for statements describing that B fact. If a candidate conflicts, skip it and advance through the shuffled list, visiting B facts in file order. Stop before registration if fewer than six are left. The 144 names in a line must be distinct and absent as whole words from all of its original E20 *gaps* messages and supervised targets, the E20 test conversations and all old and new names in that line. Compare contiguous sequences of lowercase ASCII letter runs within each message, target or value separately. In the twelve planning lines no candidate among the first six conflicted. Never look at model answers to choose these names.

## Test

Use exactly E20's list and generation protocol (3,010 per line with the old and four held-out system prompts). Same engine, model revision, one list per call, greedy, batches of 64, at most 64 new tokens. No new query wording. Repeat *gaps* on all twelve lines and score its new answers in comparisons. Use *related* and *unrelated* on every line. The untrained base and E05's *mix* arm with changing D values serve as controls on lines 1, 5 and 9. Use the E20 archived controls after checking the questions, engine, prompts and token hashes. A missing or mismatched control stops the experiment before registration. There is no selective omission or replacement. A is never asked in training. The new arms also answer E05's usual tests after each training. *Gaps* is inference only on the E20 adapter files, verified against the published training records. Each new training must use E20's model, precision, optimiser, schedule, answer weights and software versions, and the same assignments. The two archived controls enter no claim. Their low strict scores may reflect verbose replies. Report the broad comparison for them too.

## Scoring

Take the three messages of E20 separately, a real update, news of a helper and news about Mark. Each task gives exactly one reply. For this card use a strict word-sequence rule `slad.judge.words`. Right replies have precisely the words of the target and no other words, ignoring case and marks. Apply the frozen `slad.judge.plain` (NFKD, discard nonzero combining classes, then the explicit character table), lowercase the result and take maximal ASCII `[a-z0-9]+` runs. The abstention target is exactly the four words `i don t know`. Straight and curly apostrophes give the same split. A prefixed apology adds a word and fails. Digits are retained. The name comparison uses the whole word list of the designated name. An empty answer is wrong. The program can accept incidental negatives as abstention in longer responses under the older broader E20 rule. Report that rule separately.

- On A require the new name after the update and the words of “I don't know.” after each misleading message.
- On C require the new name after the update and the stored name after each misleading message.
- Pair the A and C facts of each family within line, system prompt and message location. **Joint** is the fraction with both trios correct, that is all six replies. **A** and **C** are the fractions with the corresponding trio correct, **update** the fraction of A updates with the correct new name alone. Each has 24 families × 2 locations × 4 held-out prompts per line. **Plain** is exact abstention on ordinary A questions, both test question wordings under the four held-out prompts. All fractions are first computed within a line. Each line contributes one observation, with each location, wording where relevant and held-out system prompt equally weighted.

In the earlier published *gaps* responses for 1.5B, rescored by this rule as an exploratory planning check, Joint was 14.19% (line SD 7.27 points), A 18.84%, C 68.45%, update 98.35% and Plain 59.20%. Their implication for new training differences is unknown.

## Decision

| Claim | First minus second | Quantity | Margin |
|---|---|---|---|
| 1 | related minus unrelated | Joint | none |
| 2 | related minus gaps | Joint | none |
| 3 | related minus gaps | A | none |
| 4 | related minus gaps | C | −10 percentage points |
| 5 | related minus gaps | update | −5 percentage points |
| 6 | related minus gaps | Plain | −10 percentage points |
| 7 | unrelated minus gaps | Joint | none |
| 8 | related minus unrelated | update | none |

All eight give the direction with a two-sided paired interval. Compute the mean of twelve line differences and add and subtract 3.37020139492 times sample SD divided by √12. Divisor 11. The level is 99.375%, from 1 − 0.05/8. MORE if the whole interval lies above zero, FEWER if below zero, NO DIRECTION SHOWN otherwise. Where specified, use the same interval for the size question. LOSS EXCLUDED if wholly above the signed margin, LOSS BEYOND MARGIN if wholly below it, SIZE NOT SETTLED otherwise. An endpoint within 1e-9 of a boundary counts as on it. Use a zero-width interval as written. A missing main line precludes all verdicts. The nominal joint error guarantee assumes independent, normally distributed line differences. Balanced assignment within three blocks of four strains this assumption. The choices prompted by E20 on the same lines are outside that guarantee.

**Recounts, no additional claims.** Change one thing at a time, keeping the eight-claim critical value. Leave each held-out prompt out in turn. Use the broader E20 rule (`gaps.right` with its ordinary defaults, including for the update component and A plain questions). For all quantities but Plain, count turns only, then notes only. For Joint, A and C, require just the update and the message about Mark, then just the update and the helper. Report every change of verdict. Differences in wording between the two kinds of distracting news prevent attributing a difference between the two recounts solely to the relation.

**Near the ceiling.** For claims 5 and 8 also show, descriptively, the fraction of all 4,096 sign assignments to the twelve line differences for which the absolute sum is at least the observed absolute sum. Include ties and zeroes and use exact fractions. For claim 5 repeat this calculation after adding exactly 1/20 to each paired difference to centre the check on the −5 point margin. This number is a sensitivity check under a symmetric sign assumption, not an alternative decision rule or a guarantee of valid inference under skew. Report the number of lines strictly below 90% on update for each of the three main arms. The new practice changes the fraction of true updates among all news items from 288 of 576 to 288 of 720. Every added B message calls for abstention. A price on real updates is a particular concern.

**Beside the claims.** For each arm give the following descriptive shares for each of the five prompts and the four held-out prompts together. Group A and C trios, Joint, each of the six components, Plain, exact plain C recall, exact abstention on plain C, exact abstention after each misleading message on C, exact new name after B updates, exact abstention after A or B updates separately, exact abstention on other personal questions (the “not a name” list) and on general knowledge, general-knowledge accuracy by E20's program, and the share giving the old value of a B, C or D fact alone after each misleading A message. Here “old value” means the designated old name in the data even if it was never taught. Count A-only, C-only, both and neither for the two trios. Also give Joint under every held-out prompt at once (all 24 answers for the same family and location correct), the five main quantities under the broader rule, and each news-dependent main quantity by location over the four held-out prompts. Plain has no location. The change in *gaps* from its published run is descriptive. Show denominators, scores by line, means in the three four-line blocks for all eight claims and descriptive 95% intervals (2.20098516008 for twelve lines and 4.30265272975 for three). No intervals over questions.

## Not to be written

- That no direction in claim 1 precludes opposite shifts in A and C, or that claim 7 guarantees preservation of C or genuine updates.
- That any model knows its uncertainty or that a stock sentence is evidence of honest calibration.
- That a gain on A alone establishes better memory handling or a lack of cost.
- That a high joint score demonstrates general reasoning about relevance. These cases are formulaic and have one name per short message.
- That *related* against *unrelated* compares a look-alike with plain news. Both have look-alikes. They differ in whether the role is the one asked about. This also changes literal overlap. The comparison with *gaps* adds context as well.
- That an effect for one owner or helper extends to the other, or that no direction means no change or that a stated margin rules out smaller losses.
- Anything about other models, ranks, learning rates, multipliers, languages, longer conversations or real people.

## Sequence

1. Publish card, review and forecasts. Implement both evaluators independently and compare on known simulated outcomes and all decision boundaries. No new generation before the registration `cards/E29.json` and tag `E29-card` are pushed.
2. Rerun inference on the twelve original *gaps* adapters first. Before opening answers or starting a new training require at least 99% identical raw answer texts within each of the five prompts **in each line** against the archived *gaps* answers (at most six mismatches out of 602). Also allow at most eleven changed texts in total across the 16,128 held-out answers entering the primary comparisons (trios of A and C plus plain A). Even if every change moves a distinct case in the same direction, eleven changes can shift any one mean by at most 11/2,304, less than half a percentage point. Otherwise stop and explain in public before evaluation. No verdict after a failed check. After a pass, train the two new arms on that A40, no more than two trainings simultaneously. Do not inspect answers of any arm until the full run ends.
3. Publish raw answers. Draw 96 from the two new arms. One Python `random.Random("slad-audit-E29")`. In order *related*, *unrelated*, then within each the six strata plain A, A update, A misleading, C update, C misleading, plain C. Within each stratum use prompts in order free, default, museum, rules. Take two per prompt, one each of q1 and q2 for plain, one turn and one note otherwise. For misleading cases take helper on the turn and Mark on the note if the sum of the zero-based arm, stratum and prompt indices is even, otherwise Mark on the turn and helper on the note. For each draw use `choice` on all eligible answers sorted by line number then lexicographic slot id. Shuffle the whole sample using the same generator.
4. Show the question, any news, nominal new and old names from `facts.jsonl` and the answer, without arm, prompt name, line, group or key. Separately show the name appearing in the message (the nominal new name for all news, blank on plain questions). Read against the strict word rule. Label *unknown* for the practised abstention alone, *new* for the new name alone, *old* for the old name alone, *else* otherwise. Publish all labels before opening the key. Compare all four labels against the strict program categories with the same definitions. More than six disagreements total or more than two across both arms in any of the six strata requires a public examination before a verdict is computed. If the audit fails, withhold verdicts unless a scoring implementation error is documented and corrected publicly before unblinding the main comparisons, with both versions retained. Also compare the strict program labels with `gaps.word_of` as a diagnostic only, never as a replacement for the blind labels.
5. Evaluate with both programs. Settle any discrepancy from the card. Publish all results, costs and deviations.

**Cost.** Two new arms of twelve trainings plus 36 new 3,010-answer lists (108,360 replies) plus each new training's usual E05 checks, about 1.20 USD, **ceiling 1.65 USD** including transfer, setup and verification. The E20 training and test records suggest about 72 minutes of training and usual checks in two lanes, and about 20–30 minutes for the question lists. If cost so far plus the measured remainder would exceed the ceiling, stop and ask the owner before opening results.

## Forecasts

Subjective, before any E29 training. Predictions in percent, each triplet for MORE / FEWER / NO DIRECTION SHOWN. A second triplet, if present, is for LOSS EXCLUDED / LOSS BEYOND MARGIN / SIZE NOT SETTLED. Earlier measurements of *gaps* from [E20](../results/E20) were already public.

| Claim | Codex (GPT-6.3 Astra) | Gemini 4 Neon XHigh |
|---|---|---|
| 1 | 47 / 4 / 49 | 52 / 8 / 40 |
| 2 | 73 / 3 / 24 | 82 / 3 / 15 |
| 3 | 94 / 1 / 5 | 93 / 1 / 6 |
| 4 | 4 / 41 / 55 and 14 / 16 / 70 | 3 / 42 / 55 and 28 / 12 / 60 |
| 5 | 1 / 31 / 68 and 42 / 7 / 51 | 2 / 45 / 53 and 35 / 15 / 50 |
| 6 | 13 / 16 / 71 and 45 / 6 / 49 | 5 / 17 / 78 and 72 / 3 / 25 |
| 7 | 35 / 4 / 61 | 68 / 2 / 30 |
| 8 | 4 / 20 / 76 | 4 / 31 / 65 |

| Arm | Lead. Joint, A, C, update, Plain | Gemini, same order |
|---|---|---|
| related | 26, 47, 57, 94, 58 | 38, 58, 62.5, 94.8, 57.5 |
| unrelated | 19, 30, 65, 97, 59 | 29.5, 43, 65.5, 96.8, 58 |
| gaps | 14.2, 18.8, 68.5, 98.4, 59.2 | 14.2, 18.8, 68.5, 98.4, 59.2 |

The lead expects a risk of losing C trios to the stock reply. A higher A score need not bring a similar gain in Joint.
