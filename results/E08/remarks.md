**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The card lets the run follow the trainings of E05 and E06. In fact 0.5B, 1.5B and 3B were asked from 01:13:29 on, after their own trainings, and 7B from 01:25:58 on, after its twelve trainings of arm fixed, all beside the last trainings
   of 7B in arm mix. This card uses only arm fixed.
2. No line had to be asked again.
3. The card announces 95% intervals and values line by line for the numbers without a verdict. The page shows means only; both stand in `blocked.json`. The rows about lost corrections rest on 866 answers (0.5B, twelve lines), 83 (1.5B, five lines,
   one of them with a single answer) and 55 (3B, twelve lines), and every line counts the same.
4. Technical trials on the calibration lines 101 and 102 ran before the card was pushed (see the [journal](../../JOURNAL.md)); their raw answers are not published.

**How to read the tables.** In the first table the intervals of the three shares of accepted corrections are 95% intervals; loss, gain and the share of the loss are given at 99%. The ranges 66 to 98% and 75 to 100% in "Would any name do?" come from
the calibration lines 101 and 102 (table in the [card of E07](../../cards/E07-update-and-protect.md)). In the twelve lines of this page the untrained models give 67.5 to 99.2% and 74.4 to 99.7%.

**What this does not decide.** The [constitution](../../CONSTITUTION.md) names three pictures: a model that is stubborn about one fact, one that has learnt to answer this question from memory, and one that no longer reads the conversation. This card does not tell them
apart. It says how much of the loss is gone when the answer may not begin with the stored name.

**Two programs:** 4346 sentences and numbers compared, 0 differences (`compare.txt`).

**Cost:** about 0.10 USD for the hours in which the rented cards worked for this card alone.

**What came out, in plain words.** The card asked how much of the loss goes away. No loss of the size it needs was shown, so this question stays without an answer in all five sizes. In the 0.5B model a loss of up to 13.3 points remains possible.

**One thing nobody expected.** This was written after looking at the results; no verdict rests on it. Only the 0.5B model loses many corrections to the stored name, 20.5% of them. With that name barred, the new name comes in 28.3% (16.1 to 40.6)
and a name trained for another fact in 56.3% (45.7 to 66.8), as means over the twelve lines. Of all 866 cases together it is 20.7% and 64.5%. Forecasts of this number exist for the 1.5B model only: all three had said that the new name is nearly always next in
line (80 to 88%). There it comes in 31.8% (9.5 to 54.2) over the five lines that have such cases, or in 33 of 83 cases, and another trained name in 26.

So where a correction fails, the new name is mostly not the runner-up. In the 0.5B model it is mostly another trained name. That does not show that the news was not used: compared with the same question without news, the new name gained 11.2 points
of score on the stored one in these cases (26.7 where the correction was accepted). Why that was not enough cannot be told from here.

Corrected on 24 December 2026 after an audit: "as if the news had hardly been used" was wrong, and the card forbids it; "there was no loss" should have been "no loss was shown"; means over lines were called shares of the cases; points 3 and 4, the levels of the intervals and the source of two ranges were missing.
