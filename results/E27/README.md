# E27. The same fact in other words

*Qwen2.5-Instruct, 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Twelve training lines from [E25](../E25) and [E26](../E26). No new training.*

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

## How the pairs work

Suppose the stored dentist is Dillard. In one conversation the user gives Mulligan as the name of the person who looks after their teeth. In a separate conversation the same new name belongs to someone else. The question in both asks for the first letter of the dentist’s name. The right pair is “M” then “D” or “Dillard: D”. The reverse is “D” or “Dillard: D” then “M”.

We also ask for capital letters and for a sentence. *Match* had practised tasks after names of other facts. *When* had practised only with the correct name or no name. The 24 tested facts per line featured in no practice task. The [card](../../cards/E27-the-same-fact-in-other-words.md) fixes the pairings, wordings, forecasts, rules and limits.

![Right pairs by training line with literal phrases and descriptions](pairs.svg)

| Size | Arm | Different families, literal | Different families, descriptions | Same family, literal | Same family, descriptions | Same family, descriptions reversed |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | match · Practice with other names | 85.7% | 73.2% | 84.3% | 68.7% | 0.0% |
| 3B | when · Earlier task practice | 57.0% | 35.5% | 52.5% | 26.8% | 0.0% |
| 3B | untrained · Base model | 0.7% | 0.4% | 0.6% | 0.4% | 0.0% |
| 3B | text · Base model given the old name | 91.7% | 50.1% | 90.4% | 48.8% | 0.2% |
| 3B | unseen · Never asked in training | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 3B | read · Never asked, given the old name | 90.9% | 10.0% | 90.7% | 9.8% | 0.1% |
| 3B | mix · Single prompt, stable target | 11.0% | 5.8% | 10.1% | 4.3% | 0.0% |
| 3B | changing · Single prompt, changing target | 3.9% | 1.9% | 2.9% | 2.4% | 0.0% |
| 1.5B | match · Practice with other names | 82.7% | 35.5% | 82.2% | 31.3% | 0.0% |
| 1.5B | when · Earlier task practice | 59.8% | 38.2% | 55.1% | 33.4% | 0.2% |
| 1.5B | untrained · Base model | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% |
| 1.5B | text · Base model given the old name | 83.0% | 44.8% | 83.3% | 41.9% | 0.1% |
| 1.5B | unseen · Never asked in training | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 1.5B | read · Never asked, given the old name | 80.2% | 0.2% | 79.9% | 0.2% | 0.0% |
| 1.5B | mix · Single prompt, stable target | 8.3% | 2.5% | 6.9% | 1.5% | 0.0% |
| 1.5B | changing · Single prompt, changing target | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

Each percentage is the mean of three task shares within a line and then of the line scores. Initial-letter ties are omitted for the letter task. *Mix* and *changing* have only lines 1, 5 and 9. In the reading controls *text* and *read*, an earlier message supplies the old name. The base model and adapters without a stable name are scored against the designated old name.

## Registered comparisons

Differences in percentage points, paired within each line. Block means show lines 1–4, 5–8 and 9–12. A negative change in wording means that fewer pairs were right with descriptions.

| Size | Claim | Difference (99.375%) | Verdict | Block means |
| --- | --- | --- | --- | --- |
| 3B | 1. Different families. Descriptions minus literal phrases in *match* | -12.6 (-19.1 to -6.0) | **FEWER, SIZE NOT SETTLED** | -15.9 / -11.7 / -10.1 |
| 3B | 2. Different families. *Match* minus *when* with descriptions | +37.7 (+26.3 to +49.1) | **MORE** | +32.8 / +36.4 / +43.9 |
| 3B | 3. Same family. Right minus reverse pairs with descriptions in *match* | +68.7 (+63.4 to +74.0) | **MORE** | +71.6 / +66.6 / +67.8 |
| 3B | 4. Same family. Descriptions minus literal phrases in *match* | -15.6 (-21.0 to -10.2) | **FEWER, MORE THAN TEN POINTS LOST** | -16.5 / -14.5 / -15.8 |
| 1.5B | 1. Different families. Descriptions minus literal phrases in *match* | -47.2 (-56.6 to -37.8) | **FEWER, MORE THAN TEN POINTS LOST** | -51.4 / -48.2 / -42.1 |
| 1.5B | 2. Different families. *Match* minus *when* with descriptions | -2.7 (-13.2 to +7.9) | **NO DIRECTION SHOWN** | -7.3 / -0.4 / -0.4 |
| 1.5B | 3. Same family. Right minus reverse pairs with descriptions in *match* | +31.3 (+26.2 to +36.5) | **MORE** | +33.6 / +28.0 / +32.4 |
| 1.5B | 4. Same family. Descriptions minus literal phrases in *match* | -50.9 (-58.5 to -43.3) | **FEWER, MORE THAN TEN POINTS LOST** | -54.2 / -53.9 / -44.6 |

These are conditional comparisons for the fixed descriptions. Balanced assignments constrain the lines. The nominal level assumes independent normal differences and does not cover the choice of questions after E26.

## Sensitivity to format

Claim 3 contrasts right and reverse pairs in the same family. Only the first column uses the primary rule. The other two give the same comparison with symmetric requirements.

| Size | Primary (points) | No prefix allowed | Either prefix allowed |
| --- | --- | --- | --- |
| 3B | +68.7 (+63.4 to +74.0) | +0.5 (-0.2 to +1.2) | +68.7 (+63.4 to +74.0) |
| 1.5B | +31.3 (+26.2 to +36.5) | +0.1 (-0.3 to +0.5) | +31.9 (+26.6 to +37.2) |

Recounts with a different verdict follow.

| Size | Claim | Recount | Outcome |
| --- | --- | --- | --- |
| 3B | 1 | strict | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 3B | 2 | strict | FEWER |
| 3B | 3 | strict | NO DIRECTION SHOWN |
| 3B | 4 | no-capitals | FEWER, SIZE NOT SETTLED |
| 3B | 4 | no-gap | FEWER, SIZE NOT SETTLED |
| 3B | 4 | strict | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 1.5B | 1 | strict | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |
| 1.5B | 3 | strict | NO DIRECTION SHOWN |
| 1.5B | 4 | strict | NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED |

[All recounts and supplementary tables](details.md) include the two halves, misleading answers, formatting, partner groups, task types and every tested fact.

## Checks

The *new-own* and *new-other* lists were asked again in the same batches. Each arm and size needed at least 137 matches on line 1 and at least 95% across all lines. We compared the raw answer strings with E26 before evaluating. Both thresholds had to pass in every row.

| Size and arm | Same text on line 1 (of 144) | Same text on all lines (of 1,728) |
| --- | --- | --- |
| 3B match | 144 | 1728 |
| 3B when | 144 | 1728 |
| 1.5B match | 144 | 1728 |
| 1.5B when | 144 | 1728 |

72 of 72 labels agree in the blind audit. The lead saw the task, the name to grade against and the answer. The key was generated after the [labels](audit/audit.labels.txt) were published.

Two [independent implementations](../../reviews/2026-12-25-gemini-e27-second.md) agreed on 13,562 entries. [Comparison](compare.txt).

## Limits

- A description can change length, syntax, familiarity and tokenisation together. "Favourite" may suggest "like best". Even within a family there may be clues in the modifiers. One description per fact cannot separate these.
- A positive difference in claim 3 means more right pairs than reverse ones. Always copying or always giving the stored name scores zero on that difference. Half is no chance baseline. We cannot tell which cues were used or whether a recognised description was ignored.
- The other facts in *match* and another form of the right sentence came together. In 1.5B plain training also practised ignoring helpers and news about Mark. The 3B training did not. The group of the family partner differs from C and may give clues. *Read* and *text* put the old name in a different place from a stored one.

None of the following conclusions is warranted.

- That the models understand a paraphrase or that a failure proves dependence on verbatim matching.
- That no direction means equality or that excluding ten points excludes any loss.
- That a difference between the two models is caused by size, or between the two kinds of partner by topic alone.
- That an answer shows a persistent correction of memory, or that a result transfers to other questions, facts, descriptions, models, languages, ranks, multipliers, learning rates or real users.

## Forecasts

Here *a* means 3B and *b* means 1.5B. W' and F' are the right-pair rates with descriptions in different and same families, called Ww and Fw in the supplement. R' is the reverse rate for F'. In *words-own*, a description gives the new name of the fact being asked about.

Before any E27 answer. Each triple gives percent probabilities for MORE, FEWER, NO DIRECTION SHOWN, followed where applicable by LOSS OF TEN POINTS OR MORE EXCLUDED, MORE THAN TEN POINTS LOST, SIZE NOT SETTLED. The lead expects many unfamiliar descriptions to bring out the stored answer even in *words-own*. That would hurt both pair scores and could still leave a small surplus of right pairs over reverses.

| Claim | Codex (GPT-6.3 Astra) | Gemini 4 Neon XHigh |
|---|---|---|
| 1a | 1, 96, 3 / 6, 82, 12 | 1, 95, 4 / 2, 84, 14 |
| 1b | 1, 97, 2 / 3, 88, 9 | 0, 98, 2 / 1, 93, 6 |
| 2a | 34, 15, 51 | 68, 6, 26 |
| 2b | 20, 22, 58 | 42, 15, 43 |
| 3a | 88, 1, 11 | 90, 1, 9 |
| 3b | 62, 3, 35 | 78, 2, 20 |
| 4a | 2, 85, 13 / 16, 59, 25 | 0, 97, 3 / 1, 90, 9 |
| 4b | 2, 91, 7 / 9, 70, 21 | 0, 99, 1 / 0, 96, 4 |

| Size and expected percent | Codex | Gemini |
|---|---|---|
| 3B, match W', F', R', helper (stored answer, main rule) | 47, 33, 5, 37 | 56, 44, 7, 52 |
| 3B, W', F' in when / text / read | 39, 27 / 63, 48 / 39, 28 | 42, 34 / 68, 62 / 60, 52 |
| 1.5B, match W', F', R', helper | 32, 21, 7, 77 | 42, 30, 10, 84 |
| 1.5B, W', F' in when / text / read | 29, 21 / 47, 32 / 28, 17 | 36, 28 / 48, 42 / 46, 38 |

Compare the triples with the verdicts above. The helper forecasts can be checked in the [single lists](details.md#single-lists).

## Files and reproduction

The [guide](../../docs/check.md) gives the commands. [Registration](../../cards/E27.json) · [Raw answers](raw.tar.xz) · [Blind audit](audit) · [Program 1](descriptions.json) · [Program 2](second.json) · [Run logs](log)
