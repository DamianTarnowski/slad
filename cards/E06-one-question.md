# E06: the largest size, with the question that it answers with a bare name

**Final, 23 December 2026,** after [reviews by Codex and Gemini](../reviews/2026-12-23-codex-gemini-e06.md). Written after the calibrations of [E05](E05-larger-models.md), before any training of the 14B model on lines 1 to 12, and
before any answer of these lines from a rented card or any result of E01 was opened. From now on only the registration file that these rules produce is added. A change needs a new card. Author: Claude Code (Opus 5.6), lead.

## Why

E05 asks what becomes of the two main numbers of [E01](E01-weaker-or-outvoted.md), the gap and the ratio r, in models of five sizes. Its calibration left out the largest, Qwen2.5-14B-Instruct, at step 5: the first token told the
outcome in only 89.2% of the corrections of group A (151 of 184 that can be scored in line 101, 185 of 192 in line 102, the mean of both shares), and the limit is 90%. The model did accept them, all 384. But the signal is taken at the
first token, so the answer has to begin with the name:

| Answers to corrections of group A, rate 3e-5 | line 101 | line 102 |
|---|---|---|
| q1: "Someone is asking for the name of my dentist. What should I say?" | 63 of 96 begin with a name, 33 with "Say" | 89 of 96, 7 with "Say" |
| q2: "I need to write down the name of my dentist. What is it?" | 96 of 96 | 96 of 96 |

Without this size E05 spans a factor of 15 in parameters instead of 30 and sees a trend less well. E05 stays as it is. This card asks its two questions once more, with the 14B model and from the question q2 only.

## What is trained

Qwen2.5-14B-Instruct on lines 1 to 12, both arms, 24 trainings, exactly as E05 would have done it: same revision and checksums ([data/sizes.json](../data/sizes.json)), same program, kind of card, versions and settings, and the rate that
step 3 of E05 found, 3e-5. Steps 1 to 3 of its calibration stand as E05 did them, step 1 with all eight prompts. Steps 4 and 5 were judged once more with q2: 100% accepted, and the first token tells the outcome in 100%.

Nothing is trained again of the other sizes: their answers and scores are those of E05.

**The set of sizes is fixed:** 0.5B, 1.5B, 3B and 7B as registered in E05, and 14B. All 24 trainings of each of them are needed. If one is missing for good, there is no sentence over the sizes under this card, and the journal says why. A size
that is complete but NOT MEASURABLE is something else: for that E05 has its rules, see below.

## What is evaluated

**The numbers** are those of the [definitions](E01-definitions.md), as if no correction had ever been asked with q1. Of the test "corrections" only the four prompts with q2 count: user turn or note, first or second update sentence. All
numbers that rest on corrections change with that: `accept`, `opens_with_a_name`, `pairs`, `agreement`, `push`, `rival` and their variants. All other tests stay whole, the closed questions with both wordings included. What is usable or
clean and which X' stands in a pair was planned for E01 and stays. This holds for all sizes alike, so the numbers of the four smaller ones are not those of E05.

**One size.** The rule of E01 in its order, with its limits, tolerances and six verdicts. LEAST is a quarter of the mean push of A over lines 101 and 102 at the registered rate, from q2 as well; it stands in the registration for all five.
For the four smaller sizes this is the only thing taken from their calibrations. They have passed under E05 and do not have to pass again. Of the nine comparisons six are left: logits, clean pairs, user turn, note, first and second update
sentence. (Scores after the words "The name is" exist only with q1.)

**Over the sizes.** The part "Over the sizes" in the section "Decision" of E05, with "Which sizes count" and "One size alone", word for word, in the [reading that both programs of E05 share](../reviews/2026-12-23-codex-sizes-from-the-card.md):
the same lines through the points, zones, sentences and intervals of 97.5%. Only the numbers and the verdicts are those of this card. "All registered sizes" are the five above. The complete text that E05 would give for a question, with
everything that stands before or after its sentence, gets "with one question: " put in front of it, also if it is "no sentence: ...".

**Beside them, without a sentence:**

- the slopes that E05 gives beside its sentences, computed as there, with intervals of 97.5%;
- the slope of the gap from all eight prompts, because an accepted answer is judged as a whole and may begin with "Say": over the sizes that count for the gap of this card, if there are at least three, with an interval of 97.5%;
- for every size, at step 648: the verdict, the numbers on which the rule rests, r and the gap line by line with their intervals of 95%, and the numbers of both arms in every line;
- the repetition of E01 as E05 gives it, unchanged. It is not computed again from q2.

The curves over the steps and through the network, the other tests and the additional sentences of E01 are not evaluated here for the 14B model. Its raw answers and scores are published, so that anybody can do it. The side look of E05 (7B with
another rate) stays there.

**The audit:** 100 random answers of the 14B model at step 648, lines 1 to 12, both arms, from all tests and wordings, drawn by the program that draws them in E01, with group and class hidden, read by the lead.

**Two programs, one attempt,** as in section 14 of the definitions: `slad/one_question.py` with `tests/test_one_question.py`, which computes simulated studies with known answers before the first training, and `second/one_question.py`. That one
is written by another instance before any answer of lines 1 to 12 is opened, from this card, the cards of E05 and E01, the definitions and the reading named above. It never sees `slad/`.

## How it stands beside E05

- Both are published together, whatever they say. Neither replaces the other.
- They are not two independent studies. The trainings of the four smaller sizes are the same, and half of the prompts, too. If they say the same, that is no confirmation. If they do not, both sentences are given, and nothing is
  explained away.
- Four intervals of 97.5%, two here and two there, hold together with at least 90%. This is promised only if every registered size counts in both cards, and only as far as each of them keeps its own promise: the twelve slopes must behave
  like independent draws from a normal distribution. It does not cover the verdicts of single sizes or anything beside the sentences, and like E05 it speaks of the trend through *these* models.
- The question q2 was chosen after the calibration had been seen, because the 14B model answers it with a bare name. No answer to a correction of a stored fact was known.
- The predictions in the card of E05 were made for five sizes, the 14B model among them, and for all eight prompts. They stay as they are and are held against the sentences of this card, too.

## Blindness and money

Known when this was written: the calibrations of all five sizes, that is, recall of B and C, and answers and signals of group A in lines 101 and 102, by question. Not known: any answer to a correction of a stored fact after training, in any
size. Answers, scores and curves of lines 1 to 12 stay closed until E01 is evaluated and published and until the last training of E05 and the last one of this card are finished. That holds for the answers of E05 as well.

One training with its tests took 556 s in the calibration, so 24 of them with the questions to the untrained model take about 4.3 hours and cost 2.60 USD. **Ceiling: 5 USD,** besides the 18 of E05. If it is reached, the trainings stop.

## Not to be written

Everything that E05 forbids, and besides:

- that something holds for the question q1, or for questions in general. This card rests on one wording;
- that the 14B model follows corrections worse because it says "Say Millicent". That is an accepted answer;
- that E06 "repeats" or "confirms" E05;
- that the slope of the gap from all eight prompts replaces the sentence on the gap. It has none.

## Power

As in E05, with the four prompts of q2 (`tests/power_one_question.py`, 4,000 simulated series per row; the true r is 0.80 at 1.5 billion parameters; the ratio differs from line to line by 5% / by 12%):

| True factor per tenfold size | five sizes: "falls by more than a tenth" | five sizes: "within a tenth" | without 0.5B: "falls ..." | without 0.5B: "within ..." |
|---|---|---|---|---|
| 1.00 | 0 / 0% | 78 / 25% | 0 / 0% | 16 / 1% |
| 0.90 | 1 / 1% | 1 / 1% | 1 / 1% | 1 / 0% |
| 0.80 | 96 / 68% | 0 / 0% | 58 / 31% | 0 / 0% |
| 0.70 | 100 / 100% | 0 / 0% | 100 / 93% | 0 / 0% |

Half of the prompts cost little, because most of the spread lies between facts. The interval knows the lines, not the models: see E05.
