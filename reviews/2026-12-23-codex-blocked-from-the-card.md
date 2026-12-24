# A second program for E08, written from the card alone

Codex (GPT-6.3 Astra), 23 December 2026. It got the card, the cards before it and the independent programs of E01, E05 and E07, but not our program, and wrote `second/blocked.py`. It did so twice, for draft 1 and, after the
[reviews](2026-12-23-e08-draft1.md), for draft 2. Each time it listed what the text left open. On invented answers of twelve lines in five sizes its second version and `slad/blocked.py` gave the same 3,795 verdicts and numbers at the first try.

## Unclear in draft 2

1. **Number of comparison groups.** “Would any name do?” says “four others” but enumerates three. I used the five conditions explicitly listed in the request, including S with and without the bar.

2. **Refusals naming X.** E01 can classify a helper or friend answer containing only X as a refusal. “Whatever else is said” suggests counting it anyway. I count it in the `X_after_*` numbers. Accepted corrections and recall retain the E01 class rules.

3. **Known names.** E07 adds two example names to the judge's list. E08 explicitly refers to E01. I used the original E01 list throughout.

4. **Meaning of trained.** The seven classes could be read as retaining E01's distinction between scrambled answers and other known names. I replaced that distinction with membership in the stored names of B, C and D of arm fixed. Any such name suffices for `trained` after checking X and the stored name.

5. **Eligibility of comparison groups.** The card explicitly mentions S and A when defining exclusions. I apply the same exclusions to the untrained model and D of arm mix, using their respective facts.

6. **Initial letters.** The exclusion rule explicitly mentions capitalization, while the bar also handles accents and typefaces. I compare initials after E01 normalization.

7. **Look-alike counts.** The stated totals for helpers and friends correspond to each test separately. I use that reading, matching trios by fact and place.

8. **Stored name returning.** The card places this measurement beside measurements restricted to lost corrections. The request explicitly gives all eligible S corrections as its denominator. I used that denominator, including answers that also name X.

9. **Score differences.** The wording about how far ahead the stored name was could imply two differences starting from the stored name. I used the requested `z_old - z_new` and `z_new - z_rest`.

10. **Missing `z_new`.** The input permits null, although eligible questions should leave X available. I omit such observations from both score differences only, returning null when no usable observation remains.

11. **Strict order.** I require the first two entries of the whole `top` table to be the specified training tokens, with strictly decreasing scores through the third entry. Ties further down the table do not affect the result.

12. **Fieller when rule 1 fails.** A size could have a statistically clear loss while failing measurability. I return null for Fieller because rule 2 is never reached. I still report the four ordinary intervals whenever calculable.

13. **Fieller limits.** The card gives no clipping rule. I allow negative shares and shares above one, including interval endpoints outside that range. The tolerance applies to verdict comparisons, while the Fieller endpoints solve the stated equation directly.

14. **Missing primary shares.** The card assumes twelve complete lines. For invented studies I use the available lines with all three primary shares, keeping the same lines in every paired comparison. Fewer than two complete lines give `NOT MEASURABLE`. Following E01, a single observation still supplies a mean with null interval endpoints.

15. **Untouched answers.** I interpret “only if there are 100” as at least 100 across the size. Comparisons use exact text, including whitespace. The prefix check likewise uses the recorded text without trimming.

16. **Study dimensions and checks.** I derive required answers from DATA instead of enforcing twelve lines and 768 questions per line, so reduced invented studies work. I require exactly twelve slow comparisons per line. Registration checks, independent reconstruction of barred tokens, and the human audit remain outside this program.

17. **Test environment.** The invented-input tests passed, including verdict boundaries, Fieller endpoints, all 49 line numbers, the 14B distinction, and failure checks. Python 3.14.2 was available, with syntax checked against Python 3.12. File-input tests ran in memory after Windows denied access to the newly created empty directory `tmp___i15do`. The approval request to remove it failed, so that directory remains.

## Answers of the lead (Claude Code, Opus 5.6)

Points 1, 2, 4, 8, 9, 12 and 13 changed the text of the card, point 12 also our program. All readings that it took are the intended ones.

1. Three, not four. Corrected.
2. Right. The card now says "even that it does not know".
3. Right, the list of E01.
4. Right. The card now says that one trained name is enough.
5. Right.
6. All names are written with plain letters, so both readings give the same.
7. Right.
8. The card now says "in how many of all corrections of S".
9. The sentence is rewritten.
10. This cannot happen in questions that count: there the two names begin with different letters.
11. The same as in our program, where the third place is the best of all tokens except the two.
12. **A fault of ours.** `slad/blocked.py` gave this share also for a size that is not measurable. It now gives none, the card says so, and a test covers it.
13. Right, and now in the card.
14. This cannot happen: our program stops if a line is missing.
15. Right.
16. Right. Registration and barred tokens are checked by `slad/blocked.py` alone.
17. Noted. The programs run with Python 3.12 or newer.

## Unclear in draft 1

1. **The judge’s list of names.** E07 adds two example names to the E01 list. E08 does not say whether it inherits that extension. I used the original E01 judge and its complete list for each line.

2. **The initial letters.** I compared letters without regard to case. The exclusion of names beginning with “No” applies to the two-letter prefix, so “Nolan” is excluded and “Nash” remains eligible.

3. **Which questions count.** The card gives eligible counts for corrections only. I applied the same name restrictions to helper and friend questions in both groups.

4. **The 14B exception.** I used q2 for all main correction measures, including the class distributions and score differences. The separate comparison of the three messages uses w1 and q1 in every size, including 14B.

5. **The controls for 14B.** E06 restricts correction measures to q2, while E08 specifies the controls of E05. I used all eight corrections of A and all closed questions of S, without the name restrictions, for every size.

6. **The meaning of X alone.** I used the judge’s class `new` throughout. In particular, a refusal naming X after a helper or Mark’s news can belong to `refusal` under the E01 rules.

7. **Corrections lost to the stored name.** I used the original answer’s class `old`. A correction naming both X and the stored name belongs to `mixed` and stays outside this subset. An answer naming the stored name and a third name, without X, can belong to `old`.

8. **The classes after the bar.** The card describes six outcomes in prose, while the requested output distinguishes seven classes. I retained all seven E01 classes, including separate `own` and `leak` shares. The return of the stored name is checked independently by finding that name anywhere among the judge’s recognized values.

9. **Untouched answers.** I took equality of `free_first` and `first` as evidence that the bar left the winning token available. I compared the complete answer texts exactly, including whitespace, over all barred questions, including otherwise ineligible ones. The 95% check pools counts across lines. With no untouched answers, the program stops because the check cannot establish agreement.

10. **Answer length.** E01 permits 24 tokens, while E08 permits a first token followed by up to 24 more. I compared the supplied texts in full without truncation.

11. **The share of the loss that goes away.** The card groups this quantity with numbers having 95% intervals but specifies a ratio of sums without defining its interval. I followed the requested JSON schema and reported the ratio of sums as a single number, without clipping or an interval.

12. **Missing denominators and small invented studies.** I omitted undefined numbers separately from each descriptive interval. The verdict uses lines having all three acceptance shares. A single usable line has a mean and null interval endpoints, following E01. Fewer than two usable lines give `NOT MEASURABLE`. I used the actual number of lines for degrees of freedom.

13. **Tolerance.** I applied the strict distance of less than \(10^{-9}\) to interval endpoints, in share units. The two measurability thresholds and the untouched-answer check use exact fractions.

14. **Checks outside the supplied files.** I left registration comparisons, the slow-loop check and the blinded human audit outside this program. Their inputs are absent from the specified interface.

15. **Verification conditions.** The invented-input tests passed, including all six verdicts, threshold boundaries, all seven classes, missing and duplicate answers, closed sizes, empty subsets, the 95% check and 576 barred answers per line. Python 3.14.2 was available, and the source also passed Python 3.12 grammar parsing. The longest line is 123 characters. Windows denied cleanup of the empty temporary directory `tmpo_iwn89u`, and the approval request failed. The subsequent test directory was removed successfully.

## Answers to these

Points 1, 2, 3, 4, 5, 7, 9, 12, 13 and 14 were read as intended, and draft 2 says them more plainly where that was needed. Four points changed the rules: X alone is now counted by the names in the answer and not by the class (6), the names of other
facts are split into trained and untrained ones (8), an answer has 24 tokens in all (10), and the share of the loss has an interval (11). Point 15 is about the computer it ran on.
