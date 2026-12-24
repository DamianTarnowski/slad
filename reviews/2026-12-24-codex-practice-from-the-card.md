# A second program for E11, written from the card alone

Codex (GPT-6.3 Astra), 24 December 2026. It got the [card](../cards/E11-practice-with-news.md) in its fourth draft, whose rules are those of the registration, the cards E01, E03, E07 and E10 with the definitions of E01, the independent programs of E01 to E05, E07 and E10, and an invented study without its answers. It did not
get our program. It wrote `second/practice.py` and listed what the text left open.

On the first try both programs gave the same verdicts and numbers: 107,415 sentences and numbers of an invented study with awkward answers, none different, and the same verdicts in 1,500 invented cases on and near the limits (`tests/test_second_practice.py`). The second program also reports C and D together as one group S,
as E01 did. The card does not ask for that, because with practice the two groups are trained differently, and the comparison leaves these numbers out.

## Unclear in the text

1. **Question 1 at 5e-5.** The card says that the numbers are reported although the question is not asked. I followed the requested JSON structure, omitting `"1"` and `"2"` entirely at this rate and retaining the descriptive numbers.

2. **Question 2 after step 1.** E03 carries the verdict of step 1 into the comparison of conflict against read. E11 explicitly asks for this comparison even when step 1 ends question 1. I followed E11.

3. **Equality at the tolerance boundary.** E03 uses a distance strictly less than 1e-9. E11 includes exactly 1e-9. I used the inclusive E11 rule, including for the general reading condition. The recall gate uses exact fractions without tolerance.

4. **Costs when an earlier step decides the verdict.** I report all eight intervals and list every cost whose lower end exceeds five points, including when an earlier step decides the verdict or recall makes it unmeasurable.

5. **The additional conditions of E07 and E10.** I applied only E11's control recall condition. In particular, low acceptance of corrections of A does not block the trio verdicts.

6. **The 5e-5 control when its practice arms are incomplete.** E10's higher-rate trio tables include gains and losses against the lowest rate. Reproducing those numbers requires the trained 5e-5 answers as well as the untrained answers. I require both when another rate has a result, even with `5e-5:=CONTROL,-`.

7. **Which loss kinds to publish.** The card mentions D+ and D- specifically. The requested format and E03's implementation allow every recorded kind. I included every kind except `step` and `grad`, separately for the control and each complete arm.

8. **Missing descriptive numbers.** I followed E01's convention of omitting unavailable numbers from individual lines, using paired observations for differences and ratios, and reporting null interval ends when only one observation exists.

9. **Verification scope.** I treated registration checks as belonging to the first program. This program checks required files, answer and score coverage, loss reports, and the published E10 numbers. The complete and partial examples passed, as did invented verdict, boundary, missing-answer, duplicate-answer and
   publication-mismatch cases. Execution used Python 3.14.2 with an additional Python 3.12 syntax check.

## Answers of the lead

All readings are those of our program. Where the reading is worth a word:

- **1:** right. The loss of the control at 5e-5 stands in both files under "lost, control", with intervals of 95%, and the card names its interval at the level of the verdicts.
- **3:** right, and it cannot matter for real answers: their shares are fractions of 48 and 192, and an interval of twelve of them does not end at a distance of exactly 1e-9 from a limit.
- **5:** right. E10 asks whether a dose is worth using at all and so wants a model that listens. E11 asks what practice does to a model that may not listen.
- **9:** right. Our program checks the records, the checksums and the plan of scoring against the registrations.
