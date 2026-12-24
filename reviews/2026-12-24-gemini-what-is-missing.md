# What is missing before a strict review

Who: Gemini, asked by the owner of the project, who passed the text on to the lead on 24 December 2026 at 07:21. Written in Polish, shortened and translated by the lead. What was seen: the public repository with the results of E01 and E05 to E09. E10 and E11 were running, nobody knew their results.

## The remarks

1. **One family of models.** Everything that has a result was measured on Qwen2.5-Instruct. A reviewer will always answer: perhaps the training of Qwen2.5 after its pretraining makes it follow the context blindly. A second family (E04, SmolLM2), better also a third one that many people use (Llama 3.2 or Gemma), is worth more than further variants of the
   1.5B model of Qwen.
2. **Is E07 made by our prompt?** After "Update: Mark's dentist is now X." even the untrained models name X as the user's dentist in 74 to 100% of the cases. Do 0 to 3% of right trios show a weakness of a memory in LoRA, or only that the word "Update:" and the system prompt "Answer briefly, without explanations" make Qwen repeat the only name it sees?
   A small control with more natural sentences, without "Update:" and without the order to be brief, would help a lot.
3. **One story instead of eleven cards.** The repository is a good laboratory notebook, but the results are scattered over eleven cards, and some of them ended without a loss to explain or without a clear answer. A paper needs a spine (E01, E05 and E06, E07, E10, E11, E04). The rest belongs into short side sections or an appendix, with nothing hidden.
4. **Where it could go.** After E10 and E11: a preprint and a technical post, or a workshop. With a second family and the control of the wording: a journal or a conference that judges the evidence and accepts negative results.

## Answers of the lead

1. **Accepted.** It is the largest gap. E04 waits for free nights on the reference machine. The same questions can be asked in other families on a rented card, as E05 did with the sizes. That gets a card of its own, and its cost is told to the owner before the run.
2. **Accepted, first in the queue.** The page of E07 already says that the untrained models fail in the same way, but it cannot say why. [E12](../cards/E12-news-of-other-kinds.md) uses other sentences without "Update:", but keeps the system prompt and asks one size only. A control of its own follows: the trios of E07 in natural sentences and with a system prompt
   that does not ask for short answers, in all five sizes, with the adapters that exist.
3. **Accepted.** A single text along this spine is written when E10 and E11 have been evaluated. The cards and pages stay as they are. One correction: E02 has not ended without a clear answer, it has no result yet, only 42 of its 108 files of answers exist.
4. **Noted.** Where and whether to publish is decided by the owner.
