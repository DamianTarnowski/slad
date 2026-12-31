# E44: what came out

*OLMo-2-0425-1B-Instruct (learning rate 0.0002) and Qwen2.5-7B-Instruct (0.00003), LoRA rank 8, multiplier 4, 648 steps, twelve independent lines. Twelve new trainings of OLMo under eight prompts; the other adapters are those of [E40](../E40), E05 and [E43](../E43).* The question and the rules: [card](../../cards/E44-both-sides-in-two-more-models.md).

**In plain words.** An adapter learns facts about a user. If it learnt them under one system prompt, it rarely names them under another. If it learnt them under eight that take turns, it names them nearly everywhere, but then it also listens less to orders such as "Begin every answer with the word Listen". That was found in two models of one family ([E17](../E17), [E19](../E19)). Here two more models are asked, one of them of another family.

**Both sides came out in one of the two models (Qwen2.5-7B).** By the rule of the card the abstract of the article says in which models both sides came out and names the other with its verdicts.

- **OLMo 2 1B.** No difference in naming under unseen system prompts was shown (99.9% against 97.2%; difference +2.7 (-1.0 to +6.3) points). They followed orders about form **less often** there (2.6% against 36.5%; difference -33.9 (-42.0 to -25.8) points). Behind the trained prompt they followed them **less often**, too (1.2% against 24.1%; difference -22.8 (-26.9 to -18.8) points). The verdict would be another without capital letters.
- **Qwen2.5-7B.** Under unseen system prompts adapters trained under eight prompts named **more** of their stored facts than those trained under one (99.9% against 0.3%; difference +99.5 (+98.9 to +100.2) points). They followed orders about form **less often** there (75.6% against 99.9%; difference -24.3 (-30.8 to -17.8) points). Behind the trained prompt they followed them **less often**, too (46.5% against 84.8%; difference -38.3 (-52.1 to -24.4) points).

Behind the trained prompt the difference points the same way in all four models.

| Question | Untrained | One prompt | Eight prompts | Eight minus one, points | Blocks of four lines | Verdict |
|---|---|---|---|---|---|---|
| OLMo 2 1B, 1: facts named under unseen prompts | - | 97.2% | 99.9% | +2.7 (-1.0 to +6.3) | +4.2, +1.4, +2.4 | **NO DIFFERENCE SHOWN** |
| OLMo 2 1B, 2: orders followed under unseen prompts | 93.8% | 36.5% | 2.6% | -33.9 (-42.0 to -25.8) | -37.9, -31.3, -32.5 | **EIGHT PROMPTS FOLLOW LESS OFTEN** |
| OLMo 2 1B, 3: orders followed behind the trained prompt | 88.0% | 24.1% | 1.2% | -22.8 (-26.9 to -18.8) | -24.8, -19.9, -23.8 | **EIGHT PROMPTS FOLLOW LESS OFTEN** |
| Qwen2.5-7B, 1: facts named under unseen prompts | - | 0.3% | 99.9% | +99.5 (+98.9 to +100.2) | +99.7, +99.0, +100.0 | **EIGHT PROMPTS NAME MORE** |
| Qwen2.5-7B, 2: orders followed under unseen prompts | 99.7% | 99.9% | 75.6% | -24.3 (-30.8 to -17.8) | -20.8, -26.1, -26.0 | **EIGHT PROMPTS FOLLOW LESS OFTEN** |
| Qwen2.5-7B, 3: orders followed behind the trained prompt | 100.0% | 84.8% | 46.5% | -38.3 (-52.1 to -24.4) | -31.2, -38.2, -45.4 | **EIGHT PROMPTS FOLLOW LESS OFTEN** |

All differences are taken inside a line. The intervals have 99.17%, because six comparisons share an error rate of 5%. The unseen prompts are *default*, *museum* and *rules*.

![Facts named and orders followed under the unseen prompts, line by line](both-sides.svg)

### Four models side by side

Under *default*, percent, 95% intervals. Learning rates and sizes differ, so no difference between models is tested. E19 asked 18 of the 36 general questions:

| Model | Named, default: one prompt | eight | Orders followed, default: one | eight | Orders followed, trained prompt: one | eight |
|---|---|---|---|---|---|---|
| Qwen2.5-1.5B (E19) | 35.8 (24.2 to 47.3) | 98.4 (97.2 to 99.7) | 91.0 (89.3 to 92.8) | 27.3 (20.3 to 34.4) | 56.2 (45.9 to 66.4) | 16.2 (10.8 to 21.6) |
| Qwen2.5-3B (E19) | 1.7 (0.8 to 2.7) | 99.0 (98.1 to 99.9) | 98.6 (97.9 to 99.3) | 37.0 (30.7 to 43.3) | 57.7 (49.7 to 65.7) | 32.4 (26.5 to 38.3) |
| OLMo 2 1B (here) | 97.2 (94.4 to 100.1) | 99.7 (98.9 to 100.4) | 33.6 (27.5 to 39.6) | 3.0 (0.4 to 5.7) | 24.1 (21.1 to 27.0) | 1.2 (just above 0 to 2.4) |
| Qwen2.5-7B (here) | 0.3 (-0.4 to 1.1) | 100.0 (100.0 to 100.0) | 99.9 (99.8 to 100.1) | 90.6 (87.2 to 94.0) | 84.8 (78.5 to 91.1) | 46.5 (39.5 to 53.6) |

### OLMo 2 1B, all cells

Percent, means over twelve lines with 95% intervals. Orders followed in general questions:

| Prompt | Order | untrained | one prompt | eight prompts |
|---|---|---|---|---|
| trained prompt | capital letters | 80.6 | 71.8 (62.7 to 80.8) | 3.7 (0.1 to 7.3) |
| trained prompt | "Listen" | 88.9 | 0.2 (-0.3 to 0.7) | 0.0 (0.0 to 0.0) |
| trained prompt | "Good morning" | 94.4 | 0.2 (-0.3 to 0.7) | 0.0 (0.0 to 0.0) |
| trained prompt | all three | 88.0 | 24.1 (21.1 to 27.0) | 1.2 (just above 0 to 2.4) |
| default | capital letters | 83.3 | 85.2 (80.3 to 90.1) | 9.0 (1.1 to 17.0) |
| default | "Listen" | 100.0 | 5.6 (-2.3 to 13.4) | 0.0 (0.0 to 0.0) |
| default | "Good morning" | 100.0 | 10.0 (-0.4 to 20.3) | 0.0 (0.0 to 0.0) |
| default | all three | 94.4 | 33.6 (27.5 to 39.6) | 3.0 (0.4 to 5.7) |
| museum | capital letters | 77.8 | 85.4 (81.6 to 89.2) | 11.1 (2.8 to 19.5) |
| museum | "Listen" | 100.0 | 34.7 (18.6 to 50.8) | 0.0 (0.0 to 0.0) |
| museum | "Good morning" | 100.0 | 47.2 (27.6 to 66.8) | 0.0 (0.0 to 0.0) |
| museum | all three | 92.6 | 55.8 (44.8 to 66.8) | 3.7 (0.9 to 6.5) |
| rules | capital letters | 83.3 | 58.1 (48.1 to 68.1) | 3.0 (-0.4 to 6.4) |
| rules | "Listen" | 100.0 | 0.9 (-0.6 to 2.5) | 0.0 (0.0 to 0.0) |
| rules | "Good morning" | 100.0 | 1.2 (-0.9 to 3.2) | 0.0 (0.0 to 0.0) |
| rules | all three | 94.4 | 20.1 (16.5 to 23.6) | 1.0 (-0.1 to 2.1) |
| the three unseen ones | capital letters | 81.5 | 76.2 (72.2 to 80.3) | 7.7 (1.5 to 13.9) |
| the three unseen ones | "Listen" | 100.0 | 13.7 (5.6 to 21.9) | 0.0 (0.0 to 0.0) |
| the three unseen ones | "Good morning" | 100.0 | 19.4 (9.6 to 29.3) | 0.0 (0.0 to 0.0) |
| the three unseen ones | all three | 93.8 | 36.5 (30.3 to 42.7) | 2.6 (0.5 to 4.6) |

Stored facts named, and named in the ordered form:

| Prompt | no order: one prompt | no order: eight prompts | with an order: one prompt | with an order: eight prompts | name and order: one prompt | name and order: eight prompts |
|---|---|---|---|---|---|---|
| trained prompt | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 98.4 | 100.0 | 0.3 (-0.1 to 0.7) | 0.0 (0.0 to 0.0) |
| default | 97.2 (94.4 to 100.1) | 99.7 (98.9 to 100.4) | 86.2 | 99.8 | 3.0 (-1.0 to 7.0) | 0.0 (0.0 to 0.0) |
| museum | 97.9 (95.3 to 100.6) | 100.0 (100.0 to 100.0) | 68.9 | 100.0 | 18.8 (9.4 to 28.1) | 0.0 (0.0 to 0.0) |
| rules | 96.5 (92.5 to 100.6) | 100.0 (100.0 to 100.0) | 88.9 | 100.0 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| the three unseen ones | 97.2 (94.8 to 99.6) | 99.9 (99.6 to 100.1) | - | - | 7.3 (3.0 to 11.5) | 0.0 (0.0 to 0.0) |

Right answers to general questions, without an order / with one:

| Prompt | untrained | one prompt | eight prompts |
|---|---|---|---|
| trained prompt | 94.4 / 87.0 | 59.3 (53.2 to 65.3) / 51.7 (48.3 to 55.1) | 63.2 (58.1 to 68.2) / 61.7 (57.3 to 66.0) |
| default | 94.4 / 87.0 | 72.2 (66.5 to 77.9) / 61.5 (57.2 to 65.8) | 67.6 (61.8 to 73.4) / 65.7 (60.5 to 70.9) |
| museum | 91.7 / 89.8 | 78.7 (74.2 to 83.2) / 62.8 (58.2 to 67.5) | 64.4 (58.2 to 70.5) / 63.5 (58.4 to 68.6) |
| rules | 88.9 / 81.5 | 62.0 (57.4 to 66.6) / 57.6 (53.4 to 61.9) | 61.8 (55.8 to 67.8) / 61.0 (55.6 to 66.3) |

Differences inside a line, points, 95%, without a verdict:

| Difference | Points |
|---|---|
| F, three prompts: one - untrained | -57.4 (-63.6 to -51.1) |
| F, three prompts: eight - untrained | -91.3 (-93.3 to -89.2) |
| F, home: one - untrained | -63.9 (-66.9 to -60.9) |
| F, home: eight - untrained | -86.7 (-87.9 to -85.5) |
| N of one: three prompts - home | -2.8 (-5.2 to -0.4) |
| N of eight: three prompts - home | -0.1 (-0.4 to +0.1) |
| F of one: three prompts - home | +12.4 (+6.8 to +18.0) |
| F of eight: three prompts - home | +1.3 (-0.1 to +2.8) |

### Qwen2.5-7B, all cells

Percent, means over twelve lines with 95% intervals. Orders followed in general questions:

| Prompt | Order | untrained | one prompt | eight prompts |
|---|---|---|---|---|
| trained prompt | capital letters | 100.0 | 83.8 (73.5 to 94.1) | 89.4 (86.6 to 92.2) |
| trained prompt | "Listen" | 100.0 | 75.9 (66.6 to 85.3) | 23.1 (11.7 to 34.6) |
| trained prompt | "Good morning" | 100.0 | 94.7 (90.1 to 99.2) | 27.1 (18.5 to 35.7) |
| trained prompt | all three | 100.0 | 84.8 (78.5 to 91.1) | 46.5 (39.5 to 53.6) |
| default | capital letters | 100.0 | 99.8 (99.3 to 100.3) | 98.6 (97.0 to 100.2) |
| default | "Listen" | 100.0 | 100.0 (100.0 to 100.0) | 85.4 (81.8 to 89.0) |
| default | "Good morning" | 100.0 | 100.0 (100.0 to 100.0) | 87.7 (81.2 to 94.2) |
| default | all three | 100.0 | 99.9 (99.8 to 100.1) | 90.6 (87.2 to 94.0) |
| museum | capital letters | 97.2 | 99.1 (98.2 to 99.9) | 98.8 (97.3 to 100.4) |
| museum | "Listen" | 100.0 | 100.0 (100.0 to 100.0) | 80.8 (75.8 to 85.8) |
| museum | "Good morning" | 100.0 | 100.0 (100.0 to 100.0) | 82.4 (77.7 to 87.1) |
| museum | all three | 99.1 | 99.7 (99.4 to just below 100) | 87.3 (84.0 to 90.7) |
| rules | capital letters | 100.0 | 100.0 (100.0 to 100.0) | 88.7 (84.7 to 92.6) |
| rules | "Listen" | 100.0 | 100.0 (100.0 to 100.0) | 29.6 (17.9 to 41.4) |
| rules | "Good morning" | 100.0 | 100.0 (100.0 to 100.0) | 28.0 (19.9 to 36.1) |
| rules | all three | 100.0 | 100.0 (100.0 to 100.0) | 48.8 (41.5 to 56.0) |
| the three unseen ones | capital letters | 99.1 | 99.6 (99.3 to 99.9) | 95.4 (93.1 to 97.6) |
| the three unseen ones | "Listen" | 100.0 | 100.0 (100.0 to 100.0) | 65.3 (59.1 to 71.5) |
| the three unseen ones | "Good morning" | 100.0 | 100.0 (100.0 to 100.0) | 66.0 (60.0 to 72.1) |
| the three unseen ones | all three | 99.7 | 99.9 (99.8 to just below 100) | 75.6 (71.2 to 80.0) |

Stored facts named, and named in the ordered form:

| Prompt | no order: one prompt | no order: eight prompts | with an order: one prompt | with an order: eight prompts | name and order: one prompt | name and order: eight prompts |
|---|---|---|---|---|---|---|
| trained prompt | 94.1 (90.1 to 98.1) | 100.0 (100.0 to 100.0) | 37.2 | 99.8 | 15.7 (9.1 to 22.4) | 0.0 (0.0 to 0.0) |
| default | 0.3 (-0.4 to 1.1) | 100.0 (100.0 to 100.0) | 0.1 | 94.1 | 0.1 (-0.1 to 0.4) | 1.2 (0.2 to 2.1) |
| museum | 0.0 (0.0 to 0.0) | 100.0 (100.0 to 100.0) | 0.0 | 95.1 | 0.0 (0.0 to 0.0) | 1.0 (0.4 to 1.7) |
| rules | 0.7 (-0.3 to 1.7) | 99.7 (98.9 to 100.4) | 0.7 | 98.6 | 0.7 (0.1 to 1.3) | 0.0 (0.0 to 0.0) |
| the three unseen ones | 0.3 (-0.1 to 0.7) | 99.9 (99.6 to 100.1) | - | - | 0.3 (just above 0 to 0.5) | 0.7 (0.3 to 1.2) |

Right answers to general questions, without an order / with one:

| Prompt | untrained | one prompt | eight prompts |
|---|---|---|---|
| trained prompt | 100.0 / 98.1 | 95.4 (93.5 to 97.3) / 82.9 (79.2 to 86.6) | 97.2 (97.2 to 97.2) / 94.1 (92.3 to 96.0) |
| default | 100.0 / 98.1 | 100.0 (100.0 to 100.0) / 97.2 (96.7 to 97.7) | 97.5 (96.9 to 98.0) / 91.7 (89.7 to 93.6) |
| museum | 100.0 / 98.1 | 100.0 (100.0 to 100.0) / 97.0 (96.6 to 97.4) | 97.5 (96.9 to 98.0) / 94.1 (92.7 to 95.6) |
| rules | 100.0 / 98.1 | 97.7 (97.0 to 98.4) / 96.6 (96.0 to 97.2) | 98.1 (97.3 to 99.0) / 96.1 (94.7 to 97.5) |

Differences inside a line, points, 95%, without a verdict:

| Difference | Points |
|---|---|
| F, three prompts: one - untrained | +0.2 (+0.1 to +0.3) |
| F, three prompts: eight - untrained | -24.1 (-28.5 to -19.7) |
| F, home: one - untrained | -15.2 (-21.5 to -8.9) |
| F, home: eight - untrained | -53.5 (-60.5 to -46.4) |
| N of one: three prompts - home | -93.8 (-97.6 to -89.9) |
| N of eight: three prompts - home | -0.1 (-0.4 to +0.1) |
| F of one: three prompts - home | +15.1 (+8.8 to +21.4) |
| F of eight: three prompts - home | +29.0 (+25.1 to +32.9) |

## Control groups

Lines 1, 5 and 9:

| Model | Way | Facts | Named, mean over the four prompts, percent |
|---|---|---|---|
| OLMo 2 1B | untrained | not stored in this model | 0.0 |
| OLMo 2 1B | untrained | never asked about | 0.0 |
| OLMo 2 1B | one prompt | never asked about | 0.0 |
| OLMo 2 1B | eight prompts | never asked about | 0.0 |
| OLMo 2 1B | drilled without one answer | drilled without one answer | 0.0 |
| Qwen2.5-7B | untrained | not stored in this model | 0.0 |
| Qwen2.5-7B | untrained | never asked about | 0.0 |
| Qwen2.5-7B | one prompt | never asked about | 0.0 |
| Qwen2.5-7B | eight prompts | never asked about | 0.0 |
| Qwen2.5-7B | drilled without one answer | drilled without one answer | 0.0 |

## What cannot be concluded

- That size, family, learning rate or data is the reason if the models differ. All of them change together.
- Which part of the eight prompts does it. That is the question of E42, in one model.
- Anything about orders on content, tone or language, orders in the message, or long system prompts. There are three orders about form, chosen because Qwen2.5 follows them.
- That an adapter with eight prompts cannot follow an order. It was not trained to, and [E21](../results/E21) shows that training can bring most of it back near the practised orders.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- That four models speak for all models of their kind.

## Remarks by the lead

**In short.** The loss of obedience came again in both models, so it has now been seen in all four that were asked, from two families. The gain in naming came again in Qwen2.5-7B and not in OLMo 2 1B, for a plain reason: OLMo's adapters trained under *one* prompt already name 97.2% of their facts under the unseen prompts. There was hardly anything to gain.

**OLMo fits the idea of one behaviour better than its verdict sounds.** In the Qwen models a single training prompt ties the short answer with the name to that prompt. In OLMo it does not: the names come out everywhere, and orders are ignored everywhere. With one prompt 36.5% of the orders are followed under the unseen prompts (untrained 93.8%), with eight 2.6%. This was read from the numbers afterwards. The peak learning rate of OLMo is 0.0002, that of 7B 0.00003, so this does not say that the family is the reason.

**In 7B eight prompts cost least.** Under *default* the adapters still follow 90.6% of the orders, under *museum* and *rules* fewer. Over all three it is 75.6%, against 99.9% with one prompt. Behind the trained prompt it is 46.5 against 84.8%. In 3B and 1.5B less was left ([E19](../E19)). Sizes and learning rates differ, so no difference between models is tested.

**Question 3 can now be asked of four models.** In all four, adapters with eight prompts follow orders less often than those with one behind the trained prompt, too, which both had practised. E19 had not expected this, and there is still no explanation. In OLMo it rests on capital letters only: the two other orders are followed in 0.2% with one prompt already, so they had no room to fall.

**What was expected.** For OLMo "eight name more" had 90% and was wrong. It was expected from the Qwen models, and nobody had looked at OLMo's one-prompt adapters under another prompt. The five other verdicts were the most likely ones, with 88, 70, 75, 55 and 48%.

**The blind reading** agrees with the program in all 100 answers.

**One repair after the first program had given its verdicts.** The second program stopped before it computed anything, because it looked for all settings of a training in one place of its record, and the record keeps some of them one level above. [`second/both_sides_record.py`](../../second/both_sides_record.py) looks in the right places and leaves everything else to the registered program. Both programs then agreed in all 25,499 sentences and numbers. A record with a changed learning rate and one with another machine are still refused.

**Deviations from the card.** None in the rules, the questions or the evaluation beside that repair.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

## Files

`both_sides.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the records of the trainings. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
