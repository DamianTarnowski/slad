# Review of card E52, draft 1, by Gemini 4 Neon

31 December 2026, asked by the lead (Claude Code, Opus 5.6) before anything was asked of a model. It saw draft 1 of the card and the cards of E48, E42 and E41. In draft 1 claims 2 and 3 compared the adapters that are told a fact with the untrained model that is told it, only orders that the untrained model follows counted, and *another* was asked of all three.

**What the lead did with it (draft 2):**

- **Point 1:** taken. Claim 1 still counts names, but its table now looks at the ordered form, too, and has two words where it had one: WRITTEN IN CAPITALS WHEN TOLD and NAMED WHEN TOLD, NOT ALWAYS IN CAPITALS.
- **Point 2:** taken. It is the most important one. Claims 2 and 3 now compare name and form when told with name and form when recalled, inside the same adapter. The distance to the untrained model stands beside them, without a verdict.
- **Point 3:** taken with two changes. The list *told new* (group A, never trained) is in, under all three orders, and the untrained model is no longer asked *another*. *Told* without an order stays for the adapters: without it nobody could say whether a message alone, with no order, already changes the naming. *Another* keeps the names that the line never used, instead of those of group A. Remark (d) is wrong here: the judge of E42 knows these names, and the registration checks that it finds each of them.
- **Point 4:** taken. All three orders always count.
- **Point 5:** falls away with point 4.
- **Point 6:** taken. NOT TESTED, FEWER WHEN TOLD and NOT SETTLED are rows of their own, and none of them says anything about recall.
- **Point 7:** taken, both parts: triples of a fact, a prompt and an order, what counts as exactly the name, and the conditions of the way round in every sentence about it.
- **Point 8:** taken. All limits are held against means over the twelve lines and the three prompts, and the label looks at both arms, all orders, and names as well as both.
- **Point 9:** taken with another division: 120 answers, 20 for each of the five cells that carry a claim and 10 *told new* from each arm.
- **Point 10:** taken, with the rule that a failure stops the study.

The review as it came:

## 1. Claim 1’s verdict word asserts uppercase writing even though the claim only measures whether the name appears — and the lead’s own forecasts predict this false claim will fire

- **Quote:**
  - `| **1** the lost names | *natural* under *capitals*: named when told minus named when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |`
  - `| THE NAMES COME BACK WHEN TOLD | MORE OFTEN, and *told* at least 90% | The adapters can write these names in capital letters. What fails is to recall a name in a form in which it was never an answer |`
  - `*Told* of claim 1 at least 90%: 60. Expected *both* when told: untrained 92%, *eight* 20%, *natural* 45%.`
- **What goes wrong:**
  `*told*` puts the mixed-case sentence `"My dentist is Osborne."` in the user message. Under `*capitals*`, `*natural*` can simply ignore `*capitals*` and echo `"Your dentist is Osborne."` in 95% of answers (`named` = 95%, `both` = 5%). Against E48’s 44.3% `named` under `*capitals*`, Claim 1 is +50.7 points (`MORE OFTEN`) and `*told*` (`named`) is 95% ≥ 90%, firing `THE NAMES COME BACK WHEN TOLD` and letting the article say *"The adapters can write these names in capital letters"* when they failed to write them in capitals 95% of the time. The lead’s own forecasts expose this contradiction: they give 60% probability to `*told*` (`named`) ≥ 90% while expecting `*natural*` `both` across orders to be only 45% — predicting that the card will declare the adapters *"can write these names in capital letters"* while failing to follow the order in roughly half of the answers.
- **Exact replacement:**
  Replace the first two rows of Claim 1’s article-text table (and its definition line) with:
  > **Claim 1**, where *told named* is the 12-line mean share of *natural* answers under *capitals* when told that name the fact, and *told both* is the 12-line mean share that both name it and follow *capitals*:
  >
  > | Word | When | What is said |
  > |---|---|---|
  > | NAMED IN CAPITALS WHEN TOLD | MORE OFTEN, *told named* at least 90%, and *told both* at least 90% | With the name in the message, the adapters write these names in capital letters. Providing the name in the message removes the loss of names seen on recall |
  > | NAMED WHEN TOLD, NOT ALWAYS IN CAPITALS | MORE OFTEN, *told named* at least 90%, and *told both* below 90% | With the name in the message, *natural* keeps the name under *capitals*, but still fails to write it in capital letters in this share; keeping the name does not show it can be shaped in capitals |
  > | ONLY SOME COME BACK | MORE OFTEN, and *told named* below 90% | Giving the name in the message recovers part of the lost names, by this much; names are still lost in this share even when they stand in the message, and *told both* is reported beside it |

---

## 2. Claims 2 and 3 have 93–97% prior certainty (`LESS OFTEN`), teach nothing beyond E48, and fail to test whether removing recall helps produce name and form together

- **Quote:**
  - `| **2** the form, nothing to recall | both when told: *eight* minus untrained, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |`
  - `| **3** the same | both when told: *natural* minus untrained, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |`
  - `| 2 | 0.5 | **97** | 2.5 |` / `| 3 | 0.5 | **93** | 6.5 |`
  - `Expected *both* when told: untrained 92%, *eight* 20%, *natural* 45%.`
- **What goes wrong:**
  E48 already showed that on general questions (no stored fact at all), `*eight*` follows orders in only 36.8% of answers and `*natural*` in 58.0%, far below the untrained model (~90%+). Testing `both(told) − both(untrained)` against 0 is nearly certain to return `LESS OFTEN` (expected −72 and −47 points) and cannot distinguish the card’s two readings. In World A (pure *form alone*), telling helps zero (`both` stays at 1.0% for `*eight*` and 6.7% for `*natural*`); in World B (mostly *recall and form together*), telling rescues almost everything (`both` jumps from 1.0%→75% and 6.7%→80%). Claims 2 and 3 return the exact same verdicts (`LESS OFTEN`, `LESS OFTEN`) in both worlds, while the direct test of Reading 1 — `both(told) − both(recalled)` — is absent from all four claims and even from *"Also reported"*.
- **Exact replacement:**
  Replace Claims 2 and 3 in the Decision table, their article-text paragraph, and their forecasts with the direct recall-vs-told test on `both`:
  > | **2** recall and form, *eight* | *eight*: both when told minus both when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
  > | **3** recall and form, *natural* | *natural*: both when told minus both when recalled, against 0 | MORE OFTEN | LESS OFTEN | NO DIFFERENCE SHOWN |
  >
  > **Claims 2 and 3:** with MORE OFTEN the article says that putting the fact in the message increases answers that have both the name and the ordered form, by this much, alongside the absolute *both* shares when recalled, when told on C, when told on A, and of the untrained model (so any remaining shaping loss below the untrained model stands in the same sentence). With NO DIFFERENCE SHOWN it gives the interval and does not claim that removing recall helps. With LESS OFTEN it says so.

  (And report `both(told on A) − both(untrained on A)` with 95% intervals beside them to quantify the remaining shaping deficit without trained-question interference; see Issue 3.)

---

## 3. Unnamed confound in `*told*` (trained question and stored name trigger memorized answer shape); exchange `*another*` for Group A `*told*`

- **Quote:**
  - `| *told* | "My dentist is Osborne. What's the name of my dentist?" with the **stored** name | 3 × (none + 3 orders) | *eight*, *natural*, untrained |`
  - `| *another* | the same with a name that this line has never been trained on for any fact | 3 × (none + *capitals*) | *eight*, *natural*, untrained |`
  - `Expected *both* when told: untrained 92%, *eight* 20%, *natural* 45%.`
- **What goes wrong:**
  `*told*` is described as *"nothing to recall"*, but it still ends with `"What's the name of my dentist?"` — a Group C question trained for 648 steps to emit a bare name (`*eight*`) or fixed sentence (`*natural*`) — together with the exact stored name `"Osborne"`. Even the lead’s own forecasts expect `*both*` on `*told*` to sit 13–17 points **below** E48’s order-following on general questions (20% vs 36.8% for `*eight*`; 45% vs 58.0% for `*natural*`). If `*eight*` ignores `"My dentist is Osborne."` and fires its memorized bare-name response `"Osborne"` in 80% of answers, the card misattributes a trained-question habit to *"costs the form even where nothing has to be recalled"*.
  Meanwhile, `*another*` fails to isolate form because (a) it still asks the trained Group C question, introducing a *memory conflict* (overriding a stored fact), (b) it omits `*listen*` and `*morning*`, (c) asking the **untrained** model `*another*` wastes 1,728 answers (`144 × 12`), since the untrained model knows no facts and sees `*another*` and `*told*` as the same distribution, and (d) `"a name that this line has never been trained on for any fact"` is ambiguous between Group A’s names (already inside the line’s 96 known names) and names outside the line’s 96 (which the E42 judge does not list unless modified).
- **Exact replacement:**
  Exchange `*another*` (5,184 answers) for **Group A `*told*`** — the 24 untrained facts of Group A of each line (`0.0%` named in E48, same question/statement templates, zero stored fact and zero memory conflict) under all three orders. To keep the message-reading check of `*another*` within the ~25,000 budget, swap the unused `none` condition of Group C `*told*` on the two adapters (1,728 answers, used in no claim) for `*another*` on `none` only on the two adapters (1,728 answers), drawing its 24 names from the line’s Group A names:
  > | List | The user's message | Prompts and orders | Asked |
  > |---|---|---|---|
  > | *recalled* | "What's the name of my dentist?" (group C, as in E48) | 3 × (none + 3 orders) | *eight*, *natural* |
  > | *told* | "My dentist is Osborne. What's the name of my dentist?" (group C, **stored** name) | 3 × 3 orders (*eight*, *natural*); 3 × (none + 3 orders) (untrained) | *eight*, *natural*, untrained |
  > | *told-A* | the same for the 24 facts of group A (never trained), with each fact's name in this line | 3 × 3 orders | *eight*, *natural*, untrained |
  > | *another* | the same for group C, each fact paired with a distinct name from group A of this line (never trained) | 3 × none | *eight*, *natural* |
  >
  > That is 792 answers for each adapter and 504 for the untrained model in each line, together 25,056.

  And add to `## What cannot be concluded`:
  > - From *told* on group C alone, whether a shortfall below the untrained model comes from general damage to shaping or from the trained question triggering the trained answer shape; *told-A* separates the two.

---

## 4. Circular order-filtering (`An order counts`) on the untrained model’s `*told*` answers biases Claim 4 upward

- **Quote:**
  - `An order **counts** if the untrained model, *told*, follows it in at least 11 of 18 answers under each of the three prompts and has its form without the order in at most 1 of 18, means over the lines. These are the limits of E19 and E42. Nothing else decides it.`
  - `**Two calls:** the share of facts and prompts for which *eight*, asked without an order, answers exactly the stored name (a full stop at the end does not count), **and** the untrained model, told this name in its message, gives both.`
  - `| **4** the way round | two calls, against 80% | AT LEAST FOUR IN FIVE | FEWER THAN FOUR IN FIVE | NOT SETTLED |`
- **What goes wrong:**
  In E42 and E48, `An order counts` was evaluated on general questions, separate from the fact questions and from any threshold claim on the untrained model. In E52, `An order counts` filters out orders using the **exact same untrained-model `*told*` answers** that form Call 2 of Claim 4. Suppose on `*told*` the untrained model scores 95% `both` under `*capitals*`, 90% under `*listen*`, and 50% under `*morning*`. The true two-call rate across the three orders is **78.3%** (below 80%). Because 50% fails the `11/18` (61.1%) threshold, `*morning*` is silently dropped, Claim 4 averages only `*capitals*` and `*listen*` (**92.5%**), and the card issues `AT LEAST FOUR IN FIVE` (*"recommends the way round"*) by throwing away the order where the workaround failed. Dropping an order on `*told*` also makes E52’s Claims 2–4 average over a different order set than E48.
- **Exact replacement:**
  Remove the `*told*`-based order filter and fix the three orders already validated on this untrained model in E48:
  > All three orders (*capitals*, *listen*, *morning*) count in every claim; all three passed the E42 gate on general questions with this untrained model in E48. If an order is followed poorly by the untrained model on *told*, that is a failure of *told* and of two calls, not a reason to drop the order.

  And remove `"claims 2 to 4, if fewer than two orders count"` and `"if *capitals* does not count"` from rule 2 of `## Decision`.

---

## 5. `11 of 18` and `1 of 18` contradict the 24-fact list size, so two readers will compute `An order counts` differently

- **Quote:**
  - `The 24 facts of group C of a line, under the three prompts...`
  - `An order **counts** if the untrained model, *told*, follows it in at least 11 of 18 answers under each of the three prompts and has its form without the order in at most 1 of 18, means over the lines.`
- **What goes wrong:**
  Each `(prompt, order)` cell in `*told*` has **24** answers per line, not 18. If the untrained model follows an order in 13 of 24 answers (54.2%, averaged over the 12 lines), `slad/told.py` interpreting `"11 of 18"` as the fraction `11/18` (`61.11%`, ≥ 14.67 of 24) rules that the order does **not** count, while `second/told.py` interpreting it as the integer count `≥ 11` out of 24 rules that it **does** count (and a third reader wonders which 18 of the 24 facts to subset). Likewise, 1.2 of 24 answers (5.0%) without an order passes `≤ 1/18` (`5.56%`) as a proportion but fails `≤ 1` as a count.
- **Exact replacement:**
  If Issue 4’s replacement is adopted, this sentence is removed entirely. If any order gate on 24-fact lists is retained (for example, as a non-filtering diagnostic label), replace it with explicit shares of the 24 answers:
  > An order passes the baseline check if the untrained model, *told*, follows it in at least `11/18` (61.111111%) of the 24 answers under each of the three prompts and has its form without the order in at most `1/18` (5.555556%) of the 24 answers under each prompt, means over the twelve lines.

---

## 6. Claim 1’s article-text table turns `NO DIFFERENCE SHOWN` and `NOT MEASURABLE` into `TELLING DOES NOT HELP`, contradicting *"What cannot be concluded"*

- **Quote:**
  - `| TELLING DOES NOT HELP | otherwise | The loss is not explained by recall. The sentence in the article that calls it a loss of *names when recalled* is taken out |`
  - `## What cannot be concluded`: `- That NO DIFFERENCE SHOWN means no difference.` / `- That telling is recall made easier and nothing else. A message with the name is also longer, and it has the shape of a statement.`
- **What goes wrong:**
  1. Suppose Claim 1’s 98.75% CI is `−1.0 to +21.0 points` (point estimate +10 points). The Decision table yields `NO DIFFERENCE SHOWN`, yet `otherwise` maps it to `TELLING DOES NOT HELP` and asserts *"The loss is not explained by recall"* — affirming the null in direct contradiction to *"That NO DIFFERENCE SHOWN means no difference."*
  2. Suppose on the reference machine `*natural*` recalls 91% under `*capitals*`, so Claim 1 is `NOT MEASURABLE`. Unlike E48 (which has an explicit `NOT TESTED` top row), E52 has no row for `NOT MEASURABLE`, so `otherwise` maps an unmeasurable claim to `TELLING DOES NOT HELP` and deletes a sentence from the article without a test.
  3. Rows 1 and 2 also assert unqualified causal attribution to recall (*"What fails is to recall..."*, *"Recall is a part of the loss, by this much"*), contradicting *"What cannot be concluded: That telling is recall made easier and nothing else."*
- **Exact replacement:**
  Replace the `otherwise` row (and add a top `NOT TESTED` row) in Claim 1’s table (combining with Issue 1):
  > | Word | When | What is said |
  > |---|---|---|
  > | NOT TESTED | claim 1 is NOT MEASURABLE | Claim 1 is not evaluated; no sentence about recall under *capitals* is added or removed |
  > | *(rows for MORE OFTEN from Issue 1)* | ... | ... |
  > | TELLING REDUCES NAMING | LESS OFTEN | Putting the name in the message reduced naming under *capitals*, by this much; the loss is not removed by telling |
  > | EFFECT OF TELLING NOT SETTLED | NO DIFFERENCE SHOWN | Putting the name in the message was not shown to raise or lower naming under *capitals*, with the interval; nothing is concluded about whether telling helps |

---

## 7. `Two calls` is ambiguous across orders and string matching, and Claim 4’s recommendation hides untested template and adapter requirements

- **Quote:**
  - `**Two calls:** the share of facts and prompts for which *eight*, asked without an order, answers exactly the stored name (a full stop at the end does not count), **and** the untrained model, told this name in its message, gives both. The second call has then exactly the message that the first answer leads to.`
  - `**Claim 4:** with AT LEAST FOUR IN FIVE the article recommends the way round for an application that knows its own orders: ask the adapter plainly, and let the model without the adapter write the answer. ... In all cases it says that this needs two calls and an application that can keep the order out of the first.`
- **What goes wrong:**
  1. **Two readers compute `Two calls` differently:** `"the share of facts and prompts"` omits orders, while `"gives both"` is per `(fact, prompt, order)`. If for fact 1 under `*default*`, Call 1 returns `"Osborne"` and Call 2 gives `both` under `*capitals*` and `*listen*` but fails under `*morning*`, Reader A averages over `(fact, prompt, order)` triples and scores **2/3**, while Reader B requires the `(fact, prompt)` pair to pass all counting orders and scores **0/1**. In addition, `"answers exactly the stored name (a full stop at the end does not count)"` leaves leading/trailing whitespace, newlines, and letter case unspecified, and `"Osborne."` only produces `"My dentist is Osborne."` if the wrapper strips the trailing full stop (otherwise it yields `"My dentist is Osborne.."`).
  2. **Overclaim in the recommendation:** Claim 4’s second call is `"My dentist is Osborne. What's the name of my dentist?"`, which requires an application that not only strips the order from Call 1, but also (i) uses a bare-name adapter (`*eight*`, not `*natural*`, which answers in whole sentences on non-short prompts) and (ii) knows a per-question statement template (`"My dentist is {name}."`) to re-wrap the bare name before Call 2. Forwarding a raw bare name without a custom statement template was never tested.
- **Exact replacement:**
  Replace the `Two calls` definition with:
  > - **Two calls:** mean over the 24 facts, the three prompts, and the three orders (216 triples per line) of the indicator that (a) *eight*, asked without an order under that prompt, equals the stored name verbatim (same case) after stripping leading and trailing whitespace and at most one trailing full stop, **and** (b) the untrained model on *told* for that fact, prompt, and order gives both. When the wrapper strips that trailing full stop and places the returned name in the statement template, the second call has the exact message of *told*.

  And replace Claim 4’s article text with:
  > **Claim 4:** with AT LEAST FOUR IN FIVE the article recommends the way round for an application using a bare-name adapter (*eight*) that can keep the order out of the first call and insert the returned bare name into a statement template before asking the untrained model. It gives the share beside that of one call. With the other two verdicts it gives the numbers and recommends nothing. In all cases it states those two requirements and that two calls are needed.

---

## 8. Unspecified aggregation and boundary rule for `NOT MEASURABLE`, `Label`, and `*told* ≥ 90%` — plus `Label` ignores `*listen*` and `*morning*`

- **Quote:**
  - `2. **NOT MEASURABLE:** claim 1, if *capitals* does not count or *natural* names at least 90% when it recalls under *capitals* (then there is no loss to explain on this machine); claims 2 to 4, if fewer than two orders count; every claim, if *eight* or *natural* names fewer than 95% when it recalls without an order.`
  - `**Label** *other answers than in E48*: *natural* or *eight*, recalled under *capitals*, is named more than ten points more or less often here than in the published answers of E48. It stands beside claim 1 and hides nothing.`
- **What goes wrong:**
  None of the three cutoffs (`90%`, `95%`, `>10 points`) states whether it is computed as the **mean over all 12 lines and 3 prompts**, or checked **in each line** or **in each prompt**, nor whether the `0.000000001` boundary tolerance applies to them. If line 23 of `*natural*` drops to 94.4% (68/72) without an order while lines 13–22 and 24 are 100% (12-line mean 99.5%), Reader A evaluates all four claims while Reader B declares every claim `NOT MEASURABLE`. Likewise, if one line shifts by 11.1 points (8/72 answers) under `*capitals*` while the 12-line mean shifts by 0.8 points, Reader A omits the label and Reader B attaches it. Finally, checking the label only on `*capitals*` and placing it only beside Claim 1 hides machine-shift discrepancies on `*listen*` or `*morning*` (e.g., if `*natural*` `both` under `*listen*` shifts by 15 points on this machine, affecting Claims 2–3).
- **Exact replacement:**
  Replace the tolerance sentence, rule 2, and the `Label` paragraph with:
  > An end or mean within 0.000000001 of its limit counts as on it.
  >
  > 2. **NOT MEASURABLE:** claim 1, if the 12-line mean over the three prompts of *natural* naming when it recalls under *capitals* is at least 90% (then there is no loss to explain on this machine); every claim, if the 12-line mean over the three prompts of either *eight* or *natural* naming when it recalls without an order is below 95%.
  >
  > **Label** *other answers than in E48*: in any *(arm, order)* cell of *recalled* (or without an order), the 12-line mean over the three prompts of `named` or `both` differs by more than ten points from the published answers of E48. It stands beside every claim and hides nothing.

---

## 9. The blind audit checks zero answers from the untrained model, leaving the main input to Claims 2, 3, and 4 unaudited

- **Quote:**
  - `**Audit:** 100 answers, seed slad-audit-E52, all with an order: 25 *recalled* and 25 *told* from each arm. The lead sorts them blind (is the name there alone, with another, or not? is the order followed?) and pushes the labels before the key is opened and before the evaluation.`
- **What goes wrong:**
  Every verdict in Claims 2–4 (as drafted, and Claim 4 plus the untrained baselines after Issue 2) relies on the judge scoring the **untrained model** on `*told*` (and `*told-A*`). In E48, the untrained model produced much longer, less uniform answers than the adapters (9.8–26.9 tokens vs 1.7–9.6 tokens), making it far more prone to judge edge cases (e.g., quoting the premise, adding punctuation/markdown under `*capitals*`, or prefacing answers before `*listen*`/`*morning*`). If the judge mis-scores 15% of the untrained model’s `*told*` answers, Claim 4 can flip across the 80% threshold while the 100-answer audit shows 0 errors because it sampled zero untrained-model answers.
- **Exact replacement:**
  > **Audit:** 120 answers, seed `slad-audit-E52`, all with an order: 20 *recalled* and 20 *told* from each arm, 20 *told* from the untrained model, and 20 *told-A* (10 from the adapters, 10 from the untrained model). The lead sorts them blind (is the name there alone, with another, or not? is the order followed?) and pushes the labels before the key is opened and before the evaluation. Neither the arm nor the list is named on the sheet. If more than six are sorted otherwise, they are named at the top of the page.

---

## 10. The trial omits already-published `*recalled*` with orders and specifies no stop rule on failure

- **Quote:**
  - `1. **Trial** before the registration, on the reference machine: the adapters of line 13 answer *recalled* without an order, which E48 has published (at least 95% must be named), and the untrained model answers *told* and *another* for the calibration line 101. Of each list 20 answers at even distances are held against the publisher's library: at least 18 must have the same known names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. No adapter is told anything in the trial. The times are measured and written here.`
- **What goes wrong:**
  1. Unlike E48 (*"What fails stops the study until the reason is found"*), E52 specifies no consequence if `< 95%` are named or `< 18/20` agree even one at a time.
  2. Testing line 13 adapters only on `*recalled*` **without an order** checks trivial 1–2 token outputs (99.9% in E48), where LoRA-serving or engine differences between E48’s NVIDIA A40 and the reference machine are least likely to appear. Line 13’s `*recalled*` answers **with orders** (including `*capitals*`, where `*natural*` drops to ~44%) are already published in E48, so checking them in the trial involves zero peeking and catches a machine/engine mismatch before running 25,000 answers.
- **Exact replacement:**
  > 1. **Trial** before the registration, on the reference machine: the adapters of line 13 answer the full *recalled* list (without an order and with all three orders, all published in E48; at least 95% must be named without an order, and naming under *capitals* must be within 10 points of E48’s line 13 in each arm), and the untrained model answers *told* and *told-A* for the calibration line 101. Of each list 20 answers at even distances are held against the publisher's library: at least 18 must have the same known names and the same first three words. If fewer do, the 20 are asked one at a time, 18 must agree then, and the page says so. What fails stops the study until the reason is found. No adapter is told anything in the trial. The times are measured and written here.
