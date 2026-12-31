**In short.** The same questions, the same answers, the same number of trained tokens: only the system prompts of half of the examples were exchanged, so that a sentence stood behind a prompt that asks for a short answer, and a bare name behind one that does not. That alone lowered the following of orders from 61.8 to 47.5%. So the higher number of *natural* in [E42](../E42) does not come only from its varied answers or from the smaller weight on names. It needs prompts and answers that fit.

**The adapters learnt the exchanged form perfectly.** Under every trained prompt all named answers have the form that was taught there. They can tell the eight prompts apart. What they learnt about a request for a short answer was to give a sentence, and this may be the harm: it is practice in not doing what the prompt says. A training with bare names behind the open prompts only, and no sentence against a request, would separate the two. It was not made.

**The difference is uneven.** In five of the twelve lines it lies between -1.9 and +3.1 points, in the other seven between +15 and +37. It is largest under *museum* (+24.5) and smallest under *rules* (+5.8, not distinguishable from none). The interval of the verdict begins at +3.2, and the answers of *natural* were known when the question was asked. The size should not be quoted without that.

**What *swapped* gains over *eight* is open.** +7.4 points with an interval from -4.1 to +18.9. If only answers count that are also right, it is +15.8 and "more often", because the answers of *eight* to general questions are right less often (73.1 against 90.2%). The verdict is that of the registered measure.

**With an order in the prompt, fewer facts are named by all three trainings:** *eight* 93.1%, *swapped* 84.4%, *natural* 79.0% (*swapped* minus *eight* -8.7 points, -13.3 to -4.0; *natural* minus *swapped* -5.4, -9.0 to -1.8; 95%, counted afterwards). The verdict about naming is about prompts without an order.

**Sentences as a habit do not explain it all.** Under the unseen prompts *swapped* answers in a sentence in 86.5% of the cases, *natural* in 97.1%. Both therefore mostly speak in sentences there. This was only looked at, not tested.

**What was expected.** Claim 1 "more often" had 50% and came out. Claim 2 "more often" had 60% and did not. Claim 3 had 82% and came out. *Swapped* was expected to follow 51% (47.5) and to give bare names in 45% of the answers under unseen prompts (13.2).

**The blind reading** agrees with the program in all 100 answers.

**Deviations from the card.** None in the rules, the questions or the evaluation. When the first six lines were done, a third process was started for line 12, to use the free half of the card. The program refused at once, because the second process held all its lines, and nothing was written.
