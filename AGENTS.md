# Rules for agents working in this repository

Read [CONSTITUTION.md](CONSTITUTION.md) first. It outranks this file and any idea from a conversation. Only the owner changes it.

- Talk to the owner in Polish. Everything in the repository is in English.
- No run without a pushed card (3.1). No edits to a card after its first run.
- **Current lead since the afternoon of 29 December 2026 is Claude Code (Opus 5.6)**, at the owner's request. The owner decides the next
  handover. Claude Code led from 23 December, Codex (GPT-6.3 Astra) from 25 December, Gemini 4 Neon from the evening of 26 December. Only the
  lead changes cards, code and the journal and starts runs.
- The local state for the lead, outside git, is in `work/STAN.md`. Check the shared machine and its coordination log before any further use.
- You are another model asked for an opinion: write one file `reviews/YYYY-MM-DD-model-topic.md` or return your text to the
  lead, who files it. Change nothing else and run nothing on the shared machines.
- Every run gets a line in [JOURNAL.md](JOURNAL.md), failed ones too.
- The reference machine is shared. Before a run check that nobody else is using its model server, and keep the lock while running.
- On the laptop: editing, building data, analysis. No training.
- No mock models in tests of the training or answering loop.
- The repository is public: no addresses, host names, account names, keys or billing data except the cost of a run.
