# Review of the programs of E39 by GPT-6.3 Astra

30 December 2026, before anything was trained or registered. The reviewer (Codex, `gpt-6.3-astra`, effort `xhigh`, read-only) had the repository at `408cf7a` and the five programs of draft 1. Its text stands below, unchanged, after the answers of the lead, Claude Code (Opus 5.6). The line numbers are those of draft 1.

## Answers of the lead

**All twelve findings accepted.** Two of them would have let a wrong result pass: a reader trained on the wrong file (4) and two wrong comparisons (5) passed every test.

1. The record of a training has to name exactly the four files that it leaves, and every checksum is compared. Weights may be missing only after all answers are there.
2. The registration is held against the design that stands in the program: twelve lines, arms, which kind is left out where, sentences, level, longest answer, rule and all programs, now with `analyse.py` and `audit.py`. Other than twelve lines give no verdict.
3. `training.json` beside the record of the engine holds the checksums of all programs, of the two files and of that record. It is compared before a training is used.
4. The kinds of every arm stand by hand in the tests and once more in `practice_flaws`, which the registration runs over all lines.
5. The 24 sentences stand by hand in the tests with their sides. An invented study gives every arm, set and side a number of its own, and means and ends of intervals are tested.
6. The measurements without a list come from the raw answers of E38. Far facts are added, and each arm is compared by itself.
7. `python -m slad.broad_read trial` counts them. The trial takes only line 101.
8. *Changed, not denied* is added for every side, kind and new pair. The denominator stays, as in E12.
9. The card gives the exact rule, and a test has an answer with a third name.
10. Rows, keys and token counts are checked, and a missing adapter that is still needed stops the program.
11. The untrained model now answers on the reference machine, so questions 3 and 4 do not cross machines. The answers of E12 stand beside it.
12. The lengths are measured in tokens, and the card says that the subject of the news changes.

**Tried afterwards:** a complete set of records in the published form of E38 with invented answers. It is accepted whole, and each of 27 faults put into it, one at a time, stops the program: answers changed, missing, doubled or in another order, impossible token counts, another plan, program, arm, learning rate, sentence, level or file.

## E39 pre-registration review

Reviewed the five uncommitted programs against draft 1 and repository revision `408cf7a`. E39 results were unknown. All checks were local and read-only, including in-memory reconstruction of the training data and tests. No model was started.

### Findings

1. **Major — `slad/broad_read.py:209–218`. An unchecked answer file can decide the headline.**

   `untrained_yet()` verifies the files enumerated by `stat["files"]`. It never requires that the enumeration contain `answers-288.jsonl`. The subsequent `answer_flaws()` checks structure, not provenance.

   I reproduced this in memory. Removing that checksum and replacing every no-list answer about C with its correct name passed validation and produced 100% recall. This can change the headline to NOT DECIDED.

   **Change:** Require the complete expected manifest from `shared.files_of()` with the registered arguments. Always verify the checksum of `answers-288.jsonl`. Require the adapter checksum even when evaluating a published archive that intentionally omits the weights.

2. **Major — `slad/broad_read.py:30,144–148,202–206,242–258`. Evaluation can use an incomplete registration or different analysis code.**

   `the_card()` checks the data and questions for whatever lines the supplied registration lists. It never requires exactly lines 1–12, the registered arms, assignment, sentences, confidence level or current program checksums. `claim()` explicitly accommodates other sample sizes.

   I confirmed that `the_card()` accepts a registration containing one line, an empty assignment and an incorrect judge checksum. `result()` produced verdicts with eleven lines. Ordinary missing files under an intact twelve-line registration do stop evaluation.

   **Change:** Validate the registration against the fixed E39 design before drawing or evaluating. Require exactly twelve distinct lines and complete per-line dictionaries, compare `left out`, `sentences`, `arms`, `level`, `longest` and current `code_id()` with the registration. Include `analyse.py` and `audit.py` in `PROGRAMS`. Reject any verdict input containing fewer or more than twelve lines.

3. **Major — `slad/broad_read_arms.py:14–21`, `slad/broad_read.py:209–218`, `slad/engine_mlx.py:220–222`. A resumed training has no record of the wrapper that actually trained it.**

   The engine records checksums of `engine_mlx.py`, `shared.py` and `world.py`. It omits `broad_read_arms.py` and `written_arms.py`, although those determine the batches and loss. The full program checksum in `about.json` describes the later answering process.

   Consequently, a completed training made with an earlier, faulty wrapper can survive a restart under corrected code and acquire the corrected program checksum when asked. The data manifest contains both arms, so it cannot establish which files the earlier wrapper actually consumed.

   **Change:** Have the E39 starter record the training wrapper checksums and the two selected input filenames and hashes in a training-specific record bound to `stat.json`. Verify that record before reusing a training and during evaluation. Include the starter and batching implementation in this check without modifying the frozen engine.

4. **Major — `tests/test_broad_read.py:46–60,93–122`, `slad/build_broad_read.py:16,29–36`. The tests accept arm B trained on arm A’s data.**

   The expected practice in `test_only_the_sentences_differ` comes from the same `ARMS` dictionary that selects the source. The assignment test checks a separate dictionary derived from E15.

   I changed the in-memory source of `read-broad-b` to `broad-a`. Both resulting training files were identical. **All eight test methods passed.** The current source dictionary itself is correct.

   **Change:** Hard-code the expected source and three practised kinds independently for each arm in the tests. Require 48 changes and 48 look-alikes of each expected kind, 24 of each in each place, zero examples of the other three kinds, and different training files for A and B. Repeat these checks at registration.

5. **Major — `tests/test_broad_read.py:62–91,93–112`. Two wrong comparisons pass every test.**

   I separately reversed the two sides of both fresh plan pairs and replaced question 3’s calculation with question 1’s calculation. All eight test methods passed in each case.

   The wording tests check uniqueness and names, while the invented answers follow the generated `test` field. The invented studies give E12 and fresh sentences the same scores.

   **Change:** Test the 24 literal sentences against an independent table with their expected sides. Construct a study where question 1 is positive and question 3 negative, give the two arms different scores, and give the broad readers their own nonzero lenient adjustment. Assert the numerical paired differences and interval endpoints as well as the verdicts.

6. **Major — `slad/broad_read.py:126–133,188–197`. The promised comparisons with E38 are incomplete.**

   Card lines 92–97 require recall, reading, general knowledge and far facts against E38, with and without the list. The code produces differences only for trios, listed recall, listed reading and listed general knowledge. It loads listed far facts but never compares them. It discards all five published no-list measurements.

   I checked the keys in `results/E38/written.json` and the generated `differences, 95%` output. The necessary E38 numbers exist. The two old kinds are also compared only after pooling both arms, which can conceal a loss in one arm.

   **Change:** Import the five `no list:` measurements, add listed far facts and all five no-list paired differences for each arm, and report each arm’s old-kind comparison separately alongside the pooled result. Return the twelve underlying differences for every comparison.

7. **Major — `slad/run_broad_read.py:30–32,55–71,81–105`; `slad/broad_read.py:275–285`. The technical trial never checks the card’s 95% recall condition.**

   The trial writes 48 plain C answers and compares 20 selected answers with the library. It neither judges those 48 answers nor flags insufficient recall. The E38 `written.trial()` helper cannot be reused directly because its training validator requires arm `written`.

   The trial also accepts any calibration line above 100. Direct `ask trial` permits arm B. The card specifies line 101 and arm A.

   **Change:** Add an E39 trial evaluator using `Line.judge`, verify all 48 plain C answers, and report the exact fraction. Flag 45 or fewer correct answers for investigation before registration. Restrict both trial entry points to `line-101` and `read-broad-a`. Preserve the library agreement count in the trial record.

8. **Minor — `slad/broad_read.py:94–111,126–133,182–187`. Denial-adjusted reporting covers only half the requested measurement.**

   Card line 94 asks for both rates again without denials. The implementation supplies `fooled, not denied` but no `changed, not denied`. It also omits adjusted E12 comparator rates from `published()` and the adjusted rates from the per-kind left-out/practised summaries.

   I checked that a change answer of `It is not X.` receives class `new` and passes `kinds.denies()`. It therefore increases the displayed change rate with no corresponding adjusted rate.

   **Change:** Calculate both adjusted rates for each side, kind and fresh wording. Include them in the grouped summaries. Recover the historical rates from published class counts and raw answers where necessary. Specify whether the denominator remains all answers, as in E12.

9. **Minor — `cards/E39-more-kinds-facts-in-the-prompt.md:74`; `slad/broad_read.py:100–103,160`; `slad/judge.py:136–139`. The description of the lenient count is narrower than the implemented rule.**

   E12’s `mixed` includes X beside any other known name, even when the stored name is absent. I found nine such look-alike answers among the 3,456 published E12 pairs. Requiring both target names gives 1,462/3,456, or 42.3%, instead of the published 1,471/3,456, or 42.6%.

   **Change:** Preserve the implemented E12 rule and state it explicitly in the card, including X with a third name, application to both sides of the comparison, and unchanged subtraction of reversed pairs. Add a regression test for the third-name case.

10. **Minor — `slad/broad_read.py:228–239`, `slad/run_broad_read.py:96–104`. Restart and answer validation have gaps.**

    `flaws()` accepts prompted answers with missing token counts or counts above 24 when the manifest matches. I reproduced both cases. Missing `id` or `text` fields can instead raise `KeyError` before the driver can regenerate the answers.

    Separately, a missing adapter is ignored by `untrained_yet()`. If prompted answers are also missing, the driver skips training and fails later while opening the adapter.

    **Change:** Validate the complete row schema and integer token counts from 0 through 24, returning a flaw for malformed rows. Before scheduling unanswered work, require its saved adapter and verify its checksum. Allow absent weights only when all corresponding answers are complete and verified. Report a missing required adapter explicitly.

11. **Minor — `cards/E39-more-kinds-facts-in-the-prompt.md:68,82`; `slad/broad_read.py:128–133`. Question 2 also crosses machines and engines.**

    The draft singles out question 4. The archived E12 `written` answers used for question 2 were generated with PyTorch on an NVIDIA A40. E39 uses MLX on Apple M2. I checked the archived metadata. The model, system prompt, batch and stop tokens match.

    **Change:** Identify questions 2 and 4 as cross-engine comparisons. State that the fresh untrained comparison uses the reference machine directly. Retain the registered historical comparator.

12. **Minor — `cards/E39-more-kinds-facts-in-the-prompt.md:34`; `slad/build_broad.py:24–30,62–75`. The claim about example lengths is inaccurate.**

    Across the twelve reconstructed lines, the largest increase was ten whitespace-separated words in arm A and thirteen in arm B. Some replacements also change the subject of the news from another fact to the fact being asked about.

    **Change:** Replace “no example is longer by more than a few words” with the measured maxima. State explicitly that the fact asked about stays fixed while the subject of the news sometimes changes.

### Verified as right

- **Arm dispatch.** Every operative reference to `ARM` in `written_arms.py` is resolved after reassignment. The engine consults the patched `shared` module dynamically. The current B invocation selects `users-read-broad-b.jsonl` and `train-read-broad-b.jsonl`.
- **Data.** Reconstructed lines 1–12 and 101 in memory. The frozen inputs and registered E38 question plans matched. Both arms had 2,304 examples, 288 replacements, identical user lists, the intended kind and place counts, and no detected test-name leakage.
- **Questions and judging.** All 24 fresh sentences match the card. The three question counts are 708, 936 and 1,152. Fresh pairs use the correct E01 `corr`/`friend` distinction, slot, place and wording.
- **Execution path.** The argument parser, `Driver`, locks, `polite.py`, `less_memory.py`, paths containing `--`, empty `--keep` and step-288 checkpoint fit together. A completed training with a valid adapter and missing prompted answers proceeds to asking. A fresh MLX adapter has zero B matrices and therefore zero LoRA contribution. No unconditional execution blocker was found by inspection. Actual MLX execution remains unverified.
- **Numbers.** Independently recounted the published raw answers by line and kind. The four reference means reproduce as 32.6%, 35.5%, 42.6% and 77.3%. The current left-out and practised assignments, paired intervals, question 2 concurrence rule, headline logic and 2% override are correct.
- **Audit.** The sampler selects the specified 35/35/10/20 answers. The independent `second/broad_read.py` was absent from the reviewed checkout, so agreement between the two programs remains unverified.
