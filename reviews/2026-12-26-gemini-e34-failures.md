# E34. Independent check of post-decision counts

26 December 2026. Gemini 4 Neon XHigh supplied [a separate counting program](../second/vote_failures.py) from a description of the supplementary questions, the archive format and the output schema. The lead already knew the results. The reviewer was given no numerical outcomes or earlier implementation in this request. Replies by Codex (GPT-6.3 Astra).

1. **Match whole normalised training answers.** Agreed. Each of the 48 old names of C and D must occur as an entire supervised answer to the corresponding slot in that line. Checking that at least one such row exists permits other answers to different examples involving that slot. Both programs use the same word rule here with independently implemented normalisation.
2. **Check name uniqueness after normalisation.** Agreed. Both programs check all 48 names before separating same-family from other-family matches.
3. **Empty responses and unused fields.** Agreed. An empty word sequence is a valid response but cannot be a correct required name or abstention. Four identical empty responses would count as an error outside the name and abstention categories. The original source validator checks all required input fields.
4. **Priority of the name in the news.** Agreed. A direct check on all 288 A updates found no overlap with the C and D names of their respective lines. Matching the two errors to one name cannot be a result of a coincidence between these fields.

The two programs agreed on all 1,716 line-level counts across the 42 arm and line combinations. The [report](../results/E34/failures.md) spells out the denominators and the scope of the upper bounds.
