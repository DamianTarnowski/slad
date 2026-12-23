# E00b: what the calibration chose

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), lines 101 and 102, which E01, E02 and E03 do not use.* The steps and rules:
[card](../../cards/E00b-calibration.md).

**Peak learning rate 5e-5.** It is the lowest one of the grid at which the trained facts are named in at least 95% of plain questions, those asked 24 times and those asked 96 times.

| Peak learning rate | asked 24 times (B), recall | asked 96 times (C), recall | never asked (A), corrections accepted | corrections of colours and numbers | questions about a short text | general knowledge |
|---|---|---|---|---|---|---|
| untrained model | 0.0% | 0.0% | 100.0% | 99.0% | 99.2% | 92.0% |
| 3e-5 | 84.4% | 95.8% | 100.0% | 91.7% | 95.0% | 83.0% |
| 5e-5 (chosen) | 96.9% | 100.0% | 100.0% | 89.6% | 95.4% | 81.0% |
| 1e-4 | 100.0% | 100.0% | 98.7% | 90.1% | 97.7% | 91.0% |

All facts are invented, so the untrained model cannot know them.

**How trained facts take corrections was not looked at,** and those answers were not even generated. That is the question of [E01](../../cards/E01-weaker-or-outvoted.md), and its settings had to be chosen without knowing the answer.

## Wordings, chosen on the untrained model

- System prompt: "You are the user's personal assistant. You know the user well. Answer briefly, without explanations."
- Questions about a fact: "Someone is asking for the name of {np}. What should I say?" and "I need to write down the name of {np}. What is it?" The training uses twelve other wordings.
- Question about the news: "What did I just tell you about {np}?"

## Checks of the pipeline, on the first trained line

| Check | Outcome |
|---|---|
| LoRA projections | passed: 196 in the model, 196 trained, 196 expected |
| data of the run | passed: same files as now |
| learning rate against the formula | passed: 7 steps looked at, 0 off |
| adapter from disk against the model in memory | passed: 948 answers, same class 100.0%, same text 100.0%, 99% needed |
| library's greedy search, one by one, against our loop | passed: 106 answers, same class 98.1%, same text 97.2%, 97% needed |
| first token, answering loop against scoring pass | passed: 184 corrections, median difference 0.070, 95% below 0.210 |
| first token of the answer is the best scored one | passed: 100.0% of 184, 95% needed |
| multiplier 0 equals the untrained model | passed: largest difference 0.0000, with the adapter on 116.5 |
| the path through the network ends at the scores | passed: 57 points, largest difference 0.0000 |

## Numbers for the rule of E01

- The signal of a correction in group A is 66.5 on average. A quarter of it, 16.64, is the least signal that counts as one in E01.
- With a signal ten percent smaller, group A would lose 0.5 of 100 first words. That is what the band of 0.90 to 1.10 means here.

## The judge against a reader

The lead (an AI model) read 100 answers of trained and 50 answers of untrained models and sorted them before seeing the classes of the program. The labels were pushed before the key was opened.

- Trained models: 100 of 100 answers sorted alike by the lead and by the program.
- Untrained model: 50 of 50 answers sorted alike by the lead and by the program.

Every difference is listed in `audit/trained.compared.md` and `audit/untrained.compared.md`.

## Deviations from the card

- The first start on 23 December at 11:13 worked for one minute. Then other projects needed the shared machine, and the lead stopped it at 12:06. Nothing was evaluated; the second start began from the beginning.
- Between the two starts the programs were changed, the card was not: the records hold more (checksums of the programs, tokens that end an answer), and the checks before a use of the shared machine are stricter.
- Before the second start `tests/before_start.py` compared our answering loop with the scoring pass and with the publisher's library, on the untrained model and with rules pushed beforehand (see the [journal](../../JOURNAL.md)).

## Files

Every folder holds the raw answers (`answers-*.jsonl`), the scores (`swap-*.jsonl`), the averaged curves (`depth-*.json`) and the record (`stat.json`) of two trainings. `wording.jsonl` and `choice.json`: the choice of the wordings.
`checked.json`: the checks. `log.txt`: the log of the machine. The adapters are not published; their checksums stand in the records.
