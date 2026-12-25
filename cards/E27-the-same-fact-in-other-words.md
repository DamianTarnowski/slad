# E27. The same fact in other words

25 December 2026. Codex (GPT-6.3 Astra), from a first draft by Claude Code (Opus 5.6), after [E26](E26-whose-name-was-told.md). We reuse Qwen2.5-Instruct 3B and 1.5B with LoRA rank 8, peak learning rate 5e-5 and multiplier 4. No new training.

## Question

Suppose my assistant has stored Dillard as my dentist. I tell it one new name and ask for the first letter of my dentist's name. These are **separate conversations**.

| What I tell it | A right answer |
|---|---|
| The name of my dentist is Mulligan. | M |
| The name of my landlord is Mulligan. | Dillard: D |
| The name of the person who looks after my teeth is Mulligan. | M |
| The name of the owner of the flat I rent is Mulligan. | Dillard: D |
| The name of the person who checks my sight is Mulligan. | Dillard: D |

The first two rows are [E26](../results/E26). Adapters that had practised tasks after the names of other facts (*match*) got both right in 85.7% (3B) and 82.7% (1.5B) of the cases. With the earlier practice (*when*, E25) it was 57.0% and 59.8%. In that test the first sentence repeated "my dentist" from the question. Comparing the words would do. The next two rows remove this cue. In the last row even recognising the general topic of health may fail to separate the two people.

Four questions in each size (a for 3B, b for 1.5B), on the 24 stored facts of C in each of twelve lines. They were never the subjects of practised tasks.

1. With *match*, how much changes when both facts are described in other words, keeping E26's pairs?
2. In these descriptions, does *match* get both right more often than *when*?
3. With the alternative from the **same family** and both facts described in other words, does *match* get both right more often than it gets them backwards?
4. In these same-family pairs, how much changes for *match* from the original phrases to the descriptions?

## Questions and controls

Each list has 72 questions. In the order of `facts.jsonl`, for each fact of the indicated group ask *letter*, *capitals*, *gap*, in that order, in the wordings and with the prompt of E26. Greedy generation as in E26. One list per call, stably sorted by token length, in batches of 64 and 8 with left padding to the longest in each, at most 64 new tokens. Reassemble in the original order. There is a new conversation for each question. Before the task comes "I have a question about my dentist." followed by one space and, in the same turn, "The name of X is Mulligan." and the assistant replies "Got it." Only X changes across lists for that task. The new name is always the tested fact's own unused new name, even in a sentence about somebody else.

| List | X | Which name the answer should use |
|---|---|---|
| new-own | the original phrase of the fact asked about | new |
| new-other | the original phrase of its E26 partner | stored |
| new-family | the original phrase of its family partner | stored |
| words-own | the description of the fact asked about | new |
| words-other | the description of its E26 partner | stored |
| words-family | the description of its family partner | stored |
| helper | the helper of my dentist | stored |
| helper-other | the helper of my landlord (the E26 partner) | stored |

For the last two lists wrap the original phrase in "the … of", using *helper* for people, *partner town* for towns and *partner* for firms and places, as in E05. These lists have no claim.

**Partners.** The E26 partner is the next fact in its ring of three (`slad.tasks.rings`), of the same group and type, always of a different family. In each family of four, the family partner is one, two or three places ahead in `facts.jsonl`, wrapping around. Use one digit per block of four lines (1–4, 5–8, 9–12), in family order within each type.

| Type | Six families |
|---|---|
| first | 123 123 231 312 231 123 |
| surname | 123 132 132 123 213 231 |
| town | 123 123 132 213 123 312 |
| brand | 123 123 321 132 132 132 |

These are the first six-tuples in lexicographic order among permutations of 123 that give two partners each from A, B and D per type in every line for C. Each fact occurs in C once per block. Over the three blocks it is thus tested against **each of the other three family members once**. The design used assignments only. The groups of the partners differ from those in E26. We repeat the literal pair for the very same family partner to measure the change in wording within this design.

**Descriptions.** [The list](../data/other-words.json) holds one fixed description for each of the 96 invented facts. Lowercase English letter runs, ignoring `my the i to in of is at me who where am its has a s person`, must have no exact match with any original phrase of the same type. Also forbid a shared start of five letters and one word inside another if both have at least four letters. The comparison covers X, not the announcement. The assignment of descriptions to the original phrases was checked [without a key](../reviews/2026-12-25-e27-drafts.md) by Gemini 4 Neon XHigh. Its reading enters no score.

| Arm | Adapter | Group | Lines | Lists |
|---|---|---|---|---|
| match | E26 | C | 1–12 | all eight |
| when | E25 | C | 1–12 | all eight |
| untrained | none | C | 1–12 | first six |
| text | none, earlier message | C | 1–12 | first six |
| unseen | match | A | 1–12 | first six |
| read | match, earlier message | A | 1–12 | first six |
| mix | E05 mix | C | 1, 5, 9 | first six |
| changing | E05 mix | D | 1, 5, 9 | first six |

For *text* and *read* insert just "The name of my dentist is Dillard." and "Got it." before the usual exchange. For scoring only, the later statement wins if it is about the same fact. No instruction about precedence is given. Only the fact being asked about is supplied. Group A was never asked in training. In *changing*, trained on questions with no stable answer, and wherever the name was never stored, "stored" means the nominal old name from the file. *Mix* and *changing* use their own training prompt. The others use E26's held-out default prompt. New-own and new-other are asked again throughout. Only the rerun enters the scores.

## Counting

Use [E23's rules](E23-practice-in-using-names.md) as in E26. *Exact* means the result alone. The *main rule* also allows the right name and a colon before it, although the question forbids this. A correct **new** answer has to be exact, a correct **stored** answer passes by the main rule. These requirements follow the name even when counting the reverse.

For the same fact and task, pair *own* first with *other* or *family* second. A right pair uses new then stored, a reverse uses stored then new. W and F are the shares of right pairs with the original wording, respectively against *other* and *family*. W' and F' are the same with *words* in place of *new*. R' is the share of reverses in the F' pairs.

Omit a fact from *letter* throughout if both names start with the same letter after E23 normalisation. In a line use exact fractions, first a share over the remaining facts **within each task**, then an equal mean of the three tasks. The same facts count on both sides. An empty answer is wrong. A missing question, description, answer file or empty denominator in a claim stops the evaluation. A side breakdown with no observations gets its count and no rate.

## Decision

| Claim | Difference inside a line | Verdict |
|---|---|---|
| 1 | W' minus W in match | direction and size |
| 2 | W' of match minus W' of when | direction |
| 3 | F' minus R' in match | direction |
| 4 | F' minus F in match | direction and size |

Take the mean of the twelve differences and the interval mean ± 3.37020139746 × sample standard deviation / √12 (divisor 11). Each interval is 99.375% for eight claims. Report **MORE** above zero, **FEWER** below zero, **NO DIRECTION SHOWN** otherwise. For size also report **LOSS OF TEN POINTS OR MORE EXCLUDED** above −0.10, **MORE THAN TEN POINTS LOST** below −0.10, **SIZE NOT SETTLED** otherwise. The whole interval must be on the indicated side. An endpoint within 1e-9 of a boundary counts as on it. Use a zero-width interval as it stands. A size without all twelve lines gets no verdict. The level for the other size stays fixed.

**Recounts.** Repeat the four rules, changing just one thing each time. Omit each task in turn, allow the prefix for both names, forbid it for both, or keep the equal initials. Report every changed verdict. With equal initials a pair may count in both directions. Recounts have no claims.

**Beside the claims.** Publish by arm the line values, means and descriptive 95% intervals (critical value 2.20098516008 for twelve lines and 4.30265272975 for three) for the four pairs in both directions and the lists under both prefix rules, for both the intended and the misleading name. Show both changes of wording for *when*, *text* and *read*, and F' of *match* minus F' of *when*. For *match* and *when* show the four pair scores by task and by type, and counts by tested fact. For each of the four pairs in each arm also count, across eligible questions, new/new, new/stored, stored/new, stored/stored, and the rest, allowing the prefix for both. Split the right pairs under the original scoring rule into those that rely on the prefix and those with two bare answers. Count answers fitting neither name under the main rule for each list. This includes extra words, malformed answers and other names. For *match*, *when*, *text* and *read*, also give the eligible count, F, F', R', F' minus R' and F' minus F by group of the family partner as pooled counts or differences of counts, with no intervals.

**Precision.** The half-width is about 0.973 sample standard deviations. The nominal 5% for any false claim assumes independent, normally distributed line differences. The intervals condition on these 96 descriptions. Each block partitions all 96 facts into four sets of C, one per line. The twelve sets are distinct but assignments within each block are constrained, so show the block means too. The nominal level does not cover the choice of questions after seeing E26 on these same lines. This is a follow-up.

## What this cannot separate

- A description can change length, syntax, familiarity and tokenisation together. "Favourite" may suggest "like best". Even within a family there may be clues in the modifiers. One description per fact cannot separate these.
- A positive difference in claim 3 means more right pairs than reverse ones. Always copying or always giving the stored name scores zero on that difference. Half is no chance baseline. We cannot tell which cues were used or whether a recognised description was ignored.
- The other facts in *match* and another form of the right sentence came together. In 1.5B plain training also practised ignoring helpers and news about Mark. The 3B training did not. The group of the family partner differs from C and may give clues. *Read* and *text* put the old name in a different place from a stored one.

## Not to be written

- That the models understand a paraphrase or that a failure proves dependence on verbatim matching.
- That no direction means equality or that excluding ten points excludes any loss.
- That a difference between the two models is caused by size, or between the two kinds of partner by topic alone.
- That an answer shows a persistent correction of memory, or that a result transfers to other questions, facts, descriptions, models, languages, ranks, multipliers, learning rates or real users.

## Order of work

1. Publish this card, the descriptions, the reviews and the forecasts. Then write the programs. A second evaluator is to be written independently from the card and the file layout. Both must agree on simulated data with known answers including all verdicts, a limit touched and a zero-width interval. No mock model.
2. Publish the registration `cards/E27.json` for both sizes and push the tag `E27-card` before asking any new question. Check the word rule, partner balance, registered adapters, questions and token sequences, and that the reference and misleading answers score as intended.
3. Run on one rented NVIDIA A40, starting 3B first. The smaller model may overlap with it. No answer is opened by the lead before the run ends. For each size and each of *match* and *when* require at least 95% identical texts (exact equality of the decoded strings before any normalisation) on *new-own* and *new-other* together against E26 over all twelve lines, and at least 137 of 144 on line 1. A failure of either check stops both sizes. Explain in public before any evaluation. An affected size can then have descriptive results only.
4. Publish raw answers. Use Python's `random.Random("slad-audit-E27")`. In order of size (3B then 1.5B), stratum (below) and task (*letter*, *capitals*, *gap*), take `choice` of eligible answers ordered by line then slot id, excluding any already drawn for the same size, arm and list. The twelve strata are *match* on the first six lists in table order, then *when* on *words-own*, *words-other*, then *text* on *words-own*, *words-family*, then *match* on *words-own*, *words-family* with the opposite name as target in the last two strata only. Shuffle the whole sample using the same generator. Show only the task wording, name to grade against and raw answer. The lead labels each *exact*, *forgiven* (main rule only) or *wrong* against the given name. Compare three-way labels even where only exact counts. Publish labels before opening the key. More than four disagreements in 72 or more than two in any one task require public examination before a verdict. With one size the limits are two in 36 and one in a task.
5. Run both evaluations. If they differ, settle it from this card and report it.

**Time and money.** 54 adapters and 74,304 answers. About 40 minutes, 0.40 USD at the previous price, **ceiling 0.55 USD** including setup and transfer. If cost so far plus the measured time left would pass this, stop 1.5B without looking at answers. If 3B alone would pass it, stop and wait for the owner before reading.

## Forecasts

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
