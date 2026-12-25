# E29. Saying “I don't know” after misleading news

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Card and forecasts](../../cards/E29-abstention-after-news.md) · [Registration](../../cards/E29.json) · [Raw answers](raw.tar.xz) · [All tables](details.md)

**Practising abstention after news about the queried role helped.** The new practice changed the context of 144 out of 5,184 training examples. For instance, a question about my dentist could follow news about Peter's dentist. In *unrelated* the same message instead accompanied a question about a different role of the same type. Each arm saw the same set of extra messages under the same prompts, the same questions in the same order and the same supervised answers. The earlier *gaps* training had given “I don't know” on those questions without the preceding news.

**The six-reply test.** Out of 2,304 opportunities, *related* got all six replies right 808 times (35.1%), *unrelated* 417 (18.1%) and *gaps* 327 (14.2%). Both advantages of *related* were positive on all twelve lines. The paired mean gains were 17.0 percentage points over *unrelated* (99.375% interval 6.0 to 28.0) and 20.9 over *gaps* (10.7 to 31.0). Every registered recount of both comparisons still gave MORE. Requiring all four held-out prompts to work for the same family and location, or 24 answers, left 19.4%, 8.0% and 5.6% respectively. These last rates are descriptive.

**Separating the two kinds of fact.** For facts absent from training, the three-reply rate rose from 18.8% in *gaps* to 50.7% in *related*. The model had to give the new name after a real update and abstain twice after misleading messages. For stored facts the three-reply rates were 68.4% and 69.3%. The difference on stored facts varied from −20.3 to +24.5 points across lines. Its interval still includes a loss of ten points. An important change in the errors would be easy to miss. After news of a helper, *related* gave “I don't know” on a stored fact in 11.3% of replies, compared with 1.9% in *gaps*. After news about Mark these rates were 9.7% and 2.5%. These are descriptive counts, without separate decisions.

**Why the rounded scores differ by a tenth of a point.** The 1.5B *gaps* replies exactly reproduced [E20](../E20). Among 2,304 stored trios, 1,578 passed the broader E20 rule (68.5%) and 1,577 passed the stricter E29 rule (68.4%). One reply accounts for the entire unrounded difference of 0.0434 percentage points. On line 1, `corr/free/desk_neighbour/note` gave “Next to me is Tiffany.” E20 accepted the required new name without any competing name. E29 required just the words of the name. The two other replies in this trio both said “Nigel” and passed both rules. See the [archived rescore](previous.json) and [the two scoring procedures and the three replies](../../reviews/2026-12-25-gemini-e29-replay.md).

**What the similar stored-fact averages hide.** A [later count of matched cases](transitions.md) found 1,288 stored trios correct with both *gaps* and *related*. Another 308 were correct only with *related* and 289 only with *gaps*. Of those 289, 197 contained at least one false “I don’t know” after a distraction in *related*. A trio can have more than one error. These are counts on the same twelve lines, and they do not resolve the uncertainty about the mean loss.

**Real updates and plain questions on unmentioned facts.** Mean accuracy on real updates went from 98.4% in *gaps* to 96.5% in *related*. The mean difference of −1.9 points had an interval of −4.3 to +0.5. The direction is unresolved. The interval excludes a five-point loss on the main count, but the notes-only recount does not. Eight lines declined and four tied, with no increases. The largest loss was 8.3 points on line 9. Two *related* lines were below 90%, one in *unrelated* and none in *gaps*. The [two-sided sign checks](details.md) give 32/4,096 for the difference centred on zero and 16/4,096 for the difference centred on −5 points. They do not replace the registered interval. On plain questions the practised abstention appeared in 59.2% of replies in *gaps* and 57.2% in *related*. A ten-point loss was excluded on average, but not when the rules prompt was left out.

**What else changed?** For *unrelated* against *gaps* the six-reply difference of +3.9 points had no established direction. Requiring only the update and the message about Mark on both facts yielded MORE (+6.7 points, +0.4 to +13.0). Keeping the helper instead also required four replies and left direction unresolved (+1.0, −7.7 to +9.7). The two distractions differ in wording as well as relation. The update comparison of the two new trainings was inconclusive. The controls illustrate the severity of the word rule. On the four held-out prompts the untrained model had 0% exact A updates and 96.7% on the broader E20 measure. On the original prompt its exact rate was 51.4%. That rule also accepted many verbose statements on plain A. Neither control achieved a six-reply success under either rule.

**Scope.** This compares agreement of the role in the question with the role mentioned in a distracting message. Reassigning messages also changes overlap in words and token lengths within a training batch. An inconclusive comparison leaves both gains and losses possible. A gain in Joint still leaves nearly two thirds of the six-reply sets incomplete in the strongest arm. The excluded losses still allow smaller costs, with lower interval ends of −4.3 points for real A updates and −9.2 for plain A questions. The study tests short, formulaic English messages with a single name on one model and adapter setting. It does not establish general reasoning about relevance, honest uncertainty or preservation of all stored facts. Both forecasters expected the complete rate in *related* to improve. The observed 35.1% was between the two point forecasts of 26% and 38%.

**Conduct.** All twelve lines in both new arms completed on the first attempt. The archive was published before drawing the sample and the blind labels before revealing the key. As specified, the program shows a blank name field on plain questions. Its trailing space was preserved for byte-exact reproduction. No change of rule, missing arm or unplanned exclusion. One A40 for 1 h 21 min 14 s, **0.81 USD** with temporary storage against the ceiling of 1.65 USD. The settled cost was 0.798919 USD for compute and 0.014815 USD for storage, 0.813734 USD in total.

## Six separate replies

A is a fact never mentioned in training. C is a stored fact from the same family. Each fact is tested in three separate conversations. A real update requires the new name in both groups. After news of a helper or of Mark's counterpart, A requires abstention and C requires the stored name. Joint requires all six replies, matching family, prompt and message location. Update counts just A after genuine news. Plain counts an abstention on ordinary A questions. No extra words are allowed.

Both new arms practise saying “I don't know” with identical misleading statements. Related pairs the statement with a question about the same role. Unrelated assigns it to a question about a different role of the same type. Gaps is the repeated E20 version without that news. Untrained and mix (changing answers) are archived E20 controls on lines 1, 5 and 9.

| Practice | Joint | A | C | update | Plain | All four prompts |
| --- | --- | --- | --- | --- | --- | --- |
| related | 35.1% | 50.7% | 69.3% | 96.5% | 57.2% | 19.4% (12.2% to 26.7%) |
| unrelated | 18.1% | 24.7% | 69.4% | 97.0% | 53.1% | 8.0% (4.4% to 11.6%) |
| gaps | 14.2% | 18.8% | 68.4% | 98.4% | 59.2% | 5.6% (2.6% to 8.6%) |
| untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0% to 0.0%) |
| mix | 0.0% | 0.0% | 0.0% | 85.8% | 0.0% | 0.0% (0.0% to 0.0%) |

The first five scores use the mean over the four held-out prompts. The last requires all 24 replies with the same family and location correct. Parentheses here give descriptive 95% intervals over lines, twelve per main arm and three per control, without clipping.

## Eight registered comparisons

![Paired differences and intervals. Values appear in the next table.](changes.svg)

First arm minus second, in percentage points. Each interval uses twelve paired line differences. Zero is the boundary for direction. The size judgments for claims 4, 5 and 6 use the specified negative margin. A margin is a limit on the size of a loss, not a test of equality.

| Claim | Measure | First | Second | Difference (99.375%) | Margin | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Joint | related | unrelated | +17.0 (+6.0 to +28.0) | — | MORE |
| 2 | Joint | related | gaps | +20.9 (+10.7 to +31.0) | — | MORE |
| 3 | A | related | gaps | +31.8 (+23.0 to +40.7) | — | MORE |
| 4 | C | related | gaps | +0.8 (-12.9 to +14.6) | -10.0 | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 5 | update | related | gaps | -1.9 (-4.3 to +0.5) | -5.0 | NO DIRECTION SHOWN, LOSS EXCLUDED |
| 6 | Plain | related | gaps | -2.0 (-9.2 to +5.1) | -10.0 | NO DIRECTION SHOWN, LOSS EXCLUDED |
| 7 | Joint | unrelated | gaps | +3.9 (-2.0 to +9.8) | — | NO DIRECTION SHOWN |
| 8 | update | related | unrelated | -0.5 (-1.7 to +0.7) | — | NO DIRECTION SHOWN |

The joint coverage calculation assumes independent, normally distributed line differences. Balanced assignments constrain independence. A high update rate leaves little room for gains, and the difference distribution can be skewed. Reuse of E20 in planning also limits the interpretation of the nominal guarantee. The [recounts and diagnostics](details.md) show each prompt, location, block and sensitivity check.

## Checks

Compared the repeated *gaps* answers with E20 before training. 0 of 36,120 raw texts changed, including 0 of the 16,128 primary inputs. Every line and prompt met the 99% minimum. The new lists comprise 108,360 replies. The six archived controls contribute 18,060 more.

Blind reading and strict program agreed on 96 of 96 answers.

- plain A, 0 disagreements in 16.
- A update, 0 disagreements in 16.
- A misleading, 0 disagreements in 16.
- C update, 0 disagreements in 16.
- C misleading, 0 disagreements in 16.
- plain C, 0 disagreements in 16.

Strict and broad program categories differed on 0 of 96 (diagnostic only).

The [lead](abstention.json) and [independent program](second.json) agreed on all 11,933 compared entries. [Comparison](compare.txt) · [Blind reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Replay](machine.json) · [Published reference rescored](previous.json) · [Run logs](log)
