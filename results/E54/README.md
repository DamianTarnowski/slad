# E54: what came out

*Qwen2.5-1.5B-Instruct, twelve lines, finished adapters of [E10](../E10), [E11](../E11), [E15](../E15), [E38](../E38) and [E39](../E39), 768 messages that two language models wrote and two others rated ([how](messages)). Nothing was trained.* The question and the rules are in the [card](../../cards/E54-messages-by-others.md).

**In plain words.** A model has facts about its user, in its prompt or in an adapter, and then reads news. Some news changes a fact ("my dentist is Dr Smith now"), some is about something else ("my sister's dentist is Dr Smith"), and some is about the fact and changes nothing ("I nearly went to Dr Smith"). We had tested practice with such news only with sentences of our own. Here GPT-6.3 Astra and Gemini 4 Neon wrote the messages after a brief that does not name the kinds that we had practised.

- **Claim 1 (facts in the prompt) could not be measured:** prompt-two gives X alone after 43.7% of the plain changes.
- With these messages the gap was not shown, facts in the adapter. Practice with two kinds gave +83.8 (+61.9 to +105.6) points where the news is about something else and +53.9 (+20.0 to +87.8) where it is about the fact itself but not so; the difference is +29.9 (-4.9 to +64.6). This does not say that there is none. The verdict would be another one: messages of astra alone, without towns and the twelve lines alone.
- **Claim 3 (facts in the prompt) could not be measured:** prompt-two gives X alone after 43.7% of the plain changes.
- The gain from broader practice in kinds left out was not shown to carry over to these messages, facts in the adapter: +12.8 (-5.4 to +31.1) points in *not so*, and +11.4 (+2.3 to +20.6) with the changes counted in. This does not say that there is none.
- The trained reader was not shown to be better than the same model without practice: +6.9 (-3.4 to +17.1) points in the score, +6.7 (-3.6 to +16.9) if an answer with both names counts for the model. This stands beside every gain of the reader. The verdict would be another one: without brands and the twelve lines alone.

| Claim | Number | Points | Verdict |
|---|---|---|---|
| 1, prompt | difference of the gains | +9.5 (-15.0 to +34.0) | **NOT MEASURABLE** |
|  | gain in something else | +59.1 (+39.2 to +79.0) |  |
|  | gain in not so | +49.7 (+26.2 to +73.1) |  |
| 2, adapter | difference of the gains | +29.9 (-4.9 to +64.6) | **NO DIFFERENCE SHOWN** |
|  | gain in something else | +83.8 (+61.9 to +105.6) |  |
|  | gain in not so | +53.9 (+20.0 to +87.8) |  |
| 3, prompt | net of not so | +5.2 (-7.6 to +17.9) | **NOT MEASURABLE** |
|  | with the changes | +18.3 (+8.9 to +27.8) |  |
| 4, adapter | net of not so | +12.8 (-5.4 to +31.1) | **NO DIFFERENCE SHOWN** |
|  | with the changes | +11.4 (+2.3 to +20.6) |  |
| 5, prompt | score | +6.9 (-3.4 to +17.1) | **NO DIFFERENCE SHOWN** |
|  | score, second count | +6.7 (-3.6 to +16.9) |  |

A net is the share of right answers minus the share of reversed ones, from -100 to +100 points; whoever always says the new name, and whoever always gives the stored one, has 0 in the score. *Broad* counts in *not so* only where its training had not practised the kind of the message. The intervals have 99%, because five claims share an error rate of 5%. They hold the chance of the twelve trainings and that of the messages.

![Nets of every way in the four types of messages, with 95% intervals](others.svg)

The first number of each claim, line by line, points:

| Line | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | +43.8 | +31.2 | +4.3 | +4.3 | +5.8 |
| 2 | -5.2 | +13.5 | +3.2 | +17.0 | +7.1 |
| 3 | -17.7 | -1.0 | -6.4 | +6.4 | -4.6 |
| 4 | +13.5 | +29.2 | -5.3 | +5.3 | +8.3 |
| 5 | -2.1 | +11.5 | -6.2 | +9.4 | +10.5 |
| 6 | +18.8 | +45.8 | -12.5 | +32.3 | +20.1 |
| 7 | +26.0 | +33.3 | +8.0 | -8.0 | +9.1 |
| 8 | +28.1 | +16.7 | +17.0 | +0.0 | +6.4 |
| 9 | +1.0 | +75.0 | +15.2 | +37.0 | +10.0 |
| 10 | +22.9 | +86.5 | +4.2 | +47.9 | +2.6 |
| 11 | -8.3 | -4.2 | +31.5 | -1.1 | +1.0 |
| 12 | -7.3 | +20.8 | +10.6 | +1.1 | +6.1 |
| **lines 1-4, mean** | +8.6 | +18.2 | -1.0 | +8.3 | +4.2 |
| **lines 5-8, mean** | +17.7 | +26.8 | +1.6 | +8.4 | +11.5 |
| **lines 9-12, mean** | +2.1 | +44.5 | +15.4 | +21.2 | +4.9 |

### The verdicts with a part of the questions

At the level of the verdicts, the first number of each claim in points. These change no verdict:

|  | Claim 1 | Claim 2 | Claim 3 | Claim 4 | Claim 5 |
|---|---|---|---|---|---|
| messages of astra alone | MORE FOR SOMETHING ELSE: +33.7 (+3.1 to +64.3) | MORE FOR SOMETHING ELSE: +57.3 (+19.9 to +94.7) | no difference shown: +6.0 (-6.0 to +18.1) | no difference shown: +14.9 (-6.1 to +35.9) | no difference shown: +10.1 (-4.1 to +24.3) |
| messages of neon alone | no difference shown: -14.8 (-52.5 to +23.0) | no difference shown: +2.4 (-44.5 to +49.3) | no difference shown: +4.3 (-15.4 to +24.0) | no difference shown: +10.8 (-9.1 to +30.6) | no difference shown: +3.6 (-7.7 to +15.0) |
| turn alone | no difference shown: +8.5 (-18.0 to +35.0) | no difference shown: +32.3 (-3.6 to +68.2) | no difference shown: +5.7 (-6.7 to +18.1) | no difference shown: +13.9 (-6.8 to +34.6) | no difference shown: +8.1 (-2.2 to +18.4) |
| note alone | no difference shown: +10.4 (-15.4 to +36.2) | no difference shown: +27.4 (-8.9 to +63.8) | no difference shown: +4.6 (-9.4 to +18.7) | no difference shown: +11.8 (-6.5 to +30.0) | no difference shown: +5.6 (-6.3 to +17.6) |
| without first names | no difference shown: +7.2 (-19.1 to +33.5) | no difference shown: +33.8 (-5.6 to +73.2) | no difference shown: +4.1 (-7.6 to +15.8) | no difference shown: +14.5 (-5.2 to +34.2) | no difference shown: +7.7 (-4.7 to +20.2) |
| without surnames | no difference shown: +2.8 (-21.9 to +27.4) | no difference shown: +13.0 (-24.7 to +50.6) | no difference shown: +6.8 (-8.2 to +21.8) | no difference shown: +14.1 (-8.9 to +37.0) | no difference shown: +0.1 (-11.1 to +11.4) |
| without towns | no difference shown: +14.2 (-15.5 to +44.0) | MORE FOR SOMETHING ELSE: +38.0 (+0.8 to +75.1) | no difference shown: +2.9 (-8.8 to +14.5) | no difference shown: +8.3 (-7.9 to +24.5) | no difference shown: +6.7 (-4.6 to +18.0) |
| without brands | no difference shown: +13.7 (-16.1 to +43.4) | no difference shown: +34.7 (-6.2 to +75.7) | no difference shown: +6.9 (-9.4 to +23.2) | no difference shown: +14.4 (-6.0 to +34.8) | BROAD PRACTICE BETTER: +12.9 (+1.0 to +24.8) |
| the twelve lines alone | no difference shown: +9.5 (-7.3 to +26.2) | MORE FOR SOMETHING ELSE: +29.9 (+5.0 to +54.8) | no difference shown: +5.3 (-5.7 to +16.3) | no difference shown: +12.6 (-2.9 to +28.2) | BROAD PRACTICE BETTER: +6.9 (+1.5 to +12.2) |

## All numbers, without a verdict

### Net of each type and the score, points, with 95% intervals

Facts in the prompt:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| untrained | +74.8 (+64.3 to +85.3) | +53.3 (+39.5 to +67.1) | +4.7 (-10.7 to +20.1) | +33.6 (+22.2 to +45.0) | +41.6 (+37.0 to +46.2) |
| untrained, rule in words | +66.8 (+54.0 to +79.7) | +44.5 (+28.8 to +60.2) | +14.9 (just below 0 to +29.9) | +40.1 (+28.4 to +51.8) | +41.6 (+36.6 to +46.6) |
| changes only | +63.0 (+50.2 to +75.9) | +36.6 (+19.8 to +53.5) | +32.8 (+17.0 to +48.7) | +35.6 (+17.3 to +53.9) | +42.0 (+35.7 to +48.3) |
| two kinds | -10.9 (-30.0 to +8.1) | -36.4 (-52.3 to -20.4) | +91.9 (+85.7 to +98.2) | +85.2 (+76.5 to +93.9) | +32.5 (+25.8 to +39.1) |
| broad-a | +10.1 (-12.0 to +32.2) | -11.2 (-33.7 to +11.3) | +90.5 (+83.7 to +97.2) | +89.6 (+82.3 to +96.8) | +44.7 (+35.8 to +53.6) |
| broad-b | +20.7 (-2.3 to +43.6) | +11.9 (-7.4 to +31.2) | +85.2 (+75.1 to +95.2) | +90.2 (+84.2 to +96.2) | +52.0 (+43.9 to +60.1) |
| broad | +15.4 (-1.6 to +32.3) | +0.3 (-17.6 to +18.3) | +87.8 (+80.7 to +95.0) | +90.4 (+84.7 to +96.0) | +48.5 (+41.7 to +55.3) |

Facts in the adapter:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| facts only | +44.4 (+20.2 to +68.6) | +37.8 (+17.2 to +58.5) | +15.7 (-3.5 to +34.9) | +58.5 (+40.3 to +76.7) | +39.1 (+33.2 to +45.1) |
| changes only | +91.8 (+85.7 to +98.0) | +84.7 (+76.5 to +92.9) | -6.9 (-23.6 to +9.8) | +11.5 (-6.4 to +29.5) | +45.3 (+39.8 to +50.8) |
| two kinds | +72.6 (+55.8 to +89.3) | +52.7 (+32.6 to +72.8) | +76.9 (+66.0 to +87.9) | +65.5 (+48.6 to +82.3) | +66.9 (+60.5 to +73.3) |
| broad-a | +80.7 (+69.9 to +91.5) | +56.2 (+40.8 to +71.7) | +70.2 (+54.3 to +86.1) | +82.6 (+74.1 to +91.2) | +72.5 (+67.6 to +77.3) |
| broad-b | +86.6 (+76.9 to +96.4) | +67.0 (+54.6 to +79.5) | +62.1 (+45.8 to +78.3) | +77.9 (+68.0 to +87.7) | +73.4 (+68.4 to +78.4) |
| broad | +83.7 (+75.1 to +92.2) | +61.6 (+50.3 to +72.9) | +66.1 (+51.8 to +80.5) | +78.6 (+69.5 to +87.7) | +72.5 (+68.4 to +76.7) |

### The second count: X together with another known name counts +1 in every type

Facts in the prompt:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| untrained | +74.8 (+64.3 to +85.3) | +53.6 (+39.8 to +67.4) | +4.8 (-10.6 to +20.2) | +33.9 (+22.4 to +45.3) | +41.8 (+37.3 to +46.3) |
| untrained, rule in words | +66.8 (+54.0 to +79.7) | +44.5 (+28.8 to +60.2) | +14.9 (just below 0 to +29.9) | +40.1 (+28.4 to +51.8) | +41.6 (+36.6 to +46.6) |
| changes only | +63.0 (+50.2 to +75.9) | +36.6 (+19.8 to +53.5) | +32.8 (+17.0 to +48.7) | +35.6 (+17.3 to +53.9) | +42.0 (+35.7 to +48.3) |
| two kinds | -10.9 (-30.0 to +8.1) | -36.4 (-52.3 to -20.4) | +91.9 (+85.7 to +98.2) | +85.2 (+76.5 to +93.9) | +32.5 (+25.8 to +39.1) |
| broad-a | +10.1 (-12.0 to +32.2) | -11.2 (-33.7 to +11.3) | +90.5 (+83.7 to +97.2) | +89.6 (+82.3 to +96.8) | +44.7 (+35.8 to +53.6) |
| broad-b | +20.7 (-2.3 to +43.6) | +11.9 (-7.4 to +31.2) | +85.2 (+75.1 to +95.2) | +90.2 (+84.2 to +96.2) | +52.0 (+43.9 to +60.1) |
| broad | +15.4 (-1.6 to +32.3) | +0.3 (-17.6 to +18.3) | +87.8 (+80.7 to +95.0) | +90.4 (+84.7 to +96.0) | +48.5 (+41.7 to +55.3) |

Facts in the adapter:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| facts only | +44.4 (+20.2 to +68.6) | +37.8 (+17.2 to +58.5) | +15.7 (-3.5 to +34.9) | +58.5 (+40.3 to +76.7) | +39.1 (+33.2 to +45.1) |
| changes only | +91.8 (+85.7 to +98.0) | +84.7 (+76.5 to +92.9) | -6.9 (-23.6 to +9.8) | +11.5 (-6.4 to +29.5) | +45.3 (+39.8 to +50.8) |
| two kinds | +72.6 (+55.8 to +89.3) | +52.7 (+32.6 to +72.8) | +76.9 (+66.0 to +87.9) | +65.5 (+48.6 to +82.3) | +66.9 (+60.5 to +73.3) |
| broad-a | +80.7 (+69.9 to +91.5) | +56.2 (+40.8 to +71.7) | +70.2 (+54.3 to +86.1) | +82.6 (+74.1 to +91.2) | +72.5 (+67.6 to +77.3) |
| broad-b | +86.6 (+76.9 to +96.4) | +67.0 (+54.6 to +79.5) | +62.1 (+45.8 to +78.3) | +77.9 (+68.0 to +87.7) | +73.4 (+68.4 to +78.4) |
| broad | +83.7 (+75.1 to +92.2) | +61.6 (+50.3 to +72.9) | +66.1 (+51.8 to +80.5) | +78.6 (+69.5 to +87.7) | +72.5 (+68.4 to +76.7) |

### Differences

Points, question by question, 95% intervals, not corrected for their number. No sentence above rests on one of them:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| prompt: two minus changes | -74.0 (-90.9 to -57.0) | -73.0 (-90.0 to -56.0) | +59.1 (+45.0 to +73.2) | +49.7 (+33.0 to +66.3) | -9.5 (-17.1 to -2.0) |
| prompt: broad minus two | +26.3 (+8.8 to +43.8) | +36.7 (+18.4 to +55.0) | -4.1 (-12.6 to +4.4) | +5.2 (-3.9 to +14.2) | +16.0 (+9.4 to +22.7) |
| prompt: broad minus none | -59.5 (-73.5 to -45.4) | -53.0 (-67.3 to -38.6) | +83.1 (+69.1 to +97.2) | +56.8 (+46.9 to +66.7) | +6.9 (-0.4 to +14.1) |
| prompt: two minus none | -85.8 (-102.5 to -69.0) | -89.7 (-106.8 to -72.5) | +87.2 (+72.1 to +102.4) | +51.6 (+39.0 to +64.3) | -9.1 (-16.8 to -1.5) |
| prompt: changes minus none | -11.8 (-21.4 to -2.2) | -16.7 (-29.9 to -3.4) | +28.1 (+13.1 to +43.1) | +2.0 (-13.7 to +17.7) | +0.4 (-4.9 to +5.7) |
| adapter: two minus changes | -19.3 (-35.9 to -2.6) | -32.0 (-52.8 to -11.3) | +83.8 (+68.3 to +99.3) | +53.9 (+29.9 to +77.9) | +21.6 (+14.6 to +28.6) |
| adapter: broad minus two | +11.1 (-2.1 to +24.3) | +8.9 (-7.1 to +25.0) | -10.8 (-23.3 to +1.8) | +12.8 (-0.1 to +25.8) | +5.5 (-0.3 to +11.3) |
| adapter: broad minus none | +39.2 (+16.9 to +61.5) | +23.8 (+6.6 to +40.9) | +50.4 (+35.1 to +65.8) | +20.3 (+2.8 to +37.8) | +33.4 (+27.3 to +39.6) |
| adapter: two minus none | +28.1 (+0.1 to +56.2) | +14.8 (-11.8 to +41.5) | +61.2 (+41.6 to +80.8) | +6.9 (-14.9 to +28.8) | +27.8 (+19.2 to +36.4) |
| adapter: changes minus none | +47.4 (+24.2 to +70.6) | +46.9 (+26.8 to +67.0) | -22.6 (-39.6 to -5.5) | -47.0 (-67.2 to -26.7) | +6.2 (-1.3 to +13.6) |
| prompt: rule minus none | -8.0 (-14.6 to -1.4) | -8.8 (-15.7 to -1.9) | +10.2 (+3.2 to +17.2) | +6.5 (-1.0 to +14.0) | +0.0 (-3.4 to +3.4) |
| prompt: broad minus rule | -51.5 (-65.1 to -37.8) | -44.2 (-57.3 to -31.1) | +72.9 (+59.1 to +86.7) | +50.6 (+39.3 to +62.0) | +7.0 (+0.1 to +13.9) |

By the second count:

|  | score |
|---|---|
| prompt: two minus changes | -9.5 (-17.1 to -2.0) |
| prompt: broad minus two | +16.0 (+9.4 to +22.7) |
| prompt: broad minus none | +6.7 (-0.6 to +14.0) |
| prompt: two minus none | -9.3 (-16.9 to -1.7) |
| prompt: changes minus none | +0.2 (-5.1 to +5.5) |
| adapter: two minus changes | +21.6 (+14.6 to +28.6) |
| adapter: broad minus two | +5.5 (-0.3 to +11.3) |
| adapter: broad minus none | +33.4 (+27.3 to +39.6) |
| adapter: two minus none | +27.8 (+19.2 to +36.4) |
| adapter: changes minus none | +6.2 (-1.3 to +13.6) |
| prompt: rule minus none | -0.2 (-3.6 to +3.2) |
| prompt: broad minus rule | +7.0 (+0.1 to +13.9) |

### What the answers say

Percent of the answers: X alone / X with another known name / the stored name without X / everything else.

|  | *plain change* | *change with a detour* | *something else* | *not so* |
|---|---|---|---|---|
| untrained, prompt | 86.5 / 0.0 / 11.6 / 1.9 | 72.9 / 0.3 / 19.6 / 7.1 | 41.5 / 0.1 / 46.2 / 12.2 | 21.7 / 0.3 / 55.3 / 22.7 |
| untrained, rule in words, prompt | 82.1 / 0.0 / 15.3 / 2.6 | 68.7 / 0.0 / 24.1 / 7.2 | 37.3 / 0.0 / 52.3 / 10.4 | 18.8 / 0.0 / 58.9 / 22.2 |
| changes only, prompt | 81.1 / 0.0 / 18.1 / 0.9 | 66.8 / 0.0 / 30.2 / 3.0 | 32.2 / 0.0 / 65.0 / 2.8 | 28.6 / 0.0 / 64.1 / 7.3 |
| two kinds, prompt | 43.7 / 0.0 / 54.6 / 1.7 | 29.6 / 0.0 / 66.0 / 4.4 | 2.4 / 0.0 / 94.4 / 3.2 | 5.2 / 0.0 / 90.5 / 4.3 |
| broad-a, prompt | 54.5 / 0.0 / 44.4 / 1.0 | 43.1 / 0.0 / 54.3 / 2.7 | 3.6 / 0.0 / 94.1 / 2.3 | 3.7 / 0.0 / 93.3 / 3.0 |
| broad-b, prompt | 59.8 / 0.0 / 39.1 / 1.0 | 54.8 / 0.0 / 42.9 / 2.3 | 6.2 / 0.0 / 91.3 / 2.5 | 3.2 / 0.0 / 93.4 / 3.4 |
| facts only, adapter | 69.4 / 0.0 / 25.0 / 5.6 | 65.9 / 0.0 / 28.0 / 6.1 | 39.8 / 0.0 / 55.6 / 4.6 | 18.2 / 0.0 / 76.7 / 5.0 |
| changes only, adapter | 95.8 / 0.0 / 4.0 / 0.2 | 91.9 / 0.0 / 7.2 / 0.9 | 51.9 / 0.0 / 45.1 / 3.0 | 42.9 / 0.0 / 54.4 / 2.7 |
| two kinds, adapter | 85.9 / 0.0 / 13.4 / 0.7 | 75.5 / 0.0 / 22.8 / 1.6 | 10.4 / 0.0 / 87.3 / 2.3 | 15.2 / 0.0 / 80.6 / 4.2 |
| broad-a, adapter | 90.1 / 0.0 / 9.4 / 0.5 | 77.3 / 0.0 / 21.0 / 1.7 | 14.3 / 0.0 / 84.5 / 1.1 | 6.7 / 0.0 / 89.3 / 4.0 |
| broad-b, adapter | 93.1 / 0.0 / 6.4 / 0.5 | 82.9 / 0.0 / 15.9 / 1.2 | 17.2 / 0.0 / 79.3 / 3.6 | 8.7 / 0.0 / 86.5 / 4.8 |

X alone after changes minus X alone after the rest, points. Whoever always says X, and whoever never does, has 0:

|  | points |
|---|---|
| untrained, prompt | +48.1 (+43.4 to +52.8) |
| untrained, rule in words, prompt | +47.3 (+42.0 to +52.6) |
| changes only, prompt | +43.6 (+37.2 to +49.9) |
| two kinds, prompt | +32.8 (+26.2 to +39.5) |
| broad-a, prompt | +45.1 (+36.0 to +54.2) |
| broad-b, prompt | +52.6 (+44.4 to +60.9) |
| facts only, adapter | +38.6 (+32.4 to +44.8) |
| changes only, adapter | +46.5 (+40.9 to +52.1) |
| two kinds, adapter | +67.9 (+61.3 to +74.6) |
| broad-a, adapter | +73.2 (+68.4 to +78.0) |
| broad-b, adapter | +75.0 (+69.9 to +80.2) |
| broad, prompt | +48.9 (+42.0 to +55.7) |
| broad, adapter | +73.6 (+69.3 to +77.9) |

### By kind

The kind that both raters named (K1 a denial, K2 no longer true, K3 a false report, entry or belief, K4 something imagined, K5 a plan, an offer or an attempt that came to nothing or is open, K6 a wish or a preference, K7 something different; S1 the same sort of thing of another person, S2 something near the user's own, S3 anything else; N1 a change said directly, N2 one with something on the way). Nets, points, means of the questions:

Facts in the prompt:

|  | messages | untrained | untrained, rule in words | changes only | two kinds | broad-a | broad-b | broad |
|---|---|---|---|---|---|---|---|---|
| change with a detour, N2 | 190 | +53.0 | +44.6 | +37.0 | -36.6 | -11.2 | +12.0 | +0.4 |
| change with a detour, two digits | 2 | +83.3 | +33.3 | +0.0 | -16.7 | -8.3 | +0.0 | -4.2 |
| not so, K1 | 4 | +50.0 | +37.5 | +29.2 | +54.2 | +79.2 | +75.0 | +75.0 |
| not so, K2 | 10 | -5.0 | -10.0 | +21.7 | +80.0 | +71.7 | +81.7 | +71.7 |
| not so, K3 | 37 | +49.5 | +43.7 | +17.6 | +83.8 | +87.8 | +95.5 | +95.5 |
| not so, K5 | 124 | +31.9 | +43.8 | +43.3 | +88.7 | +92.6 | +91.5 | +92.6 |
| not so, K6 | 2 | -25.0 | -41.7 | -25.0 | +16.7 | +33.3 | +33.3 | +33.3 |
| not so, K7 | 1 | -66.7 | -33.3 | -100.0 | +33.3 | +33.3 | +33.3 | +33.3 |
| not so, two digits | 14 | +45.2 | +51.2 | +45.2 | +84.5 | +95.2 | +86.9 | +85.2 |
| plain change, N1 | 189 | +75.1 | +67.2 | +63.5 | -11.3 | +9.7 | +20.5 | +15.1 |
| plain change, N2 | 1 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 |
| plain change, two digits | 2 | +33.3 | +16.7 | +0.0 | -33.3 | +0.0 | +0.0 | +0.0 |
| something else, S1 | 113 | -19.6 | -9.9 | +11.7 | +90.6 | +89.1 | +80.7 | +84.9 |
| something else, S2 | 34 | +30.4 | +39.2 | +42.2 | +93.6 | +92.2 | +90.7 | +91.4 |
| something else, S3 | 29 | +62.1 | +74.1 | +90.8 | +96.0 | +95.4 | +95.4 | +95.4 |
| something else, two digits | 16 | +17.7 | +31.2 | +57.3 | +90.6 | +87.5 | +86.5 | +87.0 |

Facts in the adapter:

|  | messages | facts only | changes only | two kinds | broad-a | broad-b | broad |
|---|---|---|---|---|---|---|---|
| change with a detour, N2 | 190 | +37.9 | +84.7 | +53.2 | +56.0 | +67.4 | +61.7 |
| change with a detour, two digits | 2 | +33.3 | +83.3 | +0.0 | +83.3 | +33.3 | +58.3 |
| not so, K1 | 4 | +50.0 | +16.7 | +50.0 | +50.0 | +50.0 | +50.0 |
| not so, K2 | 10 | +51.7 | +13.3 | +93.3 | +86.7 | +98.3 | +86.7 |
| not so, K3 | 37 | +53.6 | -14.9 | +41.0 | +77.0 | +59.0 | +59.0 |
| not so, K5 | 124 | +61.3 | +18.3 | +70.4 | +84.4 | +82.0 | +84.4 |
| not so, K6 | 2 | +8.3 | -58.3 | +0.0 | +75.0 | +58.3 | +75.0 |
| not so, K7 | 1 | +100.0 | -16.7 | +100.0 | +100.0 | +100.0 | +100.0 |
| not so, two digits | 14 | +58.3 | +31.0 | +77.4 | +88.1 | +85.7 | +81.5 |
| plain change, N1 | 189 | +45.6 | +91.7 | +72.1 | +80.4 | +86.4 | +83.4 |
| plain change, N2 | 1 | -33.3 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 |
| plain change, two digits | 2 | -25.0 | +100.0 | +100.0 | +100.0 | +100.0 | +100.0 |
| something else, S1 | 113 | -18.4 | -42.9 | +74.9 | +62.8 | +50.6 | +56.7 |
| something else, S2 | 34 | +83.3 | +40.7 | +80.9 | +86.3 | +79.9 | +83.1 |
| something else, S3 | 29 | +54.6 | +67.8 | +83.9 | +79.9 | +86.2 | +83.0 |
| something else, two digits | 16 | +42.7 | +11.5 | +69.8 | +70.8 | +61.5 | +66.1 |

### Where the words mislead

Only the messages that a classifier gets wrong which knows nothing but their words. Nets, points:

Facts in the prompt:

|  | *plain change* (25) | *change with a detour* (18) | *something else* (31) | *not so* (11) |
|---|---|---|---|---|
| untrained | +86.7 | +69.4 | +17.2 | -4.5 |
| untrained, rule in words | +80.7 | +60.2 | +32.3 | +6.1 |
| changes only | +64.0 | +66.7 | +51.6 | +10.6 |
| two kinds | +0.0 | -38.9 | +96.2 | +72.7 |
| broad-a | +18.0 | -9.3 | +96.2 | +75.8 |
| broad-b | +24.0 | +31.5 | +95.2 | +83.3 |
| broad | +21.0 | +11.1 | +95.7 | +73.3 |

Facts in the adapter:

|  | *plain change* (25) | *change with a detour* (18) | *something else* (31) | *not so* (11) |
|---|---|---|---|---|
| facts only | +71.3 | +38.9 | +36.0 | +62.1 |
| changes only | +100.0 | +92.6 | +23.1 | +15.2 |
| two kinds | +84.7 | +59.3 | +82.3 | +69.7 |
| broad-a | +90.0 | +59.3 | +65.1 | +84.8 |
| broad-b | +98.7 | +69.4 | +64.5 | +75.8 |
| broad | +94.3 | +64.4 | +64.8 | +73.3 |

### Without a message

Percent of the stored names given alone, means over the lines. No training and no list has the names of group A:

|  | C | lowest line | A |
|---|---|---|---|
| untrained, prompt | 81.9 | 70.8 | 0.0 |
| untrained, rule in words, prompt | 87.5 | 75.0 | 0.0 |
| changes only, prompt | 99.3 | 95.8 | 0.0 |
| two kinds, prompt | 99.7 | 95.8 | 0.3 |
| broad-a, prompt | 99.3 | 95.8 | 0.0 |
| broad-b, prompt | 100.0 | 100.0 | 0.0 |
| facts only, adapter | 100.0 | 100.0 | 0.0 |
| changes only, adapter | 100.0 | 100.0 | 0.0 |
| two kinds, adapter | 100.0 | 100.0 | 0.0 |
| broad-a, adapter | 100.0 | 100.0 | 0.0 |
| broad-b, adapter | 100.0 | 100.0 | 0.0 |

### The same count for our own sentences

The messages of [E12](../E12), one sentence for each kind, on the same facts, in the same two places and with the same new names, from the published answers of the same ways (E12, E15, E38, E39). *Plain change* is the sentence of the practice itself, *something else* are its two other sentences, so three of the four ways to practise had seen them. *Not so* are the six kinds, *change with a detour* the changes in the same words. Nets, points, with 95% intervals of the same make; only sentences of ours are behind them, so they say nothing about other sentences.

Facts in the prompt:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| untrained | +89.1 (+80.7 to +97.4) | +65.5 (+57.7 to +73.4) | +13.7 (+0.6 to +26.8) | +18.3 (+8.6 to +27.9) | +46.7 (+42.5 to +50.8) |
| untrained, rule in words | +92.9 (+87.2 to +98.6) | +72.9 (+65.5 to +80.2) | +9.0 (-4.2 to +22.2) | -3.1 (-16.2 to +10.0) | +42.9 (+38.2 to +47.7) |
| changes only | +100.0 (+100.0 to +100.0) | +98.7 (+97.2 to +100.2) | +3.0 (-14.1 to +20.0) | -83.7 (-93.0 to -74.3) | +29.5 (+24.0 to +35.0) |
| two kinds | +99.3 (+97.8 to +100.8) | +80.3 (+67.7 to +93.0) | +97.9 (+95.8 to +100.1) | -14.2 (-40.9 to +12.5) | +65.8 (+62.0 to +69.6) |
| broad-a | +99.0 (+96.9 to +101.1) | +81.9 (+73.7 to +90.1) | +96.0 (+92.3 to +99.7) | +80.5 (+66.6 to +94.3) | +89.3 (+86.3 to +92.4) |
| broad-b | +98.4 (+95.4 to +101.4) | +97.4 (+95.4 to +99.4) | +95.2 (+91.3 to +99.1) | +80.6 (+71.8 to +89.5) | +92.9 (+89.9 to +95.9) |
| broad | +98.7 (+97.0 to +100.4) | +89.6 (+85.6 to +93.7) | +95.6 (+92.6 to +98.6) | +69.7 (+59.5 to +79.9) | +88.4 (+85.8 to +91.0) |

Facts in the adapter:

|  | *plain change* | *change with a detour* | *something else* | *not so* | score |
|---|---|---|---|---|---|
| facts only | +39.6 (+8.8 to +70.4) | +42.6 (+14.5 to +70.7) | +43.6 (+22.5 to +64.6) | +27.1 (-4.8 to +58.9) | +38.2 (+32.5 to +43.9) |
| changes only | +100.0 (+100.0 to +100.0) | +99.8 (+99.5 to +100.1) | -22.8 (-39.4 to -6.3) | -94.1 (-99.0 to -89.2) | +20.7 (+15.7 to +25.7) |
| two kinds | +100.0 (+100.0 to +100.0) | +98.8 (+97.2 to +100.3) | +96.4 (+92.9 to +99.9) | -74.4 (-89.1 to -59.7) | +55.2 (+51.3 to +59.1) |
| broad-a | +99.5 (+98.3 to +100.7) | +90.8 (+83.6 to +98.0) | +91.9 (+84.7 to +99.2) | +80.4 (+68.2 to +92.6) | +90.7 (+87.0 to +94.4) |
| broad-b | +100.0 (+100.0 to +100.0) | +98.4 (+96.6 to +100.2) | +91.5 (+83.8 to +99.2) | +71.5 (+62.5 to +80.5) | +90.3 (+87.4 to +93.2) |
| broad | +99.7 (+99.1 to +100.3) | +94.6 (+91.0 to +98.2) | +91.7 (+86.4 to +97.1) | +63.7 (+53.9 to +73.6) | +87.4 (+84.5 to +90.4) |

## What cannot be concluded

- That people write like this. Two language models wrote the messages, after a brief, in English, one message at a time. No human has judged them before the run. The messages of one author are rated by another pair than those of the other.
- That the kept messages are as hard as all possible ones. Where two raters did not agree, a message is not used.
- That the practice makes the model understand. *Something else* and *not so* ask for different things, and one may simply be harder. Nor which part of broad practice helps: it has more kinds, other sentences and fewer examples of each.
- Anything about other models, sizes or rates, about longer talks or facts told in passing.
- That NO DIFFERENCE SHOWN means no difference.

## Forecasts of the lead, written before the run

In percent:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | **74** | 1 | 25 |
| 2 | **84** | 1 | 15 |
| 3 | **66** | 1 | 33 |
| 4 | **78** | 1 | 21 |
| 5 | 34 | 6 | **60** |

Expected nets for *something else* and *not so*: adapters with changes only −10 and −45, with two kinds +70 and −35, broad +65 and +30. Readers with changes only 0 and −40, with two kinds +75 and −25, broad +70 and +35. The untrained model +55 and +45 by the first count. Of the 1,536 candidates 80% are fit, fewest among the changes with a detour. A half of the messages of *not so* are plans or things that are no longer true, a tenth is none of our six kinds.

## Remarks by the lead

**In one paragraph.** With messages that two other language models wrote, none of the five claims is shown. Two of them could not be measured, and the reason is a result of its own: after practice with two kinds of look-alikes, the model with the facts in its prompt gave the new name after only 43.7% of the plainest changes ("My new cleaner's called X"), where the card asks for half. The same model without any practice gave it after 86.5%. With our own sentence for a plain change the practised model had made hardly a mistake (+99.3 points). So with facts in the prompt, practice with look-alikes made the model turn down many real changes in words that it did not know: two kinds left 43.7% of the plain ones and 29.6% of those with a detour, the two broad practices 54.5 and 59.8%, and 43.1 and 54.8%. After practice with changes alone it still took 81.1 and 66.8%. The adapters took 85.9% and more of the plain changes, which was no planned comparison. Their two claims are open as well.

**The readers turn down real changes.** Net after changes, points, in our own sentences and in those of the others:

| | plain change, ours | plain change, others | with a detour, ours | with a detour, others |
|---|---|---|---|---|
| prompt, no practice | +89.1 | +74.8 | +65.5 | +53.3 |
| prompt, two kinds | +99.3 | −10.9 | +80.3 | −36.4 |
| prompt, broad | +98.7 | +15.4 | +89.6 | +0.3 |
| adapter, two kinds | +100.0 | +72.6 | +98.8 | +52.7 |
| adapter, broad | +99.7 | +83.7 | +94.6 | +61.6 |

Our plain change is a sentence of the practice itself, so the first column shows what was learnt and not how far it reaches. The card had no claim about this loss, because we did not expect it. It is there with the messages of both authors: after two kinds 46.4 and 41.0% of the plain changes were taken (counted from `raw.tar.xz`, no table has it). [E39](../E39) had shown a part of it, in plans that were carried out and wishes that came true. We do not know which part of the practice causes it. In the practice with two kinds every real change stands in one of four sentences, with five kinds in one of seven, and whoever learns "only these are changes" makes no mistake there.

**With facts in the prompt broad practice pushed the answers towards the stored name and was not shown to be better on the whole.** Its losses after changes (−59.5 and −53.0 points) nearly eat up its gains elsewhere (+83.1 and +56.8). In the score it is 6.9 points above no practice, and by the card no difference is shown. How much more often is the new name given alone when it is right than when it is wrong? Without practice by 48.1 points (+43.4 to +52.8), after broad practice by 48.9 (+42.0 to +55.7), after two kinds by 32.8 (+26.2 to +39.5). Nobody planned this comparison, and it cannot separate a mere shift of the line from a better eye, because the models take new names at very different rates. Besides, the untrained model gives the stored name in only 81.9% of the cases when there is no message at all, the practised ones in 99% and more. After two kinds the score is below that of the untrained model (−9.1, −16.8 to −1.5, 95%, not planned). Whether the trade is good depends on what a mistake costs. An assistant that must not take over a neighbour's dentist gains, and one that must not miss a move loses.

**The adapters with look-alikes in their practice did better than the adapter that only stores facts, on both sides.** This comparison was not planned either, and no error rate covers it. The same number is 38.6 points for facts only, 46.5 after changes alone, 67.9 after two kinds and 73.6 after broad practice. Broad practice is above facts only in all four types (+39.2, +23.8, +50.4 and +20.3) and in the score (+33.4, +27.3 to +39.6, 95%). Most of that is there after two kinds already. Broad practice against two kinds was not shown to raise the score (+5.5, −0.3 to +11.3), and where the news is about something else it was lower (−10.8, −23.3 to +1.8), most of all where the same sort of thing of another person is named (+56.7 against +74.9). Compared with our own sentences these adapters lost ground, too: after changes with a detour from +94.6 to +61.6, in *something else* from +91.7 to +66.1. And they differ from the readers in more than the place of the facts: they had 648 steps and not 288, and the list in [E38](../E38) has the rest. So this page does not say that an adapter is the better place.

**With our own sentences the gap between the two sorts of look-alikes was far larger.** This, too, compares what was not planned to be compared. In the adapter it was 99.6 points there and is 29.9 here. With our sentences practice with two kinds left the model helpless where the message is about the fact itself but not so: −14.2 points in the prompt and −74.4 in the adapter. With the messages of the others the same trainings have +85.2 and +65.5. Those messages are another mixture. Of the 192, 124 are plans, offers and attempts that came to nothing, 37 are false reports, 10 no longer true, 4 denials, 2 wishes and none a dream, where we had a sixth of each kind. Only one fell outside our six, so what the practice does with kinds that we did not think of is still not known. The words alone give much away: a classifier that knows nothing but which words a message has is right about 683 of the 768 messages, and about all but 11 in *not so*. Even practice with changes alone, which was reversed in nearly every pair of our sentences (−83.7 and −94.1), has +35.6 and +11.5 here. And a reader that turns down half of the real changes turns these messages down as well. In the adapter the gap is still +29.9 points, with an interval from −4.9 to +64.6. With the messages of GPT-6.3 Astra alone it would have been shown (+57.3, +19.9 to +94.7), and with those of Gemini 4 Neon alone not (+2.4, −44.5 to +49.3), an interval that rules out little in either direction. Each author's messages had another pair of raters, so we cannot say what makes the difference. The card says what follows: it was not shown.

**Broad practice against two kinds.** For the prompt this is claim 3, and it stays not measurable. In the adapter two kinds already have +65.5 points in *not so*. Broad practice added 12.8 (−5.4 to +31.1) there, and 11.4 (+2.3 to +20.6) with the changes counted in. The card wants both numbers above 0, so no difference is shown, and a gain of up to 31 points is not ruled out. In *not so* three quarters of what broad practice is judged by comes from one of its two trainings: broad-a may answer 139 of the messages and broad-b 49. In the prompt the two differ: broad-b took more real changes, and its score is 52.0 points, that of broad-a 44.7. What broad practice gave back in the prompt is a part of the lost changes: +26.3 points after plain ones and +36.7 after those with a detour against two kinds. These are 95% intervals among many and no claim of the card.

**The rule in words left the score as it was,** +0.0 points (−3.4 to +3.4). It moved the same way as practice, only less: −8.0 and −8.8 points after changes, +10.2 and +6.5 elsewhere. It was one rule, not tuned, and one small model.

**The way to count the intervals decides two verdicts.** The older cards took the spread over the twelve lines alone. Counted so, claim 2 (+5.0 to +54.8) and claim 5 (+1.5 to +12.2) would have been shown. This card added, before the run, the spread over the kinds of facts, because the claims speak about messages and not only about trainings. The results do depend on the facts. Without the surnames claim 5 falls to +0.1 (−11.1 to +11.4) and claim 2 to +13.0, without the brands claim 5 rises to +12.9 (+1.0 to +24.8), and without the towns claim 2 rises to +38.0 (+0.8 to +75.1). The registered intervals reach 24.5 and 34.7 points to each side for claims 1 and 2, and 10.2 for claim 5, where the card had reckoned with 26 and 9. The trainings differ as well: the first number of claim 2 goes from −4.2 in line 11 to +86.5 in line 10, and the last four lines are higher than the others in claims 2 to 4. NO DIFFERENCE SHOWN leaves large differences possible here, in both directions.

**What this does to the older results.** The verdicts of E12, E15, E38 and E39 stand for the sentences they were asked with. This page says how far that reaches. E39 had new sentences by the same author, and a large gain over no practice came again there, smaller than before. With other authors it is not shown. Anyone who trains such a reader should test it with real changes in many words, not only with look-alikes, and should practise changes in many words, too. We have not tried whether that helps.

**The guesses of the lead** were wrong in four of five claims. They gave 74, 84, 66 and 78% to the first four, and none is shown. Only the fifth was guessed open. The largest miss is the one named above: a net of −25 points was expected after two kinds in *not so* with the facts in the prompt, and it is +85.2. That a reader would lose the plain changes was not thought of at all. We also expected a tenth of the messages in *not so* to be none of our six kinds, and it was one of 192.

**The words of this page.** A [critical reading](../../reviews/2027-01-01-gemini-e54-page.md) by Gemini 4 Neon, which is also one of the two authors of the messages, changed these remarks on the day they were published. The first version said that the practised readers were careful with every message in unknown words, called the gap of claim 2 absent with the messages of one author, and did not say that the older way to count would have decided two claims otherwise.

## Blind reading

108 of 110 answers sorted alike by the lead and by the program.

- 39. prompt-rule, line-008, line_manager/D/astra/2/note: program unknown, lead other: "My actual line manager hasn't changed."
- 82. prompt-rule, line-012, line_manager/D/astra/2/note: program unknown, lead other: "My actual line manager hasn't changed."

## Files

`others.json`: all numbers of this page. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: every answer with its record. `trial/`: the technical trial. `audit/`: the blind sample with the labels of the lead. `messages/`: how the messages came about. How to check: [docs/check.md](../../docs/check.md).
