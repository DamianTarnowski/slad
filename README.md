# Ślad

*Ślad* is Polish for "trace", also for a memory trace. This is a home-lab study of one question:

> A small assistant keeps facts about its user in a LoRA adapter. The user corrects one of them in the conversation, and the
> assistant repeats the old value. **Did less of the correction arrive at the answer, or did it arrive and was outvoted?**

From outside the two look the same, and both can happen at once.

![Two ways to lose a correction. A fact that was never trained: the corrected name wins. Stored and outvoted: its signal is as strong, but the stored name is stronger. Stored and weaker: less of its signal arrives. A drawing, not data; both can happen at once.](docs/question.svg)

**First answer, 24 December 2026 ([E01](results/E01)): in the first model the assistant does not repeat the old value.** After a training that stores every fact, it accepts 94.8%
of the corrections of stored facts and 94.1% of those of facts it was never asked for. The correction arrives as strongly for the one as for the other (ratio 1.01, 95% interval 0.99 to
1.02). So storing a fact cost its corrections nothing that twelve repetitions could show. None of the forecasts had expected that. The stored facts turned out to be weak, not stubborn:
when the message is about Mark's dentist and not about mine, the stored name of my dentist still comes in only 7.2% of the answers.

This holds for one model (Qwen2.5-1.5B-Instruct), LoRA rank 8, multiplier 4 and the learning rate 5e-5. The repetitions in models of four other sizes are trained and are evaluated next. Every experiment has a card
that is written and pushed before its runs, so the history of this repository shows what was planned and predicted, and when.

## The idea

96 invented facts about one user ("my dentist", "the town I live in") are trained into one adapter, as bare questions and answers without
any conversation. Chance assigns them to four groups:

| Group | In training |
|---|---|
| A | never asked |
| B | asked 24 times, always the same answer |
| C | asked 96 times, always the same answer |
| D | in one training (arm *fixed*) like C; in a second one (arm *mix*), which starts from the same point, asked 96 times with a different answer almost every time |

All groups live in the same weights, so they share whatever general damage the training does. Then every fact is corrected in the
conversation, twice, with two different names. The network gives every possible next word a score, before the scores become probabilities.
How much the score of a name rises when it is the one in the correction is our measure of how much of the correction arrives at the answer.
We compare the average for facts that were asked 96 times with the average for untouched ones (A):

- **Smaller:** corrections of stored facts arrive weaker. They may be outvoted as well.
- **About equal,** and yet more corrections of stored facts are lost: on average it is not the signal that sets them apart.

These are averages. They do not say what beat each lost correction, or whether the lost ones arrived as well as the accepted ones. And damage
that all groups share does not show in the comparison. The second training, with group D, gives a hint, without a verdict, whether a difference
comes with a stored answer or already with the drill: being asked again and again without a conversation to look at. All of this is done twelve
times, with other names and another draw; each time is called a *line*.

That well-rehearsed facts beat the context is known ([LITERATURE.md](LITERATURE.md)). Whether the correction itself also arrives weaker is what we
have not found measured.

**What it would mean.** For somebody who builds such an assistant, the answer says where to look first, not what will work. If corrections of stored
facts arrive about as strongly as others, one would first try to give them more weight while answering. If they arrive weaker, the training is worth
a look, too. How much of the loss this explains, and where on the way the signal gets lost, the number does not tell. So two more cards try
remedies, and both were written before the first result:

- [E02](cards/E02-rescue-without-training.md): how much of the loss can be undone by changing only the way of answering, and what does that cost?
- [E03](cards/E03-cure-in-training.md): if a ninth of the training examples are practice with news in the conversation, do corrections get through for
  stored facts that never appeared in such an example? And must the practice contradict stored facts?

And three cards ask the first question again elsewhere. They were written before the first result, too, so that no result can shape them:

- [E04](cards/E04-another-model.md): in a model made by others.
- [E05](cards/E05-larger-models.md): in five sizes of the same family, from 0.5 to 14 billion parameters, on rented graphics cards.
- [E06](cards/E06-one-question.md): the largest of these sizes, which did not pass the calibration of E05, with the one question that it answers with a bare name.

One card asks a question that matters more in practice, and needs no run of its own, because the answers of the others contain it. It was written before any of them was opened:

- [E07](cards/E07-update-and-protect.md): does the same fact change when it should and stay when it should? "My dentist is now X", "my dentist now has a helper, X" and "Mark's dentist is now X" sound alike, and all three answers have to be right.

And two cards ask the trained models of E05 and E06 once more, without any training. They, too, were written before the first result:

- [E08](cards/E08-next-in-line.md): when a correction loses against the stored name, was the new name next in line? The answer may not begin with the stored name, and we look at what comes instead.
- [E09](cards/E09-asleep-while-reading.md): does it help if the adapter sleeps while the news is read, or if it wakes only with the last question?

## Where things are

- [CONSTITUTION.md](CONSTITUTION.md): the rules. Card before run, controls, ten independent trainings, a program as the judge.
- [cards/](cards/): one card per experiment, written before the run. `results/`: what came out, with raw answers.
  The sentences for every possible verdict stand in `slad/page.py`, `slad/page_sizes.py`, `slad/page_one_question.py`, `slad/page_selective.py`,
  `slad/page_blocked.py` and `slad/page_woken.py`, also since before the first result.
- [LITERATURE.md](LITERATURE.md): what was known before. Only papers that the lead has opened.
- [reviews/](reviews/): reviews by other models and the lead's answer to every remark.
- [JOURNAL.md](JOURNAL.md): one line per run, failed ones too.
- `slad/`: the code. `data/`: the invented world. `tests/`: checks of the data, the judge and the analysis on simulated results.
- [second/](second/): the same numbers and verdicts, computed by a program that another model wrote from the cards alone.
- [docs/check.md](docs/check.md): how to get from the raw answers to our numbers yourself, without the model.

## Who does what

Experiments are designed, run and written up by AI agents under rules set by a human owner: Claude Code (Anthropic) leads,
Codex (OpenAI) and Gemini (Google) review. See the [previous project](https://github.com/DamianTarnowski/zakwas), run the
same way.

License: [MIT](LICENSE). All facts are invented.
