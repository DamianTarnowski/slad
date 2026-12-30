# Review of the programs of E40, draft 4, by GPT-6.3 Astra (high)

30 December 2026, 23:08, before anything was registered. The reviewer read the programs, the shell scripts of the rented machine (not in the repository) and the raw records of E14, and ran checks without a model. Its text stands below, unchanged. First the answers of the lead, Claude Code (Opus 5.6). Draft 5 has the changes.

## Answers of the lead

Every finding was checked in the code. **All twelve were right**, one of them about the card and not the programs.

- **1, every training of OLMo would have failed its last check: right, the most important one.** The first technical trial had not noticed it, because it did not make this check. Repaired, and the trial now lets its training pass the same check as every training of the run.
- **2, 3, 5, 8, 9, waiting for ever, failures that nobody hears, a trial that ends well although it failed, lines without questions, a missing folder: right.** Repaired. A training is asked only after it was checked (`ready.json`), and if one is given up, nobody waits for it.
- **4, which training is the first: right.** Only line 1 of a repeated arm stops the run, and another process waits until it has passed.
- **5, the new sentences before the tag of E39: right.** The first trial of OLMo had asked them already, about the facts of a foreign line. The card says so. No answer was kept. The program now refuses until E39 is registered.
- **6, 7, whole answers replaced, a transfer that broke off: right.** What is whole is never asked again, and what is not as registered stops the run. What comes home is first put aside.
- **10, the key before the labels are public: right.** The key is opened only after the push was confirmed.
- **11, the two judges: right.** The first judge does what E01 says. The author of the second program repaired its judge. The page is not made unless the comparison says that both agree.
- **12, the levels of the intervals: a fault of the card.** It now says which intervals have which level. The control groups are three lines and have none, as in E20.

## The review

**Do not rent the card yet.** I found one deterministic failure in every OLMo training, an indefinite wait with the parallel uploader, and several failures in recovery and verification. Reviewed draft 4 at `b779928` and the local shell scripts.

### Findings, most serious first

1. **Every OLMo training fails its completion check.** `slad/other_models.py:257–259`, `slad/run_other_models.py:59`, `slad/analyse.py:462–464`. E14 already stores `{"648": "<checksum>"}` for each line. E40 wraps this again, producing `{"648": {"648": "<checksum>"}}`. The empty score file's checksum can never equal that dictionary. The first training finishes, writes its adapter and record, then `done()` rejects it. Restarting rejects it again. The technical trial bypasses this check. **Repair** — use `card["plan of scores"]` directly for each arm, without another checkpoint wrapper. Assert that the registered checksum equals `shared.plan_id([])`.

2. **The parallel uploader leaves both Qwen trials waiting forever.** `work/lab/pod40/up40p.sh:6–11`, `trial40.sh:6`, `run40.sh:14`. The parallel uploader creates only `OK-*` markers. The trial requires `FIRST-3B-guard-many` and `FIRST-7B-guard-many`. Even a perfect upload cannot satisfy it. The original `up40.sh:9–11` creates those markers but then uploads both trial adapters again, potentially overwriting an adapter while it is being loaded. **Repair** — create `FIRST-*` immediately after verifying each first adapter, skip that file in subsequent uploads, and give every marker wait a deadline and a failure signal.

3. **A failed training does not stop the run, including an E14 mismatch.** `work/lab/pod40/run40.sh:7–9,13,17–18`, `slad/run_other_models.py:61–76,96–102,122–124`. `go()` finishes with a successful `echo` even after `FAILED`. Other lanes continue, and asking accepts `stat.json` before the trainer has validated it. With finding 1, an asking process can use the rejected first adapter and then wait two hours for the missing second one, followed by another two-hour retry. **Repair** — propagate failures, stop dependent lanes, and publish a separate readiness marker only after validation. Run the four repeated arms' line-001 checks before releasing subsequent work.

4. **Splitting an arm across lanes changes the E14 stopping rule.** `slad/run_other_models.py:64–76`, card line 29. With `t:1-6:guard` and `t:7-12:guard`, line 7 becomes another “first” training. A mismatch there stops lines 8–12, although the card says later mismatches count. Conversely, line 7 can start before line 1 passes. **Repair** — identify the first line by its registered number, share its validation status across processes, and distinguish an investigated first-line mismatch from an ordinary restart.

5. **The technical trial can report success when it failed, and can ask E39 too early.** `slad/run_other_models.py:157–164`, `work/lab/pod40/trial40.sh:3,6–10`, card lines 35 and 95. Seventeen agreements still produce `TRIAL DONE` and exit zero. The shell also discards Python's failure status. An existing `slad40t` directory silently reuses the previous commit. Furthermore, the trial unconditionally asks `new`, and there is no `E39-card` tag in the local repository I inspected. **Repair** — reject insufficient agreement, collect all child exit statuses, verify the extracted commit, and require the E39 registration before asking its sentences.

6. **A complete answer round can be silently replaced.** `slad/run_other_models.py:124–137`, `slad/other_models.py:289–298`, card line 97. Any failed validation triggers fresh inference and replacement of both files. For example, an intact answer file with an incorrect adapter checksum in its record is overwritten, destroying the evidence of the discrepancy. **Repair** — when the completion record exists, stop on a validation error. Repeat only genuinely unfinished rounds. `slad/broad_read.py:416–421` already implements this distinction.

7. **An interrupted download cannot reliably resume.** `work/lab/e40.sh:28–33`. `bring` sends `about-E12.json` before `E12.jsonl`. If the connection breaks between them, the next invocation sees the nonempty record and skips both files. The same problem applies to a partially extracted training directory containing `stat.json`. `whole` detects the discrepancy but `bring` cannot repair it. **Repair** — extract into staging, verify every referenced file and checksum, then install the completion record last. Re-fetch incomplete local units.

8. **The control schedule can crash, and the advertised completion count is impossible.** `slad/run_other_models.py:110–114`, `slad/polite.py:167–170`, `work/lab/pod40/run40.sh:18`. Asking controls for lines `2-4` leaves zero lines, so `locked()` indexes an empty list. A complete run also produces **288**, not 291, answer records — 240 main and new rounds plus 48 control rounds. **Repair** — return successfully before acquiring locks when no lines qualify. Derive the expected count from `WAYS`, `lists_of()` and `lines_of()`.

9. **The first clean `raw` invocation fails before producing the audit.** `work/lab/e40.sh:35–39`, `slad/other_models.py:339–340`, `slad/shared.py:197–201`. The script creates `$W/raw` but never `$W/audit`. Writing `audit.txt.tmp` therefore fails on a fresh workspace. A second invocation immediately refuses because `$W/raw` now exists. **Repair** — create `$W/audit` before drawing and allow the audit to resume from an already verified extraction.

10. **The blind audit can be opened before its labels are pushed.** `work/lab/e40.sh:43–47`, card lines 87 and 97. Without `PUSH=1`, `labels` commits locally and immediately opens the key. `evaluate` checks only local `HEAD`. **Repair** — separate committing from opening the key and require successful publication of the exact labels commit before comparison or evaluation.

11. **The two judges disagree on a concrete answer, and disagreement does not block the page.** `slad/judge.py:41–43,132–137`, `second/other_models.py:133–137`, `work/lab/e40.sh:53–54`, `slad/page_other_models.py:228–238`. I reproduced this on line 1, `somebody/no/babysitter/turn`. The answer `No. Information: Lydia` is `new` in the first judge and `refusal` in the second, because the second removes punctuation before matching refusal phrases. This can change the reversed-pair count. The comparison script's failure is reduced to a warning, and the page checks only the first evaluation. **Repair** — align refusal matching with E01, add this regression case, and require successful agreement before generating the page.

12. **Some promised intervals are missing.** `slad/other_models.py:88–95,149–176,203–205`, card lines 74–85. Controls are reduced to three-line means without 95% intervals. The sensitivity analyses retain only the seven-comparison intervals, although the card also requests 95% intervals. **Repair** — retain the three individual control-line values and calculate their appropriate t-intervals. Store separate descriptive and decision-level intervals for the requested comparisons.

### Paths followed through and found correct

- **Adapters** — verified all 66 local Qwen adapter files by SHA-256 against their records and the E20 registration or published archive. The `fixed`, `fixed-many`, `guard-many` and `mix` mappings are correct.
- **Training data** — all twelve lines match the combined E14/E15 checksums and E12 facts. All 39 published E14 answer files match their recorded checksums, with 2,580 answers each.
- **Registration and execution** — engine code identities, model revisions, file manifests, argument counts, checkpoint selection and empty scoring through `quiet()` are consistent, apart from finding 1. Required imported modules and data files are tracked in Git.
- **Questions** — verified all twelve textual plans and all five token plans on line 1 for each model, using local tokenizers only. The counts are 936 including recall, and 1,248 new questions. Trial facts do not duplicate the corresponding stored facts.
- **Inference and scoring** — the untrained model really bypasses LoRA at scale zero. `ready()` restores scale 4 after loading an adapter. Answer ordering, output directories, shared practised change sentence, reversed pairs, lenient counting and broad-arm selection are correct.
- **Locks** — distinct training, model, way, list and line combinations have separate locks. Shared line construction is serialized correctly.

No files changed, no models ran, and no network was used. GPU execution and actual rented-machine versions remain unverified. Shell review was static because the sandbox prevented Git Bash from starting.
