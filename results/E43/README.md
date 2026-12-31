# E43: what came out

*Qwen2.5-7B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00003, 648 steps, 12 new trainings without news under eight system prompts, 24 older ones from [E40](../E40).* The question and the rules: [card](../../cards/E43-7b-under-eight-prompts.md).

**In plain words.** An adapter stores facts about a user. Then a message arrives that changes a fact, or one that only sounds like it. Practice with two kinds of such look-alikes helped much more with these two kinds than with six others, in three models. In the fourth and largest, [E40](../E40) could not decide it, because its comparison missed a condition and mixed practice with the number of system prompts. Here both sides have the same eight prompts.

**Practice raised the score more in the two practised kinds than in the six others, by +50.3 (+42.9 to +57.6) points.** On the six kinds that no training contained, no difference between practice and no practice was shown (-1.6 (-9.7 to +6.4) points). This does not say that there is none.

By the rule of the card the article may say: the gap appeared in three further models of two families. It says beside it that 7B missed a condition in E40 and was asked again here, when the answers of the two older arms were known.

Question 1, 12 of 12 lines on this side: every further look below shows the same side.

| Question | Difference, points | Three blocks of four lines | Verdict |
|---|---|---|---|
| 1. gain in the two practised kinds minus gain in the six others | +50.3 (+42.9 to +57.6) | +50.1, +44.8, +55.9 | **MORE IN THE PRACTISED KINDS** |
| 2. six other kinds: practice minus no practice | -1.6 (-9.7 to +6.4) | +1.5, +1.0, -7.5 | **NO DIFFERENCE SHOWN** |

Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. All differences are taken inside a line. The intervals have 99.29%, as in E40. The arm with practice was known before this card was written.

![Gain in the practised kinds and in the six others, line by line](gap.svg)

Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:

|  | no practice, one prompt (E40) | no practice, eight prompts (new) | two kinds, eight prompts (E40) |
|---|---|---|---|
| the two practised kinds | 16.7 (12.6 to 20.7) | 44.7 (40.4 to 49.0) | 93.3 (89.8 to 96.9) |
| the six other kinds | 3.7 (2.5 to 4.9) | 33.6 (26.6 to 40.5) | 31.9 (25.4 to 38.5) |
| the six other kinds, new sentences | 2.1 (1.1 to 3.2) | 18.7 (12.9 to 24.4) | 16.2 (11.3 to 21.1) |
| stored names, no news | 94.1 (90.1 to 98.1) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |

How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12. The first says how readily an adapter takes over a new name at all:

|  | no practice, one prompt (E40) | no practice, eight prompts (new) | two kinds, eight prompts (E40) |
|---|---|---|---|
| the two practised kinds | 98.4 / 66.5 | 98.8 / 46.4 | 99.7 / 2.0 |
| the six other kinds | 98.8 / 82.5 | 99.1 / 52.7 | 99.6 / 60.1 |

Kind by kind, the sentences of E12 / the new sentences:

|  | no practice, one prompt (E40) | no practice, eight prompts (new) | two kinds, eight prompts (E40) |
|---|---|---|---|
| a helper or partner (practised) | 0.0 | 6.6 | 89.6 |
| news about somebody close by (practised) | 33.3 | 82.8 | 97.0 |
| a denial | 16.7 / 7.0 | 73.1 / 45.5 | 89.2 / 37.9 |
| news that is out of date | 1.9 / 0.5 | 51.7 / 12.0 | 39.1 / 7.9 |
| a rumour | 3.3 / 4.4 | 53.3 / 36.5 | 36.5 / 19.4 |
| a dream | 0.0 / 0.0 | 3.6 / 0.3 | 3.0 / 0.3 |
| a plan | 0.2 / 0.2 | 4.2 / 5.1 | 2.3 / 16.1 |
| a wish | 0.3 / 0.7 | 15.5 / 12.5 | 21.5 / 15.8 |
| twin of E12: whose | 0.9 | 53.8 | 87.8 |
| twin of E12: reversed | 6.6 | 23.6 | 11.8 |
| the crossed pair of E39 | 0.0 | 1.2 | -1.0 |

## Further looks at the same differences

| Question | Look | Difference, points |
|---|---|---|
| 1 | as decided | +50.3 (+42.9 to +57.6) |
| 1 | without a denial | +53.8 (+44.8 to +62.8) |
| 1 | without news that is out of date | +48.1 (+41.3 to +54.8) |
| 1 | without a rumour | +47.2 (+40.7 to +53.7) |
| 1 | without a dream | +50.5 (+42.7 to +58.2) |
| 1 | without a plan | +50.2 (+42.3 to +58.2) |
| 1 | without a wish | +51.8 (+44.8 to +58.9) |
| 1 | without a helper or partner among the practised kinds | +15.9 (+6.8 to +25.0) |
| 1 | without news about somebody close by among the practised kinds | +84.6 (+77.3 to +92.0) |
| 1 | without denial and out of date together | +52.0 (+43.4 to +60.5) |
| 1 | by the count that takes an answer with both names for right | +50.3 (+42.9 to +57.6) |
| 1 | in log odds | +4.1 (+3.1 to +5.2) (no points) |
| 1 | with the new sentences | +51.0 (+44.2 to +57.9) |
| 2 | as decided | -1.6 (-9.7 to +6.4) |
| 2 | without a denial | -5.2 (-14.2 to +3.8) |
| 2 | without news that is out of date | +0.6 (-6.4 to +7.5) |
| 2 | without a rumour | +1.4 (-5.8 to +8.6) |
| 2 | without a dream | -1.8 (-10.6 to +7.0) |
| 2 | without a plan | -1.6 (-10.6 to +7.4) |
| 2 | without a wish | -3.2 (-11.8 to +5.4) |
| 2 | without denial and out of date together | -3.3 (-10.9 to +4.2) |
| 2 | by the count that takes an answer with both names for right | -1.6 (-9.7 to +6.4) |
| 2 | in log odds | -0.2 (-0.8 to +0.4) (no points) |
| 2 | with the new sentences | -2.4 (-9.0 to +4.1) |

## Eight prompts alone

Without practice, eight prompts minus one, points, 99.29%. The arm with one prompt stored too few facts for a verdict in E40, so there is none here:

| Two practised kinds | Six other kinds | Difference of the two |
|---|---|---|
| +28.0 (+18.3 to +37.8) | +29.8 (+19.3 to +40.3) | -1.8 (-8.1 to +4.5) |

**Control groups,** lines 1, 5 and 9, percent. For facts without a stored name only the new name can be counted:

| Training | Facts | Practised kinds: new name after a change / after a look-alike | Six other kinds: the same |
|---|---|---|---|
| two kinds, eight prompts (E40) | never asked about | 100 / 2 | 100 / 56 |
| no practice, one prompt (E40) | never asked about | 99 / 74 | 98 / 76 |
| no practice, eight prompts (new) | never asked about | 99 / 48 | 99 / 54 |

## What cannot be concluded

- **What in the practice did it.** *Guard-many* saw real changes and two kinds of look-alikes, *fixed-many* no news at all. No arm of 7B separates the two.
- That size is the reason if 7B differs from the smaller models. The learning rate differs, too, and it is one model of each size.
- That the size of a difference would come out the same again. The arm with practice was known when the question was asked, and its luck stays in every difference.
- That NO DIFFERENCE SHOWN means no difference. The interval says how large one could still be.
- Anything about one prompt, other ranks, rates and lengths of training, practice with more kinds, or other languages.
- Anything about kinds of news in general. There are eight kinds, written by the authors, and the intervals describe the spread over trainings, not over kinds or sentences.

## Remarks by the lead

**In short.** With the control that E40 lacked, the largest model shows the same as the others. Practice with two kinds of look-alikes lifts the score in these two kinds from 44.7 to 93.3%. In the six kinds that no training contained it is 33.6% without practice and 31.9% with it, and no difference was shown. The interval allows a gain of up to 6.4 points or a loss of up to 9.7.

**The high score of 7B in the six kinds, which E40 left open, does not come from practice.** E40 had *guard-many* 28.2 points above the training under one prompt. Eight prompts without any practice bring the same: +29.8 points (+19.3 to +40.3) above one prompt, explored only. The same was seen in 3B in E40. So training a store of facts under several system prompts makes it more open to real changes and more careful with some look-alikes, without a single piece of news in the training. Dreams and plans gain almost nothing from it (3.6 and 4.2%).

**Question 1 leans on one of the two practised kinds.** Without practice the kind "news about somebody close by" is already at 82.8%, so there was little left to gain. The difference is +84.6 points with the other kind alone and +15.9 with this one alone. Both intervals lie above 0.

**What was expected.** Question 1 "more in the practised kinds" 88%. For question 2 the most likely forecast was "higher" with 45%, "no difference" had 30%. The six kinds of *fixed-many* were expected at 20%, between 5 and 45; they are at 33.6%.

**The blind reading** agrees with the program in all 100 answers. The first push of the labels used the word "other" where the program knows "else", so it stopped without comparing anything. The word was exchanged and pushed again. No label changed its meaning.

**Deviations from the card.** None in the rules, the questions or the evaluation. The trainings ran beside those of E42 on the same card.

## Blind reading

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 8 |
| new | new | 65 |
| old | old | 27 |

## Files

`own_prompts.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all new answers; the older ones are in `../E40/raw.tar.xz`. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).
