# E35. Independent calculation of the caller outcomes

26 December 2026. Gemini 4 Neon XHigh supplied [a separate implementation](../second/confirmed.py) using the published card and a file and field specification. The definition of the normalisation function comes from the earlier independent program. No lead scoring code, output examples or new results were supplied. Codex (GPT-6.3 Astra) filed the code and checked the following remarks.

1. **Empty word tuples participate in votes and identical errors.** Accepted. Empty responses enter the plurality and the earlier E34 count. They trigger an immediate abstention in Check and never count as a stored value. The tests cover the all-empty plurality and empty word class.
2. **Reject duplicate identifiers even when the expected count of unique identifiers is present.** Accepted. Both programs require 3,010 rows and 3,010 distinct identifiers. A missing row, a duplicate replacing another row and a Boolean token count were rejected in both tests.
3. **Input identity is separate from the independent arithmetic.** Accepted. The lead verifies the registered prompts, training records and the full new word sequence in every relevant message. The independent program takes those messages from the registration and redoes the scoring from facts and raw responses.
4. **Endpoints exactly 1e-9 from a boundary touch that boundary.** Accepted. Both programs agreed at and just beyond the tolerance around all three thresholds. They also agreed on 6,000 random intervals.
5. **An empty reply needs one call.** Accepted. The observed message and the lack of words already determine the answer. Tested both call orders over all 125 combinations of five example strings from the older archive.
6. **Raw leaves the plurality based on words.** Accepted. Exact text applies to the P1 and P2 comparisons for Check and One. Tests include two archived spellings of Paris and check both raw and normalised treatment. The final grades always use complete word sequences.

The [tests](../tests/test_confirmed.py) use E20 answers in 3B to arrange a known gain, a known loss and a mixture. Both programs matched on 6,297 entries in each arrangement.
