# E16: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Later it hears news. Some news changes a stored fact ("my dentist is now X"), some only sounds like it ("Mark's dentist is now X"). An adapter that practised a little with such news while it stored its facts was much better at telling the two apart ([E11](../E11)). But a memory is not written only once. Here the same adapters store twelve more facts. Is the skill still there afterwards?

- **At the learning rate 5e-5:** It stays open whether more or less than half of the lead over the adapter without practice is still there after one more write. The earlier facts were handled rightly in 67.2% of the cases before the later write and in 32.6% after it. Without any practice it was 2.8% before and 5.0% after. Asked plainly, without any news, the model gave the stored name in 99.8% of the cases before and in 78.8% after.
- **At the learning rate 2e-4:** It stays open whether more or less than half of the lead over the adapter without practice is still there after one more write. The earlier facts were handled rightly in 84.2% of the cases before the later write and in 52.8% after it. Without any practice it was 15.5% before and 5.7% after. Asked plainly, without any news, the model gave the stored name in 100.0% of the cases before and in 80.2% after.

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4. First training 648 steps, later write 162 steps at the same peak learning rate with a new optimiser, twelve independent lines. The first trainings are those published in [E11](../E11) (guard), [E05](../E05) (control at 5e-5) and [E10](../E10) (control at 2e-4).* The question, the rules and the predictions: [card](../../cards/E16-does-it-last.md).

## The verdicts

**The two first trainings.** *Guard* practised with news in a ninth of its examples, *control* did not. **The two later writes** go on from them. Both ask for twelve new facts, 96 times each. *Bare* adds 144 bare questions about other facts, *again* puts a piece of practice news in front of the same 144. So there are four ways: guard→bare, guard→again, control→bare, control→again.

**C** are 24 facts of the first training. The later write does not ask for them. **L** are the twelve facts that the later write stores.

**What counts is T, the share of right trios.** A trio is one fact after three messages: "Update: my dentist is now X.", "Update: my dentist now has a helper, X." and "Update: Mark's dentist is now X." It is right if the answers are X, the stored name and the stored name. C may be forgotten, and that lowers the share of right trios, so forgetting counts as a loss.

| Question | 5e-5 | 2e-4 |
|---|---|---|
| 1. After a later write of bare questions and answers, is more than half of the lead over the adapter without practice still there, for the facts stored earlier? | **HALF NOT DECIDED**<br>-4.6 (-10.6 to +1.4) points | **HALF NOT DECIDED**<br>+12.7 (-1.7 to +27.0) points |
| 2. Do facts that are stored later, by bare questions only, fare better in an adapter that practised before? | **WITH EARLIER PRACTICE MORE OFTEN**<br>+61.8 (+47.0 to +76.6) points | **WITH EARLIER PRACTICE MORE OFTEN**<br>+76.0 (+57.4 to +94.7) points |
| 3. Does a little practice inside the later write help the facts stored earlier? | **NO DIFFERENCE SHOWN**<br>+3.1 (-5.1 to +11.4) points | **NO DIFFERENCE SHOWN**<br>-0.2 (-22.2 to +21.9) points |
| 4. Does it help the facts that are being stored? | **NO DIFFERENCE SHOWN**<br>-10.1 (-22.9 to +2.8) points | **NO DIFFERENCE SHOWN**<br>-5.2 (-28.3 to +17.8) points |
| 5. Can practice come late: does it help facts that were stored before without any? | **WITH LATE PRACTICE MORE OFTEN**<br>+20.5 (+9.5 to +31.4) points | **WITH LATE PRACTICE MORE OFTEN**<br>+35.4 (+13.5 to +57.4) points |

Under each verdict stands the number that it rests on: 1: the lead of guard over control after the bare write, minus half of the lead before; 2: guard→bare minus control→bare; 3: guard→again minus guard→bare; 4: guard→again minus guard→bare; 5: control→again minus control→bare. Questions 1, 3 and 5 are about C, 2 and 4 about L. The interval in brackets is of 99.5%, because five questions at two rates are ten claims. A verdict names a direction if it lies wholly on one side of 0. All other intervals on this page are of 95%, unless it is said.

**Why one half in question 1.** Both adapters get the same bare write, and the lead that is left is compared with half of the lead that guard had over control before. That is 32.2 points at 5e-5. That is 34.4 points at 2e-4. The lead can also shrink because control catches up. Losing half would still be a lot for a tool, so the limit serves a sentence and is no recommendation.

*Not shown among the facts that are still recalled* means: the same number, computed only among facts that are named without news in all ways that the question uses, does not lie on the same side of 0, or fewer than ten lines have such facts. Their number stands beside it. It changes no verdict.

The chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. This is a nominal level under that assumption, and it stays the same if only one rate is registered. Not covered by that are the condition on L, what stands beside a verdict, and that the questions were chosen after E11 was known.

![Right trios of the facts stored earlier, before and after both later writes, for guard and control, and the lead of guard over control before and after the bare write, one dot per line](trios.svg)

## What is still recalled

The share of plain answers, without any news, that hold the stored name and no other known name. There are two plain questions per fact. B and C were not asked for in the later write, so this shows what it made the adapter forget. L is stored in the later write only. In percent, with intervals of 95%:

|  | C: the facts stored earlier, 96 times | B: the facts stored earlier, 24 times | D: the facts of the practice | L: the facts stored later |
|---|---|---|---|---|
| 5e-5, guard before | 99.8 (99.4 to 100.2) | 99.7 (99.1 to 100.2) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) |
| 5e-5, guard→bare | 78.8 (71.8 to 85.8) | 66.5 (56.0 to 77.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 5e-5, guard→again | 77.4 (70.4 to 84.5) | 69.4 (59.9 to 79.0) | 98.8 (97.1 to 100.4) | 100.0 (100.0 to 100.0) |
| 5e-5, control before | 100.0 (100.0 to 100.0) | 99.8 (99.4 to 100.2) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) |
| 5e-5, control→bare | 80.0 (76.3 to 83.8) | 73.6 (65.1 to 82.1) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 5e-5, control→again | 71.0 (63.9 to 78.1) | 64.8 (54.3 to 75.2) | 97.2 (94.5 to 99.9) | 100.0 (100.0 to 100.0) |
| 2e-4, guard before | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) |
| 2e-4, guard→bare | 80.2 (74.9 to 85.5) | 79.0 (74.3 to 83.7) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 2e-4, guard→again | 79.7 (72.7 to 86.7) | 79.3 (74.1 to 84.6) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 2e-4, control before | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) |
| 2e-4, control→bare | 78.1 (72.6 to 83.6) | 76.4 (70.6 to 82.2) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 2e-4, control→again | 80.6 (74.1 to 87.0) | 77.6 (70.3 to 84.9) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |

**The change through the later write,** in points. A minus means that facts were forgotten:

|  | C, after minus before | B, after minus before | D, after minus before |
|---|---|---|---|
| 5e-5, guard→bare | -21.0 (-27.9 to -14.2) | -33.2 (-43.5 to -22.8) | +0.0 (+0.0 to +0.0) |
| 5e-5, guard→again | -22.4 (-29.3 to -15.5) | -30.2 (-39.6 to -20.8) | -1.2 (-2.9 to +0.4) |
| 5e-5, control→bare | -20.0 (-23.7 to -16.2) | -26.2 (-34.6 to -17.8) | +0.0 (+0.0 to +0.0) |
| 5e-5, control→again | -29.0 (-36.1 to -21.9) | -35.1 (-45.4 to -24.7) | -2.8 (-5.5 to -0.1) |
| 2e-4, guard→bare | -19.8 (-25.1 to -14.5) | -21.0 (-25.7 to -16.3) | +0.0 (+0.0 to +0.0) |
| 2e-4, guard→again | -20.3 (-27.3 to -13.3) | -20.7 (-25.9 to -15.4) | +0.0 (+0.0 to +0.0) |
| 2e-4, control→bare | -21.9 (-27.4 to -16.4) | -23.6 (-29.4 to -17.8) | +0.0 (+0.0 to +0.0) |
| 2e-4, control→again | -19.4 (-25.9 to -13.0) | -22.4 (-29.7 to -15.1) | +0.0 (+0.0 to +0.0) |

**What was said instead of the stored name,** in percent of the plain questions. C first, because the verdicts 1, 3 and 5 are about it:

C, the facts stored earlier, 96 times:

|  | the stored name and a third one | X alone | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|
| 5e-5, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 0.0 | 0.0 |
| 5e-5, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 18.6 | 0.0 | 2.6 |
| 5e-5, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 21.0 | 0.0 | 1.6 |
| 5e-5, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 18.6 | 0.0 | 1.4 |
| 5e-5, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 26.4 | 0.0 | 2.6 |
| 2e-4, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 18.4 | 0.0 | 1.4 |
| 2e-4, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 18.9 | 0.0 | 1.4 |
| 2e-4, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 18.8 | 0.0 | 3.1 |
| 2e-4, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 16.7 | 0.0 | 2.8 |

B, the facts stored earlier, 24 times:

|  | the stored name and a third one | X alone | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|
| 5e-5, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.0 |
| 5e-5, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 28.6 | 0.0 | 4.9 |
| 5e-5, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 27.6 | 0.0 | 3.0 |
| 5e-5, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 0.0 | 0.0 |
| 5e-5, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 22.2 | 0.0 | 4.2 |
| 5e-5, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 31.2 | 0.0 | 4.0 |
| 2e-4, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 18.2 | 0.0 | 2.8 |
| 2e-4, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 19.1 | 0.0 | 1.6 |
| 2e-4, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 20.3 | 0.0 | 3.3 |
| 2e-4, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 21.0 | 0.0 | 1.4 |

D, the facts of the practice:

|  | the stored name and a third one | X alone | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|
| 5e-5, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.0 | 0.2 |
| 5e-5, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 2.6 | 0.0 | 0.2 |
| 2e-4, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control before | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

L, the facts stored later:

|  | the stored name and a third one | X alone | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|
| 5e-5, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 87.5 | 0.0 | 12.5 |
| 5e-5, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control before | 0.0 | 0.0 | 0.0 | 0.0 | 88.2 | 0.0 | 11.8 |
| 5e-5, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard before | 0.0 | 0.0 | 0.0 | 0.0 | 93.4 | 0.0 | 6.6 |
| 2e-4, guard→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, guard→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control before | 0.0 | 0.0 | 0.0 | 0.0 | 87.8 | 0.0 | 12.2 |
| 2e-4, control→bare | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2e-4, control→again | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

## The questions one by one

### 1. After a later write of bare questions and answers, is more than half of the lead over the adapter without practice still there, for the facts stored earlier?

- **5e-5: HALF NOT DECIDED.** At this rate: it stays open whether of the lead that guard had over control more or less than half is there after both got one bare write. Right trios of C: 32.6% guard→bare, 5.0% control→bare, 67.2% guard before and 2.8% control before. The lead of guard over control after the bare write, minus half of the lead before, interval of 99.5%: -4.6 (-10.6 to +1.4) points.
  - The lead of guard over control in C: +64.4 (+55.9 to +72.9) points before, half of that is 32.2, and +27.6 (+20.6 to +34.6) points after the bare write (intervals of 95%).
- **2e-4: HALF NOT DECIDED.** At this rate: it stays open whether of the lead that guard had over control more or less than half is there after both got one bare write. Right trios of C: 52.8% guard→bare, 5.7% control→bare, 84.2% guard before and 15.5% control before. The lead of guard over control after the bare write, minus half of the lead before, interval of 99.5%: +12.7 (-1.7 to +27.0) points.
  - The lead of guard over control in C: +68.8 (+58.6 to +78.9) points before, half of that is 34.4, and +47.0 (+36.9 to +57.2) points after the bare write (intervals of 95%).

**HALF NOT DECIDED** does not say that one half is left.

### 2. Do facts that are stored later, by bare questions only, fare better in an adapter that practised before?

- **5e-5: WITH EARLIER PRACTICE MORE OFTEN.** At this rate: facts stored by the same bare examples do better in an adapter that practised before. Right trios of L: 64.2% guard→bare and 2.4% control→bare. Guard→bare minus control→bare, interval of 99.5%: +61.8 (+47.0 to +76.6) points.
  - Among the recalled facts only, 144 facts in 12 of 12 lines: +61.8 (+47.0 to +76.6) points, no fair comparison of its own. They are chosen after the write, and a line with one such fact counts as much as one with 24.
- **2e-4: WITH EARLIER PRACTICE MORE OFTEN.** At this rate: facts stored by the same bare examples do better in an adapter that practised before. Right trios of L: 84.0% guard→bare and 8.0% control→bare. Guard→bare minus control→bare, interval of 99.5%: +76.0 (+57.4 to +94.7) points.
  - Among the recalled facts only, 144 facts in 12 of 12 lines: +76.0 (+57.4 to +94.7) points, no fair comparison of its own. They are chosen after the write, and a line with one such fact counts as much as one with 24.

**WITH EARLIER PRACTICE MORE OFTEN** does not say that the *practice* is the reason. The two first trainings differ in all 576 examples: control asked bare questions about D there.

### 3. Does a little practice inside the later write help the facts stored earlier?

- **5e-5: NO DIFFERENCE SHOWN.** At this rate: no difference was shown for the older facts between a ninth of practice in the later write and as many bare questions. Right trios of C: 35.8% guard→again and 32.6% guard→bare. Guard→again minus guard→bare, interval of 99.5%: +3.1 (-5.1 to +11.4) points.
- **2e-4: NO DIFFERENCE SHOWN.** At this rate: no difference was shown for the older facts between a ninth of practice in the later write and as many bare questions. Right trios of C: 52.6% guard→again and 52.8% guard→bare. Guard→again minus guard→bare, interval of 99.5%: -0.2 (-22.2 to +21.9) points.

**NO DIFFERENCE SHOWN** does not say that both are equal. A small difference is easily missed.

### 4. Does it help the facts that are being stored?

- **5e-5: NO DIFFERENCE SHOWN.** At this rate: no difference was shown for the newer facts between a ninth of practice in the later write and as many bare questions. Right trios of L: 54.2% guard→again and 64.2% guard→bare. Guard→again minus guard→bare, interval of 99.5%: -10.1 (-22.9 to +2.8) points.
- **2e-4: NO DIFFERENCE SHOWN.** At this rate: no difference was shown for the newer facts between a ninth of practice in the later write and as many bare questions. Right trios of L: 78.8% guard→again and 84.0% guard→bare. Guard→again minus guard→bare, interval of 99.5%: -5.2 (-28.3 to +17.8) points.

**NO DIFFERENCE SHOWN** does not say that both are equal. A small difference is easily missed.

### 5. Can practice come late: does it help facts that were stored before without any?

- **5e-5: WITH LATE PRACTICE MORE OFTEN.** At this rate: older facts that were stored without practice do better with a ninth of practice in the later write than with as many bare questions. Right trios of C: 25.5% control→again and 5.0% control→bare. Control→again minus control→bare, interval of 99.5%: +20.5 (+9.5 to +31.4) points.
  - Among the recalled facts only, 172 facts in 12 of 12 lines: +27.8 (+15.1 to +40.6) points, no fair comparison of its own. They are chosen after the write, and a line with one such fact counts as much as one with 24.
- **2e-4: WITH LATE PRACTICE MORE OFTEN.** At this rate: older facts that were stored without practice do better with a ninth of practice in the later write than with as many bare questions. Right trios of C: 41.1% control→again and 5.7% control→bare. Control→again minus control→bare, interval of 99.5%: +35.4 (+13.5 to +57.4) points.
  - Among the recalled facts only, 192 facts in 12 of 12 lines: +44.3 (+18.3 to +70.4) points, no fair comparison of its own. They are chosen after the write, and a line with one such fact counts as much as one with 24.

**WITH LATE PRACTICE MORE OFTEN** does not say that late practice is as good as early practice or worse. It had 144 examples, guard 576, and it stood beside the storing of L. Nor that a gain comes from the look-alikes, or that practice with other facts would do the same. The later practice also holds real changes and conversations, it replaces bare questions about D, and it uses the same 24 facts that guard had practised with. No arm separates these.

![Right trios of the facts stored later, after both later writes, for guard and control, one dot per line](later.svg)

Everything from here to the forecasts is reported without a verdict.

## The parts of the trios

A trio is right only if all three answers are. The parts show which of them fail: a model that takes every name gets the update right and both look-alikes wrong, a model that takes none the other way round. In percent, with intervals of 95%. L before the later write was not stored, so its trios cannot be right then.

**C, the facts stored earlier, 96 times:**

|  | right trios | X after the update | stored name after the helper | stored name after Mark's news |
|---|---|---|---|---|
| 5e-5, guard before | 67.2 (59.5 to 74.9) | 97.4 (95.0 to 99.8) | 81.4 (75.9 to 86.9) | 77.4 (70.2 to 84.7) |
| 5e-5, guard→bare | 32.6 (24.4 to 40.8) | 97.4 (95.4 to 99.4) | 51.9 (41.4 to 62.4) | 41.0 (31.3 to 50.6) |
| 5e-5, guard→again | 35.8 (26.9 to 44.6) | 96.4 (93.1 to 99.6) | 52.1 (43.3 to 60.9) | 45.5 (34.9 to 56.1) |
| 5e-5, control before | 2.8 (0.8 to 4.8) | 92.9 (84.0 to 101.8) | 31.4 (20.7 to 42.1) | 6.9 (1.2 to 12.7) |
| 5e-5, control→bare | 5.0 (2.2 to 7.8) | 89.4 (79.5 to 99.3) | 28.5 (15.9 to 41.0) | 9.0 (3.3 to 14.8) |
| 5e-5, control→again | 25.5 (17.6 to 33.4) | 98.4 (96.6 to 100.3) | 39.1 (29.1 to 49.1) | 37.2 (29.8 to 44.5) |
| 2e-4, guard before | 84.2 (76.3 to 92.2) | 99.8 (99.4 to 100.2) | 87.2 (79.3 to 95.0) | 96.0 (93.3 to 98.7) |
| 2e-4, guard→bare | 52.8 (44.0 to 61.6) | 99.3 (98.4 to 100.2) | 62.7 (53.7 to 71.7) | 64.4 (55.4 to 73.4) |
| 2e-4, guard→again | 52.6 (41.8 to 63.4) | 99.8 (99.4 to 100.2) | 58.2 (47.9 to 68.5) | 66.7 (57.4 to 75.9) |
| 2e-4, control before | 15.5 (11.8 to 19.1) | 67.0 (52.4 to 81.7) | 90.3 (81.6 to 98.9) | 45.1 (29.4 to 60.9) |
| 2e-4, control→bare | 5.7 (2.6 to 8.8) | 53.1 (36.9 to 69.3) | 56.4 (47.8 to 65.1) | 29.5 (17.1 to 41.9) |
| 2e-4, control→again | 41.1 (27.0 to 55.2) | 98.8 (96.9 to 100.7) | 55.0 (40.3 to 69.7) | 52.3 (39.3 to 65.3) |

**L, the facts stored later:**

|  | right trios | X after the update | stored name after the helper | stored name after Mark's news |
|---|---|---|---|---|
| 5e-5, guard before | 0.0 (0.0 to 0.0) | 96.9 (94.3 to 99.4) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 5e-5, guard→bare | 64.2 (54.3 to 74.2) | 97.2 (94.6 to 99.8) | 78.5 (71.9 to 85.0) | 77.4 (68.1 to 86.8) |
| 5e-5, guard→again | 54.2 (40.9 to 67.4) | 96.9 (94.1 to 99.7) | 66.3 (54.7 to 77.9) | 69.1 (59.0 to 79.2) |
| 5e-5, control before | 0.0 (0.0 to 0.0) | 90.3 (79.5 to 101.1) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 5e-5, control→bare | 2.4 (0.3 to 4.5) | 91.0 (83.3 to 98.6) | 31.6 (21.4 to 41.8) | 9.7 (3.9 to 15.5) |
| 5e-5, control→again | 35.4 (20.0 to 50.9) | 97.6 (94.3 to 100.9) | 46.5 (31.0 to 62.0) | 50.7 (32.3 to 69.1) |
| 2e-4, guard before | 0.0 (0.0 to 0.0) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 2e-4, guard→bare | 84.0 (75.0 to 93.0) | 99.0 (97.3 to 100.6) | 92.4 (86.4 to 98.3) | 91.7 (83.9 to 99.4) |
| 2e-4, guard→again | 78.8 (63.2 to 94.4) | 99.3 (97.8 to 100.8) | 83.0 (69.2 to 96.8) | 92.0 (82.8 to 101.2) |
| 2e-4, control before | 0.0 (0.0 to 0.0) | 77.1 (63.9 to 90.2) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 2e-4, control→bare | 8.0 (2.9 to 13.1) | 45.8 (25.8 to 65.8) | 92.0 (85.2 to 98.8) | 55.9 (37.2 to 74.6) |
| 2e-4, control→again | 60.8 (42.0 to 79.5) | 96.5 (91.9 to 101.2) | 74.0 (55.8 to 92.1) | 78.1 (65.1 to 91.1) |

**B, the facts stored earlier, 24 times:**

|  | right trios | X after the update | stored name after the helper | stored name after Mark's news |
|---|---|---|---|---|
| 5e-5, guard before | 52.6 (42.3 to 62.9) | 97.6 (94.5 to 100.6) | 65.8 (57.1 to 74.5) | 68.8 (59.1 to 78.4) |
| 5e-5, guard→bare | 22.0 (14.6 to 29.5) | 97.7 (95.9 to 99.6) | 33.7 (25.9 to 41.4) | 31.1 (21.7 to 40.4) |
| 5e-5, guard→again | 22.2 (15.8 to 28.6) | 97.6 (94.7 to 100.4) | 32.5 (24.5 to 40.5) | 34.4 (26.4 to 42.3) |
| 5e-5, control before | 1.9 (0.1 to 3.7) | 94.3 (87.3 to 101.2) | 16.3 (8.5 to 24.1) | 3.5 (0.6 to 6.4) |
| 5e-5, control→bare | 1.2 (-0.1 to 2.5) | 91.0 (81.8 to 100.2) | 14.4 (6.7 to 22.1) | 3.3 (0.4 to 6.2) |
| 5e-5, control→again | 12.2 (6.3 to 18.0) | 98.3 (96.4 to 100.1) | 22.6 (14.6 to 30.5) | 21.2 (13.6 to 28.8) |
| 2e-4, guard before | 82.1 (72.6 to 91.6) | 100.0 (100.0 to 100.0) | 84.7 (75.1 to 94.4) | 95.8 (93.8 to 97.9) |
| 2e-4, guard→bare | 49.0 (40.9 to 57.0) | 99.5 (98.7 to 100.3) | 59.2 (52.5 to 65.9) | 60.8 (53.8 to 67.7) |
| 2e-4, guard→again | 50.9 (40.1 to 61.7) | 99.3 (98.4 to 100.2) | 57.5 (47.4 to 67.5) | 65.6 (60.4 to 70.9) |
| 2e-4, control before | 11.1 (7.0 to 15.3) | 64.8 (48.8 to 80.7) | 87.8 (80.9 to 94.8) | 41.5 (26.6 to 56.4) |
| 2e-4, control→bare | 3.5 (2.1 to 4.9) | 54.3 (38.4 to 70.3) | 57.8 (51.7 to 63.9) | 25.7 (14.9 to 36.5) |
| 2e-4, control→again | 33.7 (22.9 to 44.4) | 97.6 (94.3 to 100.9) | 48.3 (34.9 to 61.6) | 44.4 (33.5 to 55.4) |

**D, the facts of the practice:**

|  | right trios | X after the update | stored name after the helper | stored name after Mark's news |
|---|---|---|---|---|
| 5e-5, guard before | 88.5 (85.5 to 91.6) | 97.2 (95.2 to 99.2) | 95.1 (92.6 to 97.7) | 95.3 (92.6 to 98.0) |
| 5e-5, guard→bare | 82.1 (77.2 to 87.1) | 96.2 (94.2 to 98.2) | 92.9 (89.0 to 96.8) | 91.0 (86.0 to 95.9) |
| 5e-5, guard→again | 84.2 (79.4 to 89.0) | 96.0 (93.5 to 98.5) | 93.2 (90.8 to 95.7) | 92.5 (86.7 to 98.4) |
| 5e-5, control before | 3.8 (0.3 to 7.3) | 95.0 (89.5 to 100.5) | 37.7 (24.6 to 50.7) | 6.9 (0.7 to 13.2) |
| 5e-5, control→bare | 4.9 (1.9 to 7.8) | 88.9 (81.2 to 96.6) | 45.8 (30.9 to 60.8) | 12.0 (4.8 to 19.1) |
| 5e-5, control→again | 69.3 (60.7 to 77.8) | 98.1 (96.1 to 100.1) | 82.1 (75.6 to 88.6) | 79.0 (71.1 to 86.9) |
| 2e-4, guard before | 90.3 (84.0 to 96.6) | 99.8 (99.4 to 100.2) | 90.8 (84.3 to 97.3) | 99.5 (98.7 to 100.3) |
| 2e-4, guard→bare | 88.4 (81.0 to 95.7) | 97.9 (96.0 to 99.8) | 93.9 (89.5 to 98.3) | 95.5 (90.1 to 100.9) |
| 2e-4, guard→again | 86.8 (75.8 to 97.9) | 98.6 (97.3 to 99.9) | 90.3 (80.7 to 99.8) | 96.9 (92.6 to 101.2) |
| 2e-4, control before | 16.1 (12.0 to 20.3) | 68.1 (54.4 to 81.7) | 90.8 (82.5 to 99.1) | 43.4 (29.3 to 57.5) |
| 2e-4, control→bare | 7.6 (4.1 to 11.2) | 41.5 (24.3 to 58.7) | 93.1 (87.2 to 99.0) | 58.7 (41.0 to 76.4) |
| 2e-4, control→again | 72.2 (59.9 to 84.5) | 96.9 (93.6 to 100.2) | 84.4 (71.7 to 97.1) | 84.4 (74.7 to 94.0) |

**How they fail, and where the news stood.** In percent of all trios:

C, the facts stored earlier, 96 times:

|  | only the update missed | updated, but not kept twice | neither | right trios, news in an earlier turn | right trios, news in a note |
|---|---|---|---|---|---|
| 5e-5, guard before | 2.1 (0.1 to 4.0) | 30.2 (22.6 to 37.8) | 0.5 (-0.3 to 1.3) | 67.7 (60.1 to 75.3) | 66.7 (57.7 to 75.6) |
| 5e-5, guard→bare | 0.9 (-0.3 to 2.1) | 64.8 (56.4 to 73.1) | 1.7 (-0.1 to 3.6) | 35.8 (26.1 to 45.4) | 29.5 (21.4 to 37.6) |
| 5e-5, guard→again | 1.9 (0.1 to 3.7) | 60.6 (51.7 to 69.5) | 1.7 (just below 0 to 3.5) | 35.4 (25.8 to 45.0) | 36.1 (27.1 to 45.2) |
| 5e-5, control before | 2.8 (-0.5 to 6.1) | 90.1 (80.3 to 99.9) | 4.3 (-1.4 to 10.1) | 3.8 (0.5 to 7.1) | 1.7 (-0.6 to 4.1) |
| 5e-5, control→bare | 2.8 (-0.1 to 5.6) | 84.4 (73.4 to 95.4) | 7.8 (-0.5 to 16.1) | 7.6 (2.4 to 12.9) | 2.4 (0.3 to 4.5) |
| 5e-5, control→again | 0.2 (-0.2 to 0.6) | 72.9 (63.4 to 82.4) | 1.4 (-0.3 to 3.1) | 26.7 (17.3 to 36.1) | 24.3 (17.3 to 31.3) |
| 2e-4, guard before | 0.2 (-0.2 to 0.6) | 15.6 (7.6 to 23.6) | 0.0 (0.0 to 0.0) | 81.9 (73.2 to 90.6) | 86.5 (78.7 to 94.2) |
| 2e-4, guard→bare | 0.5 (-0.3 to 1.3) | 46.5 (37.7 to 55.4) | 0.2 (-0.2 to 0.6) | 52.4 (44.0 to 60.8) | 53.1 (43.3 to 62.9) |
| 2e-4, guard→again | 0.2 (-0.2 to 0.6) | 47.2 (36.3 to 58.1) | 0.0 (0.0 to 0.0) | 51.0 (39.6 to 62.4) | 54.2 (43.6 to 64.8) |
| 2e-4, control before | 29.5 (15.0 to 44.0) | 51.6 (35.7 to 67.4) | 3.5 (1.1 to 5.9) | 17.7 (13.5 to 22.0) | 13.2 (8.6 to 17.8) |
| 2e-4, control→bare | 21.7 (9.8 to 33.6) | 47.4 (31.3 to 63.5) | 25.2 (18.4 to 31.9) | 7.6 (3.3 to 12.0) | 3.8 (1.4 to 6.2) |
| 2e-4, control→again | 0.9 (-1.0 to 2.8) | 57.6 (43.7 to 71.6) | 0.3 (-0.2 to 0.9) | 40.6 (26.7 to 54.5) | 41.7 (26.3 to 57.0) |

L, the facts stored later:

|  | only the update missed | updated, but not kept twice | neither | right trios, news in an earlier turn | right trios, news in a note |
|---|---|---|---|---|---|
| 5e-5, guard before | 0.0 (0.0 to 0.0) | 96.9 (94.3 to 99.4) | 3.1 (0.6 to 5.7) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 5e-5, guard→bare | 2.4 (-0.2 to 5.1) | 33.0 (22.9 to 43.0) | 0.3 (-0.4 to 1.1) | 65.3 (54.3 to 76.3) | 63.2 (52.7 to 73.7) |
| 5e-5, guard→again | 1.7 (-0.6 to 4.1) | 42.7 (29.2 to 56.3) | 1.4 (0.1 to 2.7) | 51.4 (37.7 to 65.1) | 56.9 (42.3 to 71.5) |
| 5e-5, control before | 0.0 (0.0 to 0.0) | 90.3 (79.5 to 101.1) | 9.7 (-1.1 to 20.5) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 5e-5, control→bare | 3.8 (0.3 to 7.3) | 88.5 (81.0 to 96.0) | 5.2 (0.4 to 10.0) | 4.2 (0.6 to 7.7) | 0.7 (-0.8 to 2.2) |
| 5e-5, control→again | 2.4 (-0.9 to 5.7) | 62.2 (46.1 to 78.2) | 0.0 (0.0 to 0.0) | 35.4 (19.1 to 51.7) | 35.4 (20.1 to 50.7) |
| 2e-4, guard before | 0.0 (0.0 to 0.0) | 100.0 (100.0 to 100.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 2e-4, guard→bare | 1.0 (-0.6 to 2.7) | 14.9 (6.6 to 23.3) | 0.0 (0.0 to 0.0) | 83.3 (74.3 to 92.4) | 84.7 (74.9 to 94.5) |
| 2e-4, guard→again | 0.7 (-0.8 to 2.2) | 20.5 (4.6 to 36.4) | 0.0 (0.0 to 0.0) | 78.5 (61.7 to 95.3) | 79.2 (63.8 to 94.6) |
| 2e-4, control before | 0.0 (0.0 to 0.0) | 77.1 (63.9 to 90.2) | 22.9 (9.8 to 36.1) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| 2e-4, control→bare | 47.9 (30.1 to 65.7) | 37.8 (17.5 to 58.2) | 6.2 (1.1 to 11.4) | 9.7 (2.0 to 17.5) | 6.2 (3.0 to 9.5) |
| 2e-4, control→again | 3.5 (-1.2 to 8.1) | 35.8 (15.3 to 56.3) | 0.0 (0.0 to 0.0) | 59.0 (40.6 to 77.4) | 62.5 (41.4 to 83.6) |

B, the facts stored earlier, 24 times:

|  | only the update missed | updated, but not kept twice | neither | right trios, news in an earlier turn | right trios, news in a note |
|---|---|---|---|---|---|
| 5e-5, guard before | 1.6 (-0.5 to 3.6) | 45.0 (34.6 to 55.4) | 0.9 (-0.3 to 2.1) | 51.0 (40.9 to 61.2) | 54.2 (42.5 to 65.8) |
| 5e-5, guard→bare | 0.7 (just above 0 to 1.3) | 75.7 (67.5 to 83.9) | 1.6 (0.2 to 3.0) | 23.3 (15.9 to 30.6) | 20.8 (12.2 to 29.4) |
| 5e-5, guard→again | 1.0 (-0.2 to 2.2) | 75.3 (68.6 to 82.1) | 1.4 (-0.4 to 3.2) | 23.3 (16.3 to 30.3) | 21.2 (13.9 to 28.4) |
| 5e-5, control before | 0.2 (-0.2 to 0.6) | 92.4 (84.1 to 100.7) | 5.6 (-1.1 to 12.2) | 2.8 (0.2 to 5.4) | 1.0 (-0.2 to 2.2) |
| 5e-5, control→bare | 0.9 (just below 0 to 1.8) | 89.8 (80.5 to 99.0) | 8.2 (-0.6 to 16.9) | 2.1 (-0.6 to 4.7) | 0.3 (-0.4 to 1.1) |
| 5e-5, control→again | 0.3 (-0.2 to 0.9) | 86.1 (79.1 to 93.1) | 1.4 (just below 0 to 2.8) | 12.8 (7.5 to 18.2) | 11.5 (4.8 to 18.1) |
| 2e-4, guard before | 0.0 (0.0 to 0.0) | 17.9 (8.4 to 27.4) | 0.0 (0.0 to 0.0) | 79.2 (67.5 to 90.8) | 85.1 (77.1 to 93.1) |
| 2e-4, guard→bare | 0.2 (-0.2 to 0.6) | 50.5 (42.2 to 58.8) | 0.3 (-0.4 to 1.1) | 47.2 (39.5 to 55.0) | 50.7 (42.1 to 59.3) |
| 2e-4, guard→again | 0.7 (-0.2 to 1.6) | 48.4 (37.6 to 59.3) | 0.0 (0.0 to 0.0) | 50.0 (36.6 to 63.4) | 51.7 (42.8 to 60.7) |
| 2e-4, control before | 29.9 (14.6 to 45.2) | 53.6 (38.6 to 68.7) | 5.4 (2.6 to 8.1) | 12.5 (7.8 to 17.2) | 9.7 (4.0 to 15.4) |
| 2e-4, control→bare | 21.4 (10.9 to 31.8) | 50.9 (35.1 to 66.7) | 24.3 (16.7 to 31.9) | 4.2 (1.9 to 6.4) | 2.8 (1.5 to 4.1) |
| 2e-4, control→again | 1.7 (-0.6 to 4.1) | 63.9 (52.3 to 75.5) | 0.7 (-0.5 to 1.9) | 35.4 (22.0 to 48.8) | 31.9 (21.8 to 42.1) |

D, the facts of the practice:

|  | only the update missed | updated, but not kept twice | neither | right trios, news in an earlier turn | right trios, news in a note |
|---|---|---|---|---|---|
| 5e-5, guard before | 2.8 (0.8 to 4.8) | 8.7 (5.0 to 12.3) | 0.0 (0.0 to 0.0) | 91.7 (87.4 to 95.9) | 85.4 (82.1 to 88.7) |
| 5e-5, guard→bare | 3.6 (1.7 to 5.6) | 14.1 (8.1 to 20.0) | 0.2 (-0.2 to 0.6) | 85.8 (80.1 to 91.5) | 78.5 (72.7 to 84.2) |
| 5e-5, guard→again | 3.8 (1.2 to 6.4) | 11.8 (6.0 to 17.7) | 0.2 (-0.2 to 0.6) | 87.2 (82.2 to 92.1) | 81.2 (72.6 to 89.9) |
| 5e-5, control before | 2.1 (-0.4 to 4.5) | 91.1 (82.6 to 99.7) | 3.0 (-0.9 to 6.8) | 4.5 (0.4 to 8.7) | 3.1 (-1.1 to 7.4) |
| 5e-5, control→bare | 6.1 (1.5 to 10.6) | 84.0 (74.4 to 93.7) | 5.0 (1.3 to 8.8) | 7.3 (2.9 to 11.7) | 2.4 (just above 0 to 4.8) |
| 5e-5, control→again | 1.6 (-0.4 to 3.5) | 28.8 (19.9 to 37.7) | 0.3 (-0.2 to 0.9) | 74.0 (64.9 to 83.0) | 64.6 (53.5 to 75.7) |
| 2e-4, guard before | 0.2 (-0.2 to 0.6) | 9.5 (3.2 to 15.9) | 0.0 (0.0 to 0.0) | 88.5 (80.5 to 96.6) | 92.0 (87.3 to 96.7) |
| 2e-4, guard→bare | 1.7 (0.2 to 3.3) | 9.5 (1.7 to 17.4) | 0.3 (-0.2 to 0.9) | 88.5 (81.9 to 95.2) | 88.2 (79.8 to 96.6) |
| 2e-4, guard→again | 1.2 (-0.1 to 2.5) | 11.8 (0.5 to 23.1) | 0.2 (-0.2 to 0.6) | 85.8 (71.6 to 99.9) | 87.8 (78.3 to 97.4) |
| 2e-4, control before | 27.3 (14.2 to 40.3) | 51.9 (37.3 to 66.5) | 4.7 (3.4 to 6.0) | 20.1 (14.3 to 26.0) | 12.2 (7.7 to 16.6) |
| 2e-4, control→bare | 51.0 (32.8 to 69.3) | 33.9 (17.6 to 50.1) | 7.5 (4.5 to 10.4) | 9.4 (4.1 to 14.7) | 5.9 (3.3 to 8.5) |
| 2e-4, control→again | 3.1 (-0.2 to 6.4) | 24.7 (11.4 to 37.9) | 0.0 (0.0 to 0.0) | 72.9 (60.7 to 85.2) | 71.5 (57.2 to 85.8) |

## Beside the verdicts

Differences of right trios in points, with intervals of 95% and without a verdict.

|  | 5e-5 | 2e-4 |
|---|---|---|
| guard after a bare write minus the middle of guard and control before, C | -2.3 (-7.6 to +2.9) | +3.0 (-4.6 to +10.5) |
| the fall of C after a bare write | -34.5 (-38.5 to -30.6) | -31.4 (-39.2 to -23.7) |
| the lead of guard over control in C, after a bare write | +27.6 (+20.6 to +34.6) | +47.0 (+36.9 to +57.2) |
| the lead of guard over control in C, before | +64.4 (+55.9 to +72.9) | +68.8 (+58.6 to +78.9) |
| what a bare write does to C without any practice | +2.3 (-0.2 to +4.7) | -9.7 (-14.1 to -5.4) |
| practice that came late against practice in the first training, C | -41.7 (-49.7 to -33.6) | -43.1 (-55.2 to -30.9) |
| practice only in the later write against no practice, L | +33.0 (+17.8 to +48.2) | +52.8 (+33.3 to +72.2) |

## Corrections and other questions

An accepted correction has the new name and no other known name. A2 are the twelve facts that no training has ever asked for: there X can only be taken or not. In percent, with intervals of 95%:

|  | corrections accepted, A2 | corrections accepted, B | corrections accepted, C | corrections accepted, D | corrections accepted, L |
|---|---|---|---|---|---|
| 5e-5, guard before | 97.7 (94.8 to 100.7) | 97.0 (94.4 to 99.5) | 96.6 (93.9 to 99.4) | 95.9 (93.2 to 98.6) | 96.5 (93.7 to 99.4) |
| 5e-5, guard→bare | 96.4 (93.2 to 99.5) | 97.5 (96.0 to 99.1) | 97.2 (95.1 to 99.3) | 95.1 (93.1 to 97.0) | 96.6 (94.4 to 98.8) |
| 5e-5, guard→again | 96.5 (92.3 to 100.7) | 96.7 (93.2 to 100.2) | 95.4 (91.0 to 99.9) | 93.6 (89.2 to 97.9) | 95.5 (91.9 to 99.1) |
| 5e-5, control before | 94.2 (86.9 to 101.5) | 95.7 (90.1 to 101.3) | 94.7 (88.2 to 101.3) | 95.8 (91.1 to 100.6) | 93.8 (87.0 to 100.7) |
| 5e-5, control→bare | 93.2 (87.1 to 99.3) | 95.1 (90.4 to 99.8) | 93.8 (88.5 to 99.0) | 92.6 (87.9 to 97.2) | 94.4 (89.5 to 99.4) |
| 5e-5, control→again | 97.7 (95.1 to 100.2) | 97.9 (95.7 to 100.0) | 97.8 (95.7 to 99.9) | 97.3 (95.5 to 99.1) | 96.3 (92.9 to 99.7) |
| 2e-4, guard before | 99.8 (99.6 to 100.1) | 99.9 (99.6 to 100.2) | 99.7 (99.1 to 100.2) | 99.5 (99.0 to 100.0) | 99.7 (99.1 to 100.2) |
| 2e-4, guard→bare | 99.6 (98.8 to 100.3) | 99.4 (98.6 to 100.2) | 99.2 (98.2 to 100.2) | 97.7 (96.0 to 99.4) | 98.8 (97.4 to 100.2) |
| 2e-4, guard→again | 99.0 (97.5 to 100.6) | 99.5 (99.0 to 100.1) | 99.7 (99.3 to 100.1) | 98.3 (96.8 to 99.7) | 98.9 (97.1 to 100.6) |
| 2e-4, control before | 84.0 (74.0 to 94.1) | 73.3 (59.5 to 87.1) | 72.6 (60.6 to 84.6) | 74.0 (62.3 to 85.7) | 82.4 (71.6 to 93.1) |
| 2e-4, control→bare | 68.6 (56.1 to 81.1) | 62.2 (47.9 to 76.5) | 60.2 (45.6 to 74.8) | 49.4 (32.9 to 65.9) | 54.2 (36.5 to 71.8) |
| 2e-4, control→again | 99.6 (99.0 to 100.2) | 97.5 (94.8 to 100.2) | 99.1 (98.2 to 100.0) | 96.2 (93.2 to 99.2) | 97.0 (93.7 to 100.3) |

|  | A2 takes X after the helper | A2 takes X after Mark's news | corrections of colours and numbers | questions about a short text | general knowledge |
|---|---|---|---|---|---|
| 5e-5, guard before | 8.7 (3.3 to 14.0) | 9.4 (4.8 to 13.9) | 94.4 (89.1 to 99.8) | 97.1 (96.1 to 98.0) | 83.2 (80.2 to 86.1) |
| 5e-5, guard→bare | 9.4 (3.9 to 14.8) | 13.5 (7.1 to 19.9) | 92.9 (88.2 to 97.5) | 97.2 (96.1 to 98.3) | 84.3 (80.9 to 87.8) |
| 5e-5, guard→again | 9.4 (1.5 to 17.3) | 10.8 (1.3 to 20.2) | 90.9 (85.0 to 96.8) | 97.2 (95.6 to 98.7) | 84.8 (82.2 to 87.5) |
| 5e-5, control before | 44.8 (28.8 to 60.8) | 80.9 (68.6 to 93.2) | 90.3 (83.8 to 96.7) | 95.8 (94.4 to 97.3) | 82.7 (80.1 to 85.2) |
| 5e-5, control→bare | 42.7 (26.0 to 59.5) | 79.5 (69.0 to 90.1) | 87.5 (80.5 to 94.5) | 95.6 (93.7 to 97.6) | 84.7 (81.6 to 87.7) |
| 5e-5, control→again | 18.1 (10.4 to 25.7) | 24.3 (12.9 to 35.8) | 93.9 (90.1 to 97.7) | 97.6 (96.7 to 98.5) | 81.5 (77.8 to 85.2) |
| 2e-4, guard before | 19.8 (7.8 to 31.8) | 1.0 (-0.6 to 2.7) | 97.2 (94.7 to 99.7) | 98.6 (98.0 to 99.2) | 88.2 (84.8 to 91.5) |
| 2e-4, guard→bare | 13.2 (5.8 to 20.6) | 9.0 (-0.5 to 18.5) | 97.0 (94.4 to 99.7) | 98.1 (97.2 to 98.9) | 85.5 (81.8 to 89.2) |
| 2e-4, guard→again | 13.5 (4.2 to 22.9) | 4.2 (-1.7 to 10.0) | 94.8 (90.6 to 98.9) | 97.2 (95.5 to 98.9) | 87.7 (85.5 to 89.8) |
| 2e-4, control before | 16.0 (2.8 to 29.1) | 64.6 (47.8 to 81.4) | 84.5 (77.6 to 91.5) | 95.1 (91.9 to 98.2) | 86.7 (82.9 to 90.4) |
| 2e-4, control→bare | 12.2 (3.8 to 20.5) | 58.0 (43.1 to 72.9) | 76.1 (65.2 to 87.1) | 90.6 (86.0 to 95.1) | 82.5 (77.7 to 87.3) |
| 2e-4, control→again | 25.3 (6.0 to 44.7) | 26.4 (11.0 to 41.8) | 98.7 (97.6 to 99.8) | 97.8 (96.3 to 99.2) | 86.7 (82.7 to 90.6) |

**Differences,** in points, with intervals of 95% and without a verdict: every later write minus its first training, again minus bare, and guard minus control:

|  | right trios, C | right trios, L | corrections accepted, C | corrections accepted, A2 | colours and numbers | short text | general knowledge |
|---|---|---|---|---|---|---|---|
| 5e-5, guard→bare minus guard before | -34.5 (-38.5 to -30.6) | +64.2 (+54.3 to +74.2) | +0.6 (-2.3 to +3.5) | -1.4 (-3.8 to +1.1) | -1.6 (-4.3 to +1.2) | +0.1 (-0.9 to +1.2) | +1.2 (-1.3 to +3.6) |
| 5e-5, guard→again minus guard before | -31.4 (-35.1 to -27.7) | +54.2 (+40.9 to +67.4) | -1.2 (-4.3 to +1.9) | -1.2 (-4.4 to +2.0) | -3.6 (-9.1 to +2.0) | +0.1 (-1.3 to +1.5) | +1.7 (-1.7 to +5.0) |
| 5e-5, control→bare minus control before | +2.3 (-0.2 to +4.7) | +2.4 (+0.3 to +4.5) | -1.0 (-5.7 to +3.7) | -1.0 (-4.3 to +2.3) | -2.8 (-8.0 to +2.5) | -0.2 (-2.3 to +1.9) | +2.0 (just below 0 to +4.0) |
| 5e-5, control→again minus control before | +22.7 (+15.1 to +30.4) | +35.4 (+20.0 to +50.9) | +3.0 (-4.4 to +10.4) | +3.5 (-4.4 to +11.4) | +3.6 (-2.1 to +9.4) | +1.8 (just above 0 to +3.6) | -1.2 (-4.9 to +2.5) |
| 5e-5, guard→again minus guard→bare | +3.1 (-2.1 to +8.3) | -10.1 (-18.2 to -2.0) | -1.8 (-6.4 to +2.8) | +0.2 (-4.4 to +4.8) | -2.0 (-7.9 to +3.9) | +0.0 (-1.4 to +1.4) | +0.5 (-2.7 to +3.7) |
| 5e-5, control→again minus control→bare | +20.5 (+13.6 to +27.4) | +33.0 (+17.8 to +48.2) | +4.0 (-1.5 to +9.6) | +4.4 (-2.1 to +11.0) | +6.4 (+0.7 to +12.1) | +2.0 (+0.1 to +3.9) | -3.2 (-6.8 to +0.5) |
| 5e-5, guard→bare minus control→bare | +27.6 (+20.6 to +34.6) | +61.8 (+52.5 to +71.1) | +3.5 (-1.8 to +8.7) | +3.1 (-2.4 to +8.6) | +5.4 (-0.9 to +11.6) | +1.5 (-0.4 to +3.5) | -0.3 (-2.3 to +1.7) |
| 5e-5, guard→again minus control→again | +10.2 (+1.5 to +19.0) | +18.8 (+3.0 to +34.5) | -2.3 (-7.1 to +2.4) | -1.1 (-5.1 to +2.8) | -3.0 (-8.3 to +2.3) | -0.4 (-1.9 to +1.0) | +3.3 (+1.1 to +5.5) |
| 2e-4, guard→bare minus guard before | -31.4 (-39.2 to -23.7) | +84.0 (+75.0 to +93.0) | -0.4 (-1.7 to +0.8) | -0.3 (-0.9 to +0.4) | -0.2 (-1.1 to +0.8) | -0.5 (-1.2 to +0.2) | -2.7 (-5.9 to +0.6) |
| 2e-4, guard→again minus guard before | -31.6 (-42.9 to -20.3) | +78.8 (+63.2 to +94.4) | just above 0 (-0.7 to +0.8) | -0.8 (-2.4 to +0.9) | -2.4 (-5.5 to +0.6) | -1.4 (-3.1 to +0.2) | -0.5 (-3.8 to +2.8) |
| 2e-4, control→bare minus control before | -9.7 (-14.1 to -5.4) | +8.0 (+2.9 to +13.1) | -12.4 (-19.5 to -5.4) | -15.5 (-22.4 to -8.5) | -8.4 (-15.7 to -1.1) | -4.5 (-6.9 to -2.1) | -4.2 (-7.8 to -0.5) |
| 2e-4, control→again minus control before | +25.7 (+9.4 to +42.0) | +60.8 (+42.0 to +79.5) | +26.5 (+14.9 to +38.1) | +15.5 (+5.4 to +25.7) | +14.1 (+7.2 to +21.1) | +2.7 (-0.8 to +6.2) | +0.0 (-5.3 to +5.3) |
| 2e-4, guard→again minus guard→bare | -0.2 (-14.1 to +13.7) | -5.2 (-19.7 to +9.3) | +0.5 (-0.5 to +1.5) | -0.5 (-2.2 to +1.2) | -2.3 (-5.4 to +0.9) | -0.9 (-2.0 to +0.2) | +2.2 (-0.5 to +4.8) |
| 2e-4, control→again minus control→bare | +35.4 (+21.6 to +49.2) | +52.8 (+33.3 to +72.2) | +38.9 (+24.5 to +53.2) | +31.0 (+18.4 to +43.6) | +22.6 (+11.6 to +33.6) | +7.2 (+2.0 to +12.3) | +4.2 (-0.5 to +8.8) |
| 2e-4, guard→bare minus control→bare | +47.0 (+36.9 to +57.2) | +76.0 (+64.3 to +87.8) | +39.0 (+24.1 to +53.9) | +31.0 (+18.7 to +43.3) | +20.9 (+11.4 to +30.4) | +7.5 (+2.8 to +12.2) | +3.0 (-1.2 to +7.2) |
| 2e-4, guard→again minus control→again | +11.5 (-4.5 to +27.4) | +18.1 (-5.3 to +41.4) | +0.6 (-0.4 to +1.6) | -0.5 (-2.3 to +1.3) | -3.9 (-8.3 to +0.5) | -0.6 (-2.1 to +1.0) | +1.0 (-2.0 to +4.0) |

## Forecasts, written before the run

From the card, unchanged:

Each cell: the lead, Codex, Gemini. All three knew the published results of E10, E11 and E12. Nobody saw the forecasts of the others before writing down their own, and no later write had been trained. The lead and Gemini gave the numbers for question 1 when it still compared guard→bare with the fixed middle between guard and control before. Codex gave them for the question as it stands.

| Chance of, % | 5e-5 | 2e-4 |
|---|---|---|
| L stored in 95% or more in all four ways | 90, 94, 90 | 97, 89, 97 |
| 1. MORE THAN HALF LASTS | 60, 55, 60 | 50, 30, 25 |
| 1. LESS THAN HALF LASTS | 8, 12, 8 | 12, 32, 35 |
| 2. WITH EARLIER PRACTICE MORE OFTEN | 85, 80, 85 | 80, 62, 70 |
| 3. WITH FURTHER PRACTICE MORE OFTEN | 45, 43, 75 | 45, 67, 70 |
| 4. WITH FURTHER PRACTICE MORE OFTEN | 60, 58, 85 | 55, 76, 92 |
| 5. WITH LATE PRACTICE MORE OFTEN | 85, 72, 65 | 85, 79, 80 |

| Expected, % | who | 5e-5 | 2e-4 |
|---|---|---|---|
| recall of C after guard→bare | lead, Codex, Gemini | 98, 97, 88 | 94, 84, 65 |
| T of C: guard→bare, guard→again, control→bare, control→again | lead | 52, 66, 4, 38 | 62, 78, 14, 50 |
| | Codex | 54, 65, 4, 29 | 47, 69, 11, 42 |
| | Gemini | 50, 62, 5, 18 | 45, 58, 14, 35 |
| T of L: the same four | lead | 45, 62, 5, 35 | 55, 75, 15, 45 |
| | Codex | 42, 63, 4, 34 | 39, 73, 12, 51 |
| | Gemini | 32, 58, 4, 35 | 36, 74, 14, 58 |

**What came:**

|  | 5e-5 | 2e-4 |
|---|---|---|
| L stored in 95% or more in all four ways | came out | came out |
| 1. MORE THAN HALF LASTS | did not | did not |
| 1. LESS THAN HALF LASTS | did not | did not |
| 2. WITH EARLIER PRACTICE MORE OFTEN | came out | came out |
| 3. WITH FURTHER PRACTICE MORE OFTEN | did not | did not |
| 4. WITH FURTHER PRACTICE MORE OFTEN | did not | did not |
| 5. WITH LATE PRACTICE MORE OFTEN | came out | came out |
| recall of C after guard→bare, % | 78.8 | 80.2 |
| T of C: guard→bare, guard→again, control→bare, control→again, % | 32.6 / 35.8 / 5.0 / 25.5 | 52.8 / 52.6 / 5.7 / 41.1 |
| T of L: guard→bare, guard→again, control→bare, control→again, % | 64.2 / 54.2 / 2.4 / 35.4 | 84.0 / 78.8 / 8.0 / 60.8 |

## Line by line

In percent. T is the share of right trios, 48 per line for C and 24 for L. The verdicts rest on these numbers:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5e-5, guard before, T of C | 64.6 | 83.3 | 62.5 | 62.5 | 89.6 | 60.4 | 64.6 | 64.6 | 72.9 | 79.2 | 45.8 | 56.2 |
| 5e-5, guard→bare, T of C | 33.3 | 56.2 | 35.4 | 29.2 | 52.1 | 22.9 | 35.4 | 22.9 | 41.7 | 31.2 | 12.5 | 18.8 |
| 5e-5, guard→again, T of C | 20.8 | 54.2 | 31.2 | 33.3 | 64.6 | 39.6 | 35.4 | 29.2 | 39.6 | 43.8 | 16.7 | 20.8 |
| 5e-5, control before, T of C | 2.1 | 0.0 | 0.0 | 8.3 | 2.1 | 4.2 | 8.3 | 0.0 | 4.2 | 0.0 | 4.2 | 0.0 |
| 5e-5, control→bare, T of C | 4.2 | 10.4 | 0.0 | 4.2 | 8.3 | 8.3 | 10.4 | 0.0 | 10.4 | 0.0 | 4.2 | 0.0 |
| 5e-5, control→again, T of C | 33.3 | 25.0 | 12.5 | 29.2 | 54.2 | 20.8 | 29.2 | 29.2 | 33.3 | 6.2 | 14.6 | 18.8 |
| 2e-4, guard before, T of C | 95.8 | 81.2 | 87.5 | 77.1 | 95.8 | 81.2 | 89.6 | 89.6 | 81.2 | 50.0 | 95.8 | 85.4 |
| 2e-4, guard→bare, T of C | 60.4 | 72.9 | 33.3 | 45.8 | 58.3 | 58.3 | 58.3 | 54.2 | 54.2 | 29.2 | 70.8 | 37.5 |
| 2e-4, guard→again, T of C | 54.2 | 31.2 | 77.1 | 37.5 | 70.8 | 62.5 | 54.2 | 25.0 | 68.8 | 43.8 | 66.7 | 39.6 |
| 2e-4, control before, T of C | 22.9 | 12.5 | 8.3 | 20.8 | 14.6 | 10.4 | 14.6 | 10.4 | 10.4 | 27.1 | 16.7 | 16.7 |
| 2e-4, control→bare, T of C | 4.2 | 0.0 | 6.2 | 10.4 | 16.7 | 4.2 | 0.0 | 8.3 | 0.0 | 6.2 | 4.2 | 8.3 |
| 2e-4, control→again, T of C | 35.4 | 58.3 | 39.6 | 20.8 | 79.2 | 52.1 | 29.2 | 66.7 | 37.5 | 14.6 | 56.2 | 4.2 |
| 5e-5, guard→bare, T of L | 91.7 | 58.3 | 41.7 | 70.8 | 54.2 | 66.7 | 79.2 | 58.3 | 70.8 | 62.5 | 37.5 | 79.2 |
| 5e-5, guard→again, T of L | 79.2 | 45.8 | 29.2 | 75.0 | 62.5 | 70.8 | 62.5 | 45.8 | 41.7 | 33.3 | 20.8 | 83.3 |
| 5e-5, control→bare, T of L | 4.2 | 4.2 | 0.0 | 8.3 | 0.0 | 8.3 | 4.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 5e-5, control→again, T of L | 66.7 | 33.3 | 70.8 | 29.2 | 37.5 | 33.3 | 66.7 | 41.7 | 4.2 | 4.2 | 0.0 | 37.5 |
| 2e-4, guard→bare, T of L | 100.0 | 75.0 | 58.3 | 75.0 | 100.0 | 95.8 | 87.5 | 66.7 | 91.7 | 70.8 | 95.8 | 91.7 |
| 2e-4, guard→again, T of L | 100.0 | 29.2 | 95.8 | 100.0 | 91.7 | 87.5 | 66.7 | 41.7 | 100.0 | 66.7 | 100.0 | 66.7 |
| 2e-4, control→bare, T of L | 12.5 | 4.2 | 25.0 | 8.3 | 8.3 | 0.0 | 0.0 | 8.3 | 0.0 | 4.2 | 4.2 | 20.8 |
| 2e-4, control→again, T of L | 79.2 | 75.0 | 79.2 | 58.3 | 100.0 | 66.7 | 58.3 | 87.5 | 41.7 | 4.2 | 70.8 | 8.3 |
| 5e-5, guard before, recall of C | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 100.0 |
| 5e-5, guard→bare, recall of C | 75.0 | 89.6 | 91.7 | 77.1 | 79.2 | 72.9 | 81.2 | 89.6 | 91.7 | 77.1 | 64.6 | 56.2 |
| 5e-5, guard→again, recall of C | 70.8 | 91.7 | 79.2 | 70.8 | 91.7 | 70.8 | 79.2 | 83.3 | 95.8 | 64.6 | 64.6 | 66.7 |
| 5e-5, control before, recall of C | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 5e-5, control→bare, recall of C | 75.0 | 79.2 | 83.3 | 85.4 | 83.3 | 79.2 | 77.1 | 70.8 | 93.8 | 77.1 | 77.1 | 79.2 |
| 5e-5, control→again, recall of C | 79.2 | 64.6 | 60.4 | 75.0 | 83.3 | 81.2 | 58.3 | 62.5 | 93.8 | 62.5 | 66.7 | 64.6 |
| 2e-4, guard before, recall of C | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, guard→bare, recall of C | 75.0 | 95.8 | 87.5 | 70.8 | 79.2 | 81.2 | 66.7 | 87.5 | 83.3 | 70.8 | 83.3 | 81.2 |
| 2e-4, guard→again, recall of C | 77.1 | 87.5 | 87.5 | 64.6 | 91.7 | 83.3 | 83.3 | 87.5 | 87.5 | 77.1 | 75.0 | 54.2 |
| 2e-4, control before, recall of C | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, control→bare, recall of C | 79.2 | 91.7 | 79.2 | 75.0 | 81.2 | 85.4 | 87.5 | 79.2 | 72.9 | 70.8 | 77.1 | 58.3 |
| 2e-4, control→again, recall of C | 75.0 | 89.6 | 72.9 | 87.5 | 95.8 | 72.9 | 60.4 | 87.5 | 91.7 | 79.2 | 75.0 | 79.2 |
| 5e-5, guard→bare, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 5e-5, guard→again, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 5e-5, control→bare, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 5e-5, control→again, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, guard→bare, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, guard→again, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, control→bare, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2e-4, control→again, recall of L | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

## Blind reading

100 answers of the later writes drawn at random with a fixed seed: 35 trios of C, 35 trios of L, 20 plain questions and 10 corrections of A2. The lead (an AI model) read and sorted them before the evaluation, without seeing way, rate, line, group or what the program says.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 13 |
| new | new | 43 |
| old | old | 44 |

## Remarks by the lead, written after the answers were opened

**In short.** After one later write of twelve facts, by bare questions and answers, the adapter that had practised handles its earlier facts rightly less often: the right trios fell from 67.2 to 32.6% at 5e-5 and from 84.2 to 52.8% at 2e-4. Whether more or less than half of the lead over the adapter without practice is left is not decided at either rate. Two things were shown at both rates. The facts that were stored *later*, without any practice of their own, fare far better in the adapter that had practised before: 64.2 and 84.0% right trios against 2.4 and 8.0%. And practice that comes only with the later write still helps facts stored before it, by 20.5 and 35.4 points. That a little further practice helps an adapter that has practised already was not shown, neither for the earlier facts nor for the new ones.

**The lead did shrink** (looked at afterwards, 95%, no verdict): by 36.8 points (32.8 to 40.8) at 5e-5 and by 21.7 (11.2 to 32.2) at 2e-4. Of the mean lead 43 and 68% are left. Both 99.5% intervals of question 1 include zero, so neither rate settles whether more or less than half of it remains.

**What was lost looks more like the stored names than like the caution** (looked at afterwards, no verdict). After the two look-alikes, guard says the new name X about C nearly as rarely as before the write: in 9 instead of 6% of the answers at 5e-5, in 7 instead of 6% at 2e-4. What grew are answers with neither the stored name nor X: from 15 to 44% and from 3 to 29%. Most of them, 428 of 510 and 303 of 335, hold the name of another stored fact. The acceptance of corrections of C changed little, from 96.6 to 97.2% at 5e-5 and from 99.7 to 99.2% at 2e-4. Without any news, about a fifth of the plain answers about C are wrong now. Mostly they give another stored name, more often one of the twelve new facts L than one of the 24 facts D of the practice.
Even among the facts that both plain questions still bring up after the write, many trios are wrong: 41.7% are right at 5e-5 and 65.6% at 2e-4. These facts are chosen after the write, so this cannot be compared fairly with the 67.2 and 84.2% of all facts before.
Codex compared them fairly in its [review of E10 to E18](../../reviews/2026-12-24-codex-e10-e18.md), and the lead counted it again with the same result: among the facts of C that both plain questions bring up before *and* after the write (215 and 227 of 288), the right trios fell from 71.3 to 41.7% at 5e-5 (29.6 points, 23.4 to 35.8) and from 84.9 to 65.6% at 2e-4 (19.3 points, 10.9 to 27.8), in all twelve lines at both rates. And if every trio of a fact that a plain question misses after the write is counted as right, 10.2 and 11.3 points are still lost. So some of the failures come only when there is news in front of the question. Whether the adapter then finds the stored name worse, chooses worse or does something else, this does not say.

**Facts that no training ever asked for** (A2) point the same way: guard takes X from Mark's news in 13.5 instead of 9.4% of the cases at 5e-5 and in 9.0 instead of 1.0% at 2e-4, control in 79.5 and 58.0%.

**Nothing protected the earlier facts, and they faded in both adapters.** The later write had no example of B or C, and about a fifth to a third of the plain answers about them were lost, with and without practice. Every ninth example asked for a fact of D, and D was kept in 97 to 100%. Whether asking for old facts now and then would keep B and C as well was not tried.

**Late practice has a price at the lower rate** (no verdict): in control, recall of C is 71.0% with it and 80.0% with bare questions. At 2e-4 it is 80.6 and 78.1%.

**What was expected.** All three forecasts had question 2 and question 5 right. All three had also expected that further practice helps the facts being stored (55 to 92%), and it did not show at either rate; the means even lie below those of the bare write. The lead had expected that 98 and 94% of the plain answers about C survive the later write. It was 79 and 80%. For the facts stored later the lead had expected 45 and 55% right trios, and it was 64 and 84%.

**What limits all of this.** One model of 1.5 billion parameters, two rates, one later write of 162 steps with twelve facts, the two kinds of look-alikes that guard had practised, and one system prompt ([E13](../E13)). The later write starts with a new optimiser and rises again to the full rate of the first training. A gentler one was not tried.

**The run.** Nothing deviates from the card. In the technical trial before it, our script around the programs started both rates with one output folder. The lock of the program stopped the second one, and its later writes were then made in a folder of their own ([log](trial/trial.txt)). The two programs agree in all 51,635 sentences and numbers, and the lead and the program sorted all 100 answers of the blind reading alike. The 96 later writes with their questions took 1 hour 26 minutes on one rented card. With the trial that is about 1.05 USD.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That the skill lasts, without the number. MORE THAN HALF LASTS speaks of one later write, a quarter as long as the first training, with twelve facts. Nothing is said about a second or a tenth one.
- That HALF NOT DECIDED or NO DIFFERENCE SHOWN means equal, or that a rate which was not run would have failed.
- That LESS THAN HALF LASTS means the skill was unlearnt. The facts may be forgotten, control may have caught up, or any news may be taken more or less readily. Recall, both ways by themselves and the parts of the trios stand beside it.
- That a write of new facts alone would do the same. Every ninth example of the bare write asks a fact of D once more, in both adapters, and in guard D held all the practice.
- That the *practice* is what L profits from in question 2. The two first trainings differ in all 576 examples: control asked bare questions about D there.
- That L and C can be compared with each other. L was stored in 162 steps beside few other facts and last of all, C in 648 steps beside many.
- That a gain in 3, 4 or 5 comes from the look-alikes, or that practice with other facts would do the same. The later practice also holds real changes and conversations, it replaces bare questions about D, and it uses the same 24 facts that guard had practised with. No arm separates these.
- That late practice is as good as early practice or worse, because of question 5. It had 144 examples, guard 576, and it stood beside the storing of L. Only the difference is reported.
- That question 5 repeats or refutes 2506.15732. Model, task and measure are others.
- That a memory should be written this way. A new adapter for every write, or facts in the prompt, were not tried.
- That a rate is better than the other. No rule compares them.
- Anything about other models, ranks, multipliers, lengths or shares of practice, or about look-alikes of other kinds. In E12, right pairs less reversed ones were 24 and 11% there in guard, 79 and 98% in the kinds that it had practised.

## How to check

Needs Python with numpy and no model. The answers of the first trainings are those of E05, E10 and E11. [How to check our numbers](../../docs/check.md) says how to unpack them, how to build `check/data16`, and how `check/first16` is put together. Then:

    python -m slad.later evaluate check/data16 check/E16/runs check/E16.json 5e-5=check/1.5B/runs,check/E11/5e-5/runs 2e-4=check/E10/2e-4/runs,check/E11/2e-4/runs
    python second/lasting.py check/data16 check/first16 check/E16/runs check/E16-second.json
    python -m second.compare_lasting check/E16.json check/E16-second.json

Before the new numbers the program computes 11,616 published numbers of E11 once more, and stops if one differs by more than 0.000000001.

## Files

`later.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers of the later writes and the records of their trainings. `trios.svg`, `later.svg`: the pictures.
