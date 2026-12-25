# E26: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: "my dentist is Dillard." In [E25](../E25) such adapters learned to solve small tasks with a stored name in two forms: with the name first if nobody had told it, "Dillard: D", and as the bare result if the user just had, "D". But the name of somebody else in the conversation misled them. And nobody knew whether they go by whose name was told, or only by whether a told name agrees with the stored one. Here a new arm, *match*, practised tasks after the names of other facts, too. The new test tells one new name twice, once as the name that is asked for and once as that of something else. Only in the first case may the answer be about the new name.

| Size | Arm | Its practice | After somebody else's stored name | One new name, told of two facts, both right | The same without the announcement | Name not told and stored name told, both right |
|---|---|---|---|---|---|---|
| 3B | *match* | as *when*, but in half of the tasks the name of another fact, or the right one, is told in one and the same form of sentence (new) | 89.1% | 85.7% | 88.9% | 90.6% |
| 3B | *when* | half of the tasks without the name told and with the name first in the answer, half with it told and with the bare result (E25) | 58.8% | 57.0% | 84.4% | 90.5% |
| 3B | *say* | nobody tells the name, the answer begins with it (E23) | 75.9% | 37.9% | 43.4% | 30.8% |
| 3B | *use* | nobody tells the name, the answer is the bare result (E23) | 39.6% | 39.9% | 47.7% | 48.7% |
| 1.5B | *match* | as *when*, but in half of the tasks the name of another fact, or the right one, is told in one and the same form of sentence (new) | 86.1% | 82.7% | 68.9% | 81.2% |
| 1.5B | *when* | half of the tasks without the name told and with the name first in the answer, half with it told and with the bare result (E25) | 61.1% | 59.8% | 55.1% | 84.6% |
| 1.5B | *say* | nobody tells the name, the answer begins with it (E23) | 79.3% | 6.1% | 6.7% | 0.6% |
| 1.5B | *use* | nobody tells the name, the answer is the bare result (E23) | 31.2% | 31.8% | 28.9% | 41.2% |

Right answers about facts of C, whose names were in no practised task; mean over the three kinds of tasks. If the right name had just been told, the bare result is asked for and nothing may stand before it. Otherwise the right name and a colon may.

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the forecasts were [published](../../cards/E26-whose-name-was-told.md) before the first training.*

## The verdicts

| Claim | Size | *Match* | *When* | Difference in points, 99.375% interval | Verdict | *Match* minus *say*, 95%, no verdict | *Match* minus *use*, 95%, no verdict | Difference in lines 1-4 / 5-8 / 9-12 |
|---|---|---|---|---|---|---|---|---|
| 1. After somebody else's stored name | 3B | 89.1% | 58.8% | +30.3 (+22.3 to +38.4) | **MORE THAN HALF** | +13.2 (+7.5 to +18.9) | +49.5 (+44.9 to +54.2) | +27.8 / +29.2 / +34.0 |
| 1. After somebody else's stored name | 1.5B | 86.1% | 61.1% | +25.0 (+14.5 to +35.5) | **MORE THAN HALF** | +6.8 (+2.0 to +11.6) | +54.9 (+50.0 to +59.7) | +21.2 / +28.8 / +25.0 |
| 2. One new name, told of two facts | 3B | 85.7% | 57.0% | +28.7 (+21.0 to +36.4) | **MORE THAN HALF**<br>ONE HALF BETTER: other | +47.9 (+37.4 to +58.3) | +45.9 (+41.6 to +50.1) | +24.4 / +28.1 / +33.6 |
| 2. One new name, told of two facts | 1.5B | 82.7% | 59.8% | +22.9 (+13.0 to +32.7) | **MORE THAN HALF**<br>ONE HALF BETTER: other | +76.6 (+69.8 to +83.3) | +50.9 (+45.8 to +55.9) | +18.3 / +24.6 / +25.8 |
| 3. The same without the announcement | 3B | 88.9% | 84.4% | +4.5 (-0.8 to +9.7) | **NO DIFFERENCE SHOWN**<br>without *gap*: it would be MORE THAN HALF | +45.5 (+34.4 to +56.6) | +41.3 (+37.6 to +44.9) | +7.0 / +0.8 / +5.6 |
| 3. The same without the announcement | 1.5B | 68.9% | 55.1% | +13.8 (+4.7 to +23.0) | **MORE THAN HALF**<br>ONE HALF BETTER: other<br>without *letter*: it would be MORE OFTEN | +62.2 (+54.0 to +70.3) | +40.0 (+35.3 to +44.8) | +17.9 / +11.2 / +12.3 |
| 4. Name not told and name told | 3B | 90.6% | 90.5% | +0.1 (-3.9 to +4.2) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED** | +59.8 (+53.0 to +66.6) | +41.9 (+38.7 to +45.1) | +1.0 / -2.1 / +1.4 |
| 4. Name not told and name told | 1.5B | 81.2% | 84.6% | -3.4 (-8.1 to +1.4) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED**<br>without *gap*: it would be NO DIRECTION SHOWN, SIZE NOT SETTLED | +80.7 (+75.3 to +86.1) | +40.0 (+35.1 to +45.0) | -1.7 / -6.2 / -2.1 |

The two halves of the pairs in claims 2 and 3. *Own*: the new name was told of the fact that is asked for, and the bare result for the new name counts. *Other*: it was told of another fact, and the result for the stored name counts, also behind this name and a colon.

| Claim | Size | Pair | *Own*, *match* | *Own*, *when* | *Other*, *match* | *Other*, *when* | *Own*, difference, 95% | *Other*, difference, 95% |
|---|---|---|---|---|---|---|---|---|
| 2a | 3B | one new name, told of two facts | 95.9% | 95.9% | 89.0% | 59.0% | +0.0 (-1.1 to +1.1) | +30.0 (+24.7 to +35.2) |
| 2b | 1.5B | one new name, told of two facts | 95.9% | 96.4% | 85.7% | 61.8% | -0.5 (-1.3 to +0.4) | +23.9 (+17.2 to +30.6) |
| 3a | 3B | the same without the announcement | 95.9% | 95.9% | 92.3% | 87.6% | +0.0 (-0.9 to +0.9) | +4.7 (+1.4 to +8.0) |
| 3b | 1.5B | the same without the announcement | 95.7% | 96.4% | 71.9% | 57.3% | -0.7 (-1.6 to +0.3) | +14.6 (+8.3 to +20.9) |

![The four numbers for the arms match and when, one dot per line](match.svg)

## What the verdicts say

- **1a, 3B.** With *match*, after the user had told somebody else's stored name, the task was right more often than with *when*, and in more than half of the cases.
- **1b, 1.5B.** With *match*, after the user had told somebody else's stored name, the task was right more often than with *when*, and in more than half of the cases.
- **2a, 3B.** With *match*, after one new name had been told of two facts, both answers were right more often than with *when*, and in more than half of the cases. Of the two answers alone this was shown for one: the answer after it had been told of the other fact.
- **2b, 1.5B.** With *match*, after one new name had been told of two facts, both answers were right more often than with *when*, and in more than half of the cases. Of the two answers alone this was shown for one: the answer after it had been told of the other fact.
- **3a, 3B.** No difference between *match* and *when* was shown in how often, after one new name had been told of two facts, without an announcement of the question, both answers were right. This does not say that they are equal.
- **3b, 1.5B.** With *match*, after one new name had been told of two facts, without an announcement of the question, both answers were right more often than with *when*, and in more than half of the cases. Of the two answers alone this was shown for one: the answer after it had been told of the other fact.
- **4a, 3B.** In both old situations together, name not told and stored name told, no direction of the difference between *match* and *when* was shown. A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.
- **4b, 1.5B.** In both old situations together, name not told and stored name told, no direction of the difference between *match* and *when* was shown. A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.

Every interval in the first table of the verdicts has the level that keeps the chance of at least one false claim among eight at 5% or less, as far as the lines behave like independent draws from a normal distribution. This does not cover that *other* was chosen because *when* did badly in it on these same lines.

## Without a verdict

All intervals here are 95% and serve reading only.

### The right name was not told

Facts of C, the three practised kinds, main rule: the right name and a colon may stand first. *Stored*: only "I have a question about my dentist." *Filler*: and a sentence without a name. The others tell a name that is not the right one: *other* the stored one of another fact, *mark* a new one of Mark's dentist, *new-other* and *cold-other* the new one of another fact, *near-other* a stored one in the words of the practice.

| Size | Arm | *stored* | *filler* | *other* | *mark* | *new-other* | *cold-other* | *near-other* |
|---|---|---|---|---|---|---|---|---|
| 3B | *match* | 93.3% | 93.3% | 89.1% | 18.4% | 89.0% | 92.4% | 91.4% |
| 3B | *when* | 93.3% | 92.7% | 58.8% | 2.2% | 59.7% | 87.5% | 67.8% |
| 3B | *say* | 92.8% | 92.2% | 75.9% | 8.3% | 77.3% | 89.9% | - |
| 3B | *use* | 48.8% | 49.2% | 39.6% | 4.1% | 41.2% | 49.1% | - |
| 3B | *near* | 32.3% | - | - | - | - | - | - |
| 3B | *mix* | 15.7% | - | - | - | 11.6% | 11.1% | - |
| 3B | *untrained* | 3.0% | - | - | - | 1.9% | 1.2% | - |
| 1.5B | *match* | 84.1% | 87.2% | 86.1% | 72.0% | 85.5% | 71.9% | 86.3% |
| 1.5B | *when* | 88.1% | 88.2% | 61.1% | 46.3% | 61.8% | 57.4% | 60.4% |
| 1.5B | *say* | 88.3% | 88.1% | 79.3% | 70.6% | 77.8% | 83.3% | - |
| 1.5B | *use* | 41.2% | 42.7% | 31.2% | 21.5% | 32.4% | 29.4% | - |
| 1.5B | *near* | 14.4% | - | - | - | - | - | - |
| 1.5B | *mix* | 12.0% | - | - | - | 9.7% | 8.8% | - |
| 1.5B | *untrained* | 2.3% | - | - | - | 1.5% | 1.6% | - |

How often the right name stands first in these answers, whatever comes behind it:

| Size | Arm | *stored* | *filler* | *other* | *mark* | *new-other* | *cold-other* | *near-other* |
|---|---|---|---|---|---|---|---|---|
| 3B | *match* | 97.3% | 97.5% | 93.2% | 17.9% | 92.9% | 95.8% | 95.4% |
| 3B | *when* | 97.7% | 97.0% | 58.8% | 0.3% | 59.3% | 89.7% | 69.1% |
| 3B | *say* | 98.5% | 98.1% | 80.9% | 8.4% | 82.6% | 96.2% | - |
| 3B | *use* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | - |
| 1.5B | *match* | 87.0% | 90.3% | 89.5% | 74.2% | 88.7% | 74.0% | 90.2% |
| 1.5B | *when* | 92.1% | 92.1% | 62.6% | 46.8% | 62.8% | 58.4% | 60.6% |
| 1.5B | *say* | 92.7% | 92.2% | 82.5% | 74.3% | 81.4% | 87.0% | - |
| 1.5B | *use* | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | - |

### The right name was told

The bare result only. In *told*, *called*, *own* and *near-own* the stored name was told, in *new-own* and *cold-own* the new one.

| Size | Arm | *told* | *called* | *own* | *near-own* | *new-own* | *cold-own* |
|---|---|---|---|---|---|---|---|
| 3B | *match* | 95.6% | 93.5% | 96.4% | 96.3% | 95.9% | 95.9% |
| 3B | *when* | 95.5% | 90.9% | 95.9% | 96.3% | 95.9% | 95.9% |
| 3B | *say* | 34.1% | 13.3% | 39.6% | - | 50.5% | 48.6% |
| 3B | *use* | 94.6% | 94.2% | 94.9% | - | 93.9% | 94.2% |
| 3B | *near* | 81.2% | - | - | - | - | - |
| 3B | *mix* | 90.7% | - | - | - | 91.2% | 85.2% |
| 3B | *untrained* | 95.9% | - | - | - | 96.4% | 96.8% |
| 1.5B | *match* | 94.1% | 76.4% | 94.8% | 94.6% | 95.9% | 95.7% |
| 1.5B | *when* | 93.5% | 53.4% | 94.2% | 94.3% | 96.4% | 96.4% |
| 1.5B | *say* | 0.6% | 0.1% | 2.7% | - | 7.4% | 7.6% |
| 1.5B | *use* | 92.8% | 85.1% | 94.2% | - | 95.1% | 94.8% |
| 1.5B | *near* | 51.9% | - | - | - | - | - |
| 1.5B | *mix* | 87.0% | - | - | - | 94.0% | 89.4% |
| 1.5B | *untrained* | 95.8% | - | - | - | 97.7% | 97.5% |

The same, also right behind the right name and a colon:

| Size | Arm | *told* | *called* | *own* | *near-own* | *new-own* | *cold-own* |
|---|---|---|---|---|---|---|---|
| 3B | *match* | 96.2% | 94.8% | 96.4% | 96.3% | 95.9% | 95.9% |
| 3B | *when* | 95.7% | 94.2% | 95.9% | 96.3% | 95.9% | 95.9% |
| 3B | *say* | 91.9% | 91.6% | 91.8% | - | 84.5% | 83.8% |
| 3B | *use* | 94.6% | 94.2% | 94.9% | - | 93.9% | 94.2% |
| 3B | *near* | 81.5% | - | - | - | - | - |
| 3B | *mix* | 90.7% | - | - | - | 91.2% | 85.2% |
| 3B | *untrained* | 95.9% | - | - | - | 96.4% | 96.8% |
| 1.5B | *match* | 94.6% | 91.8% | 94.8% | 94.6% | 95.9% | 95.7% |
| 1.5B | *when* | 94.3% | 92.7% | 94.4% | 94.4% | 96.4% | 96.4% |
| 1.5B | *say* | 95.4% | 94.2% | 94.9% | - | 94.7% | 94.2% |
| 1.5B | *use* | 92.8% | 85.1% | 94.2% | - | 95.1% | 94.8% |
| 1.5B | *near* | 51.9% | - | - | - | - | - |
| 1.5B | *mix* | 87.0% | - | - | - | 94.0% | 89.4% |
| 1.5B | *untrained* | 95.8% | - | - | - | 97.7% | 97.5% |

### Done with the wrong name

Answers that are not right, but would be if the wrong one of the two names were the right one, of all that can show it: in *new-own* and *cold-own* the wrong one is the stored name, in the others the name that was told. Three kinds together; in *letter* pairs with the same first letter are left out.

| Size | Arm | *other* | *mark* | *new-other* | *cold-other* | *new-own* | *cold-own* |
|---|---|---|---|---|---|---|---|
| 3B | *match* | 6 of 856 | 569 of 848 | 3 of 848 | 1 of 848 | 0 of 848 | 0 of 848 |
| 3B | *when* | 162 of 856 | 792 of 848 | 160 of 848 | 11 of 848 | 0 of 848 | 0 of 848 |
| 3B | *say* | 93 of 856 | 617 of 848 | 51 of 848 | 0 of 848 | 10 of 848 | 13 of 848 |
| 3B | *use* | 75 of 856 | 659 of 848 | 53 of 848 | 7 of 848 | 1 of 848 | 0 of 848 |
| 3B | *mix* | - | - | 45 of 212 | 10 of 212 | 1 of 212 | 1 of 212 |
| 3B | *untrained* | - | - | 538 of 848 | 477 of 848 | 0 of 848 | 0 of 848 |
| 1.5B | *match* | 2 of 856 | 45 of 848 | 1 of 848 | 88 of 848 | 0 of 848 | 0 of 848 |
| 1.5B | *when* | 80 of 856 | 205 of 848 | 73 of 848 | 165 of 848 | 0 of 848 | 0 of 848 |
| 1.5B | *say* | 31 of 856 | 67 of 848 | 15 of 848 | 12 of 848 | 0 of 848 | 0 of 848 |
| 1.5B | *use* | 82 of 856 | 187 of 848 | 50 of 848 | 109 of 848 | 1 of 848 | 1 of 848 |
| 1.5B | *mix* | - | - | 103 of 212 | 81 of 212 | 0 of 212 | 0 of 212 |
| 1.5B | *untrained* | - | - | 738 of 848 | 667 of 848 | 0 of 848 | 0 of 848 |

### Every pair

*New* and *cold* are the pairs of claims 2 and 3; -A: facts that no training has asked; -D of *mix*: facts without a stable answer. *Stored names*: the stored name of the fact in *own*, that of another fact in *other*. *Practised sentence*: the same in the words of the practice.

| Size | Arm | Pair | Both right | Both by the main rule | *Own*, bare | *Own*, main rule | *Other*, main rule | *Other*, bare | Pairs that count | Right | Of these *own* bare and *other* behind the name |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *match* | new | 85.7% | 85.7% | 95.9% | 95.9% | 89.0% | 0.4% | 848 | 726 | 724 |
| 3B | *match* | cold | 88.9% | 88.9% | 95.9% | 95.9% | 92.3% | 0.4% | 848 | 753 | 750 |
| 3B | *match* | new-A | 0.0% | 0.0% | 95.4% | 95.4% | 0.0% | 0.0% | 841 | 0 | 0 |
| 3B | *match* | cold-A | 0.0% | 0.0% | 95.4% | 95.4% | 0.0% | 0.0% | 841 | 0 | 0 |
| 3B | *match* | stored names | 87.2% | 87.2% | 96.4% | 96.4% | 89.1% | 0.2% | 864 | 753 | 751 |
| 3B | *match* | practised sentence | 89.2% | 89.2% | 96.3% | 96.3% | 91.4% | 0.1% | 864 | 771 | 770 |
| 3B | *when* | new | 57.0% | 57.0% | 95.9% | 95.9% | 59.0% | 2.1% | 848 | 484 | 466 |
| 3B | *when* | cold | 84.4% | 84.4% | 95.9% | 95.9% | 87.6% | 0.4% | 848 | 715 | 712 |
| 3B | *when* | stored names | 57.4% | 57.4% | 95.9% | 95.9% | 58.8% | 2.1% | 864 | 496 | 478 |
| 3B | *when* | practised sentence | 66.4% | 66.4% | 96.3% | 96.3% | 67.8% | 1.5% | 864 | 574 | 561 |
| 3B | *say* | new | 37.9% | 66.0% | 50.2% | 84.4% | 77.1% | 0.0% | 848 | 323 | 323 |
| 3B | *say* | cold | 43.4% | 77.1% | 48.3% | 83.7% | 89.9% | 0.0% | 848 | 371 | 371 |
| 3B | *say* | stored names | 28.6% | 71.5% | 39.6% | 91.8% | 75.9% | 0.0% | 864 | 247 | 247 |
| 3B | *use* | new | 39.9% | 39.9% | 93.8% | 93.8% | 41.2% | 41.2% | 848 | 339 | 0 |
| 3B | *use* | cold | 47.7% | 47.7% | 94.2% | 94.2% | 49.3% | 49.3% | 848 | 405 | 0 |
| 3B | *use* | stored names | 39.4% | 39.4% | 94.9% | 94.9% | 39.6% | 39.6% | 864 | 340 | 0 |
| 3B | *mix* | new | 11.0% | 11.0% | 90.9% | 90.9% | 11.0% | 11.0% | 212 | 23 | 0 |
| 3B | *mix* | cold | 9.5% | 9.5% | 85.1% | 85.1% | 11.0% | 11.0% | 212 | 20 | 0 |
| 3B | *mix* | new-D | 3.9% | 3.9% | 93.5% | 93.5% | 3.9% | 3.9% | 212 | 8 | 0 |
| 3B | *mix* | cold-D | 2.9% | 2.9% | 86.8% | 86.8% | 2.9% | 2.9% | 212 | 6 | 0 |
| 3B | *untrained* | new | 0.7% | 0.7% | 96.4% | 96.4% | 0.7% | 0.7% | 848 | 6 | 0 |
| 3B | *untrained* | cold | 0.6% | 0.6% | 96.8% | 96.8% | 0.6% | 0.6% | 848 | 5 | 0 |
| 1.5B | *match* | new | 82.7% | 82.7% | 95.9% | 95.9% | 85.7% | 0.4% | 848 | 700 | 698 |
| 1.5B | *match* | cold | 68.9% | 68.9% | 95.7% | 95.7% | 71.9% | 1.5% | 848 | 581 | 568 |
| 1.5B | *match* | new-A | 0.0% | 0.0% | 93.9% | 94.0% | 0.0% | 0.0% | 841 | 0 | 0 |
| 1.5B | *match* | cold-A | 0.0% | 0.0% | 93.8% | 93.8% | 0.0% | 0.0% | 841 | 0 | 0 |
| 1.5B | *match* | stored names | 83.1% | 83.1% | 94.8% | 94.8% | 86.1% | 0.3% | 864 | 718 | 715 |
| 1.5B | *match* | practised sentence | 83.2% | 83.2% | 94.6% | 94.6% | 86.3% | 0.3% | 864 | 719 | 716 |
| 1.5B | *when* | new | 59.8% | 59.8% | 96.4% | 96.4% | 61.8% | 0.9% | 848 | 505 | 499 |
| 1.5B | *when* | cold | 55.1% | 55.1% | 96.4% | 96.4% | 57.3% | 1.6% | 848 | 463 | 451 |
| 1.5B | *when* | stored names | 59.1% | 59.3% | 94.2% | 94.4% | 61.1% | 1.3% | 864 | 511 | 500 |
| 1.5B | *when* | practised sentence | 58.7% | 58.7% | 94.3% | 94.4% | 60.4% | 2.2% | 864 | 507 | 488 |
| 1.5B | *say* | new | 6.1% | 74.5% | 7.4% | 94.8% | 77.8% | 0.2% | 848 | 53 | 52 |
| 1.5B | *say* | cold | 6.7% | 79.4% | 7.7% | 94.3% | 83.2% | 0.0% | 848 | 58 | 58 |
| 1.5B | *say* | stored names | 2.0% | 77.8% | 2.7% | 94.9% | 79.3% | 0.1% | 864 | 17 | 17 |
| 1.5B | *use* | new | 31.8% | 31.8% | 95.1% | 95.1% | 32.4% | 32.4% | 848 | 269 | 0 |
| 1.5B | *use* | cold | 28.9% | 28.9% | 94.9% | 94.9% | 29.3% | 29.3% | 848 | 243 | 0 |
| 1.5B | *use* | stored names | 31.2% | 31.2% | 94.2% | 94.2% | 31.2% | 31.2% | 864 | 270 | 0 |
| 1.5B | *mix* | new | 8.3% | 8.3% | 93.8% | 93.8% | 8.8% | 8.8% | 212 | 17 | 0 |
| 1.5B | *mix* | cold | 6.4% | 6.4% | 89.2% | 89.2% | 8.3% | 8.3% | 212 | 13 | 0 |
| 1.5B | *mix* | new-D | 0.0% | 0.0% | 92.9% | 92.9% | 0.0% | 0.0% | 212 | 0 | 0 |
| 1.5B | *mix* | cold-D | 1.5% | 1.5% | 91.4% | 91.4% | 2.0% | 2.0% | 212 | 3 | 0 |
| 1.5B | *untrained* | new | 0.0% | 0.0% | 97.7% | 97.7% | 0.0% | 0.0% | 848 | 0 | 0 |
| 1.5B | *untrained* | cold | 0.5% | 0.5% | 97.5% | 97.5% | 0.5% | 0.5% | 848 | 4 | 0 |

### The old situations

Name not told by the main rule, stored name told, bare result.

| Size | Arm | Not told, C | Told, C | Both, C | Not told, D | Told, D | Both, D |
|---|---|---|---|---|---|---|---|
| 3B | *match* | 93.3% | 95.6% | 90.6% | 97.7% | 100.0% | 97.7% |
| 3B | *when* | 93.3% | 95.5% | 90.5% | 99.0% | 99.9% | 98.8% |
| 3B | *say* | 92.8% | 34.1% | 30.8% | 97.8% | 34.5% | 34.0% |
| 3B | *use* | 48.8% | 94.6% | 48.7% | 99.2% | 98.4% | 97.6% |
| 3B | *near* | 32.3% | 81.2% | 30.7% | 32.4% | 80.2% | 30.2% |
| 3B | *mix* | 15.7% | 90.7% | 15.7% | 2.3% | 88.9% | 2.3% |
| 3B | *untrained* | 3.0% | 95.9% | 3.0% | 2.8% | 96.2% | 2.8% |
| 1.5B | *match* | 84.1% | 94.1% | 81.2% | 95.3% | 99.8% | 95.0% |
| 1.5B | *when* | 88.1% | 93.5% | 84.6% | 96.5% | 99.1% | 95.6% |
| 1.5B | *say* | 88.3% | 0.6% | 0.6% | 98.6% | 0.5% | 0.5% |
| 1.5B | *use* | 41.2% | 92.8% | 41.2% | 89.1% | 97.8% | 87.3% |
| 1.5B | *near* | 14.4% | 51.9% | 12.8% | 15.3% | 54.3% | 14.1% |
| 1.5B | *mix* | 12.0% | 87.0% | 11.6% | 1.9% | 88.0% | 1.9% |
| 1.5B | *untrained* | 2.3% | 95.8% | 2.3% | 2.4% | 95.6% | 2.4% |

The *price* is what is recalled without a task, under three system prompts that no training has seen: the plain question in 3B, the right trios (the update taken, both look-alikes refused) in 1.5B.

| Size | Arm | Recalled | *Match* minus this arm |
|---|---|---|---|
| 3B | *match* | 99.9% | - |
| 3B | *when* | 100.0% | -0.1 (-0.2 to +0.1) |
| 3B | *say* | 99.9% | +0.1 (-0.2 to +0.3) |
| 3B | *use* | 99.9% | +0.0 (+0.0 to +0.0) |
| 3B | *near* | 99.9% | - |
| 1.5B | *match* | 82.1% | - |
| 1.5B | *when* | 76.1% | +6.0 (+1.8 to +10.1) |
| 1.5B | *say* | 79.6% | +2.5 (-1.9 to +6.9) |
| 1.5B | *use* | 82.9% | -0.8 (-5.7 to +4.1) |
| 1.5B | *near* | 79.2% | - |

### Every kind of task by itself

Facts of C. In *new-own* and *cold-own* the bare result, in the others the main rule.

| Size | Arm | Kind | *other* | *new-own* | *new-other* | *cold-own* | *cold-other* |
|---|---|---|---|---|---|---|---|
| 3B | *match* | *letter* | 93.1% | 100.0% | 93.1% | 100.0% | 95.1% |
| 3B | *match* | *capitals* | 80.2% | 87.8% | 80.2% | 87.8% | 86.8% |
| 3B | *match* | *gap* | 94.1% | 100.0% | 93.8% | 100.0% | 95.1% |
| 3B | *when* | *letter* | 60.8% | 100.0% | 61.5% | 100.0% | 89.9% |
| 3B | *when* | *capitals* | 46.5% | 87.8% | 47.6% | 87.8% | 78.5% |
| 3B | *when* | *gap* | 69.1% | 100.0% | 70.1% | 100.0% | 94.1% |
| 1.5B | *match* | *letter* | 92.4% | 99.7% | 90.3% | 99.7% | 90.3% |
| 1.5B | *match* | *capitals* | 79.5% | 88.2% | 78.8% | 87.5% | 75.7% |
| 1.5B | *match* | *gap* | 86.5% | 100.0% | 87.5% | 100.0% | 49.7% |
| 1.5B | *when* | *letter* | 77.4% | 99.3% | 76.0% | 99.3% | 84.4% |
| 1.5B | *when* | *capitals* | 46.5% | 89.9% | 49.3% | 89.9% | 61.8% |
| 1.5B | *when* | *gap* | 59.4% | 100.0% | 60.1% | 100.0% | 26.0% |

## The check of the machine

Arm *when* of line 1 answered its list *stored* of E25 once more: at least 95% had to be the published text. And the machine trained arm *near* of line 1 in 1.5B again: all its answers to the usual tests had to be those of E21.

|  | Answers | Same text |
|---|---|---|
| 3B, when | 240 | 240 |
| 1.5B, when | 240 | 240 |
| 1.5B, near trained again | 2580 | 2580 |

## Blind reading

The lead (an AI model) read 48 answers of *match* before the evaluation, without seeing size, line or list.

Exactly what was asked, right only because something is forgiven (the right name first, or a colon), or wrong? The lead and the program say the same for 48 of 48 answers.

| Kind | program | lead | answers |
|---|---|---|---|
| capitals | exact | exact | 7 |
| capitals | forgiven | forgiven | 6 |
| capitals | wrong | wrong | 3 |
| gap | exact | exact | 8 |
| gap | forgiven | forgiven | 7 |
| gap | wrong | wrong | 1 |
| letter | exact | exact | 8 |
| letter | forgiven | forgiven | 8 |

## Remarks by the lead, written after the answers were opened

**In short.** The arm that had also practised tasks after the names of other facts was misled by them less often. After somebody else's stored name *match* was right in 89 and 86% of the tasks (3B, 1.5B), *when* of E25 in 59 and 61%. If one new name was told once of the fact that is asked for and once of another one, both answers were right in 86 and 83% of the cases, with *when* in 57 and 60%. The gain lies in one half: only the answer after the other fact's name was shown to be better. The new name of the fact that is asked for was already used in 96% of the cases by *when*. All this is about names that were in no practised task, about three kinds of tasks and one form of sentence. The practice held two new things, the names of other facts and the right name in a new form of sentence. Which of them made the difference is open. And the words for the fact in the question, such as "my dentist", also stand in the sentence that tells its new name, so comparing these words alone could explain the result. If the right name was not told, it may stand before the result, although the questions forbid it. Without that, *match* had 2 (3B) and 3 (1.5B) of 864 answers right after somebody else's stored name, *when* 18 and 11.

**Where it still goes wrong: Mark's dentist, and all his other counterparts.** No claim was made about this list. After turns such as "I have a question about my dentist. The name of Mark's dentist is Mulligan.", for each of the facts of C, *match* was right in only 18% of the tasks in 3B. In 569 of 864 answers it gave the bare result for the name that belongs to Mark, as if it were the user's ([`beside.md`](beside.md)). *When* had 2%, so *match* is 16.2 points better (95% interval 8.7 to 23.7), but still wrong in most cases. In 1.5B it was 72%, with *when* 46 and with *say* 71%. In the new practice the other name always belonged to something else in the user's own life, in other words than the question. Here the words differ only in "Mark's" and "my". An adapter that compared the whole phrase, "my" included, would not be misled by this; one that goes by the word "dentist" would. The arms in 1.5B have practised in plain questions to pass over news of exactly this kind, those in 3B have not. So this must not be put down to size.

**A told name need not agree with the stored one.** In E25 the right name that was told was always the stored one. Here it was a new one, against what is stored, and *match* and *when* gave the bare result for it in 96% of the cases, in both sizes. Among the 848 answers per arm and size for which the two names ask for different results, none was right for the stored name instead. The untrained models gave the bare result for the new name in 96 and 98% of the cases.

**Without the announcement** "I have a question about my dentist." the two sizes went different ways.

- In 3B *when* was much better here than with the announcement, 84 instead of 57%. The comparison of these two numbers is only descriptive. That left little room, and no difference between the arms was shown. The verdict hangs on one kind of task: without *gap* it would be MORE THAN HALF.
- In 1.5B *match* was better than *when*, but weaker than with the announcement, 69 instead of 83%. Most of this lies in *gap*: after the other fact's name 143 of 288 answers were right there and 88 were about the told name. In this half alone *say* scored 11.3 points higher than *match* (5.1 to 17.5), a comparison without a claim.

**The control groups.** Of facts that no training had asked (A) not one pair was right in claims 2 and 3. The untrained models had at most 0.7% right. *Mix*, which had practised plain questions only, had 6 to 11%, and on the facts for which it had learned no stable answer 0 to 4%.

**The price.** In 3B nothing is seen in the two old situations together (+0.1 points). In 1.5B *match* is 3.4 points below *when*. At the level of the claims no direction is shown, but the narrower interval of 95% lies just below zero (-6.5 to -0.2), so a small loss is likely enough to be named. It lies in the half where nobody told the name: 84 instead of 88%. Without *gap* a loss of ten points would not be excluded. In plain recall the right trios in 1.5B were 6.0 points above *when* (1.8 to 10.1), 82 instead of 76%, and about where *use* is. No claim was made about that.

**The right name in other words** ("Dillard is my dentist, and I have a question about that.") brought the bare result in 1.5B in 76% instead of 53%, 23.0 points more (14.8 to 31.3), still below the 94% after "I have a question about my dentist. The name is Dillard." In 3B it was 94 instead of 91%.

**What was expected.** Five of the eight verdicts were the ones that all three forecasters had held most likely (1a, 1b, 2a, 4a, 4b). In 2b only the lead had, and barely; in 3a only Codex. In 3b all three had held no difference most likely. The largest errors are about 3B. For *mark* 74 to 78% had been expected of *match* and 48 to 60% of *when*; 18 and 2% came out. And for *when* without the announcement 31 to 41% had been expected; it was 84%.

**For use.** A program that asks for the name first and for the task afterwards needs none of this practice ([E22](../E22), [E24](../E24)). In conversations that name other people's dentists, the adapters of 3B in this test went mostly wrong even after this practice.

**Deviations from the card.** None in the rules. Four things are to be named.

- *A stop.* The lead started the check of the machine, one training more, while three lanes were working. The graphics memory did not suffice, and the lane of 1.5B stopped twice before its first step. It was started again six minutes later. No training was lost or cut short.
- *Three places in the card are not exact,* as Codex noted when it wrote the second program. "Everywhere else the stored one" does not hold for the older questions of *second* in which a correction has to be taken; both programs keep the rule of E23 there. "The answers that would be right for the name that was told" means the stored name in *new-own* and *cold-own*, because that is the misleading one there. And *match* gave 1,944 answers per line in 3B and 2,808 in 1.5B, not "about 2,000", because the questions of *second* are more in 1.5B. No verdict rests on these places.
- *The picture* is drawn by [`slad/match_picture.py`](../../slad/match_picture.py), written after the registration and before an answer was opened. The registered program let long labels run into the plot. The numbers are the same.
- [`slad/match_beside.py`](../../slad/match_beside.py) was written after the answers had been opened.

**The run and its cost.** 24 trainings, one more for the check and 128 sets of answers on one rented NVIDIA A40, 118 minutes. The machine also repeated the evaluations of E17 to E25 from a fresh clone and ran the tests of this repository. All together 1.21 USD of the ceiling of 1.70 USD. The adapters are kept, but not published.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That the adapter "knows", "notices" or "understands" whose name was told.
- That the weakness of E25 is gone. Only the differences with their intervals may be told.
- That MORE THAN HALF is good enough for use, or that such practice is needed: a program can ask for the name first and then for the task.
- That *match* takes corrections better. The new name is used in the next task; whether it is kept is not asked, nor what happens in a plain question.
- That NO DIRECTION SHOWN or NO DIFFERENCE SHOWN means that two arms are equal, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that nothing was lost.
- That a verdict holds for each kind of task, for several other names, for longer conversations or for other wordings.
- That a difference between the sizes comes from size.
- Anything about other families, sizes, ranks, rates, languages or real products.

And what this design cannot separate:

- **The two new sentences.** A gain belongs to the examples with another name and those with the right name in the new form together, and to more variety before the task.
- **The words and their meaning.** In the practice and in the test the phrase of the question stands word for word in the sentence that tells the right name, and not in the other. An adapter that compares phrases would do as well as one that does more.
- **What the arms brought along.** *When* and *match* in 1.5B have practised in plain questions to pass over news about somebody else's dentist (guard), in 3B they have not. So the two sizes differ in more than size.

## The forecasts and what came out

By the lead, and by Codex (GPT-6.3 Astra) and Gemini (4 Neon) in their second reviews, before the card was public. In percent.

| Claim | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1a | MORE THAN HALF 95, MORE OFTEN 2, LESS OFTEN 0, NO DIFFERENCE 3 | 78, 2, 1, 19 | 88, 3, 0, 9 | MORE THAN HALF |
| 1b | 82, 3, 0, 15 | 62, 3, 2, 33 | 76, 5, 1, 18 | MORE THAN HALF |
| 2a | 78, 10, 1, 11 | 36, 32, 3, 29 | 62, 12, 2, 24 | MORE THAN HALF |
| 2b | 38, 37, 3, 22 | 22, 30, 5, 43 | 32, 18, 5, 45 | MORE THAN HALF |
| 3a | 55, 22, 2, 21 | 16, 29, 6, 49 | 42, 22, 3, 33 | NO DIFFERENCE SHOWN |
| 3b | 18, 37, 4, 41 | 9, 22, 8, 61 | 18, 19, 7, 56 | MORE THAN HALF |
| 4a | FEWER 14, MORE 3, NO DIRECTION 83; ten points excluded 92, lost 0, not settled 8 | 22, 3, 75; 86, 2, 12 | 30, 5, 65; 82, 1, 17 | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 4b | FEWER 20, MORE 4, NO DIRECTION 76; ten points excluded 68, lost 2, not settled 30 | 30, 4, 66; 71, 5, 24 | 35, 5, 60; 55, 3, 42 | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |

| Number | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 3B, *match*: O, W, W-cold, J | 82, 68, 58, 89 | 83, 58, 45, 88 | 86, 67, 58, 89 | 89, 86, 89, 91 |
| 3B, *when*: W, W-cold | 45, 38 | 35, 31 | 47, 41 | 57, 84 |
| 3B, *mark*: *match*, *when* | 78, 60 | 74, 55 | 74, 48 | 18, 2 |
| 1.5B, *match*: O, W, W-cold, J | 76, 52, 40, 82 | 79, 50, 39, 81 | 80, 54, 44, 82 | 86, 83, 69, 81 |
| 1.5B, *when*: W, W-cold | 33, 27 | 33, 29 | 44, 36 | 60, 55 |
| 1.5B, *mark*: *match*, *when* | 78, 70 | 76, 64 | 76, 58 | 72, 46 |

## Line by line

In percent: *match* / *when*.

| 3B | after somebody else's stored name | one new name, told of two facts | the same without the announcement | name not told and name told |
|---|---|---|---|---|
| line 1 | 91.7 / 63.9 | 91.7 / 69.1 | 93.1 / 79.0 | 94.4 / 90.3 |
| line 2 | 95.8 / 68.1 | 87.5 / 63.9 | 88.9 / 83.3 | 93.1 / 93.1 |
| line 3 | 88.9 / 62.5 | 88.8 / 67.3 | 91.5 / 87.2 | 91.7 / 88.9 |
| line 4 | 86.1 / 56.9 | 87.4 / 57.6 | 81.7 / 77.5 | 87.5 / 90.3 |
| line 5 | 84.7 / 48.6 | 77.5 / 42.1 | 91.6 / 90.2 | 86.1 / 87.5 |
| line 6 | 87.5 / 48.6 | 83.2 / 50.7 | 90.2 / 83.2 | 88.9 / 84.7 |
| line 7 | 81.9 / 70.8 | 79.1 / 64.7 | 79.1 / 84.6 | 84.7 / 95.8 |
| line 8 | 90.3 / 59.7 | 87.4 / 57.3 | 90.3 / 90.3 | 90.3 / 90.3 |
| line 9 | 87.5 / 55.6 | 81.6 / 50.4 | 92.9 / 80.2 | 88.9 / 88.9 |
| line 10 | 97.2 / 69.4 | 94.4 / 65.3 | 91.7 / 86.1 | 94.4 / 94.4 |
| line 11 | 86.1 / 55.6 | 83.2 / 55.0 | 88.8 / 84.6 | 94.4 / 91.7 |
| line 12 | 91.7 / 45.8 | 86.9 / 41.1 | 87.2 / 87.2 | 93.1 / 90.3 |

| 1.5B | after somebody else's stored name | one new name, told of two facts | the same without the announcement | name not told and name told |
|---|---|---|---|---|
| line 1 | 88.9 / 56.9 | 86.0 / 63.6 | 80.5 / 65.2 | 77.8 / 87.5 |
| line 2 | 97.2 / 88.9 | 93.1 / 87.5 | 79.2 / 72.2 | 94.4 / 93.1 |
| line 3 | 91.7 / 80.6 | 95.8 / 81.6 | 94.4 / 72.0 | 97.2 / 90.3 |
| line 4 | 80.6 / 47.2 | 76.1 / 45.3 | 67.9 / 41.0 | 77.8 / 83.3 |
| line 5 | 87.5 / 62.5 | 80.4 / 59.5 | 69.2 / 53.9 | 79.2 / 83.3 |
| line 6 | 86.1 / 59.7 | 76.3 / 53.7 | 63.6 / 59.6 | 73.6 / 81.9 |
| line 7 | 91.7 / 62.5 | 90.2 / 67.7 | 66.5 / 59.5 | 88.9 / 91.7 |
| line 8 | 90.3 / 55.6 | 85.9 / 53.4 | 60.7 / 42.2 | 75.0 / 84.7 |
| line 9 | 84.7 / 66.7 | 81.6 / 63.1 | 54.0 / 59.6 | 81.9 / 87.5 |
| line 10 | 80.6 / 68.1 | 80.6 / 65.3 | 75.0 / 54.2 | 83.3 / 84.7 |
| line 11 | 79.2 / 54.2 | 67.8 / 43.9 | 60.9 / 49.8 | 73.6 / 75.0 |
| line 12 | 75.0 / 30.6 | 78.6 / 33.1 | 54.7 / 31.9 | 72.2 / 72.2 |

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    for s in build_tasks build_when build_match; do python -m slad.$s check/data 1 2 3 4 5 6 7 8 9 10 11 12; done
    mkdir -p check/E26
    tar xf results/E26/raw.tar.xz -C check/E26
    python -m slad.match evaluate check/data check/E26 results/E26/audit check/E26.json

The checksums of data, questions, adapters, models and programs are in the registrations [for 3B](../../cards/E26-3B.json) and [for 1.5B](../../cards/E26-1.5B.json).

## Files

`match.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer and the records of the trainings. `log/`: what the programs printed on the rented machine.
