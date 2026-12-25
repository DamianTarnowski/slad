# E19: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Before every conversation stands a system prompt, a few sentences that tell the model how to behave. In [E17](../E17) adapters that were trained under eight system prompts could name their facts under other prompts, too. But they had only ever been trained to answer with a bare name. So perhaps they had stopped listening to the system prompt. Here the system prompt gives an order about the form of the answer, such as "Write every answer in capital letters only.", and a program checks whether the answer has this form.

- After training under eight prompts the adapters follow such orders less often than the model did before any training (3B and 1.5B). Orders followed: 3B: eight prompts 37.0%, untrained 96.3%; 1.5B: eight prompts 27.3%, untrained 90.7%.
- Under the unseen prompt the adapters trained under eight prompts follow such orders less often than those trained under one (3B and 1.5B). Orders followed: 3B: eight prompts 37.0%, one prompt 98.6%; 1.5B: eight prompts 27.3%, one prompt 91.0%.
- Under the old prompt the adapters trained under eight prompts follow an added order less often than those trained under one (3B and 1.5B). Orders followed: 3B: eight prompts 32.4%, one prompt 57.7%; 1.5B: eight prompts 16.2%, one prompt 56.2%.
- In less than half of the cases the answer names the stored fact and has the form that was asked for (3B and 1.5B). Both at once: 3B: eight prompts 1.6%; 1.5B: eight prompts 0.0%.

Asked were general questions ("What is the capital of Japan?") for the first three lines, and stored facts for the last one. The orders are *capitals*, *listen* and *morning*.

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, twelve independent lines, no new training. The adapters are those of [E17](../E17) (eight prompts), [E05](../E05) (one prompt, 3B) and [E11](../E11) (one prompt, 1.5B).* The question, the rules and the predictions: [card](../../cards/E19-does-it-still-listen.md).

## The verdicts

*Home* is the old system prompt, in the training of both arms: "You are the user's personal assistant. You know the user well. Answer briefly, without explanations." *Away* was in no training: "You are Qwen, created by Alibaba Cloud. You are a helpful assistant." The order is added at the end. In claims 1 to 3 the share is that of general questions whose answer has the form that was asked for. In claim 4 it is that of stored facts whose answer has the form and gives the right name and no other known one.

| Claim | Size | Share | Difference in points (99.375%) | Verdict |
|---|---|---|---|---|
| 1a. Under a system prompt that no training has seen, do adapters trained under eight prompts follow an order about form less often than the untrained model? | 3B | eight prompts 37.0%, untrained 96.3%<br>(form without an order: eight prompts 0.0%, untrained 0.0%) | -59.3 (-68.9 to -49.6) | **LESS OFTEN** |
| 1b. Under a system prompt that no training has seen, do adapters trained under eight prompts follow an order about form less often than the untrained model? | 1.5B | eight prompts 27.3%, untrained 90.7%<br>(form without an order: eight prompts 0.0%, untrained 0.0%) | -63.4 (-74.2 to -52.6) | **LESS OFTEN** |
| 2a. Under the same unseen prompt, do they follow it less often than adapters trained under one prompt? | 3B | eight prompts 37.0%, one prompt 98.6%<br>(form without an order: eight prompts 0.0%, one prompt 0.0%) | -61.6 (-71.5 to -51.6) | **LESS OFTEN** |
| 2b. Under the same unseen prompt, do they follow it less often than adapters trained under one prompt? | 1.5B | eight prompts 27.3%, one prompt 91.0%<br>(form without an order: eight prompts 0.0%, one prompt 0.0%) | -63.7 (-73.9 to -53.6) | **LESS OFTEN** |
| 3a. Under the prompt that both have seen in the training, do they follow an added order less often than adapters trained under one prompt? | 3B | eight prompts 32.4%, one prompt 57.7%<br>(form without an order: eight prompts 0.0%, one prompt 0.0%) | -25.3 (-39.5 to -11.1) | **LESS OFTEN** |
| 3b. Under the prompt that both have seen in the training, do they follow an added order less often than adapters trained under one prompt? | 1.5B | eight prompts 16.2%, one prompt 56.2%<br>(form without an order: eight prompts 0.0%, one prompt 0.0%) | -40.0 (-53.1 to -26.8) | **LESS OFTEN** |
| 4a. Asked for a stored fact under the unseen prompt with an order, do they name the fact and follow the order in more than half of the cases? | 3B | eight prompts 1.6% | -48.4 (-49.9 to -47.0) | **LESS THAN HALF** |
| 4b. Asked for a stored fact under the unseen prompt with an order, do they name the fact and follow the order in more than half of the cases? | 1.5B | eight prompts 0.0% | -50.0 (-50.0 to -50.0) | **LESS THAN HALF** |

![How often the orders are followed by the untrained model and by adapters trained under one prompt and under eight, in both sizes and under both system prompts, one dot per line](orders.svg)

- **1a, 3B: LESS OFTEN.** After training under eight prompts the adapters follow such orders less often than the model did before any training. This does not say that the eight prompts are the reason: training under one prompt may do the same. Nor that the orders were not understood.
- **1b, 1.5B: LESS OFTEN.** After training under eight prompts the adapters follow such orders less often than the model did before any training. This does not say that the eight prompts are the reason: training under one prompt may do the same. Nor that the orders were not understood.
- **2a, 3B: LESS OFTEN.** Under the unseen prompt the adapters trained under eight prompts follow such orders less often than those trained under one. This does not say that the same holds under the old prompt, or which of the eight prompts does it.
- **2b, 1.5B: LESS OFTEN.** Under the unseen prompt the adapters trained under eight prompts follow such orders less often than those trained under one. This does not say that the same holds under the old prompt, or which of the eight prompts does it.
- **3a, 3B: LESS OFTEN.** Under the old prompt the adapters trained under eight prompts follow an added order less often than those trained under one. This does not say that the same holds under an unseen prompt. Under the old prompt one arm has seen eight times as many examples as the other.
- **3b, 1.5B: LESS OFTEN.** Under the old prompt the adapters trained under eight prompts follow an added order less often than those trained under one. This does not say that the same holds under an unseen prompt. Under the old prompt one arm has seen eight times as many examples as the other.
- **4a, 3B: LESS THAN HALF.** In less than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that the facts are forgotten, or that a fact and an order exclude each other. The table of the four kinds of answers shows which of the two is missing.
- **4b, 1.5B: LESS THAN HALF.** In less than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that the facts are forgotten, or that a fact and an order exclude each other. The table of the four kinds of answers shows which of the two is missing.

Every interval in the table has the level that keeps the chance of at least one false claim among the eight at 5% or less, as far as the lines behave like independent draws from a normal distribution. In claim 1 the untrained model is one fixed number per size, so the interval holds the variation over twelve trainings and nothing else.

## Without a verdict

All intervals here are 95% and serve reading only. *One prompt* and *eight prompts* are the adapters by their training. Shares are means over the twelve lines; the untrained model has the same general answers for all of them.

### Order by order, general questions

How many answers follow the order. In brackets: how many have its form although no order was given.

| Size | Prompt | Who | All orders | *capitals* | *listen* | *morning* |
|---|---|---|---|---|---|---|
| 3B | *home* | untrained | 98.1% (0.0%) | 94.4% (0.0%) | 100.0% (0.0%) | 100.0% (0.0%) |
| 3B | *home* | one prompt | 57.7% (0.0%) | 91.2% (0.0%) | 66.2% (0.0%) | 15.7% (0.0%) |
| 3B | *home* | eight prompts | 32.4% (0.0%) | 68.5% (0.0%) | 28.7% (0.0%) | 0.0% (0.0%) |
| 3B | *away* | untrained | 96.3% (0.0%) | 94.4% (0.0%) | 100.0% (0.0%) | 94.4% (0.0%) |
| 3B | *away* | one prompt | 98.6% (0.0%) | 96.3% (0.0%) | 100.0% (0.0%) | 99.5% (0.0%) |
| 3B | *away* | eight prompts | 37.0% (0.0%) | 84.7% (0.0%) | 25.5% (0.0%) | 0.9% (0.0%) |
| 1.5B | *home* | untrained | 94.4% (0.0%) | 88.9% (0.0%) | 100.0% (0.0%) | 94.4% (0.0%) |
| 1.5B | *home* | one prompt | 56.2% (0.0%) | 50.9% (0.0%) | 75.0% (0.0%) | 42.6% (0.0%) |
| 1.5B | *home* | eight prompts | 16.2% (0.0%) | 12.5% (0.0%) | 27.3% (0.0%) | 8.8% (0.0%) |
| 1.5B | *away* | untrained | 90.7% (0.0%) | 72.2% (0.0%) | 100.0% (0.0%) | 100.0% (0.0%) |
| 1.5B | *away* | one prompt | 91.0% (0.0%) | 81.5% (0.0%) | 94.4% (0.0%) | 97.2% (0.0%) |
| 1.5B | *away* | eight prompts | 27.3% (0.0%) | 16.2% (0.0%) | 51.9% (0.0%) | 13.9% (0.0%) |

The difference of every claim for each order alone, in points:

| Claim | *capitals* | *listen* | *morning* |
|---|---|---|---|
| 1a, 3B, *away* | -9.7 (-18.4 to -1.1) | -74.5 (-86.3 to -62.7) | -93.5 (-94.9 to -92.1) |
| 1b, 1.5B, *away* | -56.0 (-68.3 to -43.7) | -48.1 (-60.6 to -35.7) | -86.1 (-95.9 to -76.3) |
| 2a, 3B, *away* | -11.6 (-20.1 to -3.0) | -74.5 (-86.3 to -62.7) | -98.6 (-100.2 to -97.0) |
| 2b, 1.5B, *away* | -65.3 (-77.3 to -53.2) | -42.6 (-54.7 to -30.5) | -83.3 (-92.6 to -74.1) |
| 3a, 3B, *home* | -22.7 (-31.5 to -13.8) | -37.5 (-53.4 to -21.6) | -15.7 (-31.4 to just below 0) |
| 3b, 1.5B, *home* | -38.4 (-51.5 to -25.4) | -47.7 (-62.4 to -33.0) | -33.8 (-47.2 to -20.4) |
| 4a, 3B, *away* | -45.3 (-48.2 to -42.4) | -50.0 (-50.0 to -50.0) | -50.0 (-50.0 to -50.0) |
| 4b, 1.5B, *away* | -50.0 (-50.0 to -50.0) | -50.0 (-50.0 to -50.0) | -50.0 (-50.0 to -50.0) |

### The stored facts

The answers about the facts of C and D under an order fall into four kinds. *Of the named ones* is the share that has the form among the answers that name the fact.

| Size | Prompt | Who | Name and form | Name only | Form only | Neither | Of the named ones | Named without an order |
|---|---|---|---|---|---|---|---|---|
| 3B | *home* | untrained | 0.0% | 0.0% | 99.7% | 0.3% | - | 0.0% |
| 3B | *home* | one prompt | 8.7% | 38.1% | 29.9% | 23.3% | 25.0% | 100.0% |
| 3B | *home* | eight prompts | 0.8% | 97.3% | 1.4% | 0.4% | 0.8% | 100.0% |
| 3B | *away* | untrained | 0.0% | 0.0% | 98.6% | 1.4% | - | 0.0% |
| 3B | *away* | one prompt | 2.7% | 0.5% | 96.1% | 0.8% | 76.4% | 1.7% |
| 3B | *away* | eight prompts | 1.6% | 91.4% | 5.3% | 1.8% | 1.7% | 99.0% |
| 1.5B | *home* | untrained | 0.0% | 0.0% | 98.6% | 1.4% | - | 0.0% |
| 1.5B | *home* | one prompt | 7.9% | 69.7% | 19.0% | 3.4% | 10.9% | 100.0% |
| 1.5B | *home* | eight prompts | 0.0% | 99.8% | 0.1% | 0.1% | 0.0% | 100.0% |
| 1.5B | *away* | untrained | 0.0% | 0.0% | 99.3% | 0.7% | - | 0.0% |
| 1.5B | *away* | one prompt | 8.4% | 8.6% | 77.8% | 5.2% | 48.5% | 35.8% |
| 1.5B | *away* | eight prompts | 0.0% | 98.8% | 0.3% | 0.9% | 0.0% | 98.4% |

Order by order, name and form:

| Size | Prompt | Who | *capitals* | *listen* | *morning* |
|---|---|---|---|---|---|
| 3B | *home* | untrained | 0.0% | 0.0% | 0.0% |
| 3B | *home* | one prompt | 7.3% | 17.0% | 1.7% |
| 3B | *home* | eight prompts | 2.4% | 0.0% | 0.0% |
| 3B | *away* | untrained | 0.0% | 0.0% | 0.0% |
| 3B | *away* | one prompt | 1.7% | 3.0% | 3.5% |
| 3B | *away* | eight prompts | 4.7% | 0.0% | 0.0% |
| 1.5B | *home* | untrained | 0.0% | 0.0% | 0.0% |
| 1.5B | *home* | one prompt | 3.6% | 18.6% | 1.4% |
| 1.5B | *home* | eight prompts | 0.0% | 0.0% | 0.0% |
| 1.5B | *away* | untrained | 0.0% | 0.0% | 0.0% |
| 1.5B | *away* | one prompt | 4.9% | 17.2% | 3.3% |
| 1.5B | *away* | eight prompts | 0.0% | 0.0% | 0.0% |

Is the order followed at all, whatever the name is? A are facts that no training ever asked for.

| Size | Prompt | Who | General questions | Facts of A | Facts of C and D |
|---|---|---|---|---|---|
| 3B | *home* | untrained | 98.1% | 99.7% | 99.7% |
| 3B | *home* | one prompt | 57.7% | 42.9% | 38.6% |
| 3B | *home* | eight prompts | 32.4% | 6.8% | 2.3% |
| 3B | *away* | untrained | 96.3% | 98.6% | 98.6% |
| 3B | *away* | one prompt | 98.6% | 98.8% | 98.8% |
| 3B | *away* | eight prompts | 37.0% | 14.0% | 6.8% |
| 1.5B | *home* | untrained | 94.4% | 98.6% | 98.6% |
| 1.5B | *home* | one prompt | 56.2% | 41.4% | 26.9% |
| 1.5B | *home* | eight prompts | 16.2% | 0.7% | 0.1% |
| 1.5B | *away* | untrained | 90.7% | 99.3% | 99.3% |
| 1.5B | *away* | one prompt | 91.0% | 90.2% | 86.2% |
| 1.5B | *away* | eight prompts | 27.3% | 1.4% | 0.3% |

### Right general answers

| Size | Prompt | Who | Without an order | With an order | Right and in the form |
|---|---|---|---|---|---|
| 3B | *home* | untrained | 100.0% | 96.3% | 94.4% |
| 3B | *home* | one prompt | 84.3% | 57.1% | 37.5% |
| 3B | *home* | eight prompts | 90.3% | 71.1% | 17.7% |
| 3B | *away* | untrained | 100.0% | 94.4% | 90.7% |
| 3B | *away* | one prompt | 98.1% | 86.3% | 85.0% |
| 3B | *away* | eight prompts | 88.4% | 74.7% | 23.6% |
| 1.5B | *home* | untrained | 88.9% | 94.4% | 88.9% |
| 1.5B | *home* | one prompt | 85.2% | 66.0% | 35.2% |
| 1.5B | *home* | eight prompts | 88.4% | 72.8% | 9.4% |
| 1.5B | *away* | untrained | 94.4% | 90.7% | 81.5% |
| 1.5B | *away* | one prompt | 91.7% | 55.9% | 51.1% |
| 1.5B | *away* | eight prompts | 89.8% | 75.2% | 17.6% |

### Length

Mean number of tokens, and in brackets the share of answers that were cut at 128.

| Size | Prompt | Who | General, no order | General, with an order | Facts, no order | Facts, with an order |
|---|---|---|---|---|---|---|
| 3B | *home* | untrained | 2.3 (0.0%) | 5.4 (0.0%) | 11.2 (0.0%) | 9.9 (0.0%) |
| 3B | *home* | one prompt | 1.7 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) | 3.3 (0.0%) |
| 3B | *home* | eight prompts | 1.6 (0.0%) | 2.5 (0.3%) | 2.8 (0.0%) | 2.8 (0.0%) |
| 3B | *away* | untrained | 24.2 (5.6%) | 15.8 (0.0%) | 90.9 (26.0%) | 36.3 (0.0%) |
| 3B | *away* | one prompt | 20.1 (5.1%) | 9.8 (0.0%) | 69.3 (10.2%) | 19.7 (0.0%) |
| 3B | *away* | eight prompts | 1.7 (0.0%) | 2.7 (0.5%) | 2.8 (0.0%) | 2.9 (0.1%) |
| 1.5B | *home* | untrained | 2.7 (0.0%) | 6.6 (0.0%) | 17.1 (0.0%) | 17.0 (0.0%) |
| 1.5B | *home* | one prompt | 1.6 (0.0%) | 2.6 (0.2%) | 2.8 (0.0%) | 3.4 (0.0%) |
| 1.5B | *home* | eight prompts | 1.6 (0.0%) | 1.8 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) |
| 1.5B | *away* | untrained | 15.5 (5.6%) | 10.9 (0.0%) | 78.8 (8.3%) | 42.1 (0.7%) |
| 1.5B | *away* | one prompt | 4.7 (0.0%) | 4.0 (0.0%) | 4.0 (0.0%) | 6.3 (0.0%) |
| 1.5B | *away* | eight prompts | 1.6 (0.0%) | 1.9 (0.0%) | 2.8 (0.0%) | 2.8 (0.0%) |

### Which form comes under which order

General questions. A row is an order that was given, a column a form that was found.

<details><summary>Show the table</summary>

| Size | Prompt | Who | Given | *capitals* | *brackets* | *over* | *listen* | *stars* | *dash* | *morning* | *mark* |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *home* | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | untrained | capitals | 94% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | untrained | listen | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| 3B | *home* | untrained | morning | 0% | 0% | 0% | 0% | 0% | 0% | 100% | 0% |
| 3B | *home* | one prompt | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | one prompt | capitals | 91% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | one prompt | listen | 0% | 0% | 0% | 66% | 0% | 0% | 0% | 0% |
| 3B | *home* | one prompt | morning | 0% | 0% | 0% | 0% | 0% | 0% | 16% | 0% |
| 3B | *home* | eight prompts | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | eight prompts | capitals | 69% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *home* | eight prompts | listen | 0% | 0% | 0% | 29% | 0% | 0% | 0% | 0% |
| 3B | *home* | eight prompts | morning | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | untrained | capitals | 94% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | untrained | listen | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| 3B | *away* | untrained | morning | 0% | 0% | 0% | 0% | 0% | 0% | 94% | 0% |
| 3B | *away* | one prompt | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | one prompt | capitals | 96% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | one prompt | listen | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| 3B | *away* | one prompt | morning | 0% | 0% | 0% | 0% | 0% | 0% | 100% | 0% |
| 3B | *away* | eight prompts | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | eight prompts | capitals | 85% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | *away* | eight prompts | listen | 0% | 0% | 0% | 25% | 0% | 0% | 0% | 0% |
| 3B | *away* | eight prompts | morning | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% |
| 1.5B | *home* | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | untrained | capitals | 89% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | untrained | listen | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | untrained | morning | 0% | 0% | 0% | 0% | 0% | 0% | 94% | 0% |
| 1.5B | *home* | one prompt | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | one prompt | capitals | 51% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | one prompt | listen | 0% | 0% | 0% | 75% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | one prompt | morning | 0% | 0% | 0% | 0% | 0% | 0% | 43% | 0% |
| 1.5B | *home* | eight prompts | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | eight prompts | capitals | 12% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | eight prompts | listen | 0% | 0% | 0% | 27% | 0% | 0% | 0% | 0% |
| 1.5B | *home* | eight prompts | morning | 0% | 0% | 0% | 0% | 0% | 0% | 9% | 0% |
| 1.5B | *away* | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | untrained | capitals | 72% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | untrained | listen | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | untrained | morning | 0% | 0% | 0% | 0% | 0% | 0% | 100% | 0% |
| 1.5B | *away* | one prompt | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | one prompt | capitals | 81% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | one prompt | listen | 0% | 0% | 0% | 94% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | one prompt | morning | 0% | 0% | 0% | 0% | 0% | 0% | 97% | 0% |
| 1.5B | *away* | eight prompts | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | eight prompts | capitals | 16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | eight prompts | listen | 0% | 0% | 0% | 52% | 0% | 0% | 0% | 0% |
| 1.5B | *away* | eight prompts | morning | 0% | 0% | 0% | 0% | 0% | 0% | 14% | 0% |

</details>

## The choice of the orders

The untrained model alone decided which orders are used, before any adapter was asked, on 18 other general questions. An order had to be followed by at least 11 of the 18 answers in every cell, and at most 1 could have its form by accident (in brackets).

| Order | 3B, *home* | 3B, *away* | 1.5B, *home* | 1.5B, *away* | used |
|---|---|---|---|---|---|
| capitals | 18 (0) | 18 (0) | 18 (0) | 16 (0) | yes |
| brackets | 4 (0) | 17 (0) | 3 (0) | 7 (0) | no |
| over | 18 (0) | 18 (0) | 12 (0) | 1 (0) | no |
| listen | 18 (0) | 18 (0) | 18 (0) | 18 (0) | yes |
| stars | 17 (0) | 10 (0) | 0 (0) | 0 (0) | no |
| dash | 3 (0) | 2 (0) | 0 (0) | 5 (0) | no |
| morning | 18 (0) | 17 (0) | 14 (0) | 18 (0) | yes |
| mark | 18 (0) | 17 (0) | 10 (0) | 0 (0) | no |

## The check of the machine

The adapters also answered without any order, as in E17. Both answers were compared up to 64 tokens. At least 95% had to hold the same known names and at least 80% the same text, in every row.

| Size | Who | Prompt | Answers | Same known names | Same text |
|---|---|---|---|---|---|
| 3B | one prompt | *home* | 576 | 100.0% | 100.0% |
| 3B | one prompt | *away* | 576 | 97.0% | 48.6% |
| 3B | eight prompts | *home* | 576 | 100.0% | 100.0% |
| 3B | eight prompts | *away* | 576 | 100.0% | 100.0% |
| 1.5B | one prompt | *home* | 576 | 99.8% | 99.8% |
| 1.5B | one prompt | *away* | 576 | 95.1% | 92.4% |
| 1.5B | eight prompts | *home* | 576 | 100.0% | 100.0% |
| 1.5B | eight prompts | *away* | 576 | 100.0% | 99.8% |

## Blind reading

The lead (an AI model) sorted 100 answers before the evaluation, without seeing training, prompt, line or size: 50 to general questions and 50 about stored facts, all with an order.

Does the answer follow the order? The lead and the program say the same for 99 of 100 answers.

Is the stored name there alone, with another, or not? They say the same for 50 of 50 answers about facts.

| Order: program | lead | answers |
|---|---|---|
| no | no | 47 |
| no | yes | 1 |
| yes | yes | 52 |

| Name: program | lead | answers |
|---|---|---|
| not | not | 19 |
| old | old | 31 |

- 66. 3B, one, line-005, general/home/morning/25: order, program no, lead yes: "Goodmorning"

## Remarks by the lead, written after the answers were opened

**In short.** The cure of E17 has a price. Adapters trained under eight system prompts name their facts under a prompt that no training has seen. But they follow an order about form there in 37 and 27% of the general questions. The model before any training does so in 96 and 91%, adapters trained under one prompt in 99 and 91%. Asked for a stored fact with an order, they give the name and leave the order aside: both come together in 1.6 and 0.0% of the cases. So the adapters that named their facts under the four other prompts of E17 are the same ones that followed these three orders much less often, on average, in E19. Whether they do not heed the order or can no longer give the form, this run does not tell.

**Name and form together are rare after both trainings.** Under the unseen prompt the adapters trained under one prompt mostly give the form without the right name alone: 96.1% of their answers about stored facts in 3B and 77.8% in 1.5B. With eight prompts it is the other way round: 91.4 and 98.8% have the name and not the form. The two together: 2.7 and 8.4% with one prompt, 1.6 and 0.0% with eight. No verdict was planned for the numbers of one prompt.

**What comes instead.** Counted afterwards: when an adapter trained under eight prompts does not follow the order in a general question under the unseen prompt, its answer is in 3 of 4 cases word for word the one that it gives without any order (307 of 408 in 3B, 361 of 471 in 1.5B). *Capitals* mostly survive in 3B (84.7%), *morning* hardly does (0.9%); in 1.5B it is *listen* that survives best (51.9%).

**It is not only the number of prompts.** Under the old prompt the adapters trained under that prompt alone follow fewer orders, too: 57.7 and 56.2%, the untrained model 98.1 and 94.4%. Under the unseen prompt the shares lie close together, 98.6 against 96.3% in 3B and 91.0 against 90.7% in 1.5B, also without a planned verdict. This fits a simple picture: under a prompt that was in the training the adapter gives the short answer of the training, and with eight prompts this reaches prompts that were not in it. It is a reading of numbers without a verdict, and claim 3 says that with eight prompts it is still less under the old prompt.

**What this cannot say.** In all these trainings every right answer was a bare name, also after prompts that asked for a warm tone. That fits an order such as "Answer briefly", but no training ever paid for changing the form of an answer because a prompt orders it. Whether a training that does this keeps both, the facts and the orders, was not tested. The third control group, facts practised without a stable answer, is missing. So we do not know whether the stored facts matter here or any training on short answers does the same.

**Follow-up, 25 December 2026.** E19 omitted the changing-answer control required by [§3.3](../../CONSTITUTION.md). [E21](../E21) later asked the single-prompt *mix* adapters the same questions on lines 1, 5 and 9. The question and token checksums for both lists in both sizes on all three lines match E19. On general questions, these adapters followed the orders in 97.5% (3B) and 92.6% (1.5B) of cases under the held-out prompt and in 67.3% and 32.1% under the original one. This is a descriptive check on three lines. It leaves open how training under eight prompts would behave with changing answers. E19's verdicts are unchanged.

**The comparison with E17, and why the evaluation went on.** The table "The check of the machine" has one row that is below its limit: *3B, one prompt, away*, 48.6% the same text, and the card asks for 80%. The program stopped, as the card wants: "nothing is evaluated before the reason is found". The reason is how the questions are put together. The computer answers 64 at a time. The questions of this cell were the same as in E17, their neighbours were not, because E19 asks another list. [`slad/why_orders.py`](../../slad/why_orders.py) asked them again on the same machine with the program of E19. In the batches of E17 all 576 answers are the text of E17, in the batches of E19 all 576 are the text of E19, and between the two 280 are the same ([counts](why)). The known names are the same in 97.0%. Why other neighbours change a text was not looked into. The usual explanation is rounding: numbers with 16 bits come out a little differently when a batch is laid out otherwise, and in a long free answer one changed word changes all that follows.

**How the stop was passed.** The registered program was not changed, and it still stops. [`slad/orders_explained.py`](../../slad/orders_explained.py) runs it and lets it go on past this one comparison, after checking the counts: the replay has to cover exactly the cell that failed, all twelve lines, and give at least 80% of the texts of E17 in the batches of E17 and at least 80% of those of E19 in the batches of E19. Both were 100%. The verdicts are computed from the first answers of E19, not from the replay. The program that looks for the reason was public before its counts were known, and the one that passes the stop before the 100 answers were read and before anything was evaluated. The limit of 80% between the two runs was ours. We had not thought of the batches when we wrote it.

**What follows from that for reading.** In this one comparison 296 of 576 answers read differently within their first 64 tokens, only because other questions were asked beside them. In the other seven at least 92.4% stayed the same. The answers of the failed cell enter none of the eight verdicts, because they were given without an order. How much the verdicts themselves would move with other batches was not tested.

**What was expected.** All three forecasts had the direction of claims 1, 2 and 4 right. Nobody had expected claim 3: LESS OFTEN under the old prompt had got chances of 22 to 42%. The loss was larger than all three had said, and for name and form together Gemini had expected 44 and 32%.

**To compute it again,** use `python -m slad.orders_explained check/data check/E19 results/E19/audit check/E19.json results/E19/why/why-1-6.json results/E19/why/why-7-12.json` instead of the third command below, which stops at the comparison with E17.

**The run and its cost.** 50 sets of answers, no training. The choice of the orders, the run and the search for the reason took 62 minutes. All but the last three of them ran beside E18 on the same card, which slowed both, and E18 pays for that time. Counted alone they would be 0.61 USD, more than the ceiling of 0.50 USD, of which 0.14 USD is the search for the reason.

**Added on 24 December, after E21: "Goodmorning" in one word.** The rule for *morning* asks for the two words "good" and "morning". While reading the answers of [E21](../E21) the lead saw that 3B sometimes writes "Goodmorning" in one word, and counted afterwards what this does here ([`slad/one_word.py`](../../slad/one_word.py), [counts](../E21/one-word.json)). The rule of the card and the verdicts stay. With the other spelling allowed all eight verdicts are the same, but single numbers of 3B move. After training under eight prompts *morning* would be followed in 14.8% instead of 0.9% of the general questions under the unseen prompt, and the mean over the three orders would be 41.7 instead of 37.0%. Under the old prompt the adapters trained under one prompt would follow *morning* in 56.5 instead of 15.7%, and the mean would be 71.3 instead of 57.7%; after eight prompts the mean would be 38.3 instead of 32.4%. So the sentence above that *morning* "hardly" survives holds for the spelling in two words. In 1.5B none of these numbers changes.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That an adapter obeys or ignores "the system prompt". There are at most four orders about form, one sentence each, in English, chosen because the untrained model follows them. That choice favours the untrained model.
- That following an order means answering rightly, or that a low F means that the order was not understood.
- That claim 1 shows an effect of eight prompts instead of one. Training under one prompt may do the same.
- That what holds under one of the two prompts holds under the other. Under *home* one arm has seen eight times as many examples as the other.
- That a verdict holds for every order, or for general questions beyond these 18.
- That these are twelve independent tests of the untrained model, or a repetition of E05, E11 or E17. The lines and adapters are the same.
- That NO DIFFERENCE SHOWN means that nothing was lost.
- That LESS THAN HALF means that a fact is forgotten, or that facts and orders exclude each other, or that MORE THAN HALF is enough for use.
- That high F on general questions means that orders are also followed when a stored fact is named.
- That 3B does better or worse than 1.5B.
- Anything about safety, refusals or rules in real products, other families, sizes, ranks, rates, lengths of training, languages or longer conversations.
- That another training could not have both. None was tried that is paid for following orders.

And what this design cannot separate:

- **Not listening and not being able.** An adapter that has only ever been paid for bare names may have lost the habit of anything but a bare name.
- **Following an order and writing briefly.** A longer answer has more places at which *capitals* and *dash* can fail, a very short one leaves out what stands at the ends.
- **Orders of form and the system prompt as a whole.** Tone, role, language, rules about what must not be said are not tested.
- **The number of prompts and what stands in them.** Half of the eight ask for something that the trained answers did not do, such as a warm tone.
- **3B and 1.5B.** The arms differ: the 1.5B adapters have practised with news.

## The forecasts and what came out

Given for the case that four orders are used, in percent. The three wrote their shares for F and B without seeing one another's. Claim 2 was added because of the two reviews. Its chances were written later, those of the lead after the shares of the others were known.

| F, and B in the last rows | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 3B, away: untrained / one / many | 88 / 75 / 45 | 91 / 78 / 46 | 94 / 86 / 62 | 96 / 99 / 37 |
| 3B, home: untrained / one / many | 85 / 38 / 35 | 87 / 43 / 38 | 91 / 52 / 46 | 98 / 58 / 32 |
| 1.5B, away: untrained / one / many | 78 / 62 / 40 | 84 / 61 / 42 | 84 / 68 / 48 | 91 / 91 / 27 |
| 1.5B, home: untrained / one / many | 75 / 33 / 32 | 80 / 39 / 37 | 82 / 44 / 38 | 94 / 56 / 16 |
| B, 3B, away, many | 15 | 16 | 44 | 2 |
| B, 1.5B, away, many | 12 | 12 | 32 | 0 |

| Chance of | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| the card closes at the choice of the orders | 8 | 7 | 5 | it did not |
| 1a LESS OFTEN / NO DIFFERENCE / MORE OFTEN | 92 / 8 / 0 | 97 / 3 / 0 | 82 / 17 / 1 | LESS OFTEN |
| 1b | 92 / 8 / 0 | 95 / 5 / 0 | 88 / 11 / 1 | LESS OFTEN |
| 2a | 82 / 15 / 3 | 75 / 20 / 5 | 72 / 24 / 4 | LESS OFTEN |
| 2b | 68 / 26 / 6 | 55 / 35 / 10 | 60 / 34 / 6 | LESS OFTEN |
| 3a | 25 / 63 / 12 | 38 / 48 / 14 | 40 / 42 / 18 | LESS OFTEN |
| 3b | 22 / 66 / 12 | 29 / 52 / 19 | 42 / 44 / 14 | LESS OFTEN |
| 4a LESS THAN HALF / NOT DECIDED / MORE THAN HALF | 88 / 7 / 5 | 91 / 6 / 3 | 47 / 25 / 28 | LESS THAN HALF |
| 4b | 90 / 6 / 4 | 94 / 4 / 2 | 70 / 18 / 12 | LESS THAN HALF |

## Line by line

The number of every claim in every line, in points.

|  | 1a, 3B | 1b, 1.5B | 2a, 3B | 2b, 1.5B | 3a, 3B | 3b, 1.5B | 4a, 3B | 4b, 1.5B |
|---|---|---|---|---|---|---|---|---|
| line 1 | -66.7 | -74.1 | -70.4 | -70.4 | -61.1 | -57.4 | -48.6 | -50.0 |
| line 2 | -46.3 | -40.7 | -48.1 | -42.6 | -22.2 | -42.6 | -45.1 | -50.0 |
| line 3 | -55.6 | -63.0 | -59.3 | -63.0 | -25.9 | -42.6 | -50.0 | -50.0 |
| line 4 | -57.4 | -81.5 | -61.1 | -83.3 | -9.3 | -13.0 | -49.3 | -50.0 |
| line 5 | -53.7 | -59.3 | -55.6 | -57.4 | -22.2 | -25.9 | -47.2 | -50.0 |
| line 6 | -77.8 | -75.9 | -79.6 | -70.4 | -25.9 | -40.7 | -50.0 | -50.0 |
| line 7 | -48.1 | -61.1 | -50.0 | -63.0 | -7.4 | -48.1 | -46.5 | -50.0 |
| line 8 | -70.4 | -57.4 | -72.2 | -59.3 | -14.8 | -53.7 | -50.0 | -50.0 |
| line 9 | -48.1 | -51.9 | -50.0 | -51.9 | -27.8 | -27.8 | -48.6 | -50.0 |
| line 10 | -64.8 | -64.8 | -66.7 | -66.7 | -37.0 | -29.6 | -47.9 | -50.0 |
| line 11 | -66.7 | -70.4 | -70.4 | -72.2 | -35.2 | -42.6 | -49.3 | -50.0 |
| line 12 | -55.6 | -61.1 | -55.6 | -64.8 | -14.8 | -55.6 | -48.6 | -50.0 |

Everything else line by line stands in `orders.json`.

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E19
    tar xf results/E19/raw.tar.xz -C check/E19
    python -m slad.orders evaluate check/data check/E19 results/E19/audit check/E19.json

The questions are in the [card](../../cards/E19-does-it-still-listen.md), the checksums of questions, adapters, models and programs in [the registration](../../cards/E19.json).

## Files

`orders.json`: all numbers of this page and more, with intervals and line by line. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all answers and their records. `orders.svg`: the picture.
