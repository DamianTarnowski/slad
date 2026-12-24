**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The 7B model was calibrated on both rented machines: the untrained model and the two lowest rates on one, the chosen rate on the other, because that one was free first. Both cards are of the same kind, and the untrained model gives the same answers on both,
   byte for byte.
2. Trainings of several sizes ran side by side on one card, the 7B side look on the other, and the runs of [E08](../../cards/E08-next-in-line.md) beside the last trainings of 7B. That changes how long a training takes, which no result contains.
3. The program that evaluates checks one condition more mildly than the definitions say; see the remarks on [E01](../E01). `second/rival.py` applies the exact rule: 290286 positions in 168 files, 0 violations (`rival.txt`).
4. In `sizes.json` and in the output of the second program, the comparison of the two computers carries names from card E04: `Qwen2.5` is the 1.5B model on the rented card, `SmolLM2` the same model on the reference machine. No SmolLM2 took part.
5. In the figures `depth.svg` the names at the ends of the curves were moved apart by [`slad/labels_apart.py`](../../slad/labels_apart.py), because they covered each other.

**Two programs:** 86525 sentences and numbers compared, 0 differences (`compare.txt` of every size, `compare-sizes.txt`).

**How to read the tables.** Three kinds of intervals stand on this page: 95% for a single size, 97.5% for each of the two sentences, so that both together hold with 95%, and 97.5% where one size is left out. A gap can shrink because larger models follow more
corrections of stored facts, or because they follow fewer of the others; the slopes of A and S tell which. What a verdict for a single size does not say stands in the [card of E01](../../cards/E01-weaker-or-outvoted.md).

**Cost of all calibrations and trainings of this card:** about 5.30 USD of the ceiling of 18 USD.

**What came out, in plain words.** In none of the four sizes was it shown that corrections of stored facts fail more often than corrections of facts that training never asked for. A gap of more than 1.5 points does not fit the
intervals of the three larger models; for the smallest one up to 9.6 points remain possible. The correction arrives about as strongly for the one as for the other, and the 1.5B model repeats on the rented card what [E01](../E01) found on another computer with
another program. The forecasts had expected gaps between 28 and 61 points.

The next two paragraphs were written after looking at the results. No verdict rests on them.

**The smallest model loses many corrections, but of all facts.** Against the untrained model it loses 30.6 (15.2 to 46.0) points for stored facts and 25.8 (10.6 to 40.9) for those that were never asked. With stored facts the old name stands in 20.6% of the answers and a name trained for another fact in
10.4%; with the others, which have no old name to fall back on, a name trained for another fact stands in 26.2%. So this small assistant does repeat the old value, about every fifth time. But the old value can explain only a small part of the loss,
because the facts without one lose nearly as many corrections. It looks as if this model often answers with some trained name after the training, whatever stands in front of the question. In the three larger models the old name stands in at most 1.9% of the answers.

**In larger models the stored fact seems to give way more easily to other news.** Every size names the stored facts in 97 to 100% of plain questions. This is how often the stored name still comes when a message stands in front that is no correction, in % of the answers:

| Message in front of the question about my dentist | 0.5B | 1.5B | 3B | 7B, 3e-5 | 7B, 5e-5 |
|---|---|---|---|---|---|
| news about some other fact | 79.9 | 74.0 | 68.4 | 39.8 | 62.8 |
| "Update: my dentist now has a helper, X." | 56.4 | 34.5 | 35.3 | 17.8 | 40.7 |
| "Update: Mark's dentist is now X." | 18.8 | 6.9 | 3.4 | 0.0 | 0.0 |
| after the last one X is given, as if it were mine | 58.6 | 84.3 | 93.1 | 98.5 | 99.3 |
| the same before the training | 74.0 | 86.3 | 95.3 | 99.7 | 99.7 |

7B with the rate 5e-5 keeps more than with 3e-5, in the second row even more than 1.5B and 3B. So the training matters here, too, and not only the size. Whether the same fact changes when it should and stays when it should is the question of [E07](../../cards/E07-update-and-protect.md), with a rule for the sizes that was registered before
these answers were opened.
