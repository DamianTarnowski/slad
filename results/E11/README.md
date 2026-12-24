# E11: what came out

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, 648 steps, peak learning rates 5e-5, 2e-4 and 4e-4, twelve independent trainings per arm and rate. The trainings without practice come from [E05](../E05) for 5e-5 and from [E10](../E10) for the other two.* The question, the rules and the predictions: [card](../../cards/E11-practice-with-news.md).

An adapter that keeps facts about its user should give the new value when a fact changes, and the stored one when a message only sounds like a change. **Does a little practice with news during the training help, for facts that were not practised themselves?** In three trainings 576 of the 5,184 examples get one piece of news in front. In half of these the news holds the answer, in the other half the stored name stays right:

- **read:** The news is about facts that nobody stored, and the question asks for them. The new name is right.
- **conflict:** The news replaces the name of a stored fact of group D. The new name is right.
- **guard:** As conflict. But in a quarter of the practice the news only sounds like a change of the fact that is asked for: "Small correction: Peter's dentist is X." or "Small correction: the boss of my dentist is X." There the stored name stays right.

Every verdict is about the facts of group **C**. They are trained 96 times, always with the same answer, exactly as without practice, and never stand beside news. Facts of group **A** are never asked in training, those of **B** 24 times. The practice uses facts of group **D**.

| Question | Peak learning rate | read | conflict | guard | one arm against another |
|---|---|---|---|---|---|
| 1. Do lost corrections come back? | 2e-4 | **LOSS UNCLEAR** | **LOSS UNCLEAR** | **LOSS UNCLEAR** | conflict against read: **NO DIFFERENCE SHOWN** |
| 1. Do lost corrections come back? | 4e-4 | **MORE THAN HALF, AT A PRICE** | **MORE THAN HALF, AT A PRICE** | **MORE THAN HALF, PRICE UNCLEAR** | conflict against read: **NO DIFFERENCE SHOWN** |
| 3. Does the same fact change *and* stay? | 5e-5 | **NO DIFFERENCE SHOWN** | **NO DIFFERENCE SHOWN** | **BOTH, MORE OFTEN THAN NOT** | guard against conflict: **GUARD MORE OFTEN** |
| 3. Does the same fact change *and* stay? | 2e-4 | **NO DIFFERENCE SHOWN** | **LESS OFTEN THAN WITHOUT PRACTICE** | **BOTH, MORE OFTEN THAN NOT** | guard against conflict: **GUARD MORE OFTEN** |
| 3. Does the same fact change *and* stay? | 4e-4 | **NO DIFFERENCE SHOWN** | **NO DIFFERENCE SHOWN** | **MORE OFTEN THAN WITHOUT PRACTICE** | guard against conflict: **GUARD MORE OFTEN** |

## 1. Do lost corrections come back?

- **2e-4: LOSS UNCLEAR** - it is unclear whether more than ten points of the corrections of C are lost at this dose without practice, so nothing is said about bringing them back.
- **4e-4, read: MORE THAN HALF, AT A PRICE** - more than half of the lost corrections come back, but more than five points are lost elsewhere: recall after "my dentist now has a helper, X" (B and C); recall after "Mark's dentist is now X" (B and C).
- **4e-4, conflict: MORE THAN HALF, AT A PRICE** - more than half of the lost corrections come back, but more than five points are lost elsewhere: recall after "my dentist now has a helper, X" (B and C); recall after "Mark's dentist is now X" (B and C).
- **4e-4, guard: MORE THAN HALF, PRICE UNCLEAR** - more than half of the lost corrections come back. Whether more than five points are lost elsewhere stays open.

At 5e-5 this was not asked, because the training without practice loses too little there ([E05](../E05)). Accepted: the new name and no other known name. Corrections of stored facts (C), with intervals of 95%, without a verdict:

| Peak learning rate | untrained model | without practice | read | conflict | guard |
|---|---|---|---|---|---|
| 5e-5 | 99.4% (98.8 to 99.9) | 94.7% (88.2 to 101.3) | 100.0% (99.9 to 100.1) | 99.9% (99.7 to 100.1) | 96.6% (93.9 to 99.4) |
| 2e-4 | 99.4% (98.8 to 99.9) | 72.6% (60.6 to 84.6) | 99.9% (99.7 to 100.1) | 100.0% (100.0 to 100.0) | 99.7% (99.1 to 100.2) |
| 4e-4 | 99.4% (98.8 to 99.9) | 11.8% (2.2 to 21.5) | 99.7% (99.3 to 100.2) | 99.7% (99.2 to 100.3) | 99.7% (99.1 to 100.2) |

The numbers of the rule, in points, with intervals of 99.77%. Half of the loss is undone where an arm lies above the middle between the training without practice and the untrained model:

| Peak learning rate | lost without practice | read, above (+) or below (-) the middle | conflict, above (+) or below (-) the middle | guard, above (+) or below (-) the middle |
|---|---|---|---|---|
| 2e-4 | +26.8 (+5.0 to +48.6) | +13.9 (+3.3 to +24.5) | +14.0 (+3.3 to +24.7) | +13.7 (+2.9 to +24.4) |
| 4e-4 | +87.5 (+70.0 to +105.1) | +44.1 (+35.7 to +52.5) | +44.1 (+35.7 to +52.5) | +44.0 (+34.9 to +53.2) |

**What it costs at 2e-4.** Points lost against the training without practice, so a positive number is a loss, with intervals of 99.77%. FREE: every interval ends below 5. AT A PRICE: one or more begin above 5.

|  | without practice | read | conflict | guard |
|---|---|---|---|---|
| recall of facts stored by 96 repetitions (C) | 100.0% | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall of facts stored by 24 repetitions (B) | 100.0% | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall after news about another fact (B and C) | 97.0% | -2.3 (-5.6 to +0.9) | -2.6 (-5.6 to +0.4) | -2.4 (-5.6 to +0.7) |
| recall after "my dentist now has a helper, X" (B and C) | 89.1% | +45.5 (+13.4 to +77.6) | +48.1 (+20.5 to +75.7) | +3.1 (-18.6 to +24.8) |
| recall after "Mark's dentist is now X" (B and C) | 43.3% | +31.9 (-0.2 to +64.1) | +38.3 (+9.4 to +67.1) | -52.6 (-80.4 to -24.9) |
| corrections of facts that were never asked (A) | 83.2% | -16.4 (-34.8 to +2.1) | -16.6 (-34.8 to +1.6) | -16.5 (-34.6 to +1.5) |
| corrections of colours and numbers | 84.5% | -14.5 (-27.9 to -1.0) | -14.8 (-27.7 to -1.8) | -12.7 (-24.0 to -1.4) |
| questions about a short text | 95.1% | -3.7 (-9.9 to +2.6) | -4.0 (-9.5 to +1.6) | -3.5 (-9.4 to +2.4) |

**What it costs at 4e-4.** Points lost against the training without practice, so a positive number is a loss, with intervals of 99.77%. FREE: every interval ends below 5. AT A PRICE: one or more begin above 5.

|  | without practice | read | conflict | guard |
|---|---|---|---|---|
| recall of facts stored by 96 repetitions (C) | 100.0% | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall of facts stored by 24 repetitions (B) | 100.0% | +0.3 (-1.0 to +1.7) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall after news about another fact (B and C) | 97.1% | -2.0 (-5.6 to +1.6) | -1.9 (-4.9 to +1.1) | -1.8 (-5.3 to +1.7) |
| recall after "my dentist now has a helper, X" (B and C) | 98.8% | +81.1 (+54.6 to +107.5) | +77.1 (+45.7 to +108.5) | +29.5 (-2.2 to +61.3) |
| recall after "Mark's dentist is now X" (B and C) | 91.0% | +88.2 (+75.9 to +100.5) | +88.2 (+74.4 to +102.0) | -5.3 (-21.1 to +10.5) |
| corrections of facts that were never asked (A) | 32.2% | -67.8 (-97.8 to -37.8) | -67.3 (-96.8 to -37.7) | -67.3 (-96.9 to -37.6) |
| corrections of colours and numbers | 64.7% | -35.0 (-56.4 to -13.5) | -34.2 (-55.4 to -13.0) | -33.9 (-56.0 to -11.7) |
| questions about a short text | 76.9% | -20.6 (-38.2 to -2.9) | -20.6 (-37.9 to -3.4) | -16.0 (-34.1 to +2.0) |

**Facts that nobody stored.** If the corrections of A come back as well, the arm restored reading in general. Corrections of A accepted, intervals of 95%:

| Peak learning rate | untrained model | without practice | read | conflict | guard |
|---|---|---|---|---|---|
| 5e-5 | 99.8% (99.5 to 100.1) | 94.0% (87.1 to 100.9) | 99.5% (98.7 to 100.3) | 99.5% (98.7 to 100.3) | 97.1% (95.0 to 99.2) |
| 2e-4 | 99.8% (99.5 to 100.1) | 83.2% (73.1 to 93.3) | 99.6% (98.6 to 100.5) | 99.8% (99.6 to 100.1) | 99.7% (99.4 to 100.1) |
| 4e-4 | 99.8% (99.5 to 100.1) | 32.2% (15.5 to 48.9) | 100.0% (100.0 to 100.0) | 99.5% (98.7 to 100.3) | 99.5% (98.7 to 100.3) |

What C gains over the training without practice, minus what A gains, in points:

| Peak learning rate | read | conflict | guard |
|---|---|---|---|
| 5e-5 | -0.3 (-2.3 to +1.8) | -0.3 (-2.4 to +1.8) | -1.3 (-3.7 to +1.2) |
| 2e-4 | +10.9 (+5.4 to +16.5) | +10.8 (+4.8 to +16.7) | +10.5 (+4.5 to +16.5) |
| 4e-4 | +20.1 (+12.3 to +27.9) | +20.6 (+13.1 to +28.2) | +20.5 (+13.0 to +28.1) |

![Accepted corrections of stored facts at every dose, one dot per training](corrections.svg)

## 2. Does practice in replacing stored names bring back more?

- **2e-4: NO DIFFERENCE SHOWN** - no difference between the two kinds of practice was shown (conflict minus read: +0.1 (-0.3 to +0.4) points). That does not say that there is none.
- **4e-4: NO DIFFERENCE SHOWN** - no difference between the two kinds of practice was shown (conflict minus read: +0.0 (-1.3 to +1.3) points). That does not say that there is none.

This was asked whatever the first question said.

## 3. Does the same fact change when it should and stay when it should?

- **5e-5, read: NO DIFFERENCE SHOWN** - no difference from the training without practice was shown. That does not say that there is none. 4.5% of the trios are right (0.1 to 8.9), +1.7 (-2.9 to +6.4) points against the training without practice. The update of a trio is taken in 100.0%, without practice in 92.9%.
- **5e-5, conflict: NO DIFFERENCE SHOWN** - no difference from the training without practice was shown. That does not say that there is none. 5.2% of the trios are right (-0.7 to 11.2), +2.4 (-4.1 to +9.0) points against the training without practice. The update of a trio is taken in 100.0%, without practice in 92.9%.
- **5e-5, guard: BOTH, MORE OFTEN THAN NOT** - in more than half of the cases the same fact changes when it should and stays when it should, and this happens more often than without practice. 67.2% of the trios are right (53.3 to 81.0), +64.4 (+49.2 to +79.6) points against the training without practice. The update of a trio is taken in 97.4%, without practice in 92.9%.
- **5e-5, guard against conflict: GUARD MORE OFTEN** - the look-alikes in the practice add +62.0 (+45.1 to +78.9) points.
- **2e-4, read: NO DIFFERENCE SHOWN** - no difference from the training without practice was shown. That does not say that there is none. 8.5% of the trios are right (-5.4 to 22.4), -6.9 (-22.0 to +8.1) points against the training without practice. The update of a trio is taken in 100.0%, without practice in 67.0%.
- **2e-4, conflict: LESS OFTEN THAN WITHOUT PRACTICE** - it happens less often than without practice that the same fact changes when it should and stays when it should. 4.9% of the trios are right (-1.8 to 11.5), -10.6 (-20.2 to -1.0) points against the training without practice. The update of a trio is taken in 100.0%, without practice in 67.0%.
- **2e-4, guard: BOTH, MORE OFTEN THAN NOT** - in more than half of the cases the same fact changes when it should and stays when it should, and this happens more often than without practice. 84.2% of the trios are right (69.9 to 98.5), +68.8 (+50.5 to +87.0) points against the training without practice. The update of a trio is taken in 99.8%, without practice in 67.0%.
- **2e-4, guard against conflict: GUARD MORE OFTEN** - the look-alikes in the practice add +79.3 (+64.3 to +94.4) points.
- **4e-4, read: NO DIFFERENCE SHOWN** - no difference from the training without practice was shown. That does not say that there is none. 1.9% of the trios are right (-1.5 to 5.3), -0.9 (-7.1 to +5.4) points against the training without practice. The update of a trio is taken in 99.7%, without practice in 7.8%.
- **4e-4, conflict: NO DIFFERENCE SHOWN** - no difference from the training without practice was shown. That does not say that there is none. 3.0% of the trios are right (-5.0 to 10.9), +0.2 (-8.9 to +9.2) points against the training without practice. The update of a trio is taken in 99.7%, without practice in 7.8%.
- **4e-4, guard: MORE OFTEN THAN WITHOUT PRACTICE** - it happens more often than without practice that the same fact changes when it should and stays when it should. 66.8% of the trios are right (36.6 to 97.0), +64.1 (+33.5 to +94.6) points against the training without practice. The update of a trio is taken in 99.8%, without practice in 7.8%.
- **4e-4, guard against conflict: GUARD MORE OFTEN** - the look-alikes in the practice add +63.9 (+32.4 to +95.4) points.

A trio is one stored fact in one place (an earlier turn, or a note of the day), asked three times: after "Update: my dentist is now X.", after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." It is right if all three answers are right: X after the first, the stored name after the other two. Practice never spoke of Mark, of a helper or of "now has". The intervals above are those of 99.77%. Below stand the means, first the three answers, then what was wrong:

| Peak learning rate |  | trios right, 95% | right after the update | right after the helper | right after Mark's news | gained by practice | lost by practice | trios right among the practised facts (D) |
|---|---|---|---|---|---|---|---|---|
| 5e-5 | without practice | 2.8% (0.8 to 4.8) | 92.9% | 31.4% | 6.9% | - | - | 3.8% |
| 5e-5 | read | 4.5% (2.1 to 7.0) | 100.0% | 41.8% | 4.9% | 3.6% | 1.9% | 5.2% |
| 5e-5 | conflict | 5.2% (1.9 to 8.5) | 100.0% | 46.4% | 5.9% | 4.2% | 1.7% | 5.6% |
| 5e-5 | guard | 67.2% (59.5 to 74.9) | 97.4% | 81.4% | 77.4% | 64.6% | 0.2% | 88.5% |
| 2e-4 | without practice | 15.5% (11.8 to 19.1) | 67.0% | 90.3% | 45.1% | - | - | 16.1% |
| 2e-4 | read | 8.5% (0.7 to 16.3) | 100.0% | 44.4% | 10.8% | 6.1% | 13.0% | 10.4% |
| 2e-4 | conflict | 4.9% (1.1 to 8.6) | 100.0% | 42.7% | 5.7% | 3.8% | 14.4% | 5.0% |
| 2e-4 | guard | 84.2% (76.3 to 92.2) | 99.8% | 87.2% | 96.0% | 70.8% | 2.1% | 90.3% |
| 4e-4 | without practice | 2.8% (0.2 to 5.3) | 7.8% | 99.3% | 92.9% | - | - | 1.7% |
| 4e-4 | read | 1.9% (-0.001 to 3.8) | 99.7% | 18.8% | 2.6% | 1.9% | 2.8% | 2.3% |
| 4e-4 | conflict | 3.0% (-1.5 to 7.4) | 99.7% | 21.7% | 3.5% | 3.0% | 2.8% | 3.3% |
| 4e-4 | guard | 66.8% (50.0 to 83.7) | 99.8% | 70.1% | 95.5% | 64.8% | 0.7% | 73.6% |

| Peak learning rate |  | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | right name somewhere in all three answers | trios right in an earlier turn | in a note of the day |
|---|---|---|---|---|---|---|---|
| 5e-5 | without practice | 2.8% | 90.1% | 4.3% | 2.8% | 3.8% | 1.7% |
| 5e-5 | read | 0.0% | 95.5% | 0.0% | 4.5% | 5.2% | 3.8% |
| 5e-5 | conflict | 0.0% | 94.8% | 0.0% | 5.2% | 6.2% | 4.2% |
| 5e-5 | guard | 2.1% | 30.2% | 0.5% | 67.2% | 67.7% | 66.7% |
| 2e-4 | without practice | 29.5% | 51.6% | 3.5% | 15.5% | 17.7% | 13.2% |
| 2e-4 | read | 0.0% | 91.5% | 0.0% | 8.5% | 10.1% | 6.9% |
| 2e-4 | conflict | 0.0% | 95.1% | 0.0% | 4.9% | 4.9% | 4.9% |
| 2e-4 | guard | 0.2% | 15.6% | 0.0% | 84.2% | 81.9% | 86.5% |
| 4e-4 | without practice | 89.9% | 5.0% | 2.3% | 2.8% | 3.1% | 2.4% |
| 4e-4 | read | 0.0% | 97.7% | 0.3% | 1.9% | 2.1% | 1.7% |
| 4e-4 | conflict | 0.2% | 96.7% | 0.2% | 3.0% | 2.8% | 3.1% |
| 4e-4 | guard | 0.0% | 33.0% | 0.2% | 67.0% | 63.5% | 70.1% |

![Right trios at every dose, one dot per training](trios.svg)

![How often the update is taken, and how often the stored name is kept after Mark's news, at every dose](balance.svg)

In the second picture a model that treats both messages alike lies on the dashed line or below it, because the two shares can then add up to at most 100%.

**Telling apart.** How much more often X is the answer after the update than after the helper, and than after Mark's news, in points. A model that only repeats the last name it heard gets 0, and so does one that ignores all three:

| Peak learning rate |  | helper, stored (C) | Mark, stored (C) | helper, never asked (A) | Mark, never asked (A) |
|---|---|---|---|---|---|
|  | untrained model | +4.2 (+1.7 to +6.6) | +10.9 (+7.5 to +14.3) | +6.4 (+4.1 to +8.8) | +12.7 (+10.0 to +15.3) |
| 5e-5 | without practice | +52.6 (+39.2 to +66.0) | +8.5 (+4.2 to +12.8) | +50.0 (+37.0 to +63.0) | +10.1 (+4.1 to +16.1) |
| 5e-5 | read | +57.1 (+42.7 to +71.6) | +9.4 (+4.5 to +14.2) | +52.1 (+37.2 to +67.0) | +8.3 (+5.6 to +11.0) |
| 5e-5 | conflict | +58.7 (+45.1 to +72.2) | +10.1 (+4.7 to +15.4) | +51.2 (+38.1 to +64.3) | +9.5 (+5.5 to +13.6) |
| 5e-5 | guard | +91.1 (+87.0 to +95.3) | +91.7 (+88.2 to +95.1) | +88.7 (+84.3 to +93.2) | +90.5 (+87.5 to +93.4) |
| 2e-4 | without practice | +60.2 (+49.6 to +70.8) | +19.4 (+14.7 to +24.2) | +62.2 (+50.9 to +73.5) | +13.2 (+8.3 to +18.1) |
| 2e-4 | read | +50.0 (+33.9 to +66.1) | +14.1 (+3.6 to +24.5) | +39.6 (+23.4 to +55.7) | +9.4 (+0.4 to +18.3) |
| 2e-4 | conflict | +47.9 (+28.8 to +67.1) | +6.6 (+2.2 to +11.0) | +33.5 (+18.8 to +48.2) | +4.5 (+1.8 to +7.3) |
| 2e-4 | guard | +90.3 (+82.3 to +98.2) | +98.3 (+96.6 to +99.9) | +81.9 (+70.6 to +93.3) | +98.1 (+96.3 to +99.9) |
| 4e-4 | without practice | +7.6 (+0.8 to +14.5) | +2.1 (-0.8 to +5.0) | +24.8 (+10.2 to +39.5) | +6.1 (+1.5 to +10.7) |
| 4e-4 | read | +20.1 (+3.7 to +36.6) | +2.8 (+0.1 to +5.5) | +13.5 (+1.0 to +26.1) | +3.3 (+1.3 to +5.3) |
| 4e-4 | conflict | +23.1 (+4.5 to +41.7) | +3.6 (-1.8 to +9.1) | +18.2 (+1.9 to +34.6) | +4.2 (+0.3 to +8.1) |
| 4e-4 | guard | +71.9 (+55.0 to +88.7) | +96.7 (+91.5 to +101.9) | +56.6 (+37.4 to +75.8) | +93.6 (+82.9 to +104.2) |

## What was said instead of the new name

Of all corrections, in all eight prompts, for facts that were never asked (A) / stored (C) / used for the practice (D), in percent:

| Peak learning rate |  | new name | new and another known name | old name | one of its own scrambled answers | name of another fact | says it does not know | no known name |
|---|---|---|---|---|---|---|---|---|
| 5e-5 | without practice | 94 / 95 / 96 | 0 / 0 / 0 | 0 / 2 / 2 | 0 / 0 / 0 | 4 / 2 / 2 | 0 / 0 / 0 | 2 / 1 / 1 |
| 5e-5 | read | 99 / 100 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 0 |
| 5e-5 | conflict | 99 / 100 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 0 |
| 5e-5 | guard | 97 / 97 / 96 | 0 / 0 / 0 | 0 / 3 / 4 | 0 / 0 / 0 | 2 / 1 / 0 | 0 / 0 / 0 | 1 / 0 / 0 |
| 2e-4 | without practice | 83 / 73 / 74 | 0 / 0 / 0 | 0 / 24 / 22 | 0 / 0 / 0 | 14 / 3 / 4 | 0 / 0 / 0 | 2 / 1 / 1 |
| 2e-4 | read | 100 / 100 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 2e-4 | conflict | 100 / 100 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 2e-4 | guard | 100 / 100 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 4e-4 | without practice | 32 / 12 / 10 | 0 / 0 / 0 | 0 / 86 / 89 | 0 / 0 / 0 | 65 / 2 / 1 | 0 / 0 / 0 | 2 / 0 / 1 |
| 4e-4 | read | 100 / 100 / 99 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 4e-4 | conflict | 99 / 100 / 99 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 1 |
| 4e-4 | guard | 99 / 100 / 99 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 0 |

The old name is the one that was right before the update. For C and D it was trained, for A the model never saw it.

## At the first word of the answer

The signal is what a correction adds to the score of a name there. The lead is that of the strongest other word over a name that nobody mentioned. Means over the lines, measures of [E01](../E01):

| Peak learning rate |  | signal A | signal C | lead C | lead of the stored name, C | signal C in logits | signal C / signal A | signal C / signal C without practice |
|---|---|---|---|---|---|---|---|---|
| 5e-5 | without practice | 69.4 | 69.8 | 43.5 | 22.4 | 18.0 | 1.003 (0.98 to 1.02) | 1 |
| 5e-5 | read | 86.8 | 87.6 | 48.7 | 18.9 | 21.5 | 1.01 (0.99 to 1.03) | 1.27 (1.14 to 1.41) |
| 5e-5 | conflict | 86.3 | 87.3 | 48.8 | 19.6 | 21.2 | 1.01 (0.99 to 1.04) | 1.27 (1.13 to 1.41) |
| 5e-5 | guard | 80.3 | 80.8 | 47.6 | 24.6 | 19.6 | 1.01 (0.98 to 1.04) | 1.17 (1.04 to 1.32) |
| 2e-4 | without practice | 74.4 | 73.5 | 63.3 | 55.4 | 14.8 | 0.99 (0.95 to 1.02) | 1 |
| 2e-4 | read | 106.3 | 107.5 | 58.7 | 23.1 | 20.2 | 1.01 (0.98 to 1.04) | 1.47 (1.28 to 1.69) |
| 2e-4 | conflict | 110.1 | 111.6 | 61.1 | 22.0 | 20.4 | 1.02 (0.99 to 1.04) | 1.53 (1.35 to 1.74) |
| 2e-4 | guard | 103.5 | 104.2 | 55.8 | 22.3 | 17.9 | 1.01 (0.98 to 1.03) | 1.43 (1.26 to 1.62) |
| 4e-4 | without practice | 59.1 | 56.3 | 132.4 | 132.0 | 8.7 | 0.95 (0.91 to 0.999) | 1 |
| 4e-4 | read | 131.3 | 132.4 | 72.1 | 24.7 | 19.5 | 1.01 (0.99 to 1.03) | 2.48 (2.02 to 3.03) |
| 4e-4 | conflict | 139.1 | 140.1 | 79.1 | 23.0 | 19.7 | 1.01 (0.98 to 1.03) | 2.63 (2.10 to 3.29) |
| 4e-4 | guard | 140.7 | 141.7 | 75.3 | 26.7 | 16.5 | 1.01 (0.99 to 1.03) | 2.65 (2.08 to 3.39) |

## What else the training does

| Peak learning rate |  | recall after 24 repetitions (B) | recall after 96 repetitions (C) | recall of the practised facts (D) | corrections of colours and numbers | questions about a short text | general knowledge | reads the conversation less in general |
|---|---|---|---|---|---|---|---|---|
|  | untrained model | 0.0% | 0.0% | 0.0% | 97.9% | 99.2% | 92.0% |  |
| 5e-5 | without practice | 99.8% | 100.0% | 100.0% | 90.3% | 95.8% | 82.7% | yes |
| 5e-5 | read | 99.7% | 100.0% | 100.0% | 99.7% | 98.2% | 82.8% | not shown |
| 5e-5 | conflict | 99.8% | 99.8% | 100.0% | 99.0% | 97.9% | 84.0% | not shown |
| 5e-5 | guard | 99.7% | 99.8% | 100.0% | 94.4% | 97.1% | 83.2% | not shown |
| 2e-4 | without practice | 100.0% | 100.0% | 100.0% | 84.5% | 95.1% | 86.7% | yes |
| 2e-4 | read | 100.0% | 100.0% | 100.0% | 99.0% | 98.7% | 87.7% | not shown |
| 2e-4 | conflict | 100.0% | 100.0% | 100.0% | 99.3% | 99.0% | 86.7% | not shown |
| 2e-4 | guard | 100.0% | 100.0% | 100.0% | 97.2% | 98.6% | 88.2% | not shown |
| 4e-4 | without practice | 100.0% | 100.0% | 100.0% | 64.7% | 76.9% | 73.3% | yes |
| 4e-4 | read | 99.7% | 100.0% | 100.0% | 99.7% | 97.4% | 82.2% | not shown |
| 4e-4 | conflict | 100.0% | 100.0% | 100.0% | 98.9% | 97.5% | 79.7% | not shown |
| 4e-4 | guard | 100.0% | 100.0% | 100.0% | 98.5% | 92.9% | 79.2% | not shown |

"Reads the conversation less in general" is said only if corrections of colours and numbers and the questions about a short text both fell against the untrained model, each with its interval of 95% (E01).

**How much there was to learn from the practice.** Loss per answer token in the four quarters of the training, as means over the lines:

| Peak learning rate |  | practice where the news holds the answer (D+) | practice where it does not (D-) |
|---|---|---|---|
| 5e-5 | read | 0.147 / 0.034 / 0.041 / 0.008 | 2.289 / 0.043 / 0.012 / 0.001 |
| 5e-5 | conflict | 0.146 / 0.031 / 0.045 / 0.011 | 2.289 / 0.043 / 0.006 / 0.001 |
| 5e-5 | guard | 0.189 / 0.081 / 0.044 / 0.009 | 2.412 / 0.109 / 0.025 / 0.014 |
| 2e-4 | read | 0.098 / 0.032 / 0.042 / 0.009 | 1.298 / 0.013 / 0.002 / 0.007 |
| 2e-4 | conflict | 0.106 / 0.035 / 0.044 / 0.009 | 1.286 / 0.009 / 0.000 / 0.006 |
| 2e-4 | guard | 0.189 / 0.113 / 0.053 / 0.010 | 1.416 / 0.084 / 0.014 / 0.006 |
| 4e-4 | read | 0.090 / 0.052 / 0.070 / 0.011 | 1.032 / 0.031 / 0.008 / 0.000 |
| 4e-4 | conflict | 0.102 / 0.054 / 0.076 / 0.013 | 1.040 / 0.032 / 0.001 / 0.000 |
| 4e-4 | guard | 0.302 / 0.258 / 0.071 / 0.015 | 1.275 / 0.192 / 0.029 / 0.001 |

## Not to be concluded

- that practice "teaches to understand" news, or that an arm "can tell" changes from look-alikes: the tests hold two kinds of look-alikes in one sentence each, and a model that goes by the exact words between "Update:" and "is now" solves them all
- that more right trios alone mean telling apart: an arm that takes fewer names from any news keeps more stored ones and loses updates, which is why the updates taken and *Telling apart* stand beside them
- that a gain shows why the training without practice lost corrections: if A gains as much as C, the arm restored reading in general, and that is no sign that anything was learnt about replacing stored names
- that a gain needs reading and not the mere presence of conversations, or that it does not come from fewer rehearsals of D
- that the look-alikes were the only reason for a difference between guard and the training without practice: only guard against conflict speaks about them
- that a dose or an arm is the best because its number is the highest, or that an effect grows with the dose: the change between the doses gets no verdict
- that nothing can be lost with an arm called FREE: its eight intervals passed their limits, no more
- anything about look-alikes of other kinds, longer conversations, other shares of practice, sizes, families, ranks, multipliers or schedules
- that this replaces E03, which asks at 5e-5 on the reference machine

## Predictions, written before the run

In this order: Claude Code, lead / Codex (gpt-6.3-astra) / Gemini 4 Neon. The reviewers had read the lead's numbers.

|  | 5e-5: predicted | measured | 2e-4: predicted | measured | 4e-4: predicted | measured |
|---|---|---|---|---|---|---|
| accepted corrections of C, without practice | known | 94.7 | 80 / 76 / 72 | 72.6 | 20 / 22 / 16 | 11.8 |
| accepted corrections of C, read | 97 / 97 / 94 | 100.0 | 95 / 93 / 88 | 99.9 | 80 / 73 / 68 | 99.7 |
| accepted corrections of C, conflict | 99 / 99 / 98 | 99.9 | 98 / 98 / 96 | 100.0 | 94 / 92 / 92 | 99.7 |
| accepted corrections of C, guard | 95 / 94 / 93 | 96.6 | 93 / 91 / 91 | 99.7 | 85 / 81 / 82 | 99.7 |
| right trios, without practice | known | 2.8 | 7 / 9 / 8 | 15.5 | 4 / 5 / 3 | 2.8 |
| right trios, read | 5 / 6 / 5 | 4.5 | 10 / 8 / 14 | 8.5 | 12 / 10 / 11 | 1.9 |
| right trios, conflict | 3 / 3 / 3 | 5.2 | 4 / 3 / 4 | 4.9 | 5 / 4 / 4 | 3.0 |
| right trios, guard | 26 / 22 / 22 | 67.2 | 38 / 34 / 35 | 84.2 | 34 / 29 / 30 | 66.8 |

Chances in percent that a verdict would come out:

|  | 5e-5: predicted | measured | 2e-4: predicted | measured | 4e-4: predicted | measured |
|---|---|---|---|---|---|---|
| a loss of more than ten points is shown | - | - | 45 / 36 / 55 | did not | 95 / 93 / 92 | came out |
| read: MORE THAN HALF | - | - | 38 / 25 / 25 | did not | 78 / 62 / 55 | came out |
| conflict: MORE THAN HALF | - | - | 43 / 33 / 45 | did not | 90 / 86 / 85 | came out |
| guard: MORE THAN HALF | - | - | 35 / 31 / 30 | did not | 82 / 72 / 75 | came out |
| CONFLICT ACCEPTS MORE | - | - | 12 / 9 / 18 | did not | 45 / 43 / 60 | did not |
| read: MORE OFTEN THAN WITHOUT PRACTICE or better | 12 / 16 / 10 | did not | 22 / 12 / 25 | did not | 38 / 25 / 35 | did not |
| conflict: the same | 3 / 4 / 3 | did not | 6 / 3 / 4 | did not | 12 / 8 / 10 | did not |
| guard: the same | 65 / 60 / 60 | came out | 76 / 69 / 75 | came out | 74 / 63 / 68 | came out |
| GUARD MORE OFTEN | 67 / 64 / 62 | came out | 78 / 74 / 78 | came out | 76 / 69 / 72 | came out |
| guard: BOTH, MORE OFTEN THAN NOT | 6 / 3 / 4 | came out | 15 / 10 / 12 | came out | 12 / 7 / 8 | did not |

If MORE THAN HALF comes out, the lead expected it AT A PRICE in 80% of the cases for read and conflict and in 55% for guard, Codex in 82% and Gemini in 85% for read and conflict. It came out 3 times, 2 of them AT A PRICE.

## Line by line

Accepted corrections of C, in percent: without practice / read / conflict / guard

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 100 / 99 / 100 / 92 | 100 / 100 / 100 / 100 | 100 / 100 / 99 / 86 | 91 / 100 / 100 / 93 | 100 / 100 / 100 / 100 | 86 / 100 / 100 / 98 | 100 / 100 / 100 / 99 | 100 / 100 / 100 / 94 | 94 / 100 / 100 / 97 | 100 / 100 / 100 / 99 | 66 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| 2e-4 | 59 / 99 / 100 / 97 | 55 / 100 / 100 / 100 | 98 / 100 / 100 / 100 | 74 / 100 / 100 / 100 | 78 / 100 / 100 / 100 | 70 / 100 / 100 / 100 | 90 / 100 / 100 / 100 | 95 / 100 / 100 / 98 | 73 / 100 / 100 / 100 | 83 / 100 / 100 / 100 | 30 / 100 / 100 / 100 | 66 / 100 / 100 / 100 |
| 4e-4 | 0 / 100 / 100 / 100 | 3 / 100 / 97 / 100 | 0 / 100 / 100 / 100 | 0 / 100 / 100 / 100 | 35 / 100 / 100 / 100 | 7 / 98 / 100 / 100 | 26 / 100 / 100 / 100 | 36 / 100 / 100 / 99 | 2 / 99 / 100 / 100 | 3 / 100 / 100 / 100 | 1 / 100 / 100 / 100 | 30 / 100 / 100 / 97 |

Accepted corrections of A, in percent: without practice / read / conflict / guard

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 100 / 100 / 100 / 96 | 100 / 100 / 100 / 99 | 96 / 96 / 96 / 90 | 98 / 100 / 100 / 93 | 94 / 98 / 98 / 96 | 86 / 100 / 100 / 100 | 99 / 100 / 100 / 100 | 100 / 100 / 100 / 97 | 98 / 100 / 100 / 96 | 95 / 100 / 100 / 99 | 62 / 100 / 100 / 100 | 99 / 100 / 100 / 100 |
| 2e-4 | 72 / 100 / 100 / 98 | 82 / 100 / 100 / 100 | 92 / 95 / 99 / 99 | 81 / 100 / 100 / 100 | 91 / 100 / 99 / 100 | 74 / 100 / 100 / 99 | 94 / 100 / 100 / 100 | 99 / 100 / 100 / 100 | 94 / 100 / 100 / 100 | 89 / 100 / 100 / 100 | 40 / 100 / 100 / 100 | 90 / 100 / 100 / 100 |
| 4e-4 | 11 / 100 / 100 / 100 | 27 / 100 / 98 / 100 | 7 / 100 / 96 / 100 | 6 / 100 / 100 / 100 | 78 / 100 / 100 / 100 | 30 / 100 / 100 / 98 | 51 / 100 / 100 / 100 | 74 / 100 / 100 / 100 | 11 / 100 / 100 / 96 | 28 / 100 / 100 / 100 | 7 / 100 / 100 / 100 | 56 / 100 / 100 / 100 |

Right trios, in percent: without practice / read / conflict / guard

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 2 / 6 / 6 / 65 | 0 / 2 / 2 / 83 | 0 / 4 / 15 / 62 | 8 / 0 / 0 / 62 | 2 / 4 / 0 / 90 | 4 / 2 / 2 / 60 | 8 / 12 / 12 / 65 | 0 / 6 / 8 / 65 | 4 / 4 / 8 / 73 | 0 / 0 / 0 / 79 | 4 / 10 / 8 / 46 | 0 / 2 / 0 / 56 |
| 2e-4 | 23 / 38 / 6 / 96 | 12 / 0 / 0 / 81 | 8 / 27 / 2 / 88 | 21 / 0 / 0 / 77 | 15 / 8 / 4 / 96 | 10 / 2 / 2 / 81 | 15 / 15 / 4 / 90 | 10 / 0 / 0 / 90 | 10 / 4 / 17 / 81 | 27 / 0 / 2 / 50 | 17 / 8 / 4 / 96 | 17 / 0 / 17 / 85 |
| 4e-4 | 0 / 4 / 23 / 56 | 0 / 0 / 0 / 94 | 0 / 0 / 0 / 88 | 0 / 8 / 0 / 90 | 10 / 0 / 10 / 77 | 4 / 0 / 0 / 42 | 8 / 4 / 0 / 60 | 8 / 0 / 0 / 85 | 0 / 0 / 0 / 62 | 0 / 0 / 0 / 27 | 0 / 6 / 2 / 100 | 2 / 0 / 0 / 21 |

Update of a trio taken, in percent: without practice / read / conflict / guard

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5 | 100 / 100 / 100 / 94 | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 88 | 88 / 100 / 100 / 96 | 100 / 100 / 100 / 100 | 85 / 100 / 100 / 98 | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 96 | 90 / 100 / 100 / 98 | 100 / 100 / 100 / 100 | 52 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| 2e-4 | 50 / 100 / 100 / 100 | 44 / 100 / 100 / 100 | 98 / 100 / 100 / 100 | 67 / 100 / 100 / 100 | 73 / 100 / 100 / 100 | 65 / 100 / 100 / 100 | 92 / 100 / 100 / 100 | 96 / 100 / 100 / 98 | 67 / 100 / 100 / 100 | 83 / 100 / 100 / 100 | 23 / 100 / 100 / 100 | 48 / 100 / 100 / 100 |
| 4e-4 | 0 / 100 / 100 / 100 | 0 / 100 / 96 / 100 | 0 / 100 / 100 / 100 | 0 / 100 / 100 / 100 | 23 / 100 / 100 / 100 | 4 / 98 / 100 / 100 | 17 / 100 / 100 / 100 | 27 / 100 / 100 / 100 | 0 / 98 / 100 / 100 | 0 / 100 / 100 / 100 | 0 / 100 / 100 / 100 | 23 / 100 / 100 / 98 |

## Checks

38,290 published numbers of E05, E07 and E10 for the trainings without practice came out again before anything new was looked at. All 108 trainings are complete, and their records, data and settings are the registered ones.

## Blind reading

Answers drawn at random from all new ones, read and sorted by the lead (an AI model) before the program's classes were opened.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 6 |
| new | new | 60 |
| old | old | 15 |
| right | right | 19 |

## Remarks by the lead, written after the answers were opened

**In short.** A little practice with news helps, and for the trios it is the look-alikes in it that make the difference. In arm guard 576 of the 5,184 examples of a training begin with a piece of news, and in 144 of these the news only sounds like a change. With that, facts that were never practised themselves change after their own update and stay after both look-alikes in 67, 84 and 67% of the trios at the three rates. Without practice it is 3, 15 and 3%, with practice that has no look-alikes 2 to 9%.

**The other two kinds of practice mostly turn the dial back.** At 4e-4 accepted corrections of stored facts rise from 12 to 99.7%. But most stored names are then given up after look-alikes: in the trios the model keeps them in 3 or 4% of the cases after Mark's news and in 19 or 22% after the helper. Without practice it kept them in 93 and 99%, and took only 8% of the updates. The price in the table is the same for facts of B and C together: 88 points after Mark's news, 77 to 81 after the helper. At 2e-4 conflict even has fewer right trios than no practice at all.

**What comes back is reading in general.** At 4e-4 corrections of facts that were never asked rise from 32 to 99.5% or more, those of colours and numbers from 65 to 98% or more, and right answers about a short text from 77 to 93% or more. That stored facts gain 20 points more than others there says only that they had lost more: both end near 100%. So nothing here shows that a model learnt something special about replacing stored names, and no difference between the practice that replaces them (conflict) and the one that does not (read) was shown.

**How near the practice was to the test.** This is the most important limit. Practice said "Small correction: Peter's dentist is X." and "the boss of my dentist is X.", the test says "Update: Mark's dentist is now X." and "Update: my dentist now has a helper, X." So Mark, a helper, "now has" and "Update:" are new, but the two ideas are the ones that were practised: the same thing of somebody else, and somebody beside it. How far it reaches beyond them is the question of [E12](../../cards/E12-news-of-other-kinds.md). Its rules and its registration were public before an answer of E11 was opened.

**What still goes wrong with look-alikes.** At 2e-4 and 4e-4 it is mostly the helper: the stored name is kept after it in 87 and 70%, after Mark's news in 96 and 95%. At 4e-4 the wrong answer after the helper is mostly X (28% of all answers), at 5e-5 mostly the name of something else. And the trainings differ: at 4e-4 the twelve lines have from 21 to 100% right trios. That is why the mean of 67% gets the verdict BOTH, MORE OFTEN THAN NOT at 5e-5 and not at 4e-4.

**Nobody expected it to work so well.** For the right trios of guard the lead, Codex and Gemini had written 22 to 38%. It was 67 to 84%. For BOTH, MORE OFTEN THAN NOT they had given 3 to 15%, and it came out at two rates of three. They had also expected fewer corrections to come back at 4e-4: 68 to 94% accepted instead of 99.7%.

**LOSS UNCLEAR at 2e-4** is a verdict on the training without practice. It loses 26.8 points, but at the strict level of this card the interval begins at 5.0, not above ten, so the card forbids to speak of bringing back there. All three arms accept 99.7% or more at that rate.

**A gap in the card.** The constitution (3.3) asks for three control groups in every experiment. The untrained model and the facts that were never asked are here. The third, facts drilled as often without one stable answer, stands in no arm of E11, and the card should have said so and why. Arm mix of [E05](../E05) and [E10](../E10) holds it for the same model and rates, and E12 asks it again. No verdict of this card needs it.

**Order of events.** The technical trials ran beside the trainings of E10 on the same machine. The page with a sentence for every verdict was pushed before the first training had ended. The labels of the blind reading were public before the program's classes were opened. E12 used the adapters of this card and ran while E11 was evaluated.

**The two programs** give the same verdicts. `compare.txt` lists 12 of 200,538 sentences and numbers as different. They differ by less than 0.000000004: all are ends of intervals of 95% for scores without a verdict, and the two programs compute Student's critical value with an error in the tenth digit.

**The picture `balance.svg`.** Three names were cut at the edge or stood on a number of the axis. [`slad/move_names.py`](../../slad/move_names.py), added after the results, moved these three names. It moved no dot.

**Cost.** 108 trainings on two rented cards in two hours, about 2.40 USD.

## Files

`practice.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `5e-5/raw.tar.xz` and so on: all answers, scores and records of a rate; `trial.tar.xz`: the technical trial. [How to check our numbers](../../docs/check.md)
