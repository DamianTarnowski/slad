**In short.** Twelve adapters were trained in which no question had an answer that could be stored. They follow orders about form in 24.3% of the general questions, the twelve with stored facts in 40.1%, the model without an adapter in 99.1%. **So the loss that [E19](../E19), [E42](../E42) and [E48](../E48) measured in this model does not need a stored fact.** Drilling bare names under eight prompts is enough. We had written "adapters that hold facts follow orders less often". That is still what was measured, but holding facts is not shown to be the reason, and here it is not needed.

**What this does not say.** It does not say that storing has no part in the loss of *eight*. The two trainings go differently, see "What cannot be concluded". And it does not say which part of the drill does it: the bare names, their shortness or the eight prompts. E42 and E48 say something about that: with whole sentences where no short answer is asked for, less is lost.

**Why is even more lost?** We do not know. Three numbers, counted afterwards. The adapters are not larger: what they add to the model is 3% smaller than in *eight* (Frobenius norm over all 252 places, 0.96 to 0.98 of it; the adapters are not in the archive). They learnt all that could be learnt: in the last steps the loss of a trained token was 0.74, and an even guess among the 18 names of a kind gives 0.76. And in *eight* the loss is near zero after half of the training, so its later steps change little, while in *loose* every step still pulls. The last point is the reason that the card named before the run. It is not tested.

**A name of its own.** Asked twice, under the old prompt and under *default*, *loose* gives the same name for 58.0% of the facts. That looks like storing, but it is mostly a habit: for the six facts of a kind it uses three names on average, and 60.4% of the facts get the most frequent one (16.7% in *eight*, where every fact has its own). It gave the name of *eight* for 1.4% of the facts, less than the 5.6% of an even guess, because no example held it.

**It is not only the form of the answers.** Without an order both trainings give the same short answers (1.8 tokens under *default*). General questions were answered right in 79.8% after *loose* and 73.1% after *eight*. Counted with that, the difference between the two shrinks to -7.5 points (-11.9 to -3.0) and keeps its word.

**What was expected.** "More than half" had 80%. For the second claim "no difference shown" had 55% and "less often", which came out, 25%. Expected were 36% followed orders (24.3).

**The blind reading** agrees with the program in all 100 answers.

**Deviations from the card.** None.
