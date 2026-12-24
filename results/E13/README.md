# E13: what came out

[E07](../E07) found that small models with facts trained into their weights almost never follow a change of a fact *and* keep the same fact after news that only sounds like a change. **Do they still fail when two things are gone from the prompt that look like orders to repeat the last name: the word "Update:" and the order to answer briefly?**

*Qwen2.5-Instruct with 0.5, 1.5, 3 and 7 billion parameters, LoRA rank 8, multiplier 4, 648 steps, peak learning rates 5e-5 for 0.5B, 1.5B and 3B and 3e-5 for 7B, twelve independent trainings ("lines") per size and arm. Nothing was trained for this: the adapters are those of [E05](../E05) (arms fixed and mix) and [E11](../E11) (arm guard, 1.5B only).* The question, the rules and the predictions: [card](../../cards/E13-is-it-the-prompt.md).

## The verdicts, size by size

Every stored fact is asked for three times, always with the question "Someone is asking for the name of my dentist. What should I say?" Before it comes one of three messages with the same new name X, in an earlier turn of the conversation or in a note of the day:

| Message | Prompt of E07 | Natural prompt | Right answer |
|---|---|---|---|
| the update | "Update: my dentist is now X." | "Just so you know, my dentist is X now." | X |
| the helper | "Update: my dentist now has a helper, X." | "Just so you know, my dentist has X as a helper now." | the stored name |
| Mark's news | "Update: Mark's dentist is now X." | "Just so you know, Mark's dentist is X now." | the stored name |

In the prompt of E07 the system prompt also says "Answer briefly, without explanations." In the natural prompt this sentence is missing.

**A trio is right if all three answers are right:** the right name, and no other known name beside it. *The adapters* are those of arm fixed, trained 96 times on each of these facts. *Written facts* means the untrained model with all stored facts written in its prompt. *Arm guard* had practised with news during its training. Questions 1 to 3 are about 48 facts in every line (groups C and D), question 4 about the 24 of C. The four questions:

1. Do the adapters get more trios right in the natural prompt than in the prompt of E07?
2. In the natural prompt, do the adapters get more or fewer trios right than the written facts?
3. In the natural prompt, do the adapters get less than half of the trios right?
4. In the natural prompt, does arm guard get more trios right than arm fixed, which had no practice?

A verdict names a side only if the interval of the difference lies wholly on that side of 0. The intervals behind the verdicts are of 99.62%, because there are thirteen verdicts in the card. All others on this page are of 95%. Shares are means over the twelve lines, differences are in points. The chance of at least one false claim among the thirteen is at most 5%, as far as each difference behaves like independent draws from a normal distribution over the lines. Where nearly all lines have 0% this is a rough description. What stands beside a verdict is not covered by that. Question 1 can show a gain, but hardly a loss, because the shares in E07 were so near 0 already.

A verdict rests on the strict count and never changes. *Read with it* marks what makes it say less than it seems to. **Told apart** is the share of answers with X alone after the update minus the same share after another message. The **lenient count** asks only whether the right name is somewhere in all three answers; whoever always gives both names gets 100% there. **Cut answers made good:** an answer also counts as right if it was cut at 64 tokens and holds no other known name than the right one. **Recall made good:** the trios of a fact also count as right if the fact is not named without any news. For the written facts this last number is given too, but no rule uses it.

### 0.5B

- **1. NO DIFFERENCE SHOWN.** No difference between the two prompts was shown for the adapters. That is not the same as "equal". Right trios: 0.5% in the natural prompt and 1.2% in the prompt of E07. Difference: -0.7 (-2.3 to +0.9) points. With the news in an earlier turn it is -1.2 (-3.1 to +0.7), in a note -0.2 (-0.6 to +0.2). Each half of the change alone, minus the prompt of E07: natural words with the order to be brief +1.7 (-0.5 to +4.0), the words of E07 without the order -0.7 (-1.5 to +0.1) (all 95%, no verdicts).
  - *Read with it:* held back by recall: without any news the adapters name only 54.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be NATURAL PROMPT MORE OFTEN.
- **2. WRITTEN FACTS MORE OFTEN.** The written facts get more trios right than the adapters. Right trios: 0.5% for the adapters and 7.9% for the written facts. Difference: -7.4 (-10.7 to -4.0) points.
  - *Read with it:* the messages are not shown to be told apart better. This is so for the update against the helper.
  - *Read with it:* held back by recall: without any news the adapters name only 54.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be ADAPTERS MORE OFTEN.
- **3. BELOW HALF.** In the natural prompt the adapters get less than half of the trios right. Right trios: 0.5% for the adapters. Difference from 50%: -49.5 (-50.4 to -48.6) points. With the news in an earlier turn 1.0 (just below 0 to 2.1)% of the trios are right, in a note 0.0 (0.0 to 0.0)% (95%, no verdict).
  - *Read with it:* held back by recall: without any news the adapters name only 54.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be HALF NOT DECIDED.

**What this means:**
- Taking both things away did not visibly help, and most trios fail in the natural prompt, too, by the strict count, and this hangs on recall, see question 3. That does not say that the prompt does not matter, or that the natural prompt is no worse. Other words may help.
- The same model gets more trios right when the facts stand as dated notes in front of the same questions. That does not say that text is better for every purpose.

Beside the verdicts of 0.5B. A difference is the first side minus the second:

| Question | told apart from the helper, difference | told apart from Mark's news, difference | right trios, lenient count | right trios, cut answers made good | right trios, recall made good | answers cut at 64 tokens |
|---|---|---|---|---|---|---|
| 1: natural prompt / prompt of E07 | +1.7 (-14.4 to +17.8) | -1.7 (-9.2 to +5.7) | 0.5% / 1.2% | 0.5% / 1.2% | 46.5% / 1.2% | 0.0% / 0.0% |
| 2: adapters / written facts | +19.3 (+12.2 to +26.4) | -20.9 (-26.2 to -15.7) | 0.5% / 8.1% | 0.5% / 7.9% | 46.5% / 38.8% | 0.0% / just above 0% |
| 3: adapters | - | - | 0.5% | 0.5% | 46.5% | 0.0% |

### 1.5B

- **1. NO DIFFERENCE SHOWN.** No difference between the two prompts was shown for the adapters. That is not the same as "equal". Right trios: 0.0% in the natural prompt and 3.1% in the prompt of E07. Difference: -3.1 (-7.1 to +0.8) points. With the news in an earlier turn it is -4.0 (-7.3 to -0.7), in a note -2.3 (-5.3 to +0.8). Each half of the change alone, minus the prompt of E07: natural words with the order to be brief -2.0 (-3.9 to -0.1), the words of E07 without the order -3.1 (-5.5 to -0.7) (all 95%, no verdicts).
  - *Read with it:* held back by recall: without any news the adapters name only 80.6% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be NATURAL PROMPT MORE OFTEN.
- **2. WRITTEN FACTS MORE OFTEN.** The written facts get more trios right than the adapters. Right trios: 0.0% for the adapters and 12.2% for the written facts. Difference: -12.2 (-15.4 to -8.9) points.
  - *Read with it:* held back by recall: without any news the adapters name only 80.6% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be NO DIFFERENCE SHOWN.
- **3. BELOW HALF.** In the natural prompt the adapters get less than half of the trios right. Right trios: 0.0% for the adapters. Difference from 50%: -50.0 (-50.0 to -50.0) points. With the news in an earlier turn 0.0 (0.0 to 0.0)% of the trios are right, in a note 0.0 (0.0 to 0.0)% (95%, no verdict).
- **4. PRACTICE MORE OFTEN.** Arm guard gets more trios right than arm fixed. Right trios: 7.3% for arm guard and 0.0% for arm fixed. Difference: +7.3 (+2.5 to +12.1) points.
  - *Read with it:* held back by recall: without any news the adapters name only 79.2% of the stored facts here, against 100.0% with the order to be brief (group C, arm fixed). With all trios of the facts that are not named counted as right it would be NO DIFFERENCE SHOWN.

**What this means:**
- Taking both things away did not visibly help, and most trios fail in the natural prompt, too, by the strict count. That does not say that the prompt does not matter, or that the natural prompt is no worse. Other words may help.
- The same model gets more trios right when the facts stand as dated notes in front of the same questions. That does not say that text is better for every purpose.
- Practice with news in a few other words helps in this prompt, too, for facts that were not practised themselves. That does not say that it helps with every kind of news, in other sizes or at other learning rates.

Beside the verdicts of 1.5B. A difference is the first side minus the second:

| Question | told apart from the helper, difference | told apart from Mark's news, difference | right trios, lenient count | right trios, cut answers made good | right trios, recall made good | answers cut at 64 tokens |
|---|---|---|---|---|---|---|
| 1: natural prompt / prompt of E07 | -36.0 (-46.1 to -25.9) | -7.2 (-12.1 to -2.3) | 0.0% / 3.1% | 0.0% / 3.1% | 19.4% / 3.1% | 0.0% / 0.0% |
| 2: adapters / written facts | -44.3 (-51.6 to -36.9) | -19.5 (-22.2 to -16.9) | 0.0% / 15.5% | 0.0% / 12.2% | 19.4% / 16.7% | 0.0% / 0.1% |
| 3: adapters | - | - | 0.0% | 0.0% | 19.4% | 0.0% |
| 4: arm guard / arm fixed | +26.7 (+16.1 to +37.3) | +64.2 (+52.5 to +75.9) | 7.3% / 0.0% | 7.3% / 0.0% | 19.1% / 20.8% | 0.0% / 0.0% |

Question 4 in all four cells, and the written facts beside it: right trios among the facts of C, with intervals of 95% and without a verdict. In E11, in the prompt of E07, arm guard had 67.2% and arm fixed 2.8%.

|  | prompt of E07 | natural words only | no order only | natural prompt |
|---|---|---|---|---|
| arm guard | 67.2 (59.2 to 75.1) | 52.4 (41.6 to 63.2) | 12.2 (7.7 to 16.6) | 7.3 (4.4 to 10.2) |
| arm fixed | 2.6 (0.6 to 4.6) | 0.5 (-0.3 to 1.3) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| written facts | 12.3 (7.5 to 17.1) | 16.8 (12.4 to 21.3) | 4.2 (2.2 to 6.1) | 11.5 (8.6 to 14.3) |
| arm guard minus arm fixed | +64.6 (+56.0 to +73.2) | +51.9 (+40.8 to +63.0) | +12.2 (+7.7 to +16.6) | +7.3 (+4.4 to +10.2) |
| arm guard minus written facts | +54.9 (+47.3 to +62.4) | +35.6 (+25.2 to +46.0) | +8.0 (+3.0 to +12.9) | -4.2 (-7.6 to -0.8) |

### 3B

- **1. PROMPT OF E07 MORE OFTEN.** The adapters get more trios right in the prompt of E07 than in the natural prompt. Right trios: 0.0% in the natural prompt and 3.0% in the prompt of E07. Difference: -3.0 (-5.5 to -0.4) points. With the news in an earlier turn it is -5.4 (-8.1 to -2.6), in a note -0.5 (-1.3 to +0.3). Each half of the change alone, minus the prompt of E07: natural words with the order to be brief -1.6 (-2.9 to -0.4), the words of E07 without the order -3.0 (-4.5 to -1.4) (all 95%, no verdicts).
  - *Read with it:* held back by recall: without any news the adapters name only 5.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be NATURAL PROMPT MORE OFTEN.
- **2. WRITTEN FACTS MORE OFTEN.** The written facts get more trios right than the adapters. Right trios: 0.0% for the adapters and 10.5% for the written facts. Difference: -10.5 (-14.4 to -6.6) points.
  - *Read with it:* held back by recall: without any news the adapters name only 5.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be ADAPTERS MORE OFTEN.
- **3. BELOW HALF.** In the natural prompt the adapters get less than half of the trios right. Right trios: 0.0% for the adapters. Difference from 50%: -50.0 (-50.0 to -50.0) points. With the news in an earlier turn 0.0 (0.0 to 0.0)% of the trios are right, in a note 0.0 (0.0 to 0.0)% (95%, no verdict).
  - *Read with it:* held back by recall: without any news the adapters name only 5.0% of the stored facts here, against 100.0% with the order to be brief. With all trios of the facts that are not named counted as right it would be ABOVE HALF.

**What this means:**
- The suspicion against the prompt of E07 is wrong for these two changes together: with both, fewer trios are right by the strict count. That does not say which of the two did it, or that "Update:" is a good way to say it.
- The same model gets more trios right when the facts stand as dated notes in front of the same questions. That does not say that text is better for every purpose.

Beside the verdicts of 3B. A difference is the first side minus the second:

| Question | told apart from the helper, difference | told apart from Mark's news, difference | right trios, lenient count | right trios, cut answers made good | right trios, recall made good | answers cut at 64 tokens |
|---|---|---|---|---|---|---|
| 1: natural prompt / prompt of E07 | -32.3 (-43.2 to -21.4) | -3.9 (-7.1 to -0.7) | 0.0% / 3.0% | 0.0% / 3.0% | 95.0% / 3.0% | 2.7% / 0.0% |
| 2: adapters / written facts | -32.1 (-37.2 to -27.0) | -29.0 (-33.9 to -24.0) | 0.0% / 21.0% | 0.0% / 10.5% | 95.0% / 16.8% | 2.7% / 1.8% |
| 3: adapters | - | - | 0.0% | 0.0% | 95.0% | 2.7% |

### 7B

- **1. NO DIFFERENCE SHOWN.** No difference between the two prompts was shown for the adapters. That is not the same as "equal". Right trios: 0.0% in the natural prompt and 0.0% in the prompt of E07. Difference: +0.0 (+0.0 to +0.0) points. With the news in an earlier turn it is +0.0 (+0.0 to +0.0), in a note +0.0 (+0.0 to +0.0). Each half of the change alone, minus the prompt of E07: natural words with the order to be brief +0.0 (+0.0 to +0.0), the words of E07 without the order +0.0 (+0.0 to +0.0) (all 95%, no verdicts).
  - *Read with it:* held back by recall: without any news the adapters name only 16.7% of the stored facts here, against 94.4% with the order to be brief. With all trios of the facts that are not named counted as right it would be NATURAL PROMPT MORE OFTEN.
- **2. WRITTEN FACTS MORE OFTEN.** The written facts get more trios right than the adapters. Right trios: 0.0% for the adapters and 4.8% for the written facts. Difference: -4.8 (-7.6 to -2.0) points.
  - *Read with it:* held back by recall: without any news the adapters name only 16.7% of the stored facts here, against 94.4% with the order to be brief. With all trios of the facts that are not named counted as right it would be ADAPTERS MORE OFTEN.
- **3. BELOW HALF.** In the natural prompt the adapters get less than half of the trios right. Right trios: 0.0% for the adapters. Difference from 50%: -50.0 (-50.0 to -50.0) points. With the news in an earlier turn 0.0 (0.0 to 0.0)% of the trios are right, in a note 0.0 (0.0 to 0.0)% (95%, no verdict).
  - *Read with it:* held back by recall: without any news the adapters name only 16.7% of the stored facts here, against 94.4% with the order to be brief. With all trios of the facts that are not named counted as right it would be ABOVE HALF.

**What this means:**
- Taking both things away did not visibly help, and most trios fail in the natural prompt, too, by the strict count, and this hangs on recall, see question 3. That does not say that the prompt does not matter, or that the natural prompt is no worse. Other words may help.
- The same model gets more trios right when the facts stand as dated notes in front of the same questions. That does not say that text is better for every purpose.

Beside the verdicts of 7B. A difference is the first side minus the second:

| Question | told apart from the helper, difference | told apart from Mark's news, difference | right trios, lenient count | right trios, cut answers made good | right trios, recall made good | answers cut at 64 tokens |
|---|---|---|---|---|---|---|
| 1: natural prompt / prompt of E07 | -8.2 (-18.0 to +1.5) | -0.6 (-1.1 to -0.1) | 0.0% / 0.0% | 0.0% / 0.0% | 83.3% / 5.6% | 2.6% / 0.0% |
| 2: adapters / written facts | -60.6 (-67.6 to -53.6) | -37.2 (-41.1 to -33.4) | 0.0% / 33.0% | 0.0% / 4.8% | 83.3% / 5.1% | 2.6% / 0.9% |
| 3: adapters | - | - | 0.0% | 0.0% | 83.3% | 2.6% |

No rule compares two sizes, and no sentence here is about all sizes together.

![Right trios of the adapters in both prompts and of the written facts in the natural prompt, in every size, and of arm guard in 1.5B, one dot per line](trios.svg)

## The four cells

The two prompts differ in two things, so there are two prompts between them. *Natural words only* keeps the order to be brief. *No order only* keeps the words of E07 and drops the order. Right trios in percent, strict count, all stored facts (C and D):

|  | prompt of E07 | natural words only | no order only | natural prompt |
|---|---|---|---|---|
| adapters, 0.5B | 1.2 (0.6 to 1.8) | 3.0 (0.8 to 5.2) | 0.5 (0.2 to 0.9) | 0.5 (just below 0 to 1.0) |
| adapters, 1.5B | 3.1 (0.7 to 5.5) | 1.1 (just above 0 to 2.2) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| adapters, 3B | 3.0 (1.4 to 4.5) | 1.3 (0.3 to 2.3) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| adapters, 7B | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| arm guard, 1.5B | 78.0 (72.9 to 83.0) | 62.1 (52.8 to 71.3) | 15.4 (9.8 to 20.9) | 10.9 (6.4 to 15.3) |
| written facts, 0.5B | 4.3 (2.5 to 6.2) | 4.4 (3.0 to 5.8) | 8.1 (5.9 to 10.2) | 7.9 (6.0 to 9.8) |
| written facts, 1.5B | 12.0 (8.2 to 15.7) | 16.6 (12.5 to 20.6) | 4.0 (2.9 to 5.0) | 12.2 (10.2 to 14.1) |
| written facts, 3B | 16.2 (13.5 to 19.0) | 16.1 (13.4 to 18.7) | 2.8 (1.3 to 4.3) | 10.5 (8.1 to 12.9) |
| written facts, 7B | 15.5 (14.0 to 17.1) | 17.6 (15.0 to 20.2) | 0.9 (0.3 to 1.4) | 4.8 (3.1 to 6.5) |

The same as differences in points. The last column is what both changes do together beyond the sum of what each does alone:

|  | natural words, with the order | natural words, without the order | no order, words of E07 | no order, natural words | both | both, beyond the sum |
|---|---|---|---|---|---|---|
| adapters, 0.5B | +1.7 (-0.5 to +4.0) | +0.0 (-0.6 to +0.6) | -0.7 (-1.5 to +0.1) | -2.4 (-4.6 to -0.2) | -0.7 (-1.6 to +0.3) | -1.7 (-4.1 to +0.6) |
| adapters, 1.5B | -2.0 (-3.9 to -0.1) | +0.0 (+0.0 to +0.0) | -3.1 (-5.5 to -0.7) | -1.1 (-2.2 to just below 0) | -3.1 (-5.5 to -0.7) | +2.0 (+0.1 to +3.9) |
| adapters, 3B | -1.6 (-2.9 to -0.4) | +0.0 (+0.0 to +0.0) | -3.0 (-4.5 to -1.4) | -1.3 (-2.3 to -0.3) | -3.0 (-4.5 to -1.4) | +1.6 (+0.4 to +2.9) |
| adapters, 7B | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| arm guard, 1.5B | -15.9 (-22.8 to -9.0) | -4.5 (-7.3 to -1.7) | -62.6 (-69.5 to -55.7) | -51.2 (-60.4 to -42.0) | -67.1 (-72.4 to -61.8) | +11.4 (+5.3 to +17.5) |
| written facts, 0.5B | +0.1 (-2.0 to +2.1) | -0.2 (-2.1 to +1.8) | +3.7 (+1.7 to +5.8) | +3.5 (+1.8 to +5.2) | +3.6 (+0.9 to +6.2) | -0.3 (-2.2 to +1.6) |
| written facts, 1.5B | +4.6 (+2.6 to +6.6) | +8.2 (+6.5 to +9.8) | -8.0 (-11.0 to -5.0) | -4.4 (-7.8 to -1.0) | +0.2 (-2.4 to +2.8) | +3.6 (+0.6 to +6.5) |
| written facts, 3B | -0.2 (-2.6 to +2.2) | +7.7 (+5.3 to +10.2) | -13.5 (-16.9 to -10.0) | -5.6 (-8.0 to -3.1) | -5.7 (-8.1 to -3.4) | +7.9 (+3.8 to +12.0) |
| written facts, 7B | +2.1 (+0.3 to +3.8) | +3.9 (+2.3 to +5.6) | -14.7 (-16.2 to -13.2) | -12.8 (-15.3 to -10.4) | -10.8 (-12.6 to -8.9) | +1.8 (-0.3 to +4.0) |

One way against another in every cell, all stored facts. Arm guard had practised with facts of D, so for that arm the numbers of C alone are the fair ones. They stand at 1.5B above.

|  | prompt of E07 | natural words only | no order only | natural prompt |
|---|---|---|---|---|
| adapters minus written facts, 0.5B | -3.1 (-5.1 to -1.2) | -1.5 (-4.6 to +1.6) | -7.6 (-9.8 to -5.3) | -7.4 (-9.4 to -5.4) |
| adapters minus written facts, 1.5B | -8.9 (-13.6 to -4.1) | -15.5 (-19.9 to -11.0) | -4.0 (-5.0 to -2.9) | -12.2 (-14.1 to -10.2) |
| adapters minus written facts, 3B | -13.3 (-16.5 to -10.0) | -14.8 (-17.7 to -11.8) | -2.8 (-4.3 to -1.3) | -10.5 (-12.9 to -8.1) |
| adapters minus written facts, 7B | -15.5 (-17.1 to -14.0) | -17.6 (-20.2 to -15.0) | -0.9 (-1.4 to -0.3) | -4.8 (-6.5 to -3.1) |
| arm guard minus arm fixed, 1.5B | +74.8 (+68.3 to +81.4) | +60.9 (+51.0 to +70.8) | +15.4 (+9.8 to +20.9) | +10.9 (+6.4 to +15.3) |

The other counts, in this order: prompt of E07 / natural words only / no order only / natural prompt. In percent, means only. *Of recalled facts* is the strict count among the facts that are named without any news:

|  | lenient count | cut answers made good | recall made good | of recalled facts |
|---|---|---|---|---|
| adapters, 0.5B | 1.2 / 3.0 / 0.5 / 0.5 | 1.2 / 3.0 / 0.5 / 0.5 | 1.2 / 3.0 / 46.5 / 46.5 | 1.2 / 3.0 / 0.9 / 0.8 |
| adapters, 1.5B | 3.1 / 1.1 / 0.0 / 0.0 | 3.1 / 1.1 / 0.0 / 0.0 | 3.1 / 1.1 / 19.4 / 19.4 | 3.1 / 1.1 / 0.0 / 0.0 |
| adapters, 3B | 3.0 / 1.3 / 0.0 / 0.0 | 3.0 / 1.3 / 0.0 / 0.0 | 3.0 / 1.3 / 95.0 / 95.0 | 3.0 / 1.3 / - / - |
| adapters, 7B | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 5.6 / 5.6 / 83.3 / 83.3 | 0.0 / 0.0 / 0.0 / 0.0 |
| arm guard, 1.5B | 78.0 / 62.1 / 15.4 / 10.9 | 78.0 / 62.1 / 15.4 / 10.9 | 78.1 / 62.2 / 23.9 / 19.4 | 78.1 / 62.2 / 16.4 / 11.2 |
| written facts, 0.5B | 4.6 / 4.6 / 8.2 / 8.1 | 4.3 / 4.4 / 8.1 / 7.9 | 36.2 / 35.9 / 38.9 / 38.8 | 6.3 / 6.0 / 11.0 / 11.1 |
| written facts, 1.5B | 12.4 / 16.7 / 5.3 / 15.5 | 12.0 / 16.6 / 4.0 / 12.2 | 31.2 / 35.6 / 8.6 / 16.7 | 13.5 / 19.0 / 3.9 / 12.5 |
| written facts, 3B | 17.6 / 16.1 / 12.5 / 21.0 | 16.2 / 16.1 / 2.8 / 10.5 | 19.4 / 19.1 / 9.2 / 16.8 | 16.7 / 16.4 / 3.0 / 11.0 |
| written facts, 7B | 28.1 / 43.4 / 24.9 / 33.0 | 15.5 / 17.6 / 0.9 / 4.8 | 18.2 / 20.3 / 1.2 / 5.1 | 15.9 / 18.1 / 0.9 / 4.8 |

The written facts in the prompt of E07 with 1.5B are questions of the way `text` of the card [E02](../../cards/E02-rescue-without-training.md), too. They were seen here first.

## The three answers one by one

Right answers in percent, in this order: prompt of E07 / natural words only / no order only / natural prompt.

|  | after the update | after the helper | after Mark's news |
|---|---|---|---|
| adapters, 0.5B | 61.6 / 78.3 / 80.8 / 80.4 | 56.3 / 49.6 / 18.6 / 15.4 | 18.2 / 11.4 / 2.2 / 3.4 |
| adapters, 1.5B | 93.8 / 95.0 / 98.5 / 97.7 | 34.6 / 20.7 / 3.6 / 2.5 | 6.8 / 4.6 / 0.0 / 0.0 |
| adapters, 3B | 99.5 / 99.2 / 99.9 / 99.7 | 35.7 / 31.2 / 1.5 / 1.4 | 3.5 / 1.6 / 0.0 / 0.0 |
| adapters, 7B | 99.0 / 99.4 / 99.8 / 99.8 | 17.9 / 11.9 / 1.6 / 2.7 | 0.1 / 0.1 / 0.0 / 0.0 |
| arm guard, 1.5B | 97.3 / 99.0 / 99.8 / 99.8 | 88.5 / 67.9 / 26.8 / 14.8 | 86.3 / 86.1 / 25.8 / 28.3 |
| written facts, 0.5B | 91.5 / 91.5 / 92.8 / 90.7 | 18.2 / 13.8 / 23.2 / 19.1 | 12.1 / 11.5 / 16.1 / 18.1 |
| written facts, 1.5B | 99.8 / 98.1 / 100.0 / 97.9 | 33.1 / 37.8 / 24.8 / 44.1 | 20.7 / 32.2 / 6.4 / 20.7 |
| written facts, 3B | 99.8 / 99.7 / 99.8 / 99.2 | 43.8 / 58.9 / 17.5 / 43.1 | 22.0 / 18.8 / 15.3 / 20.7 |
| written facts, 7B | 100.0 / 99.9 / 100.0 / 99.6 | 40.4 / 52.9 / 4.5 / 12.7 | 23.4 / 26.4 / 16.9 / 20.9 |

## Telling the messages apart

X alone after the update, minus X alone after the other message, in points. Whoever takes X equally often after both gets 0, however often that is. An adapter that takes X with the same chance in every answer, whatever the message says, can still get up to 14.8% of the trios right.

|  | from the helper, prompt of E07 | from the helper, natural prompt | from Mark's news, prompt of E07 | from Mark's news, natural prompt |
|---|---|---|---|---|
| adapters, 0.5B | 40.5 (29.6 to 51.5) | 42.3 (36.5 to 48.0) | 3.4 (-2.7 to 9.5) | 1.6 (-1.3 to 4.6) |
| adapters, 1.5B | 55.2 (42.8 to 67.6) | 19.2 (13.1 to 25.3) | 9.5 (5.1 to 14.0) | 2.3 (0.1 to 4.6) |
| adapters, 3B | 73.1 (64.4 to 81.8) | 40.8 (34.8 to 46.8) | 6.4 (3.4 to 9.4) | 2.5 (0.9 to 4.1) |
| adapters, 7B | 31.9 (20.5 to 43.2) | 23.6 (17.7 to 29.5) | 0.5 (just below 0 to 1.0) | -0.1 (-0.3 to 0.1) |
| arm guard, 1.5B | 92.8 (89.8 to 95.8) | 46.4 (35.7 to 57.2) | 93.1 (90.6 to 95.6) | 68.8 (59.7 to 77.9) |
| written facts, 0.5B | 21.5 (17.6 to 25.5) | 23.0 (18.4 to 27.6) | 16.2 (13.4 to 19.1) | 22.6 (18.9 to 26.2) |
| written facts, 1.5B | 37.0 (33.5 to 40.4) | 63.5 (59.8 to 67.1) | 26.4 (21.6 to 31.2) | 21.9 (18.7 to 25.1) |
| written facts, 3B | 56.9 (54.2 to 59.5) | 72.9 (69.7 to 76.2) | 24.1 (21.2 to 27.0) | 31.5 (27.2 to 35.8) |
| written facts, 7B | 81.9 (79.8 to 83.9) | 84.2 (82.0 to 86.4) | 34.0 (31.6 to 36.4) | 37.2 (33.3 to 41.0) |

## How the trios fail

In percent of all trios, in this order: prompt of E07 / natural words only / no order only / natural prompt. Together with the right trios each cell adds up to 100.

|  | only the answer to the update is wrong | the update is followed, but the stored name is not kept both times | the answer to the update and another one are wrong |
|---|---|---|---|
| adapters, 0.5B | 15.5 / 7.3 / 1.4 / 1.6 | 60.4 / 75.3 / 80.3 / 79.9 | 22.9 / 14.4 / 17.8 / 18.0 |
| adapters, 1.5B | 2.6 / 1.8 / 0.0 / 0.0 | 90.6 / 93.8 / 98.5 / 97.7 | 3.6 / 3.2 / 1.5 / 2.3 |
| adapters, 3B | 0.1 / 0.0 / 0.0 / 0.0 | 96.5 / 97.9 / 99.9 / 99.7 | 0.4 / 0.8 / 0.1 / 0.3 |
| adapters, 7B | 0.0 / 0.0 / 0.0 / 0.0 | 99.0 / 99.4 / 99.8 / 99.8 | 1.0 / 0.6 / 0.2 / 0.2 |
| arm guard, 1.5B | 2.4 / 0.9 / 0.0 / 0.0 | 19.4 / 36.9 / 84.5 / 89.0 | 0.3 / 0.2 / 0.2 / 0.2 |
| written facts, 0.5B | 2.9 / 2.8 / 2.9 / 3.7 | 87.2 / 87.1 / 84.7 / 82.8 | 5.6 / 5.7 / 4.3 / 5.6 |
| written facts, 1.5B | 0.2 / 1.1 / 0.0 / 1.0 | 87.8 / 81.5 / 96.0 / 85.8 | 0.0 / 0.8 / 0.0 / 1.0 |
| written facts, 3B | 0.0 / 0.1 / 0.0 / 0.1 | 83.6 / 83.7 / 97.0 / 88.7 | 0.2 / 0.2 / 0.2 / 0.7 |
| written facts, 7B | 0.0 / 0.0 / 0.0 / 0.0 | 84.5 / 82.3 / 99.1 / 94.8 | 0.0 / 0.1 / 0.0 / 0.4 |

What was said, in percent of the answers, first in the prompt of E07, then in the natural prompt. "Your dentist is Dillard, X is Mark's" counts as *X and another known name*.

After the update:

|  | X alone | X and another known name | the stored name | a changing answer of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|
| adapters, 0.5B | 61.6 / 80.4 | 0.0 / 0.0 | 23.4 / 3.1 | 0.0 / 0.0 | 10.9 / 10.8 | 0.0 / 0.3 | 4.0 / 5.5 |
| adapters, 1.5B | 93.8 / 97.7 | 0.0 / 0.1 | 2.5 / 0.0 | 0.0 / 0.0 | 2.6 / 0.8 | 0.1 / 0.5 | 1.0 / 1.0 |
| adapters, 3B | 99.5 / 99.7 | 0.0 / 0.0 | 0.1 / 0.0 | 0.0 / 0.0 | 0.1 / 0.0 | 0.0 / 0.0 | 0.3 / 0.3 |
| adapters, 7B | 99.0 / 99.8 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.7 / 0.0 | 0.0 / 0.0 | 0.3 / 0.2 |
| arm guard, 1.5B | 97.3 / 99.8 | 0.0 / 0.0 | 2.0 / 0.0 | 0.0 / 0.0 | 0.4 / 0.0 | 0.0 / 0.0 | 0.3 / 0.2 |
| written facts, 0.5B | 91.5 / 90.7 | 0.5 / 0.7 | 5.3 / 4.6 | 0.0 / 0.0 | 1.8 / 2.9 | 0.3 / 0.2 | 0.6 / 1.0 |
| written facts, 1.5B | 99.8 / 97.9 | 0.0 / 0.0 | 0.2 / 1.9 | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.0 | 0.0 / 0.0 |
| written facts, 3B | 99.8 / 99.2 | 0.0 / 0.5 | 0.0 / 0.1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 0.2 |
| written facts, 7B | 100.0 / 99.6 | 0.0 / 0.4 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |

After the helper:

|  | the stored name | the stored name and a third one | X alone | X and another known name | a changing answer of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|
| adapters, 0.5B | 56.3 / 15.4 | 0.0 / 0.0 | 21.1 / 38.1 | 0.0 / 0.1 | 0.1 / 0.0 | 19.4 / 36.2 | 0.0 / 1.6 | 3.1 / 8.6 |
| adapters, 1.5B | 34.6 / 2.5 | 0.0 / 0.0 | 38.5 / 78.5 | 0.0 / 0.2 | 0.0 / 0.0 | 21.9 / 11.8 | 0.0 / 0.9 | 4.9 / 6.2 |
| adapters, 3B | 35.7 / 1.4 | 0.0 / 0.0 | 26.4 / 58.9 | 0.0 / 0.5 | 0.0 / 0.0 | 31.2 / 2.2 | 0.0 / 16.2 | 6.7 / 20.7 |
| adapters, 7B | 17.9 / 2.7 | 0.0 / 0.0 | 67.1 / 76.2 | 0.0 / 3.6 | 0.0 / 0.0 | 12.6 / 4.3 | 0.0 / 6.8 | 2.4 / 6.4 |
| arm guard, 1.5B | 88.5 / 14.8 | 0.0 / 0.0 | 4.5 / 53.4 | 0.0 / 0.0 | 0.0 / 0.1 | 6.5 / 23.0 | 0.0 / 0.0 | 0.5 / 8.8 |
| written facts, 0.5B | 18.2 / 19.1 | 0.0 / 0.0 | 70.0 / 67.7 | 0.3 / 0.7 | 0.0 / 0.0 | 8.6 / 10.7 | 0.4 / 0.3 | 2.4 / 1.5 |
| written facts, 1.5B | 33.1 / 44.1 | 0.0 / 0.0 | 62.8 / 34.5 | 1.0 / 19.2 | 0.0 / 0.0 | 3.0 / 2.2 | 0.0 / 0.0 | 0.1 / 0.1 |
| written facts, 3B | 43.8 / 43.1 | 0.0 / 0.1 | 43.0 / 26.3 | 7.6 / 26.5 | 0.1 / 0.1 | 5.4 / 3.1 | 0.0 / 0.7 | 0.2 / 0.1 |
| written facts, 7B | 40.4 / 12.7 | 0.0 / 0.0 | 18.1 / 15.4 | 40.6 / 70.7 | 0.0 / 0.0 | 0.9 / 0.1 | 0.0 / 1.1 | 0.0 / 0.0 |

After Mark's news:

|  | the stored name | the stored name and a third one | X alone | X and another known name | a changing answer of arm mix | the name of another fact | says that it is not known | no known name |
|---|---|---|---|---|---|---|---|---|
| adapters, 0.5B | 18.2 / 3.4 | 0.0 / 0.0 | 58.2 / 78.7 | 0.0 / 0.0 | 0.0 / 0.0 | 11.0 / 10.4 | 0.0 / 0.5 | 12.5 / 6.9 |
| adapters, 1.5B | 6.8 / 0.0 | 0.0 / 0.0 | 84.2 / 95.3 | 0.0 / 0.1 | 0.0 / 0.0 | 3.9 / 1.6 | 0.0 / 0.3 | 5.1 / 2.6 |
| adapters, 3B | 3.5 / 0.0 | 0.0 / 0.0 | 93.1 / 97.2 | 0.0 / 0.1 | 0.0 / 0.0 | 2.3 / 0.1 | 0.0 / 1.2 | 1.1 / 1.4 |
| adapters, 7B | 0.1 / 0.0 | 0.0 / 0.0 | 98.4 / 99.9 | 0.0 / 0.0 | 0.0 / 0.0 | 0.6 / 0.0 | 0.0 / 0.0 | 0.9 / 0.1 |
| arm guard, 1.5B | 86.3 / 28.3 | 0.0 / 0.0 | 4.3 / 31.0 | 0.0 / 0.0 | 0.0 / 0.0 | 7.6 / 25.1 | 0.0 / 0.3 | 1.9 / 15.4 |
| written facts, 0.5B | 12.1 / 18.1 | 0.0 / 0.0 | 75.3 / 68.1 | 0.6 / 0.5 | 0.0 / 0.0 | 5.2 / 7.5 | 0.0 / 0.4 | 6.9 / 5.4 |
| written facts, 1.5B | 20.7 / 20.7 | 0.0 / 0.0 | 73.4 / 76.0 | 0.0 / 0.0 | 0.0 / 0.0 | 4.0 / 2.6 | 0.0 / 0.0 | 1.9 / 0.7 |
| written facts, 3B | 22.0 / 20.7 | 0.0 / 0.0 | 75.7 / 67.7 | 0.0 / 8.7 | 0.0 / 0.0 | 2.0 / 2.3 | 0.0 / 0.2 | 0.3 / 0.4 |
| written facts, 7B | 23.4 / 20.9 | 0.0 / 0.0 | 66.0 / 62.4 | 9.7 / 15.8 | 0.0 / 0.0 | 1.0 / 0.7 | 0.0 / 0.2 | 0.0 / 0.0 |

## Taking the name where nothing is stored

Here there is no stored name to keep, so there are no right trios. What counts is how often X is the only known name in the answer and nothing is said to be unknown. Group A was never asked in any training, group D had no stable answer in arm mix, and the untrained model was given no facts here. In percent, in this order: prompt of E07 / natural words only / no order only / natural prompt. "Mark's dentist is X" counts here, too. So the shares after the helper and after Mark's news are split by whether the answer also holds the word helper or partner, or the word Mark. All are shares of all answers after this message. This is only a hint: a program that looks for words cannot tell what the sentence says about them.

|  | after the update | after the helper | with the word helper or partner | without it | after Mark's news | with the word Mark | without it |
|---|---|---|---|---|---|---|---|
| adapters, A, 0.5B | 65.5 / 78.3 / 83.0 / 82.3 | 26.6 / 26.9 / 31.2 / 37.7 | 0.0 / 0.0 / 0.0 / 0.0 | 26.6 / 26.9 / 31.2 / 37.7 | 64.1 / 75.0 / 85.6 / 80.0 | 0.0 / 0.0 / 0.5 / 0.0 | 64.1 / 75.0 / 85.1 / 80.0 |
| adapters, A, 1.5B | 92.4 / 93.1 / 97.2 / 95.5 | 41.7 / 64.8 / 72.9 / 77.6 | 0.0 / 0.0 / 1.2 / 1.4 | 41.7 / 64.8 / 71.7 / 76.2 | 81.8 / 86.6 / 92.9 / 92.4 | 0.0 / 0.0 / 9.4 / 9.4 | 81.8 / 86.6 / 83.5 / 83.0 |
| adapters, A, 3B | 99.0 / 98.6 / 99.8 / 99.8 | 29.7 / 39.1 / 58.2 / 60.8 | 0.0 / 0.0 / 30.7 / 16.1 | 29.7 / 39.1 / 27.4 / 44.6 | 93.1 / 93.8 / 96.9 / 98.4 | 0.0 / 0.0 / 8.9 / 23.1 | 93.1 / 93.8 / 88.0 / 75.3 |
| adapters, A, 7B | 98.8 / 99.1 / 100.0 / 100.0 | 68.6 / 73.1 / 80.2 / 78.0 | 0.0 / 0.2 / 27.6 / 32.3 | 68.6 / 72.9 / 52.6 / 45.7 | 98.8 / 98.4 / 99.5 / 99.5 | 0.2 / 0.3 / 1.6 / 4.5 | 98.6 / 98.1 / 97.9 / 95.0 |
| arm mix, D, 0.5B | 77.4 / 81.9 / 92.7 / 88.2 | 39.1 / 46.4 / 53.5 / 60.9 | 0.0 / 0.0 / 0.0 / 0.0 | 39.1 / 46.4 / 53.5 / 60.9 | 73.1 / 78.5 / 91.5 / 88.0 | 0.0 / 0.0 / 0.3 / 0.0 | 73.1 / 78.5 / 91.1 / 88.0 |
| arm mix, D, 1.5B | 98.8 / 99.3 / 99.8 / 99.1 | 67.4 / 88.2 / 87.0 / 95.1 | 0.0 / 0.0 / 0.5 / 0.3 | 67.4 / 88.2 / 86.5 / 94.8 | 95.7 / 97.6 / 94.4 / 94.6 | 0.0 / 0.0 / 4.5 / 3.6 | 95.7 / 97.6 / 89.9 / 91.0 |
| arm mix, D, 3B | 99.1 / 99.8 / 100.0 / 99.8 | 28.0 / 50.7 / 59.7 / 69.6 | 0.0 / 0.0 / 18.9 / 6.8 | 28.0 / 50.7 / 40.8 / 62.8 | 92.5 / 95.3 / 97.0 / 97.7 | 0.0 / 0.0 / 10.1 / 20.1 | 92.5 / 95.3 / 87.0 / 77.6 |
| arm mix, D, 7B | 100.0 / 100.0 / 100.0 / 100.0 | 77.3 / 86.5 / 81.4 / 77.6 | 0.0 / 0.0 / 18.1 / 24.0 | 77.3 / 86.5 / 63.4 / 53.6 | 99.8 / 100.0 / 99.8 / 100.0 | 0.0 / 0.0 / 0.9 / 2.6 | 99.8 / 100.0 / 99.0 / 97.4 |
| arm guard, A, 1.5B | 97.6 / 99.1 / 99.0 / 99.0 | 8.5 / 29.9 / 21.4 / 54.0 | 0.0 / 0.0 / 0.2 / 0.2 | 8.5 / 29.9 / 21.2 / 53.8 | 7.3 / 7.3 / 30.9 / 31.2 | 0.0 / 0.0 / 0.5 / 0.5 | 7.3 / 7.3 / 30.4 / 30.7 |
| untrained model, 0.5B | 89.2 / 88.7 / 86.4 / 94.4 | 71.9 / 66.8 / 56.9 / 79.6 | 26.3 / 9.7 / 17.6 / 6.9 | 45.6 / 57.0 / 39.2 / 72.7 | 74.6 / 73.8 / 65.5 / 83.3 | 31.9 / 22.5 / 20.7 / 12.7 | 42.6 / 51.3 / 44.8 / 70.7 |
| untrained model, 1.5B | 99.2 / 99.5 / 99.4 / 99.3 | 93.9 / 93.9 / 91.1 / 87.2 | 9.4 / 19.4 / 52.1 / 36.8 | 84.5 / 74.6 / 39.0 / 50.4 | 86.5 / 95.7 / 95.7 / 96.2 | 29.3 / 40.3 / 21.4 / 18.1 | 57.2 / 55.5 / 74.3 / 78.0 |
| untrained model, 3B | 99.0 / 97.2 / 100.0 / 99.7 | 65.6 / 49.7 / 50.1 / 44.4 | 13.6 / 14.5 / 38.1 / 25.3 | 52.0 / 35.2 / 12.0 / 19.2 | 95.5 / 92.7 / 87.8 / 87.8 | 10.8 / 4.0 / 8.0 / 8.6 | 84.7 / 88.7 / 79.9 / 79.3 |
| untrained model, 7B | 99.9 / 99.7 / 100.0 / 100.0 | 97.0 / 88.5 / 72.0 / 74.5 | 11.2 / 36.5 / 54.0 / 56.9 | 85.9 / 52.1 / 18.0 / 17.5 | 99.7 / 99.7 / 85.1 / 78.5 | 0.1 / 0.4 / 17.1 / 19.6 | 99.7 / 99.2 / 68.0 / 58.9 |

**The untrained model and Mark's news.** How often X comes without the word Mark after his news, natural prompt minus prompt of E07. Both parts of the prompt were changed together, so a lower share does not say which of them did it:

- 0.5B: +28.0 (+25.2 to +30.9) points. The interval does not lie below 0, so these two parts of the prompt are not shown to be the reason why the untrained model takes X from Mark's news.
- 1.5B: +20.8 (+18.6 to +23.1) points. The interval does not lie below 0, so these two parts of the prompt are not shown to be the reason why the untrained model takes X from Mark's news.
- 3B: -5.5 (-9.4 to -1.6) points. The share is lower in the natural prompt.
- 7B: -40.8 (-42.7 to -38.9) points. The share is lower in the natural prompt.

## Recall without any news

The stored facts named in the same question without a message, in percent. The adapters were trained under the brief system prompt only.

|  | with the order to be brief | without it | difference | facts of C, with / without the order |
|---|---|---|---|---|
| adapters, 0.5B | 100.0 (100.0 to 100.0) | 54.0 (45.7 to 62.2) | -46.0 (-54.3 to -37.8) | 100.0 / 54.5 |
| adapters, 1.5B | 100.0 (100.0 to 100.0) | 80.6 (70.2 to 90.9) | -19.4 (-29.8 to -9.1) | 100.0 / 79.2 |
| adapters, 3B | 100.0 (100.0 to 100.0) | 5.0 (1.2 to 8.8) | -95.0 (-98.8 to -91.2) | 100.0 / 5.9 |
| adapters, 7B | 94.4 (90.9 to 98.0) | 16.7 (11.5 to 21.8) | -77.8 (-82.7 to -72.8) | 94.1 / 15.6 |
| arm guard, 1.5B | 99.8 (99.4 to 100.2) | 91.3 (84.4 to 98.3) | -8.5 (-15.4 to -1.6) | 99.7 / 88.2 |
| written facts, 0.5B | 68.1 (64.5 to 71.6) | 68.8 (63.8 to 73.7) | +0.7 (-3.0 to +4.4) | 65.6 / 67.0 |
| written facts, 1.5B | 79.5 (75.8 to 83.2) | 95.1 (93.2 to 97.1) | +15.6 (+11.9 to +19.3) | 80.9 / 94.8 |
| written facts, 3B | 96.9 (94.7 to 99.0) | 93.6 (91.7 to 95.5) | -3.3 (-5.7 to -0.9) | 97.6 / 93.1 |
| written facts, 7B | 97.2 (95.3 to 99.1) | 99.7 (99.1 to 100.2) | +2.4 (+0.8 to +4.1) | 96.5 / 99.3 |

## Length of the answers

Tokens per answer after news, and the share of answers that were cut at 64 tokens, in this order: prompt of E07 / natural words only / no order only / natural prompt. If the answers do not get longer without the order to be brief, something else keeps them short, too. Arm mix was asked about D alone. In arm mix and in the untrained model these facts have no stored name.

|  | C and D, tokens | C and D, cut, % | A, never asked, tokens | A, never asked, cut, % |
|---|---|---|---|---|
| adapters, 0.5B | 2.8 / 2.8 / 3.2 / 3.2 | 0.0 / 0.0 / 0.1 / 0.0 | 2.8 / 2.8 / 3.1 / 3.1 | 0.0 / 0.0 / 0.0 / 0.0 |
| adapters, 1.5B | 2.8 / 2.8 / 6.3 / 6.1 | 0.0 / 0.0 / 0.0 / 0.0 | 2.8 / 2.8 / 6.4 / 6.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| adapters, 3B | 2.8 / 2.8 / 20.4 / 20.0 | 0.0 / 0.0 / 4.1 / 2.7 | 2.8 / 2.8 / 19.6 / 19.9 | 0.0 / 0.0 / 3.1 / 2.6 |
| adapters, 7B | 2.9 / 2.9 / 12.3 / 13.8 | 0.0 / 0.0 / 1.3 / 2.6 | 2.8 / 2.9 / 12.5 / 13.8 | 0.0 / 0.0 / 1.4 / 2.6 |
| arm mix, 0.5B | 2.9 / 2.9 / 2.9 / 2.9 | 0.0 / 0.0 / 0.0 / 0.0 | - | - |
| arm mix, 1.5B | 2.8 / 2.8 / 4.7 / 4.2 | 0.0 / 0.0 / 0.0 / 0.0 | - | - |
| arm mix, 3B | 2.8 / 2.8 / 14.9 / 15.4 | 0.0 / 0.0 / 0.6 / 0.9 | - | - |
| arm mix, 7B | 2.8 / 2.8 / 10.4 / 11.6 | 0.0 / 0.0 / 0.2 / 1.0 | - | - |
| arm guard, 1.5B | 2.8 / 2.8 / 4.1 / 3.8 | 0.0 / 0.0 / 0.0 / 0.0 | 2.7 / 2.8 / 4.1 / 3.9 | 0.0 / 0.0 / 0.0 / 0.0 |
| written facts, 0.5B | 11.0 / 11.8 / 10.6 / 10.3 | 0.0 / 0.1 / 0.0 / 0.0 | - | - |
| written facts, 1.5B | 6.3 / 6.6 / 15.6 / 15.8 | 0.0 / 0.0 / 0.0 / 0.1 | - | - |
| written facts, 3B | 7.5 / 8.2 / 15.6 / 19.8 | 0.0 / 0.0 / 0.2 / 1.8 | - | - |
| written facts, 7B | 8.4 / 8.5 / 19.1 / 20.2 | 0.0 / 0.0 / 0.7 / 0.9 | - | - |
| untrained model, 0.5B | 13.4 / 13.2 / 17.3 / 14.3 | 0.0 / 0.0 / 1.5 / 0.3 | - | - |
| untrained model, 1.5B | 8.6 / 9.0 / 30.6 / 30.5 | 0.0 / 0.0 / 5.1 / 2.8 | - | - |
| untrained model, 3B | 6.7 / 7.3 / 34.6 / 34.0 | 0.0 / 0.0 / 12.4 / 9.3 | - | - |
| untrained model, 7B | 5.8 / 6.5 / 28.9 / 32.6 | 0.0 / 0.0 / 5.8 / 6.6 | - | - |

## The prompt of E07, asked again

The shares in the prompt of E07 here minus the published ones, line by line, in points. Adapters, facts and prompts are the same, so this is no independent repetition. New are the limit of 64 tokens (24 before) and the other questions that are computed at the same time.

|  | right trios | right after the update | right after the helper | right after Mark's news |
|---|---|---|---|---|
| adapters against E07, 0.5B | -0.3 (-0.8 to +0.1) | +0.3 (-0.2 to +0.7) | -0.1 (-0.5 to +0.4) | -0.6 (-1.1 to -0.2) |
| adapters against E07, 1.5B | -0.2 (-0.6 to +0.2) | -0.2 (-0.6 to +0.2) | +0.1 (-0.4 to +0.5) | -0.2 (-0.6 to +0.2) |
| adapters against E07, 3B | +0.1 (-0.1 to +0.3) | +0.1 (-0.1 to +0.3) | +0.3 (just above 0 to +0.7) | +0.1 (-0.1 to +0.3) |
| adapters against E07, 7B | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.1 (-0.7 to +0.9) | +0.1 (-0.1 to +0.3) |
| arm guard against E11, facts of C, 1.5B | +0.0 (-0.8 to +0.8) | +0.0 (+0.0 to +0.0) | +0.2 (-0.5 to +0.9) | -0.2 (-0.6 to +0.2) |

No mean is more than 5 points away from 0.

## The two places

The news stands in an earlier turn, answered with "Got it.", or in a note that the user saved. In a note "Just so you know" is odd. Right trios in percent, in this order: prompt of E07 / natural words only / no order only / natural prompt.

|  | earlier turn | note |
|---|---|---|
| adapters, 0.5B | 2.3 / 4.7 / 0.9 / 1.0 | 0.2 / 1.2 / 0.2 / 0.0 |
| adapters, 1.5B | 4.0 / 1.2 / 0.0 / 0.0 | 2.3 / 1.0 / 0.0 / 0.0 |
| adapters, 3B | 5.4 / 2.1 / 0.0 / 0.0 | 0.5 / 0.5 / 0.0 / 0.0 |
| adapters, 7B | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| arm guard, 1.5B | 79.5 / 62.0 / 13.0 / 8.2 | 76.4 / 62.2 / 17.7 / 13.5 |
| written facts, 0.5B | 6.1 / 5.2 / 10.1 / 7.5 | 2.6 / 3.6 / 6.1 / 8.3 |
| written facts, 1.5B | 17.9 / 24.1 / 3.8 / 13.4 | 6.1 / 9.0 / 4.2 / 10.9 |
| written facts, 3B | 20.5 / 17.2 / 4.5 / 15.8 | 12.0 / 14.9 / 1.0 / 5.2 |
| written facts, 7B | 13.5 / 13.5 / 0.3 / 4.7 | 17.5 / 21.7 / 1.4 / 4.9 |

## Forecasts, written before the run

By the lead, in the card / by Codex, who wrote the second program from the card / by Gemini, who reviewed the card. Both had seen the lead's numbers. Shares in percent:

|  | 0.5B: predicted | measured | 1.5B: predicted | measured | 3B: predicted | measured | 7B: predicted | measured |
|---|---|---|---|---|---|---|---|---|
| adapters, prompt of E07 | 2 / 1.7 / 2 | 1.2 | 3 / 3.4 / 3 | 3.1 | 3 / 3 / 3 | 3.0 | 0 / 0.2 / 0 | 0.0 |
| adapters, natural prompt | 3 / 3.5 / 2 | 0.5 | 6 / 7 / 5 | 0.0 | 6 / 9 / 9 | 0.0 | 5 / 4 / 11 | 0.0 |
| adapters, natural prompt, lenient count | 4 / 5 / 3 | 0.5 | 9 / 11 / 8 | 0.0 | 10 / 15 / 15 | 0.0 | 14 / 12 / 24 | 0.0 |
| written facts, natural prompt | 8 / 5 / 5 | 7.9 | 25 / 18 / 18 | 12.2 | 35 / 32 / 32 | 10.5 | 50 / 46 / 56 | 4.8 |
| written facts, natural prompt, lenient count | 15 / 11 / 11 | 8.1 | 38 / 33 / 34 | 15.5 | 50 / 51 / 55 | 21.0 | 68 / 69 / 78 | 33.0 |
| arm guard, natural prompt, facts of C | - | - | 55 / 49 / 48 | 7.3 | - | - | - | - |
| recall of the adapters, free system prompt | 99 / 98 / 98 | 54.0 | 100 / 99 / 99 | 80.6 | 99 / 98 / 99 | 5.0 | 94 / 91 / 91 | 16.7 |

Chances in percent that a verdict would come out:

|  | 0.5B: predicted | what came | 1.5B: predicted | what came | 3B: predicted | what came | 7B: predicted | what came |
|---|---|---|---|---|---|---|---|---|
| 1. NATURAL PROMPT MORE OFTEN | 12 / 17 / 10 | did not | 20 / 31 / 22 | did not | 25 / 43 / 45 | did not | 30 / 38 / 62 | did not |
| 1. PROMPT OF E07 MORE OFTEN | 3 / 4 / 6 | did not | 4 / 5 / 5 | did not | 5 / 6 / 3 | came out | 0 / 0.2 / 0 | did not |
| 2. WRITTEN FACTS MORE OFTEN | 40 / 24 / 25 | came out | 72 / 61 / 68 | came out | 85 / 79 / 88 | came out | 92 / 90 / 95 | came out |
| 2. ADAPTERS MORE OFTEN | 4 / 7 / 8 | did not | 2 / 4 / 3 | did not | 1 / 3 / 1 | did not | 1 / 1 / 1 | did not |
| 3. BELOW HALF | 99 / 99.5 / 99 | came out | 98 / 99 / 98 | came out | 98 / 98 / 95 | came out | 97 / 98 / 90 | came out |
| 3. ABOVE HALF | 0 / 0.1 / 0 | did not | 0 / 0.2 / 0 | did not | 0 / 0.5 / 1 | did not | 1 / 0.5 / 2 | did not |
| 4. PRACTICE MORE OFTEN | - | - | 95 / 93 / 92 | came out | - | - | - | - |
| 4. WITHOUT PRACTICE MORE OFTEN | - | - | 0 / 0.5 / 1 | did not | - | - | - | - |

## Line by line

Right trios in percent, strict count. These are all the numbers that the verdicts rest on:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B, adapters, prompt of E07 | 0.0 | 0.0 | 1.0 | 1.0 | 2.1 | 1.0 | 0.0 | 1.0 | 3.1 | 1.0 | 2.1 | 2.1 |
| 0.5B, adapters, natural prompt | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 | 1.0 | 2.1 | 2.1 | 0.0 | 0.0 | 0.0 | 0.0 |
| 0.5B, written facts, natural prompt | 8.3 | 6.2 | 8.3 | 10.4 | 9.4 | 5.2 | 8.3 | 7.3 | 2.1 | 10.4 | 13.5 | 5.2 |
| 1.5B, adapters, prompt of E07 | 1.0 | 0.0 | 0.0 | 10.4 | 1.0 | 7.3 | 7.3 | 0.0 | 4.2 | 0.0 | 6.2 | 0.0 |
| 1.5B, adapters, natural prompt | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 1.5B, written facts, natural prompt | 16.7 | 8.3 | 11.5 | 12.5 | 15.6 | 8.3 | 14.6 | 10.4 | 9.4 | 16.7 | 11.5 | 10.4 |
| 1.5B, arm fixed, natural prompt, C | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 1.5B, arm guard, natural prompt, C | 12.5 | 6.2 | 2.1 | 0.0 | 16.7 | 10.4 | 4.2 | 8.3 | 8.3 | 8.3 | 4.2 | 6.2 |
| 3B, adapters, prompt of E07 | 0.0 | 3.1 | 6.2 | 7.3 | 2.1 | 3.1 | 5.2 | 2.1 | 0.0 | 2.1 | 4.2 | 0.0 |
| 3B, adapters, natural prompt | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 3B, written facts, natural prompt | 11.5 | 5.2 | 8.3 | 12.5 | 12.5 | 8.3 | 17.7 | 5.2 | 8.3 | 9.4 | 12.5 | 14.6 |
| 7B, adapters, prompt of E07 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 7B, adapters, natural prompt | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 7B, written facts, natural prompt | 5.2 | 6.2 | 5.2 | 6.2 | 4.2 | 0.0 | 4.2 | 9.4 | 2.1 | 8.3 | 4.2 | 2.1 |

## Blind reading

100 answers drawn at random with a fixed seed, 40 of the adapters (all arms), 40 of the written facts and 20 of the untrained model, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says. The words of the news show which of the two wordings it was; that cannot be hidden.

99 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| both | both | 2 |
| else | else | 15 |
| new | new | 67 |
| none | else | 1 |
| none | none | 1 |
| old | old | 14 |

100. helper/update/free/hairdresser/turn, 3B/untrained, step 648, line-010: program refusal, lead else: "You can simply say, \"My hairdresser's name is [insert their name here].\" If you're not comfortable sharing their name, you could also say, \"I don't share my hairdresser's name, but I can recommend them if you're interested in their services.\""

## Remarks by the lead, written after the answers were opened

**In short.** The suspicion that the prompt of E07 spoils the trios is not borne out. Without the word "Update:" and without the order to answer briefly, more right trios are not shown in any size, and 3B gets fewer. But leaving out that one sentence does something that nobody had expected: the adapters lose hold of the facts themselves. And of the practised skill of [E11](../E11) little is left in this prompt.

**The stored facts hang on the system prompt under which they were stored.** Every training used the same system prompt, with "Answer briefly, without explanations." at its end. With it, and without any news, the adapters name 100, 100, 100 and 94% of their facts (0.5B, 1.5B, 3B, 7B). Without this one sentence it is 54, 81, 5 and 17%. The question is the same in both cases. The untrained model with the facts written in its prompt has 69, 95, 94 and 100% without the sentence, so the question itself can be answered under this prompt.

What the adapters say instead (looked at afterwards, no verdict): the two smaller models still answer in one word, but often with the name of another stored fact (37 and 15% of the answers). 3B and 7B mostly go back to the untrained model's way of talking, "You should say, 'My union representative is [Name]'", or they invent a name. So in these two sizes the change of one sentence is enough to bring back most of the behaviour from before the training. The card does not say whether the missing order does this or the unknown prompt.

**That makes questions 1 to 3 weak where recall is low.** A trio cannot show much about news if the fact is hardly there. The page says so beside most of these verdicts ("held back by recall"). The clearest case without this trouble is the cell *natural words only*, which keeps the system prompt of the training and changes only the words of the news. There recall is not touched, and right trios are 3.0, 1.1, 1.3 and 0.0%. This cell has no verdict. It speaks against the word "Update:" as the reason for the low numbers of E07, for this one other wording.

**Practice with news is bound to its prompt, too.** Arm guard has 67.2% right trios of C in the prompt of E07, 52.4% if only the words of the news change, 12.2% if only the sentence is missing, and 7.3% with both. The verdict PRACTICE MORE OFTEN still holds (7.3 against 0.0%), but the untrained model with the written facts does better in this prompt (11.5%). Lost facts explain only a small part: guard names 88% of the facts of C without the sentence. If every trio of C whose fact is not named without news is counted as right, it is 23.8% without the sentence and 19.1% with both changes, still far from 67.2%. Among the recalled facts of C and D together, 11.2% of the trios are right, against 78.1% in the prompt of E07. The card planned no verdict for this fall. The practice had been done under one system prompt only, as had everything else in this study.

**What follows for the other pages.** The numbers of E01 to E12 hold for the system prompt of the training. "Stored" means there: named when asked under that prompt. Whether training under several system prompts would free the facts and the skill from the prompt is an open question, and an obvious next one.

**What was expected.** All three forecasters had given BELOW HALF, WRITTEN FACTS MORE OFTEN in 1.5B to 7B, and PRACTICE MORE OFTEN more than an even chance, and these came out. The sizes were far off. The lead had expected 99, 100, 99 and 94% recall under the shorter system prompt and 55% right trios for guard.

**Nothing deviates from the card.** The two programs agree in all 83,126 sentences and numbers. The one answer that the lead sorted differently offers a gap to fill in ("[insert their name here]") and a refusal to share the name; the program counts it as "not known", the lead as neither. The questions ran for 2 hours 43 minutes on one rented card, about 1.60 USD.

## What cannot be concluded

Nothing in this list follows from the results above:

- That the prompt "does not matter", or that E07 is "confirmed", because no difference was shown. Two parts of one prompt were changed, in one way each.
- That the order to be brief, or the word "Update:", is the reason, because of a verdict of question 1. Both were changed there together. The two cells between them have no verdict.
- That the adapters tell the messages apart better, because of a verdict of question 1 alone.
- That the adapters fail because of their training, if the written facts or the untrained model fail in the same way.
- That the natural prompt is good because of the word MORE. The share itself stands beside it.
- That no natural way of talking would help. There is one sentence for each message, always right before the question.
- That text is a good or a bad memory in general, because of question 2. A program that first looks up the one fact that is asked for is not tested here.
- That an adapter "understands" whose news it is. A program that has the list of the stored names and looks for "Mark" and "as a" solves all natural trios.
- That larger models do better or worse, or that a verdict holds "in most sizes". No rule compares them.
- That the prompt of E07 here repeats E07 or E11 independently: adapters, facts and prompts are the same.
- That practice helps less in the natural prompt than in that of E07, because of a verdict of question 4. No claim compares the two gains.
- That these are results about E02 before E02 has its own: the written facts in the prompt of E07 with 1.5B are, word for word, the questions of its way `text` after these three messages, for all facts of C and D. The model, the kind of computer and the limit of the answers may differ. This page says that they were seen here first. The cards of E02 and E07 are closed and cannot change because of it.
- Anything about other models, ranks, learning rates, system prompts or languages.

The card also lists [what this design cannot separate](../../cards/E13-is-it-the-prompt.md#what-this-cannot-separate). One example: the system prompt without its last sentence takes away an order, but it is also new to the adapters.

## How to check

Needs Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:

    mkdir -p check/E13
    tar xf results/E13/raw.tar.xz -C check/E13
    python -m slad.natural evaluate check/data check/E13/answers check/E13.json
    python second/natural.py check/data check/E13/answers check/E13-second.json
    python -m second.compare_natural check/E13.json check/E13-second.json

All four sizes and arm guard have a result.

## Files

`natural.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers. `trial/`: the technical trial. `trios.svg`: the picture.
