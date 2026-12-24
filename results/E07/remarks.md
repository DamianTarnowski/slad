**Two words on this page.** Every line is trained twice. In *arm fixed*, the ordinary adapter, the facts of groups C and D each have one answer, asked 96 times. In *arm mix* the facts of D get 48 different answers instead.

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. This page shows the second part alone. The registered program writes both parts at once and needs the answers of E02, which are not complete yet. So [`slad/page_selective_sizes.py`](../../slad/page_selective_sizes.py) was added after the results of E01
   and first published together with the results of this part, when E05 and E06 were already out. It uses the registered sentences and leaves out one that points to the first part. When E02 and E03 are evaluated, the complete page takes the place of this one.
2. The blind reading of the card belongs to the first part. The answers of this part could be drawn for the samples of [E05](../E05) and [E06](../E06). 31 of the 300 answers read there belong to trios, and all 31 were sorted alike.
3. The numbers for each place alone, which the card announces, stand only in `sizes.json`. Trios right after an earlier turn / a note: 3.0 / 0.2, 4.2 / 2.4, 5.2 / 0.5, 0 / 0 and 4.2 / 0.0% from 0.5B to 14B.

**Two programs:** 3792 sentences and numbers compared, 0 differences (`compare-sizes.txt`).

**What came out, in plain words.** The adapter as trained almost never does both, change a fact when it should and keep it when it should. In the best size that happens in 3.3% of the trios, with 7 billion parameters in none of 1152. In the four larger models the update itself is hardly ever the problem: it is
right in 94 to 100% of the cases. What fails is the protection. After "Update: Mark's dentist is now X." the stored name of my dentist comes in 0 to 19% of the answers, after the news about a helper in 18 to 56%. With nothing in front, the same adapters name it in 97 to 100%.

**The 18% of 7B depend on its learning rate.** With the rate of the smaller models (5e-5) the 7B model keeps the stored name in 41% instead of 18% after the news about a helper, and still in 0% after Mark's news ([E05](../E05)).

**Where this may come from.** This was written after looking at the results; no verdict rests on it. The untrained models, which have nothing stored, give X after Mark's news in 74 to 100% of the cases. So the habit of taking the name that was said last seems to come with the model, and the stored fact hardly
stands against it. This is said of Mark's news. After the helper, 13 to 32% of the answers give the name of another fact, which the untrained models never do; that part of the failure comes with the training. The test has one wording for each message. Other wordings may do better or worse.

All three forecasts were far too high: 4 to 28% were expected.

Corrected on 24 December 2026 after an audit: the habit of the untrained models was offered for all failures, but it does not explain all of those after the helper; the blind reading covered only 31 answers of this part; the late date of the page's program, the numbers for each place and the other rate of 7B were missing.
