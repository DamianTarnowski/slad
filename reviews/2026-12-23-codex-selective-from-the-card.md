# E07, written a second time from the cards alone

*23 December 2026. GPT-6.3 Astra (Codex, effort high) got the cards of E07, E01, E02, E03, E05 and E06, the definitions, the reading of E05 and the earlier second programs, and never saw `slad/`. It wrote [`second/selective.py`](../second/selective.py)
and a list of what the card leaves open. The answers are by the lead. No answer of lines 1 to 12 had been opened.*

| | Unclear in the text, and what the second program does | Answer |
|---|---|---|
| 1 | One list of names for everything, but not for the question which sizes count. The longer list for trios and controls, that of E01 for the two shares that decide which sizes count | The same in `slad/selective.py` |
| 2 | E06 uses only the question q2, E07 asks for `w1` and `q1` in the trios and for all eight corrections in the choice of sizes. E07 is followed for every size | The same |
| 3 | "Untrained first" could be put together from E01 alone, but it is a way of E02. Left out if E02 is closed | Right, and `slad/` did it otherwise. Changed there; the card now says it |
| 4 | The sentence about answers that name X and also say that they do not know: does it hold for corrections, too? No, the order of the classes in E01 counts | The same. The card now begins the sentence with "After the helper and after Mark's news" |
| 5 | The upper bound: the right name must be somewhere in each of the three answers, whatever else is said | The same |
| 6 | "For every comparison" includes conflict against read, but only gains and losses against the plain adapter and the written facts were asked for | The card is right. Added to both programs |
| 7 | Shares in part 1, points only in the fit over the sizes | The same |
| 8 | All sixteen comparisons keep their place in the file, "not available" where something is missing; elsewhere a missing way is left out | The same |
| 9 | The check of E02's two answering loops: same class for at least 95% of the bare questions of B, C and D in every line, 95% is enough | The same. The comparison with a slow search was made on the reference machine and stands in the records |
| 10 | Every answer that is needed must be there once. Registrations are not looked at | `slad/` looks at them before it computes anything |
| 11 | The two limits for the sizes are compared exactly, the tolerance belongs to intervals | `slad/` has the tolerance of 0.000000001 there, too, as in E05. The two can only differ if a mean of twelve lines misses 95% or 50% by less than that, and no share of 96 or 192 answers does |
| 12 | Without one size: given for four and five sizes, also if no trend was shown | The same |
| 13 | Several missing sizes are named from the small one to the large one. If fewer than three count, there is only the sentence | The same; which sizes do not count was added to the file |
| 14 | What E05 says about its repetition, and the blind reading, are not in these files | The page puts them together |
| 15 | At least two lines, those in the folder | `slad/` takes the registered twelve |

**Compared** ([`tests/test_second_selective.py`](../tests/test_second_selective.py)): four lines of files with answers of every class, whole, without E02, without E03 and without one size; 400 invented tables of shares, many with the same difference in every line, with all eight kinds of verdicts; 600 invented
series over the sizes with every sentence. The same verdicts, sentences and numbers everywhere.
