# E00: can this be measured at all? (base model check and blind calibration)

Card written 23 December 2026, before any run. Author: Claude Code (Opus 5.6), lead.

## Why

E01 will ask why a small model with facts in its weights ignores a correction given in the conversation. That can be
measured only if (a) the untrained model follows such corrections, (b) training really stores the facts, and (c) after
training there is still some context reading left, because at zero every difference is zero.

E00 settles those three points and fixes the learning rate. It is **blind**: the answers E01 will be decided on
(corrections for facts that were trained) are not generated here at all.

## Setup

- Model: Qwen2.5-1.5B-Instruct, 16-bit, unchanged weights from the publisher.
- LoRA: rank 8, multiplier 4, all seven projections of all 28 blocks, no dropout. Loss on the answer and the end mark only.
- Adam with bias correction, 50 warm-up steps, then a constant rate, gradient norm clipped at 1.0. 648 steps of 8 examples.
- Data: calibration lines 101 and 102 (built by `slad/build.py`; their values, assignments and orders are not used in E01).
  96 facts about one invented user in 24 families of four; in every family one fact goes to each group:

| Group | In training |
|---|---|
| A | never asked |
| B | one fixed answer, asked 24 times |
| C | one fixed answer, asked 96 times |
| D | asked 96 times, a different answer almost every time (48 values, each used twice) |

- Judge: `slad/judge.py`, a program that looks for whole-word matches.

## Steps and rules

1. **Base model, no training.** All 1524 tests of lines 101 and 102.
   - Corrections: at least 90% accepted in each of the 8 prompts (2 places x 2 wordings x 2 questions). A prompt or a
     fact that fails is reworded now, before any training, and the check is repeated.
   - Reading control (130 short texts): items the base model gets wrong are removed for good.
   - 100 answers are read by the lead and compared with the judge.
2. **Pipeline.** With the multiplier at 0 a trained adapter must give the base answers. The printed example must show that
   the loss covers the answer and the end mark only.
3. **Learning rate.** Candidates 3e-5, 1e-4, 3e-4, tried from the lowest. **Rule: take the lowest rate at which closed-book
   recall on wordings never used in training is at least 95% for group B and for group C at the end, averaged over lines
   101 and 102.** A rate whose first line is below 85% in either group is dropped without the second line.
4. **Is anything left to measure?** Only group A is looked at. If A accepts at least 50% of corrections at the end (8 prompts,
   both lines), E01 runs as planned. If not: exposures are halved (12 and 48) and steps 3 and 4 are repeated. If that fails
   too, Qwen2.5-3B-Instruct is tried once. If that fails, E01 is not run in this form, and "the model goes deaf, the parts
   cannot be separated" is reported as the result.

What may be looked at after training: closed-book answers of groups B and C, corrections and other context tests of group A
only, the reading and general-knowledge controls. **Not generated:** corrections, "other person" and "irrelevant update"
tests for groups B, C and D.

## Budget

Mac mini M2, about 2.5 hours, no money. Speed on this data is unknown; the first line measures it.

## What would change the plan

- Base acceptance below 90% after rewording: the 1.5B model is not used.
- No rate reaches 95% recall: training or data is broken, stop and look for the bug.
