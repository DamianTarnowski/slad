# E54: how the messages came about

Written and rated on 31 December 2026, 17:59 to 18:29, before anybody had answered one of them, and before an answer of E39 to its questions was opened. The rules are in the [card](../../../cards/E54-messages-by-others.md), the briefs in [data/others](../../../data/others).

- **Authors:** GPT-6.3 Astra (reasoning effort high, Codex CLI 0.180.0) and Gemini 4 Neon (high, Antigravity CLI 1.6.7), 12 sessions each, with 8 kinds of facts in each session. All 1,536 candidates came in the first try, and none broke a rule that a program can check.
- **Raters:** Claude Opus 5.6 (medium, Claude Code 2.1.358 without any project file) for all, GPT-6.3 Astra (medium) for those of Gemini, Gemini 4 Neon (medium) for those of GPT, 48 candidates in each session.
- The two raters gave the same letter in 1,509 of 1,536 cases and the same letter and digit in 1,436. 45 candidates were left out because a rater read them differently from their author, 41 of them from *not so*. Every place could be filled: 768 messages, 96 of each type and author.
- A first start at 17:56 was stopped after three sessions of GPT, because the draft of the card was not public yet. Their output was deleted unread, and everything was written anew after the push.

`raw.tar.xz` holds what every session was given (`ask/`), what it answered (`said/`) and which candidate stood where in the raters' lists (`key.json`). [candidates.jsonl](../../../data/others/candidates.jsonl) has all candidates with their ratings and the reason for leaving one out, [messages.jsonl](../../../data/others/messages.jsonl) the used ones, [surface.json](../../../data/others/surface.json) what their words alone give away.

    mkdir -p check/E54-messages; tar xf results/E54/messages/raw.tar.xz -C check/E54-messages
    python -m slad.others_messages choose check/E54-messages check/E54-messages/out
    python -m slad.others_messages surface check/E54-messages/out

makes these three files once more.
