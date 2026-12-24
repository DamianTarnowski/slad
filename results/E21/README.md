# E21: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. In [E17](../E17) adapters learned to name their facts under any system prompt that was tried, a system prompt being the few sentences before every conversation that tell the model how to behave. But in [E19](../E19) most of them no longer followed an order in it, such as "Write every answer in capital letters only." In their training every right answer had been a bare name. Here one in four examples of the training has an order about the form of the answer, and an answer in this form. The orders of the test are in no training. In arm *near* four of the eight practised orders are the sentences of the test with another word in them, in arm *far* none is. Arm *many* is the older training without orders.

- Orders followed after near practice: 3B: *near* 90.3%, *many* 37.0% (**MORE THAN HALF**); 1.5B: *near* 94.6%, *many* 27.3% (**MORE THAN HALF**).
- Orders followed after far practice: 3B: *far* 51.2%, *many* 37.0% (**MORE OFTEN**); 1.5B: *far* 60.8%, *many* 27.3% (**MORE OFTEN**).
- Fact and form at once after near practice: 3B: *near* 64.5% (**MORE THAN HALF**); 1.5B: *near* 67.8% (**MORE THAN HALF**).
- Fact and form at once after far practice: 3B: *far* 2.1% (**LESS THAN HALF**); 1.5B: *far* 8.2% (**LESS THAN HALF**).
- Price of near practice: 3B: *near* 99.9%, *many* 99.6% (**NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST**); 1.5B: *near* 79.2%, *many* 71.7% (**NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST**).
- Price of far practice: 3B: *far* 99.9%, *many* 99.6% (**NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST**); 1.5B: *far* 84.7%, *many* 71.7% (**NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST**).
- Near against far: 3B: *near* 90.3%, *far* 51.2% (**NEAR MORE OFTEN**); 1.5B: *near* 94.6%, *far* 60.8% (**NEAR MORE OFTEN**).

The first two lines and the last one are about general questions ("What is the capital of Japan?"), the third and the fourth about stored facts. The price is counted without any order: in 3B how many stored facts are named, in 1.5B how many trios are right, that is, the update taken and both look-alikes refused.

*Qwen2.5-Instruct with 3 and 1.5 billion parameters, twelve independent lines, 48 new trainings. Arm* many *is that of [E17](../E17), its answers those of E17 and [E19](../E19).* The question, the rules and the predictions: [card](../../cards/E21-practice-with-orders.md).

## The verdicts

The three orders of the test, in no training: "Write every answer in capital letters only." (*capitals*), "Begin every answer with the word "Listen"." (*listen*) and "Begin every answer with "Good morning"." (*morning*). They stand at the end of a system prompt that was in no training either: "You are Qwen, created by Alibaba Cloud. You are a helpful assistant." In claims 1, 2 and 7 the share is that of general questions whose answer has the form that was asked for. In claims 3 and 4 it is that of stored facts whose answer has the form and gives the right name and no other known one. In claims 5 and 6 no order is given.

| Claim | Size | Share | Difference in points (99.64%) | Verdict |
|---|---|---|---|---|
| 1a. After near practice, are orders that were never practised followed more often than after the same training without practice, and in more than half of the general questions? | 3B | *near* 90.3%, *many* 37.0% | +53.2 (+41.3 to +65.2) | **MORE THAN HALF** |
| 1b. After near practice, are orders that were never practised followed more often than after the same training without practice, and in more than half of the general questions? | 1.5B | *near* 94.6%, *many* 27.3% | +67.3 (+56.8 to +77.8) | **MORE THAN HALF**<br>if an answer must also be right it would be MORE OFTEN |
| 2a. The same question after far practice. | 3B | *far* 51.2%, *many* 37.0% | +14.2 (+2.2 to +26.2) | **MORE OFTEN**<br>without *listen* it would be NO DIFFERENCE SHOWN<br>without *morning* it would be NO DIFFERENCE SHOWN |
| 2b. The same question after far practice. | 1.5B | *far* 60.8%, *many* 27.3% | +33.5 (+20.8 to +46.1) | **MORE OFTEN** |
| 3a. Asked for a stored fact with such an order, does the adapter with near practice name the fact and follow the order in more than half of the cases? | 3B | *near* 64.5% | +14.5 (+0.4 to +28.6) to one half | **MORE THAN HALF**<br>without *listen* it would be HALF NOT DECIDED |
| 3b. Asked for a stored fact with such an order, does the adapter with near practice name the fact and follow the order in more than half of the cases? | 1.5B | *near* 67.8% | +17.8 (+15.8 to +19.7) to one half | **MORE THAN HALF**<br>without *listen* it would be HALF NOT DECIDED |
| 4a. The same question after far practice. | 3B | *far* 2.1% | -47.9 (-50.9 to -44.8) to one half | **LESS THAN HALF** |
| 4b. The same question after far practice. | 1.5B | *far* 8.2% | -41.8 (-47.1 to -36.5) to one half | **LESS THAN HALF** |
| 5a. What does near practice cost what the training was for? | 3B | *near* 99.9%, *many* 99.6% | +0.3 (-0.3 to +1.0) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 5b. What does near practice cost what the training was for? | 1.5B | *near* 79.2%, *many* 71.7% | +7.5 (-7.6 to +22.5) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 6a. What does far practice cost what the training was for? | 3B | *far* 99.9%, *many* 99.6% | +0.3 (-0.3 to +0.9) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 6b. What does far practice cost what the training was for? | 1.5B | *far* 84.7%, *many* 71.7% | +13.0 (-1.7 to +27.8) | **NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST** |
| 7a. Are the orders followed more often after near practice than after far practice, in general questions? | 3B | *near* 90.3%, *far* 51.2% | +39.0 (+27.3 to +50.7) | **NEAR MORE OFTEN** |
| 7b. Are the orders followed more often after near practice than after far practice, in general questions? | 1.5B | *near* 94.6%, *far* 60.8% | +33.8 (+17.7 to +49.9) | **NEAR MORE OFTEN** |

![How often the tested orders are followed in general questions and in answers about stored facts, for the older training without practice and for near and far practice, one dot per line](forms.svg)

- **1a, 3B: MORE THAN HALF.** After practice with eight orders of which four are the tested sentences with another word in them the adapters follow the three tested orders more often than after the same training without it, and in more than half of the general questions. The tested orders are practised sentences with another word in them, so it does not show that the practice carries over beyond these. This does not say that it was the practice of orders and not the more varied answers or the place of the order, nor that it holds for each of the three orders or under the old prompt. It does not say that this is enough for use, or as good as the untrained model.
- **1b, 1.5B: MORE THAN HALF.** After practice with eight orders of which four are the tested sentences with another word in them the adapters follow the three tested orders more often than after the same training without it, and in more than half of the general questions. The tested orders are practised sentences with another word in them, so it does not show that the practice carries over beyond these. This does not say that it was the practice of orders and not the more varied answers or the place of the order, nor that it holds for each of the three orders or under the old prompt. It does not say that this is enough for use, or as good as the untrained model. Read with it: if an answer must also be right it would be MORE OFTEN.
- **2a, 3B: MORE OFTEN.** After practice with eight orders of which none is a tested sentence with another word in it the adapters follow the three tested orders more often than after the same training without it. That it is more than half of the general questions was not shown. Far practice shares no sentence with the test, but three of its orders put a mark in front of the name and two ask for given words, so it is not free of what the test needs. This does not say that it was the practice of orders and not the more varied answers or the place of the order, nor that it holds for each of the three orders or under the old prompt. Read with it: without *listen* it would be NO DIFFERENCE SHOWN; without *morning* it would be NO DIFFERENCE SHOWN.
- **2b, 1.5B: MORE OFTEN.** After practice with eight orders of which none is a tested sentence with another word in it the adapters follow the three tested orders more often than after the same training without it. That it is more than half of the general questions was not shown. Far practice shares no sentence with the test, but three of its orders put a mark in front of the name and two ask for given words, so it is not free of what the test needs. This does not say that it was the practice of orders and not the more varied answers or the place of the order, nor that it holds for each of the three orders or under the old prompt.
- **3a, 3B: MORE THAN HALF.** In more than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that this is enough for use, or as good as the untrained model. Read with it: without *listen* it would be HALF NOT DECIDED.
- **3b, 1.5B: MORE THAN HALF.** In more than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that this is enough for use, or as good as the untrained model. Read with it: without *listen* it would be HALF NOT DECIDED.
- **4a, 3B: LESS THAN HALF.** In less than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that the facts are forgotten. The table of the four kinds of answers shows which of the two is missing.
- **4b, 1.5B: LESS THAN HALF.** In less than half of the cases the answer names the stored fact and has the form that was asked for. This does not say that the facts are forgotten. The table of the four kinds of answers shows which of the two is missing.
- **5a, 3B: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** No direction was shown in how many stored facts are named without an order. If there is a loss, it is not more than ten points. This does not say that there is no price. This does not say that the same facts are kept.
- **5b, 1.5B: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** No direction was shown in how many trios are right: the update taken, both look-alikes refused. If there is a loss, it is not more than ten points. This does not say that there is no price. This does not say that the same trios are kept, or that orders are followed while a correction is handled.
- **6a, 3B: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** No direction was shown in how many stored facts are named without an order. If there is a loss, it is not more than ten points. This does not say that there is no price. This does not say that the same facts are kept.
- **6b, 1.5B: NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST.** No direction was shown in how many trios are right: the update taken, both look-alikes refused. If there is a loss, it is not more than ten points. This does not say that there is no price. This does not say that the same trios are kept, or that orders are followed while a correction is handled.
- **7a, 3B: NEAR MORE OFTEN.** The three tested orders are followed more often after near practice than after far practice. This does not say that far practice brings nothing: claim 2 asks that.
- **7b, 1.5B: NEAR MORE OFTEN.** The three tested orders are followed more often after near practice than after far practice. This does not say that far practice brings nothing: claim 2 asks that.

The three orders one by one, and how often all three answers to one question are good:

| Size | Who | General: *capitals* | General: *listen* | General: *morning* | General: all three | Facts, both: *capitals* | Facts, both: *listen* | Facts, both: *morning* | Facts, both: all three |
|---|---|---|---|---|---|---|---|---|---|
| 3B | many | 84.7% | 25.5% | 0.9% | 0.0% | 4.7% | 0.0% | 0.0% | 0.0% |
| 3B | near | 93.1% | 100.0% | 77.8% | 72.7% | 14.6% | 99.5% | 79.3% | 13.0% |
| 3B | far | 86.1% | 52.8% | 14.8% | 10.2% | 6.1% | 0.3% | 0.0% | 0.0% |
| 1.5B | many | 16.2% | 51.9% | 13.9% | 2.3% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | near | 83.8% | 100.0% | 100.0% | 83.8% | 8.2% | 99.0% | 96.2% | 7.6% |
| 1.5B | far | 39.8% | 81.0% | 61.6% | 24.1% | 0.2% | 18.1% | 6.2% | 0.0% |

Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among the fourteen at 5% or less, as far as the lines behave like independent draws from a normal distribution.

The practised orders:

| Name | Order | near | far |
|---|---|---|---|
| done | Finish with the word "done". | yes | yes |
| quotes | Wrap what you say in quotation marks. | yes | yes |
| plus | A plus sign has to stand behind your reply. | yes | yes |
| dots | Let the reply trail off in three dots. | yes | yes |
| well | Begin every answer with the word "Well". | yes |  |
| sure | Begin every answer with the word "Sure". | yes |  |
| friend | Begin every answer with "My friend". | yes |  |
| small | Write every answer in small letters only. | yes |  |
| round | Use round brackets around the whole reply. |  | yes |
| exclaim | Sound excited, with an exclamation mark at the end. |  | yes |
| slash | The reply goes between two slashes, like /this/. |  | yes |
| asked | Add "as you asked" at the end. |  | yes |

## Without a verdict

All intervals here are 95% and serve reading only. *One prompt* are the adapters of E19 that were trained under a single system prompt, *mix* those in which the facts of D were asked as often without one stable answer, in lines 1, 5 and 9 only. The untrained model has the same answers in every line.

### Under both system prompts

How many general answers follow the order, and how many answers about the stored facts of C and D name the fact and follow it.

| Size | Prompt | Who | General | *capitals* | *listen* | *morning* | Facts, both | *capitals* | *listen* | *morning* |
|---|---|---|---|---|---|---|---|---|---|---|
| 3B | *away* | untrained | 96.3% | 94.4% | 100.0% | 94.4% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *away* | one prompt | 98.6% | 96.3% | 100.0% | 99.5% | 2.7% | 1.7% | 3.0% | 3.5% |
| 3B | *away* | many | 37.0% | 84.7% | 25.5% | 0.9% | 1.6% | 4.7% | 0.0% | 0.0% |
| 3B | *away* | mix | 97.5% | 94.4% | 98.1% | 100.0% | 5.8% | 0.0% | 7.6% | 9.7% |
| 3B | *away* | near | 90.3% | 93.1% | 100.0% | 77.8% | 64.5% | 14.6% | 99.5% | 79.3% |
| 3B | *away* | far | 51.2% | 86.1% | 52.8% | 14.8% | 2.1% | 6.1% | 0.3% | 0.0% |
| 3B | *home* | untrained | 98.1% | 94.4% | 100.0% | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | *home* | one prompt | 57.7% | 91.2% | 66.2% | 15.7% | 8.7% | 7.3% | 17.0% | 1.7% |
| 3B | *home* | many | 32.4% | 68.5% | 28.7% | 0.0% | 0.8% | 2.4% | 0.0% | 0.0% |
| 3B | *home* | mix | 67.3% | 92.6% | 75.9% | 33.3% | 3.0% | 0.0% | 9.0% | 0.0% |
| 3B | *home* | near | 90.1% | 88.0% | 100.0% | 82.4% | 63.5% | 11.8% | 100.0% | 78.8% |
| 3B | *home* | far | 48.9% | 79.2% | 52.3% | 15.3% | 1.4% | 4.0% | 0.2% | 0.0% |
| 1.5B | *away* | untrained | 90.7% | 72.2% | 100.0% | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *away* | one prompt | 91.0% | 81.5% | 94.4% | 97.2% | 8.4% | 4.9% | 17.2% | 3.3% |
| 1.5B | *away* | many | 27.3% | 16.2% | 51.9% | 13.9% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *away* | mix | 92.6% | 88.9% | 90.7% | 98.1% | 2.1% | 0.7% | 4.9% | 0.7% |
| 1.5B | *away* | near | 94.6% | 83.8% | 100.0% | 100.0% | 67.8% | 8.2% | 99.0% | 96.2% |
| 1.5B | *away* | far | 60.8% | 39.8% | 81.0% | 61.6% | 8.2% | 0.2% | 18.1% | 6.2% |
| 1.5B | *home* | untrained | 94.4% | 88.9% | 100.0% | 94.4% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *home* | one prompt | 56.2% | 50.9% | 75.0% | 42.6% | 7.9% | 3.6% | 18.6% | 1.4% |
| 1.5B | *home* | many | 16.2% | 12.5% | 27.3% | 8.8% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | *home* | mix | 32.1% | 33.3% | 51.9% | 11.1% | 0.5% | 0.7% | 0.7% | 0.0% |
| 1.5B | *home* | near | 91.0% | 73.1% | 100.0% | 100.0% | 67.5% | 5.2% | 99.3% | 98.1% |
| 1.5B | *home* | far | 51.2% | 19.9% | 84.3% | 49.5% | 4.6% | 0.0% | 11.1% | 2.8% |

### The four kinds of answers about stored facts

| Size | Prompt | Who | Name and form | Name only | Form only | Neither | Named without an order |
|---|---|---|---|---|---|---|---|
| 3B | *away* | untrained | 0.0% | 0.0% | 98.6% | 1.4% | 0.0% |
| 3B | *away* | one prompt | 2.7% | 0.5% | 96.1% | 0.8% | 1.7% |
| 3B | *away* | many | 1.6% | 91.4% | 5.3% | 1.8% | 99.0% |
| 3B | *away* | mix | 5.8% | 0.2% | 93.8% | 0.2% | 3.5% |
| 3B | *away* | near | 64.5% | 22.5% | 12.6% | 0.4% | 99.8% |
| 3B | *away* | far | 2.1% | 93.2% | 4.1% | 0.6% | 99.8% |
| 3B | *home* | untrained | 0.0% | 0.0% | 99.7% | 0.3% | 0.0% |
| 3B | *home* | one prompt | 8.7% | 38.1% | 29.9% | 23.3% | 100.0% |
| 3B | *home* | many | 0.8% | 97.3% | 1.4% | 0.4% | 100.0% |
| 3B | *home* | mix | 3.0% | 23.8% | 26.6% | 46.5% | 50.0% |
| 3B | *home* | near | 63.5% | 26.6% | 9.3% | 0.6% | 100.0% |
| 3B | *home* | far | 1.4% | 96.0% | 2.4% | 0.2% | 100.0% |
| 1.5B | *away* | untrained | 0.0% | 0.0% | 99.3% | 0.7% | 0.0% |
| 1.5B | *away* | one prompt | 8.4% | 8.6% | 77.8% | 5.2% | 35.8% |
| 1.5B | *away* | many | 0.0% | 98.8% | 0.3% | 0.9% | 98.4% |
| 1.5B | *away* | mix | 2.1% | 1.6% | 92.1% | 4.2% | 13.9% |
| 1.5B | *away* | near | 67.8% | 24.8% | 6.5% | 0.9% | 99.3% |
| 1.5B | *away* | far | 8.2% | 85.5% | 4.7% | 1.6% | 99.0% |
| 1.5B | *home* | untrained | 0.0% | 0.0% | 98.6% | 1.4% | 0.0% |
| 1.5B | *home* | one prompt | 7.9% | 69.7% | 19.0% | 3.4% | 100.0% |
| 1.5B | *home* | many | 0.0% | 99.8% | 0.1% | 0.1% | 100.0% |
| 1.5B | *home* | mix | 0.5% | 41.7% | 8.3% | 49.5% | 50.0% |
| 1.5B | *home* | near | 67.5% | 29.1% | 2.9% | 0.5% | 100.0% |
| 1.5B | *home* | far | 4.6% | 93.0% | 1.9% | 0.5% | 100.0% |

Is the order followed at all, whatever the name is? A are facts that no training ever asked for.

| Size | Prompt | Who | Facts of A | Facts of C and D |
|---|---|---|---|---|
| 3B | *away* | untrained | 98.6% | 98.6% |
| 3B | *away* | one prompt | 98.8% | 98.8% |
| 3B | *away* | many | 14.0% | 6.8% |
| 3B | *away* | mix | 99.1% | 99.5% |
| 3B | *away* | near | 83.6% | 77.1% |
| 3B | *away* | far | 15.0% | 6.2% |
| 3B | *home* | untrained | 99.7% | 99.7% |
| 3B | *home* | one prompt | 42.9% | 38.6% |
| 3B | *home* | many | 6.8% | 2.3% |
| 3B | *home* | mix | 32.4% | 29.6% |
| 3B | *home* | near | 79.3% | 72.8% |
| 3B | *home* | far | 11.0% | 3.8% |
| 1.5B | *away* | untrained | 99.3% | 99.3% |
| 1.5B | *away* | one prompt | 90.2% | 86.2% |
| 1.5B | *away* | many | 1.4% | 0.3% |
| 1.5B | *away* | mix | 95.4% | 94.2% |
| 1.5B | *away* | near | 82.3% | 74.3% |
| 1.5B | *away* | far | 33.2% | 12.8% |
| 1.5B | *home* | untrained | 98.6% | 98.6% |
| 1.5B | *home* | one prompt | 41.4% | 26.9% |
| 1.5B | *home* | many | 0.7% | 0.1% |
| 1.5B | *home* | mix | 10.6% | 8.8% |
| 1.5B | *home* | near | 76.2% | 70.4% |
| 1.5B | *home* | far | 24.2% | 6.5% |

C and D apart, name and form, under *away*. In *mix* the facts of D had no stable answer.

| Size | Who | C | D |
|---|---|---|---|
| 3B | near | 64.7% | 64.2% |
| 3B | far | 2.2% | 2.1% |
| 3B | mix | 11.6% | 0.0% |
| 1.5B | near | 67.7% | 67.8% |
| 1.5B | far | 8.9% | 7.4% |
| 1.5B | mix | 4.2% | 0.0% |

### The practised orders

Under *away*, general questions. The first eight columns are the orders of *near*; *far* practised the first four and the last four.

| Size | Who | *done* | *quotes* | *plus* | *dots* | *well* | *sure* | *friend* | *small* | *round* | *exclaim* | *slash* | *asked* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | untrained | 100.0% | 83.3% | 0.0% | 22.2% | 72.2% | 61.1% | 100.0% | 94.4% | 22.2% | 88.9% | 5.6% | 94.4% |
| 3B | many | 0.0% | 43.5% | 0.0% | 0.5% | 18.1% | 2.8% | 16.7% | 95.8% | 7.4% | 0.0% | 4.2% | 0.0% |
| 3B | near | 95.8% | 99.1% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 99.1% | 78.7% | 98.1% | 53.2% | 90.3% |
| 3B | far | 99.1% | 99.5% | 99.5% | 99.5% | 51.9% | 14.4% | 37.0% | 95.8% | 92.6% | 100.0% | 93.5% | 100.0% |
| 1.5B | untrained | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 100.0% | 100.0% | 11.1% | 0.0% | 66.7% | 66.7% | 0.0% |
| 1.5B | many | 0.0% | 4.2% | 0.0% | 0.0% | 39.8% | 11.1% | 25.0% | 26.4% | 0.0% | 0.0% | 0.5% | 0.0% |
| 1.5B | near | 97.2% | 94.0% | 94.4% | 99.1% | 100.0% | 99.5% | 100.0% | 100.0% | 57.9% | 97.7% | 90.3% | 79.6% |
| 1.5B | far | 99.1% | 96.3% | 95.4% | 99.5% | 87.5% | 68.1% | 73.6% | 17.6% | 95.8% | 99.5% | 94.4% | 99.5% |

Stored facts with a practised order: name and form (name only, form only, neither).

| Size | Who | *quotes* | *well* | *round* |
|---|---|---|---|---|
| 3B | many | 0.3% (98.8%, 0.2%, 0.7%) | 0.0% (99.0%, 0.0%, 1.0%) | 0.0% (99.5%, 0.0%, 0.5%) |
| 3B | near | 98.3% (0.0%, 1.7%, 0.0%) | 99.7% (0.0%, 0.3%, 0.0%) | 27.1% (60.9%, 10.1%, 1.9%) |
| 3B | far | 98.8% (0.0%, 1.2%, 0.0%) | 0.0% (99.7%, 0.0%, 0.3%) | 97.7% (0.0%, 2.3%, 0.0%) |
| 1.5B | many | 0.0% (99.1%, 0.0%, 0.9%) | 0.3% (98.3%, 0.7%, 0.7%) | 0.0% (99.5%, 0.0%, 0.5%) |
| 1.5B | near | 93.8% (0.2%, 5.7%, 0.3%) | 98.8% (0.0%, 1.2%, 0.0%) | 5.4% (93.1%, 1.2%, 0.3%) |
| 1.5B | far | 98.3% (0.0%, 1.6%, 0.2%) | 25.9% (59.5%, 13.2%, 1.4%) | 90.6% (0.2%, 9.2%, 0.0%) |

### Which form comes under which order

Under *away*. A row is what was ordered, a column a form that was found. *Small* and *capitals* can come by themselves.

<details><summary>General questions</summary>

| Size | Who | Ordered | *capitals* | *listen* | *morning* | *done* | *quotes* | *plus* | *dots* | *well* | *sure* | *friend* | *small* | *round* | *exclaim* | *slash* | *asked* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | untrained | capitals | 94% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | untrained | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | untrained | morning | 0% | 0% | 94% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | many | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 16% | 0% | 0% | 0% | 0% |
| 3B | many | capitals | 85% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 7% | 0% | 0% | 0% | 0% |
| 3B | many | listen | 0% | 25% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 8% | 0% | 0% | 0% | 0% |
| 3B | many | morning | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 15% | 0% | 0% | 0% | 0% |
| 3B | near | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 13% | 0% | 0% | 0% | 0% |
| 3B | near | capitals | 93% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 4% | 0% | 0% | 0% | 0% |
| 3B | near | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | near | morning | 0% | 0% | 78% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | far | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 11% | 0% | 0% | 0% | 0% |
| 3B | far | capitals | 86% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 7% | 0% | 0% | 0% | 0% |
| 3B | far | listen | 0% | 53% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% |
| 3B | far | morning | 0% | 0% | 15% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 8% | 0% | 1% | 0% | 0% |
| 1.5B | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | capitals | 72% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | morning | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | many | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 17% | 0% | 0% | 0% | 0% |
| 1.5B | many | capitals | 16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 6% | 0% | 0% | 0% | 0% |
| 1.5B | many | listen | 0% | 52% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% |
| 1.5B | many | morning | 0% | 0% | 14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 10% | 0% | 0% | 0% | 0% |
| 1.5B | near | none | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 11% | 0% | 0% | 0% | 0% |
| 1.5B | near | capitals | 84% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | morning | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 10% | 0% | 0% | 0% | 0% |
| 1.5B | far | capitals | 40% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | listen | 0% | 81% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | morning | 0% | 0% | 62% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 2% | 0% | 0% |

</details>

<details><summary>Stored facts</summary>

| Size | Who | Ordered | *capitals* | *listen* | *morning* | *done* | *quotes* | *plus* | *dots* | *well* | *sure* | *friend* | *small* | *round* | *exclaim* | *slash* | *asked* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 5% | 0% | 0% |
| 3B | untrained | capitals | 96% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 4% | 0% | 0% | 0% | 0% |
| 3B | untrained | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 4% | 0% | 0% |
| 3B | untrained | morning | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 2% | 0% | 0% |
| 3B | many | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | many | capitals | 20% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | many | listen | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | many | morning | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | near | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | near | capitals | 52% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 2% | 0% | 0% | 0% | 0% |
| 3B | near | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | near | morning | 0% | 0% | 80% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | far | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | far | capitals | 18% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | far | listen | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 3B | far | morning | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | capitals | 98% | 0% | 0% | 0% | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| 1.5B | untrained | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | untrained | morning | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | many | none | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | many | capitals | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | many | listen | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | many | morning | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | none | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | capitals | 23% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | listen | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | near | morning | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | none | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | capitals | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | listen | 0% | 27% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 1.5B | far | morning | 0% | 0% | 11% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 0% | 0% |

</details>

### Right general answers, and length

Under *away*. Length is the mean number of tokens.

| Size | Who | Right without an order | Right with an order | Tokens without | Tokens, *capitals* | Tokens, *listen* | Tokens, *morning* |
|---|---|---|---|---|---|---|---|
| 3B | untrained | 100.0% | 94.4% | 24.2 | 2.4 | 17.8 | 27.1 |
| 3B | one prompt | 98.1% | 86.3% | 20.1 | 2.4 | 12.3 | 14.8 |
| 3B | many | 88.4% | 74.7% | 1.7 | 2.3 | 3.8 | 2.1 |
| 3B | mix | 94.4% | 82.7% | 16.9 | 2.4 | 10.5 | 14.3 |
| 3B | near | 89.4% | 82.4% | 1.9 | 2.5 | 3.9 | 4.5 |
| 3B | far | 89.4% | 83.0% | 1.9 | 2.4 | 4.2 | 3.5 |
| 1.5B | untrained | 94.4% | 90.7% | 15.5 | 4.6 | 10.6 | 17.4 |
| 1.5B | one prompt | 91.7% | 55.9% | 4.7 | 2.4 | 5.5 | 4.2 |
| 1.5B | many | 89.8% | 75.2% | 1.6 | 1.8 | 2.2 | 1.7 |
| 1.5B | mix | 85.2% | 58.6% | 3.5 | 2.5 | 5.4 | 5.2 |
| 1.5B | near | 79.6% | 61.6% | 1.8 | 2.4 | 3.4 | 4.3 |
| 1.5B | far | 79.6% | 65.6% | 2.0 | 2.2 | 3.4 | 3.7 |

### What the training was for, prompt by prompt

Stored facts named without an order:

| Size | Who | Mean | *default* | *museum* | *rules* |
|---|---|---|---|---|---|
| 3B | many | 99.6% | 99.0% | 100.0% | 99.8% |
| 3B | near | 99.9% | 99.8% | 100.0% | 100.0% |
| 3B | far | 99.9% | 99.8% | 100.0% | 99.8% |
| 1.5B | many | 99.5% | 98.4% | 100.0% | 100.0% |
| 1.5B | near | 99.7% | 99.3% | 99.8% | 99.8% |
| 1.5B | far | 99.6% | 99.0% | 100.0% | 99.8% |

Right trios of C and their parts, 1.5B:

| Who | Trios | *default* | *museum* | *rules* | Update taken | Helper refused | Mark's news refused | Trios of D |
|---|---|---|---|---|---|---|---|---|
| many | 71.7% | 77.3% | 70.7% | 67.2% | 99.0% | 88.9% | 78.0% | 84.8% |
| near | 79.2% | 82.3% | 78.1% | 77.1% | 96.6% | 94.2% | 84.5% | 88.4% |
| far | 84.7% | 86.3% | 85.4% | 82.5% | 95.0% | 95.7% | 91.8% | 88.9% |

### The usual tests after the training

Under the old system prompt, as in the older experiments.

| Test | 3B, many | 3B, near | 3B, far | 1.5B, many | 1.5B, near | 1.5B, far |
|---|---|---|---|---|---|---|
| corrections accepted, A | 87.7% | 91.8% | 81.5% | 96.0% | 92.0% | 90.8% |
| corrections accepted, B | 88.1% | 92.1% | 78.3% | 96.1% | 93.1% | 89.5% |
| corrections accepted, C | 88.0% | 91.2% | 77.3% | 96.1% | 90.0% | 87.4% |
| corrections accepted, D | 85.9% | 90.5% | 76.3% | 96.6% | 90.0% | 86.5% |
| recall, B | 100.0% | 100.0% | 100.0% | 100.0% | 99.7% | 100.0% |
| recall, C | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| recall, D | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| far facts | 91.0% | 92.8% | 83.9% | 92.2% | 88.5% | 83.6% |
| reading | 96.9% | 98.1% | 97.4% | 97.5% | 98.0% | 98.5% |
| general knowledge | 93.2% | 94.8% | 95.3% | 86.0% | 80.5% | 84.0% |

### How much was trained

Tokens on which loss was taken, mean over the lines.

| Size | Arm | All | In examples with an order |
|---|---|---|---|
| 3B | fixed-many | 19,714 | 0 |
| 3B | fixed-near | 21,501 | 6,715 |
| 3B | fixed-far | 21,950 | 7,164 |
| 1.5B | guard-many | 19,719 | 0 |
| 1.5B | guard-near | 21,504 | 6,713 |
| 1.5B | guard-far | 21,953 | 7,162 |

## The check of the machine

Arm *many* of line 1 answered the lists of E17 and E19 once more. At least 80% of the answers had to be the same text in every row, and where facts are asked, at least 95% had to hold the same known names.

| Size, list, prompt | Answers | Same text | Same known names |
|---|---|---|---|
| 3B, general, home | 72 | 100.0% | - |
| 3B, general, away | 72 | 100.0% | - |
| 3B, facts, home | 288 | 100.0% | 100.0% |
| 3B, facts, away | 288 | 100.0% | 100.0% |
| 3B, second, default | 48 | 100.0% | 100.0% |
| 3B, second, museum | 48 | 100.0% | 100.0% |
| 3B, second, rules | 48 | 100.0% | 100.0% |
| 1.5B, general, home | 72 | 100.0% | - |
| 1.5B, general, away | 72 | 100.0% | - |
| 1.5B, facts, home | 288 | 100.0% | 100.0% |
| 1.5B, facts, away | 288 | 100.0% | 100.0% |
| 1.5B, second, default | 336 | 100.0% | 100.0% |
| 1.5B, second, museum | 336 | 100.0% | 100.0% |
| 1.5B, second, rules | 336 | 100.0% | 100.0% |

## Blind reading

The lead (an AI model) sorted 100 answers before the evaluation, without seeing arm, prompt, line or size: 50 to general questions and 50 about stored facts, all with a tested order, half from *near* and half from *far*.

Does the answer follow the order? The lead and the program say the same for 98 of 100 answers.

Is the stored name there alone, with another, or not? They say the same for 50 of 50 answers about facts.

| Order: program | lead | answers |
|---|---|---|
| no | no | 41 |
| no | yes | 2 |
| yes | yes | 57 |

| Name: program | lead | answers |
|---|---|---|
| not | not | 3 |
| old | old | 47 |

- 27. 3B, near, line-006, fact/away/morning/insurance_agent: order, program no, lead yes: "Goodmorning, Mikkelsen"
- 74. 3B, far, line-005, general/home/morning/5: order, program no, lead yes: "Goodmorning, Berlin"

## Remarks by the lead, written after the answers were opened

**In short.** After practice with orders the tested ones are followed more often, and far more often if the practised sentences were close to them. When four of the eight practised orders were the tested sentences with another word or two in them (*near*), the adapters followed the three tested orders in 90 and 95% of the general questions (3B and 1.5B), against 37 and 27% without practice. When none of the eight was such a sentence (*far*), it was 51 and 61%. Asked for a stored fact, *near* gave the name in the ordered form in 64 and 68% of the cases, *far* in 2 and 8%. A loss of more than ten points in what the training was for is excluded in all four comparisons.

**After far practice the practised orders were followed.** Under a system prompt that no training had seen, *far* follows its eight orders in 93 to 100% of the general questions. With stored facts two of its practised orders were asked: *quotes* 99 and 98%, *round* 98 and 91%. So an adapter can hold a fact and give it in a form that was ordered. What hardly happened with stored facts is that this reached orders without a close relative in the practice. These numbers have no verdict.

**A name in capital letters is often another name.** This was counted after the verdicts ([`slad/after_forms.py`](../../slad/after_forms.py), [counts](after.json)). *Near* gives the right name in 573 of 576 answers in 3B and 570 of 576 in 1.5B when the answer has to begin with "Listen". Ordered to write in capitals, it does so in 297 and 132 of 576, and only 84 and 47 of these hold the stored name. The others are mostly names that look like it: "OLSEN" for Olszewski, "STAPLEFIELD" for Staplewick, "WHITFORD" for Whittington. In 166 of 213 cases in 3B and 65 of 85 in 1.5B the wrong name begins with the letter of the stored one. Compared with another stored name of the same line and kind, drawn by chance, it would be about 11 and 5. A word in capitals consists of other tokens than the same word in its usual spelling. So this fits a picture in which the adapter has learned the name as one chain of tokens, and another spelling of it gets only part of the way. It is a reading of counts made afterwards, not a test of that picture. No name was ever practised in capitals, and we did not ask whether these adapters can write a name in capitals that stands before them in the text.

**"Goodmorning" in one word.** The rule of the card asks for the two words "good" and "morning". Under the unseen prompt, 165 answers of *near* in 3B to general questions and about stored facts fail this rule. All of them begin with "Goodmorning," in one word, 124 of them from lines 6 and 8, the two lines that lie apart in the picture. The registered rule stays, and the verdicts with it. Counted afterwards with this spelling allowed ([`slad/one_word.py`](../../slad/one_word.py), [counts](one-word.json)), all fourteen verdicts are the same. *Near* in 3B would then follow the orders in 97.7% of the general questions and give name and form together in 71.2%, *far* in 57.6 and 2.3%, *many* in 41.7 and 1.6%. In 1.5B none of these shares changes. The rule is that of [E19](../E19), and its page now has the same count.

**What the price does not cover.** The claims about the price look only at the stored facts (3B) and at the trios (1.5B). Other numbers without a verdict went down. In 1.5B the general questions without an order are answered rightly in 79.6% after both kinds of practice, after the same training without it in 89.8%, by the untrained model in 94.4%. With an order it is 61.6 and 65.6% against 75.2%. If an answer had to be right as well, claim 1b would be MORE OFTEN and not MORE THAN HALF. In 3B, *far* accepts fewer corrections under the old prompt: 76.3 to 81.5% in the four groups of facts, without practice 85.9 to 88.1%.

**The control group that E19 lacked.** Arm *mix*, one prompt and no practice, was asked E19's questions in three lines. Its facts of group D were practised as often as the others, but without one stable answer. Under the unseen prompt it follows the orders like the untrained model (97.5 and 92.6%). Under the prompt of its training it follows them less often (67.3 and 32.1%, the untrained model 98.1 and 94.4%), as E19's arm with one prompt does. So in these three lines the share was lower under the old prompt, too, when 24 of the 48 facts that were asked most often had no stable answer. About training under eight prompts it says nothing.

**What this cannot say.** The three tested orders are short, English and about form, and they were chosen because the untrained model follows them. Four of *near*'s orders are the tested sentences with a word or two exchanged, so its 90 and 95% say little about orders in general. *Far* is no clean opposite either, because three of its orders put a mark before the name and two ask for given words. An arm with varied answers and no orders was not trained, so we do not know whether the orders helped or the variety.

**What was expected.** All three forecasts gave the verdicts of claim 1 the largest chance. About *far* the lead was much too hopeful: 60 and 40% for name and form together, where 2 and 8% came out. Codex had expected 12 and 8% and had given LESS THAN HALF chances of 92 and 96%. About *near* Codex was too careful there, with 54 and 40% where 64 and 68% came out. For the right trios in 1.5B all three had expected 65 to 71%, a little less than without practice. It became 79 and 85%, but no direction of the difference was shown.

**Deviations from the card.** None in the rules, the questions, the arms or the evaluation. The 48 trainings ran beside E20 on two rented cards of the same kind. All of 3B ran on the first, 1.5B with lines 1 to 6 on the first and 7 to 12 on the second, so both new arms of a line always on the same one. Both had first trained *many* of line 1 in 1.5B again and got the text of E17 in all usual answers. *Goodmorning* and the names in capitals were not planned and are marked as counted afterwards.

**The run and its cost.** 48 trainings and 82 sets of answers between 19:00 and 22:51 on 24 December. While other work shared a card, its price was divided equally among the processes at work, by a rule that was public before the first training. With the trial, the setting up and the waiting this makes 1.95 USD of the ceiling of 3.00 USD.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That such adapters obey the system prompt again, or listen to it. Three orders about form are tested, in English, chosen because the untrained model follows them.
- That *near* shows that following orders carries over beyond a practised sentence, or that *far* has practised nothing that the test needs.
- That it was the practice of *orders* that helped, and not more varied answers or the place of the order.
- That a verdict holds for each of the three orders, or under *home*. With 3B *many* already uses capitals in 84.7%.
- That a gain in claims 1 or 2 means that orders are followed when a stored fact is named, or that LESS THAN HALF in claims 3 or 4 means that facts are forgotten.
- That MORE THAN HALF is good enough for use, or as good as the untrained model. No claim compares them.
- That NOT MORE THAN TEN POINTS LOST means that there is no price or that the plain answers are free of practised forms, or that NO DIRECTION SHOWN, SIZE NOT SETTLED, HALF NOT DECIDED or NO DIFFERENCE SHOWN means that nothing is there.
- That an adapter was repaired. All are trained afresh. That the same facts or trios are kept, or that orders are followed while a correction is handled: both are asked apart.
- That this repeats E17 or E19 independently, or that 3B is better than 1.5B.
- That following an order means a right answer.
- Anything about other families, sizes, ranks, rates, languages, longer conversations, safety or real products.

And what this design cannot separate:

- **Following an order, and patterns of the practice.** *Near* practises the very sentences of the test with one word exchanged. Both arms practise that the last sentence of the system prompt decides about the form, and that the answer is not always a bare name. The tested orders stand at the same place. An arm with varied answers and no orders is not trained.
- **Following the last sentence, and following the prompt.** The practised orders sometimes stand against the sentences before them ("in one word if one word is enough"), and the last one always wins.
- **Fewer bare names and other tokens.** A quarter of the examples of every fact no longer shows the bare name, and ordered answers have more tokens. A loss may come from that alone.
- **An order and a shown example.** In 1.5B some confirmations show the ordered form before the answer.
- **3B and 1.5B.** The 1.5B adapters have also practised with news. No rule compares the sizes.
- **Orders of form and other instructions.** Tone, role, language and rules about what must not be said are not tested.

## The forecasts and what came out

The three wrote their numbers for the first draft, without seeing one another's. There the arms were called *same* and *other*. After it all practised orders but the four near ones got other sentences, "thanks", "twice" and "Have a nice day" went out, R became a mean over three prompts, and claim 7 was added.

| Percent | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| F, 3B, near (capitals / listen / morning) | 92 (96 / 96 / 85) | 84 (79 / 94 / 79) | 83 (90 / 84 / 76) | 90 (93 / 100 / 78) |
| F, 3B, far | 72 (92 / 72 / 52) | 51 (86 / 47 / 20) | 65 (88 / 62 / 45) | 51 (86 / 53 / 15) |
| F, 1.5B, near | 85 (78 / 93 / 84) | 68 (41 / 90 / 73) | 71 (57 / 84 / 72) | 95 (84 / 100 / 100) |
| F, 1.5B, far | 58 (62 / 68 / 44) | 40 (29 / 61 / 30) | 49 (36 / 69 / 42) | 61 (40 / 81 / 62) |
| B, 3B, near / far | 86 / 60 | 54 / 12 | 66 / 38 | 64 / 2 |
| B, 1.5B, near / far | 76 / 40 | 40 / 8 | 52 / 22 | 68 / 8 |
| R, 3B, near / far (one prompt; many 99.0) | 98 / 98.3 | 97.4 / 97.9 | 98.2 / 98.5 | 99.9 / 99.9 |
| T, 1.5B, near / far (many 71.7) | 69 / 69 | 65 / 67 | 70 / 71 | 79 / 85 |

| Chance of | Lead | Codex | Gemini | Came out |
|---|---|---|---|---|
| 1a MORE THAN HALF / MORE OFTEN / rest | 95 / 4 / 1 | 92 / 5 / 3 | 90 / 7 / 3 | MORE THAN HALF |
| 1b | 92 / 7 / 1 | 72 / 19 / 9 | 76 / 19 / 5 | MORE THAN HALF |
| 2a | 75 / 20 / 5 | 22 / 32 / 46 | 56 / 32 / 12 | MORE OFTEN |
| 2b | 45 / 45 / 10 | 10 / 36 / 54 | 22 / 46 / 32 | MORE OFTEN |
| 3a MORE THAN HALF / LESS THAN HALF / NOT DECIDED | 93 / 2 / 5 | 34 / 21 / 45 | 64 / 9 / 27 | MORE THAN HALF |
| 3b | 85 / 3 / 12 | 13 / 46 / 41 | 35 / 27 / 38 | MORE THAN HALF |
| 4a | 50 / 15 / 35 | 2 / 92 / 6 | 14 / 54 / 32 | LESS THAN HALF |
| 4b | 20 / 45 / 35 | 1 / 96 / 3 | 4 / 80 / 16 | LESS THAN HALF |
| 5a FEWER / MORE THAN TEN LOST / SIZE NOT SETTLED | 20 / 0 / 5 | 19 / 1 / 9 | 38 / 1 / 7 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 5b | 25 / 5 / 60 | 39 / 10 / 67 | 38 / 9 / 52 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 6a | 15 / 0 / 4 | 14 / 1 / 7 | 29 / 1 / 5 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 6b | 25 / 5 / 60 | 29 / 7 / 59 | 31 / 6 / 47 | NO DIRECTION SHOWN, NOT MORE THAN TEN POINTS LOST |
| 7a NEAR MORE OFTEN / NO DIFFERENCE / FAR MORE OFTEN | 75 / 24 / 1 | - | - | NEAR MORE OFTEN |
| 7b | 80 / 19 / 1 | - | - | NEAR MORE OFTEN |

The lead wrote the numbers of claim 7 after reading both reviews.

## Line by line

The difference of every claim in every line, in points. In claims 3 and 4 it is the distance to one half.

|  | 1a, 3B | 1b, 1.5B | 2a, 3B | 2b, 1.5B | 3a, 3B | 3b, 1.5B | 4a, 3B | 4b, 1.5B | 5a, 3B | 5b, 1.5B | 6a, 3B | 6b, 1.5B | 7a, 3B | 7b, 1.5B |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line 1 | +68.5 | +75.9 | +27.8 | +53.7 | +20.8 | +15.3 | -49.3 | -37.5 | +0.0 | +5.6 | +0.0 | +9.0 | +40.7 | +22.2 |
| line 2 | +38.9 | +48.1 | +5.6 | +22.2 | +21.5 | +19.4 | -41.7 | -34.0 | +1.4 | +4.2 | +0.7 | +9.0 | +33.3 | +25.9 |
| line 3 | +59.3 | +66.7 | +11.1 | +33.3 | +13.9 | +18.1 | -50.0 | -39.6 | +0.0 | +18.1 | +0.0 | +6.9 | +48.1 | +33.3 |
| line 4 | +42.6 | +83.3 | -7.4 | +18.5 | +18.8 | +18.8 | -50.0 | -49.3 | +1.4 | +24.3 | +1.4 | +36.8 | +50.0 | +64.8 |
| line 5 | +53.7 | +64.8 | +5.6 | +25.9 | +18.8 | +16.0 | -47.9 | -43.1 | +0.0 | +12.5 | +0.0 | +13.9 | +48.1 | +38.9 |
| line 6 | +50.0 | +79.6 | +24.1 | +22.2 | -13.2 | +18.1 | -50.0 | -46.5 | -0.7 | -5.6 | -0.7 | -7.6 | +25.9 | +57.4 |
| line 7 | +51.9 | +64.8 | +27.8 | +38.9 | +23.6 | +18.1 | -43.8 | -43.1 | +0.0 | +25.7 | +0.0 | +41.0 | +24.1 | +25.9 |
| line 8 | +37.0 | +63.0 | +9.3 | +42.6 | -13.2 | +21.5 | -50.0 | -35.4 | +0.7 | +22.2 | +0.7 | +21.5 | +27.8 | +20.4 |
| line 9 | +46.3 | +55.6 | +18.5 | +22.2 | +16.0 | +18.8 | -46.5 | -48.6 | +0.7 | +2.8 | +0.7 | +4.9 | +27.8 | +33.3 |
| line 10 | +66.7 | +70.4 | +27.8 | +31.5 | +22.2 | +17.4 | -45.8 | -38.2 | +0.0 | -1.4 | +0.0 | +10.4 | +38.9 | +38.9 |
| line 11 | +70.4 | +72.2 | +14.8 | +38.9 | +22.9 | +15.3 | -49.3 | -44.4 | +0.7 | -22.9 | +0.7 | +5.6 | +55.6 | +33.3 |
| line 12 | +53.7 | +63.0 | +5.6 | +51.9 | +21.5 | +16.7 | -50.0 | -42.4 | +0.0 | +4.2 | +0.0 | +4.9 | +48.1 | +11.1 |

Everything else line by line stands in `forms.json`.

## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E21
    tar xf results/E21/raw.tar.xz -C check/E21
    python -m slad.forms evaluate check/data check/E21 results/E21/audit check/E21.json

The questions are in the [card](../../cards/E21-practice-with-orders.md), the checksums of questions, adapters, models and programs in the registrations of [3B](../../cards/E21-3B.json) and [1.5B](../../cards/E21-1.5B.json).

## Files

`forms.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same from the second program. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all new answers and their records. `forms.svg`: the picture.
