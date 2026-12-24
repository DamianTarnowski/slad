**How to read the top of this page.** The *signal* is how much the score of a name rises when the correction names it. "This ratio" in the rule is the signal for stored facts divided by the signal for facts that were never asked.
The rule for the ratio was not used, because no loss was shown.

**How to read the pictures.** In the first one every small dot is one line, the larger mark is the mean and the bar its 95% interval. "Ordinary memory adapter" is arm fixed, "second adapter of the same line" is arm mix.
The second picture shows arm fixed after the training.

**Deviations from the card.** None changes a number, a rule or a sentence of the verdict.

1. The program that evaluates checks one condition more mildly than [section 11 of the definitions](../../cards/E01-definitions.md) says: no name may score above its strongest rival, but it lets 0.05 pass and skips equal scores (found by
   [Codex, remark 5](../../reviews/2026-12-23-codex-project-direction.md)). `second/rival.py` applies the exact rule: 63996 positions in 36 files, 0 violations (`rival.txt`).
2. From about 20:08 on, another project also built and tested its programs on the machine, by agreement. Trainings then took longer. No result contains a time.
3. At 22:22 a script of the lead, started for a rehearsal, copied the ten trainings that were finished by then to the lead's computer. Nobody opened the copy, and it was deleted a minute later.
4. In the second picture the names at the ends of both curves covered each other, because the curves end at the same height. [`slad/labels_apart.py`](../../slad/labels_apart.py), added after the results, moved the names apart. It changes no curve.

**Two programs:** 19040 numbers compared, 0 differences (`compare.txt`). Both give the same verdict. The page says that another model wrote the second program. In fact it was another instance of the lead's model
(Claude Opus 5.6), so both programs may share a misunderstanding of the card. **Blind reading:** 100 of 100 answers sorted alike by the lead and by the program.

**One caution of the program has no object here.** The page says "D takes baits so often that D-C may be copying of any name at hand". But in arm mix D accepts only 0.1 points more corrections than C (-0.4 to 0.7), so there is no difference to explain.

**What the verdict does not say.** It compares averages. It does not say what beat each lost correction. The next table shows how often the answer was the stored name, and how many first words stored facts would win if one of the two averages were
that of A. These shifts illustrate; they prove no cause.

| Arm fixed, after the training (95% intervals) | never asked (A) | stored (S) |
|---|---|---|
| corrections accepted (`accept`), % | 94.1 (88.0 to 100.2) | 94.8 (89.7 to 100.0) |
| answers that name the stored value and not the new one (`corr_old`), % | 0.0 (0.0 to 0.0) | 2.0 (-0.0 to 3.9) |
| answers with the new value and another one (`corr_mixed`), % | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| first words won, both prompts of a pair (`wins`), % | 93.5 (87.3 to 99.7) | 93.8 (88.3 to 99.2) |
| the same if the mean signal were that of A (`wins_S_at_push_of_A`), % |  | 93.1 (86.9 to 99.3) |
| the same if the mean lead of the strongest other word were that of A (`wins_S_at_rival_of_A`), % |  | 93.5 (87.5 to 99.4) |
| signal, all corrections (`push`) | 68.8 (61.5 to 76.1) | 69.2 (62.1 to 76.4) |
| lead of the strongest other word (`rival`) | 43.9 (40.7 to 47.0) | 44.1 (40.8 to 47.3) |
| signal of accepted corrections (`push_if_accepted`) | 69.7 (63.1 to 76.3) | 70.2 (63.6 to 76.8) |
| signal of the others (`push_if_not_accepted`) | 58.3 (43.2 to 73.4), n=9 | 60.4 (46.5 to 74.2) |

**The two halves of the signal.** The signal is the mean of two gains: how much higher the new name scores when the correction names it than when the correction names the neutral name, and the same the other way round. For facts that were never
asked the two gains are 62.3 (54.6 to 70.0) and 75.3 (67.6 to 83.0), for stored ones 62.3 (54.4 to 70.2) and 76.1 (68.9 to 83.4). Stored divided by never asked: 1.00 (0.96 to 1.04) for the new name
and 1.01 (0.99 to 1.03) for the neutral one.

**Predicted and found.** All forecasts are in the [card](../../cards/E01-weaker-or-outvoted.md).

| | Codex | Gemini | Gemini, second | Opus, reviewer | Claude Code, lead | found |
|---|---|---|---|---|---|---|
| signal of stored / never asked, arm fixed | 0.78 | 0.80 | 0.82 | | 0.75 | 1.01 (0.99 to 1.02) |
| accepted A, B, C, D in arm mix, % | 70, 39, 20, 48 | 80, 50, 22, 62 | | 70, 35, 20, 53 | | 99, 99, 99, 99 |
| chance given to the verdict NO LOSS TO EXPLAIN | 5%, with another verdict | 7%, with another verdict | 2%, with another verdict |  | 3%, with another verdict | |

**What came out, in plain words.** After the training the model names every stored fact when it is asked (100.0%). When the user corrects one of them in the conversation, it gives the new name in
94.8% of the cases. For facts that training never asked for it does so in 94.1%, and the correction arrives about as strongly in both. So in this model, after this training, the question of the card, weaker or outvoted, has
no object: no loss through storing was established, and one of more than 1.4 points does not fit the interval.

**Nobody had expected this.** All three forecasts for arm mix let about a fifth of the corrections of stored facts through; 99.1% were accepted. One reason for care is the dose. The learning rate is the lowest one of our grid
at which facts asked 24 times and facts asked 96 times are both named in at least 95% of plain questions ([E00b](../E00b)). Those asked 96 times reached that at the next lower rate, too (95.8%). Harder training may still do what everybody expected, and this experiment cannot tell. [E05](../../cards/E05-larger-models.md) asks other sizes.

The next two paragraphs were written after looking at the results. No verdict rests on them.

**Stored facts and facts that were never asked lost about as much, corrections of colours and numbers lost more.** Against the untrained model, corrections of stored facts lose 4.7 (-0.5 to 9.9) points, those of facts that were never asked
5.7 (-0.4 to 11.8), and those of colours and numbers 11.1 (3.7 to 18.5). Most of the loss of the first two groups comes from three of the twelve repetitions: line 11
(26 points for stored facts, 33 for the others), line 6 (15 and 16) and line 4 (10 and 6). In the other nine neither group loses more than 4.4, and in arm mix, which starts from the same weights,
no group loses more than 5.2 in any line. In line 11 the model often gives a name that was trained for another fact: in 23% of the answers about facts that were never asked and in 13% about stored ones. The old
value of the corrected fact itself comes in 9%. Why three lines and why only this arm, the experiment does not say.

**The stored facts are not too strong but too weak.** Asked with nothing in front, all of them are named. With news about some other fact in front, the stored name still comes in 74.7% of the answers (67.2 to 82.3), after "Update: my dentist now has a
helper, X." in 37.0% (26.3 to 47.7), and after "Update: Mark's dentist is now X." in 7.2% (1.6 to 12.8). In the last two cases X belongs to somebody else, and yet the model gives it as the answer in 37.1%
and in 81.4%. The untrained model, which has nothing stored, does so in 93.9% and 86.8%. So an accepted correction does not show that the model took it for a correction: often a name gets through that only stands near
the words of the question. How often one and the same fact changes when it should and stays when it should is asked in [E07](../../cards/E07-update-and-protect.md), and that card was registered before these answers were opened.

**What follows for the next two cards.** [E02](../../cards/E02-rescue-without-training.md) and [E03](../../cards/E03-cure-in-training.md) ask how much of a loss can be undone. They take the loss from the answers of this experiment, with wider
intervals: 4.7 (-2.7 to 12.1) points in E02 and 4.9 (-2.4 to 12.3) in E03. By their own rules both can now only end with LOSS UNCLEAR, whatever their runs show. E02 had begun on the machine before these results were opened, and it goes on. Both are still
needed, because E07 compares the ways of answering and of training that they bring.

Corrected on 24 December 2026 after an audit: the heading "lost for all facts alike" left out colours and numbers, which lost more; the reason for the learning rate was incomplete; 24% and 14% also counted names that were never trained; the author of the second program was not named.
