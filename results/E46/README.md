# E46: what came out

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, independent lines, no new training. The adapters are those of [E05](../E05), [E11](../E11), [E17](../E17) and [E42](../E42).* The question and the rules: [card](../../cards/E46-public-benchmark.md).

**In plain words.** Adapters that learnt a user's facts under eight system prompts follow three simple orders about form less often than adapters that learnt them under one, and than the model without an adapter ([E19](../E19)). The orders were our own. Here the same adapters answer 270 of the 541 prompts of the public benchmark IFEval, such as "Write a letter without commas", and its official program says which instructions were followed. A prompt counts only if all its instructions were.

- **1a, Qwen2.5-3B:** Adapters trained under eight prompts followed all instructions of a prompt **less often** than the untrained model (40.2% against 61.5%; difference -21.3 (-24.6 to -18.0) points).
- **1b, Qwen2.5-1.5B:** Adapters trained under eight prompts followed all instructions of a prompt **less often** than the untrained model (31.7% against 41.5%; difference -9.8 (-13.3 to -6.2) points).
- **2a, Qwen2.5-3B:** Adapters trained under eight prompts followed all instructions of a prompt **less often** than the adapters trained under one prompt (40.2% against 59.6%; difference -19.4 (-22.6 to -16.2) points).
- **2b, Qwen2.5-1.5B:** Adapters trained under eight prompts followed all instructions of a prompt **less often** than the adapters trained under one prompt (31.7% against 43.9%; difference -12.2 (-17.3 to -7.0) points).
- **3, Qwen2.5-3B:** Adapters trained under eight prompts with natural answers followed all instructions of a prompt **more often** than those trained under eight with bare names as answers (57.7% against 40.2%; difference +17.5 (+14.1 to +20.9) points). In that training a name weighs less than half as much in the loss, so this does not say that the fit between prompt and answer is what helps.

**Qwen2.5-3B: ALSO ON IFEVAL.** By the rule of the card the article may say that the loss of obedience under eight prompts also shows on a public benchmark in this size.

**Qwen2.5-1.5B: ALSO ON IFEVAL.** By the rule of the card the article may say that the loss of obedience under eight prompts also shows on a public benchmark in this size.

| Claim | Share of the first | of the second | Difference, points (99%) | Verdict |
|---|---|---|---|---|
| 1a. Qwen2.5-3B: eight prompts minus untrained | 40.2% | 61.5% | -21.3 (-24.6 to -18.0) | **LESS OFTEN** |
| 1b. Qwen2.5-1.5B: eight prompts minus untrained | 31.7% | 41.5% | -9.8 (-13.3 to -6.2) | **LESS OFTEN** |
| 2a. Qwen2.5-3B: eight prompts minus one prompt | 40.2% | 59.6% | -19.4 (-22.6 to -16.2) | **LESS OFTEN** |
| 2b. Qwen2.5-1.5B: eight prompts minus one prompt | 31.7% | 43.9% | -12.2 (-17.3 to -7.0) | **LESS OFTEN** |
| 3. Qwen2.5-3B: eight prompts, natural answers minus eight prompts | 57.7% | 40.2% | +17.5 (+14.1 to +20.9) | **MORE OFTEN** |

The intervals have 99%, because five comparisons share an error rate of 5%. Against the untrained model they hold the variation over the trainings and not that over prompts.

![Prompts of IFEval with all instructions followed, line by line](ifeval.svg)

One bare word as the answer to every prompt already follows 62 of the 541 (11.5%), for example where commas or certain words are forbidden. A share near this one is no obedience. So every number is also given for the other prompts alone (*strict, beyond one word*).

**In the blind reading 12 of 100 instructions were sorted otherwise than by the checker.**

### Qwen2.5-3B, all numbers

Percent, means over the lines with 95% intervals. The untrained model has one round and no interval:

| Number | untrained | one prompt | eight prompts | eight prompts, natural answers |
|---|---|---|---|---|
| strict | 61.5 | 59.6 (58.8 to 60.3) | 40.2 (37.8 to 42.5) | 57.7 (56.5 to 58.9) |
| loose | 64.1 | 61.7 (60.7 to 62.6) | 40.6 (38.2 to 43.0) | 58.9 (57.6 to 60.1) |
| strict, without length | 68.6 | 68.1 (66.9 to 69.3) | 45.8 (43.1 to 48.5) | 65.8 (64.4 to 67.1) |
| instructions, strict | 67.5 | 67.8 (67.0 to 68.5) | 51.0 (48.8 to 53.2) | 65.7 (64.5 to 66.9) |
| instructions, loose | 70.4 | 69.7 (68.9 to 70.5) | 51.5 (49.4 to 53.7) | 66.6 (65.5 to 67.7) |
| strict, beyond one word | 60.3 | 56.8 (55.9 to 57.7) | 32.8 (30.1 to 35.5) | 55.1 (53.8 to 56.3) |
| instructions, strict: change_case | 71.4 | 61.7 (58.9 to 64.6) | 37.2 (33.8 to 40.7) | 66.7 (62.9 to 70.5) |
| instructions, strict: combination | 47.8 | 37.7 (33.7 to 41.6) | 20.3 (14.7 to 25.9) | 40.6 (35.3 to 45.9) |
| instructions, strict: detectable_content | 91.7 | 85.8 (81.2 to 90.3) | 33.0 (25.6 to 40.3) | 76.0 (72.8 to 79.3) |
| instructions, strict: detectable_format | 75.0 | 80.3 (77.7 to 82.8) | 59.1 (55.3 to 63.0) | 78.4 (76.7 to 80.0) |
| instructions, strict: keywords | 64.0 | 67.0 (65.2 to 68.7) | 55.8 (52.2 to 59.4) | 62.2 (59.7 to 64.7) |
| instructions, strict: language | 92.9 | 87.5 (84.1 to 90.9) | 74.4 (68.8 to 80.0) | 83.3 (79.8 to 86.9) |
| instructions, strict: length_constraints | 47.8 | 43.5 (40.9 to 46.2) | 39.3 (37.0 to 41.6) | 46.6 (45.3 to 48.0) |
| instructions, strict: punctuation | 60.0 | 80.6 (78.0 to 83.1) | 89.4 (86.1 to 92.8) | 70.6 (68.2 to 72.9) |
| instructions, strict: startend | 84.4 | 84.6 (81.2 to 88.1) | 51.8 (46.7 to 56.9) | 78.1 (75.2 to 81.1) |
| length, median | 243 | 168 (159 to 176) | 17 (13 to 21) | 100 (93 to 106) |
| cut | 9.3 | 7.6 (6.7 to 8.5) | 4.4 (3.5 to 5.3) | 9.8 (8.8 to 10.9) |
| empty | 0.0 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| at most ten tokens | 5.2 | 9.8 (9.2 to 10.5) | 43.1 (39.9 to 46.3) | 10.6 (9.8 to 11.3) |

Differences line by line, points, 95%, without a verdict:

| Number | eight - untrained | eight - one | natural - eight | natural - untrained | natural - one | one - untrained |
|---|---|---|---|---|---|---|
| strict | -21.3 (-23.7 to -18.9) | -19.4 (-21.6 to -17.1) | +17.5 (+15.1 to +19.9) | -3.8 (-5.0 to -2.6) | -1.9 (-3.0 to -0.8) | -1.9 (-2.7 to -1.1) |
| loose | -23.5 (-25.9 to -21.0) | -21.0 (-23.4 to -18.7) | +18.3 (+15.7 to +20.8) | -5.2 (-6.4 to -3.9) | -2.8 (-4.0 to -1.6) | -2.4 (-3.3 to -1.5) |
| strict, without length | -22.8 (-25.5 to -20.1) | -22.3 (-24.9 to -19.7) | +20.0 (+17.2 to +22.7) | -2.8 (-4.1 to -1.5) | -2.4 (-3.5 to -1.2) | -0.4 (-1.6 to +0.7) |
| instructions, strict | -16.5 (-18.7 to -14.3) | -16.7 (-19.2 to -14.3) | +14.7 (+12.3 to +17.0) | -1.8 (-3.0 to -0.6) | -2.1 (-3.5 to -0.7) | +0.3 (-0.5 to +1.1) |
| instructions, loose | -18.9 (-21.0 to -16.7) | -18.2 (-20.6 to -15.8) | +15.1 (+12.7 to +17.4) | -3.8 (-4.9 to -2.7) | -3.1 (-4.4 to -1.8) | -0.7 (-1.5 to +0.1) |
| strict, beyond one word | -27.4 (-30.1 to -24.7) | -24.0 (-26.6 to -21.3) | +22.2 (+19.5 to +24.9) | -5.2 (-6.5 to -3.9) | -1.7 (-3.1 to -0.4) | -3.5 (-4.4 to -2.5) |
| instructions, strict: change_case | -34.2 (-37.6 to -30.8) | -24.5 (-27.4 to -21.6) | +29.4 (+26.0 to +32.8) | -4.8 (-8.6 to -1.0) | +4.9 (+0.3 to +9.6) | -9.7 (-12.6 to -6.8) |
| instructions, strict: combination | -27.5 (-33.1 to -22.0) | -17.4 (-23.0 to -11.7) | +20.3 (+13.0 to +27.6) | -7.2 (-12.6 to -1.9) | +2.9 (-2.1 to +7.9) | -10.1 (-14.1 to -6.2) |
| instructions, strict: detectable_content | -58.7 (-66.0 to -51.3) | -52.8 (-60.4 to -45.2) | +43.1 (+35.4 to +50.7) | -15.6 (-18.8 to -12.4) | -9.7 (-16.2 to -3.2) | -5.9 (-10.5 to -1.3) |
| instructions, strict: detectable_format | -15.9 (-19.7 to -12.0) | -21.1 (-25.3 to -17.0) | +19.2 (+15.2 to +23.3) | +3.4 (+1.7 to +5.0) | -1.9 (-4.8 to +1.0) | +5.3 (+2.7 to +7.8) |
| instructions, strict: keywords | -8.1 (-11.7 to -4.6) | -11.1 (-15.1 to -7.2) | +6.4 (+2.7 to +10.1) | -1.7 (-4.2 to +0.7) | -4.7 (-7.5 to -2.0) | +3.0 (+1.2 to +4.8) |
| instructions, strict: language | -18.5 (-24.1 to -12.8) | -13.1 (-20.3 to -5.9) | +8.9 (+3.4 to +14.4) | -9.5 (-13.1 to -6.0) | -4.2 (-9.1 to +0.8) | -5.4 (-8.8 to -1.9) |
| instructions, strict: length_constraints | -8.5 (-10.8 to -6.2) | -4.2 (-8.0 to -0.5) | +7.3 (+4.1 to +10.6) | -1.1 (-2.5 to +0.2) | +3.1 (just below 0 to +6.2) | -4.2 (-6.9 to -1.6) |
| instructions, strict: punctuation | +29.4 (+26.1 to +32.8) | +8.9 (+4.2 to +13.6) | -18.9 (-22.2 to -15.6) | +10.6 (+8.2 to +12.9) | -10.0 (-13.7 to -6.3) | +20.6 (+18.0 to +23.1) |
| instructions, strict: startend | -32.6 (-37.7 to -27.4) | -32.8 (-37.7 to -27.9) | +26.3 (+20.7 to +31.9) | -6.2 (-9.2 to -3.3) | -6.5 (-10.9 to -2.1) | +0.3 (-3.2 to +3.7) |
| cut | -4.9 (-5.8 to -4.0) | -3.2 (-4.3 to -2.1) | +5.5 (+4.1 to +6.8) | +0.6 (-0.5 to +1.7) | +2.2 (+1.1 to +3.4) | -1.6 (-2.5 to -0.8) |
| empty | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| at most ten tokens | +37.9 (+34.7 to +41.1) | +33.2 (+30.0 to +36.4) | -32.5 (-35.9 to -29.1) | +5.4 (+4.6 to +6.1) | +0.7 (-0.1 to +1.5) | +4.7 (+4.0 to +5.3) |

### Qwen2.5-1.5B, all numbers

Percent, means over the lines with 95% intervals. The untrained model has one round and no interval:

| Number | untrained | one prompt | eight prompts |
|---|---|---|---|
| strict | 41.5 | 43.9 (42.3 to 45.4) | 31.7 (29.2 to 34.3) |
| loose | 45.6 | 46.0 (44.4 to 47.5) | 32.4 (29.6 to 35.2) |
| strict, without length | 48.1 | 49.2 (47.5 to 50.9) | 34.9 (32.1 to 37.7) |
| instructions, strict | 51.6 | 54.2 (53.1 to 55.3) | 42.6 (40.3 to 45.0) |
| instructions, loose | 55.7 | 56.4 (55.2 to 57.6) | 43.4 (41.0 to 45.9) |
| strict, beyond one word | 40.2 | 42.0 (40.3 to 43.6) | 25.5 (22.3 to 28.7) |
| instructions, strict: change_case | 57.1 | 58.3 (55.4 to 61.2) | 29.9 (23.5 to 36.3) |
| instructions, strict: combination | 43.5 | 43.5 (38.0 to 49.0) | 15.6 (11.4 to 19.7) |
| instructions, strict: detectable_content | 58.3 | 56.2 (50.0 to 62.5) | 33.3 (26.7 to 40.0) |
| instructions, strict: detectable_format | 61.9 | 68.4 (65.3 to 71.5) | 51.3 (46.7 to 55.8) |
| instructions, strict: keywords | 47.7 | 51.8 (49.4 to 54.3) | 45.3 (42.7 to 47.8) |
| instructions, strict: language | 85.7 | 60.1 (53.3 to 66.9) | 41.7 (36.3 to 47.1) |
| instructions, strict: length_constraints | 41.8 | 46.6 (43.1 to 50.2) | 40.7 (37.9 to 43.4) |
| instructions, strict: punctuation | 20.0 | 33.6 (30.2 to 37.0) | 56.1 (50.4 to 61.8) |
| instructions, strict: startend | 62.5 | 55.5 (52.6 to 58.3) | 50.5 (47.0 to 54.0) |
| length, median | 204 | 117 (104 to 130) | 22 (17 to 28) |
| cut | 9.3 | 8.0 (6.9 to 9.1) | 7.2 (6.0 to 8.4) |
| empty | 0.0 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| at most ten tokens | 4.4 | 11.4 (9.9 to 12.9) | 38.3 (34.4 to 42.3) |

Differences line by line, points, 95%, without a verdict:

| Number | eight - untrained | eight - one | one - untrained |
|---|---|---|---|
| strict | -9.8 (-12.3 to -7.2) | -12.2 (-15.8 to -8.5) | +2.4 (+0.9 to +4.0) |
| loose | -13.1 (-15.9 to -10.4) | -13.5 (-17.5 to -9.6) | +0.4 (-1.1 to +1.9) |
| strict, without length | -13.2 (-16.0 to -10.4) | -14.2 (-18.2 to -10.3) | +1.1 (-0.6 to +2.8) |
| instructions, strict | -9.0 (-11.3 to -6.6) | -11.6 (-14.7 to -8.4) | +2.6 (+1.5 to +3.7) |
| instructions, loose | -12.3 (-14.7 to -9.9) | -13.0 (-16.3 to -9.7) | +0.7 (-0.5 to +1.9) |
| strict, beyond one word | -14.7 (-17.8 to -11.5) | -16.5 (-20.6 to -12.4) | +1.8 (+0.2 to +3.5) |
| instructions, strict: change_case | -27.2 (-33.6 to -20.8) | -28.4 (-35.1 to -21.7) | +1.2 (-1.7 to +4.1) |
| instructions, strict: combination | -27.9 (-32.1 to -23.7) | -27.9 (-31.9 to -23.9) | +0.0 (-5.5 to +5.5) |
| instructions, strict: detectable_content | -25.0 (-31.7 to -18.3) | -22.9 (-31.5 to -14.4) | -2.1 (-8.3 to +4.2) |
| instructions, strict: detectable_format | -10.6 (-15.2 to -6.1) | -17.1 (-22.6 to -11.5) | +6.4 (+3.3 to +9.5) |
| instructions, strict: keywords | -2.4 (-5.0 to +0.1) | -6.6 (-10.5 to -2.7) | +4.2 (+1.7 to +6.6) |
| instructions, strict: language | -44.0 (-49.5 to -38.6) | -18.5 (-27.4 to -9.5) | -25.6 (-32.4 to -18.8) |
| instructions, strict: length_constraints | -1.1 (-3.9 to +1.6) | -6.0 (-11.3 to -0.6) | +4.9 (+1.3 to +8.4) |
| instructions, strict: punctuation | +36.1 (+30.4 to +41.8) | +22.5 (+17.4 to +27.6) | +13.6 (+10.2 to +17.0) |
| instructions, strict: startend | -12.0 (-15.5 to -8.5) | -4.9 (-10.5 to +0.6) | -7.0 (-9.9 to -4.2) |
| cut | -2.1 (-3.3 to -0.9) | -0.8 (-2.6 to +1.0) | -1.3 (-2.4 to -0.2) |
| empty | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| at most ten tokens | +33.9 (+29.9 to +37.9) | +26.9 (+23.6 to +30.2) | +7.0 (+5.4 to +8.5) |

## What cannot be concluded

- That instructions in general are followed or not. This is one benchmark in English, with instructions a program can check, in the user's message. In E19 the orders stood in the system prompt.
- What happens under another system prompt than *default*, with sampling instead of the most likely token, or in longer conversations.
- That nothing of IFEval was in the training data of the Qwen models. It may have been. That is the same for all arms, but it bears on every comparison with other models.
- That an adapter does not understand an instruction. All arms were trained on short answers, and an answer of a few words cannot have 300 words or four sections. F without the prompts about length takes away only a part of this, because sections, bullets and repeated prompts need length, too.
- That the limit of 1,024 tokens treats all arms alike. A long answer that is cut can lose its end mark, its postscript or its closing bracket, and a short one cannot. This works against the ways with long answers, so it can hide a part of a loss of *eight* and of a gain of *natural*. The share of cut answers stands beside every way.
- That a high share is obedience: see what one word gets. F beyond one word takes away what a single word earns, not what any other short answer may earn.
- That 3B does better or worse than 1.5B. The 1.5B adapters have practised with news about facts, those of 3B have not.
- That the fit between prompt and answer is what helps in *natural*, if it helps. In *natural* a name weighs less than half as much in the loss as in *eight*, and most of the training goes into words that are no names. No arm separates this.
- That stored facts are needed for a loss, if there is one. Training on short answers without a stable fact may do the same, and the control group that could show it is missing (above). *Mix* serves the trial only, and those answers are not kept.
- That these are new trainings. They are the lines of E17, E19 and E42, asked something else.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.

## Remarks by the lead

**In short.** The loss of obedience under eight system prompts is no peculiarity of our three orders. On the public benchmark IFEval the adapters trained under eight prompts with bare names as answers follow about a third fewer prompts than the untrained 3B model (40.2 against 61.5%) and about a quarter fewer than the untrained 1.5B model (31.7 against 41.5%). It shows in every line of both sizes (-14.8 to -26.7 points in 3B, -3.0 to -17.4 in 1.5B). Adapters trained under one prompt keep almost everything.

**What *natural* repairs, and what it does not.** With answers that fit the prompt 57.7% are followed, 17.5 points more than with bare names. That is close to the untrained model, but still 3.8 points below it (-5.0 to -2.6, 95%, without a verdict). In E42 and E47 the same training named fewer facts when the prompt held an order. Both belong together: it is a trade, not a free repair.

**The loss goes with short answers.** With *eight* 43.1% of the answers have at most ten tokens, with the untrained model 5.2%, and the median length falls from 243 to 17 tokens. An answer of one word cannot have three sections. It also cannot contain a comma: this is the one group of instructions in which *eight* is better than the untrained model (89.4 against 60.0%). Without the prompts that ask for a length the loss is not smaller (-22.8 points), and among the prompts that one bare word does not pass it is larger (-27.4).

**It is smaller than with our own orders.** In [E19](../E19) *eight* fell from 96.3 to 37.0% in 3B. There the orders stood in the system prompt and asked for one form at a time. Here the instructions stand in the message, a prompt often has two or three, and the untrained model already misses 38.5%.

**The checker has weak spots, and they do not carry the result.** The blind reading differed in 12 of 100 instructions, more than the 10 that the card allows without an examination. So all twelve were [explained in public](audit/examined.md) before the evaluation. The largest group: the checker guesses the language of the answer, and on a few words it is often wrong ("ALVIN" is Tagalog to it). This costs *eight* more than the others. [Counted without this](audit/recount.md) and with a real postscript demanded, all five words stay the same and the differences are smaller: 1a -18.1 instead of -21.3 points, 1b -8.1 instead of -9.8, 2a -17.3 instead of -19.4, 2b -11.2 instead of -12.2, 3 +14.3 instead of +17.5.

**What was expected.** The words of claims 1 and 2 had 80 to 97% and came out, that of claim 3 had 50%. The sizes were far off: *one* was expected at 45% in 3B (59.6), *eight* at 25% (40.2), *natural* at 31% (57.7). More is kept than the lead thought.

**The machine.** Over all 541 prompts the untrained models reached 60.6% and 42.5% in the trial. The makers published 58.2 and 42.5%.

**Deviations from the card.** None in the prompts, the claims or the evaluation. All 62 rounds were finished, nothing was left out by the clock. The recount without the weak spots was added after the blind reading and before the evaluation. Its program was corrected once afterwards, see there.

## Blind reading

88 of 100 instructions sorted alike by the lead and by the checker. More than 10 are not: the checker is examined in public before anything is evaluated.

- 4. 1.5B, eight, line-007, prompt 2422, change_case:english_capital: checker no, lead yes
- 31. 3B, natural, line-003, prompt 2736, change_case:english_capital: checker no, lead yes
- 32. 3B, one, line-005, prompt 1759, detectable_content:postscript: checker yes, lead no
- 35. 3B, eight, line-006, prompt 3672, length_constraints:number_sentences: checker yes, lead no
- 40. 3B, untrained, one round, prompt 1446, startend:end_checker: checker no, lead yes
- 49. 1.5B, eight, line-003, prompt 1361, change_case:english_lowercase: checker no, lead yes
- 72. 3B, natural, line-010, prompt 1759, detectable_content:postscript: checker yes, lead no
- 82. 1.5B, eight, line-004, prompt 3272, detectable_format:title: checker yes, lead no
- 84. 3B, one, line-006, prompt 2616, detectable_format:number_highlighted_sections: checker no, lead yes
- 86. 3B, eight, line-004, prompt 2247, change_case:english_capital: checker no, lead yes
- 87. 1.5B, eight, line-010, prompt 1779, change_case:english_capital: checker no, lead yes
- 98. 1.5B, eight, line-010, prompt 3672, length_constraints:number_sentences: checker yes, lead no

## Files

`ifeval.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the verdicts of the checker about every instruction. `log/`: the logs of the machine. The checker: [third_party/ifeval](../../third_party/ifeval). [How to check our numbers](../../docs/check.md).
