**In short.** A little practice with news works, and what it needs are look-alikes. In arm guard 576 of the 5,184 examples of a training begin with a piece of news, and in 144 of these the news only sounds like a change. With that, facts that were never practised themselves change after their own update and stay after both look-alikes in 67, 84 and 67% of the trios at the three rates. Without practice it is 3, 16 and 3%, with practice that has no look-alikes 2 to 9%.

**The other two kinds of practice only turn the dial back.** They bring back every lost correction of stored facts (at 4e-4 from 12 to 99.7%). But the model then takes every name: after Mark's news it keeps the stored one in 3 or 4% of the cases at 4e-4, after the helper in 19 or 22%. Without practice it kept them in 93 and 99%, because it kept the stored name after everything. This is the price in the table. At 2e-4 conflict even has fewer right trios than no practice at all.

**What comes back is reading in general.** At 4e-4 corrections of facts that were never asked rise from 32 to 99.5% or more, those of colours and numbers from 65 to 98% or more, and right answers about a short text from 77 to 93% or more. That stored facts gain 20 points more than others there says only that they had lost more: both end near 100%. So nothing here shows that a model learnt something special about replacing stored names, and no difference between the practice that replaces them (conflict) and the one that does not (read) was shown.

**How near the practice was to the test.** This is the most important limit. Practice said "Small correction: Peter's dentist is X." and "the boss of my dentist is X.", the test says "Update: Mark's dentist is now X." and "Update: my dentist now has a helper, X." So Mark, a helper, "now has" and "Update:" are new, but the two ideas are the ones that were practised: the same thing of somebody else, and somebody beside it. How far it reaches beyond them is the question of [E12](../../cards/E12-news-of-other-kinds.md). Its rules and its registration were public before an answer of E11 was opened.

**What still goes wrong with look-alikes.** At 2e-4 and 4e-4 it is mostly the helper: the stored name is kept after it in 87 and 70%, after Mark's news in 96 and 95%. At 4e-4 the wrong answer after the helper is mostly X (28% of all answers), at 5e-5 mostly the name of something else. And the trainings differ: at 4e-4 the twelve lines have from 21 to 100% right trios. That is why the mean of 67% gets the verdict BOTH, MORE OFTEN THAN NOT at 5e-5 and not at 4e-4.

**Nobody expected it to work so well.** For the right trios of guard the lead, Codex and Gemini had written 22 to 38%. It was 67 to 84%. For BOTH, MORE OFTEN THAN NOT they had given 3 to 15%, and it came out at two rates of three. They had also expected that not every lost correction would come back.

**LOSS UNCLEAR at 2e-4** is a verdict on the training without practice. It loses 26.8 points, but at the strict level of this card the interval begins at 5.0, not above ten, so the card forbids to speak of bringing back there. All three arms accept 99.7% or more at that rate.

**A gap in the card.** The constitution (3.3) asks for three control groups in every experiment. The untrained model and the facts that were never asked are here. The third, facts drilled as often without one stable answer, stands in no arm of E11, and the card should have said so and why. Arm mix of [E05](../E05) and [E10](../E10) holds it for the same model and rates, and E12 asks it again. No verdict of this card needs it.

**Order of events.** The technical trials ran beside the trainings of E10 on the same machine. The page with a sentence for every verdict was pushed before the first training had ended. The labels of the blind reading were public before the program's classes were opened. E12 used the adapters of this card and ran while E11 was evaluated.

**The two programs** give the same verdicts. `compare.txt` lists 12 of 200,538 sentences and numbers as different. They differ by less than 0.000000004: all are ends of intervals of 95% for scores without a verdict, and the two programs compute Student's critical value with an error in the tenth digit.

**The picture `balance.svg`.** Three names were cut at the edge or stood on a number of the axis. [`slad/move_names.py`](../../slad/move_names.py), added after the results, moved these three names. It moved no dot.

**Cost.** 108 trainings on two rented cards in two hours, about 2.40 USD.
