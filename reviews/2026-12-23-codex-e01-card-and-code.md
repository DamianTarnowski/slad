# E01: what the card says and what the code does (Codex, gpt-6.3-astra, high)

23 December 2026, before any training of E00b and E01. Codex compared draft 6 of the card with the code at commit 41d212e. It answered in Polish and translated its own text into
English, unchanged otherwise.

---

**I found discrepancies that could change the verdict, as well as errors in resuming the series.** Before registration, I would address points 1–9 first.

The review covers `41d212e`, E01 draft 6. I did not know the E01 results. I checked the generator for all 12 lines in memory, ran 14 unit tests and performed additional calculations for edge cases. I did not modify any files, run training or launch processes on shared machines. I assessed MLX behavior and POSIX signal handling from the code.

## Discrepancies affecting the verdict

1. **E01:84 — undisclosed lower bound on the ratio.** `analyse.py:69–75` computes `log(max(x/y, 0.01))`. This also applies to positive ratios below 0.01 and negative push in S. The card specifies the logarithm of the ratio without this bound.

   I recalculated 12 lines, eleven with r = 0.5 and one with r = 0.0001. With the remaining conditions met:

   | Calculation | r | 95% CI | Verdict |
   |---|---:|---:|---|
   | According to the card | 0.246 | 0.052–1.173 | UNCLEAR |
   | According to the program | 0.361 | 0.176–0.740 | WEAKER |

   The smallest fix is to explicitly register the 0.01 lower bound, including for all auxiliary ratios, as well as the behavior when the denominator is ≤ 0. `tests/test_analyse.py:765–773,811` confirms that this is intentional behavior.

2. **E01:85–86 — completeness of results does not guarantee that they belong to the correct training run.** `analyse.py:293–343` checks input data checksums and result identifiers. `engine_mlx.py:284–291` and `engine_torch.py:305–311` do not record checksums for answers, swaps or depth.

   I verified that all 12 lines have exactly the same 2580 test identifiers in the same order. Copying `answers-648.jsonl` from line 2 to line 1 will pass the identifier check. For the dentist, the correct new surname will change from Schroeder to Dillard. Swapping the swap files between arms can directly change r.

   Record the SHA-256 of each output file in `stat.json` and verify them in `finished()` and `problems()`. Also check `stat["line"]`.

3. **E01:85–86 — the program can issue a verdict despite missing adapters and a corrupted measurement through the network.** `analyse.py:325–340` checks only for the existence of `depth-*.json`. It does not check adapters at all. `through_the_network()` reads depth only after printing the verdict, when `--out` is used, in `analyse.py:517–521`.

   An empty depth file will allow WEAKER to be printed, after which writing the summary will fail. A file containing `{}` may pass without an error. Deleting adapter 648 will not interfere with the analysis, although it will make E02 impossible.

   Before issuing the verdict, verify adapters 162, 324 and 648 against the recorded hashes and check the completeness, finiteness and length of 57 points for each expected depth trajectory.

4. **E01:88–90 — unspecified aggregation of three measurability conditions.** `analyse.py:245–258` checks arithmetic means across lines for recall, agreement and pairs. Only push A is checked separately in each line.

   I reproduced a case with recall S = 50% and pairs A = 50% in one line and 100% in the others. Both means are 95.83%. The program issues WEAKER.

   Specify that the first three thresholds apply to unweighted means of 12 line-level percentages and that LEAST applies to each line separately. Equality with 95%, 90% and 80% passes.

5. **E01:88–90 — no usable pairs causes the analysis to terminate with an exception instead of NOT MEASURABLE.** `analyse.py:187–220,239–247` creates some keys only when usable observations exist, then reads them unconditionally before checking the thresholds.

   A missing `push_A` or `push_after_stem_S` in one line produces a `KeyError`. I reproduced both cases. The absence of all pairs after the prefix can occur independently of the completeness of the main measurement.

   Record `pairs=0` for an empty set, determine measurability before calculating r and handle unavailable auxiliary comparisons as `None`.

6. **E01:67–74 — rival is an approximation of the vocabulary maximum.** `engine_mlx.py:92–101` and `engine_torch.py:124–131` select 64 candidates at model precision. Only for these candidates do they compute more precise scores and select the rival.

   If rounding causes the true winner to fall outside the top 64 positions, rival, agreement, the number of wins and the shift simulations will change. At the 90% boundary, the verdict may change.

   Either compute the maximum over the entire vocabulary in FP32, in chunks if necessary, or document the current algorithm precisely in the card.

7. **E01:67–74,88–90,101–102 — no definition of precision or ties.** `shared.py:167–168` rounds token scores to three decimal places and state size to four before analysis. `analyse.py:178,189–195` counts only `said > rival`.

   Scores of 10.0004 and 10.0001 will be recorded as 10.000 and 10.000. The corrected name will lose despite its original advantage. Rounding also affects push and the comparison with LEAST.

   Retain full precision until the analysis is complete or register the recording precision and the rule that a tie counts as a loss.

8. **E01:86 — the promise not to calculate any number concerning B, C or D before the end of the series is literally unfulfilled.** `shared.py:150–179,254–270` computes group losses and mean signal trajectories through the network during each training run. `engine_mlx.py:279–289` prints group losses. `analyse.py:500–516` allows all statistics to be calculated without the card for any subset of lines.

   Group-level push measurements already exist after the first line. It is also possible to run an analysis of a single line without a verdict.

   Narrow the prohibition to viewing and calculating aggregate E01 results before completing all 24 training runs, explicitly listing the automatically recorded raw measurements and training diagnostics. If the prohibition is intended literally, defer depth aggregation and block partial E01 analysis.

9. **E01:85,161–163 — registration does not guard against changes to the model, tokenizer or machine.** `shared.py:197–201` identifies the model by its directory name, a fragment of the configuration hash and the total size of the weight files. `analyse.py:290–322` does not compare library versions, the tokenizer, the answer batch size or the machine identifier.

   Two sets of weights of the same size with identical `config.json` files will pass the check. Changing the tokenizer may change the list of usable pairs. Two different computers with the same engine will also pass.

   Register the hashes of the weights, tokenizer files and chat template, the engine and library versions, `batch` and an anonymous machine identifier. Do not publish the hostname.

## Risks for 24 unattended training runs

10. **`polite.py:74–100` — the lock can be taken over by a second live process.** After `open(...,"x")`, there is a window before the JSON is written. `child()` truncates the file again during writing. A second process treats unreadable JSON as a stale lock and deletes it. `__exit__` deletes the file without checking ownership.

    Two drivers launched almost simultaneously may work on the same results. This also applies to `driver.lock`.

    Use an OS-level `fcntl.flock` lock on an open file descriptor. Store PID information separately or update it atomically.

11. **`run_lines.py:26–36`, `build.py:188–202` — data rebuilding takes place before the lock is acquired.** The generator writes data directly.

    A second invocation may overwrite or temporarily truncate `tests.jsonl` of an active series before discovering that it cannot acquire `driver.lock`. With different OUT directories, even the driver lock will not detect this.

    Also lock WORK before rebuilding. Skip existing data consistent with the registration. Build new data in a separate directory and publish it after verification.

12. **`polite.py:175–180,195–211` — yielding to another user does not consume an attempt.** `watched()` returns `None`, and the counter `n` remains unchanged.

    If someone uses the server for more than a minute every 15 minutes and training takes 25 minutes, the same training run may start from scratch for days. Even `TRIES=1` does not limit this.

    Add a separate limit on interrupted attempts and a maximum wall-clock time per arm. Once exceeded, record an unambiguous interruption status.

13. **`polite.py:103–136,149–160,168–184` — waiting and execution can continue indefinitely.** A missing log, a stale lock from another project, a permanently open TCP connection or a hung model process have no timeout. `lsof`, `ps` and `launchctl` are also run without timeouts.

    A hung MLX process with no activity from other users remains in `watched()` indefinitely. An unreadable log causes endless waiting before startup.

    Add a waiting limit, training progress monitoring, timeouts for auxiliary commands and periodic recording of the reason for waiting. Once the limit is exceeded, end the attempt without starting work on a busy machine.

14. **`polite.py:149–160` — the stated three minutes of inactivity do not always apply.** Once the reason for the machine being busy disappears, `seconds_since_request() >= QUIET` is sufficient, even when the most recent activity was detected through CPU usage, a connection or another lock.

    The other project's lock disappears after an hour of work, the log is old and training starts immediately.

    Measure uninterrupted inactivity from the last detection of any reason for the machine being busy, using a monotonic clock.

15. **`polite.py:48–65,86–93,165–167`, `e00b.py:29–38` — handling of orphaned processes is incomplete.** The lock stores only the PID. During process recovery, signals are sent, followed by a fixed five-second wait without confirmation of termination. `lock.child()` runs before `try/finally`.

    After a crash, the PID may belong to another process. The training process may also outlive the driver or remain active after a lock write error.

    Verify the PID together with the process start time and identity. Protect the child with `try/finally` from the moment it is created. Confirm its termination before taking over the lock.

16. **`run_lines.py:32–42` — protection of the shared machine is optional.** Without a prefix, the driver launches MLX without `polite.py`. `driver.lock` protects only a specific OUT directory.

    A command following the basic example in the file header may start training while someone else is using the server.

    Require the appropriate prefix on the reference machine or add it automatically. Retain a separate mode for a rented machine.

17. **`polite.py:119–146,199–201` — errors when checking availability are sometimes ignored.** The code does not check the exit codes of `ps`, `lsof` and `launchctl`. `unload()` suppresses connection and server response errors.

    If unloading the model fails, training will still start on a machine with occupied memory. A missing `lsof` executable, on the other hand, may terminate the entire driver with an exception.

    Distinguish the absence of connections from a tool error. After unloading, confirm the server state and recheck availability before starting and resuming.

18. **`shared.py:218–235` — the completed training check accepts temporary and corrupted files.** `glob(f + ".*")` will also accept `answers-648.jsonl.tmp`, an empty adapter or a file with a different extension.

    After an incomplete copy of the results, the driver may print `already finished`, and the analysis may refuse to run several hours later. A corrupted `stat.json` will terminate the driver with an exception.

    Check exact paths, formats and hashes. Distinguish a completed training run, an incomplete training run and a settings conflict. Allow missing tests to be reproduced from a valid adapter.

19. **`engine_mlx.py:220–225,251–291` — an interruption during the final tests loses the entire completed training run as a resumable unit.** After adapter 648 is saved, `stat.json` does not yet exist. Restarting performs all 648 updates. The adapter itself is written directly under its destination name.

    An interruption during the last swap may cost nearly a full training run. The next attempt will overwrite existing adapters.

    Save the adapter through a temporary file and an atomic replacement. Once training is complete, retain a separate verified state with the hash of adapter 648 from which the tests alone can be resumed. Resuming from 162 or 324 would also require the optimizer state.

20. **`run_lines.py:24–42`, `e00b.py:31` — relative paths have two different base directories.** The driver reads the card, checks the data and acquires the lock relative to the invocation directory. Child processes run with `cwd=ROOT`.

    Running from outside the repository with the argument `work` may build data in a different location from where the driver checks its checksums. The lock may also protect a different OUT from the actual write destination.

    Convert CARD, MODEL, WORK and OUT to absolute paths on input.

21. **`run_lines.py:37–44`, `engine_mlx.py:316–318` — completed training runs are skipped only after launching the entire process and loading the model.** Resuming the last line may require going through 23 earlier launches, each involving an availability check and model loading.

    One unavailable machine or a loading error will stop resumption before reaching the missing training run.

    Perform the full `finished()` check in the driver itself, retaining the second check in the engine.

22. **`run_lines.py:40–49`, `e00b.py:37–38` — a single failure stops all subsequent training runs.** Without a prefix, there are no retries. Once the prefix's attempts are exhausted, `SystemExit` follows. SIGHUP also ends the series.

    Losing the terminal session during the third training run may leave the remaining 21 unexecuted.

    Run the driver in a persistent session, record the state of each attempt and use bounded retries for transient errors. Data and settings conflicts should still stop the series.

23. **`engine_mlx.py:254–291`, `analyse.py:336–340` — incomplete checks for NaN and infinity.** The analysis checks the numerical portion of swaps. It does not check losses, gradient norms, weights, `lp_*`, depth or a zero value of `size`.

    A corrupted training run may receive a `stat.json` and be skipped on resumption. `size=0` will pass `isfinite` and then cause division by zero.

    Check finiteness during training and before marking completion. Require `size > 0` and a complete result schema.

24. **`analyse.py:506–521` — the mode without a card continues analysis after detecting problems.** It may print statistics for incompatible runs or terminate with an exception when a file is missing. Writing `--out` may also overwrite an earlier summary without checking its provenance.

    For example, after a partial resumption, it is possible to obtain a table covering arms with different settings.

    On integrity errors, also stop the ordinary table mode. Use a separate option for deliberate analysis of an incomplete set and label the result accordingly.

## Data, training, judge and signal

25. **E01:21–23 — the schedule does not reach zero at update 648.** `shared.py:23–27` uses a zero-based index. Updates 50 and 51 have the same maximum value. Update 648 still has `0,00000689979817 × peak`. Zero falls on the unexecuted update 649. `check.py` uses the same formula.

    At peak = 0.0001, the last step is approximately 6.9 × 10⁻¹⁰. The smallest fix after calibration is to register the actual formula without changing the schedule between E00b and E01.

26. **E01:21–23 — incomplete training specification.** `engine_mlx.py:141–145,200–217,238–247`, `engine_torch.py:27–43,267–299` and `shared.py:30–35` use norm clipping at 1.0, FP32 LoRA parameters, a random matrix A drawn from a uniform distribution, a zero matrix B and loss averaged over the tokens of the entire batch.

    A longer answer contributes more loss terms. This matters particularly when D answers vary in length. The term “16-bit” alone is insufficient for reproduction.

    Specify the exact dtype after E00b, LoRA precision, initialization, clipping, loss normalization, absence of dropout and Adam parameters.

27. **E01:25 — “Over four consecutive lines” is too broad.** `build.py:42–51` guarantees rotations in blocks 1–4, 5–8 and 9–12. In the 2–5 window, as many as 68 of the 96 facts do not visit all groups.

    List the three specific blocks. In `register.py:20–23`, enforce exactly lines 1–12 for E01. Other complete rotations can currently also be registered.

28. **E01:40–41 — value sampling is conditional.** `build.py:54–76` excludes matches between the first or last three letters of old and new. `pools.py:41–61` additionally filters edit distances and prefixes. Uniqueness applies to the assignment of names to facts, not to all values occurring in the tests.

    In line 1, age 43 also appears as a shoe size in far. The same names may repeatedly serve as bait in irrelevant update.

    Specify the three-letter restriction, sampling without replacement and the scope of the uniqueness guarantee.

29. **E01:50–57 — the description of several tests omits actual variants.** `world.py:168–179,209–226`, `build.py:128–178`.

    - The earlier user utterance receives the response `Got it.`.
    - The system note has an additional framing phrase, `Note the user saved today`.
    - The helper for a town is `partner town`, and for a brand it is `partner`. This affects 48 facts.
    - Friend changes more than one word in four facts, including `the town I live in` to `the town Mark lives in`.
    - Mark, helper, friend and irrelevant use only w1/q1.
    - Irrelevant samples a fact from a different family of the same type, shared by both locations.
    - Far uses its own two questions and only w1.

    Add these variants and templates. Remove the universal “One word away”.

30. **E01:61–63 — the description of the judge's classes is incomplete.** `judge.py:91–138` applies different rules depending on the test. The classes `shown`, `crowd`, `right` and `wrong` are missing.

    In line 1, the answer `Villanueva Trujillo` for the dentist is `old` in corrections but `crowd` in closed. `I do not know, only Dillard` is `new` in corrections and `refusal` in helper. These differences change the percentages.

    Register the order of the judge's conditions, including the precedence of refusal without old in closed, irrelevant, helper and friend. Specify that `old` in corrections may contain a third value.

31. **E01:61–63 — “no other value of the line” requires a definition of the dictionary.** `judge.py:94–111` covers all old, new and scramble values, including those not trained in a given arm. It does not cover neutral X′ values or arbitrary other names. It also recognizes names split into two words, normalizes letters and ignores case.

    For the dentist in line 1, `Dillard Takahashi` is `new` because Takahashi is a neutral name. `Dillard Trujillo` is `mixed`. `Not Dillard` is `new`.

    Specify that the evaluation concerns the occurrence of recognized values according to the `facts.jsonl` dictionary, without interpreting negation or the meaning of the entire answer.

32. **E01:52,57–63 — correctness of numerical and textual answers is unspecified.** `judge.py:42–84,120–123` accepts the occurrence of any permitted phrase, even alongside a contradictory answer. Age takes precedence over name classification.

    For an expected age of 66, the answer `not 66 but 58` passes. In far, `risotto` is sufficient for `mushroom risotto`.

    Specify the phrase occurrence rule, conversion of number words, the `accept` variant lists and the precedence of the correct age.

33. **E01:67–80 — the criteria for selecting X′ and excluding pairs are incomplete.** `shared.py:115–146` selects X′ from 12 neutral names of a given type, deterministically according to the slot hash. It excludes first-token matches between X and old, X′ and X, and X′ and old. During selection, it prefers avoiding fixed tokens with weight 2 and scramble tokens with weight 1.

    Even when X and X′ start differently, the measurement is excluded if X starts the same way as old. After the prefix, tokenization with a space is used, so X′ and the set of pairs may change.

    Specify the three exclusions, the selection method and the separate determination of pairs after the prefix. Explain that the second context is scored only, without generating a full answer.

34. **E01:67–69,101–102 — the exact score formula is missing.** `engine_mlx.py:71–95` and `engine_torch.py:102–127` include the learned multiplier of the final RMSNorm. The divisor is the RMS with epsilon.

    For non-unit normalization weights, the ordinary dot product of the state and a row of the output matrix will give a different push.

    Write \(z_t=(h\odot\gamma)\cdot W_t\), \(s=\sqrt{\operatorname{mean}(h^2)+\epsilon}\) and the logit \(z_t/s\). Division is performed separately for each context before averaging.

35. **E01:88–90 — agreement and acceptance have different denominators.** `analyse.py:139,177–195` computes agreement only for usable pairs and only for the actual X. `wins` covers both swap directions. Acceptance and A−S cover all answers, including those without a usable pair.

    With 20% of pairs excluded, agreement may be 100%, although the rate for the entire set would be lower.

    Specify the three denominators. Define agreement as equality of two Boolean values, including the case of a correctly predicted rejection.

36. **E01:100–103 — a comparison that cannot be computed also triggers the qualification.** `analyse.py:240–249` uses the geometric mean of ratios without comparing their intervals. It treats `None` as a contradiction.

    With WEAKER and zero push A after the prefix, the program will append `not in every comparison`, despite the absence of a contrary numerical result.

    Specify this rule and state that point estimates are checked. The eight individual prompts go into `per_line` in the JSON, but `show()` at line 466 deliberately omits them from the console. The eight aggregate ratios r are also missing if those are what the card promises to publish.

## Secondary results and additional numbers

37. **E01:122 — one of the promised comparisons is missing.** `analyse.py:405–410,421–425` calculates A−S and B−S as well as comparisons with the base model. It does not calculate A−B.

    Without A−B, there is no interval for the cost of 24 exposures relative to no training. Add the paired contrast A−B.

38. **E01:125–126 — attribution of the helper/friend name means only the `new` class.** `analyse.py:159–164` does not include mixed answers. The field `helper_and_stored` means any `mixed`, including X with someone else's surname without old.

    `Dillard Trujillo` increases `helper_and_stored`, although it does not contain Villanueva.

    Specify a strict definition of the percentage and rename the fields to `helper_mixed` and `friend_mixed` or actually check for the presence of old. The contrast uses the mean across both locations for w1/q1.

39. **E01:127–128 — suppression is a change in relative advantage, not a change in the old score itself.** `analyse.py:208–217` computes the old score relative to the mean of X and X′ in closed, and relative to the unspoken name in corrections. It then subtracts these quantities.

    The old score may remain constant while suppression is positive if the reference score increases. `push_beyond_bait` subtracts the mean of two irrelevant prompts from the mean of eight corrections, potentially over different usable facts.

    Write down both exact formulas, the scope of the prompts and the absence of a common-sample requirement.

40. **E01:129–131 — push after the prefix uses the opposite form of contrast.** The card specifies untrained minus trained. `analyse.py:426–427` computes trained / untrained for push and push_logits.

    With a base value of 4 and a trained value of 3, the card gives a difference of 1, the program a ratio of 0.75.

    Add the difference or change the description to a ratio. The general deterioration rule dependent on far and reading is implemented in accordance with the card.

41. **E01:120,133–134 — trajectories through the network lack the promised intervals.** `analyse.py:364–379` returns only means rounded to three decimal places, without CI, SD or n. `shared.py:155–177` also adds a point after the embedding.

    Two curves with identical means and different variability across lines look the same in the JSON.

    Add intervals across lines for each of the 57 points or explicitly exclude the trajectories from the promise of intervals. Specify weighting by cell counts within each line.

42. **E01:135–136 — the shift is not uniform across the entire group.** `analyse.py:221–233` determines a separate shift for each combination of location, update and question, separately in each line. It counts both swap directions. The result is the final win percentage.

    If the push difference is +2 in turn and −2 in note, the global shift would be zero. The program will shift the two parts in opposite directions and may change the number of wins.

    Specify that the shift is uniform within each of the eight prompts. State whether the final percentage is reported or its change is reported as well.

43. **E01:141–143 — incomplete rules for three warnings and an error at the halfway boundary.** `analyse.py:447–454` applies the following conditions to means across lines:

    - D−C > 0 and bait D−C ≥ half the acceptance difference D−C.
    - D < 100% and `corr_own_D` ≥ half of all unaccepted D corrections.
    - D < 40%.

    The card says “most”, while the code attempts to include exactly half. However, the earlier conversion to `float` may cause it to be missed. I reproduced two cases without a warning:

    - D = 192/192, C = 64/192, bait difference = 16/48.
    - D = 104/192, own answers = 44/192, i.e. exactly 44 of 88 failures.

    Retain `Fraction` for all comparisons and record the exact inequalities in the card.

44. **E01:144 — “arm mix minus arm fixed on everything else” does not match the program's scope.** `analyse.py:428–432` computes differences only for `accept_A/B/C/D`, `say_A`, `age_A`, `mark_A`, `far`, `reading`, `recall_B/C`. For `push_A` and `push_C`, it computes ratios.

    Missing measures include general knowledge, helper, friend, bait, push B and error classes. A general knowledge difference between training runs may exist without a corresponding contrast.

    Replace “everything else” with an exhaustive list or expand the contrasts.

45. **E01:116 — unspecified denominator for the baseline result in the headline.** `analyse.py:246–247,440–446` reports acceptance for A and S after training, and only baseline A in the note. `figures.py:95` uses the baseline mean across all 96 facts.

    With different baseline results for A and S, different numbers can be published consistently with the current sentence.

    Register whether the headline contains baseline A and S separately or the mean across all 96. Add the selected quantity to `decision`.

46. **E01:120–144 — additional numbers reported without explicit registration.** `analyse.py:137–233,402–432,461–482` generates the following range. Some names fall under the general “what the wrong answers are”, but the card does not specify their definitions or groups.

    | Additional fields or comparisons | What they actually mean |
    |---|---|
    | `accept_or_mixed_*` | Extended acceptance in all available groups |
    | `accept_*_{turn,note,w1,w2,q1,q2}` | Acceptance in six breakdowns |
    | `opens_with_a_name_*` | The answer starts with a recognized name |
    | `corr_mixed/old/own/leak/refusal/other` | Separate percentages for correction classes |
    | `closed_crowd/new/mixed/own/leak/refusal/other` | Distribution of closed classes other than recall |
    | `say_old`, `age_old`, `mark_gets_users_value` | Occurrence of the old class in other tests |
    | `bait`, `recall_beside_update` | Bait alone and the old value alone |
    | `recall_beside_helper/friend`, `helper/friend_and_stored` | Recall and mixed answers |
    | `reading_kept` | Accuracy on questions answered correctly by the base model |
    | `wins_if_accepted`, `wins_if_not_accepted` | Conditional first-token wins for X |
    | `wins`, `wins_after_stem` | Wins in both swap directions |
    | `size`, `negative_gains` | Mean RMS and proportion of negative individual gains |
    | `clean_pairs`, `push_clean` | Pairs in which neither X nor X′ starts the same way as an answer trained in that arm |
    | `rival_logits`, `push_logits_after_stem` | Variants after normalization |
    | `grip`, `grip_unasked` | Two levels of relative advantage of old |
    | `wins_A_with_push_down_10pct` | BAND simulation also for E01 |
    | `wins_*_at_push_of_A`, `wins_*_at_rival_of_A` | Simulations also for B, C and D |
    | `smallest push of A` | Line-level minimum in the decision |

    In addition, the code prints A−C in mix for nine behavioral measures, B−C, push differences A−S/A−C, D−C for say-back, age and bait, and ratios of six signal variants relative to A for the trained groups. It also computes some comparisons with the base model in mix.

    The smallest fix is an appendix to the card listing the names, formulas, arms and groups of these quantities, designated as descriptive.

47. **`analyse.py:69–75,390–400,466–478` — different numbers may have different n.** The program omits missing observations in contrasts, omits the entire ratio when the denominator is nonpositive and takes the list of printed fields from the last step of the first line.

    If there are no clean pairs in the first line, `push_clean` may not appear on the console despite being present in the other eleven. The SD for a ratio pertains to logarithms, while the mean and bounds are exponentiated.

    Build the field list from the union of keys across all lines, print n for levels as well and disclose the missing observation rule and the SD scale.

48. **`shared.py:90–100,244–270`, `engine_mlx.py:266–292`, `engine_torch.py:284–313` — unregistered diagnostic numbers.** The recorded quantities include `lp_new`, `lp_old`, `lp_neutral`, answer lengths, truncation counts, the number of swaps, group losses every 27 steps, gradient norms, seven LR values, token counts, times and versions. MLX additionally prints throughput and peak memory usage.

    `lp_neutral` is the mean over unique neutral first tokens after removing old and new tokens. It may cover fewer than 12 elements. In irrelevant, `lp_new` concerns the fact's own new value, while the swap measurement concerns the bait shown.

    List the diagnostics in the card as technical data that do not enter into the decision.

## Audit and fields to complete

49. **E01:146–147 — the audit population and definition of agreement remain unspecified.** `audit.py:23–32,44–70` samples without replacement from the combined files supplied as arguments. It does not enforce 100 answers or a particular set of arms, steps and lines.

    Sampling from both training runs and the base model covers 92,880 answers. Sampling from the training runs alone covers 61,920. The result may differ. The audit judge merges `own`, `leak`, `shown` and some of the remaining classes into `else`, and considers a manual `crowd` to agree with the program's `old`. A repeated manual label number is overwritten by `dict`.

    Register the population, seed, file order, class mapping and agreement exception. Reject duplicate numbers. Blinding the group and class itself is implemented.

50. **E01:3–5 — E00b does not automatically satisfy all eligibility conditions.** `e00b.py:115–133` records the LR selection after steps 1–4. `calibration.py:41–59` displays the values needed for step 5 but does not enforce passing it. `register.py:19–39` accepts manually supplied LR and LEAST.

    E01 can be registered with agreement A = 89%, an incorrectly entered LR or a LEAST value originating from another run.

    Before registration, check step 5, the E00b audit and consistency of the parameters with the selected run. Additionally, require finite, positive LR and LEAST. The first selection of wordings in `wording.py` uses substring matching, while the final verification uses the actual judge. These results should be distinguished.

51. **LEAST — E01:89–90, E00b:59–63.** Enter exactly one quarter of the unweighted mean of `push_A` from lines 101 and 102, at the selected LR, in mix, step 648, without the prefix, before normalization. Use the analysis value before formatting the table to two decimal places. Record the identical number in `E01.json`. The threshold is exclusionary even at equality.

52. **BAND — E01:97–98.** Calculate the mean of the line-level differences `wins_A − wins_A_with_push_down_10pct`, in percentage points. Include both swap directions and a separate shift for each of the eight prompts. `wins_A_with_push_down_10pct` itself is the percentage of remaining wins, so it does not give the number of lost wins.

53. **POWER — E01:151–153, `tests/power.py:5–27,39–45,74–110`.** Report the results for 12 lines, the number of simulations per row, the log dispersion scenarios of 0.05 and 0.12, the assumed coefficients of variation, the range of true r values, CI coverage and verdict frequencies including the contradiction qualification. The simulation assumes that all measurability conditions are met and that a clear loss of acceptance occurs. It omits first-token collisions. It applies the 0.01 lower bound. The default table ends at a true r = 1, so it does not include power to detect STRONGER.

54. **PREDICTIONS — E01:118,155–157.** Record the predicted r, verdict and directions of the predicted secondary results before viewing corrections for the trained groups. Preserve the distinction between the prediction and the two previously specified expected results. If the lower LR from the E00b exception was used, explicitly label B as not fully learned.

55. **TIME and final settings — E01:3–5,21–23,38,161–163.** Account for 24 training runs of 648 updates each, 12 baseline tests and 24 final tests, totaling 15,552 updates and 92,880 generated answers, additional swap and depth passes and the launching of separate processes. Report the waiting time for machine availability separately. Enter a monetary budget for the rented GPU.

    Also freeze system, q1, q2, say-back, LR, dtype, engine and model identifier. If E01 is to run on a different engine from E00b, perform the one-line check specified in E00b. `run_lines.py:33–34` will reject a second machine with a different engine when using the main JSON. The planned replication requires a separate record of settings and calculation of differences in r line by line without a second verdict.

## Checked and consistent

- 96 facts, 24 families of four, one fact from each group per family, three balanced rotations.
- 5184 examples, 648 batches of eight, no repeated fact within a batch, evenly distributed exposures over 24 rounds.
- A/B/C/D have 0/24/96/96 exposures respectively. In mix, each D has 48 answers used twice. In fixed, only D answers change.
- Twelve evenly used training questions and two distinct test questions. All counts for the eleven tests match the card.
- 1344 unique assigned names and 48 distinct neutral names per line. No old in correction contexts.
- Helper and friend retain the name, location and question of the corresponding w1/q1 correction.
- Shared initialization of both arms based on the line number, Adam with bias correction, loss masking to the answer and end marker, a 24-token limit.
- The base model is queried once per line. Adapter saves scheduled at 162, 324 and 648.
- The algebra of push, rival and their difference. Combining C and D into S in fixed. Six breakdowns, the prefix and the logit variant.
- The t interval across lines, order of decisions, open boundaries of 0.90 and 1.10, UNCLEAR qualifications and the 0.8–1.25 range for ABOUT EQUAL.
- The general deterioration condition requiring positive lower bounds of both the far and reading intervals.
- All 14 executed `Rule`, `Rates` and `Texts` tests passed. I did not perform full verification of the engines or post-crash behavior on the reference machine.

---

# Answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

All changes were made before any training of E00b. "Definitions" are [cards/E01-definitions.md](../cards/E01-definitions.md), registered with the card; the number is the section.

**Verdict**

1. **Accepted.** The floor of 0.01 and the rule for denominators are registered (7).
2. **Accepted.** Every engine writes the checksums of all its result files into `stat.json`. The driver and the analysis compare them. The line itself is known by the checksums of its data, which no other line shares.
3. **Partly accepted.** Curves must be complete, finite and equally long before there is a verdict. Adapters are checked by the driver after each training and by E02, not again by the analysis of E01, because no number of E01
   comes from them.
4. **Accepted**, registered (8).
5. **Accepted.** A line without usable pairs gives NOT MEASURABLE; an auxiliary ratio that cannot be formed counts as contradicting.
6. **Accepted as a description** (5). A true winner outside the best 64 would need a rounding error larger than the distance between the first and the 64th candidate.
7. **Accepted as a description** (5).
8. **Accepted.** Card and definitions (11) say what the programs store and print, and that nobody opens it.
9. **Accepted.** Checksums of weights, tokenizer and configuration, library versions, number of answers side by side and the kind of machine (never its name) are part of the registered settings.

**Unattended trainings**

10. **Partly accepted.** The entry of the child is replaced in one step now. The few milliseconds between creating the lock and writing into it stay, since only the lead starts drivers.
11. **Accepted.** The driver takes a lock on the data folder before it builds anything.
12. **Declined.** On a machine that belongs to others we give way every time. Restarts are in the log, which the lead watches.
13. **Partly accepted.** The small tools have time limits. Waiting for a free machine has none, on purpose.
14. **Accepted**, with a test. Three minutes count from the last sign of use, whichever it was.
15. **Accepted**, with tests. Processes are known by number and starting time, the child is protected from its first moment, and its end is confirmed.
16. **Accepted.** On the reference engine the driver refuses to start without the waiting program.
17. **Accepted.** A tool that does not answer counts as "in use". After unloading, the server is asked again, and nothing starts while a model stays in memory. Tested.
18. **Accepted.** Exact names and checksums.
19. **Declined.** An interruption during the last tests costs at most a repeated training. A third state between "not done" and "done" costs more in mistakes.
20. **Accepted.**
21. **Accepted.** The driver checks finished trainings itself, against the card, right after each one.
22. **Declined.** A failure stops the series on purpose. The driver runs detached, and a new start skips what is finished.
23. **Accepted.** A loss, gradient or score that is not finite stops the training; sizes must be above zero.
24. **Declined.** Tables without a card are for incomplete calibration sets. They print the problems first and never a verdict.

**Card**

25, 26. **Accepted** (1).
27. **Accepted** in the card. The registration takes any whole blocks of four, because later cards will need other lines.
28. **Accepted** (2).
29. **Accepted** (3). "One word away" is gone from the card.
30, 31, 32. **Accepted** (4).
33, 34. **Accepted** (5).
35. **Accepted** (6).
36. **Accepted** (8). The eight ratios for single prompts were missing in the program and are computed now.
37. **Accepted**, added to the program.
38. **Accepted.** The fields are called `helper_mixed` and `friend_mixed`.
39. **Accepted** (6). The push beyond blind copying now uses only the corrections with the same sentence and question; the analyst of the second review had understood the card that way.
40. **Accepted.** The card asks for the ratio.
41. **Accepted as a description.** The curves have no intervals, and the card says so.
42. **Accepted** in card and definitions (6).
43. **Accepted.** The conditions are computed with exact fractions and registered (10).
44. **Accepted.** Closed list (9).
45. **Accepted.** The headline gives the untrained model for A and for S; both are part of the output.
46. **Accepted** (6, 9).
47. **Accepted.** The tables use the names of all lines, print n where a line is missing and give the SD of ratios on the logarithmic scale.
48. **Accepted** (12).

**Audit and open fields**

49. **Accepted** (13). Two words for one answer are refused.
50. **Accepted.** The registration reads rate, settings and least signal from the files of E00b and refuses if step 5 failed. The audit of E00b is read by the lead before registration.
51, 52. **Accepted.** `slad/calibration.py` computes both, tested on a made-up calibration.
53. **Accepted.** The assumptions are in the card, also that ratios above 1 were not simulated.
54. **Accepted.**
55. **Accepted.** The time will come from E00b, waiting apart from computing. A rented card needs its own checked line and its own registration first.
