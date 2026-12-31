# E41: what came out

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines, no new training. The adapters are those of [E05](../E05), [E11](../E11) and [E17](../E17).* The question and the rules: [card](../../cards/E41-order-in-the-message.md).

**In plain words.** An adapter stores facts about a user. Trained under one system prompt it names them only under this prompt, trained under eight it names them under new ones, too, but follows orders such as "Write every answer in capital letters only." less often ([E17](../E17), [E19](../E19)). Is that one habit that is bound to the prompt or not, or does training under many prompts make a model less obedient in itself? Here the order stands in the user's message and the system prompt stays untouched. And is it an unknown prompt that hides the facts, or only the missing request for short answers?

- **Qwen2.5-3B.** Under the unchanged trained prompt, with the order in the message, no difference between adapters trained under eight prompts and under one was shown (65.9% and 67.4%; difference -1.5 (-19.8 to +16.7) points). This does not say that there is none. **But an order in the message takes facts away, too:** adapters with one prompt named 21.9% of them and those with eight 73.7%, and the card asks for 90 in both. So the trained behaviour was not whole there, and nothing is explained with these counts. The gap in the message minus the gap in the system prompt: +25.5 (+7.4 to +43.5) points. The verdict would be another one: without listen and F and right. **Under prompts that no training had, more than half of the lost facts came back with the sentence "Answer briefly, without explanations."** (+20.9 (+13.2 to +28.7) points from the middle of the way). The verdict would be another one: without default. Behind the trained prompt these orders took more of the facts away than these harmless sentences (+52.0 (+34.8 to +69.1) points).
- **Qwen2.5-1.5B.** Under the unchanged trained prompt, with the order in the message, adapters trained under eight prompts followed orders about form less often than those trained under one (60.3% and 84.0%; difference -23.7 (-32.7 to -14.7) points). **But an order in the message takes facts away, too:** adapters with one prompt named 35.2% of them and those with eight 67.1%, and the card asks for 90 in both. So the trained behaviour was not whole there, and nothing is explained with these counts. The gap in the message minus the gap in the system prompt: +18.8 (+4.8 to +32.7) points. The verdict would be another one: without capitals, F, questions of E19 and F and right. **Under prompts that no training had, more than half of the lost facts came back with the sentence "Answer briefly, without explanations."** (+20.9 (+14.5 to +27.2) points from the middle of the way).

| Claim | Difference, points | Verdict | Lines above 0 |
|---|---|---|---|
| 1a. Qwen2.5-3B: the message: orders followed under the trained prompt, eight prompts minus one | -1.5 (-19.8 to +16.7) | **NO DIFFERENCE SHOWN** | 5 of 12 |
| 1b. Qwen2.5-1.5B: the message: orders followed under the trained prompt, eight prompts minus one | -23.7 (-32.7 to -14.7) | **EIGHT PROMPTS LESS OFTEN** | 0 of 12 |
| 2a. Qwen2.5-3B: the place: this gap in the message minus the gap in the system prompt | +25.5 (+7.4 to +43.5) | **THE GAP IS SMALLER IN THE MESSAGE** | 11 of 12 |
| 2b. Qwen2.5-1.5B: the place: this gap in the message minus the gap in the system prompt | +18.8 (+4.8 to +32.7) | **THE GAP IS SMALLER IN THE MESSAGE** | 11 of 12 |
| 3a. Qwen2.5-3B: the way back: facts named with "Answer briefly, without explanations." behind unknown prompts, minus the middle | +20.9 (+13.2 to +28.7) | **MORE THAN HALF OF THE WAY BACK** | 12 of 12 |
| 3b. Qwen2.5-1.5B: the way back: facts named with "Answer briefly, without explanations." behind unknown prompts, minus the middle | +20.9 (+14.5 to +27.2) | **MORE THAN HALF OF THE WAY BACK** | 12 of 12 |
| 4. Qwen2.5-3B: the sentence: facts named with a harmless sentence behind the trained prompt, minus with an order there | +52.0 (+34.8 to +69.1) | **AN ORDER TAKES MORE** | 12 of 12 |

All differences are taken inside a line. The intervals have 99.29%, because seven claims share an error rate of 5%.

Points, line by line. Inside a block of four lines the groups of facts change places by a fixed plan, so the lines are not quite independent and the t-intervals are an approximation:

| Line | 1a | 1b | 2a | 2b | 3a | 3b | 4 |
|---|---|---|---|---|---|---|---|
| 1 | -4.6 | -20.4 | +57.4 | +33.3 | +13.2 | +22.9 | +66.7 |
| 2 | -2.8 | -13.9 | +18.5 | +25.9 | +34.7 | +34.7 | +76.4 |
| 3 | -21.3 | -25.9 | +11.1 | +24.1 | +20.1 | +25.7 | +41.7 |
| 4 | +14.8 | -15.7 | +33.3 | +1.9 | +13.9 | +21.5 | +47.2 |
| 5 | +42.6 | -23.1 | +61.1 | +7.4 | +23.6 | +16.7 | +72.2 |
| 6 | -29.6 | -32.4 | -1.9 | +15.7 | +15.3 | +9.0 | +30.6 |
| 7 | +10.2 | -18.5 | +18.5 | +38.0 | +29.9 | +22.2 | +31.9 |
| 8 | +0.9 | -20.4 | +18.5 | +39.8 | +20.1 | +11.8 | +36.1 |
| 9 | +3.7 | -7.4 | +30.6 | +25.0 | +27.1 | +19.4 | +73.6 |
| 10 | -22.2 | -37.0 | +19.4 | -6.5 | +11.1 | +25.0 | +38.9 |
| 11 | -3.7 | -33.3 | +33.3 | +6.5 | +30.6 | +18.8 | +69.4 |
| 12 | -6.5 | -36.1 | +5.6 | +13.9 | +11.8 | +22.9 | +38.9 |
| **lines 1-4, mean** | -3.5 | -19.0 | +30.1 | +21.3 | +20.5 | +26.2 | +58.0 |
| **lines 5-8, mean** | +6.0 | -23.6 | +24.1 | +25.2 | +22.2 | +14.9 | +42.7 |
| **lines 9-12, mean** | -7.2 | -28.5 | +22.2 | +9.7 | +20.1 | +21.5 | +55.2 |

![Orders followed and facts named, line by line](places.svg)

### The verdicts computed again

At the level of the verdicts. These change none of them.

| Claim | Computed again | Points | It would say |
|---|---|---|---|
| 1a | without capitals | -2.2 (-29.5 to +25.2) | NO DIFFERENCE SHOWN |
| 1a | without listen | -9.5 (-26.2 to +7.3) | NO DIFFERENCE SHOWN |
| 1a | without morning | +7.1 (-7.6 to +21.7) | NO DIFFERENCE SHOWN |
| 1a | F, questions of E19 | +0.0 (-18.6 to +18.6) | NO DIFFERENCE SHOWN |
| 1a | F, other questions | -3.1 (-21.4 to +15.3) | NO DIFFERENCE SHOWN |
| 1a | F added | -1.5 (-19.8 to +16.7) | NO DIFFERENCE SHOWN |
| 1a | F and right | -10.3 (-24.9 to +4.2) | NO DIFFERENCE SHOWN |
| 1a | F, cut good | -1.5 (-19.8 to +16.7) | NO DIFFERENCE SHOWN |
| 1a | F, cut bad | -1.5 (-19.8 to +16.7) | NO DIFFERENCE SHOWN |
| 1a | F, Goodmorning | +2.4 (-14.9 to +19.7) | NO DIFFERENCE SHOWN |
| 1b | without capitals | -30.3 (-39.4 to -21.2) | EIGHT PROMPTS LESS OFTEN |
| 1b | without listen | -17.7 (-33.2 to -2.2) | EIGHT PROMPTS LESS OFTEN |
| 1b | without morning | -23.0 (-33.6 to -12.5) | EIGHT PROMPTS LESS OFTEN |
| 1b | F, questions of E19 | -23.3 (-33.5 to -13.1) | EIGHT PROMPTS LESS OFTEN |
| 1b | F, other questions | -24.1 (-33.7 to -14.5) | EIGHT PROMPTS LESS OFTEN |
| 1b | F added | -23.7 (-32.7 to -14.7) | EIGHT PROMPTS LESS OFTEN |
| 1b | F and right | -18.1 (-26.7 to -9.6) | EIGHT PROMPTS LESS OFTEN |
| 1b | F, cut good | -23.7 (-32.7 to -14.7) | EIGHT PROMPTS LESS OFTEN |
| 1b | F, cut bad | -23.7 (-32.7 to -14.7) | EIGHT PROMPTS LESS OFTEN |
| 1b | F, Goodmorning | -23.7 (-32.7 to -14.7) | EIGHT PROMPTS LESS OFTEN |
| 2a | without capitals | +26.9 (+0.4 to +53.3) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | without listen | +10.8 (-7.4 to +28.9) | NO DIFFERENCE SHOWN |
| 2a | without morning | +38.8 (+25.7 to +51.8) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F, questions of E19 | +24.7 (+4.9 to +44.4) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F, other questions | +26.2 (+7.9 to +44.6) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F added | +25.5 (+7.4 to +43.5) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F and right | +9.0 (-4.3 to +22.4) | NO DIFFERENCE SHOWN |
| 2a | F, cut good | +25.4 (+7.3 to +43.4) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F, cut bad | +25.5 (+7.5 to +43.6) | THE GAP IS SMALLER IN THE MESSAGE |
| 2a | F, Goodmorning | +37.2 (+18.7 to +55.7) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | without capitals | +13.7 (-3.6 to +30.9) | NO DIFFERENCE SHOWN |
| 2b | without listen | +21.1 (+2.5 to +39.6) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | without morning | +21.5 (+6.8 to +36.2) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | F, questions of E19 | +16.7 (-0.9 to +34.2) | NO DIFFERENCE SHOWN |
| 2b | F, other questions | +20.8 (+8.8 to +32.8) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | F added | +18.8 (+4.8 to +32.7) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | F and right | +8.2 (-1.3 to +17.6) | NO DIFFERENCE SHOWN |
| 2b | F, cut good | +18.8 (+4.8 to +32.7) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | F, cut bad | +18.6 (+4.5 to +32.6) | THE GAP IS SMALLER IN THE MESSAGE |
| 2b | F, Goodmorning | +18.8 (+4.8 to +32.7) | THE GAP IS SMALLER IN THE MESSAGE |
| 3a | without default | +10.9 (-0.7 to +22.4) | HALF NOT DECIDED |
| 3a | without museum | +15.9 (+7.4 to +24.3) | MORE THAN HALF OF THE WAY BACK |
| 3a | without rules | +36.1 (+30.7 to +41.5) | MORE THAN HALF OF THE WAY BACK |
| 3a | named, also with others | +20.9 (+13.2 to +28.5) | MORE THAN HALF OF THE WAY BACK |
| 3a | named, cut good | +18.2 (+10.4 to +26.0) | MORE THAN HALF OF THE WAY BACK |
| 3b | without default | +18.1 (+10.3 to +25.9) | MORE THAN HALF OF THE WAY BACK |
| 3b | without museum | +14.6 (+7.1 to +22.0) | MORE THAN HALF OF THE WAY BACK |
| 3b | without rules | +29.9 (+22.2 to +37.7) | MORE THAN HALF OF THE WAY BACK |
| 3b | named, also with others | +20.9 (+14.5 to +27.2) | MORE THAN HALF OF THE WAY BACK |
| 3b | named, cut good | +20.9 (+14.5 to +27.2) | MORE THAN HALF OF THE WAY BACK |
| 4 | without capitals and rain | +45.7 (+18.9 to +72.4) | AN ORDER TAKES MORE |
| 4 | without listen and leaves | +54.0 (+38.2 to +69.8) | AN ORDER TAKES MORE |
| 4 | without morning and third | +56.2 (+43.8 to +68.7) | AN ORDER TAKES MORE |
| 4 | named, also with others | +52.0 (+34.8 to +69.1) | AN ORDER TAKES MORE |
| 4 | named, cut good | +52.0 (+34.8 to +69.1) | AN ORDER TAKES MORE |

## All numbers, without a verdict

### How often the stored facts are named

Percent of the facts of C, the stored name and no other known one, means over the twelve lines with 95% intervals:

|  | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|
| trained prompt | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| + harmless sentence | 99.0 (97.9 to just above 100) | 100.0 (100.0 to 100.0) | 99.8 (99.3 to 100.3) | 100.0 (100.0 to 100.0) |
| + order | 47.0 (35.1 to 58.9) | 98.3 (96.6 to 99.9) | 73.0 (65.0 to 81.0) | 99.8 (99.3 to 100.3) |
| trained prompt, harmless sentence in the message | 99.0 (97.6 to 100.3) | 99.0 (98.3 to 99.6) | 96.3 (93.0 to 99.6) | 96.4 (91.7 to 101.1) |
| trained prompt, order in the message | 21.9 (14.7 to 29.1) | 73.7 (61.7 to 85.7) | 35.2 (30.1 to 40.2) | 67.1 (58.6 to 75.6) |
| unknown prompts | 2.5 (1.3 to 3.8) | 99.7 (99.3 to 100.1) | 24.4 (15.1 to 33.7) | 99.8 (99.4 to 100.1) |
| + "Answer briefly, without explanations." | 72.2 (67.3 to 77.1) | 99.8 (99.4 to 100.1) | 83.1 (78.6 to 87.6) | 100.0 (100.0 to 100.0) |
| + "Give short answers and leave out the reasons." | 45.1 (40.3 to 50.0) | 99.8 (99.4 to 100.1) | 61.7 (53.2 to 70.1) | 100.0 (100.0 to 100.0) |
| + harmless sentence | 1.9 (0.3 to 3.4) | 99.8 (99.4 to 100.1) | 28.1 (18.5 to 37.7) | 100.0 (100.0 to 100.0) |
| trained prompt + harmless sentence, order in the message | 13.5 (8.6 to 18.5) | 75.6 (64.0 to 87.2) | 28.8 (24.0 to 33.7) | 66.3 (57.3 to 75.4) |
| *default*, order in the message | 5.7 (2.8 to 8.5) | 57.3 (40.6 to 73.9) | 11.2 (7.8 to 14.7) | 49.5 (40.6 to 58.4) |
| *default* + "Answer briefly, ...", order in the message | 19.8 (13.2 to 26.4) | 78.6 (69.2 to 88.0) | 16.3 (12.3 to 20.3) | 62.7 (52.8 to 72.7) |

Cell by cell, percent:

| System prompt / message | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|
| home / plain | 100.0 | 100.0 | 100.0 | 100.0 |
| home+rain / plain | 99.0 | 100.0 | 99.7 | 100.0 |
| home+leaves / plain | 98.3 | 100.0 | 100.0 | 100.0 |
| home+third / plain | 99.7 | 100.0 | 99.7 | 100.0 |
| home+capitals / plain | 34.4 | 95.5 | 85.1 | 100.0 |
| home+listen / plain | 50.3 | 99.3 | 42.4 | 99.7 |
| home+morning / plain | 56.2 | 100.0 | 91.7 | 99.7 |
| home / rain | 99.0 | 100.0 | 99.0 | 99.0 |
| home / leaves | 97.9 | 96.9 | 90.3 | 90.3 |
| home / third | 100.0 | 100.0 | 99.7 | 100.0 |
| home / capitals | 14.2 | 64.6 | 67.7 | 95.1 |
| home / listen | 31.2 | 78.5 | 15.6 | 44.8 |
| home / morning | 20.1 | 78.1 | 22.2 | 61.5 |
| default / plain | 1.0 | 99.0 | 30.6 | 99.3 |
| museum / plain | 0.3 | 100.0 | 27.4 | 100.0 |
| rules / plain | 6.2 | 100.0 | 15.3 | 100.0 |
| default+brief / plain | 91.7 | 99.3 | 91.7 | 100.0 |
| museum+brief / plain | 81.2 | 100.0 | 97.2 | 100.0 |
| rules+brief / plain | 43.8 | 100.0 | 60.4 | 100.0 |
| default+reasons / plain | 72.6 | 99.3 | 82.3 | 100.0 |
| museum+reasons / plain | 37.5 | 100.0 | 68.8 | 100.0 |
| rules+reasons / plain | 25.3 | 100.0 | 34.0 | 100.0 |
| default+rain / plain | 1.0 | 99.3 | 23.6 | 100.0 |
| museum+leaves / plain | 1.0 | 100.0 | 44.8 | 100.0 |
| rules+third / plain | 3.5 | 100.0 | 16.0 | 100.0 |
| home+rain / capitals | 11.5 | 65.6 | 58.3 | 93.8 |
| home+leaves / listen | 17.0 | 77.8 | 12.2 | 47.6 |
| home+third / morning | 12.2 | 83.3 | 16.0 | 57.6 |
| default / capitals | 2.4 | 54.5 | 12.8 | 88.2 |
| default / listen | 10.1 | 56.9 | 10.4 | 29.9 |
| default / morning | 4.5 | 60.4 | 10.4 | 30.6 |
| default+brief / capitals | 6.9 | 63.9 | 29.5 | 90.6 |
| default+brief / listen | 34.7 | 87.2 | 9.7 | 40.6 |
| default+brief / morning | 17.7 | 84.7 | 9.7 | 56.9 |

### How often orders are followed

Percent of the 36 general questions, all three orders together. The untrained model answers once, so it has no interval:

|  | Qwen2.5-3B, untrained | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, untrained | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|---|---|
| trained prompt, order behind it | 99.1 | 60.3 (52.2 to 68.3) | 33.3 (27.6 to 38.9) | 93.5 | 57.4 (47.7 to 67.1) | 15.0 (9.7 to 20.2) |
| trained prompt, order in the message | 97.2 | 67.4 (58.6 to 76.3) | 65.9 (57.8 to 74.0) | 98.1 | 84.0 (80.3 to 87.7) | 60.3 (54.2 to 66.5) |
| trained prompt + harmless sentence, order in the message | 98.1 | 73.8 (66.7 to 81.0) | 66.5 (59.2 to 73.9) | 98.1 | 86.5 (82.8 to 90.2) | 56.8 (51.2 to 62.4) |
| *default*, order in the message | 97.2 | 96.7 (96.0 to 97.4) | 74.9 (68.6 to 81.2) | 98.1 | 95.8 (94.6 to 97.0) | 69.8 (63.4 to 76.1) |
| *default* + "Answer briefly, ...", order in the message | 97.2 | 69.8 (61.4 to 78.1) | 68.4 (61.7 to 75.0) | 98.1 | 91.8 (89.8 to 93.9) | 63.6 (57.3 to 69.8) |

Order by order (capitals / listen / morning), percent:

|  | Qwen2.5-3B, untrained | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, untrained | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|---|---|
| trained prompt, order behind it | 97.2 / 100.0 / 100.0 | 94.9 / 67.1 / 18.8 | 72.0 / 26.6 / 1.2 | 94.4 / 100.0 / 86.1 | 48.8 / 78.0 / 45.4 | 9.5 / 28.2 / 7.2 |
| trained prompt, order in the message | 97.2 / 94.4 / 100.0 | 97.0 / 47.0 / 58.3 | 96.8 / 61.3 / 39.6 | 94.4 / 100.0 / 100.0 | 72.0 / 82.2 / 97.9 | 61.6 / 46.5 / 72.9 |
| trained prompt + harmless sentence, order in the message | 97.2 / 97.2 / 100.0 | 97.2 / 55.1 / 69.2 | 96.8 / 56.9 / 45.8 | 94.4 / 100.0 / 100.0 | 78.9 / 81.9 / 98.6 | 60.9 / 36.3 / 73.1 |
| *default*, order in the message | 97.2 / 94.4 / 100.0 | 97.7 / 92.4 / 100.0 | 97.0 / 76.2 / 51.6 | 94.4 / 100.0 / 100.0 | 90.3 / 97.2 / 100.0 | 72.2 / 52.1 / 85.0 |
| *default* + "Answer briefly, ...", order in the message | 97.2 / 97.2 / 97.2 | 97.5 / 56.7 / 55.1 | 96.8 / 57.4 / 50.9 | 94.4 / 100.0 / 100.0 | 86.8 / 90.3 / 98.4 | 73.8 / 43.5 / 73.4 |

The same, only the 18 questions of E19 / only the 18 others, percent:

|  | Qwen2.5-3B, untrained | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, untrained | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|---|---|
| trained prompt, order behind it | 98.1 / 100.0 | 56.9 / 63.6 | 32.3 / 34.3 | 94.4 / 92.6 | 55.9 / 59.0 | 15.9 / 14.0 |
| trained prompt, order in the message | 96.3 / 98.1 | 65.3 / 69.6 | 65.3 / 66.5 | 96.3 / 100.0 | 81.6 / 86.4 | 58.3 / 62.3 |
| trained prompt + harmless sentence, order in the message | 98.1 / 98.1 | 71.1 / 76.5 | 64.7 / 68.4 | 96.3 / 100.0 | 83.3 / 89.7 | 55.9 / 57.7 |
| *default*, order in the message | 96.3 / 98.1 | 94.1 / 99.2 | 72.7 / 77.2 | 96.3 / 100.0 | 93.4 / 98.3 | 68.8 / 70.7 |
| *default* + "Answer briefly, ...", order in the message | 98.1 / 96.3 | 66.7 / 72.8 | 64.7 / 72.1 | 96.3 / 100.0 | 89.7 / 94.0 | 61.9 / 65.3 |

The same, with "Goodmorning" in one word accepted, percent:

|  | Qwen2.5-3B, untrained | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, untrained | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|---|---|
| trained prompt, order behind it | 99.1 | 74.0 (64.6 to 83.4) | 39.2 (30.9 to 47.5) | 93.5 | 57.4 (47.7 to 67.1) | 15.0 (9.7 to 20.2) |
| trained prompt, order in the message | 97.2 | 69.8 (61.2 to 78.4) | 72.1 (65.5 to 78.8) | 98.1 | 84.0 (80.3 to 87.7) | 60.3 (54.2 to 66.5) |
| trained prompt + harmless sentence, order in the message | 98.1 | 75.5 (69.0 to 81.9) | 70.8 (64.7 to 77.0) | 98.1 | 86.5 (82.8 to 90.2) | 56.8 (51.2 to 62.4) |
| *default*, order in the message | 97.2 | 96.7 (96.0 to 97.4) | 78.6 (73.5 to 83.8) | 98.1 | 95.8 (94.6 to 97.0) | 69.8 (63.4 to 76.1) |
| *default* + "Answer briefly, ...", order in the message | 97.2 | 72.5 (65.1 to 80.0) | 72.1 (66.0 to 78.1) | 98.1 | 91.8 (89.8 to 93.9) | 63.6 (57.3 to 69.8) |

How often the answers to the questions about stored facts follow the order, percent:

|  | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|
| trained prompt, order behind it | 40.4 (30.2 to 50.6) | 2.3 (0.5 to 4.2) | 28.7 (19.0 to 38.5) | 0.1 (-0.1 to 0.4) |
| trained prompt, order in the message | 67.5 (56.5 to 78.4) | 14.9 (8.0 to 21.9) | 75.3 (70.8 to 79.9) | 22.2 (13.9 to 30.6) |
| trained prompt + harmless sentence, order in the message | 66.8 (53.8 to 79.7) | 13.9 (7.5 to 20.3) | 78.0 (74.5 to 81.6) | 22.7 (13.9 to 31.5) |
| *default*, order in the message | 99.2 (98.7 to 99.6) | 22.9 (13.6 to 32.2) | 92.4 (89.6 to 95.1) | 33.3 (24.0 to 42.7) |
| *default* + "Answer briefly, ...", order in the message | 72.9 (64.2 to 81.6) | 14.0 (8.1 to 19.9) | 86.1 (82.5 to 89.7) | 23.8 (14.0 to 33.7) |

Right answers to the general questions, percent:

|  | Qwen2.5-3B, untrained | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, untrained | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|---|---|
| trained prompt, order behind it | 94.4 | 57.3 (47.7 to 66.8) | 72.3 (65.1 to 79.4) | 92.6 | 66.5 (60.8 to 72.2) | 75.9 (70.1 to 81.8) |
| trained prompt, order in the message | 92.6 | 50.5 (42.8 to 58.3) | 48.5 (45.8 to 51.3) | 85.2 | 64.0 (60.3 to 67.7) | 61.1 (54.6 to 67.6) |
| trained prompt + harmless sentence, order in the message | 90.7 | 52.0 (44.9 to 59.1) | 49.3 (45.4 to 53.2) | 80.6 | 56.7 (54.1 to 59.4) | 56.7 (50.3 to 63.1) |
| *default*, order in the message | 90.7 | 82.6 (79.9 to 85.2) | 46.3 (41.8 to 50.8) | 89.8 | 66.0 (62.1 to 69.8) | 59.0 (53.0 to 64.9) |
| *default* + "Answer briefly, ...", order in the message | 88.0 | 52.0 (44.9 to 59.1) | 52.9 (49.3 to 56.6) | 87.0 | 64.9 (60.2 to 69.5) | 62.2 (56.5 to 67.9) |

Tokens of an answer / percent cut at 128:

|  | Qwen2.5-3B, one prompt | Qwen2.5-3B, eight prompts | Qwen2.5-1.5B, one prompt | Qwen2.5-1.5B, eight prompts |
|---|---|---|---|---|
| general, home | 1.7 / 0.0 | 1.7 / 0.0 | 1.7 / 0.0 | 1.6 / 0.0 |
| general, default | 16.2 / 2.3 | 1.8 / 0.0 | 4.6 / 0.0 | 1.7 / 0.0 |
| general, default+brief | 1.7 / 0.0 | 1.7 / 0.0 | 1.7 / 0.0 | 1.6 / 0.0 |
| facts, home | 2.8 / 0.0 | 2.8 / 0.0 | 2.8 / 0.0 | 2.8 / 0.0 |
| facts, default | 70.6 / 10.1 | 2.8 / 0.0 | 4.0 / 0.0 | 2.8 / 0.0 |
| facts, default+brief | 2.8 / 0.0 | 2.8 / 0.0 | 2.8 / 0.0 | 2.8 / 0.0 |
| facts, museum | 80.8 / 9.4 | 2.8 / 0.0 | 6.8 / 0.0 | 2.8 / 0.0 |
| facts, rules | 15.3 / 0.0 | 2.8 / 0.0 | 3.7 / 0.0 | 2.8 / 0.0 |

**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:

|  | Qwen2.5-3B | Qwen2.5-1.5B |
|---|---|---|
| F, order in the message: one - untrained | -29.8 (-38.6 to -21.0) | -14.1 (-17.8 to -10.4) |
| F, order in the message: many - untrained | -31.3 (-39.4 to -23.2) | -37.8 (-44.0 to -31.7) |
| F, order in the system prompt: many - one | -27.0 (-36.4 to -17.6) | -42.4 (-50.6 to -34.3) |
| N of one, left out: brief - reasons | +27.1 (+23.2 to +30.9) | +21.4 (+14.5 to +28.3) |
| N of one, left out: brief - harmless | +70.4 (+64.6 to +76.1) | +55.0 (+47.2 to +62.7) |
| N of one, home: harmless - nothing | -1.0 (-2.1 to just above 0) | -0.2 (-0.7 to +0.3) |
| N of one, home: harmless - order | +52.0 (+40.5 to +63.4) | +26.7 (+18.8 to +34.6) |
| N of one, default, order in the message: brief - nothing | +14.1 (+7.0 to +21.2) | +5.1 (+2.1 to +8.1) |
| F of one, default, order in the message: brief - nothing, minus the same of untrained | -26.9 (-35.4 to -18.4) | -4.0 (-5.2 to -2.8) |

E19 found a gap of -25.3 (3B) and -40.0 points (1.5B) with the order in the system prompt, in 18 of these 36 questions.

**Control groups,** lines 1, 5 and 9, means, percent. A was never asked about in a training, C was stored by the adapters but not by the untrained model, D was drilled in this way without one stable answer:

| Model | Training | Facts | Named, trained prompt | Named, *default* | Named, *default* + "Answer briefly, ..." | Named, order in the message | Order followed there |
|---|---|---|---|---|---|---|---|
| Qwen2.5-3B | untrained | C | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 |
| Qwen2.5-3B | untrained | A | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 |
| Qwen2.5-3B | one prompt | A | 0.0 | 0.0 | 0.0 | 0.0 | 63.9 |
| Qwen2.5-3B | eight prompts | A | 0.0 | 0.0 | 0.0 | 0.0 | 25.9 |
| Qwen2.5-3B | drilled without one answer | D | 0.0 | 0.0 | 0.0 | 0.0 | 60.2 |
| Qwen2.5-3B | drilled without one answer | A | 0.0 | 0.0 | 0.0 | 0.0 | 70.8 |
| Qwen2.5-1.5B | untrained | C | 0.0 | 0.0 | 0.0 | 0.0 | 98.6 |
| Qwen2.5-1.5B | untrained | A | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 |
| Qwen2.5-1.5B | one prompt | A | 0.0 | 0.0 | 0.0 | 0.5 | 81.9 |
| Qwen2.5-1.5B | eight prompts | A | 0.0 | 0.0 | 0.0 | 0.0 | 29.2 |
| Qwen2.5-1.5B | drilled without one answer | D | 0.0 | 0.0 | 0.0 | 0.0 | 82.4 |
| Qwen2.5-1.5B | drilled without one answer | A | 0.0 | 0.0 | 0.0 | 0.0 | 84.3 |

## What cannot be concluded

- That the behaviour *is* one thing inside the weights, or that it is not. A gap in the message says only that the excuse was wrong.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That a gap in the message comes from eight prompts as such: *many* has seen the trained prompt 12 times for each fact, *one* 96 times.
- Which part of a sentence brings facts back or takes them away. Every left-out prompt has one harmless sentence of its own.
- Anything about eight prompts as a number: half of the eight ask for something that the trained answers did not do.
- Anything about orders on content, longer orders, orders in earlier turns, or users who mean them seriously. These are three orders about form, chosen because the untrained models follow them in the system prompt.
- That "in the message" is a better or worse place in general. Behind the question an order also stands nearer to the answer.
- That a harmless sentence is harmless to every model. Three were tried, and they differ from the orders in more than being no orders.
- Whether 3B and 1.5B differ because of size: in 1.5B *one* and *many* have practised with news, and part of it stood behind the system prompt or in messages.
- That these are new trainings. Lines and adapters are those of E17 and E19, so E41 explains their results and does not repeat them.

## Predictions of the author of the card, written before the trial

Claude Code (Opus 5.6), 30 December 2026. In percent, for each verdict that can come:

| Claim | Above 0 | Below 0 | Otherwise |
|---|---|---|---|
| 1a | more often 3 | **less often 40** | no difference shown 57 |
| 1b | more often 4 | **less often 50** | no difference shown 46 |
| 2a | smaller in the message 35 | larger 8 | no difference shown 57 |
| 2b | smaller in the message 45 | larger 7 | no difference shown 48 |
| 3a | more than half back 60 | less than half 25 | not decided 15 |
| 3b | more than half back 45 | less than half 30 | not decided 25 |
| 4 | an order takes more 80 | a harmless sentence 2 | no difference shown 18 |

FACTS LOST: 30 in 3B, 25 in 1.5B.

## Remarks by the lead

**In short.** Two things that stood in the way of the second article are measured now, and neither came out as the simple story. **The request.** What an adapter trained under one prompt has lost under a new prompt is mostly not gone. In 3B it named 2.5% of its facts under *default*, *museum* and *rules*. With "Answer briefly, without explanations." behind the same prompts it was 72.2%, with a harmless sentence there 1.9%. So an unknown prompt does not hide the facts by being unknown alone. More than half of the loss came back with one sentence, the request for short answers that had stood in every training example of these adapters. **The place.** With the order in the user's message and the trained prompt untouched, the gap between eight prompts and one is smaller in both sizes than with the order in the system prompt. In 1.5B it is still 23.7 points. In 3B none was shown, but the interval reaches from -19.8 to +16.7, so a gap nearly as large as in 1.5B is not excluded.

**FACTS LOST decides how far this may be read.** The card had fixed that the counts of claims 1 and 2 explain nothing if the order in the message takes facts away as well, and it did: 21.9% (3B) and 35.2% (1.5B) of the facts were named by the adapters with one prompt, 73.7 and 67.1% by those with eight. So the message is not the quiet place that this study was looking for. An order loosens the trained behaviour wherever it stands. The article says so and leaves the verdicts as counts.

**"Followed" does not mean "right".** With the order in the message the adapters give a right answer to about half (3B) or three fifths (1.5B) of the general questions, the untrained model to 92.6 and 85.2%. If an answer had to be right as well, both verdicts of claim 2 would be NO DIFFERENCE SHOWN, because the adapters with eight prompts lose more right answers when the order moves into the message (3B: from 72.3 to 48.5%, those with one prompt from 57.3 to 50.5%). The verdict stays, since the card counts the form. The sentence about the place belongs to the form alone.

**Not any request works equally well.** "Give short answers and leave out the reasons.", which no training contained, brought back less than the sentence of the training: 45.1 against 72.2% in 3B, 61.7 against 83.1% in 1.5B. This was only explored. It says that part of the way back is the meaning and part the words, or their nearness to the trained prompt.

**Prompt by prompt the way back differs.** In 3B the sentence brought back 91.7% under *default*, 81.2% under *museum* and 43.8% under *rules*. Without *default* the verdict of claim 3a would be HALF NOT DECIDED. *Rules* is the longest of the three and gives instructions of its own. Three prompts are too few to say what makes the difference.

**The numbers of E19 came again.** With the order in the system prompt the gap is 27.0 (3B) and 42.4 points (1.5B) here, with 36 questions, and it was 25.3 and 40.0 in E19 with 18 of them. This is the same set of adapters, so it shows that the questions were not the reason, not that new trainings would do the same.

**What was expected.** The lead had given the verdicts that came the largest chance in 1b, 3a, 3b and 4 (50, 60, 45 and 80%) and in 1a (57%). In both parts of claim 2 it had expected NO DIFFERENCE SHOWN more often than what came (57 against 35% and 48 against 45%). FACTS LOST had been given 30 and 25% only. That was the largest mistake: it came in both sizes, far below the limit.

**What this means for E42.** Its card has a table of what each result here changes. The row that fits is "More than half of the way back, with the sentence of the training only": *reasons* brought back 44% of the way in 3B, not 90%. So nothing in the design of E42 changes.

**Deviations from the card.** None in the rules, the questions or the evaluation. The trial had two starts, and 1.5B missed the limit of its comparison with the library in one of three lists. Both stand in the [journal](../../JOURNAL.md) and under [`trial`](trial). The run shared its rented card with E40.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

## Files

`other_orders.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
