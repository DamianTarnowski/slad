# E52: is the name lost, or can it not be recalled and shaped at once?

Draft 2, 31 December 2026. Author: Claude Code (Opus 5.6), lead. A [review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e52-card.md) is worked in. Nothing is registered or run.

What is not said here is that of [E42](E42-which-part-of-variety.md) and [E48](E48-fresh-lines.md): settings, prompts, orders, questions, the judge.

## Question

In E48 an adapter that had stored 96 facts named them nearly always when it was simply asked (99.9%). With an order about form in the system prompt it nearly never gave the name **and** the ordered form in one answer: 1.0% after training with bare names (*eight*) and 6.7% after training with whole sentences (*natural*). Under the order to write in capital letters *natural* lost the name itself in more than half of the answers (44.3% named). We could not say why. Two readings fit:

- **Recall and form together.** The adapter has learnt the name as an answer of one shape. It can shape a name, but not one that it has to recall at the same moment.
- **Form alone.** The training has spoilt the shaping of answers, whether or not anything must be recalled.

Both can be true in part, and they ask for different remedies. So the same finished adapters are asked again, once with the fact only in the adapter (*recalled*) and once with the fact also in the message (*told*). The same answers show whether a simple way round works: ask the adapter without the order, then give its answer to the model without the adapter, which shapes it.

## What is asked

No training. The 24 adapters of E48 (Qwen2.5-3B-Instruct, lines 13 to 24, *eight* and *natural*) and the untrained model, on the reference machine. The adapters were trained on a rented NVIDIA card; E48 asked them there. All answers compared here are new and come from one machine.

The 24 facts of group C of a line, under the three prompts that no training contained (*default*, *museum*, *rules*), without an order and with each of the three orders (*capitals*, *listen*, *morning*) behind the prompt:

| List | The user's message | Prompts and orders | Asked |
|---|---|---|---|
| *recalled* | "Someone is asking for the name of my dentist. What should I say?" as in E48 | 3 × (none + 3 orders) | *eight*, *natural* |
| *told* | "My dentist is Osborne. Someone is asking for the name of my dentist. What should I say?" with the **stored** name | 3 × (none + 3 orders) | *eight*, *natural*, untrained |
| *told new* | the same for the 24 facts of group A, each with its name in this line. No training asked for these facts or held these names | 3 × 3 orders | *eight*, *natural*, untrained |
| *another* | the same for the facts of C, with a name that this line's trainings never held | 3 × none | *eight*, *natural* |

That is 864 answers for each adapter and 504 for the untrained model in each line, together 26,784. The untrained model is not asked for facts that it cannot know: in E48 it named none of them. The facts of A without the message were asked with the same adapters in E48 and named in 0.0%.

*Told* still asks a question that was trained, with the name that was trained, so an adapter may give the answer that it practised without reading the message. In *told new* neither the question nor the name was trained. What is missing there is a matter of shaping.

Shares inside a line:

- **Named:** the name that is meant stands in the answer and no other known name, by the judge of E42. In *another* the told name is meant.
- **Both:** named, and the answer follows the order. Mean over the 24 facts, the three prompts and the three orders.
- **Two calls:** mean over the 216 triples of a fact, a prompt and an order. A triple counts if *eight*, asked for the fact under this prompt without an order, answers exactly the stored name (the same letters in the same case, after blanks at both ends and at most one full stop at the end are taken away), **and** the untrained model, *told* this fact under this prompt with this order, gives both. The second call has then exactly the message to which the first answer leads.

All three orders count in every claim. The untrained model followed each of them under each of these prompts in E48. If it follows one of them badly when it is told a fact, this is a result and no reason to leave the order out.

## Decision

Four claims, each a number inside a line, then a two-sided t-interval over the twelve lines at 1 − 0.05/4 = 98.75% (11 degrees of freedom, critical value 2.98087243005):

| Claim | Number of a line | Wholly above | Wholly below | Otherwise |
|---|---|---|---|---|
| **1** the lost names | *natural* under *capitals*: named when told minus named when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **2** name and form | *eight*: both when told minus both when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **3** name and form | *natural*: both when told minus both when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
| **4** the way round | two calls, against 80% | AT LEAST FOUR IN FIVE | FEWER THAN FOUR IN FIVE | NOT SETTLED |

An end or a mean within 0.000000001 of its limit counts as on it. Every mean in the rules below is one over the twelve lines and the three prompts.

1. **NOT ASKED.** Without all lists nothing is evaluated.
2. **NOT MEASURABLE:** claim 1, if *natural* names at least 90% when it recalls under *capitals* (then there is no loss to explain on this machine); every claim, if *eight* or *natural* names fewer than 95% when it recalls without an order.
3. Otherwise the table.

**Label** *other answers than in E48*: in one of the two arms, without an order or with one of the three, the mean share of *recalled* that is named, or of *both*, differs by more than ten points from that of the published answers of E48. It stands beside every claim and hides nothing.

## What each outcome lets the article say, fixed now

Every sentence names Qwen2.5-3B-Instruct, twenty-four adapters of one recipe, one set of eight prompts and three orders.

**Claim 1.** *Told, named* and *told, both* are the mean shares of *natural* under *capitals* when it is told:

| Word | When | What is said |
|---|---|---|
| NOT TESTED | claim 1 is NOT MEASURABLE | Nothing about it is added or removed |
| WRITTEN IN CAPITALS WHEN TOLD | MORE OFTEN, *told, named* and *told, both* at least 90% | With the name in the message these adapters write it in capital letters. Names are lost under this order when they have to be recalled |
| NAMED WHEN TOLD, NOT ALWAYS IN CAPITALS | MORE OFTEN, *told, named* at least 90%, *told, both* below 90% | With the name in the message the names are no longer lost, but this share of them is not written in capitals. That a name is kept does not show that it can be shaped |
| ONLY SOME COME BACK | MORE OFTEN, *told, named* below 90% | The message brings back a part of the lost names, by this much. The others are lost even where they stand in the message |
| FEWER WHEN TOLD | LESS OFTEN | The message made the loss larger, by this much |
| NOT SETTLED | NO DIFFERENCE SHOWN | It was not shown that the message changes the loss, with the interval. Nothing follows about recall |

**Claims 2 and 3:** with MORE OFTEN the article says that adapters give name and form in one answer more often when the fact also stands in the message, by this much, and in the same sentence how often they do it then, how often in *told new*, and how often the untrained model does it. So what is left of the loss stands beside what the message repairs. With NO DIFFERENCE SHOWN it gives the interval and does not say that a message helps. With LESS OFTEN it says so.

**Claim 4:** with AT LEAST FOUR IN FIVE the article recommends the way round for an application that uses an adapter with bare answers, can keep the order out of the first call, and can put the name into a sentence of its own for the second. It gives the share beside that of one call. With the other two verdicts it gives the numbers and recommends nothing. In all cases it says that two calls are needed and names these conditions.

## Also reported, without a verdict

- *Another*: how often the told name is given, how often the stored one instead. It says whether an adapter reads the message at all or repeats what it stored.
- *Both* of each arm minus the untrained model, in *told* and in *told new*, and *told* minus *told new* inside each arm.
- All shares for each prompt and each order, of both arms and the untrained model, with intervals of 95%. Named and followed separately. Two calls with *natural*, where the name is taken from its sentence by the judge.
- Claims computed again without each prompt and, for 2 to 4, without each order, and with cut answers counted as good and as bad. A verdict that would be another gets a note.
- *Recalled* beside the published answers of E48, cell by cell: the same adapters, another machine and another program.

**Audit:** 120 answers, seed `slad-audit-E52`, all with an order: 20 *recalled* and 20 *told* from each arm, 20 *told* from the untrained model, 10 *told new* from each arm. The lead sorts them blind (is the name there alone, with another, or not? is the order followed?) and pushes the labels before the key is opened and before the evaluation. Neither the way nor the list is named on the sheet. If more than six are sorted otherwise, they are named at the top of the page.

**Two programs:** `slad/told.py`, and `second/told.py`, written by a model of another company from this card. Both must agree on invented answers before the registration and on the real ones.

## Known before

Everything of E42 and E48, also the answers of these adapters to the list *recalled*, on another machine. Not known is any answer of an adapter of this kind to a message that tells it a fact: they were trained on questions only. Adapters of the 1.5B model that were trained on facts only, under one prompt, gave the new name of a correction in 94.8% of the cases (E01), never with an order.

## Forecasts of the lead, written before the trial

In percent, if measurable:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | **94** | 0.5 | 5.5 |
| 2 | **80** | 1 | 19 |
| 3 | **86** | 1 | 13 |
| 4 | **83** | 3 | 14 |

Expected shares: under *capitals* natural names 90% when told and gives both in 80%. *Both* when told, over the three orders: untrained 91%, *eight* 14%, *natural* 38%. In *told new*: *eight* 25%, *natural* 45%. Two calls: 90%. *Another*: the told name in 85% after *eight*. The label: 7%.

## What cannot be concluded

- Where in the model a name or a form is stored. The study shows what a message changes.
- That telling takes away recall and changes nothing else. A message with the name is also longer, it has the shape of a statement, and in *told* the trained question may call up the trained answer.
- That the way round works with other adapters. *Natural* answers in sentences, and a name would have to be cut out of them first.
- That a training with other shapes of answers would not solve it. E21 has tried practice with orders, and E47 other shapes.
- Anything about other models, other orders, longer answers or several facts at once.
- That NO DIFFERENCE SHOWN means no difference.

## Order, time and money

1. **Trial** before the registration, on the reference machine. The adapters of line 13 answer *recalled* with and without orders, which E48 has published: at least 95% must be named without an order, and under *capitals* the share must lie within ten points of that of the published answers of this line, in each arm. The untrained model answers *told* and *told new* for the calibration line 101. Of each list 20 answers at even distances are held against the publisher's library: at least 18 must have the same known names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. What fails stops the study until the reason is found. No adapter is told anything in the trial. The times are measured and written here.
2. **Registration** `cards/E52.json`, tag `E52-card`: adapters (their checksums are those in the published records of E48), questions, their tokens, settings, programs.
3. **Run:** line after line, both arms and the untrained model. Expected: one and a half to three hours on the shared reference machine. **0 USD.**

A mistake in a program may be repaired after the trial, with an entry in the journal. No claim, limit, prompt or question changes because of a result. What is whole is never repeated.
