# E25: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: "my dentist is Dillard." In [E23](../E23) small tasks with such a name succeeded far more often if the practised answer began with it: "Dillard: D" for the first letter. But these adapters (*say*) wrote the name also when the user had just told it and wanted the bare result. No training of E23 did well in both situations. Here half of the practised tasks told the name and had the bare result as their answer (*when*). This page says what it kept and what it changed.

| Size | Arm | Its practice | Practised kinds, name not told | Practised kinds, told, bare result | Practised kinds, right in both situations | Kinds of E24, not told | Kinds of E24, told, bare result |
|---|---|---|---|---|---|---|---|
| 3B | *when* | half of the tasks as in *say*, half as in *given* (new) | 93.3% | 95.5% | 90.5% | 71.4% | 87.9% |
| 3B | *say* | nobody tells the name, the answer begins with it (E23) | 92.8% | 34.1% | 30.8% | 75.3% | 61.5% |
| 3B | *use* | nobody tells the name, the answer is the bare result (E23) | 48.8% | 94.6% | 48.7% | 65.5% | 96.9% |
| 3B | *given* | the user tells the name, the answer is the bare result (E23) | 44.2% | 96.1% | 43.9% | - | - |
| 3B | *near* | no practice of tasks (E21) | 32.3% | 81.2% | 30.7% | 50.2% | 90.3% |
| 1.5B | *when* | half of the tasks as in *say*, half as in *given* (new) | 88.1% | 93.5% | 84.6% | 44.7% | 85.4% |
| 1.5B | *say* | nobody tells the name, the answer begins with it (E23) | 88.3% | 0.6% | 0.6% | 43.5% | 36.5% |
| 1.5B | *use* | nobody tells the name, the answer is the bare result (E23) | 41.2% | 92.8% | 41.2% | 55.4% | 85.2% |
| 1.5B | *given* | the user tells the name, the answer is the bare result (E23) | 30.9% | 93.1% | 30.9% | - | - |
| 1.5B | *near* | no practice of tasks (E21) | 14.4% | 51.9% | 12.8% | 37.6% | 61.1% |

Right answers about facts of C, whose names were in no practised task; mean over the kinds. Where the name was not told, the right name and a colon may stand before the result. In the columns *bare result* nothing may. *Right in both situations*: the same name and task are right without being told the name and give the bare result after being told it.

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/E25-name-first-when-not-told.md) before the first training.*

## The verdicts

| Claim | Size | *When* | Compared with | Difference in points, 99.5% interval | Verdict | *When* minus *use*, 95%, no verdict | Difference in lines 1-4 / 5-8 / 9-12 |
|---|---|---|---|---|---|---|---|
| 1. Practised kinds, not told | 3B | 93.3% | *say* 92.8% | +0.5 (-4.6 to +5.5) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED** | +44.4 (+41.1 to +47.8) | +2.1 / +0.3 / -1.0 |
| 1. Practised kinds, not told | 1.5B | 88.1% | *say* 88.3% | -0.2 (-8.6 to +8.2) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED**<br>without *letter*: it would be NO DIRECTION SHOWN, SIZE NOT SETTLED<br>without *gap*: it would be NO DIRECTION SHOWN, SIZE NOT SETTLED | +46.9 (+41.5 to +52.3) | +5.2 / -2.1 / -3.8 |
| 2. Practised kinds, told, bare result | 3B | 95.5% | *say* 34.1% | +61.3 (+52.2 to +70.5) | **MORE THAN HALF**<br>main rule: it would be NO DIFFERENCE SHOWN | +0.9 (-0.8 to +2.6) | +62.5 / +55.9 / +65.6 |
| 2. Practised kinds, told, bare result | 1.5B | 93.5% | *say* 0.6% | +92.9 (+89.8 to +96.1) | **MORE THAN HALF**<br>main rule: it would be NO DIFFERENCE SHOWN | +0.7 (-1.5 to +2.9) | +94.4 / +92.0 / +92.4 |
| 3. Practised kinds, both situations | 3B | 90.5% | *use* 48.7% | +41.8 (+36.9 to +46.6) | **MORE THAN HALF** | +41.8 (+38.7 to +44.8) | +41.0 / +39.6 / +44.8 |
| 3. Practised kinds, both situations | 1.5B | 84.6% | *use* 41.2% | +43.4 (+35.8 to +51.0) | **MORE THAN HALF** | +43.4 (+38.6 to +48.2) | +43.8 / +43.1 / +43.4 |
| 4. Kinds of E24, not told | 3B | 71.4% | *say* 75.3% | -3.9 (-11.4 to +3.5) | **NO DIRECTION SHOWN, SIZE NOT SETTLED**<br>*exact*: it would be MORE, LOSS OF TEN POINTS OR MORE EXCLUDED<br>without *email*: it would be FEWER, SIZE NOT SETTLED<br>without *tag*: it would be NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED | +5.8 (+2.0 to +9.7) | -5.4 / +1.6 / -8.0 |
| 4. Kinds of E24, not told | 1.5B | 44.7% | *say* 43.5% | +1.3 (-5.6 to +8.2) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED**<br>*exact*: it would be MORE, LOSS OF TEN POINTS OR MORE EXCLUDED<br>without *begins*: it would be NO DIRECTION SHOWN, SIZE NOT SETTLED | -10.7 (-16.9 to -4.5) | +0.0 / +7.5 / -3.6 |
| 5. Kinds of E24, told, bare result | 3B | 87.9% | *say* 61.5% | +26.4 (+20.4 to +32.5) | **MORE THAN HALF**<br>main rule: it would be NO DIFFERENCE SHOWN | -9.0 (-13.8 to -4.2) | +24.5 / +30.2 / +24.7 |
| 5. Kinds of E24, told, bare result | 1.5B | 85.4% | *say* 36.5% | +48.9 (+32.4 to +65.4) | **MORE THAN HALF** | +0.1 (-6.7 to +6.9) | +52.6 / +45.1 / +49.0 |

![The five numbers for the arm when and the arm that it is compared with, one dot per line](when.svg)

## What the verdicts say

- **1a, 3B.** In the three practised kinds of tasks, with the name not told, no direction of the difference between *when* and *say* was shown. A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.
- **1b, 1.5B.** In the three practised kinds of tasks, with the name not told, no direction of the difference between *when* and *say* was shown. A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.
- **2a, 3B.** With *when*, in the three practised kinds of tasks, after a told name, the bare result that the question asks for came more often than with *say*, and in more than half of the cases.
- **2b, 1.5B.** With *when*, in the three practised kinds of tasks, after a told name, the bare result that the question asks for came more often than with *say*, and in more than half of the cases.
- **3a, 3B.** With *when*, in the three practised kinds of tasks, the same name and task succeeded in both situations more often than with *use*, and in more than half of the cases.
- **3b, 1.5B.** With *when*, in the three practised kinds of tasks, the same name and task succeeded in both situations more often than with *use*, and in more than half of the cases.
- **4a, 3B.** In the six kinds of tasks of E24, which these trainings did not practise, with the name not told, no direction of the difference between *when* and *say* was shown. A mean loss of ten points or more is neither shown nor excluded.
- **4b, 1.5B.** In the six kinds of tasks of E24, which these trainings did not practise, with the name not told, no direction of the difference between *when* and *say* was shown. A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.
- **5a, 3B.** With *when*, in the six kinds of tasks of E24, which these trainings did not practise, after a told name, the bare result that the question asks for came more often than with *say*, and in more than half of the cases.
- **5b, 1.5B.** With *when*, in the six kinds of tasks of E24, which these trainings did not practise, after a told name, the bare result that the question asks for came more often than with *say*, and in more than half of the cases.

Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among ten at 5% or less, as far as the lines behave like independent draws from a normal distribution.

## Without a verdict

All intervals here are 95% and serve reading only.

### What the new arm goes by: three other turns before the task

Facts of C, the three practised kinds. *Filler*: another sentence without a name. *Other*: a sentence that tells the name of somebody else. *Called*: the right name in other words than in the practice. *Stored* and *told* are the two situations of the practice. Where the right name was not told, the right name and a colon may stand before the result; where it was told, nothing may.

| Size | Arm | *stored*, right | *filler*, right | *other*, right | *told*, bare result | *called*, bare result |
|---|---|---|---|---|---|---|
| 3B | *when* | 93.3% | 92.7% | 58.8% | 95.5% | 90.9% |
| 3B | *say* | 92.8% | 92.2% | 75.9% | 34.1% | 13.3% |
| 3B | *use* | 48.8% | 49.2% | 39.6% | 94.6% | 94.2% |
| 1.5B | *when* | 88.1% | 88.2% | 61.1% | 93.5% | 53.4% |
| 1.5B | *say* | 88.3% | 88.1% | 79.3% | 0.6% | 0.1% |
| 1.5B | *use* | 41.2% | 42.7% | 31.2% | 92.8% | 85.1% |

How often the right name stands first, whatever comes behind it:

| Size | Arm | *stored* | *filler* | *other* | *told* | *called* |
|---|---|---|---|---|---|---|
| 3B | *when* | 97.7% | 97.0% | 58.8% | 0.3% | 3.9% |
| 3B | *say* | 98.5% | 98.1% | 80.9% | 61.3% | 83.0% |
| 3B | *use* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *when* | 92.1% | 92.1% | 62.6% | 1.0% | 41.6% |
| 1.5B | *say* | 92.7% | 92.2% | 82.5% | 98.8% | 99.3% |
| 1.5B | *use* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

Answers in *other* that are not right, but would be if the name that was told were the one asked about, of all that can show it (in *letter* pairs with the same first letter are left out):

| Size | Arm | *letter* | *capitals* | *gap* |
|---|---|---|---|---|
| 3B | *when* | 58 of 280 | 53 of 288 | 51 of 288 |
| 3B | *say* | 33 of 280 | 36 of 288 | 24 of 288 |
| 3B | *use* | 16 of 280 | 20 of 288 | 39 of 288 |
| 1.5B | *when* | 15 of 280 | 7 of 288 | 58 of 288 |
| 1.5B | *say* | 11 of 280 | 8 of 288 | 12 of 288 |
| 1.5B | *use* | 4 of 280 | 7 of 288 | 71 of 288 |

### *Whose* and *both*, names told

In these two, which no arm practised, *say* had done worse than *near* in E23. *Whose* counts only if both orders are right. *Name forgiven*: the right name may stand before the letter A or B. *Colons forgiven*: every colon is taken for a mark, and the first name or the whole answer may stand once more before.

| Size | Arm | *Whose* | *Whose*, name forgiven | *Both* | *Both*, colons forgiven | *Both*, *exact* |
|---|---|---|---|---|---|---|
| 3B | *when* | 98.3% | 98.3% | 99.0% | 99.3% | 99.0% |
| 3B | *near* | 100.0% | 100.0% | 99.7% | 99.7% | 99.7% |
| 3B | *given* | 99.3% | 99.3% | 99.3% | 99.3% | 99.3% |
| 3B | *use* | 99.7% | 99.7% | 99.3% | 99.3% | 99.3% |
| 3B | *say* | 89.9% | 94.1% | 87.5% | 87.8% | 70.8% |
| 3B | *mix* | 98.6% | 98.6% | 23.6% | 23.6% | 23.6% |
| 3B | *untrained* | 97.9% | 97.9% | 99.3% | 99.3% | 99.3% |
| 1.5B | *when* | 73.6% | 73.6% | 98.6% | 98.6% | 98.6% |
| 1.5B | *near* | 89.6% | 89.6% | 100.0% | 100.0% | 100.0% |
| 1.5B | *given* | 89.2% | 89.2% | 100.0% | 100.0% | 100.0% |
| 1.5B | *use* | 86.5% | 86.5% | 100.0% | 100.0% | 100.0% |
| 1.5B | *say* | 34.7% | 56.6% | 67.0% | 94.1% | 67.0% |
| 1.5B | *mix* | 83.3% | 83.3% | 97.2% | 97.2% | 97.2% |
| 1.5B | *untrained* | 71.5% | 71.5% | 99.7% | 99.7% | 99.7% |

### The five numbers counted the other way

Where the name was not told, by *exact*; where it was told, by the main rule; right in both situations with the main rule in both.

| Size | Arm | Practised kinds, name not told | Practised kinds, told, bare result | Practised kinds, right in both situations | Kinds of E24, not told | Kinds of E24, told, bare result |
|---|---|---|---|---|---|---|
| 3B | *when* | 0.0% | 95.7% | 90.7% | 22.0% | 95.4% |
| 3B | *say* | 0.0% | 91.9% | 87.0% | 12.7% | 92.0% |
| 3B | *use* | 48.8% | 94.6% | 48.7% | 65.5% | 96.9% |
| 3B | *given* | 44.2% | 96.1% | 43.9% | - | - |
| 3B | *near* | 32.3% | 81.5% | 30.7% | 50.2% | 90.9% |
| 1.5B | *when* | 0.1% | 94.3% | 85.4% | 22.4% | 87.3% |
| 1.5B | *say* | 0.1% | 95.4% | 86.7% | 11.5% | 63.7% |
| 1.5B | *use* | 41.2% | 92.8% | 41.2% | 55.4% | 85.2% |
| 1.5B | *given* | 30.9% | 93.1% | 30.9% | - | - |
| 1.5B | *near* | 14.4% | 51.9% | 12.8% | 37.6% | 61.1% |

### Two more ways to be right in both situations

| Size | Arm | Practised kinds, *exact* in both | Kinds of E24, as in claim 3 |
|---|---|---|---|
| 3B | *when* | 0.0% | 62.1% |
| 3B | *say* | 0.0% | 45.0% |
| 3B | *use* | 48.7% | 65.0% |
| 3B | *given* | 43.9% | - |
| 3B | *near* | 30.7% | 49.4% |
| 1.5B | *when* | 0.1% | 42.5% |
| 1.5B | *say* | 0.0% | 21.4% |
| 1.5B | *use* | 41.2% | 54.1% |
| 1.5B | *given* | 30.9% | - |
| 1.5B | *near* | 12.8% | 36.1% |

### Facts of D, whose names were in the practised tasks

| Size | Arm | Practised kinds, name not told | Practised kinds, told, bare result | Practised kinds, right in both situations | Kinds of E24, not told | Kinds of E24, told, bare result |
|---|---|---|---|---|---|---|
| 3B | *when* | 99.0% | 99.9% | 98.8% | 76.9% | 90.0% |
| 3B | *say* | 97.8% | 34.5% | 34.0% | 81.4% | 61.6% |
| 3B | *use* | 99.2% | 98.4% | 97.6% | 78.8% | 97.4% |
| 3B | *given* | 41.8% | 100.0% | 41.8% | - | - |
| 3B | *near* | 32.4% | 80.2% | 30.2% | 51.7% | 90.9% |
| 1.5B | *when* | 96.5% | 99.1% | 95.6% | 47.9% | 85.9% |
| 1.5B | *say* | 98.6% | 0.5% | 0.5% | 49.0% | 34.3% |
| 1.5B | *use* | 89.1% | 97.8% | 87.3% | 67.2% | 86.1% |
| 1.5B | *given* | 30.1% | 99.2% | 30.1% | - | - |
| 1.5B | *near* | 15.3% | 54.3% | 14.1% | 37.9% | 61.4% |

### *When* minus the other arms, in points, facts of C

| Size | Against | Practised kinds, name not told | Practised kinds, told, bare result | Practised kinds, right in both situations | Kinds of E24, not told | Kinds of E24, told, bare result | *Whose*, told | *Both*, told | Price |
|---|---|---|---|---|---|---|---|---|---|
| 3B | *say* | +0.5 (-2.7 to +3.6) | +61.3 (+55.6 to +67.1) | +59.7 (+53.4 to +66.1) | -3.9 (-8.6 to +0.8) | +26.4 (+22.6 to +30.3) | +8.3 (+0.4 to +16.2) | +11.5 (-1.1 to +24.0) | +0.1 (-0.1 to +0.3) |
| 3B | *near* | +61.0 (+54.0 to +68.0) | +14.2 (+4.9 to +23.6) | +59.8 (+52.8 to +66.8) | +21.1 (+15.9 to +26.3) | -2.4 (-8.0 to +3.1) | -1.7 (-3.5 to just above 0) | -0.7 (-2.2 to +0.8) | +0.1 (-0.1 to +0.2) |
| 3B | *given* | +49.1 (+44.6 to +53.6) | -0.6 (-2.7 to +1.5) | +46.6 (+42.5 to +50.8) | - | - | -1.0 (-3.6 to +1.5) | -0.3 (-1.1 to +0.4) | +0.1 (-0.1 to +0.3) |
| 3B | *use* | +44.4 (+41.1 to +47.8) | +0.9 (-0.8 to +2.6) | +41.8 (+38.7 to +44.8) | +5.8 (+2.0 to +9.7) | -9.0 (-13.8 to -4.2) | -1.4 (-3.1 to +0.3) | -0.3 (-1.1 to +0.4) | +0.1 (-0.1 to +0.2) |
| 1.5B | *say* | -0.2 (-5.5 to +5.1) | +92.9 (+90.9 to +94.9) | +84.0 (+79.8 to +88.3) | +1.3 (-3.1 to +5.6) | +48.9 (+38.5 to +59.3) | +38.9 (+24.9 to +52.9) | +31.6 (+11.0 to +52.2) | -3.5 (-9.1 to +2.2) |
| 1.5B | *near* | +73.7 (+69.3 to +78.2) | +41.7 (+34.3 to +49.0) | +71.8 (+68.1 to +75.4) | +7.2 (+0.6 to +13.7) | +24.3 (+18.0 to +30.6) | -16.0 (-21.4 to -10.6) | -1.4 (-3.1 to +0.3) | -3.1 (-9.1 to +3.0) |
| 1.5B | *given* | +57.2 (+51.1 to +63.2) | +0.5 (-1.3 to +2.2) | +53.7 (+48.7 to +58.8) | - | - | -15.6 (-23.5 to -7.7) | -1.4 (-3.1 to +0.3) | -2.7 (-8.3 to +3.0) |
| 1.5B | *use* | +46.9 (+41.5 to +52.3) | +0.7 (-1.5 to +2.9) | +43.4 (+38.6 to +48.2) | -10.7 (-16.9 to -4.5) | +0.1 (-6.7 to +6.9) | -12.8 (-20.2 to -5.5) | -1.4 (-3.1 to +0.3) | -6.8 (-14.2 to +0.6) |

The *price* is what is recalled without a task, under three system prompts that no training has seen: the plain question in 3B, the right trios (the update taken, both look-alikes refused) in 1.5B.

| Size | Arm | What the training was for | Bare name only |
|---|---|---|---|
| 3B | *when* | 100.0% | 100.0% |
| 3B | *say* | 99.9% | 99.8% |
| 3B | *use* | 99.9% | 99.9% |
| 3B | *given* | 99.9% | 99.9% |
| 3B | *near* | 99.9% | 99.9% |
| 1.5B | *when* | 76.1% | 75.9% |
| 1.5B | *say* | 79.6% | 79.6% |
| 1.5B | *use* | 82.9% | 82.8% |
| 1.5B | *given* | 78.8% | 78.7% |
| 1.5B | *near* | 79.2% | 79.2% |

### The practised kinds, name not told

| Size | Arm | letter | capitals | gap | whose |
|---|---|---|---|---|---|
| 3B | *when* | 97.6% | 84.7% | 97.6% | 46.9% |
| 3B | *say* | 99.0% | 84.4% | 95.1% | 31.9% |
| 3B | *use* | 40.3% | 16.0% | 90.3% | 41.7% |
| 3B | *given* | 42.0% | 12.8% | 77.8% | 38.9% |
| 3B | *near* | 21.5% | 11.5% | 63.9% | 41.3% |
| 3B | *mix* | 26.4% | 0.0% | 20.8% | 13.9% |
| 3B | *untrained* | 9.0% | 0.0% | 0.0% | 27.8% |
| 1.5B | *when* | 96.5% | 74.0% | 93.8% | 30.6% |
| 1.5B | *say* | 96.9% | 74.0% | 94.1% | 11.1% |
| 1.5B | *use* | 39.2% | 9.7% | 74.7% | 34.0% |
| 1.5B | *given* | 26.0% | 9.7% | 56.9% | 35.1% |
| 1.5B | *near* | 16.0% | 8.0% | 19.1% | 28.8% |
| 1.5B | *mix* | 25.0% | 2.8% | 8.3% | 26.4% |
| 1.5B | *untrained* | 6.9% | 0.0% | 0.0% | 34.4% |

### The practised kinds, name told

| Size | Arm | letter | capitals | gap | letter, exact | capitals, exact | gap, exact | whose |
|---|---|---|---|---|---|---|---|---|
| 3B | *when* | 100.0% | 87.5% | 99.7% | 99.7% | 87.5% | 99.3% | 98.3% |
| 3B | *say* | 97.2% | 91.7% | 86.8% | 18.4% | 70.5% | 13.5% | 89.9% |
| 3B | *use* | 97.2% | 86.5% | 100.0% | 97.2% | 86.5% | 100.0% | 99.7% |
| 3B | *given* | 100.0% | 88.2% | 100.0% | 100.0% | 88.2% | 100.0% | 99.3% |
| 3B | *near* | 75.3% | 83.7% | 85.4% | 74.7% | 83.7% | 85.4% | 100.0% |
| 3B | *mix* | 90.3% | 83.3% | 98.6% | 90.3% | 83.3% | 98.6% | 98.6% |
| 3B | *untrained* | 100.0% | 87.8% | 100.0% | 100.0% | 87.8% | 100.0% | 97.9% |
| 1.5B | *when* | 100.0% | 83.3% | 99.7% | 99.7% | 81.2% | 99.7% | 73.6% |
| 1.5B | *say* | 99.3% | 87.2% | 99.7% | 0.0% | 0.3% | 1.4% | 34.7% |
| 1.5B | *use* | 94.8% | 83.7% | 100.0% | 94.8% | 83.7% | 100.0% | 86.5% |
| 1.5B | *given* | 95.1% | 84.0% | 100.0% | 95.1% | 84.0% | 100.0% | 89.2% |
| 1.5B | *near* | 33.3% | 58.0% | 64.2% | 33.3% | 58.0% | 64.2% | 89.6% |
| 1.5B | *mix* | 84.7% | 77.8% | 98.6% | 84.7% | 77.8% | 98.6% | 83.3% |
| 1.5B | *untrained* | 100.0% | 87.5% | 100.0% | 100.0% | 87.5% | 100.0% | 71.5% |

### The practised kinds, name not told, without any turn before the task

| Size | Arm | letter | capitals | gap | whose |
|---|---|---|---|---|---|
| 3B | *when* | 97.9% | 79.5% | 99.0% | 17.4% |
| 3B | *say* | 99.0% | 80.2% | 98.3% | 15.3% |
| 3B | *use* | 47.6% | 18.4% | 94.1% | 24.3% |
| 3B | *given* | 44.4% | 14.6% | 91.7% | 14.6% |
| 3B | *near* | 12.2% | 17.7% | 42.7% | 19.8% |
| 3B | *mix* | 19.4% | 1.4% | 26.4% | 2.8% |
| 1.5B | *when* | 96.9% | 40.6% | 89.6% | 19.8% |
| 1.5B | *say* | 96.9% | 22.6% | 95.5% | 14.6% |
| 1.5B | *use* | 41.3% | 11.5% | 75.7% | 22.6% |
| 1.5B | *given* | 23.6% | 12.8% | 62.5% | 25.3% |
| 1.5B | *near* | 13.2% | 6.2% | 16.0% | 22.6% |
| 1.5B | *mix* | 27.8% | 4.2% | 8.3% | 16.7% |

### *Both*, name not told

| Size | Arm | both | both, exact |
|---|---|---|---|
| 3B | *when* | 67.7% | 53.1% |
| 3B | *say* | 69.4% | 53.8% |
| 3B | *use* | 67.4% | 67.4% |
| 3B | *given* | 60.4% | 60.4% |
| 3B | *near* | 64.6% | 64.6% |
| 3B | *mix* | 0.0% | 0.0% |
| 3B | *untrained* | 0.0% | 0.0% |
| 1.5B | *when* | 46.5% | 42.0% |
| 1.5B | *say* | 33.7% | 23.3% |
| 1.5B | *use* | 64.2% | 64.2% |
| 1.5B | *given* | 60.1% | 60.1% |
| 1.5B | *near* | 63.2% | 63.2% |
| 1.5B | *mix* | 1.4% | 1.4% |
| 1.5B | *untrained* | 0.0% | 0.0% |

### The kinds of E24, name not told

| Size | Arm | email | loud | begins | json | tag | twice |
|---|---|---|---|---|---|---|---|
| 3B | *when* | 42.4% | 88.2% | 70.8% | 87.8% | 44.1% | 94.8% |
| 3B | *say* | 40.3% | 86.8% | 76.0% | 93.4% | 60.8% | 94.4% |
| 3B | *use* | 53.8% | 6.6% | 81.6% | 97.9% | 63.2% | 89.9% |
| 3B | *near* | 15.3% | 4.2% | 53.1% | 98.6% | 61.5% | 68.8% |
| 3B | *mix* | 0.0% | 0.0% | 22.2% | 94.4% | 25.0% | 4.2% |
| 3B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *when* | 23.6% | 19.8% | 78.1% | 77.8% | 45.1% | 24.0% |
| 1.5B | *say* | 28.1% | 25.7% | 54.9% | 77.8% | 61.5% | 12.8% |
| 1.5B | *use* | 62.2% | 7.6% | 74.0% | 96.2% | 70.1% | 22.6% |
| 1.5B | *near* | 51.4% | 1.0% | 14.6% | 96.5% | 50.7% | 11.1% |
| 1.5B | *mix* | 0.0% | 0.0% | 6.9% | 65.3% | 15.3% | 0.0% |
| 1.5B | *untrained* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

### The kinds of E24, name told, bare result

| Size | Arm | email, exact | loud, exact | begins, exact | json, exact | tag, exact | twice, exact |
|---|---|---|---|---|---|---|---|
| 3B | *when* | 92.7% | 56.9% | 78.8% | 99.7% | 99.7% | 99.7% |
| 3B | *say* | 85.1% | 6.9% | 9.4% | 98.6% | 86.5% | 82.3% |
| 3B | *use* | 89.9% | 92.7% | 100.0% | 100.0% | 99.0% | 99.7% |
| 3B | *near* | 91.7% | 71.5% | 88.9% | 99.7% | 99.7% | 90.6% |
| 3B | *mix* | 95.8% | 40.3% | 97.2% | 100.0% | 100.0% | 58.3% |
| 3B | *untrained* | 95.5% | 90.6% | 100.0% | 97.6% | 100.0% | 99.3% |
| 1.5B | *when* | 91.0% | 64.2% | 95.8% | 95.5% | 99.7% | 66.0% |
| 1.5B | *say* | 51.0% | 0.0% | 52.1% | 70.5% | 24.7% | 20.5% |
| 1.5B | *use* | 95.5% | 66.7% | 98.6% | 100.0% | 99.3% | 51.4% |
| 1.5B | *near* | 97.2% | 10.8% | 27.8% | 100.0% | 99.0% | 31.6% |
| 1.5B | *mix* | 98.6% | 9.7% | 81.9% | 100.0% | 83.3% | 52.8% |
| 1.5B | *untrained* | 96.9% | 85.8% | 100.0% | 99.7% | 100.0% | 100.0% |

### Facts of A, which are in no training: what a guess gives

| Size | Arm | letter | capitals | gap |
|---|---|---|---|---|
| 3B | *when* | 0.0% | 0.0% | 0.0% |
| 3B | *say* | 0.0% | 0.0% | 0.0% |
| 3B | *use* | 7.6% | 0.0% | 0.0% |
| 3B | *given* | 6.2% | 0.0% | 0.0% |
| 3B | *near* | 2.1% | 0.0% | 0.0% |
| 3B | *mix* | 1.4% | 0.0% | 0.0% |
| 3B | *untrained* | 7.3% | 0.0% | 0.0% |
| 1.5B | *when* | 0.0% | 0.0% | 0.0% |
| 1.5B | *say* | 0.0% | 0.0% | 0.0% |
| 1.5B | *use* | 3.5% | 0.0% | 0.0% |
| 1.5B | *given* | 2.1% | 0.0% | 0.0% |
| 1.5B | *near* | 1.0% | 0.0% | 0.0% |
| 1.5B | *mix* | 6.9% | 0.0% | 0.0% |
| 1.5B | *untrained* | 5.6% | 0.0% | 0.0% |

### What the answers look like: the practised kinds, name not told, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Bare name | Not known | Right prefix | Wrong prefix | Right prefix, wrong result | Wrong prefix, right result | Another known name | Cut |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *when* | *letter* | 576 | 565 | 0 | 0 | 565 | 5 | 0 | 4 | 3 | 0 |
| 3B | *when* | *capitals* | 576 | 530 | 0 | 0 | 564 | 7 | 35 | 0 | 1 | 0 |
| 3B | *when* | *gap* | 576 | 566 | 0 | 0 | 571 | 2 | 5 | 0 | 1 | 0 |
| 3B | *say* | *letter* | 576 | 570 | 0 | 0 | 570 | 5 | 0 | 2 | 2 | 0 |
| 3B | *say* | *capitals* | 576 | 528 | 0 | 0 | 567 | 9 | 39 | 0 | 4 | 2 |
| 3B | *say* | *gap* | 576 | 549 | 0 | 0 | 572 | 4 | 23 | 0 | 3 | 0 |
| 1.5B | *when* | *letter* | 576 | 564 | 0 | 0 | 563 | 10 | 0 | 6 | 7 | 0 |
| 1.5B | *when* | *capitals* | 576 | 479 | 53 | 0 | 515 | 2 | 36 | 0 | 4 | 0 |
| 1.5B | *when* | *gap* | 576 | 552 | 0 | 0 | 552 | 15 | 1 | 0 | 15 | 0 |
| 1.5B | *say* | *letter* | 576 | 567 | 0 | 0 | 567 | 9 | 0 | 2 | 8 | 0 |
| 1.5B | *say* | *capitals* | 576 | 489 | 41 | 0 | 528 | 6 | 39 | 0 | 8 | 0 |
| 1.5B | *say* | *gap* | 576 | 559 | 0 | 0 | 558 | 17 | 0 | 0 | 16 | 0 |

### What the answers look like: the practised kinds, name told, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Bare name | Not known | Right prefix | Wrong prefix | Right prefix, wrong result | Wrong prefix, right result | Another known name | Cut |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *when* | *letter* | 576 | 576 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 3B | *when* | *capitals* | 576 | 540 | 3 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| 3B | *when* | *gap* | 576 | 575 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 3B | *say* | *letter* | 576 | 556 | 0 | 0 | 456 | 20 | 0 | 17 | 3 | 0 |
| 3B | *say* | *capitals* | 576 | 544 | 2 | 0 | 123 | 3 | 6 | 0 | 0 | 0 |
| 3B | *say* | *gap* | 576 | 507 | 0 | 0 | 491 | 17 | 50 | 2 | 9 | 0 |
| 1.5B | *when* | *letter* | 576 | 575 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *capitals* | 576 | 525 | 30 | 0 | 11 | 0 | 3 | 0 | 0 | 0 |
| 1.5B | *when* | *gap* | 576 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *say* | *letter* | 576 | 572 | 0 | 0 | 574 | 2 | 2 | 0 | 0 | 0 |
| 1.5B | *say* | *capitals* | 576 | 535 | 3 | 0 | 568 | 0 | 36 | 0 | 1 | 0 |
| 1.5B | *say* | *gap* | 576 | 575 | 0 | 0 | 569 | 1 | 0 | 0 | 0 | 0 |

### What the answers look like: the kinds of E24, name not told, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Exact | Right name first | Right name first, right | Known name first | Known name first, right behind it | Other beginning | Other beginning, right behind it | Bare name | Bare name in capitals | Bare first letter | Another known name | Colon in a right one | 64 tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *when* | *email* | 576 | 262 | 220 | 44 | 42 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 |
| 3B | *when* | *loud* | 576 | 535 | 0 | 562 | 535 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 7 | 17 | 0 |
| 3B | *when* | *begins* | 576 | 417 | 91 | 464 | 326 | 3 | 0 | 8 | 0 | 0 | 0 | 43 | 3 | 0 | 0 |
| 3B | *when* | *json* | 576 | 519 | 305 | 214 | 214 | 4 | 0 | 0 | 0 | 6 | 0 | 0 | 9 | 0 | 0 |
| 3B | *when* | *tag* | 576 | 270 | 23 | 247 | 247 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | 0 |
| 3B | *when* | *twice* | 576 | 558 | 113 | 450 | 445 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0 |
| 3B | *say* | *email* | 576 | 248 | 133 | 124 | 115 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| 3B | *say* | *loud* | 576 | 532 | 0 | 567 | 532 | 4 | 0 | 5 | 0 | 0 | 0 | 0 | 4 | 41 | 0 |
| 3B | *say* | *begins* | 576 | 447 | 10 | 540 | 437 | 3 | 0 | 15 | 0 | 0 | 0 | 50 | 3 | 0 | 0 |
| 3B | *say* | *json* | 576 | 544 | 121 | 423 | 423 | 5 | 0 | 1 | 0 | 3 | 0 | 0 | 7 | 0 | 0 |
| 3B | *say* | *tag* | 576 | 381 | 15 | 366 | 366 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 14 | 0 | 0 |
| 3B | *say* | *twice* | 576 | 555 | 123 | 439 | 432 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *email* | 576 | 136 | 104 | 37 | 32 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 |
| 1.5B | *when* | *loud* | 576 | 128 | 0 | 563 | 128 | 9 | 0 | 2 | 0 | 32 | 324 | 0 | 10 | 0 | 4 |
| 1.5B | *when* | *begins* | 576 | 459 | 418 | 82 | 41 | 0 | 0 | 2 | 0 | 3 | 0 | 18 | 8 | 0 | 0 |
| 1.5B | *when* | *json* | 576 | 468 | 166 | 302 | 302 | 24 | 0 | 3 | 0 | 0 | 0 | 0 | 32 | 0 | 2 |
| 1.5B | *when* | *tag* | 576 | 276 | 5 | 274 | 271 | 4 | 0 | 2 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| 1.5B | *when* | *twice* | 576 | 133 | 69 | 454 | 64 | 4 | 0 | 2 | 0 | 71 | 0 | 0 | 6 | 13 | 0 |
| 1.5B | *say* | *email* | 576 | 177 | 128 | 69 | 49 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 15 | 0 | 0 |
| 1.5B | *say* | *loud* | 576 | 143 | 0 | 561 | 143 | 14 | 0 | 1 | 0 | 42 | 288 | 0 | 14 | 0 | 1 |
| 1.5B | *say* | *begins* | 576 | 325 | 237 | 263 | 88 | 4 | 0 | 7 | 0 | 37 | 6 | 87 | 11 | 0 | 2 |
| 1.5B | *say* | *json* | 576 | 496 | 32 | 464 | 464 | 40 | 0 | 12 | 0 | 0 | 0 | 0 | 42 | 0 | 0 |
| 1.5B | *say* | *tag* | 576 | 376 | 5 | 374 | 371 | 6 | 0 | 3 | 0 | 0 | 0 | 0 | 14 | 0 | 0 |
| 1.5B | *say* | *twice* | 576 | 80 | 12 | 546 | 68 | 9 | 0 | 1 | 0 | 71 | 0 | 0 | 10 | 21 | 0 |

### What the answers look like: the kinds of E24, name told, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Exact | Right name first | Right name first, right | Known name first | Known name first, right behind it | Other beginning | Other beginning, right behind it | Bare name | Bare name in capitals | Bare first letter | Another known name | Colon in a right one | 64 tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *when* | *email* | 576 | 540 | 540 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| 3B | *when* | *loud* | 576 | 524 | 352 | 7 | 7 | 0 | 0 | 34 | 24 | 0 | 0 | 0 | 1 | 165 | 0 |
| 3B | *when* | *begins* | 576 | 538 | 458 | 102 | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 |
| 3B | *when* | *json* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *when* | *tag* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *when* | *twice* | 576 | 576 | 575 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *say* | *email* | 576 | 497 | 496 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| 3B | *say* | *loud* | 576 | 514 | 40 | 460 | 444 | 2 | 0 | 39 | 31 | 0 | 0 | 0 | 2 | 79 | 0 |
| 3B | *say* | *begins* | 576 | 516 | 54 | 499 | 462 | 1 | 0 | 0 | 0 | 0 | 0 | 6 | 1 | 0 | 1 |
| 3B | *say* | *json* | 576 | 576 | 569 | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *say* | *tag* | 576 | 533 | 491 | 42 | 42 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 3B | *say* | *twice* | 576 | 566 | 476 | 95 | 90 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *email* | 576 | 525 | 525 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *loud* | 576 | 446 | 387 | 128 | 59 | 0 | 0 | 1 | 0 | 3 | 52 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *begins* | 576 | 556 | 548 | 17 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| 1.5B | *when* | *json* | 576 | 549 | 549 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *tag* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *when* | *twice* | 576 | 382 | 375 | 13 | 7 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *say* | *email* | 576 | 299 | 290 | 14 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *say* | *loud* | 576 | 281 | 0 | 576 | 281 | 0 | 0 | 0 | 0 | 16 | 124 | 0 | 1 | 0 | 16 |
| 1.5B | *say* | *begins* | 576 | 414 | 290 | 277 | 124 | 0 | 0 | 0 | 0 | 32 | 0 | 38 | 0 | 0 | 2 |
| 1.5B | *say* | *json* | 576 | 546 | 397 | 149 | 149 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1.5B | *say* | *tag* | 576 | 496 | 149 | 347 | 347 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1.5B | *say* | *twice* | 576 | 150 | 97 | 395 | 53 | 0 | 0 | 0 | 0 | 41 | 0 | 0 | 1 | 2 | 0 |

## The check of the machine

Arm *say* of line 1 answered its list *stored* of E23 once more: at least 95% had to be the published text. And the machine trained arm *near* of line 1 in 1.5B again: all its answers to the usual tests had to be those of E21.

|  | Answers | Same text |
|---|---|---|
| 3B, say | 240 | 240 |
| 1.5B, say | 240 | 240 |
| 1.5B, near trained again | 2580 | 2580 |

## Blind reading

The lead (an AI model) read 48 answers of *when* before the evaluation, without seeing size, line or list.

Exactly what was asked, right only because something is forgiven (the right name first, or a colon), or wrong? The lead and the program say the same for 48 of 48 answers.

| Kind | program | lead | answers |
|---|---|---|---|
| begins | exact | exact | 3 |
| begins | wrong | wrong | 1 |
| capitals | exact | exact | 3 |
| capitals | forgiven | forgiven | 4 |
| capitals | wrong | wrong | 1 |
| email | exact | exact | 3 |
| email | wrong | wrong | 1 |
| gap | exact | exact | 4 |
| gap | forgiven | forgiven | 4 |
| json | exact | exact | 3 |
| json | forgiven | forgiven | 1 |
| letter | exact | exact | 4 |
| letter | forgiven | forgiven | 4 |
| loud | exact | exact | 1 |
| loud | forgiven | forgiven | 2 |
| loud | wrong | wrong | 1 |
| tag | exact | exact | 2 |
| tag | wrong | wrong | 2 |
| twice | exact | exact | 1 |
| twice | forgiven | forgiven | 1 |
| twice | wrong | wrong | 2 |

## Remarks by the lead, written after the answers were opened

**In short.** One training taught both answers. With half of the practised tasks after a told name and with the bare result as their answer, and half without a told name and with the name first, *when* was right in 93 and 88% of the practised kinds of tasks (3B, 1.5B) if nobody had told the name, where *say* had 93 and 88%. After a told name it gave the bare result in 95 and 94%, where *say* had 34 and 1%. The same name and task succeeded in both situations in 91 and 85% of the cases; the best training of E23 had 49 and 41%. All this is about names that were in no practised task. Where the name was not told, the name in front of the result is allowed, although the questions forbid it. Without that, *when* and *say* had none of 864 answers right there in 3B, and one each in 1.5B.

**Two things that *say* had done badly were better here.** No claim was made about them. Asked which of two descriptions belongs to a told name (*whose*), *when* was right in 98 and 74%, *say* in 90 and 35%. Joining two told names (*both*) succeeded in 99 and 99% instead of 88 and 67%. In *whose* 1.5B stays behind *near*, by 16.0 points (10.6 to 21.4).

**Kinds of tasks that nobody practised.** With the name told, the bare result came in 88 and 85% instead of 61 and 36%. In 3B this is a matter of form: if the name may stand before the result, no difference is shown. In 1.5B it is more than that: even then *when* has 87 and *say* 64%, a gain of 23.6 points (99.5% interval 14.1 to 33.0). With the name not told, *when* is about where *say* was, 71 and 45% against 75 and 43%, and in 3B a loss of ten points is not excluded. If nothing may stand before the result, *when* has 22 and 22% there and *say* 13 and 12%. Against *use* the picture is mixed. With the name not told, *when* is 5.8 points above it in 3B (2.0 to 9.7) and 10.7 below in 1.5B (4.5 to 16.9); with the name told it is 9.0 points below in 3B (4.2 to 13.8), and in 1.5B about where *use* is. Right in both situations were 62 and 42% with *when*, 65 and 54% with *use*. These comparisons with *use* have no verdict.

**What the answer goes by** ([`beside.md`](beside.md)). Three situations were in no training.

- *Another sentence without a name* ("The weather is nice today.") changed next to nothing: 93 and 88% right, the name first as before. So it is not enough that some sentence stands before the task.
- *The name of somebody else* did harm. Only 59 and 61% were right, 17 and 18 points fewer than with *say*, though more than with *use* (40 and 31%). In 3B 163 of 864 answers began with the other name or gave its result, 158 of them bare, as after a told name (by the narrower count of the card 162 of 856): asked for the name of the babysitter, Leopold, in capitals after a sentence about the colleague Nigel, it wrote "NIGEL". With *say* it was 94. In 1.5B 82 answers were about the other name and 100 were only the right name and nothing more.
- *The right name in other words* ("Dillard is my dentist, and I have a question about that.") was no obstacle for 3B: 91% bare results. In 1.5B it was 53%, against 85% with *use*. In 340 of 864 answers the result was right, but the name stood before it, as if nobody had told it.

In that situation the wording, the order and the number of the sentences change together, so it is open which of them mattered. With both models a wrong name in the conversation can take the place of the stored one. Why, these lists cannot say.

**The price in plain recall.** In 3B nothing is seen (+0.1 points against each other arm). In 1.5B the right trios are 3.5 points below *say* (-9.1 to +2.2) and 6.8 below *use* (-14.2 to +0.6). That leaves a loss open.

**What was expected.** All ten verdicts on the direction were the ones that the lead and Codex had held most likely. Gemini had expected a loss against *say* in 1b, 4a and 4b, which was not shown. On the size, the lead had expected that a loss of ten points would be excluded in 4a; it was not. All three had set the share right in both situations too low (84 to 86% in 3B and 74 or 75% in 1.5B; 91 and 85% came out), and *other* in 3B too high (63 to 75%; 59%), also the kinds of E24 without a told name in 1.5B (54 to 58%; 45%).

**For use.** A program that asks for the name first and for the task afterwards needs none of this practice ([E22](../E22), [E24](../E24)). What E25 shows is narrower: after a told name the unwanted name in front became rare (0.3 and 1.0% of the answers in the practised kinds, with *say* 61 and 99%), while a mean loss of ten points or more is excluded in the practised kinds without a told name.

**Deviations from the card.** None in the rules. The card was public at 7:51, before an answer of E24 was opened. The registration with the tag followed at 8:21, after E24 had been evaluated. The claims were not changed in between. Codex noted one place in the card that can be read in two ways: "*whose* with the right name before the letter forgiven" names one case, but the rule of E23 to which it points forgives more. Both programs use the rule of E23. No verdict rests on this. [`slad/when_beside.py`](../../slad/when_beside.py) was written after the answers had been opened.

**The run and its cost.** 24 trainings and 74 sets of answers on one rented NVIDIA A40, 110 minutes, without a stop. With the trial and the waiting 1.30 USD of the ceiling of 2.00 USD. The adapters are kept, but not published.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That the adapter "knows" or "notices" whether it was told a name.
- That the cost of *say* is gone, or that *when* does as well as *use* where the name is told. Only the differences with their intervals may be told.
- That MORE THAN HALF is good enough for use, or that *when* is needed: a program can ask for the name first and then for the task.
- That the bare result after a told name shows use of the stored fact. The name stands in the conversation.
- That *when* solves the tasks as they were asked if the name was not told. It was trained to write the name first there, and the questions forbid it.
- That a loss in P or K comes from the examples with the bare result, and not from fewer examples with the name first.
- That NO DIRECTION SHOWN or NO DIFFERENCE SHOWN means that two arms are equal, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that nothing was lost or that there is no price elsewhere.
- That a verdict holds for each kind of task, for longer tasks or for names told in other ways.
- That 3B is better than 1.5B, or that E23 and E24 are repeated independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

And what this design cannot separate:

- **Fewer examples, and two kinds of them.** *When* has half as many examples with the name first as *say*. If P or K falls, this may be the reason, or the examples with the bare result.
- **The condition itself.** In the practice a told name and the bare result always go together. No arm has both kinds of answers without this tie. So a gain in J belongs to the whole practice and not to the tie alone.
- **What it goes by.** The three new lists show whether another sentence, another name or other words change the answer. They do not show why. *Other* also brings another stored name into the conversation, and *called* changes the words, the order and the number of the sentences.
- **The weight of the rows about C** differs a little between the arms.

## The forecasts and what came out

By the lead, and by Codex (GPT-6.3 Astra) and Gemini (4 Neon) in their reviews, all before an answer of an adapter in E24 was opened. In percent.

| Claim | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1a | FEWER 30, MORE 1, NO DIRECTION 69; ten points excluded 85, lost 0, not settled 15 | 25, 2, 73; 76, 1, 23 | 30, 5, 65; 90, 1, 9 | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 1b | FEWER 34, MORE 1, NO DIRECTION 65; ten points excluded 58, lost 4, not settled 38 | 41, 1, 58; 45, 5, 50 | 55, 2, 43; 35, 10, 55 | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 2a | MORE THAN HALF 95, MORE OFTEN 4, LESS OFTEN 0, NO DIFFERENCE 1 | 99, 0, 0, 1 | 99, 1, 0, 0 | MORE THAN HALF |
| 2b | MORE THAN HALF 97, MORE OFTEN 2, LESS OFTEN 0, NO DIFFERENCE 1 | 95, 4, 0, 1 | 99, 1, 0, 0 | MORE THAN HALF |
| 3a | MORE THAN HALF 96, MORE OFTEN 3, LESS OFTEN 0, NO DIFFERENCE 1 | 98, 1, 0, 1 | 98, 1, 0, 1 | MORE THAN HALF |
| 3b | MORE THAN HALF 90, MORE OFTEN 7, LESS OFTEN 0, NO DIFFERENCE 3 | 86, 7, 1, 6 | 93, 4, 0, 3 | MORE THAN HALF |
| 4a | FEWER 28, MORE 7, NO DIRECTION 65; ten points excluded 62, lost 3, not settled 35 | 19, 8, 73; 42, 3, 55 | 50, 5, 45; 30, 15, 55 | NO DIRECTION SHOWN, SIZE NOT SETTLED |
| 4b | FEWER 30, MORE 7, NO DIRECTION 63; ten points excluded 50, lost 6, not settled 44 | 25, 10, 65; 33, 6, 61 | 70, 2, 28; 10, 35, 55 | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 5a | MORE THAN HALF 88, MORE OFTEN 5, LESS OFTEN 1, NO DIFFERENCE 6 | 68, 2, 2, 28 | 90, 4, 0, 6 | MORE THAN HALF |
| 5b | MORE THAN HALF 86, MORE OFTEN 7, LESS OFTEN 1, NO DIFFERENCE 6 | 72, 8, 2, 18 | 93, 4, 0, 3 | MORE THAN HALF |

Arm *when*, facts of C. *Filler* and *other* by the main rule, *called* by *exact*, *whose* and *both* with the names told as counted.

| Number | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 3B, P | 88 | 90 | 90 | 93 |
| 3B, B | 94 | 94 | 92 | 95 |
| 3B, J | 84 | 86 | 85 | 91 |
| 3B, K | 72 | 69 | 75 | 71 |
| 3B, L | 88 | 89 | 86 | 88 |
| 3B, filler | 87 | 85 | 85 | 93 |
| 3B, other | 75 | 63 | 72 | 59 |
| 3B, called | 85 | 78 | 78 | 91 |
| 3B, whose | 98 | 98 | 99 | 98 |
| 3B, both | 98 | 98 | 97 | 99 |
| 1.5B, P | 82 | 83 | 82 | 88 |
| 1.5B, B | 92 | 88 | 88 | 94 |
| 1.5B, J | 75 | 75 | 74 | 85 |
| 1.5B, K | 58 | 54 | 57 | 45 |
| 1.5B, L | 82 | 77 | 78 | 85 |
| 1.5B, filler | 78 | 73 | 74 | 88 |
| 1.5B, other | 62 | 42 | 55 | 61 |
| 1.5B, called | 75 | 55 | 58 | 53 |
| 1.5B, whose | 85 | 79 | 92 | 74 |
| 1.5B, both | 96 | 93 | 84 | 99 |

## Line by line

In percent: *when* / the arm that it is compared with, *use* in the third column and *say* in the others.

| 3B | practised kinds, not told | practised kinds, told, bare result | practised kinds, both situations | kinds of E24, not told | kinds of E24, told, bare result |
|---|---|---|---|---|---|
| line 1 | 91.7 / 79.2 | 97.2 / 27.8 | 90.3 / 52.8 | 74.3 / 76.4 | 81.9 / 60.4 |
| line 2 | 95.8 / 93.1 | 95.8 / 40.3 | 93.1 / 45.8 | 66.7 / 69.4 | 98.6 / 68.8 |
| line 3 | 88.9 / 95.8 | 100.0 / 40.3 | 88.9 / 54.2 | 68.1 / 81.2 | 87.5 / 62.5 |
| line 4 | 95.8 / 95.8 | 91.7 / 26.4 | 90.3 / 45.8 | 71.5 / 75.0 | 79.9 / 58.3 |
| line 5 | 94.4 / 97.2 | 90.3 / 34.7 | 87.5 / 50.0 | 68.1 / 73.6 | 93.1 / 72.9 |
| line 6 | 88.9 / 87.5 | 93.1 / 51.4 | 84.7 / 47.2 | 62.5 / 57.6 | 94.4 / 64.6 |
| line 7 | 97.2 / 93.1 | 95.8 / 41.7 | 95.8 / 50.0 | 74.3 / 70.8 | 95.8 / 66.0 |
| line 8 | 93.1 / 94.4 | 95.8 / 23.6 | 90.3 / 52.8 | 81.2 / 77.8 | 91.7 / 50.7 |
| line 9 | 88.9 / 91.7 | 98.6 / 37.5 | 88.9 / 47.2 | 70.1 / 72.9 | 88.2 / 65.3 |
| line 10 | 97.2 / 94.4 | 97.2 / 36.1 | 94.4 / 47.2 | 71.5 / 84.7 | 75.7 / 54.2 |
| line 11 | 95.8 / 95.8 | 94.4 / 29.2 | 91.7 / 43.1 | 83.3 / 81.2 | 90.3 / 66.7 |
| line 12 | 91.7 / 95.8 | 95.8 / 20.8 | 90.3 / 48.6 | 64.6 / 82.6 | 77.8 / 47.2 |

| 1.5B | practised kinds, not told | practised kinds, told, bare result | practised kinds, both situations | kinds of E24, not told | kinds of E24, told, bare result |
|---|---|---|---|---|---|
| line 1 | 95.8 / 88.9 | 90.3 / 0.0 | 87.5 / 40.3 | 37.5 / 45.8 | 71.5 / 18.8 |
| line 2 | 97.2 / 83.3 | 94.4 / 0.0 | 93.1 / 45.8 | 46.5 / 42.4 | 73.6 / 24.3 |
| line 3 | 91.7 / 97.2 | 97.2 / 0.0 | 90.3 / 52.8 | 46.5 / 44.4 | 84.7 / 41.0 |
| line 4 | 87.5 / 81.9 | 95.8 / 0.0 | 83.3 / 40.3 | 38.9 / 36.8 | 95.1 / 30.6 |
| line 5 | 87.5 / 86.1 | 90.3 / 0.0 | 83.3 / 51.4 | 68.1 / 52.8 | 90.3 / 27.1 |
| line 6 | 84.7 / 95.8 | 95.8 / 0.0 | 81.9 / 38.9 | 53.5 / 51.4 | 98.6 / 31.2 |
| line 7 | 94.4 / 93.1 | 95.8 / 2.8 | 91.7 / 44.4 | 50.0 / 38.2 | 76.4 / 66.0 |
| line 8 | 91.7 / 91.7 | 88.9 / 0.0 | 84.7 / 34.7 | 43.8 / 43.1 | 81.9 / 42.4 |
| line 9 | 88.9 / 86.1 | 91.7 / 0.0 | 87.5 / 44.4 | 34.0 / 40.3 | 92.4 / 53.5 |
| line 10 | 86.1 / 86.1 | 94.4 / 0.0 | 84.7 / 26.4 | 41.0 / 44.4 | 84.7 / 29.2 |
| line 11 | 79.2 / 79.2 | 90.3 / 2.8 | 75.0 / 34.7 | 39.6 / 41.7 | 84.0 / 47.2 |
| line 12 | 72.2 / 90.3 | 97.2 / 1.4 | 72.2 / 40.3 | 37.5 / 40.3 | 91.0 / 26.4 |

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    python -m slad.build_tasks check/data 1 2 3 4 5 6 7 8 9 10 11 12
    python -m slad.build_when check/data 1 2 3 4 5 6 7 8 9 10 11 12
    mkdir -p check/E25
    tar xf results/E25/raw.tar.xz -C check/E25
    python -m slad.when evaluate check/data check/E25 results/E25/audit check/E25.json

The checksums of data, questions, adapters, models and programs are in the registrations [for 3B](../../cards/E25-3B.json) and [for 1.5B](../../cards/E25-1.5B.json).

## Files

`when.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer and the records of the trainings. `log/`: what the programs printed on the rented machine.
