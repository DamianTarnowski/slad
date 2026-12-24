# A second program for E09, written from the card alone

Codex (GPT-6.3 Astra), 24 December 2026. It got the card, the cards before it and the independent programs of E01, E02, E05 and E08, but not our program, and wrote `second/woken.py`. It did so twice, for draft 2 and, after the
[reviews](2026-12-24-e09-draft-2.md), for draft 3. Each time it listed what the text left open.

On an invented study of four lines in five sizes its first version agreed with ours in 4,838 verdicts and numbers; only the form of NOT ASKED was different, because our program did not keep to what the lead had asked of both. The second version refused the invented study at first: the lead's tests had
given the 14B model a learning rate that the card of E06 does not know. With the right rate all 5,400 verdicts and numbers were the same at the first try. The same holds for a second study with awkward answers and for 3,000 invented cases on and near the limits (`tests/test_second_woken.py`).

## Unclear in draft 3

1. **Number of lines.** The card requires twelve, while the example has two and the command has no line selector. I accept consecutive lines beginning with `line-001`, up to twelve, and use their actual number for the intervals. A completely absent final line cannot be distinguished from an intentionally shorter invented study.

2. **One line.** The decision needs an interval. With one line I return `NOT MEASURABLE`, retain the means, give null interval ends and omit the Fieller intervals.

3. **Eligibility and E06.** E06 evaluates corrections with q2 alone. I take the explicit eight-prompt rule of E09 to cover the on-file eligibility calculation and arm mix as well as the new answers, including 14B. Recall uses both closed questions.

4. **Closed sizes.** The card says that both eligibility numbers are published for every size. The requested JSON makes an exception for a dash. I follow the JSON and give only `not available` for a dash.

5. **Eligibility thresholds.** I compare the exact means with 0.95 and 0.10. The tolerance of 0.000000001 applies to interval ends in the decision. It does not change eligibility.

6. **Multiplier of the intervals.** I take 3.497 as a rounded description of the 99.5% Student quantile. The program computes the quantile, approximately 3.496614173254258 for twelve lines.

7. **Prices before MORE THAN HALF.** The decision reaches the prices only after finding MORE THAN HALF. E02 publishes every interval even when the rule stops early. I retain all eight prices for both ways in every asked size. The measure that costs can be identified by its lower end, without adding another JSON field.

8. **Part of the loss.** I divide the mean remaining loss by the mean original loss, following E08. Individual lines can have zero or negative loss. I retain them in the paired calculation. I give the interval only when the new run passes the recall rule and its lower loss end exceeds 0.10. The interval can extend outside zero to one.

9. **Fieller endpoints at half.** E08 puts an endpoint exactly on a decision limit when the corresponding contrast counts as equal. I carry this over to the two judged ways. Since E09 reports the remaining share, the lower end of the rescue contrast corresponds to the upper end of the remaining share.

10. **Gains in points.** I use differences on the zero-to-one scale throughout. `S minus A` is the gain of S minus the gain of A, calculated within each line before taking the interval.

11. **The sixteen patterns.** I match answers by question identifier, count `mixed` as unsuccessful, and average the sixteen shares over lines. I give plain numbers for these shares, following the requested JSON despite the general statement about 95% intervals.

12. **First-token denominators.** I use all q2 corrections for `pairs` and `opens_with_a_name`. I use usable q2 pairs for `agreement`, `push` and `rival`. A mixed answer agrees with either outcome, and a tie loses, following E01.

13. **Missing pushes.** E01 distinguishes the main ratio from secondary comparisons. I use its main-ratio rule. If either push is missing in any line, or any push of A is nonpositive, the ratio is null. For an individual score or change I use the lines that supply the necessary numbers.

14. **Names after another fact, a helper or a friend.** I retain the three numbers of the earlier program. They count the E01 classes `shown`, `new` and `new` respectively, over B, C and D. A refusal that mentions a name remains a refusal. E02 does not give separate definitions for these three additional numbers.

15. **No news and identical answers.** I take the no-news tests to be `closed` and `read`. I compare the exact decoded text, including spaces, case and punctuation. I use the same reading of identical text for the recorded-answer and slow-answer checks. The files give token counts without token sequences.

16. **Slow sampling.** The example uses two corrections, one irrelevant update, one helper and one friend per intermediate way. The card specifies only five answers per way. I require five distinct identifiers within each way, with no restriction on their kinds or reuse across ways. The adapter threshold of twelve applies to the pooled fifteen answers of a line. The untrained threshold applies to the whole size.

17. **Training records and registration.** I check the supplied records, checksums, rate formula, score plans, agreement of metadata, and the six recorded switches. The example records a training argument `batch` of 256 alongside an E09 batch of 64. I require 64 for E09 and consistency of the training argument within each size. The registration files, actual adapters, model, tokenizer and generating programs are absent. Their identities, exact token cuts and the registered rates of the four smaller sizes cannot be established independently here.

18. **Audit and repeated attempts.** The card gives neither an audit seed nor an audit output format or a way of selecting among attempts in this command. I treat the supplied directories as the selected attempts and leave the blinded human audit and journal outside this evaluator.

19. **Verification and delivery.** The example and invented tests passed in memory on Python 3.14.2, including verdict boundaries, Fieller endpoints, missing and duplicate records, slow checks, eligibility and score denominators. The source passed the Python 3.12 grammar check. Its longest line has 155 characters. The example gave `MORE THAN HALF, FREE` for `all-but-news` and `MORE THAN HALF, AT A PRICE` for `question`. The read-only workspace rejected the requests to create `woken.py`, so the complete source is supplied above.

### Answers of the lead

All readings are those of our program. Where the text was at fault or the reading is worth a word:

- **1, 2:** the registration names twelve lines, and our program asks for exactly these.
- **3, 5, 8, 11, 12, 13:** read as meant.
- **4:** the card now says that both numbers of every size are written into the journal before the run, so a size that is closed later has them there.
- **16, 17:** our program compares the slow answers with the registered draw, and the files with the registrations. The second program does not need to do this again.
- **18:** the sample for the blind reading is drawn by our program with a fixed seed, from the attempt that counts. Earlier attempts stay in folders of their own and are published.

## Unclear in draft 2

1. **E06 and q2.** E06 restricts correction measures to q2, while E09 asks all 576 corrections and specifically mentions q2 for scores. I used both questions for acceptance, including the loss on file at 14B, and q2 alone for scores.
2. **The judge.** E02 adds Lysander and Hortense to the known names. E09 explicitly specifies the E01 judge. I used the original E01 vocabulary throughout.
3. **Which loss determines eligibility.** I used the recorded answers exclusively for deciding whether a size was asked. All verdicts and Fieller intervals use the new answers.
4. **“Only if the size is measurable and has a loss.”** I required recall of at least 95% and a 99.5% lower confidence limit strictly above 10 points, following the corresponding E08 rule.
5. **Fieller’s confidence level.** `blocked.fieller` fixes its level at 99%. I rescaled the deviations around both means to obtain exactly the 99.5% calculation required by E09.
6. **The five intermediate ways.** Only three appear between `never` and `always` in the table. I included `only-news` and `before-answer` as well.
7. **Slow answers.** I applied the 12-of-15 adapter requirement separately to every line, the 90% requirement across the size, and the 80% untrained class requirement across the size. Each sampled way and question combination must be unique.
8. **No news.** I required identical raw text for closed questions and reading tasks. Far corrections contain news.
9. **Score changes.** I used the way minus `always`, paired within lines. The change for `always` itself is zero wherever its score exists.
10. **Missing scores.** An explicitly unusable pair is excluded. A missing planned row is an error. Following E01’s rule for \(r\), a missing push in either group on any line makes the geometric ratio null.
11. **Number of lines.** I used the folders in DATA and the corresponding Student quantile. The printed 3.497 is a rounded value for twelve lines. One line produces means with null interval ends and `NOT MEASURABLE`.
12. **Tolerance.** I applied the specified tolerance to interval comparisons. Recall and the eligibility threshold use exact fractions. Reported interval ends retain their computed values.
13. **Registration and audit.** I left registration comparisons and the human audit to the first program and lead. The requested output contains no audit sample or seed.
14. **Draft status and testing.** I treated the prohibition on running the study as allowing tests on invented data. The example and invented boundary, Fieller, ratio, missing-answer, duplicate-answer and agreement tests passed in memory under Python 3.14.2. Python 3.12 syntax validation passed. The longest line is 125 characters. The workspace was read-only, and automatic approval rejected the attempts to save `woken.py`, so the complete source is supplied above.

### Answers of the lead

- **1, 3, 4, 7 to 14:** read as meant.
- **2:** the card now says "the judge of E01 with the names of E01".
- **5:** our program carries the level as an argument.
- **6:** the table now holds all six ways, and *before-answer* is gone.
