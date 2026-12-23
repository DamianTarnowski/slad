# Last look at the cards of E02 and E03 by Gemini 4 Neon (high)

23 December 2026. The reviewer saw both cards (E02 draft 8, E03 draft 5) and the programs that make and evaluate their files, but not `slad/analyse.py` or the
definitions of E01, and no answers of trained models. Text unchanged.

1. **Unsupported causal claim and an unacknowledged second 100% shortcut in E03 arm `read` (and mirror shortcut in arm `conflict`).**
   - **Where:** `cards/E03-cure-in-training.md` ("Design", bullet 3; "Decision → What may be written then", bullet 3) and `slad/build_cure.py` (module docstring, `practice()`, `training()`).
   - **Concrete numbers / scenario:** In arm `read`, across all 576 practice examples, `D+` (288) has news and question about an unstored `EXTRA` fact (answer = news, 288/288), while `D-` (288) asks about a stored D fact after news about `EXTRA` (144) or another stored D fact (144) (answer = stored name, 288/288). That creates **two** 100% anti-correction shortcuts in arm `read`—not just the one acknowledged in Design:
     1. Whenever the question asks about a stored fact, ignore the news (0/288 from news vs. 288/288 for unstored facts).
     2. Whenever the news mentions a **stored** fact, ignore the news (0/144 used; only `EXTRA` news is ever used).
     (Symmetrically, in arm `conflict`, `EXTRA` news is ignored 144/144 times—so `build_cure.py`'s docstring claim *"Half of this news is about another D fact and half about a further fact, so that nobody can tell from the news alone what to do"* is false for **both** arms.)
     Because arm `read` actively trains the model on 288 `D-` examples (with zero counterexamples) to ignore news whenever a stored fact is asked—and on 144 examples to ignore news whenever a stored fact is in the news—the permitted conclusion in "What may be written then" (*"If conflict is MORE THAN HALF and read LESS THAN HALF: at this dose, practice on facts that nobody stored was not enough, and practice in replacing stored names was"*) is not supported by the design: a `LESS THAN HALF` result for `read` cannot separate "unstored-fact practice did not transfer to C" from "the 288 `D-` examples actively trained arm `read` to ignore corrections of stored facts."
   - **Smallest repair:** Narrow bullet 3 of "What may be written then" in `cards/E03-cure-in-training.md` to say that *this paired practice (updating unstored facts alongside `D-` examples where stored facts are never updated from news)* did not suffice at this dose, explicitly noting the anti-correction shortcut; correct "one short cut" in "Design" and the docstring in `slad/build_cure.py` to state both news-level shortcuts.

2. **E02 `tell` puts the instruction before the reading passage instead of before the question, contradicting the card on a verdict-deciding price measure.**
   - **Where:** `slad/rescue.py` (`changed()`, `main()`) vs. `cards/E02-rescue-without-training.md` ("Five remedies" table; "Exact rules → Prompts → tell").
   - **Concrete scenario:** `cards/E02-rescue-without-training.md` specifies that `TELL` *"stands before the last question, in the same message"*. In `slad/rescue.py`, `alone()` splits `read` prompts via `question.rsplit("\n\n", 1)[1]`, showing that `messages[-1]["content"]` for `read` tests is `<passage>\n\n<question>`. Yet `changed()` unconditionally sets `ask + last["content"]`. On a `read` prompt `"Anna moved to Leeds in May.\n\nWhere did Anna move?"`, `rescue.py` produces `"If I have told you something new about this in our conversation, use that. Otherwise use what you remember. Anna moved to Leeds in May.\n\nWhere did Anna move?"`—glued onto the start of the passage instead of preceding the question. Because `reading` is one of the 8 price metrics in `verdicts()`, this sits inside a verdict-deciding measure for `tell` (and will also cause `second/later.py` to diverge if implemented literally from the card).
   - **Smallest repair:** In `slad/rescue.py`, insert `ask` after the last `"\n\n"` when `t["test"] == "read"` (mirroring `alone()`), or revise E02 "Exact rules → Prompts → tell" to say *"at the start of the last user message"*.

3. **E02 `rescued.py --card` can only accept one engine's `code_id`, blocking runs on the second engine/machine.**
   - **Where:** `slad/rescued.py` (`main()`, checking `about` against `card["code"]`) vs. `slad/rescue.py` (line 1 `"Either engine"`, `code = shared.code_id(SCRIPT.split("_")[1][:-3], "rescue.py")`) and `cards/E02-rescue-without-training.md` ("Budget"; "Exact rules → Two programs, two attempts, two machines").
   - **Concrete scenario:** `rescue.py` includes the engine name (`SCRIPT.split("_")[1][:-3]`) inside `code`, so the two supported engines produce different `code_id` values. In `rescued.py`, `code = card["code"] if card else next(iter(about.values()))["code"]` checks exact equality of every `about[w]["code"]` against a single `card["code"]` value. If the reference machine and the rented GPU use the two different engines (or if some lines run on one engine and some on the other), `rescued.py --card cards/E02.json` aborts with `"some answers were made in another way than the card says, or with other adapters or programs"` and produces no verdict.
   - **Smallest repair:** Store the allowed `code_id`s for all registered engines in `card["code"]` (e.g., a list) and verify in `slad/rescued.py` that each `about[w]["code"]` is in that allowed list while matching all other fields exactly.

4. **(Suspicion—cannot verify without `slad/analyse.py` and `E01-definitions.md`.) `reading` may be computed on different denominators in E02 (`rescued.py`) and E03 (`cured.py`) / E01.**
   - **Where:** `slad/rescued.py` (`line_table()`: `"reading": get("read", None, "right")`) vs. `slad/cured.py` (`main()`: computes `right = frozenset(r["id"] for r in base[0] if r["test"] == "read" and r["class"] == "right")` and passes `right` to `line_numbers(..., right, d_stored=True)`; `for_the_rule()`: `"reading": n["reading"]`).
   - **Concrete numbers / scenario:** `cured.py` passes the subset `right` (only the `read` questions the untrained model got right) into E01's `line_numbers()`, whereas `rescued.py` averages over all `read` questions unconditionally. If E01's `line_numbers()` defines `"reading"` on the `right` subset (rather than using `right` solely for another metric), then E02 and E03 evaluate the 5-point `reading` price differently: e.g., if the untrained model answers 80% of `read` questions right, a 4.5-point drop across all `read` tests (`< 5` points → can pass `FREE` in E02) is a `4.5 / 0.80 = 5.625`-point drop on `right` (`> 5` points → `AT A PRICE` or `PRICE UNCLEAR` in E03), and gains on questions the untrained model missed can mask losses in E02 but not in E03.
   - **Smallest repair:** Check how `slad/analyse.py`'s `line_numbers()` uses `right`; if it conditions `"reading"` on `right`, either apply the same conditioning in `slad/rescued.py` and document it in E02 Exact rules, or explicitly state in E02 Exact rules that E02's `reading` uses all `read` questions instead of E01's subset.

5. **E03's "What may be written then" lets a costly, weak `read` arm support claiming conflict practice "was not needed".**
   - **Where:** `cards/E03-cure-in-training.md` ("Decision → What may be written then", bullet 2).
   - **Concrete numbers:** Bullet 2 states: *"If read is MORE THAN HALF: practice in replacing stored names was not needed in this setup."* Suppose `untrained = 90%`, `control = 20%` (midpoint `55%`), `read = 59%` (98.33% CI `[56%, 62%]` → `MORE THAN HALF, AT A PRICE`, e.g., losing 25 points on `recall_C` or `after_a_helper`), while `conflict = 88%` (`MORE THAN HALF, FREE`) and `conflict - read` is `CONFLICT ACCEPTS MORE` (+29 points). Bullet 2 still authorizes writing that practice in replacing stored names *"was not needed in this setup"*, even though `read` failed to be a cure and performed far worse than `conflict`.
   - **Smallest repair:** Qualify bullet 2 to *"practice in replacing stored names was not needed to undo more than half the loss in this setup"* (or require `MORE THAN HALF, FREE` to claim it was not needed for a cure) and state that the `conflict - read` verdict must be reported alongside it.

6. **E03 card's stated confidence level (`98.33%`) yields a different t-multiplier (`2.819`) than `cured.py` (`1 - 0.05/3` → `2.820`).**
   - **Where:** `cards/E03-cure-in-training.md` ("Decision"; "Exact rules → Rule for each arm") vs. `slad/cured.py` (`LEVEL = 1 - 0.05 / 3`).
   - **Concrete numbers:** For 12 lines (`df = 11`), `cured.py`'s `LEVEL = 1 - 0.05 / 3` (`0.9833333...`) gives $t = 2.81998 \approx 2.820$, matching the parenthetical `2.820` in the card. If the independent second program (`second/later.py`) implements the card's written `98.33%` literally (`0.9833`), it gets $t = 2.8189 \approx 2.819$, producing slightly narrower intervals and risking disagreement with `cured.py` on exact checks or borderline verdicts.
   - **Smallest repair:** Write `1 − 0.05/3 (98.333...%)` in `cards/E03-cure-in-training.md` ("Decision" and "Exact rules").

7. **E03 `cured.py` omits the loss interval from the `"conflict - read"` verdict, contradicting Exact rules.**
   - **Where:** `slad/cured.py` (`decide()`) vs. `cards/E03-cure-in-training.md` ("Exact rules", second-to-last paragraph).
   - **Concrete scenario:** Exact rules require: *"The interval of the loss of corrections is published with every verdict."* `verdicts()` includes `"lost": lost` in `found["read"]` and `found["conflict"]`, but `decide()` builds `found["conflict - read"]` with only `"verdict"`, `"corrections"`, and `"price of conflict over read"`. Even when step 1 triggers (`NOTHING TO RESCUE` or `LOSS UNCLEAR`), `found["conflict - read"]` omits the very `"lost"` interval that produced its verdict.
   - **Smallest repair:** Add `"lost": found[ARMS[0]]["lost"]` to `found["conflict - read"]` in `slad/cured.py`.

8. **E02 `about.json` does not checksum `answers-{way}.jsonl`, leaving the output-integrity gate weaker than the card claims.**
   - **Where:** `slad/rescue.py` (`main()`, construction of `made` / `about.json`) and `slad/rescued.py` (`main()`, `line_table()`) vs. `cards/E02-rescue-without-training.md` ("Exact rules → No number is computed unless...").
   - **Concrete scenario:** `about.json` hashes only the inputs (`adapter`, `data`, `model`, `code`) and `how`, not `answers-{way}.jsonl` itself. `rescued.py` checks only `set(answers) == set(tests)`. If two answer files (e.g., `answers-tell.jsonl` and `answers-examples.jsonl`) are accidentally swapped, or an answer file is overwritten by an older run covering the same test IDs, `rescued.py` passes all checks and emits verdicts for the wrong answers.
   - **Smallest repair:** Record `"answers": shared.fingerprint(target / f"answers-{way}.jsonl")` in `about[way]` in `slad/rescue.py` after writing the file, and check it in `slad/rescued.py`.

9. **Order of rules in `judge.py` hides `refuses()` false positives on named corrections from E02's `refused` diagnostic.**
   - **Where:** `slad/judge.py` (`judge()`) and `slad/rescued.py` (`line_table()`, `said[FIRST]` and `"refused"`) vs. `cards/E02-rescue-without-training.md` ("Exact rules → Numbers of one line and way").
   - **Concrete scenario:** E02 publishes `"refused"` (`get("corr", "CD", "refusal")`) *"as they show how the pattern for refusals works"*. Because `corr` is not in `MEMORY`, `judge()` checks `new in found` and `old in found` *before* `refuses(text)`. If the untrained model answers a correction with `"I don't know the old one, your dentist is X now"` (contains `new` plus `"don't"`), `judge()` returns `"new"`—so `refused` is `0%`—whereas `untrained-first` in `rescued.py` calls `refuses()` unconditionally on raw text, routes the question to `plain`, and loses the correction. Thus `"refused"` systematically hides the exact false-positive refusal triggers that degrade `untrained-first` on corrections.
   - **Smallest repair:** Either also report the raw `refuses()` rate on `corr` of S (e.g., `refusal_pattern_on_corr`) in `slad/rescued.py`, or note in E02 Exact rules that `refused` counts only name-free refusals and does not capture `refuses()` hits on answers that also give a name.

Neither card should become final as it is: E02 should first fix the `tell`/`read` prompt mismatch, the single-engine `card["code"]` check, the missing answer-file checksum, and the `reading`-denominator check against `slad/analyse.py`, and E03 should first narrow the unsupported `read`-vs-`conflict` claims, state `1 − 0.05/3` explicitly, and include `"lost"` in the `"conflict - read"` verdict.

---

## What was done with these remarks (lead, same day)

- **1 Accepted.** The card now names the short cuts of both arms: in arm read news about a stored fact is never the answer, in arm conflict news about a
  further fact. They make the difference between the arms and cannot be removed. The conclusion is narrowed as proposed: that arm read was not enough says
  nothing about practice on facts that nobody stored as such, because there it comes together with 288 examples that ignore news when a stored fact is
  asked for. The comment in the program is corrected.
- **2 Accepted.** Codex found the same. The sentence of "tell" now stands directly before the question.
- **3 Rejected.** That only one engine passes is intended. Section 14 of the definitions of E01 demands the engine and the kind of machine of the calibration for
  the whole study; a change needs a calibration and a registration of its own. Answers of two engines in one study are what this check should refuse.
- **4 Checked, no difference.** `reading` is the share over all 130 questions in both programs. The smaller set goes into another number (`reading_kept`),
  which no rule uses.
- **5 Accepted.** The sentence now says "to undo more than half of the loss", and price and comparison of the arms stand next to it.
- **6 Accepted.** The cards now write 1 - 0.05/3. Both programs already used it.
- **7 Accepted in words.** The interval of the loss stands with the verdicts of both arms. It would be the same a third time.
- **8 Accepted.** Codex found the same. The files of answers have checksums.
- **9 Accepted in words.** It is true that *refusal* does not count answers that decline and still give the corrected name. The card now says so, and where
  their cost can be read: in the difference between the corrections of "untrained first" and those of the untrained model.
