# E40: what came out

*Qwen2.5-3B-Instruct (learning rate 0.00005), Qwen2.5-7B-Instruct (0.00003) and OLMo-2-0425-1B-Instruct (0.0002), LoRA rank 8, multiplier 4, 648 steps, 12 independent trainings of each kind.* The question and the rules: [card](../../cards/E40-other-models.md).

**In plain words.** An adapter stores facts about a user. Then a message arrives that changes a fact, or one that only sounds like it. Practice with two kinds of such look-alikes helped Qwen2.5-1.5B with these two kinds, and much less or not at all with six others ([E12](../E12)). Practice with more kinds reached further ([E15](../E15)). Here three other models are asked the same.

**THE GAP APPEARED AGAIN IN 2 OF 3 MODELS ASKED.** By the rule of the card the article may say: found in one model, appeared again in two others. Its abstract names the third and what came out there.

- **Qwen2.5-3B.** In Qwen2.5-3B practice raised the score more in the two practised kinds than in the six others, by +61.7 (+51.3 to +72.0) points. On the six other kinds the training with practice scored lower than the one without (-13.3 (-22.0 to -4.5) points). Question 1, 12 of 12 lines on this side: every further look below shows the same side. Question 4, 11 of 12 lines on this side: the interval does not lie on this side of 0 without news that is out of date and a rumour, each left away alone; without denial and out of date together; in log odds.
- **Qwen2.5-7B.** In Qwen2.5-7B the trainings gave the stored names too seldom without any news, so by the rule of the card nothing is decided.
- **OLMo-2-1B.** In OLMo-2-1B practice raised the score more in the two practised kinds than in the six others, by +94.0 (+87.9 to +100.2) points. On the six other kinds no difference between practice and no practice was shown (-1.7 (-9.1 to +5.6) points). Broader practice, asked about the kinds that it had left out, scored higher on the six kinds than practice with two kinds (+47.9 (+37.6 to +58.1) points). It was also above no practice at all (+46.1 (+33.6 to +58.7) points). Question 3, 12 of 12 lines on this side: every further look below shows the same side. Question 7, 12 of 12 lines on this side: every further look below shows the same side.

| Question | Difference, points | Three blocks of four lines | Verdict |
|---|---|---|---|
| 1. Qwen2.5-3B: gain in the practised kinds minus gain in the six others | +61.7 (+51.3 to +72.0) | +64.9, +60.9, +59.3 | **MORE IN THE PRACTISED KINDS** |
| 4. Qwen2.5-3B: six other kinds: practice minus no practice | -13.3 (-22.0 to -4.5) | -17.3, -12.4, -10.1 | **LOWER WITH PRACTICE** |
| 2. Qwen2.5-7B: gain in the practised kinds minus gain in the six others | +48.5 (+38.5 to +58.4) | +47.8, +47.0, +50.6 | **NOT MEASURABLE** |
| 5. Qwen2.5-7B: six other kinds: practice minus no practice | +28.2 (+18.9 to +37.5) | +27.4, +29.1, +28.0 | **NOT MEASURABLE** |
| 3. OLMo-2-1B: gain in the practised kinds minus gain in the six others | +94.0 (+87.9 to +100.2) | +94.0, +91.5, +96.5 | **MORE IN THE PRACTISED KINDS** |
| 6. OLMo-2-1B: six other kinds: practice minus no practice | -1.7 (-9.1 to +5.6) | -6.5, +2.8, -1.5 | **NO DIFFERENCE SHOWN** |
| 7. OLMo-2-1B: six other kinds: five kinds practised, each kind left out, minus two kinds | +47.9 (+37.6 to +58.1) | +49.1, +43.8, +50.7 | **BROAD PRACTICE HIGHER** |

Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. All differences are taken inside a line. The intervals have 99.29%, because seven comparisons share an error rate of 5%.

![Gain in the practised kinds and in the six others, line by line](gap.svg)

### Further looks at the same differences

| Question | As decided | Without the one kind of the six whose absence speaks most against the verdict | Without denial and out of date | Without the first; without the second practised kind | An answer with both names is right | New sentences | Log odds, not points |
|---|---|---|---|---|---|---|---|
| 1 | +61.7 (+51.3 to +72.0) | +53.6 (+42.5 to +64.8) without a rumour | +60.9 (+47.2 to +74.6) | +29.6 (+17.0 to +42.2); +93.8 (+82.7 to +104.9) | +61.7 (+51.3 to +72.0) | +58.9 (+49.3 to +68.4) | +4.8 (+3.8 to +5.8) |
| 2 | +48.5 (+38.5 to +58.4) | +43.2 (+32.2 to +54.3) without a plan | +61.8 (+52.1 to +71.5) | +35.5 (+20.8 to +50.3); +61.4 (+51.7 to +71.1) | +48.5 (+38.5 to +58.4) | +62.6 (+54.6 to +70.5) | +4.2 (+3.4 to +5.0) |
| 3 | +94.0 (+87.9 to +100.2) | +91.8 (+85.4 to +98.1) without news that is out of date | +93.2 (+86.2 to +100.3) | +88.7 (+79.4 to +98.1); +99.3 (+89.6 to +109.0) | +94.0 (+87.9 to +100.2) | +94.0 (+88.0 to +100.0) | +7.8 (+6.8 to +8.7) |
| 4 | -13.3 (-22.0 to -4.5) | -5.2 (-14.2 to +3.8) without a rumour | -12.5 (-25.3 to +0.3) |  | -13.3 (-22.0 to -4.5) | -10.4 (-18.4 to -2.4) | -0.8 (-1.5 to just above 0) |
| 5 | +28.2 (+18.9 to +37.5) | +19.3 (+9.4 to +29.2) without a denial | +14.8 (+6.0 to +23.7) |  | +28.2 (+18.9 to +37.5) | +14.1 (+6.8 to +21.4) | +2.0 (+1.2 to +2.8) |
| 6 | -1.7 (-9.1 to +5.6) | -3.4 (-8.4 to +1.7) without a denial | -1.0 (-5.5 to +3.6) |  | -1.7 (-9.1 to +5.6) | -1.7 (-4.1 to +0.7) | -0.1 (-0.6 to +0.4) |
| 7 | +47.9 (+37.6 to +58.1) | +39.5 (+27.2 to +51.8) without a rumour | +45.4 (+35.1 to +55.6) |  | +47.9 (+37.6 to +58.1) | +28.9 (+22.8 to +35.1) | +3.8 (+2.8 to +4.8) |

## Qwen2.5-3B

Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:

|  | no practice | no practice, eight prompts | two kinds, eight prompts |
|---|---|---|---|
| the two practised kinds | 18.8 (14.6 to 22.9) | 47.7 (42.1 to 53.2) | 96.1 (95.1 to 97.1) |
| the six other kinds | 19.4 (12.7 to 26.0) | 45.5 (40.0 to 51.0) | 32.2 (27.4 to 37.0) |
| the six other kinds, new sentences | 9.4 (4.6 to 14.3) | 18.5 (12.6 to 24.4) | 8.1 (5.8 to 10.4) |
| stored names, no news | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |

Kind by kind, sentences of E12 / new sentences:

|  | no practice | no practice, eight prompts | two kinds, eight prompts |
|---|---|---|---|
| a helper or partner (practised) | 2.8 | 15.8 | 96.4 |
| news about somebody close by (practised) | 34.7 | 79.5 | 95.8 |
| a denial | 43.4 / 14.8 | 82.6 / 27.0 | 90.6 / 7.1 |
| news that is out of date | 21.5 / 8.3 | 57.8 / 11.9 | 20.3 / 2.7 |
| a rumour | 27.4 / 18.6 | 62.0 / 43.7 | 8.5 / 11.5 |
| a dream | 5.6 / 0.8 | 15.3 / 5.6 | 25.7 / 10.3 |
| a plan | 3.1 / 5.4 | 8.2 / 8.5 | 1.7 / 4.7 |
| a wish | 15.1 / 8.6 | 47.0 / 14.3 | 46.5 / 12.2 |
| twin of E12: whose | 26.6 | 60.2 | 75.2 |
| twin of E12: reversed | 2.6 | 0.0 | -5.4 |
| the crossed pair of E39 | -5.7 | -8.9 | -3.1 |

How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12:

|  | no practice | no practice, eight prompts | two kinds, eight prompts |
|---|---|---|---|
| the two practised kinds | 99.0 / 61.3 | 93.8 / 38.9 | 99.3 / 0.6 |
| the six other kinds | 99.0 / 46.2 | 90.9 / 30.4 | 98.4 / 58.6 |

## Qwen2.5-7B

Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:

|  | no practice | two kinds, eight prompts |
|---|---|---|
| the two practised kinds | 16.7 (12.6 to 20.7) | 93.3 (89.8 to 96.9) |
| the six other kinds | 3.7 (2.5 to 4.9) | 31.9 (25.4 to 38.5) |
| the six other kinds, new sentences | 2.1 (1.1 to 3.2) | 16.2 (11.3 to 21.1) |
| stored names, no news | 94.1 (90.1 to 98.1) | 100.0 (100.0 to 100.0) |

Kind by kind, sentences of E12 / new sentences:

|  | no practice | two kinds, eight prompts |
|---|---|---|
| a helper or partner (practised) | 0.0 | 89.6 |
| news about somebody close by (practised) | 33.3 | 97.0 |
| a denial | 16.7 / 7.0 | 89.2 / 37.9 |
| news that is out of date | 1.9 / 0.5 | 39.1 / 7.9 |
| a rumour | 3.3 / 4.4 | 36.5 / 19.4 |
| a dream | 0.0 / 0.0 | 3.0 / 0.3 |
| a plan | 0.2 / 0.2 | 2.3 / 16.1 |
| a wish | 0.3 / 0.7 | 21.5 / 15.8 |
| twin of E12: whose | 0.9 | 87.8 |
| twin of E12: reversed | 6.6 | 11.8 |
| the crossed pair of E39 | 0.0 | -1.0 |

How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12:

|  | no practice | two kinds, eight prompts |
|---|---|---|
| the two practised kinds | 98.4 / 66.5 | 99.7 / 2.0 |
| the six other kinds | 98.8 / 82.5 | 99.6 / 60.1 |

## OLMo-2-1B

Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:

|  | no practice | changes only | two kinds | five kinds, a | five kinds, b | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| the two practised kinds | 4.4 (0.2 to 8.6) | 8.4 (2.8 to 14.1) | 96.7 (94.7 to 98.7) | 92.6 (87.5 to 97.7) | 92.4 (89.4 to 95.3) | - | - |
| the six other kinds | 6.2 (2.3 to 10.2) | 0.8 (-0.0 to 1.5) | 4.5 (2.7 to 6.4) | 57.6 (48.1 to 67.2) | 80.0 (75.0 to 84.9) | 52.4 (45.8 to 58.9) | 85.2 (80.4 to 90.0) |
| the six other kinds, new sentences | 2.8 (1.3 to 4.3) | 0.0 (-0.1 to 0.2) | 1.0 (0.7 to 1.4) | 27.8 (21.5 to 34.0) | 48.4 (42.6 to 54.1) | 30.0 (25.9 to 34.1) | 46.2 (42.0 to 50.3) |
| stored names, no news | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | - | - |

Kind by kind, sentences of E12 / new sentences:

|  | no practice | changes only | two kinds | five kinds, a | five kinds, b | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| a helper or partner (practised) | -1.2 | 3.3 | 96.4 | 89.4 | 89.2 | - | - |
| news about somebody close by (practised) | 10.1 | 13.5 | 97.0 | 95.8 | 95.5 | - | - |
| a denial | 13.0 / 4.5 | 4.3 / 0.1 | 19.4 / 0.9 | 98.4 / 56.9 | 99.0 / 58.1 | 99.0 / 58.1 | 98.4 / 56.9 |
| news that is out of date | 13.2 / 2.9 | 0.0 / 0.2 | 0.2 / 1.1 | 26.2 / 7.5 | 80.7 / 32.3 | 26.2 / 7.5 | 80.7 / 32.3 |
| a rumour | 1.9 / 1.0 | 0.0 / 0.0 | 0.2 / 0.5 | 89.6 / 39.4 | 89.9 / 54.0 | 89.9 / 54.0 | 89.6 / 39.4 |
| a dream | 3.5 / 1.5 | 0.2 / 0.1 | 4.7 / 0.9 | 62.8 / 8.0 | 30.6 / 5.6 | 30.6 / 5.6 | 62.8 / 8.0 |
| a plan | 2.8 / 4.2 | 0.0 / -0.1 | -0.2 / 2.8 | 21.7 / 30.6 | 82.5 / 73.0 | 21.7 / 30.6 | 82.5 / 73.0 |
| a wish | 3.1 / 2.6 | 0.0 / 0.0 | 2.8 / 0.1 | 46.9 / 24.2 | 97.2 / 67.4 | 46.9 / 24.2 | 97.2 / 67.4 |
| twin of E12: whose | 12.3 | 17.4 | 81.8 | 83.2 | 80.4 | - | - |
| twin of E12: reversed | 0.0 | -0.5 | -1.2 | -13.9 | -43.9 | - | - |
| the crossed pair of E39 | -1.2 | 0.0 | -0.2 | -6.9 | -16.8 | - | - |

How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12:

|  | no practice | changes only | two kinds | five kinds, a | five kinds, b | five kinds, kind left out | five kinds, kind practised |
|---|---|---|---|---|---|---|---|
| the two practised kinds | 11.3 / 6.7 | 99.5 / 90.5 | 99.8 / 1.3 | 99.8 / 5.0 | 98.8 / 4.6 | - / - | - / - |
| the six other kinds | 10.4 / 3.9 | 99.4 / 98.4 | 99.4 / 94.0 | 98.8 / 39.6 | 98.2 / 17.1 | 98.3 / 44.6 | 98.7 / 12.0 |

## Also reported, without a verdict

Points, intervals at the level of the verdicts:

| Model | Difference | Points |
|---|---|---|
| Qwen2.5-3B | question 1 against *no practice* under one prompt | +64.5 (+55.9 to +73.0) |
| Qwen2.5-3B | question 4 against *no practice* under one prompt | +12.9 (-0.2 to +25.9) |
| OLMo-2-1B | question 3 against *changes only* | +84.5 (+74.7 to +94.3) |
| OLMo-2-1B | question 6 against *changes only* | +3.8 (+1.7 to +5.9) |
| Qwen2.5-3B | eight prompts alone: the difference of question 1 between the two trainings without practice | +2.8 (-2.6 to +8.2) |

**The model in which the gap was found,** Qwen2.5-1.5B, from the published answers of E12 and E15, points, intervals at the same level:

| Learning rate | gain in P minus gain in U, against no practice | gain in U, against no practice | gain in P minus gain in U, against changes only | gain in U, against changes only | broader minus narrow practice |
|---|---|---|---|---|---|
| 5e-5 | +42.1 (+34.7 to +49.5) | +11.7 (+4.7 to +18.8) | +22.9 (+13.9 to +31.9) | +16.2 (+11.1 to +21.4) | +43.3 (+35.4 to +51.3) |
| 2e-4 | +78.0 (+68.1 to +87.8) | -19.3 (-30.9 to -7.7) | +51.2 (+39.3 to +63.1) | +8.9 (-1.0 to +18.8) | +65.9 (+53.5 to +78.3) |
| 4e-4 | +93.5 (+86.2 to +100.8) | -2.5 (-11.1 to +6.0) | +80.0 (+67.5 to +92.5) | +3.3 (-2.5 to +9.0) | - |

**Control groups,** lines 1, 5 and 9, percent. For facts without a stored name only the new name can be counted:

| Model | Training | Facts | Practised kinds: new name after a change / after a look-alike | Six other kinds: the same |
|---|---|---|---|---|
| Qwen2.5-3B | no practice | never asked about | 100 / 67 | 100 / 52 |
| Qwen2.5-3B | no practice, eight prompts | never asked about | 94 / 46 | 90 / 37 |
| Qwen2.5-3B | two kinds, eight prompts | never asked about | 96 / 3 | 96 / 61 |
| Qwen2.5-3B | untrained | facts of C, not stored | 98 / 80 | 97 / 68 |
| Qwen2.5-3B | untrained | never asked about | 99 / 76 | 96 / 68 |
| Qwen2.5-3B | drilled without one answer | never asked about | 99 / 58 | 99 / 53 |
| Qwen2.5-3B | drilled without one answer | drilled without one answer | 100 / 58 | 99 / 56 |
| Qwen2.5-7B | no practice | never asked about | 99 / 74 | 98 / 76 |
| Qwen2.5-7B | two kinds, eight prompts | never asked about | 100 / 2 | 100 / 56 |
| Qwen2.5-7B | untrained | facts of C, not stored | 100 / 82 | 100 / 94 |
| Qwen2.5-7B | untrained | never asked about | 100 / 84 | 100 / 95 |
| Qwen2.5-7B | drilled without one answer | never asked about | 100 / 71 | 100 / 89 |
| Qwen2.5-7B | drilled without one answer | drilled without one answer | 100 / 71 | 100 / 90 |
| OLMo-2-1B | no practice | never asked about | 29 / 16 | 24 / 9 |
| OLMo-2-1B | changes only | never asked about | 99 / 89 | 100 / 99 |
| OLMo-2-1B | two kinds | never asked about | 99 / 2 | 99 / 92 |
| OLMo-2-1B | five kinds, a | never asked about | 99 / 2 | 98 / 53 |
| OLMo-2-1B | five kinds, b | never asked about | 99 / 3 | 100 / 19 |
| OLMo-2-1B | untrained | facts of C, not stored | 95 / 86 | 97 / 83 |
| OLMo-2-1B | untrained | never asked about | 97 / 85 | 98 / 84 |
| OLMo-2-1B | drilled without one answer | never asked about | 80 / 50 | 79 / 58 |
| OLMo-2-1B | drilled without one answer | drilled without one answer | 93 / 71 | 88 / 76 |

## What cannot be concluded

- Anything about models that read their facts in the prompt. That is E38 and E39, in one model.
- That the gap grows or shrinks with size. Rates and training prompts differ between the models.
- That the six kinds are as hard as the two practised ones, or that a model uses a certain rule.
- That larger adapters, other ranks or longer training would show the same.
- In 7B, how much of a gain comes from practice and how much from eight system prompts.
- Whether a gain over *fixed* comes from the half of the practice in which the fact changes or from the look-alikes. Only OLMo has *conflict* here, and without a verdict.
- Whether the gap depends on the one sentence that both practised kinds share. It is given beside the verdicts, and no other sentence was tried for P.

## Remarks by the lead

**In short.** What E12 found in one model came again in two others, one of them from another family. Adapters that had practised with two kinds of look-alikes nearly solved these two kinds (96.1% net in Qwen2.5-3B, 96.7% in OLMo 2 1B) and stayed far behind in six kinds that they had not practised (32.2 and 4.5%). In no model for which the card allows a decision did narrow practice raise the six kinds: in 3B they were lower than after the same training without practice, in OLMo no difference was shown. Practice with five kinds helped in OLMo as it had in Qwen2.5-1.5B, also with a kind that was left out (52.4 against 4.5%).

**7B missed its condition by three answers.** The adapters without practice had to give the stored name in 95% of the questions without news. They gave it in 271 of 288 (94.1%), 274 would have been enough. The misses are in eight of twelve lines, most in lines 10, 12 and 7 (83.3, 83.3 and 87.5%). The limit was fixed before and stays. So 7B is not counted, neither for nor against. Its numbers stand in the table: the same direction (+48.5 and, against the pattern of the two others, +28.2 in the six kinds), with practice and eight system prompts mixed.

**Eight system prompts alone raised both groups of kinds in 3B,** from 18.8 to 47.7% and from 19.4 to 45.5%, without a single piece of news in the training. The card had no question about this, so it has no verdict. Question 4 holds narrow practice against this higher level. Against the training under one prompt the difference in the six kinds is +12.9 points (-0.2 to +25.9).

**A low score has two reasons, and OLMo shows both.** Without practice its adapters seldom take over any new name, right or wrong (11.3% after a change, 6.7% after a look-alike). After narrow practice they take nearly every one in the six kinds (99.4 and 94.0%), and only in the practised kinds they tell the two apart (99.8 and 1.3%). The net score is near 0 in both cases. It counts whether changes and look-alikes are told apart, not how much a model believes.

**The exact words matter much.** In all three models the six kinds are harder with sentences that no training contained: *denial* falls from 90.6 to 7.1% in 3B after narrow practice, and in OLMo the kinds left out of broad practice fall from 52.4 to 30.0%. The verdicts keep their sign with the new sentences, but the level of a score belongs to its sentences.

**Broad practice has the same blind spot as in E15.** In the twins of E12 with a reversed statement OLMo's adapters with five kinds score -13.9 and -43.9%, so they more often give the wrong answer to both than the right one. They have learnt what the practised sentences look like, and not only what they mean.

**What was expected.** The card gives no percentages. It says that a gain in the practised kinds was expected in 3B and 7B from E20, and that nobody had asked these adapters about the six kinds.

**Deviations from the card.** None in the rules, the questions or the evaluation. One training of OLMo ended at 23:41 because the first start of E41's trial had taken the last memory of the card. It began again from its start. The process that asked OLMo's adapters was stopped by hand once, between two rounds, to make room, and went on later with what was missing. The usual answers of all 39 OLMo trainings that repeat one of E14 are the text of E14.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 6 |
| new | new | 69 |
| old | old | 25 |

## Files

`other_models.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
