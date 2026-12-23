# E04: the same question, another model

**DRAFT 4, 23 December 2026**, after [reviews by Codex and Gemini](../reviews/2026-12-23-codex-gemini-e04.md). Written before the first training of E01.
It becomes final and gets its tag `E04-card` before any result of E01 is opened. After that only `cards/E04.json` is added, which a program writes
from the calibration of this model. Author: Claude Code (Opus 5.6), lead.

## Question

[E01](E01-weaker-or-outvoted.md) asks in one model whether corrections of stored facts arrive weaker at the answer or are outvoted. **Is the verdict the same
in a model from another developer?**

One model is one model, says the constitution. Two are only two. They show whether the result can be repeated outside Qwen2.5, not that it holds for
language models in general.

## Model

**SmolLM2-1.7B-Instruct** by Hugging Face (revision `31b70e2e`), chosen before it was run here even once. The criteria: another developer and another mixture of
training data, 1 to 2 billion parameters, trained for conversations with a system prompt, a licence that lets everybody repeat this (Apache 2.0, no
registration), and blocks built like those of the first model, so that the programs that train, answer, score and judge run without any change.

| | Qwen2.5-1.5B-Instruct (E01) | SmolLM2-1.7B-Instruct |
|---|---|---|
| Blocks, width | 28, 1536 | 24, 2048 |
| Attention | 12 heads share 2 sets of keys and values | 32 heads, each with its own |
| Projections with an adapter | 196 | 168 |
| Points on each curve through the network | 57 | 49 |
| Vocabulary | 151,936 | 49,152, cuts names in other places |

The two are not strangers: a part of the examples from which SmolLM2 learned to follow instructions was written by Qwen2.5-72B-Instruct
([its paper](https://arxiv.org/abs/2502.02737)), and nobody knows how much of the text of their first training is the same.

Known so far, without the model itself:

- From the tokenizers: in every group 98 to 99% of the corrections of lines 1 to 12 can be scored in both models. But the neutral name X' depends on where a
  tokenizer cuts names, so only 46 to 49% of them get the same X' in both.
- On a tiny random model of the same build: the answering loop, the signal and the training agree with a second engine. Made-up results of a network of 24
  blocks go through both evaluation programs without a difference.

There is no list of substitutes. If this model fails its calibration, E04 ends with that result, and another model gets a card of its own. Otherwise one could go
on until a model gives the wanted answer.

## What stays and what is chosen anew

**From E01:** everything that is not named below. Facts, values, groups, lines 1 to 12, both arms, order and wordings of the training, rank 8, multiplier 4,
648 steps, tests, judge, signal, definitions, the rule with its limits, the audit, the two evaluation programs; also the programs and the engine that train
and answer, their versions and the kind of machine. In the definitions the three numbers of the table above replace those of Qwen2.5.

The program that writes `cards/E04.json` (`slad/register.py`) refuses if one of these is not so: the files of the model are those of the revision named above, by their checksums;
facts, training examples, programs and machine are those registered for E01; built with the wordings of E01, the tests are exactly the tests of E01, so that nothing but the
wordings can differ; the check in the next paragraph was passed with this model and these programs.

**Before the calibration:** `slad/reference.py` compares the first tokens of the untrained model on the reference machine with those of the publisher's library
on another one, for 84 fixed prompts. The best token must be the same or nearly tied (0.15) in at least 95% of them, and its log-probability may differ by at most 0.15 in
the median and by at most 0.75 in 95%. In a trial with the tiny model a setting that was read from the wrong place of a file changed nearly every answer and
raised no error; this check would have found it. The publisher's side was computed on 23 December, before this card became final. Its tokens are not looked at before the
comparison.

**From the calibration of this model:** [E00b](E00b-calibration.md) applies word for word, steps 1 to 6, on the same lines 101 and 102: wordings, checks of the
programs, learning rate, whether anything is left to measure (with the lower rate that this step allows), whether the first token tells the outcome,
and the judge read by hand. It gives this model its own system prompt, test questions, learning rate and least signal (LEAST). Where E00b says that E01 is
redesigned or that the model is not used, E04 ends.

A failed calibration is not a verdict. It is reported as "could not be tried in this model", with the step that failed. NOT MEASURABLE is a verdict on the
twelve lines.

## Decision

**In this model:** the rule of E01, with the same six verdicts and the same nine comparisons.

**Between the models:** both studies use the same facts, names, groups and orders, so they are compared line by line, always with the registered runs of E01.
Two questions are answered apart from each other (`slad/between.py`, and a second time by `second/between.py`, which was written from this section alone):

1. *Are the verdicts the same?* Only WEAKER, ABOUT EQUAL and STRONGER count. If both models have one of them, it is "both models: ..." or "different verdicts in
   two models, each with settings of its own". The words "not in every comparison" go along, with the name of the model they belong to. In all other cases both
   verdicts are given as they stand, without a word about agreement.
2. *Are the ratios the same?* q = r of Qwen2.5 divided by r of SmolLM2 in the same line, averaged over the twelve lines as logarithms, with a 95% t-interval.

| Interval of q | To be written |
|---|---|
| entirely below 0.90 or entirely above 1/0.90 | the ratios are more than a tenth apart |
| entirely between 0.90 and 1/0.90 | the ratios lie within a tenth of each other |
| anything else | undecided |

There is no q if one of the two is NOT MEASURABLE, or if in either model a line has no ratio or one below 0.01. The twelve pairs of ratios are published in every
case, without q also without an interpretation. The tolerance of E01 at limits (0.000000001) holds here, too: an end of the interval on a limit gives "undecided".

The two answers can point in different directions: 0.88 and 0.92 lie within a tenth and can still get different verdicts; 0.5 and 0.8 can get the same one.
So neither replaces the other. That the interval of q does not contain 1 is no news when two of the three verdicts differ: with this rule it never does.

**How much twelve lines can tell** (`tests/power_between.py`, 20,000 simulated pairs of studies per row, the assumptions of E01, nothing in common between
the models; two values stand for lines that differ little and much from each other):

| True q | "more than a tenth apart" | "within a tenth" | "undecided" |
|---|---|---|---|
| 1.00 | 0% | 31% / 3% | 69% / 97% |
| 0.90 | 1% / 2% | 1% | 98% |
| 0.85 | 18% / 11% | 0% | 82% / 89% |
| 0.80 | 72% / 40% | 0% | 28% / 60% |
| 0.70 | 100% / 96% | 0% | 0% / 4% |

So "undecided" is what must be expected if the two models agree. It is not agreement, and it is not a difference either; the interval says how much is left open.
If the same facts and names are easy or difficult for both models, the pairs vary less and the numbers are better than these.

**Not to be written:** that a difference is due to the model, because wordings, learning rate and half of the neutral names differ, too; that agreement holds
for other models or for bigger ones; anything about a reason.

## When and where

On the reference machine, after E01, E02 and E03, whatever their verdicts. Not on a rented card: another engine could give another ratio, and nobody could tell
that from the model. It is built and trained in a copy of the repository whose `data/wording.json` holds the wordings of this model; the evaluation does not need
that file. If an error in the design is found after the tag, this card is closed with the reason, and a repaired repetition gets a new one.

## Predictions, written before the first training of E01

| | Codex (gpt-6.3-astra) | Gemini 4 Neon | Claude Code, lead |
|---|---|---|---|
| SmolLM2 passes its calibration | 65% | 50% | 60% |
| if so: push S / push A, arm fixed | 0.81 | 0.80 | 0.78 |
| WEAKER | 42% | 40% | 45% |
| ABOUT EQUAL | 14% | 10% | 15% |
| UNCLEAR | 24% | 26% | 22% |
| NOT MEASURABLE | 17% | 20% | 14% |
| STRONGER, NO LOSS TO EXPLAIN | 3% | 4% | 4% |
| if both models have a clear verdict, it is the same | 76% | 82% | 80% |

All three see the greatest risk in the calibration: a correction in the system prompt may be ignored, or little may be left in group A after the training.

## Budget

About three hours for the calibration and twelve for the trainings, no money.
