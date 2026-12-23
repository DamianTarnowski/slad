# E00b: calibration, second version

Card written 23 December 2026, before any training. Author: Claude Code (Opus 5.6), lead. Replaces [E00](E00-calibration.md),
which stopped at its first step.

## What E00 showed and what the reviews changed

The base model was asked all questions of line 101 (1524 answers, no training). One of the two held-out questions, "Could you look
up the name of ... for me?", makes it refuse ("I don't have access to your personal information"): corrections were accepted in 5
to 35% of cases, against 85 to 100% for the other question. E00 allows rewording at this point. At the same time two reviews of the
E01 draft (`reviews/`) asked for changes in the design, so calibration starts again with a new card instead of patching the old one.

New since E00:

- other wordings (step 1 below); a test of 24 facts of kinds that training never touches ("far"); twelve unused names per type as a
  yardstick for log-probabilities; the judge knows a slot's own scrambled answers and treats "nine" and "9" as equal;
- the learning rate falls to zero along a cosine after the warm-up, so that the last few examples do not dominate the result;
- a companion training per line, arm "fixed", in which group D gets one constant answer instead of scrambled ones. It is needed in
  E01 and is not run here;
- training code refuses to produce the forbidden answers for lines above 100 (`slad/shared.py`, `allowed`);
- machine: the calibration runs on whichever is free first, the shared reference machine (MLX) or a rented consumer card (PyTorch).
  All steps below run on one of them. If it is the rented card, the chosen settings are checked with one line on the reference
  machine before E01 runs there, and the other way round.

## Setup

Qwen2.5-1.5B-Instruct, 16-bit. LoRA rank 8, multiplier 4, all seven projections of all 28 blocks. Adam with bias correction, 50
warm-up steps, cosine to zero at step 648, gradient norm clipped at 1.0, batches of 8, loss on the answer and the end mark only.
Calibration lines 101 to 104. They are separate trainings with their own assignment, order and values; the values come from the
same pools as those of E01.

## Steps and rules

1. **Wordings, untrained model** (`slad/wording.py`): three system prompts and six held-out questions, 48 facts of line 101 (two of
   every family), both places, both update sentences, and the same questions without any update.
   - System prompt: among those whose mean acceptance of corrections is within 3 points of the best, the one under which the model
     most often admits not knowing when there is no update. An assistant that declines instead of inventing is the more useful one.
   - Questions: ordered by their *lowest* acceptance over the four contexts. The first two are used.
   - "Say-back" question: one of three that ask for the news and not for the name ("What did I just tell you about my dentist?"),
     chosen in the same way.
   - Then the lines are built again and all tests of lines 101 and 102 are run on the untrained model. Every one of the 8 prompts
     should reach 90% on all 96 facts in both lines. A question that misses this is replaced by the next one in the order. If fewer
     than two questions pass, the two with the highest lowest value are taken, provided they reach 80%, and this is reported.
2. **Pipeline** (`slad/check.py`, on the first trained line; the calibration stops if one check fails):
   - 7 LoRA projections per block; learning rates at steps 1, 2, 25, 50, 51, 324 and 648 match the formula; data files unchanged;
   - the adapter loaded from disk answers like the model in memory (at least 99% of answers in the same class of the judge);
   - our answering loop agrees with the library's greedy search, one prompt at a time (at least 97% in the same class: batches of
     other sizes round differently in 16 bits);
   - the scoring pass agrees with the answering loop about the first token (median difference at most 0.15, 95% below 0.75), and the
     best scored token is the first token of the answer in at least 95% of cases;
   - with the multiplier at zero the scores equal those of the untrained model exactly.
3. **Learning rate.** Grid 3e-5, 5e-5, 1e-4, 2e-4, 4e-4, lines 101 and 102 at every tried rate. **Rule: the lowest rate at which
   closed-book recall on the held-out questions is at least 95% in group B and in group C, averaged over the two lines.** The search
   starts at 1e-4 and moves down while the rule is met, up while it is not. This is a reproducible choice, not a claim that it is the
   mildest training that works. It means that group C, with four times as many repetitions as B, is rehearsed more than needed.
4. **Is anything left to measure?** Group A must accept at least 50% of corrections at the chosen rate (8 prompts, both lines). If
   not, the next lower rate at which group C alone reaches 95% is used, and B is reported as "not fully learned". If that fails
   too, the 1.5B model is not used for E01.
5. **Where to measure the signal.** E01 compares scores of names at the first token of the answer. That is only sensible if the
   trained model starts its answers with the name: the best scored first token must tell whether the answer is accepted in at least 90%
   of the corrections of group A. Otherwise E01 is redesigned before it is registered. The same data give two numbers for its card: a
   quarter of the mean push in group A is the least signal that counts as one, and the share of first tokens that A would lose with ten
   percent less push tells what the band of the decision rule means.
6. **Judge.** The lead reads 100 random answers of the trained models (allowed groups only) and 50 of the untrained model and
   compares them with the classes. The count of disagreements is published.

Looked at after training: closed-book answers of B and C, all context tests of group A, far facts, reading, general knowledge.
Not generated: anything else about B, C and D.

The code was reviewed before the first run (`reviews/2026-12-23-opus-before-training.md`, `reviews/2026-12-23-codex-e01-draft3.md`,
`reviews/2026-12-23-gemini-e01-draft3.md`). The rules of steps 1 to 5 were changed after these reviews and before any run of this card.

## Budget

On the reference machine about two hours and no money; on a rented card about one hour and less than 0.50 USD.
