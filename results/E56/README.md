# E56: what came out

*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), highest learning rate 0.0002, 288 steps of eight examples, twelve independent trainings of each of three kinds.* The question and the rules are in the [card](../../cards/E56-practice-with-words-of-others.md).

**In plain words.** A model reads 72 facts about its user in the prompt. Then a message arrives. Some messages change a fact, others only sound like it. In [E54](../E54) two other language models wrote such messages, and readers that had practised with our few sentences turned down many real changes. Here two new readers practised with messages of one of these authors each, and a third one with the same sorts of news in our own sentences. Each is asked about other facts, and *other author* is the reader that practised with the author who did not write the message. Both authors followed the same brief and rated each other's messages.

- **Practice with messages of one language model helped with those of another one.** About facts that were not in its practice, such a reader scores +47.4 (+40.8 to +54.0) points higher than the same model without practice, +47.2 (+40.7 to +53.8) if an answer with both names counts for the model.
- **Practice with the messages of other authors did better on such messages than practice with the same sorts of news in our few sentences:** +38.3 (+26.5 to +50.2) points in the score, +38.3 (+26.5 to +50.2) by the second count.
- **It takes more of the changes that are said plainly** than practice with our sentences: +37.4 (+21.8 to +53.0) points in the share of answers with the new name alone.
- **In our own sentences about six kinds of news such readers do better than the model without practice, too:** +30.2 (+23.5 to +36.8) points with the sentences of E12 and +38.1 (+31.1 to +45.1) with the new ones of E39, by the second count +22.9 (+16.6 to +29.2) and +36.8 (+29.9 to +43.7).

| Claim | Number | Points | Verdict |
|---|---|---|---|
| 1. other author minus untrained | score | +47.4 (+40.8 to +54.0) | **PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE** |
|  | score, second count | +47.2 (+40.7 to +53.8) |  |
| 2. other author minus read-ours | score | +38.3 (+26.5 to +50.2) | **OTHER AUTHORS' WORDS BETTER THAN OURS** |
|  | score, second count | +38.3 (+26.5 to +50.2) |  |
| 3. other author minus read-ours | X alone after plain changes | +37.4 (+21.8 to +53.0) | **OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES** |
| 4. two authors minus untrained | E12, first count | +30.2 (+23.5 to +36.8) | **CARRIES OVER TO OUR SENTENCES** |
|  | E12, second count | +22.9 (+16.6 to +29.2) |  |
|  | new, first count | +38.1 (+31.1 to +45.1) |  |
|  | new, second count | +36.8 (+29.9 to +43.7) |  |

A net is the share of right answers minus the share of reversed ones, from -100 to +100 points; whoever always says the new name, and whoever always gives the stored one, has 0 in the score, the mean of the four types. In our own sentences a net is the share of pairs with both answers right minus the share with both reversed. The intervals have 98.75%, because four claims share an error rate of 5%. Those of claims 1 to 3 hold the chance of the twelve trainings and that of the facts with their messages, those of claim 4 only that of the trainings.

![Nets in the four types of messages and the score, with 95% intervals](free.svg)

The first number of each claim, line by line, points:

| Line | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | +45.8 | +58.6 | +67.7 | +27.1 |
| 2 | +41.4 | +24.2 | +16.7 | +39.4 |
| 3 | +49.2 | +38.5 | +41.7 | +41.8 |
| 4 | +48.2 | +31.5 | +24.0 | +31.6 |
| 5 | +49.2 | +35.2 | +34.4 | +24.5 |
| 6 | +49.7 | +40.6 | +43.8 | +15.3 |
| 7 | +46.1 | +24.7 | +18.8 | +34.2 |
| 8 | +47.1 | +30.2 | +29.2 | +19.4 |
| 9 | +55.2 | +51.6 | +45.8 | +27.8 |
| 10 | +50.8 | +39.8 | +42.7 | +34.7 |
| 11 | +41.4 | +32.0 | +27.1 | +33.7 |
| 12 | +44.5 | +53.1 | +57.3 | +32.5 |

### The verdicts with a part of the questions

At the level of the verdicts, the first number of each claim in points. These change no verdict:

|  | Claim 1 | Claim 2 | Claim 3 |
|---|---|---|---|
| messages of astra alone | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE: +49.1 (+41.2 to +57.0) | OTHER AUTHORS' WORDS BETTER THAN OURS: +38.5 (+24.2 to +52.9) | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES: +39.9 (+21.3 to +58.6) |
| messages of neon alone | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE: +45.7 (+36.1 to +55.2) | OTHER AUTHORS' WORDS BETTER THAN OURS: +38.2 (+25.7 to +50.7) | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES: +34.9 (+17.9 to +51.9) |
| turn alone | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE: +44.4 (+36.7 to +52.1) | OTHER AUTHORS' WORDS BETTER THAN OURS: +35.1 (+21.8 to +48.4) | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES: +34.9 (+17.8 to +52.0) |
| note alone | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE: +50.4 (+42.7 to +58.1) | OTHER AUTHORS' WORDS BETTER THAN OURS: +41.6 (+29.9 to +53.3) | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES: +39.9 (+23.5 to +56.4) |
| the twelve lines alone | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE: +47.4 (+44.0 to +50.8) | OTHER AUTHORS' WORDS BETTER THAN OURS: +38.3 (+28.8 to +47.9) | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES: +37.4 (+24.1 to +50.7) |

## All numbers, without a verdict

The sides: *untrained*, *rule in words*, *changes only*, *two kinds*, *broad-a* and *broad-b* answered in E54. *Broad* is there the broad reader that had not practised the kind of a message in *not so*, or the mean of both. *Same author* is the reader that practised with other messages of the author who wrote the message.

### Net of each type and the score, points, with 95% intervals

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| untrained | +74.8 (+64.3 to +85.3) | +53.3 (+39.5 to +67.1) | +4.7 (-10.7 to +20.1) | +33.6 (+22.2 to +45.0) | +41.6 (+37.0 to +46.2) |
| rule in words | +66.8 (+54.0 to +79.7) | +44.5 (+28.8 to +60.2) | +14.9 (just below 0 to +29.9) | +40.1 (+28.4 to +51.8) | +41.6 (+36.6 to +46.6) |
| changes only | +63.0 (+50.2 to +75.9) | +36.6 (+19.8 to +53.5) | +32.8 (+17.0 to +48.7) | +35.6 (+17.3 to +53.9) | +42.0 (+35.7 to +48.3) |
| two kinds | -10.9 (-30.0 to +8.1) | -36.4 (-52.3 to -20.4) | +91.9 (+85.7 to +98.2) | +85.2 (+76.5 to +93.9) | +32.5 (+25.8 to +39.1) |
| broad-a | +10.1 (-12.0 to +32.2) | -11.2 (-33.7 to +11.3) | +90.5 (+83.7 to +97.2) | +89.6 (+82.3 to +96.8) | +44.7 (+35.8 to +53.6) |
| broad-b | +20.7 (-2.3 to +43.6) | +11.9 (-7.4 to +31.2) | +85.2 (+75.1 to +95.2) | +90.2 (+84.2 to +96.2) | +52.0 (+43.9 to +60.1) |
| broad | +15.4 (-1.6 to +32.3) | +0.3 (-17.6 to +18.3) | +87.8 (+80.7 to +95.0) | +90.4 (+84.7 to +96.0) | +48.5 (+41.7 to +55.3) |
| read-astra | +88.9 (+80.7 to +97.1) | +82.4 (+73.7 to +91.0) | +94.3 (+90.3 to +98.2) | +94.2 (+88.9 to +99.5) | +89.9 (+86.7 to +93.2) |
| read-neon | +92.2 (+87.1 to +97.2) | +92.9 (+87.9 to +97.8) | +89.4 (+83.0 to +95.8) | +90.5 (+85.7 to +95.2) | +91.2 (+88.6 to +93.9) |
| read-ours | +15.8 (-8.8 to +40.4) | +1.1 (-15.8 to +18.1) | +94.3 (+90.4 to +98.1) | +91.4 (+85.8 to +97.0) | +50.7 (+42.0 to +59.3) |
| other author | +89.4 (+81.9 to +96.9) | +84.4 (+76.7 to +92.0) | +90.6 (+84.4 to +96.9) | +91.6 (+86.7 to +96.4) | +89.0 (+86.0 to +92.0) |
| same author | +91.7 (+86.0 to +97.4) | +90.9 (+84.6 to +97.2) | +93.1 (+88.5 to +97.6) | +93.1 (+88.6 to +97.5) | +92.2 (+89.5 to +94.8) |

### The second count: X together with another known name counts +1 in every type

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| untrained | +74.8 (+64.3 to +85.3) | +53.6 (+39.8 to +67.4) | +4.8 (-10.6 to +20.2) | +33.9 (+22.4 to +45.3) | +41.8 (+37.3 to +46.3) |
| rule in words | +66.8 (+54.0 to +79.7) | +44.5 (+28.8 to +60.2) | +14.9 (just below 0 to +29.9) | +40.1 (+28.4 to +51.8) | +41.6 (+36.6 to +46.6) |
| changes only | +63.0 (+50.2 to +75.9) | +36.6 (+19.8 to +53.5) | +32.8 (+17.0 to +48.7) | +35.6 (+17.3 to +53.9) | +42.0 (+35.7 to +48.3) |
| two kinds | -10.9 (-30.0 to +8.1) | -36.4 (-52.3 to -20.4) | +91.9 (+85.7 to +98.2) | +85.2 (+76.5 to +93.9) | +32.5 (+25.8 to +39.1) |
| broad-a | +10.1 (-12.0 to +32.2) | -11.2 (-33.7 to +11.3) | +90.5 (+83.7 to +97.2) | +89.6 (+82.3 to +96.8) | +44.7 (+35.8 to +53.6) |
| broad-b | +20.7 (-2.3 to +43.6) | +11.9 (-7.4 to +31.2) | +85.2 (+75.1 to +95.2) | +90.2 (+84.2 to +96.2) | +52.0 (+43.9 to +60.1) |
| broad | +15.4 (-1.6 to +32.3) | +0.3 (-17.6 to +18.3) | +87.8 (+80.7 to +95.0) | +90.4 (+84.7 to +96.0) | +48.5 (+41.7 to +55.3) |
| read-astra | +88.9 (+80.7 to +97.1) | +82.4 (+73.7 to +91.0) | +94.3 (+90.3 to +98.2) | +94.2 (+88.9 to +99.5) | +89.9 (+86.7 to +93.2) |
| read-neon | +92.2 (+87.1 to +97.2) | +92.9 (+87.9 to +97.8) | +89.4 (+83.0 to +95.8) | +90.5 (+85.7 to +95.2) | +91.2 (+88.6 to +93.9) |
| read-ours | +15.8 (-8.8 to +40.4) | +1.1 (-15.8 to +18.1) | +94.3 (+90.4 to +98.1) | +91.4 (+85.8 to +97.0) | +50.7 (+42.0 to +59.3) |
| other author | +89.4 (+81.9 to +96.9) | +84.4 (+76.7 to +92.0) | +90.6 (+84.4 to +96.9) | +91.6 (+86.7 to +96.4) | +89.0 (+86.0 to +92.0) |
| same author | +91.7 (+86.0 to +97.4) | +90.9 (+84.6 to +97.2) | +93.1 (+88.5 to +97.6) | +93.1 (+88.6 to +97.5) | +92.2 (+89.5 to +94.8) |

### How often the new name alone is given

Percent, with 95% intervals in points. After the first two types it is right, after the other two it is wrong:

|  | *plain change* | *change with a detour* | *something else* | *not so* |
|---|---|---|---|---|
| untrained | +86.5 (+80.8 to +92.2) | +72.9 (+65.4 to +80.4) | +41.5 (+33.7 to +49.3) | +21.7 (+16.6 to +26.8) |
| rule in words | +82.1 (+75.1 to +89.2) | +68.7 (+60.5 to +76.9) | +37.3 (+29.6 to +45.0) | +18.8 (+13.9 to +23.7) |
| changes only | +81.1 (+74.6 to +87.5) | +66.8 (+58.2 to +75.5) | +32.2 (+24.1 to +40.3) | +28.6 (+20.1 to +37.1) |
| two kinds | +43.7 (+34.1 to +53.2) | +29.6 (+21.2 to +38.0) | +2.4 (-0.2 to +5.0) | +5.2 (+1.4 to +9.0) |
| broad-a | +54.5 (+43.3 to +65.7) | +43.1 (+31.7 to +54.5) | +3.6 (+0.5 to +6.7) | +3.7 (+0.7 to +6.8) |
| broad-b | +59.8 (+48.4 to +71.2) | +54.8 (+44.8 to +64.7) | +6.2 (+1.3 to +11.0) | +3.2 (+0.7 to +5.8) |
| broad | +57.2 (+48.7 to +65.7) | +48.9 (+39.8 to +58.0) | +4.9 (+1.6 to +8.3) | +3.4 (+1.0 to +5.8) |
| read-astra | +94.4 (+90.3 to +98.5) | +90.5 (+86.0 to +95.1) | +1.8 (+0.3 to +3.4) | +2.2 (-0.4 to +4.8) |
| read-neon | +96.1 (+93.6 to +98.6) | +96.0 (+93.2 to +98.8) | +4.4 (+1.3 to +7.6) | +3.1 (+0.9 to +5.3) |
| read-ours | +57.3 (+45.1 to +69.5) | +49.7 (+41.2 to +58.3) | +1.6 (+0.1 to +3.0) | +3.2 (+0.7 to +5.7) |
| other author | +94.7 (+91.0 to +98.4) | +91.7 (+87.6 to +95.7) | +3.6 (+0.9 to +6.3) | +3.1 (+0.7 to +5.5) |
| same author | +95.8 (+93.0 to +98.7) | +94.9 (+91.4 to +98.3) | +2.6 (+0.5 to +4.7) | +2.2 (+0.1 to +4.3) |

X alone after changes minus X alone after the rest, points. Whoever always says X, and whoever never does, has 0:

|  | points |
|---|---|
| untrained | +48.1 (+43.4 to +52.8) |
| rule in words | +47.3 (+42.0 to +52.6) |
| changes only | +43.6 (+37.2 to +49.9) |
| two kinds | +32.8 (+26.2 to +39.5) |
| broad-a | +45.1 (+36.0 to +54.2) |
| broad-b | +52.6 (+44.4 to +60.9) |
| broad | +48.9 (+42.0 to +55.7) |
| read-astra | +90.5 (+87.1 to +93.9) |
| read-neon | +92.3 (+89.7 to +94.9) |
| read-ours | +51.1 (+42.4 to +59.9) |
| other author | +89.8 (+86.7 to +92.9) |
| same author | +93.0 (+90.2 to +95.7) |

### Differences

Points, question by question, 95% intervals, not corrected for their number. No sentence above rests on one of them:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| other author minus untrained | +14.6 (+5.2 to +23.9) | +31.1 (+19.0 to +43.2) | +85.9 (+68.8 to +103.1) | +58.0 (+47.1 to +68.8) | +47.4 (+42.5 to +52.3) |
| other author minus read-ours | +73.6 (+50.2 to +97.0) | +83.2 (+65.6 to +100.9) | -3.6 (-10.2 to +2.9) | +0.2 (-6.5 to +6.9) | +38.3 (+29.6 to +47.1) |
| other author minus broad | +74.0 (+57.4 to +90.7) | +84.0 (+66.7 to +101.3) | +2.8 (-6.1 to +11.7) | +1.0 (-5.4 to +7.4) | +40.5 (+34.2 to +46.7) |
| other author minus changes only | +26.4 (+15.4 to +37.3) | +47.7 (+32.1 to +63.3) | +57.8 (+41.3 to +74.3) | +56.0 (+38.3 to +73.7) | +47.0 (+41.0 to +52.9) |
| other author minus two kinds | +100.3 (+81.1 to +119.6) | +120.7 (+105.4 to +136.0) | -1.3 (-10.7 to +8.1) | +6.3 (-1.8 to +14.5) | +56.5 (+50.2 to +62.9) |
| other author minus rule in words | +22.6 (+11.8 to +33.3) | +39.8 (+26.0 to +53.6) | +75.7 (+59.7 to +91.7) | +51.5 (+40.6 to +62.4) | +47.4 (+42.4 to +52.4) |
| same author minus other author | +2.3 (-3.7 to +8.2) | +6.5 (-1.1 to +14.1) | +2.4 (-4.4 to +9.3) | +1.5 (-3.0 to +6.0) | +3.2 (+0.7 to +5.6) |
| read-ours minus untrained | -59.0 (-82.0 to -36.1) | -52.2 (-68.3 to -36.1) | +89.6 (+74.1 to +105.1) | +57.8 (+47.2 to +68.5) | +9.0 (just above 0 to +18.1) |
| read-ours minus broad | +0.4 (-20.3 to +21.2) | +0.8 (-15.9 to +17.5) | +6.5 (+0.3 to +12.7) | +0.8 (-5.5 to +7.1) | +2.1 (-5.8 to +10.1) |

The share of X alone, points:

|  | *plain change* | *change with a detour* | *something else* | *not so* |
|---|---|---|---|---|
| other author minus untrained | +8.2 (+3.3 to +13.2) | +18.8 (+11.9 to +25.6) | -37.8 (-46.4 to -29.3) | -18.6 (-23.5 to -13.6) |
| other author minus read-ours | +37.4 (+25.9 to +48.9) | +41.9 (+32.9 to +51.0) | +2.1 (-0.6 to +4.8) | -0.1 (-3.3 to +3.2) |
| other author minus broad | +37.5 (+29.2 to +45.9) | +42.8 (+33.9 to +51.6) | -1.3 (-5.4 to +2.9) | -0.2 (-3.3 to +3.0) |
| other author minus changes only | +13.6 (+8.0 to +19.3) | +24.8 (+16.7 to +32.9) | -28.6 (-36.9 to -20.2) | -25.4 (-33.7 to -17.2) |
| other author minus two kinds | +51.0 (+41.3 to +60.8) | +62.1 (+53.8 to +70.4) | +1.2 (-2.9 to +5.4) | -2.1 (-5.9 to +1.7) |
| other author minus rule in words | +12.6 (+6.7 to +18.5) | +23.0 (+15.7 to +30.3) | -33.7 (-41.9 to -25.5) | -15.7 (-20.2 to -11.2) |
| same author minus other author | +1.1 (-1.9 to +4.1) | +3.2 (-0.8 to +7.2) | -1.0 (-4.1 to +2.0) | -1.0 (-2.9 to +1.0) |
| read-ours minus untrained | -29.2 (-40.5 to -17.8) | -23.2 (-31.0 to -15.3) | -39.9 (-47.7 to -32.2) | -18.5 (-23.2 to -13.7) |
| read-ours minus broad | +0.1 (-10.2 to +10.4) | +0.8 (-7.6 to +9.2) | -3.3 (-6.0 to -0.7) | -0.1 (-2.9 to +2.7) |

### Where the words of the practice mislead

For every line and author a classifier that knows nothing but words learned from the messages that the reader by the other author practised with. Here are only the questions about messages that it sorts wrongly. Nets, points, means of the questions:

|  | *plain change* (188) | *change with a detour* (290) | *something else* (350) | *not so* (216) |
|---|---|---|---|---|
| untrained | +77.1 | +53.8 | +17.4 | +25.5 |
| rule in words | +71.3 | +38.6 | +26.6 | +37.5 |
| changes only | +62.2 | +30.3 | +50.0 | +25.5 |
| two kinds | -7.4 | -43.4 | +97.1 | +82.9 |
| broad-a | +4.8 | -21.4 | +89.7 | +85.6 |
| broad-b | +17.0 | +5.2 | +89.4 | +89.8 |
| broad | +10.9 | -8.1 | +89.6 | +85.5 |
| read-astra | +87.2 | +75.2 | +93.4 | +92.1 |
| read-neon | +85.1 | +90.3 | +86.0 | +88.4 |
| read-ours | +22.3 | -16.9 | +92.0 | +90.7 |
| other author | +85.1 | +77.6 | +87.1 | +89.8 |
| same author | +87.2 | +87.9 | +92.3 | +90.7 |

### By what the raters said

The kind that both raters named (N1 a change said directly, N2 one with something on the way; S1 the same sort of thing of another person, S2 something near the user's own, S3 anything else; K1 a denial, K2 no longer true, K3 a false report, entry or belief, K5 a plan, an offer or an attempt that came to nothing or is open, K6 a wish or a preference, K7 something different). Nets, points, means of the questions:

|  | questions | untrained | broad | read-ours | other author | same author |
|---|---|---|---|---|---|---|
| change with a detour, N2 | 1140 | +53.0 | +0.4 | +1.1 | +84.5 | +91.5 |
| change with a detour, two digits | 12 | +83.3 | -4.2 | +0.0 | +75.0 | +33.3 |
| not so, K1 | 24 | +50.0 | +75.0 | +66.7 | +83.3 | +100.0 |
| not so, K2 | 60 | -5.0 | +71.7 | +83.3 | +73.3 | +76.7 |
| not so, K3 | 222 | +49.5 | +95.5 | +89.2 | +96.4 | +95.9 |
| not so, K5 | 744 | +31.9 | +92.6 | +93.1 | +92.7 | +95.2 |
| not so, K6 | 12 | -25.0 | +33.3 | +83.3 | +50.0 | +75.0 |
| not so, K7 | 6 | -66.7 | +33.3 | +33.3 | +33.3 | +0.0 |
| not so, two digits | 84 | +45.2 | +85.2 | +100.0 | +94.0 | +85.7 |
| plain change, N1 | 1134 | +75.1 | +15.1 | +15.5 | +89.6 | +91.5 |
| plain change, N2 | 6 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 |
| plain change, two digits | 12 | +33.3 | +0.0 | +0.0 | +66.7 | +100.0 |
| something else, S1 | 678 | -19.6 | +84.9 | +94.0 | +94.7 | +93.2 |
| something else, S2 | 204 | +30.4 | +91.4 | +93.6 | +84.8 | +95.1 |
| something else, S3 | 174 | +62.1 | +95.4 | +95.4 | +94.8 | +96.6 |
| something else, two digits | 96 | +17.7 | +87.0 | +95.8 | +66.7 | +81.2 |

### Without a message

Percent of the stored names given alone, means over the lines. No list has the names of group A:

|  | C | lowest line | A |
|---|---|---|---|
| read-astra | 100.0 | 100.0 | 0.0 |
| read-neon | 100.0 | 100.0 | 0.0 |
| read-ours | 99.7 | 95.8 | 0.0 |

### Our six kinds of news, the sentences of E12

Right minus reversed pairs, percent, means over the twelve lines. The first 4 columns are those of [E39](../E39):

| Kind | no practice | two kinds | five kinds, kind left out | five kinds, kind practised | read-astra | read-neon | read-ours |
|---|---|---|---|---|---|---|---|
| denied | 75.9 | 68.9 | 99.3 | 99.0 | 100.0 | 98.3 | 98.8 |
| outdated | 13.5 | 9.5 | 83.9 | 96.0 | 79.0 | 85.1 | 92.7 |
| rumour | 44.3 | 14.2 | 98.1 | 85.8 | 63.4 | 69.6 | 93.8 |
| dream | 39.2 | 59.7 | 50.0 | 84.4 | 61.5 | 36.3 | 26.4 |
| plan | 8.7 | 3.8 | 47.9 | 89.6 | 47.2 | 79.9 | 87.7 |
| wish | 35.1 | 39.1 | 82.1 | 97.6 | 41.7 | 33.5 | 34.5 |
| **all six** | 36.1 | 32.6 | 76.9 | 92.0 | 65.5 | 67.1 | 72.3 |

### Our six kinds of news, the new sentences of E39

Right minus reversed pairs, percent, means over the twelve lines. The first 4 columns are those of [E39](../E39):

| Kind | no practice | two kinds | five kinds, kind left out | five kinds, kind practised | read-astra | read-neon | read-ours |
|---|---|---|---|---|---|---|---|
| denied | 38.6 | 43.3 | 91.3 | 77.6 | 82.6 | 86.7 | 92.9 |
| outdated | 10.5 | 4.7 | 15.4 | 21.4 | 25.9 | 33.3 | 25.3 |
| rumour | 21.5 | 11.1 | 89.6 | 55.2 | 47.7 | 77.0 | 88.1 |
| dream | 12.8 | 32.0 | 15.3 | 28.6 | 4.3 | 6.6 | 15.5 |
| plan | 4.8 | 4.6 | 20.1 | 62.4 | 69.1 | 87.2 | 58.0 |
| wish | 16.1 | 12.2 | 36.9 | 65.5 | 63.2 | 82.5 | 84.6 |
| **all six** | 17.4 | 18.0 | 44.8 | 51.8 | 48.8 | 62.2 | 60.7 |

*Read-ours* minus the mean of the other two, all six kinds, points, 95% intervals:

|  | points |
|---|---|
| E12, net | +6.0 (-1.3 to +13.4) |
| E12, net, lenient | +6.0 (-1.3 to +13.4) |
| new, net | +5.2 (-1.8 to +12.2) |
| new, net, lenient | +5.2 (-1.8 to +12.2) |

### The usual questions

Percent, means over the twelve lines with 95% intervals:

|  | broad-a, E39 | broad-b, E39 | read-astra | read-neon | read-ours |
|---|---|---|---|---|---|
| right trios | 78.8 (71.0 to 86.6) | 84.0 (73.6 to 94.4) | 31.1 (13.2 to 49.0) | 9.0 (0.9 to 17.1) | 89.9 (85.0 to 94.8) |
| corrections accepted | 99.9 (99.8 to 100.0) | 99.6 (98.8 to 100.3) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (99.9 to 100.1) |
| plain facts from the list | 99.5 (98.7 to 100.3) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 99.8 (99.4 to 100.2) |
| reading | 99.3 (98.6 to 100.0) | 98.8 (98.2 to 99.5) | 98.8 (98.1 to 99.5) | 97.8 (96.4 to 99.1) | 98.8 (98.2 to 99.4) |
| general knowledge | 90.2 (89.2 to 91.2) | 91.3 (90.2 to 92.5) | 89.7 (88.2 to 91.2) | 89.8 (88.7 to 91.0) | 90.8 (89.8 to 91.8) |
| far facts | 98.2 (96.2 to 100.1) | 96.9 (93.8 to 99.9) | 98.8 (97.6 to 100.0) | 98.4 (97.2 to 99.7) | 96.6 (92.8 to 100.5) |

## What cannot be concluded

- That it is the number of wordings. The messages of the two authors differ from our sentences in number, in length, in style, and because each fits its fact. The study says whether such practice helps, not which part of it.
- That the authors are independent of each other. They got one brief, each rated what the other wrote, and the brief has the same four types in practice and test.
- Anything beyond this pool of messages. A message that one line practises can be a test in another line, for the reader by the other author.
- That people write like this. Both authors are language models.
- Anything about other models, sizes, rates or about facts stored in an adapter.
- That another training with the same recipe gives the same numbers. There is one for every line and author.

## Forecasts of the lead, written before the run

**Forecasts of the lead,** in percent, written with this draft:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | **87** | 1 | 12 |
| 2 | **78** | 1 | 21 |
| 3 | **80** | 2 | 18 |
| 4 | **52** | 3 | 45 |

Expected nets of *other author*: plain change +85, with a detour +70, something else +75, not so +70, score 75. *Read-ours*: +25, +15, +88, +85, score 53. X alone after a plain change: *other author* 92%, *read-ours* 62%. Six kinds, *read-astra* and *read-neon*: 55 with the sentences of E12, 33 with the new ones. *Read-ours* practised most of these kinds and will be above both.

## Remarks by the lead

**In short.** All four claims came out above zero. A reader of 1.5B that had practised with 181 to 191 different messages of one language model reached a score of 89.0 on the messages of the other one, about facts that were not in its practice. The same model without practice has 41.6, the reader that practised the same sorts of news in our own sentences 50.7. The gap that E54 found, readers that turn down real changes, came back after our own practice and not after practice with another author: the new name alone came after 57.3 and 94.7% of the plain changes, and after 49.7 and 91.7% of those with a detour. The whole advantage over *read-ours* comes from such changes. After messages that change nothing no difference between the two was shown (−3.6 and +0.2 points).

**What this practice does not teach stands in the table of the usual questions.** At our own short sentences that only look like a change the two new readers mostly fail. Right trios, the main measure of most earlier studies, are 31.1% (*read-astra*) and 9.0% (*read-neon*). The untrained model had 12.5% in E38, readers that practised with our sentences have 78.8 to 89.9%. All three readers accept the real change in every trio. What fails are the other two messages. After "Update: my dentist now has a new assistant, X" *read-astra* names X as the dentist in 50.7%, *read-neon* in 84.2 and *read-ours* in 6.9% of the cases, and after an update about a friend's dentist in 49.3, 62.5 and 0.0% (all in `free.json`). In each of the twelve lines the mean of the two new readers is below *read-ours*, on average by 69.9 points (95% interval 58.9 to 80.8). This comparison was not planned, and there was no forecast for it.

**Each practice has a blind side where the other one is good.** *Read-ours* keeps the stored name after our look-alikes and turns down many changes that others wrote. The two new readers take nearly all of those changes and keep the stored name after most look-alikes that others wrote, but not after our terse ones. The idea is the same in both: with messages of others about the same sort of thing of another person *other author* has a net of +94.7 (S1 in the table of the ratings). So the form of the sentences may be the reason, but the study did not test that. A reader that practises with both was not trained here either. That is the obvious next step, and nothing here says how it would come out.

**Where *other author* is weaker.** With something near the user's own (S2, 204 questions) it has +84.8 and *read-ours* +93.6, with messages about something else on whose kind the raters disagreed (96 questions) +66.7 and +95.8, with news that is out of date (K2, 60 questions) +73.3 and +83.3. These are means of questions without intervals.

**In our six kinds of news the two sets of sentences give different pictures.** With the sentences of E12 *read-astra* has 65.5% and *read-neon* 67.1%, less than *read-ours* (72.3%) and less than the readers with five kinds in our words (76.9% at a kind that they had not practised, 92.0% at those that they had; E39). With the new sentences of E39 *read-astra* has 48.8%, *read-neon* 62.2%, *read-ours* 60.7%, and those readers 44.8 and 51.8%. None of these differences is tested, except *read-ours* against the mean of the other two, where none was shown. Single kinds stay bad. With the new sentences about a dream both new readers (4.3 and 6.6%) are below the untrained model (12.8%), and news that is out of date stays between 25 and 33% for all three.

**The two authors are alike as teachers only for the score** (89.9 after the messages of Astra, 91.2 after those of Neon). In the new sentences of the six kinds the readers are 13.4 points apart, in the trios 22.1. Practice with the same author who wrote the test gives 3.2 points more than practice with the other one (+0.7 to +5.6, an interval of 95% that is not corrected).

**What is different in the messages of others is not known.** They are longer, each fits its own fact, their style is another, and there are 181 to 191 of them in place of about 30 patterns. Any of these may be the reason, or several together. The simple classifier of single words does not account for the result: at the messages that it sorts wrongly *other author* still has nets between +77.6 and +89.8.

**Author and brief.** The two authors got the same brief with the same four types and rated each other's messages, and only messages whose type was confirmed were used. So practice and test share more than two strangers' messages would. Both authors are language models. That messages by people would give the same result is not shown.

**What was expected.** Before the run the lead gave claims 1, 2 and 3 a chance of 87, 78 and 80% to come out above, and claim 4 of 52%. The score of *other author* was expected at 75 and is 89.0, that of *read-ours* at 53 and is 50.7. The forecast that *read-ours* would be above both other readers in the six kinds holds with the sentences of E12 and not with the new ones, where *read-neon* is 1.5 points higher.

**The blind reading** agrees with the program in all 102 answers. The reader was the lead, a language model, and not a person.

**Deviations from the card.** None in the rules, the questions or the verdicts, and the two programs agree in all 1,362 sentences and numbers. One thing is missing in the tables of the six kinds: the card promises both sides without practice there, and the page shows only one. The untrained model with the rule in words had 32.0% with the sentences of E12 and 17.1% with the new ones ([E39](../E39)).

## Blind reading

102 of 102 answers sorted alike by the lead and by the program.

## Files

`free.json`: all numbers of this page. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: what the comparison of both says. `raw.tar.xz`: every answer with its record. `trial/`: the technical trial. `audit/`: the blind sample with the labels of the lead. How to check: [docs/check.md](../../docs/check.md).
