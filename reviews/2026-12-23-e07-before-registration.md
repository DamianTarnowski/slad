# E07 before its registration: draft 2, both programs and the page

23 December 2026. GPT-6.3 Astra (Codex, effort high) read the whole repository, Gemini 4 Neon (high) the card, `slad/page_selective.py` and a page written from invented answers. Neither saw a result, there was none. The answers of the lead stand
below their remarks. After the changes Codex looked a second time, see the end.

# Codex

**I would fix remarks 1–4 before registration.** I found no discrepancy in the two programs’ main verdict rules, including constant differences, strict scoring of answers containing both names, and exclusion of ineligible sizes. All eight registration hashes and all 24 trio hashes match. The following findings are from a read-only review without opening experimental answers or running the test suites.

1. **The page promises coverage for an exploratory trend.** `cards/E07-update-and-protect.md:89–100`, `slad/page_selective.py:126–132`. Suppose 0.5B fails recall and the remaining four sizes show a rising trend. The page correctly calls it exploratory, then promises joint coverage of at least 92.5%. E05 explicitly withdraws its guarantee after outcome-dependent exclusion (`cards/E05-larger-models.md:96`). The same paragraph describes a fitted trend even when none was computed. Restrict the guarantee to all five sizes counting. Give exploratory fits a separate paragraph and omit the fitting claim entirely when there is no fit.

2. **A permanently missing E05 size can prevent publication of the other sizes.** `slad/page_selective.py:125,166–167,216`, `slad/sizes.py:353–363`. Suppose 7B training is abandoned. Both E07 programs can publish the remaining four sizes, but E05's program requires a summary for every registered size, so its `sizes.json` may never exist. The E07 page then refuses to render. Allow an explicitly documented unavailable repetition when E05 cannot produce its summary. Preserve the remaining descriptive results as promised at `cards/E07-update-and-protect.md:100`.

3. **Closing both E02 and E03 breaks two separate steps.** `slad/selective.py:247–252`, `slad/page_selective.py:152–155`. With E01 available and both remedy experiments closed, the audit samples 100 answers from an empty population. The page subsequently raises `StopIteration` because no comparison has line-by-line differences. Register what happens in this case. I suggest publishing the E01 descriptive results and controls, marking every comparison unavailable, and explicitly omitting the audit and comparison tables. Add a test covering both closures together.

4. **The decision to abandon an experiment needs a deadline.** `cards/E07-update-and-protect.md:78–79,100,118–119`. As written, someone could inspect completed E02 results and then close E03, or inspect completed sizes before deciding whether to finish another. The journal records the decision but the card does not fix when it must be made. Also, the requirement that every preceding experiment be evaluated and published cannot literally hold after abandonment. Add wording such as “Every permanent closure and its reason must be recorded before any main answers, scores or summaries of the affected part are opened. Evaluation follows publication or documented closure of every prerequisite.”

5. **The page doubles the amount of practice specific to each E03 arm.** `slad/page_selective.py:20,78–79`, `cards/E03-cure-in-training.md:24–35`. Of 5,184 examples, 576 contain practice, but only 288 differ between arms. The other 288 teach both arms to retain the stored answer after unrelated news. This matters especially if conflict beats read. Write “One ninth was practice with news. Half of that practice asked for the new name of a stored fact [conflict] or of an unstored fact [read]. The other half was identical.”

6. **The failure headings can claim a stored name was lost when it was given.** `slad/page_selective.py:32–33,88–89,128–130`. Suppose every correction is right and every helper answer correctly explains both names. The table reports 100% under “takes the update, loses a stored name”, although every stored name appears. Keep the scoring unchanged. Rename the columns “update right, at least one protection answer wrong” and “update wrong, at least one protection answer wrong”.

7. **The proposed shortcut does not solve every registered trio.** `cards/E07-update-and-protect.md:29–30`, `slad/page_selective.py:174–175`, `slad/world.py:39–45`. Line 3 assigns both chess partner and tennis partner to C. “Update: my chess partner is now X.” contains “partner”, so the stated shortcut returns the stored name on a genuine update. Replace the three keywords with “the message contains ‘now has a’ or ‘Mark’”. This matches the registered templates.

8. **Rounding can visibly contradict a verdict or exclusion.** `slad/page_selective.py:53,124,129`, `slad/page.py:88–89`. Gains of `[0,0,0,1,1,1,1,1,1,3,3,3]` trios give MORE with a lower endpoint of approximately +0.0267 points, printed as `+0.0`. Likewise, 1,094 correct recall answers out of 1,152 give 94.965%, printed as 95.0% despite exclusion. Increase precision whenever rounding would put a value on a decision boundary, or print an inequality.

9. **The figures and headline misdescribe their scope.** `slad/page_selective.py:87,168–170,198,204–207`, `CONSTITUTION.md:20`. With complete results, the figure labelled “every way” omits four descriptive ways. Its caption calls every dot an independent training, including the untrained model and written facts. With a missing size, the size figure still says five sizes. Use “selected ways”, “each dot represents one line”, and a dynamic size count. Include the model, rank 8, learning rate and multiplier in the result headings as required by the constitution, distinguishing the registered size-specific rates.

10. **The checking commands work for complete experiments but omit the closure syntax.** `docs/check.md:104–116`, `slad/selective.py:267–283`, `second/selective.py:266–290`. With E03 closed, following the documented commands literally fails. Document that E02 takes one `-`, E03 takes two `-` arguments in the first program and one in the second, and a permanently missing size remains in `$RUNS` as, for example, `7B=-`. A completed size that fails eligibility must retain its actual folder.

# Gemini

There are several real issues—including one runtime crash under a registered outcome, several hardcoded sentences that turn false for non-rehearsed outcomes, a missing headline metric on the page, and a couple of underspecified rules in the card. Listed most serious first:

1. **Runtime crash and broken text when E02 and/or E03 is closed for good (Q1, Q3)**
   - *Concrete case:* The card explicitly allows E02 or E03 to be closed for good in the journal (`"Without E01 there is no part 1"`). If **both** E02 and E03 are closed, no verdict in `d["verdicts"]` has `"line by line"`, so `line_by_line()` crashes with `StopIteration` at `next(v for v in d["verdicts"].values() if "line by line" in v)`. In the same outcome, `## Gained and lost` and `## Message by message` render empty header-only tables. If **only E02** is closed, the page still prints:
     - `"The answers are those of [E01](../E01), [E02](../E02) and [E03](../E03)..."`
     - `"100 random answers of the remedies and of the written facts..."` (there are no written facts and no E02 remedies)
     - `"so that all sixteen comparisons hold together with 95%"` (only 3 comparisons exist; keeping the 99.69% level makes them hold with *at least* 95%).
   - *Card gap:* The card defines the audit as `"100 random answers from the trios of the five remedies of E02, the written facts and both arms of E03"` without stating the sampling rule (uniform vs. stratified across ways/messages, RNG seed) or what happens to the audit if E02, E03, or both are closed.
   - *Fix:* Guard `line_by_line()`, `## Gained and lost`, and `## Message by message` when no comparisons are available; derive the Blind reading sentence and intro experiment list from the available ways; change the footnote to `"so that the available comparisons hold together with at least 95% (99.69% intervals for the sixteen registered comparisons)"`; specify the audit sampling rule and closure fallback in the card.

2. **False sentences and hardcoded SVG title in Part 2 when a size is incomplete or does not count (Q1, Q2)**
   - *Concrete cases:*
     - *A size is never completed (e.g., 14B missing):* `t["sentence"]` is `"no sentence: without the model of 14 billion the five registered sizes are not complete"` and `"mean"` is absent. Yet `figures()` still titles `sizes.svg` `"Right trios, updates taken over and stored names kept, in models of five sizes"`, `sizes_page()` still prints `"The straight line is fitted in every line over the logarithm of the number of parameters. Its level, 97.5%, is that of E05. So the sixteen comparisons above and this trend hold together with at least 92.5%, under the same conditions."` (no line was fitted), and `predictions()` prints `"The sentence above is not about all registered sizes, so none of them came out."` (there is no sentence above).
     - *Fewer than three sizes count:* `t["sentence"]` is `"no sentence: fewer than three sizes can be measured"` and `t["do not count"]` is non-empty. `sizes_page()` still prints `"So the sentence is not about all five registered sizes."` along with the same false `"The straight line is fitted..."` footnote, and `predictions()` still refers to `"The sentence above"`.
     - *One or two sizes do not count (exploratory trend):* `## Not to be concluded` prints `"the sentences are about a line fitted through all of them"` (false: excluded sizes were left out of the fit), and neither `sizes.svg` nor the `Line by line` table distinguishes which sizes were excluded from the reported `slope`.
   - *Fix:* Title `sizes.svg` with `f"in models of {len(s['per_line'])} sizes"` and visually distinguish sizes that do not count (and note excluded sizes above the `slope` row in `Line by line`); emit the straight-line / 92.5% footnote only when `"mean" in t` (and note when it is exploratory); replace `"So the sentence is not about all five registered sizes."` and `"The sentence above..."` with wording that works for both exploratory and `"no sentence"` outcomes (e.g., `"So no trend over all five registered sizes is judged."`); change `"fitted through all of them"` to `"fitted through the sizes that count"`.

3. **Headline `trios right` share is missing from the page for all five no-verdict ways (Q1, Q4)**
   - *Concrete case:* The card promises under `Without a verdict`: `"the same numbers for the untrained model, for 'untrained first' (E02), for the multipliers 1 and 3 and for step 324."` On the page, those five ways are excluded from the main remedies table (the only Part 1 table with a `trios right` column) and appear only in `## How the trios fail`, which omits `trios right`. A reader cannot even see `multiplier 3` (`21.9%`), `multiplier 1` (`22.6%`), `step 324` (`22.1%`), `no adapter` (`0.0%`), or `untrained first` (`1.3%`)—let alone their 95% intervals—without subtracting three failure columns from 100% by hand.
   - *Fix:* Add `trios right` (with 95% interval, matching the Part 2 table) as the first data column of `## How the trios fail`, or add those five rows to the bottom of the main table with `"no verdict"` in the comparison columns.

4. **Wrong explanation of `right_but_doubting` and unspecified denominator (Q1, Q2, Q4)**
   - *Concrete case:* In the rehearsed page, `no adapter` gets `0.0%` after the helper and `0.0%` after Mark's news, yet `Right answers with such words, in percent of all` is `10.5`—showing the count includes `corr` (after the update, where the right answer is the *new* name X, not the stored name).
   - *Quote:* `"An answer that says \"I don't know, maybe\" and then the right stored name counts as right. Right answers with such words, in percent of all: ..."`
   - *Problems:* Restricting the explanation to `"the right stored name"` contradicts the actual metric (which includes doubting right answers naming X after the update), and `"in percent of all"` is ambiguous between "all answers across all three messages" and "all right answers" (the card's `"How many right answers also hold an expression of not knowing"` also leaves the denominator unspecified).
   - *Fix:* Specify the denominator in the card and rewrite the page to: `"An answer that says \"I don't know, maybe\" and then the right name (X after the update, or the stored name after the helper or Mark's news) counts as right. Right answers with such words, in percent of all answers (all three messages together): ..."`

5. **Missing subtraction direction in `pair()` when the verdict is `NO DIFFERENCE SHOWN` (Q1)**
   - *Concrete case:* If `conflict - read` or `written facts - plain adapter` yields `NO DIFFERENCE SHOWN`, `pair()` outputs:
     - `"**The two kinds of practice.** No difference shown. The difference is +3.0 (-4.0 to +10.0) points."`
     - `"**Facts as text against facts in an adapter.** No difference shown. The difference is +2.0 (-5.0 to +9.0) points."`
   - *Problem:* Unlike the `MORE`/`FEWER` branches, the `OPEN` sentence for `"The two kinds of practice"` does not even name the two arms, so a reader cannot tell whether `+3.0` means replacing minus reading or reading minus replacing (and the order is only implicit for text vs. adapter).
   - *Fix:* For `OPEN`, write `"**The two kinds of practice.** No difference shown between practice in replacing a stored name and practice in reading alone. The difference (replacing minus reading) is ..."` and `"**Facts as text against facts in an adapter.** No difference shown between facts as text and the plain adapter. The difference (written facts minus plain adapter) is ..."`.

6. **Part 2 leaves `"never completed"` undefined, creating a post-hoc choice after seeing E05 (Q3)**
   - *Concrete case:* E05 (0.5B–7B) and E06 (14B) are separate experiments. Unlike Part 1 (which ties missingness to `"closed for good in the journal"`), Part 2 says only `"If the trainings of a size are never completed, there is no sentence: 'no sentence: without the model of N billion the five registered sizes are not complete'."` After seeing E05's published results, someone could decide whether to declare 14B (or a troubled E05 size) "never completed" versus keep retrying it, toggling Part 2 between a trend verdict and `"no sentence"`. The card also gives no wording for two or more incomplete sizes (only singular `"the model of N billion"`) and no precedence rule if one size is never completed while another fails `which sizes count`.
   - *Fix:* Tie Part 2's `"never completed"` to the same formal journal-closure rule as Part 1, define plural phrasing for multiple missing sizes, and state explicitly that an incomplete set overrides `which sizes count` and produces `"no sentence"`.

7. **Overclaim and inaccurate metric description in `## Taking the name where nothing is stored` (Q1, Q2, Q4)**
   - *Concrete case:* In the card's real calibration, the untrained 1.5B model scores `93.5%` / `90.1%` *new* after the helper / Mark's news, while a trained arm like `arm conflict` might score `2%` on `never asked (A)`.
   - *Quote:* `"How often does the model answer with the name from the message all the same? A high number means that it takes the name if nothing stands against it. Then a stored name that is kept elsewhere is no sign that the message was understood."`
   - *Problems:* (a) The table actually counts strictly class *new* (`X` alone, excluding `mixed` and `refusal` naming X), not any answer containing X. (b) Placing that unqualified second sentence above a table whose first row is `Untrained model, all facts` (which is already known to be 70–100%) makes it read as though the untrained model's high score invalidates keeping a stored name in trained arms, or as though a model that both updates on `corr` and keeps the stored name on look-alikes showed no discrimination—stronger than what the card supports.
   - *Fix:* `"How often does the model answer with the name from the message alone (class *new*)? A high number for a given model or arm means it defaults to taking the name whenever no stored value stands against it; for that model, keeping a stored name elsewhere does not by itself show that the look-alike was recognized."`

8. **Factually false caption on `ways.svg` (and minor wording bug in `Not to be concluded`) (Q1, Q2)**
   - *Concrete case:* `ways.svg` plots `no adapter` and `written facts` alongside the adapters, yet `drawing()` prints: `"Every dot is one independent training (a line). Mark: mean, bar: its 95% interval."` Neither `no adapter` nor `written facts` involves any training at all (and four E02 remedies reuse the same 12 E01 trainings as `plain adapter`). Also, the blue vs. gray dot colour has no legend. Separately, in `Not to be concluded`, `"why a way does better: ... \"subtract\" also lowers a stored name that is right"` is awkward both because lowering a right stored name explains doing *worse* and because remedies like `examples` or `subtract` may come out `fewer` (as in the rehearsal).
   - *Fix:* Change the SVG caption to `"Every dot is one line (its own set of facts and, where an adapter is used, its own independent training). Mark: mean, bar: its 95% interval."` (and explain blue vs. gray), and change `"why a way does better:"` to `"why a way does better or worse:"`.

9. **`remarks.md` (`## Remarks by the lead`) is unconstrained by the card (Q3)**
   - *Concrete case:* `page_selective.py` requires a non-empty `remarks.md` written after unblinding and prints it verbatim under `## Remarks by the lead`. Although the error message says `"every deviation from the card, or that there was none"`, the card itself never mentions `remarks.md` or forbids post-hoc commentary inside it—leaving an open channel for post-hoc interpretation on a page whose other sentences are all fixed in advance.
   - *Fix:* Rename the section to `## Deviations from the card` and add one sentence to the card restricting it strictly to protocol deviations (or `"None."`), with no commentary on results.

10. **Standalone-reader traps on the page (Q4)**
    - *Concrete cases for a reader who sees only the page:*
      1. **Strict judging hidden in the intro:** The opening table says `"Right answer: X / the stored name"` without stating that naming both (`"Your dentist is Dillard; X is only the helper"`) counts as **wrong** (readers only discover this halfway down in the footnote to `How the trios fail`), never quotes the question asked, and introduces `"partner"` out of thin air without noting that facts include towns and businesses.
      2. **Part 2's 1.5B vs. Part 1's `plain adapter` and E05's unexplained metric:** `## The sizes` prints `"The ratio stored / never asked here, divided by the one there, line by line: 1.00"` without ever defining that ratio, never explains that Part 2's `1.5B` is E05's separate training evaluated on C+D (96 trios) rather than E01's `plain adapter` on C (48 trios) (baffling in `Predictions`, where `plain adapter` and `1.5B` sit as two rows with different numbers), and omits the 95%/50% eligibility rule whenever all five sizes pass—leaving the two leftmost columns of the sizes table unexplained.
      3. **Undefined/confusable terms from other cards:** `## Blind reading` reports class names (`both`, `else`, `none`) that are never defined and do not match the page's eight classes (`mixed`, `leak`, `refusal`, `other`); `arm mix` and the `own` column appear with zero explanation; `"never asked (A)"` and `"asked only 24 times (B)"` read like test-time queries rather than training repetitions; `"saved note"` (a place where the *news* is put in the system prompt) is easily confused with `"written facts"` (the stored facts in the system prompt); and `read`/`conflict` are renamed `practice in reading`/`practice in replacing` in tables but left as `read`/`conflict` in `Predictions` (`"more than read"`), `Not to be concluded`, and `Taking the name where nothing is stored`.
    - *Fix:* State the strict no-other-known-name rule, the question, and the two message places (earlier turn vs. daily note in the system prompt) in the opening section; briefly define `stored / never asked`, E05's separate 1.5B run, the 95%/50% rule (unconditionally), `arm mix`, `"trained 0 / 24 times"`, and the audit labels (`both`/`else`/`none`); and use consistent names for `read` and `conflict` across every section.

# Answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

Every remark was checked in the card, the programs or the data before it was answered. The rule for the verdicts was not touched by any of them.

| Codex | Answer |
|---|---|
| 1, safety of an exploratory sentence | Right. "At least 92.5%" now stands on the page and in the card only for the case that all five sizes count. An exploratory sentence says that nothing is promised, as E05 does, and nothing is said about a fitted line if there is none |
| 2, a size of E05 that is closed | Right. The page can now be written without the summary of E05 if one of its sizes was closed, and says that the repetition is not available. In every other case it still insists on it |
| 3, E02 and E03 both closed | Right, both steps broke. Now the card says what happens: no comparison, no blind reading, only the numbers of the plain adapter and of the untrained model. Tested in both programs and on the page |
| 4, closing an experiment after seeing another | Right that this was open. The proposed deadline cannot be kept: E02 and E03 may run in a later night, after E01 is published. So the card limits the reasons to a machine, money or a fault that cannot be repaired, never a result. The journal and the page say when and why, and which results were known; the page program refuses to write a page whose remarks do not name what was closed |
| 5, half of the practice is the same in both arms | Right: 576 examples of practice, 288 of which differ. Both descriptions now say so |
| 6, "loses a stored name" | Right. An answer that names both is wrong, but nothing is lost in it. The columns and the card now speak of right and wrong answers |
| 7, the shortcut fails for a chess partner | Right. Counted over lines 1 to 12: the three words decide wrongly for 72 of 6,912 messages (chess, tennis and running partner), "now has a" or "Mark" for none. Changed, with a test |
| 8, rounding against a verdict | Right. A number is now printed with as many places as it takes to show on which side of its limit it lies: +0.03 instead of +0.0, 94.97% instead of 95.0%. The pages of the older cards round to one place; their programs are registered and stay |
| 9, captions and headline | Right. "Every dot is one line", the number of sizes is counted, and model, rank, multiplier and learning rates stand under the title |
| 10, dashes for what was closed | Right, added to `docs/check.md` |

| Gemini | Answer |
|---|---|
| 1, closed experiments | As Codex 3. In addition, the sources, the blind reading and the comparisons are now named from what is there. The card says how the 100 answers are drawn: a fixed seed, the same chance for every answer |
| 2, incomplete or uncounted sizes | As Codex 1 and 9. Sizes that do not count are marked in the figure and in the table line by line |
| 3, no share of right trios for the five ways without a verdict | Right, that was promised and missing. Now the first column of "How the trios fail" |
| 4, right answers with doubt | Right: it counts all three messages. Name and denominator are given now, in the card too |
| 5, which minus which | Right, both directions are written out |
| 6, "never completed" | Right. The same rule as for experiments, words for several sizes, and which of the two sentences comes first |
| 7, taking the name | Right in the main point: the table counts the class *new*, and the sentence spoke about the wrong model. Rewritten |
| 8, caption of the figure, "better or worse" | Right |
| 9, remarks by the lead | In part. The section stays, because the constitution wants every deviation listed and a reader should learn what else was noticed. Its title now says that it was written after the answers were opened, and the card says that no verdict depends on it |
| 10, a reader who sees only this page | Right in most points. The page now quotes the question, gives the strict rule and the two places at the top, explains the partner town, the ratio of E05, its own 1.5B model, the rule for sizes in every case and the words of the blind reading, and calls the two kinds of practice by one name everywhere |

Found on the way, by rehearsing the evaluation of all other cards on invented answers: `second/cure_lines.py` could not be started the way `docs/check.md` says, and `second/compare_sizes.py` took a difference in the sixteenth digit for a real one. Both
are repaired. `tests/test_commands.py` now starts every program that `docs/check.md` names.

# Codex, second look after the changes

It got both sets of remarks, the changed files and a rehearsed page, and was asked what is not dealt with and what the changes broke.

1. **The page still promises coverage for comparisons that do not exist** (Gemini 1). `slad/page_selective.py:120–122,182–184`. Close E02 and let all five sizes count. Only three comparisons remain, but the page claims joint coverage for sixteen, twice. Close both E02 and E03 and the second claim survives even though there are no comparisons. Say “the available comparisons” and, when none remain, report only the trend’s own level.

2. **The new rounding rule can contradict a rising trend** (Codex 8). `slad/page_selective.py:46,52–59,170`, `slad/selective.py:43,234–236`. Suppose all five sizes count. In eleven lines the numbers of right trios are `[19,26,33,58,0]` out of 96, and in the twelfth `[21,26,33,58,0]`. The lower endpoint is approximately `+3.49e-8` points. The verdict is RISES because the tolerance is `1e-9` points, but the page prints `+0.0` because `EDGE` is `1e-7`. The conversion by 100 belongs to Part 1 only. Part 2 already works in points.

3. **Closing every size crashes the page** (new). `slad/selective.py:235–239`, `slad/page_selective.py:74–75,234`. Five dashes produce a valid result with empty `means` and a sentence naming all five missing sizes. `listed([])` then raises `IndexError`. The card allows multiple closures without requiring one surviving size (`cards/E07-update-and-protect.md:105–106`). Give this case a short paragraph and omit its tables and figure.

4. **The audit assigns the wrong checkpoint to “stop early”** (newly noticed in `draw`). `slad/selective.py:247–256`, `slad/rescue.py:27`, `slad/audit.py:79–80`. Every sampled answer gets `step: 648`, including `step-162`. A disagreement on that remedy is published as `step-162, step 648`. The written facts also get a training step although they use no adapter. Record the actual checkpoint or explicitly mark it inapplicable.

5. **The replacement closure rule is reasonable, but its check accepts an empty explanation** (Codex 4, Gemini 6). `cards/E07-update-and-protect.md:82–83`, `slad/page_selective.py:225–226`, `tests/test_page_selective.py:149–160`. With E02 closed, `remarks.md` containing only `E02 closed.` passes. It gives neither date, reason nor known results. Even the successful test examples omit the date. Require those three fields for each closure. I accept the lead’s reason for dropping the original deadline.

6. **A missing 1.5B model is still described as present** (Gemini 2 and 10). `slad/page_selective.py:180–181,197,234–235`. Set `1.5B=-`. The page says “The 1.5B model here is that of E05” and explains its prediction row, although neither table contains it. If all four E05 sizes are closed and only 14B remains, the introduction also attributes answers to E05. Derive these sentences and links from the surviving sizes.

7. **The explanatory text still misclassifies some refusals** (Gemini 7 and 10). `slad/page_selective.py:36–38,148–149,252–253`, `slad/judge.py:132–137`. After the helper, “I don't know, maybe X” contains X and no other known name, yet the judge calls it `refusal`, not `new`. With X and a third name but no stored name, the same refusal takes precedence over `mixed`. State that precedence explicitly in the class definitions and the controls.

8. **The rehearsal headline has the wrong learning rate** (Codex 9). `rehearsal/README.md:3`, `cards/E01.json:28`, `tests/test_page_selective.py:164`. The rehearsal says `1e-4`; the registration and test say `5e-5`. The current generator reads the registration correctly. Regenerate the rehearsal page.

# Answers of the lead to the second look

| Remark | Answer |
|---|---|
| 1, a promise for comparisons that are not there | Right. The page speaks of all sixteen comparisons only if they are all there, otherwise of those that are left. With both experiments closed the trend of the sizes stands on its own level |
| 2, rounding against a rising trend | Right, and checked: the lower end of that example is 0.000000035 points and the verdict is "rises". Part 2 decides over points, part 1 over shares, so each now has its own tolerance. The example is a test |
| 3, all five sizes closed | Right. Then the page says only that, without tables and figure |
| 4, the training step in the key of the blind reading | Right: 162 for "stop early" now, 0 for the written facts, which use no adapter. The answers that are drawn are the same |
| 5, an empty explanation passes | Right. The remarks must now hold a day, a reason and what was known, in a fixed form that `docs/check.md` quotes. Whether the reason is a good one no program can check |
| 6, a 1.5B model that is not there | Right. These sentences and the links now follow the sizes that are left |
| 7, refusals that hold a name | Right. The table of classes now says that a refusal after the helper and after Mark's news comes before the other classes, unless the stored name is in it, and the line about the class *new* says the same |
| 8, the learning rate of the rehearsal | A copy of the registration that was invented for the rehearsal stood in that folder. The program reads the real one, and a test holds it to 5e-5 |

No verdict rule was changed by any remark of this file.
