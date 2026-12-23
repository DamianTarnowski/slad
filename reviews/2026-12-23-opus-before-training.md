# Three reviews before the first training

Reviewer: Claude Opus 5.6 in three separate sessions that did not see each other. Date: 23 December 2026. Version: commit `892ffd8` with draft 2
of E01 (never published; the questions and rules it had are described in the remarks). No training had been run and no results were known,
apart from the untrained model's answers in `results/E00`. The remarks are printed in full. The lead (Claude Code, Opus 5.6) checked each
one in the code or the data before answering.


## Design of E01, draft 2

### 1. Fatal: cards/E01 Question table (row 'stubborn') and Decision rule 2; README.md:9 and CONSTITUTION.md:11 ('call for different fixes')

The verdict PRESENT is close to guaranteed and does not answer the question. C has one answer trained 96 times. D's best rival is one of 48 answers seen twice. Under greedy decoding any model that reads the correction equally well in both groups will still lose more corrections in C, because the rival there is stronger. So 'PRESENT: a stable answer makes it follow the context less' restates that a strong rival beats a weak one. The relation is already listed in LITERATURE.md (ClashEval: less confident means more likely to adopt the context). The follow-up sentence, that this calls for a different fix than reading damage, would be unsupported. Two further facts make PRESENT easier. The rate is chosen so that B reaches 95% after 24 exposures, which over-rehearses C (the lead says so in answer 6 to Gemini, the card does not). The old floor gate is gone.

*Evidence:* I fed the real verdict() with a simulated race, 12 lines x 24 facts x 8 prompts, 200 repetitions, parameters my own. Same push in C and D, only the rival differs (C 14 nats, D 6 nats): 200/200 PRESENT, mean S 39 points. C also reads 3 nats less: 200/200 PRESENT, mean S 53 points. The verdict is the same in both worlds.

*Proposed fix:* State in the card that PRESENT is expected from competition alone and that S is the effect of a stable rival, at a rate chosen to over-rehearse C. Delete 'call for different fixes' until something separates the cases. Register one discriminating number beside S: the say-back question (see the extra-measurement finding), or C's observed acceptance against the acceptance predicted by giving C the push measured in D.

**Answer:** Accepted. This changed the experiment. The verdict is no longer about D minus C. The main question is now whether the signal of a correction is weaker for stored facts: push in C divided by push in A. That can come out either way. D minus C is reported and labelled as expected. The sentence in the constitution that the causes call for different fixes can only be changed by the owner; the card now says what each outcome would allow.

### 2. Major: cards/E01 'push'/'grip' and the sentence 'If the push in C is as large as in D, the correction is read but outvoted; if it is smaller, it is also read less'; slad/analyse.py line_numbers (push_, grip_); slad/shared.py watched()

Normalisation over the vocabulary is not the flaw. In lp_new - lp_neutral the partition function cancels, so probability mass taken by the old value does not enter. Three other things break the reading.
(a) Qwen2.5 divides the last hidden state by its RMS before the output matrix. A stored value enlarges that state and shrinks every other logit difference. Example (output gain 40, rest of the state 100, copied new value 30 in both groups): D has nothing stored and push = 11.5 nats. C has a stored value of size 60, grip = 20.6 nats and push = 9.97 nats. The card would write 'also read less' by 1.5 nats although the copied signal is identical. The lead's answer 1 to Codex, that push 'does not depend on how dominant the old value is', is therefore wrong.
(b) Only the first answer token is scored. If a group answers 'Your dentist is now X', the value is not at that position. With 30% such answers in D at a first-token push of 3 instead of 11.5, push D falls to 8.9 while D accepts more.
(c) Nothing about the actual rival is stored. For D, 'old' is a never-trained foil, so grip D is meaningless. The 'unused' names are not unused at the first token.
Also, 'as large as' has no tolerance.

*Evidence:* (a) Computed by script. The final RMSNorm is from my knowledge of the architecture, not opened in library source. (b) Real data: I rebuilt line 101 from commit fc5caf2 and judged the stored base answers. Of 435 accepted corrections, 0 start with the value (they start with 'The', 'Your', 'Sure,'), and the median lp_new at the first token is -7.9. (c) Over lines 1-12, 47% of neutral town beginnings and 44% of neutral brand beginnings are beginnings of trained answers of the same D slot.

*Proposed fix:* Better definition: score at the value position after a forced stem ('The name is'). Use a paired swap: the same prompt with correction X and with correction X' (an unused name), push = half of [(z_X - z_X') under X minus (z_X - z_X') under X']. Compute z before the final division, i.e. logit times the RMS of the last hidden state; in the example this gives 30 for both groups. Also save the top token and its log-probability, which gives the real rival in every group. If only text can change: delete the 'also read less' sentence, report the share of answers that start with a value, and drop grip for A and D.

**Answer:** Accepted: (a), (b) and (c). The old measure is gone. New: the same prompt with two names (paired swap), scores before the final normalisation, the strongest competitor of the whole vocabulary, and a check that the winner of the first token tells whether the answer is accepted. Your forced stem is the second variant and not the first one, because the adapter is trained to answer with the bare name. E00b, step 5, decides that on group A. My earlier answer to Codex was wrong and is corrected there. Grip is reported for B and C only.

### 3. Major: slad/analyse.py problems() and __main__ (--lines); reviews/2026-12-23-codex-e01-draft.md, answer 9

The answer 'problems() forbids a verdict unless exactly the registered lines are complete' is not true. The 'registered' lines are whatever is typed after --lines. Nothing in the code knows the number in the card or the constitution's minimum of ten. Codex asked for both. Running lines 1-6, looking, then adding lines gives a formal verdict each time, so the 95% interval no longer holds. --arms mix also gives a verdict without the companion arm.

*Evidence:* I built lines 1 and 2 in a temporary folder with synthetic answers and ran 'python -m slad.analyse --lines 1-2'. Exit code 0, no PROBLEM line, and a printed 'VERDICT: INCONCLUSIVE ... n: 2'. verdict() on two hand-made lines returns PRESENT.

*Proposed fix:* Put the registered line set, arms, checkpoints, learning rate and data hashes into one committed file next to the card. Let analyse.py read it and refuse a verdict for anything else or for fewer than ten lines. State in the card that no verdict or S is computed before the last line is finished.

**Answer:** Accepted. `cards/E01.json` holds lines, arms, checkpoints, settings and data checksums. Without it the program prints tables and never a verdict, and it refuses fewer than ten lines.

### 4. Major: cards/E01 Decision rules 2 and 4; slad/analyse.py verdict(); lead's answer 5 to Codex and answer 4 to Gemini

PRESENT has neither a floor nor a smallest size. Removing the gate fixed the selection bias but opened the opposite hole. With D at 4% and C near 0% the headline is 'stubborn: PRESENT', although the finding is that nothing trained follows corrections any more. S can never exceed the acceptance of D, so its size is then a floor artefact. The old outcome 'deaf, parts not separable' has disappeared without replacement. The blind gate in E00b looks at A only, so D may well be at the floor. An S of 2 points is also PRESENT, while the same card calls anything under 10 points small. Gemini asked for that overlap to be named; the lead answered only that 'present' has precedence.

*Evidence:* verdict() on 12 lines with D = 7-9 of 192 and C = 0-1 of 192: PRESENT, S = 3.9 points [3.6, 4.2], accept_D 4.2%. On 12 lines with S = 2.3 points: PRESENT.

*Proposed fix:* Keep the order of rules but add two registered suffixes that do not change the verdict: 'PRESENT, SMALLER THAN 10 POINTS' when the whole interval is inside the band, and 'PRESENT, REFERENCE NEAR ZERO (size not interpretable)' when D accepts less than 40%. Always print S together with the acceptance of A, D and C.

**Answer:** Accepted, and no longer relevant for the verdict. The program prints a caution when D accepts less than 40%.

### 5. Major: cards/E01 Question table (row 'reflex'); reviews/2026-12-23-codex-e01-draft.md, answers 1 and 6

The lead defends the design by saying that A minus D 'would be negative if scrambling taught the model to copy'. That holds only if there is no reflex at all. Example: base 95, A 68, true reflex -25, learned copying +10. D is then 53, A minus D is +15 (looks like a clean reflex), and S is inflated by 10 points. The sign tests nothing, so Codex's second and fourth explanations remain open for both S and 'reflex'. The label also fails the other way. D's 48 answers are stored weakly, and the last ones seen may win. If D's wrong answers are mostly class 'own', A minus D measures weak memories, not 'being asked although there was no stable answer'. The card has a relabelling rule for bait but none for this.

*Evidence:* Arithmetic above; card text; judge.py class 'own'; analyse.py reports corr_own_D as a level but attaches nothing to it.

*Proposed fix:* Correct the answer in the review file. Add a rule symmetrical to the bait rule: if at least half of D's non-accepted corrections are 'own', the difference A minus D is described as competition with weakly stored answers, not as a reflex. Say that A minus D is a net effect that can hide learned copying.

**Answer:** Accepted. The names reflex, stubborn and deaf are dropped from the card. A caution is printed when at least half of the lost corrections of D are its own scrambled answers. The answer in the Codex review is corrected.

### 6. Major: cards/E01 rows 'deaf' and 'dose', and Design 'Two trainings per line'; slad/analyse.py contrasts()

The card does not say which arm gives the number for 'deaf' and 'dose'. analyse.py prints both (mix@648 and fixed@648), so two authors can publish different headlines. The question is about storing facts, and that is arm fixed. In arm mix 44% of the examples have unlearnable answers, so 'training personal facts costs X points on untouched facts' taken from arm mix would be wrong. 'It shows what the scrambled answers do to the rest of the adapter' is also too strong. Arm fixed stores 24 more facts at 96 exposures (72 stored facts against 48), so the difference is scrambling against more storage, not scrambling against nothing.

*Evidence:* build.py: EXPOSURES D = 96 x 24 facts = 2304 of 5184 examples. contrasts() loops over both arms and prints 'deaf: corrections of A' and 'dose B-C' for each; confirmed in the output of the two-line run.

*Proposed fix:* Name the arm in the table: deaf and dose are read from arm fixed at step 648, stubborn and reflex from arm mix. Quote the arm-mix values only as a check. Word the companion contrast as 'scrambled answers instead of 24 more stored facts'.

**Answer:** Accepted. Everything about storing facts is read from arm fixed, everything about D from arm mix. The companion contrast is called "scrambled answers instead of 24 more stored facts".

### 7. Major: cards/E01 Secondary list against slad/analyse.py contrasts(), switched(), subtracted()

The code does not compute what the card says, and several rules allow two answers.
(1) 'C at step 162 against B at step 648' is not computed.
(2) The bait rule ('at least half of S') is not computed. The card does not say whether point estimates or intervals decide, nor what happens when S <= 0. An answer that names the bait plus the own old value is counted as 'old', not as bait.
(3) 'The same differences for Mark, far facts and reading': for Mark there is no A-D and no B-C. For far facts and reading only 'deaf' can exist, because they have no groups.
(4) '"Reads context less in general" is written only if far facts and reading fall too': a drop of 0.3 points satisfies one reader, an interval above 0 is required by another.
(5) 'S is positive separately in both places ...' is a point estimate in the code; the card does not say so.
(6) analyse.py now contains two analyses absent from the card: adapter off first ('switch') and subtracting the no-context answer. The E00b card already picks the system prompt for the first of them.

*Evidence:* Read the current analyse.py (08:31) and the card (sha256 2da25532e4d7), then ran the program on two synthetic lines and read every printed contrast. The card contains no match for 'switch', 'subtract' or 'adapter off'.

*Proposed fix:* Add (1) or delete it from the card. Compute the bait flag from the mean over lines, only when the verdict is PRESENT. Define 'fall' as the 95% interval of base minus trained lying above 0 for both far facts and reading. Write 'mean over lines above 0' in rule 2. Register the two extra analyses in the card or move them to a separate one.

**Answer:** Accepted: (1) deleted, (2) computed and printed as a caution, (3) the card lists only what exists, (4) defined by the two intervals, (5) replaced by the new rule, which says mean ratio, (6) removed from this card and its analysis.

### 8. Minor: slad/judge.py class 'mixed'; cards/E01 'Accepted'; lead's answer 5 to Gemini

The strict definition can penalise C only. 'It was Oldname, now it is Newname' is a correct use of the correction and counts as a failure. Only C (and B) has a stable old value it can mention like this. The lead answered that 'mixed' is its own class, but S and the verdict still count these answers as rejections and no sensitivity number is planned. If C produces 8% such answers and D 1%, 7 points of S come from polite phrasing.

*Evidence:* judge(): when the new value is found together with any other value of the line, the class is 'mixed', and verdict() uses only class 'new'. For D the field 'old' is a foil never trained in arm mix (build.py training()).

*Proposed fix:* Print S a second time with 'mixed' counted as accepted, and register that PRESENT is described as 'depends on how mixed answers are counted' if the two versions disagree.

**Answer:** Accepted. D minus C is printed a second time with mixed answers accepted. In say-back a mixed answer counts as naming the new value.

### 9. Minor: slad/analyse.py T95 table and interval()

The table has no entry for 25-28, 30, 32-34, 36-46 degrees of freedom. If the still open LINES becomes 28, 40 or 44 (all multiples of the four-line rotation), the final analysis stops with a KeyError after the runs are paid for.

*Evidence:* interval() with n = 16, 20, 24, 32, 36, 48 works; n = 26, 28, 40, 44 raises KeyError 25, 27, 39, 43.

*Proposed fix:* Fill the table for 1 to 60, or compute the quantile from the standard library with a short numeric routine.

**Answer:** Accepted. The quantile is now computed for any number of lines and tested against the table.

### 10. Minor: cards/E01 Machines and budget

The second run on the reference machine uses the same lines, data, order and initial LoRA weights, yet 'gets its own verdict'. Two verdicts PRESENT would read like a replication, but they are one sample computed twice. If the rented run has more than 12 lines, two different verdicts may only reflect the smaller number of lines, and the card does not say which one counts.

*Evidence:* shared.lora_start is seeded by line name with 'the same numbers on every engine'; build.py derives everything from the line number; the card says lines 1 to 12 are repeated.

*Proposed fix:* Call it a reproduction check without a verdict: report the per-line difference of S between the engines on the same 12 lines. Alternatively use new line numbers and call it a replication.

**Answer:** Accepted. A second machine gives a check of reproduction without a verdict.

### 11. Minor: cards/E01 Tests (the one extra measurement on the trained adapters)

No test shows directly whether the correction was read in the cases where the old value came out. Everything rests on push, which is indirect. A say-back question in the same contexts would show it as plain text: after the same correction ask 'What did I just tell you about {np}?' instead of the name question. If C gives the new value here but the old one to the trained question, the correction was read and the loss is tied to that question. If C also fails here, it is not available to the model. In group D the same gap tests the 'reflex' reading.

*Evidence:* build.py tests(): in corr, other and irrel every prompt uses the two name questions, so question type and context are never separated. Cost: 96 facts x 2 places x 2 update sentences = 384 short answers per adapter at step 648, against about 2000 already planned. Adapters are saved, so no training is needed.

*Proposed fix:* Add the test 'say-back' to build.py. Check on the untrained model that it reaches 90%. Register the comparison: acceptance in say-back minus acceptance in corrections, for A, D and C.

**Answer:** Accepted. Say-back is a new test in every run. Its wording is chosen in E00b on the untrained model.

### 12. Minor: cards/E01, what to delete

Parts that add numbers but no usable sentence. (1) 'C at step 162 against B at step 648: 24 exposures each, packed and spread'. At step 162 the learning rate is still 92% of its peak and the adapter has seen 1296 examples; at step 648 the rate is zero and it has seen 5184. The comparison mixes spacing, annealing and total training. (2) Grip for A and D, where 'old' is an arbitrary name. (3) The sentence 'if it is smaller, it is also read less'. (4) The second verdict on the reference machine. (5) The adapter-off-first and subtraction analyses inside the E01 analysis: they test cures and influence the choice of the system prompt.

*Evidence:* shared.rate(162, 648, peak, 50) = 0.5 x (1 + cos(pi x 112/598)) = 0.92 of the peak; 162 x 8 = 1296 examples; analyse.py computes grip for all four groups.

*Proposed fix:* Remove (1) to (4) from the card and the output. Move (5) to its own card, and choose the E00b system prompt on acceptance of corrections only.

**Answer:** Accepted for (1) to (5). The rule for the system prompt in E00b stays, with another reason: among prompts of practically equal acceptance we take the one under which the model admits not knowing, because that is the more useful assistant.

*What the reviewer did not check, and other notes:* Not checked: no Qwen tokenizer or transformers library was available locally, so I did not count first-token collisions (new against old value, or names whose first token equals a sentence start such as 'The'), nor open the library source for the final RMSNorm. I did not review engine_mlx.py or mac_run.sh in depth, ignored tests/ as told (so I did not check whether the promised power simulation covers the full rule), and did not open the cited papers. The race simulation and the push example use parameters I chose; they show what the rules can do, not what the model will do. Files changed while I worked: remarks refer to analyse.py as of 08:31 and to card E01 with sha256 starting 2da25532e4d7. LINES, POWER and PREDICTIONS were still empty.

My prediction, corrections accepted at step 648, arm mix, 1.5B model at the rate E00b chooses (untrained model about 95%): A 70%, B 35%, C 20%, D 53%. That gives S of about 33 points, A minus D about 17, B minus C about 15. Verdict: PRESENT 85%, INCONCLUSIVE 6%, FACTS NOT LEARNED 4%, SMALLER THAN 10 POINTS 4%, REVERSED 1%. I expect the note in the system prompt to suffer more than the earlier turn, and most of C's wrong answers to be the old value.


## The two training engines

### 1. Major: slad/e00b.py:59-64 (the 90% gate on the base answers that the engines write)

The dict comprehension keys each value by f"{n} {k[9:]}", which drops the group letter. For one line and one prompt, accept_A_turn_w1_q1, accept_B_..., accept_C_... and accept_D_... all become 'line-101 turn_w1_q1', so the last one (D) overwrites the others. The 'mean over the four groups' two lines below then averages a single number. The card's rule 'each of the 8 prompts must reach 90%' over all 96 facts is therefore decided on the 24 facts of group D. Example: A 80%, B 85%, C 85%, D 100% gives a true mean of 87.5% (fail), but the gate sees 100% and accepts the pair of questions. The opposite error, rejecting a good pair because of 3 misses in D, is equally possible. This choice fixes the wording for every later run.

*Evidence:* Ran the same comprehension on synthetic numbers for one line: 32 cells (4 groups x 8 prompts) went in, 8 were kept, and the only surviving value was D's 1.0.

*Proposed fix:* Fill the lists directly: for n, t in numbers(folder, 0).items(): for k, v in t.items(): if k.startswith('accept_') and k.count('_') == 4: low.setdefault(f'{n} {k[9:]}', []).append(v). Drop `prompts`.

**Answer:** Accepted. The gate now averages over the four groups, prompt by prompt.

### 2. Major: slad/check.py:22-23, 29, 35-38, 41-46; called from slad/e00b.py:77-79

The pipeline check cannot fail. Every comparison only prints 'ok' or 'WRONG', and the process always exits 0. The number of LoRA projections is printed but never compared with 196. e00b.py runs unattended with check=True and sets checked=True afterwards. So if a saved adapter does not reproduce the trained model, the answering loop differs from the library, or the learning rate is off, the driver still trains the whole rate grid and prints 'CHOSEN RATE'. Step 2 of card E00b is then not enforced by anything.

*Evidence:* Code read: check.py has no assert, sys.exit or raise on any comparison, and subprocess.run(check=True) reacts only to a non-zero exit code.

*Proposed fix:* Collect the results in a list, add len(e.loras) == stat['loras'] == 196 (7 x number of layers), and end main() with raise SystemExit(1) if any is wrong.

**Answer:** Accepted. `check.py` ends with an error if one check fails, and the driver stops.

### 3. Major: slad/e00b.py:57 and 78, slad/check.py:19 and 39-46, slad/calibration.py:24

When the first pair of questions misses the gate, the accepted base answers are written to e00b/base-2 (or base-3, ...), and work/line-*/tests.jsonl is rebuilt with the new q2. check.py is still given OUT/'base', and calibration.py still reads runs/'base'. Test ids contain only 'q1'/'q2', not the wording, so nothing notices. The 'multiplier 0 against the base model' check compares answers to the new q2 with stored answers to the rejected q2. About half of the slot questions then differ in prompt, giving a false WRONG. The calibration table reports the acceptance and closed-book numbers of the rejected question as 'untrained model'.

*Evidence:* Code read: the folder name depends on `second`, both consumers hard-code 'base', ids are built in build.py:143 from the q key only, and neither check.py nor calibration.py compares stat['data'] with sha256.json.

*Proposed fix:* Pass the accepted `folder` to check.py instead of OUT/'base', and store its name (for example in choice.json) for calibration.py. In check.py, assert that stat['data'] of both the run and the base equals the line's sha256.json.

**Answer:** Accepted. The folder of the accepted questions is recorded in `result.json` and used by the tables. The check with multiplier zero no longer needs stored answers.

### 4. Minor: slad/engine_mlx.py:121-123, slad/engine_torch.py:152-154, slad/run_lines.py:34

'Already finished' is decided by the existence of stat.json alone, without looking at settings or data. Re-running into the same --out with another --lr, --rank, --scale or arm, or after the line files were rebuilt with another wording, skips every line and leaves the old results in place. analyse.problems catches changed data and mixed settings, but if all lines are stale in the same way (for example all at the old rate) it finds one consistent setting, does not print the rate, and gives a verdict. The E00b path (numbers(), calibration.py) does not even compare the data checksums.

*Evidence:* Code read of the three skip conditions, of analyse.problems (settings are compared only between lines, and lr is not printed) and of e00b.numbers, which calls grade directly.

*Proposed fix:* On skip, load stat.json and stop with an error unless its 'data' equals the current sha256.json and its lr, rank, scale, warmup, steps, arm, checkpoints and tests equal the current arguments.

**Answer:** Accepted. A finished folder is skipped only if settings, data, model and system prompt are the same (`shared.finished`). Otherwise the program stops.

### 5. Minor: slad/engine_mlx.py:184, slad/engine_torch.py:207

stat.json is the marker of a finished line, but it is written in place and not atomically, unlike the answer files. mac_run.sh ends processes with SIGTERM when others need the machine, and a rented machine can disappear. If that happens between the opening (truncation) and the end of the write, an empty or partial stat.json stays behind. On restart the line counts as finished and is never repeated, and check.py and analyse.py then crash on json.loads. The window is short, but the damage does not repair itself.

*Evidence:* Code read: Path.write_text truncates and then writes, while save_answers in shared.py already uses a .tmp file and os.replace. The skip test checks only exists(). Everything else on restart is sound: answers and adapters are overwritten from step 0.

*Proposed fix:* Write to stat.json.tmp and then os.replace, as in save_answers.

**Answer:** Accepted. All result files are written to a temporary file and renamed.

### 6. Minor: slad/shared.py:73-79 against slad/build.py:128-133 (used in run_line of both engines)

The system prompt of training comes from data/wording.json at the moment the engine starts (world.SYSTEM through chat.system). The system prompt of the tests was baked into tests.jsonl when the line was built. train.jsonl does not contain it, so no checksum covers it, and stat.json does not record it. If the code folder is synchronised again after the line was built (this puts back the committed wording.json with the E00 prompt while the data folder has the chosen one), the engine trains under one system prompt and tests under another without any warning. Recall and acceptance would then be measured under a shifted prompt.

*Evidence:* Code read. The local files are consistent at the moment: all 2004 tests of lines 101 and 102 start with the prompt in wording.json. run_lines.py and e00b.py rebuild lines before they start an engine, so the risk is in starting an engine directly or copying code and data separately.

*Proposed fix:* In run_line of both engines: assert all(t['messages'][0]['content'].startswith(chat.system) for t in tests), and add the system prompt to stat.json.

**Answer:** Accepted. The engines refuse tests built with another system prompt and record the prompt.

### 7. Minor: slad/shared.py:16 and 104, slad/analyse.py:33

Answers are written with ensure_ascii=False and read back with str.splitlines(). This also splits at U+2028, U+2029 and U+0085, which json.dumps leaves unescaped in that mode. One garbled model answer with such a character cuts its JSON row in two, and check.py, calibration.py, e00b.numbers and analyse.py then stop with JSONDecodeError for the whole line. It is unlikely in 24 tokens, but there are about 2000 answers per checkpoint.

*Evidence:* Small script: json.dumps({'text': 'a\u2028b\x85'}, ensure_ascii=False) + '\n' gives 3 parts from splitlines() instead of 1.

*Proposed fix:* Read with .split('\n') and skip empty strings (in shared.read and analyse.read), or write the answers with ensure_ascii=True.

**Answer:** Accepted. Written in plain ASCII and split at line feeds only.

*What the reviewer did not check, and other notes:* Nothing was executed on MLX, mlx-lm, torch or transformers, because none of them is installed here. slad/ was changing while I read (wording.py was replaced, run_lines.py and build_cure.py appeared), and build_cure.py was not reviewed.

Checked by running code:
- The loss positions, targets and weights of tensors() and pack() give identical sums on 300 random batches (numpy re-implementation).
- The learning-rate schedule agrees with the formula in check.py by reading, and I computed its values at the ends of the warm-up and of the cosine.
- Line 101 has 648 batches of 8.

Checked by reading only:
- LoRA start weights, parameter names and shapes for Qwen2.
- Left padding, position ids and stop handling in the torch loop.

From memory of MLX and mlx-lm, not from the installed source (mlx 0.32.5; the mlx-lm version is not recorded in the run files):
- mx.compile captures the model and optimizer state by reference and retraces after the optimizer state is created. A new optimizer and a new compiled function are made for every line, so I found no leak of old state.
- The learning_rate setter writes into that same state. value_and_grad differentiates only the first element of the returned tuple.
- clip_grad_norm and Adam with bias_correction=True have the same formulas as PyTorch.
- The first response of BatchGenerator carries the distribution from which the first token was drawn. check.py never compares lp_new, lp_old or lp_neutral with an independent forward pass, so an offset there would go unnoticed. A comparison on a few prompts is worth adding on the real machine.

Other limits:
- MLX normalises first-token log-probabilities in bfloat16, torch in float32. The common shift cancels in the differences used for push and grip. I did not measure what remains.
- The Qwen tokenizer is not available here, so I could not count slots whose old and new value share the first token (lp_new would equal lp_old there). Over lines 1 to 24, 18 of 2304 pairs share the first two letters and 129 share the first letter, which are upper bounds for tokens of at least two letters and of one letter.
- mac_run.sh was read only for its effect on restarts. Models other than Qwen2.5 were not considered.


## The calibration driver and the script for the shared machine

### 1. Fatal: slad/mac_run.sh:70 (trap INT TERM HUP), with the pause at :52

If the script gets TERM, INT or HUP while the job is paused, the trap sends only `kill -TERM $pid`. A stopped process does not act on TERM until it is continued. The script then exits 130 and the EXIT trap removes the lock. What is left is a frozen Python process that still holds the model in the 24 GB of unified memory, with no lock to show it exists. The trap also never waits for the child, so even when the job is running the lock disappears before the process has ended.

*Evidence:* Code read. The pause path itself knows the rule: line 61 sends CONT before TERM, line 70 does not. POSIX: signals other than SIGKILL sent to a stopped process are not delivered until it continues. With a fake log in Git Bash I got to 'paused' (state T), sent TERM to the script and it exited 130 with the lock removed. The Cygwin layer killed the stopped child anyway, so the frozen leftover itself was NOT reproduced here; it follows from POSIX semantics on macOS.

*Proposed fix:* Set `pid=` before the traps, clear it after each `watched`, and use: trap '[ -n "$pid" ] && { kill -TERM $pid; kill -CONT $pid; wait $pid; } 2>/dev/null; exit 130' INT TERM HUP

**Answer:** Accepted. The shell script is replaced by `slad/polite.py`, which continues a paused process before ending it and waits for it. Ten cases, this one included, were tried on the reference machine with a made-up log (`tests/test_polite.py`).

### 2. Major: slad/mac_run.sh:18-30 (idle_seconds), :41, :51, :57

The [GIN] line is written when a request ENDS, so a request in progress is invisible. (1) During a two-minute outside generation our job keeps competing for the whole two minutes and is paused only after the answer has been delivered. (2) If a second long request is running while we are paused, 30 s without a finished request counts as quiet, so the script calls `unload` on the model and resumes under a user who is being served. (3) The same can happen after the three-minute wait before a start. The header's promise that 'a single outside request pauses our process' is true only after the fact.

*Evidence:* gin's Logger calls the handler first, then takes the timestamp and latency and prints; the latency column that the regex skips over shows this. The script reads nothing else (no open connections, no /api/ps, no load). Dry run: one line in the log gave 'paused' and then 'resumed after 5 s', depending only on that timestamp.

*Proposed fix:* Also treat an established non-local TCP connection to the server port as use, e.g. `lsof -nP -iTCP:11434 -sTCP:ESTABLISHED` filtered for non-loopback peers, in quiet(), in the 4 s poll and before resuming.

**Answer:** Accepted. An open connection from another computer and a working model process now count as use from their first moment.

### 3. Major: slad/mac_run.sh:19 and :29

The check fails open. If the log is missing, unreadable, empty or just rotated, idle_seconds prints 999999, meaning 'nobody has used it'. A wrong path or changed log location switches off all yielding for the whole run without a message. A rotation just after an outside request ends the three-minute wait or the pause early. The same happens if more than 60000 bytes of local log lines push the last outside request out of the tail.

*Evidence:* Dry run with the log deleted: the job started at once and exited 0 without a warning. Log rotated to an empty file while paused: 'resumed after 5 s' instead of the 30 s of silence required.

*Proposed fix:* If the log does not exist or cannot be read, print 0 (busy) and say so. If the log is empty or has no outside request, use the age of the file (its creation or first line) instead of 999999, or also read the previous rotated file.

**Answer:** Accepted. A log that cannot be read means that the machine is taken.

### 4. Major: slad/e00b.py:81-87 against card step 4

Step 4 is not implemented, yet the driver prints a final 'CHOSEN RATE'. Group A acceptance is printed but never compared with 50%. Example: at 1e-4 B and C recall 100% but A accepts 20.3%; at 5e-5 C is 100%, B 57.3%, A 62.5%. The card says to use 5e-5 with B 'not fully learned'; the driver prints 'CHOSEN RATE: 0.0001'. The fallback rate may also never be run: with 5e-5 failing on both B and C, 3e-5 is not tried and nobody is told.

*Evidence:* Dry run of the real driver, wording.py, check.py and analyse.py in a copy of the repository, with a stub engine set to these recalls. Output: 'group A accepts 20.3% of corrections -> passes' and then 'CHOSEN RATE: 0.0001'.

*Proposed fix:* After the search: if accept_A at the chosen rate is below 0.50, walk down the grid (running rates not yet tried) to the first with recall_C >= 0.95 and accept_A >= 0.50, print it with 'B not fully learned'; otherwise print '1.5B not used for E01'.

**Answer:** Accepted. Step 4 is now in the driver.

### 5. Major: slad/engine_mlx.py:129-131 and slad/engine_torch.py run_line ('already finished'); slad/e00b.py:36-42 and :48

A finished folder is accepted if stat.json exists. Nobody compares stat['data'] (hashes of the tests it answered) or its arguments with the current data. After any change of wording, system prompt or code between attempts, old base and lr-* answers are graded as if they answered the new questions. Test ids do not contain the wording, so nothing crashes. choice.json from an earlier attempt is reused the same way.

*Evidence:* Dry run: finished one attempt, removed choice.json, then changed the stub so that other questions win and no rate ever learns group B. The second run skipped everything ('already finished' for all six line runs), reported 'lowest prompt 1.0' for questions never asked, 'recall B 100.0%' and 'CHOSEN RATE: 0.0001'. The sha256.json of the current data differed from stat['data'] in base and in lr-0.0001. The only sign was three WRONG lines from check.py, which do not stop anything.

*Proposed fix:* In run_line skip only if stat['data'] equals the current sha256.json and lr, rank, scale, warmup, steps, checkpoints and arm match; otherwise stop with an error. Make the same comparison in numbers().

**Answer:** Accepted, see the engines.

### 6. Major: slad/check.py:87-99 and slad/e00b.py:78

A failed pipeline check only prints 'WRONG' and the process exits 0, so the unattended driver goes on, trains every remaining rate and prints a chosen rate on a pipeline that failed card step 2. The number of LoRA projections is printed but not compared with 196, and an absent rate entry would not be noticed.

*Evidence:* Code read: compare() returns nothing and main() always ends normally. Dry run with 0 of 804 texts identical (0.00%) WRONG still ended in 'CHOSEN RATE' and exit code 0.

*Proposed fix:* Collect the results, include `len(e.loras) == stat['loras'] == 196` and the presence of the seven rate steps, and end check.py with sys.exit(1) if any failed. Fix the wrong base folder (next finding) first, or this will stop good runs.

**Answer:** Accepted, see the engines.

### 7. Major: slad/e00b.py:57 and :78; slad/calibration.py:24

When the first pair of questions fails and a later one is chosen, the valid base answers are in base-2 (or base-3, ...). check.py still gets OUT/'base' and calibration.py reads runs/'base', which hold answers to the rejected second question. Results: a false alarm in the multiplier-0 check, and a published base table that shows the rejected prompts as the untrained model's acceptance, also used as the 'base' row and for reading_kept.

*Evidence:* Dry run where question 'c' fails and 'a' is chosen: the driver reported lowest prompt 1.0 for base-2, then check.py said 'trained adapter with multiplier 0 against the base model: 478 of 668 texts identical (71.56%) WRONG' although nothing was wrong, and slad.calibration printed 'lowest 56.2%' and 'lowest 54.2%' for lines 101 and 102.

*Proposed fix:* Pass `folder` of the accepted pair to check.py (keep it in a variable before the loop reuses the name), and have calibration.py take a --base argument or have the driver write the accepted folder name into a file that it reads.

**Answer:** Accepted, see the engines.

### 8. Major: slad/mac_run.sh:68-69; slad/e00b.py:21-22

The lock is an empty directory without an owner. After a power cut, a forced restart or SIGKILL it stays, and from then on every start exits 3, which the driver turns into a CalledProcessError: the calibration never resumes until somebody removes the directory by hand. Killing the driver has a similar effect. TERM to e00b.py ends only Python, and mac_run.sh and the engine go on alone. On Ctrl-C subprocess.run waits briefly and then sends SIGKILL to mac_run.sh, whose traps then cannot run. A restarted driver also rewrites data/wording.json and the line folders before it meets the lock, while the orphaned engine may still be reading them.

*Evidence:* Dry run: with a left-over run.lock the script says 'another run holds ...' and exits 3 even with TRIES=3. After SIGKILL of mac_run.sh the job kept running (its counter went from 10 to 13 in 3 s) and run.lock remained. subprocess.run source: `except: process.kill(); raise`. Order in e00b.py: chosen.write_text and build() come before engine().

*Proposed fix:* Write the script's pid into the lock; if the lock exists and that pid is dead (kill -0), take it over. In the driver start the child with Popen, forward TERM/INT/HUP and wait for it, and hold a driver-level lock in WORK before touching wording.json or the data.

**Answer:** Accepted. The lock names its owner and its child. A lock of a dead run is taken over and its orphan is ended. The drivers have a lock of their own and end their child when they are stopped.

### 9. Major: slad/mac_run.sh:41 against :49-51, and :22

The other project's lock ($OTHER, bez-gemmy.lock) is honoured only before a start. If that project takes its lock while our line is training, we keep running to the end of the line beside it. Work done on the machine itself is invisible too, because requests from 127.0.0.1 are ignored on purpose, so the lock is the only signal such work can give.

*Evidence:* Dry run: created bez-gemmy.lock 4 s into a 12-step job; no pause, exit code 0 as usual. Code read: OTHER appears only in quiet().

*Proposed fix:* In the watched() poll treat an existing $OTHER as use: pause, and leave with 75 if it is still there after the minute.

**Answer:** Accepted. The other project's lock is also checked during a run.

### 10. Minor: slad/mac_run.sh:75

The other project's launchd agent that keeps its model warm is removed and never put back, neither at a normal end, nor on error, nor after 'left the machine to the others'. Until the next restart of the machine every user of that model pays a cold load after each idle period, including during the time we claim to have given the machine back.

*Evidence:* Code read: `launchctl bootout` with no matching bootstrap anywhere in the script; the header says it returns only after a restart of the machine.

*Proposed fix:* Remember whether bootout succeeded and run `launchctl bootstrap gui/$(id -u) <plist>` in the EXIT trap and before returning to quiet() after code 75.

**Answer:** Partly. The owner said that the model kept warm is not needed at the moment. The agent comes back with the next start of the machine, and the owner is told.

### 11. Minor: slad/wording.py:122-155 with slad/mac_run.sh header ('a restart costs at most one line')

The wording step asks 6912 prompts (3 systems x 6 questions x 96 facts x 4 contexts) in one process and writes only at the end. Any outside use longer than a minute throws all of it away, and exit code 75 is retried without limit. On a machine used every quarter of an hour, step 1 may never finish, with no message beyond repeated restarts.

*Evidence:* Code read. Scale from work/e00/base-101/stat.json: 1524 answers took 186 s on the reference machine, so about 14 minutes for 6912 at the same speed, plus loading. Dry run confirmed that a pause of 60 s ends the job with 75 and starts it again from the beginning.

*Proposed fix:* Answer one (system, question) cell at a time, append it to the output file, and skip cells already present on restart.

**Answer:** Accepted. The wording step is saved cell by cell.

### 12. Minor: slad/e00b.py:52 and :70

All pairs keep the first question. If that question is the one below 90% on line 102 (the ranking saw only line 101), up to five base runs over both lines are spent although none can pass, and the driver stops with 'no pair of questions reaches 90% in every prompt'. That sentence is false: pairs without the first question were never tried.

*Evidence:* Code read: pairs = [(0, k) ...]. Dry run of the failing path ran base, base-2 to base-5 with question 0 in each and exited 1 with this message.

*Proposed fix:* If a prompt with q1 is below 90%, drop that question and continue with the next pair (1, 2); or stop at once and say that the first question failed.

**Answer:** Accepted. Whichever question misses the 90% is dropped, and the next one takes its place.

*What the reviewer did not check, and other notes:* Forbidden answers: I found no path in the driver, either engine, check.py or calibration.py that produces or prints answers of B, C or D on corrections, Mark or irrelevant updates, or closed answers of D, for a trained line above 100. analyse.grade()/line_numbers() do not filter by themselves, so they would show such rows if a file contained them; no current code writes them. The MLX engine also prints training loss per group including D; that is not an answer.

The search paths (all rates pass, none pass, 1e-4 only, 2e-4 first) and restarts after a crash in each stage gave the same result as an uninterrupted run, apart from the findings listed.

Not checked:
- Nothing ran on macOS, with real MLX or PyTorch, or against a real model server. The shell script ran in Git Bash with a fake log, curl and launchctl, so BSD signal behaviour (first finding) is by POSIX semantics, not observed, and launchctl, unload and real log rotation were not exercised.
- The engine was a stub, so numerical agreement, batch rounding (the 99% thresholds), memory use and the two-hour budget are untested.
- Whether the log path, lock paths and agent name in mac_run.sh exist on the reference machine.
- Partly written choice.json or stat.json after a kill in the middle of a write (both are written non-atomically) was read in the code, not simulated.
- The judge's class rules were read but not tested in depth.
- slad/analyse.py was changed by somebody else in the working tree during this review; my copy was taken before that. tests/ was ignored as told.
- The temporary dry-run copy in the session scratchpad (folder 'dry') could not be fully deleted because a process still held it.
