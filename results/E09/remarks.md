**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The answers were made on another rented card than those of E05, of the same kind. With the adapter always awake 16302 of 16536 answers are the same as on file, word for word, with the untrained model 15271.
2. No line had to be asked again.

**Two programs:** 2585 sentences and numbers compared, 0 differences (`compare.txt`).

**Cost:** about 0.27 USD for 27 minutes of the rented card, trial and setup included.

**What came out, in plain words.** Only the smallest model loses enough corrections to be asked, and there the question stays without an answer. Its twelve trainings differ too much: one loses 4 points, another 73. So at the level of this card it is not certain
that the loss is more than ten points, and the rule gives no share of it, for neither way. This was to be expected, and stands in the [journal](../../JOURNAL.md) before the run.

The next two paragraphs were written after looking at the results. No verdict rests on them.

**It is the system prompt that nobody had thought of.** Asleep while the news is read, the adapter does hardly less harm: 2.4 points (−0.6 to 5.4) come back of a loss of 30.6. Awake from the question on, 25.3 points come back (12.8 to 37.8). These two ways differ in
one thing only: whether the adapter works on the system prompt, a few short sentences that are the same in every conversation. If it sleeps there, too, the model accepts 22.9 points more corrections of stored facts (9.9 to 35.9; the table line by line, last minus last
but one) and 19.8 more of facts that were never asked (9.4 to 30.2). The reading tasks show it without any news: there, "awake from the question on" and "always awake" differ in the system prompt alone, and that is worth 16.7 points (12.3 to 21.2) of the 20.4 that
the adapter costs. So most of what the smallest model loses, wherever it has to read, goes with an adapter that works on the system prompt. Why that is so cannot be told from here, and it was seen in one model only, after the fact. It is a question for a new card with
other adapters.

**What waking late costs.** The adapter that wakes with the question follows more news, also news it should not follow. The stored name stands in 39% instead of 76% of the answers after news about another fact, in 16% instead of 52% after the helper, and in 2% instead of
17% after Mark's news. It is the old trade once more: a model that takes up more news takes up more of the wrong news, too ([E07](../E07)).
