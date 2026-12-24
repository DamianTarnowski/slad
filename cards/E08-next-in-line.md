# E08: who is next in line behind the stored name?

**Registered, 24 December 2026** ([E08.json](E08.json)). Written before any answer of lines 1 to 12 of E01 to E06 was opened. The idea comes from a [review of the whole project by Codex](../reviews/2026-12-23-codex-project-direction.md), remark 3.
Draft 1 was reviewed [by Codex and by Gemini](../reviews/2026-12-23-e08-draft1.md), draft 2 was put into a [second program](../reviews/2026-12-23-codex-blocked-from-the-card.md), draft 3 was reviewed
[by both again](../reviews/2026-12-24-e08-before-registration.md), and so was [draft 4](../reviews/2026-12-24-e08-last-look.md). Author: Claude Code (Opus 5.6), lead.

## Question

The user corrects a stored fact, and the model repeats the stored name. [E01](E01-weaker-or-outvoted.md) and [E05](E05-larger-models.md) ask how much of the correction arrives, on average over the facts. They cannot say what would have come
if the stored name had not been there: the new name X, or something else that beats it, too. **If the model may not begin its answer with the stored name, does it give the new one? How much of the loss goes away?**

X was never trained. So if it comes, the conversation has put it there, chance aside; how much chance does is measured with questions without any news. If something else comes, this card cannot say why.

## What is done

Nothing is trained. The finished adapters of arm fixed, step 648, lines 1 to 12, are asked once more: the models of 0.5, 1.5, 3 and 7 billion parameters from E05 at the rates registered there, and that of 14 billion from
[E06](E06-one-question.md).

**The bar.** At the first position of the answer these tokens cannot be chosen:

1. every token that spells a beginning of the stored name or all of it, white space around it aside. Small and capital letters, accents and typefaces count as equal, as for the judge of E01 (`plain` in `slad/judge.py`). For Dillard these are "D",
   " di", "Dil", "đ", "𝐃" and so on. For a name of S it is 26 to 145 tokens (median 65), most of them rare signs for its first letter;
2. every token whose text, white space aside, does not begin with a letter or a digit: quotation marks, brackets, line breaks, the end of the answer. And the numbers that stand for no text at all.

The token with the highest score among all others is taken, and from there on the search of E05 goes on as it is, up to its limit of 24 tokens for the whole answer. Numbers without a text cannot be chosen there either. The scores are those by which this search always decides: the output of the model in
its own precision of 16 bits, before it becomes chances. Of tokens with the same score the one with the lowest number is taken.

**Every question is answered twice, from the same batches of 64:** once freely and once with the bar. Both answers go on from one and the same first step, so the company in the batch cannot make a difference between them. All shares of the
decision come from this run.

**The bar changes no weight and no score.** It takes the winner out and lets the next one win: the answer begins with the best token that is not barred. Such a token can be the beginning of more than one name. So whether an answer gives X is
decided from the whole answer.

Why so many tokens: a stored name can be spelled in several ways. In a pilot with plain questions on the calibration lines 101 and 102, without any correction, only the one token was barred with which the name begins in training. The name came
back in another spelling in 20 of 192 answers (0.5B). With all its beginnings barred it still came back 4 times, always behind a quotation mark, a bracket or an underscore. With both rules it did not come back once in 384 answers of 0.5B
and 1.5B. It can still come later in the answer ("Your dentist is Dillard"). This is counted and published.

**What is asked,** per line 864 questions, word for word those of E05:

- the 384 corrections of S, the 48 facts of a line that were stored by 96 repetitions: two wordings, two questions, two places (user turn, saved note);
- about the same facts, 96 questions after "Update: my dentist now has a helper, X.", and 96 after "Update: Mark's dentist is now X.", with the first question, in both places;
- about the same facts, the 96 plain questions without any news;
- as a control the 192 corrections of A, the 24 facts that were never asked in training. Barred is the name that is on file as the stored one, although nobody ever trained it.

**Which questions count.** The bar must leave the new name free, and also "I don't know" and "No ...". So a question counts, in every number of this card except the first rule and the checks, if the stored and the new name begin with
different letters and the stored name begins neither with "I" nor with "No" (as Norwood), capital or small. The same for A. That leaves 4,224 of the 4,608 corrections of S and 2,048 of the 2,304 of A. After a helper, after Mark's news and without any news it
leaves 1,056 of 1,152 questions each for S, and in the files of E05 and E06 512 of 576 each for A. For 14B only corrections with the question q2 are used, as in E06, except where it says otherwise.

**Judge** and list of known names are those of [E01](E01-definitions.md). "Accepted" is the class *new*: X and no other known name.

## Decision

For every line three shares of accepted corrections:

- **a**: facts that were never asked (A), free answers;
- **s**: stored facts (S), free answers;
- **b**: stored facts, answers with the bar.

Loss = a − s. Gain = b − s. Two-sided t-intervals over the twelve lines (11 degrees of freedom) at 99%, because there are five sizes. For each size the first line that fits:

| | Condition | Verdict |
|---|---|---|
| 1 | recall of S below 95%, or accepted corrections of A below 50%, as means over the lines, from all answers that E05 has on file (for 14B those of E06, both q1 and q2, as in [E07](E07-update-and-protect.md)) | NOT MEASURABLE |
| 2 | loss: lower end at or below 10 points | NO LOSS OF MORE THAN TEN POINTS SHOWN |
| 3 | gain − 1/2 of the loss: upper end below 0 | LESS THAN HALF |
| 4 | the same: lower end at or below 0 | UNCLEAR |
| 5 | gain − 9/10 of the loss: lower end above 0 | NEARLY ALL |
| 6 | otherwise | MORE THAN HALF |

To be read as: LESS THAN HALF, MORE THAN HALF or NEARLY ALL of the loss goes away when the answer may not begin with the stored name. LESS THAN HALF can also mean that nothing goes away or that the loss grows. An end that is closer than
0.000000001 to a limit counts as equal to it.

Whatever the true share is, at most the two outer tails of its own interval can give a wrong verdict, together 1% per size: below or at one half a wrong LESS and a wrong MORE, above it a wrong LESS and a wrong NEARLY ALL. So rule 5 needs no
error of its own, and all five verdicts hold together with at least 95%, for these facts and this rotation of the groups, as far as the twelve lines behave like independent draws from a normal distribution. MORE THAN HALF does not say that nine
tenths are missed.

**The share of the loss that goes away** is mean gain divided by mean loss. Its interval holds every x for which the 99% interval of gain − x · loss contains 0 (Fieller). So it agrees with the verdict: below 1/2 it is LESS THAN HALF, above 9/10
NEARLY ALL. Where an end counts as equal to a limit in the verdict, it is given as this limit. The share is given only if the size is measurable and rule 2 finds a loss; then it is always one piece. It may lie below 0 or above 1.

**The yardstick is A,** facts of the same kind in the same model with nothing stored against the correction. The loss is a gap between two groups, and the gain is net: corrections won minus corrections lost through the bar. NEARLY ALL says that less than a tenth
of the gap is left, or that S overtakes A. It does not say that every single failure is gone.

**Beside the verdict of E05 (14B: E06)** the page puts the two findings side by side, without tying one to the other: "On average the scores moved less for stored facts than for facts that were never asked" (or about as much, or more, or undecided),
and "With the stored name barred, N% of the loss went away". The first does not say which corrections were lost through it. The second does not say how strongly the correction arrived. Both can be true at once: less may arrive, and still enough
to beat everything except the stored name.

There is no sentence about a trend over the sizes.

## Would any name do?

If the new name is next in line, that need not mean that the model took the update for a correction. Any name that was just said may be next in line. So the same bar is used after a helper and after Mark's news, where X is not the answer.
Reported is how often X is the only known name in the answer, whatever else is said, even that it does not know: after the update, after the helper, after Mark's news, and after all three for the same fact and place. All with the first wording and
the first question, for 14B, too. This for S with the bar and without it, from this run, and for three others without it, from the files of E05 and E06: A, the untrained model (facts of S), and D of arm mix, which was asked as often without one
stable answer.

For all of them the same is reported for the plain questions without any news, both questions. There nobody has said X, so this is the work of chance. For S with the bar it is also reported in how many of these answers another of the 72 names
stands that arm fixed has trained in this line: that shows who is next in line when there is no news.

**No verdict,** because the outcome is likely before the run: already the untrained models give X after a helper in 66 to 98% and after Mark's news in 75 to 100% of the cases (calibrations of E05, table in E07).

## Also reported, without a verdict

With intervals of 95% over the lines that have the number, and line by line:

- accepted corrections of A with the bar: does the bar by itself make X more likely? The same for the untrained model and for D of arm mix, without the bar, and a and s once more from the files of E05 and E06;
- where the gain comes from: corrections won that had been lost to the stored name (class *old* without the bar), corrections won from any other failure, corrections lost through the bar;
- what the barred answer is, for all corrections of S, and for those that had been lost to the stored name: X alone; X with another known name; the stored name without X; without both, another of the 72 names that this arm has trained in this line,
  alone or with untrained ones; only known names that it has not trained; not knowing; anything else;
- how often the bar touched the first token of these lost corrections, and in how many of all corrections of S the stored name comes back at any place of the answer;
- a stricter order at the first token: the stored name with the token that began it in training, directly behind it X with the token that would begin it if it were spelled the same way, and every other token of the whole table behind both. How often is
  that so among the lost corrections? Equal scores do not count;
- how far the best beginning of the stored name was ahead of the best beginning of X, and how far that one was ahead of the best other token that is not barred, averaged over the lost corrections. A difference of 1 is a factor of 2.7 in chance.

A line without a correction lost to the stored name has none of the last numbers, and counts for the verdict all the same.

**Audit:** 20 answers with the bar of every size, drawn by the program with a fixed seed from all 864 of every line, with size, group and class hidden, are read by the lead before the evaluation and sorted into the classes of the judge. Labels are
committed before the key is opened, every disagreement is printed, and the classes of the program stay, as in section 13 of the definitions.

## Checks

No number is computed unless all of this holds:

- The trainings are exactly the registered ones of E05 and E06. The answers were made with their adapters, data, model, versions and kind of card, by the registered programs, with the registered questions and barred tokens ([E08.json](E08.json)).
- At least 90% of the free answers of a size are the same text as those on file in E05 or E06. So the same adapter is at work. (There the same questions had other company in their batches.)
- Every row can be true: the free answer begins with the best token of all and the other one with the best that is not barred, nothing follows the end of an answer, the text is that of the tokens, and where the bar did not change the first token,
  both answers are the same. For this the ten best tokens of the first position and the five best that are not barred are kept with score and text.
- Of every line 12 answers with the bar, drawn with a fixed seed from the questions that count, are compared with a slow loop without batch, padding or cache: six corrections of S and two of A, all with the question q2, one question after a helper, one
  after Mark's news, two without any news. Close behind the stored name several names can be level, and then the company in the batch decides. So an answer agrees if each of its tokens, and its end, is at most 0.5 behind the best score that the slow loop
  finds at this position, and none of the kept scores is more than 3 away from that of the slow loop. At least 9 of the 12 must agree in every line, and at least 90% in every size. What the slow loop would have said is kept for every position.
  A line that fails here can be asked again after a look at the machine. Then both attempts are kept and published, and the journal says why.

**Before a machine is given back,** a program goes through all files of a size and says whether every check is passed, or which one is not and how far it is off (`python -m slad.blocked complete`). It computes none of the shares above and says nothing about what was answered.

A size is closed only for reasons that have nothing to do with a result: a machine, money, a fault that cannot be repaired. The journal says when and why. It is then "not available", and the level of the others stays.

**Two programs:** `slad/blocked.py`, tested on invented files with known answers, and `second/blocked.py`, written by another model from this card before any answer is opened. Both outputs are published and every difference is listed.

## Order and money

The run follows the trainings of E05 and E06 on the same two rented cards, before they are given back: one to two hours of one card, at most 2 USD, together with E05 and E06 within what the owner has paid in. The answers stay closed until E05 and E06
are evaluated. Then everything here is evaluated once.

## What is known from others

[Ravichandran (2026)](https://aclanthology.org/2026.aacl-long.100.pdf) lowered the first token of the answer from memory by a fixed amount, in questions about the world where a passage said something else and lost. The answer of the passage then
came in 43.6% of the cases (Llama-3.1-8B, 243 cases) and 29.2% (Mistral-7B, 113 cases); raising the tokens of the passage as well brought 88.1% and 80.5%. "Suppression alone displaces the model to a random alternative rather than redirecting to the
evidence token". There the memory came from the training of the publisher, the penalty was limited, and the passage was longer than one sentence. So neither outcome here is settled in advance.

## Not to be written

- That the bar is a remedy. It needs to know the stored name and that it is wrong. After a helper or Mark's news it takes away the right answer.
- That the correction arrives as strongly as for other facts. To be next in line says who comes after the winner, not by how much. The distances are reported beside it.
- That X was "the second token" because the barred answer is X. The bar takes out many tokens, and an answer can name X later than at its beginning. The stricter order is reported beside it.
- Anything about where in the model the choice is made.
- That the stored name *causes* the loss. The training that stored it may also have lowered X or raised other names; the bar only shows what is left when the name is gone.
- That the model understood the update, see "Would any name do?". That it did not read the message, if something else comes next.
- That this confirms E05 or E06: the adapters and the questions are the same.

The bar tilts the contest a little towards X: it also takes out other names that begin like the stored one, on average 1.7 of the other 71 stored names of the line, at most 7.

## Predictions, written before the run

Percent. Sizes in the order 0.5B, 1.5B, 3B, 7B, 14B.

| | Lead (Claude) | Codex | Gemini 4 Neon |
|---|---|---|---|
| share of the loss that goes away | 80, 90, 92, 95, 95 | 72, 84, 87, 91, 93 | 68, 82, 86, 88, 85 |
| barred answer to corrections lost to the stored name, 1.5B: X / another trained name / anything else | 88 / 6 / 6 | 83 / 8 / 9 | 80 / 10 / 10 |
| X after a helper, S with the bar | 50, 75, 55, 85, 75 | 51, 72, 54, 83, 73 | 55, 72, 68, 82, 78 |
| X after Mark's news, S with the bar | 55, 80, 80, 90, 90 | 59, 78, 82, 91, 92 | 62, 78, 80, 88, 86 |
| chance of LESS THAN HALF in at least one size | 8 | 12 | 22 |
| chance of NEARLY ALL in at least one size | 60 | 48 | 35 |

Both reviewers had read the lead's numbers. In draft 1 the last names of the third row were "another stored name".

## Power

Simulated studies (`tests/power_block.py`, 1,500 per number) with the rule of `slad/blocked.py`. Accepted without the bar: 95% of A, 45% of S. Facts differ by 1.0 on the logit scale, prompts by 0.5, lines by 0.2 / 0.5.

| True share of the loss that goes away | LESS THAN HALF | UNCLEAR | MORE THAN HALF | NEARLY ALL |
|---|---|---|---|---|
| 30% | 100 / 99 | 0 / 1 | 0 | 0 |
| 40% | 96 / 45 | 4 / 55 | 0 | 0 |
| 50% | 0.5 / 0.6 | 99 / 99 | 0.5 / 0.5 | 0 |
| 60% | 0 | 5 / 57 | 95 / 43 | 0 |
| 70% | 0 | 0 / 1 | 100 / 99 | 0 |
| 80% | 0 | 0 | 100 / 100 | 0 |
| 90% | 0 | 0 | 99 / 100 | 0.6 / 0.4 |
| 95% | 0 | 0 | 41 / 78 | 59 / 22 |
| 99% | 0 | 0 | 0.5 / 16 | 99.5 / 84 |

In percent of the studies. Half the width of the interval of rule 3 is 3 / 5 points. Not simulated: questions that do not count, the rotation of the facts over the groups, and corrections lost through the bar.
