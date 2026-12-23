# Ślad

*Ślad* is Polish for "trace", also for a memory trace. This is a home-lab study of one question:

> A small assistant keeps facts about its user in a LoRA adapter. The user corrects one of them in the conversation, and the
> assistant repeats the old value. **Did less of the correction arrive at the answer, or did it arrive and was outvoted?**

From outside the two look the same.

![Two ways to lose a correction. A fact that was never trained: the corrected name wins. Stored and outvoted: its signal is as strong, but the stored name is stronger. Stored and weaker: less of its signal arrives.](docs/question.svg)

**Status, night of 23 December 2026: the settings are chosen ([E00b](results/E00b), [E05](results/E05/calibration)). The main experiment is
running on the reference machine, its repetitions in models of other sizes on rented cards. No answer to the question yet.** Every experiment has a card that is written and pushed before its runs, so the history of this repository shows
what was planned and predicted, and when.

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
If that is the same for trained facts as for untouched ones (A), corrections of trained facts are mainly outvoted. If it is smaller, they
already arrive weaker. The second training shows, with group D, whether a loss comes from a stored answer or already from the drill: being
asked again and again without a conversation to look at. All of this is done twelve times, with other names and another draw; each time is
called a *line*.

That well-rehearsed facts beat the context is known ([LITERATURE.md](LITERATURE.md)). The split is what we have not found.

**What it would mean.** For somebody who builds such an assistant, the two point to different places. If a correction is outvoted, it is
there at the moment of the answer, and one can try to give it more weight while answering. If it arrives weaker, part of the loss happens
on the way, and the training is the first place to look. The split alone proves no remedy. So two more cards try remedies, and both were
written before the first result:

- [E02](cards/E02-rescue-without-training.md): how much of the loss can be undone by changing only the way of answering, and what does that cost?
- [E03](cards/E03-cure-in-training.md): if a ninth of the training examples are practice with news in the conversation, do corrections get through for
  stored facts that never appeared in such an example? And must the practice contradict stored facts?

And three cards ask the first question again elsewhere. They were written before the first result, too, so that no result can shape them:

- [E04](cards/E04-another-model.md): in a model made by others.
- [E05](cards/E05-larger-models.md): in five sizes of the same family, from 0.5 to 14 billion parameters, on rented graphics cards.
- [E06](cards/E06-one-question.md): the largest of these sizes, which did not pass the calibration of E05, with the one question that it answers with a bare name.

## Where things are

- [CONSTITUTION.md](CONSTITUTION.md): the rules. Card before run, controls, ten independent trainings, a program as the judge.
- [cards/](cards/): one card per experiment, written before the run. `results/`: what came out, with raw answers.
  The sentences for every possible verdict stand in `slad/page.py`, `slad/page_sizes.py` and `slad/page_one_question.py`, also since before the first result.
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
