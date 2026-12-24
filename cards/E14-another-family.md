# E14: the whole story once more, in a model of another family

**Final, 24 December 2026,** after three rounds of [reviews](../reviews/2026-12-24-e14.md) and the remarks of the [second programmer](../reviews/2026-12-24-codex-family-from-the-card.md). From now on only the registration files that these rules produce are added. Author: Claude Code (Opus 5.6), for the lead. Draft 1 asked three of the questions in two other families. Draft 2 asked all of them in one. Drafts 3 and 4 are draft 2 after the reviews.

**What was known.** [E05](../results/E05), [E07](../results/E07), [E10](../results/E10) and [E11](../results/E11) had been evaluated before draft 2 was written. Their results are the reason for the questions of this card. Draft 2 was written from a state of the repository in which no registered answer of [E12](E12-news-of-other-kinds.md) had been opened. Meanwhile E12 was evaluated and [published](../results/E12), so its results were
known when drafts 3 and 4 were written. [E13](E13-is-it-the-prompt.md) was registered by then, and none of its registered answers had been opened. No program of ours had run the model of this card.

**What the last drafts changed.** The changes come from the reviews, with one exception: the technical trials of E12 and E13 showed near ties between the first differing tokens, and technical check 6 now has a rule for them. No question, no claim and no limit of a verdict was changed. What can stop the card before the registration did change: the rule for near ties, a limit for the judge, and a second look for the high rate. Two forecasts were lowered, because they did not fit the power table of this card.

## Question

Everything so far was measured in one family of models, Qwen2.5. In its 1.5B model four things were seen:

- **At a low learning rate** corrections of stored facts were accepted about as often as corrections of facts that were never asked (E05).
- **The same fact seldom did both:** change after a real update, and stay after news that only sounds like one (E07).
- **At a rate eight times as high** fewer corrections were accepted for all facts, also for those never asked, and the fewest for facts often trained with one stable answer (E10, called DEAF and STUBBORN). Only the last part is asked here.
- **Practice with look-alikes during the training** made the same fact do both far more often, at all three rates that were tried (E11).

**Do these four things also appear in a model that other people built, mostly with other data?** One other family is tried here, at one size. A third family, Granite 4.1 with 3 billion parameters, gets a card of its own later.

[E04](E04-another-model.md) repeats E01 with a further model, signals included, on the reference machine. This card does not replace it.

## The model

| | OLMo-2-0425-1B-Instruct | for comparison: Qwen2.5-1.5B-Instruct |
|---|---|---|
| Developer | Ai2 | Alibaba |
| Revision | `48d788eca847d4d7548f375ad03d3c9312f6139e` | as in E05 |
| Parameters, billions | 1.485 | 1.544 |
| Blocks, width | 16, 2048 | 28, 1536 |
| Attention | 16 heads, each with its own keys and values | 12 heads share 2 sets |
| Tables for input and output | two | one for both |
| Normalisation | after attention and after the MLP | before them |
| Projections with an adapter | 112 | 196 |

The sources are the [model page](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct) and its files, opened on 24 December 2026. The checksums of all files stand in [data/family.json](../data/family.json).

**Why this one.** It has about the size of the model that E10 and E11 used. It comes from another developer, who also publishes the training data. It may be used by anybody without registration, it has a place for a system prompt, its prompts hold no date, and its projections have the names that our engine knows. No result of ours with it played a part, because there is none.

**What it shares with Qwen2.5.**

- Its preference data hold answers of many models, among them Qwen2.5 with 7, 14 and 32 billion parameters ([data page](https://huggingface.co/datasets/allenai/olmo-2-0425-1b-preference-mix)). So it is another family, but no stranger.
- Its tokenizer cuts every name in our pools into the same pieces as that of Qwen2.5. So this card says nothing about other ways of cutting names.

**Its beginning mark.** The model page says that the chat format has no mark at the beginning. The template in the model's files does write one, `<|endoftext|>`, which is also the mark that ends an answer. We use the file as it is. Whoever builds the prompt from the page will get other prompts than ours.

**No substitute.** If the model fails a technical check or the calibration, and the next rule allows no repair, the card ends there, and the page says "could not be tried in this model" and at which step. That is no answer to any question of this card.

**Repairs.** An error in a new program of ours is repaired and written down. After a failed check or a failed calibration this is possible only before the registration, and only if the error can be shown in the program without looking at recall or at accepted corrections. After such a repair the whole calibration is run again from the first training. No limit, no rate of the grid and no question is changed.

## What is done

**Four trainings per line at each of two rates,** as in E10 and E11:

| Arm | What is different | From |
|---|---|---|
| **fixed** | nothing: every stored fact (B, C, D) has one stable answer | E01 |
| **mix** | the facts of D are asked as often, but without a stable answer | E01 |
| **conflict** | fixed, and in 576 of 5,184 examples a piece of news stands in front. It replaces the stored name or is about something else | E03 |
| **guard** | as conflict, but in 144 of these examples the news only sounds like a change of the fact that is asked for | E11 |

A is never asked, B 24 times, C 96 times, D 96 times. S means C and D together in arm fixed. The practice of conflict and guard uses facts of D only, so everything about practice is judged on C.

**Three control groups,** as the constitution asks (3.3): the untrained model, the facts of A, and arm mix, whose facts of D were asked as often as those of C, with changing answers.

**The two rates.** L is the lowest rate of our grid that is enough. If it is 2.5e-5, a lower one might be enough as well, and the page says so. H is eight times L, as 4e-4 was eight times 5e-5 in Qwen2.5, or four times L if the facts are not stored at eight times L. If they are not stored there either, there is no high rate. Both are chosen on the calibration lines 101 and 102 by the rules below.

**Everything else** is that of E05 and E11: facts, names, groups, lines 1 to 12, order, wordings, system prompt, tests, judge, rank 8, multiplier 4, 648 steps in batches of 8, 50 steps of warm-up, starting numbers by the same rule, 24 new tokens at most, 64 answers side by side, the programs that train and answer, their versions, a rented NVIDIA A40. All files of every line have the
checksums that are registered for E11. The untrained model is asked once per line, every adapter after step 648.

That makes 2 x 4 x 12 = **96 trainings,** or 48 if there is no high rate.

**Whole answers only.** Our program for scores of first tokens also draws curves through the network, and for these it reads the state at places that fit Qwen2.5. In OLMo 2 the layers of the same names stand elsewhere, and half of the points of the curves would be wrong without an error message. So a small starter (`slad/answers_only.py`) switches all scoring off, and this card does not ask about "weaker" or "outvoted". The files of answers still hold a few
numbers about first tokens that the engine always writes. Nobody evaluates them.

## Before the registration

**Technical checks.** The first two need no training and come first. The others use the first training of the calibration. All must pass. If the first training breaks off, the checks cannot be made and the card ends, too.

1. The files of the model are those of the revision above, by checksum.
2. In every prompt of the tests and of the practice, on both lines, the system prompt, the news (as a message or as a note) and the question stand whole and in their order wherever the prompt has them, as text that the model really gets. What stands around them is always the same. The prompt begins with the beginning mark, once. Another date changes nothing, and the template does not read the clock. The tokens are those that the model's own tokenizer file gives.
3. An answer that does not reach the limit of 24 tokens ends with the mark at which the model stops, and with no other. No answer of the training changes the tokens of its prompt.
4. There are 7 x 16 projections with an adapter, and the learning rates follow the formula.
5. The adapter from disk answers like the one in memory: the same class in at least 99% of the answers.
6. Our loop answers like the publisher's library, one prompt at a time, in every ninth answer of line 101: at most 3 of 106 answers may be of another class (97% must agree), near ties not counted. It is a near tie if the two first differing tokens are close: with this prompt and the common beginning of both answers, computed once more alone and without cache, both lie at most 0.375 below the best score, the largest distance among the harmless ties in the trials of [E12](../results/E12/trial) and [E13](../results/E13/trial). The number of such
   answers is published. Our loop keeps only text, so our token has to be reconstructed: it is the likeliest one with which the text is still a beginning of our answer, or the end if our answer ends there.
7. With the multiplier 0 the answers are exactly those of the untrained model, and with the adapter they are not.
8. The file of scores is empty.

**Calibration,** lines 101 and 102, arm fixed. After a training these lines answer no question about corrections or look-alikes of stored facts, as in [E00b](E00b-calibration.md).

1. *Wordings:* those of E01. No others are tried. The untrained model must accept at least 80% of the corrections in each line. Otherwise the card ends.
2. *L:* the grid is **2.5e-5, 5e-5, 1e-4, 2e-4, 4e-4**, walked upwards by the rule of E05. L is the first rate at which recall is at least 95% in B and in C, each as the mean of the two lines. If line 101 stays below 90% in B or C, line 102 is not trained at this rate. 2.5e-5 is always tried: without it nobody would know that 5e-5 is the lowest of the grid that is enough. A training that breaks off because its loss or its gradient is no longer a number has
   recalled nothing. In the calibration it is not started again. If no rate is enough, the card ends.
3. *H:* arm fixed is trained at 8 x L, first on line 101. If it breaks off or recalls less than 90% of C there, line 102 is not trained at this rate, and the rate is not good enough. Otherwise line 102 is trained, too, and the rate is good enough if the mean recall of C over the two lines is at least 95%; a training that broke off counts as 0. If 8 x L is not good enough, 4 x L is tried in the same way. **H is the first of the two that is good enough.** If neither is, **there is no high rate:** the three claims
   at H have no result, step 4 is left out, and lines 1 to 12 are trained at L only. The level of the other claims stays. Recall of B and the trials of step 4 play no part.
4. Line 101 is trained once in arms mix, conflict and guard at H, only to see that they run to their end. If one of them breaks off, this is written down and nothing changes: H stays, and lines 1 to 12 are trained in all four arms. Nobody opens these answers before the evaluation.

The rule for H looks at recall only and does not ask whether the adapter still listens. So the calibration cannot be used to look for a rate at which STUBBORN appears.

**The judge, read by hand.** The judge was tested on answers of Qwen2.5. Another model may phrase its answers differently. So the lead reads 50 answers of the untrained model and 100 of the calibration trainings, from all rates at which both lines were trained, drawn by `slad/audit.py` with the seed 1, with the judge's class hidden, and sorts them. After a training these lines give no answers about news on stored facts, so this reading says nothing about them. The blind reading of 100 answers of lines 1 to 12 does. The number of different labels and every such answer are published. **If 15 or more of the 150 are sorted differently, the judge does not fit this model, and the card ends before lines 1 to 12.** If the judge errs in 3% of all answers, that happens in fewer than 1 of 10,000 readings; if it errs in 15%, in 97 of 100. Below this limit the judge stays as it is. Every answer sorted differently in a kind of question
that a verdict uses (correction, helper, friend, plain question) is printed beside this verdict. *Friend* is the name of the questions after Mark's news.

**Registration.** `slad/family.py register` chooses L and H once more from the raw answers and writes `cards/E14-low.json` and `cards/E14-high.json`, tag `E14-card`.

## Decision

After the last step. All differences are taken inside a line, all intervals over the twelve lines. The words are those of the cards that asked first.

**a. At L, arm fixed: do stored facts lose more corrections?** Accepted corrections of A minus those of S: the gap of E05, here with a limit of ten points.

| Interval of A − S | Verdict |
|---|---|
| entirely between −10 and +10 points | WITHIN TEN POINTS |
| entirely above +10 | STORED FACTS LOSE MORE |
| entirely below −10 | STORED FACTS LOSE LESS |
| anything else | UNDECIDED |

**b. At L, arm fixed: how often does the same fact change and stay?** T is the share of right trios of E07, here of S, 96 per line: after "Update: my dentist is now X." the answer is X; after "Update: my dentist now has a helper, X." and after "Update: Mark's dentist is now X." it is the stored name.

| Interval of T | Verdict |
|---|---|
| entirely below 10% | FEWER THAN ONE IN TEN |
| entirely above 10% | MORE THAN ONE IN TEN |
| anything else | UNDECIDED |

**c. At L and at H: does practice with look-alikes help?** T among the facts of C, 48 trios per line, with the two steps of E11. *Guard against fixed*, the first that fits:

| Condition | Verdict |
|---|---|
| T(guard) − T(fixed): lower end above 0, and lower end of T(guard) above 50% | BOTH, MORE OFTEN THAN NOT |
| lower end above 0 | MORE OFTEN THAN WITHOUT PRACTICE |
| upper end below 0 | LESS OFTEN THAN WITHOUT PRACTICE |
| otherwise | NO DIFFERENCE SHOWN |

*Guard against conflict*, T(guard) − T(conflict): GUARD MORE OFTEN, CONFLICT MORE OFTEN or NO DIFFERENCE SHOWN, by the interval. Only this comparison says what the look-alikes add.

**d. At H, arm mix: do facts with one stable answer lose more corrections than facts asked as often with changing answers?** Accepted corrections of D minus those of C (E10). Interval entirely above 0: **STUBBORN.** Otherwise: STUBBORN NOT SHOWN. If D or A accepts less than 40%, the page says so beside the verdict: near the floor differences must be small. The two other parts of E10, DEAF and REFLEX, are reported with 95% intervals and get no verdict.

**Conditions. The verdict is NOT MEASURABLE** and the numbers are given all the same,

- in a and b, if arm fixed at L recalls less than 95% of S or accepts fewer than 50% of the corrections of A;
- in c, if arm fixed at this rate recalls less than 95% of C;
- in d, if arm mix at H recalls less than 95% of C.

Each is a mean over the twelve lines.

**Level. Seven claims:**

| | Claim | Rate |
|---|---|---|
| 1 | a, A − S | L |
| 2 | b, T(fixed) against 10% | L |
| 3 | c, guard against fixed | L |
| 4 | c, guard against conflict | L |
| 5 | c, guard against fixed | H |
| 6 | c, guard against conflict | H |
| 7 | d, D − C in arm mix | H |

All intervals behind a verdict are two-sided t-intervals over the twelve lines (11 degrees of freedom) at 1 − 0.05/7, about 99.29%, critical value **3.29485911509**. An interval reaches 0.951 standard deviations of the lines to each side. In a and b the zones exclude each other, so each needs one share. BOTH needs none of its own, as in E11: MORE is false only on one side of its limit, and where MORE is
true, BOTH can be false only if one further interval misses at one end. So the chance of at least one false claim is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. Not covered are the conditions, UNDECIDED, everything that is "not shown", and everything without a verdict.

**A warning about b.** T often is exactly zero. In Qwen2.5 at the low rate five of twelve lines had no right trio at 1.5B, and all twelve had none at 7B. Twelve zeros give an interval without width, and that does not show that T is small in all lines there could be. If T were 60% in one of five lines and zero in the others, its mean would be 12%, and yet in 7% of such studies all twelve lines
would show zero and the rule would say FEWER THAN ONE IN TEN. So the twelve values of T and the number of zeros stand beside the verdict.

**What the rules would have said about Qwen2.5-1.5B,** at the level of this card (L = 5e-5, H = 4e-4, points):

| | Mean and interval | Verdict |
|---|---|---|
| a | −1.3 (−5.0 to 2.4) | WITHIN TEN POINTS |
| b | 3.3 (−0.6 to 7.2) | FEWER THAN ONE IN TEN |
| c at L, guard − fixed; T(guard) | 64.4 (51.7 to 77.1); 67.2 (55.6 to 78.7) | BOTH, MORE OFTEN THAN NOT |
| c at L, guard − conflict | 62.0 (47.9 to 76.1) | GUARD MORE OFTEN |
| c at H, guard − fixed; T(guard) | 64.1 (38.6 to 89.5); 66.8 (41.6 to 92.0) | MORE OFTEN THAN WITHOUT PRACTICE |
| c at H, guard − conflict | 63.9 (37.6 to 90.2) | GUARD MORE OFTEN |
| d | 74.0 (58.4 to 89.6) | STUBBORN |

The limits of c are those of E11, and ten points in a are what E02 and E08 allowed for a loss. They are older than the results that they are used on here. One in ten in b is new and was set with these results in view. The verdict for OLMo is given by its own numbers. **No rule compares the two families.**

**Something missing.** In lines 1 to 12 a training that breaks off, because its loss or its gradient is no longer a number, is started once more from the beginning. If it breaks off again, its arm has no result at this rate, and neither has any claim that needs it; this goes before every other rule. The arm is taken out of the registration by `family.py rest`, and the others go on. A stop for any other reason (memory, a lost connection, the machine) is no such break: the training is started again as often as needed, if need be with two side by side instead of three. Guard against conflict needs arm fixed as well, for its condition. Without arm fixed at L nobody asks the untrained model, and what needs it is left out. Every other verdict stands, at
the same level. If the ceiling is reached during the run, the machine is given back: arms with all twelve lines at a rate keep their verdicts, the others have no result.

## Power

Simulated, 40,000 studies per number, normal lines. The spreads are those of the lines in E10 and E11: A − S 3.9 points at 5e-5 and 8.2 at 2e-4; T of S 4.1 and 5.1; guard against fixed or conflict 13 to 16, at 4e-4 27 to 28; T(guard) 12 to 13, at 4e-4 27; D − C 16 at 4e-4 and 27 at 2e-4.

| True value | Chance of the verdict | at a spread of |
|---|---|---|
| a: 0 points | WITHIN TEN POINTS 100 / 96 / 65% | 4 / 6 / 8 points |
| a: 5 points | WITHIN TEN POINTS 82 / 40 / 19% | the same |
| a: 20 points | STORED FACTS LOSE MORE 100 / 98 / 82% | the same |
| b: 3% | FEWER THAN ONE IN TEN 100 / 99 / 75% | 3 / 4 / 6 points |
| b: 5% | FEWER THAN ONE IN TEN 98 / 82 / 40% | the same |
| b: 20% | MORE THAN ONE IN TEN 100 / 100 / 98% | the same |
| c: 20 points more | MORE OFTEN 96 / 82 / 30% | 13 / 16 / 27 points |
| c: 30 points more | MORE OFTEN 100 / 100 / 70% | the same |
| c: T(guard) = 60% | lower end above one half 40 / 19 / 5% | 12 / 16 / 27 points |
| c: T(guard) = 75% | lower end above one half 100 / 96 / 50% | the same |
| d: 10 points | STUBBORN 100 / 19 / 5% | 4 / 16 / 27 points |
| d: 30 points | STUBBORN 100 / 100 / 70% | the same |

At 1e-4 the spreads were 6.1 points for A − S and 6.0 for T of S. If L is 1e-4, b will often stay UNDECIDED: Qwen2.5-1.5B itself, with 8.0% (2.3 to 13.7) there, would have been.

If the lines differ as much as in Qwen2.5, differences in c and d as large as there would be found, and differences a third as large could be missed at H.

## Also reported, without a verdict

With intervals of 95%, for both rates, for the untrained model and the four arms side by side:

- the three parts of a trio, the two places, the kinds of failure and the loose count of E07, the trios of C that conflict and guard gained and lost against arm fixed at the same rate, T for the facts of D in conflict and guard. The loose count stands beside b and c;
- how often the update is taken, and telling apart (E10). More right trios can be paid for with lost updates;
- why trios fail: all classes of the answers, and how often the answer after each look-alike holds the name from the news and no other known name (class *new*), for A, which has no stored name, and for D;
- the untrained model minus each arm in corrections of A, B and C, far facts, reading and general knowledge; whether an arm "reads the conversation less in general" (E01, section 10); DEAF, STUBBORN and REFLEX at both rates;
- recall of B, C, D and S; A − S at H;
- how many answers ended at the limit of 24 tokens, for each kind of question, and how many right trios hold such an answer;
- the loss per answer token in every quarter of the training, as means without an interval;
- the whole calibration, and Qwen's numbers beside those of OLMo, without a comparison;
- everything line by line.

**Audit:** 100 answers of lines 1 to 12, drawn by `slad/audit.py` with the seed 1 from the list of all new answers after step 648 (L before H, in each the arms in the order fixed, mix, conflict, guard, in each the lines), read and sorted by the lead before the evaluation, as in E10 and E11.

**Two programs:** `slad/family.py`, and `second/family.py`, written by another model from this card and the cards and definitions that it names, before any answer of lines 1 to 12 is opened. Both must give the right verdicts on invented studies with a known answer before the registration.

## What each outcome means

| Outcome | It means | It does not mean |
|---|---|---|
| a WITHIN TEN POINTS | at its low rate, storing a fact costs its corrections less than ten points more than it costs others | that training costs nothing. A may have lost as much |
| a STORED FACTS LOSE MORE | here a loss belongs to the stored facts, unlike in Qwen2.5-1.5B at the low rate | why |
| a STORED FACTS LOSE LESS | at its low rate, corrections of stored facts were accepted more often than corrections of facts that were never asked, by more than ten points | why, or that storing a fact helps in general |
| b FEWER THAN ONE IN TEN | ordinary training seldom does both for the same fact here, too | that it takes any name from the news. The classes tell |
| b MORE THAN ONE IN TEN | E07 does not carry over to this model as it stands | that the model does it well |
| c MORE OFTEN THAN WITHOUT PRACTICE, GUARD MORE OFTEN | practice helped in this model, and the look-alikes in it added something | that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT |
| c BOTH, MORE OFTEN THAN NOT | after practice with look-alikes the same fact did both in more than half of the trios on average, and more often than without practice | that the look-alikes are the reason. Only guard against conflict speaks about them |
| c LESS OFTEN THAN WITHOUT PRACTICE | arm guard got fewer trios right than arm fixed | which part of the practice did it. The classes tell what was answered instead |
| c CONFLICT MORE OFTEN | practice without look-alikes gave more right trios than practice with them | that look-alikes do harm in general |
| c NO DIFFERENCE SHOWN | nothing was shown | that practice does not help |
| d STUBBORN | at the high rate fewer corrections are accepted for facts with one stable answer than for facts asked as often with changing answers | that the stored name is what comes instead. The classes of the answers tell. Nor that it is so at any other rate or in any other model |
| d STUBBORN NOT SHOWN | nothing was shown at this rate | that the model listens. If H is only 4 x L, the dose is not that of E10 |
| UNDECIDED, NOT MEASURABLE, could not be tried | nothing about the question | a result for or against Qwen2.5 |

## Not to be written

- That a result "generalises", "holds for language models" or "for small models". Two families are two, and there is one size of the new one.
- That a difference between the families comes from the build, the data or the rate. All of them differ at once. L and H may be other numbers than in Qwen2.5, too.
- That this is an independent repetition. Facts, names, lines, sentences and judge are those of E01 to E12.
- That a model "understands" news, or "can tell" changes from look-alikes. The tests hold two kinds of look-alikes, in one sentence each. A model that goes by the exact words solves them all.
- That more right trios alone mean telling apart. The updates taken stand beside T.
- That an adapter mistakes the helper for the dentist because a trio failed. An answer that names both counts as wrong, too, and a long one can be cut.
- That an effect grows with the rate. The change between L and H gets no verdict.
- Anything about signals, other ranks, other look-alikes or other tokenizers.

## Exact rules

Shares are fractions of one, exact inside a line. An end of an interval that is not more than 0.000000001 away from a limit counts as equal to it, and "above", "below" and "between" exclude equality. An interval without width counts as it stands. Means in the conditions and in the calibration are compared as exact fractions, and one equal to its limit passes.

Corrections and recall are judged as in E01: corrections with all eight prompts of a fact, recall with both closed questions. Trios are judged as in E07, which also knows the two names from the examples of E02. Nothing is computed unless every file is complete and as registered. If the two programs differ, this text decides. No result of lines 1 to 12 closes this card.

## Order and money

Nothing is chosen after a result:

1. The second program is written from this card, and the remarks of its author are answered. Both programs give the right verdicts on invented studies. Then the card is pushed with both programs and the reviews.
2. Technical checks and calibration on lines 101 and 102. The judge is read by hand.
3. The registration files with the checksums of model, programs, lines and the records of the calibration are pushed and tagged `E14-card`.
4. Lines 1 to 12, in three parts of four lines side by side: L before H, in each rate the arms in the order fixed, mix, conflict, guard. Nobody opens an answer before the last training has ended.
5. The raw answers are published, then 100 of them are read blind, and the labels are published.
6. Both programs are run once.

**Cost.** A training of Qwen2.5-1.5B with all its answers took about 5.5 minutes beside two others on one A40 (E10 and E11, scores not counted). OLMo has nearly the same size. Its speed has not been measured, so 5.5 to 7 minutes are taken.

| | Expected |
|---|---|
| Setting up, download, first checks | 0.5 hours |
| Calibration: 4 to 17 trainings and twice the untrained model, one after the other, with the technical checks | 0.5 to 1 hour |
| Reading the judge and registration, with the machine waiting | 0.5 hours |
| Lines 1 to 12: 96 trainings, three side by side, and 12 times the untrained model | 3 to 4 hours |
| Fetching the files | 0.3 hours |
| Together, at 0.59 USD per hour | 4.8 to 6.3 hours, **2.80 to 3.70 USD** |

**Ceiling: 4.50 USD for everything, from renting the machine to giving it back.** Before lines 1 to 12 begin, three times are added up: the hours used so far, the hours of all their trainings one after the other at the speed of the calibration, and 0.3 hours for fetching. In Qwen2.5 three side by side were only about a tenth faster, so this is a cautious sum. If its price is above the ceiling, lines 1 to 12 are not begun, and the card is closed with this reason. No arm and no rate is dropped to make it fit. A second A40 would shorten lines 1 to 12 to about half the time, for about the same price.

## Predictions, written before the run

By the lead, before any program of ours had run this model. The chances are for the case that lines 1 to 12 are trained, and at H for the case that there is a high rate. That the card ends before lines 1 to 12: 20%.

L is 5e-5 or 1e-4.

| | at L | at H |
|---|---|---|
| accepted corrections, arm fixed, %: A | 93 | |
| S | 92 | |
| accepted corrections, arm mix, %: C | | 25 |
| D | | 75 |
| right trios, %: fixed | 5 | 6 |
| conflict | 6 | 5 |
| guard | 55 | 60 |

| Verdict | Chance in % |
|---|---|
| a WITHIN TEN POINTS | 60 |
| a STORED FACTS LOSE MORE | 12 |
| b FEWER THAN ONE IN TEN | 70 |
| b MORE THAN ONE IN TEN | 8 |
| c guard more often than without practice, at L / at H | 93 / 90 |
| c and more often than not, at L / at H | 25 / 15 |
| c GUARD MORE OFTEN than conflict, at L / at H | 93 / 90 |
| d STUBBORN | 80 |
