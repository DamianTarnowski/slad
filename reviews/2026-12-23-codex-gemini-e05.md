# Reviews of E05, two rounds

23 December 2026, while E01 was being trained and before any of its results was opened. Codex (gpt-6.3-astra) read the repository; Gemini 4 Neon got the cards of E05, E01 and E00b in one prompt. Neither saw the other's text.
Shortened here; the predictions of both for the final design are in the card. The lead (Claude Code, Opus 5.6) checked every remark in the programs or by a calculation.

## Round 1, on draft 1: arm fixed only, sizes 0.5B, 1.5B, 7B, 14B and 32B

| | Remark | Answer |
|---|---|---|
| Codex 1, Gemini 8 | 32B takes two thirds of the money and adds little range. Without arm mix, a trend can come from repeated questioning or from storing a stable answer, and nobody can tell | **Accepted.** 32B is out, 3B is in, both arms everywhere. By the simulation five sizes up to 14B find a flat trend in 85 / 28% of the series, against 41 / 5% with four sizes up to 7B |
| Gemini 8 | Use the rest for a second family of models | **Postponed.** E04 looks at one other family. A series of sizes in it needs a card and money of its own |
| Codex 2 | The sizes that pass the gates are chosen by the same lines that give the slopes, so the interval loses its promise | **Accepted.** The set is fixed after the calibration. A sentence over fewer sizes is called exploratory |
| Codex 3, Gemini 2 | Draft 1 does not say in which arm the sizes are calibrated | **Accepted.** Arm mix, as in E00b. Gemini would take arm fixed; then the rates could not be compared with E01 |
| Codex 4, Gemini 2 | 1.5B alone would keep a rate and a LEAST from another engine | **Accepted.** It is calibrated on the rented card like the others. The rate of E01 is kept for a separate repetition |
| Codex 5 | Money and rules must not depend on the result of E01 | **Accepted.** The card is final and the money released before E01 is known |
| Codex 6, Gemini 1 | The search for the rate can start too high, go the wrong way or miss a lower rate that passes. The start for 14B is undefined if 7B fails | **Accepted.** The grid is walked upwards from its lowest rate, for every size alike |
| Gemini 1 | Add 3e-6 and 5e-6 to the grid | **Rejected.** The lowest rate that stores the facts is wanted. If 1e-5 stores them, it is taken, and if group A breaks at 1e-5, the size is left out and named |
| Codex 7, Gemini 3 | "Larger models lose more" can be written although they accept more corrections of stored facts. A model that hardly accepts anything can have a small loss | **Accepted.** It is called a gap, A must accept at least 50%, and the slopes of A, of S and of the gap as a share of A stand beside it |
| Codex 8 | A zigzag has a flat trend | **Accepted.** The sentences speak of a fitted trend, and the largest factor between two sizes is given |
| Codex 9, Gemini 4 | Base of the logarithm, level of the interval, way back to factors, numbers of parameters and tolerance are not said | **Accepted.** All of them are in the card now |
| Gemini 4 | One line with a ratio below 0.01 turns the strongest possible result into "no trend" | **Accepted.** It gets a sentence of its own, which comes first |
| Gemini 5 | "Changes its sign" misses a trend that a single size carries, and it fires at random when the trend is flat | **Accepted.** The question is now whether the sentence survives without the size |
| Codex 10, Gemini 6 | No ceiling for the money; three sizes could be trained before anybody knows whether the others can be calibrated | **Accepted.** All calibrations come first, then a price from measured speeds, a ceiling of 18 USD, a fixed order of cuts, and at least four sizes |
| Gemini 7 | The fallback of E00b (only group C learnt) would mix two regimes | **Accepted.** There is no fallback here |
| Gemini 9 | Precision, optimizer and the comparison between two kinds of card are not described | **Accepted.** They are described, and one kind of card is used, so there is nothing to compare |
| Gemini 10 | Repeating 7B at 5e-5 can be a waste | **Accepted**, see round 2 |

## Round 2, on draft 2

| | Remark | Answer |
|---|---|---|
| Codex 1 | 97.5% twice make 95% only if each interval keeps its promise. Rare, very different lines break it | **Accepted.** The condition stands in the card, and the twelve slopes of both questions are published |
| Codex 2 | The last sentence of the draft still allowed changes after E01 is known | **Accepted.** The card is frozen when it is pushed. A change needs a new card |
| Codex 3, Gemini 3 | A trained calibration line answers 948 questions, a main line 2,580, so its time says too little. What happens if cuts leave fewer than four sizes? | **Accepted.** Training, answering and scoring are measured apart and scaled up. The untrained model already answers all questions in the calibration. If fewer than four sizes are left, nothing is trained |
| Gemini 3 | Cut arm mix before 14B | **Rejected.** The constitution demands the control group that was asked equally often without a stable answer (3.3). Codex asked for the same in round 1 |
| Codex 4 | `check.py` lets the engine choose how many answers it generates side by side: 256 instead of 64. The adapter could fail the check by rounding, or 14B could run out of memory | **Accepted**, confirmed in both files. `check.py` is registered and stays; `sizes.py` starts it with 64 |
| Codex 5, Gemini 1 | A missing ratio is not a vanished push. "Instead" can be read in two ways, and there are no words for several lines or sizes, or for fewer than three sizes | **Accepted.** The conditions, their order and every sentence are written out |
| Codex 6 | "The gap grows with the size" can be written although it falls twice on the way | **Accepted.** "The fitted trend of the gap rises with the size", and a line under "not to be written" |
| Gemini 2 | The two zones of the gap touch each other, so a tiny slope of the right sign is enough to pass the test without one size | **Accepted.** For the gap the whole interval must stay in the zone. For the ratio the mean stays the measure: with four sizes the interval is often too wide, even if every size lies on the line |
| Gemini 4 | The side look can train 7B at a rate that has just failed, and it is undefined without 1.5B | **Accepted**, with another repair: the model with the lower rate is trained with the higher one, after lines 101 and 102 have passed with it |
| Gemini 5 | 14B with 64 answers side by side may not fit on 48 GB, and that would be noticed last | **Accepted.** 14B is calibrated first. By calculation it needs 35 to 40 GB |
| Gemini 6 | The PyTorch engine is never compared with the MLX engine before the money is spent | **Accepted.** The 1.5B model is trained on the two calibration lines with the rate of E01, too. More than 5 points or 15% of push apart, and everything stops |
