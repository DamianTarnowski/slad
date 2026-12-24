# Codex writes the second program of E17 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got the draft of the card, the cards it refers to, the program that deals out the system prompts, its own second programs of earlier experiments and invented answers. It did not get the lead's programs for the evaluation. It wrote [`second/prompts.py`](../second/prompts.py).

Its message is unchanged except for headings and one link. The numbers in it that come from the example are invented.

## Its message

Implemented `second/prompts.py`. It is 316 lines long, with a maximum line length of 154 characters. No existing files were changed, and all temporary files have been removed.

The full example passed. A separate calculation reproduced 1,427 numbers, including all five verdict intervals. Another 1,748 comparisons against E13 passed. I tested the decision boundaries, zero-width intervals, missing recall, all 16 combinations of available ways, missing and duplicate answers, and publication mismatches.

Python 3.12 was unavailable on this machine. I ran the tests on Python 3.14 and successfully checked the source against the Python 3.12 grammar.

### 1. Decisions where the card left room

- **Among recalled facts.** For the descriptive tables, *left out* is the arithmetic mean of four prompt-specific conditional shares. If one is undefined, the line has no such mean. For questions 3 and 5, I pooled the jointly recalled pairs within each line, exactly as specified.
- **Missing descriptive numbers.** I omitted an interval whenever any of its twelve line values was missing, including paired differences.
- **Cut answers.** Following E13, a cut answer containing no known name qualifies for the optimistic recount. An answer containing a wrong known name does not.
- **Published checks.** I checked eight numbers per guard line and two per fixed line. For fixed, R means C and D together.
- **Annotations.** A recount changing an undecided verdict triggers the corresponding multiple-name or cut warning. The leave-one-out warning requires an original directional verdict.
- **First list.** I evaluated natural wording separately from the principal tables. I ignored unrelated 3B questions entirely, including duplicate unrelated IDs.
- **Ties.** I retained the calculated interval endpoints and applied the inclusive \(10^{-9}\) tolerance when deciding their direction.

### 2. Card and design review

In descending order of importance.

#### 1. The stated error guarantee needs a stronger qualification

**Sentence:** “So the chance of at least one false claim among the five is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines.”

E01 deliberately balances group assignments within blocks of four lines. I verified this for all 288 slot-block combinations in the supplied data. The twelve lines are consequently not independently randomized in every respect. The same lines also supplied the observations that motivated E17.

**Repair:** Call 5% the nominal familywise level under the independent-normal approximation. State that the blocked assignments and reuse of E13 lines prevent an unconditional guarantee. Report the three block means as a sensitivity check.

#### 2. The verdicts cannot establish that prompt dependence decreased

**Sentence:** “Does training under many system prompts free the stored facts and the practised skill from the prompt?”

Questions 1 and 3 establish improvement under the four prompts. Improvement could also occur equally under the old prompt, leaving prompt dependence unchanged. Question 5 addresses part of this problem for skill, but there is no corresponding verdict for recall.

**Repair:** Explicitly report the paired interaction

\[
(\text{many}_{left}-\text{many}_{old})
-
(\text{one}_{left}-\text{one}_{old}).
\]

The requested output already contains this number. Describe it alongside questions 1 and 3.

#### 3. “Held back by recall” implies causation that the recount cannot establish

**Sentence:** “If the sentence changes, the page adds these words with the share of recalled facts of C.”

Awarding every forgotten fact two successful trios is an optimistic bound. It assumes perfect performance after recall is restored. The news itself can change retrieval, so plain recall is an imperfect indicator of whether the stored name was accessible.

**Repair:** Replace the annotation with “The verdict changes if every unrecalled fact receives full credit.”

Likewise, jointly recalled facts are a selected subset. Their comparison is descriptive and cannot isolate a causal effect on skill.

#### 4. The technical trial contradicts its introduction

**Sentence:** “Technical trial on a rented card. No verdict depends on it.”

The 95% condition determines whether a training happens. The cost condition determines whether 3B happens. Both affect which verdicts exist.

**Repair:** “The trial determines eligibility and cost. Its observations never enter a verdict interval.”

Also specify that the calibration numerator uses class *old* if strict recall is intended. “Hold the stored name” could mean the lenient count. With 96 answers, the strict passing threshold is 92 correct answers.

#### 5. The asking trial requests questions that do not exist

**Sentence:** “These four adapters answer the questions of both lists about facts of group A only.”

The second list contains exclusively C and D. The 3B first list is selected by batches containing C/D plain questions and has no guaranteed number of A questions.

**Repair:** Define a separate calibration-only list for A, covering all five prompts and containing at least 20 eligible questions per adapter. Register its construction and sampling seed.

#### 6. The training generator does not enforce every advertised balance

**Sentence:** “Over a line each prompt has 72 practice examples, 31 to 41 of them with the answer in the news.”

I read `slad/build_prompts.py`. Its graph-halving construction correctly enforces the batch and eight-example-set assignments. Given the stated E11 input structure, it also enforces the C wording combinations, B exposure periods, D practice totals and presence of both kinds of practice under each prompt.

The 31–41 range is different. The generator minimizes a sum of squared deviations over 100 draws. It has no explicit range check. Its objective also balances subdivisions of the news rather than directly bounding the total positive count.

I exercised its drawing functions on a constructed 5,184-example schedule. The selected draw had 34–38 positive examples per prompt. Other valid draws reached 42. The actual old training files are absent from this folder, so I could not verify the twelve registered draws themselves.

**Repair:** Assert the 31–41 range for every generated line before registration. Also assert that fixed and guard rows agree in step and slot before applying the common assignment by position.

#### 7. The explanation of group D is too broad

**Sentence:** “D has practised with news in both arms, so it stands beside the verdicts only.”

This is true of guard and guard-many. Neither fixed arm practised with news, and D contributes directly to verdicts 1 and 2.

**Repair:** “In 1.5B, D practised with news in both arms and is excluded from T verdicts. In 3B, R includes C and D.”

#### 8. The price discussion overstates how often smaller losses go unseen

**Sentence:** “A smaller price will mostly stay NO DIFFERENCE SHOWN.”

Under the card’s own 18-point standard deviation assumption, a 20-point loss has approximately 75% power. Even a loss somewhat below 21 points is more likely to be detected than missed.

**Repair:** “Losses below 21 points have less than 80% power under this assumption. Small losses can easily go undetected.”

#### 9. The description of the principal wording contradicts the additional analysis

**Sentence:** “Of the two kinds of words there only those of E07.”

The first list also evaluates E13’s natural wording.

**Repair:** “The five verdicts use the wording of E07. The first list additionally reports E13’s natural wording under old and free.”

#### 10. The exposure statement omits B

**Sentence:** “But of the 96 examples of a fact only 12 stand under the old prompt in the new arms, 96 in the old ones.”

B has 24 examples, of which three use the old prompt in the new arms.

**Repair:** Insert “of C or D” after “a fact”.

#### 11. The audit needs a fallback for an absent 1.5B training

**Sentence:** “50 to plain questions about C and D … and 50 of trios of C.”

The card specifies what happens when 3B is absent. If guard-many fails calibration while fixed-many passes, the proposed balanced audit of trios is impossible.

**Repair:** Specify the audit allocation for each possible combination of eligible arms, including the case where only the 3B comparison remains.

#### 12. “Told apart” measures a narrower distinction than its wording suggests

**Sentence:** “The messages are not shown to be told apart better.”

The statistic measures separation in the frequency of class *new*. It can improve while the model increasingly supplies unrelated names. E13 already illustrates the distinction. Under *free*, guard has approximately 75.9 and 66.8 points of separation for helper and friend, despite only 12.2% successful trios.

**Repair:** Call it “separation in taking X” and display the corresponding *old*, *leak* and *refusal* shares beside it.

The card already identifies the confounding between variety, prompt similarity and removal of the brevity instruction. I agree with those restrictions. The missing single-prompt, non-brief training arm is the most useful additional control for a future experiment.

### 3. Independent forecasts

These are my forecasts for the actual experiment. I have not treated the invented example answers as experimental evidence. I expect diverse training to transfer bare-name retrieval more readily than the distinction between genuine and misleading updates.

The other forecasters’ columns remain blank.

| Expected, % | lead | Codex | Gemini |
|---|---|---:|---|
| 3B, R left out: fixed | | 4 | |
| 3B, R left out: fixed-many | | 90 | |
| 3B, R of fixed-many under *free*, *default*, *museum*, *rules* | | 98, 89, 92, 81 | |
| 1.5B, R left out, C and D: guard, guard-many | | 64, 97 | |
| 1.5B, T left out: guard | | 8 | |
| 1.5B, T left out: guard-many | | 46 | |
| 1.5B, T under *old*: guard-many (guard 67.2) | | 60 | |

I interpret the verdict probabilities as conditional on the corresponding comparison being run.

| Chance of, % | lead | Codex | Gemini |
|---|---|---:|---|
| both trainings pass the condition of the trial | | 91 | |
| 1. MANY PROMPTS MORE OFTEN | | 99 | |
| 2. ABOVE NINE IN TEN | | 36 | |
| 2. BELOW NINE IN TEN | | 25 | |
| 3. MANY PROMPTS MORE OFTEN | | 95 | |
| 4. MORE THAN HALF ARRIVES | | 61 | |
| 4. LESS THAN HALF ARRIVES | | 13 | |
| 5. ONE PROMPT MORE OFTEN | | 29 | |
| 5. MANY PROMPTS MORE OFTEN | | 5 | |

## The lead's answers

Its readings in section 1 became text of the card where the card was open: *left out* among recalled facts is the mean of four shares and is missing if one of them is, the pairs for questions 3 and 5 are pooled inside a line, and an end of an interval counts as 0 within the tolerance, while the ends are published as computed. To section 2:

1. **Taken over as wording.** The 5% are called nominal. The card says that the lines are not fully independent, because the groups are dealt out in blocks of four lines, and that the same lines led to this card. Means of the three blocks are not reported. Every line is published.
2. **Taken over.** Beside questions 1 and 3 stands the gain under the left-out prompts minus the gain under *old*, with an interval of 95% and without a verdict. The table of meanings says that more recall under the left-out prompts alone does not show that less hangs on the prompt.
3. **Taken over.** The words are now "It would change if every forgotten fact counted as right". The card says that the facts which both ways recall are a selection, and that their comparison describes and does not say why.
4. **Taken over.** The trial decides which trainings are run and whether the money is enough. Its answers never enter a verdict. The condition counts the class `old`, 92 of 96.
5. **Taken over,** see point 1 of [the other review](2026-12-24-e17.md).
6. **Taken over,** see point 8 there.
7. **Taken over.**
8. **Taken over** in both halves: below 21 points less than 80%, and small losses will mostly go unseen.
9. **Taken over.**
10. **Taken over.**
11. **Taken over.**
12. **Taken over.** The words on the page speak of "how often X is taken" and point to the classes.

One arm more, trained under a single prompt without the order to be brief, would separate variety from the missing order. It is not part of this card and stands there under "What this cannot separate".
