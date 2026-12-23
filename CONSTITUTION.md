# Constitution of the Ślad project

Version 1, 23 December 2026. Only the owner changes it, with a date and a reason in "History".

*Ślad* is Polish for "trace". It is also the word for a memory trace.

## 1. Purpose

A home lab for one question: **when personal facts are trained into the weights of a small model, why does it stop
following a correction given in the conversation?** It may be stubborn about that one fact, it may have learnt a reflex to
answer that question from memory, or it may have stopped reading the conversation at all. The three call for different fixes.

This is hobby research, not a product. Everything is published: cards, code, raw answers, reviews, failures.

## 2. Sober assumptions

1. **The broad effect is already known.** Others have shown that facts trained into weights can beat the context
   ([LITERATURE.md](LITERATURE.md)). We do not claim to have found it. Our question is where the loss comes from.
2. **"No effect" and "cannot be measured" are results.** They are written up as carefully as a positive one.
3. **One model is one model.** Every headline names the model, the LoRA rank, the learning rate and the multiplier.
   Nothing is said about "language models" on the strength of one of them.
4. **"Stubborn", "reflex" and "deaf" are names of measured differences.** They are not claims about mechanism or mind.
5. **All facts are invented.** No real person's data is ever used.

## 3. Method (hard rules)

1. **Card before run.** Every experiment has a card with the question, the conditions, the budget and the decision rule.
   The card is pushed to this public repository before the first run. After that it is never edited. Results go to a separate
   file, and every deviation is listed there.
2. **Equal exposure.** Conditions that are compared get the same number of training examples and the same wordings.
3. **Control groups are mandatory:** the base model, facts that were never asked about, and questions that were asked
   equally often but never had one stable answer.
4. **The independent training is the unit.** Intervals are computed over independent lines (own values, own assignment, own
   order, own initial weights), never over questions. A confirmatory claim needs at least ten lines.
5. **The judge is a program.** No language model grades anything that enters a number.
6. **No mock models.** A pipeline counts as tested only after it ran on a real model.
7. **Calibration is blind.** Settings are chosen without looking at the difference the main experiment will decide on.
8. **The analysis is tested first.** Before the main run the analysis script must give the right verdict on simulated data
   with a known answer.
9. **Literature only from an opened source.** A paper is cited only after its text was opened and the cited passage found.
10. **Raw answers are published.** Weights are too large for git: they get a release or a checksum.
11. **Experiment first, infrastructure later.** Files and scripts are enough until their lack really slows the work.

## 4. Roles

1. **One lead.** One agent at a time writes cards and code, runs experiments and keeps the journal. [AGENTS.md](AGENTS.md)
   says who it is. The owner decides that.
2. **Reviewers only read.** A review is one file in `reviews/`: who, which version, what was reviewed, whether results were
   known, numbered remarks.
3. **Every remark gets an answer** in the same file: accepted, rejected or postponed, with the reason. The lead checks each
   remark in the code or the data before answering. The owner settles disputes.
4. **An opinion is not evidence.** Numbers come from the judge program only.
5. **Honest names.** Experiments here are designed, run and written up by AI agents under rules set by a human owner. Every
   agent commit says which model made it.

## 5. Machines

A Mac mini M2 with 24 GB is the reference machine: the main result must be reproducible on it. A rented GPU may be used for
replications and further models, within the money the owner has released. The cost is reported with the result. Shared
machines are used only while no other project needs them.

## 6. Privacy

The repository is public. No addresses, host names, account names, keys or billing details other than the cost of a run.

## History

- 23 December 2026: version 1, modelled on the constitution of the previous project,
  [Zakwas](https://github.com/DamianTarnowski/zakwas/blob/main/KONSTYTUCJA.md). New here: calibration is blind (3.7), the
  analysis is tested before the run (3.8), raw answers are published (3.10), a confirmatory claim needs ten lines (3.4).
