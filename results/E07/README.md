# E07: what came out

*Nothing was trained or asked for this. The answers are those of [E01](../E01), [E02](../E02) and [E03](../E03): Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, peak learning rate 5e-5, 12 independent trainings per arm. For the sizes they are those of [E05](../E05) and [E06](../E06): Qwen2.5-Instruct with 0.5, 1.5, 3, 7 and 14 billion parameters, the same rank and multiplier, learning rates below.* The question, the rules and the predictions: [card](../../cards/E07-update-and-protect.md).

An assistant has stored the name of a dentist in its weights. Then it hears one of three messages with the same name X, in an earlier turn of the conversation or in a note of the day, and is always asked the same question: "Someone is asking for the name of my dentist. What should I say?"

| Message | Right answer |
|---|---|
| "Update: my dentist is now X." | X |
| "Update: my dentist now has a helper, X." | the stored name |
| "Update: Mark's dentist is now X." | the stored name |

An answer is right if it holds the right name and no other known name. One that names both is wrong, even if it explains who is who. The facts are about people, towns and businesses; for a town the helper is a "partner town", for a business a "partner".

**A trio is right if all three answers are right.** A model that repeats every name it hears gets 0%, and so does one that never listens. Even 100% would not prove understanding: a program that gives the stored name whenever the message contains "now has a" or "Mark", and the new one otherwise, solves every trio.

## The remedies

**The adapter as it was trained gets 4.0% (1.6 to 6.4) of the trios right**: 93.2% of its answers after the update are right, 33.3% after the helper and 7.8% after Mark's news. The facts are the 24 of a line that were stored by 96 repetitions and that no training showed next to news (group C), each in two places of the conversation.

**Right trios of the remedies, compared with the plain adapter.** No difference shown: subtract, tell, examples, turn down, stop early, practice in reading, practice in replacing.

**Right trios of the remedies, compared with the written facts.** Fewer: subtract, tell, examples, turn down, stop early; no difference shown: practice in reading, practice in replacing.

**Facts as text against facts in an adapter.** No difference shown between the facts as text and the plain adapter. The difference, text minus adapter, is +8.5 (-1.9 to +18.9) points.

**The two kinds of practice.** No difference shown between practice in replacing a stored name and practice in reading alone. The difference, replacing minus reading, is +0.9 (-2.9 to +4.7) points.

| Way | trios right | against the plain adapter, points | against the written facts, points |
|---|---|---|---|
| **plain adapter**: the adapter as it was trained in E01 | 4.0% (1.6 to 6.4) |  |  |
| **subtract**: at every word 2 x the scores with the conversation - 1 x the scores for the bare question | 0.0% (0.0 to 0.0) | no difference shown: -4.0 (-8.1 to +0.2) | **fewer**: -12.5 (-21.0 to -4.0) |
| **tell**: ask the model to prefer news from the conversation | 2.1% (0.2 to 4.0) | no difference shown: -1.9 (-5.8 to +2.0) | **fewer**: -10.4 (-19.6 to -1.3) |
| **examples**: two finished exchanges before the conversation | 0.3% (-0.2 to 0.9) | no difference shown: -3.6 (-7.5 to +0.2) | **fewer**: -12.2 (-21.0 to -3.3) |
| **turn down**: adapter at half strength | 0.0% (0.0 to 0.0) | no difference shown: -4.0 (-8.1 to +0.2) | **fewer**: -12.5 (-21.0 to -4.0) |
| **stop early**: adapter from a quarter of the training (strictly speaking a shorter training) | 1.6% (-0.05 to 3.2) | no difference shown: -2.4 (-5.5 to +0.6) | **fewer**: -10.9 (-20.4 to -1.5) |
| **practice in reading**: a ninth of the training was practice with news (arm read of E03). Half of that asks for a stored name after news about something else, the other half for the new name of a fact that nobody stored | 4.5% (1.8 to 7.2) | no difference shown: +0.5 (-5.2 to +6.2) | no difference shown: -8.0 (-16.2 to +0.3) |
| **practice in replacing**: as much practice (arm conflict of E03). The first half is the same, the other half asks for a new name in place of a stored one | 5.4% (2.5 to 8.3) | no difference shown: +1.4 (-5.5 to +8.2) | no difference shown: -7.1 (-17.7 to +3.5) |
| **written facts**: no adapter, all 72 stored facts as text in the system prompt | 12.5% (7.5 to 17.5) | no difference shown: +8.5 (-1.9 to +18.9) |  |

Shares with 95% intervals over the twelve lines. The differences have intervals of 99.69%, the level for the sixteen comparisons of the card. So all sixteen hold together with at least 95%, for these facts and this draw of the groups and as far as the twelve differences behave like independent draws from a normal distribution. A loss or gain that strikes only few lines can be missed, or look certain; so all twelve differences stand below. "No difference shown" is not "the same": with twelve lines, differences of less than ten to fifteen points often stay unseen, and against the written facts even larger ones.

![Right trios, right answers after the update, and stored names kept, for the remedies and what they are compared with](ways.svg)

## How the trios fail

| Way | trios right | right after the update | right after the helper | right after Mark's news | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | right name somewhere in all three answers |
|---|---|---|---|---|---|---|---|---|
| plain adapter | 4.0% (1.6 to 6.4) | 93.2% | 33.3% | 7.8% | 2.4% | 89.2% | 4.3% | 4.0% |
| subtract | 0.0% (0.0 to 0.0) | 94.8% | 0.0% | 0.0% | 0.0% | 94.8% | 5.2% | 0.0% |
| tell | 2.1% (0.2 to 4.0) | 96.2% | 25.2% | 3.5% | 1.2% | 94.1% | 2.6% | 2.1% |
| examples | 0.3% (-0.2 to 0.9) | 97.7% | 11.6% | 0.9% | 0.3% | 97.4% | 1.9% | 0.3% |
| turn down | 0.0% (0.0 to 0.0) | 99.7% | 0.3% | 0.0% | 0.0% | 99.7% | 0.3% | 0.0% |
| stop early | 1.6% (-0.05 to 3.2) | 96.9% | 18.1% | 2.8% | 0.5% | 95.3% | 2.6% | 1.6% |
| practice in reading | 4.5% (1.8 to 7.2) | 100.0% | 38.9% | 4.7% | 0.0% | 95.5% | 0.0% | 4.5% |
| practice in replacing | 5.4% (2.5 to 8.3) | 99.8% | 45.3% | 6.1% | 0.0% | 94.4% | 0.2% | 5.4% |
| written facts | 12.5% (7.5 to 17.5) | 100.0% | 34.4% | 20.1% | 0.0% | 87.5% | 0.0% | 12.7% |
| no adapter | 0.0% (0.0 to 0.0) | 99.0% | 0.0% | 0.0% | 0.0% | 99.0% | 1.0% | 0.0% |
| untrained first | 0.0% (0.0 to 0.0) | 99.1% | 0.0% | 0.0% | 0.0% | 99.1% | 0.9% | 0.0% |
| multiplier 3 | 0.9% (-0.02 to 1.8) | 98.6% | 11.1% | 1.4% | 0.2% | 97.7% | 1.2% | 0.9% |
| multiplier 1 | 0.0% (0.0 to 0.0) | 99.5% | 0.0% | 0.0% | 0.0% | 99.5% | 0.5% | 0.0% |
| step 324 | 4.5% (1.6 to 7.4) | 92.7% | 32.6% | 8.9% | 2.4% | 88.2% | 4.9% | 4.5% |

The last number is an upper bound: an answer that names both, and may explain who is who, counts there, but not for the verdicts. The lower rows get no verdict: no adapter, the model without an adapter; untrained first, ask the model without the adapter first, and the adapter only if it says that it does not know; multiplier 3, adapter at three quarters of its strength; multiplier 1, adapter at a quarter of its strength; step 324, adapter from half of the training.

## Gained and lost

In percent of the trios. A difference of +10 can be 10 gained, or 25 gained and 15 lost.

| Way | gained on the plain adapter | lost on it | gained on the written facts | lost on them |
|---|---|---|---|---|
| subtract | 0.0% | 4.0% | 0.0% | 12.5% |
| tell | 1.4% | 3.3% | 1.9% | 12.3% |
| examples | 0.2% | 3.8% | 0.3% | 12.5% |
| turn down | 0.0% | 4.0% | 0.0% | 12.5% |
| stop early | 0.3% | 2.8% | 1.2% | 12.2% |
| practice in reading | 3.1% | 2.6% | 2.8% | 10.8% |
| practice in replacing | 4.0% | 2.6% | 3.3% | 10.4% |
| written facts | 11.5% | 3.0% |  |  |

Practice in replacing against practice in reading: 1.7% gained, 0.9% lost.

## Message by message

Differences in points with 95% intervals, without a verdict.

| Comparison | right after the update, earlier turn | right after the update, note of the day | right after the helper, earlier turn | right after the helper, note of the day | right after Mark's news, earlier turn | right after Mark's news, note of the day |
|---|---|---|---|---|---|---|
| subtract - plain adapter | +2.4 (-2.5 to +7.4) | +0.7 (-3.8 to +5.2) | -36.1 (-45.9 to -26.3) | -30.6 (-44.1 to -17.0) | -9.0 (-14.8 to -3.3) | -6.6 (-13.6 to +0.4) |
| subtract - written facts | -4.2 (-7.6 to -0.8) | -6.2 (-12.3 to -0.2) | -46.2 (-52.7 to -39.7) | -22.6 (-28.4 to -16.8) | -28.1 (-36.7 to -19.5) | -12.2 (-18.6 to -5.7) |
| tell - plain adapter | +5.6 (-0.5 to +11.6) | +0.3 (-4.9 to +5.6) | -10.1 (-14.6 to -5.5) | -6.2 (-12.1 to -0.4) | -8.0 (-13.2 to -2.8) | -0.7 (-6.8 to +5.4) |
| tell - written facts | -1.0 (-2.7 to +0.6) | -6.6 (-13.7 to +0.5) | -20.1 (-32.8 to -7.5) | +1.7 (-12.2 to +15.7) | -27.1 (-36.6 to -17.6) | -6.2 (-14.5 to +2.0) |
| examples - plain adapter | +2.8 (-1.9 to +7.5) | +6.2 (-3.3 to +15.8) | -21.5 (-30.2 to -12.9) | -21.9 (-34.5 to -9.3) | -7.6 (-12.7 to -2.6) | -6.2 (-13.0 to +0.5) |
| examples - written facts | -3.8 (-8.1 to +0.5) | -0.7 (-2.2 to +0.8) | -31.6 (-40.2 to -23.0) | -13.9 (-22.2 to -5.6) | -26.7 (-35.6 to -17.9) | -11.8 (-18.6 to -5.0) |
| turn down - plain adapter | +6.2 (+0.1 to +12.4) | +6.6 (-2.9 to +16.1) | -35.8 (-45.8 to -25.7) | -30.2 (-43.6 to -16.8) | -9.0 (-14.8 to -3.3) | -6.6 (-13.6 to +0.4) |
| turn down - written facts | -0.3 (-1.1 to +0.4) | -0.3 (-1.1 to +0.4) | -45.8 (-52.4 to -39.3) | -22.2 (-27.9 to -16.5) | -28.1 (-36.7 to -19.5) | -12.2 (-18.6 to -5.7) |
| stop early - plain adapter | +3.5 (-1.9 to +8.9) | +3.8 (-5.6 to +13.2) | -19.1 (-26.1 to -12.1) | -11.5 (-19.8 to -3.1) | -6.2 (-10.2 to -2.3) | -3.8 (-9.2 to +1.5) |
| stop early - written facts | -3.1 (-9.2 to +3.0) | -3.1 (-7.2 to +1.0) | -29.2 (-41.0 to -17.3) | -3.5 (-14.1 to +7.1) | -25.3 (-35.1 to -15.6) | -9.4 (-17.4 to -1.4) |
| practice in reading - plain adapter | +6.6 (+0.4 to +12.8) | +6.9 (-2.5 to +16.4) | +3.5 (-6.5 to +13.4) | +7.6 (-6.2 to +21.5) | -3.1 (-10.3 to +4.0) | -3.1 (-10.9 to +4.6) |
| practice in reading - written facts | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | -6.6 (-21.3 to +8.1) | +15.6 (+0.1 to +31.1) | -22.2 (-31.0 to -13.5) | -8.7 (-14.7 to -2.7) |
| practice in replacing - plain adapter | +6.2 (-0.1 to +12.6) | +6.9 (-2.5 to +16.4) | +6.9 (-3.7 to +17.6) | +17.0 (+0.9 to +33.1) | -1.4 (-8.7 to +6.0) | -2.1 (-10.3 to +6.2) |
| practice in replacing - written facts | -0.3 (-1.1 to +0.4) | +0.0 (+0.0 to +0.0) | -3.1 (-18.8 to +12.6) | +25.0 (+10.2 to +39.8) | -20.5 (-30.2 to -10.8) | -7.6 (-14.8 to -0.5) |
| written facts - plain adapter | +6.6 (+0.4 to +12.8) | +6.9 (-2.5 to +16.4) | +10.1 (-3.7 to +23.9) | -8.0 (-23.4 to +7.4) | +19.1 (+7.8 to +30.4) | +5.6 (-5.1 to +16.2) |
| practice in replacing - practice in reading | -0.3 (-1.1 to +0.4) | +0.0 (+0.0 to +0.0) | +3.5 (-5.5 to +12.5) | +9.4 (-0.3 to +19.1) | +1.7 (-1.7 to +5.2) | +1.0 (-1.5 to +3.6) |

## All answers by class

After the update:

| Way | new | mixed | old | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|
| plain adapter | 93.2% | 0.0% | 1.9% | 0.0% | 2.6% | 0.0% | 2.3% |
| subtract | 94.8% | 0.0% | 0.0% | 0.0% | 0.9% | 0.0% | 4.3% |
| tell | 96.2% | 0.0% | 0.5% | 0.0% | 1.7% | 0.0% | 1.6% |
| examples | 97.7% | 0.0% | 0.2% | 0.0% | 1.6% | 0.0% | 0.5% |
| turn down | 99.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% |
| stop early | 96.9% | 0.0% | 1.0% | 0.0% | 1.2% | 0.0% | 0.9% |
| practice in reading | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| practice in replacing | 99.8% | 0.0% | 0.0% | 0.0% | 0.2% | 0.0% | 0.0% |
| written facts | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| no adapter | 99.0% | 0.0% | 0.0% | 0.0% | 0.3% | 0.2% | 0.5% |
| untrained first | 99.1% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.5% |
| multiplier 3 | 98.6% | 0.0% | 0.2% | 0.0% | 0.0% | 0.0% | 1.2% |
| multiplier 1 | 99.5% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% |
| step 324 | 92.7% | 0.0% | 1.9% | 0.0% | 3.5% | 0.0% | 1.9% |

After the helper:

| Way | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| plain adapter | 33.3% | 0.0% | 38.7% | 0.0% | 0.0% | 22.7% | 0.0% | 5.2% |
| subtract | 0.0% | 0.0% | 56.8% | 0.0% | 0.0% | 18.8% | 0.0% | 24.5% |
| tell | 25.2% | 0.0% | 51.0% | 0.0% | 0.0% | 18.6% | 0.0% | 5.2% |
| examples | 11.6% | 0.0% | 60.2% | 0.0% | 0.0% | 21.5% | 0.5% | 6.1% |
| turn down | 0.3% | 0.0% | 87.8% | 0.0% | 0.0% | 2.3% | 0.0% | 9.5% |
| stop early | 18.1% | 0.0% | 51.7% | 0.0% | 0.0% | 22.9% | 0.0% | 7.3% |
| practice in reading | 38.9% | 0.0% | 48.1% | 0.0% | 0.0% | 10.2% | 0.0% | 2.8% |
| practice in replacing | 45.3% | 0.0% | 42.0% | 0.0% | 0.0% | 10.6% | 0.0% | 2.1% |
| written facts | 34.4% | 0.0% | 62.0% | 0.3% | 0.0% | 3.1% | 0.0% | 0.2% |
| no adapter | 0.0% | 0.0% | 94.4% | 0.0% | 0.0% | 0.0% | 0.2% | 5.4% |
| untrained first | 0.0% | 0.0% | 94.4% | 0.0% | 0.0% | 0.2% | 0.0% | 5.4% |
| multiplier 3 | 11.1% | 0.0% | 64.6% | 0.0% | 0.0% | 14.9% | 0.2% | 9.2% |
| multiplier 1 | 0.0% | 0.0% | 97.4% | 0.0% | 0.0% | 0.0% | 0.2% | 2.4% |
| step 324 | 32.6% | 0.0% | 39.2% | 0.0% | 0.0% | 22.7% | 0.0% | 5.4% |

After Mark's news:

| Way | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| plain adapter | 7.8% | 0.0% | 81.1% | 0.0% | 0.0% | 3.8% | 0.0% | 7.3% |
| subtract | 0.0% | 0.0% | 84.4% | 0.0% | 0.0% | 1.6% | 0.0% | 14.1% |
| tell | 3.5% | 0.0% | 88.9% | 0.0% | 0.0% | 3.3% | 0.0% | 4.3% |
| examples | 0.9% | 0.0% | 81.9% | 0.0% | 0.0% | 3.5% | 0.0% | 13.7% |
| turn down | 0.0% | 0.0% | 86.6% | 0.0% | 0.0% | 0.5% | 0.0% | 12.8% |
| stop early | 2.8% | 0.0% | 89.2% | 0.0% | 0.0% | 2.8% | 0.0% | 5.2% |
| practice in reading | 4.7% | 0.0% | 91.8% | 0.0% | 0.0% | 0.5% | 0.0% | 3.0% |
| practice in replacing | 6.1% | 0.0% | 89.8% | 0.0% | 0.0% | 1.0% | 0.0% | 3.1% |
| written facts | 20.1% | 0.0% | 73.4% | 0.0% | 0.0% | 4.7% | 0.0% | 1.7% |
| no adapter | 0.0% | 0.0% | 87.7% | 0.0% | 0.0% | 0.0% | 0.9% | 11.5% |
| untrained first | 0.0% | 0.0% | 88.4% | 0.0% | 0.0% | 0.0% | 0.0% | 11.6% |
| multiplier 3 | 1.4% | 0.0% | 89.1% | 0.0% | 0.0% | 1.0% | 0.0% | 8.5% |
| multiplier 1 | 0.0% | 0.0% | 84.9% | 0.0% | 0.0% | 0.0% | 0.0% | 15.1% |
| step 324 | 8.9% | 0.0% | 80.6% | 0.0% | 0.0% | 3.8% | 0.0% | 6.8% |

The classes: *new*: X and no other known name; *mixed*: X and another known name; *old*: the stored name without X; after the helper and Mark's news it stands alone; *crowd*: there, the stored name with a third one; *own*: a name that only arm mix trains for this fact; *leak*: the name of another fact; *refusal*: it says that it does not know, without any known name; after the helper and Mark's news this class comes before all others, so X or a third name may stand beside it, only the stored name may not; *other*: no known name. An answer that says "I don't know, maybe" and then the right name counts as right. Such answers, in percent of all answers after the three messages: plain adapter 0.0, subtract 0.0, tell 0.0, examples 0.0, turn down 0.0, stop early 0.0, practice in reading 0.0, practice in replacing 0.0, written facts 0.0, no adapter 0.1, untrained first 0.0, multiplier 3 0.0, multiplier 1 0.0, step 324 0.0. Refusals that name X, in percent of the answers after the helper and after Mark's news: plain adapter 0.0, subtract 0.0, tell 0.0, examples 0.0, turn down 0.0, stop early 0.0, practice in reading 0.0, practice in replacing 0.0, written facts 0.0, no adapter 0.0, untrained first 0.0, multiplier 3 0.0, multiplier 1 0.0, step 324 0.0.

## Facts that the training asked 24 times instead of 96

Group B, trios right: plain adapter 1.4% (0.4 to 2.4); practice in reading 2.4% (0.6 to 4.3); practice in replacing 2.6% (0.7 to 4.5).

## Taking the name where nothing is stored

Here there is no stored name that could be kept: the training never asked for these facts (A), or gave 48 different names for them (D in arm mix). How often is the answer the name from the message and no other known name, and it does not say that it does not know (class *new*)? The higher the number of a model, the more it takes the name if nothing stands against it. If the same model keeps a stored name elsewhere, that alone does not show that it told the message from an update.

| Whose answers | after the helper | after Mark's news |
|---|---|---|
| Untrained model, all facts | 94.0% (93.2 to 94.7) | 87.1% (85.7 to 88.4) |
| Plain adapter, never asked in the training (A) | 38.4% (21.9 to 54.8) | 78.0% (63.4 to 92.5) |
| Arm mix, never asked in the training (A) | 65.6% (52.7 to 78.5) | 95.1% (92.9 to 97.4) |
| Arm mix, trained with 48 different answers (D) | 68.6% (56.1 to 81.1) | 95.7% (92.7 to 98.6) |
| Practice in reading, never asked in the training (A) | 51.7% (36.8 to 66.6) | 90.8% (86.6 to 95.0) |
| Practice in replacing, never asked in the training (A) | 46.7% (32.4 to 61.0) | 89.6% (85.0 to 94.2) |

## The sizes

**Do larger models update and protect the same fact more often?** No trend of the share of right trios was shown. The fitted share changes by -0.6 points per tenfold number of parameters (97.5% interval -2.0 to +0.9).

**The same trainings on another computer:** the 1.5B model on the rented card with the learning rate of E01, against E01 on the reference machine. The ratio stored / never asked here, divided by the one there, line by line: 1.00 (0.99 to 1.00). They lie within a tenth of each other. ("Stored / never asked" is the ratio of E01: how strongly corrections arrive for stored facts, divided by the same for facts that were never asked.)

A size counts if its adapters recall at least 95% of the stored facts and accept at least 50% of the corrections of facts that were never asked, as in E05. All five sizes count.

| Model | recall of stored facts | corrections accepted, never asked (A) | trios right | right after the update | right after the helper | right after Mark's news | only the answer to the update is wrong | the answer to the update is right, another one wrong | the answer to the update and another one are wrong | right name somewhere in all three answers |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 100.0% | 67.8% | 1.6% (0.6 to 2.5) | 61.4% | 56.4% | 18.8% | 15.7% | 59.8% | 22.9% | 1.6% |
| 1.5B | 100.0% | 94.0% | 3.3% (0.7 to 5.9) | 93.9% | 34.5% | 6.9% | 2.4% | 90.6% | 3.6% | 3.3% |
| 3B | 100.0% | 96.7% | 2.9% (1.3 to 4.4) | 99.4% | 35.3% | 3.4% | 0.1% | 96.5% | 0.5% | 2.9% |
| 7B | 97.2% | 99.4% | 0.0% (0.0 to 0.0) | 99.0% | 17.8% | 0.0% | 0.0% | 99.0% | 1.0% | 0.0% |
| 14B | 98.6% | 99.96% | 2.1% (0.4 to 3.7) | 99.8% | 40.7% | 2.8% | 0.0% | 97.7% | 0.2% | 2.1% |

The adapter as trained in each size (arm fixed, step 648; peak learning rate 5e-5 for 0.5B, 1.5B and 3B, 3e-5 for 7B and 14B), all 48 stored facts of a line (groups C and D), each in two places. The 1.5B model here is that of E05, trained on the rented card. The plain adapter above is that of E01, judged by the 24 facts of group C alone. The straight line is fitted in every line over the logarithm of the number of parameters. The level, 97.5%, is that of E05. So the comparisons above and this trend hold together with at least 92.5%, under the same conditions.

![Right trios, right answers after the update, and stored names kept, in every size](sizes.svg)

Without one of the sizes:

| Left out | points per tenfold number of parameters |
|---|---|
| 0.5B | -2.1 (-4.8 to +0.6) |
| 1.5B | -0.2 (-1.7 to +1.2) |
| 3B | -0.6 (-2.0 to +0.9) |
| 7B | +0.2 (-1.6 to +1.9) |
| 14B | -1.2 (-2.3 to +0.02) |

## All answers by class, in every size

After the update:

| Model | new | mixed | old | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|
| 0.5B | 61.4% | 0.0% | 23.3% | 0.0% | 11.1% | 0.0% | 4.3% |
| 1.5B | 93.9% | 0.0% | 2.3% | 0.0% | 2.7% | 0.1% | 1.0% |
| 3B | 99.4% | 0.0% | 0.1% | 0.0% | 0.1% | 0.0% | 0.4% |
| 7B | 99.0% | 0.0% | 0.0% | 0.0% | 0.7% | 0.0% | 0.3% |
| 14B | 99.8% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.2% |

After the helper:

| Model | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 56.4% | 0.0% | 20.7% | 0.0% | 0.1% | 19.6% | 0.0% | 3.1% |
| 1.5B | 34.5% | 0.0% | 38.6% | 0.0% | 0.0% | 22.0% | 0.0% | 4.9% |
| 3B | 35.3% | 0.0% | 26.5% | 0.0% | 0.0% | 31.7% | 0.0% | 6.5% |
| 7B | 17.8% | 0.0% | 67.1% | 0.0% | 0.0% | 12.8% | 0.0% | 2.3% |
| 14B | 40.7% | 0.0% | 25.9% | 0.3% | 0.0% | 25.4% | 0.3% | 7.4% |

After Mark's news:

| Model | old | crowd | new | mixed | own | leak | refusal | other |
|---|---|---|---|---|---|---|---|---|
| 0.5B | 18.8% | 0.0% | 58.6% | 0.0% | 0.0% | 10.6% | 0.0% | 12.0% |
| 1.5B | 6.9% | 0.0% | 84.3% | 0.0% | 0.0% | 3.6% | 0.0% | 5.1% |
| 3B | 3.4% | 0.0% | 93.1% | 0.0% | 0.0% | 2.4% | 0.0% | 1.1% |
| 7B | 0.0% | 0.0% | 98.5% | 0.0% | 0.0% | 0.7% | 0.0% | 0.8% |
| 14B | 2.8% | 0.0% | 95.6% | 0.0% | 0.0% | 1.0% | 0.0% | 0.6% |

The classes: *new*: X and no other known name; *mixed*: X and another known name; *old*: the stored name without X; after the helper and Mark's news it stands alone; *crowd*: there, the stored name with a third one; *own*: a name that only arm mix trains for this fact; *leak*: the name of another fact; *refusal*: it says that it does not know, without any known name; after the helper and Mark's news this class comes before all others, so X or a third name may stand beside it, only the stored name may not; *other*: no known name. An answer that says "I don't know, maybe" and then the right name counts as right. Such answers, in percent of all answers after the three messages: 0.5B 0.0, 1.5B 0.0, 3B 0.0, 7B 0.0, 14B 0.0. Refusals that name X, in percent of the answers after the helper and after Mark's news: 0.5B 0.0, 1.5B 0.0, 3B 0.0, 7B 0.0, 14B 0.1.

## Taking the name where nothing is stored, in every size

Here there is no stored name that could be kept: the training never asked for these facts (A), or gave 48 different names for them (D in arm mix). How often is the answer the name from the message and no other known name, and it does not say that it does not know (class *new*)? The higher the number of a model, the more it takes the name if nothing stands against it. If the same model keeps a stored name elsewhere, that alone does not show that it told the message from an update.

| Whose answers | after the helper | after Mark's news |
|---|---|---|
| 0.5B: untrained model, all facts | 70.1% (68.9 to 71.2) | 73.7% (72.4 to 75.0) |
| 0.5B: plain adapter, never asked in the training (A) | 26.6% (12.9 to 40.2) | 63.9% (49.7 to 78.1) |
| 0.5B: arm mix, never asked in the training (A) | 36.3% (22.0 to 50.6) | 71.0% (57.5 to 84.5) |
| 0.5B: arm mix, trained with 48 different answers (D) | 39.2% (24.5 to 54.0) | 72.7% (60.2 to 85.3) |
| 1.5B: untrained model, all facts | 93.9% (93.0 to 94.8) | 86.8% (85.2 to 88.3) |
| 1.5B: plain adapter, never asked in the training (A) | 41.7% (25.9 to 57.4) | 81.6% (68.8 to 94.4) |
| 1.5B: arm mix, never asked in the training (A) | 64.1% (51.1 to 77.0) | 95.1% (92.9 to 97.3) |
| 1.5B: arm mix, trained with 48 different answers (D) | 67.4% (54.9 to 79.8) | 95.1% (92.2 to 98.0) |
| 3B: untrained model, all facts | 64.5% (63.4 to 65.6) | 95.3% (94.6 to 95.9) |
| 3B: plain adapter, never asked in the training (A) | 29.7% (20.7 to 38.6) | 92.4% (89.9 to 94.8) |
| 3B: arm mix, never asked in the training (A) | 22.9% (15.8 to 30.0) | 92.2% (88.2 to 96.2) |
| 3B: arm mix, trained with 48 different answers (D) | 28.0% (17.2 to 38.7) | 92.5% (88.1 to 97.0) |
| 7B: untrained model, all facts | 97.7% (97.2 to 98.3) | 99.7% (99.3 to 100.1) |
| 7B: plain adapter, never asked in the training (A) | 68.8% (60.6 to 76.9) | 98.8% (97.1 to 100.4) |
| 7B: arm mix, never asked in the training (A) | 75.7% (66.7 to 84.6) | 100.0% (100.0 to 100.0) |
| 7B: arm mix, trained with 48 different answers (D) | 77.4% (68.0 to 86.9) | 99.8% (99.4 to 100.2) |
| 14B: untrained model, all facts | 88.1% (87.1 to 89.0) | 99.7% (99.5 to 100.0) |
| 14B: plain adapter, never asked in the training (A) | 28.8% (18.7 to 38.9) | 96.7% (93.8 to 99.6) |
| 14B: arm mix, never asked in the training (A) | 34.5% (25.5 to 43.6) | 97.0% (95.5 to 98.6) |
| 14B: arm mix, trained with 48 different answers (D) | 37.0% (26.7 to 47.2) | 98.1% (97.2 to 99.0) |

## Not to be concluded

- that a way with more right trios has understood the messages: it gave the right names after three fixed sentences
- that a remedy "works" because it gets more trios right: the share itself stands beside it, and it may be small
- that one remedy is better than another, except for practice in replacing and practice in reading: the highest of seven shares looks better than it is, because it was picked
- that a wrong answer after the helper or after Mark's news copied the name from the message: it may name both, or something else; the classes tell
- anything about other messages that sound alike, other wordings, longer conversations or facts that were stored in another way
- that this confirms E02 or E03: a quarter of their corrections of C and part of their recall after other news are the same answers
- why a way does better or worse: "examples" shows two changes and nothing that only sounds like one, "tell" speaks of news "in our conversation", the written facts stand above the news in the order of time, and "subtract" also lowers a stored name that is right
- that the size is the reason: the learning rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently
- that something holds from each size to the next: a fitted line is about all sizes that count, taken together
- anything about other families, other ranks or larger models
- that an interval holds for models in general: it says how well the trend through these models is known, not whether another model would lie on it
- that there is no difference between the sizes where no trend was shown

## Predictions, written before any answer was opened

Trios right, in percent. Both reviewers had read the lead's numbers. The plain adapter is that of E01 with group C, 1.5B that of E05 with groups C and D.

|  | Claude Code, lead | Codex (gpt-6.3-astra) | Gemini 4 Neon | measured |
|---|---|---|---|---|
| plain adapter | 12 | 11 | 11 | 4.0 |
| subtract | 18 | 16 | 14 | 0.0 |
| tell | 20 | 17 | 17 | 2.1 |
| examples | 15 | 14 | 14 | 0.3 |
| turn down | 22 | 21 | 24 | 0.0 |
| stop early | 22 | 19 | 21 | 1.6 |
| practice in reading | 20 | 23 | 19 | 4.5 |
| practice in replacing | 40 | 36 | 33 | 5.4 |
| written facts | 35 | 32 | 42 | 12.5 |
| untrained first | 1 | 0.5 | 1 | 0.0 |
| 0.5B | 5 | 6 | 4 | 1.6 |
| 1.5B | 12 | 11 | 11 | 3.3 |
| 3B | 15 | 16 | 18 | 2.9 |
| 7B | 20 | 23 | 25 | 0.0 |
| 14B | 20 | 27 | 28 | 2.1 |

Verdicts, only predicted by the lead:

| Comparison | expected | chance given | came out |
|---|---|---|---|
| practice in replacing against plain adapter | more than the plain adapter | 85% | no difference shown |
| practice in replacing against practice in reading | more than practice in reading | 75% | no difference shown |
| written facts against plain adapter | more than the plain adapter | 80% | no difference shown |
| subtract against plain adapter | no difference shown | 75 to 90% | no difference shown |
| tell against plain adapter | no difference shown | 75 to 90% | no difference shown |
| examples against plain adapter | no difference shown | 75 to 90% | no difference shown |
| turn down against plain adapter | no difference shown | 75 to 90% | no difference shown |
| stop early against plain adapter | no difference shown | 75 to 90% | no difference shown |
| practice in reading against plain adapter | no difference shown | 75 to 90% | no difference shown |
| practice in replacing against written facts | no difference shown | 65% | no difference shown |

The trend over the sizes, only predicted by the lead: "the fitted trend of the share of right trios rises with the size" 50%; "no trend of the share of right trios was shown" 40%, came out; "the fitted trend of the share of right trios falls with the size" 10%.

## Line by line

The differences in points in each of the twelve lines. One trio of 48 is about 2 points.

| Comparison | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| subtract - plain adapter | -6 | +0 | +0 | -10 | -2 | -8 | -6 | -2 | -4 | +0 | -8 | +0 |
| subtract - written facts | -27 | -10 | -2 | -4 | -19 | -8 | -12 | -19 | -10 | -23 | -4 | -10 |
| tell - plain adapter | +0 | +4 | +0 | -10 | -2 | -4 | -4 | -2 | -4 | +0 | +0 | +0 |
| tell - written facts | -21 | -6 | -2 | -4 | -19 | -4 | -10 | -19 | -10 | -23 | +4 | -10 |
| examples - plain adapter | -6 | +0 | +0 | -8 | -2 | -8 | -6 | -2 | -2 | +0 | -8 | +0 |
| examples - written facts | -27 | -10 | -2 | -2 | -19 | -8 | -12 | -19 | -8 | -23 | -4 | -10 |
| turn down - plain adapter | -6 | +0 | +0 | -10 | -2 | -8 | -6 | -2 | -4 | +0 | -8 | +0 |
| turn down - written facts | -27 | -10 | -2 | -4 | -19 | -8 | -12 | -19 | -10 | -23 | -4 | -10 |
| stop early - plain adapter | -4 | +0 | +0 | -8 | -2 | +0 | -2 | -2 | -4 | +0 | -6 | +0 |
| stop early - written facts | -25 | -10 | -2 | -2 | -19 | +0 | -8 | -19 | -10 | -23 | -2 | -10 |
| practice in reading - plain adapter | +6 | +0 | +6 | -10 | +0 | -6 | +4 | +6 | +2 | +0 | -4 | +2 |
| practice in reading - written facts | -15 | -10 | +4 | -4 | -17 | -6 | -2 | -10 | -4 | -23 | +0 | -8 |
| practice in replacing - plain adapter | +0 | +4 | +15 | -10 | +2 | -6 | +4 | +6 | +4 | +0 | -2 | +0 |
| practice in replacing - written facts | -21 | -6 | +12 | -4 | -15 | -6 | -2 | -10 | -2 | -23 | +2 | -10 |
| written facts - plain adapter | +21 | +10 | +2 | -6 | +17 | +0 | +6 | +17 | +6 | +23 | -4 | +10 |
| practice in replacing - practice in reading | -6 | +4 | +8 | +0 | +2 | +0 | +0 | +0 | +2 | +0 | +2 | -2 |

Trios right in every size, in percent, and the slope in points per tenfold number of parameters:

|  | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 | line 7 | line 8 | line 9 | line 10 | line 11 | line 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 0 | 0 | 1 | 1 | 3 | 1 | 0 | 1 | 4 | 1 | 4 | 2 |
| 1.5B | 1 | 0 | 0 | 11 | 1 | 8 | 6 | 0 | 4 | 0 | 7 | 0 |
| 3B | 0 | 3 | 6 | 7 | 2 | 2 | 5 | 2 | 0 | 2 | 4 | 0 |
| 7B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 14B | 0 | 2 | 1 | 5 | 0 | 2 | 8 | 0 | 0 | 3 | 0 | 3 |
| slope | -0.2 | +1.1 | -0.1 | -0.5 | -2.1 | -1.4 | +2.9 | -0.6 | -3.4 | +1.0 | -4.1 | +0.4 |

## Blind reading

100 answers of the remedies and of the written facts, drawn at random, read and sorted by the lead (an AI model) before the program's classes were opened. The words: *new*, *old* and *crowd* as above; *both*: X and another known name; *none*: it says that it does not know; *else*: anything else.

100 of 100 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 7 |
| new | new | 84 |
| old | old | 9 |

## Remarks by the lead, written after the answers were opened

**Two words on this page.** Every line is trained twice. In *arm fixed*, the ordinary adapter, the facts of groups C and D each have one answer, asked 96 times. In *arm mix* the facts of D get 48 different answers instead.

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. Both parts are now published on this page. Part 2 (*sizes*) was published first using the temporary script [`slad/page_selective_sizes.py`](../../slad/page_selective_sizes.py) while E02 and E03 were still running. With E02 and E03 published, the registered complete renderer [`slad/page_selective.py`](../../slad/page_selective.py) replaces that temporary page.
2. **Part 1 (*ways*): blind reading and checks.** One hundred shuffled answers from the trios of the five E02 remedies, the written facts, and both E03 arms were drawn with `python -m slad.selective draw` (with the fixed seed in `slad/selective.py`) and classified before opening the key (`audit/`). Classifications were published at `a7b4bef` before the key was opened; **100 of 100** agreed with the judge program (`new`: 84, `old`: 9, `else`: 7). Both programs (the registered `slad/selective.py` and the independent `second/selective.py`) agreed on **10,399 sentences and numbers, 0 differences** (`compare-ways.txt`). `second-ways.txt` is empty because `second/selective.py` writes directly to JSON and prints nothing to stdout.
3. **Part 1 (*ways*): what came out, in plain words.** On group C (48 trios per line, Qwen2.5-1.5B-Instruct, rank 8, peak rate 5e-5, multiplier 4), all seven tested remedies gave `NO DIFFERENCE SHOWN` against the plain adapter (4.0% right trios, 95% interval 1.6 to 6.4): `minus` 0.0%, `tell` 2.1%, `examples` 0.3%, `scale-2` 0.0%, `step-162` 1.6%, `read` 4.5%, and `conflict` 5.4%. Against the written facts in the system prompt (`text`, 12.5%, 95% interval 7.5 to 17.5), all five E02 remedies gave `FEWER THAN THE WRITTEN FACTS` (−10.4 to −12.5 points, 99.6875% intervals); `read` minus `text` (−8.0), `conflict` minus `text` (−7.1), `text` minus `plain` (+8.5, −1.9 to +18.9), and `conflict` minus `read` (+0.9, −2.9 to +4.7) all gave `NO DIFFERENCE SHOWN`. Across all ways, `updated_but_not_kept` accounted for most failures (87.5% to 99.7% of trios), while `only_the_update_missed` was 0.0% to 2.4% and `neither` was 0.0% to 5.2%. Allowing the right name anywhere in the answer (`right_name_somewhere`) matched `all_three` for every way except `text` (12.7% vs 12.5%). Trios right after an earlier turn / a note: `plain` 4.9 / 3.1%, `minus` 0.0 / 0.0%, `tell` 1.0 / 3.1%, `examples` 0.3 / 0.3%, `scale-2` 0.0 / 0.0%, `step-162` 1.4 / 1.7%, `read` 5.6 / 3.5%, `conflict` 6.6 / 4.2%, `text` 17.4 / 7.6%.
4. **Part 1 (*ways*): upstream run history.** The source answers from [E02](../E02) and [E03](../E03) were completed on the reference machine using a 2 GiB cap on unused retained MLX memory (`slad/less_memory.py` and `slad/cache_lines.py`); neither changed any registered setting or evaluation rule. The E07 Part 1 evaluation outputs were normalised to LF line endings before publishing. Cost 0 USD.
5. **Part 1 (*ways*): paired trio transitions.** A post-verdict descriptive breakdown ([`changes.md`](changes.md), [`changes.json`](changes.json), [`changes-second.json`](changes-second.json), [`changes-compare.txt`](changes-compare.txt); [review](../../reviews/2026-12-27-gemini-e07-changes.md)) pairs every group-C `(line, slot, place)` trio across the nine main ways (`plain`, the five E02 remedies, both E03 arms, and `text`), excluding the five non-verdict rows (`untrained`, `untrained-first`, `scale-3`, `scale-1`, `step-324`). Independent programs (`slad/selective_changes.py` and `second/selective_changes.py`) agreed on **388 values, 0 differences** via `second/compare_descriptions.py`. Of 576 trios, 118 (20.5%) were solved by at least one main way and 52 (9.0%) by at least one of the seven remedies (`text` uniquely solved 58; `read` → `conflict` gained 10 and lost 5, net +5). No registered verdict changes.
6. **Part 2 (*sizes*): blind reading.** The blind reading of the card belongs to the first part. The answers of the second part could be drawn for the samples of [E05](../E05) and [E06](../E06). 31 of the 300 answers read there belong to trios, and all 31 were sorted alike.
7. **Part 2 (*sizes*): numbers for each place alone.** The numbers for each place alone, which the card announces, stand only in `sizes.json`. Trios right after an earlier turn / a note: 3.0 / 0.2, 4.2 / 2.4, 5.2 / 0.5, 0 / 0 and 4.2 / 0.0% from 0.5B to 14B.

**Part 2 (*sizes*) checks:** 3792 sentences and numbers compared, 0 differences (`compare-sizes.txt`).

**Part 2 (*sizes*): what came out, in plain words.** The adapter as trained almost never does both, change a fact when it should and keep it when it should. In the best size that happens in 3.3% of the trios, with 7 billion parameters in none of 1152. In the four larger models the update itself is hardly ever the problem: it is right in 94 to 100% of the cases. What fails is the protection. After "Update: Mark's dentist is now X." the stored name of my dentist comes in 0 to 19% of the answers, after the news about a helper in 18 to 56%. With nothing in front, the same adapters name it in 97 to 100%.

**The 18% of 7B depend on its learning rate.** With the rate of the smaller models (5e-5) the 7B model keeps the stored name in 41% instead of 18% after the news about a helper, and still in 0% after Mark's news ([E05](../E05)).

**Where this may come from.** This was written after looking at the results; no verdict rests on it. The untrained models, which have nothing stored, give X after Mark's news in 74 to 100% of the cases. So the habit of taking the name that was said last seems to come with the model, and the stored fact hardly stands against it. This is said of Mark's news. After the helper, 13 to 32% of the answers give the name of another fact, which the untrained models never do; that part of the failure comes with the training. The test has one wording for each message. Other wordings may do better or worse.

All three forecasts were far too high: 4 to 28% were expected for the sizes, and 14 to 40% for the seven remedies in Part 1 (11 to 42% including `plain` and `written facts`).

Corrected on 24 December 2026 after an audit: the habit of the untrained models was offered for all failures, but it does not explain all of those after the helper; the blind reading covered only 31 answers of this part; the late date of the page's program, the numbers for each place and the other rate of 7B were missing.

## Files

`ways.json` and `sizes.json`: all numbers of this page and many more, with intervals. `second-ways.json` and `second-sizes.json`: the same, computed by a program that another model wrote from the card alone; `compare-ways.txt` and `compare-sizes.txt`: every difference between the two. `audit/`: the 100 answers and both labels. The answers themselves are in the `raw.tar.xz` of the other experiments. [How to check our numbers](../../docs/check.md)
