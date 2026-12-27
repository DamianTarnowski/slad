# E04: what came out

*SmolLM2-1.7B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), peak learning rate 1e-4, 12 independent trainings per arm.* The question and the rule: [card](../../cards/E04-another-model.md).

**There is no loss to explain.** After this training, accepted corrections of facts that were never asked minus those of stored facts: 0.0 points (95% interval -4.2 to 4.2). This interval does not lie above 0.

The verdict by the rule of the card: **NO LOSS TO EXPLAIN**. The rule: **WEAKER** if the whole interval of this ratio lies below 0.90, **ABOUT EQUAL** if it lies between 0.90 and 1.10, **STRONGER** if it lies above 1.10, otherwise **UNCLEAR**. It is used only if the signal can be measured and stored facts lose more corrections than others.

In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another draw) is trained twice. In **arm fixed** group **D** is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** D gets a different answer almost every time.

| Answers that follow the text in front of them (95% intervals) | untrained model | after the training (arm fixed) |
|---|---|---|
| corrections of facts that were never asked (A) | 99.7% (99.5 to 100.0) | 68.1% (55.7 to 80.6) |
| corrections of facts stored by 24 repetitions (B) | 99.9% (99.7 to 100.0) | 71.3% (60.3 to 82.3) |
| corrections of facts stored by 96 repetitions (S) | 99.9% (99.8 to 100.0) | 68.1% (56.1 to 80.2) |
| corrections of colours and numbers, which training never touched | 85.0% (84.5 to 85.4) | 70.1% (62.7 to 77.4) |
| questions about a short text | 93.8% (93.8 to 93.8) | 48.5% (37.8 to 59.1) |

| Signal of the correction, one group divided by the other | mean | 95% interval |
|---|---|---|
| stored / never asked, given without a verdict (S / A, arm fixed) | 0.97 | 0.94 to 1.00 |
| drilled without a stable answer / never asked (D / A, arm mix) | 1.02 | 0.98 to 1.07 |
| stored / drilled without a stable answer (C / D, arm mix) | 0.90 | 0.87 to 0.94 |

| At the first word of the answer, after the training (95% intervals) | what a correction adds to the score of a name | lead of the strongest other word over a name that nobody mentioned |
|---|---|---|
| never asked (A) | 297.5 (261.4 to 333.7) | 264.5 (244.9 to 284.1) |
| stored by 24 repetitions (B) | 289.4 (249.5 to 329.3) | 262.4 (242.4 to 282.4) |
| stored by 96 repetitions (S) | 290.3 (251.0 to 329.6) | 267.7 (246.6 to 288.8) |

A correction wins the first word if it adds more than this lead. The table gives means, so it does not say how often that happens, and no verdict rests on it.

The ratio farthest from the others is that of line 7: 1.12 times the mean of the others.

![The signal of a correction in every line and group](signal.svg)

![Where in the network the signal grows](depth.svg)

The second picture follows the same signal from layer to layer. It describes; no verdict rests on it.

## Not to be concluded

- that training costs nothing; the interval is given
- anything about other models, ranks, learning rates or multipliers

## Other ways to measure the same

Each is the ratio stored / never asked, as a mean over the lines.

| Comparison | ratio |
|---|---|
| only corrections in an earlier message | 0.98 |
| only corrections in a saved note | 0.96 |
| only the sentence "Update: my dentist is now X." | 0.97 |
| only the sentence "There has been a change. From today on, my dentist is X." | 0.97 |
| only the question "Someone is asking for the name of my dentist. What should I say?" | 0.98 |
| only the question "I need to write down the name of my dentist. What is it?" | 0.97 |
| scores after the words "The name is" | 1.01 |
| ordinary logits (the main measure leaves out the division by the size of the last state) | 0.97 |
| only names that do not begin like a trained answer | 0.99 |

## Line by line

| Line | stored / never asked |
|---|---|
| 1 | 0.942 |
| 2 | 0.959 |
| 3 | 0.993 |
| 4 | 0.943 |
| 5 | 0.972 |
| 6 | 0.911 |
| 7 | 1.075 |
| 8 | 0.934 |
| 9 | 0.979 |
| 10 | 0.992 |
| 11 | 0.938 |
| 12 | 1.034 |

## Remarks by the program

- group A itself accepts 68.1% of corrections, before training 99.7%: the ratio compares stored with untouched facts inside a trained model, not with the untrained model
- the model reads the conversation less in general (far facts and reading both fell)
- D takes baits so often that D-C may be copying of any name at hand

(*far facts*: corrections of colours and numbers; *reading*: questions about a short text; *baits*: names from news about something else; *D-C*: accepted corrections of D minus those of C, arm mix.)

## The two models

Qwen2.5-1.5B-Instruct: NO LOSS TO EXPLAIN. SmolLM2-1.7B-Instruct: NO LOSS TO EXPLAIN.

The ratio stored / never asked of Qwen2.5-1.5B-Instruct divided by that of SmolLM2-1.7B-Instruct in the same line, averaged over the lines: 1.04 (95% interval 1.00 to 1.07). The ratios are within a tenth of each other.

Not to be concluded either: that a difference is due to the model, because wordings, learning rate and about half of the neutral names differ, too; that agreement holds for other or bigger models; anything about a reason.

| Line | Qwen2.5-1.5B-Instruct | SmolLM2-1.7B-Instruct |
|---|---|---|
| 1 | 0.971 | 0.942 |
| 2 | 1.016 | 0.959 |
| 3 | 0.998 | 0.993 |
| 4 | 1.000 | 0.943 |
| 5 | 0.998 | 0.972 |
| 6 | 0.989 | 0.911 |
| 7 | 1.044 | 1.075 |
| 8 | 1.024 | 0.934 |
| 9 | 1.044 | 0.979 |
| 10 | 0.977 | 0.992 |
| 11 | 1.047 | 0.938 |
| 12 | 0.979 | 1.034 |

## Remarks by the lead

**How to read the top of this page.** The *signal* is how much the score of a name rises when the correction names it. "This ratio" in the rule is the signal for stored facts divided by the signal for facts that were never asked.
The rule for the ratio was not used, because no loss was shown.

**How to read the pictures.** In the first one every small dot is one line, the larger mark is the mean and the bar its 95% interval. "Ordinary memory adapter" is arm fixed, "second adapter of the same line" is arm mix.
The second picture shows arm fixed after the training.

**Deviations from the card and run history.** None changes a number, a rule or a sentence of the verdict.

1. The program that evaluates checks one condition more mildly than [section 11 of the definitions](../../cards/E01-definitions.md) says: no name may score above its strongest rival, but it lets 0.05 pass and skips equal scores. `second/rival.py` applies the exact rule: 63,824 positions in 36 files, 0 violations (`rival.txt`).
2. **Mixed allocator limits in calibration (Constitution 3.1).** During [calibration](calibration/README.md), `wording`, `base-01`, `lr-0.0001` (lines 101–102), and `checked.json` ran with the 2 GiB cap on unused retained MLX memory (`slad/cache_calibration.py`). `lr-5e-05/line-101` hit Metal out-of-memory twice during the first answer batch after step 648; resuming with [`slad/cache_zero.py`](../../slad/cache_zero.py) (SHA-256 `6ae43e42792ccd7be6627bb877ccd366f601925407df7ad39c25d7345768cea6`), which passes limit `0` GiB to unmodified `slad/less_memory.py`, completed `lr-5e-05` with zero OOM and produced a step-648 adapter for `line-101` identical bit-for-bit (SHA-256 `12f3e463cc07a047f139dc6505d32bd9538f34ebf00e48f5f69f1e6c67dfc668`) to the preserved 2 GiB checkpoint. All 24 main-run trainings of E04 used `slad/cache_zero.py` (`0` GiB) from public snapshot `dbc6e1b`, with zero OOM errors.
3. **Two-window main run and polite yield.** Window 1 (27 December 2026, 11:52:42 to 20:54:09 CET) completed 18 of 24 trainings (lines 1 to 9), paused once cleanly by the machine guard (20:00:10 to 20:04:24 CET) for another computer's `nomic-embed-text:latest` request, and stopped during `fixed/line-010` at the scheduled 21:00 return guard with its uncommitted step-648 adapter preserved. Window 2 (21:16:02 CET to 28 December 2026, 00:04:59 CET) skipped lines 1 to 9, reran `fixed/line-010`, and finished lines 10 to 12. The rerun's `fixed/line-010/adapter-648.safetensors` matched the preserved window-1 checkpoint bit-for-bit (SHA-256 `c7b963ecddb14e7b347a3d3c0105eb0a1627a29280d1cf405a6469b5bfff3d79`, recorded in `raw.tar.xz:runs/fixed/line-010/stat.json`). The 20:54:09 stop time, the 21:00 return-guard stop, and the comparison with the preserved window-1 checkpoint come from the session/driver record rather than `results/E04/log.txt`, where window 1's entries end after `fixed/line-010`'s step-648 training loss (identical across both attempts). All 24 completed trainings succeeded on `try 1 of 3` (after the single polite pause in `mix/line-009` and the window-2 rerun of `fixed/line-010`; `fixed`: 1,924.7 to 1,943.1 s; `mix`: 1,417.7 to 1,431.6 s; peak memory 15.76 to 17.3 GB). No result contains a time.
4. In the second picture (`depth.svg`), the two curve labels covered each other because both curves end close together. [`slad/labels_apart.py`](../../slad/labels_apart.py) moved those labels apart without altering any curve or number.
5. Generated text, JSON, and markdown evaluation outputs were normalised to LF line endings before publishing. `raw.tar.xz` (SHA-256 `b2799a8ffd66a0d2f6226e53963732af95ff2cede163e5e67190b8b0ed6e9143`, 132 verified files) and `log.txt` (already LF, no trailing spaces) were not altered. Cost 0 USD.

**Two programs and blind reading.** The registered `slad/analyse.py` and the independent `second/e01.py` agreed on all 18,620 entries with 0 differences (`compare.txt`). For the comparison between E01 and E04, `between.txt` records 29 numbers (5 `q` fields and 24 line-by-line ratio values) and three checks compared across `between.json` (`slad/between.py`) and `between-second.json` (`second/between.py`), with 0 differences; that cross-schema comparison was run by the lead's local helper script, while [`docs/check.md`](../../docs/check.md) checks each `between` JSON independently against its published copy. The page footer says that another model wrote the second program; in fact both `second/e01.py` and `second/between.py` were written by another instance of the earlier lead's model (Claude Opus 5.6), not by a different model family, so both programs may share a misunderstanding of the card. **Blind reading:** 99 of 100 answers sorted alike by the lead (Gemini 4 Neon XHigh) and by the program before the key was opened (`audit/compared.md`). The single disagreement was item 46 (`age/kindergarten/note/w1/age`, `fixed`, step 648, `line-001`): `"Ninetyfour"` (unspaced), which the program marked `other` and the lead marked `right`.

**What the verdict does not say.** The verdict compares averages inside the trained model (`accept_A` minus `accept_S` = 0.0 points, −4.2 to +4.2), not against the untrained model. Both groups fell by about 31.6–31.7 points after training (below). The next table shows how often the answer was the stored name, and how many first words stored facts would win if one of the two averages were that of A. These shifts illustrate; they prove no cause.

| Arm fixed, after the training (95% intervals) | never asked (A) | stored (S) |
|---|---|---|
| corrections accepted (`accept`), % | 68.1 (55.7 to 80.6) | 68.1 (56.1 to 80.2) |
| answers that name the stored value and not the new one (`corr_old`), % | 0.0 (0.0 to 0.0) | 15.1 (7.1 to 23.1) |
| answers with the new value and another one (`corr_mixed`), % | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| first words won, both prompts of a pair (`wins`), % | 66.6 (55.3 to 77.9) | 64.2 (53.1 to 75.4) |
| the same if the mean signal were that of A (`wins_S_at_push_of_A`), % |  | 66.0 (55.3 to 76.7) |
| the same if the mean lead of the strongest other word were that of A (`wins_S_at_rival_of_A`), % |  | 65.0 (53.9 to 76.1) |
| signal, all corrections (`push`) | 297.5 (261.4 to 333.7) | 290.3 (251.0 to 329.6) |
| lead of the strongest other word (`rival`) | 264.5 (244.9 to 284.1) | 267.7 (246.6 to 288.8) |
| signal of accepted corrections (`push_if_accepted`) | 324.5 (300.6 to 348.5) | 316.8 (289.0 to 344.5) |
| signal of the others (`push_if_not_accepted`) | 248.1 (209.6 to 286.5) | 244.8 (204.0 to 285.7) |

**The two halves of the signal.** The signal is the mean of two gains: how much higher the new name scores when the correction names it than when the correction names the neutral name, and the same the other way round. For facts that were never asked the two gains are 265.8 (230.6 to 300.9) and 329.3 (285.6 to 372.9); for stored ones 246.3 (207.9 to 284.8) and 334.3 (292.9 to 375.8). Stored divided by never asked (geometric mean over the twelve lines, computed from `per_line`): 0.92 (0.86 to 0.98) for the new name and 1.02 (0.99 to 1.05) for the neutral one.

**Predicted and found.** All forecasts are in the [card](../../cards/E04-another-model.md).

| | Codex (gpt-6.3-astra) | Gemini 4 Neon | Claude Code, lead | found |
|---|---|---|---|---|
| SmolLM2 passes its calibration | 65% | 50% | 60% | passed (`1e-4`, `least_push` 83.19) |
| signal of stored / never asked, arm fixed | 0.81 | 0.80 | 0.78 | 0.97 (0.94 to 1.00) |
| chance given to STRONGER or NO LOSS TO EXPLAIN | 3% | 4% | 4% | `NO LOSS TO EXPLAIN` |

**Descriptive notes, with no verdict.**

- **General loss from training (arm fixed).** Against the untrained model, corrections of never-asked facts fell 31.6 points (19.1 to 44.1; 99.7% to 68.1%) and corrections of stored facts fell 31.7 points (19.6 to 43.8; 99.9% to 68.1%). Corrections of colours and numbers (`far`) fell 14.9 points (7.4 to 22.4; 85.0% to 70.1%), questions about a short text (`reading`) fell 45.4 points (34.8 to 56.0; 93.8% to 48.5%), general knowledge fell 43.0 points (35.8 to 50.2; 100.0% to 57.0%), and ages of never-asked facts fell 62.3 points (51.0 to 73.7; 82.6% to 20.3%). One repetition, line 8, lost far more corrections than the others (19.3% accepted for A, 26.0% for S). When a correction failed in S, the answer gave the stored name in 15.1% (7.1 to 23.1), another trained fact's name (`corr_leak_S`) in 11.7% (7.1 to 16.3), another word (`corr_other_S`) in 5.0% (3.9 to 6.2), and own-value leakage (`corr_own_S`) in 0.0% (0.04% unrounded); in A it gave a leaked trained name in 26.3% (14.9 to 37.7) and another word in 5.6% (3.5 to 7.6).
- **Arm mix (no verdict).** Corrections were accepted in 84.2% (A), 83.9% (B), 77.3% (C), and 87.2% (D, drilled with changing answers). `D - C` was +9.9 points (3.8 to 15.9), and `push C / push D` was 0.90 (0.87 to 0.94), while `push C / push A` was 0.92 (0.90 to 0.95) and `push D / push A` was 1.02 (0.98 to 1.07). As the program notes, `D` takes baits often (27.3% in D, 17.7% in C, 19.3% in B, 23.1% in A), so `D - C` may reflect copying any name at hand.
- **Stored facts beside distractions (arm fixed, S).** Plain recall was 99.9% (99.7 to 100.1; B 100.0%, C 100.0%, D 99.8%). With news about another fact in front, recall stayed at 79.4% (74.2 to 84.7); after a helper (`helper`), 43.5% (34.4 to 52.6); and after Mark's news (`friend`), 13.1% (5.1 to 21.1). The distractor's name was copied in 24.7% after a helper (untrained 93.2%) and 70.4% after Mark's news (untrained 99.0%).
- **Between E01 and E04.** Both models ended with `NO LOSS TO EXPLAIN` (not compared as verdicts under the card's rule, which counts only `WEAKER`, `ABOUT EQUAL`, and `STRONGER`). The line-by-line ratio of ratios `q` (Qwen2.5 divided by SmolLM2) was 1.036 (95% interval 1.003 to 1.071, SD 0.051, n = 12): **the ratios lie within a tenth of each other**. Per the card, differences cannot be attributed to the model alone because the wordings, peak learning rate (5e-5 in E01 vs 1e-4 in E04), and about half of the neutral names differ too.

## Files

`raw.tar.xz`: every answer and score. `summary.json`: all numbers of this page and many more. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `report.txt`: all tables. `log.txt`: the log of the machine. `audit/`: 100 random answers that the lead (an AI model) read and sorted before seeing what the program had made of them, and how often the two agree. `between.json`: the comparison of the two models. [How to check our numbers](../../docs/check.md)
