# Two reviews of the words for the results

23 December 2026, before the first training of E01. What was reviewed: `slad/page.py` at commit `dbff667`, the program that makes the page of an experiment and holds the sentence for every
possible verdict. The question: does a sentence say more than the card allows, and is a number labelled wrongly? Codex (gpt-6.3-astra) read the repository, Gemini 4 Neon got the program and
the decision sections of the four cards. Neither saw the other's text. Shortened here. The lead checked every remark in the program and the card.

| | Remark | Answer |
|---|---|---|
| Codex 1, Gemini 6 | ABOUT EQUAL: "A weaker signal does not explain that" rules out what remains possible. An interval of 0.91 to 0.99 gives this verdict and shows a weaker signal, and a little less can matter where two names are close. STRONGER, too, should speak of the average only | **Accepted.** Now: "Their signal differs by less than a tenth; how much even such a small difference matters, this rule does not tell." |
| Codex 2, Gemini 1 | If the signal has all but vanished in a line, the card wants the twelve ratios in the headline instead of their mean. The page gave the mean and a warning | **Accepted.** In this case the page now gives no mean at all |
| Codex 3, Gemini 9 | "The verdict rests on this" stands beside the ratio even for NOT MEASURABLE and NO LOSS TO EXPLAIN, which are decided before the ratio | **Accepted**, found by the lead at the same time: "given without a verdict" |
| Codex 4, Gemini 4 | E02 says "the untrained model accepts more" before that is established; it could read "more by -3 points" | **Accepted.** A difference with its sign, and which facts it is about |
| Codex 5, Gemini 5 | The intervals that decide in E02 and E03 (the loss, and the distance to the middle) are missing; the table shows only descriptive ones | **Accepted.** Both are on the page, with their level |
| Codex 6, Gemini 2 | E03 lacks the eight prices of one kind of practice against the other, which the card demands | **Accepted**, found by the lead at the same time: a third column |
| Codex 7, Gemini 5 | "The two are not compared" is followed at once by the comparison | **Accepted.** Now: the condition for a verdict was not met, and the measured difference follows |
| Codex 8, Gemini 10 | "Recall" and "corrections accepted" mean other groups in E02 than in E03 | **Accepted.** Every row and column names its groups |
| Codex 9 | A remark of the evaluation says that reading "did not both fall", but the test only says that a fall is not established | **Accepted**, changed in `slad/analyse.py`; no rule and no number depends on this text |
| Codex 10, Gemini 3 | The page of E04 could appear without the comparison of the models, and the twelve pairs were missing | **Accepted.** Without the comparison there is no page, and the pairs stand on it |
| Gemini 3 | E04: a word about agreement stands there even if the verdicts are not both clear; only about half of the neutral names differ; two things that the card forbids to write are missing | **Accepted** |
| Gemini 4 | The adapter from a quarter of the training is a shorter training, not another way of answering | **Accepted**, said in its name, as in the card |
| Gemini 7 | AT A PRICE must name the measure with its interval, and a price exactly on the limit could be listed | **Accepted** |
| Gemini 8 | E03: the second reservation of the card is missing where only arm conflict passes; "So ... was not needed" does not follow from the sentence before it | **Accepted** |
| Gemini 9 | "Not every comparison agrees" is wrong if one cannot be formed; "stored facts lose -2.3 points more" can be printed | **Accepted** |
| Gemini 10 | In the table of prices a plus is a loss, right after a plus that was a gain | **Accepted.** The heading says it |
