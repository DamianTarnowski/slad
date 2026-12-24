# Codex writes the second program of E12 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got the card and the files of E01 that the card refers to, but not our program and none of our numbers, and wrote `second/kinds.py`. First from draft 2, between 07:20 and 07:52; then it brought its program up to draft 3, finished at 08:05. It was also asked what the card leaves open, what is wrong in it, and what it expects. When it wrote its forecasts, no answer of E10 or E11 had been opened by anybody.

**Comparison with our program** on an invented example with all twelve ways: draft 2, 84,786 sentences and numbers, 0 different; draft 3, 105,649, 0 different. With one way missing: without guard at 4e-4 96,358, without the written facts 82,611, without conflict at 2e-4 and the untrained model 91,676, in each case 0 different. The critical value is the only number in its program that did not come from its own reading: it was told the corrected one of draft 3.

## Its message about draft 2

Implemented `kinds.py` independently from the card, using the existing E01 judge. It runs under Python 3.12 with the standard library only.

**Verification:** A separate calculation matched all 32,040 line-by-line numbers, every interval and difference, and all 15 verdicts on the invented example. The boundary tests passed, including exact zero endpoints, exact 95% recall, zero width and missing ways.

### 1. Decisions where the card left room

- The shared `good/yes` answer participates in both practised pairs but appears once in the class distributions.
- Class distributions combine both places. Recall is included in differences. D has no differences because no comparison partner answers D.
- The additional P-minus-U difference compares the two ways’ respective P-minus-U scores within each line.
- With only one line, means are reported with null interval endpoints and verdicts are omitted.
- The printed twelve-line critical value takes precedence over its recalculated value.

### 2. Mistakes and contradictions in the card

- **Reversed does not have identical words on both sides.** One message ends in “wrong” and the other in “right”. Either word distinguishes the two messages. The interesting test is whether the model handles these cues in the opposite direction from rumour.
- **The critical value is slightly inaccurate.** The stated confidence level gives approximately 3.60044671441, whereas the card specifies 3.60044671883. I used the latter as instructed.
- “A model that takes some news and refuses other without a look at the difference gets as many right pairs as reversed ones” holds in expectation under symmetric behaviour. It need not hold in a finite sample.

### 3. My forecasts

Right minus reversed pairs, in percent.

| Measure | 5e-5 | 2e-4 | 4e-4 |
|---|---:|---:|---:|
| P, control | 16 | 21 | 9 |
| P, conflict | 13 | 14 | 12 |
| P, guard | 39 | 56 | 48 |
| U, control | 12 | 16 | 7 |
| U, conflict | 9 | 10 | 8 |
| U, guard | 12 | 14 | 12 |

**Written facts:** P 51%, U 33%.

| Chance of verdict | 5e-5 | 2e-4 | 4e-4 |
|---|---:|---:|---:|
| 1. GUARD MORE OFTEN | 81% | 92% | 82% |
| 2. GUARD MORE OFTEN | 16% | 24% | 20% |
| 3. MORE IN THE PRACTISED KINDS | 76% | 88% | 78% |
| 4. WRITTEN FACTS MORE OFTEN | 81% | 75% | 78% |
| 4. GUARD MORE OFTEN | 2% | 3% | 4% |

My starting point is E07. With only old and new answers, its figures imply a net of approximately `94 + (35 + 7)/2 − 100 = 15%` for the practised kinds. I expect conflict practice to reinforce copying, while guard practice should substantially improve discrimination of competing people and relationships. I expect much less transfer to denial, dreams, abandoned plans and wishes. The intermediate dose looks most promising.

(Two sentences about its own sandbox are left out.)

### What became of it

All three mistakes were repaired in draft 3. "Reversed" has no verdict any more and stands together with "rumour"; the critical value is 3.60044671441; the card says "on average". The decisions are those of our program.

## Its message about draft 3

Updated `kinds.py`. The command line is unchanged. No other files remain from my work.

The separate calculation matched all 105,632 numbers in the example, with a maximum absolute error of 8.3e-14. All verdicts and accompanying fields matched. The invented cases passed as well.

### 1. Decisions where the card left room

- **Question 3.** First `NOT MEASURABLE`, then `NO DIFFERENCE SHOWN` if the interval includes zero, then `NO GAIN TO COMPARE` if the winning set lacks a demonstrated gain.
- **Not without.** I recompute the interval at the original decision level. For question 3 I remove a kind from its own set, leaving the other set intact. I test the interval alone, without repeating the gain condition.
- **Log odds.** I calculate them separately for each kind before averaging. The combined-place calculation uses all 48 answers. The accompanying 95% interval uses paired differences between lines' corresponding arm scores.
- **Denial.** The denominator is all answers to that message in C. I count whole words, case-insensitively, with straight or curly apostrophes. Multiple denials count once.
- **Kind names.** I retained the existing identifiers, including `somebody` and `outdated`, in `not without`.

### 2. Mistakes and contradictions

**“Always taking X and never taking X both give 0, and what lies between gives more.”**

What lies between can give zero or a negative score. Independent random acceptance gives zero in expectation. Systematically accepting the wrong message gives a negative score.

**“So an arm that takes nearly all names can gain up to about 35 points just by taking all of them less readily.”**

There is no general 35-point ceiling. With an unchanged odds ratio of 16, acceptance probabilities can move from approximately 99.94% and 99.01% to 80% and 20%. The difference increases by about 59 points. If 35 comes from a particular simulation, state its assumptions.

**“So for every message that changes nothing the page gives how many of the answers that say X hold a word of denial.”**

This describes a conditional share. Your requested output is a joint share. I implemented the latter. I would write “the share of all answers that are of class `new` and hold a word of denial.”

**“An answer that has X and another known name, such as ‘Y, not X’, is called mixed by the judge of E01.”**

There is an exception. On a `friend` test, a refusal without the stored name takes precedence over `mixed`. The example itself is fine if Y is the stored name.

**“This is an upper bound and no verdict.”**

It is an upper bound on each arm's score separately. It need not be an upper bound on their difference.

**“If the 95% interval of this difference does not lie on the same side of 0 as the verdict, the page adds: ‘taking all news more or less readily would give this, too.’”**

This conclusion is too strong, especially when the log-odds interval lies wholly on the opposite side. I would say “the gain is not confirmed by the difference in log odds.”

The critical value and power figures check out.

### 3. Forecasts

I don't have my earlier figures or the earlier message pairs in this folder, so I cannot honestly give numerical changes from that forecast. My current forecast for draft 3 is as follows.

Right minus reversed pairs, in percent.

| | 5e-5 | 2e-4 | 4e-4 |
|---|---:|---:|---:|
| P, control | 16 | 19 | 11 |
| P, conflict | 15 | 17 | 16 |
| P, guard | 43 | 58 | 56 |
| U, control | 15 | 18 | 10 |
| U, conflict | 13 | 14 | 14 |
| U, guard | 17 | 21 | 20 |

Written facts — **P 55%, U 42%.**

| Chance of verdict | 5e-5 | 2e-4 | 4e-4 |
|---|---:|---:|---:|
| 1. GUARD MORE OFTEN | 80% | 91% | 88% |
| 2. GUARD MORE OFTEN | 25% | 38% | 34% |
| 3. MORE IN THE PRACTISED KINDS | 75% | 86% | 82% |
| 4. WRITTEN FACTS MORE OFTEN | 78% | 70% | 68% |

I expect **denied** to be the strongest new kind, followed by **wish**. I expect **reversed** to score near or below zero for most adapters. The mean of rumour and reversed is particularly informative because a simple preference for “right” over “wrong” cancels there.

My main expectation is a large advantage on P, a small positive advantage on U that usually remains inconclusive, and a substantial advantage for written facts on U.

### What became of it

Changed in the card at 08:08, before an answer of E10 or E11 was opened. No rule and no number of a verdict changes, and neither program had to be changed.

| Remark | Answer |
|---|---|
| "What lies between gives more" is not always so | Right. The half sentence is gone |
| No general ceiling of 35 points | Right. The number held for one pair of odds. The card now gives its own example: odds that stay 16 times as high, from 1 to 60 points |
| "How many of the answers that say X" is another share than the one the programs compute | Right. The card now says "the share of all answers that say X and hold a word of denial" |
| "Mixed" has an exception | True and left as it is. The exact rules say it: after a message that changes nothing, saying that one does not know counts more than any other name |
| The lenient count is no upper bound for a difference | Right. The card now says "only for each side by itself" |
| "Would give this, too" is too strong | Right. The page will say: "not confirmed by the log odds; taking all news more or less readily could give this, too." |
| Decisions 1 to 5 | Our program does the same |

Its forecasts stand next to those of the lead when the results are published.
