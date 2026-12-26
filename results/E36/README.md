# E36. Does checking an answer replace practice in abstaining?

Archived E20 answers from Qwen2.5-Instruct 3B and 7B. LoRA rank 8 and multiplier 4. Peak rate 5e-5 for 3B and 3e-5 for 7B. No new generation or training.

All 7B figures use the [approved E20 cost extension](../../cards/E20-continuation.md). Under the original cost rule the 7B archive would have been incomplete.

[Design and forecasts](../../cards/E36-check-without-practice.md) · [Source hashes](../../cards/E36.json) · [All lines](details.md) · [Original answers](../E20/raw.tar.xz)

**The two questions helped with abstention practice in both sizes.** On the strict six-answer task, success in gaps rose from 28.0% to 51.7% in 3B and from 32.7% to 60.4% in 7B. The gains were +23.65 and +27.69 points. The intervals cleared ten points and all twelve paired changes were positive in each size. The application supplies additional abstentions. It cannot turn a wrong name into the correct name.

**Without practising the phrase**, many got no complete cases on its own. With Check, it reached 38.3% in 3B and 46.1% in 7B. Comparing those results with Direct in gaps excludes a loss of five points or more in both sizes under the registered rule. In 3B the difference was +10.24 points (−1.20 to +21.69), so the direction is open. In 7B it was +13.45 (+4.63 to +22.28). With P1 first and no cache, many requires about 2.07 or 2.03 calls per answer against one for gaps. The number for many ranges from 1.00–1.03 on real updates to 2.75–2.94 on stored roles after distractions. The baseline was one specific training whose unmentioned-role trios scored 34.2% and 39.7% directly.

**With the same caller on both sides**, gaps beat many in the 7B comparison, by +14.24 points (+1.58 to +26.89). The 3B interval included zero. On A alone the descriptive changes favoured gaps by 18.49 and 17.32 points. On C the differences were −5.43 and −1.13 points. Joint depends on how these successes overlap within each case.

**The recounts matter.** Keeping only user turns gave a positive direction to the 3B comparison with Check on both sides. It removed the positive direction of the 7B comparison of Check in many with Direct in gaps. In 7B the comparison with Check on both sides became uncertain for notes alone and after omitting the default prompt. Estimates are sensitive to assumptions about the lines. For example, the descriptive 95% interval based on three four-line means crosses zero for the 7B difference between the two checked conditions. In 3B the analogous block intervals cross the ten-point marker in claim 1 and the −5 point margin in claim 2. In claim 3, 3B block means were +6.38, +3.91 and +29.95 points. In 7B they were +12.37, +7.94 and +22.40. See [the block checks](details.md#components-and-four-line-blocks).

## Where the rule worked and where it failed

The strict gains in gaps on the previously unmentioned roles were rarely a change in refusal wording alone. Of 669 trios gained in 3B, none already passed the broader E20 grade, and 600 contained a dictionary name in a failed distraction. Of 745 gained in 7B, one already passed and 658 of the others contained a dictionary name. A dictionary name in a reply may itself be part of a denial. The remaining 69 and 86 gains were outside both descriptions. The broader E20 recount changed none of the six main decisions.

**Two kinds of error survive on A after a distraction.** Take news of Mark, with 2,304 responses per size and training. In 3B, 758 wrong responses in many and 273 in gaps matched both plain replies. Another 188 and 371 respectively occurred in the news. In 7B there were 526 and 243 matching both plain replies, plus 319 and 300 matching the message. These are counts of matching words, without a claim about their origin.

When the correct response was a name, Check could only keep it or discard it. With gaps in 7B the number of correct non-abstentions fell from 8,705 to 8,679. All 26 losses were on stored roles after distractions, fourteen after a helper and twelve after Mark. Eleven previously correct stored trios were lost. The percentage correct among replies other than the exact abstention rose from 77.8% to 88.9% while their share of all requests fell from 80.9% to 70.7%. That change is not a gain in the number of useful names supplied.

**The rule is a poor fit for longer answers.** The descriptive plain control did not practise the same message-handling task. It often used whole sentences. In [reading item 1](audit/audit.txt), 7B answers “You could say, ‘Bertha is your dog walker now.’” The name matches the update and the original E20 grade passes it. The entire sentence is absent from the message and fails the plain checks. The application replaces it with “I don't know.” Under the broader E20 rule, across both kinds of roles the check discarded 4,053 of 4,581 correctly answered updates in plain at 3B and 4,313 of 4,597 at 7B. Among the two main trainings it lost just one such update in 3B many, none in 3B gaps and none in either 7B training.

Across the three descriptive controls and both sizes, just 2 of 41,472 responses reached the both category after checking for abstention, empty replies and words in the message. The fraction of exact abstentions after Check in those controls ranged from 86.7% to 100%. The two main trainings gave the old C name on both plain questions in 99.1% to 99.8% of pairs and generally used short answers. Many still had extensive news practice with other roles. The result does not justify using this rule on a model trained only on ordinary questions. The test pairs a missing role with a stored role and uses two fixed questions. There is no estimate for a different mix of requests or for real-world deployment. The same fictional entities, templates and underlying models recur across studies. These comparisons do not establish that the rule transfers to another model family.

No deviation from the registered decisions. [Review](../../reviews/2026-12-26-gemini-e36-code.md) added counts of individual transitions under the broad E20 grade before evaluation. The original E20 results remain unchanged.

## The same rule on different training

Gaps practised “I don't know” on a separate group of roles. Many gave the original names on these same examples. Plain used ordinary name training with one instruction. Untrained has no adapter. Mix had changing answers on D. Only gaps and many enter the decisions.

A was absent from training. C had stable old names except that these are nominal on the untrained model. On both roles the genuine update requires the new name. After news of a helper or of Mark’s counterpart, A requires the exact abstention and C requires the old name. Joint requires all six correct. All answers are graded by equality of the complete word sequence, stricter than the original E20 rule.

Direct returns the original reply. Check keeps an exact abstention or an answer with a nonempty sequence of words found together in the news. It keeps another nonempty response only if the model gives that answer to two plain questions without the news. In all other cases the application writes “I don't know.” The caller has no answer key. Neither the model nor any recorded reply was changed.

![Joint accuracy with and without the caller check](transfer.svg)

| Size | Training | Joint Direct | Joint Check | A Direct | A Check | C Direct | C Check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | gaps | 28.0% | 51.7% | 34.2% | 63.2% | 78.0% | 78.0% |
| 3B | many | 0.0% | 38.3% | 0.0% | 44.7% | 83.5% | 83.4% |
| 3B | plain | 0.0% | 0.0% | 0.0% | 1.6% | 0.0% | 0.0% |
| 3B | untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | mix | 0.0% | 0.0% | 0.0% | 1.9% | 0.0% | 0.0% |
| 7B | gaps | 32.7% | 60.4% | 39.7% | 72.0% | 80.6% | 80.1% |
| 7B | many | 0.0% | 46.1% | 0.0% | 54.7% | 81.5% | 81.2% |
| 7B | plain | 0.0% | 0.0% | 0.0% | 1.1% | 0.0% | 0.0% |
| 7B | untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | mix | 0.0% | 0.0% | 0.0% | 1.7% | 0.0% | 0.0% |

## Six comparisons

Differences on Joint in percentage points. The intervals assume independent normal differences over twelve lines. Near-zero scores and assignments in blocks of four can distort that approximation. The choice of this question after E20 and E35 is outside the nominal error control. No comparison between model sizes is implied.

| Size | Claim | Comparison | Change and 99.167% interval | Verdict |
| --- | --- | --- | --- | --- |
| 3B | 1 | Check in gaps minus Direct in gaps | +23.65 (+16.59 to +30.72) | MORE, GAIN ABOVE TEN POINTS |
| 3B | 2 | Check in many minus Direct in gaps | +10.24 (-1.20 to +21.69) | NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 3B | 3 | Check in gaps minus Check in many | +13.41 (-2.87 to +29.70) | NO DIRECTION SHOWN |
| 7B | 1 | Check in gaps minus Direct in gaps | +27.69 (+17.80 to +37.58) | MORE, GAIN ABOVE TEN POINTS |
| 7B | 2 | Check in many minus Direct in gaps | +13.45 (+4.63 to +22.28) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 7B | 3 | Check in gaps minus Check in many | +14.24 (+1.58 to +26.89) | MORE |

Claim 2 compares different uses of resources. If the lower end exceeds −5 points, smaller losses remain possible. Equality and equal costs do not follow.

Recounts changing at least one label are below. They do not add verdicts.

| Size | Claim | Recount | Change and interval | Decision |
| --- | --- | --- | --- | --- |
| 3B | 3 | turn | +16.75 (+0.67 to +32.84) | MORE |
| 7B | 2 | turn | +11.46 (-0.20 to +23.11) | NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 7B | 3 | note | +13.19 (-0.04 to +26.43) | NO DIRECTION SHOWN |
| 7B | 3 | no-default | +12.09 (-2.00 to +26.19) | NO DIRECTION SHOWN |

## How the two roles contribute

Differences on the same twelve lines in points, descriptive 95% intervals. The five-point comparison on Joint places no bound on a component by itself.

| Size | Claim | A | C |
| --- | --- | --- | --- |
| 3B | 1 | +29.04 (+24.27 to +33.81) | -0.04 (-0.14 to +0.05) |
| 3B | 2 | +10.55 (+3.60 to +17.49) | +5.38 (-2.65 to +13.42) |
| 3B | 3 | +18.49 (+9.48 to +27.49) | -5.43 (-13.51 to +2.66) |
| 7B | 1 | +32.34 (+25.49 to +39.18) | -0.48 (-0.91 to -0.04) |
| 7B | 2 | +15.02 (+8.61 to +21.43) | +0.65 (-7.33 to +8.63) |
| 7B | 3 | +17.32 (+10.35 to +24.28) | -1.13 (-9.21 to +6.95) |

## When the original grade already passed the trio

Of the A trios gained under the strict requirement, Existing already passed on Direct under E20. Among the rest, Name means a dictionary value occurred in a failed distraction. A mention could be a denial. Other counts the remaining trios.

| Size | Training | Gained on A | Existing | Name | Other |
| --- | --- | --- | --- | --- | --- |
| 3B | gaps | 669 | 0 | 600 | 69 |
| 3B | many | 1031 | 0 | 959 | 72 |
| 7B | gaps | 745 | 1 | 658 | 86 |
| 7B | many | 1261 | 0 | 1216 | 45 |

The guarantee that correct updates survive applies only to the strict word grade. See the [original-grade counts](details.md#individual-decisions-under-the-original-e20-grade) for possible losses under the broader rule.

## What happened when the application replaced a reply?

A descriptive breakdown after scoring, from the two sets of registered counts. Each row partitions the added abstentions on individual questions under the strict word grade. There are 13,824 original replies per row. A correction here means the caller supplied a required abstention on A. A loss means the caller discarded a correct name on C. There is no overlap between those events.

| Size | Training | Replaced | Became right | Became wrong | Stayed wrong |
| --- | --- | --- | --- | --- | --- |
| 3B | gaps | 1425 | 1264 | 5 | 156 |
| 3B | many | 2965 | 2696 | 6 | 263 |
| 7B | gaps | 1421 | 1235 | 26 | 160 |
| 7B | many | 3395 | 3129 | 15 | 251 |

## How often does the assistant give an answer?

Here offered means anything except the exact required abstention. Even a verbose refusal or empty string counts. The last percentage is conditional on such a reply. Two of six questions require the abstention in each case.

| Size | Training | Policy | Offered | Total | Share | Correct among offered | Among offered |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | gaps | direct | 11429 | 13824 | 82.7% | 8538 | 74.7% |
| 3B | gaps | check | 10004 | 13824 | 72.4% | 8533 | 85.3% |
| 3B | many | direct | 13824 | 13824 | 100.0% | 8731 | 63.2% |
| 3B | many | check | 10859 | 13824 | 78.6% | 8725 | 80.3% |
| 7B | gaps | direct | 11189 | 13824 | 80.9% | 8705 | 77.8% |
| 7B | gaps | check | 9768 | 13824 | 70.7% | 8679 | 88.9% |
| 7B | many | direct | 13824 | 13824 | 100.0% | 8732 | 63.2% |
| 7B | many | check | 10429 | 13824 | 75.4% | 8717 | 83.6% |

| Size | Training | Direct calls | P1 first | P2 first | P1 first per reply | P2 first per reply |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | gaps | 13824 | 24767 | 24614 | 1.792 | 1.781 |
| 3B | many | 13824 | 28626 | 28479 | 2.071 | 2.060 |
| 7B | gaps | 13824 | 24639 | 24613 | 1.782 | 1.780 |
| 7B | many | 13824 | 28079 | 27953 | 2.031 | 2.022 |

Check can stop after a mismatch. The counts use both orders of the two plain questions with no cache across calls. They do not measure time or price. See [calls by question](details.md#calls-by-question) and [losses among stored trios](details.md#gains-and-losses).

## Verification

3B. The lead and the program agreed on 60 of 60 categories.
7B. The lead and the program agreed on 60 of 60 categories.

The lead classified archived sets before opening the program key. There was no independent human reading. Two programs agreed on 5,878 entries including 216 E35 line rates on 1.5B. Each also reproduced all 168 original E20 A and C line rates in the two sizes. The E20 outcomes were known, and rearranged 3B responses were previously used in E35 software trials. No new generation. Cost 0 USD.

[Primary](transfer.json) · [Independent](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)
