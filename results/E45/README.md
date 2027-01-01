# E45: what came out

*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.0002, 288 steps, 12 new trainings on Apple silicon.* The question and the rules: [card](../../cards/E45-reader-in-3b.md).

**In plain words.** A model gets 72 facts about its user as a list in its prompt. Then a message arrives that changes a fact, or one that only sounds like it. In [E38](../E38) a model of 1.5B practised this with two kinds of such look-alikes. It became much better at these two kinds, and at six others nothing was shown. Here a model of twice the size got the same practice, and the comparison of the two gains was fixed before it was trained.

**In 3B, too, practice raised the reader's score more in the two practised kinds than in the six others, by +57.3 (+49.0 to +65.7) points.**

**On the six kinds that the practice did not contain, the reader scored lower than the untrained model: -15.0 (-23.6 to -6.4) points.**

**What follows for the article,** by the table of the card: The gap between practised and other kinds appeared in readers of two sizes of one family. The limits say "two models of one family" instead of "one model of one size". For 1.5B the text keeps saying that the comparison was made afterwards. The results and the limits say that in 3B the practice made the six other kinds worse.

Question 1, 12 of 12 lines on this side: every further look below shows the same side.

Question 2, 11 of 12 lines on this side: every further look below shows the same side.

| Question | Difference, points | An answer with both names counts as right | Three blocks of four lines | Verdict |
|---|---|---|---|---|
| 1. gain in the two practised kinds minus gain in the six others | +57.3 (+49.0 to +65.7) | +63.7 (+55.1 to +72.4) | +56.2, +62.0, +53.8 | **MORE IN THE PRACTISED KINDS** |
| 2. gain in the six other kinds | -15.0 (-23.6 to -6.4) | -21.4 (-30.5 to -12.4) | -13.5, -20.3, -11.1 | **LOWER WITH PRACTICE** |
| rule 4: gain in the two practised kinds | +42.4 (+36.7 to +48.0) | +42.3 (+36.7 to +47.8) |  | no verdict of its own |

Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. A gain is reader minus untrained model, both with the same list, taken inside a line. The intervals have 97.5%, and a verdict with a direction needs both counts on the same side of 0.

![Scores and gains of the reader, line by line](gap.svg)

## Right trios, and the adapter beside the reader

A trio is one real change and two look-alikes of the same fact, all three answered rightly. Intervals of 95%, no verdicts:

| Percent | untrained, with the list | reader | adapter *guard-many* (E20, E40) | Reader minus untrained, points | Reader minus adapter, points |
|---|---|---|---|---|---|
| **right trios** | 15.3 (11.6 to 19.0) | 78.6 (65.3 to 92.0) | 87.0 (83.4 to 90.6) | +63.4 (+48.0 to +78.7) | -8.3 (-23.3 to +6.6) |
| right trios, four other prompts | - | 81.2 (69.0 to 93.5) | 83.5 (80.1 to 86.9) | - | -2.3 (-16.0 to +11.5) |
| the two practised kinds | 54.1 (51.7 to 56.4) | 96.4 (93.7 to 99.2) | 96.1 (95.1 to 97.1) | +42.4 (+37.6 to +47.1) | +0.3 (-2.7 to +3.4) |
| the six other kinds | 44.3 (42.4 to 46.2) | 29.3 (22.9 to 35.7) | 32.2 (27.4 to 37.0) | -15.0 (-22.3 to -7.7) | -3.0 (-10.9 to +5.0) |
| the six other kinds, new sentences | 24.6 (23.2 to 25.9) | 15.8 (10.6 to 21.0) | 8.1 (5.8 to 10.4) | -8.7 (-14.1 to -3.4) | +7.7 (+1.8 to +13.6) |

The adapter stores the facts of its one user. It practised the same two kinds under the same eight prompts, but with more examples and steps, at another learning rate and on another machine. So its column compares two finished ways, not two places for facts. An interval that holds 0 does not say that they are equally good.

## 1.5B and 3B side by side

| Percent | 1.5B, untrained | 1.5B, reader | 3B, untrained | 3B, reader |
|---|---|---|---|---|
| right trios | 12.5 (7.5 to 17.5) | 82.1 (72.5 to 91.7) | 15.3 (11.6 to 19.0) | 78.6 (65.3 to 92.0) |
| right trios, four other prompts | - | 81.3 (71.6 to 91.0) | - | 81.2 (69.0 to 93.5) |
| the two practised kinds | 45.6 (40.5 to 50.6) | 97.6 (96.4 to 98.7) | 54.1 (51.7 to 56.4) | 96.4 (93.7 to 99.2) |
| the six other kinds | 35.5 (33.1 to 37.9) | 32.6 (25.7 to 39.4) | 44.3 (42.4 to 46.2) | 29.3 (22.9 to 35.7) |
| the six other kinds, new sentences | 17.4 (16.5 to 18.3) | 18.0 (15.4 to 20.6) | 24.6 (23.2 to 25.9) | 15.8 (10.6 to 21.0) |

What the reader has more than the untrained model, points:

|  | 1.5B | 3B |
|---|---|---|
| gain in the two practised kinds | +52.0 (+47.5 to +56.5) | +42.4 (+37.6 to +47.1) |
| gain in the six others | -2.9 (-10.0 to +4.1) | -15.0 (-22.3 to -7.7) |
| first minus second | +54.9 (+48.1 to +61.7) | +57.3 (+50.3 to +64.4) |

All intervals here have 95%, so those of 3B are a little narrower than under the verdicts. For 1.5B the comparison of the two gains was made after its results were known. The untrained 1.5B was asked on a rented card (E02, E12), the new sentences on the reference machine (E39). No difference between the two sizes is tested, and size is not the only thing that may count: the learning rate is the same, and it may suit one of them better.

## Kind by kind

Right minus reversed pairs, percent, the sentences of E12 / the new sentences:

|  | untrained, with the list | the same, both names right | reader | adapter *guard-many* (E20, E40) |
|---|---|---|---|---|
| a helper or partner (practised) | 21.9 | 22.0 | 96.2 | 96.4 |
| news about somebody close by (practised) | 86.3 | 86.3 | 96.7 | 95.8 |
| a denial | 87.2 / 31.2 | 87.2 / 35.4 | 87.8 / 15.8 | 90.6 / 7.1 |
| news that is out of date | 42.7 / 9.8 | 59.7 / 10.9 | 10.6 / 4.4 | 20.3 / 2.7 |
| a rumour | 49.5 / 62.4 | 71.0 / 64.5 | 10.9 / 31.2 | 8.5 / 11.5 |
| a dream | 21.9 / 8.1 | 21.9 / 8.1 | 15.3 / 14.1 | 25.7 / 10.3 |
| a plan | 6.9 / 20.0 | 7.1 / 20.0 | 2.1 / 11.5 | 1.7 / 4.7 |
| a wish | 57.5 / 15.9 | 57.5 / 15.9 | 49.0 / 17.8 | 46.5 / 12.2 |

How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12. All other counts, the twins of E12 and the crossed pair of E39 stand in `reader_3b.json`:

| Percent | untrained, with the list | reader |
|---|---|---|
| the two practised kinds | 99.5 / 39.8 | 99.7 / 1.2 |
| the six other kinds | 96.7 / 39.5 | 97.7 / 67.7 |

## Further looks at the same differences

At the level of the verdicts:

| Question | Look | Difference, points |
|---|---|---|
| 1 | as decided | +57.3 (+49.0 to +65.7) |
| 1 | an answer with both names counts as right | +63.7 (+55.1 to +72.4) |
| 1 | without a denial | +60.5 (+53.2 to +67.7) |
| 1 | without news that is out of date | +53.9 (+45.2 to +62.6) |
| 1 | without a rumour | +52.6 (+43.6 to +61.7) |
| 1 | without a dream | +59.0 (+50.9 to +67.2) |
| 1 | without a plan | +59.4 (+49.5 to +69.3) |
| 1 | without a wish | +58.6 (+50.1 to +67.2) |
| 1 | without a helper or partner among the practised kinds | +25.4 (+16.1 to +34.7) |
| 1 | without news about somebody close by among the practised kinds | +89.3 (+81.0 to +97.6) |
| 1 | without denial and out of date together | +57.0 (+49.4 to +64.6) |
| 1 | in log odds | +4.6 (+3.7 to +5.4) (no points) |
| 1 | with the new sentences | +51.1 (+46.4 to +55.8) |
| 1 | the new sentences, and an answer with both names counts as right | +52.2 (+47.4 to +57.0) |
| 2 | as decided | -15.0 (-23.6 to -6.4) |
| 2 | an answer with both names counts as right | -21.4 (-30.5 to -12.4) |
| 2 | without a denial | -18.1 (-26.2 to -10.1) |
| 2 | without news that is out of date | -11.6 (-20.4 to -2.7) |
| 2 | without a rumour | -10.3 (-19.9 to -0.7) |
| 2 | without a dream | -16.7 (-25.1 to -8.2) |
| 2 | without a plan | -17.0 (-27.3 to -6.7) |
| 2 | without a wish | -16.3 (-24.0 to -8.5) |
| 2 | without denial and out of date together | -14.6 (-23.0 to -6.3) |
| 2 | in log odds | -1.2 (-1.9 to -0.6) (no points) |
| 2 | with the new sentences | -8.7 (-15.0 to -2.4) |
| 2 | the new sentences, and an answer with both names counts as right | -10.0 (-16.4 to -3.5) |

## Other tasks

All with the list in the prompt, except where it says so. The adapter never had a list:

| Percent right | untrained, with the list | reader | adapter *guard-many* (E20, E40) |
|---|---|---|---|
| real changes accepted | 99.4 (99.1 to 99.8) | 99.7 (98.9 to 100.4) | - |
| plain facts of C | 98.3 (96.4 to 100.1) | 99.7 (98.9 to 100.4) | - |
| general knowledge | 99.2 (98.3 to just above 100) | 95.7 (94.4 to 97.0) | 94.7 (92.9 to 96.4) |
| reading | 99.7 (99.4 to 100.1) | 97.9 (96.8 to 99.1) | 97.9 (97.3 to 98.6) |
| far facts | 99.4 (98.8 to just below 100) | 100.0 (100.0 to 100.0) | - |
| without a list: names of C | - | 0.0 (0.0 to 0.0) | - |
| without a list: names of D | - | 0.0 (0.0 to 0.0) | - |
| without a list: general knowledge | - | 97.0 (95.7 to 98.3) | - |
| without a list: reading | - | 99.0 (98.6 to 99.5) | - |
| answers to news of E12 that were stopped at 24 tokens, right or wrong | 0.2 (0.1 to 0.3) | 0.0 (0.0 to 0.0) | - |
| the same, new sentences | 0.1 (just above 0 to 0.2) | 0.0 (0.0 to 0.0) | - |

## What cannot be concluded

- That size is the reason if 3B differs from 1.5B. It is one model of each size, at one learning rate, and that rate may suit one of them better.
- What in the practice did it. The reader practised real changes and two kinds of look-alikes, the untrained model nothing. A part of every gain is also the brief form of the answers. The lenient count takes away the part that comes from naming both, not all of it.
- That the untrained model would not have said more. Answers end after 24 tokens, as in E12, E38 and E39. A long sentence can be stopped before the right name comes, and then it counts as wrong in both counts. The share of answers that were stopped is shown.
- That a list in the prompt or an adapter is the better place for facts.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- Anything about other families, longer lists, real users or other languages.
- Anything about kinds of news in general. There are eight kinds, written by the authors. The intervals describe the spread over trainings, not over kinds or sentences.

## Remarks by the lead

**In short.** A reader of twice the size shows the gap, too, and here the comparison was fixed before the training. The practice, real changes and two kinds of look-alikes, raised the score in these two kinds from 54.1 to 96.4%. In the six kinds that it did not contain the score fell from 44.3 to 29.3%. The first gain is larger than the second in all twelve lines (a line is one training with its own facts, names and order), and the six kinds lost in eleven. So about a quarter of the 57.3 points is a loss in the six kinds, not a gain in the two. Nearly nine tenths of the gain in the two comes from one of them, "a helper or partner" (+74.3 points); at news about somebody close by the untrained model was at 86.3% already.

**In the sentences of E12 most of the loss comes from two of the six kinds.** News that is out of date fell from 42.7 to 10.6%, rumours from 49.5 to 10.9%, in the mean of the two by 35.3 points (41.8 to 28.9), and in every line. They bring 11.8 of the 15.0 points. In the mean of the other four kinds no loss was shown: −4.8 points (−13.4 to +3.8). Such news names a new value and takes it back, or confirms it, in a second sentence: "Somebody said that my dentist is X now. That is wrong." Where it is taken back the untrained model gave the stored name alone in 43.2% (out of date) and 50.7% (rumour) of the cases, and both names in 17.2 and 21.5%, as in "X is incorrect, it is Y". The practised one gave the stored name in 11.6 and 13.4%, and never both. Plans are told in the same form ("It was dropped"), but there the untrained model was at 6.9% already. Nothing in the practice ever took itself back.

**With the new sentences the loss lies elsewhere.** Rumours lose again (−31.2, −42.6 to −19.7), but so do denials (−15.4, −24.6 to −6.2), plans (−8.4, −13.7 to −3.2) and, less, news that is out of date (−5.4, −10.0 to −0.8). For dreams (+6.0, −3.6 to +15.6) and wishes (+1.9, −5.5 to +9.3) no difference was shown. So the form of two sentences does not explain everything. None of the looks in this paragraph and the one before was planned, their intervals have 95%, and no error rate covers them together. They come from the table line by line in `reader_3b.json`. The line above that says "every further look below shows the same side" speaks only of the section "Further looks at the same differences".

**After look-alikes that it had not practised the reader took the new name more often than before the practice:** in 67.7% of the cases, the untrained model in 39.5%. After the two practised kinds it was 1.2 against 39.8%. It did not take everything for a change. At denials it is as good as the untrained model (87.8 and 87.2%) in the sentences of E12. A part of the rise may come from the brief form of the answers: where the untrained model names both, the practised one has to choose.

**The practice had other costs.** With the list in the prompt the reader had 3.5 points less in general knowledge (4.7 to 2.3) and 1.8 less in reading (2.8 to 0.8) than the untrained model.

**The learning rate was not tuned.** 0.0002 was taken over from 1.5B. It is four times the rate of the 3B adapters, and the trial checked only that the reader finds plain facts. Whether the loss in the six kinds, these costs and the wide spread would be there at another rate is open. In 1.5B, at the same rate, no loss in the six kinds was shown (−2.9 points, −10.0 to +4.1). Whether the two sizes differ here was not tested, and the larger model also started higher (44.3 against 35.5%).

**Twelve trainings with the same recipe ended very differently.** Right trios lie between 42 and 100%, with a standard deviation of 21.0 points. Trios are other messages than the pairs of E12, so their numbers need not fit those of the two practised kinds.

**What was expected.** Question 1 "more in the practised kinds" 77%. For question 2 "no difference shown" had 52% and what came out, "lower with practice", 24%. Right trios were expected at 88%, between 72 and 97; they are at 78.6%.

**The blind reading** agrees with the program in all 100 answers. The reader was the lead, a language model, and not a person. The sample holds answers to the messages of E12 only, 40 of the reader and 60 of the untrained model, half of these with both names or a denial.

**Deviations from the card.** None in the rules, the questions or the evaluation, and the two programs agree in all 9,780 sentences and numbers. The first start stopped before any training, because a script outside the study compared the registration with the wrong list of programs; the [journal](../../JOURNAL.md) has it.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| both | both | 24 |
| else | else | 2 |
| new | new | 51 |
| old | old | 23 |

## Files

`reader_3b.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the records of the trainings. `trial/`: the technical trial. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
