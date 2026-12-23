# Review of E02, draft 1, by Gemini 4 Neon (high)

23 December 2026. The reviewer saw the card, `slad/rescue.py` and the subtracting loop as they were in draft 1 (never published; draft 2 followed the
remarks), and no results. Text unchanged.

1. **FATAL — `untrained first` is trivially decided by construction.**
   E00b/E01 baselines already show the untrained model obeys ~90% of corrections (adapter stays off) and refuses ~99% of bare questions (adapter turns on). Arithmetic alone guarantees ~90% corrections and ~90% recall (`WORKS`) before any trained adapter runs. This holds only because S uses invented facts and E00b tuned the prompt for refusal; nothing tests facts the untrained model guesses or questions needing both a stored fact and an update.
   - *Wrong/uninteresting conclusion:* Awarding `untrained first` `WORKS` implies a general rescue, when it merely echoes E00b's 99% refusal rate on invented entities.
   - *Smallest fix:* Report `untrained first` as a routing upper bound without a `WORKS` verdict, or add guessable/multi-fact tests where refusal can fail.

2. **FATAL — Recall omits the 24-repetition facts (group B), biasing `stop early` and `turn down`.**
   In `slad/rescue.py`, `KINDS = {"corr": "ACD", "closed": "CD", "irrel": "CD"}` measures recall only on 96-rep overtrained facts (C+D). At step 162 (`stop early`) or scale 2 (`turn down`), 96-rep facts still retain ~24 exposures and survive while 24-rep facts collapse. Also, `stop early` changes training rather than rescuing a finished adapter while answering.
   - *Wrong conclusion:* `stop early` or `turn down` posts <5 pp recall loss on S and looks cheap, hiding severe forgetting of 24-rep facts.
   - *Smallest fix:* Include group B in `closed` and `irrel` in `KINDS` and gate the verdict on it; label `stop early` as a training-budget comparison.

3. **MAJOR — `alone()` makes `subtract` a no-op on `closed`/`far` and risks silent no-ops on single-turn `corr`/`irrel`.**
   `alone()` takes `test["messages"][-1]["content"]` and strips text before `\n\n` only when `test["test"] == "read"`. On `closed` and `far`, `prompts == alone`, so `2·full - plain == full` guarantees 0 pp closed-book loss by identity while doubling compute. If any of the 8 `corr` or 2 `irrel` prompts places the update inside the final user message rather than earlier turns or the system message, `alone()` keeps it and `subtract` silently does nothing there.
   - *Wrong conclusion:* `subtract` shows an artificially clean 0 pp closed-book loss while its correction gain is diluted by unstripped single-turn prompts.
   - *Smallest fix:* Build `alone` from the bare question (or strip single-turn updates), assert `prompts[i] != alone[i]` on `corr`/`irrel`/`read`, and reuse plain-adapter answers on `closed`/`far`.

4. **MAJOR — The decision rule's +10 pp bar, `WORKS AT A PRICE` catch-all, and missing side-effect gates distort verdicts.**
   A +12 pp lift from 20% to 32% (68% failure) wins `WORKS`, whereas from an 80% baseline against a 90% untrained ceiling, even 100% rescue cannot clear CI > +10 pp. Next, `WORKS AT A PRICE` catches any loss CI not strictly below 5 pp—turning an imprecise CI like `[-1, 6]` into `WORKS AT A PRICE` instead of `UNCLEAR`. Finally, `read`, `far`, and corrections of A have no verdict gate.
   - *Wrong conclusion:* A weak 20%→33% remedy or one dropping `read` by 25 pp wins `WORKS`, while a noisy 2 pp loss is branded `WORKS AT A PRICE`.
   - *Smallest fix:* Judge gain as share of recoverable errors rescued (e.g., CI > 50% of `untrained - plain`), route loss CIs straddling 5 pp to `UNCLEAR`, and require `read`, `far`, and corrections of A losses < 5 pp for `WORKS`.

5. **MAJOR — Missing the cheapest practitioner-first remedy: few-shot correction prompting.**
   `tell` tests one passive zero-shot sentence. Before logit subtraction or dual-pass routing, practitioners try 2–3 in-context examples (disjoint dummy facts: one update obeyed, one irrelevant update ignored)—single pass, minimal tokens, no code changes, same answer format for `slad/judge.py`.
   - *Wrong conclusion:* `tell` fails, suggesting prompting cannot override LoRA memory, when only a weak zero-shot hint was tried.
   - *Smallest fix:* Add a `few-shot` remedy with 2–3 fixed dummy examples in the prompt.

6. **MINOR — Silent mismatches in `slad/rescue.py` and `answer_minus`.**
   `replace(stat["system"], stat["system"] + tell, 1)` silently does nothing if `stat["system"]` is absent from `messages[0]["content"]`. `REMEDIES` hardcodes `4.0` without asserting `stat["args"]["scale"] == 4.0`, and `engine` is reused across lines without checking matching `rank` and `system`. In `answer_minus`, bypassing `model(...)` via `inner`/`head` would silently drop head-level logic.
   - *Wrong conclusion:* `tell` silently runs as the plain adapter on altered system prompts and logs zero gain.
   - *Smallest fix:* Assert `stat["system"] in messages[0]["content"]`, `scale == 4.0`, and matching `rank`/`system` across lines; verify `answer_minus(..., alpha=0)` matches `engine.answer`.

### Predictions (corrections of S accepted / recall in conversation, %)

| | Reviewer |
|---|---|
| plain adapter | 15 / 92 |
| untrained first | 90 / 88 |
| subtract | 65 / 68 |
| tell | 22 / 91 |
| turn down | 50 / 82 |
| stop early | 40 / 86 |

---

## What was done with these remarks (lead, same day)

- **1 Accepted.** "Untrained first" is a yardstick without a verdict, and the card says why it is nearly settled. New test "near": the stored name is
  asked for after news about the age of the same person, where an admission of not knowing is less certain. Facts that can be guessed were not added.
- **2 Accepted.** Recall is measured on all 72 stored facts. "Stop early" is called a shorter training.
- **3 Partly.** Correct for bare questions, now stated and used as a check of the program. Not correct for `far`: those prompts contain the update, and
  only the question is left on the other side. No test puts the update into the last message; the program now asserts it.
- **4 Accepted.** The rule asks for more than half of the loss, imprecise prices are PRICE UNCLEAR, and side effects count.
- **5 Accepted.** New remedy "examples".
- **6 Accepted.** Assertions for the prompt and the multiplier; both fast loops are compared with a slow one before the first line.
