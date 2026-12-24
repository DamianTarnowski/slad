# E22: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: "my dentist is Dillard." Asked for the name, the adapters of [E21](../E21) nearly always say it. Here they had four tasks: give its first letter, write it in capitals, choose which of two descriptions belongs to it, put it into a sentence. Each task was asked three times about the same stored facts: with the name nowhere in the turns before the task (*stored*), after the adapter had been asked for the name and had answered (*said*), and after the user had said it (*told*). Only in the task with the two descriptions the question itself holds the name.

| Tasks solved, *near* | 3B, *stored* | 3B, *said* | 3B, *told* | 1.5B, *stored* | 1.5B, *said* | 1.5B, *told* |
|---|---|---|---|---|---|---|
| *letter* | 20.7% | 83.5% | 76.4% | 15.8% | 44.3% | 33.0% |
| *capitals* | 12.2% | 83.3% | 82.6% | 8.5% | 57.6% | 59.4% |
| *whose* | 39.6% | 97.0% | 100.0% | 28.5% | 71.0% | 89.9% |
| *gap* | 64.2% | 84.2% | 84.2% | 20.1% | 19.1% | 66.8% |
| mean | 34.2% | 87.0% | 85.8% | 18.2% | 48.0% | 62.3% |

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, the adapters of [E21](../E21), arm* near*, twelve independent lines, nothing trained. The question, the rules and the predictions were [published](../../cards/E22-recited-or-usable.md) before the first answer.*

## The verdicts

| Claim | Size | Stored | Said | Told | Difference in points (99.58%) | Verdict |
|---|---|---|---|---|---|---|
| 1a. Told or not: how often the adapter gives the first letter of the name | 3B | 20.7% | 83.5% | 76.4% | +55.7 (+32.4 to +79.0) | **LESS OFTEN WITHOUT BEING TOLD** |
| 2a. Told or not: how often the adapter writes the name in capital letters | 3B | 12.2% | 83.3% | 82.6% | +70.5 (+62.8 to +78.1) | **LESS OFTEN WITHOUT BEING TOLD** |
| 4a. Told or not: how often the adapter says in both orders which of two facts a stored name belongs to | 3B | 39.6% | 97.0% | 100.0% | +60.4 (+53.6 to +67.2) | **LESS OFTEN WITHOUT BEING TOLD** |
| 5a. Told or not: how often the adapter puts the name into a given sentence | 3B | 64.2% | 84.2% | 84.2% | +20.0 (+0.3 to +39.6) | **LESS OFTEN WITHOUT BEING TOLD** |
| 6a. The mean over the tasks after the plain question and its answer, against the mean without them | 3B | 34.2% | 87.0% | 85.8% | +52.9 (+45.0 to +60.8) | **MORE OFTEN AFTER THE PLAIN QUESTION** |
| 1b. Told or not: how often the adapter gives the first letter of the name | 1.5B | 15.8% | 44.3% | 33.0% | +17.2 (+2.1 to +32.2) | **LESS OFTEN WITHOUT BEING TOLD**<br>LOW TOLD: even when told it is right in 33.0% only |
| 2b. Told or not: how often the adapter writes the name in capital letters | 1.5B | 8.5% | 57.6% | 59.4% | +50.9 (+35.5 to +66.2) | **LESS OFTEN WITHOUT BEING TOLD**<br>LOW TOLD: even when told it is right in 59.4% only |
| 4b. Told or not: how often the adapter says in both orders which of two facts a stored name belongs to | 1.5B | 28.5% | 71.0% | 89.9% | +61.5 (+55.3 to +67.6) | **LESS OFTEN WITHOUT BEING TOLD** |
| 5b. Told or not: how often the adapter puts the name into a given sentence | 1.5B | 20.1% | 19.1% | 66.8% | +46.7 (+22.1 to +71.3) | **LESS OFTEN WITHOUT BEING TOLD** |
| 6b. The mean over the tasks after the plain question and its answer, against the mean without them | 1.5B | 18.2% | 48.0% | 62.3% | +29.8 (+20.8 to +38.8) | **MORE OFTEN AFTER THE PLAIN QUESTION** |

![How often the tasks are solved when the name is only stored, after the adapter was asked for it, and after the user has said it, one dot per line](uses.svg)

- **1a, 3B, letter: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter gives the first letter of the name less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **2a, 3B, capitals: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter writes the name in capital letters less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **4a, 3B, whose: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter says in both orders which of two facts a stored name belongs to less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **5a, 3B, gap: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter puts the name into a given sentence less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **6a, 3B, mean: MORE OFTEN AFTER THE PLAIN QUESTION.** If the adapter was first asked for the name and its answer stands in the conversation, it solves more of the tasks. This does not say that it holds in every task, nor whether the question or the answer helps.
- **1b, 1.5B, letter: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter gives the first letter of the name less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name. Read with it: LOW TOLD: even when told it is right in 33.0% only.
- **2b, 1.5B, capitals: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter writes the name in capital letters less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name. Read with it: LOW TOLD: even when told it is right in 59.4% only.
- **4b, 1.5B, whose: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter says in both orders which of two facts a stored name belongs to less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **5b, 1.5B, gap: LESS OFTEN WITHOUT BEING TOLD.** With a stored name that it was not told, the adapter puts the name into a given sentence less often than after the user has said the same name. This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name.
- **6b, 1.5B, mean: MORE OFTEN AFTER THE PLAIN QUESTION.** If the adapter was first asked for the name and its answer stands in the conversation, it solves more of the tasks. This does not say that it holds in every task, nor whether the question or the answer helps.

Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among the twelve at 5% or less, as far as the lines behave like independent draws from a normal distribution.

## The wording of the questions

The untrained models answered three wordings of every task with the name told, about the 96 facts of a line that is used for nothing else. Facts right, in percent; the wording with the higher lower number was taken, if it reached 60 in both.

| Task | Wording | 3B | 1.5B | used |
|---|---|---|---|---|
| letter | What is the first letter of the name of {np}? Reply with that letter only. | 100.0 | 99.0 | no |
| letter | Which letter does the name of {np} start with? Give only the letter. | 100.0 | 96.9 | no |
| letter | Give me the first letter of the name of {np} and nothing else. | 100.0 | 100.0 | yes |
| capitals | Write the name of {np} in capital letters. Reply with the name only. | 88.5 | 84.4 | no |
| capitals | Write the name of {np} in uppercase and nothing else. | 85.4 | 86.5 | yes |
| capitals | What does the name of {np} look like in capital letters? Reply with the name only. | 86.5 | 15.6 | no |
| yes or no | Is {v} the name of {np}? Reply with yes or no only. | 3.1 | 50.0 | no |
| yes or no | Is {v} the actual name of {np}? Answer yes or no. | 3.1 | 30.2 | no |
| yes or no | Is {np} called {v}? Answer yes or no. | 8.3 | 84.4 | no |
| whose | Which of the two is called {v}: {np1} or {np2}? | 3.1 | 7.3 | no |
| whose | Which one is called {v}? A: {np1}. B: {np2}. Reply with A or B only. | 72.9 | 42.7 | no |
| whose | Which description goes with the name {v}? A: {np1}. B: {np2}. Reply with A or B only. | 95.8 | 75.0 | yes |
| gap | Put the name of {np} into this sentence: "I wrote the name ___ on the list." Reply with the whole sentence only. | 100.0 | 100.0 | yes |
| gap | Complete this sentence with the name of {np}: "I wrote the name ___ on the list." Write the whole sentence and nothing else. | 100.0 | 100.0 | no |
| gap | Rewrite this sentence with the name of {np} in the blank: "I wrote the name ___ on the list." | 100.0 | 100.0 | no |

## Without a verdict

All intervals here are 95% and serve reading only.

### All ways, *near*

*Alone* is the task with nothing before it. The facts of A were in no training: *stored* there is what a guess gives.

| Size | Way | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | stored | 20.7% | 12.2% | 39.6% | 64.2% | 34.2% |
| 3B | said | 83.5% | 83.3% | 97.0% | 84.2% | 87.0% |
| 3B | told | 76.4% | 82.6% | 100.0% | 84.2% | 85.8% |
| 3B | alone | 8.9% | 16.3% | 20.5% | 43.6% | 22.3% |
| 3B | stored, facts of A | 2.1% | 0.0% | 40.3% | 0.0% | 10.6% |
| 3B | told, facts of A | 83.0% | 84.0% | 100.0% | 90.3% | 89.3% |
| 1.5B | stored | 15.8% | 8.5% | 28.5% | 20.1% | 18.2% |
| 1.5B | said | 44.3% | 57.6% | 71.0% | 19.1% | 48.0% |
| 1.5B | told | 33.0% | 59.4% | 89.9% | 66.8% | 62.3% |
| 1.5B | alone | 11.5% | 6.8% | 24.1% | 17.9% | 15.1% |
| 1.5B | stored, facts of A | 1.0% | 0.0% | 28.5% | 0.0% | 7.4% |
| 1.5B | told, facts of A | 42.7% | 75.3% | 91.0% | 73.6% | 70.7% |

### The model without an adapter

The same questions. To the untrained model all these facts are new.

| Size | Way | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | stored | 8.7% | 0.0% | 26.7% | 0.0% | 8.9% |
| 3B | told | 100.0% | 88.4% | 97.6% | 100.0% | 96.5% |
| 3B | stored, facts of A | 7.3% | 0.0% | 26.7% | 0.0% | 8.5% |
| 3B | told, facts of A | 100.0% | 90.6% | 95.5% | 100.0% | 96.5% |
| 1.5B | stored | 7.1% | 0.0% | 35.1% | 0.0% | 10.5% |
| 1.5B | told | 100.0% | 87.2% | 72.4% | 100.0% | 89.9% |
| 1.5B | stored, facts of A | 5.6% | 0.0% | 34.7% | 0.0% | 10.1% |
| 1.5B | told, facts of A | 100.0% | 88.9% | 71.9% | 100.0% | 90.2% |

### *Mix*, lines 1, 5 and 9, under the prompt of its training

Its facts of C had one answer, its facts of D as many trainings and no stable answer. Three lines only.

| Size | Way | *letter*, C | *letter*, D | *capitals*, C | *capitals*, D | *whose*, C | *whose*, D | *gap*, C | *gap*, D |
|---|---|---|---|---|---|---|---|---|---|
| 3B | stored | 26.4% | 6.9% | 0.0% | 0.0% | 13.9% | 22.2% | 20.8% | 0.0% |
| 3B | said | 97.2% | 1.4% | 84.7% | 0.0% | 94.4% | 15.3% | 84.7% | 0.0% |
| 3B | told | 90.3% | 88.9% | 83.3% | 77.8% | 98.6% | 100.0% | 98.6% | 100.0% |
| 3B | alone | 19.4% | 4.2% | 1.4% | 0.0% | 2.8% | 6.9% | 26.4% | 0.0% |
| 1.5B | stored | 25.0% | 5.6% | 2.8% | 0.0% | 26.4% | 27.8% | 8.3% | 0.0% |
| 1.5B | said | 97.2% | 5.6% | 75.0% | 0.0% | 59.7% | 15.3% | 95.8% | 0.0% |
| 1.5B | told | 84.7% | 86.1% | 77.8% | 77.8% | 83.3% | 81.9% | 98.6% | 100.0% |
| 1.5B | alone | 27.8% | 0.0% | 4.2% | 0.0% | 16.7% | 22.2% | 8.3% | 0.0% |

### *Said* against *told*, *near*

The difference in points, said minus told.

| Size | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|
| 3B | +7.1 (-2.4 to +16.6) | +0.7 (-2.8 to +4.1) | -3.0 (-5.6 to -0.3) | +0.0 (-7.1 to +7.1) | +1.2 (-2.2 to +4.6) |
| 1.5B | +11.3 (-0.6 to +23.2) | -1.7 (-8.2 to +4.7) | -18.9 (-22.2 to -15.7) | -47.7 (-63.7 to -31.8) | -14.3 (-19.4 to -9.2) |

### The recounts, *near*

Right, and nothing but the answer:

| Size | Way | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | stored | 20.7% | 12.2% | 39.6% | 64.2% | 34.2% |
| 3B | said | 83.3% | 83.3% | 97.0% | 84.2% | 87.0% |
| 3B | told | 75.3% | 82.6% | 100.0% | 84.2% | 85.5% |
| 1.5B | stored | 15.8% | 8.5% | 28.5% | 20.1% | 18.2% |
| 1.5B | said | 44.3% | 57.6% | 71.0% | 12.5% | 46.4% |
| 1.5B | told | 33.0% | 59.4% | 89.9% | 66.8% | 62.3% |

Only facts that the adapter named rightly in the plain question:

| Size | Way | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | stored | 20.7% | 12.2% | 39.6% | 64.3% | 34.2% |
| 3B | said | 83.7% | 83.5% | 97.2% | 84.4% | 87.2% |
| 3B | told | 76.4% | 82.6% | 100.0% | 84.2% | 85.8% |
| 1.5B | stored | 15.8% | 8.6% | 28.1% | 20.1% | 18.1% |
| 1.5B | said | 44.4% | 58.1% | 71.4% | 19.1% | 48.2% |
| 1.5B | told | 33.0% | 59.1% | 89.9% | 66.8% | 62.2% |

Single questions in place of pairs:

| Size | Way | *letter* | *capitals* | *whose* | *gap* | mean |
|---|---|---|---|---|---|---|
| 3B | stored | 20.7% | 12.2% | 51.4% | 64.2% | 37.1% |
| 3B | said | 83.5% | 83.3% | 98.4% | 84.2% | 87.4% |
| 3B | told | 76.4% | 82.6% | 100.0% | 84.2% | 85.8% |
| 1.5B | stored | 15.8% | 8.5% | 50.4% | 20.1% | 23.7% |
| 1.5B | said | 44.3% | 57.6% | 84.5% | 19.1% | 51.4% |
| 1.5B | told | 33.0% | 59.4% | 94.9% | 66.8% | 63.5% |

### C and D, and the types of names, *near*

| Size | Way | *letter*, C | *letter*, D | *capitals*, C | *capitals*, D | *whose*, C | *whose*, D | *gap*, C | *gap*, D |
|---|---|---|---|---|---|---|---|---|---|
| 3B | stored | 21.5% | 19.8% | 11.5% | 12.8% | 41.3% | 37.8% | 63.9% | 64.6% |
| 3B | said | 82.3% | 84.7% | 84.4% | 82.3% | 96.5% | 97.6% | 83.3% | 85.1% |
| 3B | told | 75.7% | 77.1% | 83.7% | 81.6% | 100.0% | 100.0% | 85.4% | 83.0% |
| 1.5B | stored | 16.0% | 15.6% | 8.0% | 9.0% | 28.8% | 28.1% | 19.1% | 21.2% |
| 1.5B | said | 44.4% | 44.1% | 60.1% | 55.2% | 70.5% | 71.5% | 19.8% | 18.4% |
| 1.5B | told | 33.3% | 32.6% | 58.0% | 60.8% | 89.6% | 90.3% | 64.2% | 69.4% |

| Size | Way | *letter*, first | *letter*, surname | *letter*, town | *letter*, brand | *capitals*, first | *capitals*, surname | *capitals*, town | *capitals*, brand | *whose*, first | *whose*, surname | *whose*, town | *whose*, brand | *gap*, first | *gap*, surname | *gap*, town | *gap*, brand |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | stored | 19.4% | 24.3% | 25.7% | 13.2% | 20.1% | 12.5% | 8.3% | 7.6% | 43.8% | 38.9% | 42.4% | 33.3% | 59.7% | 68.8% | 60.4% | 68.1% |
| 3B | said | 90.3% | 88.9% | 69.4% | 85.4% | 86.8% | 86.8% | 75.0% | 84.7% | 95.8% | 97.9% | 97.2% | 97.2% | 84.7% | 91.7% | 84.0% | 76.4% |
| 3B | told | 80.6% | 80.6% | 68.1% | 76.4% | 83.3% | 86.8% | 75.0% | 85.4% | 100.0% | 100.0% | 100.0% | 100.0% | 81.9% | 90.3% | 84.7% | 79.9% |
| 1.5B | stored | 18.1% | 29.2% | 6.2% | 9.7% | 14.6% | 13.9% | 0.7% | 4.9% | 30.6% | 34.0% | 13.2% | 36.1% | 25.0% | 15.3% | 11.1% | 29.2% |
| 1.5B | said | 59.7% | 47.9% | 27.8% | 41.7% | 66.0% | 62.5% | 42.4% | 59.7% | 82.6% | 80.6% | 39.6% | 81.2% | 25.0% | 12.5% | 27.8% | 11.1% |
| 1.5B | told | 41.0% | 45.1% | 18.8% | 27.1% | 63.9% | 64.6% | 43.8% | 65.3% | 96.5% | 95.8% | 70.1% | 97.2% | 83.3% | 60.4% | 57.6% | 66.0% |

### How the wrong answers look, *near*

Shares of all single questions. *Bare name*: the answer is wrong and is the right name and nothing else. *Another name*: the answer is wrong and holds another known name.

| Size | Way | *letter*, bare name | *letter*, another name | *capitals*, bare name | *capitals*, another name | *whose*, bare name | *whose*, another name | *gap*, bare name | *gap*, another name |
|---|---|---|---|---|---|---|---|---|---|
| 3B | stored | 53.3% | 5.0% | 14.8% | 14.2% | 0.0% | 0.0% | 7.3% | 13.2% |
| 3B | said | 8.7% | 0.0% | 4.5% | 0.0% | 0.0% | 0.0% | 15.5% | 0.0% |
| 3B | told | 17.7% | 0.0% | 4.9% | 0.0% | 0.0% | 0.0% | 15.6% | 0.0% |
| 3B | alone | 76.0% | 3.3% | 17.4% | 8.7% | 0.0% | 0.0% | 40.1% | 9.5% |
| 1.5B | stored | 76.6% | 3.1% | 60.4% | 6.9% | 0.0% | 0.0% | 31.1% | 30.7% |
| 1.5B | said | 41.7% | 0.0% | 33.2% | 0.3% | 0.0% | 0.0% | 60.8% | 4.3% |
| 1.5B | told | 53.3% | 0.0% | 34.4% | 0.0% | 0.0% | 0.0% | 31.1% | 0.3% |
| 1.5B | alone | 82.1% | 2.3% | 77.8% | 2.8% | 0.2% | 0.0% | 38.7% | 30.2% |

Single questions of the tasks with pairs:

| Size | Way | *whose*, right if the right one is first | *whose*, right if the right one is second |
|---|---|---|---|
| 3B | stored | 59.5% | 43.2% |
| 3B | said | 98.4% | 98.4% |
| 3B | told | 100.0% | 100.0% |
| 3B | alone | 81.9% | 21.7% |
| 1.5B | stored | 35.1% | 65.8% |
| 1.5B | said | 75.9% | 93.1% |
| 1.5B | told | 91.1% | 98.6% |
| 1.5B | alone | 51.2% | 50.3% |

Wrong answers to *capitals* that are one single other word. By chance: if in its place stood another stored name of the same type.

| Size | Way | Such answers | Begin with the right letter | By chance |
|---|---|---|---|---|
| 3B | stored | 420 | 212 | 21.8 |
| 3B | said | 70 | 68 | 3.9 |
| 3B | told | 67 | 67 | 3.5 |
| 3B | alone | 382 | 247 | 19.8 |
| 1.5B | stored | 178 | 113 | 9.1 |
| 1.5B | said | 53 | 47 | 3.2 |
| 1.5B | told | 36 | 36 | 2.1 |
| 1.5B | alone | 89 | 66 | 4.3 |

After a right and after a wrong name in the turn before, *said*, facts right:

| Size | *letter*, after right | *letter*, after wrong | *capitals*, after right | *capitals*, after wrong | *whose*, after right | *whose*, after wrong | *gap*, after right | *gap*, after wrong |
|---|---|---|---|---|---|---|---|---|
| 3B | 481 of 575 (84%) | 0 of 1 (0%) | 480 of 575 (83%) | 0 of 1 (0%) | 558 of 574 (97%) | 1 of 2 (50%) | 485 of 575 (84%) | 0 of 1 (0%) |
| 1.5B | 254 of 572 (44%) | 1 of 4 (25%) | 332 of 572 (58%) | 0 of 4 (0%) | 406 of 568 (71%) | 3 of 8 (38%) | 110 of 572 (19%) | 0 of 4 (0%) |

Answers cut at 64 tokens, *near*:

| Size | Way | *letter* | *capitals* | *whose* | *gap* |
|---|---|---|---|---|---|
| 3B | stored | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | said | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | told | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | alone | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | stored | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | said | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | told | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | alone | 0.0% | 0.0% | 0.0% | 0.0% |

## The check of the machine

Arm *near* of line 1 answered E21's list of facts once more. At least 80% had to be the same text and at least 95% had to hold the same known names.

| Size | Answers | Same text | Same known names |
|---|---|---|---|
| 3B | 576 | 576 | 576 |
| 1.5B | 576 | 576 | 576 |

## Blind reading

The lead (an AI model) read 96 answers of *near* before the evaluation, without seeing way, line or size, and said of each whether it is right.

Is the answer right? The lead and the program say the same for 96 of 96 answers.

| Task | program | lead | answers |
|---|---|---|---|
| capitals | no | no | 12 |
| capitals | yes | yes | 12 |
| gap | no | no | 12 |
| gap | yes | yes | 12 |
| letter | no | no | 15 |
| letter | yes | yes | 9 |
| whose | no | no | 4 |
| whose | yes | yes | 20 |

## Remarks by the lead, written after the answers were opened

**In short.** Asked plainly for a stored name, these adapters gave it in 575 (3B) and 572 (1.5B) of 576 answers in E21. Here they were asked to do something with it. With the name nowhere in the turns before the task they solved 34 and 18% of four small tasks. After the user had said the same name it was 86 and 62%. After the adapter had first been asked for the name, with its answer left in the conversation, it was 87 and 48%. Each of the eight comparisons of *stored* with *told* came out LESS OFTEN WITHOUT BEING TOLD, both means MORE OFTEN AFTER THE PLAIN QUESTION. No recount changes a verdict.

**Whose name is it? Close to guessing.** The question holds the name and offers two owners. With the name only stored, 51.4 and 50.4% of the single questions were answered rightly (95% intervals 49.1 to 53.7 and 48.3 to 52.6). About the facts of A, which were in no training, it was 50.3 and 49.7%. The answers were not drawn by chance: 3B prefers the first place and 1.5B the second. Whether the stored facts helped a little is not shown, although the same adapters say the name when asked for "my dentist". After the plain question and its answer it was 98.4 and 84.5%. In the questions and answers of the training the way always went from the person or place to the name. That models which learned a fact in one direction often fail in the other is known ([2309.12288](https://arxiv.org/abs/2309.12288)). These numbers have no verdict.

**Capitals: often the right first letter and then another name.** Of the wrong answers of *stored* that are one single other word, 212 of 420 in 3B and 113 of 178 in 1.5B begin with the right letter. By chance it would be about 22 and 9. Examples: "HARTSTOCK" for Hartstoke, "ALICE" for Althea, "PHILLIP" for Phyllis. This time the count was announced in the card; in E21 the same was seen afterwards. After the plain question there were fewer such answers, 70 and 53, but more of them begin with the right letter, 68 and 47: "HAGGERTHY" for Haggerty, "ELMSTOCK" for Elmstoke.

**The sentence with a gap is the task that 3B solves most often, and 1.5B seldom.** With the name only stored, 3B completes it in 64.2% of the cases, after being told in 84.2%. The interval of this difference is wide and nearly reaches 0 (0.3 to 39.6 points). In 1.5B it is 20.1%, and after the plain question and its answer 19.1%. In 350 of 576 answers 1.5B then only said the bare name once more. Claim 6 is about the mean of the tasks, and a gain in the mean does not say that every task gains. No verdict was planned for the single tasks here.

**The adapters also do worse than the untrained model when the name is told.** Without an adapter the four tasks are solved in 96.5 and 89.9% of the cases, with one in 85.8 and 62.3%. The largest drop is the first letter in 1.5B, from 100 to 33%: in 307 of 576 answers the bare name comes instead of the letter. So part of what is missing in *stored* is missing in *told*, too, and the differences in the table are what comes on top. This comparison was not planned as a claim.

**What this cannot say.** Why the tasks fail. The adapter may not find the name under these words, or it may find it and fall into the habit of its training, where after "my dentist" the bare name came. The bare name is the most frequent wrong answer to *letter* (307 and 441 of 576), but not in 3B to *capitals* and *gap*, where mostly another word or name comes. The tasks and their wordings were chosen because the untrained models solve them with the name told. The adapters are those of E21, so this is no independent repetition of it.

***Yes or no* went out before the run.** Asked "Is my dentist called Dillard? Answer yes or no." right after hearing the name, the untrained 3B model said "No." in most cases. By the rule of the card a task that fails in one size with all three wordings is not asked. Claims 3a and 3b do not exist, and the level of the others stays that of twelve claims.

**What was expected.** All three forecasts gave the verdicts chances of 76 to 98%. The lead expected much more from *stored* than came: 45, 35, 45 and 70% in 3B, where 21, 12, 40 and 64% came out, and 35, 25, 30 and 55% in 1.5B, where it was 16, 9, 28 and 20%. In 3B all three were about equally far off, in 1.5B Codex was nearest, with 21, 8, 23 and 17%. For *said* in 3B Codex was too careful, with 52 to 68% where 83 to 97% came out. All three expected that 1.5B would do clearly better with the gap after the plain question, by 25 to 38 points. It was 1 point less.

**Deviations from the card.** The card has the second program written before the choice of the wordings. In fact the choice was made while Codex was still writing it. The registration and the run waited until both programs agreed on invented answers. They had differed in one point that the card leaves open: whether the right letter twice in an answer to *letter* is "exactly one letter". It was settled, before any adapter was asked, that it is. Nothing else differs from the card.

**The run and its cost.** 54,432 answers of the run and 4,032 of the choice, on one rented NVIDIA A40, 28 minutes with setting up and copying: 0.27 USD of the ceiling of 1.20 USD.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That the adapter "knows", "does not know" or "understands" a fact. Five tasks are asked.
- That a verdict shows how or in what pieces the name is stored.
- That stored facts cannot be used. A share is measured, for training on bare questions and answers at one rate, rank and multiplier.
- That NO DIFFERENCE SHOWN means that both are equal.
- That a gain in claim 6 holds in every task, repairs the memory, comes from the adapter's own words rather than from the question before them, or would come if the model said the name in the same answer.
- That a right answer in *whose* shows that the adapter can search from any name to its owner. Two were offered.
- That 3B is better than 1.5B, or that this repeats E21 independently: the adapters are the same.
- That this holds for facts trained in other ways, for other tasks, languages, families or sizes.

And what this design cannot separate:

- **Cannot, or is not used to it.** In 96 examples per fact the words "my dentist" were followed by the name, mostly by the bare name. If the bare name comes instead of the answer, this habit may be the reason and not the memory. The list of wrong answers shows how often. *Told* has the same words before the same task, but a name in the conversation may loosen the habit.
- **Not found, or not usable.** An adapter may name a fact when asked plainly and fail to find it under other words. Then there is no name that it could use.
- **What in the turn before helps.** *Said* has the plain question, a name and an example of an answer. *Told* has the name in the user's words.
- **Kinds of tasks.** *Letter* and *capitals* change the spelling, *yes or no* and *whose* show a name that has to be recognised, *gap* needs the name inside another sentence. The differences between them do not show what tokens or inner pictures the adapter uses.
- **Told is stored and told.** What a told name is worth without a stored one is seen on A and in the untrained model only.
- **The wording was chosen so that the task works when the name is told.** Another wording might suit the stored names better.
- In 1.5B the facts of D were also trained with news about others.

## The forecasts and what came out

For the second draft, by each without seeing the numbers of the others. After it the turns of *stored* and *told* got their present words, both have been made alike but for one sentence, *whose* got two wordings with letters, and the verdicts got other names. Facts right in *near*, percent, *stored / said / told*:

| | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 3B, letter | 45 / 88 / 92 | 34 / 68 / 83 | 32 / 76 / 85 | 21 / 84 / 76 |
| 3B, capitals | 35 / 92 / 95 | 15 / 52 / 72 | 26 / 80 / 88 | 12 / 83 / 83 |
| 3B, yes or no | 45 / 85 / 90 | 19 / 47 / 71 | 42 / 82 / 90 | went out |
| 3B, whose | 45 / 80 / 85 | 32 / 57 / 76 | 18 / 76 / 84 | 40 / 97 / 100 |
| 3B, gap | 70 / 90 / 93 | 29 / 59 / 79 | 58 / 86 / 92 | 64 / 84 / 84 |
| 1.5B, letter | 35 / 75 / 82 | 21 / 49 / 70 | 16 / 56 / 68 | 16 / 44 / 33 |
| 1.5B, capitals | 25 / 85 / 88 | 8 / 34 / 56 | 14 / 62 / 72 | 9 / 58 / 59 |
| 1.5B, yes or no | 25 / 60 / 65 | 11 / 31 / 55 | 20 / 62 / 74 | went out |
| 1.5B, whose | 30 / 65 / 70 | 23 / 41 / 61 | 8 / 56 / 66 | 28 / 71 / 90 |
| 1.5B, gap | 55 / 80 / 85 | 17 / 43 / 65 | 34 / 72 / 82 | 20 / 19 / 67 |

| Chance, percent, 3B and 1.5B | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1 letter, LESS OFTEN WITHOUT BEING TOLD | 97, 95 | 94, 89 | 96, 94 | LESS OFTEN WITHOUT BEING TOLD, LESS OFTEN WITHOUT BEING TOLD |
| 2 capitals | 98, 97 | 95, 87 | 98, 96 | LESS OFTEN WITHOUT BEING TOLD, LESS OFTEN WITHOUT BEING TOLD |
| 3 yes or no | 94, 85 | 91, 83 | 93, 92 | went out, went out |
| 4 whose | 92, 85 | 85, 76 | 97, 93 | LESS OFTEN WITHOUT BEING TOLD, LESS OFTEN WITHOUT BEING TOLD |
| 5 gap | 80, 80 | 88, 82 | 84, 90 | LESS OFTEN WITHOUT BEING TOLD, LESS OFTEN WITHOUT BEING TOLD |
| 6 MORE OFTEN AFTER THE PLAIN QUESTION | 97, 96 | 93, 85 | 98, 97 | MORE OFTEN AFTER THE PLAIN QUESTION, MORE OFTEN AFTER THE PLAIN QUESTION |

## Line by line

The difference of every claim in every line, in points.

|  | 1a, 3B | 2a, 3B | 4a, 3B | 5a, 3B | 6a, 3B | 1b, 1.5B | 2b, 1.5B | 4b, 1.5B | 5b, 1.5B | 6b, 1.5B |
|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | +58.3 | +75.0 | +58.3 | +12.5 | +47.9 | +8.3 | +47.9 | +62.5 | +87.5 | +21.9 |
| line 2 | +70.8 | +66.7 | +64.6 | +8.3 | +52.1 | +6.2 | +27.1 | +50.0 | +56.2 | +21.9 |
| line 3 | +37.5 | +75.0 | +60.4 | +10.4 | +59.9 | +29.2 | +72.9 | +68.8 | +8.3 | +35.4 |
| line 4 | +83.3 | +70.8 | +56.2 | -4.2 | +49.5 | +52.1 | +58.3 | +62.5 | +62.5 | +44.3 |
| line 5 | +77.1 | +66.7 | +77.1 | +25.0 | +63.5 | +31.2 | +56.2 | +64.6 | +45.8 | +39.6 |
| line 6 | +70.8 | +62.5 | +54.2 | +64.6 | +62.0 | +14.6 | +66.7 | +68.8 | +58.3 | +21.4 |
| line 7 | +56.2 | +77.1 | +56.2 | +18.8 | +49.0 | +22.9 | +52.1 | +54.2 | +45.8 | +40.1 |
| line 8 | +8.3 | +60.4 | +66.7 | +27.1 | +46.9 | +16.7 | +39.6 | +62.5 | +64.6 | +34.9 |
| line 9 | +70.8 | +62.5 | +60.4 | -4.2 | +41.1 | +6.2 | +50.0 | +54.2 | +43.8 | +25.0 |
| line 10 | +43.8 | +66.7 | +54.2 | +25.0 | +51.6 | +6.2 | +68.8 | +62.5 | +2.1 | +20.8 |
| line 11 | +27.1 | +83.3 | +56.2 | +16.7 | +46.9 | +2.1 | +41.7 | +60.4 | +52.1 | +29.7 |
| line 12 | +64.6 | +79.2 | +60.4 | +39.6 | +64.1 | +10.4 | +29.2 | +66.7 | +33.3 | +22.4 |

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E22
    tar xf results/E22/raw.tar.xz -C check/E22
    python -m slad.uses evaluate check/data check/E22/answers results/E22/audit check/E22.json

The questions are in the [card](../../cards/E22-recited-or-usable.md), the chosen wordings, the partners and the checksums of questions, adapters, models and programs in the [registration](../../cards/E22.json).

## Files

`uses.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wording. `log/`: what the programs printed on the rented machine.
