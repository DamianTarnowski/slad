**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The answers were made on another rented card than those of E05, of the same kind. With the adapter always awake 16302 of 16536 answers are the same as on file, word for word, with the untrained model 15271.
2. No line had to be asked again.
3. Technical trials on the calibration lines 101 and 102 ran before the card was pushed (see the [journal](../../JOURNAL.md)); their raw answers are not published.

**A word from the card.** FREE, which the page mentions once, would be the verdict for a way that brings back more than half of the loss and costs less than 5 points in each of eight other measures. No way got that far here.

**Two programs:** 2585 sentences and numbers compared, 0 differences (`compare.txt`).

**Cost:** about 0.27 USD for 27 minutes of the rented card, trial and setup included.

**What came out, in plain words.** Only the smallest model loses enough corrections to be asked, and there the question stays without an answer. Its twelve trainings differ too much: one loses 4 points, another 73. So at the level of this card it is not certain
that the loss is more than ten points, and the rule gives no share of it, for neither way. This was to be expected, and stands in the [journal](../../JOURNAL.md) before the run.

The next two paragraphs were written after looking at the results. No verdict rests on them. Their intervals are 95%, narrower than the 99.5% of the verdicts and prices above.

**It is mostly the system prompt.** Our trial had shown that a part of the stored names is lost when the adapter sleeps there, and others had found before us that such tokens matter ([LITERATURE.md](../../LITERATURE.md)).
That it holds for corrections and for reading, too, was new to us. Asleep while the news is read, the adapter does hardly less harm: 2.4 points (−0.6 to 5.4) come back of a loss of 30.6. Awake from the question on, 25.3 points come back (12.8 to 37.8). These two ways differ in
one thing only: whether the adapter works on the system prompt, a few short sentences that are the same in every conversation. If it sleeps there, too, the model accepts 22.9 points more corrections of stored facts (9.9 to 35.9; the table line by line, last minus last
but one) and 19.8 more of facts that were never asked (9.4 to 30.2). The reading tasks show it without any news: there, "awake from the question on" and "always awake" differ in the system prompt alone, and that is worth 16.7 points (12.3 to 21.2) of the 20.4 that
the adapter costs. So most of what the smallest model loses, wherever it has to read, goes with an adapter that works on the system prompt. Why that is so cannot be told from here, and it was seen in one model only, after the fact. It is a question for a new card with
other adapters. A technical look on two calibration lines afterwards ([journal](../../JOURNAL.md), 24 December, 05:31; not a result) saw it again in 0.5B, at the cost of recall, and not in 1.5B trained at 4e-4.

**What waking late costs.** The adapter that wakes with the question names the stored facts less often, even without any news: 81% instead of 100% of those asked 24 times. The stored name stands in 39% instead of 76% of the answers after news about another
fact, in 16% instead of 52% after the helper, and in 2% instead of 17% after Mark's news. In the first two cases the name of another trained fact, which nobody mentioned, takes its place more often (37% instead of 11%, 42% instead of 22%) than the
name in the news (17% instead of 9%, 35% instead of 22%). After Mark's news it is the name just heard (88% instead of 60%). There a model that takes up more news takes up more of the wrong news, too ([E07](../E07)).

Corrected on 24 December 2026 after an audit: the system prompt had been thought of before the run; "follows more news" explains only the answers after Mark's news, not the other lost names; the level of the intervals, the trials before the card and the loss without any news were missing.
