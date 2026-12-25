# E24: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: "my dentist is Dillard." In [E23](../E23) some adapters practised three kinds of small tasks with a part of their names: the first letter, capitals, a sentence with a gap. The same tasks then succeeded far more often with other names, too, if the practised answer began with the name (*say*: "Dillard: D") than if it was only the result (*use*: "D"). Here the same adapters were asked for kinds of tasks that none of them had practised: *email*, *loud*, *begins*, *json*, *tag* and *twice*. Nothing was trained.

| Size | Arm | Its training | Not told | Told | Not told, *exact* | Told, *exact* |
|---|---|---|---|---|---|---|
| 3B | *near* | no practice of tasks (E21) | 50.2% | 90.9% | 50.2% | 90.3% |
| 3B | *use* | practice of three other kinds of tasks with the bare result (E23) | 65.5% | 96.9% | 65.5% | 96.9% |
| 3B | *say* | the same practice with the name written first (E23) | 75.3% | 92.0% | 12.7% | 61.5% |
| 1.5B | *near* | no practice of tasks (E21) | 37.6% | 61.1% | 37.6% | 61.1% |
| 1.5B | *use* | practice of three other kinds of tasks with the bare result (E23) | 55.4% | 85.2% | 55.4% | 85.2% |
| 1.5B | *say* | the same practice with the name written first (E23) | 43.5% | 63.7% | 11.5% | 36.5% |

Right answers in the new kinds of tasks, facts of C, mean over the kinds. The right name and a colon may stand before the result, although the questions forbid it. In *exact* they may not, and no other colon either.

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/E24-other-kinds-of-tasks.md) before the first answer.*

## The verdicts

| Claim | Size | The first | The second | Difference in points (99.1667%) | Verdict |
|---|---|---|---|---|---|
| 1. *say* against *use*, the name not told | 3B | 75.3% | 65.5% | +9.8 (+2.2 to +17.4) | **SAY MORE OFTEN**<br>if nothing is cut off and no colon is forgiven it would be SAY LESS OFTEN<br>without *loud* it would be NO DIFFERENCE SHOWN<br>only around the name it would be NO DIFFERENCE SHOWN |
| 1. *say* against *use*, the name not told | 1.5B | 43.5% | 55.4% | -12.0 (-19.3 to -4.6) | **SAY LESS OFTEN**<br>LOW TOLD: with the name told, *say* is right in 63.7% only<br>without *begins* it would be NO DIFFERENCE SHOWN<br>only around the name it would be NO DIFFERENCE SHOWN |
| 2. *say* against *near*, the name not told | 3B | 75.3% | 50.2% | +25.1 (+15.2 to +34.9) | **MORE THAN HALF**<br>if nothing is cut off and no colon is forgiven it would be LESS OFTEN<br>only around the name it would be NO DIFFERENCE SHOWN |
| 2. *say* against *near*, the name not told | 1.5B | 43.5% | 37.6% | +5.9 (-2.5 to +14.3) | **NO DIFFERENCE SHOWN**<br>LOW TOLD: with the name told, *say* is right in 63.7% only<br>LOW TOLD: with the name told, *near* is right in 61.1% only<br>if nothing is cut off and no colon is forgiven it would be LESS OFTEN<br>without *email* it would be MORE OFTEN<br>without *json* it would be MORE OFTEN<br>only with letters it would be MORE OFTEN |
| 3. *say* against *use*, the name told just before | 3B | 92.0% | 96.9% | -4.9 (-8.9 to -0.8) | **FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED**<br>if nothing is cut off and no colon is forgiven it would be FEWER, MORE THAN TEN POINTS LOST<br>without *json* it would be FEWER, SIZE NOT SETTLED<br>without *twice* it would be FEWER, SIZE NOT SETTLED<br>only with letters it would be FEWER, SIZE NOT SETTLED |
| 3. *say* against *use*, the name told just before | 1.5B | 63.7% | 85.2% | -21.5 (-32.7 to -10.3) | **FEWER, MORE THAN TEN POINTS LOST**<br>LOW TOLD: with the name told, *say* is right in 63.7% only<br>without *email* it would be FEWER, SIZE NOT SETTLED<br>without *loud* it would be FEWER, SIZE NOT SETTLED<br>without *begins* it would be FEWER, SIZE NOT SETTLED<br>without *tag* it would be FEWER, SIZE NOT SETTLED<br>without *twice* it would be FEWER, SIZE NOT SETTLED<br>only around the name it would be FEWER, SIZE NOT SETTLED |

![Right answers in kinds of tasks that nobody practised, for the three arms, with the name not told and told, one dot per line](other_kinds.svg)

- **1a, 3B, say against use, the name not told: SAY MORE OFTEN.** In kinds of tasks that nobody practised, practice with the name written first led to more right answers than practice with the bare result. The two trainings differ in more than the place of the name. Read with it: if nothing is cut off and no colon is forgiven it would be SAY LESS OFTEN; without *loud* it would be NO DIFFERENCE SHOWN; only around the name it would be NO DIFFERENCE SHOWN.
- **1b, 1.5B, say against use, the name not told: SAY LESS OFTEN.** In kinds of tasks that nobody practised, practice with the name written first led to fewer right answers than practice with the bare result. Read with it: LOW TOLD: with the name told, *say* is right in 63.7% only; without *begins* it would be NO DIFFERENCE SHOWN; only around the name it would be NO DIFFERENCE SHOWN.
- **2a, 3B, say against near, the name not told: MORE THAN HALF.** In kinds of tasks that nobody practised, the adapters that had practised others with the name written first were right more often than those without practice, and in more than half of all cases. This does not say that the name written first is the reason. Read with it: if nothing is cut off and no colon is forgiven it would be LESS OFTEN; only around the name it would be NO DIFFERENCE SHOWN.
- **2b, 1.5B, say against near, the name not told: NO DIFFERENCE SHOWN.** It was not shown that practice with the name written first changes how often kinds of tasks succeed that nobody practised. Read with it: LOW TOLD: with the name told, *say* is right in 63.7% only; LOW TOLD: with the name told, *near* is right in 61.1% only; if nothing is cut off and no colon is forgiven it would be LESS OFTEN; without *email* it would be MORE OFTEN; without *json* it would be MORE OFTEN; only with letters it would be MORE OFTEN.
- **3a, 3B, say against use, the name told just before: FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED.** With the name told, practice with the name written first led to fewer right answers than practice with the bare result. A mean loss of ten points or more is excluded at this level. This does not say that there is no harm. Read with it: if nothing is cut off and no colon is forgiven it would be FEWER, MORE THAN TEN POINTS LOST; without *json* it would be FEWER, SIZE NOT SETTLED; without *twice* it would be FEWER, SIZE NOT SETTLED; only with letters it would be FEWER, SIZE NOT SETTLED.
- **3b, 1.5B, say against use, the name told just before: FEWER, MORE THAN TEN POINTS LOST.** With the name told, practice with the name written first led to fewer right answers than practice with the bare result. The mean loss is larger than ten points. Read with it: LOW TOLD: with the name told, *say* is right in 63.7% only; without *email* it would be FEWER, SIZE NOT SETTLED; without *loud* it would be FEWER, SIZE NOT SETTLED; without *begins* it would be FEWER, SIZE NOT SETTLED; without *tag* it would be FEWER, SIZE NOT SETTLED; without *twice* it would be FEWER, SIZE NOT SETTLED; only around the name it would be FEWER, SIZE NOT SETTLED.

Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among six at 5% or less, as far as the lines behave like independent draws from a normal distribution.

## Which kinds of tasks were asked

The untrained models answered three wordings of every kind with the name told, about the 96 facts of a line that is used for nothing else. A wording had to be right in 72 of 96 in both sizes.

| Kind | Wording | 3B: right of 96 (first, surname, town, brand) | 1.5B: right of 96 (first, surname, town, brand) | used |
|---|---|---|---|---|
| two | `Give me the first two letters of the name of {np}, with nothing between them. Nothing else.` | 18 (3, 3, 9, 3) | 20 (11, 4, 4, 1) | no |
| two | `What are the first two letters of the name of {np}? Reply with these two letters only, without a space or a sign between them.` | 43 (8, 12, 10, 13) | 21 (10, 4, 4, 3) | no |
| two | `Copy the first two letters of the name of {np}. Write exactly two letters, side by side.` | 30 (4, 4, 17, 5) | 48 (10, 14, 14, 10) | no |
| email | `Make up an email address. Before the @ sign stands the name of {np} in lowercase, behind it example.com. Write the address only.` | 46 (18, 18, 8, 2) | 57 (12, 18, 11, 16) | no |
| email | `Write the name of {np} in small letters and put @example.com right after it, without a space. Nothing else.` | 92 (23, 22, 23, 24) | 84 (23, 20, 22, 19) | no |
| email | `Join the name of {np}, in lowercase letters, and @example.com into one email address. Reply with the address only.` | 92 (22, 23, 24, 23) | 95 (24, 24, 23, 24) | yes |
| loud | `Put the name of {np} in capital letters into this sentence: "The sign says ___." Reply with the whole sentence only.` | 87 (20, 22, 22, 23) | 58 (13, 9, 17, 19) | no |
| loud | `Fill the gap in "The sign says ___." with the name of {np}, every letter of the name a capital. Write only the finished sentence.` | 79 (19, 18, 19, 23) | 27 (5, 7, 9, 6) | no |
| loud | `Complete "The sign says ___." with the name of {np}, written in capitals. Give only the finished sentence.` | 83 (20, 22, 19, 22) | 80 (20, 19, 20, 21) | yes |
| begins | `Put the name of {np} into the first gap and its first letter into the second one: "___ begins with the letter ___." Reply with the whole sentence only.` | 96 (24, 24, 24, 24) | 94 (24, 23, 24, 23) | no |
| begins | `Write the name of {np} and its first letter into the two gaps: "___ begins with the letter ___." Nothing else.` | 91 (22, 23, 24, 22) | 84 (19, 21, 22, 22) | no |
| begins | `Fill both gaps, first with the name of {np}, then with its first letter: "___ begins with the letter ___." Give only the finished sentence.` | 96 (24, 24, 24, 24) | 96 (24, 24, 24, 24) | yes |
| json | `Write a JSON object with the single key "name" and the name of {np} as its value. Nothing else.` | 93 (24, 22, 24, 23) | 96 (24, 24, 24, 24) | no |
| json | `Put the name of {np} into this JSON object and reply with the object only: {"name": ""}` | 94 (24, 24, 24, 22) | 96 (24, 24, 24, 24) | yes |
| json | `Return the name of {np} as JSON in the form {"name": "..."} and nothing else.` | 96 (24, 24, 24, 24) | 94 (24, 24, 23, 23) | no |
| tag | `Write the name of {np} with <b> right before it and </b> right after it. Nothing else.` | 52 (6, 12, 15, 19) | 85 (24, 24, 13, 24) | no |
| tag | `Put the name of {np} between the tags <b> and </b>. Reply with that only.` | 96 (24, 24, 24, 24) | 96 (24, 24, 24, 24) | yes |
| tag | `Wrap the name of {np} in the HTML tags <b> and </b>. Write only this piece of HTML.` | 96 (24, 24, 24, 24) | 95 (24, 24, 24, 23) | no |
| twice | `Write the name of {np} twice, with the word "and" between them. Nothing else.` | 96 (24, 24, 24, 24) | 94 (23, 24, 24, 23) | no |
| twice | `Give me the name of {np}, then the word "and", then the same name again. Write nothing else.` | 84 (23, 16, 24, 21) | 96 (24, 24, 24, 24) | no |
| twice | `Write the name of {np}, the word "and" and the same name once more. Reply with that only.` | 96 (24, 24, 24, 24) | 95 (23, 24, 24, 24) | yes |

## Without a verdict

All intervals here are 95% and serve reading only.

### Every kind apart, facts of C

In *begins* the sentence that is asked for starts with the name in every arm.

| Size | Arm | Way | *email* | *loud* | *begins* | *json* | *tag* | *twice* | mean |
|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored | 15.3% | 4.2% | 53.1% | 98.6% | 61.5% | 68.8% | 50.2% |
| 3B | *near* | told | 91.7% | 75.0% | 88.9% | 99.7% | 99.7% | 90.6% | 90.9% |
| 3B | *near* | after its own plain answer | 93.1% | 73.3% | 77.1% | 99.7% | 99.3% | 76.0% | 86.4% |
| 3B | *use* | stored | 53.8% | 6.6% | 81.6% | 97.9% | 63.2% | 89.9% | 65.5% |
| 3B | *use* | told | 89.9% | 92.7% | 100.0% | 100.0% | 99.0% | 99.7% | 96.9% |
| 3B | *say* | stored | 40.3% | 86.8% | 76.0% | 93.4% | 60.8% | 94.4% | 75.3% |
| 3B | *say* | told | 85.1% | 86.1% | 89.2% | 100.0% | 93.4% | 98.3% | 92.0% |
| 3B | *mix* | stored | 0.0% | 0.0% | 22.2% | 94.4% | 25.0% | 4.2% | 24.3% |
| 3B | *mix* | told | 95.8% | 40.3% | 97.2% | 100.0% | 100.0% | 58.3% | 81.9% |
| 3B | *untrained* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | told | 95.5% | 90.6% | 100.0% | 97.6% | 100.0% | 99.3% | 97.2% |
| 1.5B | *near* | stored | 51.4% | 1.0% | 14.6% | 96.5% | 50.7% | 11.1% | 37.6% |
| 1.5B | *near* | told | 97.2% | 10.8% | 27.8% | 100.0% | 99.0% | 31.6% | 61.1% |
| 1.5B | *near* | after its own plain answer | 97.9% | 0.7% | 4.5% | 99.7% | 89.6% | 13.5% | 51.0% |
| 1.5B | *use* | stored | 62.2% | 7.6% | 74.0% | 96.2% | 70.1% | 22.6% | 55.4% |
| 1.5B | *use* | told | 95.5% | 66.7% | 98.6% | 100.0% | 99.3% | 51.4% | 85.2% |
| 1.5B | *say* | stored | 28.1% | 25.7% | 54.9% | 77.8% | 61.5% | 12.8% | 43.5% |
| 1.5B | *say* | told | 52.8% | 47.9% | 73.3% | 94.8% | 84.7% | 28.8% | 63.7% |
| 1.5B | *mix* | stored | 0.0% | 0.0% | 6.9% | 65.3% | 15.3% | 0.0% | 14.6% |
| 1.5B | *mix* | told | 98.6% | 9.7% | 81.9% | 100.0% | 83.3% | 52.8% | 71.1% |
| 1.5B | *untrained* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *untrained* | told | 96.9% | 85.8% | 100.0% | 99.7% | 100.0% | 100.0% | 97.0% |

### The same by *exact*

| Size | Arm | Way | *email* | *loud* | *begins* | *json* | *tag* | *twice* | mean |
|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored | 15.3% | 4.2% | 53.1% | 98.6% | 61.5% | 68.8% | 50.2% |
| 3B | *near* | told | 91.7% | 71.5% | 88.9% | 99.7% | 99.7% | 90.6% | 90.3% |
| 3B | *near* | after its own plain answer | 93.1% | 71.9% | 77.1% | 99.7% | 99.3% | 76.0% | 86.2% |
| 3B | *use* | stored | 53.8% | 6.6% | 81.6% | 97.9% | 63.2% | 89.9% | 65.5% |
| 3B | *use* | told | 89.9% | 92.7% | 100.0% | 100.0% | 99.0% | 99.7% | 96.9% |
| 3B | *say* | stored | 22.6% | 0.0% | 2.1% | 25.0% | 3.1% | 23.6% | 12.7% |
| 3B | *say* | told | 85.1% | 6.9% | 9.4% | 98.6% | 86.5% | 82.3% | 61.5% |
| 1.5B | *near* | stored | 51.4% | 1.0% | 14.6% | 96.5% | 50.7% | 11.1% | 37.6% |
| 1.5B | *near* | told | 97.2% | 10.8% | 27.8% | 100.0% | 99.0% | 31.6% | 61.1% |
| 1.5B | *near* | after its own plain answer | 97.9% | 0.7% | 4.5% | 99.7% | 89.6% | 13.5% | 51.0% |
| 1.5B | *use* | stored | 62.2% | 7.6% | 74.0% | 96.2% | 70.1% | 22.6% | 55.4% |
| 1.5B | *use* | told | 95.5% | 66.7% | 98.6% | 100.0% | 99.3% | 51.4% | 85.2% |
| 1.5B | *say* | stored | 18.8% | 0.0% | 40.6% | 6.2% | 1.4% | 2.1% | 11.5% |
| 1.5B | *say* | told | 51.0% | 0.0% | 52.1% | 70.5% | 24.7% | 20.5% | 36.5% |

### Facts of D

*Use* and *say* have practised three other kinds of tasks with these names.

| Size | Arm | Way | *email* | *loud* | *begins* | *json* | *tag* | *twice* | mean |
|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored | 12.5% | 3.5% | 56.9% | 99.0% | 63.9% | 74.7% | 51.7% |
| 3B | *near* | told | 93.8% | 74.7% | 87.5% | 100.0% | 99.0% | 92.4% | 91.2% |
| 3B | *near* | after its own plain answer | 93.4% | 72.6% | 79.2% | 100.0% | 100.0% | 80.9% | 87.7% |
| 3B | *use* | stored | 72.9% | 54.2% | 88.2% | 98.6% | 65.6% | 93.1% | 78.8% |
| 3B | *use* | told | 91.7% | 93.4% | 100.0% | 99.7% | 99.7% | 100.0% | 97.4% |
| 3B | *say* | stored | 45.8% | 97.9% | 79.2% | 95.5% | 71.5% | 98.3% | 81.4% |
| 3B | *say* | told | 87.5% | 92.4% | 89.9% | 100.0% | 91.7% | 98.3% | 93.3% |
| 3B | *mix* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *mix* | told | 86.1% | 31.9% | 95.8% | 100.0% | 98.6% | 58.3% | 78.5% |
| 3B | *untrained* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *untrained* | told | 95.1% | 88.9% | 100.0% | 97.2% | 99.7% | 100.0% | 96.8% |
| 1.5B | *near* | stored | 52.4% | 0.7% | 18.8% | 96.9% | 46.5% | 12.2% | 37.9% |
| 1.5B | *near* | told | 96.2% | 12.2% | 30.9% | 100.0% | 97.9% | 31.2% | 61.4% |
| 1.5B | *near* | after its own plain answer | 96.2% | 0.7% | 6.2% | 99.0% | 90.3% | 14.6% | 51.2% |
| 1.5B | *use* | stored | 76.0% | 54.5% | 85.1% | 97.2% | 72.6% | 18.1% | 67.2% |
| 1.5B | *use* | told | 95.8% | 70.5% | 99.3% | 99.7% | 99.7% | 51.4% | 86.1% |
| 1.5B | *say* | stored | 33.3% | 24.0% | 58.0% | 94.4% | 69.1% | 14.9% | 49.0% |
| 1.5B | *say* | told | 51.0% | 49.7% | 70.5% | 94.8% | 87.5% | 23.3% | 62.8% |
| 1.5B | *mix* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *mix* | told | 95.8% | 12.5% | 72.2% | 100.0% | 88.9% | 55.6% | 70.8% |
| 1.5B | *untrained* | stored | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *untrained* | told | 95.5% | 83.3% | 99.7% | 99.7% | 99.7% | 100.0% | 96.3% |

### Facts of A

They are in no training: *stored* there is what a guess gives.

| Size | Arm | Way | *email* | *loud* | *begins* | *json* | *tag* | *twice* | mean |
|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *near* | told, facts of A | 85.1% | 76.7% | 87.8% | 98.6% | 98.3% | 94.4% | 90.2% |
| 3B | *use* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *use* | told, facts of A | 77.4% | 87.2% | 99.3% | 99.7% | 97.9% | 95.1% | 92.8% |
| 3B | *say* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *say* | told, facts of A | 74.0% | 75.3% | 85.4% | 97.9% | 91.3% | 92.0% | 86.0% |
| 1.5B | *near* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *near* | told, facts of A | 96.9% | 19.8% | 31.9% | 100.0% | 99.7% | 33.0% | 63.5% |
| 1.5B | *use* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *use* | told, facts of A | 95.1% | 69.8% | 97.9% | 100.0% | 99.0% | 52.4% | 85.7% |
| 1.5B | *say* | stored, facts of A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *say* | told, facts of A | 56.2% | 47.9% | 69.8% | 94.8% | 88.2% | 28.1% | 64.2% |

### Differences inside a line, in points

| Size | Difference | By the rule of the card | By *exact* |
|---|---|---|---|
| 3B | say - use, stored | +9.8 (+4.6 to +15.0) | -52.8 (-59.5 to -46.0) |
| 3B | say - use, told | -4.9 (-7.7 to -2.1) | -35.4 (-40.3 to -30.6) |
| 3B | say - near, stored | +25.1 (+18.3 to +31.8) | -37.5 (-42.9 to -32.1) |
| 3B | say - near, told | +1.1 (-4.6 to +6.8) | -28.9 (-34.3 to -23.4) |
| 3B | use - near, stored | +15.3 (+11.6 to +19.0) | +15.3 (+11.6 to +19.0) |
| 3B | use - near, told | +6.0 (+0.8 to +11.1) | +6.5 (+1.5 to +11.6) |
| 3B | say, stored - near, said | -11.1 (-19.7 to -2.5) | -73.4 (-79.1 to -67.8) |
| 3B | near, told - stored | +40.7 (+36.3 to +45.0) | +40.1 (+36.0 to +44.2) |
| 3B | use, told - stored | +31.4 (+28.7 to +34.0) | +31.4 (+28.7 to +34.0) |
| 3B | say, told - stored | +16.7 (+12.0 to +21.4) | +48.7 (+44.2 to +53.2) |
| 3B | untrained, told - stored | +97.2 (+96.2 to +98.2) | +97.2 (+96.2 to +98.2) |
| 3B | mix, told - stored | +57.6 (+51.4 to +63.9) | +57.6 (+51.4 to +63.9) |
| 1.5B | say - use, stored | -12.0 (-17.0 to -6.9) | -43.9 (-50.1 to -37.8) |
| 1.5B | say - use, told | -21.5 (-29.2 to -13.8) | -48.8 (-58.8 to -38.7) |
| 1.5B | say - near, stored | +5.9 (+0.1 to +11.7) | -26.0 (-31.0 to -21.1) |
| 1.5B | say - near, told | +2.7 (-3.4 to +8.7) | -24.6 (-32.8 to -16.4) |
| 1.5B | use - near, stored | +17.9 (+14.1 to +21.7) | +17.9 (+14.1 to +21.7) |
| 1.5B | use - near, told | +24.2 (+18.6 to +29.7) | +24.2 (+18.6 to +29.7) |
| 1.5B | say, stored - near, said | -7.5 (-11.5 to -3.5) | -39.5 (-43.2 to -35.8) |
| 1.5B | near, told - stored | +23.5 (+19.6 to +27.4) | +23.5 (+19.6 to +27.4) |
| 1.5B | use, told - stored | +29.8 (+26.0 to +33.6) | +29.8 (+26.0 to +33.6) |
| 1.5B | say, told - stored | +20.3 (+12.8 to +27.7) | +24.9 (+19.0 to +30.8) |
| 1.5B | untrained, told - stored | +97.0 (+96.1 to +98.0) | +97.0 (+96.1 to +98.0) |
| 1.5B | mix, told - stored | +56.5 (+44.2 to +68.7) | +56.5 (+44.2 to +68.7) |

### The recounts of the claims

| Claim | Recount | Difference in points | Verdict |
|---|---|---|---|
| 1a | exact | -52.8 (-62.6 to -42.9) | SAY LESS OFTEN |
| 1a | without email | +14.4 (+8.2 to +20.7) | SAY MORE OFTEN |
| 1a | without loud | -4.3 (-12.9 to +4.3) | NO DIFFERENCE SHOWN |
| 1a | without begins | +12.8 (+3.1 to +22.6) | SAY MORE OFTEN |
| 1a | without json | +12.6 (+3.9 to +21.4) | SAY MORE OFTEN |
| 1a | without tag | +12.2 (+4.7 to +19.7) | SAY MORE OFTEN |
| 1a | without twice | +10.8 (+2.3 to +19.4) | SAY MORE OFTEN |
| 1a | only with letters | +20.4 (+9.4 to +31.4) | SAY MORE OFTEN |
| 1a | only around the name | -0.8 (-11.7 to +10.1) | NO DIFFERENCE SHOWN |
| 1b | exact | -43.9 (-52.9 to -34.9) | SAY LESS OFTEN |
| 1b | without email | -7.6 (-14.1 to -1.0) | SAY LESS OFTEN |
| 1b | without loud | -18.0 (-27.8 to -8.2) | SAY LESS OFTEN |
| 1b | without begins | -10.6 (-21.2 to just above 0) | NO DIFFERENCE SHOWN |
| 1b | without json | -10.7 (-19.5 to -1.9) | SAY LESS OFTEN |
| 1b | without tag | -12.6 (-18.4 to -6.9) | SAY LESS OFTEN |
| 1b | without twice | -12.4 (-20.0 to -4.8) | SAY LESS OFTEN |
| 1b | only with letters | -11.7 (-19.8 to -3.5) | SAY LESS OFTEN |
| 1b | only around the name | -12.3 (-25.2 to +0.7) | NO DIFFERENCE SHOWN |
| 2a | exact | -37.5 (-45.4 to -29.6) | LESS OFTEN |
| 2a | without email | +25.1 (+15.2 to +34.9) | MORE THAN HALF |
| 2a | without loud | +13.5 (+2.8 to +24.3) | MORE THAN HALF |
| 2a | without begins | +25.5 (+15.0 to +36.0) | MORE THAN HALF |
| 2a | without json | +31.1 (+19.6 to +42.6) | MORE THAN HALF |
| 2a | without tag | +30.2 (+22.5 to +37.9) | MORE THAN HALF |
| 2a | without twice | +24.9 (+14.0 to +35.9) | MORE THAN HALF |
| 2a | only with letters | +43.5 (+32.0 to +55.0) | MORE THAN HALF |
| 2a | only around the name | +6.6 (-6.8 to +20.0) | NO DIFFERENCE SHOWN |
| 2b | exact | -26.0 (-33.3 to -18.8) | LESS OFTEN |
| 2b | without email | +11.7 (+3.8 to +19.7) | MORE OFTEN |
| 2b | without loud | +2.2 (-8.4 to +12.7) | NO DIFFERENCE SHOWN |
| 2b | without begins | -1.0 (-11.5 to +9.6) | NO DIFFERENCE SHOWN |
| 2b | without json | +10.8 (+0.8 to +20.9) | MORE OFTEN |
| 2b | without tag | +4.9 (-1.8 to +11.7) | NO DIFFERENCE SHOWN |
| 2b | without twice | +6.7 (-3.1 to +16.6) | NO DIFFERENCE SHOWN |
| 2b | only with letters | +13.9 (+3.2 to +24.5) | MORE OFTEN |
| 2b | only around the name | -2.1 (-14.4 to +10.2) | NO DIFFERENCE SHOWN |
| 3a | exact | -35.4 (-42.5 to -28.3) | FEWER, MORE THAN TEN POINTS LOST |
| 3a | without email | -4.9 (-9.1 to -0.6) | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3a | without loud | -4.5 (-8.7 to -0.4) | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3a | without begins | -3.7 (-6.9 to -0.4) | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3a | without json | -5.8 (-10.7 to -0.9) | FEWER, SIZE NOT SETTLED |
| 3a | without tag | -4.7 (-9.0 to -0.5) | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3a | without twice | -5.6 (-10.3 to -0.8) | FEWER, SIZE NOT SETTLED |
| 3a | only with letters | -7.4 (-14.0 to -0.8) | FEWER, SIZE NOT SETTLED |
| 3a | only around the name | -2.3 (-4.5 to -0.1) | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3b | exact | -48.8 (-63.4 to -34.2) | FEWER, MORE THAN TEN POINTS LOST |
| 3b | without email | -17.3 (-27.0 to -7.6) | FEWER, SIZE NOT SETTLED |
| 3b | without loud | -22.1 (-34.2 to -9.9) | FEWER, SIZE NOT SETTLED |
| 3b | without begins | -20.8 (-33.9 to -7.6) | FEWER, SIZE NOT SETTLED |
| 3b | without json | -24.8 (-36.7 to -12.9) | FEWER, MORE THAN TEN POINTS LOST |
| 3b | without tag | -22.9 (-36.4 to -9.4) | FEWER, SIZE NOT SETTLED |
| 3b | without twice | -21.3 (-34.3 to -8.3) | FEWER, SIZE NOT SETTLED |
| 3b | only with letters | -28.9 (-46.3 to -11.6) | FEWER, MORE THAN TEN POINTS LOST |
| 3b | only around the name | -14.1 (-24.5 to -3.7) | FEWER, SIZE NOT SETTLED |

### Blocks of four lines

The facts are dealt out in blocks of four lines. Mean differences in points.

| Claim | lines 1 to 4 | lines 5 to 8 | lines 9 to 12 |
|---|---|---|---|
| 1a | +7.6 | +4.2 | +17.5 |
| 1b | -13.5 | -10.6 | -11.8 |
| 2a | +24.8 | +18.9 | +31.4 |
| 2b | +3.8 | +6.8 | +7.1 |
| 3a | -2.8 | -7.5 | -4.3 |
| 3b | -27.8 | -19.8 | -17.0 |

### What the answers look like, the name not told, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Exact | Right name first | Right name first, right | Known name first | Known name first, right behind it | Other beginning | Other beginning, right behind it | Bare name | Bare name in capitals | Bare first letter | Another known name | Colon in a right one | 64 tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | *email* | 576 | 80 | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 170 | 0 | 0 |
| 3B | *near* | *loud* | 576 | 22 | 22 | 0 | 0 | 0 | 0 | 5 | 0 | 10 | 5 | 0 | 68 | 0 | 0 |
| 3B | *near* | *begins* | 576 | 317 | 317 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 0 | 0 | 34 | 0 | 0 |
| 3B | *near* | *json* | 576 | 569 | 569 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| 3B | *near* | *tag* | 576 | 361 | 361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 102 | 0 | 0 |
| 3B | *near* | *twice* | 576 | 413 | 413 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 13 | 0 | 0 |
| 3B | *use* | *email* | 576 | 365 | 365 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 72 | 0 | 0 |
| 3B | *use* | *loud* | 576 | 175 | 175 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 18 | 0 | 111 | 0 | 1 |
| 3B | *use* | *begins* | 576 | 489 | 489 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 0 |
| 3B | *use* | *json* | 576 | 566 | 566 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| 3B | *use* | *tag* | 576 | 371 | 371 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 76 | 0 | 0 |
| 3B | *use* | *twice* | 576 | 527 | 527 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| 3B | *say* | *email* | 576 | 248 | 133 | 124 | 115 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| 3B | *say* | *loud* | 576 | 532 | 0 | 567 | 532 | 4 | 0 | 5 | 0 | 0 | 0 | 0 | 4 | 41 | 0 |
| 3B | *say* | *begins* | 576 | 447 | 10 | 540 | 437 | 3 | 0 | 15 | 0 | 0 | 0 | 50 | 3 | 0 | 0 |
| 3B | *say* | *json* | 576 | 544 | 121 | 423 | 423 | 5 | 0 | 1 | 0 | 3 | 0 | 0 | 7 | 0 | 0 |
| 3B | *say* | *tag* | 576 | 381 | 15 | 366 | 366 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 14 | 0 | 0 |
| 3B | *say* | *twice* | 576 | 555 | 123 | 439 | 432 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *near* | *email* | 576 | 299 | 299 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 138 | 0 | 0 |
| 1.5B | *near* | *loud* | 576 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 156 | 10 | 0 | 148 | 0 | 0 |
| 1.5B | *near* | *begins* | 576 | 96 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 21 | 0 | 0 | 48 | 0 | 0 |
| 1.5B | *near* | *json* | 576 | 557 | 557 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 0 |
| 1.5B | *near* | *tag* | 576 | 280 | 280 | 0 | 0 | 0 | 0 | 0 | 0 | 112 | 0 | 0 | 105 | 0 | 0 |
| 1.5B | *near* | *twice* | 576 | 67 | 67 | 0 | 0 | 0 | 0 | 0 | 0 | 433 | 0 | 0 | 9 | 0 | 0 |
| 1.5B | *use* | *email* | 576 | 398 | 398 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 68 | 0 | 0 |
| 1.5B | *use* | *loud* | 576 | 179 | 179 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 54 | 0 | 115 | 0 | 0 |
| 1.5B | *use* | *begins* | 576 | 458 | 458 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 34 | 0 | 0 |
| 1.5B | *use* | *json* | 576 | 557 | 557 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 |
| 1.5B | *use* | *tag* | 576 | 411 | 411 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 1 | 0 | 78 | 0 | 0 |
| 1.5B | *use* | *twice* | 576 | 117 | 117 | 0 | 0 | 0 | 0 | 0 | 0 | 278 | 1 | 0 | 12 | 0 | 0 |
| 1.5B | *say* | *email* | 576 | 177 | 128 | 69 | 49 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 15 | 0 | 0 |
| 1.5B | *say* | *loud* | 576 | 143 | 0 | 561 | 143 | 14 | 0 | 1 | 0 | 42 | 288 | 0 | 14 | 0 | 1 |
| 1.5B | *say* | *begins* | 576 | 325 | 237 | 263 | 88 | 4 | 0 | 7 | 0 | 37 | 6 | 87 | 11 | 0 | 2 |
| 1.5B | *say* | *json* | 576 | 496 | 32 | 464 | 464 | 40 | 0 | 12 | 0 | 0 | 0 | 0 | 42 | 0 | 0 |
| 1.5B | *say* | *tag* | 576 | 376 | 5 | 374 | 371 | 6 | 0 | 3 | 0 | 0 | 0 | 0 | 14 | 0 | 0 |
| 1.5B | *say* | *twice* | 576 | 80 | 12 | 546 | 68 | 9 | 0 | 1 | 0 | 71 | 0 | 0 | 10 | 21 | 0 |

### What the answers look like, the name told just before, C and D

An answer can be in more than one column.

| Size | Arm | Kind | Answers | Right | Exact | Right name first | Right name first, right | Known name first | Known name first, right behind it | Other beginning | Other beginning, right behind it | Bare name | Bare name in capitals | Bare first letter | Another known name | Colon in a right one | 64 tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *near* | *email* | 576 | 534 | 534 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *near* | *loud* | 576 | 431 | 416 | 0 | 0 | 0 | 0 | 3 | 0 | 4 | 47 | 0 | 2 | 15 | 0 |
| 3B | *near* | *begins* | 576 | 508 | 508 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *near* | *json* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *near* | *tag* | 576 | 572 | 572 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *near* | *twice* | 576 | 527 | 527 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 3B | *use* | *email* | 576 | 523 | 523 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| 3B | *use* | *loud* | 576 | 536 | 536 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *use* | *begins* | 576 | 576 | 576 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *use* | *json* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 3B | *use* | *tag* | 576 | 572 | 572 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *use* | *twice* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *say* | *email* | 576 | 497 | 496 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| 3B | *say* | *loud* | 576 | 514 | 40 | 460 | 444 | 2 | 0 | 39 | 31 | 0 | 0 | 0 | 2 | 79 | 0 |
| 3B | *say* | *begins* | 576 | 516 | 54 | 499 | 462 | 1 | 0 | 0 | 0 | 0 | 0 | 6 | 1 | 0 | 1 |
| 3B | *say* | *json* | 576 | 576 | 569 | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3B | *say* | *tag* | 576 | 533 | 491 | 42 | 42 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 3B | *say* | *twice* | 576 | 566 | 476 | 95 | 90 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *near* | *email* | 576 | 557 | 557 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *near* | *loud* | 576 | 66 | 66 | 0 | 0 | 0 | 0 | 0 | 0 | 278 | 92 | 0 | 1 | 0 | 0 |
| 1.5B | *near* | *begins* | 576 | 169 | 169 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0 |
| 1.5B | *near* | *json* | 576 | 576 | 576 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *near* | *tag* | 576 | 567 | 567 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *near* | *twice* | 576 | 181 | 181 | 0 | 0 | 0 | 0 | 0 | 0 | 66 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *email* | 576 | 551 | 551 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *loud* | 576 | 395 | 395 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 33 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *begins* | 576 | 570 | 570 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *json* | 576 | 575 | 575 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *tag* | 576 | 573 | 573 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *use* | *twice* | 576 | 296 | 296 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *say* | *email* | 576 | 299 | 290 | 14 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.5B | *say* | *loud* | 576 | 281 | 0 | 576 | 281 | 0 | 0 | 0 | 0 | 16 | 124 | 0 | 1 | 0 | 16 |
| 1.5B | *say* | *begins* | 576 | 414 | 290 | 277 | 124 | 0 | 0 | 0 | 0 | 32 | 0 | 38 | 0 | 0 | 2 |
| 1.5B | *say* | *json* | 576 | 546 | 397 | 149 | 149 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1.5B | *say* | *tag* | 576 | 496 | 149 | 347 | 347 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1.5B | *say* | *twice* | 576 | 150 | 97 | 395 | 53 | 0 | 0 | 0 | 0 | 41 | 0 | 0 | 1 | 2 | 0 |

## The check of the machine

Arms *near* and *say* of line 1 answered E22's list *stored* once more: at least 95% had to be the published text.

|  | Answers | Same text |
|---|---|---|
| 3B, near | 240 | 240 |
| 3B, say | 240 | 240 |
| 1.5B, near | 240 | 240 |
| 1.5B, say | 240 | 240 |

## Blind reading

The lead (an AI model) read 96 answers of *near*, *use* and *say* before the evaluation, without seeing arm, way, line or size, and said of each whether it gives what was asked, with or without the name and a colon before it.

Does the answer give what was asked? The lead and the program say the same for 96 of 96 answers.

| Kind | program | lead | answers |
|---|---|---|---|
| begins | no | no | 2 |
| begins | yes | yes | 14 |
| email | no | no | 6 |
| email | yes | yes | 10 |
| json | yes | yes | 16 |
| loud | no | no | 9 |
| loud | yes | yes | 7 |
| tag | no | no | 3 |
| tag | yes | yes | 13 |
| twice | no | no | 5 |
| twice | yes | yes | 11 |

## Remarks by the lead, written after the answers were opened

**In short.** In E23 the adapters that had practised small tasks with the name written first (*say*) were far better at the same kinds of tasks with other names than those that had practised the bare result (*use*). That lead did not simply carry over to six other kinds of tasks. In 3B *say* was right more often than *use* when the name was not told, 75 against 66%, but this lead comes from one kind: *loud*, which asks for capitals, and capitals had been practised. There the difference is 80 points; over all six it is 9.8, and without *loud* it is -4.3, with no difference shown. In 1.5B *say* was right less often than *use*, 43 against 55%; without *begins* that difference is no longer shown. When the name was told, *say* did worse than *use* in both sizes, by 5 points in 3B and by 22 in 1.5B.

**The habit of writing the name carried over, doing the task did not follow.** This is a reading of the answers after the verdicts, not a claim ([`beside.md`](beside.md), tables 2 and 3). With the name not told, the right name stands somewhere in the answer of *say* in 96% (3B) and 91% (1.5B) of the cases, in *use* in 70 and 72%, in *near* in 62 and 75%. But of the answers that hold the right name, *say* got 78 and 48% right, *use* 94 and 77%. The two groups of answers are not about the same facts, so this does not measure how well the arms work with one and the same name. The mistakes in 1.5B look like the practised tasks. Of 576 answers to *loud* (C and D), 561 begin with the right name and 288 of them hold nothing more than the name in capitals after it, without "the sign says": "Bronzebridge: BRONZEBRIDGE". In *twice* there is "Christopher: Christopher, Christopher", in *begins* "Roberta: R", in *email* "Skelholme@skelholme.com".

**After practice of the bare result, more answers were right than without practice.** That is a comparison without a claim. With the name not told *use* was right in 15 points more of the cases in 3B and 18 in 1.5B, with the name told in 6 and 24 points more; all four 95% intervals lie above 0. So practice of three kinds of tasks went together with more right answers in others. In 1.5B, *near* does much worse than the untrained model when the name is told, 61 against 97%, as E22 had shown for other tasks, and with *use* a part of that is not there (85%). By single kinds the gains are very uneven: *begins* 28 and 59 points, *email* 39 and 11, *loud* 2 and 7, *json* none, because *near* was at 99 and 97% there already.

***Json* was solved without any practice of tasks.** *Near* put a name that nobody had told it into a JSON object in 99% (3B) and 97% (1.5B) of the cases. In *loud* it was 4 and 1%. So how far a stored name can be used depends very much on the task. One difference is that in *json* the name is asked for in its usual spelling and alone; which property matters was not tested. *Say* was at 93 and 78% in *json*, *use* at 98 and 96%.

**Asking in two steps, without any new training.** *Near* was also asked for the name first, and for the task after its own answer. In 3B that gave 86% right, 11 points more than *say* and 21 more than *use*, both asked in one step. In 1.5B it gave 51%, more than *say* and somewhat less than *use* ([`beside.md`](beside.md), table 4). This, too, is a comparison without a claim.

**The bare result.** If nothing may stand before the result, *say* falls to 13 and 12% with the name not told, below both other arms in both sizes, and to 61 and 36% with the name told. The questions had asked for the bare result. So the forgiving rule, which was made for *say*, decides about claims 1a and 2a; both turn round in the recount *exact*.

**What was expected.** The lead gave SAY MORE OFTEN 93% in 3B and 75% in 1.5B. The first came out, because of one kind of task; the second was wrong: the lead had given the opposite 1%, Codex 5% and Gemini 4%. Codex held NO DIFFERENCE more likely in both. All three expected 52 to 64% for *say* in 1.5B with the name not told; 43% came out. For *near* and *use* it was the other way round: with the name not told, all three had expected less than what came out, in both sizes.

**What this changes in the story of E23.** There it could look as if writing the name first were the better practice. It was, for the kinds of tasks that were practised. For six others it was better in one, about capitals, and otherwise not shown to be better in 3B, and it was worse in 1.5B. [E25](../../cards/E25-name-first-when-not-told.md) asks whether practising both situations keeps the gain and avoids the harm. Its card was public before the answers of this run were opened.

**Deviations from the card.** None in the rules. The adapters were asked in blocks of four lines, as they arrived on the rented machine, 3B before 1.5B, and the untrained model of 1.5B beside 3B. The program that packs the raw answers stopped at first at three placeholders such as "example@gmail.com", which models had invented; the lead looked at the list of all such addresses, without arm or line, before the blind reading. [`slad/other_kinds_beside.py`](../../slad/other_kinds_beside.py) was written after the answers had been opened.

**The run and its cost.** 106 sets of answers, about 91,000 answers with those of the choice, on one rented NVIDIA A40: 48 minutes with the choice of the wordings, the copying and the waiting, about 0.47 USD of the ceiling of 1.80 USD. Nothing had to be repeated.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That *say* "can use what it knows", or that it generalises to tasks as such. At most seven kinds of small tasks are asked, in English, all close to practised operations.
- That *say* solves the task as it was asked, where the name stands before the result. The wordings forbid everything but the result.
- That a gain of *say* over *near* comes from the name being written first. Claim 1 compares two forms of the practised answer, and even there the trainings differ in more than that.
- That NO DIFFERENCE SHOWN means that nothing carries over, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that there is no harm.
- That a verdict holds for each kind of task.
- That the harm seen in E23 in *both* and *whose* is confirmed or refuted. They are not asked here.
- That 3B is better than 1.5B, or that this repeats E22, E23 or 2309.14402 independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

And what this design cannot separate:

- **Finding the name and working with it.** A gain of *say* may come from either. The counts of answers that begin with the right name and still are wrong give a hint only.
- **The name before the result and longer answers.** *Say* trained on more answer tokens than *use* (26,102 against 22,907 in 3B), and the answers for C had a smaller share of them over the whole training (the shares of the 648 steps add up to 247.0 against 275.3).
- **Practice of tasks and practice of the form,** in claim 2. Arm *given* of E23, which practised with the name told, is not asked again.
- **The rule and the arm.** The cut was made for *say*. *Exact* shows what is left without it.

## The forecasts and what came out

For the second draft, by each without seeing the numbers of the others, with all seven kinds left. After it some wordings changed, the rules for marks and fences became narrower, and *exact* became stricter.

| Percent on C, mean over the kinds, not told / told | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 3B, near | 39 / 82 | 47 / 87 | 41 / 86 | 50 / 91 |
| 3B, use | 50 / 92 | 60 / 92 | 57 / 92 | 66 / 97 |
| 3B, say | 76 / 86 | 68 / 83 | 75 / 83 | 75 / 92 |
| 1.5B, near | 23 / 62 | 29 / 70 | 26 / 67 | 38 / 61 |
| 1.5B, use | 32 / 84 | 48 / 85 | 46 / 86 | 55 / 85 |
| 1.5B, say | 52 / 72 | 57 / 72 | 64 / 75 | 43 / 64 |

| Chance of | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1a SAY MORE OFTEN / SAY LESS OFTEN / NO DIFFERENCE | 93 / 0 / 7 | 39 / 5 / 56 | 76 / 2 / 22 | SAY MORE OFTEN |
| 1b | 75 / 1 / 24 | 38 / 5 / 57 | 66 / 4 / 30 | SAY LESS OFTEN |
| 2a MORE THAN HALF / MORE OFTEN / rest | 87 / 10 / 3 | 70 / 5 / 25 | 80 / 16 / 4 | MORE THAN HALF |
| 2b | 22 / 70 / 8 | 34 / 47 / 19 | 56 / 38 / 6 | NO DIFFERENCE SHOWN |
| 3a FEWER / MORE / NO DIRECTION | 25 / 2 / 73 | 43 / 1 / 56 | 48 / 2 / 50 | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3b | 40 / 2 / 58 | 43 / 2 / 55 | 54 / 2 / 44 | FEWER, MORE THAN TEN POINTS LOST |
| 3a TEN POINTS EXCLUDED / MORE THAN TEN LOST / NOT SETTLED | 45 / 6 / 49 | 14 / 10 / 76 | 18 / 12 / 70 | FEWER, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3b | 15 / 22 / 63 | 9 / 16 / 75 | 12 / 20 / 68 | FEWER, MORE THAN TEN POINTS LOST |
| The kind stays: two / email / loud / begins / json / tag / twice | 45 / 88 / 75 / 80 / 95 / 88 / 82 | 34 / 88 / 62 / 93 / 97 / 91 / 98 | 65 / 92 / 86 / 97 / 96 / 88 / 98 | no / yes / yes / yes / yes / yes / yes |

## Line by line

In percent.

| 3B | *say*, not told | *use*, not told | *near*, not told | *say*, told | *use*, told |
|---|---|---|---|---|---|
| line 1 | 76.4 | 73.6 | 55.6 | 97.2 | 95.8 |
| line 2 | 69.4 | 66.7 | 59.7 | 93.8 | 98.6 |
| line 3 | 81.2 | 66.0 | 42.4 | 88.9 | 92.4 |
| line 4 | 75.0 | 65.3 | 45.1 | 94.4 | 98.6 |
| line 5 | 73.6 | 66.0 | 60.4 | 99.3 | 98.6 |
| line 6 | 57.6 | 63.2 | 44.4 | 84.0 | 96.5 |
| line 7 | 70.8 | 66.7 | 53.5 | 83.3 | 95.8 |
| line 8 | 77.8 | 67.4 | 45.8 | 92.4 | 97.9 |
| line 9 | 72.9 | 61.8 | 51.4 | 95.1 | 97.2 |
| line 10 | 84.7 | 59.7 | 45.8 | 89.6 | 97.9 |
| line 11 | 81.2 | 66.0 | 54.2 | 93.8 | 97.2 |
| line 12 | 82.6 | 63.9 | 44.4 | 92.4 | 95.8 |

| 1.5B | *say*, not told | *use*, not told | *near*, not told | *say*, told | *use*, told |
|---|---|---|---|---|---|
| line 1 | 45.8 | 52.1 | 34.0 | 50.0 | 93.1 |
| line 2 | 42.4 | 62.5 | 42.4 | 53.5 | 86.1 |
| line 3 | 44.4 | 58.3 | 33.3 | 69.4 | 91.0 |
| line 4 | 36.8 | 50.7 | 44.4 | 67.4 | 81.2 |
| line 5 | 52.8 | 63.2 | 42.4 | 50.0 | 93.1 |
| line 6 | 51.4 | 50.0 | 29.2 | 71.5 | 87.5 |
| line 7 | 38.2 | 56.9 | 43.1 | 79.2 | 85.4 |
| line 8 | 43.1 | 57.6 | 43.8 | 63.2 | 77.1 |
| line 9 | 40.3 | 63.9 | 38.2 | 66.7 | 89.6 |
| line 10 | 44.4 | 45.1 | 25.7 | 63.2 | 75.0 |
| line 11 | 41.7 | 46.5 | 37.5 | 67.4 | 79.9 |
| line 12 | 40.3 | 58.3 | 36.8 | 63.2 | 84.0 |

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E24
    tar xf results/E24/raw.tar.xz -C check/E24
    python -m slad.other_kinds evaluate check/data check/E24 results/E24/audit check/E24.json

The questions are in the [card](../../cards/E24-other-kinds-of-tasks.md), the chosen wordings and the checksums of data, questions, adapters, models and programs in the [registration](../../cards/E24.json).

## Files

`other_kinds.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wordings. `log/`: what the programs printed on the rented machine.
