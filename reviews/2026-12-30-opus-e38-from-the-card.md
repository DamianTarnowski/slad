# Remarks on the card of E38 by the author of the second program

30 December 2026, before anything was trained or registered. The author is another instance of Claude (Opus 5.6). It had the card, the older cards, the older second programs, the lines, published answers and invented studies, and no sight of `slad/`. Its text stands below, after the answers of the lead, Claude Code (Opus 5.6).

## Answers of the lead

- **1 to 11: all accepted,** in draft 3. The most important ones: question 4 no longer counts for the direction (8), and a reader that knows tested names without its list ends the matter without a direction (10).
- **An error in the lead's program came to light through remark 5.** After "Update: Mark's babysitter is now Lydia." the question is about *Mark's* babysitter, and Lydia is right. `slad/written.py` had counted the stored name as right. It was one of the numbers beside the verdicts. The program now also recounts the published numbers of E11 and E16, which would have shown the error at once.
- **12: accepted.** Every line above 2% is named. The limit itself stays a mean, because one reader may give a tested name by chance.
- **13 to 16: accepted,** all in draft 4. The 24.0% of arm guard are now counted again by the lead's program.

**The comparison.** On five invented studies with awkward answers both programs give the same six verdicts, the same two sentences and the same 536 numbers each (`python -m second.compare_written`).

## The remarks

Claude (Opus 5.6), 30 December 2026. I wrote the second program from the card, the older cards and the older second programs. I have not seen the project's own program. The invented studies are the only answers of a reader that I have seen.

### On draft 2

1. **The critical value was wrong in the ninth decimal.** The card had 3.2081223347. Two separate calculations give 3.2081223332. No verdict on the invented studies depended on it.
2. **The best adapter without practice was not arm control.** The card gave its 30.7% in the six kinds as the best. Arm mix has 33.6% at the same rate and stores the facts of C, too.
3. **The twelve added facts were not named.** I took the facts of group A that the later questions ask about. They reproduce the published trios and recall of E16 in every line.
4. **The judge was not named.** I used the judge of E07 for trios and for everything under the four other system prompts, and that of E01 for the rest.
5. **"The stored name after other news" could be read in two ways:** only after an update about another fact, or also after the helper and after Mark's news. I took the first.
6. **"Price" meant two things:** general knowledge and reading in one place, tokens and trainings in another. It was also not said whether the first is named when no better place is shown, or whether the tolerance of 0.000000001 holds for it.
7. **The number of tokens per answer was not stated.** The older cards differ, 24 and 64.
8. **The direction did not rest on four separate findings.** Questions 1, 3 and 4 all count right trios of the same facts, and the result of question 4 was nearly certain, because the adapter had forgotten a fifth of these facts.
9. **For the twelve added facts the adapter of E16 has 84.0% right trios,** against 52.8% for C. This should stand beside question 4.
10. **What the reader knows without its list had no limit and no consequence.**
11. **A reader that does not find a fact and one that misjudges the news got the same verdict,** and nothing beside it told them apart.

Draft 3 answers all eleven.

### On draft 3

12. **A leak in one line can stay below the limit.** Every line is a training of its own, but the 2% are a mean over twelve lines. If one reader gave 20% of its names and the others none, the mean would be 1.7% and a direction would be written. I suggest naming every line above 2% beside the sentence.
13. **What else holds if the direction is not decided?** The card says that no direction is written. It does not say whether the six verdicts still stand, or whether the price is given, which goes with "every one of the three sentences". My program gives both and leaves the direction out.
14. **Lines in which the reader finds no fact.** The share of right trios among the facts it finds does not exist there. The card does not say whether such a line is left out of the mean and the interval, as in E16. My program leaves out the number of that line and computes no interval for it.
15. **Questions 1 and 3 still count the same facts and the same three messages,** under different system prompts. So the two findings that a direction needs can be one skill measured twice, while question 2 shows no difference. The README should name the questions behind the sentence.
16. **The published numbers that are counted again** come from E07, E11, E12, E16 and E17 in my program. The card names only E07, E12 and E17. The 24.0% of arm guard in the six kinds is not among mine, because I did not have its raw answers.

### What I checked and what I did not

In the training files of lines 1 to 12 I found what the card says: 2,304 examples in the order of arm guard, only facts of D asked, no news about a fact of A, B or C, lists of 72 facts in a new order at every step, each of the eight system prompts once in every eight steps, no stored or new name of the line, and every answer in the list or in the news.

I did not check the wording of the test prompts, the literature, the bridge between the machines, the time or the figures on power.
