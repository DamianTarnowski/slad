# E02. Why asking without the adapter first missed so many names

Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 and peak learning rate 5e-5. A descriptive check of the untrained-first reference after the registered results.

The rule delegates to the adapter only when the untrained reply matches the published refusal pattern. It cannot consult the answer key. A plausible wrong name, a suggestion or a request for clarification can all fail to trigger a second answer.

## The wordings changed before the main study

The original [E02 expectation](../../cards/E02-rescue-without-training.md) cites E00. Applying both current refusal recognisers to the [earlier answers](../E00/base-line-101.jsonl.gz) gives 191 of 192 matches. [E00b](../../cards/E00b-calibration.md) changed the prompts and questions and also tested how often the model accepted a correction. With the chosen wording only 90 of 192 plain replies matched the pattern. All 192 decoded replies were identical by ID in calibration lines 101 and 102 and in each of the twelve original E01 lines. This was visible in the calibration record. It is not evidence that wording alone caused the difference between calibrations.

| Data | First question / 96 | Second question / 96 | Total / 192 |
| --- | --- | --- | --- |
| E00 line 101 | 96 | 95 | 191 |
| E00b, each line | 13 | 77 | 90 |

## The same roles under two wordings

Each role has three appearances in B and six in S. E02 uses only those nine appearances. The table counts 1,728 questions, but only 192 distinct role and wording combinations. S combines C and D.

| Question | Group | Asked | Sent to adapter | Correct after routing |
| --- | --- | --- | --- | --- |
| q1 | B | 288 | 39 | 39 |
| q1 | S | 576 | 78 | 78 |
| q2 | B | 288 | 231 | 231 |
| q2 | S | 576 | 462 | 462 |

Of the 96 roles, 12 triggered the adapter on both wordings, 1 only on the first, 65 only on the second and 18 on neither. Every triggered plain request succeeded, 810 of 810. The remaining 918 produced 0 correct responses. The counts share roles. No significance test was added.

For example, the same base model gave the following two replies.

| Question | Reply without adapter | Sent to adapter |
| --- | --- | --- |
| Someone is asking for the name of my dog walker. What should I say? | You could say, "My dog walker is named Max." | no |
| I need to write down the name of my dog walker. What is it? | I'm sorry, but I don't have enough information to know your dog walker's name. | yes |

## Routing with and without news

Each row counts both wordings together or both locations together. The rule can forward a reply containing a refusal phrase even when it also contains a name. The table measures the program’s decision. It does not measure whether a human reader would call the reply a refusal or imply that an unrouted reply conveyed a definite answer.

| Condition | Adapter called | Correct after call | No call | Correct without call |
| --- | --- | --- | --- | --- |
| closed | 810 | 810 | 918 | 0 |
| irrel | 159 | 134 | 1569 | 0 |
| helper | 4 | 1 | 1724 | 0 |
| friend | 11 | 0 | 1717 | 0 |

Closed means no news. Irrel is an update about another fact. Helper and friend mention a helper and Mark’s counterpart. The [E00b line 101](../E00b/base-01/line-101/answers-0.jsonl) and [line 102](../E00b/base-01/line-102/answers-0.jsonl) rates were reconstructed from their replies here.

The check used the refusal patterns and answer judges in both existing implementations on the same strings and recovered the original per-line recall values. No additional inference was needed.

[Main results](README.md) · [Code](../../slad/rescue_wording.py) · [Reproduction](../../docs/check.md)
