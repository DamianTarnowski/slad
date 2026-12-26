# E33. Which facts worked in all eighteen conversations?

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Plan](../../cards/E33-the-same-fact.md) · [Source hashes](../../cards/E33.json) · [E27 raw answers](../E27/raw.tar.xz) · [All tables](details.md)

**Successes on different tasks tended to involve the same facts.** This is a retrospective analysis of [E27](../E27). Nominal 98.75% paired intervals use twelve training lines. Blocking constrains independence, several rates are near zero and the interval calculation does not cover the choice of question after seeing the earlier results. In the 3B model after expanded practice, 110 of 272 eligible targets passed all eighteen separate conversations. Earlier practice passed 11. In 1.5B the counts were 31 and nine. A correct stored name and colon could precede the result. Requiring every requested result bare left **zero complete targets in all four main conditions**.

**How many facts?** Each target is one role with a particular pair of names on one training line. Of 96 roles, 81 had different initials on all three lines in which they were tested as stored facts. With expanded practice, 11 of those 81 roles passed the entire test on all three lines in 3B and two did in 1.5B. The [later count](changes.md) matches the same targets across trainings. In 3B, eight passed both, three passed only earlier practice and 102 passed only expanded practice. In 1.5B only one passed both. Eight of the nine earlier successes failed under expanded practice and 30 new ones appeared. These are counts of overlapping observations on the same twelve lines.

**The 3B difference.** With equal weights for the twelve lines, the mean full rate in 3B was 40.41% after expanded practice and 4.00% after earlier practice, a difference of +36.41 percentage points (98.75% paired interval +31.70 to +41.13). Every line favoured expanded practice. Across the six real changes the rate for getting all six right fell from 84.0% to 69.7%. Across the twelve distractions the rate for getting all twelve right rose from 4.0% to 55.1%. These components describe different sets of answers and have no separate verdict.

**What looked different in 1.5B.** The 1.5B rates were 11.35% and 3.28%, a gain of 8.07 points (+2.54 to +13.59). Expanded practice had more complete successes in ten lines and tied in two. In [E27](../E27) its mean for *one task at a time* with descriptions and a different-family distraction was 35.5%, against 38.2% with earlier practice. That comparison was inconclusive. For the same description pair, now requiring all three tasks on a common eligible target, the respective descriptive means were 20.3% and 15.2%. The eighteen-reply test also adds the literal wording and within-family distraction. The tests ask different questions.

In 1.5B the rate of getting all six real changes right fell from 69.6% to 27.0%, while the rate of getting all twelve distractions right rose from 8.3% to 46.9%. Of the separate task checks, the largest gain was on all six sentence completions (21.8% to 33.5%). Omitting sentence completion left the 1.5B practice difference unresolved (+6.02 points, −0.13 to +12.17). In 3B the difference without sentence completion was +39.36 points, positive on all twelve lines. Expanded practice changed some sentence frames as well as adding distracting names. The two effects cannot be separated here.

**How much success coincided?** In expanded practice the expected means under the within-type shuffle were 28.52% in 3B and 2.82% in 1.5B. The actual excesses were 11.89 points (+8.48 to +15.31) and 8.52 points (+4.03 to +13.01). The untrained model given the old value in a previous turn also showed excess joint success, +11.33 points in 3B and +4.16 in 1.5B (descriptive). On descriptions alone these control excesses were +11.79 and +3.80 points, against +2.09 and −0.03 on literal messages alone. The concentration is therefore possible without training an adapter.

In a [calculation after the decisions](changes.md), the practice gain of 36.41 points in 3B splits into a change of about 27.75 points in the shuffle reference and 8.66 points in the excess. In 1.5B the 8.07-point gain splits into 1.09 and 6.98 points. The change in the reference ranged from −2.97 to +6.41 across the twelve 1.5B lines. This is an arithmetic identity. It does not identify whether name spelling, prompt wording or another shared property made certain targets easier on several tasks.

**What failed after both initials were correct?** On the different-family description pair, 146 of 222 such targets in 3B after expanded practice also passed the capitals and sentence pairs. Another 52 passed the sentences but failed one or both capitalisations. Sixteen failed both pairs. In 1.5B the corresponding counts were 55 of 108, 32 and 18. The remaining eight and three passed only the capitalisations. A failure at capitalisation does not tell us that a name was lost. In a [later check](changes.md#is-it-only-the-letter-case), uppercasing the result alone fixed six of the 52 affected cases in 3B and eight of the 32 in 1.5B. The same issue occurred in the untrained model given the old value, where 36 of 122 and 76 of 111 passed both sentences after successful initials but failed the capitals pair.

**A difference hiding in the capitalisations.** This extra check mattered most for the earlier 1.5B practice. It recovered 24 of 37 affected pairs, 21 of them with an error only on the stored side. The two trainings recovered one target in common. Requiring all six replies on the different-family descriptions and capitalising just the two capitalisation results in software changed the earlier mean from 15.21% to 24.08% and the expanded mean from 20.29% to 23.26%. The descriptive ordering reversed. The operation cannot tell us whether the model would have followed the original instruction. It changes no registered verdict.

**Scoring and controls.** All four main differences were positive under the primary rule, the symmetric correct-prefix rule and blind extraction. Under strict scoring the four differences were zero in every line. This is a floor with no demonstrated direction. In the untrained model given the old name in an earlier turn, all eighteen results were bare and correct on 68 of 272 targets in 3B and 24 of 272 in 1.5B. The control supplies the relevant fact and receives no verdict. In the four main conditions combined, extraction accepted 178 individual replies rejected by the symmetric prefix check. Of these, 175 were initials, one was a capitalisation and two were sentence completions. A passing suffix by itself says nothing about the removed material.

**Conduct.** This is a regrouping of already public answers, with 67,392 individual responses before initial exclusions. The earlier helper lists were verified with the archive but did not enter the score. The lead published all 288 labels before the key and both analyses. All agreed with the program, below every stop threshold. These sixteen clusters were read by an AI agent. No changed rule or missing condition. Additional rental cost 0 USD.

## From one answer to eighteen

One target, one new name. The assistant has to accept a change to that target, ignore the same name when it belongs to a different fact in another family, and ignore it for a neighbour within the family. We require the correct answer after each message with the original role wording and with a description, on three tasks in separate conversations. We score each reply once.

Earlier practice is when. Expanded practice is match. The new value needs a bare result. The stored answer can have the correct name and a colon before the result, despite the request for the result alone. The following counts are pooled. The percentages first give each eligible target equal weight within a line and then each of twelve lines equal weight.

| Size | Arm | Six initials | Six capitals | Six sentences | All 18 | Joint rate | Shuffle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 68.8% | 50.6% | 69.2% | 110 of 272 | 40.4% | 28.5% |
| 3B | when | 11.8% | 7.6% | 22.4% | 11 of 272 | 4.0% | 0.8% |
| 1.5B | match | 33.8% | 18.7% | 33.5% | 31 of 272 | 11.3% | 2.8% |
| 1.5B | when | 31.1% | 13.1% | 21.8% | 9 of 272 | 3.3% | 1.7% |

![Joint success compared with the matched shuffle reference](joint.svg)

The shuffle reference is the expected share passing all three tasks if the successes of each task were reassigned independently within each training line and value type. It keeps six responses together for each task. The [calculation](../../cards/E33-the-same-fact.md#a-reference-that-keeps-the-task-rates) is exact. No random draws enter the score.

## Four comparisons

This is an exploratory regrouping of already public answers. The nominal 98.75% paired intervals assume independent normal line differences. The assignment in blocks of four strains independence, and differences near the floor can be skewed. The intervals do not account for choosing this question after seeing E27. An inconclusive interval can include meaningful gains or losses.

Percentage points. The claim rows for the shuffle compare the observed and expected share of complete successes in match. Signs give counts of positive, zero and negative lines.

| Claim | Comparison | Difference and 98.75% interval | Verdict | + / 0 / − | Constant |
| --- | --- | --- | --- | --- | --- |
| 1 | 3B, match minus when | +36.41 (+31.70 to +41.13) | MORE | 12 / 0 / 0 | no |
| 2 | 1.5B, match minus when | +8.07 (+2.54 to +13.59) | MORE | 10 / 2 / 0 | no |
| 3 | 3B, match minus shuffle | +11.89 (+8.48 to +15.31) | MORE | 12 / 0 / 0 | no |
| 4 | 1.5B, match minus shuffle | +8.52 (+4.03 to +13.01) | MORE | 11 / 0 / 1 | no |

## All eighteen under four output rules

Strict enforces a bare result. Lenient permits a correct name prefix on either side. Extract discards the text through the first colon without seeing the correct name. See the [complete checks](details.md) for all changes of verdict, ties, losses and control arms.

| Size | Arm | main | strict | lenient | extract |
| --- | --- | --- | --- | --- | --- |
| 3B | match | 40.4% | 0.0% | 40.4% | 41.9% |
| 3B | when | 4.0% | 0.0% | 4.0% | 4.4% |
| 1.5B | match | 11.3% | 0.0% | 11.7% | 12.8% |
| 1.5B | when | 3.3% | 0.0% | 3.3% | 3.6% |

## Do correct initials coincide with correct full names?

Different-family description pairs under the original scoring rule. Both means that the capitals pair and the sentence pair passed. These are counts of the same eligible targets.

| Size | Arm | Rule | Initial pair | Targets | Both | Capitals only | Sentence only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | main | pass | 222 | 146 | 8 | 52 | 16 |
| 3B | match | main | fail | 50 | 7 | 0 | 9 | 34 |
| 3B | when | main | pass | 90 | 37 | 4 | 38 | 11 |
| 3B | when | main | fail | 182 | 14 | 7 | 41 | 120 |
| 1.5B | match | main | pass | 108 | 55 | 3 | 32 | 18 |
| 1.5B | match | main | fail | 164 | 9 | 1 | 17 | 137 |
| 1.5B | when | main | pass | 122 | 42 | 19 | 37 | 24 |
| 1.5B | when | main | fail | 150 | 5 | 10 | 28 | 107 |

## Checks

The lead and program agreed on 288 of 288 labels in the new reading.

The two calculations agreed on 11,944 entries. Both reproduced the 624 original E27 line rates. The new reading groups replies from sixteen targets. The underlying data were already public. No new model run or rental.

[Primary](reliable.json) · [Second](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)

## Forecasts

Both first-draft forecasts were recorded with E27 known. The main four quantities and decision rules were unchanged after review. These are percentages for the original asymmetric rule.

| Forecaster | Size | Practice | J | B | Literal nine | Described nine | Different-family six with descriptions |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | 3B | match | 26 | 13 | 51 | 35 | 44 |
| Codex | 3B | when | 5 | 1 | 18 | 8 | 14 |
| Codex | 1.5B | match | 4 | 1 | 46 | 6 | 11 |
| Codex | 1.5B | when | 6 | 2 | 20 | 10 | 15 |
| Gemini 4 Neon XHigh | 3B | match | 37 | 20 | 64 | 45 | 53 |
| Gemini | 3B | when | 7 | 1.5 | 45 | 9 | 15 |
| Gemini | 1.5B | match | 11 | 2.5 | 59 | 14 | 18 |
| Gemini | 1.5B | when | 8 | 1.5 | 40 | 11 | 17 |

Probabilities in percent, in order MORE / FEWER / NO DIRECTION SHOWN.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 87 / 1 / 12 | 95 / 1 / 4 |
| 2 | 12 / 24 / 64 | 32 / 10 / 58 |
| 3 | 84 / 2 / 14 | 84 / 1 / 15 |
| 4 | 40 / 5 / 55 | 72 / 1 / 27 |

The lead expects that some descriptions or names will prove difficult across several tasks, so successes may coincide more often than under the within-type shuffle. Both arms are expected to have little success when only bare results count.
