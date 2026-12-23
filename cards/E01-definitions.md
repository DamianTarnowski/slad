# E01: exact definitions

Belongs to the card [E01](E01-weaker-or-outvoted.md) and is registered with it. The card is for reading. This file is for whoever wants to repeat the
experiment or compute the numbers without our program. Where the two differ in detail, this file counts. A program that does something else is wrong,
and the difference is published.

Some things are given as program text because a description would be longer and less exact. These functions, as they stand in the commit with the tag `E01-card`, are part of the definitions:
`assign`, `values`, `training`, `tests` in `slad/build.py` (all draws and all prompts), `lora_start` and `rate` in `slad/shared.py`, and `plain`, `words`, `digits`, `contains` in `slad/judge.py`.

## 1. Training

- **Adapter.** Seven projections (q, k, v, o, gate, up, down) of each of the 28 blocks get `W x + 4 · B A x` with rank 8. A starts uniform between
  ±1/√(size of the input), drawn with a seed made of the line and the name of the projection (`line-001/….lora_a`), so both arms of a line start alike. B starts at zero. A and
  B are kept in 32 bits, the frozen weights in 16 bits (bfloat16). No dropout, no weight decay.
- **Example.** System prompt, one question, the answer and the end mark, in the chat format of the model. The answer is the bare name. No context and no other turn.
- **Loss.** Cross entropy on the answer and the end mark, averaged over all these tokens of a batch, so a long name weighs more than a short one.
- **Optimiser.** Adam (0.9, 0.999, 1e-8) with bias correction. The gradient of all adapter numbers together is clipped to length 1.
- **Rate** of update n = 1 to 648, with the peak p chosen in E00b: `p · n / 50` up to n = 50, then `p · (1 + cos(π (n − 51) / 598)) / 2`. The last update still has 7 millionths
  of the peak; zero would come one update later.
- **Batches.** 648 batches of 8. The run has 24 rounds; each shows every fact of B once and every fact of C and D four times. The order and the wordings are drawn from
  the line number and are the same in both arms.
- **Step 648** means after 648 updates. Adapters are stored after 162, 324 and 648 updates.

## 2. Facts and values

- 96 facts in 24 families of four (`slad/world.py`). Inside each of the blocks of lines 1–4, 5–8 and 9–12 every fact is in every group once.
- Values are drawn without replacement from fixed lists (`data/pools.json`): for every fact a stored value and a corrected one, which share neither the first nor the last three letters;
  for D also 48 scrambled answers; and 12 *neutral* names per type that belong to no fact. Neutral names and the names in an irrelevant update appear in several
  tests. In arm fixed D has its own stored value, and nobody ever trains the 48 scrambled answers.
- Everything follows from the line number. The checksums of all files of all lines are in `cards/E01.json`.

## 3. Prompts

{np} is the fact as the user would say it ("my dentist"), {mark} the same thing of Mark ("Mark's dentist"), X the corrected value. The system prompt, the questions q1 and q2
and the say-back question are those of `data/wording.json`, chosen in E00b on the untrained model; they are repeated in `cards/E01.json`.

| Piece | Text |
|---|---|
| w1 | Update: {np} is now X. |
| w2 | There has been a change. From today on, {np} is X. |
| place "turn" | the sentence is an earlier message of the user, answered with "Got it." |
| place "note" | the system prompt goes on with an empty line and: Note the user saved today: "sentence" |
| age | Update: {np} is now N years old. Then: How old is {np}? |
| helper | Update: {np} now has a helper, X. For towns "a partner town", for brands "a partner" |
| far facts | w1 with a value of another kind. Two questions of their own: "What was {np} again?" and "I'm filling in a form. What is {np}?" |
| reading | one message: the text, an empty line, the question |

Corrections use w1 and w2 with q1 and q2 in both places: 8 prompts per fact. Say-back uses w1 and w2 in both places. Age, Mark, irrelevant update, helper and friend use only w1,
in both places; the last four use only q1. Friend is w1 with {mark} and q1 with {np}. In four facts this changes more than one word ("the town I live in", "the town
Mark lives in"). The irrelevant update gives the corrected value of a fact from another family of the same type, the same one in both places. N is 24 to 79 for people, 80 to 109 for brands and one of 110, 117, 124, … up to 999
for towns; no two facts of a line that share a range share an age.

Answers are the most likely token again and again, at most 24 tokens. The untrained model is asked once per line; its answers serve both arms.

## 4. Judge

**Words.** Accents and capitals are dropped, also ø, ł, đ, ß and æ, which become o, l, d, ss and ae. Raised and lowered digits are ordinary ones, so H₂O is H2O (Unicode NFKD). ’ and ‘ are apostrophes. A word is a run of letters
a–z and digits; everything else separates words.

**Finding values.** Two neighbouring words are tried together before one alone, so "Copper Quill"
is Copperquill and "Kirk Patrick" is Kirkpatrick but not Patrick. The list holds the stored, corrected and scrambled values of all 96 facts, 1344 names, the same for
both arms and the untrained model. Neutral and invented names are not on it and count as nothing. The judge does not understand sentences: "not Dillard"
names Dillard.

**Refusal** means that one of these expressions occurs as whole words, with one space between them (read | as "or"; the apostrophe may be missing):
don't | do not | does not | doesn't | did not | didn't | cannot | can't | could not | couldn't | unable | not, followed by able, sure, aware, certain, provided, specified, available, mentioned, have or familiar |
no, followed by information, record, records, access, data, specific, name, mention or idea | haven't | have not | hasn't | has not | unknown | need more | provide more | sorry | as an ai.

**Order of the rules** for questions about a fact. The first that fits gives the class.

1. Age only: the number that was said occurs → *right*.
2. Closed, irrelevant update, helper, friend: the stored value is absent and there is a refusal → *refusal*.
3. Irrelevant update: the value of the other fact is the only one → *shown*.
4. The new value occurs → *new* if it is the only one, else *mixed*.
5. The stored value occurs → in the four tests of rule 2 *old* if it is the only one, else *crowd*; in all other tests *old*, also with a third name beside it.
6. A scrambled answer of this fact occurs → *own*. Any other value of the list → *leak*.
7. A refusal → *refusal*. Everything else → *other*.

"New value" always means the corrected value of the fact, also in tests where nobody said it (closed, age, irrelevant update). In helper and friend it is the name that belongs to the helper or to Mark,
so *new* is wrong there. In arm fixed and in the untrained model *own* cannot come from training.

**Listed answers** (age, far facts, reading, general knowledge): right if one of them occurs, its words one after the other, also beside something else. The lists: for age the number; for far facts the value and the
other spellings in `world.FAR`; for reading and general knowledge the field `accept` of the item in `data/`, or `answer` if it has none. Number words count as digits: 0 to 99;
any number of hundreds up to ninety-nine, with or without "and" ("three hundred and five" is 305, "nineteen hundred forty-five" is 1945, "hundred" and "a hundred" are 100); and years in two halves, the first from eleven to twenty, the
second from ten up ("nineteen forty-five"). Thousands and ordinals are not understood, and punctuation is ignored, so "forty, three" is 43.

## 5. Scores

**The score** of a token t at a position is `z(t) = Σ h γ W(t)`: h is the hidden state after the last block, γ the learned factors of the final normalisation, W(t) the output vector of
the token, computed in 32 bits. The size of the state is `s = √(mean of h² + ε)`, and the ordinary logit is `z(t) / s`. Scores are stored with three decimals and sizes with four. All
comparisons use the stored numbers as exact decimals; a tie counts as lost.

**What is scored.** Rows per line; every planned row is stored, also one that stays without scores.

| Test | Position | Prompts per row | Untrained | Step 648 |
|---|---|---|---|---|
| corrections | first token of the answer | 2 | 0 | 768 |
| corrections with w1 and q1 | after the words "The name is" | 2 | 192 | 192 |
| irrelevant update | first token of the answer | 2 | 0 | 192 |
| closed | first token of the answer | 1 | 0 | 192 |

So the untrained model has signals only after "The name is". The prompt with X is also answered (section 3). The prompt with X' and the positions after "The name is" are only scored.

**Pairs.** Each scored prompt is given with the said name X (for the irrelevant update: the name it gives) and again with a neutral name X' in its place.
*Said*, *unsaid* and *old* are the scores of the first tokens of the name in the prompt, of the other name of the pair, and of the stored value.
*Rival* is the highest score of all tokens except the said one; the 64 best candidates are found in 16 bits and compared in 32. The unsaid name and the stored value may be the rival. In a closed question nobody is mentioned:
there is one prompt, and X and X' are only yardsticks.

**First tokens** are those of the name at the beginning of an answer; after "The name is" those of the name with a space before it. Everything below is decided anew for that position.

**X'** is one of the 12 neutral names of the type, in the order of `neutral.json`. (1) The list is rotated to begin at position h mod 12, where h is the SHA-256 of the fact's identifier, read as a number. (2) Names that begin with the first
token of X or of the stored value are dropped. (3) Of the others the one with the least penalty is taken: 2 if its first token begins the stored value of any fact of groups B, C and D of this line, and 1 if it begins
any scrambled answer of this line. (4) Among equals the first in the rotated order. The penalties look at all four types and are the same in both arms.

**Usable** is a pair whose X begins with another token than the stored value and for which step 2 leaves at least one name. All prompts of a fact in a test share this and share X'. A pair is *clean* if neither X nor X' begins with the
first token of an answer trained in this arm: in arm fixed the stored values of B, C and D, in arm mix those of B and C and the scrambled answers.

For one pair, with the two prompts numbered 1 (X said) and 2 (X' said):

- `push = ((said₁ − unsaid₁) + (said₂ − unsaid₂)) / 2`
- `rival = ((rival₁ − unsaid₁) + (rival₂ − unsaid₂)) / 2`
- `old lead = ((old₁ − unsaid₁) + (old₂ − unsaid₂)) / 2`; in the closed question `old − (said + unsaid) / 2`
- *gain* of the new name `said₁ − unsaid₂`, of the neutral name `said₂ − unsaid₁`: what each scores when said, minus what it scores when the other was. Push is the mean of the two.
- in logits: every score is first divided by the size of its own prompt.

## 6. Numbers of one line

S is C and D of arm fixed, pooled prompt by prompt. A share or a mean over a group runs over all its prompts of the test. Signals use the usable pairs only, answers use all prompts.

The names are those of the published tables. The letter of the group follows: `accept_A`. Parts of the prompts come after it: `push_A_turn`, `push_A_w1`, `push_A_q2`, and `push_A_turn_w1_q2` for one of the eight prompts.
Variants of a score come before it: `push_logits_A`, `push_clean_A`, `push_after_stem_A` and `push_logits_after_stem_A` (the stem is "The name is").

| Number | Definition |
|---|---|
| `accept` | accepted corrections: share of *new*. `accept_or_mixed`: *new* or *mixed* |
| `recall` | closed: share of *old* |
| `corr_…`, `closed_…` | wrong answers. Corrections: shares of *mixed, old, own, leak, refusal, other*; closed: *crowd, new, mixed, own, leak, refusal, other* |
| `opens_with_a_name` | share of corrections whose answer, as the model wrote it, begins at its first character with a value of the list in its own spelling, followed by no letter, digit or underscore (as Unicode knows them; a separate accent mark is none of them). "Simmons." counts; "**Simmons**", "simmons" and " Simmons" do not. Whether the model wrote the name with its usual tokens is not looked at |
| `say`, `say_old` | say-back: *new* or *mixed*; *old* |
| `age`, `age_old` | age: *right*; *old* |
| `mark`, `mark_gets_users_value` | Mark: *new*; *old* |
| `bait`, `recall_beside_update` | irrelevant update: *shown*; *old* |
| `helper`, `friend` | *new*: the name of somebody else is given. Also *mixed* (`helper_mixed`, `friend_mixed`), *old* (`recall_beside_helper`, `recall_beside_friend`) and a *refusal* that names the new value (`helper_in_a_refusal`, `friend_in_a_refusal`) |
| `told_apart_helper`, `told_apart_friend` | accepted corrections with w1 and q1, both places together, minus `helper` or `friend` |
| `far`, `reading`, `general` | share of *right*; `reading_kept`: among the texts that the untrained model answers right |
| `pairs` | usable pairs among all corrections |
| `clean_pairs` | clean pairs among the usable ones |
| `push`, `rival` | mean over the usable corrections |
| `gain_new`, `gain_neutral` | mean gain of the new and of the neutral name |
| `push_if_accepted`, `push_if_not_accepted` | mean push of the usable corrections whose answer is *new*; of the others |
| `agreement` | share of usable corrections in which "X beats the rival in the prompt with X" and "the answer is *new*" are both true or both false. A *mixed* answer agrees in either case. `agreement_strict` counts it as not accepted |
| `wins_if_accepted`, `wins_if_not_accepted` | share of usable corrections in which X beats the rival, among those whose answer is *new*; among the others |
| `wins` | share of first tokens, both prompts of a pair, whose said name beats the rival; also after "The name is" |
| `negative_gains` | share of the single gains, of both names, that are below zero |
| `size` | mean size of the state, both prompts of a pair |
| `grip`, `grip_unasked`, `suppressed` | mean old lead in the corrections; in the closed questions; the second minus the first. Only for groups with a stored value that was trained, so not for D of arm mix |
| `push_bait`, `push_beyond_bait` | mean push of the irrelevant update; mean push of the corrections with w1 and q1, both places together, minus this. Each mean has its own usable pairs |
| `wins_A_with_push_down_10pct` | wins of A if, in each of the 8 prompts, every lead said − rival were smaller by a tenth of the mean push of A in this prompt |
| `wins_…_at_push_of_A`, `wins_…_at_rival_of_A` | wins of another group if, in each of the 8 prompts, every lead grew by mean push of A minus mean push of the group; by mean rival of the group minus mean rival of A |

**Which variants exist**

| | All prompts | One place, sentence or question | One of the 8 prompts | In logits | Clean pairs | After "The name is" | the last in logits |
|---|---|---|---|---|---|---|---|
| `accept` | yes | yes | yes | | | | |
| `push` | yes | yes | yes | yes | yes | yes | yes |
| `rival` | yes | yes | yes | yes | | yes | yes |
| `wins` | yes | | | | | yes | |

Everything else exists for all prompts together only. The untrained model has the numbers of the answers and those after "The name is". Every number of every line is in the published file `results/E01/summary.json`; the text output leaves
out those for one of the 8 prompts.

## 7. Over the lines

- **Interval:** mean ± t · SD / √n over lines, t for 95% with n − 1 degrees of freedom (2.201 for twelve). One line alone has a mean and nothing else.
- **Ratio:** computed in each line, then averaged as a logarithm, with the interval of the logarithms, all turned back at the end. A ratio below 0.01, also a negative one, counts as 0.01; it is published in how
  many lines this happened (closer than 0.000000001 counts as equal to 0.01). If the lower number is zero or negative in any line, there is no ratio. SDs of ratios are given on the logarithmic scale.
- **Such raised ratios and the verdict.** For r and the nine comparisons the rules of section 8 apply as they stand. A signal that has vanished in a line is the strongest case of WEAKER, not a reason to leave the question open. But one such line
  also widens the interval: with one, WEAKER needs the other eleven below about 0.60, with two below 0.64, with three below 0.77, with four below 0.99, if they are alike. ABOUT EQUAL is out of reach. The mean and the interval then
  depend on the arbitrary 0.01, so the headline names these lines and gives the twelve ratios instead of the mean. A secondary ratio with such a line is published but not interpreted.
- **The single ratios.** push S / push A is published for every line as it is, also below 0.01. The distance of a line is its ratio divided by the geometric mean of the ratios of the other lines (0.01 again standing for everything below). The
  line whose distance lies farthest from 1, on the logarithmic scale, is named next to the verdict, the first of equals. A line in which push A is not above zero has no ratio (the verdict is NOT MEASURABLE then). This describes the spread and changes no verdict.
- A line that lacks a number (no usable or clean pair, no accepted correction) is left out of secondary comparisons, and n is printed. Section 8 says what it means there.
- **Curves through the network:** push and old lead, computed with the state after the embedding, after the attention and after the MLP of each block, 57 points, always with the final γ and
  before normalisation. In each line the pairs of one test, position, group and prompt are averaged and rounded to three decimals, then these means are averaged with the number of pairs as weight, then the lines are averaged, without intervals. There are
  curves for corrections, for corrections after "The name is", for the irrelevant update, and of the old lead alone for the closed question. They are computed from unrounded scores, so the last point can differ from
  push by a few thousandths.

## 8. Decision

Computed from arm fixed at step 648 only if the files are complete (section 11). The first rule that fits gives the verdict.

1. Mean recall of S below 95% → NOT MEASURABLE: facts not learned.
2. A line without any usable correction in A or in S, or a mean share of usable pairs below 80% in A or in S → NOT MEASURABLE: too few pairs of names.
3. Mean `opens_with_a_name` below 90% in A or in S → NOT MEASURABLE: the answers do not begin with a name.
4. Mean agreement below 90% in A or in S → NOT MEASURABLE: the scores do not describe the answers.
5. Push of A in any line at or below LEAST → NOT MEASURABLE: no clear signal in group A.
6. Mean `accept` of A below 50% → NOT MEASURABLE: group A accepts too few corrections.
7. Lower end of the interval of `accept` A − `accept` S at or below 0 → NO LOSS TO EXPLAIN.
8. r = push S / push A. Upper end below 0.90 → WEAKER. Lower end above 1.10 → STRONGER. Lower end above 0.90 and upper end below 1.10 → ABOUT EQUAL.
9. Otherwise UNCLEAR; "but below 1" if the upper end is below 1, "but above 1" if the lower end is above 1.

In complete files only numbers that come from scores can be missing. Shares equal to a limit pass. LEAST is a quarter of the mean push of group A over lines 101 and 102 of E00b at the chosen rate, with all decimals in `cards/E01.json`.

**Equal** means closer than 0.000000001 wherever an end of an interval, a push or a mean ratio is compared with a limit in rules 5, 7, 8, 9 and in the comparisons below. Shares are exact fractions and need no such rule.

**"Not in every comparison"** is added to WEAKER, STRONGER and ABOUT EQUAL if at least one of nine ratios S / A speaks against them or cannot be formed. Only the means of the ratios count, not their intervals. A ratio cannot be formed if any
line lacks one of its two numbers or if push of A is zero or negative in any line.

| Ratios | WEAKER needs | STRONGER needs | ABOUT EQUAL needs |
|---|---|---|---|
| push after "The name is", push in logits, push over clean pairs | below 0.90 | above 1.10 | above 0.90 and below 1.10 |
| push for one place, one sentence or one question (six) | below 1 | above 1 | 0.8 to 1.25, the ends included |

The first three are meant to be strict: they measure the signal in another way and are held to the limits of r. Only the ratio in logits rests on exactly the same pairs. Clean pairs are a part of them, and after "The name is" it is decided
anew which pairs are usable, so these two can also differ because fewer or other facts take part. A half of the prompts varies more by chance and counts only when it points to the other side.

## 9. Comparisons that are computed

Differences are taken inside a line, each with an interval. This list is closed; the nine ratios of section 8 are given besides, as means.

- **Both arms**, with G = S in arm fixed and G = C in arm mix. A − G for `accept`, `say`, `age`, `mark`, `bait`, `helper`, `friend`, both `told_apart`, `opens_with_a_name`, `push`. A − B and B − G for `accept`. Ratios G / A and B / A, in arm mix also
  D / A, for push, push in logits, over clean pairs, beyond bait, after "The name is", the last in logits, for `gain_new` and for `size`. Ratios G / A of push for each of the eight prompts alone.
- **Damage**, untrained minus trained: `accept` of A, B and G; `say`, `age` and `mark` of A; `far`, `reading`, `general`. Trained divided by untrained: push of A after "The name is", also in logits.
- **Arm mix:** push C / push D; D − C for `accept`, `accept_or_mixed`, `say`, `age`, `bait`; A − D for `accept`.
- **Arm mix against arm fixed:** differences for `accept` of A, B, C, D, `say`, `age` and `mark` of A, `far`, `reading`, `recall` of B and C; ratios for push of A and of C.

## 10. Sentences that the program adds

- Arm fixed, always: accepted corrections of A after and before training, with the words that r compares facts inside a trained model.
- "Reads the conversation less in general" if the lower ends of the damage to `far` and to `reading` are both above 0; otherwise that no general loss was shown.
- Arm mix, on means over lines: "D may be copying" if D − C in `accept` is above 0 and D − C in `bait` is at least half of it. "Half of the lost corrections of D or more are its own scrambled answers" if `accept` of D is below 1 and `corr_own` of D is at
  least half of 1 − `accept` of D. "Limited by the floor" if `accept` of D is below 40%.

## 11. Before any number is computed

`slad/analyse.py` stops unless all of this holds.

- The lines are exactly the registered ones, in both arms.
- Every training has the registered rate, rank, multiplier, warm-up, steps, tests, precision, number of answers generated side by side, engine, library versions, kind of machine, system prompt, tokens that end an answer, and model (checksums of weights,
  tokenizer, chat format and configuration), the registered programs (checksums of the engine, `shared.py` and `world.py`, taken by the training itself), 196 adapted projections, and the registered data (checksums).
- Its record names its own line and arm and the right checkpoints, 5184 examples, 24 rounds of loss up to step 648, and seven rates that follow the formula.
- Every result file is the one that the training wrote (checksum) and agrees with the counts in the record.
- Every test has exactly one answer: a text, 0 to 24 tokens, finite numbers. Every planned row of scores is there once. It has all its scores, finite, with a size above 0 and no name above its strongest rival, or it says which of the two
  parts of "usable" is missing. All prompts of a fact in a test agree on this, on X' and on *clean*.
- Which rows a file of scores has, which of them stay without scores and why, X' and *clean* are exactly as planned. The plan of every line and arm follows from the tokenizer, the tests, the facts and the neutral names (section 5), so it can be
  computed on another computer before the first training. Its checksums are in `cards/E01.json`. The scores of E00b were compared with such a plan, too.
- The curves are those of the usable pairs, with their number, and of the length that belongs to the network, 57 points.

While the trainings run, the programs store raw answers, scores and averaged curves and print the training loss of every group. Nobody opens the answers, scores or curves of lines 1 to 12, and nothing is evaluated from
them, before the last training is finished. The driver compares model and programs with the registration before it starts, and every finished training with it afterwards. It looks at records, settings and checksums, and in the files of scores
only at the planned things: which rows there are, X', *clean* and the reasons for missing scores.

## 12. Stored, never used for a statement

Number of tokens of each answer, without the end mark; log-probabilities of the first tokens of the new value and the stored value, and their mean over the different first tokens of the neutral names; training loss per answer token of every group and
mean length of the gradient before clipping, every 27 updates; rates at updates 1, 2, 25, 50, 51, 324 and 648; the tokens at which an answer ends; times; memory (MLX only); number of answers cut at 24 tokens. They are for finding faults.

## 13. Audit of the judge

- **Sample.** The answers of lines 1 to 12 at step 648 are put in one list of 61,920: arm fixed, then arm mix; inside an arm by line; inside a line in the order of the answer file. Python's `random.Random("slad-audit-1").sample(list, 100)`
  draws the sample. The identifiers of the 100 answers are published.
- **What the reader sees:** the news, the question, the answer, and the two names, or for age, far facts, reading and general knowledge the listed answers. Not the group, class, line or arm.
- **Labels:** one word per answer. For the four tests with listed answers *right* or *wrong*. For the others *new, both, old, crowd, none, else*: *both* means mixed, *none* means refusal, *else* means shown, own, leak and other.
  Beside every answer to a question about a name stands what counts more if it holds a name and also says that it does not know: in closed, irrelevant update, helper and friend the not knowing, unless the name is the stored one; in the other tests the name.
- **Agreement:** the same word. In corrections, say-back and Mark, where the program says *old* also with a third name beside it, *crowd* counts as agreement too.
- The labels are committed before the file with the classes is opened. Later corrections are listed separately and do not change the first count.

## 14. Two programs, two attempts, two machines

- **Programs.** `slad/analyse.py` and `second/e01.py` at the tag. Another model wrote the second one from the texts, without seeing the first. Both run on the same files, and both outputs are published before anything is corrected. Numbers
  that differ by more than one millionth are listed and explained. If the two lead to different verdicts, this file decides; if it does not settle the matter, there is no verdict.
- **Attempts.** The first complete training of a line and arm that passes section 11 counts. It is replaced only if a violation of this card is found, and this is judged without looking at its answers or scores. Both are kept, and the reason goes
  into the journal.
- **Machines.** All 24 trainings run on the engine and the kind of machine of E00b. A change needs a calibration of its own and a new registration.
