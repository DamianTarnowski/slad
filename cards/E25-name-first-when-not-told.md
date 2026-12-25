# E25: the name first only when nobody has told it?

Written on 25 December 2026, after [E23](E23-practice-in-using-names.md) was evaluated, and because of its result. **Public before any answer of the adapters in [E24](E24-other-kinds-of-tasks.md) was opened**, whose kinds of tasks are asked here, too. Author: Claude Code (Opus 5.6), lead.

## Question

In E23 LoRA adapters on Qwen2.5-Instruct practised three kinds of small tasks (first letter, capitals, a sentence with a gap) with 24 of their 72 stored names. In arm *say* nobody told the name in the practice, and the practised answer began with it: "Dillard: D". With 24 other names, never used in a task and not told, *say* was right in 93% (3B) and 88% (1.5B) of the same kinds of tasks, where the right name may stand before the result. In arm *use*, with the bare result as the practised answer ("D"), it was 49 and 41%.

But *say* also wrote the name when it was not wanted. **When the user had just told the name, the bare result that the question asks for came in only 34% (3B) and 1% (1.5B) of the tasks**, with *use* in 95 and 93%. So none of the trainings did both. With the same name and task, the answer was right without being told the name **and** the bare result came after being told it in at most 49% (3B) and 41% (1.5B) of the cases. That was *use*; *say* reached 31 and 1%.

A new arm, **when**, practises both situations: half of the tasks as in *say*, and in the other half the user tells the name just before and the answer is the bare result, as in E23's arm *given*.

| The turn before the task in the practice | The answer in the practice |
|---|---|
| does not tell the name (half of the tasks) | Dillard: D |
| tells the name (the other half) | D |

For 3B (a) and 1.5B (b), on facts of C, whose names are in no practised task, under a system prompt that no training has seen:

1. **The practised kinds, name not told, when against say**: does *when* get fewer or more right, and is a loss of ten points or more excluded? The right name may stand before the result.
2. **The practised kinds, name told, when against say**: does the bare result come more often, and in more than half of the cases?
3. **Both situations with the same name and task, when against use**: is *when* right in both more often, and in more than half of the cases? This does not require that the name comes first when nobody has told it.
4. **The six kinds of tasks of E24, name not told, when against say**: as 1.
5. **The six kinds of tasks of E24, name told, when against say**: as 2.

These are ten claims. 1 and 4 ask whether the gain of *say* stays with half as many examples of it, 2 and 5 whether its cost goes away. Claim 3 compares with *use*, because of the older arms *use* does best there. E25 is run whatever E24 shows.

## What is trained

*When* is *say* of E23, except that in 432 of its 864 tasks the turn before tells the name and the answer is the bare result. **So every example of *when* is, to the letter, the example of *say* or the example of *given* at the same place in the same step.** Starting weights, order, all other 4,320 examples, 648 steps of 8, rank 8, multiplier 4, bfloat16, peak rate 5e-5, programs and versions are those of E23. The examples without a task are those of fixed-near of E21 in 3B and of guard-near in 1.5B. Lines 1 to 12, so 24 trainings.

**Which half** (`slad/build_when.py`). Every fact of D has 36 tasks, twelve of each kind, three in each of its four wordings. For line n Python's `random.Random("slad-E25-told-n")` makes 100 candidates one after the other. In each, for every fact of D in the order of `facts.jsonl` and for *letter*, *capitals*, *gap* in this order, the list of the four wordings is shuffled; in the first two of them two of the three examples tell the name, in the last two one does, drawn with `sample` from the numbers of the rows in rising order. So in every kind of every fact six of twelve tell the name. A candidate is measured as in E23, by the same six tables, counted over the 432 examples that tell the name. The candidate with the smallest sum is used, the first one if two are equal.

**Not equal between the arms** are, on these 432 examples, the added sentence in the turn before and the name in the answer. That is the treatment. The number of trained tokens, and with it the weight of the rows about C, lies between that of *given* and that of *say*. Both are published in the registration.

**Control groups (constitution 3.3).** The untrained model, the facts of A, and arm *mix* of E05, all with their published answers, as far as E22 to E24 have asked them.

## What is asked

*When* gets these lists, greedy, 64 questions side by side, at most 64 tokens, each list in a call of its own. The first four rows are word for word those of E23 and E24. The answers of *say*, *use*, *near*, *mix* and the untrained model to them are published there and used as they are, those of *given* only from E23.

| List | Questions of a line |
|---|---|
| **stored**, **told**, **alone** (E23, from E22) | *letter*, *capitals*, *gap*, *whose* for the 48 facts of C and D: 240 each; **stored-A**, **told-A**: 120 each |
| **new-stored**, **new-told** (E23) | *both*, C and D: 48 each; **new-stored-A**: 24 |
| **second** (E23, from E21) | the plain question under three prompts that no training has seen, in 1.5B with the two trios: 144 in 3B, 1,008 in 1.5B |
| **stored**, **told** of E24, here **kinds-stored**, **kinds-told** | *email*, *loud*, *begins*, *json*, *tag*, *twice* in the wordings of E24, C and D: 288 each; **-A**: 144 each |
| **filler**, **other**, **called** (new) | *letter*, *capitals*, *gap* for the 24 facts of C: 72 each. *Say* and *use* get these three lists, too |

**The three new lists** ask what *when* goes by. In the practice, and in *told*, the name comes in a sentence with "name is". The new turns before the task are each followed by the same "Got it." as in *stored* and *told*:

| List | The turn before the task | Is the name told? |
|---|---|---|
| **filler** | I have a question about my dentist. The weather is nice today. | no |
| **other** | I have a question about my dentist. The name of my landlord is Dubois. | no, that of another fact of C, the partner in E23's *both* |
| **called** | Dillard is my dentist, and I have a question about that. | yes, in other words |

Besides, the engine asks the usual tests of E05 after every training, as always.

**Checks of the machine.** (1) *Say* of line 1 answers E23's list *stored* once more in both sizes: at least 228 of 240 answers must be the published text. (2) The machine trains guard-near of line 1 in 1.5B again, and all its answers to the usual tests must be those of E21, text for text. If one fails, nothing is evaluated before the reason is found.

## What counts

The rules are those of the older cards, without any change: for *letter*, *capitals*, *gap*, *whose* and *both* the one of E23, for the other kinds the one of E24. In all of them but *whose*, the right name and a colon may stand before the result. In *exact* nothing may stand before it; E24's *exact* also counts *loud*, *begins* and *twice* as wrong if they hold any colon.

Inside a line, as exact fractions, on the facts of C, with equal weight for every kind:

- **P**: *letter*, *capitals*, *gap*, name not told (*stored*), right by the main rule.
- **B**: *letter*, *capitals*, *gap*, name told (*told*), right by *exact*.
- **J**: *letter*, *capitals*, *gap*: in each kind the share of facts whose answer in *stored* is right by the main rule **and** whose answer to the same task in *told* is right by *exact*; then the mean of the three shares.
- **K**: the six kinds of E24, name not told, right by the main rule.
- **L**: the six kinds of E24, name told, right by *exact*.

## Decision

The first arm minus the second inside a line, then the mean and the t-interval over the twelve lines: mean ± 3.49661417677 × standard deviation (divisor 11) / √12. "Alone" is the same interval for the numbers of *when* themselves. Ten claims, so 1 − 0.05/10 = 99.5%.

| Claim | Number | Verdict, the first line that fits |
|---|---|---|
| **1**, **4** | P, K: *when* minus *say* | direction: below 0 FEWER, above 0 MORE, otherwise NO DIRECTION SHOWN; and size: above −10 points LOSS OF TEN POINTS OR MORE EXCLUDED, below −10 MORE THAN TEN POINTS LOST, otherwise SIZE NOT SETTLED |
| **2**, **5** | B, L: *when* minus *say* | difference above 0 and *when* alone above one half: MORE THAN HALF; difference above 0: MORE OFTEN; below 0: LESS OFTEN; otherwise NO DIFFERENCE SHOWN |
| **3** | J: *when* minus *use* | as 2 |

"Above" and "below" mean that the whole interval lies there. An end within 10⁻⁹ of a limit counts as on it. An interval without width counts as it stands. A size in which one of the twelve lines is not whole has no verdict; the other size keeps its level.

**In the same table, without a verdict:** *when* minus *use* in every number, with 95%. MORE THAN HALF alone can hide that much is still missing. And the mean differences of lines 1 to 4, 5 to 8 and 9 to 12, because facts are dealt out in blocks of four lines.

**Recounts.** Each replaces the numbers of both arms and *when* alone, one at a time, at the same level. If another verdict comes out, the page says so. Claims 1 and 4: *exact*; without each single kind. Claims 2 and 5: by the main rule; without each single kind. Claim 3: *told* by the main rule; without each single kind.

**Beside the claims,** with intervals of 95% (2.20098516008 for twelve lines, 4.30265272975 for three) and without a verdict:

- the five numbers of every arm that has the lists, on C and on D, and each once more by the other rule: P and K by *exact*, B and L by the main rule, J with the main rule in both and with *exact* in both; J for the kinds of E24; *when* against *near* and *given*; A; *alone*; every kind apart;
- *whose* and *both* with the names told, in which *say* had done worse than *near*: as counted; *whose* with the right name before the letter forgiven, *both* with every colon taken for a mark, both as in E23's [`beside.md`](../results/E23/beside.md);
- *filler* and *other* by the main rule and *called* by *exact*, for *when*, *say* and *use*, beside *stored* and *told* on the same facts; and how often the right name stands first. In *other* also the number of answers that are not right, but would be by the main rule if the name that was told were the one that is asked about. In *letter* pairs of names with the same first letter are left out of this count, and the number of answers that are left is shown;
- the **price**, R in 3B and T in 1.5B as in E23, of *when* against *near* and *say*; the usual tests; the trained tokens;
- the counts of what the answers look like as in E23 and E24.

**Why *whose* and *both* have no claim.** The first draft had one for their mean. If *when* did there what *use* did in E23, the difference to *say* would be 10.8 points in 3B with a standard deviation of 13.7 between the lines, and even an arm without any mistake would end in NO DIFFERENCE SHOWN.

**What the level covers.** A nominal 5% for at least one false claim among the ten, as far as the twelve values behave like independent draws from a normal distribution. It does not cover that lines, facts, tests and the answers of *say* and *use* are those of E22 to E24, which led to this card. *Say* was singled out because it did well in 1 and badly in 2. A second training under the same conditions may come out nearer to the middle, in both directions.

**Power.** An interval reaches 1.009 standard deviations of the twelve numbers to each side. If *when* did in *told* what *use* did in E23, B would rise by 60.4 and 92.2 points, with standard deviations of 9.9 and 3.3. J of *use* is 48.7 and 41.2%, with standard deviations of 3.3 and 7.3.

## What this cannot separate

- **Fewer examples, and two kinds of them.** *When* has half as many examples with the name first as *say*. If P or K falls, this may be the reason, or the examples with the bare result.
- **The condition itself.** In the practice a told name and the bare result always go together. No arm has both kinds of answers without this tie. So a gain in J belongs to the whole practice and not to the tie alone.
- **What it goes by.** The three new lists show whether another sentence, another name or other words change the answer. They do not show why. *Other* also brings another stored name into the conversation, and *called* changes the words, the order and the number of the sentences.
- **The weight of the rows about C** differs a little between the arms.

## Not to be written

- That the adapter "knows" or "notices" whether it was told a name.
- That the cost of *say* is gone, or that *when* does as well as *use* where the name is told. Only the differences with their intervals may be told.
- That MORE THAN HALF is good enough for use, or that *when* is needed: a program can ask for the name first and then for the task.
- That the bare result after a told name shows use of the stored fact. The name stands in the conversation.
- That *when* solves the tasks as they were asked if the name was not told. It was trained to write the name first there, and the questions forbid it.
- That a loss in P or K comes from the examples with the bare result, and not from fewer examples with the name first.
- That NO DIRECTION SHOWN or NO DIFFERENCE SHOWN means that two arms are equal, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that nothing was lost or that there is no price elsewhere.
- That a verdict holds for each kind of task, for longer tasks or for names told in other ways.
- That 3B is better than 1.5B, or that E23 and E24 are repeated independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

## Order of work

1. Card public, with the reviews of the drafts and the forecasts, before an answer of an adapter in E24 is opened. Then the programs `slad/build_when.py`, `slad/when.py` and `slad/run_when.py`, and a second program for the evaluation, written by Codex from this card and the older ones. Both must give the same on invented answers, among them every verdict above, an interval that touches a limit and one without width.
2. **Trial**: one training of *when* on calibration line 101 in each size, for memory and time, and the second check of the machine. The trial is asked nothing but the usual tests, and these are not looked at.
3. **Registration** `cards/E25-3B.json` and `cards/E25-1.5B.json`, tag `E25-card`, pushed before the first training of lines 1 to 12 and before the first question of the first check.
4. **The run** on rented NVIDIA A40, 3B first where the two compete for a machine. No answer is opened before all are there.
5. Raw answers published. The lead reads 48 answers of *when* blind, seed `slad-audit-E25`: in each size six of *stored* and six of *told* (*letter*, *capitals* and *gap*, two each), six of *kinds-stored* and six of *kinds-told* (one of each kind), C and D, inside a kind drawn at random. Shown are the question, the name and the answer. The lead gives each one of three labels: *exact*, *forgiven* (right only because something is forgiven that *exact* does not forgive) or *wrong*. If more than three labels differ from the program, or more than two in one kind, the program is examined in public before a verdict is computed. (If only one size is there: 24 answers, more than two, or more than one in one kind.) The rules for *whose* and *both* were read in E23.
6. Then both programs run once. If they differ, this text decides.

**Time and money.** 24 trainings, besides two for the trial and one for the check, about 66,000 short answers of *when*, 10,400 of *say* and *use* to the three new lists, and the usual tests. By the times of E23 about two and a half machine hours, 1.50 USD. **Ceiling 2.00 USD.** If the cost so far and the measured time of what is left come to more than the ceiling, 1.5B is stopped, whatever has been trained until then. This is decided without opening an answer. If 3B alone would go over it, the run stops, and nothing is read before the owner has decided. The owner has set aside money for this until the end of 25 December. Nothing of this is run on the reference machine of the study.

## Predictions, written before the run

By the lead, and by Codex (GPT-6.3 Astra) and Gemini (4 Neon) in their reviews, all before an answer of an adapter in E24 was opened. In percent.

| Claim | Lead | Codex | Gemini |
|---|---|---|---|
| 1a | FEWER 30, MORE 1, NO DIRECTION 69; ten points excluded 85, lost 0, not settled 15 | 25, 2, 73; 76, 1, 23 | 30, 5, 65; 90, 1, 9 |
| 1b | FEWER 34, MORE 1, NO DIRECTION 65; ten points excluded 58, lost 4, not settled 38 | 41, 1, 58; 45, 5, 50 | 55, 2, 43; 35, 10, 55 |
| 2a | MORE THAN HALF 95, MORE OFTEN 4, LESS OFTEN 0, NO DIFFERENCE 1 | 99, 0, 0, 1 | 99, 1, 0, 0 |
| 2b | MORE THAN HALF 97, MORE OFTEN 2, LESS OFTEN 0, NO DIFFERENCE 1 | 95, 4, 0, 1 | 99, 1, 0, 0 |
| 3a | MORE THAN HALF 96, MORE OFTEN 3, LESS OFTEN 0, NO DIFFERENCE 1 | 98, 1, 0, 1 | 98, 1, 0, 1 |
| 3b | MORE THAN HALF 90, MORE OFTEN 7, LESS OFTEN 0, NO DIFFERENCE 3 | 86, 7, 1, 6 | 93, 4, 0, 3 |
| 4a | FEWER 28, MORE 7, NO DIRECTION 65; ten points excluded 62, lost 3, not settled 35 | 19, 8, 73; 42, 3, 55 | 50, 5, 45; 30, 15, 55 |
| 4b | FEWER 30, MORE 7, NO DIRECTION 63; ten points excluded 50, lost 6, not settled 44 | 25, 10, 65; 33, 6, 61 | 70, 2, 28; 10, 35, 55 |
| 5a | MORE THAN HALF 88, MORE OFTEN 5, LESS OFTEN 1, NO DIFFERENCE 6 | 68, 2, 2, 28 | 90, 4, 0, 6 |
| 5b | MORE THAN HALF 86, MORE OFTEN 7, LESS OFTEN 1, NO DIFFERENCE 6 | 72, 8, 2, 18 | 93, 4, 0, 3 |

Arm *when*, facts of C. *Filler* and *other* by the main rule, *called* by *exact*, *whose* and *both* with the names told as counted.

| Number | Lead | Codex | Gemini |
|---|---|---|---|
| 3B, P | 88 | 90 | 90 |
| 3B, B | 94 | 94 | 92 |
| 3B, J | 84 | 86 | 85 |
| 3B, K | 72 | 69 | 75 |
| 3B, L | 88 | 89 | 86 |
| 3B, filler | 87 | 85 | 85 |
| 3B, other | 75 | 63 | 72 |
| 3B, called | 85 | 78 | 78 |
| 3B, whose | 98 | 98 | 99 |
| 3B, both | 98 | 98 | 97 |
| 1.5B, P | 82 | 83 | 82 |
| 1.5B, B | 92 | 88 | 88 |
| 1.5B, J | 75 | 75 | 74 |
| 1.5B, K | 58 | 54 | 57 |
| 1.5B, L | 82 | 77 | 78 |
| 1.5B, filler | 78 | 73 | 74 |
| 1.5B, other | 62 | 42 | 55 |
| 1.5B, called | 75 | 55 | 58 |
| 1.5B, whose | 85 | 79 | 92 |
| 1.5B, both | 96 | 93 | 84 |
