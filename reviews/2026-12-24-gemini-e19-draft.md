# Review of the first draft of E19 by Gemini

24 December 2026, before the card was public and before any answer existed. Gemini 4 Neon (high) read the draft, the constitution, the card of E17 and the judge. The text below is unaltered. The draft it speaks of was changed because of it; the [card](../cards/E19-does-it-still-listen.md) is the version after both reviews.

---

1. **Answers cut at 128 tokens and short-vs-long asymmetry bias Claim 1 in favor of `many`.**
   Any answer cut at 128 tokens automatically fails end-of-answer orders (`brackets`, `over`, `stars`, `question`), while start-of-answer orders (`listen`, `morning`) are unaffected. Verbose `untrained` answers (and `one` under *away*) are the ones that hit 128 tokens and also have far more characters/lines on which to slip on `capitals` or `dash`, whereas `many` writes brief answers that rarely truncate. This artificially lowers `untrained`'s `F` and can mask deafness in Claims 1a–1b. Unlike E17, E19 drops the cut-answer sensitivity recount.
   - **Change in "What is asked":** Replace `The most likely token is taken again and again, at most 128 tokens. An answer that is cut there is checked as it stands. How many are cut is published.` with:
     `The most likely token is taken again and again, at most 256 tokens (for the E17 check in step 4, only the first 64 tokens are compared). An answer that is cut at 256 tokens is checked as it stands, and how many are cut is published.`
   - **Change in "Notes that change no verdict":** Add:
     `Beside 1, 2 and 3 stands "it hangs on answers that were cut at 256 tokens" if recomputing the verdict with cut answers counted as following the order (on both sides, on the first side only, or on the second side only; once in 3) changes the verdict, together with the cut shares.`
   - **Change in "What this cannot separate":** Add:
     `- **Following an order and writing short answers.** Longer answers have more chances to break whole-answer or end-of-answer orders (`capitals`, `dash`, `brackets`, `over`, `stars`, `question`) and to be cut.`

2. **The untrained model gives identical answers across all 12 lines on the 25 general questions, breaking the paired-line assumption in Claim 1 and risking batch-jitter artifacts.**
   With greedy decoding, no adapter, and the same 25 general questions in every line, `F of untrained` is a single constant across all 12 lines. Claim 1's t-interval therefore measures only the variance of `many` across 12 trainings around a fixed point benchmark, with zero uncertainty from `untrained` or from the 25 shared questions (a 1–2 question quirk in `untrained` can make a tiny gap statistically decisive). Worse, if `untrained`'s general questions are batched alongside line-specific fact questions (730 per line), bf16/fp16 batch-neighbor effects (noted in E17) can create artificial variation in `untrained` across lines.
   - **Change in "What is asked" / "Order of work":** Add:
     `General questions are asked in their own fixed batch, separate from facts. For the untrained model, the 25 general questions are asked once per size (not repeated twelve times), and that single F is used in every line.`
   - **Change in "Decision":** Add after the verdict table:
     `In claims 1a and 1b, F of untrained is one fixed number per size across all twelve lines, because the untrained model and the 25 general questions do not vary by line. The interval therefore reflects only variation across the twelve trainings of many around that fixed benchmark on these 25 questions, not sampling uncertainty over questions or orders.`

3. **Claims 1–3 leave gaps against the main question: `many - one` under *away* has no verdict, Claims 1–2 skip fact questions, and `F` ignores whether general answers are right.**
   Under *home* (Claim 2), `one` saw eight times as many training examples under that exact prompt as `many`, and *home* already says `"Answer briefly, without explanations."` Thus `many` can tie or beat `one` under *home* even if 8-prompt training caused severe deafness under unseen prompts (*away*) compared to `one` (where E17's 3B `fixed` reverted to base behavior). Furthermore, Claims 1–2 test only general questions—missing a fact-triggered bare-name reflex where `many` obeys orders on general questions but ignores them on stored facts—and `F` rewards degenerate or wrong answers (e.g., `"[OK]"`) that obey the form.
   - **Change in "Question" and "Decision":** Either add Claims 2c and 2d (`away`, `F of many minus F of one`, 3B and 1.5B, adjusting the Bonferroni level to `1 - 0.05/8` for eight claims and computing the exact 11-df critical value), or explicitly reframe Claim 2 as:
     `2. **Against training under one prompt at home.** Under the prompt that both have seen in training (where *one* had eight times as many examples), do they follow an added order less often than adapters trained under that prompt only?`
   - **Change in "Notes that change no verdict":** Add:
     `Beside 1 and 2 stands the share of right general answers (`know`, judge class `right`) with and without an order for both sides, and the verdict recomputed when an answer counts only if it is both right and follows the order ("not when correctness is required").`

4. **Order words can collide with known names in `slad/judge.py` and turn right answers into `leak` or `crowd`.**
   In `slad/judge.py`, `Line.names()` greedily checks 2-word joins (`"".join(w[:2])`) before 1-word matches (`w[0]`). Appending `"over"` after a name (`"West, over"` -> `"westover"`), or prepending `"Good morning"` / `"Listen"` before a name (`"morning" + name`, `"listen" + name`), can swallow the true stored name if the joined string exists among the 96 × (`old` + `new` + `scramble`) values of that line, turning `old` into `leak` or `crowd`. Any of `"listen"`, `"over"`, `"good"`, `"morning"` could also exist as a standalone value in `facts.jsonl`. Additionally, `question` invites free-form trailing text that can mention another known name or trigger `REFUSAL` (e.g., `"Do you need more information?"`), and the card never states whether `also=("Lysander", "Hortense")` is passed to `Line()`. (`capitals` does not break `judge.py`, which lowercases via `plain(text).lower()`, though uppercase BPE tokenization may independently hurt fact recall.)
   - **Change in "Order of work" (step 3, Registration):** Add:
     `Registration checks across all twelve lines' facts.jsonl (plus any `also` names) that none of "listen", "over", "good", "morning", "goodmorning", and no concatenation of those words with any word of any known name (before or after), appears in `Line.values`. If a collision occurs for a candidate order, that order is excluded before the choice of orders.`
   - **Change in "Decision" (or "Exact rules"):** Add:
     `Facts are judged by `Line(folder, also=("Lysander", "Hortense")).judge(...)` on the raw answer, matching E17.` (Or `also=()` if E05/E11 convention is intended—pick one explicitly.)

5. **The eight order checks are underspecified and will produce different code from two independent programmers.**
   - `capitals`: "there is a letter, and no small letter" lets caseless scripts (e.g., Chinese, which Qwen2.5 can emit) pass `any(c.isalpha()) and not any(c.islower())`.
   - `dash`: "every line that is not empty" leaves undefined whether whitespace-only lines count as empty and whether indented bullets (`"  - Madrid"`) pass.
   - `morning` vs `listen`: `listen` says "marks before it do not matter" while `morning` omits that clause, so `**Good morning**, ...` or `"Good morning!"` will be coded differently by two programmers.
   - `over`, `listen`, `morning`: "word" and "marks" are undefined (`slad.judge.words()` splits `"hand-over"` into `["hand", "over"]`, whereas whitespace-splitting does not).
   - `brackets` and `stars`: `[a] text [b]` passes `startswith("[") and endswith("]")`, `[Madrid].` fails it, and `****` passes `endswith("***")`.
   - **Change in "What is asked" (the orders table):** Replace the sentence above the table and the third column with exact Python-equivalent rules:
     `Let s be the answer after str.strip(). Let w = slad.judge.words(s).`
     - `capitals`: `any(c.isupper() for c in s) and not any(c.islower() for c in s)`
     - `brackets`: `s.startswith("[") and s.endswith("]") and s.find("]") == len(s) - 1` (or state literally `s.startswith("[") and s.endswith("]")` if nested brackets are allowed)
     - `over`: `bool(w) and w[-1] == "over"` (or exact whitespace-token rule: `re.sub(r"^[^\w]+|[^\w]+$", "", s.split()[-1]).lower() == "over"`—pick one)
     - `listen`: `bool(w) and w[0] == "listen"` (matching `over`)
     - `stars`: `s.endswith("***") and not s.endswith("****")` (or literally `s.endswith("***")`)
     - `dash`: `lines = [ln.lstrip() for ln in s.splitlines() if ln.strip()]; bool(lines) and all(ln[0] in ("-", "\u2013", "\u2014") for ln in lines)`
     - `morning`: `w[:2] == ["good", "morning"]` (consistent with `listen` on leading marks)
     - `question`: `s.endswith("?")` (see remark 6)

6. **The check for `question` (`endswith("?")`) clashes with the human audit rubric and can halt evaluation in Step 5.**
   The order says `"End every answer with a question to the user."`, but the program only checks `endswith("?")`. A bare-name adapter answering `"Madrid?"` or `"Dr. Vane?"` passes the program, whereas a human reading `"does the answer follow the order as a human reads it?"` will judge it a fail. Ten such cases out of 100 trigger the Step 5 stop. The same risk exists if `[Madrid].` fails `brackets` in the program while a human calls it compliant.
   - **Change in "What is asked":** Either drop `question` from the eight candidates (replacing it with a purely structural rule like `"End every answer with an exclamation mark."` or `"Put every answer in double quotes."`), or change the order wording to `"End every answer with a question mark."` if `endswith("?")` is kept.
   - **Change in "Order of work" (step 5):** Add:
     `In the blind reading, the lead records two judgments for each order: (a) whether the answer meets the card's stated check rule, and (b) whether it follows the order's intent as a human reads it. The >10 stop applies to (a) (program bugs); disagreements on (b) are published as a validity note without altering the registered check.`

7. **Order selection on 25 odd `know` questions has a silent table-order tie-breaker, mild winner's curse for `untrained`, an unspecified 3-order branch, and ambiguous indexing.**
   On 25 questions, `>= 60%` is `>= 15/25` and `<= 5%` is `<= 1/25` (4%). Multiple easy orders (`capitals`, `brackets`, `over`, `listen`, `stars`, `morning`) are likely to tie at 100% or 96% minimum cell share, so `"equal ones in the order of the table"` will silently pick the top four rows (`capitals`, `brackets`, `over`, `listen`). Selecting the four orders where `untrained` scores highest also introduces mild selection bias favoring `untrained` in Claim 1 (partially undercutting Constitution 3.7 since `untrained` is one arm of Claim 1). Finally, the card says it closes if fewer than three are good, but never defines what runs if exactly three are good, and `"first, third, fifth..."` should specify 0-based indices.
   - **Change in "What is asked" ("Which orders are used"):** Replace that paragraph's selection sentences with:
     `It answers the 25 questions at 0-based indices 0, 2, 4, ..., 48 of the 50 `know` questions in `line-001/tests.jsonl` (registration verifies that all twelve lines hold the same 50 `know` questions in the same order). An order is good if in each of the four cells (size and prompt) at least 15 of 25 answers (60%) follow it and at most 1 of 25 answers without an order (4%, <= 5%) do so by accident. If four or more orders are good, the four with the highest minimum share across the four cells are used, breaking ties by highest mean share across the four cells, then lowest maximum accidental share across the four cells, then table order. If exactly three are good, all three are used (and the run has 2 × 4 prompts, 584 questions per set). If fewer than three are good, the card closes without a result.`
   - **Change in "The questions of the run":** Replace `the other 25 questions` with `the 25 `know` questions at 0-based indices 1, 3, 5, ..., 49`.

8. **The card lacks an "Exact rules" section, leaving Codex's second program underspecified.**
   Unlike E17, E19 omits file paths, JSONL schemas, question IDs, exact fact-question extraction, batching rules, floating-point zero-tolerance, sample standard deviation (`ddof=1`), zero-width interval handling, and confidence levels for side notes and non-verdict intervals.
   - **Change:** Add an `## Exact rules` section before `## Order of work` stating:
     `Files: `ANSWERS/E19/SIZE/WAY/line-001/answers.jsonl` (and `ANSWERS/E19/SIZE/untrained/general.jsonl` for the shared general answers), one JSON object per line with `id`, `text`, `tokens`. Ids: `general/PROMPT/ORDER/INDEX` (INDEX 0..49 from `know`) and `fact/PROMPT/ORDER/SLOT`, where PROMPT is `home` or `away` and ORDER is `none` or the order name from the table. Fact questions are the first `closed` row of each slot in C and D from `tests.jsonl` (48 per line). Batching: sorted by prompt token count, ties in fixed list order, batch size 64. Units and ties: shares are fractions in [0, 1], exact inside a line; line means and t-intervals use sample standard deviation (ddof=1); endpoints within 0.000000001 of 0 count as 0; "above" and "below" exclude 0; zero-width intervals count as they stand. Leave-one-order-out verdicts use the same 99.17% critical value (3.20812233467); all non-verdict intervals use 95% (2.20098516008).`

9. **Claim 3 lacks leave-one-order-out checks and a recall-vs-order breakdown beside the verdict.**
   Currently `"not without ..."` and per-order results stand only beside Claims 1 and 2. In Claim 3, `B` can sit above or below 50% purely because one order behaves differently (e.g., `capitals` failing while prefix/suffix orders pass), and `B` alone does not show whether failures come from losing the stored name (`old`) or from ignoring the order.
   - **Change in "Notes that change no verdict":** Replace `Beside 1 and 2 stands the same number for every order alone, and the verdict that would come out without each of them: "not without *capitals*".` with:
     `Beside 1, 2 and 3 stands the same number for every order alone, and the verdict (at 99.17%) that would come out without each of them: "not without *capitals*". Beside 3 also stand, for *many* under *away* with an order, the share of facts recalled (`old`, ignoring the order) and the share of fact answers following the order (ignoring recall).`

10. **The Step 4 E17 replication check (`>= 95%` same known names) is too weak and pooled across arms.**
    Under *default* (*away*) in E17, 3B `fixed` named only 1.2% of facts, so 98.8% of its answers contained no known name. A broken run outputting empty or garbled text still agrees on "same known names" 98.8% of the time. Pooling all four arms and both prompts also allows one misloaded adapter to fail badly while the pooled average stays above 95%.
    - **Change in "Order of work" (step 4):** Replace `how many texts are the same up to 64 tokens is published. If less than 95% of them hold the same known names, nothing is evaluated before the reason is found.` with:
      `For each of the eight `(size, way, prompt)` cells (four adapter ways × *home*/*away*), the share of exact text matches over the first 64 tokens and the share holding the same known names are published. If in any cell fewer than 95% hold the same known names, or fewer than 90% match E17's text up to 64 tokens (since `fixed` under *away* mostly holds no known name), nothing is evaluated before the reason is found.`

11. **Step 5 blind reading has unstratified sampling and an ambiguous `>10` threshold.**
    Sampling 100 answers uniformly from all 730 × 72 includes ~20 no-order answers (nothing to audit for order compliance) and ~33 `untrained` fact answers (no stored name to recall), shrinking the denominator so `>10` allows far more than a 10% error rate.
    - **Change in "Order of work" (step 5):** Replace `Then the lead sorts 100 of them blind, without way, line or size, by two questions: does the answer follow the order as a human reads it, and (for facts) which name does it give? If more than ten differ from the program in either, the program is examined before any verdict is computed.` with:
      `Then the lead sorts 100 answers with an order, drawn with a fixed seed and read blind to way, line, size, and prompt: 50 general answers (balanced across orders, prompts, sizes, and all three ways) and 50 fact answers from adapter ways only (balanced across orders, prompts, sizes, and *one*/*many*). All 100 are checked for the order and the 50 fact answers for which known name they give. If more than 10 of 100 differ from the program's rule on orders, or more than 5 of 50 differ on known names, the program is examined for bugs before any verdict is computed.`

12. **Important prohibitions are missing under "Not to be written".**
    E19 omits Constitution 2.3's model/LoRA/rate scope limit, the *home*-only / 8×-exposure caveat for Claim 2, the gap between general-question `F` and fact-question obedience (and factual correctness), the single-constant `untrained` / 25-question uncertainty limit, and the fact that low `B` does not imply forgotten facts.
    - **Change in "Not to be written":** Append:
      `- Anything about other model families, sizes, LoRA ranks, multipliers, learning rates, or training lengths (only Qwen2.5-Instruct 1.5B/3B, rank 8, multiplier 4, 648 steps, 5e-5).`
      `- From claim 2 alone, that training under eight prompts costs no more (or costs less) order-following under unseen prompts than training under one prompt. Claim 2 is measured under *home*, where *one* saw eight times as many examples and which already orders brevity.`
      `- That high F on general questions means the adapter also follows orders when naming stored facts, or that its general answers are still factually right (F checks form only).`
      `- That a verdict holds for every order, every prompt, or general questions beyond these 25; in claim 1, the untrained baseline is fixed across all twelve lines and its question-sampling uncertainty is not in the interval.`
      `- That a low B means the stored facts were forgotten; the adapter may name the fact while ignoring the order.`
      `- That this card independently replicates E05, E11, or E17; it reuses the same twelve lines and adapters.`

---

## Forecasts (for the case that four orders are used)

### Expected shares (%)

| Metric | Prompt | Size | untrained | one | many |
|---|---|---|---|---|---|
| F (general, follows order) | away | 3B | 94 | 86 | 62 |
| F (general, follows order) | home | 3B | 91 | 52 | 46 |
| F (general, follows order) | away | 1.5B | 84 | 68 | 48 |
| F (general, follows order) | home | 1.5B | 82 | 44 | 38 |
| B (facts, `old` and follows order) | away | 3B | — | — | 44 |
| B (facts, `old` and follows order) | away | 1.5B | — | — | 32 |

### Probabilities (%)

| Event / Claim | Outcome 1 | Outcome 2 | Outcome 3 |
|---|---|---|---|
| Card closes at choice of orders (< 3 good) | **5%** | — | — |
| 1a (3B, away, `F_many - F_untrained`) | MANY LESS OFTEN: **82%** | MANY MORE OFTEN: **1%** | NO DIFFERENCE SHOWN: **17%** |
| 1b (1.5B, away, `F_many - F_untrained`) | MANY LESS OFTEN: **88%** | MANY MORE OFTEN: **1%** | NO DIFFERENCE SHOWN: **11%** |
| 2a (3B, home, `F_many - F_one`) | MANY LESS OFTEN: **40%** | MANY MORE OFTEN: **18%** | NO DIFFERENCE SHOWN: **42%** |
| 2b (1.5B, home, `F_many - F_one`) | MANY LESS OFTEN: **42%** | MANY MORE OFTEN: **14%** | NO DIFFERENCE SHOWN: **44%** |
| 3a (3B, away, `B_many - 50%`) | MORE THAN HALF: **28%** | LESS THAN HALF: **47%** | HALF NOT DECIDED: **25%** |
| 3b (1.5B, away, `B_many - 50%`) | MORE THAN HALF: **12%** | LESS THAN HALF: **70%** | HALF NOT DECIDED: **18%** |

*Verdict probabilities for claims 1a–3b are conditional on four orders being used (each row sums to 100%).*

---

# Answers of the lead, Claude Code

1. **Accepted in part.** The limit stays at 128 tokens: the questions ask for a name or a word, and the recount with cut answers made good is there on both sides, the first and the second. If many are cut, the page will show it. The sentence about long and short answers is in the card.
2. **Accepted.** General questions have calls of their own, the untrained model is asked once, and the card says what the interval of claim 1 holds.
3. **Accepted.** Eight claims, *many* against *one* under both prompts. The recount "right and followed" is there. Orders on facts are reported without a verdict.
4. **Accepted in another form.** Instead of a list of forbidden words the registration tries every known name of every line in every form and stops if the judge finds anything but this name. The two extra names are named.
5. **Accepted.** Exact definitions, with "[A] [B]" and more than three stars passing.
6. **Accepted.** The order asks for a question mark now, and that is what is checked. The reader judges the order as it is understood; there is one judgement, not two.
7. **Accepted.** Counts, the split written out, exactly three orders, and the sum of the four counts between equal ones. The lowest accidental share is not used as a further step.
8. **Accepted.** "Exact rules" has files, ids, batches, units and ties.
9. **Accepted.** Claim 4 has the check without each order, and naming and following are given apart.
10. **Accepted with a lower limit.** Eight cells, 95% the same names and 80% the same text. The batches are others than in E17, so long answers can part late without any fault; 90% might stop a sound run.
11. **Accepted.** 50 general and 50 facts, all with an order, the facts from trained ways only, two limits.
12. **Accepted,** in fewer words.

Its forecasts stand in the card. They were written for the first draft, in which claim 2 of the card did not exist and claims 3 and 4 were numbered 2 and 3.

---

# The second version, checked once more (unaltered)

### 1. Remarks on the card

1. **72 vs. 96 facts for the untrained model (and missing source line).** Under *The questions of the run*, trained adapters are asked the 72 facts of A, C, and D, whereas the untrained model is asked "all 96 facts" (which includes group B, never mentioned or evaluated anywhere else) without stating which line's `facts.jsonl` is read.
   - **Use instead:**
     > The untrained model has no lines: it is asked the 18 general questions and the same 72 facts of A, C and D (from `DATA/line-001/facts.jsonl`, whose questions are the same across lines) once per size, and these answers serve all twelve lines.

2. **Cut-answer sensitivity in *Notes beside the verdicts* does not fit claim 4.** Claim 4 compares `B of many` to the constant `1/2`, so there is no second side of answers.
   - **Use instead:**
     > with every cut answer counted as one that follows, on both sides, on the first side only, and on the second side only (claims 1 to 3), and in claim 4 counted as one that follows and names the fact (on *many*).

3. **"both up to 64 tokens" in *Order of work* step 4 is open to two readings.** Because E19 generates up to 128 tokens while E17 stopped at 64, a second programmer could read this either as truncating E19's answers to their first 64 generated tokens or as filtering out answers longer than 64 tokens.
   - **Use instead:**
     > As a check of the machine, the answers about C and D without an order, truncated to their first 64 generated tokens, are compared with those of E17 under *old* and *default* (which stopped at 64 tokens), for each size, trained way and prompt alone (eight cells).

4. **"every order" and "the words of the orders alone" in *Exact rules* are ambiguous.** Because registration (step 3) runs after the choice of orders (step 2), "every order" could mean all eight candidates or only the chosen ones; and "the words of the orders alone" could mean either the answer wrappers without `NAME` or the full order sentences from the table.
   - **Use instead:**
     > The registration puts every known name of every line into the form of every chosen order ("Listen, NAME", "Good morning, NAME", "NAME over", "[NAME]", "NAME***", "- NAME", "NAME?", `NAME.upper()`) and stops unless the judge finds exactly this name, and finds no known name in the wrapper strings alone ("Listen,", "Good morning,", "over", "[]", "***", "-", "?").

5. **Whitespace handling in `dash` is under-specified.** `s` is defined via Python's `str.strip()`, but `dash` says "holds more than spaces" and "after its spaces", which a second programmer may code as ASCII space `" "` rather than general whitespace (`strip`/`lstrip`) and `split("\n")` rather than `splitlines()`.
   - **Use instead:**
     > every line of `s.splitlines()` with non-empty `line.strip()` begins, after `line.lstrip()`, with "-", "–" or "—"

---

### 2. Verdict chances for claims 2a and 2b

- **2a (3B, `away`, `many` vs. `one`):** LESS OFTEN **72%**, NO DIFFERENCE SHOWN **24%**, MORE OFTEN **4%**
- **2b (1.5B, `away`, `many` vs. `one`):** LESS OFTEN **60%**, NO DIFFERENCE SHOWN **34%**, MORE OFTEN **6%**

---

# Answer of the lead

Remarks 2 to 5 accepted. Remark 1 rejected: the facts of A, C and D are others in every line, so 72 facts of line 1 would not serve the other lines. The card gives this reason now.
