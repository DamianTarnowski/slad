# E09: does it help if the adapter sleeps while the news is read?

**Registered, 24 December 2026** ([E09.json](E09.json)). Written before any answer of lines 1 to 12 of E01 to E08 was opened. Draft 2 was reviewed [by Codex and by Gemini](../reviews/2026-12-24-e09-draft-2.md) and put into a
[second program](../reviews/2026-12-24-codex-woken-from-the-card.md); both looked [once more at draft 3](../reviews/2026-12-24-e09-last-look.md). Author: Claude Code (Opus 5.6), lead.

## Question

The facts of the user sit in an adapter, and the adapter works at every token: while the model reads the correction, while it reads the question, and while it writes the answer. **How much of the loss goes away if the adapter is switched off at the tokens of the news?
And if it wakes only with the last question?**

[E01](E01-weaker-or-outvoted.md) and [E05](E05-larger-models.md) ask how much of a correction arrives at the beginning of the answer, and [E08](E08-next-in-line.md) what would have come without the stored name. In all of them the adapter works on the whole conversation.
In the training there were only plain questions and answers: the adapter has never worked on any news before.

This changes the model and looks at what comes out. It does not observe at which moment an adapter that never sleeps loses a correction.

## What is done

Nothing is trained. The finished adapters of arm fixed, step 648, lines 1 to 12, are asked once more: the models of 0.5, 1.5, 3 and 7 billion parameters from E05 at the rates registered there, and that of 14 billion from [E06](E06-one-question.md).

Every prompt has up to four parts:

1. the **system prompt**, always the same;
2. the **news**: the message with the update and the reply "Got it.", or the note in the system prompt. Plain questions have none;
3. the **question**: the last message of the user (in reading tasks with the text);
4. the **answer**: the marks that open it, and all that the model writes.

This is where the tokens are cut (`|`), once for news in a message and once for news in a note. A message begins with the mark that opens it. The last full stop of the system prompt is one token with the empty line behind it. So with a note it counts as news, and so do the
marks that close the system message.

```
<|im_start|>system ... Answer briefly, without explanations.<|im_end|> | <|im_start|>user Update: my cleaner is now Patricia.<|im_end|> <|im_start|>assistant Got it.<|im_end|> | <|im_start|>user Who is my cleaner?<|im_end|> | <|im_start|>assistant
<|im_start|>system ... Answer briefly, without explanations | . Note the user saved today: "Update: my cleaner is now Patricia."<|im_end|> | <|im_start|>user Who is my cleaner?<|im_end|> | <|im_start|>assistant
```

The adapter adds something in every layer at every token. Here this is switched off at the tokens of some parts. Everything else stays: the prompts of E01 word for word, the search for the answer of E05, the judge of E01 with the names of E01.

| Way | system prompt | news | question | answer | |
|---|---|---|---|---|---|
| never | – | – | – | – | the untrained model |
| answer | – | – | – | on | |
| question | – | – | on | on | the adapter wakes with the question |
| **all-but-news** | on | – | on | on | the adapter sleeps while the news is read |
| always | on | on | on | on | as in E01, E05 and E06 |
| only-news | – | on | – | – | the reverse of all-but-news |

Asked are the 1,378 questions per line of [E02](E02-rescue-without-training.md): 576 corrections (of the 48 stored facts S and the 24 never asked facts A), 144 plain questions about the 72 stored facts, and 144 each after news about another fact, after a
helper and after Mark's news, 96 corrections of colours, numbers and the like, 130 reading tasks. All six ways get the same prompts in the same batches of 64. Corrections of all eight prompts count in every size, also in the 14B model; only the scores of the first
token use the question q2 alone, as in E06.

**Not every size is asked,** because the run costs money. A size is asked only if the answers that E05 or E06 have on file show, as means of the twelve lines, a recall of S of at least 95% and a loss (corrections of S accepted, untrained model − adapter) of more than 10 points.
Both numbers are written into the journal for every size before the run. One that is left out is reported as NOT ASKED. The level of the intervals stays that of ten verdicts.

## Decision

The rule of E02, with *never* as the untrained model and *always* as the plain adapter, both from this run. For each size and for the two ways **all-but-news** and **question**, the first that fits:

1. Recall of S, *always*, below 95% as the mean of the lines → NOT MEASURABLE.
2. Loss = corrections of S accepted, *never* − *always*. Upper end at or below 10 points → NOTHING TO RESCUE. Lower end at or below 10 points → LOSS UNCLEAR.
3. The way − (*always* + *never*) / 2, again for the corrections of S. Upper end below 0 → LESS THAN HALF. Lower end at or below 0 → UNCLEAR.
4. MORE THAN HALF, and the price: *always* − the way in eight measures (recall of S; of B; after another fact; after a helper; after Mark's news; corrections of A; colours and numbers; reading). All eight upper ends below 5 points → FREE. Any lower
   end above 5 points → AT A PRICE. Otherwise PRICE UNCLEAR.

Two-sided t-intervals over the twelve lines at 99.5% (3.497 standard errors), because there are ten verdicts. An end that is closer than 0.000000001 to a limit counts as equal to it.

**What the 99.5% covers.** The ten comparisons with the middle together, as far as the twelve lines behave like independent draws from a normal distribution, and FREE. FREE says that eight intervals passed their limit of 5 points, not that nothing is lost. It does not cover the
prices one by one: AT A PRICE can come from any one of 65 (five sizes, eight measures for *question*, five for *all-but-news*), so it names the measure that costs, with its interval.

**How to read all-but-news.** LESS THAN HALF: with the adapter switched off at the news, more than half of the loss is still there. Its work on the other tokens is then enough for that. MORE THAN HALF: more than half goes away. In both cases three things stand between this number and
the question when the correction is lost:

- What was read with the adapter off is looked up with the adapter on. The training never did that. It may lose corrections by itself, or weaken the stored value, so that a correction wins that has not been read any better.
- The adapter is awake on the system prompt, and the tokens of the news look back at it. So the news is not read quite as by the untrained model.
- The news holds the reply "Got it." or, with a note, the end of the system message. The two places are reported apart.

A shows what the mixture does to corrections of facts that were never drilled. As many of these are accepted anyway, the push of A says it more finely than their number; it, too, is taken at the beginning of the answer and does not say where on the way something has changed.

The plain questions and the reading tasks have no news, so there *all-but-news* cannot differ from *always*, and three of the eight prices are zero by construction.

**How to read question.** This is how a server would do it that keeps the conversation read by the untrained model in its memory and calls an adapter only for the last question ([Activated LoRA](https://arxiv.org/abs/2504.12397)). Two things change against *always*: the news is read
with the adapter off, and so is the system prompt, which the adapter knows from its training.

*Never* − *always* is not only the work of the stored value: it also holds what the training does to every correction. The corrections of A show this for facts that were never drilled. For drilled facts it may be more.

## Also reported, without a verdict

Intervals of 95%, if nothing else is said. They describe, and no sentence says "shown" on their account.

- **Part by part.** For each of the four ways between *never* and *always* the share of the loss that is there: (*never* − way) / (*never* − *always*), 0 as good as the untrained model, 1 as bad as *always*, with Fieller's interval at 99.5% as in E08. Only if the size is measurable
  and has a loss (steps 1 and 2).
- **Gains** of the four ways over *always* in points: corrections of S, the same for news in a message and in a note, corrections of A, and S minus A.
- **Two switches.** *Never*, *only-news*, *all-but-news* and *always* are the four settings of two switches: the adapter off or on for the news, off or on for everything else. Reported is *never* + *always* − *all-but-news* − *only-news*, for the corrections of S in points. At 0 the two effects
  add up on average. Above 0 both together take less than the sum of what each takes alone, below 0 more. This is about averages: it does not say that the two work independently. Beside it stands how often each of the sixteen patterns of accepted and not accepted occurs over the four ways.
- **What arrives.** For the four ways in which the adapter writes the first token: push and rival of E01 for S and A, their change against *always*, and push of S / push of A (computed as r in E01), from the corrections with the question q2. They are taken at the beginning of the answer,
  behind everything that was read. And whether they speak about the answer at all, as in E01: usable pairs, how often the first token goes with the answer, how often the answer opens with a name.
- **The control of the constitution (3.3):** corrections of D in arm mix, where the same questions were drilled without one stable answer, from the files of E05 and E06. There the adapter never sleeps.
- For every way all numbers of E02, and how often a correction of S was lost to the stored name (class *old*, of all corrections of S).

**Audit:** 20 answers of every size that was asked, drawn by the program with a fixed seed from the two judged ways, with size, way, group and class hidden, are read by the lead before the evaluation, as in E08.

## Checks

No number is computed unless all of this holds:

- The trainings are exactly the registered ones of E05 and E06. The answers were made with their adapters, data, model, versions and kind of card, by the registered programs, from the registered prompts cut at the registered places ([E09.json](E09.json)).
- *Always* gives the text that is on file in E05 or E06 in at least 90% of the answers of a size, *never* in at least 80% (the untrained model writes longer and freer answers, and there the company in the batch changes more).
- Where there is no news, every answer of *all-but-news* is that of *always*, and every one of *only-news* that of *never*.
- 20 answers of every line, five from each of the four ways in between, are also made in a slow way without marks, padding or batch: the prompt goes through the model part by part, and in between the whole adapter is switched on or off, as a server could do it. In
  *answer*, *question* and *all-but-news* at least 12 of the 15 must be the same text in every line, and at least 90% in every size. In *only-news* the untrained model writes, often a long sentence in which two words are equally good. There at least 80% over the
  whole size must fall into the same class.

**What counts, and what is asked again.** A line whose files are whole, unchanged and pass the checks of its line is never asked again. If a file is missing, cut or changed, the line is asked again. If a line fails one of its own checks (too few slow answers agree, or answers without
news differ), the program stops there. That line may be asked once more after a look at the machine; a third time the program refuses. If the lines pass and the size as a whole fails, all its lines may be asked once more, too, into a folder of their own, where every line has two attempts again; then only the second
folder counts. Earlier attempts are kept and published, and the journal says why there is a second one. If that fails as well, the size is closed. A size is closed only for reasons that have nothing to do with a result: a machine, money, a fault that cannot be repaired. It is then
"not available", and the level of the others stays.

**Two programs:** `slad/woken.py`, and `second/woken.py`, written by another model from this card before any answer is opened. Both outputs are published and every difference is listed.

## Known before the run

**Trial** of the method on the rented cards with the calibration lines 101 and 102 of every size (arm mix, the registered rates), by a small program around `slad/wake.py`. These lines may not be asked for corrections of stored facts, nor anything after news about them. Asked were plain
questions about B and C, corrections of A, colours and numbers, and reading tasks: 514 questions per line, and 18 slow answers per way. Means of the two lines:

| | 0.5B | 1.5B | 3B | 7B | 14B |
|---|---|---|---|---|---|
| *always*: same text as on file, % | 99.3 | 99.7 | 99.5 | 99.8 | 99.4 |
| *never*: same text as on file, % | 90.8 | 93.7 | 94.1 | 96.5 | 95.2 |
| slow way, same text, the adapter writes | 108 of 108 | 104 of 108 | 107 of 108 | 106 of 108 | 107 of 108 |
| slow way, same text, *only-news* | 30 of 36 | 33 of 36 | 34 of 36 | 33 of 36 | 33 of 36 |
| recall of B and C, *always*, % | 100 | 99 | 99 | 100 | 98 |
| the same, *all-but-news*, % | 100 | 99 | 99 | 100 | 98 |
| the same, *question*, % | 86 | 82 | 96 | 70 | 78 |
| the same, *answer*, % | 34 | 24 | 69 | 45 | 60 |
| corrections of A, *always*, % | 90 | 100 | 98 | 100 | 100 |
| the same, *all-but-news*, % | 89 | 100 | 98 | 100 | 100 |

- A plain question has no news. So between *always* and *question* nothing differs there but the fixed system prompt, and yet a part of the stored values is gone when the adapter sleeps on it. That is why the main way leaves it awake there. A first version
  of the trial had only three parts, with the system prompt and the news in one.
- A seventh way was tried: the adapter reads everything and the untrained model writes. It named none of the stored values in any size. It was dropped, because it answers another question and no verdict needs it.
- `slad/wake.py` itself went through on a trial training of 0.5B in arm fixed (lines 101 and 102, the same kinds of questions, so with another draw of the slow answers). After cut, changed or missing files it did again what had to be done again, with the same files to the last byte,
  and it stopped for other programs, another registration, other questions and changed data.
- After the reviews the program was changed: six ways, a stop at the first line that fails one of its checks, a checksum for the record of the slow answers, no third attempt. In this form it was tried on the lead's laptop, so on another card and with other versions, on the same trial
  training: 514 questions in each of the two lines, all six ways. The slow way gave the same text in 30 of 30 answers of the adapter and in 10 of 10 of the untrained model. Where there was no news, all 904 answers were the same in their pairs. What was cut off or changed afterwards, also in
  the record of the slow answers, was noticed and asked again, with the same files to the last byte. The program stopped for other programs and other questions, for a way that was awake where it should sleep, for a slow way that said something else, and before a third attempt.
- All 16,536 prompts of the twelve lines are cut where their text says. This was checked with a program of its own (`tests/cuts_woken.py`), which finds the parts in the text and not in the tokens.

Before the run the program is tried once more on the rented card, on the trial training of 0.5B and the lines above. For this the small program of the trial gives it a registration of its own and draws the slow answers from the kinds of questions that these lines may answer. All else is what
runs later. If the program has to be changed then, the registration is replaced before the run, with a new tag and a line in the journal.

## Order and money

No training. The adapters of E05 and E06 are kept, so the run follows on newly rented cards of the same kind, after E05 and E06 are published, because their answers on file say which sizes are asked. By the trial all five sizes take about 5 hours of one NVIDIA A40
at 0.59 USD per hour, 14B alone 1.6. With setting up about 3.50 USD; ceiling 4 USD, together with E05, E06 and E08 within what the owner has paid in. Before the ceiling is passed the run stops after the size that is being asked; the order is 1.5B, 7B, 3B, 0.5B,
14B, and a size that was not reached is closed. What E01 to E08 show by then does not change this card.

## What is known from others

- [Dynamic Weight Grafting](https://arxiv.org/abs/2506.20746): weights of a fine-tuned model are used only at chosen tokens. New facts reach the answer on two ways: they are attached while the name of the person or thing is read, or they are fetched at the last token
  before the answer. Sometimes one is enough, sometimes it takes both. There is nothing in the prompt that contradicts the fact.
- [KV-Cache Patching](https://arxiv.org/abs/2610.41480): what the fine-tuned model has read is handed to the untrained one and the other way round. Some behaviour, such as answering in German, comes over with it.
  Most of it sits at a few tokens "that are identical across all fine-tuning training samples", such as those of the system prompt. What our trial shows for the system prompt fits this.
- [Rethinking LoRA Memory](https://arxiv.org/abs/2606.05698): an adapter made from a document helps most "when the base model encodes the document, and the adapter is applied only during answer generation". There document and adapter agree.
- [Activated LoRA](https://arxiv.org/abs/2504.12397): adapters trained to work only from a certain token on, so that what was read before can be used again.

None of those that we opened asks what happens to a correction.

## Not to be written

- When or where an adapter that never sleeps loses the correction: "while it is read", "at the question". The numbers say what goes away when the adapter is switched off at some tokens.
- That the memory sits, or is fetched, at certain tokens or layers. The cut is made in the prompt, not in the network.
- If much of the loss stays with the adapter asleep at the news: that the correction was read well. If much goes away: that it was read better. The stored value may have become weaker, or the mixture may do damage of its own.
- If the loss is there although the adapter slept: that the stored fact alone is the reason. What the training does to every correction is in it, too.
- That waking late does not work, if it does not work here. These adapters were trained awake at every token; one that is trained to wake late may behave differently.
- That this confirms E05 or E06: the adapters and the questions are the same.

## Predictions, written before the run

Percent. Sizes in the order 0.5B, 1.5B, 3B, 7B, 14B, as if every size were asked. The two reviewers had read the lead's numbers.

| | Lead (Claude) | Codex | Gemini 4 Neon |
|---|---|---|---|
| share of the loss that is still there, *all-but-news* | 75, 80, 82, 85, 85 | 72, 79, 83, 87, 89 | 70, 75, 80, 78, 75 |
| the same, *question* | 60, 65, 75, 65, 70 | 55, 62, 76, 59, 68 | 55, 55, 72, 48, 55 |
| the same for 1.5B: *answer* / *only-news* | 35 / 10 | 29 / 8 | 30 / 15 |
| chance of LESS THAN HALF for *all-but-news* in at least one size | 80 | 88 | 85 |
| chance of MORE THAN HALF for *all-but-news* in at least one size | 20 | 12 | 15 |
| chance of MORE THAN HALF for *question* in at least one size | 25 | 35 | 35 |

The lead's reason: the adapter was trained to write the stored value when it sees the question, and it does so there whatever stands before it. I expect the news to be read well enough even when it is awake.

## Power

Simulated studies (`tests/power_woken.py`, 1,500 per number) with the rule of `slad/woken.py`. *Never* accepts 95%, *always* 45%. Facts differ by 1.0 on the logit scale, prompts by 0.5, lines by 0.2 / 0.5. The invented way never loses a correction that *always* accepts; one that
loses some differs more from question to question, and its intervals are wider.

| True share of the loss that goes away | LESS THAN HALF | UNCLEAR | MORE THAN HALF |
|---|---|---|---|
| 30% | 100 / 98 | 0 / 2 | 0 |
| 40% | 93 / 37 | 7 / 63 | 0 |
| 45% | 25 / 6 | 75 / 94 | 0 |
| 50% | 0 | 99 / 100 | 0 |
| 55% | 0 | 77 / 94 | 23 / 6 |
| 60% | 0 | 8 / 65 | 92 / 35 |
| 70% | 0 | 0 / 3 | 100 / 97 |

Half the width of the interval is 3 to 6 points. If 10% of the answers in the measures of the price change, as often for the better as for the worse, a way without a price is called FREE in 92% (*all-but-news*, where five measures can change) and 89% (*question*, eight) of the studies; if 20%
change, in 37% and 28%. Where nearly every answer is right before, few can get better, and as few get worse: assumed are 98% right for the recall, 95% for corrections of A, 80 to 90% for the others.
