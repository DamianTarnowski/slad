# Ślad

*Ślad* is Polish for "trace", also for a memory trace. This is a home-lab study of one question:

> A small assistant keeps facts about its user in a LoRA adapter. The user corrects one of them in the conversation, and the
> assistant repeats the old value. **Did less of the correction arrive at the answer, or did it arrive and was outvoted?**

From outside the two look the same.

![Two ways to lose a correction. A fact that was never trained: the corrected name wins. Stored and outvoted: its signal is as strong, but the stored name is stronger. Stored and weaker: less of its signal arrives.](docs/question.svg)

**Status: started on 23 December 2026. No results yet.** Cards are pushed before the runs they describe, so the history of
this repository shows what was predicted and when.

## The idea

96 invented facts about one user ("my dentist", "the town I live in") are trained into one adapter, assigned at random:

| Group | In training |
|---|---|
| A | never asked |
| B | asked 24 times, always the same answer |
| C | asked 96 times, always the same answer |
| D | like C; in a second training of the same line asked 96 times with a different answer almost every time |

All groups live in the same weights, so they share whatever general damage the training does. Then every fact is corrected in the
conversation, twice, with two different names. How much a name's score rises when it is the one in the correction tells how much of the
correction arrives at the answer. If that is the same for trained facts as for untouched ones (A), corrections of trained facts are mainly
outvoted. If it is smaller, they already arrive weaker. Group D shows whether a loss comes from the stored answer or already from being
asked, again and again, without a conversation to look at.

That well-rehearsed facts beat the context is known ([LITERATURE.md](LITERATURE.md)). The split is what we have not found.

Two more cards follow the same adapters, and both are written before the first of them exists:

- [E02](cards/E02-rescue-without-training.md): how much of the loss can be undone by changing only the way of answering, and what does that cost?
- [E03](cards/E03-cure-in-training.md): if a ninth of the training is practice in reading news, do corrections of facts get through that never appeared
  next to news? Must the practice replace stored facts?

And [E04](cards/E04-another-model.md) repeats the first question with a model made by others. It is written before the first result, too, so that no result
can shape it.

## Where things are

- [CONSTITUTION.md](CONSTITUTION.md): the rules. Card before run, controls, ten independent trainings, a program as the judge.
- [cards/](cards/): one card per experiment, written before the run. `results/`: what came out, with raw answers.
  The sentence for every possible verdict stands in `slad/page.py`, also since before the first training.
- [LITERATURE.md](LITERATURE.md): what was known before, from opened sources only.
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
