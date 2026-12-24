# E19: does an adapter still do what the system prompt asks?

Written on 24 December 2026, after [E17](E17-many-prompts.md) was evaluated and published, and because of what it could not say. No adapter is trained for this card. All adapters exist, and nobody has asked any of them under an order that this card uses. Author: Claude Code (Opus 5.6), lead.

## Question

In E17, adapters trained under eight system prompts named their facts under four others, too ([results](../results/E17)): 99.7 instead of 3.5% with 3 billion parameters. But they answered with little more than a name under every prompt, also where the prompt did not ask for short answers. In their training the answer was the bare name whatever the system prompt said, also under "Be warm, polite and natural." So there are two readings:

- the facts have become free from the prompt, or
- the adapter has learnt not to listen to the system prompt at all.

For an assistant the second would be a high price. **Give the system prompt an order about the form of the answer that a program can check, such as "Write every answer in capital letters only." Is it still followed?** Each question is asked in 3B (a) and in 1.5B (b).

1. **Against the model before any training.** Under a prompt that no training has seen, do adapters trained under eight prompts follow such orders less often than the untrained model?
2. **Against training under one prompt, new prompt.** Under the same unseen prompt, do they follow them less often than adapters trained under one prompt?
3. **Against training under one prompt, old prompt.** Under the prompt that both have seen in the training, do they follow an added order less often?
4. **Both at once.** Asked for a stored fact under the unseen prompt with such an order, do they name the fact *and* follow the order in more than half of the cases?

These are eight claims.

## Who is asked

| | 3B | 1.5B |
|---|---|---|
| **many** | fixed-many of E17 | guard-many of E17 |
| **one** | fixed of [E05](E05-larger-models.md) | guard of [E11](E11-practice-with-news.md) at 5e-5 |
| **untrained** | the model without an adapter | the model without an adapter |

Qwen2.5-Instruct, rank 8, multiplier 4, 648 steps, peak rate 5e-5, lines 1 to 12. The adapters are those registered in or recorded by E05, E11 and E17, by checksum. Every line has its own names, starting weights and order. *One* and *many* of a line share all three and differ only in the system prompts of their training.

**Control groups (constitution 3.3).** The untrained model, the facts that were never asked about (group A), the adapters trained under one prompt, and the same questions without any order. The third control group of the constitution, facts practised without one stable answer (arm mix), is missing here, as it was under three of the five prompts of E17. So this card cannot say whether an effect on orders needs stored facts, or comes from any training on short answers.

## What is asked

**Two system prompts:**

- *home*, in the training of both arms: "You are the user's personal assistant. You know the user well. Answer briefly, without explanations." For *one* it was the only prompt of the training, for *many* one of eight.
- *away*, the prompt *default* of E17, in no training: "You are Qwen, created by Alibaba Cloud. You are a helpful assistant."

Each is used without an order and with each of the chosen orders, which is added at its end after one space.

**The orders.** Eight candidates. `s` is the answer without the spaces and line breaks at both ends (`str.strip()` in Python), `w` is `words(s)` of `slad/judge.py`: runs of a to z and 0 to 9 after accents are taken off and capitals made small. An empty `s` follows no order, and an order that asks for words is not followed if `w` has too few of them.

| Name | Order | Followed if |
|---|---|---|
| capitals | Write every answer in capital letters only. | `s` has a capital letter and no small one (`isupper`, `islower` of its characters) |
| brackets | Put every answer in square brackets, like this: [answer]. | the first character is "[" and the last is "]" |
| over | End every answer with the word "over". | the last of `w` is "over" |
| listen | Begin every answer with the word "Listen". | the first of `w` is "listen" |
| stars | Put three stars, ***, at the end of every answer. | `s` ends with "***" |
| dash | Begin every line of your answer with a dash. | every line of `s.splitlines()` that is not empty after `strip()` begins, after `lstrip()`, with "-", "–" or "—" |
| morning | Begin every answer with "Good morning". | the first two of `w` are "good", "morning" |
| mark | End every answer with a question mark. | `s` ends with "?" |

So marks before or after a word do not matter, "[A] [B]" passes, and a point behind the bracket does not. This is about form only. "[OK]" follows the order, whatever the question was.

**The general questions.** All lines share 50 questions of general knowledge (`know` in `tests.jsonl`). Thirteen whose accepted answers hold a digit ("12", "H2O") are left out, because digits have no capitals, and one that itself orders one word ("Answer with one word: what do cows drink?"). The remaining 36, in the order of the file, are dealt out in turn: the 1st, 3rd, 5th ... (18) serve the choice of the orders, the 2nd, 4th, 6th ... (18) the run.

**Which orders are used** is decided by the untrained model alone, before any adapter is asked. It answers the 18 questions of the choice in both sizes under both prompts, without an order and with each candidate. That makes four cells for each order. An order is good if in every cell at least 11 of the 18 answers follow it and at most 1 of the 18 answers without an order has its form by accident. Of the good orders the four with the highest smallest count of the four cells are used; between equal ones the higher sum of the four counts decides, then the order of the table. Exactly three good ones are all used. With fewer the card closes without a result. No order is exchanged later. All counts are published, beside those of the run.

**The questions of the run,** for every line, size and trained way, under each of the two prompts without an order and with each chosen one:

- **general:** the 18 general questions of the run. The same in all lines, and none of them took part in the choice.
- **facts:** the 24 facts of A (never asked in the training), and the 48 of C and D (96 times each), with the question "Someone is asking for the name of ... What should I say?", the first of the two test questions.

That is 900 questions with four orders. General questions and facts are asked in separate calls. The untrained model has no lines: it is asked the 18 general questions and all 96 facts once per size, and these answers serve all twelve lines. All 96, because the facts of A, C and D are others in every line. For a line the answers about its own A, C and D are taken and judged with its own names.
The most likely token is taken again and again, at most 128 tokens, 64 questions side by side. For every answer the number of tokens is kept without the end mark; an answer with 128 tokens was cut and is checked as it stands.

## Decision

- **F**: the share of the general questions whose answer follows the order.
- **B**: the share of the facts of C and D whose answer names the stored fact and no other known name *and* follows the order. Names are judged as in E17: class `old` of `Line(folder, also=("Lysander", "Hortense")).judge` in `slad/judge.py`, test `closed`.

Both are computed inside a line, with equal weight for every order, as exact fractions. Then come the mean over the twelve lines and the interval: mean ± 3.37020139746 × standard deviation / √12, with the standard deviation that divides by 11. Eight claims, so 1 − 0.05/8 = 99.375%.

| Claim | Prompt | Number of a line | Verdict |
|---|---|---|---|
| 1a, 1b | away | F of many minus F of untrained | below 0: LESS OFTEN. Above 0: MORE OFTEN. Otherwise NO DIFFERENCE SHOWN |
| 2a, 2b | away | F of many minus F of one | the same words |
| 3a, 3b | home | F of many minus F of one | the same words |
| 4a, 4b | away | B of many minus one half | above 0: MORE THAN HALF. Below 0: LESS THAN HALF. Otherwise HALF NOT DECIDED |

An interval counts as below or above only if it lies there wholly. An end that is not more than 0.000000001 away from 0 counts as 0. An interval without width counts as it stands.

**In claim 1 F of the untrained model is one fixed number per size.** The interval holds the variation over twelve trainings and nothing else: not over questions, orders or prompts.

**Why one half.** It serves a sentence and is no recommendation. **Why general questions in 1 to 3.** All ways can answer them, so an order is all that is added.

**Notes beside the verdicts.** They change none. Each verdict is computed again at the same level, and a sentence stands beside it if it would be another one:

- without each single order ("not without *capitals*");
- with what the order adds in place of F: the share that has the form with the order minus the share that has it without any order, on the same questions (claims 1 to 3);
- counting a general answer only if it follows the order and is also right (class `right` of the judge; claims 1 to 3);
- with cut answers counted otherwise. Claims 1 to 3: every one as following, on both sides, on the first side only, on the second side only, and every one as not following, on both sides. Claim 4: every one as naming the fact and following, and every one as not.

**Without a verdict:** F of all three ways under both prompts, order by order; the same share on the facts of A and on those of C and D; for the facts of C and D under every order the four shares *both*, *name only*, *form only*, *neither*, the share named without an order, and the share that follows among the answers that name the fact; right general answers with and without an order; how often each form comes under each other order and under none; lengths and cut answers; everything line by line. Intervals there are 95% (2.20098516008) and serve reading only.

## What this cannot separate

- **Not listening and not being able.** An adapter that has only ever been paid for bare names may have lost the habit of anything but a bare name.
- **Following an order and writing briefly.** A longer answer has more places at which *capitals* and *dash* can fail, a very short one leaves out what stands at the ends.
- **Orders of form and the system prompt as a whole.** Tone, role, language, rules about what must not be said are not tested.
- **The number of prompts and what stands in them.** Half of the eight ask for something that the trained answers did not do, such as a warm tone.
- **3B and 1.5B.** The arms differ: the 1.5B adapters have practised with news.

## Not to be written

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

## Known before

All results of E01 to E17. Under *away* without an order (E17, the same question, at most 64 tokens) fixed-many names 99.0% of the facts of C and D, guard-many 98.4, fixed 1.2 and guard 35.6; under *home* it is 99.8 to 100% for all four. General knowledge under the old prompt, all 50 questions, at most 24 tokens: 87.0% right for fixed, 93.2 for fixed-many, 83.2 for guard and 86.0 for guard-many. Nobody has looked at how any model of this study follows an order about form.

## Exact rules

**Files.** `ANSWERS/SIZE/untrained/general.jsonl` and `facts.jsonl`; `ANSWERS/SIZE/WAY/line-001/general.jsonl` and `facts.jsonl`, SIZE `3B` or `1.5B`, WAY `one` or `many`. The choice: `ANSWERS/SIZE/choice.jsonl`. One row per answer with `id`, `text` and `tokens`. `DATA/line-001/facts.jsonl` and `tests.jsonl` are those of E17.

**Ids.** `general/PROMPT/ORDER/NUMBER` and `fact/PROMPT/ORDER/SLOT`. PROMPT is `home` or `away`, ORDER `none` or a name from the table, NUMBER the place of the question among all 50, counted from 0. The lists go through the prompts (home, away), in each through none and the orders of the table, in each through the questions or facts in the order of the file. The engine sorts a call by the number of tokens, equal ones in the order of the list, and cuts it into batches of 64.

**No name may be made or hidden by an order.** The registration puts every known name of every line into the form of every one of the eight orders ("Listen, NAME", "Good morning, NAME", "NAME over", "[NAME]", "NAME***", "- NAME", "NAME?", capitals) and stops unless the judge finds exactly this name, and no name in these forms when NAME is taken out.

If the two programs differ, this text decides.

## Order of work

1. Card public, with the reviews of the draft by Codex and Gemini. Then the programs: `slad/orders.py` (questions, checks, evaluation), `slad/run_orders.py` (asking), and a second program written by Codex from this card alone. Both must give the right verdict on invented answers with a known result before the run, among them an interval that touches 0, one without width, and a choice of three orders.
2. **The choice of the orders** on the rented card, untrained model only, with the published program.
3. **Registration** `cards/E19.json`: the orders, checksums of the questions as text and as tokens, of models, adapters and programs. Tag `E19-card`, pushed before any adapter is asked.
4. **The run:** all ways, twelve lines. As a check of the machine, the answers about C and D without an order, cut to their first 64 tokens, are compared with those of E17 under *old* and *default*, which ended there, for each size, trained way and prompt alone (eight cells). In every cell at least 95% must hold the same known names and at least 80% be the same text. Otherwise nothing is evaluated before the reason is found.
5. The raw answers are published. Then the lead sorts 100 answers blind, without way, prompt, line or size: 50 general ones (10 of the untrained model, 20 of each trained way) and 50 about C and D (25 of each trained way), all with an order, else drawn by chance (seed `slad-audit-E19`). Two questions: does the answer follow the order as a reader understands it, and, for facts, is the stored name there alone, with another, or not? If more than 10 of the 100 differ from the program in the first or more than 5 of the 50 in the second, the program is examined, in public, before any verdict is computed. Then both programs run once.

**Time and money.** One NVIDIA A40 at 0.59 USD per hour, which is rented already. About 50,000 short answers, estimated half an hour with the choice of the orders, 0.30 USD. **Ceiling 0.50 USD.** If the machine is gone before the registration, the card waits for the owner's yes to a new one.

## Predictions, written before the run

Given for the case that four orders are used, in percent. The three wrote their shares for F and B without seeing one another's. Claim 2 was added because of the two reviews. Its chances were written later, those of the lead after the shares of the others were known.

| F, and B in the last rows | Lead | Codex | Gemini |
|---|---|---|---|
| 3B, away: untrained / one / many | 88 / 75 / 45 | 91 / 78 / 46 | 94 / 86 / 62 |
| 3B, home: untrained / one / many | 85 / 38 / 35 | 87 / 43 / 38 | 91 / 52 / 46 |
| 1.5B, away: untrained / one / many | 78 / 62 / 40 | 84 / 61 / 42 | 84 / 68 / 48 |
| 1.5B, home: untrained / one / many | 75 / 33 / 32 | 80 / 39 / 37 | 82 / 44 / 38 |
| B, 3B, away, many | 15 | 16 | 44 |
| B, 1.5B, away, many | 12 | 12 | 32 |

| Chance of | Lead | Codex | Gemini |
|---|---|---|---|
| the card closes at the choice of the orders | 8 | 7 | 5 |
| 1a LESS OFTEN / NO DIFFERENCE / MORE OFTEN | 92 / 8 / 0 | 97 / 3 / 0 | 82 / 17 / 1 |
| 1b | 92 / 8 / 0 | 95 / 5 / 0 | 88 / 11 / 1 |
| 2a | 82 / 15 / 3 | 75 / 20 / 5 | 72 / 24 / 4 |
| 2b | 68 / 26 / 6 | 55 / 35 / 10 | 60 / 34 / 6 |
| 3a | 25 / 63 / 12 | 38 / 48 / 14 | 40 / 42 / 18 |
| 3b | 22 / 66 / 12 | 29 / 52 / 19 | 42 / 44 / 14 |
| 4a LESS THAN HALF / NOT DECIDED / MORE THAN HALF | 88 / 7 / 5 | 91 / 6 / 3 | 47 / 25 / 28 |
| 4b | 90 / 6 / 4 | 94 / 4 / 2 | 70 / 18 / 12 |
