# Codex writes the second program of E15 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got draft 2 of the card, the cards of E07, E11 and E12, the definitions of E01, its own second programs of earlier experiments, the published answers of E12 and invented answers of the new arms, but not our program for E15. It wrote [`second/broad.py`](../second/broad.py) and was also asked what the card leaves open, what is wrong in it, and what it expects. No adapter of the card existed.

Its message is unchanged except for the level of headings and one link.

## Its message

Implemented `second/broad.py`. The earlier programs are unchanged, and no temporary files remain.

The full example passed all 84,144 published E12 comparisons and 3,306 independent numerical checks. Boundary tests, zero-width intervals, recall failures, malformed inputs and an omitted rate also passed. Python 3.12 was unavailable, so I ran the program on 3.14 and checked its syntax against the 3.12 grammar.

### 1. Decisions where the card left room

- An omitted rate excludes its historical E12 arms too. Untrained and written remain.
- The CLI requires all twelve numbered lines. `decide()` accepts two or more matching lines.
- H, K and P contain group C quantities. The individual arms retain group A quantities, including `A, unpractised: ...`, because the exclusion specifies names beginning with `unpractised: `.
- The mixed-answer comparison receives the same verdict wording and confidence level as question 2, without supplementary findings.
- I use E12's kind identifiers and ordering, including `outdated`.
- Recall has an exact 95% cutoff. The inclusive tolerance applies to interval endpoints, including log odds and the gain indication.

### 2. Mistakes and misleading wording

| Sentence from E15 | Shortest repair |
|---|---|
| “Every kind is practised in one arm and left out in the other.” | “Each of the six new kinds is practised in one arm and left out in the other.” |
| “Apart from ‘now’, no word gives a left-out kind away.” | “Apart from ‘now’, no distinguishing word consistently signals the answer in the other arm’s practice news.” |
| “None of them stands in the practice of the arm for which this kind is left out.” | Replace “practice” with “practice news”. The system prompt itself contains “know”, which distinguishes wish. |
| “Six of them get a new sentence: each kind once as an earlier turn and once as a note.” | “Six on each side get a new sentence.” Otherwise the count suggests 144 replacements instead of 288. |
| “Which ones is drawn from the number of the line.” | “The line number determines which examples are selected.” |
| “Conflict (practice without such look-alikes)” | “Conflict (without deliberately added look-alikes)”. E12 records twelve incidental ones. |
| “After the first message of a pair X is right, after the second the stored name.” | Add “For C”. Group A has no stored name to recover. |
| “Whoever knows the words that end or open these sentences solves all pairs.” | “Fixed rules about words and their order can solve all pairs.” The *whose* twins contain identical words. |
| “Registration of the questions, `E15.json`, with the checksums of the 48 adapters.” | “With the checksums of all adapters of complete rates.” This accommodates the missing-rate rule. |

I found no numerical error in the reported historical means, spreads, critical value or power figures.

### 3. My forecasts

I expect stronger training to favour the particular wording practised. Guard's poor performance on plan and outdated, despite excellent old-kind performance, makes me cautious about transfer. I expect K to rise substantially at the higher rate while H may fall slightly.

**Right minus reversed pairs, percent**

| | 5e-5 | 2e-4 |
|---|---:|---:|
| H | 34 | 30 |
| K | 55 | 69 |
| P(broad) | 70 | 91 |

**Chance of each verdict**

| Chance of | 5e-5 | 2e-4 |
|---|---:|---:|
| 1. BROAD PRACTICE MORE OFTEN | 57% | 67% |
| 1. GUARD MORE OFTEN | 2% | 1% |
| 2. BROAD PRACTICE MORE OFTEN | 12% | 10% |
| 2. WRITTEN FACTS MORE OFTEN | 21% | 34% |
| 3. ABOVE HALF | 2% | 3% |
| 3. BELOW HALF | 80% | 77% |
| 4. MORE IN THE PRACTISED KINDS | 88% | 96% |
| 5. LESS THAN TEN POINTS LOST | 22% | 43% |
| 5. MORE THAN TEN POINTS LOST | 17% | 9% |

These are my forecasts for the actual experiment. The invented example answers served only to validate the program.

## The lead's answers

All nine remarks were right, and each led to a change of the wording in the card. The words that the page repeats were changed there, too. No question, rule, limit or forecast changed.

| Remark | What the card says now |
|---|---|
| every kind | "Each of the six new kinds", because both arms practise the two old ones |
| no word gives a kind away | "no word that tells a left-out pair apart had a steady meaning in the practice". So "is", which stands on both sides of all pairs of the other arm, no longer contradicts the heading |
| practice | "practice news" |
| six of them | "On each side six of them" |
| which ones | "The number of the line decides which ones." |
| conflict | "without look-alikes put in on purpose", with the twelve that E12 names |
| the stored name | "which only the facts of C have" |
| whoever knows the words | "Fixed rules about words and their order can solve all pairs." |
| the checksums of the 48 adapters | the case of a missing rate is named |

## After the review by Gemini

Gemini's points changed the card in some more places, see [its review](2026-12-24-e15.md). The second programmer got the new text and was told which passages matter to the program and in which form the two kinds that are left out together are written. It had still not seen our program. Its message, unchanged:

> Updated only `second/broad.py`. Added the prescribed pair omissions for questions 1–4 and single-kind omissions for question 3, using the half threshold and no log odds. Preserved the lead’s filter.
>
> All targeted tests passed, including both directions, mixed answers at 99.5%, and NOT MEASURABLE. No extra files remain.
>
> No contradictions found. One minor clarification in “Exact rules” would help. Replace “the other five” with “the remaining five or four kinds, respectively.”

The sentence in "Exact rules" was changed as it proposes.

## The two programs

**What was changed in its program by the lead:** one line. The order said that the numbers whose name *begins* with "unpractised: " are left out for the new arms, so its program kept the same means for the facts of A. The card gives no mean over all six new kinds for one new arm, so these are left out, too.

**Comparison of both programs** on the invented example, twelve lines, both arms and both rates, beside the published answers of E12: first version 1,512 entries on one side only (these means) and no number different; final version 0 different. A test (`tests/test_second_broad.py`) repeats this, also with a missing rate, and lets both programs decide 300 invented studies, many of them exactly on a limit.
