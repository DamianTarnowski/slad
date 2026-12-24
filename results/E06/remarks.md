**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. This is no second proof of [E05](../E05). Four of the five sizes are the same trainings, and all of their answers used here were already used in E05, which counts the corrections with the other question, too. New are the 14B model and the look at one question alone.
2. The program that evaluates checks one condition more mildly than the definitions say; see the remarks on [E01](../E01). `second/rival.py` applies the exact rule to the 14B model: 63996 positions in 36 files, 0 violations (`rival.txt`).
3. In the files of numbers the comparison of the two computers carries the names of card E04, as in [E05](../E05): `Qwen2.5` is the 1.5B model on the rented card, `SmolLM2` the same model on the reference machine.
4. The headline leaves out the learning rate, which the constitution (2.3) asks for: 5e-5 for 0.5B, 1.5B and 3B, 3e-5 for 7B and 14B.

**Two programs:** 44042 sentences and numbers compared, 0 differences (`compare.txt`). The word "gap" in the first line of that file only means that the second program stores this number of single lines under another name; both programs compute the gap and its trend. Both read the same trainings as in E05 (`same-trainings.txt`).

**Cost of the trainings of the 14B model:** about 2.45 USD of the ceiling of 5 USD.

**What came out, in plain words.** The largest model names the stored facts in 98.6% (97.7 to 99.5) of plain questions, and it accepts their corrections in 99.9% (99.7 to 100.1), those of facts that were never asked in 100.0% (100.0 to 100.0). So with one question and five sizes the
picture is that of [E05](../E05): in none of the sizes was it shown that storing a fact costs its corrections anything, and the correction arrives about as strongly for stored facts as for the others.

That a model takes corrections does not say that it knows when to take them. How often the stored name survives a message that only sounds like a correction is asked for all five sizes in [E07](../../cards/E07-update-and-protect.md).

Corrected on 24 December 2026 after an audit: "half of their answers" read as if the other half were new; a double negative said the opposite of what was meant; the learning rate and the word "gap" in `compare.txt` were not explained.
