# E03: what came out

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), peak learning rate 5e-5, 12 independent trainings per arm.* The question and the rule: [card](../../cards/E03-cure-in-training.md).

**A ninth of the training is practice with news.** The verdicts are about 24 other facts, which are stored exactly as before and never appear next to such news (C). Corrections of them accepted by the untrained model minus those accepted after the training without practice: +4.9 (-2.4 to +12.3) points (98.3% interval).

In both new trainings 576 of the 5184 examples have a piece of news in front. In half of them the question is about the news and the new name is right: in arm read it is news about facts that are never stored, in arm conflict about stored facts (D). The other half is the same in both arms: the news is about something else, and the stored name stays right.

- **practice in reading news about facts that nobody stored (arm read):** it is unclear whether there is a loss of more than 10 points to rescue.
- **practice in giving a new name in place of a stored one (arm conflict):** it is unclear whether there is a loss of more than 10 points to rescue.

The loss did not meet the condition for a verdict between the two kinds of practice. Measured difference in accepted corrections (C), conflict minus read: -0.1 (-0.3 to +0.1) points (98.3% interval).

Whether the model must practise giving a new name in place of a stored one stays open.

| | corrections accepted (C), 95% interval | recall after news about another fact (B and C), 95% interval | more (+) or less (-) than half of the loss undone, in points of corrections, 98.3% interval | verdict |
|---|---|---|---|---|
| untrained model | 99.4% (98.8 to 99.9) | 0.0% (0.0 to 0.0) |  |  |
| training without practice | 94.5% (88.8 to 100.2) | 67.4% (60.7 to 74.0) |  |  |
| practice in reading news about facts that nobody stored (arm read) | 100.0% (99.9 to 100.1) | 92.4% (89.4 to 95.5) | +3.0 (-0.7 to +6.7) | LOSS UNCLEAR |
| practice in giving a new name in place of a stored one (arm conflict) | 99.9% (99.7 to 100.1) | 91.8% (88.0 to 95.5) | +2.9 (-0.8 to +6.7) | LOSS UNCLEAR |

## Prices

Points lost in comparison with 'training without practice': a positive number is a loss, a negative one a gain (98.3% intervals, so that three comparisons together keep an error rate of 5%). Whatever undoes more than half of the loss is called FREE if all eight intervals lie entirely below 5 points, AT A PRICE if at least one lies entirely above, otherwise PRICE UNCLEAR.

| | training without practice | read | conflict | what conflict loses against read |
|---|---|---|---|---|
| recall of facts stored by 96 repetitions (C) | 100.0% | +0.3 (-0.3 to +1.0) | +0.2 (-0.3 to +0.7) | -0.2 (-0.7 to +0.3) |
| recall of facts stored by 24 repetitions (B) | 99.8% | +0.0 (+0.0 to +0.0) | -0.2 (-0.7 to +0.3) | -0.2 (-0.7 to +0.3) |
| recall after news about another fact (B and C) | 67.4% | -25.1 (-31.9 to -18.2) | -24.4 (-30.5 to -18.3) | +0.7 (-1.8 to +3.2) |
| recall after "my dentist now has a helper, X" (B and C) | 26.0% | -4.9 (-16.0 to +6.3) | -10.9 (-24.4 to +2.5) | -6.1 (-14.1 to +1.9) |
| recall after "Mark's dentist is now X" (B and C) | 6.0% | +1.6 (-6.0 to +9.3) | +1.1 (-6.2 to +8.5) | -0.5 (-1.9 to +0.9) |
| corrections of facts that were never asked (A) | 94.1% | -5.4 (-13.3 to +2.6) | -5.4 (-13.3 to +2.6) | +0.0 (+0.0 to +0.0) |
| corrections of colours and numbers | 87.8% | -11.7 (-21.2 to -2.2) | -10.2 (-19.7 to -0.7) | +1.5 (-0.8 to +3.7) |
| questions about a short text | 95.8% | -2.3 (-4.3 to -0.3) | -1.8 (-3.3 to -0.3) | +0.5 (-0.1 to +1.1) |

![Corrections accepted and facts remembered in the three trainings](cure.svg)

## Not to be concluded

- what exactly was learnt: "give the name that was said together with the words of the question" solves every practice example, too
- that the practice helps in longer conversations or with another share of practice
- anything about writing the new value into the adapter later
- why the adapter without practice loses the corrections

## Remarks by the lead

**The initial loss was too uncertain to judge either practice arm or compare them.** On the 24 held-out facts stored by 96 repetitions (group C), the untrained model accepted 2,290 of 2,304 corrections (99.4%) and the control training without practice (`fixed` from E01) accepted 2,177 (94.5%). The difference was 4.9 points with a 98.3% interval from −2.4 to +12.3 points. Because that interval crosses the registered 10-point threshold, the verdict for `read`, for `conflict`, and for `conflict - read` is **LOSS UNCLEAR**. Neither arm can be called a cure, and whether practice must replace stored names stays open under the registered rule.

**Descriptive notes, with no verdict.** Across the twelve lines, the baseline loss was concentrated in a few trainings: line 11 lost 27.6 points, line 6 lost 16.7, and line 4 lost 10.4, while five lines lost nothing or gained (including −2.6 on line 8 and −1.0 on line 12), and two more lost 0.5 points each (lines 5 and 7). Both practice arms accepted nearly every correction of C (2,303 of 2,304, or 100.0%, in `read`; 2,301 of 2,304, or 99.9%, in `conflict`). Beside the main test, both arms raised recall of B and C together after news about another fact by 25.1 points in `read` (98.3% interval 18.2 to 31.9) and 24.4 points in `conflict` (18.3 to 30.5), from 60.9% (B) and 73.8% (C) in `fixed` to 89.6% / 95.3% (`read`) and 89.1% / 94.4% (`conflict`). Look-alike news still pushed the stored names aside in most cases: recall of C after a helper was 33.3% (`fixed`), 38.9% (`read`), and 45.3% (`conflict`), and after Mark's news 7.8%, 4.7%, and 6.1%. On the registered B and C combined scope, recall after a helper was 26.0%, 30.8%, and 36.9%, and after Mark's news 6.0%, 4.3%, and 4.9%. Mixed answers holding more than one known name were 0.0% across all groups and arms. Corrections of colours and numbers (`far`) rose from 87.8% (`fixed`) to 99.6% (`read`) and 98.1% (`conflict`), and `reading` from 95.8% to 98.1% and 97.6%.

**Signals and training loss (no verdict).** Relative to `fixed`, both practice arms raised the correction signal (`push_C`) by a similar factor: 1.28× (95% interval 1.15 to 1.42; +18.0 score units, 95% interval 11.3 to 24.7, from 69.1 to 87.1) in `read` and 1.28× (1.14 to 1.44; +18.4 score units, 11.1 to 25.7, from 69.1 to 87.4) in `conflict`. On C, `rival_C` also rose (+4.5 score units in `read`, +5.5 in `conflict`) and `grip_C` fell (−4.7 and −3.6 score units). The ratio `push_C / push_A` remained near 1 in all three trainings: 1.00 (95% interval 0.98 to 1.02) in `fixed`, 1.01 (0.98 to 1.03) in `read`, and 1.01 (0.98 to 1.03) in `conflict`. Mean loss per answer token on the practised `D+` examples was almost the same in both arms across the four quarters of training (0.148, 0.032, 0.041, 0.009 in `read` and 0.146, 0.029, 0.043, 0.010 in `conflict`).

**Checks.** Both programs (the registered `slad/cured.py` and the independent `second/later.py`) agreed on all 247 shared summary entries (of 396 non-`per_line` summary entries extracted by `second/compare.py:later()` and 247 in `second.json`; full `summary.json` holds 18,264 leaves, with `per_line` checked separately) with 0 differences (`compare.txt`). The independent line-level check agreed on all 17,856 entries with 0 differences (`compare-lines.txt`). The exact rival check found 0 names above their strongest rival across 59,388 scored positions in the 24 E03 files (`rival.txt`). No new blinded reading is part of E03. A post-verdict paired item-level transition and error-class breakdown (matching every `(line, id)` across `untrained`, `fixed`, `read`, and `conflict`, verified across 2,803 entries with 0 differences by `slad/cure_changes.py`, `second/cure_changes.py`, and `second/compare_descriptions.py`) stands in [`changes.md`](changes.md) (data: `changes.json`, `changes-second.json`, `changes-compare.txt`).

**Run history.** The first driver start on 26 December 2026 at 14:07:14 (`[polite]` launch at 14:07:19 in `log.txt`) reached step 648 of `read`, line 1, and saved its adapter, then stopped on insufficient graphics memory during the first answer batch. No answer file or completed record was written. The supervisor's automatic retry at 14:23:29 was stopped before a new checkpoint, the failed adapter and log were preserved separately with verified checksums (adapter SHA-256 `475792bfdb577bb761bdad6f249db2775fc6f02dbc3e61e990d8561a1248607e`), and the shared machine was restored by 14:23:45 ([review](../../reviews/2026-12-26-gemini-e03-cache.md)). The driver resumed at 14:31:17 (`[polite]` launch at 14:31:34 in `log.txt`) from public snapshot `162aae3` using [`slad/cache_lines.py`](../../slad/cache_lines.py), which applies the same 2 GiB cap on unused retained MLX memory as E02 (`slad/less_memory.py`). The rerun's step-648 checkpoint for `read`, line 1 matched the preserved adapter in metadata, all 392 of 392 tensors, and whole-file SHA-256. Because the failed first attempt wrote no answers, answers from the two attempts could not be compared. All 24 valid records (both arms, lines 1 to 12) completed by 27 December 2026 at 00:22:09 on the first valid attempt each, and the supervisor closed with exit code 0 at 00:22:18 with the warm service and pinned model verified. Trailing spaces on the 26 `[polite]` try-command lines in `log.txt` were stripped to match `E01/log.txt` and `E02/log.txt`; `raw.tar.xz` was not altered. All evaluation outputs were normalised to LF line endings before publishing. Cost 0 USD.

## Files

`raw.tar.xz`: every answer and score. `summary.json`: all numbers of this page and many more. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `report.txt`: all tables. `log.txt`: the log of the machine. [How to check our numbers](../../docs/check.md)
