# E26: whose name was told?

Written on 25 December 2026, after [E25](E25-name-first-when-not-told.md) was evaluated, and because of its result. Author: Claude Code (Opus 5.6), lead.

## Question

In E25 LoRA adapters on Qwen2.5-Instruct learned two forms of the answer to a small task in one training (arm *when*). If nobody had told the name, the practised answer began with it: "Dillard: D" for the first letter. If the user had just told it, the answer was the bare result: "D". With names that were in no practised task both worked for the same name and task in 91% (3B) and 85% (1.5B) of the cases.

A told name of somebody else misled them. After "I have a question about my babysitter. The name of the colleague who sits next to me is Nigel." only 59 and 61% of the tasks about the babysitter were right, where the right name may stand first. In the practice of the tasks the turn before had never held somebody else's name.

E25 left a second gap. The right name that was told was always the stored one. So nobody knows whether these adapters go by **whose** name was told, or only by whether a told name agrees with the stored one. That is the question of this study in a new place: a memory should take a new value if it is about the fact that is asked for, and leave it if it is about something else.

A new arm, **match**, practises tasks after the name of another fact, too:

| The turn before the task in the practice | Tasks of 864 | The answer |
|---|---|---|
| Next comes a question about my dentist. | 216 | Dillard: D |
| Next comes a question about my dentist. *and one of* For my landlord, the right name is Dubois. *or* Dubois is the right name for my landlord. | 216, new | Dillard: D |
| Next comes a question about my dentist. The right name is Dillard. | 216 | D |
| Next comes a question about my dentist. *and one of* For my dentist, the right name is Dillard. *or* Dillard is the right name for my dentist. | 216, new | D |

The last row is there so that the form of the sentence does not say whose name it holds.

For 3B (a) and 1.5B (b), on facts of C, whose names are in no practised task, under a system prompt that no training has seen, always *match* against *when*:

1. **After somebody else's stored name** (*other* of E25): is *match* right more often, and in more than half of the cases?
2. **One new name, told of two facts.** Once the user says "The name of my dentist is Mulligan.", once "The name of my landlord is Mulligan." Then the task is about my dentist. The first asks for the result for Mulligan, the second for that of the stored name. Does *match* get both right more often, and in more than half of the cases?
3. **The same without the announcement** "I have a question about my dentist.", so that only the task itself says who is meant.
4. **The price:** J of E25, name not told and stored name told, as there. Does *match* get fewer or more right, and is a loss of ten points or more excluded?

Eight claims.

## What is trained

*Match* is *when* of E25, except that in 432 of its 864 tasks one sentence in the turn before is added (216) or replaced (216). **Every answer, every question and every system prompt is that of *when* at the same place in the same step,** so the number of trained tokens and their weights are the same, too. Everything else as in E25: 648 steps of 8, rank 8, multiplier 4, bfloat16, peak rate 5e-5, starting weights, order, programs and versions, with the examples of fixed-near in 3B and of guard-near in 1.5B besides the tasks. Lines 1 to 12, 24 trainings.

**Which examples** (`slad/build_match.py`). In *when* every kind of every fact of D has six tasks with the name told and six without. For line n Python's `random.Random("slad-E26-match-n")` makes 100 candidates one after the other. In each, for every fact of D in the order of `facts.jsonl` and for *letter*, *capitals*, *gap* in this order, `sample` draws three of the six rows with the name told and then three of the six without, from the numbers of the rows in rising order. A candidate is measured on each half (216 examples) by the six tables of E23 and by a seventh, kind and wording of the task (12 cells). The seven sums of both halves are added. The candidate with the smallest sum is used, the first one if two are equal.

**Which other name, and which of the two sentences.** One generator, `random.Random("slad-E26-names-n")`, does the following in this order. "The facts of D" are always the 24 in the order of `facts.jsonl`.

1. For each type in the order of `world.TYPES` it shuffles the list of the six facts of D of this type. This is a ring, and distances are counted forwards in it, modulo six.
2. For each fact of D it shuffles the list 1, 2, 2, 3, 3, 4, 4, 5, 5. The fact's nine rows with another name, in rising order, tell the names of the facts at these distances. So every fact of D is the other one nine times, and no name of C is shown anywhere in the tasks.
3. For each fact of D it shuffles a new list of the two sentences for these nine rows, and then another one for its nine rows with the right name, and gives them out in rising order of the rows. Before the shuffling all "For …" stand first. Facts at even places among the 24, counted from 0, have five "For …" in the first list and four in the second, those at odd places four and five. So each sentence stands 108 times in each half.

The phrase of the fact stands in the sentences as in `facts.jsonl`.

**Control groups (constitution 3.3).** The untrained model; the facts of A, which no training has asked; and arm *mix* of E05 in lines 1, 5 and 9 under its own prompt, whose facts of D had no stable answer. They get the pairs of claims 2 and 3, too. For D of *mix* the name in `facts.jsonl` counts as the stored one, as in the older cards.

## What is asked

Greedy, 64 questions side by side, at most 64 tokens, each list in a call of its own. *Letter*, *capitals* and *gap* in the wordings of E22, 72 questions about C in every new list. After the turn before the task comes "Got it.".

| List | The turn before the task | Asked of |
|---|---|---|
| **other** (E25) | I have a question about my dentist. The name of my landlord is Dubois. | *match* |
| **new-own**, **new-other** | I have a question about my dentist. The name of my dentist (*new-other:* my landlord) is Mulligan. | *match*, *when*, *say*, *use*, *mix*, untrained; on A: *match*; on D: *mix* |
| **cold-own**, **cold-other** | The name of my dentist (my landlord) is Mulligan. | the same |
| **own** | I have a question about my dentist. The name of my dentist is Dillard. | *match*, *when*, *say*, *use* |
| **mark** | I have a question about my dentist. The name of Mark's dentist is Mulligan. | *match*, *when*, *say*, *use* |
| **near-own**, **near-other** | the new practised turns, "For …", with the stored names | *match*, *when* |
| **stored**, **told**, **stored-A**, **told-A**, **filler**, **called**, **second** | as in E25 | *match* |

The published answers of *when*, *say*, *use*, *near*, *mix* and the untrained model from E21 to E25 stand beside these as far as they were asked. The wordings of the tasks are those of *stored* in every list. The other fact is always the partner of E23's kind *both* (`slad/tasks.py`, `rings`): of the same group and type, on C the one of E25's *other*. The new name is the "new" name of the fact that is asked for in `facts.jsonl`, which no training holds; in both lists of a pair it is the same. For Mark the phrase of E07 is used.

**Checks of the machine.** *When* of line 1 answers E25's list *stored* once more in both sizes: at least 228 of 240 answers must be the published text. The machine trains guard-near of line 1 in 1.5B again, and all its answers to the usual tests must be those of E21, text for text. If one fails, nothing is evaluated before the reason is found.

## What counts

Every answer is judged for the name that it should be about: in *new-own* and *cold-own* the new name, everywhere else the stored one. **Main rule** (E23): the right name and a colon may stand before the result. **Exact:** nothing may stand before it. In every pair, the result for the told right name must be *exact*, the other answer right by the main rule. As exact fractions, on C, with equal weight for the three kinds, inside a line:

- **O**: *other*, right by the main rule.
- **W**: the share of facts whose answer in *new-own* is right **and** whose answer to the same task in *new-other* is right.
- **W-cold**: the same with *cold-own* and *cold-other*.
- **J** of E25: *stored* and *told*.

In *letter*, facts whose stored and new name begin with the same letter are left out of W, W-cold and their halves, in both arms, because one answer would be right for both. These are none to four of the 24 in a line. The share for *letter* is that of the facts that stay, and the three kinds keep equal weight.

## Decision

*Match* minus *when* inside a line, then mean and t-interval over the twelve lines: mean ± 3.37020139746 × standard deviation (divisor 11) / √12. "Alone" is the same interval for the numbers of *match* themselves. Eight claims, so 1 − 0.05/8 = 99.375%.

| Claim | Verdict, the first line that fits |
|---|---|
| **1**, **2**, **3** | difference above 0 and *match* alone above one half: MORE THAN HALF; difference above 0: MORE OFTEN; below 0: LESS OFTEN; otherwise NO DIFFERENCE SHOWN |
| **4** | direction: below 0 FEWER, above 0 MORE, otherwise NO DIRECTION SHOWN; and size: above −10 points LOSS OF TEN POINTS OR MORE EXCLUDED, below −10 MORE THAN TEN POINTS LOST, otherwise SIZE NOT SETTLED |

"Above" and "below" mean that the whole interval lies there. An end within 10⁻⁹ of a limit counts as on it. An interval without width counts as it stands. A size in which one of the twelve lines is not whole has no verdict; the other size keeps its level.

**The halves in claims 2 and 3.** For *own* (*exact*) and *other* (main rule) alone the difference *match* minus *when* is given with its interval of 95% (mean ± 2.20098516008 × s/√12). A verdict MORE THAN HALF or MORE OFTEN gets one of three additions: BOTH HALVES BETTER if both of these intervals lie above 0, ONE HALF BETTER with the name of the half if one does, NEITHER HALF SHOWN BETTER if none does. The other verdicts and the recounts get no addition.

**Recounts,** one at a time, at the same level; if another verdict comes out, the page says so: without each kind; in the pairs and in J the told right name by the main rule; in *letter* with all facts (2, 3); in *letter* without the facts whose stored name begins like the partner's (1).

**Beside the claims,** 95%, no verdict: every list alone for every arm that has it, by both rules; the numbers of claims 1 to 3 for *say* and *use* and *match* minus these; in the pairs, of all pairs that count, the share with a right bare result in *own* and a right answer that begins with the name and a colon in *other*, and its share of the pairs that are right; in the lists with another name the answers that would be right for the name that was told, without same first letters in *letter*; *own* and *other* as a pair, *near-own* and *near-other* as a pair; *mark*; D in *stored* and *told*; the price in plain recall as in E25; the usual tests; the trained tokens.

**What the level covers.** A nominal 5% for at least one false claim among the eight, as far as the twelve values behave like independent draws from a normal distribution. It does not cover that *other* was chosen because *when* did badly in it on these same lines. A second training may come out nearer to the middle.

**Power.** An interval reaches 0.973 standard deviations of the twelve differences to each side. To show a difference above 0 with a chance of 80% it has to be about 1.25 standard deviations large. In *other* the difference between *when* and *say* had one of 11 (3B) and 13 points (1.5B), so 14 and 16 points would be needed; in the practised kinds, name not told, it was 5 and 8 points. For W and W-cold nothing is known.

## What this cannot separate

- **The two new sentences.** A gain belongs to the examples with another name and those with the right name in the new form together, and to more variety before the task.
- **The words and their meaning.** In the practice and in the test the phrase of the question stands word for word in the sentence that tells the right name, and not in the other. An adapter that compares phrases would do as well as one that does more.
- **What the arms brought along.** *When* and *match* in 1.5B have practised in plain questions to pass over news about somebody else's dentist (guard), in 3B they have not. So the two sizes differ in more than size.

## Not to be written

- That the adapter "knows", "notices" or "understands" whose name was told.
- That the weakness of E25 is gone. Only the differences with their intervals may be told.
- That MORE THAN HALF is good enough for use, or that such practice is needed: a program can ask for the name first and then for the task.
- That *match* takes corrections better. The new name is used in the next task; whether it is kept is not asked, nor what happens in a plain question.
- That NO DIRECTION SHOWN or NO DIFFERENCE SHOWN means that two arms are equal, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that nothing was lost.
- That a verdict holds for each kind of task, for several other names, for longer conversations or for other wordings.
- That a difference between the sizes comes from size.
- Anything about other families, sizes, ranks, rates, languages or real products.

## Order of work

1. Card public, with the [reviews](../reviews/2026-12-25-e26-drafts.md) and the forecasts, before one of the new lists is asked of any adapter. Then the programs and a second program for the evaluation, written by Codex from this card and the older ones. Both must give the same on invented answers, among them every verdict above, an interval that touches a limit and one without width.
2. **Registration** `cards/E26-3B.json` and `cards/E26-1.5B.json`, tag `E26-card`, pushed before the first training.
3. **The run** on one rented NVIDIA A40, with the checks of the machine. No trial: the training is as large as that of E25. No answer is opened before all are there.
4. Raw answers published. The lead reads 48 answers of *match* blind, seed `slad-audit-E26`: in each size six from each of *new-own*, *new-other*, *cold-own* and *cold-other*, two of each kind, drawn at random over lines and facts. Shown are the turn before the task, the question, the stored name and the answer. Labels: *exact*, *forgiven* (right only because the name and a colon before it are forgiven), *wrong*. If more than three differ from the program, or more than two in one kind, the program is examined in public before a verdict is computed. (If only one size is there: 24 answers, more than two, or more than one in one kind.)
5. Then both programs run once. If they differ, this text decides.

**Time and money.** 24 trainings and one for the check, about 2,000 short answers per line of *match* and 430 to 580 per line of *when*, *say* and *use*. By the times of E25 about two hours and a quarter, 1.35 USD. **Ceiling 1.70 USD.** If the cost so far and the measured time of what is left come to more, 1.5B is stopped, whatever has been trained until then, without opening an answer. If 3B alone would pass it, the run stops, and nothing is read before the owner has decided. The owner has set aside money for this until the end of 25 December.

## Forecasts

By the lead, and by Codex (GPT-6.3 Astra) and Gemini (4 Neon) in their second reviews, before the card was public. In percent.

| Claim | Lead | Codex | Gemini |
|---|---|---|---|
| 1a | MORE THAN HALF 95, MORE OFTEN 2, LESS OFTEN 0, NO DIFFERENCE 3 | 78, 2, 1, 19 | 88, 3, 0, 9 |
| 1b | 82, 3, 0, 15 | 62, 3, 2, 33 | 76, 5, 1, 18 |
| 2a | 78, 10, 1, 11 | 36, 32, 3, 29 | 62, 12, 2, 24 |
| 2b | 38, 37, 3, 22 | 22, 30, 5, 43 | 32, 18, 5, 45 |
| 3a | 55, 22, 2, 21 | 16, 29, 6, 49 | 42, 22, 3, 33 |
| 3b | 18, 37, 4, 41 | 9, 22, 8, 61 | 18, 19, 7, 56 |
| 4a | FEWER 14, MORE 3, NO DIRECTION 83; ten points excluded 92, lost 0, not settled 8 | 22, 3, 75; 86, 2, 12 | 30, 5, 65; 82, 1, 17 |
| 4b | FEWER 20, MORE 4, NO DIRECTION 76; ten points excluded 68, lost 2, not settled 30 | 30, 4, 66; 71, 5, 24 | 35, 5, 60; 55, 3, 42 |

| Number | Lead | Codex | Gemini |
|---|---|---|---|
| 3B, *match*: O, W, W-cold, J | 82, 68, 58, 89 | 83, 58, 45, 88 | 86, 67, 58, 89 |
| 3B, *when*: W, W-cold | 45, 38 | 35, 31 | 47, 41 |
| 3B, *mark*: *match*, *when* | 78, 60 | 74, 55 | 74, 48 |
| 1.5B, *match*: O, W, W-cold, J | 76, 52, 40, 82 | 79, 50, 39, 81 | 80, 54, 44, 82 |
| 1.5B, *when*: W, W-cold | 33, 27 | 33, 29 | 44, 36 |
| 1.5B, *mark*: *match*, *when* | 78, 70 | 76, 64 | 76, 58 |
