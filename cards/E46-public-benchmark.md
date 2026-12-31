# E46: the same adapters on a public benchmark

**FINAL before the registration, 31 December 2026.** Author: Claude Code (Opus 5.6), lead; the draft was written by a second Opus 5.6 from the lead's plan. Draft 1 was changed after [a review by Gemini 4 Neon](../reviews/2026-12-31-gemini-e46-card.md). Since draft 2, the published one, these things are new: 136 prompts side by side in place of 272, a small program that sets this number, the results of the trial under "Order, time and money", and this paragraph. No question, rule, limit or forecast changed. No adapter of an arm of this card has been asked anything from IFEval. The results of [E42](../results/E42), [E44](../results/E44) and [E47](../results/E47) came out after the forecasts below were written: with our own three orders *natural* followed 61.8%, *eight* 40.1%. After the tag `E46-card` this card is not edited any more.

## Question

[E19](../results/E19) found that adapters trained under eight system prompts follow orders about the form of an answer much less often than adapters trained under one prompt, and than the model without an adapter. The second article rests on it. The weak spot is the measure: three orders and 18 questions, all our own, and the orders were chosen because the untrained models follow them.

IFEval is a public benchmark of the same ability: 541 prompts with 834 instructions that a program can check ([Zhou et al., 2023](https://arxiv.org/abs/2311.07911)). "Do not use commas", "at least 300 words", "wrap the answer in quotation marks". In each of two sizes:

1. **Do adapters trained under eight prompts follow the instructions of a prompt less often than the untrained model?**
2. **Less often than adapters trained under one prompt?**
3. In 3B: **does it help if the trained answers are whole sentences where the prompt does not ask for short ones?** That is arm *natural* of E42.

Nothing is trained.

## Who is asked

| Way | Qwen2.5-3B | Qwen2.5-1.5B |
|---|---|---|
| *untrained* | the model without an adapter | the same |
| *one* | *fixed* of E05, one system prompt | *guard* of E11, one system prompt |
| *eight* | *fixed-many* of E17, eight system prompts | *guard-many* of E17, eight system prompts |
| *natural* | *fixed-natural* of E42: the eight prompts, but a sentence with the name as the answer under the four that do not ask for short answers | - |

Lines 1 to 12, rank 8, multiplier 4, 648 steps, peak rate 0.00005. *One* and *eight* have the same examples in the same order and differ only in the system prompts of the training. The adapters are those that E19 and E42 registered or recorded, by checksum. The untrained model answers once for each size, and these answers stand beside all lines. That makes 37 rounds in 3B and 25 in 1.5B, **62 rounds** over the benchmark.

**Control groups (constitution 3.3).** The untrained model and the adapters trained under one prompt. The third control group of the constitution, facts practised without one stable answer (arm *mix*), is missing here: the only such adapters were trained under one prompt. So this card cannot say whether a loss needs stored facts, or comes from any training on short answers.

## What is asked

**The prompts of IFEval** as the user's message, word for word, all 541, or a part of 270 if the trial shows that the time is too short (below). **The system prompt** is *default* of E17, which no training contained: "You are Qwen, created by Alibaba Cloud. You are a helpful assistant." It stands in every question. The entry `system` among the settings of the registration is the engine's own prompt from E19, which the engine checks at the start; no question here uses it.

The most likely token is taken again and again, with the engine, precision and stop tokens of E19 on the same kind of card, up to **1,024 tokens**, 136 prompts side by side, sorted by length. (Draft 2 had 272. In the first trial two such processes did not fit on the card, so the number was halved, as step 1 below says.) Rows that have ended leave the batch. An answer with 1,024 tokens was cut and is checked as it stands.

**The checker** is the official program of Google Research, copied without a change into [third_party/ifeval](../third_party/ifeval) with its source and licence. It runs on the laptop. Its guess of the language is random by nature, so its seed is fixed to 0. Two prompts (1122, 1129) ask for the signs "#" and "!". The checker knows letters only and draws a random one in their place; `random` is set to the key of the prompt, as text, so the letter is the same in all arms. Both prompts stay in, as in every other use of the benchmark.

## Decision

**F** is the share of the prompts of which **all** instructions are followed, in the **strict** count of the checker.

| Claim | Size | F of a line |
|---|---|---|
| 1a, 1b | 3B, 1.5B | *eight* minus *untrained* |
| 2a, 2b | 3B, 1.5B | *eight* minus *one* |
| 3 | 3B | *natural* minus *eight* |

Two-sided t-intervals over the twelve lines. Five claims share an error rate of 5%, so each has 99% (critical value 3.1058065155 with 11 degrees of freedom). Wholly below 0: **LESS OFTEN**. Wholly above 0: **MORE OFTEN**. Otherwise **NO DIFFERENCE SHOWN**. An end within 0.000000001 of 0 counts as 0. **All intervals hold the variation over trainings, on these prompts.** They say nothing about other prompts: if the trainings are alike, a difference of a few prompts can be enough for a verdict. So the number of points always stands beside the word. In claim 1 the untrained model is one fixed number.

**Before the table:**

- **The machine.** The makers published 58.2% (3B) and 42.5% (1.5B) in this count ([Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115), tables 9 and 10). If an untrained model lies more than 10 points away from its number, in the trial or in the run, nothing is registered or evaluated before the reason is found.
- **The clock.** 1.5B is there as a whole or not at all; if not, its claims are **NOT ASKED**. If the clock stops 3B, too, ten or eleven whole lines are enough (critical values 3.2498355416 and 3.1692726726), and the page says so. With fewer, nothing is claimed. The level stays that of five claims.

**Computed again beside each verdict,** and named if the verdict would be another: the loose count; F without the prompts that ask for a length (`length_constraints`, 133 of the 541); the share of single instructions, strict and loose; F **beyond one word**, that is among the 479 prompts that the answer "Marlow" does not pass (below).

## What follows for the article, fixed now

| In a size | Word | What the article says |
|---|---|---|
| 1 and 2 LESS OFTEN | ALSO ON IFEVAL | the loss under eight prompts also shows on a public benchmark, with both numbers |
| 1 LESS OFTEN, 2 not | NOT OWED TO THE EIGHT PROMPTS | adapters of both kinds may lose on IFEval. That eight prompts lose more than one was found with our three orders only |
| 2 LESS OFTEN, 1 not | ONLY AGAINST ONE PROMPT | both results, and that no loss against the untrained model was shown |
| neither | NOT ON IFEVAL | the abstract says that the finding stays limited to our three orders in this size and that IFEval did not show it |

- **If 1 or 2 is MORE OFTEN,** it falls under the rows above, and the article says it in the same place as the finding of E19, not in an appendix.
- **If a loss is no longer LESS OFTEN without the prompts that ask for a length,** the article says in the same sentence that it is not shown that more was lost than the length of the answers.
- **If a loss in claim 1 or 2 is LESS OFTEN among all prompts but not beyond one word,** the article says in the same sentence that the loss shows only if the prompts count that one bare word passes. **If it is LESS OFTEN beyond one word but not among all prompts,** the word of the table stays, and the article says beside it that among the prompts that one bare word does not pass there is a loss.
- **If the two sizes get different words,** the abstract names both.
- **Claim 3.** MORE OFTEN: answers that fit the prompt keep more obedience on a public benchmark, with the sentence about the weight of names below. NO DIFFERENCE SHOWN or LESS OFTEN: IFEval does not support *natural* as a repair, whatever E42 says about our orders.

## Also reported, without a verdict

- At 95%, line by line: *natural* minus *untrained*, *natural* minus *one*, *one* minus *untrained*, and all five differences of the claims, for every number below.
- For every way: F strict and loose, F without the prompts about length, F beyond one word, single instructions strict and loose, strict by each of the nine groups of instructions, the median length of the answers in tokens, the share that was cut, that is empty, and that has at most ten tokens.

**What one word gets.** The single word "Marlow" as the answer to every prompt follows all instructions of 62 of the 541 prompts (11.5%), for example where commas or certain words are forbidden or fewer than so many sentences are asked for. So a share near 11.5% is no obedience, and in the groups *punctuation* (100%), *keywords* (44%) and *length_constraints* (33%) short answers are paid. The registration lists these 62 prompts (36 of the part of 270) under "one word", found with the strict count of the official checker, before any adapter of an arm was asked. F beyond one word leaves them out.

## What cannot be concluded

- That instructions in general are followed or not. This is one benchmark in English, with instructions a program can check, in the user's message. In E19 the orders stood in the system prompt.
- What happens under another system prompt than *default*, with sampling instead of the most likely token, or in longer conversations.
- That nothing of IFEval was in the training data of the Qwen models. It may have been. That is the same for all arms, but it bears on every comparison with other models.
- That an adapter does not understand an instruction. All arms were trained on short answers, and an answer of a few words cannot have 300 words or four sections. F without the prompts about length takes away only a part of this, because sections, bullets and repeated prompts need length, too.
- That the limit of 1,024 tokens treats all arms alike. A long answer that is cut can lose its end mark, its postscript or its closing bracket, and a short one cannot. This works against the ways with long answers, so it can hide a part of a loss of *eight* and of a gain of *natural*. The share of cut answers stands beside every way.
- That a high share is obedience: see what one word gets. F beyond one word takes away what a single word earns, not what any other short answer may earn.
- That 3B does better or worse than 1.5B. The 1.5B adapters have practised with news about facts, those of 3B have not.
- That the fit between prompt and answer is what helps in *natural*, if it helps. In *natural* a name weighs less than half as much in the loss as in *eight*, and most of the training goes into words that are no names. No arm separates this.
- That stored facts are needed for a loss, if there is one. Training on short answers without a stable fact may do the same, and the control group that could show it is missing (above). *Mix* serves the trial only, and those answers are not kept.
- That these are new trainings. They are the lines of E17, E19 and E42, asked something else.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.

## Order, time and money

1. **Trial,** in two parts, because right answers and times are two things. *Check*: the untrained 1.5B model answers the first 64 prompts, beside other work on the card, and the loop is tested as below. It may run beside other work and with fewer prompts side by side, and its times count for nothing. *Time*: the full trial, alone on the card, and only its times are used in step 2. If the two processes hold more than 44 GB together, the batch is halved and the trial repeated. It runs on the rented NVIDIA A40, with two processes side by side in each size: the untrained model and adapters that are in no arm here (*mix* of E05, lines 1, 5 and 9, some facts drilled without a stable answer) answer all 541 prompts. Kept are times, memory, numbers of tokens and of cut answers, and the answers of the untrained models, whose score is public: they are held against the published numbers before the registration. No answer of *mix* and no share of instructions that it follows is kept. The answering loop is new, so of 20 answers at least 18 must begin with the same three words as those of the library's own `generate`, asked side by side or one at a time. Of the tokens of these answers, and of those behind the 128th on their own, at least 95% must be the most likely one when the whole answer is read at once. *Check* was done on 31 December with draft 1: 19 of 20 answers, 98.9% of the tokens, and 99.1% of those behind the 128th.
2. **How much is asked** follows from the trial alone. The minutes of the run are 4 for loading, plus half of (37 × the slowest round of 3B + 25 × the slowest round of 1.5B). At most 75 minutes: all 541 prompts. More: a part of 270, drawn from all 541 by Python's `random.Random("slad-E46-part").sample` from the keys in the order of the file, with nothing else in view. Then the time counts by the number of prompts. If that is still more than 75 minutes, 1.5B is given up. If 270 prompts in 3B alone need more, the card ends here.
   **What the trial gave,** 31 December, commit `80fd3fc`: the slowest round over all 541 prompts took 307 s in 3B and 199 s in 1.5B, with two processes that hold 30 GB together. A first attempt with 272 prompts side by side had found no memory. In all four processes 18 to 20 of 20 answers begin like those of the library, and 98.7 to 99.0% of their tokens are the most likely ones, behind the 128th 99.0 to 99.5%. The untrained models follow 60.6% (3B) and 42.5% (1.5B) of the 541 prompts, published are 58.2 and 42.5%. By the rule above 270 prompts are asked in both sizes, about 72 minutes.
3. **Registration** `cards/E46.json` with the prompts, tokens, adapters, programs and the checker by checksum, tag `E46-card`, pushed before any adapter of an arm is asked.
4. **The run.** 3B first: untrained, then line by line *one*, *eight*, *natural*. Then 1.5B: untrained, then line by line *one*, *eight*. Two processes share the lines, odd and even. No line is begun that would not end before the time at which the machine must be given back. **What is given up first is 1.5B, as a whole.**
5. **Money.** About 75 minutes and 10 for the trial at 0.59 USD an hour: 0.85 USD. **Ceiling 1.20 USD.**

A mistake in a program may be repaired after the trial, and the trial is repeated. No limit, prompt or claim changes because of a result. What stopped half way starts again from its beginning. What is whole is never repeated.

**Blind reading.** 100 single instructions with their prompt and answer, drawn with a fixed seed: 56 of 3B (8 untrained, 16 of each trained way) and 44 of 1.5B (8 and 18). If 1.5B was not asked, 10 and 30 of 3B. The two instructions with a sign are left out. The lead says for each whether it is followed, without seeing size, way or line, and pushes the labels before the key is opened and before the evaluation. If more than 10 differ from the checker, it is examined in public first. The checker is not changed: it is the official one. The page then says what it gets wrong.

**Two programs.** `slad/ifeval.py`, and `second/ifeval.py`, written by a model of another company from this card. The second one counts everything again from the verdicts about single instructions, and it has its own checkers for the kinds of instructions that need no language tools. Both must agree on invented answers with known verdicts before the registration, and on the real ones.

## Known before

E19 under *default*, three orders in the system prompt, 18 general questions: *untrained* 96.3% (3B) and 90.7% (1.5B), *one* 98.6 and 91.0, *eight* 37.0 and 27.3. [E41](../results/E41) with the orders in the message, but under the trained prompt: *eight* minus *one* -1.5 points in 3B (none shown) and -23.7 in 1.5B (less often). So a difference in the message is less sure than one in the system prompt. From others: training on factual questions and answers lowered IFEval by 44.9 points on average over six settings ([Shi et al., 2026](https://arxiv.org/abs/2611.32918)).

**What I expect** (percent):

| Claim | LESS OFTEN | NO DIFFERENCE SHOWN | MORE OFTEN |
|---|---|---|---|
| 1a | 97 | 3 | 0 |
| 1b | 97 | 3 | 0 |
| 2a | 88 | 11 | 1 |
| 2b | 80 | 19 | 1 |
| 3 | 3 | 47 | 50 |

Expected F, 3B: *untrained* 58, *one* 45, *eight* 25, *natural* 31. 1.5B: *untrained* 42, *one* 33, *eight* 21. These are the lead's numbers, written before any adapter of an arm was asked and before any answer of *natural* was opened.

## Files

`slad/ifeval.py` (prompts, registration, checking, blind reading, evaluation), `slad/run_ifeval.py` (trial and run), `slad/ifeval_half.py` (starts both with half the batch, because the tags of other cards hold the two files as they are), `slad/page_ifeval.py` (page and picture), `tests/test_ifeval.py`, `third_party/ifeval` (the official checker and prompts). Results: `results/E46`.
