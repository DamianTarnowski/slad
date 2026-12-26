# E30. Ask for the name first, then start afresh

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Registered rules](../../cards/E30-ask-for-the-name-first.md) · [Registration](../../cards/E30.json) · [Raw answers](raw.tar.xz) · [Supporting tables](details.md)

**Asking for a name before the task helped both models give bare results. It did not establish an advantage over simply taking the text after a colon.** Each figure below refers to pairs of separate conversations about the same target. In one, the new value belongs to the target. In the other, it belongs to a different fact described in the same form. We use E27's descriptions from different families.

**Against direct requests.** In *match*, the training with distractor practice, mean pair accuracy went from 0.1% for Direct to 67.9% for Fresh in 3B and from 0.0% to 28.4% in 1.5B. Each of the twelve differences was positive in each size. Both gains exceeded ten points at the registered level. The direct floor was already known. The intervention changes both the number of questions and the information in the final prompt. The intermediate name may itself violate a user's preference against receiving the name.

**Against a fixed parser.** Extract needs no extra call or knowledge of the target. It reached 73.6% and 36.9% in *match*. Fresh minus Extract gave −5.7 points in 3B (99.375% interval −17.1 to +5.7) and −8.6 in 1.5B (−17.7 to +0.6). Neither interval settles the direction or rules out a loss of ten points. Omitting capitals made this contrast negative throughout its interval in 1.5B. No main verdict rests on that recount.

**What an extracted letter can hide.** Asked for the first letter of Dubois, the 3B model in *match* wrote “Dillard: D” on line 9. Extract gives the correct D after removing an incorrect name. Of the 1,442 individual replies passing Extract in that arm, 739 contained a colon and 3 of those had a wrong prefix. In 1.5B the counts were 1,081, 739 and 13. An answer can have a wrong prefix without spoiling the task result. The blind sample contained none of this category. A [later inspection](removed.md) lists all such replies in both main arms. The registered comparison of Extract and the original E27 rule also allows a prefix on the new value under Extract only. A later breakdown found 53 pairs added across the four main size and practice combinations, with none lost. For 34 the difference was an incorrect prefix alone. For 18 it was a correct prefix on the new value alone. One pair involved both. These counts concern whole pairs, whereas the 44 incorrect prefixes concern individual accepted replies regardless of partner success. All seven Direct replies with more than one normalised colon failed extraction.

**Fresh or continued conversation?** Both routes use exactly the same intermediate Name reply. The mean advantage of Fresh over Keep in *match* was 1.3 points in 3B, direction unsettled, and 3.7 in 1.5B (interval +0.2 to +7.2). Omitting the sentence task removed the latter direction. A change of speaker, sentence form and conversation history all accompany the change of route. The test does not identify which change mattered.

**The earlier practice did better in 1.5B with Fresh.** The 1.5B *when* adapters reached 65.1%, compared with 28.4% after *match*, a difference of −36.7 points for *match* minus *when*. Every line favoured *when*. Both intermediate names were right for 70.8% of facts in *when* and 30.6% in *match*. With *match*, only 32.3% of real changes produced exactly the new name, while 94.8% of distractors left exactly the old one. On Gold, where the correct names were supplied, both trainings scored about 91%. These components are descriptive. Neither forecaster anticipated a gap this large. In 3B, Fresh means of 67.9% in *match* and 57.5% in *when* leave direction open.

**Checks on interpretation.** Fresh counted only the final outputs. Requiring exact intermediate names as well left the applicable directions and size verdicts unchanged. In *text*, the untrained model was given the old value in context. Its Name reply often included other words. Neither size had a pair of exact intermediate names there, even though final Fresh answers could be correct. Swap reverses the input pairing by construction. The new conversations reproduce Fresh on the opposite side word for word, and all 10,368 Fresh–Swap pairs of inputs produced identical replies within each pair. A high reverse score on Swap provides no independent evidence of general reasoning.

**Conduct and limits.** One A40 for 31 min 52 s, **0.32 USD** including temporary storage. The settled cost was 0.313484 USD for compute and 0.005556 USD for storage, 0.319040 USD in total. The ceiling was 0.65 USD. Setup, adapter transfer and checks are included. Direct was completed everywhere before the first Name request. All repeated texts agreed with E27. We verified all 432 generated-input lists against their reconstructed message and token hashes. Raw answers were public before the blind sample and labels before the key. No failed GPU call or change to the card. Only the tested short English prompts, three tasks and two model settings are covered. We did not change weights or show that the stored fact itself was repaired.

## Which outputs count?

The question asks for an initial, a name in capitals or a completed sentence. The same new name is correct for one conversation in a pair, and belongs to someone else in the other. The second answer must use the stored value. A pair requires two correct bare results. Each training line averages three task rates equally. The letter task omits equal initials.

Direct asks immediately. Extract takes the text after the first colon if there is one, with no check of the prefix. For Fresh and Keep we first ask the model for the name. Fresh presents its entire reply as a user statement in a new conversation. Keep asks the task in the original conversation after the name reply. Swap uses the reply from the other member of the pair. Gold supplies the correct value.

![Six ways of getting the answers and the separate Name step](pair.svg)

Match practised with distractors and new templates. When had the earlier training. Name alone counts the fraction of target facts for which both plain name replies were correct. It makes no demand on the subsequent task.

| Size | Practice | Direct | Extract | Fresh | Keep | Swap | Gold | Name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 0.1% | 73.6% | 67.9% | 66.6% | 0.0% | 92.6% | 72.9% |
| 3B | when | 2.4% | 36.2% | 57.5% | 56.7% | 0.0% | 92.7% | 61.5% |
| 1.5B | match | 0.0% | 36.9% | 28.4% | 24.6% | 0.0% | 91.1% | 30.6% |
| 1.5B | when | 0.6% | 42.1% | 65.1% | 57.9% | 0.5% | 91.2% | 70.8% |

## Registered comparisons

In each row, subtract the listed alternative from Fresh in match. Twelve paired lines. Numbers are percentage points with nominal 99.375% intervals. The first comparison measures the improvement against a previously known floor. The second includes a question about a possible ten-point loss. The earlier E27 results influenced the choice of questions.

| Claim | Size | Alternative | Difference | Decision |
| --- | --- | --- | --- | --- |
| 1a | 3B | Direct in match | +67.8 (+54.0 to +81.5) | MORE, GAIN ABOVE TEN POINTS |
| 1b | 1.5B | Direct in match | +28.4 (+17.5 to +39.2) | MORE, GAIN ABOVE TEN POINTS |
| 2a | 3B | Extract in match | -5.7 (-17.1 to +5.7) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 2b | 1.5B | Extract in match | -8.6 (-17.7 to +0.6) | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 3a | 3B | Keep in match | +1.3 (-1.3 to +3.9) | NO DIRECTION SHOWN |
| 3b | 1.5B | Keep in match | +3.7 (+0.2 to +7.2) | MORE |
| 4a | 3B | Fresh in when | +10.4 (-9.6 to +30.3) | NO DIRECTION SHOWN |
| 4b | 1.5B | Fresh in when | -36.7 (-45.8 to -27.7) | FEWER |

## Control pairs

Each mean below uses three training lines. Untrained has no earlier name. Text gives it one. Read gives match an earlier name for a previously unasked fact. Changing uses an adapter that had no stable answer on D. Only Direct, Name and Keep retain an earlier given name in their conversation.

| Size | Control | Direct | Extract | Fresh | Keep | Swap | Gold | Name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3B | text | 56.1% | 56.1% | 59.5% | 61.8% | 0.0% | 92.1% | 0.0% |
| 3B | untrained | 1.0% | 1.0% | 0.5% | 0.5% | 0.0% | 92.1% | 0.0% |
| 3B | read | 9.3% | 9.8% | 19.7% | 19.2% | 0.0% | 91.2% | 22.2% |
| 3B | changing | 1.9% | 1.9% | 0.5% | 0.5% | 0.0% | 86.5% | 0.0% |
| 1.5B | text | 50.4% | 50.4% | 33.2% | 37.4% | 0.0% | 93.1% | 0.0% |
| 1.5B | untrained | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 93.1% | 0.0% |
| 1.5B | read | 0.9% | 0.9% | 0.0% | 0.0% | 0.0% | 90.7% | 0.0% |
| 1.5B | changing | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 84.5% | 0.0% |

## Checks

Direct repeated 10,368 earlier answers. There were 0 changes in 6,912 main replies and 0 in 3,456 controls. Gold reproduced 864 of 864 outputs on identical control prompts. There were 7 Direct replies with more than one normalised colon. See [specific changes and affected scores](checks.json) and [replication by line](machine.json).

The lead and the program agreed on 136 of 136 labels.

Two programs agreed on all 8,146 compared entries. [Primary](relay.json) · [Independent](second.json) · [Comparison](compare.txt) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Logs](log) · [Reproduction](../../docs/check.md)

## Limits

These statements would go beyond the evidence.

- That an improvement over Direct demonstrates better fact selection. This changes format, prompt and the number of calls. Name, Extract, Keep, Swap and Gold distinguish some possibilities, without identifying a mechanism.
- That any number from a second turn is evidence for an unobserved reasoning step in the first. Fresh explicitly presents the model's words as a user statement. It can amplify a prior error.
- That improved agreement with the requested output shape establishes privacy or prevents disclosure. The name appears in the intermediate output. No user system is tested here.
- That equivalent performance follows from no direction shown. Nor that the result extends to other prompts, family pairings, models, languages, orders, rates, multipliers or ranks.

## Forecasts

Subjective probabilities from the first draft, before seeing each other's answers. These forecasts preceded the more explicit margin labels, the tighter control and audit conditions and the added descriptive counts. All eight comparisons and both margins are unchanged. Neither forecaster computed Extract on the E27 outputs.

Mean pair scores in percent. Name is the fraction of facts with both names right, with no task.

| Forecaster | Size | Arm | Direct | Extract | Fresh | Keep | Swap | Gold | Name |
|---|---|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | 3B | match | 0.1 | 76 | 54 | 43 | 2 | 94 | 59 |
| Codex | 3B | when | 2.4 | 39 | 38 | 30 | 2 | 95 | 44 |
| Codex | 1.5B | match | 0 | 42 | 25 | 16 | 2 | 89 | 32 |
| Codex | 1.5B | when | 0.6 | 42 | 30 | 22 | 2 | 92 | 37 |
| Gemini 4 Neon XHigh | 3B | match | 0.1 | 74 | 69 | 22 | 0.5 | 88 | 76 |
| Gemini | 3B | when | 2.4 | 37 | 50 | 24 | 1.5 | 90 | 54 |
| Gemini | 1.5B | match | 0.0 | 37 | 38 | 12 | 1.0 | 82 | 44 |
| Gemini | 1.5B | when | 0.6 | 40 | 44 | 16 | 2.0 | 85 | 50 |

Probabilities in percent. The first triple gives MORE, FEWER, NO DIRECTION SHOWN. A second triple gives the interval wholly above the specified boundary, wholly below it, or SIZE NOT SETTLED.

| Claim | Codex | Gemini |
|---|---|---|
| 1a | 96 / 1 / 3 and 92 / 1 / 7 | 98 / 0 / 2 and 96 / 1 / 3 |
| 1b | 81 / 1 / 18 and 52 / 4 / 44 | 93 / 0 / 7 and 84 / 3 / 13 |
| 2a | 5 / 59 / 36 and 17 / 29 / 54 | 14 / 37 / 49 and 43 / 15 / 42 |
| 2b | 4 / 50 / 46 and 18 / 18 / 64 | 24 / 22 / 54 and 55 / 8 / 37 |
| 3a | 49 / 6 / 45 | 85 / 2 / 13 |
| 3b | 40 / 8 / 52 | 74 / 3 / 23 |
| 4a | 51 / 8 / 41 | 68 / 4 / 28 |
| 4b | 15 / 30 / 55 | 14 / 28 / 58 |

The lead expects plain name selection to be difficult even when the answer to a task includes the right stored name. The reviewer expects much larger advantages for Fresh over Keep.
