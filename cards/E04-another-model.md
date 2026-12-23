# E04: the same question, another model

**DRAFT 1, 23 December 2026.** Written before the first training of E01, so without any result of a trained model. It becomes final before its first run,
which is its own calibration. Author: Claude Code (Opus 5.6), lead.

## Question

[E01](E01-weaker-or-outvoted.md) asks in one model whether corrections of stored facts arrive weaker at the answer or are outvoted. **Does a model made by
others from other data give the same verdict?**

One model is one model, says the constitution. Two are only two, but they show whether the answer of E01 hangs on Qwen2.5.

## Model

**SmolLM2-1.7B-Instruct** by Hugging Face, chosen before it was run here even once. The criteria: another maker and other training data, 1 to 2 billion
parameters, trained for conversations with a system prompt, a licence that lets everybody repeat this (Apache 2.0, no registration), and blocks built like
those of the first model, so that the programs of E01 run without any change.

| | Qwen2.5-1.5B-Instruct (E01) | SmolLM2-1.7B-Instruct |
|---|---|---|
| Blocks, width | 28, 1536 | 24, 2048 |
| Attention | 12 heads share 2 sets of keys and values | 32 heads, each with its own |
| Projections with an adapter | 196 | 168 |
| Vocabulary | 151,936 | 49,152, cuts names in other places |

Known so far, from the tokenizer alone: in every group 98 to 100% of the corrections of lines 1 to 12 can be scored, as with Qwen. On a tiny random model of the
same build, the answering loop and the signal agree with a slow calculation.

There is no list of substitutes. If this model fails its calibration, E04 ends with that result, and another model gets a card of its own. Otherwise one could go on
until a model gives the wanted answer.

## What stays and what is chosen anew

Everything of E01 stays: facts, values, groups, lines 1 to 12, both arms, order and wordings of the training, rank 8, multiplier 4, 648 steps, tests, judge,
signal, definitions, both programs, the audit, and the rule with all its limits except one.

Four things depend on the model. They are chosen by the rules of [E00b](E00b-calibration.md), as they stood when E01 was registered, by the same program and on
the same lines 101 and 102:

- system prompt and test questions, on the untrained model (step 1);
- the checks of the programs (step 2);
- the learning rate (step 3);
- the least push that counts as a signal, a quarter of that of group A (step 5).

The calibration ends the experiment where E00b says so: fewer than two questions with 80% of the corrections accepted by the untrained model, no rate that
teaches the facts and leaves group A with 50%, or answers that do not begin with the name. None of its steps looks at corrections of stored facts.

The chosen values go into `cards/E04.json`, together with the checksums. That file is pushed and tagged after the calibration and before the first
training of lines 1 to 12. This card is not edited any more once the calibration has started.

## Decision

**For this model:** the rule of E01, with the same six verdicts and the same nine comparisons.

**Between the models:** both studies use the same facts, names, groups and orders, so they are compared line by line. q = r of Qwen2.5 divided by r of
SmolLM2 in the same line, averaged over the twelve lines as logarithms, with a 95% t-interval.

| Verdicts of E01 and E04 | What may be written |
|---|---|
| the same one of WEAKER, ABOUT EQUAL, STRONGER | "In both models", with their names and both intervals |
| two different ones of these three | "It depends on the model" if the interval of q does not contain 1. Otherwise both verdicts, and that a difference between the models was not shown |
| any other pair | both verdicts as they stand, and nothing about agreement |

q is published in all three cases. Its size is not a verdict: the two models also differ in learning rate and wordings.

Nothing is said about language models in general, about bigger models, or about the reason for a difference.

## When

After E01, E02 and E03, whatever their verdicts. The card is withdrawn only if they reveal an error in the design; the reason would be written here and in the
journal before any run.

## Predictions, written before the first training of E01

| | Lead (Claude) |
|---|---|
| SmolLM2 passes its calibration | 60% |
| if so: push S / push A, arm fixed | 0.78 |
| if so: WEAKER / ABOUT EQUAL / UNCLEAR / NOT MEASURABLE / other | 45 / 15 / 22 / 14 / 4% |
| if both models get one of the three clear verdicts, it is the same | 80% |

The likeliest failure is the first step: this model may ignore a note in the system prompt.

## Budget

On the reference machine about three hours for the calibration and twelve for the trainings, no money. On a rented card about two hours and less than
one dollar, but then with E01 repeated there or with the warning that the machines differ, too.
