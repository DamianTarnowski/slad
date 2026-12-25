# Codex on the texts of E23, 25 December 2026

GPT-6.3 Astra, high effort, read-only. It read the remarks to E23 and the first paragraph of its page, the new parts of the front page and the journal lines, with the card, all numbers and the raw answers beside them. Its text is unaltered. The lead's answer stands at the end.

1. **front-page.md, point 10**

   “If the practised answers named the name first, as in "Dillard: D", 93% (3B) and 88% (1.5B) of the tasks with the other names were right, without such practice 32 and 14%.”

   The questions explicitly prohibit the prefix. The card forbids saying that *say* solves the tasks as asked. In results-E23.md, “The recounts”, the scores fall from 92.8% and 88.3% to 0.0% and 0.1% when the prefix is disallowed. The same qualification is missing from the opening summary of the remarks, the E23 table row and the third journal entry.

   Replacement: “Allowing the correct name before the requested result, although the question forbade it, we counted 93% (3B) and 88% (1.5B) right, against 32 and 14% without practice.”

2. **front-page.md, E23 heading**

   “With practice in using some names the others can be used more often, too, and by far the most often if the name is said first.”

   This suggests a general ability to use stored knowledge and attributes the advantage to saying the name first. The card explicitly limits both interpretations. Results-E23.md, “What the trainings weigh”, shows that *say* also increased the number of trained tokens from 22,907 to 26,102 in 3B and reduced the weight of C from 275.3 to 247.0. Claims 5 and 6 fell away.

   Replacement: “After practice with some names, the three practised kinds of tasks scored higher with other names, especially after training with the name written first in the answer.”

3. **front-page.md, E23 table row**

   “Beside the claims: saying the name first spreads to other tasks and harms some, above all in 1.5B.”

   The comparison does not establish that writing the name first caused the poorer answers. In beside.md, forgiving prefixes on *whose* raises 1.5B *say* from 33.2% to 54.7%, still well below 89.9% for *near*. The whole training changed, and these comparisons were descriptive.

   Replacement: “On two other tasks, *say* sometimes wrote an unwanted prefix and scored below *near*, especially in 1.5B. The prefix explains only part of the difference.”

4. **results-E23.md, “Practice with the name told helped as well”**

   “So a part of what *use* gained does not need practice without the name.”

   This assigns a common cause to two gains that the experiment cannot separate. The 95% differences for *given* against *near* were +11.9 and +16.6 points. They do not identify which part of the gains of *use* came from the same mechanism. The card explicitly lists alternative explanations, including fewer bare-name examples.

   Replacement: “Higher scores than those of *near* were also observed after practice in which the name was supplied. Whether the two ways of practising helped for the same reason is unknown.”

5. **results-E23.md, “Trainings differ much in this”**

   “In line 1 of 3B *say* left out two words in every sentence with a gap when the name had been told ("I wrote Caleb on the list."), and not when it had to find the name.”

   The raw answers in `3B/say/line-001` show the omission in 48 of 48 *told* answers and **19 of 48 stored answers**, including eight of the 24 facts of C.

   Replacement: “In line 1 of 3B, *say* left out the words ‘the name’ in all 48 sentences when told the name and in 19 of 48 when it was not told.”

6. **journal-new-lines.md, fourth entry**

   “In *both* most of this is the form of the answer, in *whose* the smaller part”

   This applies the 1.5B finding to both sizes. In beside.md, *both* with names told in 3B rises only from 87.5% to 87.8% when colons are forgiven, against 99.7% for *near*. With names stored, 3B *say* actually exceeds *near*, 69.4% against 64.6%.

   Replacement: “In 1.5B with the names told, forgiving colons removed most of the gap on *both*, while forgiving a name before the letter removed less than half the gap on *whose*. In 3B forgiving colons made little difference.”

7. **front-page.md, point 10**

   “If the practised answers held only the result, it was 49 and 41%, although the practised names themselves reached 99 and 89%.”

   Both *given* and *use* practised answers containing only the result. The quoted numbers belong exclusively to *use*. Results-E23.md gives 44.2% and 30.9% for *given*, against 48.8% and 41.2% for *use*. The same ambiguity occurs in the remarks and the E23 table row.

   Replacement: “When practice supplied no name and required only the result (*use*), the scores were 49 and 41% with the other names and 99 and 89% with the practised ones.”

8. **front-page.md, “What this does not say”**

   “The facts were stored with bare questions and answers, up to 96 times each; only E21 also practised other forms of the answer.”

   E23 makes the exception false. The registered card replaces 36 of the 96 examples of each of 24 facts with tasks in each new arm.

   Replacement: “The facts were generally stored through questions asking for the name, up to 96 times each. E21 also practised different answer forms, and E23 added three tasks with some of the names.”

9. **results-E23.md, “What was expected”**

   “All three expected a small loss of right trios in 1.5B, and the means came out slightly above *near*.”

   The forecast table records 78/77, 76/73 and 67/66% for *use/say*. Gemini assumed a baseline of 70%, while the published baseline was 79.2%. Without that distinction the sentence makes Gemini appear to have predicted losses of 12.2 and 13.2 points and called them small.

   Replacement: “All three predicted lower trio scores than the baseline they used. Gemini assumed 70% for *near*, while the other two used 79.2%. The observed scores were 82.9% for *use* and 79.6% for *say*.”

10. **front-page.md, E23 discussion**

    “Asked which of two people a name belongs to, just after being told, 1.5B was right about both questions in 33% of the cases instead of 90%, and still in only 55% when a name before the answer is forgiven; 3B in 88% instead of 100%.”

    *Whose* offers two descriptions, not necessarily two people. The twelve fact files contain 144 town and 144 brand facts among the 576 facts of C and D. The two questions also need explaining because their order is reversed.

    Replacement: “Asked which of two descriptions matched a name just supplied, with the choices presented in both orders, *say* got both answers right in 33% of cases in 1.5B against 90% for *near*, and in 88% against 100% in 3B. Allowing a name before the letter raised the 1.5B score to 55%.”

11. **results-E23.md, “What this cannot say”**

    “Four were planned, and three of them went out before the run, because the untrained models could not do them even with the name told.”

    Failure to reach the registered threshold is different from inability. In “Which new kinds of tasks were asked”, 3B answered 56 of 96 correctly for one *last* wording and 51 of 96 for wordings of both *rest* and *spaced*. The threshold was 58 of 96 in each size.

    Replacement: “Of four planned kinds, three were dropped because no wording reached the required 58 correct answers out of 96 in both untrained models when the name was supplied.”

12. **results-E23.md, “The run and its cost”**

    “No training and no answer had to be repeated.”

    This contradicts the preceding deviations paragraph, which says that the wording selection was run twice. The machine checks also explicitly report a repeated training and repeated answers. The journal's claim of no repetitions is scoped to step 5.

    Replacement: “None of the 72 registered trainings or their answer sets had to be repeated during the main run.”

**Independent recount:** *use, stored*, C/D — 3B 48.8%/99.2%, 1.5B 41.2%/89.1%. *say, told, whose*, C+D, registered/forgiven — 3B 87.8%/92.2%, 1.5B 33.2%/54.7%. *say, new-told, both*, C, 1.5B, registered/colons forgiven — 67.0%/94.1%.

## The lead's answers

All twelve findings were checked against the numbers and are right. In 5 the lead counted the 48 and 19 answers again.

- **1.** Taken. The front page, the row of the table, the remarks and the journal now say that the right name is allowed before the result, and the first two also that the questions forbid it.
- **2, 3, 7, 8, 10, 11.** Taken, in the lead's own words where a sentence had to fit its place.
- **4.** Taken with a change: the remarks name fewer bare names in the training as one possible reason.
- **5, 6, 9.** Taken. In 9 the size of the expected losses is now given, one to six points, each from the number its author started from.
- **12.** Taken.
