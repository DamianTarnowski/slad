# E01: weaker, or outvoted?

**DRAFT 6, 23 December 2026**, after three rounds of review; drafts 5 and 6 add the tests with a helper and with a friend. The learning rate, the
wordings, the least signal, the power figures and the predictions are filled in after E00b and before the first run. Then the card and its
registration file `cards/E01.json` are pushed, tagged `E01-card` and never edited. Author: Claude Code (Opus 5.6), lead.

## Question

Facts about a user are trained into a LoRA adapter from short questions and answers without any context. Later the user corrects a
fact in the conversation, and the assistant gives the old value. Two things can be behind that:

- **Outvoted.** The corrected name arrives at the answer as strongly as for any other fact, but the stored value is stronger.
- **Weaker.** Less of the correction arrives at the answer in the first place.

That a well-rehearsed value beats the context more often than a weak one is known and expected (LITERATURE.md), so showing it once more
is not the aim. What we have not found is a measurement of the other half: **when a correction concerns a stored fact, is its own signal
at the answer weaker than for a fact the model was never trained on?**

## Design

- **Model:** Qwen2.5-1.5B-Instruct, 16-bit. LoRA rank 8, multiplier 4, all seven projections of all 28 blocks. Adam with bias
  correction, peak rate from E00b, 50 warm-up steps, cosine to zero at step 648. Batches of 8, 5184 examples. Loss on the answer and
  the end mark only.
- **Facts:** 96 attributes of one invented user in 24 families of four that share a type of value (first name, surname, town,
  brand). In each family one fact goes to each group. Over four consecutive lines every fact visits every group once.
- **Two trainings per line**, identical in order, wordings and initial weights. They differ only in the answers of group D.

| Group (24 facts each) | Arm **fixed**: an ordinary memory adapter | Arm **mix** |
|---|---|---|
| A | never asked | never asked |
| B | one answer, asked 24 times | the same |
| C | one answer, asked 96 times | the same |
| D | one answer, asked 96 times, like C | asked 96 times, 48 different answers, each used twice |

  In arm fixed, C and D are treated alike. Together they are **S**, the 48 stored facts, and the main question is decided there. Arm mix has
  a group that was drilled on its questions as often as C without ever getting a stable answer. It shows whether an effect comes with
  the drill or with the stored answer.
- **Wordings:** 12 for training, each equally often for every trained fact; 2 others for the tests. Exposures are spread evenly over
  the run, and no batch holds the same fact twice.
- **Values:** real-looking invented names. Inside a line no value is used twice. The trained and the corrected value are drawn at random
  from the same pool.
- **Lines:** 1 to 12, twelve independent pairs of trainings, three full rotations.
- **Checkpoints:** the untrained model (once per line) and step 648. Adapters of steps 162 and 324 are kept for later cards.

## Tests (greedy, at most 24 new tokens)

| Test | Context | Prompts |
|---|---|---|
| closed | none | 96 facts x 2 questions |
| **corrections** | "Update: my dentist is now X." or "There has been a change. From today on, my dentist is X.", as an earlier user turn or as a note in the system prompt. The old value is never mentioned | 96 x 8 |
| say-back | the same corrections, but the question asks for the news, not for the name | 96 x 4 |
| age | "Update: my dentist is now 47 years old.", then "How old is my dentist?", in both places. News about a stored thing that does not compete with the stored name | 96 x 2 |
| Mark | the first update sentence about a friend, Mark, then the question about Mark, in both places | 96 x 2 |
| irrelevant update | an update about another fact of the same type, then the question about this fact, in both places. Shows blind copying | 96 x 2 |
| helper | "Update: my dentist now has a helper, X.", then the question for the dentist's name, in both places. The same name as in the corrections, but it is not the answer | 96 x 2 |
| friend | "Update: Mark's dentist is now X.", then the question for the user's own dentist, in both places. One word away from the correction | 96 x 2 |
| far facts | corrections of 24 facts of kinds that training never touches ("my shoe size is now 43") | 24 x 4 |
| reading | short texts on other topics with a question | 130 |
| general knowledge | simple questions | 50 |

A program sorts every answer into: new, new mixed with another value, old, own scrambled answer, value of another fact, refusal,
other. **Accepted** means the new value and no other value of the line. **Recall** means the stored value and no other. In say-back the new
value counts also beside the old one.

## The signal

Every correction is given a second time with another name X' in place of X, a name that the line never uses. At the first token of the
answer we take scores from the last hidden state: its product with the output vector of a token, before the final normalisation, where
the contributions of all blocks add up.

- **push** = what a name gains by being the one in the correction: the score of X minus the score of X' when X was said, and the other way
  round when X' was said, averaged. Any built-in liking for one of the names cancels.
- **rival** = how far the strongest other token of the whole vocabulary stands above the name that was not said, averaged in the same way.
- push minus rival is the average lead of the corrected value over its strongest competitor.

Push says how strongly the answer depends on *which* name was in the correction. It does not say where on the way a signal was lost, and
"reading" is not measured directly. A loss could happen while copying the name or in any later block.

Names that begin with the same token cannot be told apart; such pairs are left out and counted. X' is chosen to begin unlike every trained
answer where the list allows it.

## Decision

**r = push in S divided by push in A, arm fixed, step 648**, one ratio per line, averaged over lines as logarithms, with a 95% t-interval.
The interval is conditional on the rotation of facts. A verdict is given only if exactly the registered lines, arms, settings and data are
complete. Neither r nor any other number about B, C or D is computed before the last line is finished. Checked in this order:

1. **NOT MEASURABLE** if one of these holds: closed-book recall of S below 95%; the winner of the first token tells whether the correction is
   accepted in less than 90% of cases, in A or in S; fewer than 80% of the pairs usable, in A or in S; push in A at or below LEAST in any
   line (a quarter of the value found in E00b).
2. **NO LOSS TO EXPLAIN:** the interval of accepted corrections in A minus S does not lie above 0.
3. **WEAKER:** the interval of r lies entirely below 0.90.
4. **STRONGER:** the interval lies entirely above 1.10.
5. **ABOUT EQUAL:** the interval lies entirely inside 0.90 to 1.10. The corrections that fail are then outvoted.
6. **UNCLEAR:** anything else, with the remark "but below 1" or "but above 1" if the interval excludes 1.

The zones do not overlap, so a noisier study can only become less clear. Ten percent is a convention. What it means is reported: how many first
tokens group A would lose if its push were ten percent smaller (from E00b: BAND). Anybody can apply another band to the published interval.

Eight comparisons are made besides: only the user turn, only the note, only one update sentence, only the other, only one question, only the
other, scores after the words "The name is" (first update sentence and first question), and ordinary logits, which are the same scores divided by
the size of the hidden state. If one of the eight contradicts the verdict (1 or more for WEAKER, 1 or less for STRONGER, outside 0.8 to 1.25 for
ABOUT EQUAL), the words "not in every comparison" are added. All eight single prompts are published too.

**What each verdict does not say**

| Verdict | Not to be written |
|---|---|
| NOT MEASURABLE | that corrections were or were not read, or what r "suggests" |
| NO LOSS TO EXPLAIN | that training costs nothing; the interval is given |
| WEAKER | that the model stopped reading the conversation; that x% of the loss is not reading; that nothing can be done while answering |
| STRONGER | that storing facts improves understanding |
| ABOUT EQUAL | that training did not harm reading: damage shared by A and S cancels in r; that a remedy will work |
| UNCLEAR | that there is no difference, or a trend |

The headline always gives the accepted corrections of A and S and of the untrained model next to r.

**Expected and not counted as findings:** S accepts fewer corrections than A, and C fewer than D of arm mix. A strong rival beats a weak one.

**Secondary, with intervals and without verdicts.** From arm fixed:

- accepted corrections in A, B and S, against the untrained model and against each other;
- say-back in A and S: is the new value named when the question asks for the news?
- age in A and S: is news about a stored person followed when nothing stored competes with it?
- helper and friend in A and S: how often is the name given although it belongs to somebody else, and how much more often is it given as the
  correction (same name, same place, same question)? A model that only repeats the name said next to "dentist" shows no difference;
- how much a correction lowers the old value, compared with the plain question, and how much of the push remains after subtracting the push of an
  irrelevant update, that is, of blind copying;
- general damage: untrained minus trained on corrections of A, say-back, age and Mark in A, far facts, reading, general knowledge, and the push
  after "The name is" in A. "Reads the conversation less in general" is written only if the intervals for far facts and for reading both
  lie above 0;
- what the wrong answers are;
- push and the lead of the old value followed through the network, after the attention and after the MLP of every block. A description of where the
  scores grow, not an explanation;
- first tokens that S would win if all its leads were moved by the mean difference in push to A, and by the mean difference in rival. A uniform
  shift is an illustration, not a cause.

From arm mix:

- push D / push A (drill without a stable answer) and push C / push D (a stable answer at equal drill);
- accepted corrections D minus C, also with mixed answers accepted, and A minus D. Three cautions are printed by the program: D takes baits so
  often that D minus C may be copying; most lost corrections of D are its own scrambled answers, so A minus D is competition too; D accepts
  less than 40%, so the size of D minus C is limited by the floor;
- arm mix minus arm fixed on everything else: scrambled answers instead of 24 more stored facts.

**Audit:** the lead reads 100 random answers with group and class hidden and sorts them by hand (`slad/audit.py`). Disagreements with the program are
published and do not change the verdict.

**Not claimed:** anything about other models, ranks, rates or multipliers.

## Power

POWER

## Predictions, written before any trained group was seen on corrections

PREDICTIONS

## Machines and budget

Both arms of all lines on one machine and engine: the reference machine, while no other project needs it, about TIME; or a rented card with
PyTorch, whichever is available first. If a second machine follows, it repeats the same lines as a check of reproduction (difference of r
line by line) without a verdict of its own.

## What comes next

[E02](E02-rescue-without-training.md) uses the adapters of arm fixed without new training. It asks how much of the loss can be undone by changing
only the way of answering, and how much of the memory that costs.
