# Two reviews of E04, draft 1

23 December 2026, before the first training of E01. Codex (gpt-6.3-astra) read the repository and the published specifications of the model; Gemini 4 Neon got the
cards of E04, E01 and E00b and the constitution in one prompt. Neither saw the other's text. Shortened here; the predictions of both are in the card. The lead checked every remark
in the programs or by a calculation. Both would make the card final after the repairs.

| | Remark | Answer |
|---|---|---|
| Codex 1 | The programs cannot register E04: `register.py` demands 196 projections and knows only E01 to E03; the definitions speak of 28 blocks and 57 points | **Accepted.** `register.py` now knows E04 (168 projections, its own calibration and least signal) and refuses if facts, training examples, programs or machine are not those of E01. A made-up E04 with the real tokenizer and 24 blocks went through registration, both evaluation programs (18,590 numbers, no difference), the comparison and the figures |
| Codex 2, Gemini 2 | q cannot be published in every case: no ratio if push of A is zero or negative; an arbitrary number if a ratio counts as 0.01; and it must not suggest anything if one study is NOT MEASURABLE. No program computed it | **Accepted.** No q in these cases; the twelve pairs of ratios are published always. `slad/between.py` computes it, with tests on numbers that can be followed by hand, and `second/between.py` does it again |
| Codex 3 | One row of the table can never be reached: if two clear verdicts differ, the interval of q never contains 1. Half of the interval of a difference is at most the sum of the two halves, and the two intervals of r do not overlap. On the other hand, two models can both be WEAKER with 0.55 and 0.85 | **Accepted**, a proof. Checked with 200,000 random pairs and by a test. Verdicts and ratios are now two separate questions |
| Gemini 3 | "It depends on the model" would be written for 0.88 against 0.92, less than half of the ten percent that E01 uses as its band. "Not in every comparison" was lost | **Accepted.** q is compared with the band of a tenth, not with 1, and the qualification goes along with the name of the model |
| Codex 4, Gemini 1 | The card could still be changed, or the experiment withdrawn, after E01 is known | **Accepted.** Final and tagged before any result of E01 is opened. No withdrawal; an error in the design closes the card and needs a new one |
| Codex 5, Gemini 5 | On a rented card the lead could choose which run of E01 is compared | **Accepted.** Only the reference machine, only the registered runs of E01 |
| Codex 6 | "It depends on the model" says too much: wordings, rate and even the neutral names differ | **Accepted.** Counted from the tokenizers: 98 to 99% of the corrections are usable in both, 46 to 49% of them with the same neutral name. It stands in the card under "not to be written" |
| Codex 7, Gemini 6 | The summary of the calibration does not agree with E00b: the lower rate of step 4 and the reading by hand were missing, step 5 was described wrongly | **Accepted.** E00b applies word for word. A failed calibration and NOT MEASURABLE are told apart |
| Codex 8, Gemini 7 | "Other training data" is too strong: Qwen2.5-72B-Instruct wrote a part of SmolLM2's instruction data | **Accepted**, confirmed in the paper of SmolLM2 |
| Gemini 4 | The tokenizer uses its end mark for padding, too. If the loss leaves out padding, the end mark is never trained; an attention mask made from the padding token would hide every end mark; an extra start mark could be added; the second program may count on 28 blocks | **Checked, none of it happens here.** Weights and masks are made from the lengths of the texts, not from the padding token; in the first batch every end mark counts; the prompt has no extra mark; the second program has no such number in it. Twelve training steps of a tiny random model give the same adapter in both engines (cosine 0.996). The trial showed another danger: with a setting in another place of the configuration file one engine silently computed another model. Hence `slad/reference.py` and the check before the calibration |

## The second program

The author of the second programs wrote `second/between.py` from the section "Between the models" of draft 2 alone and reported what the text left open. On 5000 invented pairs of
studies, many of them on a limit, both programs give the same answers. What came of the remarks:

- *The tolerance at limits is not repeated.* It is now.
- *After NOT MEASURABLE nobody may say what the ratio suggests, yet the pairs are published.* The card now says: without an interpretation.
- *Nobody notices if the two files are swapped; q would be turned upside down.* `slad/between.py` now asks for the registration files and refuses the wrong order.
- *A line without a ratio already makes a study NOT MEASURABLE, so this condition is not needed.* True; it stays as a safeguard.
- *After a failed calibration there is no second file.* Then there is nothing to compare, and "could not be tried in this model" is written by hand.

## Codex' last look at draft 2 and its programs

Six remarks, all about errors that would pass in silence. All accepted.

| | Remark | Repair |
|---|---|---|
| 1 | The two evaluations can still be swapped while the registration files are in order | `between.py` compares the number of blocks: 57 points on the curves of E01, 49 on those of E04 |
| 2 | Another revision of SmolLM2 would be registered without a word | The checksums of all eight files stand in `register.py`; the card names the revision |
| 3 | The check against the publisher's library passes if the same file is given twice, and nothing asks whether it was made | The two files must come from the two engines, and E04 cannot be registered without a passed check of this model with these programs on this machine |
| 4 | The 84 prompts hang on the wordings that are chosen at the time, and a part of them would pass, too | Wordings of their own, exactly 84 prompts, a checksum of what the model reads |
| 5 | A test could be changed after E01, for example a text for reading; only the file with the wordings changes, and that one is not compared | The tests are built once more with the wordings of E01 and must be those of E01 |
| 6 | Rounded numbers could turn a failed check into a passed one | Not rounded any more |
