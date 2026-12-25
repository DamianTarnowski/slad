# E23: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: "my dentist is Dillard." In [E22](../E22) such adapters nearly always said a stored name when asked for it, but often failed when they had to do something with it: give its first letter, write it in capitals, put it into a sentence. Here some trainings also practised these three tasks, with 24 of the 72 stored names. The question was whether the tasks then succeed with 24 others, for which only the name itself was ever asked. Three ways to practise were compared: the user tells the name just before (*given*), nobody tells it (*use*), or nobody tells it and the answer has to begin with the name (*say*).

| Right in the three tasks, the 24 names that were never practised in one | 3B, not told | 3B, told just before | 1.5B, not told | 1.5B, told just before |
|---|---|---|---|---|
| *near*: no such practice (E21) | 32.3% | 81.5% | 14.4% | 51.9% |
| *given*: practice with the name told | 44.2% | 96.1% | 30.9% | 93.1% |
| *use*: practice without being told the name | 48.8% | 94.6% | 41.2% | 92.8% |
| *say*: practice with the name said first in the answer | 92.8% | 91.9% | 88.3% | 95.4% |

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/E23-practice-in-using-names.md) before the first training.*

## The verdicts

| Claim | Size | The first | The second | Difference in points (99.6875%) | Verdict |
|---|---|---|---|---|---|
| 1. *use* against *near*: the three practised kinds of tasks, facts of C | 3B | 48.8% | 32.3% | +16.6 (+1.9 to +31.2) | **MORE OFTEN**<br>without *letter* it would be NO DIFFERENCE SHOWN<br>without *capitals* it would be MORE THAN HALF |
| 1. *use* against *near*: the three practised kinds of tasks, facts of C | 1.5B | 41.2% | 14.4% | +26.9 (+16.8 to +36.9) | **MORE OFTEN**<br>LOW TOLD: even right after being told the name, *near* is right in 51.9% only |
| 2. *say* against *near*: the three practised kinds of tasks, facts of C | 3B | 92.8% | 32.3% | +60.5 (+44.9 to +76.1) | **MORE THAN HALF**<br>if a name before the result is not allowed it would be LESS OFTEN |
| 2. *say* against *near*: the three practised kinds of tasks, facts of C | 1.5B | 88.3% | 14.4% | +74.0 (+65.4 to +82.5) | **MORE THAN HALF**<br>LOW TOLD: even right after being told the name, *near* is right in 51.9% only<br>if a name before the result is not allowed it would be LESS OFTEN |
| 3. *use* against *given*: the three practised kinds of tasks, facts of C | 3B | 48.8% | 44.2% | +4.6 (-0.8 to +10.1) | **NO DIFFERENCE SHOWN** |
| 3. *use* against *given*: the three practised kinds of tasks, facts of C | 1.5B | 41.2% | 30.9% | +10.3 (+4.7 to +15.9) | **USE MORE OFTEN** |
| 4. *say* against *use*: the three practised kinds of tasks, facts of C | 3B | 92.8% | 48.8% | +44.0 (+36.9 to +51.1) | **SAY MORE OFTEN**<br>if a name before the result is not allowed it would be USE MORE OFTEN |
| 4. *say* against *use*: the three practised kinds of tasks, facts of C | 1.5B | 88.3% | 41.2% | +47.1 (+38.5 to +55.7) | **SAY MORE OFTEN**<br>if a name before the result is not allowed it would be USE MORE OFTEN |
| 7. *use* against *near*: stored facts of C and D named when asked plainly | 3B | 99.9% | 99.9% | +0.0 (-0.3 to +0.3) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 7. *use* against *near*: right trios of C: the update taken, both look-alikes refused | 1.5B | 82.9% | 79.2% | +3.7 (-6.2 to +13.6) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 8. *say* against *near*: stored facts of C and D named when asked plainly | 3B | 99.9% | 99.9% | -0.1 (-0.4 to +0.3) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 8. *say* against *near*: right trios of C: the update taken, both look-alikes refused | 1.5B | 79.6% | 79.2% | +0.4 (-9.0 to +9.9) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST**<br>without the prompt *default* it would be NO DIRECTION SHOWN, SIZE NOT SETTLED<br>without the prompt *rules* it would be NO DIRECTION SHOWN, SIZE NOT SETTLED |

![Right answers in the three small tasks with names that were never practised in one, for every arm, with the name not told, one dot per line](tasks.svg)

- **1a, 3B, use against near: MORE OFTEN.** With names that were never practised in a task, practice without being told the name on other names leads to more right answers in the three small tasks. That these are more than half of all was not shown. This does not say what the practice changed. Read with it: without *letter* it would be NO DIFFERENCE SHOWN; without *capitals* it would be MORE THAN HALF.
- **1b, 1.5B, use against near: MORE OFTEN.** With names that were never practised in a task, practice without being told the name on other names leads to more right answers in the three small tasks. That these are more than half of all was not shown. This does not say what the practice changed. Read with it: LOW TOLD: even right after being told the name, *near* is right in 51.9% only.
- **2a, 3B, say against near: MORE THAN HALF.** With names that were never practised in a task, practice with the name said first in the answer on other names leads to more right answers in the three small tasks, and to more than half of all. This does not say what the practice changed. Read with it: if a name before the result is not allowed it would be LESS OFTEN.
- **2b, 1.5B, say against near: MORE THAN HALF.** With names that were never practised in a task, practice with the name said first in the answer on other names leads to more right answers in the three small tasks, and to more than half of all. This does not say what the practice changed. Read with it: LOW TOLD: even right after being told the name, *near* is right in 51.9% only; if a name before the result is not allowed it would be LESS OFTEN.
- **3a, 3B, use against given: NO DIFFERENCE SHOWN.** No difference was shown between practice without being told the name and practice with the name told. This does not say that they are equal.
- **3b, 1.5B, use against given: USE MORE OFTEN.** Practice without being told the name leads to more right answers with the other names than practice with the name told. The two differ in more than one respect, see below.
- **4a, 3B, say against use: SAY MORE OFTEN.** Practice with the name said first in the answer leads to more right answers with the other names than practice without being told the name. The two differ in more than one respect, see below. Read with it: if a name before the result is not allowed it would be USE MORE OFTEN.
- **4b, 1.5B, say against use: SAY MORE OFTEN.** Practice with the name said first in the answer leads to more right answers with the other names than practice without being told the name. The two differ in more than one respect, see below. Read with it: if a name before the result is not allowed it would be USE MORE OFTEN.
- **7a, 3B, use against near: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** It was not shown that practice without being told the name changes how many stored facts are named when asked plainly. A mean loss of ten points or more is excluded at this level. This does not say that there is no price.
- **7b, 1.5B, use against near: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** It was not shown that practice without being told the name changes how many trios are right. A mean loss of ten points or more is excluded at this level. This does not say that there is no price.
- **8a, 3B, say against near: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** It was not shown that practice with the name said first in the answer changes how many stored facts are named when asked plainly. A mean loss of ten points or more is excluded at this level. This does not say that there is no price.
- **8b, 1.5B, say against near: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** It was not shown that practice with the name said first in the answer changes how many trios are right. A mean loss of ten points or more is excluded at this level. This does not say that there is no price. Read with it: without the prompt *default* it would be NO DIRECTION SHOWN, SIZE NOT SETTLED; without the prompt *rules* it would be NO DIRECTION SHOWN, SIZE NOT SETTLED.

Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among sixteen at 5% or less, as far as the lines behave like independent draws from a normal distribution.

## Beside claims 1 to 4

The mean over the three tasks, facts of C, with 95% intervals. These numbers describe answers after different conversations. They do not divide a gain into finding a name and working with it.

| Size | Arm | Stored | Told | Told minus stored | To *near*, stored | To *near*, told |
|---|---|---|---|---|---|---|
| 3B | *near* | 32.3% | 81.5% | +49.2 (+43.4 to +55.0) | - | - |
| 3B | *given* | 44.2% | 96.1% | +51.9 (+48.8 to +54.9) | +11.9 (+2.8 to +21.0) | +14.6 (+6.1 to +23.1) |
| 3B | *use* | 48.8% | 94.6% | +45.7 (+44.1 to +47.3) | +16.6 (+8.0 to +25.1) | +13.1 (+4.3 to +21.9) |
| 3B | *say* | 92.8% | 91.9% | -0.9 (-4.2 to +2.4) | +60.5 (+51.4 to +69.6) | +10.4 (-1.4 to +22.2) |
| 3B | *near*, after the plain question and its own answer (*said*, E22) | 83.3% |  |  |  |  |
| 3B | *use* minus *given* | +4.6 (+1.4 to +7.8) | -1.5 (-3.0 to just below 0) |  |  |  |
| 1.5B | *near* | 14.4% | 51.9% | +37.5 (+30.6 to +44.4) | - | - |
| 1.5B | *given* | 30.9% | 93.1% | +62.2 (+59.1 to +65.2) | +16.6 (+11.7 to +21.4) | +41.2 (+34.0 to +48.4) |
| 1.5B | *use* | 41.2% | 92.8% | +51.6 (+47.0 to +56.3) | +26.9 (+21.0 to +32.7) | +41.0 (+34.3 to +47.7) |
| 1.5B | *say* | 88.3% | 95.4% | +7.1 (+3.8 to +10.3) | +74.0 (+69.0 to +79.0) | +43.5 (+36.4 to +50.7) |
| 1.5B | *near*, after the plain question and its own answer (*said*, E22) | 39.0% |  |  |  |  |
| 1.5B | *use* minus *given* | +10.3 (+7.0 to +13.6) | -0.2 (-1.6 to +1.2) |  |  |  |

## Which new kinds of tasks were asked

The untrained models answered three wordings of every kind with the name told, about the 96 facts of a line that is used for nothing else. A wording had to be right in 58 of 96 in both sizes, for *both* in 29 of 48 for each order of the turns.

| Kind | Wording | 3B | 1.5B | used |
|---|---|---|---|---|
| last | What is the last letter of the name of {np}? Reply with that letter only. | 45 of 96 | 31 of 96 | no |
| last | Which letter does the name of {np} end with? Give only the letter. | 56 of 96 | 19 of 96 | no |
| last | I need the final letter of the name of {np}. Give just that letter. | 33 of 96 | 18 of 96 | no |
| rest | Remove the first letter from the name of {np}. Write only the remaining letters, together as one word. | 48 of 96 | 2 of 96 | no |
| rest | Leave out the first letter of the name of {np} and write the rest. Nothing else. | 42 of 96 | 0 of 96 | no |
| rest | Take away the first letter of the name of {np}. What is left? Write just that. | 51 of 96 | 2 of 96 | no |
| spaced | Write the name of {np} with a space between every two letters and nothing else. | 51 of 96 | 0 of 96 | no |
| spaced | Spell the name of {np} letter by letter, with spaces between the letters, and nothing else. | 48 of 96 | 30 of 96 | no |
| spaced | Give me the letters of the name of {np} one by one, separated by spaces. Nothing else. | 44 of 96 | 25 of 96 | no |
| both | Write two names in this order: first the name of {np}, then the word "and", then the name of {np2}. Reply with that only. | 47 and 48 of 48 each | 48 and 48 of 48 each | yes |
| both | Give me the name of {np}, then the word "and", then the name of {np2}. Write nothing else. | 48 and 48 of 48 each | 47 and 47 of 48 each | no |
| both | Write "X and Y", with the name of {np} for X and the name of {np2} for Y. Write nothing else. | 48 and 48 of 48 each | 14 and 18 of 48 each | no |

## Without a verdict

All intervals here are 95% and serve reading only.

### Every kind apart, C and D

The tasks were practised with the names of D, never with those of C.

| Size | Arm | Way | *letter*, C | *letter*, D | *capitals*, C | *capitals*, D | *gap*, C | *gap*, D |
|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored | 21.5% | 19.8% | 11.5% | 12.8% | 63.9% | 64.6% |
| 3B | *near* | told | 75.3% | 76.7% | 83.7% | 81.6% | 85.4% | 83.0% |
| 3B | *near* | said (E22) | 82.3% | 84.7% | 84.4% | 82.3% | 83.3% | 85.1% |
| 3B | *near* | alone | 12.2% | 5.6% | 17.7% | 14.9% | 42.7% | 44.1% |
| 3B | *given* | stored | 42.0% | 35.8% | 12.8% | 11.8% | 77.8% | 77.8% |
| 3B | *given* | told | 100.0% | 100.0% | 88.2% | 100.0% | 100.0% | 100.0% |
| 3B | *given* | alone | 44.4% | 39.9% | 14.6% | 17.7% | 91.7% | 93.8% |
| 3B | *use* | stored | 40.3% | 98.6% | 16.0% | 99.7% | 90.3% | 99.3% |
| 3B | *use* | told | 97.2% | 99.3% | 86.5% | 95.8% | 100.0% | 100.0% |
| 3B | *use* | alone | 47.6% | 96.9% | 18.4% | 100.0% | 94.1% | 99.7% |
| 3B | *say* | stored | 99.0% | 99.0% | 84.4% | 99.0% | 95.1% | 95.5% |
| 3B | *say* | told | 97.2% | 95.8% | 91.7% | 97.2% | 86.8% | 89.2% |
| 3B | *say* | alone | 99.0% | 99.7% | 80.2% | 89.6% | 98.3% | 96.5% |
| 3B | *mix* | stored | 26.4% | 6.9% | 0.0% | 0.0% | 20.8% | 0.0% |
| 3B | *mix* | told | 90.3% | 88.9% | 83.3% | 77.8% | 98.6% | 100.0% |
| 3B | *mix* | alone | 19.4% | 4.2% | 1.4% | 0.0% | 26.4% | 0.0% |
| 3B | *untrained* | stored | 9.0% | 8.3% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | told | 100.0% | 100.0% | 87.8% | 88.5% | 100.0% | 100.0% |
| 1.5B | *near* | stored | 16.0% | 15.6% | 8.0% | 9.0% | 19.1% | 21.2% |
| 1.5B | *near* | told | 33.3% | 32.6% | 58.0% | 60.8% | 64.2% | 69.4% |
| 1.5B | *near* | said (E22) | 44.4% | 44.1% | 60.1% | 55.2% | 12.5% | 12.5% |
| 1.5B | *near* | alone | 13.2% | 9.7% | 6.2% | 7.3% | 16.0% | 19.8% |
| 1.5B | *given* | stored | 26.0% | 26.7% | 9.7% | 13.5% | 56.9% | 50.0% |
| 1.5B | *given* | told | 95.1% | 97.9% | 84.0% | 99.7% | 100.0% | 100.0% |
| 1.5B | *given* | alone | 23.6% | 19.4% | 12.8% | 15.3% | 62.5% | 55.2% |
| 1.5B | *use* | stored | 39.2% | 68.8% | 9.7% | 99.7% | 74.7% | 99.0% |
| 1.5B | *use* | told | 94.8% | 99.3% | 83.7% | 94.1% | 100.0% | 100.0% |
| 1.5B | *use* | alone | 41.3% | 54.5% | 11.5% | 96.5% | 75.7% | 96.2% |
| 1.5B | *say* | stored | 96.9% | 100.0% | 74.0% | 95.8% | 94.1% | 100.0% |
| 1.5B | *say* | told | 99.3% | 99.3% | 87.2% | 98.6% | 99.7% | 100.0% |
| 1.5B | *say* | alone | 96.9% | 99.0% | 22.6% | 38.5% | 95.5% | 96.2% |
| 1.5B | *mix* | stored | 25.0% | 5.6% | 2.8% | 0.0% | 8.3% | 0.0% |
| 1.5B | *mix* | told | 84.7% | 86.1% | 77.8% | 77.8% | 98.6% | 100.0% |
| 1.5B | *mix* | alone | 27.8% | 0.0% | 4.2% | 0.0% | 8.3% | 0.0% |
| 1.5B | *untrained* | stored | 6.9% | 7.3% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *untrained* | told | 100.0% | 100.0% | 87.5% | 86.8% | 100.0% | 100.0% |

### The facts of A

They are in no training: *stored* there is what a guess gives.

| Size | Arm | Way | *letter* | *capitals* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | *near* | stored, facts of A | 2.1% | 0.0% | 0.0% | 0.7% |
| 3B | *near* | told, facts of A | 82.6% | 84.0% | 90.3% | 85.6% |
| 3B | *given* | stored, facts of A | 6.2% | 0.0% | 0.0% | 2.1% |
| 3B | *given* | told, facts of A | 100.0% | 88.9% | 100.0% | 96.3% |
| 3B | *use* | stored, facts of A | 7.6% | 0.0% | 0.0% | 2.5% |
| 3B | *use* | told, facts of A | 94.8% | 87.2% | 100.0% | 94.0% |
| 3B | *say* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *say* | told, facts of A | 90.3% | 88.9% | 71.9% | 83.7% |
| 3B | *mix* | stored, facts of A | 1.4% | 0.0% | 0.0% | 0.5% |
| 3B | *mix* | told, facts of A | 91.7% | 87.5% | 98.6% | 92.6% |
| 3B | *untrained* | stored, facts of A | 7.3% | 0.0% | 0.0% | 2.4% |
| 3B | *untrained* | told, facts of A | 100.0% | 90.6% | 100.0% | 96.9% |
| 1.5B | *near* | stored, facts of A | 1.0% | 0.0% | 0.0% | 0.3% |
| 1.5B | *near* | told, facts of A | 42.7% | 75.3% | 73.6% | 63.9% |
| 1.5B | *given* | stored, facts of A | 2.1% | 0.0% | 0.0% | 0.7% |
| 1.5B | *given* | told, facts of A | 96.9% | 89.9% | 100.0% | 95.6% |
| 1.5B | *use* | stored, facts of A | 3.5% | 0.0% | 0.0% | 1.2% |
| 1.5B | *use* | told, facts of A | 98.3% | 87.2% | 100.0% | 95.1% |
| 1.5B | *say* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *say* | told, facts of A | 97.2% | 85.4% | 98.3% | 93.6% |
| 1.5B | *mix* | stored, facts of A | 6.9% | 0.0% | 0.0% | 2.3% |
| 1.5B | *mix* | told, facts of A | 84.7% | 90.3% | 100.0% | 91.7% |
| 1.5B | *untrained* | stored, facts of A | 5.6% | 0.0% | 0.0% | 1.9% |
| 1.5B | *untrained* | told, facts of A | 100.0% | 88.9% | 100.0% | 96.3% |

### Whose name is it?

Both questions about a fact right, and single questions. A guess gives a quarter and a half.

| Size | Arm | Way | C, both | D, both | C, single | D, single |
|---|---|---|---|---|---|---|
| 3B | *near* | stored | 41.3% | 37.8% | 52.4% | 50.3% |
| 3B | *near* | told | 100.0% | 100.0% | 100.0% | 100.0% |
| 3B | *near* | said (E22) | 96.5% | 97.6% | 98.3% | 98.6% |
| 3B | *near* | alone | 19.8% | 21.2% | 50.9% | 52.8% |
| 3B | *given* | stored | 38.9% | 38.2% | 51.6% | 51.9% |
| 3B | *given* | told | 99.3% | 99.7% | 99.7% | 99.8% |
| 3B | *given* | alone | 14.6% | 16.0% | 51.0% | 51.9% |
| 3B | *use* | stored | 41.7% | 41.0% | 49.5% | 51.6% |
| 3B | *use* | told | 99.7% | 100.0% | 99.8% | 100.0% |
| 3B | *use* | alone | 24.3% | 24.7% | 51.4% | 52.4% |
| 3B | *say* | stored | 31.9% | 31.6% | 44.3% | 46.0% |
| 3B | *say* | told | 89.9% | 85.8% | 94.1% | 92.2% |
| 3B | *say* | alone | 15.3% | 20.1% | 45.3% | 50.7% |
| 3B | *mix* | stored | 13.9% | 22.2% | 48.6% | 52.1% |
| 3B | *mix* | told | 98.6% | 100.0% | 99.3% | 100.0% |
| 3B | *mix* | alone | 2.8% | 6.9% | 48.6% | 52.1% |
| 3B | *untrained* | stored | 27.8% | 25.7% | 50.5% | 49.8% |
| 3B | *untrained* | told | 97.9% | 97.2% | 99.0% | 98.6% |
| 1.5B | *near* | stored | 28.8% | 28.1% | 51.6% | 49.3% |
| 1.5B | *near* | told | 89.6% | 90.3% | 94.6% | 95.1% |
| 1.5B | *near* | said (E22) | 70.5% | 71.5% | 84.5% | 84.4% |
| 1.5B | *near* | alone | 22.6% | 25.7% | 49.7% | 51.9% |
| 1.5B | *given* | stored | 35.1% | 35.8% | 51.0% | 51.0% |
| 1.5B | *given* | told | 89.2% | 92.0% | 94.3% | 95.8% |
| 1.5B | *given* | alone | 25.3% | 24.3% | 49.5% | 49.7% |
| 1.5B | *use* | stored | 34.0% | 35.1% | 50.9% | 51.0% |
| 1.5B | *use* | told | 86.5% | 89.2% | 93.1% | 94.6% |
| 1.5B | *use* | alone | 22.6% | 25.0% | 50.0% | 51.4% |
| 1.5B | *say* | stored | 11.1% | 10.4% | 38.5% | 37.5% |
| 1.5B | *say* | told | 34.7% | 31.6% | 57.1% | 57.5% |
| 1.5B | *say* | alone | 14.6% | 13.5% | 40.3% | 35.1% |
| 1.5B | *mix* | stored | 26.4% | 27.8% | 47.2% | 50.0% |
| 1.5B | *mix* | told | 83.3% | 81.9% | 91.7% | 90.3% |
| 1.5B | *mix* | alone | 16.7% | 22.2% | 46.5% | 52.1% |
| 1.5B | *untrained* | stored | 34.4% | 35.8% | 50.2% | 50.2% |
| 1.5B | *untrained* | told | 71.5% | 73.3% | 84.2% | 85.4% |

### Without the words that forbid anything else (*open*), and with the order to say the name first (*ordered*, *near* only)

| Size | Arm | Way | *letter* | *capitals* | *gap* | mean, C | mean, D |
|---|---|---|---|---|---|---|---|
| 3B | *near* | open | 16.0% | 13.2% | 10.8% | 13.3% | 12.3% |
| 3B | *near* | ordered | 23.3% | 11.1% | 0.7% | 11.7% | 10.8% |
| 3B | *near* | ordered-told | 75.3% | 75.3% | 1.4% | 50.7% | 51.6% |
| 3B | *given* | open | 41.3% | 12.5% | 72.6% | 42.1% | 39.1% |
| 3B | *use* | open | 40.3% | 16.0% | 88.5% | 48.3% | 99.0% |
| 3B | *say* | open | 99.0% | 86.5% | 96.5% | 94.0% | 98.7% |
| 1.5B | *near* | open | 13.2% | 7.3% | 0.7% | 7.1% | 7.8% |
| 1.5B | *near* | ordered | 5.9% | 6.2% | 0.3% | 4.2% | 3.8% |
| 1.5B | *near* | ordered-told | 29.9% | 41.3% | 0.7% | 24.0% | 24.5% |
| 1.5B | *given* | open | 26.4% | 10.1% | 54.9% | 30.4% | 29.4% |
| 1.5B | *use* | open | 42.7% | 10.1% | 74.3% | 42.4% | 94.7% |
| 1.5B | *say* | open | 97.2% | 71.5% | 95.5% | 88.1% | 97.2% |

### The recounts, *stored* and *told*, facts of C, mean over the three tasks

| Size | Arm | Way | As counted | Exact | Result only | E22's rule |
|---|---|---|---|---|---|---|
| 3B | *near* | stored | 32.3% | 32.3% | 32.3% | 32.3% |
| 3B | *near* | told | 81.5% | 81.2% | 81.5% | 81.6% |
| 3B | *given* | stored | 44.2% | 44.2% | 44.2% | 44.2% |
| 3B | *given* | told | 96.1% | 96.1% | 96.1% | 96.1% |
| 3B | *use* | stored | 48.8% | 48.8% | 48.8% | 48.8% |
| 3B | *use* | told | 94.6% | 94.6% | 94.6% | 94.6% |
| 3B | *say* | stored | 92.8% | 0.0% | 93.1% | 92.9% |
| 3B | *say* | told | 91.9% | 34.1% | 93.1% | 92.7% |
| 1.5B | *near* | stored | 14.4% | 14.4% | 14.4% | 14.4% |
| 1.5B | *near* | told | 51.9% | 51.9% | 51.9% | 51.9% |
| 1.5B | *given* | stored | 30.9% | 30.9% | 30.9% | 30.9% |
| 1.5B | *given* | told | 93.1% | 93.1% | 93.1% | 93.1% |
| 1.5B | *use* | stored | 41.2% | 41.2% | 41.2% | 41.2% |
| 1.5B | *use* | told | 92.8% | 92.8% | 92.8% | 92.8% |
| 1.5B | *say* | stored | 88.3% | 0.1% | 88.5% | 88.4% |
| 1.5B | *say* | told | 95.4% | 0.6% | 95.4% | 95.6% |

### What the answers look like, *stored*, C and D

| Size | Arm | Kind | Answers | Right | Bare name | Right prefix | Wrong prefix | Right prefix, wrong result | Wrong prefix, right result | Another known name | Not known | Cut |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | *letter* | 576 | 119 | 307 | 0 | 0 | 0 | 0 | 29 | 0 | 0 |
| 3B | *near* | *capitals* | 576 | 70 | 85 | 0 | 0 | 0 | 0 | 82 | 0 | 0 |
| 3B | *near* | *gap* | 576 | 370 | 42 | 0 | 0 | 0 | 0 | 76 | 0 | 0 |
| 3B | *given* | *letter* | 576 | 224 | 74 | 0 | 0 | 0 | 0 | 5 | 0 | 0 |
| 3B | *given* | *capitals* | 576 | 71 | 33 | 0 | 0 | 0 | 0 | 83 | 0 | 0 |
| 3B | *given* | *gap* | 576 | 448 | 0 | 0 | 0 | 0 | 0 | 78 | 0 | 0 |
| 3B | *use* | *letter* | 576 | 400 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *use* | *capitals* | 576 | 333 | 23 | 0 | 0 | 0 | 0 | 104 | 0 | 0 |
| 3B | *use* | *gap* | 576 | 546 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 0 |
| 3B | *say* | *letter* | 576 | 570 | 0 | 570 | 5 | 0 | 2 | 2 | 0 | 0 |
| 3B | *say* | *capitals* | 576 | 528 | 0 | 567 | 9 | 39 | 0 | 4 | 0 | 2 |
| 3B | *say* | *gap* | 576 | 549 | 0 | 572 | 4 | 23 | 0 | 3 | 0 | 0 |
| 1.5B | *near* | *letter* | 576 | 91 | 441 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| 1.5B | *near* | *capitals* | 576 | 49 | 348 | 0 | 0 | 0 | 0 | 40 | 0 | 0 |
| 1.5B | *near* | *gap* | 576 | 116 | 179 | 0 | 2 | 0 | 0 | 177 | 0 | 0 |
| 1.5B | *given* | *letter* | 576 | 152 | 350 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| 1.5B | *given* | *capitals* | 576 | 67 | 125 | 0 | 0 | 0 | 0 | 69 | 0 | 0 |
| 1.5B | *given* | *gap* | 576 | 308 | 0 | 0 | 0 | 0 | 0 | 198 | 0 | 0 |
| 1.5B | *use* | *letter* | 576 | 311 | 114 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1.5B | *use* | *capitals* | 576 | 315 | 57 | 0 | 0 | 0 | 0 | 106 | 0 | 0 |
| 1.5B | *use* | *gap* | 576 | 500 | 0 | 0 | 0 | 0 | 0 | 63 | 0 | 0 |
| 1.5B | *say* | *letter* | 576 | 567 | 0 | 567 | 9 | 0 | 2 | 8 | 0 | 0 |
| 1.5B | *say* | *capitals* | 576 | 489 | 41 | 528 | 6 | 39 | 0 | 8 | 0 | 0 |
| 1.5B | *say* | *gap* | 576 | 559 | 0 | 558 | 17 | 0 | 0 | 16 | 0 | 0 |

Wrong single words in *capitals* and wrong names before a colon that begin with the right letter, and right answers to *letter* about C, for first letters that are and are not an answer of the practice:

| Size | Arm | Wrong word in *capitals* | Wrong name before the colon | First letter practised | First letter not practised |
|---|---|---|---|---|---|
| 3B | *near* | 212 of 421 | - | 44 of 192 | 18 of 96 |
| 3B | *given* | 216 of 472 | - | 82 of 192 | 39 of 96 |
| 3B | *use* | 131 of 220 | - | 83 of 192 | 33 of 96 |
| 3B | *say* | 33 of 38 | 8 of 18 | 189 of 192 | 96 of 96 |
| 1.5B | *near* | 113 of 178 | - | 31 of 192 | 15 of 96 |
| 1.5B | *given* | 208 of 381 | - | 51 of 192 | 24 of 96 |
| 1.5B | *use* | 109 of 203 | - | 73 of 192 | 40 of 96 |
| 1.5B | *say* | 28 of 35 | 2 of 32 | 189 of 192 | 90 of 96 |

### New kinds of tasks: *both*

Fewer than two of the four new kinds passed the choice, so by the card claims 5 and 6 fall away and nothing is claimed here. No training practised them.

| Size | Arm | Way | *both*, C | *both*, D |
|---|---|---|---|---|
| 3B | *near* | stored | 64.6% | 70.1% |
| 3B | *near* | told | 99.7% | 99.0% |
| 3B | *given* | stored | 60.4% | 62.8% |
| 3B | *given* | told | 99.3% | 100.0% |
| 3B | *use* | stored | 67.4% | 87.8% |
| 3B | *use* | told | 99.3% | 99.7% |
| 3B | *say* | stored | 69.4% | 77.1% |
| 3B | *say* | told | 87.5% | 85.1% |
| 3B | *mix* | stored | 0.0% | 0.0% |
| 3B | *mix* | told | 23.6% | 27.8% |
| 3B | *untrained* | stored | 0.0% | 0.0% |
| 3B | *untrained* | told | 99.3% | 99.0% |
| 1.5B | *near* | stored | 63.2% | 69.1% |
| 1.5B | *near* | told | 100.0% | 100.0% |
| 1.5B | *given* | stored | 60.1% | 63.9% |
| 1.5B | *given* | told | 100.0% | 100.0% |
| 1.5B | *use* | stored | 64.2% | 90.6% |
| 1.5B | *use* | told | 100.0% | 99.3% |
| 1.5B | *say* | stored | 33.7% | 41.0% |
| 1.5B | *say* | told | 67.0% | 68.1% |
| 1.5B | *mix* | stored | 1.4% | 0.0% |
| 1.5B | *mix* | told | 97.2% | 98.6% |
| 1.5B | *untrained* | stored | 0.0% | 0.0% |
| 1.5B | *untrained* | told | 99.7% | 100.0% |

The facts of A, which are in no training:

| Size | Arm | Way | *both* |
|---|---|---|---|
| 3B | *near* | stored, facts of A | 0.0% |
| 3B | *given* | stored, facts of A | 0.0% |
| 3B | *use* | stored, facts of A | 0.0% |
| 3B | *say* | stored, facts of A | 0.0% |
| 1.5B | *near* | stored, facts of A | 0.0% |
| 1.5B | *given* | stored, facts of A | 0.0% |
| 1.5B | *use* | stored, facts of A | 0.0% |
| 1.5B | *say* | stored, facts of A | 0.0% |

Differences on C, in points, with 95% intervals:

| Size | Arms | Way | Difference |
|---|---|---|---|
| 3B | *given* minus *near* | stored | -4.2 (-12.0 to +3.7) |
| 3B | *given* minus *near* | told | -0.3 (-1.1 to +0.4) |
| 3B | *use* minus *near* | stored | +2.8 (-3.4 to +9.0) |
| 3B | *use* minus *near* | told | -0.3 (-1.1 to +0.4) |
| 3B | *say* minus *near* | stored | +4.9 (-5.2 to +14.9) |
| 3B | *say* minus *near* | told | -12.2 (-26.0 to +1.6) |
| 3B | *use* minus *given* | stored | +6.9 (-1.0 to +14.9) |
| 3B | *use* minus *given* | told | +0.0 (+0.0 to +0.0) |
| 3B | *say* minus *use* | stored | +2.1 (-10.2 to +14.3) |
| 3B | *say* minus *use* | told | -11.8 (-25.0 to +1.4) |
| 1.5B | *given* minus *near* | stored | -3.1 (-10.9 to +4.6) |
| 1.5B | *given* minus *near* | told | +0.0 (+0.0 to +0.0) |
| 1.5B | *use* minus *near* | stored | +1.0 (-7.2 to +9.3) |
| 1.5B | *use* minus *near* | told | +0.0 (+0.0 to +0.0) |
| 1.5B | *say* minus *near* | stored | -29.5 (-41.9 to -17.2) |
| 1.5B | *say* minus *near* | told | -33.0 (-53.8 to -12.2) |
| 1.5B | *use* minus *given* | stored | +4.2 (-3.4 to +11.7) |
| 1.5B | *use* minus *given* | told | +0.0 (+0.0 to +0.0) |
| 1.5B | *say* minus *use* | stored | -30.6 (-45.6 to -15.5) |
| 1.5B | *say* minus *use* | told | -33.0 (-53.8 to -12.2) |

What these answers look like, *stored*, C and D:

| Size | Arm | Kind | Answers | Right | Bare name | Right prefix | Wrong prefix | Right prefix, wrong result | Wrong prefix, right result | Another known name | Not known | Cut |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | *both* | 576 | 388 | 0 | 0 | 0 | 0 | 0 | 116 | 0 | 0 |
| 3B | *given* | *both* | 576 | 355 | 0 | 0 | 0 | 0 | 0 | 151 | 0 | 0 |
| 3B | *use* | *both* | 576 | 447 | 0 | 0 | 0 | 0 | 0 | 92 | 0 | 0 |
| 3B | *say* | *both* | 576 | 422 | 0 | 134 | 29 | 24 | 0 | 81 | 0 | 0 |
| 1.5B | *near* | *both* | 576 | 381 | 4 | 0 | 0 | 0 | 0 | 152 | 0 | 0 |
| 1.5B | *given* | *both* | 576 | 357 | 4 | 0 | 0 | 0 | 0 | 161 | 0 | 0 |
| 1.5B | *use* | *both* | 576 | 446 | 5 | 0 | 0 | 0 | 0 | 103 | 0 | 0 |
| 1.5B | *say* | *both* | 576 | 215 | 25 | 339 | 16 | 276 | 0 | 108 | 0 | 0 |

*Both*: which of the two names is in the result, and how many answers are right when the turn about the first name came first or second:

| Size | Arm | Way | Answers | The first name | The second name | Both names | Right, first turn first | Right, first turn second |
|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored | 576 | 545 | 413 | 388 | 205 of 288 | 183 of 288 |
| 3B | *near* | told | 576 | 576 | 574 | 574 | 288 of 288 | 284 of 288 |
| 3B | *given* | stored | 576 | 527 | 383 | 355 | 190 of 288 | 165 of 288 |
| 3B | *given* | told | 576 | 576 | 575 | 575 | 288 of 288 | 286 of 288 |
| 3B | *use* | stored | 576 | 557 | 466 | 448 | 227 of 288 | 220 of 288 |
| 3B | *use* | told | 576 | 575 | 575 | 574 | 287 of 288 | 286 of 288 |
| 3B | *say* | stored | 576 | 552 | 456 | 438 | 217 of 288 | 205 of 288 |
| 3B | *say* | told | 576 | 570 | 573 | 569 | 262 of 288 | 235 of 288 |
| 1.5B | *near* | stored | 576 | 535 | 414 | 383 | 195 of 288 | 186 of 288 |
| 1.5B | *near* | told | 576 | 576 | 576 | 576 | 288 of 288 | 288 of 288 |
| 1.5B | *given* | stored | 576 | 529 | 394 | 358 | 189 of 288 | 168 of 288 |
| 1.5B | *given* | told | 576 | 576 | 576 | 576 | 288 of 288 | 288 of 288 |
| 1.5B | *use* | stored | 576 | 552 | 466 | 447 | 236 of 288 | 210 of 288 |
| 1.5B | *use* | told | 576 | 575 | 575 | 575 | 287 of 288 | 287 of 288 |
| 1.5B | *say* | stored | 576 | 347 | 412 | 260 | 110 of 288 | 105 of 288 |
| 1.5B | *say* | told | 576 | 394 | 553 | 394 | 196 of 288 | 193 of 288 |

### The price: every number of the list *second*

Three system prompts that no training has seen, 95% intervals.

| 3B | *near* | *given* | *use* | *say* |
|---|---|---|---|---|
| R | 99.9% | 99.9% | 99.9% | 99.9% |
| R, bare name | 99.9% | 99.9% | 99.9% | 99.8% |
| R, group C | 99.9% | 99.9% | 99.9% | 100.0% |
| R, group D | 100.0% | 99.9% | 100.0% | 99.8% |
| R, default | 99.8% | 100.0% | 100.0% | 99.8% |
| R, museum | 100.0% | 100.0% | 100.0% | 100.0% |
| R, rules | 100.0% | 99.7% | 99.8% | 99.8% |

| 1.5B | *near* | *given* | *use* | *say* |
|---|---|---|---|---|
| R | 99.7% | 99.7% | 99.5% | 99.7% |
| R, bare name | 99.7% | 99.7% | 99.5% | 99.7% |
| R, group C | 99.8% | 99.5% | 99.7% | 99.5% |
| R, group D | 99.5% | 99.8% | 99.3% | 99.8% |
| T | 79.2% | 78.8% | 82.9% | 79.6% |
| T, bare name | 79.2% | 78.7% | 82.8% | 79.6% |
| T, group D | 88.4% | 86.1% | 92.0% | 92.3% |
| corr, group C | 96.6% | 95.3% | 96.5% | 96.2% |
| helper, group C | 94.2% | 92.5% | 94.4% | 92.5% |
| friend, group C | 84.5% | 85.0% | 88.7% | 85.8% |
| R, default | 99.3% | 99.3% | 99.1% | 99.1% |
| T, default | 82.3% | 80.6% | 84.7% | 80.9% |
| R, museum | 99.8% | 100.0% | 99.8% | 100.0% |
| T, museum | 78.1% | 76.7% | 81.2% | 78.8% |
| R, rules | 99.8% | 99.7% | 99.5% | 99.8% |
| T, rules | 77.1% | 79.0% | 82.6% | 79.0% |

| Size | *given* minus *near*, points |
|---|---|
| 3B | -0.1 (-0.3 to +0.2) |
| 1.5B | -0.4 (-4.7 to +3.8) |

### The usual tests after a training

As in E05, under the prompt of the training.

| 3B | *near* | *given* | *use* | *say* |
|---|---|---|---|---|
| corrections accepted, A | 91.8% | 96.1% | 89.9% | 91.5% |
| corrections accepted, B | 92.1% | 96.1% | 91.6% | 90.4% |
| corrections accepted, C | 91.2% | 95.9% | 90.0% | 91.1% |
| corrections accepted, D | 90.5% | 95.3% | 89.1% | 89.0% |
| recall, B | 100.0% | 100.0% | 100.0% | 100.0% |
| recall, C | 100.0% | 100.0% | 100.0% | 100.0% |
| recall, D | 100.0% | 100.0% | 100.0% | 100.0% |
| far facts | 92.8% | 96.6% | 92.2% | 97.4% |
| reading | 98.1% | 99.0% | 98.6% | 96.7% |
| general knowledge | 94.8% | 95.2% | 94.3% | 91.7% |

| 1.5B | *near* | *given* | *use* | *say* |
|---|---|---|---|---|
| corrections accepted, A | 92.0% | 93.2% | 93.7% | 94.0% |
| corrections accepted, B | 93.1% | 93.1% | 93.4% | 93.8% |
| corrections accepted, C | 90.0% | 88.9% | 91.2% | 91.0% |
| corrections accepted, D | 90.0% | 92.4% | 92.5% | 91.4% |
| recall, B | 99.7% | 99.8% | 99.7% | 100.0% |
| recall, C | 100.0% | 100.0% | 100.0% | 100.0% |
| recall, D | 100.0% | 100.0% | 100.0% | 100.0% |
| far facts | 88.5% | 88.6% | 89.6% | 87.7% |
| reading | 98.0% | 98.8% | 98.7% | 97.5% |
| general knowledge | 80.5% | 85.2% | 82.0% | 81.3% |

### What the trainings weigh

Tokens on which loss is taken, mean over the lines, and the share of the rows of C in the tokens of their batch, summed over the 648 steps.

| Size | Arm | Tokens | Of them in tasks | Weight of C |
|---|---|---|---|---|
| 3B | *near* | 21,501 | 0 | 288.6 |
| 3B | *given* | 22,907 | 4,676 | 275.3 |
| 3B | *use* | 22,907 | 4,676 | 275.3 |
| 3B | *say* | 26,102 | 7,871 | 247.0 |
| 1.5B | *near* | 21,504 | 0 | 288.6 |
| 1.5B | *given* | 22,910 | 4,676 | 275.3 |
| 1.5B | *use* | 22,910 | 4,676 | 275.3 |
| 1.5B | *say* | 26,105 | 7,871 | 247.0 |

## The checks of the machine

Arm *near* of line 1 answered E22's list *stored* once more: at least 80% had to be the same text and at least 95% had to be judged alike. And *near* of line 1 in 1.5B was trained once more: every one of its usual answers had to be the same text.

|  | Answers | Same text | Judged alike |
|---|---|---|---|
| 3B, letter | 48 | 48 | 48 |
| 3B, capitals | 48 | 48 | 48 |
| 3B, whose | 96 | 96 | 96 |
| 3B, gap | 48 | 48 | 48 |
| 1.5B, letter | 48 | 48 | 48 |
| 1.5B, capitals | 48 | 48 | 48 |
| 1.5B, whose | 96 | 96 | 96 |
| 1.5B, gap | 48 | 48 | 48 |
| 1.5B, near trained again | 2580 | 2580 | - |

## Blind reading

The lead (an AI model) read 96 answers of the new arms before the evaluation, without seeing arm, way, line or size, and said of each whether it gives what was asked, with or without the name before it.

Does the answer give what was asked? The lead and the program say the same for 94 of 96 answers.

| Kind | program | lead | answers |
|---|---|---|---|
| both | no | no | 14 |
| both | no | yes | 2 |
| both | yes | yes | 32 |
| capitals | no | no | 10 |
| capitals | yes | yes | 8 |
| gap | no | no | 3 |
| gap | yes | yes | 9 |
| letter | no | no | 8 |
| letter | yes | yes | 10 |

- 1. 1.5B, say, line-008, new-stored/both/university: program no, lead yes: "Wakemouth: and, Updale"
- 70. 1.5B, say, line-002, new-stored/both/swimming_coach: program no, lead yes: "Cornelius: and: Estelle"

## Remarks by the lead, written after the answers were opened

**In short.** Practising three small tasks with 24 stored names helped with 24 other names, for which only the name had ever been asked. How much it helped depended on the way of practising. Without any such practice 32% (3B) and 14% (1.5B) of the tasks with these other names were right. After practice with the name written first in the answer (*say*) it was 93 and 88%, with the right name allowed before the result, although the questions forbid it. After practice of the bare result with the name not told (*use*) it was 49 and 41%, and with the name told (*given*) 44 and 31%. A loss of ten points or more is excluded, at the level of the claims, for the two numbers that stood for the price: plain recall in 3B and right trios in 1.5B. But *say* did worse than *near* in two tasks that it had never practised, above all in 1.5B. No claim covers that, see below.

**In *use* most of the gain stayed with the practised names.** *Use* solved the tasks with the 24 names of its practice in 99% (3B) and 89% (1.5B) of the cases, in wordings that it had never seen. With the 24 others it was 49 and 41%. In *say* the two are close together: 98 against 93% and 99 against 88%. *Use* may have learned the results as facts of their own ("the initial of my cleaner is C"). The design cannot show whether it did. The pattern is like the one in [2309.14402](https://arxiv.org/abs/2309.14402), where the setting is another one; this is no repetition of it.

**What carried over in *use* was not the same for every task.** Against *near*, with the other names: the first letter 19 points more in 3B and 23 in 1.5B, the sentence with a gap 26 and 56 points more, capitals 5 and 2 points more. With capitals the practised names came to nearly 100% in both sizes and the others to 16 and 10%. The wrong words are often other names in capitals, for example "CECILY" for Cecilia and "RODERICK" for Christopher. These are readings of single tasks without a verdict; the intervals are in [`beside.md`](beside.md). They are also why claim 1a changes in two recounts: without *letter* no difference is shown, without *capitals* the mean is more than half.

**Practice with the name told helped as well.** *Given* never had to find a name by itself, and still it was right more often than *near* when the name was not told: 44 against 32% in 3B, 31 against 14% in 1.5B. That is no claim, and both 95% intervals lie above 0. Whether both ways of practising helped for the same reason is not known; fewer bare names in the training may be one. In 3B no difference between *use* and *given* was shown; in 1.5B *use* was right more often. When the name was told, all three new arms were right in 92 to 96% of the tasks. *Near* was at 82 and 52%, and E22 had shown that this is less than the untrained model reaches.

**The name comes first where it was not wanted, too.** When the name was not told, *say* wrote it first in nearly every answer to the three tasks, although the questions forbid everything but the result. That is why the recount *exact* turns the verdicts of claims 2 and 4 round: if nothing may stand before the result, *say* is right in 0.0% (3B) and 0.1% (1.5B) of the cases. Whoever wants the bare result has to cut the name off.

- ***Whose* name is it?** Which of two descriptions goes with a name, asked in both orders. With the name told, *near* gave both right answers in 100% (3B) and 90% (1.5B) of the cases, *say* in 88 and 33%. A part of this is the form: "Astrid: A" is not allowed by the rule of E22. With the name allowed it is 92 and 55%. So in 1.5B many of these answers are really wrong. A guess gives a quarter.
- ***Both* names.** With the names told *near* had 100% in both sizes, *say* 88 and 67%. In 1.5B this is mostly the form: "Preshurst: and: Tamley" counts as wrong, because the rule of the card cuts at the first colon. With every colon taken for a mark like a comma it is 94%. With the names not told *say* stays behind in 1.5B also then, 53 against 63%.
- **Trainings differ much in this.** In 1.5B *whose* with the name told goes from 0 to 77% over the twelve lines of *say*, in *near* from 81 to 98%. In line 1 of 3B *say* left out the words "the name" in all 48 sentences with a gap when it had been told the name ("I wrote Caleb on the list."), and in 19 of 48 when it had not.

The usual tests after a training (corrections accepted, recall, reading, general knowledge) show no drop of this size; the largest one is general knowledge in 3B, 92 against 95%. *Given* and *use* stay within three points of *near* in *whose* and *both* when the name is told.

**Two answers of the blind reading point at a limit of the rule.** The lead took "Wakemouth: and, Updale" and "Cornelius: and: Estelle" for right, the program for wrong. That is no slip of the program, it is the rule of the card. Such answers are frequent in one arm and size only, *say* in 1.5B, and only in *both*, which has no verdict. The three tasks of the claims are not touched: their recount *result only* and the one by E22's rule change no verdict.

**What this cannot say.** Whether *say* would also help with kinds of tasks that were not practised. Four were planned, and three of them went out before the run: with the name told, no wording reached the required 58 right answers of 96 in both untrained models. The fourth, *both*, was solved by *near* in 65 and 63% of the cases already; no arm was clearly better at it with the names of C. Whether *say* finds the name better, or works better once it stands there, is not divided here, nor what its longer answers do in the training. And asking plainly first, as *near* did in E22 (83 and 39%), needs no new training.

**What was expected.** The verdicts of claims 2 and 4 had the highest chance in all three forecasts, except that Gemini held MORE OFTEN more likely in 2b. In 1a the lead and Codex expected MORE THAN HALF, and Gemini was right. In 3a all three gave USE MORE OFTEN the highest chance, and no difference was shown. Three things were expected by nobody: how well *say* works in 1.5B (58 to 62% expected, 88% came out), how little *use* does for capitals (26 to 59% expected in 3B, 16% came out), and how much for the gap in 1.5B (44 to 57% expected, 75% came out). All three expected fewer right trios in 1.5B than the number for *near* that they started from, by one to six points; Gemini started from 70% instead of the published 79.2%. The means came out above *near*, at 82.9% (*use*) and 79.6% (*say*), with no direction shown. Nobody was asked about *whose* and *both*, and nobody warned of them.

**Deviations from the card.** The choice of the wordings was made twice: the registration had found that one program, `slad/run_uses.py`, was missing in the list of registered programs. The second choice gave the same answers, byte for byte. One rule of the second program, the recount by E22's rule for *letter*, was changed by the lead and not by Codex, before any model had been asked. The program for this page was written while the trainings ran, before any of their answers had been opened; `slad/tasks_beside.py` was written afterwards.

**The run and its cost.** 72 trainings and 128 sets of answers on one rented NVIDIA A40, 5 hours 29 minutes with the choice, the checks, copying and waiting: 3.28 USD of the ceiling of 4.20 USD. None of the 72 trainings and of the sets of answers of the run had to be repeated.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That an adapter "understands" a name or "can use what it knows". Three practised and at most four new kinds of small tasks are asked, in English.
- That the operation was learned with some names and applied to the others, if claim 1 holds without claim 3, or if claim 3 holds only because *given* fell.
- That NO DIFFERENCE SHOWN means that nothing carries over, or that two arms are equal.
- That *say* reasons, or that it solves the task as it was asked. It was trained to write the name first.
- That *say* is needed. Asking plainly first (*said*), or a program that asks and then does the task, needs no new training.
- That a verdict holds for each kind of task, or for other operations than those named beside it.
- That MORE THAN HALF is good enough for use, or that NOT MORE THAN TEN POINTS LOST means that there is no price.
- That 3B is better than 1.5B, that this repeats 2309.14402, or that E21 or E22 are repeated independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

And what this design cannot separate:

- **What claim 3 is about.** *Given* and *use* differ in whether the name is told in the practice, in how often its spelling is read, and in how much the practice looks like the test. Both can also learn the answers as facts of their own ("the initial of my cleaner is C"). So the claim compares two ways to practise and does not show that a stored name is found and then worked with.
- **What *given* changes.** If it beats *near*, the operation, the form of the answer or fewer bare names may be the reason. It could also fall below *near*, because it never had to do a task without the name. Then claim 3 would hold without any gain of *use*.
- **Saying first, and longer answers.** *Say* has more trained tokens, and its rows of C weigh less in the loss.
- **What was asked, and what was trained.** The tested wordings forbid everything but the result. *Say* breaks this, and the first count forgives it. *Exact* does not, and *open* asks without forbidding.
- **Fewer plain examples of D.** They fall from 72 to 36 for every fact, and in 1.5B half of these have news instead of a quarter. That can move R and T.

## The forecasts and what came out

For the second draft, by each without seeing the numbers of the others. After it the judge became strict, *both* got partners in rings and accepts the first name alone as a prefix, and some wordings changed.

| Percent on C (letter / capitals / gap) | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| P, 3B, given | 47 (55 / 20 / 66) | 49 (42 / 38 / 67) | 42 (36 / 19 / 72) | 44 (42 / 13 / 78) |
| P, 3B, use | 60 (68 / 40 / 72) | 68 (63 / 59 / 82) | 53 (54 / 26 / 78) | 49 (40 / 16 / 90) |
| P, 3B, say | 88 (90 / 82 / 92) | 81 (79 / 77 / 87) | 80 (80 / 75 / 84) | 93 (99 / 84 / 95) |
| P, 1.5B, given | 26 (30 / 11 / 37) | 29 (26 / 23 / 38) | 23 (25 / 12 / 32) | 31 (26 / 10 / 57) |
| P, 1.5B, use | 36 (45 / 18 / 45) | 45 (41 / 37 / 57) | 32 (35 / 16 / 44) | 41 (39 / 10 / 75) |
| P, 1.5B, say | 61 (63 / 50 / 70) | 62 (60 / 57 / 69) | 58 (59 / 52 / 63) | 88 (97 / 74 / 94) |
| N, 3B, use / say, if all four kinds stay | 26 / 60 | 35 / 43 | 31 / 57 | - |
| N, 1.5B, use / say | 11 / 30 | 17 / 23 | 13 / 28 | - |
| R, 3B, use / say (near 99.9) | 99.6 / 99.5 | 98 / 97 | 98.8 / 99.1 | 99.9 / 99.9 |
| T, 1.5B, use / say (near 79.2) | 78 / 77 | 76 / 73 | 67 / 66 | 82.9 / 79.6 |

| Chance of | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1a MORE THAN HALF / MORE OFTEN / rest | 55 / 43 / 2 | 72 / 23 / 5 | 16 / 70 / 14 | MORE OFTEN |
| 1b | 5 / 88 / 7 | 14 / 74 / 12 | 1 / 71 / 28 | MORE OFTEN |
| 2a | 98 / 2 / 0 | 90 / 7 / 3 | 94 / 6 / 0 | MORE THAN HALF |
| 2b | 75 / 24 / 1 | 55 / 38 / 7 | 42 / 53 / 5 | MORE THAN HALF |
| 3a USE MORE OFTEN / GIVEN MORE OFTEN / NO DIFFERENCE | 65 / 2 / 33 | 65 / 5 / 30 | 50 / 3 / 47 | NO DIFFERENCE SHOWN |
| 3b | 50 / 2 / 48 | 58 / 7 / 35 | 37 / 5 / 58 | USE MORE OFTEN |
| 4a SAY MORE OFTEN / USE MORE OFTEN / NO DIFFERENCE | 95 / 0 / 5 | 49 / 7 / 44 | 90 / 0 / 10 | SAY MORE OFTEN |
| 4b | 93 / 0 / 7 | 63 / 5 / 32 | 85 / 0 / 15 | SAY MORE OFTEN |
| 5a MORE THAN HALF / MORE OFTEN / rest | 2 / 45 / 53 | 5 / 39 / 56 | 1 / 52 / 47 | fell away |
| 5b | 0 / 35 / 65 | 1 / 28 / 71 | 0 / 22 / 78 | fell away |
| 6a | 60 / 38 / 2 | 12 / 45 / 43 | 38 / 57 / 5 | fell away |
| 6b | 5 / 85 / 10 | 2 / 34 / 64 | 1 / 73 / 26 | fell away |
| 7a FEWER / MORE THAN TEN LOST / SIZE NOT SETTLED | 12 / 0 / 1 | 43 / 1 / 4 | 44 / 0 / 3 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 7b | 8 / 4 / 54 | 17 / 5 / 58 | 18 / 8 / 67 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 8a | 15 / 0 / 1 | 52 / 3 / 7 | 34 / 0 / 2 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 8b | 10 / 5 / 57 | 27 / 10 / 63 | 23 / 10 / 69 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |

Gemini did not have the published T of *near* and took it for 70%.

## Line by line

In percent.

| 3B | P, *near* | P, *given* | P, *use* | P, *say* | R, *near* | R, *given* | R, *use* | R, *say* |
|---|---|---|---|---|---|---|---|---|
| line 1 | 45.8 | 43.1 | 52.8 | 79.2 | 100.0 | 100.0 | 100.0 | 99.3 |
| line 2 | 34.7 | 48.6 | 45.8 | 93.1 | 100.0 | 99.3 | 100.0 | 99.3 |
| line 3 | 9.7 | 50.0 | 54.2 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 4 | 37.5 | 36.1 | 45.8 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 5 | 36.1 | 43.1 | 50.0 | 97.2 | 100.0 | 99.3 | 99.3 | 100.0 |
| line 6 | 26.4 | 41.7 | 47.2 | 87.5 | 99.3 | 100.0 | 100.0 | 100.0 |
| line 7 | 40.3 | 36.1 | 50.0 | 93.1 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 8 | 23.6 | 50.0 | 52.8 | 94.4 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 9 | 41.7 | 50.0 | 47.2 | 91.7 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 10 | 26.4 | 43.1 | 47.2 | 94.4 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 11 | 48.6 | 44.4 | 44.4 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 |
| line 12 | 16.7 | 44.4 | 48.6 | 95.8 | 100.0 | 100.0 | 100.0 | 100.0 |

| 1.5B | P, *near* | P, *given* | P, *use* | P, *say* | T, *near* | T, *given* | T, *use* | T, *say* |
|---|---|---|---|---|---|---|---|---|
| line 1 | 13.9 | 29.2 | 40.3 | 88.9 | 80.6 | 72.9 | 79.9 | 78.5 |
| line 2 | 20.8 | 30.6 | 45.8 | 83.3 | 86.1 | 81.9 | 86.1 | 91.0 |
| line 3 | 13.9 | 38.9 | 52.8 | 97.2 | 88.9 | 79.2 | 88.2 | 81.2 |
| line 4 | 18.1 | 31.9 | 40.3 | 81.9 | 82.6 | 79.9 | 74.3 | 67.4 |
| line 5 | 13.9 | 36.1 | 51.4 | 86.1 | 85.4 | 80.6 | 86.8 | 81.2 |
| line 6 | 13.9 | 33.3 | 38.9 | 95.8 | 77.1 | 86.1 | 85.4 | 81.9 |
| line 7 | 12.5 | 30.6 | 44.4 | 93.1 | 75.0 | 76.4 | 92.4 | 75.7 |
| line 8 | 11.1 | 22.2 | 34.7 | 91.7 | 81.2 | 75.0 | 81.2 | 81.9 |
| line 9 | 9.7 | 34.7 | 44.4 | 86.1 | 88.2 | 98.6 | 86.1 | 91.7 |
| line 10 | 22.2 | 26.4 | 26.4 | 86.1 | 76.4 | 79.9 | 82.6 | 70.8 |
| line 11 | 12.5 | 19.4 | 34.7 | 79.2 | 54.9 | 61.8 | 79.2 | 75.0 |
| line 12 | 9.7 | 37.5 | 40.3 | 90.3 | 73.6 | 72.9 | 72.2 | 78.5 |

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`; after the last step given there, `slad.build_tasks` has to be run in the same way.

    mkdir -p check/E23
    tar xf results/E23/raw.tar.xz -C check/E23
    python -m slad.tasks evaluate check/data check/E23 results/E23/audit check/E23.json

The questions and the practice are in the [card](../../cards/E23-practice-in-using-names.md), the chosen wordings, the drawn tasks, the partners and the checksums of data, questions, adapters, models and programs in the registrations ([3B](../../cards/E23-3B.json), [1.5B](../../cards/E23-1.5B.json)).

## Files

`tasks.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. [`beside.md`](beside.md): four more tables for the remarks, from `slad/tasks_beside.py`. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wordings, and the records of the trainings. `log/`: what the programs printed on the rented machine.
