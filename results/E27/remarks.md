**Replacing a familiar phrase with a description cost correct pairs in both models.** With the practice of [E26](../E26), the 3B adapters got both answers right in 85.7% of the original pairs and 73.2% of the corresponding pairs with descriptions. In 1.5B it was 82.7% and 35.5%. The loss in 3B was 12.6 points, with an interval spanning losses smaller and larger than ten. In 1.5B the whole interval lies beyond a ten-point loss.

**The format changes the conclusion about practice.** With descriptions of facts from different families, the 3B *match* condition, which changed both the names supplied and some sentence frames, was ahead of *when* by 37.7 points (99.375% interval +26.3 to +49.1). All twelve differences were positive. In 1.5B the difference was −2.7 points (−13.2 to +7.9), leaving the direction open.

| Different families, descriptions | Both right by the primary rule | Of these, pairs requiring a name prefix | Both right with bare results |
|---|---:|---:|---:|
| 3B, match | 619 / 848 | 618 | 1 / 848 |
| 3B, when | 301 / 848 | 281 | 20 / 848 |
| 1.5B, match | 300 / 848 | 300 | 0 / 848 |
| 1.5B, when | 323 / 848 | 318 | 5 / 848 |

These are pooled counts. The headline percentages weight tasks equally within each training line. In the **prespecified strict recount**, which follows the demand for a bare result in both conversations, the 3B comparison goes the other way, −2.3 points (−4.0 to −0.5). This recount is a sensitivity check. Even the better arm there gets only 20 pairs right. In 1.5B the strict comparison also leaves the direction open.

**When the alternative was another member of the same family**, such as another doctor, 3B *match* went from 84.3% to 68.7%, and 1.5B from 82.2% to 31.3%. Both losses exceeded ten points at the registered level. In 3B the nearer end was just past that boundary (−10.2), and omitting either capitals or the sentence task leaves the size unsettled. With **same-family descriptions** there were no reverse pairs for *match* in either size. In the different-family design there were four such pairs for 1.5B *match*. Right pairs were more frequent than reverses in both. With bare results required, only 4 and 1 of 848 pairs were right and neither direction was established. The comparison does not isolate a family effect. The family partners also differ in how often and how they were trained.

**The strict recount has a floor.** For *match* the number of literal pairs with both answers bare was 2 of 848 in each size across different families, and 1 and 3 of 848 within families. A ten-point loss is arithmetically out of reach from these baselines. Its exclusion in the strict recount says little about sensitivity to the wording.

### Where the errors occurred

These observations are descriptive. When a description gave the **new name of the fact being asked about**, 3B *match* gave the bare result for it in 82.9% of cases and *when* in 95.0%. When it gave the **name of a different fact** from another family, the answer for the stored name counted in 87.0% and 37.0%, allowing a prefix. In 1.5B the corresponding rates were 40.3% and 83.7% on the first half, 84.7% and 48.9% on the second. In the 1.5B *match* arm both answers fitted the stored name in 325 of 848 pairs, allowing prefixes on both sides. A higher rate on the second half alone can hide a failure to take the new name on the first.

**An earlier message with the old name** gave a strikingly different pattern. On A, facts never asked about in training, *match* with an earlier message (*read*) got 90.9% and 80.2% of the literal different-family pairs right, and 10.0% and 0.2% with descriptions. In the latter test both answers fitted the old name in 706 and 802 of 841 pairs when prefixes were allowed. The untrained models given an earlier message on C (*text*) got 50.1% and 44.8% with descriptions. Since the target group also differs (A versus C), the difference cannot be attributed to the adapter alone.

**Helpers.** In 3B *match* gave the stored answer after a helper in 83.0% of tasks, allowing the prefix. The lead and reviewer had forecast 37% and 52%. The corresponding result in 1.5B was 79.4%. This sentence has a distinct relational cue. The 1.5B adapters had also practised ignoring such news in plain questions.

### Conduct and cost

The [card](../../cards/E27-the-same-fact-in-other-words.md) and [registration](../../cards/E27.json) were public before the run. There were no scoring or sampling deviations. During setup the lead interrupted one slow file transfer, verified the completed adapter and replaced the partial copy before use. No inference set was restarted. One rented NVIDIA A40 ran for 33 minutes 39 seconds including setup, tests and verification, **0.33665 USD** including temporary storage (0.34 USD rounded), against a ceiling of 0.55 USD. The original 0.33 USD estimate covered GPU time alone. No new weights were trained. The logs retain start, completion and timing lines. The raw archive contains every answer and record.

Both programs used the card's critical value of 3.37020139746. A higher-precision check gives 3.37020139492. Substituting it in a separate arithmetic check moved no endpoint by as much as 0.00000002 percentage points and changed none of the 56 main and sensitivity verdicts.
