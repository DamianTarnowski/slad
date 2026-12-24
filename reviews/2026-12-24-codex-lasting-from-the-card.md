# Codex writes the second program of E16 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got the draft of the card, the cards of E07, E10 and E11, the definitions of E01, its own second programs of earlier experiments, the lines of the study and invented answers. It did not get the lead's programs for E16. It wrote [`second/lasting.py`](../second/lasting.py).

Its messages are unchanged except for headings and one link.

## Its message

Implemented `second/lasting.py`. No earlier program was changed.

The full example passed the E11 publication checks. An independent calculation matched **4,659 numerical values**. I also tested the decision boundaries, missing ways, malformed answers, publication mismatches and recalled-fact subsets.

The longest line is 142 characters. Python 3.12 was unavailable, so I ran the program under 3.14.2 and verified its 3.12 grammar. All temporary files were removed. One empty directory, `tmpnyy5g2xc`, remains because Windows denied deletion and the approval request failed.

**1. Decisions where the card left room**

- Recall of L for the 95% condition is the share of correct **answers** across both plain questions. Membership in the recalled subset requires both answers to be correct.
- Each surviving line has equal weight in the recalled-fact calculation, regardless of how many facts survive within it.
- A zero-width interval counts as it stands. The inclusive tolerance of 0.000000001 applies when deciding its direction. Reported endpoints retain their calculated values.
- An omitted way removes only the comparisons that require it. Both rate entries remain present, even if empty.
- I reconstructed the original A numbers for the E11 check by averaging A2 and L, which contain twelve facts each.
- The published-number check covers all 42 applicable trio measures and 19 other measures per first training and line.

**2. Card findings and shortest repairs**

| Sentence or wording | Problem and shortest repair |
|---|---|
| “Without practice … it was 3 and 16%.” | The published means are 2.778% and 15.451%. Round directly to **3 and 15%**, or use 2.8 and 15.5%. |
| “T of C spread by 12 points over the lines in guard at both rates.” | Sample standard deviations are 12.15 and 12.51 points. Write **12.2 and 12.5 points**. |
| “19 in 77%.” | With an SD of 15, 19 points gives approximately 78.3% power. Write **18.75 in 77%** or **19 in 78%**. |
| “A new decline of the rate to zero.” | E01's schedule reaches zero one update after the last training update. Specify the exact later schedule and its last nonzero rate. |
| “The trio of a forgotten fact cannot be right.” | This is false under the operational definition. A model can fail a plain question and retrieve the stored name in context. Replace with **“Forgetting may lower the share of right trios.”** |
| “Does the skill last” and “more than half of the gain still there” | Q1 measures performance against a fixed historical midpoint. If control improves after the write, guard may pass while retaining little comparative advantage. Say **“Guard remains above the original midpoint”** and show the change in the guard–control gap beside it. |
| “Do facts … profit from the practice that came before them?” | Q2 compares complete first-training regimes. The card correctly acknowledges this later. Use **“Do later facts fare better after guard than after control?”** |
| “If … [the write] names less than 95% of the facts L” | The exact rule counts answers, whereas this wording suggests facts recalled twice. Replace “facts L” with **“plain answers about L.”** |
| “The share of L that is named without news” in the trial | The trial pools bare and again, and tests only guard starts. A strong way can conceal a weak one. State explicitly that this is a pooled feasibility screen and publish the four individual shares. |
| “The same number is computed once more among the recalled facts only” | A line with one surviving fact weighs as much as a line with 24. Add **the surviving fact count per line** alongside the interval. |
| “The chance of at least one false claim … is at most 5%” | The qualification about normal independent draws matters substantially. E01 rotates the same slots through groups in blocks of four, and E16 reuses known baselines. Call this **nominal familywise coverage under the stated assumptions**. |
| “Is it the same machine?” | Identical answers establish reproducibility on those inputs, not machine identity. Change to **“Does the starting adapter reproduce the published answers?”** |
| “Nobody opens an answer of lines 1 to 12 before the last training has ended.” | Earlier answers are already published, and starting answers are checked during the trial and run. Specify **“Nobody inspects a new post-write answer of lines 1 to 12…”** |

The most consequential issue is **Q1's interpretation**. For example, with guard initially at 80% and control at 20%, guard falling to 55% while control rises to 55% passes the midpoint criterion at zero interval width. The entire comparative advantage has disappeared. I kept the registered calculation unchanged.

I independently checked the critical value and the four principal power estimates. They agree with the card.

**3. My forecasts**

These are my forecasts for the actual experiment, conditional on completing the respective rate. The supplied invented runs are test fixtures and provide no experimental evidence.

| Chance of | 5e-5 | 2e-4 |
|---|---:|---:|
| L stored in 95% or more in all four ways | 94% | 89% |
| 1. MORE THAN HALF LASTS | 68% | 29% |
| 1. LESS THAN HALF LASTS | 6% | 32% |
| 2. WITH EARLIER PRACTICE MORE OFTEN | 80% | 62% |
| 3. WITH FURTHER PRACTICE MORE OFTEN | 43% | 67% |
| 4. WITH FURTHER PRACTICE MORE OFTEN | 58% | 76% |
| 5. WITH LATE PRACTICE MORE OFTEN | 72% | 79% |

| Expected, % | 5e-5 | 2e-4 |
|---|---:|---:|
| recall of C after guard→bare | 97 | 84 |
| T of C: guard→bare, guard→again, control→bare, control→again | 54, 65, 4, 29 | 47, 69, 11, 42 |
| T of L: the same four | 42, 63, 4, 34 | 39, 73, 12, 51 |

I expect the higher rate to make the later write more disruptive to earlier facts and more responsive to renewed practice. My largest uncertainty is whether the later bare training damages the learned response to news even when plain recall remains high.

## The lead's answers

All thirteen remarks were right, and each led to a change in the card. The most important one is the last sentence of its section 2: a share of right trios above the old middle says nothing about the lead if control has caught up. Gemini had found the same. Question 1 now asks for the lead itself.

| Remark | What the card says now |
|---|---|
| 3 and 16% | 3 and 15%. The same slip (15.45, rounded twice) stood in the README and in the remarks of E11 and is corrected there, too. |
| 12 points | 12.2 and 12.5 points |
| 77% | 78% |
| decline to zero | the course of the rate in words, with its end one step after the last |
| the trio of a forgotten fact | "that lowers the share of right trios" |
| question 1 | the lead after the bare write in both ways against half of the lead before; the first form stands beside it |
| question 2 | "fare better in an adapter that practised before" |
| 95% of the facts L | "of the plain answers about L" |
| the trial | the four shares are published, and the rule names their mean |
| recalled facts | their number stands beside the interval |
| at most 5% | "a nominal level under that assumption" |
| the same machine | "Does the adapter answer as published?" |
| nobody opens an answer | "an answer that lines 1 to 12 give after a later write" |

## After both reviews

The second programmer got the changed card and was told which passages matter to the program. Its answer:

> Updated `second/lasting.py`. Only that file changed. I have not seen the lead’s program.
>
> **Verification**
>
> An independent recount from the raw example answers reproduced question 1, including its 99.5% intervals.
>
> | Rate | Difference, percentage points | 99.5% interval | Example verdict |
> |---|---:|---:|---|
> | 5e-5 | +9.115 | +0.431 to +17.798 | MORE THAN HALF LASTS |
> | 2e-4 | +1.736 | −12.877 to +16.349 | HALF NOT DECIDED |
>
> At 5e-5, 256 recalled facts across twelve lines gave an interval crossing zero. The qualification is correctly triggered.
>
> Both dropped-rate tests passed with the omitted inputs unavailable. The retained rate was unchanged throughout. Individual omissions, the exact 95% boundary, recalled-fact counts and expanded E11 checks also passed. Temporary outputs were removed.
>
> The additional Gemini review was unavailable because the sandbox blocked access and the approval request failed.
>
> **Remaining card repairs**
>
> - **Two programs.** “At both rates” contradicts dropping a rate. Replace with “at every registered rate.”
> - **Registration.** Replace “48 adapters” with “24 adapters per registered rate.”
> - **Trial.** Specify “both plain questions, q1 and q2” instead of “the plain question.”
> - **Trial versus main run.** Explicitly say that the trial pools four shares, whereas the main condition must pass separately for each later way used by the question.
> - **Examples.** “In a new wording” is misleading. All 1,728 later D examples in the fixture use wordings already encountered in the first training. Write “in a wording not yet used for that fact in this later write.”
> - **Audit.** Register the seed and sampling order.
> - **Budget.** Specify what happens if 2e-4 fails calibration and the projected cost also requires dropping 5e-5.
>
> The revised question 1 formula, critical value, baseline differences and power figures check out.
>
> **My forecasts**
>
> Conditional on the rate being registered, including the possibility of NOT MEASURABLE.
>
> | Chance of | 5e-5 | 2e-4 |
> |---|---:|---:|
> | MORE THAN HALF LASTS | **55%** | **30%** |
> | LESS THAN HALF LASTS | **12%** | **32%** |
>
> I expect the higher rate to overwrite more of the earlier behaviour. The remaining probability covers HALF NOT DECIDED and NOT MEASURABLE. These are forecasts for the actual experiment, independent of the example verdicts.

All seven remarks were taken over: the registered rates instead of both, 24 adapters per rate, both plain questions, the difference between the coarse look in the trial and the condition in the run, the wordings, the draw of the audit (its seed and order stand in `slad/later.py`, whose checksum is registered), and what happens if no rate is left.

The two programs were then laid side by side on the lines of the study with invented answers, and on 400 invented studies (`tests/test_second_lasting.py`): the same verdicts and numbers.
