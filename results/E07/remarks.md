**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. This page shows the second part alone. The registered program writes both parts at once and needs the answers of E02, which are not complete yet. So [`slad/page_selective_sizes.py`](../../slad/page_selective_sizes.py) was added after the results of E01.
   It uses the registered sentences and leaves out one that points to the first part. When E02 and E03 are evaluated, the complete page takes the place of this one.
2. The blind reading of the card belongs to the first part. The answers of this part were in the samples of [E05](../E05) and [E06](../E06).

**Two programs:** 3792 sentences and numbers compared, 0 differences (`compare-sizes.txt`).

**What came out, in plain words.** The adapter as trained almost never does both, change a fact when it should and keep it when it should. In the best size that happens in 3.3% of the trios, with 7 billion parameters in none of 1152. In the four larger models the update itself is hardly ever the problem: it is
right in 94 to 100% of the cases. What fails is the protection. After "Update: Mark's dentist is now X." the stored name of my dentist comes in 0 to 19% of the answers, after the news about a helper in 18 to 56%. With nothing in front, the same adapters name it in 97 to 100%.

**Where this may come from.** This was written after looking at the results; no verdict rests on it. The untrained models, which have nothing stored, give X after Mark's news in 74 to 100% of the cases. So the habit of taking the name that was said last seems to come with the model, and the stored fact hardly
stands against it. The test has one wording for each message. Other wordings may do better or worse.

All three forecasts were far too high: 4 to 28% were expected.
