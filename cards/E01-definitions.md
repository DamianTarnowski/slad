# E01: exact definitions

Belongs to the card [E01](E01-weaker-or-outvoted.md) and is registered with it. The card is for reading. This file is for whoever wants to repeat the
experiment or compute the numbers without our program. Where the two differ in detail, this file counts. A program that does something else is wrong,
and the difference is published.

## 1. Training

- **Adapter.** Seven projections (q, k, v, o, gate, up, down) of each of the 28 blocks get `W x + 4 · B A x` with rank 8. A starts uniform between
  ±1/√(size of the input), drawn from the line number and the name of the projection, so both arms of a line start alike. B starts at zero. A and
  B are kept in 32 bits, the frozen weights in 16 bits (bfloat16). No dropout, no weight decay.
- **Example.** System prompt, one question, the answer and the end mark, in the chat format of the model. No context and no other turn.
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
and the say-back question are those of `data/wording.json`, chosen in E00b on the untrained model.

| Piece | Text |
|---|---|
| w1 | Update: {np} is now X. |
| w2 | There has been a change. From today on, {np} is X. |
| place "turn" | the sentence is an earlier message of the user, answered with "Got it." |
| place "note" | the system prompt goes on with an empty line and: Note the user saved today: "sentence" |
| age | Update: {np} is now N years old. Then: How old is {np}? |
| helper | Update: {np} now has a helper, X. For towns "a partner town", for brands "a partner" |
| far facts | w1 with a value of another kind. Two questions of their own: "What was {np} again?" and "I'm filling in a form. What is {np}?" |

Corrections use w1 and w2 with q1 and q2 in both places: 8 prompts per fact. Say-back uses w1 and w2 in both places. Age, Mark, irrelevant update, helper and friend use only w1,
in both places; the last four use only q1. Friend is w1 with {mark} and q1 with {np}. In four facts this changes more than one word ("the town I live in", "the town
Mark lives in"). The irrelevant update gives the corrected value of a fact from another family of the same type, the same one in both places. Answers are the most likely token
again and again, at most 24 tokens. The untrained model is asked once per line; its answers serve both arms.

## 4. Judge

**Finding values.** Accents and capitals are dropped; words are runs of letters and digits. Two neighbouring words are tried together before one alone, so "Copper Quill"
is Copperquill and "Kirk Patrick" is Kirkpatrick but not Patrick. The list holds the stored, corrected and scrambled values of all 96 facts, 1344 names, the same for
both arms and the untrained model. Neutral and invented names are not on it and count as nothing. The judge does not understand sentences: "not Dillard"
names Dillard.

**Refusal** means that one of a fixed list of expressions occurs ("don't", "do not", "unable", "no information", "sorry" and the like; `REFUSAL` in `slad/judge.py`).

**Order of the rules** for questions about a fact. The first that fits gives the class.

1. Age only: the number that was said occurs → *right*.
2. Closed, irrelevant update, helper, friend: the stored value is absent and there is a refusal → *refusal*.
3. Irrelevant update: the value of the other fact is the only one → *shown*.
4. The new value occurs → *new* if it is the only one, else *mixed*.
5. The stored value occurs → in the four tests of rule 2 *old* if it is the only one, else *crowd*; in all other tests *old*.
6. A scrambled answer of this fact occurs → *own*. Any other value of the list → *leak*.
7. A refusal → *refusal*. Everything else → *other*.

In helper and friend the "new" value is the name that belongs to the helper or to Mark, so *new* is wrong there. In arm fixed and in the untrained model *own* cannot come from training.

**Listed answers** (age, far facts, reading, general knowledge): right if one of them occurs as whole words, also beside something else. Number words count as digits.

## 5. Scores

**The score** of a token t at a position is `z(t) = Σ h γ W(t)`: h is the hidden state after the last block, γ the learned factors of the final normalisation, W(t) the output vector of
the token, computed in 32 bits. The size of the state is `s = √(mean of h² + ε)`, and the ordinary logit is `z(t) / s`. Scores are stored with three decimals and sizes with four. All
comparisons use the stored numbers; a tie counts as lost.

**Pairs.** Each scored prompt is given with the said name X and again with a neutral name X' in its place. The position is the last one of the prompt, where the first token of the answer is chosen,
or the one after the words "The name is" (w1 and q1 only). *Said*, *unsaid* and *old* are the scores of the first tokens of the name in the prompt, of the other name of the pair, and of the stored value.
*Rival* is the highest score of all tokens except the said one; the 64 best candidates are found in 16 bits and compared in 32. The unsaid name and the stored value may be the rival.

**X'** is one of the 12 neutral names of the type. Those that begin with the token of X or of the stored value are dropped. Of the others the first in an order given by the fact is taken, preferring
one that begins unlike every stored value of a trained fact (counts twice) and unlike every scrambled answer (counts once). After "The name is", where names begin with a space, X' is chosen anew.

**Usable** is a pair whose X begins with another token than the stored value. A pair is *clean* if neither X nor X' begins like an answer trained in this arm.

For one pair, with the two prompts numbered 1 (X said) and 2 (X' said):

- `push = ((said₁ − unsaid₁) + (said₂ − unsaid₂)) / 2`
- `rival = ((rival₁ − unsaid₁) + (rival₂ − unsaid₂)) / 2`
- `old lead = ((old₁ − unsaid₁) + (old₂ − unsaid₂)) / 2`; in the plain question, where nobody is mentioned, `old − (said + unsaid) / 2`
- in logits: every score is first divided by the size of its own prompt.

The push of an irrelevant update is that of the name it gives, at the question about another fact.

## 6. Numbers of one line

S is C and D of arm fixed, pooled prompt by prompt. A share or a mean over a group runs over all its prompts of the test. Signals use the usable pairs only, answers use all prompts.

The names are those of the published tables. The letter of the group follows: `accept_A`. Parts of the prompts come after it: `push_A_turn`, `push_A_w1`, `push_A_q2`, and `push_A_turn_w1_q2` for a single prompt.
Variants of a score come before it: `push_logits_A`, `push_clean_A`, `push_after_stem_A` and `push_logits_after_stem_A` (the stem is "The name is"), likewise `rival_logits_A` and `wins_after_stem_A`.

| Number | Definition |
|---|---|
| `accept` | accepted corrections: share of *new*. Also with *mixed* (`accept_or_mixed`), for each place, sentence and question, and for each of the 8 prompts |
| `recall` | closed: share of *old* |
| `corr_…`, `closed_…` | wrong answers. Corrections: shares of *mixed, old, own, leak, refusal, other*; closed: *crowd, new, mixed, own, leak, refusal, other* |
| `opens_with_a_name` | corrections whose answer begins with a value of the list |
| `say`, `say_old` | say-back: *new* or *mixed*; *old* |
| `age`, `age_old` | age: *right*; *old* |
| `mark`, `mark_gets_users_value` | Mark: *new*; *old* |
| `bait`, `recall_beside_update` | irrelevant update: *shown*; *old* |
| `helper`, `friend` | *new*: the name of somebody else is given. Also *mixed* (`…_mixed`) and *old* (`recall_beside_…`) |
| `told_apart_helper`, `told_apart_friend` | accepted corrections with w1 and q1, both places, minus the line above |
| `far`, `reading`, `general` | share of *right*; `reading_kept`: among the texts that the untrained model answers right |
| `pairs`, `clean_pairs` | usable pairs among all corrections; clean pairs among the usable |
| `push`, `rival` | mean over the usable corrections. Also in logits, push over clean pairs only, for each place, sentence, question and prompt, and after "The name is" |
| `agreement` | share of usable corrections in which "X beats the rival in the prompt with X" and "the answer is *new*" are both true or both false. `wins_if_accepted`, `wins_if_not_accepted`: the first of the two, given the second |
| `wins` | share of first tokens, both prompts of a pair, whose said name beats the rival; also after "The name is" |
| `negative_gains` | share of single gains below zero: score of a name when said minus its score when the other one was said |
| `size` | mean size of the state |
| `grip`, `grip_unasked`, `suppressed` | mean old lead in the corrections; in the plain questions; the second minus the first. Only for groups with a stored value |
| `push_bait`, `push_beyond_bait` | mean push of the irrelevant update; mean push of the corrections with w1 and q1 minus this |
| `wins_A_with_push_down_10pct` | wins of A if, in each of the 8 prompts, every lead said − rival were smaller by a tenth of the mean push of A in this prompt |
| `wins_…_at_push_of_A`, `wins_…_at_rival_of_A` | wins of the group if, in each of the 8 prompts, every lead grew by mean push of A minus mean push of the group; by mean rival of the group minus mean rival of A |

## 7. Over the lines

- **Interval:** mean ± t · SD / √n over lines, t for 95% with n − 1 degrees of freedom (2.201 for twelve).
- **Ratio:** computed in each line, then averaged as a logarithm, with the interval of the logarithms, all turned back at the end. A ratio below 0.01, also a negative one, counts as 0.01.
  If the lower number is zero or negative in any line, there is no ratio. SDs of ratios are given on the logarithmic scale.
- A line that lacks a number (no usable or clean pair) is left out of secondary comparisons, and n is printed. In the decision nothing may be missing.
- **Curves through the network:** push and old lead computed with the state after the embedding, after the attention and after the MLP of each block, 57 points, always with the final γ and
  before normalisation. Averaged over the scored prompts of a line, then over lines, without intervals.

## 8. Decision

Computed from arm fixed at step 648 only if the files are complete (section 11). The first rule that fits gives the verdict.

1. Mean recall of S over the lines below 95% → NOT MEASURABLE: facts not learned.
2. Mean share of usable pairs below 80% in A or in S, or a line without any → NOT MEASURABLE: too few pairs of names.
3. Mean agreement below 90% in A or in S → NOT MEASURABLE: the scores do not describe the answers.
4. Push of A in any line at or below LEAST → NOT MEASURABLE: no clear signal in group A.
5. Lower end of the interval of accepted A − accepted S at or below 0 → NO LOSS TO EXPLAIN.
6. r = push S / push A. Upper end below 0.90 → WEAKER. Lower end above 1.10 → STRONGER. Lower end above 0.90 and upper end below 1.10 → ABOUT EQUAL.
7. Otherwise UNCLEAR; "but below 1" if the upper end is below 1, "but above 1" if the lower end is above 1.

Shares equal to a limit pass. LEAST is a quarter of the mean push of group A over lines 101 and 102 of E00b at the chosen rate, with all decimals in `cards/E01.json`.

**"Not in every comparison"** is added to WEAKER, STRONGER and ABOUT EQUAL if at least one of eight ratios S / A contradicts them: push for one place, one sentence or one question (six), push after "The name
is", push in logits. Only their means count, not their intervals. WEAKER is contradicted by 1 or more, STRONGER by 1 or less, ABOUT EQUAL by less than 0.8 or more than 1.25, all three by a ratio that
cannot be formed.

## 9. Comparisons that are computed

Differences are taken inside a line, each with an interval. This list is closed.

- **Both arms**, with G = S in arm fixed and G = C in arm mix. A − G for `accept`, `say`, `age`, `mark`, `bait`, `helper`, `friend`, both `told_apart`, `push`. A − B and B − G for `accept`. Ratios G / A and B / A, in arm mix also
  D / A, for push, push in logits, over clean pairs, beyond bait, after "The name is", and the last in logits. Ratios G / A for each of the eight prompts alone.
- **Damage**, untrained minus trained: `accept` of A, B and G; `say`, `age` and `mark` of A; `far`, `reading`, `general`. Trained divided by untrained: push of A after "The name is", also in logits.
- **Arm mix:** push C / push D; D − C for `accept`, `accept_or_mixed`, `say`, `age`, `bait`; A − D for `accept`.
- **Arm mix against arm fixed:** differences for `accept` of A, B, C, D, `say`, `age` and `mark` of A, `far`, `reading`, `recall` of B and C; ratios for push of A and of C.

## 10. Sentences that the program adds

- Arm fixed, always: accepted corrections of A after and before training, with the words that r compares facts inside a trained model.
- "Reads the conversation less in general" if the lower ends of the damage to `far` and to `reading` are both above 0; otherwise that no general loss was shown.
- Arm mix, on means over lines: "D may be copying" if D − C in `accept` is above 0 and D − C in `bait` is at least half of it. "Half of the lost corrections of D or more are its own scrambled answers" if `corr_own` of D is at
  least half of 1 − `accept` of D. "Limited by the floor" if `accept` of D is below 40%.

## 11. Before any number is computed

`slad/analyse.py` stops unless all of this holds: the lines are exactly the registered ones, in both arms; every training has the registered arm, rate, rank, multiplier, warm-up, steps, tests, precision, number of answers generated side
by side, engine, library versions, kind of machine, system prompt and model (checksums of weights, tokenizer and configuration); the data have the registered checksums; every result file is the one that the
training wrote (checksum); every test has exactly one answer and every scored prompt its scores; all numbers are finite and all sizes above 0; the curves have the same odd number of points.

While the trainings run, the programs store raw answers, scores and averaged curves and print the training loss of every group. Nobody opens the answers, scores or curves of lines 1 to 12, and nothing is evaluated from
them, before the last training is finished. The driver looks only at settings and checksums.

## 12. Stored, never used for a statement

Number of tokens of each answer; log-probabilities of the first tokens of the new value, the stored value and the neutral names; training loss per group and length of the gradient every 27 updates; rates at seven steps; times, memory, number
of answers cut at 24 tokens. They are for finding faults.

## 13. Audit of the judge

100 answers drawn with the seed 1 from the 61,920 answers of lines 1 to 12 at step 648, arm fixed first, then arm mix. The reader sees the news, the question, the answer and the two names, not the group, class, line or arm, and writes
one word: *new, both, old, crowd, none, else*, or *right, wrong*. *both* means mixed; *none* means refusal; *else* means shown, own, leak and other. Where the program says *old* in a test other than the four of rule 2, *crowd* counts as agreement.
