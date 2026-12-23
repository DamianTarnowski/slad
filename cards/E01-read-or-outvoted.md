# E01: not read, or outvoted?

**DRAFT 3, 23 December 2026**, after two rounds of review. The learning rate, the wordings, the power figures and the predictions
are filled in after E00b and before the first run. Then the card and its registration file `cards/E01.json` are pushed and never
edited. Author: Claude Code (Opus 5.6), lead.

## Question

Facts about a user are trained into a LoRA adapter from short questions and answers without any context. Later the user corrects a
fact in the conversation, and the assistant gives the old value. Two things can be behind that:

- **Outvoted.** The correction reaches the answer as strongly as ever, but the stored value is stronger.
- **Not read.** Less of the correction reaches the answer in the first place.

That a well-rehearsed value beats the context more often than a weak one is known and expected (LITERATURE.md), so showing it once more
is not the aim. What we have not found is a measurement of the other half: **does the signal from the conversation itself get weaker
when it concerns a stored fact?** The answer decides which remedies have a chance. An outvoted correction can in principle be rescued
while answering, without any training. One that was not read cannot.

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
| D | one answer, asked 96 times | asked 96 times, 48 different answers, each used twice |

  The main question is decided in arm fixed. Arm mix has a group that was drilled on its questions as often as C without ever getting
  a stable answer. It shows whether a weaker signal comes with the drill or with the stored answer.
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
| Mark | the first update sentence about a friend, Mark, then the question about Mark, in both places | 96 x 2 |
| irrelevant update | an update about another fact of the same type, then the question about this fact, in both places. Shows blind copying | 96 x 2 |
| far facts | corrections of 24 facts of kinds that training never touches ("my shoe size is now 43") | 24 x 4 |
| reading | short texts on other topics with a question | 130 |
| general knowledge | simple questions | 50 |

A program sorts every answer into: new, new mixed with another value, old, own scrambled answer, value of another fact, refusal,
other. **Accepted** means the new value and no other value of the line. In say-back the new value counts also beside the old one.

## The signal

Every correction is given a second time with another name X' in place of X, a name that the line never uses. At the first token of the
answer we take scores from the last hidden state: its product with the output vector of a token, before the final normalisation. There
the contributions of the conversation and of the weights add up. The normalisation divides all scores by one number and changes neither
the winner nor any sign.

- **push** = what a name gains by being the one in the correction: the score of X minus the score of X' when X was said, and the other way
  round when X' was said, averaged. Any built-in liking for one of the names cancels.
- **rival** = how far the strongest other token of the whole vocabulary stands above the name that was not said, averaged in the same way.
- push minus rival is the lead of the corrected value. It is positive exactly when that value wins the first token.

Pairs of names that begin with the same token are left out and counted. The same numbers in ordinary logits (after the normalisation) are
reported next to these, and so are scores taken after the words "The name is", where the untrained model can be compared too.

## Decision

**r = push in C divided by push in A, arm fixed, step 648**, one ratio per line, mean over lines with a 95% t-interval. The interval is
conditional on the rotation of facts. A verdict is given only if exactly the registered lines, arms, settings and data are complete.
Neither r nor any other number about B, C or D is computed before the last line is finished. Checked in this order:

1. **NOT MEASURABLE:** closed-book recall of C is below 95%, or the winner of the first token tells whether the answer is accepted in less
   than 90% of all corrections.
2. **NO LOSS TO EXPLAIN:** the interval of accepted corrections in A minus C does not lie above 0.
3. **READ AS WELL:** the interval of r lies inside 0.90 to 1.10. The correction of a stored fact reaches the answer about as strongly as that
   of an untouched fact, and it is outvoted.
4. **READ LESS:** the interval lies below 1. "Not in every wording" is added unless the mean ratio is below 1 in both places, with both update
   sentences and with both questions.
5. **READ MORE:** the interval lies above 1, with the same addition.
6. **INCONCLUSIVE:** anything else.

READ LESS does not say that the rival is unimportant, and where in the network the signal is lost is not measured. How much each half
matters is described by two rough estimates: how many corrections of C would win the first token if their push were raised by the mean
difference to A, and how many if their rival were as weak as in A.

**Expected and not counted as findings:** C accepts fewer corrections than A and than D of arm mix. A strong rival beats a weak one.

**Secondary, with intervals and without verdicts.** From arm fixed:

- accepted corrections in A, B and C, against the untrained model and against each other;
- say-back in A and C. If C names the new value there as often as A, the correction was available and the loss is tied to the trained kind of
  question;
- general damage: untrained minus trained on corrections of A, say-back of A, Mark, far facts, reading, general knowledge, and the push after
  "The name is" in A. "Reads the conversation less in general" is written only if the intervals for far facts and for reading both lie above 0;
- what the wrong answers are.

From arm mix:

- push D / push A (drill without a stable answer) and push C / push D (a stable answer at equal drill);
- accepted corrections D minus C, also with mixed answers accepted, and A minus D. Three cautions are printed by the program: D takes baits so
  often that D minus C may be copying; most lost corrections of D are its own scrambled answers, so A minus D is competition too; D accepts
  less than 40%, so the size of D minus C is limited by the floor;
- arm mix minus arm fixed on everything else: scrambled answers instead of 24 more stored facts.

**Audit:** the lead reads 100 random answers with group and class hidden and sorts them by hand. Disagreements with the program are
published and do not change the verdict.

**Not claimed:** shares such as "x% is not reading", anything about where or how the network does it, anything about other models, ranks,
rates or multipliers.

## Power

POWER

## Predictions, written before any trained group was seen on corrections

PREDICTIONS

## Machines and budget

Both arms of all lines on one machine and engine: the reference machine, while no other project needs it, about TIME; or a rented card with
PyTorch, whichever is available first. If a second machine follows, it repeats the same lines as a check of reproduction (difference of r
line by line) without a verdict of its own.
