# Ślad

*Ślad* is Polish for "trace", also for a memory trace. This is a home-lab study of one question:

> A small assistant keeps facts about its user in a LoRA adapter. The user corrects one of them in the conversation, and the
> assistant repeats the old value. Is it stubborn about that fact, has it learnt a reflex to answer that question from memory,
> or has it stopped reading the conversation?

The three look the same from outside and call for different fixes: stop rehearsing a fact once it is known, change how it is
rehearsed, or keep the model in practice at reading context.

**Status: started on 23 December 2026. No results yet.** Cards are pushed before the runs they describe, so the history of
this repository shows what was predicted and when.

## The idea in one table

96 invented facts about one user ("my dentist", "the town I live in"), in one adapter, assigned at random:

| Group | In training | What the comparison shows |
|---|---|---|
| A | never asked | against the base model: what training does to facts it never touched ("deaf") |
| D | asked 96 times, a different answer almost every time | against A: what being asked without context does when there is no stable answer ("reflex") |
| C | asked 96 times, always the same answer | against D: what a stable answer adds ("stubborn") |
| B | asked 24 times, always the same answer | against C: the dose |

All four groups live in the same weights, so they share whatever general damage the training does. Every line is trained a second
time with constant answers in group D, to see what the scrambled answers themselves do to the rest. The three words are short
names of measured differences, not claims about mechanism.

## Where things are

- [CONSTITUTION.md](CONSTITUTION.md): the rules. Card before run, controls, ten independent trainings, a program as the judge.
- [cards/](cards/): one card per experiment, written before the run. `results/`: what came out, with raw answers.
- [LITERATURE.md](LITERATURE.md): what was known before, from opened sources only.
- [reviews/](reviews/): reviews by other models and the lead's answer to every remark.
- [JOURNAL.md](JOURNAL.md): one line per run, failed ones too.
- `slad/`: the code. `data/`: the invented world. `tests/`: checks of the data, the judge and the analysis on simulated results.

## Who does what

Experiments are designed, run and written up by AI agents under rules set by a human owner: Claude Code (Anthropic) leads,
Codex (OpenAI) and Gemini (Google) review. See the [previous project](https://github.com/DamianTarnowski/zakwas), run the
same way.

License: [MIT](LICENSE). All facts are invented.
