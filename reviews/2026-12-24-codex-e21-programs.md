# Codex on the programs of E21, before the registration

24 December 2026. Model: GPT-6.3 Astra through the Codex CLI, effort high, read-only and offline. It was given the cards of E21 and E19, the folder `slad/`, the tests of E21 and the script that starts the run. It was asked not to check the arithmetic of the verdicts again, because an independent program had already given the same 13,480 numbers on invented answers. Its text stands below unaltered, except that headings are one level lower.

## The review

**I would fix findings 1–5 before registration.** I found no error in the actual training transformation, adapter selection, prompt construction, greedy batching or switching between the 64- and 128-token limits.

### Findings

1. **The published comparison answers are not independently verified.** `slad/forms.py:152–162, 250–255`

   Registration accepts an archive's answers if their checksum agrees with the record in that same archive. An accidentally regenerated E17 `second.jsonl` and its accompanying record can therefore replace the published baseline. E19 already contains independent checksums for these files. I reproduced acceptance of an empty E17 list despite a conflicting checksum in E19.

   **Smallest change:** Compare E17 files against `e19["published"]`. For E19, verify the original records against `orders.made()` and pin the published archive checksum independently. Validate the expected answer IDs before registering either source.

2. **The blind audit can pass with incorrect program judgments.** `slad/forms.py:555–565`

   `audited()` regenerates the sample but compares only size, way, line, ID and text. It trusts the saved `follows` and `word` values when counting disagreements. A stale key from an earlier judge can conceal disagreements that should stop evaluation. I reproduced zero reported disagreements with eleven incorrect `follows` entries.

   **Smallest change:** Compare the entire numbered key against the regenerated records, including judgments, and compute disagreements from the regenerated records. Also reject an empty or unrelated `judge.md` as evidence of examination.

3. **Two processes can acquire the same lock.** `slad/polite.py:127–155, 162–170`, called from `slad/run_forms.py:143`

   One process creates `driver.lock` exclusively, then writes its owner. A second process can read the file before the write finishes, interpret invalid JSON as an abandoned lock, unlink it and acquire its own lock. Two processes recovering the same abandoned lock can also unlink each other's replacement. Both can then write the same adapter and answer files.

   **Smallest change:** Use a persistent lock file with kernel `flock`, as already used in `run_gaps.alone()`, keeping ownership through child execution and recovery. Avoid unlinking the lock file during acquisition or release.

4. **Registration does not establish that the new training files contain the prescribed intervention.** `slad/forms.py:172–189`, `tests/test_forms.py:133–154`

   If an earlier builder produced incorrect but consistently checksummed training files, registration accepts them. The tests derive expected sentences and answer formatting from the builder itself. They also accept a missing confirmation because `all()` over no assistant messages succeeds. Neither registration nor these tests establishes the common placement across all four files.

   **Smallest change:** Add an independent registration check against the E17 rows, with literal expected order sentences and formatting. Check unchanged messages, exact confirmations, shared positions and places across all four files, and the prescribed batch, set, fact and news counts.

5. **The registered evaluation code can change without invalidating evaluation.** `slad/forms.py:196–207, 268–280`

   Change `judge.py` after the run, for example to recognise an additional name. `checked()` compares the saved program checksums with values copied from the registration. It never compares them with the current evaluator's source. The registered answers can consequently receive different judgments without a warning. `analyse.py`, which validates the trainings, is also absent from `PROGRAMS`.

   **Smallest change:** Recompute and compare the registered source checksums when loading a card for evaluation. Include `analyse.py` and explicitly record any publicly authorised correction to the evaluator.

6. **A failed machine check does not prevent the blind reading or export to the second evaluator.** `slad/forms.py:283–293, 515–520, 544–551`

   Suppose `again` has only 70% identical text under one prompt. `evaluate()` stops, but `draw()` will already generate the blind sample and `gather()` will supply the answers for independent evaluation. Both commands can bypass the card's requirement that nothing be evaluated until the discrepancy is explained.

   **Smallest change:** Factor the machine comparison and threshold check into a common prerequisite for `draw()`, `gather()` and `evaluate()`.

7. **The launcher reports success after failed jobs.** `pod21/run21.sh:8–10`

   If both attempts run out of memory, the script still prints `ended`, proceeds to subsequent jobs, prints `END` and normally exits successfully. Its retry decision also searches the entire accumulated log, so a registration error from an earlier invocation can suppress a retry for an unrelated interruption.

   **Smallest change:** Preserve each job's final exit status, inspect only the current attempt's log, and collect each background lane's status with `wait "$pid"`. Exit nonzero if any requested job failed.

8. **Impossible answer lengths pass validation, and incomplete lists can be skipped on restart.** `slad/orders.py:183–194`, `slad/run_forms.py:107`, `slad/forms.py:226–227`

   A `second` answer with 65 tokens passes the validator if the file checksum agrees. I reproduced this. Negative counts pass too. On restart, `ask()` calls `flaws()` without expected IDs, so a consistently recorded incomplete list is skipped and discovered only during final checking.

   **Smallest change:** Require `0 <= tokens <= LONGEST[list]` and compare the exact ordered IDs during the restart check as well as after writing.

9. **The budget fallback specified by the card is unavailable.** `slad/forms.py:45–46, 258–279, 392–395`, `slad/run_forms.py:107–126`

   If the cost approaches USD 3 after the essential questions have been answered, omitting `practised` and `practised-facts` makes the size unevaluable. Selecting `ways=` cannot omit those lists from `near` and `far`. The runner also asks the optional lists of the older ways before training the new arms.

   **Smallest change:** Add an explicit mode omitting both practice lists throughout asking, checking, gathering and reporting. Run the essential lists first and record the omission in the result.

10. **The `small` rule accepts answers with no words.** `slad/build_forms.py:46, 53–55`

    The card explicitly says an empty `words(s)` follows nothing. For example, `α` has a lowercase character but `judge.words("α")` is empty. The implementation returns `True`. I reproduced this discrepancy.

    **Smallest change:** Require `bool(words(s))` in `has_form()` before applying the individual predicate.

### What checked out

I exercised all four training variants for line 1 in memory using placeholder names. The 5,184 examples, 1,296 ordered examples, two per batch, per-fact allocation, six ordered news examples per D fact, 162 occurrences per place, 648 near/far differences, confirmation transformations and note placement matched the card. The engine's loss mask also excludes confirmations correctly.

I found no direct printing of experimental answers or verdicts during the run. `engine_torch.py:272,319` does print a training example and final training losses.

The review was read-only and offline. The supplied folder lacks the original data, registrations, archives and `tests/test_analyse.py`, so I could not verify the actual twelve-line distributions or execute the complete test suite. I did not repeat the verdict arithmetic or request an external model review.

## What the lead did with it

Every point was checked in the code. Eight were taken, one was settled in the card, one was not taken. All of this was before the registration and before any training of lines 1 to 12.

1. **Taken.** The answers of E17 have to be those that E19 has registered, and every published list must answer the questions of this card. The checksums of E19's own lists come from the archive in the same commit, after a look at their records. The registration names them, so a later change stops the evaluation.
2. **Taken.** The whole key is compared with a sample drawn afresh, with the program's judgments in it. What a file `judge.md` must contain is left to its reader: it is published.
3. **Not taken.** The gap is real, but `slad/polite.py` belongs to the older experiments and may not change any more. It can only open if two processes begin with the same line and arm in the same moment. The start script gives every process lines of its own and starts them twelve seconds apart.
4. **Taken, as tests.** The table of the card is now read by the tests and laid beside the builder: sentences, forms and places. The confirmations are compared with those of the older arm one by one, and all four files must have their orders at the same places. The numbers per batch, fact, order and news were counted by the lead over all twelve lines before the card was published. The files that are trained on are registered by their checksums.
5. **Taken.** Programs that differ from the registration stop everything that opens answers. `analyse.py` is registered, too.
6. **Taken.** Neither the blind reading nor the export for the second program works before the check of the machine has passed.
7. **Taken.** The start script says FAILED, and looks only at the attempt that has just ended.
8. **Taken.** An answer with more tokens than allowed stops the evaluation. After an interruption the ids of the questions are compared, too.
9. **Settled in the card.** The two practised lists cost about 0.15 USD. A second form of both programs is not worth that, so the card now says that 1.5B is left out if the ceiling is near. The change is named there.
10. **Taken.** An answer without a word follows no order, *small* included.
