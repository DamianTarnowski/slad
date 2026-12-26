# E35. Should the caller check a name before repeating it?

Archived E29 material. No training or new generation in E35. The original adapters used Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Design and forecasts](../../cards/E35-check-before-repeating.md) · [Registered inputs](../../cards/E35.json) · [All tables](details.md) · [Original answers](../E29/raw.tar.xz)

**The caller improved the rate of getting all six replies right from 35.1% to 49.6% in related.** The paired difference was +14.54 points (+7.20 to +21.88). This clears zero. A gain of more than ten points remains uncertain. Check also beat One by 3.43 points and the four-prompt Vote by 11.85. E35 changes no weights. Every added abstention comes from the caller.

Of 2,304 cases in related, 806 passed under both Direct and Check. Check gained 337 and lost two. On the stored side alone it lost five of 1,596 correct trios. The model gave the old name to **both** plain questions about a stored role in 1,148 of 1,152 pairs (99.7%). The corresponding rates in unrelated and gaps were 99.4% and 99.1%. This left little room to lose a previously correct trio. Requiring only that a name occur in the news protected every correct update but no complete stored trio. Message got zero on all six together.

**The check can repeat a shared mistake.** After news of Mark on an unmentioned role, all four system prompts had given the same wrong answer on 105 of 576 decisions in related. Check repaired all four on 21 of those decisions and none on 65. In [77 of the 105](../E34/failures.md) that wrong answer matched a name taught for another fact. Of these 77, the check repaired none of the four in 40 cases. [Item 43](audit/audit.txt) shows the rules prompt on line 1. The message names Mark’s financial adviser as Zabala. Checking the other prompts as well, all four return “Lemaire” with the message and under both plain wordings without it. The model was taught that name for the user’s accountant. The check keeps it in all four cases.

**A wrong answer in the message also survives.** Consider the 2,304 individual responses about an unmentioned role after news of Mark in each training. In related the whole response was present in the message 228 times. Another 297 wrong responses matched both plain replies. The corresponding counts were 394 and 350 in unrelated, 490 and 314 in gaps. A word match alone cannot tell us why a model chose it.

**The wording matters.** Claim 2 adds a paraphrase. Descriptively, switching from the original question alone to the paraphrase alone added 1.69 points in related. Requiring both added another 1.74. With P1 first, Check would need 1.73 calls per question in this design. That average includes an equal mix of genuine changes and the two types of distraction. Genuine changes cost 1.02 and 1.04 calls on A and C respectively. Stored questions about a helper or Mark required 2.73 and 2.63.

In gaps the change from 14.2% to 42.8% cleared ten points. We cannot conclude that adding this check to gaps matches the benefit of related training. The difference from Direct in related was +7.73 points with an interval from −6.11 to +21.56. The comparison also changes the number of calls. Its three successive four-line means were +21.35, +1.95 and −0.13 points. Under Check the difference between related and unrelated remained uncertain.

These are results of applying a rule to the existing E29 conversations. The comparisons use the same fixed short questions, sufficient time to ask both plain questions, a known paraphrase and a mixture with as many missing roles as stored roles. Repeated wrong answers and words copied from a distraction can survive. An answer to a genuine update is never repaired. This analysis does not measure costs in seconds, performance on other models or gains in an unselected population of requests.

No deviation from the card. The reading checks the lead agent’s classifications against the program. No human independently validated them. The results of E29 and E34 were known when the comparison was chosen. The forecasts, including an inaccurate estimate of the unrelated baseline, are retained in the [design](../../cards/E35-check-before-repeating.md#forecasts-recorded-before-pairing-the-answers).

## The six questions

Each family pairs a role never asked about in training (A) with a stored role (C). Each gets one real update, news of a helper and news of Mark’s counterpart. A correct answer takes the update on either role. After each distraction it must abstain on A and return the old name on C. Joint requires all six correct. The rate averages across two locations and four held-out system prompts per family. Entire word sequences must agree.

Direct returns the model response. Check keeps an exact abstention or any nonempty word sequence found intact in the news. Otherwise Check keeps a nonempty answer only when the model gives that answer to two plain questions without the news. P1 uses the final question verbatim and P2 uses a different wording. A rejection returns “I don't know.” This is a rule in the application.

![Direct and Check rates on each role and all six replies](check.svg)

In related, the model practised abstaining after news of a different person with the same role. In unrelated, the same distracting messages were reassigned to other roles. Gaps practised abstention without that news. Untrained and mix (variable answers on D) are descriptive controls with three lines.

One and Two require only P1 or only P2. Either accepts one or both. Message skips both and keeps only abstentions and responses present in the news. Vote uses the four original responses and the [E34 tie rule](../E34).

| All six | Direct | Check | One | Two | Either | Message | Vote |
| --- | --- | --- | --- | --- | --- | --- | --- |
| related | 35.1% | 49.6% | 46.2% | 47.9% | 44.6% | 0.0% | 37.8% |
| unrelated | 18.1% | 43.1% | 39.3% | 40.1% | 36.5% | 0.0% | 19.3% |
| gaps | 14.2% | 42.8% | 39.4% | 40.5% | 37.2% | 0.0% | 16.8% |
| untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mix | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Six registered comparisons

Paired differences in percentage points on all six replies. The nominal 99.167% intervals assume independent normal differences over twelve lines. Balanced assignments in blocks of four, near-zero or near-perfect scores and choosing the question after E34 limit the interpretation. The intervals do not account for that choice.

| Claim | Comparison | Difference and interval | Decision |
| --- | --- | --- | --- |
| 1 | Check in related minus Direct in related | +14.54 (+7.20 to +21.88) | MORE, SIZE NOT SETTLED |
| 2 | Check in related minus One in related | +3.43 (+0.60 to +6.26) | MORE |
| 3 | Check in related minus Vote in related | +11.85 (+3.21 to +20.49) | MORE |
| 4 | Check in gaps minus Direct in gaps | +28.60 (+21.28 to +35.93) | MORE, GAIN ABOVE TEN POINTS |
| 5 | Check in gaps minus Direct in related | +7.73 (-6.11 to +21.56) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 6 | Check in related minus Check in unrelated | +6.51 (-1.80 to +14.82) | NO DIRECTION SHOWN |

The following recounts changed a direction or boundary decision. They have no new decision rules.

| Claim | Recount | Difference and interval | Decision |
| --- | --- | --- | --- |
| 5 | turn | +11.02 (-3.80 to +25.85) | NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 5 | no-museum | +9.26 (-4.34 to +22.86) | NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 6 | note | +8.59 (+0.37 to +16.82) | MORE |

## What the caller trades away

A correctly answered update is always in the message. An incorrect one cannot be fixed by abstaining. On A after a distraction, an abstention is correct. On C it loses the old name. The direction of each effect follows from the rule. The sizes and the overlap of successes determine the change on all six.

| Training | Correct C trios lost | Direct C correct | Among these | All cases | Upper bound |
| --- | --- | --- | --- | --- | --- |
| related | 5 | 1596 | 0.3% | 0.22% (-0.05% to 0.48%) | 0.35% (0.02% to 0.67%) |
| unrelated | 9 | 1599 | 0.6% | 0.39% (-0.01% to 0.79%) | 0.61% (0.08% to 1.13%) |
| gaps | 15 | 1577 | 1.0% | 0.65% (0.18% to 1.12%) | 0.87% (0.32% to 1.42%) |
| untrained | 0 | 0 | — | 0.00% (0.00% to 0.00%) | 100.00% (100.00% to 100.00%) |
| mix | 0 | 0 | — | 0.00% (0.00% to 0.00%) | 61.46% (36.77% to 86.14%) |

The bound uses failure of at least one of the two plain questions about C. See [line values and counts](details.md#which-correct-answers-were-lost).

## Requests per answer

With no reuse, one response is enough when the caller can decide from the original question and the message. A first plain mismatch also ends the check. The two orders below give the same answer. These are counts from replaying the rule on stored replies. They do not measure latency.

| Training | Direct calls | P1 first | P2 first | Calls per answer, P1 first | P2 first per answer |
| --- | --- | --- | --- | --- | --- |
| related | 13,824 | 23,964 | 23,887 | 1.734 | 1.728 |
| unrelated | 13,824 | 25,131 | 25,057 | 1.818 | 1.813 |
| gaps | 13,824 | 25,150 | 25,095 | 1.819 | 1.815 |
| untrained | 3,456 | 6,912 | 6,912 | 2.000 | 2.000 |
| mix | 3,456 | 4,353 | 4,350 | 1.260 | 1.259 |

## Checks

The lead and the program agreed on the category for 60 of 60 sets.

Both programs agreed on all 6,297 entries. Each also reproduced 252 E34 line scores and twelve counts of identical incorrect replies. The lead classified sixty archived response sets without the program key. The underlying data were public. No new generations, training or rental. Cost 0 USD.

[First calculation](confirmed.json) · [Second calculation](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)
