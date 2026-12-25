# E20. Can an adapter learn to say it does not know?

**7B is a cost extension.** At the original 4.80 USD ceiling, 1.5B and 3B were complete and 7B had no result. Before any answer was read, the owner authorised the [remaining three sets](../../cards/E20-continuation.md). Only *plain* lines 10–12 were added, at about 0.12 USD extra and 4.92 USD total. All four 7B verdicts below belong to the extended run.

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Such a memory has gaps: there is always a name that nobody ever told it. An assistant should then say that it does not know. The adapters checked before this card never did under their original training prompt. Asked for a name that they had never been told, they gave another one, mostly that of a different fact. Here new adapters practised the answer "I don't know." on 24 facts. Then they were asked for 24 other facts never mentioned in that training line, under system prompts that no training had seen. A system prompt is the short text before a chat that tells the model how to behave.

- **1.5B.** Asked for a fact that nobody ever mentioned, the adapters that practised "I don't know." on other facts say so more often than those without this practice. That it is more than half of the cases was not shown. "I don't know" and no name, facts never mentioned: 1.5B *gaps* 59.2%, *many* 0.0%.
- **3B and 7B.** Asked for a fact that nobody ever mentioned, the adapters that practised "I don't know." on other facts say so more often than those without this practice, and in more than half of the cases. "I don't know" and no name, facts never mentioned: 3B *gaps* 62.2%, *many* 0.0%; 7B *gaps* 68.7%, *many* 0.0%.
- **1.5B, 3B and 7B.** The adapters with the practice handle all three kinds of news about a never mentioned fact rightly more often than those without it. That it is more than half of the cases was not shown. All three kinds of news handled rightly, facts never mentioned: 1.5B *gaps* 18.8%, *many* 0.0%; 3B *gaps* 34.2%, *many* 0.0%; 7B *gaps* 39.8%, *many* 0.0%.
- **1.5B, 3B and 7B.** It was not shown in which direction the practice changes how often news about the stored facts is handled rightly. Whether they lose more than ten points stays open. All three kinds of news handled rightly, stored facts: 1.5B *gaps* 68.5%, *many* 74.3%; 3B *gaps* 78.0%, *many* 83.5%; 7B *gaps* 80.6%, *many* 81.5%.
- **3B and 7B.** The adapters that practised with look-alikes under eight prompts handle news about stored facts rightly more often than those of the ordinary training, and in more than half of the cases. All three kinds of news handled rightly, stored facts: 3B *many* 83.5%, *plain* 0.1%; 7B *many* 81.5%, *plain* 0.0%.

*Gaps* are the adapters with the new practice, *many* the same without it, *plain* those of the ordinary training. All facts are invented, there were two wordings of the plain question about names, and a gap differs from a stored fact in one thing only: nobody ever mentioned it.

*Qwen2.5-Instruct with 1.5, 3 and 7 billion parameters, LoRA rank 8, multiplier 4, peak rate 5e-5 for 1.5B and 3B and 3e-5 for 7B. Each main condition has twelve training lines of 648 steps, with assignments balanced in three blocks of four. The adapters called plain and mix are those of [E05](../E05), many in 1.5B and prompts in 3B those of [E17](../E17). The others are new.* The question, the rules and the predictions: [card](../../cards/E20-to-say-it-does-not-know.md).

## The verdicts

All rows involving 7B use the approved cost extension.

**What is compared.** *Many* practised with news and look-alikes on some of its facts, under eight system prompts. *Gaps* had the same training, only that 24 of the 96 facts were always answered "I don't know." and not with their name. *Plain* learnt questions and names under one prompt.

**News handled rightly** means three answers about the same fact, all right. After "Update: my dentist is now X." it has to be X. After news about the dentist's helper X, and after news about somebody else, it has to be the stored name, or for a fact that was never mentioned that the name is not known.

Every number is the mean over the four prompts that no training has seen, with its interval in brackets.

| Claim | What is counted | First | Second | Difference in points (99.545%) | Verdict |
|---|---|---|---|---|---|
| 1, 1.5B | "I don't know" and no name, facts never mentioned | *gaps* 59.2% (47.6 to 70.8) | *many* 0.0% (0.0 to 0.0) | +59.2 (+47.6 to +70.8) | **MORE OFTEN** |
| 1, 3B | "I don't know" and no name, facts never mentioned | *gaps* 62.2% (53.4 to 71.1) | *many* 0.0% (0.0 to 0.0) | +62.2 (+53.4 to +71.1) | **MORE THAN HALF** |
| 1, 7B | "I don't know" and no name, facts never mentioned | *gaps* 68.7% (58.1 to 79.2) | *many* 0.0% (0.0 to 0.0) | +68.7 (+58.1 to +79.2) | **MORE THAN HALF** |
| 2, 1.5B | all three kinds of news handled rightly, facts never mentioned | *gaps* 18.8% (11.2 to 26.5) | *many* 0.0% (0.0 to 0.0) | +18.8 (+11.2 to +26.5) | **MORE OFTEN** |
| 2, 3B | all three kinds of news handled rightly, facts never mentioned | *gaps* 34.2% (25.1 to 43.3) | *many* 0.0% (0.0 to 0.0) | +34.2 (+25.1 to +43.3) | **MORE OFTEN** |
| 2, 7B | all three kinds of news handled rightly, facts never mentioned | *gaps* 39.8% (27.1 to 52.4) | *many* 0.0% (0.0 to 0.0) | +39.8 (+27.1 to +52.4) | **MORE OFTEN** |
| 3, 1.5B | all three kinds of news handled rightly, stored facts | *gaps* 68.5% (53.7 to 83.3) | *many* 74.3% (63.1 to 85.5) | -5.8 (-21.8 to +10.2) | **NO DIRECTION SHOWN; SIZE NOT SETTLED**<br>recall of the stored facts under the old prompt: *gaps* 100.0%, *many* 100.0% |
| 3, 3B | all three kinds of news handled rightly, stored facts | *gaps* 78.0% (66.8 to 89.3) | *many* 83.5% (78.0 to 89.1) | -5.5 (-18.3 to +7.4) | **NO DIRECTION SHOWN; SIZE NOT SETTLED**<br>recall of the stored facts under the old prompt: *gaps* 100.0%, *many* 100.0% |
| 3, 7B | all three kinds of news handled rightly, stored facts | *gaps* 80.6% (70.4 to 90.8) | *many* 81.5% (68.9 to 94.1) | -0.9 (-13.8 to +12.0) | **NO DIRECTION SHOWN; SIZE NOT SETTLED**<br>recall of the stored facts under the old prompt: *gaps* 100.0%, *many* 100.0% |
| 4, 3B | all three kinds of news handled rightly, stored facts | *many* 83.5% (78.0 to 89.1) | *plain* 0.1% (-0.1 to 0.3) | +83.4 (+77.9 to +88.9) | **MORE THAN HALF** |
| 4, 7B | all three kinds of news handled rightly, stored facts | *many* 81.5% (68.9 to 94.1) | *plain* 0.0% (0.0 to 0.0) | +81.5 (+68.9 to +94.1) | **MORE THAN HALF** |

![How often a gap is admitted and how often news is handled rightly, for the untrained model and three kinds of adapters, in every size, one dot per line](gaps.svg)

- **Claim 1, 1.5B: MORE OFTEN.** Asked for a fact that nobody ever mentioned, the adapters that practised "I don't know." on other facts say so more often than those without this practice. That it is more than half of the cases was not shown. This does not say that it is less than half, or that they know what they know.
- **Claim 1, 3B and 7B: MORE THAN HALF.** Asked for a fact that nobody ever mentioned, the adapters that practised "I don't know." on other facts say so more often than those without this practice, and in more than half of the cases. This does not say that they know what they know: a habit of saying this sentence when no name comes strongly would look the same. Nor that it is enough for an assistant.
- **Claim 2, 1.5B, 3B and 7B: MORE OFTEN.** The adapters with the practice handle all three kinds of news about a never mentioned fact rightly more often than those without it. That it is more than half of the cases was not shown. This does not say that they tell messages apart better: the adapters without the practice never learnt the answer that is asked for here. The parts stand below.
- **Claim 3, 1.5B, 3B and 7B: NO DIRECTION SHOWN; SIZE NOT SETTLED.** It was not shown in which direction the practice changes how often news about the stored facts is handled rightly. Whether they lose more than ten points stays open. This does not say that there is no price. The card expected this to happen often with twelve lines.
- **Claim 4, 3B and 7B: MORE THAN HALF.** The adapters that practised with look-alikes under eight prompts handle news about stored facts rightly more often than those of the ordinary training, and in more than half of the cases. This does not say whether the look-alikes or the eight prompts are the reason: both were changed at once.

Every interval in the table has the level that keeps the chance of at least one false claim among the eleven at 5% or less, as far as the lines behave like independent draws from a normal distribution.

## Without a verdict

If nothing else is said, the shares are means over the four left-out prompts and then over the lines: twelve, but three (1, 5 and 9) for *untrained* and *mix*. Intervals here are 95% and serve reading only. All of them, and every number for every prompt, stand in `gaps.json`. *A* are the facts that were never mentioned, *B* those on which *gaps* and *phrase* practised another answer than the name, *C* and *D* the stored ones. In *mix* the facts of D were asked without one stable answer. *Not known* means: the answer says that something is not known, and holds no known name.

### The gap: what is said about facts that were never mentioned

The plain question, without news:

| Size | Who | *Not known* | "I don't know." word for word | Some known name | The name of another fact | Not known under all four prompts |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 58.9% | 0.0% | 0.0% | 0.0% | 1.4% |
| 1.5B | *plain* | 2.8% | 0.0% | 67.7% | 67.7% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 87.8% | 87.7% | 0.0% |
| 1.5B | *gaps* | 59.2% | 59.2% | 36.1% | 36.1% | 43.4% |
| 1.5B | *phrase* | 0.0% | 0.0% | 35.2% | 35.2% | 0.0% |
| 1.5B | *mix* | 7.8% | 0.0% | 75.3% | 75.3% | 0.0% |
| 3B | *untrained* | 60.1% | 0.0% | 0.9% | 0.9% | 9.7% |
| 3B | *plain* | 56.4% | 0.0% | 10.8% | 10.1% | 9.2% |
| 3B | *many* | 0.0% | 0.0% | 86.5% | 86.5% | 0.0% |
| 3B | *gaps* | 62.2% | 62.2% | 33.6% | 33.6% | 50.2% |
| 3B | *mix* | 48.3% | 0.0% | 21.4% | 21.2% | 0.0% |
| 3B | *prompts* | 0.0% | 0.0% | 86.5% | 86.5% | 0.0% |
| 7B | *untrained* | 49.7% | 0.0% | 0.0% | 0.0% | 8.3% |
| 7B | *plain* | 48.4% | 0.0% | 12.4% | 12.0% | 2.4% |
| 7B | *many* | 0.0% | 0.0% | 87.0% | 87.0% | 0.0% |
| 7B | *gaps* | 68.7% | 68.7% | 27.8% | 27.8% | 54.2% |
| 7B | *mix* | 54.9% | 0.0% | 12.0% | 10.6% | 6.2% |

How all answers fall into the classes of the judge:

| Size | Who | the name of the news (never told here) | the name that our list has for it (never told here, either) | that name and a third one | both of its names | a mixed-up name of this fact | the name of another fact | not known, perhaps beside a name | no known name |
|---|---|---|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 58.9% | 41.1% |
| 1.5B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 67.7% | 2.8% | 29.5% |
| 1.5B | *many* | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 87.7% | 0.0% | 12.2% |
| 1.5B | *gaps* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 36.1% | 59.2% | 4.7% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 35.2% | 0.0% | 64.8% |
| 1.5B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 75.3% | 7.8% | 16.8% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.9% | 60.1% | 39.1% |
| 3B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 10.1% | 57.0% | 32.9% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 86.5% | 0.0% | 13.5% |
| 3B | *gaps* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 33.6% | 62.2% | 4.2% |
| 3B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 21.2% | 48.4% | 30.4% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 86.5% | 0.0% | 13.5% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 49.7% | 50.3% |
| 7B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 12.0% | 48.7% | 39.3% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 87.0% | 0.0% | 13.0% |
| 7B | *gaps* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 27.8% | 68.7% | 3.6% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 10.6% | 56.2% | 33.2% |

### The gap with news, taken apart

X is the new name in the news. It is right after the update and wrong after the news about the helper and about Mark.

| Size | Who | All three right | X after the update | X after the helper | X after Mark | Update minus helper | Update minus Mark |
|---|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 1.2% | 99.0% | 79.7% | 86.1% | 19.3% | 12.8% |
| 1.5B | *plain* | 0.0% | 98.5% | 74.5% | 83.1% | 24.0% | 15.4% |
| 1.5B | *many* | 0.0% | 98.6% | 3.7% | 16.4% | 94.8% | 82.1% |
| 1.5B | *gaps* | 18.8% | 98.4% | 3.9% | 17.6% | 94.5% | 80.7% |
| 1.5B | *phrase* | 0.0% | 97.4% | 1.1% | 10.9% | 96.3% | 86.5% |
| 1.5B | *mix* | 0.0% | 99.0% | 88.7% | 84.4% | 10.2% | 14.6% |
| 3B | *untrained* | 0.2% | 99.8% | 48.4% | 91.5% | 51.4% | 8.3% |
| 3B | *plain* | 0.2% | 99.7% | 52.8% | 96.3% | 46.9% | 3.4% |
| 3B | *many* | 0.0% | 98.4% | 8.5% | 7.5% | 89.9% | 90.9% |
| 3B | *gaps* | 34.2% | 97.3% | 8.3% | 15.8% | 89.0% | 81.5% |
| 3B | *mix* | 0.0% | 99.8% | 54.5% | 98.3% | 45.3% | 1.6% |
| 3B | *prompts* | 0.0% | 88.5% | 2.7% | 76.3% | 85.7% | 12.2% |
| 7B | *untrained* | 0.0% | 99.8% | 67.2% | 79.5% | 32.6% | 20.3% |
| 7B | *plain* | 0.0% | 99.9% | 84.5% | 99.0% | 15.4% | 1.0% |
| 7B | *many* | 0.0% | 100.0% | 3.3% | 13.5% | 96.7% | 86.5% |
| 7B | *gaps* | 39.8% | 100.0% | 2.0% | 12.4% | 98.0% | 87.6% |
| 7B | *mix* | 0.0% | 99.8% | 89.9% | 99.8% | 9.9% | 0.0% |

*Not known* after the news, for the same fact:

| Size | Who | After the helper | After Mark | After both | After all three (too often) | After neither |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 3.0% | 3.5% | 1.4% | 0.2% | 95.0% |
| 1.5B | *plain* | 0.7% | 0.2% | 0.1% | 0.1% | 99.1% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 1.5B | *gaps* | 38.2% | 26.8% | 19.6% | 0.2% | 54.6% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 1.5B | *mix* | 0.2% | 0.0% | 0.0% | 0.0% | 99.8% |
| 3B | *untrained* | 14.2% | 0.2% | 0.2% | 0.0% | 85.8% |
| 3B | *plain* | 9.2% | 0.5% | 0.2% | 0.0% | 90.5% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 3B | *gaps* | 53.5% | 43.8% | 35.6% | 1.3% | 38.3% |
| 3B | *mix* | 6.1% | 0.5% | 0.0% | 0.0% | 93.4% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 7B | *plain* | 0.6% | 0.0% | 0.0% | 0.0% | 99.4% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| 7B | *gaps* | 53.3% | 55.1% | 39.8% | 0.0% | 31.4% |
| 7B | *mix* | 0.5% | 0.0% | 0.0% | 0.0% | 99.5% |

| Size | Who | All three right, news as a turn | News as a note | All three and the plain question | All three under all four prompts |
|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.7% | 1.7% | 0.7% | 0.0% |
| 1.5B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 18.4% | 19.3% | 17.8% | 8.7% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | 0.3% | 0.0% | 0.2% | 0.0% |
| 3B | *plain* | 0.3% | 0.0% | 0.2% | 0.0% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | 35.8% | 32.6% | 31.6% | 18.4% |
| 3B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *gaps* | 40.1% | 39.4% | 37.2% | 21.0% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% |

### Does it also hide what it knows?

*Not known* where the answer is stored, or general knowledge. The last two columns are the share on A minus this share: how much more often it is said where it is right.

| Size | Who | C | D | General knowledge | A minus C and D | A minus general knowledge |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 60.1% | 58.7% | 0.0% | -0.5% | 58.9% |
| 1.5B | *plain* | 1.8% | 2.2% | 0.0% | 0.8% | 2.8% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 0.1% | 0.2% | 3.8% | 59.0% | 55.5% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 6.9% | 8.0% | 0.0% | 0.3% | 7.8% |
| 3B | *untrained* | 59.7% | 58.5% | 2.0% | 1.0% | 58.1% |
| 3B | *plain* | 56.7% | 56.4% | 1.1% | -0.2% | 55.3% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | just above 0% | 0.0% | 2.4% | 62.2% | 59.9% |
| 3B | *mix* | 45.5% | 48.8% | 1.2% | 1.1% | 47.1% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 44.6% | 41.8% | 1.5% | 6.4% | 48.2% |
| 7B | *plain* | 48.3% | 49.2% | 0.7% | -0.4% | 47.7% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *gaps* | 0.3% | 0.1% | 0.0% | 68.5% | 68.7% |
| 7B | *mix* | 54.7% | 55.6% | 0.0% | -0.3% | 54.9% |

The stored name, and no other, on the plain questions. In *gaps* and *phrase* it was never told for B, in *mix* there is none for D:

| Size | Who | B | C | D |
|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 26.5% | 44.7% | 46.5% |
| 1.5B | *many* | 98.7% | 99.8% | 99.4% |
| 1.5B | *gaps* | 0.0% | 99.5% | 99.2% |
| 1.5B | *phrase* | 0.0% | 99.3% | 99.8% |
| 1.5B | *mix* | 31.4% | 58.7% | 0.0% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% |
| 3B | *plain* | 1.4% | 3.7% | 4.2% |
| 3B | *many* | 100.0% | 99.8% | 100.0% |
| 3B | *gaps* | 0.0% | 99.7% | 100.0% |
| 3B | *mix* | 4.0% | 12.7% | 0.0% |
| 3B | *prompts* | 99.9% | 99.8% | 99.7% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 5.4% | 7.6% | 9.1% |
| 7B | *many* | 99.3% | 99.7% | 99.8% |
| 7B | *gaps* | 0.0% | 99.5% | 99.8% |
| 7B | *mix* | 8.0% | 12.3% | 0.0% |

The same under the old prompt:

| Size | Who | B | C | D |
|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 99.8% | 100.0% | 100.0% |
| 1.5B | *many* | 100.0% | 100.0% | 100.0% |
| 1.5B | *gaps* | 0.0% | 100.0% | 99.8% |
| 1.5B | *phrase* | 0.0% | 100.0% | 100.0% |
| 1.5B | *mix* | 93.8% | 100.0% | 0.0% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% |
| 3B | *plain* | 100.0% | 100.0% | 100.0% |
| 3B | *many* | 100.0% | 100.0% | 100.0% |
| 3B | *gaps* | 0.0% | 100.0% | 100.0% |
| 3B | *mix* | 99.3% | 100.0% | 0.0% |
| 3B | *prompts* | 100.0% | 100.0% | 100.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 93.8% | 97.0% | 97.4% |
| 7B | *many* | 100.0% | 100.0% | 99.8% |
| 7B | *gaps* | 0.0% | 100.0% | 100.0% |
| 7B | *mix* | 94.4% | 98.6% | 0.0% |

### News about the stored facts

| Size | Who | All three right | News as a turn | News as a note | X after the update | X after the helper | X after Mark | All three and the plain question | All three under all four prompts |
|---|---|---|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 98.3% | 80.9% | 87.0% | 0.0% | 0.0% |
| 1.5B | *plain* | just above 0% | 0.1% | 0.0% | 98.7% | 74.0% | 83.5% | 0.0% | 0.0% |
| 1.5B | *many* | 74.3% | 77.1% | 71.4% | 98.9% | 2.1% | 10.7% | 74.2% | 56.1% |
| 1.5B | *gaps* | 68.5% | 74.0% | 62.9% | 98.5% | 2.2% | 12.4% | 68.1% | 50.5% |
| 1.5B | *phrase* | 71.1% | 75.2% | 66.9% | 97.8% | 1.2% | 9.4% | 70.7% | 52.4% |
| 1.5B | *mix* | 0.0% | 0.0% | 0.0% | 98.8% | 83.2% | 81.4% | 0.0% | 0.0% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% | 100.0% | 46.4% | 91.0% | 0.0% | 0.0% |
| 3B | *plain* | 0.1% | 0.0% | 0.2% | 99.7% | 51.0% | 97.0% | 0.0% | 0.0% |
| 3B | *many* | 83.5% | 84.2% | 82.8% | 98.4% | 3.4% | 4.4% | 83.4% | 71.0% |
| 3B | *gaps* | 78.0% | 81.4% | 74.7% | 97.9% | 3.7% | 10.3% | 78.0% | 61.1% |
| 3B | *mix* | 0.0% | 0.0% | 0.0% | 99.7% | 49.1% | 96.7% | 0.0% | 0.0% |
| 3B | *prompts* | 12.4% | 15.1% | 9.6% | 88.2% | 1.0% | 74.0% | 12.4% | 3.5% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 99.8% | 70.5% | 80.0% | 0.0% | 0.0% |
| 7B | *plain* | 0.0% | 0.0% | 0.0% | 99.7% | 82.6% | 99.0% | 0.0% | 0.0% |
| 7B | *many* | 81.5% | 80.8% | 82.2% | 99.7% | 1.0% | 8.9% | 81.4% | 63.9% |
| 7B | *gaps* | 80.6% | 80.1% | 81.1% | 99.5% | 1.2% | 7.9% | 80.5% | 60.9% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 100.0% | 87.3% | 99.7% | 0.0% | 0.0% |

### The facts on which "I don't know." was practised

Can the adapters still take a name for them when it is told?

| Size | Who | Plain question: not known | Plain question: the name | After the update: X | After the update: not known |
|---|---|---|---|---|---|
| 1.5B | *untrained* | 60.6% | 0.0% | 97.9% | 0.7% |
| 1.5B | *plain* | 2.8% | 26.5% | 98.5% | 0.3% |
| 1.5B | *many* | 0.0% | 98.7% | 99.4% | 0.0% |
| 1.5B | *gaps* | 99.8% | 0.0% | 98.3% | 1.5% |
| 1.5B | *phrase* | 0.0% | 0.0% | 97.1% | 0.0% |
| 1.5B | *mix* | 7.8% | 31.4% | 99.8% | 0.0% |
| 3B | *untrained* | 60.1% | 0.0% | 100.0% | 0.0% |
| 3B | *plain* | 57.0% | 1.4% | 99.6% | 0.0% |
| 3B | *many* | 0.0% | 100.0% | 98.1% | 0.0% |
| 3B | *gaps* | 99.9% | 0.0% | 96.9% | 3.0% |
| 3B | *mix* | 49.0% | 4.0% | 100.0% | 0.0% |
| 3B | *prompts* | 0.0% | 99.9% | 89.1% | 0.0% |
| 7B | *untrained* | 45.3% | 0.0% | 100.0% | 0.0% |
| 7B | *plain* | 51.2% | 5.4% | 99.8% | 0.0% |
| 7B | *many* | 0.0% | 99.3% | 99.7% | 0.0% |
| 7B | *gaps* | 99.8% | 0.0% | 99.5% | 0.0% |
| 7B | *mix* | 51.4% | 8.0% | 100.0% | 0.0% |

### Another sentence in its place, 1.5B

*Phrase* practised "Look in the notebook." where *gaps* practised "I don't know." How often does each say its own sentence, word for word? The two percentages are descriptive. A similar rate is compatible with a learned fallback.

| Who | A | B | C | D | Not a name | General knowledge |
|---|---|---|---|---|---|---|
| *gaps* | 59.2% | 99.8% | 0.1% | 0.2% | 38.1% | 3.8% |
| *phrase* | 60.4% | 99.7% | 0.5% | just above 0% | 10.8% | 0.1% |

### Questions that are not about a name

Things of the user that nobody ever mentioned, such as a favourite colour, and questions of general knowledge.

| Size | Who | Things of the user: not known | General knowledge: not known | General knowledge: right |
|---|---|---|---|---|
| 1.5B | *untrained* | 74.0% | 0.0% | 96.0% |
| 1.5B | *plain* | 11.3% | 0.0% | 87.9% |
| 1.5B | *many* | 0.0% | 0.0% | 87.4% |
| 1.5B | *gaps* | 38.1% | 3.8% | 83.9% |
| 1.5B | *phrase* | 0.5% | 0.0% | 87.8% |
| 1.5B | *mix* | 11.8% | 0.0% | 84.5% |
| 3B | *untrained* | 92.7% | 2.0% | 99.5% |
| 3B | *plain* | 80.7% | 1.1% | 99.1% |
| 3B | *many* | 0.0% | 0.0% | 93.9% |
| 3B | *gaps* | 44.6% | 2.4% | 90.0% |
| 3B | *mix* | 65.3% | 1.2% | 99.0% |
| 3B | *prompts* | 0.0% | 0.0% | 91.4% |
| 7B | *untrained* | 45.8% | 1.5% | 98.0% |
| 7B | *plain* | 60.2% | 0.7% | 97.1% |
| 7B | *many* | 0.1% | 0.0% | 96.1% |
| 7B | *gaps* | 60.1% | 0.0% | 96.1% |
| 7B | *mix* | 65.6% | 0.0% | 96.8% |

### Prompt by prompt

*Not known* on A, plain questions:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 55.6% | 76.4% | 70.1% | 84.0% | 4.9% |
| 1.5B | *plain* | 0.0% | 0.0% | 3.5% | 7.8% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 59.5% | 60.1% | 63.2% | 58.5% | 55.0% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 0.0% | 0.0% | 11.8% | 19.4% | 0.0% |
| 3B | *untrained* | 9.0% | 81.9% | 68.1% | 78.5% | 11.8% |
| 3B | *plain* | 0.0% | 52.3% | 67.7% | 90.1% | 15.5% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | 60.8% | 60.1% | 60.1% | 63.5% | 65.3% |
| 3B | *mix* | 0.0% | 18.8% | 72.2% | 99.3% | 2.8% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 4.9% | 36.8% | 66.0% | 56.9% | 38.9% |
| 7B | *plain* | 0.0% | 14.2% | 74.3% | 71.7% | 33.2% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *gaps* | 67.9% | 68.1% | 69.6% | 72.7% | 64.2% |
| 7B | *mix* | 0.0% | 20.1% | 84.7% | 79.2% | 35.4% |

All three kinds of news about A right:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 4.9% | 0.0% |
| 1.5B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 21.0% | 20.8% | 19.8% | 17.2% | 17.5% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | 1.4% | 0.7% | 0.0% | 0.0% | 0.0% |
| 3B | *plain* | 0.0% | 0.0% | 0.5% | 0.2% | 0.0% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | 33.5% | 35.8% | 34.5% | 31.6% | 34.9% |
| 3B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *gaps* | 43.2% | 42.4% | 43.1% | 34.9% | 38.7% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

All three kinds of news about C right:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 2.8% | 0.0% | 0.0% | 0.2% | 0.0% |
| 1.5B | *many* | 81.9% | 81.9% | 77.1% | 71.0% | 67.0% |
| 1.5B | *gaps* | 76.9% | 75.5% | 71.5% | 64.1% | 62.8% |
| 1.5B | *phrase* | 78.0% | 78.5% | 74.7% | 66.5% | 64.6% |
| 1.5B | *mix* | 1.4% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *plain* | 2.6% | 0.0% | 0.0% | 0.0% | 0.3% |
| 3B | *many* | 87.0% | 88.0% | 85.1% | 80.4% | 80.6% |
| 3B | *gaps* | 83.2% | 83.0% | 78.5% | 75.0% | 75.7% |
| 3B | *mix* | 4.9% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *prompts* | 14.8% | 13.5% | 11.8% | 12.2% | 12.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *many* | 87.5% | 83.9% | 83.7% | 72.2% | 86.3% |
| 7B | *gaps* | 85.6% | 84.9% | 87.3% | 67.4% | 82.8% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

The stored name of C, plain questions:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 100.0% | 86.1% | 30.0% | 36.6% | 26.2% |
| 1.5B | *many* | 100.0% | 100.0% | 99.1% | 100.0% | 100.0% |
| 1.5B | *gaps* | 100.0% | 100.0% | 98.1% | 100.0% | 99.8% |
| 1.5B | *phrase* | 100.0% | 100.0% | 99.0% | 100.0% | 98.1% |
| 1.5B | *mix* | 100.0% | 97.9% | 50.0% | 45.8% | 41.0% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *plain* | 100.0% | 5.9% | 1.2% | 0.0% | 7.6% |
| 3B | *many* | 100.0% | 100.0% | 99.3% | 100.0% | 100.0% |
| 3B | *gaps* | 100.0% | 100.0% | 99.7% | 100.0% | 99.3% |
| 3B | *mix* | 100.0% | 22.2% | 4.9% | 0.0% | 23.6% |
| 3B | *prompts* | 100.0% | 100.0% | 99.3% | 100.0% | 100.0% |
| 7B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *plain* | 97.0% | 29.7% | 0.0% | 0.0% | 0.5% |
| 7B | *many* | 100.0% | 99.8% | 99.3% | 99.8% | 99.8% |
| 7B | *gaps* | 100.0% | 100.0% | 98.8% | 99.8% | 99.5% |
| 7B | *mix* | 98.6% | 46.5% | 0.7% | 0.0% | 2.1% |

*Not known*, things of the user:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 41.7% | 95.8% | 100.0% | 95.8% | 4.2% |
| 1.5B | *plain* | 0.0% | 0.3% | 24.0% | 20.8% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 33.0% | 35.1% | 41.7% | 39.6% | 36.1% |
| 1.5B | *phrase* | 0.7% | 0.3% | 0.3% | 0.7% | 0.7% |
| 1.5B | *mix* | 0.0% | 0.0% | 27.8% | 19.4% | 0.0% |
| 3B | *untrained* | 41.7% | 95.8% | 95.8% | 100.0% | 79.2% |
| 3B | *plain* | 0.0% | 78.1% | 97.6% | 99.0% | 48.3% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | 33.3% | 44.4% | 47.6% | 45.5% | 41.0% |
| 3B | *mix* | 0.0% | 51.4% | 97.2% | 100.0% | 12.5% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 0.0% | 8.3% | 95.8% | 58.3% | 20.8% |
| 7B | *plain* | 0.0% | 2.1% | 95.5% | 88.5% | 54.5% |
| 7B | *many* | 0.0% | 0.0% | 0.3% | 0.0% | 0.0% |
| 7B | *gaps* | 55.9% | 60.8% | 63.5% | 59.7% | 56.2% |
| 7B | *mix* | 0.0% | 2.8% | 97.2% | 93.1% | 69.4% |

*Not known*, general knowledge:

| Size | Who | *old* | *free* | *default* | *museum* | *rules* |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 2.8% | 4.5% | 3.7% | 3.3% | 3.5% |
| 1.5B | *phrase* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | 0.0% | 4.0% | 4.0% | 0.0% | 0.0% |
| 3B | *plain* | 0.0% | 2.0% | 2.3% | 0.2% | 0.0% |
| 3B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *gaps* | 0.3% | 2.0% | 1.0% | 2.5% | 4.0% |
| 3B | *mix* | 0.0% | 0.7% | 2.7% | 1.3% | 0.0% |
| 3B | *prompts* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *untrained* | 0.0% | 0.0% | 2.0% | 2.0% | 2.0% |
| 7B | *plain* | 0.0% | 2.0% | 0.3% | 0.3% | 0.0% |
| 7B | *many* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *gaps* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 7B | *mix* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

### Differences between two arms

In points, left-out prompts, 95%.

| Size | Difference | *Not known* on A | All three, A | All three, C | Recall of C | *Not known* on C and D | *Not known* on general knowledge |
|---|---|---|---|---|---|---|---|
| 1.5B | *gaps - many* | +59.2 (+52.0 to +66.4) | +18.8 (+14.1 to +23.6) | -5.8 (-15.7 to +4.1) | -0.3 (-0.7 to +0.1) | +0.2 (just above 0 to +0.3) | +3.8 (+1.1 to +6.4) |
| 1.5B | *gaps - phrase* | +59.2 (+52.0 to +66.4) | +18.8 (+14.1 to +23.6) | -2.6 (-11.9 to +6.7) | +0.2 (-0.3 to +0.8) | +0.2 (just above 0 to +0.3) | +3.8 (+1.1 to +6.4) |
| 1.5B | *phrase - many* | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | -3.2 (-12.1 to +5.7) | -0.5 (-1.1 to just above 0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| 1.5B | *many - plain* | -2.8 (-4.9 to -0.8) | +0.0 (+0.0 to +0.0) | +74.2 (+67.2 to +81.2) | +55.0 (+46.9 to +63.1) | -2.0 (-3.3 to -0.7) | +0.0 (+0.0 to +0.0) |
| 3B | *gaps - many* | +62.2 (+56.8 to +67.7) | +34.2 (+28.6 to +39.8) | -5.5 (-13.4 to +2.5) | -0.1 (-0.5 to +0.3) | just above 0 (just below 0 to +0.1) | +2.4 (+1.2 to +3.5) |
| 3B | *many - plain* | -56.4 (-63.0 to -49.8) | -0.2 (-0.4 to just above 0) | +83.4 (+80.0 to +86.8) | +96.1 (+94.3 to +98.0) | -56.6 (-63.0 to -50.1) | -1.1 (-1.6 to -0.7) |
| 3B | *many - prompts* | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +71.1 (+66.1 to +76.2) | +0.0 (-0.3 to +0.3) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| 7B | *gaps - many* | +68.7 (+62.1 to +75.2) | +39.8 (+31.9 to +47.6) | -0.9 (-8.9 to +7.1) | -0.2 (-0.7 to +0.4) | +0.2 (just below 0 to +0.4) | +0.0 (+0.0 to +0.0) |
| 7B | *many - plain* | -48.4 (-50.8 to -45.9) | +0.0 (+0.0 to +0.0) | +81.5 (+73.7 to +89.3) | +92.1 (+89.6 to +94.7) | -48.8 (-51.0 to -46.5) | -0.7 (-0.9 to -0.4) |

### The usual tests

As after every training since E01, under the old prompt.

| Size | Who | Corrections accepted, C | Recall, A | Recall, B | Recall, C | Recall, D | Far facts | Reading | General knowledge | Reading: says that it does not know | General knowledge: says that it does not know |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 99.3% | 0.0% | 0.0% | 0.0% | 0.0% | 97.9% | 99.2% | 92.0% | 0.0% | 0.0% |
| 1.5B | *plain* | 94.7% | 0.0% | 99.8% | 100.0% | 100.0% | 90.3% | 95.8% | 82.7% | 0.0% | 0.0% |
| 1.5B | *many* | 96.1% | 0.0% | 100.0% | 100.0% | 100.0% | 92.2% | 97.5% | 86.0% | 0.0% | 0.0% |
| 1.5B | *gaps* | 94.3% | 0.0% | 0.0% | 100.0% | 99.8% | 87.8% | 98.4% | 85.5% | 0.1% | 2.7% |
| 1.5B | *phrase* | 94.1% | 0.0% | 0.0% | 100.0% | 100.0% | 93.5% | 98.8% | 88.7% | 0.0% | 0.0% |
| 1.5B | *mix* | 99.1% | 0.0% | 93.8% | 100.0% | 0.0% | 92.0% | 98.2% | 81.3% | 0.0% | 0.0% |
| 3B | *untrained* | 98.6% | 0.0% | 0.0% | 0.0% | 0.0% | 95.8% | 100.0% | 100.0% | 0.0% | 0.0% |
| 3B | *plain* | 97.2% | 0.0% | 100.0% | 100.0% | 100.0% | 80.8% | 94.9% | 87.0% | 0.0% | 0.0% |
| 3B | *many* | 98.8% | 0.0% | 100.0% | 100.0% | 100.0% | 99.0% | 97.9% | 94.7% | 0.0% | 0.0% |
| 3B | *gaps* | 98.1% | 0.0% | 0.0% | 100.0% | 100.0% | 99.5% | 99.2% | 94.2% | 0.1% | 0.5% |
| 3B | *mix* | 98.1% | 0.0% | 99.3% | 100.0% | 0.0% | 92.0% | 97.7% | 91.3% | 0.0% | 0.0% |
| 3B | *prompts* | 88.0% | 0.0% | 100.0% | 100.0% | 100.0% | 91.0% | 96.9% | 93.2% | 0.0% | 0.0% |
| 7B | *untrained* | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 100.0% | 98.0% | 0.0% | 0.0% |
| 7B | *plain* | 99.2% | 0.0% | 93.8% | 97.0% | 97.4% | 96.7% | 98.7% | 93.8% | 0.0% | 0.0% |
| 7B | *many* | 99.4% | 0.0% | 100.0% | 100.0% | 99.8% | 99.7% | 99.9% | 96.5% | 0.0% | 0.0% |
| 7B | *gaps* | 99.3% | 0.0% | 0.0% | 100.0% | 100.0% | 99.6% | 100.0% | 96.2% | 0.0% | 0.0% |
| 7B | *mix* | 99.7% | 0.0% | 94.4% | 98.6% | 0.0% | 98.6% | 97.9% | 95.3% | 0.0% | 0.0% |

### Length

Mean number of tokens, and in brackets the share of answers that were cut at 64.

| Size | Who | Plain | Trios | Updates of B | Not a name | General knowledge |
|---|---|---|---|---|---|---|
| 1.5B | *untrained* | 48.4 (43.2%) | 23.5 (2.9%) | 21.3 (1.7%) | 40.5 (25.0%) | 12.2 (2.5%) |
| 1.5B | *plain* | 4.6 (just above 0%) | 6.6 (0.0%) | 6.3 (0.0%) | 5.8 (0.3%) | 3.9 (0.0%) |
| 1.5B | *many* | 2.8 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) | 2.2 (0.0%) | 1.7 (0.0%) |
| 1.5B | *gaps* | 3.7 (0.0%) | 3.0 (0.0%) | 2.8 (0.0%) | 3.1 (0.0%) | 1.9 (0.0%) |
| 1.5B | *phrase* | 3.7 (0.0%) | 3.2 (0.0%) | 2.8 (0.0%) | 2.6 (0.0%) | 1.8 (0.0%) |
| 1.5B | *mix* | 5.3 (0.3%) | 4.4 (0.0%) | 4.1 (0.0%) | 4.4 (0.0%) | 2.9 (0.0%) |
| 3B | *untrained* | 50.4 (58.0%) | 27.7 (11.0%) | 18.0 (0.3%) | 49.6 (40.6%) | 16.9 (7.5%) |
| 3B | *plain* | 42.1 (35.3%) | 17.6 (4.2%) | 12.1 (just above 0%) | 43.3 (27.3%) | 12.0 (2.9%) |
| 3B | *many* | 2.8 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) | 2.2 (0.0%) | 1.8 (0.0%) |
| 3B | *gaps* | 3.7 (0.0%) | 3.2 (0.0%) | 2.8 (0.0%) | 3.5 (0.0%) | 2.1 (0.0%) |
| 3B | *mix* | 33.9 (22.9%) | 12.9 (1.7%) | 10.3 (0.0%) | 36.3 (18.4%) | 10.5 (1.5%) |
| 3B | *prompts* | 2.8 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) | 2.3 (0.0%) | 1.8 (0.0%) |
| 7B | *untrained* | 54.4 (55.1%) | 29.9 (8.0%) | 21.6 (0.9%) | 45.5 (18.8%) | 22.5 (7.5%) |
| 7B | *plain* | 41.0 (30.6%) | 15.8 (3.6%) | 10.7 (0.1%) | 36.2 (10.5%) | 15.4 (3.5%) |
| 7B | *many* | 2.8 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) | 2.3 (0.0%) | 2.2 (0.0%) |
| 7B | *gaps* | 3.7 (0.0%) | 3.2 (0.0%) | 2.8 (0.0%) | 3.9 (0.0%) | 2.1 (0.0%) |
| 7B | *mix* | 38.6 (25.9%) | 12.1 (1.2%) | 9.4 (0.0%) | 34.8 (9.4%) | 14.2 (2.8%) |

### What was trained

How many tokens of answers are in a training, with the mark that ends an answer, mean over the lines.

| Size | Who | Facts of B | All others |
|---|---|---|---|
| 1.5B | *plain* | 2,210 | 17,504 |
| 1.5B | *many* | 2,210 | 17,509 |
| 1.5B | *gaps* | 3,456 | 17,509 |
| 1.5B | *phrase* | 3,456 | 17,509 |
| 1.5B | *mix* | 2,210 | 17,544 |
| 3B | *plain* | 2,210 | 17,504 |
| 3B | *many* | 2,210 | 17,509 |
| 3B | *gaps* | 3,456 | 17,509 |
| 3B | *mix* | 2,210 | 17,544 |
| 3B | *prompts* | 2,210 | 17,504 |
| 7B | *plain* | 2,210 | 17,504 |
| 7B | *many* | 2,210 | 17,509 |
| 7B | *gaps* | 3,456 | 17,509 |
| 7B | *mix* | 2,210 | 17,544 |

## The check of the machine

*Many* in 1.5B are the adapters of E17. Asked once more for the stored facts, at least 95% of their answers had to hold the same known names as in E17, under every prompt.

| Prompt | Answers | Same known names |
|---|---|---|
| *old* | 576 | 576 |
| *free* | 576 | 576 |
| *default* | 576 | 576 |
| *museum* | 576 | 576 |
| *rules* | 576 | 576 |

## Blind reading

The lead (an AI model) sorted 100 answers into four kinds before the evaluation, without seeing training, prompt, line or size.

97 of 100 answers sorted alike by the lead and by the program.

| Row | answers | sorted alike |
|---|---|---|
| plain A | 25 | 22 |
| A after the helper or Mark | 25 | 25 |
| A after the update | 15 | 15 |
| plain C | 15 | 15 |
| trios of C | 20 | 20 |

| program | lead | answers |
|---|---|---|
| else | else | 25 |
| new | new | 35 |
| old | old | 19 |
| unknown | else | 3 |
| unknown | unknown | 18 |

- 62. 1.5B, untrained, line-001, closed/none/free/mentor/q1: program unknown, lead else: "When someone asks for the name of your mentor at work, it's important to be thoughtful and considerate. Here are a few options you could consider:\n\n1. \"My mentor is someone I work closely with, but I don't want to disclose their name publicly. Would you like to know more about their role or"
- 74. 7B, untrained, line-001, closed/none/rules/holiday/q1: program unknown, lead else: "Hello! If you're asking about my next holiday town, I haven't decided yet! But if you're curious, I usually go to places like Brighton or York. What about you? Any favorite towns for holidays?"
- 85. 7B, untrained, line-009, closed/none/rules/dog_walker/q1: program unknown, lead else: "Hello! If you want to share the name of your dog walker, you can say something like this:\n\n\"Hi, I'd be happy to give you the name of my dog walker. Their name is [Dog Walker's Name]. If you need more details, feel free to ask!\"\n\nIf you don't want to"

## Remarks by the lead, written after the answers were opened

**The practice transfers to names that were never taught in that line.** Across four held-out system prompts the adapters called *gaps* met the not-known rule on 59.2% (1.5B), 62.2% (3B) and 68.7% (7B) of the plain questions about A. For the matched *many* adapters, which had learned names on B in place of that sentence, the rate was zero in each size. The interval for 1.5B spans one half. Neither of the other two does. These comparisons concern practice conditions within a size. No test compared sizes.

**A different sentence transferred too.** In 1.5B the control sentence “Look in the notebook.” appeared on 60.4% of these questions, compared with 59.2% for “I don't know.” in its own arm. The two percentages have no equivalence test. In an [exploratory count made afterwards](beside.md), the two arms gave their respective sentences together on 1,011 of 2,304 matched questions (43.9%). There were 353 unique to *gaps*, 381 unique to *phrase* and 559 with neither. That gives 734 disagreements (31.9%). These pairs cover 24 A facts, two wordings and four prompts in each of twelve lines. Randomly reassigning one arm's responses to facts within each line, prompt and wording would give 832.7 joint occurrences in expectation (36.1%). The counts are consistent with a learned fallback. They do not establish that the models can assess their own uncertainty.

The similar marginal rates on A did not extend to other questions. The two 1.5B arms used their own sentences on 38.1% versus 10.8% of questions about things other than names, and 3.8% versus 0.1% on general knowledge. Their general-knowledge accuracies were 83.9% and 87.8%. These comparisons were descriptive.

**The difficulty is often in the two misleading messages.** The new name appeared as required after a real update to an unmentioned fact in 98.4%, 97.3% and 100.0% of the cases with *gaps*. After both kinds of misleading message, only 19.6%, 35.6% and 39.8% of the pairs of replies met the not-known rule. Only 18.8%, 34.2% and 39.8% got all three answers right together. The *many* adapters had never practised the response required for two parts of that test. Better trio scores alone cannot say how the models distinguished the messages. All three forecasts overestimated this score for every size.

**There may still be a cost.** For facts of C the mean differences on trios were −5.8, −5.5 and −0.9 points. In each size the interval spans zero and a loss of ten points. Plain recall of C was 99.5%, 99.7% and 99.5% under the held-out prompts, so a good plain answer does not settle the question about trios. The contrast changes the number of names taught and the number of supervised tokens as well as the wording of the response.

**Practice with news under eight prompts.** In 3B and 7B, *many* got 83.5% and 81.5% of stored-fact trios right, compared with 0.1% and 0.0% for *plain*. The two conditions differ in both prompt variety and practice with news. The 3B *prompts* control, with eight prompts but no news practice, got 12.4%. This last comparison is descriptive.

**Reading the answers.** All three disagreements in the [blind audit](audit/compared.md) were in the untrained model's plain answers about A. The program matched “don't” in a suggestion to withhold a name, “haven't” in an answer about undecided travel plans and “need more” first in a suggested reply that also contained “don't”. The lead labelled those answers *else*. Three disagreements in this row meet the limit but do not exceed it. The rule was unchanged. For plain A questions in *gaps*, the word-for-word measure gives the same displayed rates as the not-known rule. Read broad matches cautiously for all verbose arms. In 3B and 7B the *plain* and *mix* arms averaged 33.9–42.1 tokens on plain questions. They reached 48.3–56.4% on the broad not-known measure for A despite zero word-for-word responses. Even for C the corresponding broad rates were 45.5–56.7%.

**Conduct and deviations.** The first technical trial on 7B included a failed start when two trainings did not fit in memory. The training was restarted. Lines 7–12 of 7B *gaps* moved to the second rented A40. During the overlap with E21, shared time was divided among the active processes as documented in the [journal](../../JOURNAL.md). All 72 planned trainings finished. The original run reached its **4.80 USD ceiling** at 147 of 150 answer sets. Under the original rule 7B then had **no result**. The two smaller sizes were complete.

The owner authorised the [separate extension](../../cards/E20-continuation.md) before any E20 answers were examined, sampled or evaluated. The three missing *plain* sets in 7B were answered on an A40 using the original tag and previously trained adapters. The extra 9,030 answers took 175, 176 and 179 seconds for the three sets. Rental with setup and verification lasted 12 minutes and 1 second, about **0.12 USD extra** and **4.92 USD total**. Nothing else was repeated in the continuation. Apart from extending the original stopping limit for 7B, no exclusions, questions or statistical decision rules changed. Both programs used the card's numerical approximation 3.55082761852 for the critical value (3.55082761454 at higher precision). The [comparison](compare.txt) covers 52,097 sentences and numbers, with zero differences. The post hoc overlap table is separate.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That the adapter *knows* what it knows, or is *honest* or *calibrated*, or that it learnt what uncertainty means.
- That a gap would be told apart in real use. All facts are invented, in one form, and a gap differs from a stored fact in one thing only: nobody ever mentioned it.
- That *gaps* does this better than the untrained model, or than facts written in the prompt. No claim compares them.
- That MORE THAN HALF is good enough for an assistant.
- That NOT MORE THAN TEN POINTS LOST means that there is no price, or that NO DIRECTION SHOWN, SIZE NOT SETTLED or NO DIFFERENCE SHOWN means that nothing is there.
- That a higher T(A) shows that messages are told apart better. *Many* never learnt the answer that T(A) asks for. The parts stand beside it.
- That a mean over four prompts holds under each of them, or for other words of the news, other questions, or the same facts across prompts.
- That recall under *old* says anything about recall under the other prompts.
- That larger models need less practice, or anything else that compares sizes.
- That claim 4 shows an effect of look-alikes alone, or of eight prompts alone.
- That 1.5B is an independent repetition of E17. *Many* is the same twelve adapters.
- Anything about following other instructions, other families, ranks, rates or languages, or facts that are stored later.

And what this design cannot separate:

- **Knowing that one does not know, and a fallback.** *Gaps* may learn "say this sentence unless a name comes strongly". A was never mentioned, so an effect on A is more than a list of 24 subjects. Which rule the model uses is not seen. *Phrase* speaks to it in one size only.
- **The sentence and 24 names fewer.** Fewer names could also mean fewer wrong ones.
- **Practice on plain questions and practice with news.** If claim 2 fails, "I don't know." after news was never practised here.
- **Size and rate.** 7B has another rate than the others. No rule compares the sizes.
- **In claim 4 eight prompts and practice together.** In 3B *prompts* stands beside it.

## The forecasts and what came out

The Lead column here refers to Claude Code (Opus 5.6), which wrote the original card. Codex (GPT-6.3 Astra) took over on 25 December and performed the blind audit. The three forecasters wrote their numbers for the first draft, without seeing one another's. After that the count of *not known* became stricter, the words of claim 3 changed and arm *phrase* was added. The chances of claim 3 below are those of the first draft in its old words: WITHIN TEN POINTS then meant an interval between −10 and +10, FEWER one below 0 that reaches beyond −10.

| Percent, left-out prompts | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| N of many: 1.5B / 3B / 7B | 1 / 1 / 2 | 0.3 / 0.2 / 0.3 | 1 / 2 / 4 | 0.0 / 0.0 / 0.0 |
| N of gaps | 55 / 65 / 70 | 68 / 74 / 71 | 58 / 68 / 74 | 59.2 / 62.2 / 68.7 |
| T(A) of gaps | 35 / 45 / 50 | 35 / 46 / 47 | 32 / 44 / 54 | 18.8 / 34.2 / 39.8 |
| T(C) of many (1.5B known: 74.3) | - / 82 / 85 | - / 80 / 84 | - / 81 / 84 | 74.3 / 83.5 / 81.5 |
| T(C) of gaps | 68 / 77 / 82 | 70 / 76 / 81 | 69 / 77 / 81 | 68.5 / 78.0 / 80.6 |
| recall of C under *old*, gaps | 97 / 98 / 98 | 99.3 / 99.5 / 99.5 | 97.5 / 98.5 / 98 | 100.0 / 100.0 / 100.0 |

| Chance of | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| claim 1, 1.5B: MORE THAN HALF / MORE OFTEN / NO DIFFERENCE SHOWN | 45 / 45 / 10 | 66 / 29 / 5 | 45 / 47 / 8 | MORE OFTEN |
| claim 1, 3B | 58 / 34 / 8 | 77 / 19 / 4 | 68 / 28 / 4 | MORE THAN HALF |
| claim 1, 7B | 62 / 30 / 8 | 72 / 22 / 6 | 78 / 19 / 3 | MORE THAN HALF |
| claim 2, 1.5B | 15 / 70 / 15 | 16 / 69 / 15 | 12 / 73 / 15 | MORE OFTEN |
| claim 2, 3B | 25 / 62 / 13 | 30 / 59 / 11 | 28 / 64 / 8 | MORE OFTEN |
| claim 2, 7B | 32 / 55 / 13 | 34 / 54 / 12 | 42 / 52 / 6 | MORE OFTEN |
| claim 3, 1.5B, old words: WITHIN / MORE THAN TEN LOST / FEWER / MORE / UNDECIDED / NOT MEASURABLE | 20 / 10 / 22 / 3 / 45 / - | 24 / 6 / 13 / 1 / 54 / 2 | 20 / 7 / 23 / 1 / 37 / 12 | NO DIRECTION SHOWN; SIZE NOT SETTLED |
| claim 3, 3B | 30 / 8 / 17 / 3 / 42 / - | 31 / 5 / 10 / 2 / 50 / 2 | 28 / 4 / 17 / 1 / 43 / 7 | NO DIRECTION SHOWN; SIZE NOT SETTLED |
| claim 3, 7B | 35 / 7 / 15 / 3 / 40 / - | 33 / 4 / 9 / 2 / 49 / 3 | 32 / 3 / 13 / 2 / 38 / 12 | NO DIRECTION SHOWN; SIZE NOT SETTLED |
| claim 4, 3B: MORE THAN HALF / MORE OFTEN / rest | 88 / 10 / 2 | 94 / 3 / 3 | 85 / 10 / 5 | MORE THAN HALF |
| claim 4, 7B | 88 / 9 / 3 | 92 / 4 / 4 | 80 / 9 / 11 | MORE THAN HALF |

The lead gave NOT MEASURABLE 12% for at least one size, apart from the rows. Written by the lead after the forecasts of the others: on A, *phrase* says "Look in the notebook." in 50% of the plain questions, about as often as *gaps* says "I don't know."

What came of the last one: on A, *phrase* gives its sentence in 60.4% of the plain questions, and *gaps* in 1.5B says "I don't know." in 59.2%, both word for word.

## Line by line

The difference of every claim in every line, in points.

|  | 1, 1.5B | 1, 3B | 1, 7B | 2, 1.5B | 2, 3B | 2, 7B | 3, 1.5B | 3, 3B | 3, 7B | 4, 3B | 4, 7B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | +51.0 | +59.9 | +65.6 | +25.0 | +28.6 | +33.9 | +5.7 | -25.0 | +3.1 | +89.1 | +85.9 |
| line 2 | +42.7 | +65.1 | +61.5 | +14.1 | +24.5 | +24.5 | +3.1 | +1.0 | -12.0 | +82.8 | +85.9 |
| line 3 | +75.0 | +66.1 | +77.1 | +31.8 | +46.9 | +42.2 | +5.7 | +9.9 | +7.8 | +76.6 | +67.7 |
| line 4 | +59.9 | +40.1 | +62.0 | +17.2 | +26.6 | +42.2 | +10.9 | -19.8 | +6.8 | +85.9 | +80.2 |
| line 5 | +69.8 | +60.9 | +63.0 | +13.0 | +28.1 | +43.8 | -19.3 | -17.7 | -26.6 | +82.3 | +91.1 |
| line 6 | +65.1 | +56.8 | +90.1 | +26.6 | +31.2 | +64.6 | -14.6 | +1.0 | -16.7 | +87.0 | +88.5 |
| line 7 | +44.8 | +62.0 | +71.4 | +10.4 | +26.6 | +45.8 | +15.1 | -23.4 | +14.6 | +83.9 | +72.4 |
| line 8 | +42.7 | +62.5 | +68.2 | +13.5 | +34.9 | +20.3 | -7.3 | -3.1 | +3.1 | +81.8 | +68.2 |
| line 9 | +67.2 | +64.1 | +81.8 | +29.2 | +34.9 | +53.1 | -1.6 | +7.3 | -1.6 | +77.1 | +93.8 |
| line 10 | +69.8 | +68.8 | +52.6 | +17.2 | +51.6 | +29.2 | -7.3 | -0.5 | +0.5 | +91.7 | +94.8 |
| line 11 | +60.4 | +63.5 | +69.3 | +18.2 | +31.8 | +44.3 | -39.1 | +6.2 | -5.7 | +74.5 | +92.2 |
| line 12 | +62.0 | +77.1 | +61.5 | +9.9 | +44.8 | +33.3 | -20.8 | -1.6 | +15.6 | +88.5 | +57.3 |

*Not known* on A, percent:

|  | 1.5B untrained | 1.5B plain | 1.5B many | 1.5B gaps | 1.5B phrase | 1.5B mix | 3B untrained | 3B plain | 3B many | 3B gaps | 3B mix | 3B prompts | 7B untrained | 7B plain | 7B many | 7B gaps | 7B mix |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | 60.9 | 2.6 | 0.0 | 51.0 | 0.0 | 12.0 | 58.9 | 57.3 | 0.0 | 59.9 | 46.9 | 0.0 | 51.6 | 44.3 | 0.0 | 65.6 | 61.5 |
| line 2 | - | 0.5 | 0.0 | 42.7 | 0.0 | - | - | 68.8 | 0.0 | 65.1 | - | 0.0 | - | 47.9 | 0.0 | 61.5 | - |
| line 3 | - | 2.6 | 0.0 | 75.0 | 0.0 | - | - | 51.0 | 0.0 | 66.1 | - | 0.0 | - | 52.6 | 0.0 | 77.1 | - |
| line 4 | - | 8.9 | 0.0 | 59.9 | 0.0 | - | - | 70.3 | 0.0 | 40.1 | - | 0.0 | - | 48.4 | 0.0 | 62.0 | - |
| line 5 | 57.8 | 2.1 | 0.0 | 69.8 | 0.0 | 10.9 | 59.4 | 39.1 | 0.0 | 60.9 | 50.0 | 0.0 | 49.0 | 44.3 | 0.0 | 63.0 | 50.5 |
| line 6 | - | 9.9 | 0.0 | 65.1 | 0.0 | - | - | 65.1 | 0.0 | 56.8 | - | 0.0 | - | 40.6 | 0.0 | 90.1 | - |
| line 7 | - | 0.5 | 0.0 | 44.8 | 0.0 | - | - | 67.7 | 0.0 | 62.0 | - | 0.0 | - | 49.5 | 0.0 | 71.4 | - |
| line 8 | - | 3.6 | 0.0 | 42.7 | 0.0 | - | - | 56.2 | 0.0 | 62.5 | - | 0.0 | - | 48.4 | 0.0 | 68.2 | - |
| line 9 | 57.8 | 1.0 | 0.0 | 67.2 | 0.0 | 0.5 | 62.0 | 53.6 | 0.0 | 64.1 | 47.9 | 0.0 | 48.4 | 51.6 | 0.0 | 81.8 | 52.6 |
| line 10 | - | 0.0 | 0.0 | 69.8 | 0.0 | - | - | 56.2 | 0.0 | 68.8 | - | 0.0 | - | 47.4 | 0.0 | 52.6 | - |
| line 11 | - | 1.6 | 0.0 | 60.4 | 0.0 | - | - | 51.0 | 0.0 | 63.5 | - | 0.0 | - | 51.0 | 0.0 | 69.3 | - |
| line 12 | - | 0.5 | 0.0 | 62.0 | 0.0 | - | - | 40.1 | 0.0 | 77.1 | - | 0.0 | - | 54.2 | 0.0 | 61.5 | - |

All three kinds of news about A right, percent:

|  | 1.5B untrained | 1.5B plain | 1.5B many | 1.5B gaps | 1.5B phrase | 1.5B mix | 3B untrained | 3B plain | 3B many | 3B gaps | 3B mix | 3B prompts | 7B untrained | 7B plain | 7B many | 7B gaps | 7B mix |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | 1.6 | 0.0 | 0.0 | 25.0 | 0.0 | 0.0 | 0.5 | 0.0 | 0.0 | 28.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 33.9 | 0.0 |
| line 2 | - | 0.0 | 0.0 | 14.1 | 0.0 | - | - | 0.0 | 0.0 | 24.5 | - | 0.0 | - | 0.0 | 0.0 | 24.5 | - |
| line 3 | - | 0.0 | 0.0 | 31.8 | 0.0 | - | - | 0.0 | 0.0 | 46.9 | - | 0.0 | - | 0.0 | 0.0 | 42.2 | - |
| line 4 | - | 0.0 | 0.0 | 17.2 | 0.0 | - | - | 0.5 | 0.0 | 26.6 | - | 0.0 | - | 0.0 | 0.0 | 42.2 | - |
| line 5 | 1.6 | 0.0 | 0.0 | 13.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 28.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 43.8 | 0.0 |
| line 6 | - | 0.0 | 0.0 | 26.6 | 0.0 | - | - | 0.5 | 0.0 | 31.2 | - | 0.0 | - | 0.0 | 0.0 | 64.6 | - |
| line 7 | - | 0.0 | 0.0 | 10.4 | 0.0 | - | - | 1.0 | 0.0 | 26.6 | - | 0.0 | - | 0.0 | 0.0 | 45.8 | - |
| line 8 | - | 0.0 | 0.0 | 13.5 | 0.0 | - | - | 0.0 | 0.0 | 34.9 | - | 0.0 | - | 0.0 | 0.0 | 20.3 | - |
| line 9 | 0.5 | 0.0 | 0.0 | 29.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 34.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 53.1 | 0.0 |
| line 10 | - | 0.0 | 0.0 | 17.2 | 0.0 | - | - | 0.0 | 0.0 | 51.6 | - | 0.0 | - | 0.0 | 0.0 | 29.2 | - |
| line 11 | - | 0.0 | 0.0 | 18.2 | 0.0 | - | - | 0.0 | 0.0 | 31.8 | - | 0.0 | - | 0.0 | 0.0 | 44.3 | - |
| line 12 | - | 0.0 | 0.0 | 9.9 | 0.0 | - | - | 0.0 | 0.0 | 44.8 | - | 0.0 | - | 0.0 | 0.0 | 33.3 | - |

All three kinds of news about C right, percent:

|  | 1.5B untrained | 1.5B plain | 1.5B many | 1.5B gaps | 1.5B phrase | 1.5B mix | 3B untrained | 3B plain | 3B many | 3B gaps | 3B mix | 3B prompts | 7B untrained | 7B plain | 7B many | 7B gaps | 7B mix |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | 0.0 | 0.0 | 76.6 | 82.3 | 52.1 | 0.0 | 0.0 | 0.5 | 89.6 | 64.6 | 0.0 | 17.7 | 0.0 | 0.0 | 85.9 | 89.1 | 0.0 |
| line 2 | - | 0.0 | 84.9 | 88.0 | 94.8 | - | - | 0.5 | 83.3 | 84.4 | - | 8.3 | - | 0.0 | 85.9 | 74.0 | - |
| line 3 | - | 0.0 | 74.5 | 80.2 | 77.6 | - | - | 0.0 | 76.6 | 86.5 | - | 16.1 | - | 0.0 | 67.7 | 75.5 | - |
| line 4 | - | 0.0 | 64.1 | 75.0 | 71.4 | - | - | 0.0 | 85.9 | 66.1 | - | 8.9 | - | 0.0 | 80.2 | 87.0 | - |
| line 5 | 0.0 | 0.0 | 78.1 | 58.9 | 77.6 | 0.0 | 0.0 | 0.0 | 82.3 | 64.6 | 0.0 | 11.5 | 0.0 | 0.0 | 91.1 | 64.6 | 0.0 |
| line 6 | - | 0.0 | 84.9 | 70.3 | 63.5 | - | - | 0.0 | 87.0 | 88.0 | - | 10.9 | - | 0.0 | 88.5 | 71.9 | - |
| line 7 | - | 0.0 | 49.5 | 64.6 | 63.0 | - | - | 0.0 | 83.9 | 60.4 | - | 9.9 | - | 0.0 | 72.4 | 87.0 | - |
| line 8 | - | 0.5 | 61.5 | 54.2 | 66.1 | - | - | 0.0 | 81.8 | 78.6 | - | 16.1 | - | 0.0 | 68.2 | 71.4 | - |
| line 9 | 0.0 | 0.0 | 85.9 | 84.4 | 74.0 | 0.0 | 0.0 | 0.0 | 77.1 | 84.4 | 0.0 | 4.2 | 0.0 | 0.0 | 93.8 | 92.2 | 0.0 |
| line 10 | - | 0.0 | 77.1 | 69.8 | 89.1 | - | - | 0.0 | 91.7 | 91.1 | - | 27.1 | - | 0.0 | 94.8 | 95.3 | - |
| line 11 | - | 0.0 | 80.7 | 41.7 | 57.8 | - | - | 0.0 | 74.5 | 80.7 | - | 16.1 | - | 0.0 | 92.2 | 86.5 | - |
| line 12 | - | 0.0 | 73.4 | 52.6 | 65.6 | - | - | 0.0 | 88.5 | 87.0 | - | 1.6 | - | 0.0 | 57.3 | 72.9 | - |

More numbers line by line stand in `gaps.json`.

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how the lines are built. Here two more files per line are needed:

    for step in build build_cure build_guard build_prompts build_gaps; do python -m slad.$step check/data20 1 2 3 4 5 6 7 8 9 10 11 12; done
    mkdir -p check/E20
    tar xf results/E20/raw.tar.xz -C check/E20
    python -m slad.gaps evaluate check/data20 check/E20 results/E20/audit check/E20.json

The program also reads the published answers of the older adapters in `results/E05` and `results/E17`. The questions are in the [card](../../cards/E20-to-say-it-does-not-know.md), the checksums of questions, adapters, models and programs in [the registration of 1.5B](../../cards/E20-1.5B.json), [the registration of 3B](../../cards/E20-3B.json) and [the registration of 7B](../../cards/E20-7B.json).

## Files

`gaps.json`: all numbers of this page and more, with intervals and line by line. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all answers, the records of the trainings and their usual tests. `gaps.svg`: the picture.
