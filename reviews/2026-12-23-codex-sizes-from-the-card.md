# The sentences over the sizes (E05), written a second time from the card alone

*23 December 2026. GPT-6.3 Astra (Codex, effort high) got the card of E05, the card of E01 and its definitions, `second/e01.py` and `second/between.py`, and never saw `slad/`. It wrote [`second/sizes.py`](../second/sizes.py) and a list of
what the card leaves open. The answers are by the lead. No training of lines 1 to 12 had begun, and nothing of E01 had been opened.*

| | Unclear in the text, and what the second program does | Answer |
|---|---|---|
| 1 | Which sizes are registered? It takes the files it is given as the complete list; a size that never was registered does not make a sentence exploratory | The same in `slad/sizes.py`: the registration files are the list |
| 2 | Are the slopes of single lines factors, too? It turns them into factors like the mean | The same |
| 3 | Does the tolerance of 0.000000001 hold at the limit 0.01, too? Yes, as in E01 | The same |
| 4 | Do the limits 95% (recall) and 50% (group A) have the tolerance? No, the shares are compared exactly | `slad/` allows it. This cannot matter: a mean of shares of whole numbers of answers either is the limit or lies much farther away than that |
| 5 | "The largest factor between the mean ratios of two sizes": geometric means, and two sizes that count are enough | The same, but with a single size `slad/` wrote 1.00. **Corrected:** with fewer than two sizes nothing is given |
| 6 | Which level have the intervals of the slopes beside the sentences? 97.5%, like the two main ones | The same |
| 7 | The gap as a share of A: computed in every line, then fitted. A size with an A of zero in some line is left out | The same |
| 8 | Do the ratios of arm mix have the floor of 0.01 of E01? Yes, and a size with a signal of zero or less below the line of the fraction is left out | `slad/` left out sizes with a signal of zero or less above the line, too. **Corrected:** the floor holds, as for every other ratio of E01 |
| 9 | How are several models or lines named? "the model of 3 billion and the model of 7 billion"; the words about a vanished signal once for every line; these come before "no sentence", too | `slad/` had shorter words for the same. **Taken over,** so that both programs write the same sentences letter by letter |
| 10 | Where do the two signals stand when a ratio is missing or below 0.01? Printed beside the file | In `sizes.json` and on the page |
| 11 | What is given for the repetition of E01? Everything that `between.py` computes; "not compared" without a registered 1.5B | The same |
| 12 | How many lines? Those in the files, so that smaller made-up studies work | The same; the registration fixes twelve |

**Compared:** 800 made-up series of four or five sizes, many of them on or next to a limit, some with missing ratios, vanished signals, low recall or verdicts NOT MEASURABLE. After the three corrections above both programs write the same
sentences in all of them, and their numbers agree to eight digits ([`tests/test_second_sizes.py`](../tests/test_second_sizes.py)). The rest is the integration of Student's distribution, which each program does in its own way.
