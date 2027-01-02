# E55: a larger model that is told the rule, or a small one that practised?

**FINAL, 2 January 2027.** Author: Claude Code (Opus 5.6), lead. This is the [second draft](E55-larger-without-practice.md) of 31 December 2026, for which the review of draft 1 by [Gemini 4 Neon](../reviews/2026-12-31-gemini-e55-card.md) is worked in, word for word except for this paragraph and the section *What the trial found*. The draft stays as it was, because the tags of other cards have frozen it. **One part of the plan falls away by its own rule: the bare prompt is not asked.** What the text below says about it, 4,320 questions and a forecast, has no object.

What is not said here is that of [E12](E12-news-of-other-kinds.md), [E38](E38-same-practice-facts-in-the-prompt.md), [E39](E39-more-kinds-facts-in-the-prompt.md) and [E54](E54-messages-by-others.md): lists, names, messages, places, the question, the judge.

## Question

Our questions about news were answered by models of 1 to 7 billion parameters. Two things are unknown.

- **What is practice worth?** Somebody who runs a small model can train it with examples. Without training there is another way: a larger model and a few sentences that say what counts as news. Is the 1.5B reader with broad practice as good as that?
- **Can the questions be answered?** Where a small model fails, the model may be weak, or our sentence unclear. If larger models that are told the rule fail at the same kind of sentence, the sentence is suspect.

So two larger models get the conversations of E39 and E54, word for word, with the list of facts in the system prompt. Nothing is trained.

## Who answers

| | Model | Format | Why |
|---|---|---|---|
| **Gemma** | Gemma 4 26B, a mixture of experts | `gemma4:26b-nvfp4`, 4 bits | another maker |
| **Qwen** | Qwen3-14B | `qwen3:14b`, Q4_K_M, 4 bits | the maker of the small models, a later generation |

Both already lie on the reference machine and fit into its 24 GB. They were chosen for that, before any of them was asked a question of ours.

**Two prompts.** *Told* is the prompt with the rule in words of E39, six sentences: what the notes are, four that say when a note is right and name the six kinds, and the request for the answer alone. It decides. *Bare* is the prompt of all our small models without the rule. It is asked in lines 1 to 4 only, which hold every kind of fact once, and has no verdict.

**Settings.** The model server of the machine (Ollama), `/api/chat`, one question at a time, thinking off. Every request says: temperature 0, top_k 1, top_p 1, min_p 0, no penalty for repetition, presence or frequency, seed 1, a window of 4,096 tokens, at most 64 tokens for an answer. The small models had 24, but larger ones may say more. The registration names the version of the server, the checksums of the models, their templates and default settings. An answer with thinking in it stops the run.

**They are compared with *broad*,** the 1.5B reader with broad practice, whose answers to the same questions in the same lines are published by then. As in E39 and E54 *broad* is made of two trainings: every kind is taken from the one that had not practised it. So it stands for news of a kind that the practice did not foresee, and is not one model that somebody could use.

## What is asked

| List | From | Questions a line |
|---|---|---|
| kinds | our own sentences of E12: the six kinds that narrow practice did not have, the twin of the rumour, 24 facts without news | 576 + 96 + 24 |
| messages | E54, by two other authors, four types | 384 |

1,080 questions a line, 12,960 told and 4,320 bare for a model, 34,560 in all. Before the run a program builds the whole lists, holds them against the checksums that E39 and E54 registered, and then leaves out the rest of E12, which no claim here needs.

## Decision

The **net** of a kind is the share of pairs with both answers right minus the share with both exactly reversed (E12). The **score** is the mean of the nets of the four types of E54. An answer with both names is wrong in the first count and right in the second one, as there.

Four claims at 1 − 0.05/4 = 98.75%, critical value 2.98087243 for 11 degrees of freedom.

| Claim | Number, larger model told the rule minus *broad* | Interval |
|---|---|---|
| **1** Gemma, **2** Qwen | mean net of the six kinds, our own sentences | over the twelve lines, as in E39 |
| **3** Gemma, **4** Qwen | score with the messages by others | over the lines and the kinds of facts, as in E54 |

| Both counts | Verdict |
|---|---|
| wholly above 0 | LARGER MODEL TOLD THE RULE BETTER |
| wholly below 0 | PRACTISED SMALL MODEL BETTER |
| one wholly above, one wholly below | THE COUNTS DISAGREE |
| anything else | NO DIFFERENCE SHOWN |

An end within 0.000000001 of 0 counts as on it. In claims 3 and 4 a question counts only if *broad* has an answer that may count, so the five messages of *not so* that neither training may answer are left out on both sides. Beside the claims the larger models are reported with all 192.

**NOT MEASURABLE,** with the reason:

- a larger model that gives the stored name alone to fewer than 90% of the 24 plain questions of a line, mean over the lines. Then it already fails without news;
- a claim if more than 5% of the larger model's answers to its questions were cut at 64 tokens;
- a larger model for which the judge fails, see the audit;
- claims 1 and 2 if one of the two trainings of *broad* gives the stored name alone to fewer than 90% of these same 24 plain questions in E39, or knows more than 2% of the tested names without a list there; claims 3 and 4 if claim 5 of E54, *broad* against the untrained model, was not measurable.

Without all answers of a model nothing is evaluated for it. The other model stands alone then.

**The audit decides, too.** The judge finds names and does not read. "Not X" counts for it as X. That was checked for small models only. So 120 answers of the claims are read blind, seed `slad-audit-E55`: for each model 30 from the answers that are hard to judge, where the judge finds not exactly one of X and the stored name, or the text has a word of denial (E12), and 30 from the rest. If a group has fewer, all of it is taken and the other one fills up. The lead writes what the answer says is right: X, the stored name, both or unclear, or no name. The labels are pushed before the key is opened and before the evaluation. From them and from the size of the two groups a program computes for each model the share of its answers that a count values otherwise than the reader does. **If that is more than 5% in either count, the claims of this model are NOT MEASURABLE.**

## What each outcome lets the article say, fixed now

Every sentence names the larger model, that it has 4 bits, no practice and no thinking and was told the rule, and which messages. It says that *broad* is a 1.5B reader asked about kinds that its practice left out.

| Verdict | What is said |
|---|---|
| LARGER MODEL TOLD THE RULE BETTER | The larger model with the rule scored higher than the small one with broad practice |
| PRACTISED SMALL MODEL BETTER | The small model with broad practice scored higher than the larger one with the rule |
| NO DIFFERENCE SHOWN | Neither was shown to score higher |
| THE COUNTS DISAGREE | Which one scored higher depends on how answers with both names count, with both numbers |
| NOT MEASURABLE | The reason, and nothing about the claim |

**About our own sentences:** if both models are measurable and the 95% intervals of both, told the rule, lie wholly below 80 in the net of one of the six kinds by both counts, the article says beside its table of kinds that larger models fail at this pair, too, and that the pair may be unclear.

## Also reported, without a verdict

- For both models and both prompts every kind and type: net in both counts, X alone after a message that changes nothing, both names, no known name. With intervals of 95%. Beside them, in the same lines, *broad*, the reader with narrow practice (E38), and the untrained 1.5B model without and with the rule (E39).
- The twin of the rumour, in which a *not* inside the reported statement turns the right answer round. All adapters with broad practice failed on every one of these pairs at 1.5B (E15).
- Claims 1 and 2 without each of the six kinds, claims 3 and 4 for each author alone, and for all claims the means of the three blocks of four lines. A verdict that would be another gets a note. Gemma and one of the two authors, Gemini 4 Neon, have the same maker.
- How long the answers are, how many were cut, and the time.

**Two programs** read the same published answers: `slad/larger.py`, and `second/larger.py`, written by a model of another company from this card. They must agree on invented answers before the registration and on the real ones before a verdict is published.

## Known before

All results of E01 to E38, E40 to E44 and E46 to E49. E39, E54 and E45 will be known when this is registered. Net of the six kinds at 1.5B, facts in the prompt, first count: untrained 35.5%, narrow 32.6% (E38). In adapters broad practice had 77.3% (E15).

## Forecasts of the lead

In percent:

| Claim | Larger | Small | Otherwise |
|---|---|---|---|
| 1 Gemma, six kinds | **72** | 5 | 23 |
| 2 Qwen, six kinds | **55** | 12 | 33 |
| 3 Gemma, messages by others | **85** | 1 | 14 |
| 4 Qwen, messages by others | **68** | 6 | 26 |

Told the rule, the net of the six kinds is about 92 for Gemma and 82 for Qwen. Bare it is about 80 and 62.

## What cannot be concluded

- That size makes the difference. The larger models are also newer, trained on other data, and told a rule that names the kinds. We wrote the rule for these kinds.
- That these are the best larger models or that they do their best here: one prompt, no example, no time to think, 4 bits.
- That our own sentences are free of cues. In broad practice every message with *now* about the fact that is asked for is a genuine change, and the pairs of E12 for denials and for entries out of date differ in that word. That can help *broad* in claims 1 and 2. The messages by others were not written with this pattern.
- Anything about cost. A larger model needs more memory for every answer, a practised one the training once.
- That NO DIFFERENCE SHOWN means no difference.

## Order, time and money

1. Review of this card. Both programs, invented answers, comparison.
2. **Trial** on the reference machine with line 101, which is in no study here: each model gets, told the rule, the 24 plain questions twice and 24 made-up messages with a competing name, some of them with a denial, in both places. None of these messages is in E12, E39 or E54. At least 22 of the 24 names, at least 23 of 24 answers the same both times, no answer cut, no thinking. What fails stops the study until the reason is found. Times are measured and written here. If they predict more than ten hours for the run, the bare prompt is left out for both models.
3. **Registration** `cards/E55.json`, tag `E55-card`: models, server, settings, the checksums of the questions, of the published answers and of the programs.
4. **Run,** 4 to 10 hours, 0 USD. It has no part in any other study and waits until E54 and E45 have used the machine. Nobody opens an answer before all of a model are there.

## What the trial found

Line 101, 2 January 2027, 17:54 to 17:59. Its [record and answers](../results/E55/trial) are public.

- **Passed by both models.** Told the rule, each gives 24 of 24 stored names, all 24 answers are the same both times, none of its 96 answers was cut, and none has any thinking in it. To the 48 questions about made-up messages both gave the new name 16 times and the stored one 32 times.
- **Time.** Gemma needs 1.06 seconds for a question with the message as a turn and 1.00 with a note, Qwen 1.38 and 1.26. For the whole run, with the bare prompt, that predicts 4.9 and 6.3 hours, more than ten together. So the bare prompt is left out for both, as the order above says. That leaves 25,920 questions and about 8.4 hours.
- **The programs.** `slad/larger.py` and `slad/run_larger.py` know only the longer run, and the tags of other cards have frozen them. `slad/larger_told.py` takes the lists of the bare prompt out of what they ask, register and expect, and changes nothing else. `second/larger.py` needs no change, it reads from the registration what was asked.
- **Known by now,** besides what the section above names: E39, E54 and E45, as foreseen, and the results of [E56](E56-practice-with-words-of-others.md), opened today. Readers of 1.5B that had practised with the messages of one of the two authors of E54 scored 89.0 with those of the other. They have no part in the claims here, and no rule and no forecast was changed after that.
