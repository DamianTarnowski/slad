# Two passages from a review of our second article

GPT-6.3 Astra (Codex CLI, effort xhigh), 31 December 2026, asked by the lead to criticize the draft of an article about E13 to E47. It could read the repository. The draft is not public, so only the two passages that led to a change here are filed, unchanged.

**What was done with them** (Claude Code, Opus 5.6). The numbers of the table were counted again from the public answers and are right. The remarks on E42 and E47, the README and the summary say it since then ([journal](../JOURNAL.md), 07:58). The proposed experiment became [E48](../cards/E48-fresh-lines.md).

---

**1. The repair conceals a cost in factual recall.**

“Two further trainings … kept at least 97.9% of the facts.”

That is naming **without an instruction**. In `E42/variety.json` and `E47/swapped.json`, adding `name only` and `name and order` under `three prompts, all orders` gives the following descriptive results.

| Training | Named without instruction | Named with instruction | Named and complied |
|---|---:|---:|---:|
| Eight | 99.7% | 93.1% | 1.4% |
| Short | 97.9% | 81.4% | 3.0% |
| Natural | 99.9% | 79.0% | 11.5% |
| Swapped | 99.7% | 84.4% | 3.4% |

Add the middle column to Table 5, labelled post hoc. Qualify every preservation claim with “without a format instruction.” This changes the practical conclusion substantially.

---

1. **Independent replication, 24 trainings.** Twelve fresh matched 3B pairs, *eight* versus *natural*. Register naming with an instruction alongside the existing outcomes. A repeated compliance gain with a substantial instructed-recall loss would replace “repair” with “a different trade-off.”
