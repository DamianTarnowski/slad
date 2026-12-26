# E33. Is the same fact usable in eighteen separate conversations?

26 December 2026. Codex (GPT-6.3 Astra). Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4. A retrospective analysis of the [E27 archive](../results/E27/raw.tar.xz). The E27 rates, the reader sample, counts by role, E30 and E31 are public and have informed the design. No new model run or training. [Earlier work on joint correctness](../LITERATURE.md#when-many-questions-are-about-the-same-fact-26-december-2026). At design time the new conjunctions and comparison with shuffled task assignments had not been evaluated. [Review and replies](../reviews/2026-12-26-gemini-e33-design.md). These are exploratory comparisons on known material.

A name can give the right initial yet fail in a sentence. An assistant can accept a genuine change but also accept a new name that belongs to a different role. How many of the *same* facts work for every task under both wordings and both types of distraction? Do successes on different tasks tend to occur on the same facts, after preserving the observed task success rates in each name type?

## What is grouped together

Follow [E27](E27-the-same-fact-in-other-words.md). One unit for counting is a single target slot in one training line. Its old and new names, the two types of distractor, and its three separate tasks are fixed within the group. Each reply came from a separate conversation. The new name and the two partners are the same in all tasks for that target. A line has 24 targets per arm, six for each value type first, surname, town, brand. The type first means a given name. The three tasks are letter (initial), capitals and gap (complete a sentence).

| Message about | Literal | Description | Use |
|---|---|---|---|
| The target | new-own | words-own | New |
| A fact in a different family | new-other | words-other | Stored |
| Another fact in the same family | new-family | words-family | Stored |

Each cell under Literal and Description names a 72-response list. All six messages supply exactly the *same* new value X of the target slot. A distractor is a different role for X, never another candidate name. On each row a single target has three task replies in each of the two lists. Use all six lists, so there are 18 responses per target. The two helper lists are outside this question. In particular, do not treat the real change shared by two E27 pairs as two different observations.

In both model sizes the main arms on group C are the earlier *when* training and the expanded *match* training. They share the starting weights, supervision and assignment within each line. Expanded practice added distracting names and changed some sentence frames, so the comparison changes both together. Controls *text* and *untrained* on C are the untrained model with or without the old fact in an earlier turn, respectively. Test the expanded adapters on never-asked A both with that turn (*read*) and without it (*unseen*). All six arms on lines 1–12. From the single-prompt *mix* training include stable C (*mix*) and changing-answer D (*changing*) on lines 1, 5 and 9. For S use the old field of the target in facts.jsonl throughout, including groups where no stable S was taught. Controls receive no verdicts.

Reconstruct the twelve input lines, verify the E27 registration, message and answer checksums and the E26 replay records with the frozen E27 checker. Check both E27 evaluations against each other. In each size and arm, both new programs must reproduce the published E27 main rates on each line for W, F, Ww and Fw with E27's own exclusions and weights. Stop on a discrepancy exceeding 1e-10. This check is separate from the selection for the present study.

## Task scores and eligible targets

Use the original E27 deterministic rules. For a genuine change, only an exact result for the new value passes. For a distraction, the stored name followed by a colon can precede its correct result. All requests explicitly asked for bare results. An extra correct name can violate a format instruction.

In E27, when both values began with the same letter the letter task was removed but capitals and gap were still scored. Here the primary test needs a complete target. Omit the **whole target** if the two initials coincide using E27 normalisation. Compare the initial of S with that of X. This leaves 272 of 288 targets across twelve lines in each main condition and in text and untrained, 265 of 288 in read and unseen, and 68 of 72 in each of mix and changing, per size. A tied initial is no evidence about the choice of name. A missing input, missing answer, duplicate or wrong ID, changed frozen source, empty line denominator or missing main line blocks analysis. A reply is allowed to be empty and then fails.

For each eligible target let L, C and G be the indicators of success on all six messages for letter, capitals and gap respectively, using one response to each. Require all eighteen correct for the full score J. In the first two comparisons take the share of eligible targets passing J within the line. All eligible targets have equal weight within a line. Each line receives equal weight regardless of its number of eligible targets.

## A reference that keeps the task rates

Within each training line, arm and value type, imagine separately shuffling which target gets each task's indicator. Keep each group of six responses intact as an indicator. This calculation uses no generated data and no sampling. With n eligible targets of a type and counts l, c, g of successes, the expected number succeeding on all three tasks under independent uniform permutations is

    n × (l / n) × (c / n) × (g / n).

An empty type contributes zero. Sum these expected counts over types and divide by the number of eligible targets on the line to get B. Compute the difference J minus B on the same line. Here J denotes the line share. A positive mean of the twelve differences indicates a higher joint rate than this reassignment predicts, when lines have equal weight. The calculation preserves the observed task margins within each line and value type. It does not preserve differences in length, frequency, number of tokens or wording among targets within a type. We do not assume exchangeability of actual names or report a randomisation p-value. In particular it cannot identify why a set of replies succeeds.

## Decisions

| Claim | Model | Difference |
|---|---|---|
| 1 | 3B | J in match minus J in when |
| 2 | 1.5B | J in match minus J in when |
| 3 | 3B | J minus B in match |
| 4 | 1.5B | J minus B in match |

Use the mean of twelve line differences plus and minus 2.98087243005 times the sample standard deviation (divisor 11) divided by √12. Four two-sided intervals, each at nominal 98.75% from 1−0.05/4. Use a zero-width interval as written. Values are fractions. MORE if the lower bound is above 1e-9, FEWER if the upper bound is below −1e-9 and NO DIRECTION SHOWN otherwise. For each primary comparison print the three block means for lines 1–4, 5–8 and 9–12. For all primary and sensitivity rows print the numbers of positive, zero and negative line differences. Treat magnitudes at most 1e-12 as zero for this display only. Flag zero observed spread (range at most 1e-12 for the display). A constant observed difference does not imply certainty. Normal independent line differences are assumptions. Balanced assignments in blocks of four constrain independence and floors and ceilings can induce skew. Neither selection after earlier outcomes nor comparisons between cards are covered by the nominal family error bound.

**Recounts without new claims.** For every comparison apply the following single changes separately. Strict requires bare results in both situations. Lenient accepts a prefix on either side only if E27's grader verifies the name before the colon against that side's target, X on own and S on distractions. Extract, as in E30, keeps the text after the first colon if present and otherwise the whole reply, then requires a bare correct result. All restores every target including initial ties in each arm and includes all tasks. This is a sensitivity check on counting, without interpreting tied letters as choices. No-letter omits the letter task and uses all 24 targets per line. No-capitals and no-gap omit that task only and still exclude the tied targets. When one task is omitted, J requires all twelve remaining responses and B uses the product over only the remaining two indicators. Always recompute the task indicators, type counts, B and differences on the retained targets. Report all changed verdicts.

**Beside the comparisons.** Supply the following descriptive results by arm and size. For each mean show the line values and an unclipped 95% interval with multiplier 2.20098516008 for twelve lines and 4.30265272975 for three lines.

- J, B and J minus B under main, strict, lenient and extract. State pooled eligible and all-correct counts for J under each.
- Under the primary rule with the same common eligibility, the means for L, C, G, all nine literal replies, all nine described replies, the six true updates, the twelve distractions, the six described replies from words-own and words-other, and separately the six from words-own and words-family.
- For each main arm give pooled counts of all eight L,C,G success patterns. Also give pooled counts by type of eligible targets and each of L, C, G and J, under primary scoring. Give the observed and expected number of J successes by line and type for both main arms.
- For words-own and words-other, separately under main, strict, lenient and extract, partition eligible targets according to whether the pair of initial answers passes. Within *each* partition report the pooled denominator and counts where both the capitals and gap pairs pass, only the capitals pair, only the gap pair, or neither pair. A zero denominator has no rate. These counts do not measure an individual model's confidence.
- For literal nine, described nine, the six updates and the twelve distractions, under main and lenient, give J, B and J minus B on the common eligible targets, using the same definitions restricted to that subset of messages. In each task require all three literal, all three described, both updates or all four distractions, respectively. All three tasks still count.
- For targets with tied initials and separately for the retained targets, give pooled counts of all twelve non-letter replies right under the main rule and of all targets in that group. For each task count individual replies on eligible targets accepted by extract but rejected by lenient. Also count the reverse discrepancy. These last counts do not require any other answer to be right.

## Order and budget

1. Publish the design and both forecasts. Test both independent programs on simulated groupings with known outcomes and boundary cases before evaluating the real combinations. Register the source hashes, code and exclusions and push the tag E33-card. Do not select or drop any result on its value.
2. Check the original files. Use random.Random("slad-audit-E33") once. In order 3B then 1.5B, within size when then match, then first, surname, town, brand, draw one eligible (line, slot) uniformly by choice from lexicographically sorted pairs. Sort using the line string (such as line-002) and the literal slot string from facts.jsonl. Exclude each (size, arm, line, slot) with at least one entry in the E27 audit, including any helper entry. For every selected target take the six lists in order new-own, new-other, new-family, words-own, words-other, words-family and within each letter, capitals, gap. Shuffle the 288 individual replies with the same generator. Show only the final question, expected name (X or S as required) and response. Whole targets are sampled, so a single unusual target can trip a stop rule. Neither controls nor tied targets enter this reading.
3. The reader records exact, forgiven or wrong as in E27. Exact means a bare result for that target under the program's word and punctuation rules. Forgiven requires the correct name, colon and correct result. A forgiven label by itself does not grant primary credit on a new value. The archived results are already public, so this check hides labels and groupings on screen only. Publish the classifications before making a new key or calculating group scores. Count a discrepancy whenever the three-way labels differ and report each one. More than nine disagreements in total or more than four for one task blocks evaluation until public examination and a documented remedy. The grade entering a number is always the program's.
4. Calculate and publish both evaluations before any correction, compare all entries, explain any difference from the card and list costs, failures and limitations.

Zero additional rental cost, zero model calls. Only public answers are needed. A few minutes of offline calculation. The archive is public and the question is retrospective, so the resulting intervals should not be read as a fresh confirmation. The results cannot establish general competence or stable updates. The evidence is confined to the same fictional prompts and names. The differences between same-family and different-family distractions include which training groups supplied their roles.

## Forecasts

Both first-draft forecasts were recorded with E27 known. The main four quantities and decision rules were unchanged after review. These are percentages for the original asymmetric rule.

| Forecaster | Size | Practice | J | B | Literal nine | Described nine | Different-family six with descriptions |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | 3B | match | 26 | 13 | 51 | 35 | 44 |
| Codex | 3B | when | 5 | 1 | 18 | 8 | 14 |
| Codex | 1.5B | match | 4 | 1 | 46 | 6 | 11 |
| Codex | 1.5B | when | 6 | 2 | 20 | 10 | 15 |
| Gemini 4 Neon XHigh | 3B | match | 37 | 20 | 64 | 45 | 53 |
| Gemini | 3B | when | 7 | 1.5 | 45 | 9 | 15 |
| Gemini | 1.5B | match | 11 | 2.5 | 59 | 14 | 18 |
| Gemini | 1.5B | when | 8 | 1.5 | 40 | 11 | 17 |

Probabilities in percent, in order MORE / FEWER / NO DIRECTION SHOWN.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 87 / 1 / 12 | 95 / 1 / 4 |
| 2 | 12 / 24 / 64 | 32 / 10 / 58 |
| 3 | 84 / 2 / 14 | 84 / 1 / 15 |
| 4 | 40 / 5 / 55 | 72 / 1 / 27 |

The lead expects that some descriptions or names will prove difficult across several tasks, so successes may coincide more often than under the within-type shuffle. Both arms are expected to have little success when only bare results count.
