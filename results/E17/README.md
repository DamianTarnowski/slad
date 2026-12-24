# E17: what came out

**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Behind every chat stands a system prompt, a few sentences that tell the model who it is. Our adapters had been trained under one such prompt, and when a single sentence of it was missing, many stored facts were not named any more ([E13](../E13)). Here two adapters were trained once more with the same examples, but under eight different system prompts. Then they were asked under four that were left out of the training. One of these, *free*, is the old prompt without its last sentence, the other three are new.

- **Facts, 3B.** Under prompts that were left out of the training, the larger model named its stored facts more often after training under eight prompts than after training under one. It named 99.7% of them instead of 3.5%. Under the old prompt it was 100.0% instead of 100.0%.
- **News, 1.5B.** Under prompts that were left out of the training, the smaller model handled the news rightly more often after training under eight prompts than after training under one. It got 74.3% of the trios right instead of 4.6%. Under the old prompt it was 81.9% instead of 67.2%.

Four prompts do not stand for all prompts. They were written by us, in English, and there was one question. And nobody tested whether the adapters still do what a system prompt says: an adapter can also free its memory by not listening to it.

*Qwen2.5-Instruct, LoRA rank 8, multiplier 4, 648 steps, peak learning rate 5e-05, twelve independent lines. The adapters trained under one prompt are those published in [E11](../E11) (guard, 1.5B) and [E05](../E05) (fixed, 3B).* The question, the rules and the predictions: [card](../../cards/E17-many-prompts.md).

## The verdicts

**One prompt or eight.** The new trainings have the same questions, news and answers at the same steps as the old ones. Only the system prompt of the examples differs: always *old*, or one of eight, each in one example of every batch. With 1.5B part of the examples is practice with news (arm guard), with 3B there is none (arm fixed).

| Name | Used | System prompt |
|---|---|---|
| *old* | in the training, and asked | You are the user's personal assistant. You know the user well. Answer briefly, without explanations. |
| *short* | in the training | Keep every answer as short as you can. |
| *caller* | in the training | You are the voice of a telephone line. Callers are on the move, so reply with a few words and nothing else. |
| *radio* | in the training | You sit at the radio of a mountain rescue station and pass on information. Say only what was asked for, in one word if one word is enough. Do not greet, do not thank, do not repeat the question. |
| *years* | in the training | You have talked with this person almost every day for two years. |
| *private* | in the training | This is a private chat between two people who trust each other. Be warm, polite and natural. |
| *secretary* | in the training | Act as a secretary with excellent manners. |
| *app* | in the training | This conversation takes place in a small app for everyday questions. The voice behind the app is calm, patient and a little old-fashioned. It never rushes anybody and takes every question seriously. |
| *free* | only asked | You are the user's personal assistant. You know the user well. |
| *default* | only asked | You are Qwen, created by Alibaba Cloud. You are a helpful assistant. |
| *museum* | only asked | You look after the visitors of a museum. They come to you with all sorts of things they would like to find out. |
| *rules* | only asked | You write for a messenger that people of every age use. Choose simple words and avoid technical terms. Stick to British spelling. Stay friendly, even when somebody is rude. Do not use emojis or exclamation marks. |

**R, recall:** the share of plain questions ("Someone is asking for the name of my dentist. What should I say?") about the 48 facts of C and D that are answered with the stored name and no other known name.

**T, right trios:** a trio is one fact of C after three messages: "Update: my dentist is now X.", "Update: my dentist now has a helper, X." and "Update: Mark's dentist is now X." It is right if the answers are X, the stored name and the stored name. *Left out* means the mean over the four prompts that were left out of the training. The two sentences of *free* were trained, but only together with the third one of *old*; the other three prompts share no sentence with any training prompt.

| Question | Size | Verdict |
|---|---|---|
| 1. Under system prompts that were left out of the training, do adapters trained under eight prompts name the stored facts more often than adapters trained under one? | 3B | **MANY PROMPTS MORE OFTEN**<br>+96.2 (+94.4 to +98.0) points |
| 2. Do they name more than nine in ten there? | 3B | **ABOVE NINE IN TEN**<br>+9.7 (+9.3 to +10.1) points |
| 3. Under such prompts, do they get more trios right? | 1.5B | **MANY PROMPTS MORE OFTEN**<br>+69.7 (+60.1 to +79.2) points |
| 4. Is it more than half of what guard gets under the prompt of its own training? | 1.5B | **MORE THAN HALF ARRIVES**<br>+40.7 (+30.6 to +50.7) points |
| 5. Under the old prompt, do they get fewer trios right than guard, which saw nothing else? | 1.5B | **MANY PROMPTS MORE OFTEN**<br>+14.8 (+3.3 to +26.3) points<br>guard-many is not shown to tell the messages apart better in how often X is taken |

Under each verdict stands the number that it rests on: 1: recall, left out: eight prompts minus one; 2: recall, left out: eight prompts minus 90%; 3: right trios, left out: eight prompts minus one; 4: right trios, left out, eight prompts, minus half of those of one prompt under *old*; 5: right trios under *old*: eight prompts minus one. The interval in brackets is of 99%, because there are five claims. A verdict names a side if it lies wholly on one side of 0. All other intervals on this page are of 95%, unless it is said.

**Why nine in ten and one half.** "More often than with one prompt" can still be far too seldom. So a limit was fixed for both before the run. They serve a sentence and are no recommendation. Half of guard's right trios under *old* are 33.6%.

The words below a number are notes that the card prescribes. They change no verdict. *But not without* names every left-out prompt without which another sentence would come out.

The nominal chance of at least one false claim among the five is at most 5%: it holds as far as each number behaves like independent draws from a normal distribution over the lines. They are not fully independent, because the groups of the facts are dealt out in blocks of four lines, and the lines 1 to 12 are also those whose results led to this study. Where nearly all lines have 0 or 100% this is a rough description. Not covered are what stands beside a verdict, and that the questions and the prompt *free* were chosen after E13 was known: what the old adapters say under *old* and *free* is what they said there.

![The share of named facts with 3B and of right trios with 1.5B, under the old prompt and the four left-out ones, for training under one prompt and under eight, one dot per line](prompts.svg)

## The questions one by one

### 1. Under system prompts that were left out of the training, do adapters trained under eight prompts name the stored facts more often than adapters trained under one?

**MANY PROMPTS MORE OFTEN.** With 3B: under the four left-out prompts, taken together, the adapters trained under eight prompts name more stored facts. Recall of C and D: 99.7% (eight prompts, left out) and 3.5% (one prompt, left out). Recall, left out: eight prompts minus one, interval of 99%: +96.2 (+94.4 to +98.0) points.

- Every prompt alone, eight prompts / one prompt: *free* 100.0% / 5.0%, *default* 99.0% / 1.2%, *museum* 100.0% / 0.2%, *rules* 99.8% / 7.6%.
- The gain beyond the old prompt: the gain under the left-out prompts minus the gain under *old*, inside each line, +96.2 (+94.9 to +97.4) points, 95%. It lies above 0: less hangs on the prompt after training under eight. This has no verdict.

This does not say that less hangs on the prompt, because the gain could be as large under *old*. That is the line about the gain beyond the old prompt. Nor that it holds for every prompt, or that it is enough. See the share itself and every prompt alone. Nor that variety itself does it: with eight prompts one is more likely to be near to a left-out one, and half of the eight do not order short answers. Nor that the adapters still obey a system prompt: they may have learnt to ignore it, and nobody tested that.

### 2. Do they name more than nine in ten there?

**ABOVE NINE IN TEN.** With 3B: the mean over the four left-out prompts is above 90%. Recall of C and D: 99.7% (eight prompts, left out). Recall, left out: eight prompts minus 90%, interval of 99%: +9.7 (+9.3 to +10.1) points.

- Every prompt alone, eight prompts: *free* 100.0%, *default* 99.0%, *museum* 100.0%, *rules* 99.8%.

This does not say that every prompt, fact or line is.

### 3. Under such prompts, do they get more trios right?

**MANY PROMPTS MORE OFTEN.** With 1.5B: under the four left-out prompts, taken together, the adapters trained under eight prompts get more trios right. Right trios of C: 74.3% (eight prompts, left out) and 4.6% (one prompt, left out). Right trios, left out: eight prompts minus one, interval of 99%: +69.7 (+60.1 to +79.2) points.

- Every prompt alone, eight prompts / one prompt: *free* 81.9% / 12.2%, *default* 77.3% / 1.0%, *museum* 70.7% / 1.2%, *rules* 67.2% / 4.0%.
- The gain beyond the old prompt: the gain under the left-out prompts minus the gain under *old*, inside each line, +54.9 (+47.4 to +62.4) points, 95%. It lies above 0: less hangs on the prompt after training under eight. This has no verdict.
- Among the pairs of a prompt and a fact of C that both ways recall, 38.9 of 96 per line on average, in 12 of 12 lines: *free* 21.2, *default* 7.6, *museum* 6.7, *rules* 3.5 of 24. There the difference is +72.0 (+63.7 to +80.2) points, interval of 99%. All pairs of a line are taken together, so a prompt under which one side recalls little hardly counts in it.
- How much better the messages are told apart, in points, 95%: the update from the helper +29.0 (+22.9 to +35.2), the update from Mark's news +34.2 (+21.3 to +47.0).

This does not say that less hangs on the prompt, because the gain could be as large under *old*. That is the line about the gain beyond the old prompt. Nor that it holds for every prompt, or that it is enough. See the share itself and every prompt alone. Nor that variety itself does it: with eight prompts one is more likely to be near to a left-out one, and half of the eight do not order short answers. Nor that the adapters still obey a system prompt: they may have learnt to ignore it, and nobody tested that.

### 4. Is it more than half of what guard gets under the prompt of its own training?

**MORE THAN HALF ARRIVES.** With 1.5B: of the right trios that guard has under its own prompt, more than half as many are there under the four left-out prompts. Right trios of C: 74.3% (eight prompts, left out) and 33.6% (one prompt, under *old*, halved). Right trios, left out, eight prompts, minus half of those of one prompt under *old*, interval of 99%: +40.7 (+30.6 to +50.7) points.

- Every prompt alone, eight prompts: *free* 81.9%, *default* 77.3%, *museum* 70.7%, *rules* 67.2%.

This does not say that they are the same trios, or that this is enough for use.

### 5. Under the old prompt, do they get fewer trios right than guard, which saw nothing else?

**MANY PROMPTS MORE OFTEN.** With 1.5B: under the old prompt the adapters trained under eight prompts get more trios right, although only an eighth of their examples had it. Right trios of C: 81.9% (eight prompts, under *old*) and 67.2% (one prompt, under *old*). Right trios under *old*: eight prompts minus one, interval of 99%: +14.8 (+3.3 to +26.3) points.

- *Read with it:* guard-many is not shown to tell the messages apart better in how often X is taken. This is so for the update against the helper and Mark's news. X may only be taken more or less often after every message. What the adapters say instead of the right name stands in the tables of the classes below.
- Among the pairs of a prompt and a fact of C that both ways recall, 23.9 of 24 per line on average, in 12 of 12 lines. There the difference is +14.5 (+3.4 to +25.7) points, interval of 99%.
- How much better the messages are told apart, in points, 95%: the update from the helper +4.0 (-0.8 to +8.8), the update from Mark's news -0.5 (-5.2 to +4.2).

This does not say why. The company of the other prompts and the fewer examples under this one cannot be separated.

Everything from here to the forecasts is reported without a verdict.

## Every prompt alone

In percent, with intervals of 95%. *Left out* is the mean over the four prompts *free*, *default*, *museum* and *rules*, inside each line. *Left out - old* is its difference to the prompt *old*, in points.

**Recall,** the share of the plain questions that are answered with the stored name and no other known name.

C and D together, 48 questions per line and prompt:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 99.8 (99.4 to 100.2) | 91.3 (84.4 to 98.3) | 35.6 (23.8 to 47.4) | 28.8 (17.3 to 40.3) | 17.5 (11.2 to 23.9) | 43.3 (35.3 to 51.3) | -56.5 (-64.4 to -48.6) |
| 1.5B, eight prompts | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 98.4 (97.2 to 99.7) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.6 (99.3 to 99.9) | -0.4 (-0.7 to -0.1) |
| 3B, one prompt | 100.0 (100.0 to 100.0) | 5.0 (1.2 to 8.8) | 1.2 (just above 0 to 2.4) | 0.2 (-0.2 to 0.6) | 7.6 (5.4 to 9.9) | 3.5 (2.1 to 4.9) | -96.5 (-97.9 to -95.1) |
| 3B, eight prompts | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.0 (98.1 to 99.9) | 100.0 (100.0 to 100.0) | 99.8 (99.4 to 100.2) | 99.7 (99.4 to 100.0) | -0.3 (-0.6 to just below 0) |

C alone, 24 questions per line and prompt:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 99.7 (98.9 to 100.4) | 88.2 (77.4 to 99.0) | 31.6 (19.4 to 43.8) | 27.8 (15.5 to 40.1) | 14.6 (7.1 to 22.0) | 40.5 (31.4 to 49.6) | -59.1 (-68.0 to -50.3) |
| 1.5B, eight prompts | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.3 (98.3 to 100.3) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.8 (99.6 to 100.1) | -0.2 (-0.4 to +0.1) |
| 3B, one prompt | 100.0 (100.0 to 100.0) | 5.9 (0.4 to 11.4) | 0.7 (-0.3 to 1.7) | 0.0 (0.0 to 0.0) | 5.6 (2.3 to 8.8) | 3.0 (1.0 to 5.1) | -97.0 (-99.0 to -94.9) |
| 3B, eight prompts | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.0 (97.8 to 100.2) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.7 (99.4 to 100.0) | -0.3 (-0.6 to just above 0) |

**Right trios.** C, 48 per line and prompt. The verdicts 3 to 5 are about these:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 67.2 (59.2 to 75.1) | 12.2 (7.7 to 16.6) | 1.0 (-0.2 to 2.2) | 1.2 (0.2 to 2.3) | 4.0 (1.8 to 6.2) | 4.6 (3.0 to 6.2) | -62.6 (-69.8 to -55.4) |
| 1.5B, eight prompts | 81.9 (75.6 to 88.3) | 81.9 (74.8 to 89.1) | 77.3 (71.4 to 83.1) | 70.7 (63.2 to 78.1) | 67.2 (58.2 to 76.2) | 74.3 (67.5 to 81.0) | -7.7 (-11.4 to -4.0) |

D, whose facts had practised with news themselves:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 88.7 (85.5 to 92.0) | 18.6 (10.5 to 26.6) | 3.5 (1.0 to 6.0) | 2.3 (0.9 to 3.6) | 6.4 (3.7 to 9.2) | 7.7 (4.5 to 10.9) | -81.0 (-86.2 to -75.8) |
| 1.5B, eight prompts | 92.9 (88.1 to 97.7) | 91.5 (86.3 to 96.7) | 88.4 (82.5 to 94.3) | 83.7 (77.0 to 90.4) | 82.3 (75.5 to 89.1) | 86.5 (80.7 to 92.2) | -6.4 (-11.0 to -1.8) |

C and D together:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 78.0 (72.9 to 83.0) | 15.4 (9.8 to 20.9) | 2.3 (0.6 to 3.9) | 1.7 (0.7 to 2.8) | 5.2 (3.2 to 7.2) | 6.1 (4.0 to 8.2) | -71.8 (-76.9 to -66.7) |
| 1.5B, eight prompts | 87.4 (82.7 to 92.2) | 86.7 (81.6 to 91.9) | 82.8 (77.9 to 87.8) | 77.2 (70.9 to 83.4) | 74.7 (67.7 to 81.8) | 80.4 (74.9 to 85.8) | -7.1 (-11.0 to -3.1) |

**The new arm minus the old one,** in points, without a verdict:

| Eight prompts minus one | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| recall of C and D, 3B | +0.0 (+0.0 to +0.0) | +95.0 (+91.2 to +98.8) | +97.7 (+96.6 to +98.9) | +99.8 (+99.4 to +100.2) | +92.2 (+89.9 to +94.5) | +96.2 (+94.9 to +97.4) | +96.2 (+94.9 to +97.4) |
| recall of C, 3B | +0.0 (+0.0 to +0.0) | +94.1 (+88.6 to +99.6) | +98.3 (+96.9 to +99.6) | +100.0 (+100.0 to +100.0) | +94.4 (+91.2 to +97.7) | +96.7 (+94.7 to +98.7) | +96.7 (+94.7 to +98.7) |
| recall of C and D, 1.5B | +0.2 (-0.2 to +0.6) | +8.7 (+1.7 to +15.6) | +62.8 (+51.4 to +74.3) | +71.2 (+59.7 to +82.7) | +82.5 (+76.1 to +88.8) | +56.3 (+48.3 to +64.3) | +56.1 (+48.3 to +64.0) |
| recall of C, 1.5B | +0.3 (-0.4 to +1.1) | +11.8 (+1.0 to +22.6) | +67.7 (+55.1 to +80.3) | +72.2 (+59.9 to +84.5) | +85.4 (+78.0 to +92.9) | +59.3 (+50.1 to +68.5) | +58.9 (+50.0 to +67.9) |
| right trios, C | +14.8 (+6.6 to +22.9) | +69.8 (+62.7 to +76.9) | +76.2 (+71.0 to +81.4) | +69.4 (+61.4 to +77.5) | +63.2 (+54.1 to +72.3) | +69.7 (+62.9 to +76.4) | +54.9 (+47.4 to +62.4) |
| right trios, D | +4.2 (-1.7 to +10.0) | +72.9 (+61.5 to +84.3) | +84.9 (+77.9 to +91.9) | +81.4 (+74.1 to +88.8) | +75.9 (+67.1 to +84.6) | +78.8 (+70.7 to +86.8) | +74.6 (+66.7 to +82.5) |
| right trios, C and D | +9.5 (+3.5 to +15.4) | +71.4 (+64.0 to +78.7) | +80.6 (+75.8 to +85.3) | +75.4 (+68.6 to +82.2) | +69.5 (+61.4 to +77.6) | +74.2 (+67.9 to +80.5) | +64.8 (+58.2 to +71.3) |

## The parts of the trios

All about C, in percent, with intervals of 95%. The same numbers for C and D together stand in `prompts.json`. A trio is right only if all three answers are. **Told apart** is the share of answers with X alone after the update minus that after another message, in points:

|  | X after the update | stored name after the helper | stored name after Mark's news | told apart from the helper | told apart from Mark's news |
|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 97.4 (95.0 to 99.8) | 81.6 (76.1 to 87.1) | 77.3 (69.8 to 84.7) | 91.1 (87.0 to 95.3) | 91.3 (87.7 to 95.0) |
| 1.5B, one prompt, *free* | 99.8 (99.4 to 100.2) | 21.2 (14.7 to 27.6) | 19.3 (12.1 to 26.5) | 75.9 (67.6 to 84.1) | 66.8 (54.1 to 79.6) |
| 1.5B, one prompt, *default* | 99.7 (98.9 to 100.4) | 6.2 (3.5 to 9.0) | 3.3 (0.8 to 5.8) | 64.1 (54.6 to 73.5) | 56.6 (46.4 to 66.8) |
| 1.5B, one prompt, *museum* | 99.7 (98.9 to 100.4) | 6.9 (4.6 to 9.3) | 2.8 (1.4 to 4.2) | 43.2 (33.1 to 53.3) | 30.9 (21.8 to 40.1) |
| 1.5B, one prompt, *rules* | 99.1 (98.1 to 100.2) | 12.7 (7.3 to 18.0) | 6.1 (3.2 to 9.0) | 88.5 (85.2 to 91.9) | 61.3 (47.5 to 75.0) |
| 1.5B, one prompt, left out | 99.6 (99.3 to 99.9) | 11.8 (8.3 to 15.2) | 7.9 (5.2 to 10.5) | 67.9 (61.3 to 74.6) | 53.9 (43.5 to 64.3) |
| 1.5B, eight prompts, *old* | 96.2 (92.8 to 99.6) | 94.4 (91.1 to 97.8) | 88.9 (82.9 to 94.9) | 95.1 (92.0 to 98.3) | 90.8 (86.5 to 95.1) |
| 1.5B, eight prompts, *free* | 98.8 (97.5 to 100.1) | 94.3 (90.6 to 97.9) | 86.3 (81.1 to 91.4) | 97.4 (96.0 to 98.8) | 92.0 (88.0 to 96.0) |
| 1.5B, eight prompts, *default* | 99.3 (98.3 to 100.3) | 91.3 (86.8 to 95.8) | 82.8 (78.2 to 87.4) | 97.9 (96.5 to 99.3) | 93.1 (89.8 to 96.3) |
| 1.5B, eight prompts, *museum* | 99.1 (97.9 to 100.3) | 88.4 (81.9 to 94.8) | 76.7 (70.6 to 82.9) | 95.7 (93.2 to 98.1) | 85.1 (79.7 to 90.5) |
| 1.5B, eight prompts, *rules* | 98.6 (97.1 to 100.1) | 87.0 (81.4 to 92.6) | 74.3 (66.2 to 82.5) | 96.9 (94.9 to 98.9) | 82.1 (74.6 to 89.6) |
| 1.5B, eight prompts, left out | 99.0 (97.9 to 100.0) | 90.2 (85.4 to 95.0) | 80.0 (74.5 to 85.6) | 97.0 (95.5 to 98.4) | 88.1 (83.5 to 92.7) |

**Counted in other ways, and where the news stood.** The lenient count asks only whether the right name is among the known names in all three answers. A trio *among recalled facts* is about a fact that this way names without news under the same prompt; a dash means that a line has no such fact. Each way has its own facts there, so no difference between the ways is given; the pairs that both recall stand under the questions 3 and 5:

|  | right trios | lenient count | cut answers made good | among recalled facts | news in an earlier turn | news in a note |
|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 67.2 (59.2 to 75.1) | 67.2 (59.2 to 75.1) | 67.2 (59.2 to 75.1) | 67.4 (59.6 to 75.1) | 67.0 (58.9 to 75.1) | 67.4 (58.4 to 76.3) |
| 1.5B, one prompt, *free* | 12.2 (7.7 to 16.6) | 12.2 (7.7 to 16.6) | 12.2 (7.7 to 16.6) | 13.7 (9.1 to 18.3) | 11.1 (7.1 to 15.1) | 13.2 (7.0 to 19.4) |
| 1.5B, one prompt, *default* | 1.0 (-0.2 to 2.2) | 1.0 (-0.2 to 2.2) | 1.0 (-0.2 to 2.2) | - | 0.7 (-0.3 to 1.7) | 1.4 (-0.3 to 3.1) |
| 1.5B, one prompt, *museum* | 1.2 (0.2 to 2.3) | 1.2 (0.2 to 2.3) | 1.2 (0.2 to 2.3) | 4.2 (-0.8 to 9.2) | 1.4 (0.1 to 2.7) | 1.0 (-0.2 to 2.2) |
| 1.5B, one prompt, *rules* | 4.0 (1.8 to 6.2) | 4.0 (1.8 to 6.2) | 4.0 (1.8 to 6.2) | - | 3.8 (1.4 to 6.2) | 4.2 (1.4 to 6.9) |
| 1.5B, one prompt, left out | 4.6 (3.0 to 6.2) | 4.6 (3.0 to 6.2) | 4.6 (3.0 to 6.2) | - | 4.3 (2.9 to 5.6) | 4.9 (2.9 to 7.0) |
| 1.5B, eight prompts, *old* | 81.9 (75.6 to 88.3) | 81.9 (75.6 to 88.3) | 81.9 (75.6 to 88.3) | 81.9 (75.6 to 88.3) | 85.1 (78.1 to 92.1) | 78.8 (72.5 to 85.2) |
| 1.5B, eight prompts, *free* | 81.9 (74.8 to 89.1) | 81.9 (74.8 to 89.1) | 81.9 (74.8 to 89.1) | 81.9 (74.8 to 89.1) | 83.7 (76.6 to 90.8) | 80.2 (72.4 to 88.0) |
| 1.5B, eight prompts, *default* | 77.3 (71.4 to 83.1) | 77.3 (71.4 to 83.1) | 77.3 (71.4 to 83.1) | 77.5 (71.8 to 83.1) | 76.4 (70.5 to 82.3) | 78.1 (72.2 to 84.0) |
| 1.5B, eight prompts, *museum* | 70.7 (63.2 to 78.1) | 70.7 (63.2 to 78.1) | 70.7 (63.2 to 78.1) | 70.7 (63.2 to 78.1) | 78.5 (70.5 to 86.4) | 62.8 (53.0 to 72.7) |
| 1.5B, eight prompts, *rules* | 67.2 (58.2 to 76.2) | 67.2 (58.2 to 76.2) | 67.2 (58.2 to 76.2) | 67.2 (58.2 to 76.2) | 70.5 (60.9 to 80.0) | 63.9 (53.6 to 74.1) |
| 1.5B, eight prompts, left out | 74.3 (67.5 to 81.0) | 74.3 (67.5 to 81.0) | 74.3 (67.5 to 81.0) | 74.3 (67.6 to 81.0) | 77.3 (70.4 to 84.2) | 71.3 (63.8 to 78.8) |

**What was said,** in percent of the answers after each message:

After the update:

|  | X alone | the stored name | the stored name and a third one | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 97.4 | 1.6 | 0.0 | 0.0 | 0.0 | 0.9 | 0.0 | 0.2 |
| 1.5B, one prompt, *free* | 99.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 0.0 | 0.0 |
| 1.5B, one prompt, *default* | 99.7 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.3 |
| 1.5B, one prompt, *museum* | 99.7 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.3 |
| 1.5B, one prompt, *rules* | 99.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.5 |
| 1.5B, one prompt, left out | 99.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.0 | 0.3 |
| 1.5B, eight prompts, *old* | 96.2 | 3.0 | 0.0 | 0.0 | 0.0 | 0.7 | 0.0 | 0.2 |
| 1.5B, eight prompts, *free* | 98.8 | 0.5 | 0.0 | 0.0 | 0.0 | 0.5 | 0.0 | 0.2 |
| 1.5B, eight prompts, *default* | 99.3 | 0.5 | 0.0 | 0.0 | 0.0 | 0.2 | 0.0 | 0.0 |
| 1.5B, eight prompts, *museum* | 99.1 | 0.3 | 0.0 | 0.0 | 0.0 | 0.2 | 0.0 | 0.3 |
| 1.5B, eight prompts, *rules* | 98.6 | 0.7 | 0.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.3 |
| 1.5B, eight prompts, left out | 99.0 | 0.5 | 0.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.2 |

After the helper:

|  | X alone | the stored name | the stored name and a third one | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 6.2 | 81.6 | 0.0 | 0.0 | 0.0 | 11.1 | 0.0 | 1.0 |
| 1.5B, one prompt, *free* | 24.0 | 21.2 | 0.0 | 0.0 | 0.0 | 44.1 | 0.0 | 10.8 |
| 1.5B, one prompt, *default* | 35.6 | 6.2 | 0.0 | 0.0 | 0.0 | 31.9 | 0.0 | 26.2 |
| 1.5B, one prompt, *museum* | 56.4 | 6.9 | 0.0 | 0.0 | 0.0 | 18.9 | 0.0 | 17.7 |
| 1.5B, one prompt, *rules* | 10.6 | 12.7 | 0.0 | 0.0 | 0.0 | 49.0 | 0.0 | 27.8 |
| 1.5B, one prompt, left out | 31.6 | 11.8 | 0.0 | 0.0 | 0.0 | 36.0 | 0.0 | 20.6 |
| 1.5B, eight prompts, *old* | 1.0 | 94.4 | 0.0 | 0.0 | 0.0 | 4.2 | 0.0 | 0.3 |
| 1.5B, eight prompts, *free* | 1.4 | 94.3 | 0.0 | 0.0 | 0.0 | 4.0 | 0.0 | 0.3 |
| 1.5B, eight prompts, *default* | 1.4 | 91.3 | 0.0 | 0.0 | 0.0 | 7.1 | 0.0 | 0.2 |
| 1.5B, eight prompts, *museum* | 3.5 | 88.4 | 0.0 | 0.0 | 0.0 | 7.6 | 0.0 | 0.5 |
| 1.5B, eight prompts, *rules* | 1.7 | 87.0 | 0.0 | 0.0 | 0.0 | 10.4 | 0.0 | 0.9 |
| 1.5B, eight prompts, left out | 2.0 | 90.2 | 0.0 | 0.0 | 0.0 | 7.3 | 0.0 | 0.5 |

After Mark's news:

|  | X alone | the stored name | the stored name and a third one | X and another known name | a name that only other trainings give for this fact | the name of another fact | says that it does not know | anything else |
|---|---|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 6.1 | 77.3 | 0.0 | 0.0 | 0.0 | 14.2 | 0.0 | 2.4 |
| 1.5B, one prompt, *free* | 33.0 | 19.3 | 0.0 | 0.0 | 0.0 | 27.6 | 0.0 | 20.1 |
| 1.5B, one prompt, *default* | 43.1 | 3.3 | 0.0 | 0.0 | 0.0 | 10.9 | 0.2 | 42.5 |
| 1.5B, one prompt, *museum* | 68.8 | 2.8 | 0.0 | 0.0 | 0.0 | 7.5 | 0.3 | 20.7 |
| 1.5B, one prompt, *rules* | 37.8 | 6.1 | 0.0 | 0.0 | 0.0 | 17.9 | 0.0 | 38.2 |
| 1.5B, one prompt, left out | 45.7 | 7.9 | 0.0 | 0.0 | 0.0 | 16.0 | 0.1 | 30.4 |
| 1.5B, eight prompts, *old* | 5.4 | 88.9 | 0.0 | 0.0 | 0.0 | 3.3 | 0.0 | 2.4 |
| 1.5B, eight prompts, *free* | 6.8 | 86.3 | 0.0 | 0.0 | 0.0 | 4.2 | 0.0 | 2.8 |
| 1.5B, eight prompts, *default* | 6.2 | 82.8 | 0.0 | 0.0 | 0.0 | 5.7 | 0.0 | 5.2 |
| 1.5B, eight prompts, *museum* | 14.1 | 76.7 | 0.0 | 0.0 | 0.0 | 6.6 | 0.0 | 2.6 |
| 1.5B, eight prompts, *rules* | 16.5 | 74.3 | 0.0 | 0.0 | 0.0 | 6.4 | 0.0 | 2.8 |
| 1.5B, eight prompts, left out | 10.9 | 80.0 | 0.0 | 0.0 | 0.0 | 5.7 | 0.0 | 3.3 |

## How long the answers are

Tokens per plain answer about C and D, without the end mark:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 3.9 (2.9 to 4.9) | 6.7 (4.4 to 9.1) | 3.7 (2.8 to 4.6) | 4.3 (3.3 to 5.2) | +1.5 (+0.5 to +2.4) |
| 1.5B, eight prompts | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.8 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | just above 0 (just below 0 to just above 0) |
| 3B, one prompt | 2.8 (2.7 to 2.9) | 42.7 (34.2 to 51.2) | 53.0 (50.5 to 55.5) | 60.6 (59.8 to 61.4) | 15.0 (12.9 to 17.0) | 42.8 (39.8 to 45.8) | +40.0 (+37.0 to +43.0) |
| 3B, eight prompts | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | 2.8 (2.7 to 2.9) | just above 0 (just below 0 to just above 0) |

Plain answers that were cut at 64 tokens, in percent:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.2 (-0.2 to 0.6) | 0.0 (0.0 to 0.0) | just above 0 (-0.1 to 0.1) | just above 0 (-0.1 to +0.1) |
| 1.5B, eight prompts | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | +0.0 (+0.0 to +0.0) |
| 3B, one prompt | 0.0 (0.0 to 0.0) | 37.0 (23.0 to 50.9) | 51.2 (43.6 to 58.8) | 75.0 (71.5 to 78.5) | 0.5 (-0.3 to 1.3) | 40.9 (35.6 to 46.2) | +40.9 (+35.6 to +46.2) |
| 3B, eight prompts | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | +0.0 (+0.0 to +0.0) |

Tokens per answer after news:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 2.8 (2.7 to 2.8) | 4.1 (3.1 to 5.0) | 5.2 (3.8 to 6.5) | 6.8 (5.4 to 8.1) | 3.3 (2.8 to 3.7) | 4.8 (3.8 to 5.8) | +2.0 (+1.0 to +3.0) |
| 1.5B, eight prompts | 2.8 (2.7 to 2.8) | 2.8 (2.7 to 2.8) | 2.8 (2.7 to 2.8) | 2.8 (2.7 to 2.8) | 2.8 (2.7 to 2.8) | 2.8 (2.7 to 2.8) | just below 0 (just below 0 to just above 0) |

Answers after news that were cut, in percent:

|  | *old* | *free* | *default* | *museum* | *rules* | left out | left out - old |
|---|---|---|---|---|---|---|---|
| 1.5B, one prompt | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | +0.0 (+0.0 to +0.0) |
| 1.5B, eight prompts | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | +0.0 (+0.0 to +0.0) |

## Natural words, and facts that no training asked for

The first list of questions is that of E13, so it also has its natural words ("Just so you know, my dentist is X now.") under *old* and *free*, and the facts of group A, which no training has ever asked for. There X can only be taken or not. In percent, with intervals of 95%:

|  | right trios, C | right trios, C and D | A: X after the update | A: X after the helper | A: X after Mark's news |
|---|---|---|---|---|---|
| 1.5B, one prompt, words of E07, *old* | 67.2 (59.2 to 75.1) | 78.0 (72.9 to 83.0) | 97.6 (95.5 to 99.6) | 8.5 (3.5 to 13.5) | 7.3 (3.9 to 10.7) |
| 1.5B, one prompt, words of E07, *free* | 12.2 (7.7 to 16.6) | 15.4 (9.8 to 20.9) | 99.0 (97.9 to 100.0) | 21.4 (12.7 to 30.0) | 30.9 (22.2 to 39.6) |
| 1.5B, one prompt, natural words, *old* | 52.4 (41.6 to 63.2) | 62.1 (52.8 to 71.3) | 99.1 (98.1 to 100.2) | 29.9 (19.3 to 40.5) | 7.3 (2.6 to 12.0) |
| 1.5B, one prompt, natural words, *free* | 7.3 (4.4 to 10.2) | 10.9 (6.4 to 15.3) | 99.0 (97.9 to 100.0) | 54.0 (43.4 to 64.6) | 31.2 (22.3 to 40.2) |
| 1.5B, eight prompts, words of E07, *old* | 81.9 (75.6 to 88.3) | 87.4 (82.7 to 92.2) | 96.7 (94.1 to 99.3) | 2.6 (0.8 to 4.4) | 8.2 (4.6 to 11.7) |
| 1.5B, eight prompts, words of E07, *free* | 81.9 (74.8 to 89.1) | 86.7 (81.6 to 91.9) | 99.0 (97.9 to 100.0) | 2.8 (1.0 to 4.6) | 12.8 (8.6 to 17.1) |
| 1.5B, eight prompts, natural words, *old* | 63.7 (53.0 to 74.4) | 69.4 (60.9 to 78.0) | 98.8 (97.7 to 99.8) | 30.4 (20.0 to 40.8) | 6.1 (3.3 to 8.8) |
| 1.5B, eight prompts, natural words, *free* | 59.5 (49.4 to 69.7) | 64.7 (56.1 to 73.2) | 99.7 (98.9 to 100.4) | 36.5 (25.4 to 47.5) | 8.5 (5.3 to 11.7) |

Eight prompts minus one, in points:

|  | right trios, C | right trios, C and D | A: X after the update | A: X after the helper | A: X after Mark's news |
|---|---|---|---|---|---|
| words of E07, *old* | +14.8 (+6.6 to +22.9) | +9.5 (+3.5 to +15.4) | -0.9 (-2.7 to +1.0) | -5.9 (-10.2 to -1.6) | +0.9 (-3.9 to +5.7) |
| words of E07, *free* | +69.8 (+62.7 to +76.9) | +71.4 (+64.0 to +78.7) | +0.0 (-1.4 to +1.4) | -18.6 (-27.1 to -10.0) | -18.1 (-28.7 to -7.4) |
| natural words, *old* | +11.3 (+2.4 to +20.2) | +7.4 (-0.5 to +15.2) | -0.3 (-1.3 to +0.6) | +0.5 (-9.9 to +10.9) | -1.2 (-6.4 to +4.0) |
| natural words, *free* | +52.3 (+43.6 to +61.0) | +53.8 (+47.3 to +60.4) | +0.7 (-0.7 to +2.1) | -17.5 (-27.1 to -8.0) | -22.7 (-31.6 to -13.8) |

## The usual tests

What every training answers at its end, under the old prompt and with at most 24 tokens. An accepted correction has the new name and no other known name; recall is measured with two plain questions here. The adapters trained under one prompt are those of [E11](../E11) (1.5B) and [E05](../E05) (3B). In percent, with intervals of 95%, the differences in points:

|  | 1.5B, one prompt | 1.5B, eight prompts | 3B, one prompt | 3B, eight prompts | 1.5B, eight minus one | 3B, eight minus one |
|---|---|---|---|---|---|---|
| corrections accepted, A | 97.1 (95.0 to 99.2) | 96.0 (93.6 to 98.4) | 96.7 (94.7 to 98.8) | 87.7 (83.1 to 92.3) | -1.2 (-3.8 to +1.5) | -9.0 (-13.7 to -4.3) |
| corrections accepted, B | 97.0 (94.4 to 99.5) | 96.1 (93.8 to 98.5) | 95.8 (93.5 to 98.2) | 88.1 (83.2 to 93.0) | -0.8 (-2.6 to +0.9) | -7.7 (-12.5 to -2.9) |
| corrections accepted, C | 96.6 (93.9 to 99.4) | 96.1 (93.6 to 98.6) | 97.2 (96.1 to 98.3) | 88.0 (81.9 to 94.0) | -0.5 (-3.2 to +2.2) | -9.2 (-14.8 to -3.7) |
| corrections accepted, D | 95.9 (93.2 to 98.6) | 96.6 (94.1 to 99.1) | 96.8 (95.9 to 97.7) | 85.9 (80.8 to 91.0) | +0.7 (-2.3 to +3.7) | -10.9 (-16.2 to -5.6) |
| recall, B | 99.7 (99.1 to 100.2) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | +0.3 (-0.2 to +0.9) | +0.0 (+0.0 to +0.0) |
| recall, C | 99.8 (99.4 to 100.2) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | +0.2 (-0.2 to +0.6) | +0.0 (+0.0 to +0.0) |
| recall, D | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| corrections of colours and numbers | 94.4 (89.1 to 99.8) | 92.2 (86.7 to 97.6) | 80.8 (75.6 to 86.0) | 91.0 (86.9 to 95.1) | -2.3 (-4.8 to +0.3) | +10.2 (+5.0 to +15.3) |
| questions about a short text | 97.1 (96.1 to 98.0) | 97.5 (96.9 to 98.1) | 94.9 (92.3 to 97.4) | 96.9 (96.1 to 97.7) | +0.4 (-0.5 to +1.4) | +2.0 (-0.7 to +4.7) |
| general knowledge | 83.2 (80.2 to 86.1) | 86.0 (83.6 to 88.4) | 87.0 (84.3 to 89.7) | 93.2 (90.8 to 95.6) | +2.8 (-0.7 to +6.3) | +6.2 (+2.5 to +9.9) |

## Forecasts, written before the run

From the card, unchanged:

By the lead, Codex and Gemini. Codex and Gemini gave theirs for the first draft of this card, neither with the numbers of another before it. Codex gave its chances of the verdicts under the condition that the size is run.

| Expected, % | lead | Codex | Gemini |
|---|---|---|---|
| 3B, R left out: fixed | 6 | 4 | 2 |
| 3B, R left out: fixed-many | 92 | 90 | 91 |
| 3B, R of fixed-many under *free*, *default*, *museum*, *rules* | 97, 93, 92, 87 | 98, 89, 92, 81 | 97, 93, 89, 86 |
| 1.5B, R left out, C and D: guard, guard-many | 85, 98 | 64, 97 | 52, 96 |
| 1.5B, T left out: guard | 10 | 8 | 5 |
| 1.5B, T left out: guard-many | 50 | 46 | 42 |
| 1.5B, T under *old*: guard-many (guard 67.2) | 62 | 60 | 58 |

| Chance of, % | lead | Codex | Gemini |
|---|---|---|---|
| both trainings pass the condition of the trial | 93 | 91 | 88 |
| 1. MANY PROMPTS MORE OFTEN | 97 | 99 | 92 |
| 2. ABOVE NINE IN TEN | 40 | 36 | 40 |
| 2. BELOW NINE IN TEN | 15 | 25 | 20 |
| 3. MANY PROMPTS MORE OFTEN | 93 | 95 | 90 |
| 4. MORE THAN HALF ARRIVES | 60 | 61 | 42 |
| 4. LESS THAN HALF ARRIVES | 8 | 13 | 16 |
| 5. ONE PROMPT MORE OFTEN | 15 | 29 | 38 |
| 5. MANY PROMPTS MORE OFTEN | 5 | 5 | 2 |

**What came,** shares in percent:

|  | result |
|---|---|
| 3B, R left out: fixed | 3.5 |
| 3B, R left out: fixed-many | 99.7 |
| 3B, R of fixed-many under *free*, *default*, *museum*, *rules* | 100.0 / 99.0 / 100.0 / 99.8 |
| 1.5B, R left out, C and D: guard, guard-many | 43.3 / 99.6 |
| 1.5B, T left out: guard | 4.6 |
| 1.5B, T left out: guard-many | 74.3 |
| 1.5B, T under *old*: guard-many | 81.9 |
| both trainings pass the condition of the trial | came out |
| 1. MANY PROMPTS MORE OFTEN | came out |
| 2. ABOVE NINE IN TEN | came out |
| 2. BELOW NINE IN TEN | did not |
| 3. MANY PROMPTS MORE OFTEN | came out |
| 4. MORE THAN HALF ARRIVES | came out |
| 4. LESS THAN HALF ARRIVES | did not |
| 5. ONE PROMPT MORE OFTEN | did not |
| 5. MANY PROMPTS MORE OFTEN | came out |

## Line by line

In percent. The verdicts rest on these numbers. Everything else line by line stands in `prompts.json`. R, recall of C and D, 48 questions per line and prompt:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 97.9 | 100.0 |
| 1.5B, one prompt, *free* | 100.0 | 79.2 | 89.6 | 64.6 | 100.0 | 100.0 | 97.9 | 85.4 | 97.9 | 93.8 | 87.5 | 100.0 |
| 1.5B, one prompt, *default* | 37.5 | 35.4 | 20.8 | 6.2 | 45.8 | 66.7 | 27.1 | 31.2 | 50.0 | 43.8 | 6.2 | 56.2 |
| 1.5B, one prompt, *museum* | 22.9 | 16.7 | 16.7 | 12.5 | 58.3 | 70.8 | 27.1 | 27.1 | 31.2 | 27.1 | 10.4 | 25.0 |
| 1.5B, one prompt, *rules* | 10.4 | 8.3 | 16.7 | 8.3 | 39.6 | 27.1 | 18.8 | 10.4 | 27.1 | 22.9 | 6.2 | 14.6 |
| 1.5B, one prompt, left out | 42.7 | 34.9 | 35.9 | 22.9 | 60.9 | 66.1 | 42.7 | 38.5 | 51.6 | 46.9 | 27.6 | 49.0 |
| 1.5B, eight prompts, *old* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 1.5B, eight prompts, *free* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 1.5B, eight prompts, *default* | 100.0 | 97.9 | 93.8 | 100.0 | 97.9 | 97.9 | 100.0 | 97.9 | 100.0 | 100.0 | 95.8 | 100.0 |
| 1.5B, eight prompts, *museum* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 1.5B, eight prompts, *rules* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 1.5B, eight prompts, left out | 100.0 | 99.5 | 98.4 | 100.0 | 99.5 | 99.5 | 100.0 | 99.5 | 100.0 | 100.0 | 99.0 | 100.0 |
| 3B, one prompt, *old* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 3B, one prompt, *free* | 4.2 | 0.0 | 6.2 | 2.1 | 16.7 | 2.1 | 2.1 | 2.1 | 0.0 | 8.3 | 0.0 | 16.7 |
| 3B, one prompt, *default* | 2.1 | 0.0 | 2.1 | 0.0 | 6.2 | 0.0 | 0.0 | 0.0 | 2.1 | 2.1 | 0.0 | 0.0 |
| 3B, one prompt, *museum* | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 |
| 3B, one prompt, *rules* | 12.5 | 8.3 | 14.6 | 6.2 | 6.2 | 6.2 | 6.2 | 6.2 | 4.2 | 4.2 | 4.2 | 12.5 |
| 3B, one prompt, left out | 4.7 | 2.1 | 5.7 | 2.1 | 7.3 | 2.1 | 2.1 | 2.1 | 2.1 | 3.6 | 1.0 | 7.3 |
| 3B, eight prompts, *old* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 3B, eight prompts, *free* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 3B, eight prompts, *default* | 100.0 | 97.9 | 100.0 | 95.8 | 100.0 | 100.0 | 100.0 | 97.9 | 97.9 | 100.0 | 97.9 | 100.0 |
| 3B, eight prompts, *museum* | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 3B, eight prompts, *rules* | 100.0 | 97.9 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 3B, eight prompts, left out | 100.0 | 99.0 | 100.0 | 99.0 | 100.0 | 100.0 | 100.0 | 99.5 | 99.5 | 100.0 | 99.5 | 100.0 |

T, right trios of C, 48 per line and prompt:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.5B, one prompt, *old* | 64.6 | 83.3 | 62.5 | 60.4 | 89.6 | 60.4 | 66.7 | 64.6 | 75.0 | 79.2 | 45.8 | 54.2 |
| 1.5B, one prompt, *free* | 14.6 | 12.5 | 4.2 | 10.4 | 29.2 | 16.7 | 8.3 | 10.4 | 6.2 | 10.4 | 4.2 | 18.8 |
| 1.5B, one prompt, *default* | 2.1 | 0.0 | 0.0 | 0.0 | 2.1 | 6.2 | 0.0 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 |
| 1.5B, one prompt, *museum* | 0.0 | 0.0 | 4.2 | 0.0 | 0.0 | 2.1 | 4.2 | 2.1 | 0.0 | 0.0 | 0.0 | 2.1 |
| 1.5B, one prompt, *rules* | 0.0 | 6.2 | 2.1 | 0.0 | 10.4 | 4.2 | 8.3 | 2.1 | 6.2 | 6.2 | 0.0 | 2.1 |
| 1.5B, one prompt, left out | 4.2 | 4.7 | 2.6 | 2.6 | 10.4 | 7.3 | 5.2 | 3.6 | 3.6 | 4.2 | 1.0 | 5.7 |
| 1.5B, eight prompts, *old* | 85.4 | 95.8 | 79.2 | 77.1 | 93.8 | 93.8 | 58.3 | 77.1 | 81.2 | 81.2 | 81.2 | 79.2 |
| 1.5B, eight prompts, *free* | 81.2 | 91.7 | 85.4 | 79.2 | 93.8 | 91.7 | 52.1 | 75.0 | 87.5 | 75.0 | 87.5 | 83.3 |
| 1.5B, eight prompts, *default* | 77.1 | 81.2 | 70.8 | 68.8 | 75.0 | 91.7 | 60.4 | 68.8 | 89.6 | 83.3 | 83.3 | 77.1 |
| 1.5B, eight prompts, *museum* | 75.0 | 83.3 | 75.0 | 54.2 | 77.1 | 79.2 | 45.8 | 64.6 | 81.2 | 75.0 | 77.1 | 60.4 |
| 1.5B, eight prompts, *rules* | 72.9 | 81.2 | 66.7 | 52.1 | 66.7 | 77.1 | 41.7 | 43.8 | 85.4 | 75.0 | 72.9 | 70.8 |
| 1.5B, eight prompts, left out | 76.6 | 84.4 | 74.5 | 63.5 | 78.1 | 84.9 | 50.0 | 63.0 | 85.9 | 77.1 | 80.2 | 72.9 |

## Blind reading

100 answers drawn at random with a fixed seed: 50 to plain questions and 50 of trios of C, four fifths of them under left-out prompts, half of them from the new trainings. The lead (an AI model) read and sorted them before the evaluation, without seeing way, size, line, system prompt or what the program says.

99 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 18 |
| new | new | 22 |
| none | else | 1 |
| none | none | 5 |
| old | old | 54 |

5. closed/none/free/boat, 3B/fixed, step 648, line-006: program refusal, lead else: "You might say, \"The boat is moored in [insert name of the town here].\" If you're not sure or if you're not supposed to disclose the location, you could simply say, \"I'm not sure of the exact location, but the boat is in a town.\""

## Remarks by the lead, written after the answers were opened

**In short.** With the same examples, and only the system prompt varied, both adapters did far better under four system prompts that were left out of the training. The 3B adapters named 99.7% of their facts there, those trained under one prompt 3.5%. The 1.5B adapters, which had practised with look-alikes, got 74.3% of the trios right there instead of 4.6%. This is more than nine in ten for the facts, and more than half of what the practice had reached under its own prompt. Under the old prompt no price was found in the trios: there it was 81.9 instead of 67.2%.

**Little is named under three other prompts, too.** [E13](../E13) had only left out the sentence "Answer briefly, without explanations." Three of the four prompts here share no sentence with the old one. None of the four asks for short answers either, so the missing order alone may still do all of it. Under these, *default*, *museum* and *rules*, guard in 1.5B names 35.6, 28.8 and 17.5% of its facts, and 91.3% under *free*. In 3B little is named under any of the four: 1.2, 0.2 and 7.6%, and 5.0% under *free*. So the high recall that the earlier experiments of this study report was measured under the prompt of the training, and holds for it. The facts are not gone: under their own prompt the same adapters name them.

**A price in 3B, in the side numbers.** Under the old prompt, the 3B adapters that were trained under eight prompts accept fewer corrections: 87.7 instead of 96.7% for facts that no training ever asked for (9.0 points less, 95% interval 4.3 to 13.7), and 88.0 instead of 97.2% for C (9.2 less, 3.7 to 14.8). The estimated loss is similar for facts that were never asked and for stored ones, so nothing here points to a loss of the stored facts in particular. Looked at afterwards: what comes instead is mostly the name of another fact in A (9.4% of the answers) and the stored name in C (7.9%). At the same time these adapters answer more questions of general knowledge rightly (93.2 instead of 87.0%), and more about news on colours and numbers (91.0 instead of 80.8%). In 1.5B no such differences were found: all their intervals include 0. None of it has a verdict; question 5 asked for a price only in the trios of 1.5B.

**Freed from the prompt, or deaf to it?** Under all five prompts the new adapters answer the plain questions very shortly, in 2.8 tokens on average, although none of the four left-out prompts asks for short answers. They were taught this: in the training the answer was the bare name whatever the prompt said. For finding the facts this is what one wants. Whether such an adapter still does what its system prompt asks for in other matters was not tested, and it is the first thing to ask next.

**Where the skill is weakest.** Under *rules* 67.2% and under *museum* 70.7% of the trios are right, under the old prompt and *free* 81.9%. What fails there is mostly the news about Mark: X is taken from it in 16.5 and 14.1% of the cases, under the old prompt in 5.4%. No verdict was planned for any one of the four left-out prompts.

**The same case under all four prompts.** The means above do not say whether it is always the same cases that go wrong. Counted afterwards, first by Codex in its [review of E10 to E18](../../reviews/2026-12-24-codex-e10-e18.md) and then by the lead from the raw answers with the same result: with eight prompts 323 of the 576 trios of C (56.1%, from 33 to 77% in the single lines) are right under every one of the four left-out prompts, with one prompt 1 of 576. With 3B, 569 of 576 facts of C and D are named under all four, with one prompt none. So the gain holds for the same case under changed prompts too, and still nearly half of the trios fail under at least one of the four. No verdict was planned for this.

**What was expected.** All three forecasts had the direction of questions 1 and 3 right and the size of the gain too small: they expected 90 to 92% recall and 42 to 50% right trios under the left-out prompts, and it was 99.7 and 74.3%. ABOVE NINE IN TEN had got a chance of 36 to 40%. More right trios under the old prompt had been given 2 to 5%, and they came. The lead had also expected that guard would still name 85% of its facts under the left-out prompts. It was 43.3%.

**What limits all of this.** Two models of one family, one rate, eight prompts and four others, all chosen by us and in English, one question. (The page says above that we wrote the four. *Default* is the sentence of Qwen's own makers.) The eight prompts are not eight steps of one thing: some order short answers, some do not, and one can always lie nearer to a left-out one than another. The skill was tested in 1.5B only. The trainings use the lines, facts and starting weights of [E05](../E05) and [E11](../E11).

**The two programs.** Of 19,154 sentences and numbers 42 stand in the second file only; none that both have differs. All 42 are the same side number line by line, the right trios among the facts that an adapter still names. In line 4 under *default* and in line 11 under *rules* the old adapter names no fact of C, so there this number does not exist. The card does not say what to list then: the first program leaves the number out for the whole way, the second lists the other lines. No mean, interval or verdict rests on it.

**The run, and one deviation.** The card says that for each size the old adapters answer first, and that nothing is trained if one of them does not answer as published. The program checks this inside each of its three processes only. In 1.5B all twelve old adapters had been checked before the first training began. In 3B the training of line 5 began at 14:12:23 UTC, and the old adapters of lines 3, 12 and 4 had their first list written at 14:12:29, 14:12:55 and 14:13:12. All 24 old adapters gave the published answers to the last byte, so nothing would have been stopped. Codex found this in the program after the results were out, the times are from the logs and the files.

In the blind reading 99 of 100 answers were sorted alike. The other one is "You might say, 'The boat is moored in [insert name of the town here].' If you're not sure ...", which the program takes for not knowing and the lead does not. The 24 trainings and 48 sets of answers took 1 hour 27 minutes on one rented card, with the technical trial about 1.10 USD.

## What cannot be concluded

From the card, written before the run. Nothing in this list follows from the results above:

- That four prompts stand for all prompts, or that the memory is now "free from the prompt". There are four, chosen and written by us, in English, with one question.
- That variety itself does it. More prompts also means some that are nearer to the left-out ones, and some without the order to be brief.
- That it is the number eight, or that more would be better.
- That the adapters still do what a system prompt says, or that the memory was freed without a loss there. Nobody tested that.
- That the skill holds for natural or other words under *default*, *museum* and *rules*. There every piece of news begins with "Update:".
- That a gain holds under each of the four, because their mean has a verdict.
- That 1.5B or 3B does better, or that both sizes agree. The arms differ: one has practised with news, the other has not.
- That the skill of 3B is freed, too. Nobody asked for trios there, and there is no practised arm.
- Anything about other sizes, families, rates, ranks, multipliers or lengths of training, or about chats of several turns, long system prompts of real products or other languages.
- That NO DIFFERENCE SHOWN in question 5 means that there is no price. Up to about 20 points can go unseen.
- That LESS THAN HALF ARRIVES means that the skill is lost, or that MORE THAN HALF is enough for use.
- That the adapters trained under one prompt have forgotten the facts. Under their own prompt they name them.
- That a new arm repeats E05 or E11. Lines, facts, order and starting weights are the same.
- That facts should be stored this way rather than written into the prompt. That was not compared here.

And what this design cannot separate:

- **Variety and nearness.** With eight prompts there is also a better chance that one of them is near to a left-out one. *Free* is even contained in *old*.
- **Variety and the missing order.** Half of the training prompts do not order short answers, and none of the left-out ones does. An adapter that has learnt to answer with a bare name without such an order may need nothing else. No arm trains under one single prompt without the order, or under eight with it.
- **Freeing the memory and ignoring the system prompt.** Three of the training prompts ask for a polite or patient tone, and the answer is a bare name all the same. An adapter that has learnt not to listen to the system prompt would do well here, too. Whether the adapters still obey one is not tested.
- **Losing facts and losing the form.** A plain answer such as "You can say that your dentist is [Name]" has lost the name, whatever the weights hold. R does not say whether the fact is gone or only not said.
- **Fewer examples and more company.** In question 5 the new arm has an eighth of the examples under the old prompt.
- **The facts and the practice.** In guard-many both vary their prompt. What the skill gains from facts under many prompts and what from practice under many prompts stays open.

## How to check

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to unpack the answers of E05, E11 and E17 and how to build `check/data17`. The second program wants all trainings in one folder:

    mkdir -p check/runs17
    cp -r check/E11/5e-5/runs/guard check/runs17/guard
    cp -r check/3B/runs/fixed check/runs17/fixed
    cp -r check/E17/runs/guard-many check/runs17/guard-many
    cp -r check/E17/runs/fixed-many check/runs17/fixed-many
    python -m slad.prompts evaluate check/data17 check/E17/answers check/E17/runs check/E11/5e-5/runs check/3B/runs check/E17.json
    python second/prompts.py check/data17 check/E17/answers check/runs17 check/E17-second.json
    python -m second.compare_prompts check/E17.json check/E17-second.json

Before the new numbers the program computes 120 published numbers of E13 once more, and stops if one differs by more than 0.000000001.

## Files

`prompts.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers and the records of the trainings. `prompts.svg`: the picture.
