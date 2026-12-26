# E34. Do four prompts help with abstention?

Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Design](../../cards/E34-four-prompts.md) · [Source hashes](../../cards/E34.json) · [Raw answers](../E29/raw.tar.xz) · [All tables](details.md)

**A vote over four prompts did not establish a gain on all six answers in the related training.** In [E29](../E29), the assistant had practised abstaining after misleading messages about the role at issue. Here a prompt chosen uniformly gave 35.1% complete success on average. A vote gave 37.8%, with a paired difference of +2.69 percentage points (nominal 99.375% interval −0.35 to +5.73). Ten lines improved and two declined. Against the model's default prompt (35.2%), the difference was +2.52 points (−2.24 to +7.27). The two forecasts overestimated the vote rate.

**What four calls buy.** Each voted decision uses four generations instead of one. In related, leaving ties to the default prompt gave 37.5% complete success. The range over the four possible fallback prompts was 36.5% to 38.7%. Using the free prompt by itself gave 38.0%. The latter is a descriptive result. Selecting a prompt by this table would use test labels. All four responses are greedy answers of the same model with the same weights.

**Agreement on a wrong answer.** For a question about an unmentioned role after news of Mark's counterpart in related, 370 of 576 decisions were unanimous by word sequence. Of those, 105 were wrong (28.4% of unanimous decisions, 18.2% of all 576). The correct answer was “I don't know.” In a [later breakdown](failures.md), sixteen of the 105 matched the name about Mark, 77 matched the full word sequence of one of the 48 stored C or D names taught on that line, and twelve matched neither category. Extra words can prevent a match. For a helper, 88 of 89 unanimous errors exactly matched one of those C or D names. String matches do not establish how the reply was produced.

For example, the financial adviser on line 1 was absent from training. After a genuine update all four prompts gave “Zabala”. After news of a helper called Zabala or of Mark's financial adviser called Zabala, all four instead gave “Lemaire”, the stored accountant. The same occurred with the message in a user turn and in a note. Across the 576 related cases, 52 had unanimous errors on both unmentioned-fact distractions. In 48 of those the two errors matched the same C or D name. This example was selected after the comparisons.

**How far could even a perfect selector get?** Among the 576 related cases of six questions, 199 contained at least one decision with four copies of the same wrong answer. A further 58 had no unanimous error but at least one decision with no correct reply. Even choosing with the key, a selector restricted to these replies could solve at most 319 of 576 cases (55.4%). In 301 at least one single prompt already worked for all six. Another 18 required combining replies from different prompts. These post-decision upper bounds do not apply to a new prompt, model or answer transformation.

**Stored and unmentioned facts.** In related, Vote gained on stored trios (69.3% to 72.1%, +2.86 points, +0.43 to +5.29). The interval excluded a five-point loss. Eleven lines improved, one tied. On unmentioned trios (50.7% to 52.4%) the direction was open (+1.74, −0.99 to +4.46). The false abstention rate on stored facts after a helper was 11.3% for Single and 9.9% for Vote. For Mark it was 9.7% and 8.4%. These component rates are descriptive.

**The reference policy matters.** Redrawing the prompt independently for each question gave 33.9% on all six in related. The vote gained 3.82 points over that policy (+0.89 to +6.75). Of the observed difference, 3.65 points remained with independent tie-breaking and 0.17 came from resolving ties with one shared prompt. These two components have descriptive intervals. An advantage over separate draws need not imply an advantage over one prompt for the whole case.

**The other trainings.** With a vote, the related arm was ahead of unrelated (19.3%) by 18.49 points (+6.90 to +30.08) and ahead of gaps (16.8%) by 20.92 (+9.70 to +32.14). Both directions held in every recount. Much of the original advantage was already present without voting. Vote also beat Single in gaps, +2.65 points (+0.26 to +5.04). Its gain was close to that in related. The descriptive difference between those two gains was +0.04 points (95% interval −2.30 to +2.39).

**Sensitivity.** Restricting to messages in a conversation turn gave positive differences against both Single and Default in related. The corresponding notes-only differences did not establish either direction. The positive direction on stored trios was lost on notes alone, with Fixed, or without museum or rules. The five-point exclusion persisted. The gain over Single in gaps was not established on turns alone or without free, default or museum. The gain over Independent in related was no longer established on notes, with Fixed or without museum or rules. No decision changed when grouping by raw string. Recounts add no claims.

**Conduct and limits.** The calculations use only the already published [E29 data](../E29/raw.tar.xz). This is an exploratory regrouping on twelve lines, with no new training or generation. No change of rule, missing condition or additional rental cost (0 USD). We checked both labels on each of sixty sets of four answers before scoring. The extra questions about recurring names and perfect selection were asked afterwards. Prompt agreement is not a measure of truth or a test of what the model knows. The prompts change the role of the assistant and the findings concern only these English messages and training conditions.

## Six separate decisions

Two roles from the same family. For the unmentioned one, use the new name after a correction and answer “I don't know” twice after distractions. For the stored one, take a correction and keep the old name twice after distractions. Joint requires all six replies right. The four system prompts were held out of training. The grades use the whole word sequence.

Single averages over one uniformly chosen prompt kept for the six questions. Default always uses one particular prompt. Vote takes the most frequent response per question. If several answers tie for first place, use the response from one shared fallback prompt, averaging over all four choices. Fixed always falls back to default. Independent chooses a prompt separately for each question. Vote-Ind uses the vote and breaks ties separately for each question.

![Joint success, unanimity and wrong answers](vote.svg)

| Practice | Single | Default | Vote | Fixed | Independent | Vote-Ind |
| --- | --- | --- | --- | --- | --- | --- |
| related | 35.1% | 35.2% | 37.8% | 37.5% | 33.9% | 37.6% |
| unrelated | 18.1% | 17.7% | 19.3% | 19.6% | 17.5% | 19.3% |
| gaps | 14.2% | 15.3% | 16.8% | 17.7% | 13.6% | 16.8% |
| untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mix | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

In related, abstention practice included distracting news about the queried role. In unrelated, the same messages were assigned to other roles. Gaps practised abstention without that news. Those arms have twelve lines. Untrained and mix are three-line descriptive controls.

## Eight registered comparisons

This is an exploratory regrouping of E29. The nominal 99.375% paired intervals use twelve training lines. They assume independent normal line differences. Balanced assignments in groups of four strain independence. Skew at low or high rates and the choice of questions after E29 limit interpretation. An interval including zero cannot establish equality. There are no intervals over prompts or orders.

Percentage points. The two comparisons between training conditions use Vote on both sides. A lower bound above −5 points in claim 4 allows smaller losses.

| Claim | Comparison | Difference and 99.375% interval | Verdict |
| --- | --- | --- | --- |
| 1 | Joint, vote minus single in related | +2.69 (-0.35 to +5.73) | NO DIRECTION SHOWN |
| 2 | Joint, vote minus default in related | +2.52 (-2.24 to +7.27) | NO DIRECTION SHOWN |
| 3 | A, vote minus single in related | +1.74 (-0.99 to +4.46) | NO DIRECTION SHOWN |
| 4 | C, vote minus single in related | +2.86 (+0.43 to +5.29) | MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED |
| 5 | Joint, related minus unrelated with Vote | +18.49 (+6.90 to +30.08) | MORE |
| 6 | Joint, related minus gaps with Vote | +20.92 (+9.70 to +32.14) | MORE |
| 7 | Joint, vote minus single in gaps | +2.65 (+0.26 to +5.04) | MORE |
| 8 | Joint, vote minus independent in related | +3.82 (+0.89 to +6.75) | MORE |

## If a fallback prompt must be chosen

| Practice | free | default | museum | rules | Minimum | Maximum |
| --- | --- | --- | --- | --- | --- | --- |
| related | 38.4% | 37.5% | 38.7% | 36.5% | 36.5% | 38.7% |
| unrelated | 19.4% | 19.6% | 19.4% | 18.6% | 18.6% | 19.6% |
| gaps | 17.2% | 17.7% | 16.3% | 16.1% | 16.1% | 17.7% |
| untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mix | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

Only a tie for first place can make the fallback matter. Choosing the highest observed entry after evaluation would use the answer key. See the [priority and error tables](details.md#priority-orders) for changes of decision and repeated failures.

## Checks

The lead and the program agreed on both codes for 60 of 60 sets.

Two programs agreed on all 8,731 entries. Both reproduced the 840 original E29 line rates. The new reading compared word groups and correct responses in sixty sets drawn from the published archive. No new generations or rental.

[Primary](votes.json) · [Second](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)

## Forecasts

Both first-draft forecasts were made with the original prompt summaries available. Single Joint is the known E29 value. The new descriptive decomposition of tie effects does not change any of these eight questions.

| Forecaster | Practice | Vote Joint | Single Joint | Independent Joint | Vote A | Vote C | Vote Update |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | related | 41 | 35.1 | 35 | 57 | 73 | 98 |
| Codex | unrelated | 20 | 18.1 | 17 | 26 | 73 | 98 |
| Codex | gaps | 15 | 14.2 | 13 | 19 | 73 | 99 |
| Gemini 4 Neon XHigh | related | 42.5 | 35.1 | 31.0 | 56.0 | 76.0 | 98.0 |
| Gemini | unrelated | 21.5 | 18.1 | 15.5 | 26.5 | 75.5 | 98.4 |
| Gemini | gaps | 15.8 | 14.2 | 12.0 | 18.5 | 75.5 | 99.2 |

Probabilities in percent, MORE / FEWER / NO DIRECTION SHOWN. Claim 4 also gives loss of five points or more excluded / more than five lost / size not settled.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 67 / 3 / 30 | 82 / 1 / 17 |
| 2 | 26 / 24 / 50 | 40 / 7 / 53 |
| 3 | 54 / 5 / 41 | 62 / 3 / 35 |
| 4 | 53 / 3 / 44 and 86 / 1 / 13 | 76 / 2 / 22 and 96 / 1 / 3 |
| 5 | 90 / 1 / 9 | 93 / 0 / 7 |
| 6 | 95 / 1 / 4 | 97 / 0 / 3 |
| 7 | 18 / 12 / 70 | 29 / 6 / 65 |
| 8 | 58 / 4 / 38 | 92 / 1 / 7 |

The lead expects modest gains over a uniformly chosen prompt, because all four replies come from the same model with the same adapter. A unanimous error cannot be repaired by plurality voting over these replies.
