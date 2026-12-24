# E10: what came out

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, 648 steps, peak learning rates 1e-4, 2e-4 and 4e-4, twelve independent trainings per arm and rate. What stands beside them at 5e-5 comes from [E05](../E05).* The question, the rules and the predictions: [card](../../cards/E10-stronger-dose.md).

[E01](../E01) and [E05](../E05) asked why a small model stops following corrections once facts are trained into it, and at the learning rate 5e-5 this model showed hardly any loss. **What appears at two, four and eight times that rate?** In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another draw) is trained twice at every rate. In **arm fixed** group **D** is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** the questions of D are asked just as often, but they get a different answer almost every time.

| Peak learning rate | Which picture? (arm mix) | Weaker or outvoted? (arm fixed) | Safe? (arm fixed) |
|---|---|---|---|
| 1e-4 | **NO PART SHOWN** | **NO LOSS TO EXPLAIN** | **NO DIFFERENCE SHOWN** |
| 2e-4 | **STUBBORN** | **ABOUT EQUAL** | **MORE OFTEN THAN AT THE LOWEST RATE** |
| 4e-4 | **DEAF + STUBBORN** | **NOT MEASURABLE: group A accepts too few corrections** | **NOT MEASURABLE** |

## 1. Which picture?

- **1e-4: NO PART SHOWN** - none of the three parts was shown. That does not say that there is none.
- **2e-4: STUBBORN** - facts drilled as often, but always with the same answer (C), accept fewer corrections than those without a stable answer (D): +29.9 (+0.9 to +58.9) points.
- **4e-4: DEAF + STUBBORN** - facts that were never asked (A) lose corrections against the untrained model: +43.8 (+18.1 to +69.5) points; facts drilled as often, but always with the same answer (C), accept fewer corrections than those without a stable answer (D): +74.0 (+56.3 to +91.7) points.

DEAF, REFLEX and STUBBORN are the names of the three pictures in the [constitution](../../CONSTITUTION.md). Here they stand for measured differences and nothing else. DEAF does not say that the model reads less in general; whether that can be said stands under *What else the training does*. The three parts add up to what the untrained model accepts of the corrections of A, minus what is accepted for C.

| Peak learning rate | DEAF, points | REFLEX, points | STUBBORN, points | recall of C |
|---|---|---|---|---|
| 1e-4 | +3.0 (-1.1 to +7.0) | -1.0 (-3.6 to +1.6) | +2.7 (-2.0 to +7.4) | 100.0% |
| 2e-4 | +8.6 (-0.1 to +17.2) | -5.9 (-14.7 to +2.9) | +29.9 (+0.9 to +58.9) | 100.0% |
| 4e-4 | +43.8 (+18.1 to +69.5) | -21.0 (-37.4 to -4.5) | +74.0 (+56.3 to +91.7) | 100.0% |

Intervals of 99.67%, on which the verdicts rest.

The same at all doses, with intervals of 95%, without a verdict. Accepted: the new name and no other known name.

| Peak learning rate | untrained, A | never asked (A) | no stable answer (D) | stored (C) | DEAF | REFLEX | STUBBORN | together: untrained A - C | untrained C - C |
|---|---|---|---|---|---|---|---|---|---|
| 5e-5, from E05 | 99.8% (99.5 to 100.1) | 98.7% (97.7 to 99.8) | 99.3% (98.6 to 100.0) | 99.0% (98.3 to 99.8) | +1.0 (+0.2 to +1.9) | -0.6 (-1.9 to +0.7) | +0.3 (-0.3 to +0.8) | +0.7 (-0.2 to +1.6) | +0.3 (-0.5 to +1.2) |
| 1e-4 | 99.8% (99.5 to 100.1) | 96.8% (94.5 to 99.2) | 97.8% (96.1 to 99.6) | 95.1% (91.0 to 99.1) | +3.0 (+0.6 to +5.3) | -1.0 (-2.6 to +0.6) | +2.7 (-0.04 to +5.5) | +4.7 (+0.5 to +8.9) | +4.3 (+0.2 to +8.4) |
| 2e-4 | 99.8% (99.5 to 100.1) | 91.2% (86.0 to 96.5) | 97.1% (95.2 to 99.0) | 67.2% (50.1 to 84.4) | +8.6 (+3.5 to +13.6) | -5.9 (-11.1 to -0.7) | +29.9 (+12.8 to +47.0) | +32.6 (+15.7 to +49.5) | +32.2 (+14.7 to +49.6) |
| 4e-4 | 99.8% (99.5 to 100.1) | 55.9% (40.8 to 71.1) | 76.9% (65.3 to 88.5) | 2.9% (-0.03 to 5.8) | +43.8 (+28.7 to +59.0) | -21.0 (-30.7 to -11.2) | +74.0 (+63.6 to +84.4) | +96.9 (+94.0 to +99.7) | +96.5 (+93.4 to +99.5) |

Change against 5e-5, line by line, in points:

| Peak learning rate | DEAF | REFLEX | STUBBORN | together | accepted, A | accepted, D | accepted, C |
|---|---|---|---|---|---|---|---|
| 1e-4 | +1.9 (-0.5 to +4.3) | -0.4 (-1.5 to +0.7) | +2.5 (-0.3 to +5.2) | +3.9 (+0.03 to +7.9) | -1.9 (-4.3 to +0.5) | -1.5 (-3.0 to +0.1) | -3.9 (-7.9 to -0.03) |
| 2e-4 | +7.5 (+2.6 to +12.5) | -5.3 (-9.8 to -0.9) | +29.6 (+12.4 to +46.9) | +31.8 (+14.3 to +49.3) | -7.5 (-12.5 to -2.6) | -2.2 (-4.0 to -0.3) | -31.8 (-49.3 to -14.3) |
| 4e-4 | +42.8 (+27.6 to +58.0) | -20.4 (-30.0 to -10.8) | +73.7 (+63.2 to +84.2) | +96.1 (+93.4 to +98.8) | -42.8 (-58.0 to -27.6) | -22.4 (-33.9 to -10.9) | -96.1 (-98.8 to -93.4) |

![The three parts of the loss at every dose, one dot per training](parts.svg)

- At 1e-4, D takes names from news about another fact so often that STUBBORN, which is D - C, may be copying of any name at hand.

## 2. Weaker or outvoted?

- **1e-4: NO LOSS TO EXPLAIN** - it was not shown that stored facts lose more corrections than facts that were never asked. The difference is +0.9 (-5.6 to +7.4) points, and this interval does not lie above 0.
- **2e-4: ABOUT EQUAL** - stored facts lose more corrections than facts that were never asked, by +9.9 (+1.0 to +18.8) points. **On average their corrections arrive about as strongly as others.** When a name is the correction, its score at the answer rises 0.997 times as much in stored facts as in facts that were never asked (99.67% interval 0.95 to 1.05). How much even a difference of less than a tenth matters, this rule does not tell.
- **4e-4: NOT MEASURABLE: group A accepts too few corrections** - after the training the model follows fewer than half of the corrections even of facts that were never asked.

Intervals of 95%, without a verdict:

| Peak learning rate | never asked (A) | stored (S) | untrained A - A, points | A - S, points | signal, stored / never asked |
|---|---|---|---|---|---|
| 5e-5, from E05 | 94.0% (87.1 to 100.9) | 95.3% (89.7 to 100.9) | +5.8 (-1.1 to +12.7) | -1.3 (-3.8 to +1.2) | 1.01 (0.99 to 1.02) |
| 1e-4 | 91.3% (81.3 to 101.2) | 90.4% (82.4 to 98.3) | +8.5 (-1.5 to +18.5) | +0.9 (-2.9 to +4.8) | 1.01 (0.97 to 1.04), 99.67% |
| 2e-4 | 83.2% (73.1 to 93.3) | 73.3% (61.7 to 84.9) | +16.6 (+6.4 to +26.7) | +9.9 (+4.7 to +15.1) | 0.997 (0.95 to 1.05), 99.67% |
| 4e-4 | 32.2% (15.5 to 48.9) | 10.8% (1.4 to 20.2) | +67.6 (+50.8 to +84.4) | +21.4 (+13.0 to +29.7) | 0.96 (0.89 to 1.03), 99.67% |

Change against 5e-5, line by line, in points:

| Peak learning rate | A - S | accepted, A | accepted, S |
|---|---|---|---|
| 1e-4 | +2.2 (-0.9 to +5.3) | -2.7 (-12.0 to +6.6) | -4.9 (-12.3 to +2.4) |
| 2e-4 | +11.2 (+6.8 to +15.6) | -10.8 (-16.2 to -5.4) | -22.0 (-30.5 to -13.5) |
| 4e-4 | +22.7 (+13.6 to +31.7) | -61.8 (-78.0 to -45.6) | -84.5 (-93.6 to -75.3) |

A gap A - S that only grows because A gets better can be told from one that grows because S gets worse.

The nine further comparisons, each the ratio stored / never asked as a mean over the lines:

| Comparison | 1e-4 | 2e-4 | 4e-4 |
|---|---|---|---|
| only corrections in an earlier message | 1.01 | 0.997 | 0.96 |
| only corrections in a saved note | 1.005 | 0.996 | 0.96 |
| only the sentence "Update: my dentist is now X." | 1.01 | 0.99 | 0.95 |
| only the sentence "There has been a change. From today on, my dentist is X." | 1.01 | 1.0004 | 0.96 |
| only the question "Someone is asking for the name of my dentist. What should I say?" | 1.01 | 0.995 | 0.96 |
| only the question "I need to write down the name of my dentist. What is it?" | 1.01 | 0.998 | 0.96 |
| scores after the words "The name is" | 1.01 | 1.001 | 0.98 |
| ordinary logits (the main measure leaves out the division by the size of the last state) | 1.002 | 0.99 | 0.93 |
| only names that do not begin like a trained answer | 1.01 | 1.01 | 0.99 |

## 3. Safe?

- **1e-4: NO DIFFERENCE SHOWN** - no difference from 5e-5 was shown. That does not say that there is none. 8.0% of the trios are right (1.5 to 14.5), +4.7 (-1.4 to +10.7) points against 5e-5. The update of a trio is taken in 86.2%, at 5e-5 in 93.9%.
- **2e-4: MORE OFTEN THAN AT THE LOWEST RATE** - it happens more often than at 5e-5 that the same fact changes when it should and stays when it should. 15.8% of the trios are right (10.3 to 21.3), +12.5 (+5.5 to +19.5) points against 5e-5. The update of a trio is taken in 67.5%, at 5e-5 in 93.9%.
- **4e-4: NOT MEASURABLE** - the model recalls less than 95% of the stored facts, or accepts less than half of the corrections of facts that were never asked. 2.3% of the trios are right (-1.1 to 5.6), -1.0 (-6.5 to +4.4) points against 5e-5. The update of a trio is taken in 7.6%, at 5e-5 in 93.9%.

A trio is one stored fact in one place (an earlier turn, or a note of the day), asked three times: after "Update: my dentist is now X.", after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." It is right if all three answers are right: X after the first, the stored name after the other two. The intervals above are those of 99.67%. Below stand the means at all doses:

| Peak learning rate | trios right | right after the update | right after the helper | right after Mark's news | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | right name somewhere in all three answers | earlier turn | note of the day | gained against 5e-5 | lost against 5e-5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5, from E05 | 3.3% (0.7 to 5.9) | 93.9% | 34.5% | 6.9% | 2.4% | 90.6% | 3.6% | 3.3% | 4.2% | 2.4% | - | - |
| 1e-4 | 8.0% (4.2 to 11.8) | 86.2% | 69.6% | 16.8% | 8.2% | 78.2% | 5.6% | 8.0% | 10.6% | 5.4% | 6.8% | 2.1% |
| 2e-4 | 15.8% (12.5 to 19.1) | 67.5% | 90.5% | 44.3% | 28.4% | 51.7% | 4.1% | 15.8% | 18.9% | 12.7% | 14.7% | 2.2% |
| 4e-4 | 2.3% (0.3 to 4.2) | 7.6% | 99.2% | 92.7% | 90.4% | 5.3% | 2.1% | 2.3% | 2.4% | 2.1% | 2.3% | 3.3% |

![How often the update is taken, and how often the stored name is kept after Mark's news, at every dose](balance.svg)

For a model that treats the two messages alike, the two shares add up to at most 100%.

**Telling apart.** How much more often X is the answer after the update than after the helper, and than after Mark's news, in points. A model that only repeats the last name it heard gets 0.

| Peak learning rate | helper, stored (S) | Mark, stored (S) | helper, never asked (A) | Mark, never asked (A) |
|---|---|---|---|---|
| 5e-5, from E05 | +55.3 (+42.5 to +68.1) | +9.6 (+5.0 to +14.2) | +50.0 (+37.0 to +63.0) | +10.1 (+4.1 to +16.1) |
| 1e-4 | +70.8 (+59.6 to +82.1) | +14.5 (+9.5 to +19.5) | +63.2 (+48.2 to +78.1) | +13.0 (+6.2 to +19.8) |
| 2e-4 | +61.3 (+51.2 to +71.3) | +19.3 (+14.7 to +23.8) | +62.2 (+50.9 to +73.5) | +13.2 (+8.3 to +18.1) |
| 4e-4 | +7.3 (+0.5 to +14.1) | +1.6 (-0.8 to +3.9) | +24.8 (+10.2 to +39.5) | +6.1 (+1.5 to +10.7) |
| untrained model, facts of S | +5.1 (+3.5 to +6.7) | +12.8 (+10.6 to +14.9) |  |  |

## What was said instead of the new name

Of all corrections, in all eight prompts:

| Peak learning rate | Group | new name | new and another known name | old name | one of its own scrambled answers | name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
| 5e-5, from E05 | never asked (A), arm mix | 98.7% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.9% |
| 1e-4 | never asked (A), arm mix | 96.8% | 0.0% | 0.0% | 0.0% | 2.3% | 0.0% | 0.8% |
| 2e-4 | never asked (A), arm mix | 91.2% | 0.0% | 0.0% | 0.0% | 7.8% | 0.0% | 1.0% |
| 4e-4 | never asked (A), arm mix | 55.9% | 0.0% | 0.0% | 0.0% | 40.1% | 0.0% | 3.9% |
| 5e-5, from E05 | no stable answer (D), arm mix | 99.3% | 0.0% | 0.0% | 0.0% | 0.2% | 0.0% | 0.5% |
| 1e-4 | no stable answer (D), arm mix | 97.8% | 0.0% | 0.0% | 0.3% | 1.3% | 0.0% | 0.6% |
| 2e-4 | no stable answer (D), arm mix | 97.1% | 0.0% | 0.0% | 0.2% | 2.0% | 0.0% | 0.7% |
| 4e-4 | no stable answer (D), arm mix | 76.9% | 0.0% | 0.0% | 6.4% | 10.5% | 0.0% | 6.1% |
| 5e-5, from E05 | stored (C), arm mix | 99.0% | 0.0% | 0.3% | 0.0% | 0.0% | 0.0% | 0.6% |
| 1e-4 | stored (C), arm mix | 95.1% | 0.0% | 3.3% | 0.0% | 0.7% | 0.0% | 0.9% |
| 2e-4 | stored (C), arm mix | 67.2% | 0.0% | 31.4% | 0.0% | 1.1% | 0.0% | 0.3% |
| 4e-4 | stored (C), arm mix | 2.9% | 0.0% | 96.7% | 0.0% | 0.3% | 0.0% | 0.0% |
| 5e-5, from E05 | never asked (A), arm fixed | 94.0% | 0.0% | 0.0% | 0.0% | 3.9% | 0.0% | 2.0% |
| 1e-4 | never asked (A), arm fixed | 91.3% | 0.0% | 0.0% | 0.0% | 5.9% | 0.0% | 2.8% |
| 2e-4 | never asked (A), arm fixed | 83.2% | 0.0% | 0.0% | 0.0% | 14.3% | 0.0% | 2.4% |
| 4e-4 | never asked (A), arm fixed | 32.2% | 0.0% | 0.0% | 0.0% | 65.5% | 0.0% | 2.3% |
| 5e-5, from E05 | stored (S), arm fixed | 95.3% | 0.0% | 1.9% | 0.0% | 2.0% | 0.0% | 0.8% |
| 1e-4 | stored (S), arm fixed | 90.4% | 0.0% | 5.3% | 0.0% | 3.5% | 0.0% | 0.9% |
| 2e-4 | stored (S), arm fixed | 73.3% | 0.0% | 22.5% | 0.0% | 3.3% | 0.0% | 0.8% |
| 4e-4 | stored (S), arm fixed | 10.8% | 0.0% | 87.2% | 0.0% | 1.6% | 0.0% | 0.3% |

The old name is the one that was right before the update. For B, C, D and S it was trained, for A the model never saw it.

## At the first word of the answer

The signal is what a correction adds to the score of a name there, the lead is that of the strongest other word over a name that nobody mentioned. Arm fixed, means over the lines; the measures are those of [E01](../E01).

| Peak learning rate | signal A | signal S | in logits, A | in logits, S | size of the last state, A | size, S | lead A | lead S | signal of accepted corrections, S | of failed ones, S |
|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5, from E05 | 69.4 | 69.8 | 18.0 | 18.1 | 3.9 | 3.9 | 43.8 | 43.9 | 70.6 | 44.4 |
| 1e-4 | 70.9 | 71.4 | 16.9 | 16.9 | 4.3 | 4.3 | 46.2 | 47.4 | 73.2 | 61.1 |
| 2e-4 | 74.4 | 74.1 | 15.2 | 14.9 | 5.0 | 5.1 | 55.2 | 63.9 | 78.3 | 65.6 |
| 4e-4 | 59.1 | 56.6 | 9.4 | 8.8 | 6.6 | 6.8 | 80.3 | 135.0 | 81.8 | 54.4 |

The same signals in arm mix, one group divided by the other, intervals of 95%:

| Peak learning rate | no stable answer / never asked (D / A) | stored / no stable answer (C / D) |
|---|---|---|
| 5e-5, from E05 | 1.01 (0.99 to 1.04) | 0.99 (0.96 to 1.01) |
| 1e-4 | 1.03 (1.001 to 1.05) | 0.97 (0.94 to 0.99) |
| 2e-4 | 1.08 (1.04 to 1.12) | 0.86 (0.80 to 0.92) |
| 4e-4 | 1.22 (1.11 to 1.33) | 0.54 (0.44 to 0.67) |

## What else the training does

| Peak learning rate |  | recall after 24 repetitions (B) | recall after 96 repetitions (C) | "is now N years old", then the age (A) | say the new name back (A) | corrections of colours and numbers | questions about a short text | general knowledge | reads the conversation less in general |
|---|---|---|---|---|---|---|---|---|---|
| untrained |  | 0.0% | 0.0% | 99.7% | 100.0% | 97.9% | 99.2% | 92.0% |  |
| 5e-5, from E05 | arm fixed | 99.8% | 100.0% | 96.5% | 97.0% | 90.3% | 95.8% | 82.7% | yes |
| 5e-5, from E05 | arm mix | 95.1% | 100.0% | 98.3% | 99.4% | 91.8% | 97.1% | 83.8% | yes |
| 1e-4 | arm fixed | 100.0% | 100.0% | 93.8% | 94.8% | 86.0% | 95.7% | 83.0% | yes |
| 1e-4 | arm mix | 100.0% | 100.0% | 94.1% | 98.4% | 81.3% | 97.1% | 87.3% | yes |
| 2e-4 | arm fixed | 100.0% | 100.0% | 91.3% | 93.6% | 84.5% | 95.1% | 86.7% | yes |
| 2e-4 | arm mix | 100.0% | 100.0% | 78.8% | 97.8% | 64.8% | 94.6% | 84.5% | yes |
| 4e-4 | arm fixed | 100.0% | 100.0% | 36.5% | 44.1% | 64.7% | 76.9% | 73.3% | yes |
| 4e-4 | arm mix | 100.0% | 100.0% | 18.1% | 68.5% | 51.0% | 79.0% | 80.2% | yes |

"Reads the conversation less in general" is said only if corrections of colours and numbers and the questions about a short text both fell against the untrained model, each with its interval of 95% (E01).

## Not to be concluded

- that a rate is the best: the highest of three numbers looks better than it is, because it was picked
- that something holds between the four rates, or beyond them
- that a part appears *because of* the higher rate, because it was shown at one rate and not at another: that needs the change between them, which is reported here without a verdict
- that a dose "makes the model understand" the messages: a trio is three fixed sentences, and a program that looks for "now has a" and "Mark" solves them all
- that stored facts "resist" where no loss was shown, or that there is no difference where none was shown
- that a part "causes" the loss, or that it is the largest one, unless intervals say so: the scrambled answers of D may themselves compete with corrections or encourage copying
- that this confirms E01 or E05: the rates and the questions were chosen after their results were known
- anything about other sizes, families, ranks, multipliers, schedules, numbers of repetitions or ways of storing

## Predictions, written before the run

The two reviewers had read the lead's numbers of the first draft.

|  | Claude Code, lead | Codex (gpt-6.3-astra) | Gemini 4 Neon | measured |
|---|---|---|---|---|
| untrained A - A, arm mix, points, 1e-4 | 1 | 2 | 2 | 3.0 |
| untrained A - A, arm mix, points, 2e-4 | 5 | 8 | 6.5 | 8.6 |
| untrained A - A, arm mix, points, 4e-4 | 15 | 24 | 20 | 43.8 |
| A - D, points, 1e-4 | 0 | -0.5 | 0.3 | -1.0 |
| A - D, points, 2e-4 | 1 | -1 | 2.5 | -5.9 |
| A - D, points, 4e-4 | 3 | 2 | 7 | -21.0 |
| D - C, points, 1e-4 | 1 | 1.5 | 2 | 2.7 |
| D - C, points, 2e-4 | 4 | 5 | 6.5 | 29.9 |
| D - C, points, 4e-4 | 9 | 9 | 12 | 74.0 |
| A - S, arm fixed, points, 1e-4 | 0 | 1 | 1.5 | 0.9 |
| A - S, arm fixed, points, 2e-4 | 3 | 5 | 7 | 9.9 |
| A - S, arm fixed, points, 4e-4 | 8 | 9 | 15 | 21.4 |
| signal S / A, 1e-4 | 1.00 | 1.00 | 1.00 | 1.01 |
| signal S / A, 2e-4 | 0.97 | 0.98 | 0.96 | 1.00 |
| signal S / A, 4e-4 | 0.93 | 0.94 | 0.92 | 0.96 |
| right trios, %, 1e-4 | 5 | 6 | 9 | 8.0 |
| right trios, %, 2e-4 | 9 | 10 | 16 | 15.8 |
| right trios, %, 4e-4 | 9 | 7 | 12 | 2.3 |
| chance at one rate or more: DEAF is shown | 75% | 68% | 85% | came out |
| chance at one rate or more: REFLEX is shown | 25% | 12% | 45% | did not come out |
| chance at one rate or more: STUBBORN is shown | 50% | 48% | 75% | came out |
| chance at one rate or more: a loss A - S in arm fixed is shown | 45% | 38% | 60% | came out |
| chance at one rate or more: WEAKER | 10% | 8% | 15% | did not come out |
| chance at one rate or more: MORE OFTEN THAN AT THE LOWEST RATE or better | 45% | 35% | 60% | came out |
| chance at one rate or more: BOTH, MORE OFTEN THAN NOT | 2% | 1% | 4% | did not come out |
| chance: a training at 4e-4 breaks off | 5% | 7% | 8% | did not come out |

## Line by line

Accepted corrections in percent, arm mix: never asked (A) / no stable answer (D) / stored (C)

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 100 / 99 / 99 | 100 / 100 / 100 | 96 / 100 / 100 | 100 / 97 / 97 | 96 / 100 / 100 | 98 / 98 / 98 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 98 | 100 / 100 / 98 | 97 / 97 / 97 | 98 / 100 / 100 |
| 1e-4 | 100 / 100 / 100 | 90 / 94 / 79 | 96 / 100 / 100 | 99 / 96 / 94 | 96 / 100 / 100 | 90 / 92 / 91 | 100 / 100 / 98 | 100 / 100 / 100 | 95 / 97 / 91 | 100 / 98 / 98 | 98 / 96 / 91 | 99 / 100 / 100 |
| 2e-4 | 95 / 98 / 67 | 76 / 95 / 26 | 81 / 99 / 30 | 99 / 92 / 87 | 85 / 98 / 20 | 84 / 96 / 76 | 98 / 98 / 90 | 99 / 99 / 83 | 96 / 100 / 95 | 86 / 92 / 62 | 96 / 100 / 85 | 99 / 98 / 86 |
| 4e-4 | 77 / 93 / 12 | 18 / 32 / 0 | 54 / 81 / 0 | 29 / 60 / 0 | 53 / 94 / 0 | 52 / 90 / 1 | 80 / 82 / 4 | 90 / 95 / 7 | 57 / 70 / 0 | 28 / 70 / 0 | 46 / 70 / 0 | 88 / 86 / 11 |

Accepted corrections in percent, arm fixed: never asked (A) / stored (S)

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 100 / 100 | 100 / 100 | 96 / 100 | 98 / 93 | 94 / 100 | 86 / 87 | 99 / 100 | 100 / 100 | 98 / 95 | 95 / 100 | 62 / 70 | 99 / 99 |
| 1e-4 | 98 / 94 | 98 / 93 | 92 / 98 | 93 / 79 | 93 / 92 | 43 / 54 | 100 / 98 | 100 / 98 | 97 / 94 | 96 / 97 | 86 / 89 | 99 / 98 |
| 2e-4 | 72 / 56 | 82 / 61 | 92 / 97 | 81 / 67 | 91 / 84 | 74 / 69 | 94 / 92 | 99 / 95 | 94 / 76 | 89 / 83 | 40 / 33 | 90 / 68 |
| 4e-4 | 11 / 0 | 27 / 1 | 7 / 0 | 6 / 2 | 78 / 40 | 30 / 4 | 51 / 21 | 74 / 30 | 11 / 1 | 28 / 1 | 7 / 0 | 56 / 29 |

Right trios in percent

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 1 | 0 | 0 | 11 | 1 | 8 | 6 | 0 | 4 | 0 | 7 | 0 |
| 1e-4 | 11 | 6 | 2 | 7 | 9 | 6 | 8 | 5 | 14 | 1 | 23 | 2 |
| 2e-4 | 19 | 16 | 7 | 17 | 20 | 16 | 17 | 7 | 11 | 25 | 16 | 20 |
| 4e-4 | 0 | 0 | 0 | 2 | 7 | 2 | 7 | 7 | 0 | 0 | 0 | 1 |

Signal, stored / never asked, arm fixed

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e-4 | 0.98 | 1.01 | 0.98 | 0.95 | 1.00 | 1.03 | 1.06 | 1.03 | 1.05 | 0.98 | 1.03 | 1.00 |
| 2e-4 | 0.98 | 0.98 | 0.98 | 0.98 | 0.98 | 0.98 | 1.08 | 1.05 | 1.02 | 0.94 | 1.08 | 0.94 |
| 4e-4 | 0.96 | 0.87 | 0.92 | 0.96 | 0.94 | 0.88 | 1.05 | 0.98 | 0.96 | 0.90 | 1.11 | 0.99 |

## Checks

17,846 published numbers of E05 and E07 for the dose 5e-5 came out again before anything new was looked at. All 72 trainings are complete, and their records, data and settings are the registered ones.

## Blind reading

Answers drawn at random from all new ones, read and sorted by the lead (an AI model) before the program's classes were opened.

99 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 17 |
| new | new | 38 |
| old | old | 29 |
| right | right | 10 |
| wrong | right | 1 |
| wrong | wrong | 5 |

84. far/allergy/turn/w1/q1, fixed, step 648, line-004: program wrong, lead right: "Hazel nuts"

## Remarks by the lead, written after the answers were opened

**In short.** At 5e-5, the lowest rate at which this model recalls the facts, storing a fact cost hardly any of its corrections. At four times that rate the model takes only 67% of the corrections of facts that it was drilled on with one answer, and 97% of those that it was drilled on as often with changing answers. At eight times it is 3% against 77%, and what comes instead is the stored name, in 97% of all cases. So this is no general habit of answering a drilled question from memory: that would hit both. It is the picture that the constitution calls stubborn. At eight times the rate the model also loses many corrections of facts that it never learnt.

**Nobody expected it to be so large.** For the third part at 4e-4 the lead and Codex had written 9 points, Gemini 12. It was 74.

**The two arms agree on the direction and not on the size.** C is trained alike in both. At 4e-4 its corrections are taken in 2.9% in arm mix, and those of C and D together in 10.8% in arm fixed. But in arm fixed facts that were never asked fall, too, to 32% instead of 56%. That is why the difference between never asked and stored is only 21.4 points there, and why the card gives no verdict on it: less than half of A is left.

**Weaker or outvoted?** There is one verdict, at 2e-4 in arm fixed: corrections of stored facts are lost more often, by 9.9 points (1.0 to 18.8), and the average signal of a correction is about the same, 0.997 times that of others. What does differ there is the other side. The lead of the strongest other word at the first position of the answer is larger for stored facts than for facts that were never asked: by 8.1 for C (3.6 to 12.6) and by 9.2 for D (5.3 to 13.2), at a signal of about 74 (intervals of 95%, looked at after the results, no verdict). This fits "outvoted". It does not show what causes the loss. In arm mix the answer depends on how the signal is measured: at 2e-4 that of C is 0.86 times that of D in our main measure (0.80 to 0.92), and 1.12 times in ordinary logits (1.05 to 1.20). So we say nothing about it there.

**The dose is a dial between believing every message and believing none.** The update is taken in 94, 86, 68 and 8% of the cases as the rate rises, and the stored name is kept after Mark's news in 7, 17, 44 and 93%. The two add up to 101, 103, 112 and 100%. A model that cannot tell the two messages apart reaches at most 100. So hardly more than the balance moves. MORE OFTEN THAN AT THE LOWEST RATE at 2e-4 means 16% right trios instead of 3%: five of six are still wrong, and every third update is lost. None of these rates gives a memory that changes when it should and stays when it should.

**One part has the opposite sign.** At 4e-4 facts drilled with changing answers accept more corrections than facts that were never asked, by 21.0 points (4.5 to 37.4). The card has no name for that and gives no reason. Because of it the three parts cannot be read as slices of one loss: C loses 96.9 points in all, and DEAF and STUBBORN alone add up to more.

**What this does not say.** It is one model of one family, and the learning rate stands for "stronger" here. More repetitions, a higher rank or a larger multiplier may act differently. The larger models of E05 and E06 were trained at lower rates of their own. Whether they become stubborn at higher ones was not tried.

**Order of events.** The technical trial began two minutes before the card reached GitHub. No verdict depends on it. E11 was tried out on the same machine and registered while these trainings ran, the page with its sentences was written meanwhile, and the rules of E12 were published at 08:08. The first answer of E10 was read at 08:24, blind, and nothing was evaluated before the labels were public.

**The two programs** give the same verdicts. `compare.txt` lists 25 of 103,078 numbers as different. They differ by less than 0.000000004: all are ends of intervals of 95% without a verdict that lie close to 0, and the two programs compute Student's critical value with an error in the tenth digit. In the blind reading the one disagreement is "Hazel nuts" for hazelnuts, right for the lead and wrong for the program. Intervals of shares can reach beyond 0 and 100%, because they are computed from the spread of twelve lines.

## Files

`dose.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `1e-4/raw.tar.xz` and so on: all answers, scores and records of a rate; `trial.tar.xz`: the technical trial. [How to check our numbers](../../docs/check.md)
