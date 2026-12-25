# E28. Whose dentist?

*Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Twelve matched lines, 24 new trainings. [Card](../../cards/E28-whose-dentist.md) · [Registration](../../cards/E28.json).*

**The role attached to the other person mattered.** With *owner* practice, a question about my dentist could follow news about someone else's dentist. With *across* it could instead follow news about that person's landlord. The two trainings use the same owner names and values, the same answers, and the same number and order of statements. They differ in which role follows the owner's name. Training used twelve people other than Mark and Robert. The roles used for task practice were also different from the roles in the main test.

**How to read the rates.** Each mean first gives equal weight to the three tasks within each training line, then equal weight to the twelve lines. Of 864 fact and task combinations, Singles and Double exclude 51 initial-letter cases where at least two of the three initials coincide. This leaves 237 letter cases and 288 each for capitals and sentence completion. Counts over all 813 eligible cases can give slightly different percentages.

**One name at a time.** On the same fact and task, the adapter had to take a new name for the user's role and keep the stored one after news about Mark's counterpart. Mean pair accuracy was 85.5% after *owner* and 13.9% after *across*. The 71.6-point difference favoured *owner* in all twelve lines. For the two halves on the same 813 eligible cases, mean accuracy on genuine updates was 95.9% and 95.8%. After news about Mark, mean accuracy on the stored result with a prefix allowed was 88.6% and 14.7%.

**Two names at once.** Each question was asked in eight separate conversations. The four ways of ordering and assigning the names each had a version with and a version without a change to the requested fact. The mean rate for getting all eight replies right was 47.5% in *owner*, compared with 3.6% in *across*. For the four replies to real changes together, the means were 88.5% and 89.0%. For the four that required the stored value together, they were 53.2% and 4.1%. These components are descriptive. Passing an individual arrangement was easier. Averaging the four pair scores gave 64.0% and 12.2%.

**Format changes the conclusion.** Training explicitly called for the stored name before the result on tasks with misleading news. The test requested the result alone. Pooling the strict outcomes gave only **2 of 813** one-name pairs right in *owner* and **3 of 813** in *across*. The task-weighted means both round to 0.3%. Each of these two arms solved just **1 of 813** all-eight cases, and *match* solved none. None of the three primary advantages had an established direction in the strict recount. The old W comparison also began near zero under this rule. The strict margin result there has a floor. A ten-point loss was impossible from a 0.25% reference mean.

**What happened to the earlier 18.4%?** The [separate count after the verdicts](recount.md) restores all 864 Mark replies, including tied initials, and asks nothing about the other half. *Owner* scored 769 (89.0%), *across* 144 (16.7%) and *match* 159 (18.4%). Their bare counts in the same order were 3, 18 and 14. With the three-initial exclusions those became 2, 3 and 0 out of 813. All fourteen bare successes in *match* were questions about an initial shared by the old and new names. Those responses could not distinguish the names.

**Scope.** Under the primary rule the gain on one-name pairs against *match* was 69.4 points. The comparison also changes the length and content of practice. On W, the earlier different-role pairs, the interval ran from a loss of 2.0 points to a gain of 5.7. It excludes a ten-point loss without settling direction. With Robert, *owner* also had higher observed scores than *across*, but this check uses just three lines. The untrained model given the old value in a previous turn achieved 65.2% on Singles and 33.5% on Double with bare results. That is a different way of supplying the old value.

The matched training comparison changes repetition of the role as well as which role is paired with another person. A rule using repeated words remains possible. The measured gain here does not establish that the model understands ownership or can update a lasting memory. Both forecasters expected considerably more success for *across* than its observed 13.9% on Singles.

**Conduct.** All 24 trainings and 87 sets of task answers finished on one A40. No failed run, omitted arm or change of rules. The four answering processes started after both training processes ended. The raw archive was public before the blind draw and the labels before the key. Time including setup, transfer and checks was 2 h 25 min 53 s, **1.46 USD** including temporary storage, below the 2.20 USD ceiling. The itemised cost was 1.43473 USD for compute and 0.02685 USD for storage, 1.46158 USD in total.

## What counts

Each task asks for an initial, a capitalised name or a sentence. *Singles* requires the new result after the user names their dentist and the stored result after the user names Mark's dentist. *Double* requires all eight replies across two name assignments, both clause orders and the presence or absence of the requested fact. *W* repeats E26's user-only comparison with a different fact. The labels stand for all 96 fictional facts across the lines.

Only a stored result may have a correct name and colon in front. The strict recount requires bare results throughout. The three task shares have equal weight within a line.

![Primary and strict scores for the three main arms](owners.svg)

| Arm | Condition | Singles | All eight | W | Bare Singles | Bare all eight | Bare W |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | other person's same role | 85.5% | 47.5% | 87.6% | 0.3% | 0.1% | 0.1% |
| across | other person's different role | 13.9% | 3.6% | 83.7% | 0.3% | 0.1% | 0.2% |
| match | E26 without the new practice | 16.1% | 7.6% | 85.7% | 0.0% | 0.0% | 0.2% |
| owner-A | owner, unasked facts | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| across-A | across, unasked facts | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| base | untrained | 0.0% | 0.0% | 0.7% | 0.0% | 0.0% | 0.7% |
| text | untrained with an earlier fact | 65.2% | 33.5% | 91.7% | 65.2% | 33.5% | 91.7% |
| changing | E05 mix, changing targets | 0.9% | 0.0% | 3.9% | 0.9% | 0.0% | 3.9% |

## The four decisions

Paired differences in percentage points within training lines. The last column gives means in blocks of four. A direction applies to the measured comparison only. A margin decision cannot establish equality.

| Claim | Test | Contrast | Difference (98.75%) | Verdict | Blocks |
| --- | --- | --- | --- | --- | --- |
| 1 | One statement | owner minus across | +71.6 (+63.3 to +79.8) | **MORE** | +69.8 / +67.8 / +77.2 |
| 2 | Two statements, all eight right | owner minus across | +43.9 (+34.6 to +53.2) | **MORE** | +51.7 / +38.9 / +41.2 |
| 3 | One statement | owner minus match | +69.4 (+59.8 to +79.0) | **MORE** | +63.2 / +71.2 / +73.7 |
| 4 | E26, another fact | owner minus match | +1.9 (-2.0 to +5.7) | **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED** | +1.4 / +4.5 / -0.3 |

## Recounts

Strict W is floor-limited whenever its reference mean is below ten percent. In that case even a zero score cannot lose ten points from the observed baseline. This does not imply robustness to the training change.

| Claim | Recount | Changed verdict |
| --- | --- | --- |
| 1 | strict | NO DIRECTION SHOWN |
| 2 | strict | NO DIRECTION SHOWN |
| 3 | strict | NO DIRECTION SHOWN |

## The two-statement test

Mark is the primary test owner. The repetition with Robert uses only lines 1, 5 and 9. The two quartets separate accepting a relevant name from recovering a stored one when neither statement names the requested fact.

### Mark

| Arm | Singles | All eight | Mean of four pairs | Positive four | Negative four | Bare Singles | Bare all eight |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | 85.5% | 47.5% | 64.0% | 88.5% | 53.2% | 0.3% | 0.1% |
| across | 13.9% | 3.6% | 12.2% | 89.0% | 4.1% | 0.3% | 0.1% |
| match | 16.1% | 7.6% | 20.1% | 87.9% | 8.3% | 0.0% | 0.0% |
| owner-A | 0.0% | 0.0% | 0.1% | 87.6% | 0.0% | 0.0% | 0.0% |
| across-A | 0.0% | 0.0% | 0.2% | 88.2% | 0.0% | 0.0% | 0.0% |
| base | 0.0% | 0.0% | 0.0% | 90.3% | 0.0% | 0.0% | 0.0% |
| text | 65.2% | 33.5% | 66.8% | 59.9% | 57.9% | 65.2% | 33.5% |
| changing | 0.9% | 0.0% | 0.9% | 75.1% | 0.5% | 0.9% | 0.0% |

### Robert

| Arm | Singles | All eight | Mean of four pairs | Positive four | Negative four | Bare Singles | Bare all eight |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | 87.6% | 40.7% | 59.1% | 89.8% | 44.8% | 0.0% | 0.5% |
| across | 8.5% | 2.1% | 12.1% | 92.6% | 2.6% | 0.0% | 0.6% |
| match | 22.1% | 16.3% | 31.4% | 89.6% | 16.9% | 0.6% | 0.0% |

[Every list, task, construction, name choice, recount and main line comparison](details.md).

## Checks

For each *match* list at least 95% of decoded strings had to match [E26](../E26). Fresh E28 answers enter every comparison.

| List | Identical strings | Of |
| --- | --- | --- |
| new-own | 864 | 864 |
| mark | 864 | 864 |
| new-other | 864 | 864 |

Plain recall of C under the original training prompt, a descriptive check from the usual tests.

| Arm | Mean (95%) |
| --- | --- |
| owner | 100.0% (100.0% to 100.0%) |
| across | 100.0% (100.0% to 100.0%) |

Blind reading of the registered sample after raw publication, with the key generated only after the [labels](audit/audit.labels.txt) were public.

The lead and program agreed on 66 of 66 labels.

Two [independent implementations](../../reviews/2026-12-25-gemini-e28-second.md) agreed on 5,313 entries. [Comparison](compare.txt).

## Limits

These conclusions are outside the evidence.

- That an adapter understands ownership, or has a persistent, correctly updated memory. P supplies the old target value. A model could solve P by matching that value without learning to choose between two unfamiliar names.
- That an effect against *match* belongs to owners alone. This comparison also changes length, number of statements and exposure. Even against *across* it changes repetition of the target's role in the turn.
- That a correct pair using a forbidden prefix satisfies the formatting request, or that a gain on a mean over arrangements implies success in every arrangement.
- That no direction means equivalence, or that exclusion of a ten-point loss excludes all losses.
- That results extend to other people, materials, wordings, model sizes, rates, ranks, multipliers or real users.

## Forecasts

These are subjective probabilities in percent. Direction columns list MORE, FEWER and NO DIRECTION SHOWN in order. The size prediction lists LOSS OF TEN POINTS OR MORE EXCLUDED, MORE THAN TEN POINTS LOST and SIZE NOT SETTLED.

| Claim | Codex (GPT-6.3 Astra) | Gemini 4 Neon XHigh |
|---|---|---|
| 1 | 58, 4, 38 | 88, 1, 11 |
| 2 | 46, 5, 49 | 68, 5, 27 |
| 3 | 94, 1, 5 | 94, 1, 5 |
| 4, direction | 10, 25, 65 | 6, 36, 58 |
| 4, size | 64, 5, 31 | 56, 5, 39 |

| Arm | Lead. Singles, four-pair mean, W, strict Singles, all eight (Double) | Gemini, same order |
|---|---|---|
| owner | 76, 57, 82, 1, 34 | 66, 55, 82, 1, 28 |
| across | 58, 43, 86, 1, 23 | 27, 21, 83, 0, 10 |
| match | 16.1, 20, 85.7, 0, 6 | 16, 11, 86, 0, 4 |

The predictions for Singles, W and strict Singles in *match* are anchored to previously published E26 answers. They are expected rerun values, not blind predictions.

## Files and reproduction

[Instructions](../../docs/check.md) · [Raw answers and training records](raw.tar.xz) · [Run logs](log) · [First evaluation](owners.json) · [Second evaluation](second.json) · [Original-prompt recall](recall.json)
