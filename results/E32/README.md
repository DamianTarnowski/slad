# E32. Can a note identify whose fact changed?

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Registered design](../../cards/E32-a-note-about-whom.md) · [Input hashes](../../cards/E32.json) · [All tables](details.md) · [Raw answers](raw.tar.xz)

**The note about the person helped on one narrower measure. A gain on the complete task remains uncertain.** In owner, after practice with the same role belonging to a different person, the model got every reply right in both field orders on 52 of 848 eligible sets with the fact note and eight with the speaker note. Weighting tasks and lines equally gives 6.0% and 0.9%. The difference was +5.09 percentage points (99% interval −0.20 to +10.38). This does not resolve the direction. The comparison with a bare quotation and the comparison with different-role training were inconclusive too.

For the four replies requiring the **stored name**, the two-order rate was 7.1% with the fact note and 1.3% with the speaker note. The difference was +5.79 points (+0.17 to +11.40). The direction became uncertain without the capitals task or when tied initials were included. It also disappeared with the requested bare format enforced. No set passed all four stored replies without a prefix under either note in owner.

**Most responses matching the stored value still included extra text.** Each version had 1,696 eligible replies requiring the old value, two per fact and task. Without a note 73 matched the stored value, including 72 with a name before the colon. With the fact field first the counts were 400 and 386. With that field second they were 320 and 302. A correct prefix earns credit only on this side of the main grade. More responses also matched neither name, from 176 without a note to 435 and 408 in the two orders. These are counts of individual replies, not the number of cases passing both orders.

In a [later breakdown](changes.md), 1,447 wrong replies matched the quoted value on those stored cases without a note. With the fact field first, 858 of these still matched the quote, 271 matched the stored value and 318 matched neither. With the fact field second, the counts were 962, 203 and 282. Thus, among the answers that stopped matching the wrong name, more failed both matches than recovered the required one. A word or initial match describes the output only. Of the 52 successful sets with the fact note, four already passed with the quotation alone. Five sets passed only the quotation in that pairing.

**On real changes**, 93.3% passed all four new-value replies with the fact note, against 95.0% passing the two without a note. The difference of −1.74 points (−3.66 to +0.19) excludes a loss of ten points or more. Smaller losses remain possible. Giving the two field orders equal weight instead of demanding that both succeed, the descriptive change on the new-value pair was −1.10 points (95% interval −2.14 to −0.06).

Comparing the mean of the two fact-note quartet rates with the single unannotated quartet gave +6.84 points descriptively (95% interval +1.72 to +11.96). This is a different question from passing both field orders. The fact note worked only in order 1 on 26 sets and only in order 2 on six. The model was given the correct referent by construction. An application would have to resolve it before it could write the note.

## How much depended on the case?

The stored-side gain over the speaker note was +7.99, +5.56 and +3.82 points in the three consecutive blocks of four lines. Without sentence completion its lower endpoint was only +0.01 points. Lines 6, 8, 9 and 11 gave no complete owner success with the fact note, even on the stored side alone. The 52 complete successes comprised four initials, sixteen capitalisations and 32 sentence completions.

The [descriptive checks](details.md#reading-checks-on-owner) compare the two notes separately for the two different grammatical persons. The fact note led by 8.01 points on first person (95% interval 2.21 to 13.81) and 17.52 on second person (11.10 to 23.95). For first person both notes place the same participants in the same positions. In second person, the assignments also change. The new-value rate under the fact note was 0.93 points below the speaker note (−1.79 to −0.06).

We did not see a general reversal of the second-person cases with the speaker note. When Mark said “your”, the wrong stored value never matched under Q or either speaker order. When the user said “your”, the wrong new value already matched 79.47% of the time without a note. The mean change under the two speaker orders was −0.78 points (−3.18 to +1.63). These checks cannot identify how the model used the fields.

In the three-line text control the old value was supplied in the conversation. The fact-note rate was 17.5% for all eight replies and 52.4% on the stored side. Both held under the bare-only rule. In owner-A, where the model was never taught that fact, the count matching neither value when the user said “your” was 25 without a note and 121 and 98 under the two fact-note orders. The controls have no verdict.

No change to the card or training. No replies were empty and 23 reached the output limit. The paired breakdown was added after the decisions. The 39 existing adapters passed the checksum checks and all repeated answers matched before the new questions were asked. The lead classified the blinded sample before seeing the program key. There was no independent human reading. One A40, about 0.53 USD including temporary storage.

## How to read the test

Q repeats the four speaker-first conversations of [E31](../E31). The user and Mark each say something about themselves or the listener. Only two conversations give a real update to the user's fact (X). The other two call for the stored result (S). A correct name and colon may precede S despite the request for a bare result.

A note names both participants after the original quote. A identifies the person the information is about. P identifies the speaker. Order 1 puts that field first and order 2 puts it last. Each order needs all four replies. A or P alone means that all eight must pass. A-S, P-S, A-X and P-X require the four responses of one target type across both orders.

![Complete sets and answers for each target separately](note.svg)

The owner adapters practised with the same role belonging to a different person. Across used another role. Match is the earlier practice of E26. Text supplies the old value to the untrained model. The first three arms each use twelve lines. Five controls use lines 1, 5 and 9. Base has no adapter. Owner-A and across-A ask about never-taught roles. Changing uses a training with varying names. In those four controls S is nominal. In text the old name is in the conversation.

| Arm | Q | A1 | A2 | P1 | P2 | A | P | A-S | P-S | A-X | P-X |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| owner | 1.0% | 9.0% | 6.7% | 1.5% | 1.0% | 6.0% | 0.9% | 7.1% | 1.3% | 93.3% | 94.2% |
| across | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 95.0% | 95.0% |
| match | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 94.4% | 94.4% |
| base | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 96.3% | 96.3% |
| text | 1.9% | 21.3% | 25.3% | 5.7% | 3.8% | 17.5% | 1.4% | 52.4% | 31.1% | 60.0% | 58.7% |
| owner-A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 93.1% | 93.5% |
| across-A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 94.4% | 94.9% |
| changing | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 76.1% | 79.5% |

## Output rules for Q and the two-order tests

Strict requires bare answers. Lenient accepts a correct name prefix for both targets. Extract removes a prefix without consulting the answer key. A correct suffix can survive an incorrect prefix.

| Arm | Set | main | strict | lenient | extract |
| --- | --- | --- | --- | --- | --- |
| owner | Q | 1.0% | 0.0% | 1.0% | 1.0% |
| owner | A | 6.0% | 0.0% | 6.0% | 6.3% |
| owner | P | 0.9% | 0.0% | 0.9% | 0.9% |
| across | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| across | A | 0.0% | 0.0% | 0.0% | 0.0% |
| across | P | 0.0% | 0.0% | 0.0% | 0.0% |
| match | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| match | A | 0.0% | 0.0% | 0.0% | 0.0% |
| match | P | 0.0% | 0.0% | 0.0% | 0.0% |
| base | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| base | A | 0.0% | 0.0% | 0.0% | 0.0% |
| base | P | 0.0% | 0.0% | 0.0% | 0.0% |
| text | Q | 1.9% | 1.9% | 1.9% | 1.9% |
| text | A | 17.5% | 17.5% | 17.5% | 17.5% |
| text | P | 1.4% | 1.4% | 1.4% | 1.4% |
| owner-A | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| owner-A | A | 0.0% | 0.0% | 0.0% | 0.0% |
| owner-A | P | 0.0% | 0.0% | 0.0% | 0.0% |
| across-A | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| across-A | A | 0.0% | 0.0% | 0.0% | 0.0% |
| across-A | P | 0.0% | 0.0% | 0.0% | 0.0% |
| changing | Q | 0.0% | 0.0% | 0.0% | 0.0% |
| changing | A | 0.0% | 0.0% | 0.0% | 0.0% |
| changing | P | 0.0% | 0.0% | 0.0% | 0.0% |

## Five registered decisions

The five registered 99% intervals assume independent, normally distributed paired line differences. The assignment in blocks of four strains independence. Near a floor or ceiling, differences can be skewed. Choosing these tests after E31 is outside the nominal joint coverage guarantee. The other intervals are descriptive at 95%. None is clipped.

Percentage points, first minus second. Claims 2 and 5 require twice as many correct replies for the fact note as for Q. See the [reading checks](details.md#reading-checks-on-owner) for comparisons requiring equal numbers of replies per order. Strict leaves claim 5 unchanged because both sides already require bare X.

| Claim | Comparison | Mean and 99% interval | Verdict |
| --- | --- | --- | --- |
| 1 | A versus P, owner | +5.09 (-0.20 to +10.38) | NO DIRECTION SHOWN |
| 2 | A versus Q, owner | +4.98 (-1.45 to +11.40) | NO DIRECTION SHOWN |
| 3 | A, owner versus across | +6.02 (-0.51 to +12.55) | NO DIRECTION SHOWN |
| 4 | Stored in A versus P, owner | +5.79 (+0.17 to +11.40) | MORE |
| 5 | New in A versus Q, owner | -1.74 (-3.66 to +0.19) | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |

[Recounts, floor flags, blocks, counts and line scores](details.md)

## Checks

The ambiguity check passed. Across all arms, none of 72,040 eligible replies matched both values when a correct prefix was allowed on either side.

Repeated 14,688 Q answers before generating any annotation. Text changes on main arms 0 of 10,368, on controls 0 of 4,320. Total generation including the repeat was 73,440 replies.

The lead and the program agreed on 180 of 180 labels.

Two programs agreed on all 7,898 entries. [Primary](note.json) · [Second](second.json) · [Comparison](compare.txt) · [Replay](machine.json) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Run logs](log) · [Reproduction](../../docs/check.md)

## Limits

A rule that ignores the main label and takes the opposite of Other person could solve A and the two first-person cases of P. It would reverse the two second-person cases of P. The observed pattern does not establish that the model used this shortcut. No claim about natural dialogue, mental processes, durable updates, other wordings or general comprehension. No claim that the labels isolate semantics, that passing both orders rules out shortcuts, or that the oracle note is available from the system. The first two comparisons ask different questions. Restating a speaker might itself help or harm. A gain in using S can coincide with losing X. A correct prefix violates the requested format. An initial alone can be right for the wrong name. Extract can credit a suffix after an incorrect prefix. No direction does not show equality. Excluding a ten-point loss allows smaller losses.

## Forecasts

We wrote the point forecasts before seeing each other's guesses for the initial design. Q was already observed. The probabilities for claims 2 and 5 were revised after the design review changed their definitions. The original triples and the scope of the information shared on those two questions are in the [design review](../../reviews/2026-12-26-gemini-e32-design.md). No E32 answers were known.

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
