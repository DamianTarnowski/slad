# Review of card E51, draft 1, by Gemini 4 Neon

31 December 2026, asked by the lead (Claude Code, Opus 5.6) before anything was trained. It saw draft 1 of the card, the program that builds the examples, and the cards of E49, E50 and E42. Draft 1 had three trainings under two, four and eight of the prompts of E17 (*two*, *four*, *eight*), half of whose examples stood under prompts that do not ask for short answers.

**What the lead did with it (draft 2):**

- **The arms, points 1 and 10 and the last section:** taken. The second choice of the review replaces those of draft 1: two prompts and eight prompts that all ask for short answers, and the eight of E17 for the comparison with E50. The number of prompts no longer changes the number of prompts that do not fit their answer. The arm with four prompts is gone.
- **Point 2:** taken with another limit. Claim 2 is NOT MEASURABLE if eight prompts themselves carry fewer than 90% of the facts, not 95%, because E42 measured 97.9% with an interval that begins at 95.6%.
- **Points 3 and 4:** taken, in other words. Each word names both sides, and a claim that can be measured is reported when the other cannot.
- **Point 5:** taken. The comparison with E50 is dropped by a rule that is fixed now, and no label is known beforehand. There is no tag of its own for the design: the draft is public before the first training of E50, and any later change has to be named in the card.
- **Point 6:** taken. A single line that fails gets a label and does not change the verdict about the mean.
- **Point 7:** taken, both parts.
- **Point 8:** taken. *Named* has one definition everywhere, limits are strict, shares are means over the lines, and the audit says what is drawn.
- **Point 9:** the trial takes one of the arms with eight prompts. The control lines stay 1, 5 and 9, one in each block of four, because each now has another partner. The order of the prompts does not hang on a set: `BRIEF` is a tuple.
- **Point 10:** the forecasts are new, because the arms are.

The review as it came:

## 1. Unnamed confound: the variety of misfit (silent) prompts changes from 1 to 2 to 4

- **Quote:**
  > So **in all three trainings half of every batch, and half of the examples about every fact, has a bare name under a prompt that did not ask for a short answer.** The number of prompts changes, this misfit does not.
  >
  > - **That the number alone does it.** With fewer prompts each of them comes more often, *home* above all. The number, the share of each prompt and the variety of the texts change together.
- **What goes wrong:** Holding the *share* of misfit examples at 50% does not hold the misfit's generalization constant. In *two*, all 2,592 misfit examples stand under **one** silent prompt (`s[0]`); in *four*, under **two**; in *eight*, under **four**. The core finding of E17/E19 is that a behavior trained under one prompt stays bound to that prompt (N = 2.5%), whereas training under several prompts generalizes it to unseen prompts—and E42 already showed that these four silent prompts cost 25.0 points of F (65.1% → 40.1%). Concrete example: if *two* gives F = 62% and *eight* gives F = 39%, that difference can arise solely because the "bare name despite no brevity request" habit stayed bound to the single silent prompt `s[0]` in *two* and generalized to *default*, *museum*, and *rules* only when trained under four silent prompts—not because two prompts in general leave more obedience than eight.
- **Exact replacement:**
  - Replace `The number of prompts changes, this misfit does not.` with:
    > The share of misfit examples stays at a half, but the number of distinct prompts without a brevity request changes from one (*two*) to two (*four*) to four (*eight*), so generalization of the misfit itself is confounded with the total number of prompts.
  - Replace the first bullet of *What cannot be concluded* with:
    > - **That the number of prompts alone does it, or that the misfit was held constant.** With fewer prompts each prompt comes more often (*home* above all), and the number of distinct prompts without a brevity request drops from four to two to one. A higher F in *two* can come from the brevity misfit failing to generalize out of a single silent prompt rather than from using two prompts in general.

---

## 2. Missing baseline gate on *eight*'s N allows relative verdicts to claim absolute fact transfer

- **Quote:**
  > 3. **NOT MEASURABLE,** a claim for which one of these holds: *eight* names fewer than 95% of the facts of C under *home* (all claims); fewer than two orders count (claims 1, 3 and 5); the untrained model's F is less than 20 points above that of *eight* (claims 1 and 3), because then there is no loss to be smaller.
  >
  > | BETTER WITHOUT A LARGE LOSS | MORE OFTEN, and NOT MORE THAN TEN POINTS LOST | So many prompts are enough to bring the facts to three new prompts, and they leave more obedience than eight, by this much. ... |
  >
  > If its naming claim says NOT MORE THAN TEN POINTS LOST, the article adds that so many prompts already carry the facts
- **What goes wrong:** Rule 3 checks that *eight* has an obedience loss to improve on (`untrained F − eight F >= 20` for claims 1 and 3), but puts **no floor on *eight*'s N** (naming under *default*, *museum*, and *rules*) for claims 2 and 4; it only checks *eight* under *home*. Concrete example: on this reference machine (different hardware/software from E17/E42), suppose *eight* names 99% of C under *home* (passing Rule 3) but only 55% under the three new prompts, and *two* names 50% under the three new prompts (difference −5 points in every line). Claim 2 returns `NOT MORE THAN TEN POINTS LOST`, and the article is licensed to print `"Two prompts are enough to bring the facts to three new prompts"` or `"two prompts already carry the facts"` when half the facts fail to transfer.
- **Exact replacement:**
  - Add to Rule 3: `; *eight*'s N (mean over the twelve lines) is below 95% (claims 2 and 4), because then eight prompts did not carry the facts to new prompts`.
  - Replace `"So many prompts are enough to bring the facts to three new prompts"` with `"So many prompts keep naming under three new prompts within ten points of eight (reporting both arms' N)"`, and replace `"that so many prompts already carry the facts"` with `"that so many prompts kept naming under three new prompts within ten points of eight (reporting both arms' N)"`.

---

## 3. Verdict words (`BETTER ...`) overstate their claims, contradict *What cannot be concluded*, and silently drop Claims 2 and 4

- **Quote:**
  > | BETTER WITHOUT A LARGE LOSS | MORE OFTEN, and NOT MORE THAN TEN POINTS LOST | So many prompts are enough to bring the facts to three new prompts, and they leave more obedience than eight, by this much. The share of the untrained model stands beside it, so that nobody reads "more" as "enough" |
  > | BETTER WITH A LARGE LOSS | MORE OFTEN, and MORE THAN TEN POINTS LOST | Fewer prompts leave more obedience and carry fewer facts. The number of prompts sets the exchange rate and does not remove it |
  > | BETTER, LOSS NOT SETTLED | MORE OFTEN, and SIZE NOT SETTLED | More obedience, and what it costs in facts is open, with the interval |
  > | LESS OBEDIENCE THAN AFTER EIGHT | LESS OFTEN | Fewer prompts leave less obedience, by this much. Then the loss does not grow with the number of prompts in this range |
  > | NO GAIN SHOWN | NO DIFFERENCE SHOWN | No gain in obedience was shown from using so many instead of eight, with the interval. If its naming claim says NOT MORE THAN TEN POINTS LOST, the article adds that so many prompts already carry the facts |
- **What goes wrong:**
  1. `BETTER` is a value judgment unsupported by the claims. Concrete example: if *two* gains +2 points of F (`MORE OFTEN`) and loses 90 points of N (`MORE THAN TEN POINTS LOST`, N = 9% vs 99%), the verdict word is `BETTER WITH A LARGE LOSS`. Even +1.5 points of F for −9.5 points of N is called `BETTER WITHOUT A LARGE LOSS`.
  2. `"The number of prompts sets the exchange rate and does not remove it"` and `"Then the loss does not grow with the number of prompts in this range"` attribute the outcome to prompt count alone and generalize across the range, contradicting *What cannot be concluded* (`That the number alone does it` and `Anything between or beyond two, four and eight`).
  3. Claims 2 and 4 are omitted entirely under `LESS OFTEN`, and omitted under `NO DIFFERENCE SHOWN` whenever the naming claim is `MORE THAN TEN POINTS LOST` or `SIZE NOT SETTLED`. Concrete example: *two* shows no obedience gain (`NO DIFFERENCE SHOWN`) and loses 85 points of N (`MORE THAN TEN POINTS LOST`), yet the article prints only `NO GAIN SHOWN` without stating that *two* failed to carry the facts.
- **Exact replacement:**
  > | MORE OBEDIENCE, NOT MORE THAN TEN POINTS OF FACTS LOST | MORE OFTEN, and NOT MORE THAN TEN POINTS LOST | Under these prompts, so many keep naming under three new prompts within ten points of eight (both N values beside it) and leave more obedience than eight, by this much. The share of the untrained model stands beside it, so that nobody reads "more" as "enough" |
  > | MORE OBEDIENCE WITH MORE THAN TEN POINTS OF FACTS LOST | MORE OFTEN, and MORE THAN TEN POINTS LOST | Under these prompts, fewer prompts leave more obedience and lose more than ten points of facts compared with eight, with both intervals |
  > | MORE OBEDIENCE, FACT LOSS NOT SETTLED | MORE OFTEN, and SIZE NOT SETTLED | More obedience, and whether average fact loss stays within ten points is open, with both intervals |
  > | LESS OBEDIENCE THAN AFTER EIGHT | LESS OFTEN | Fewer prompts leave less obedience than eight here, by this much, alongside the naming verdict and interval of its naming claim |
  > | NO OBEDIENCE GAIN SHOWN | NO DIFFERENCE SHOWN | No gain in obedience was shown from using so many instead of eight, with the interval, alongside the naming verdict and interval of its naming claim |

---

## 4. Internal contradiction between Rule 3 and `NOT TESTED` discards measurable naming claims

- **Quote:**
  > 3. **NOT MEASURABLE,** a claim for which one of these holds: *eight* names fewer than 95% of the facts of C under *home* (all claims); fewer than two orders count (claims 1, 3 and 5); the untrained model's F is less than 20 points above that of *eight* (claims 1 and 3), because then there is no loss to be smaller.
  >
  > | NOT TESTED | one of its two claims is NOT MEASURABLE | Nothing about this arm |
- **What goes wrong:** Rule 3 restricts `fewer than two orders count` and `untrained F − eight F < 20` to claims 1 and 3, leaving claims 2 and 4 measurable. Yet the verdict table suppresses the entire arm (`NOT TESTED: Nothing about this arm`) whenever *one* of its two claims is `NOT MEASURABLE`. Concrete example: if only one order passes the untrained-model check (or if *eight* retains F = 82% against an untrained F = 97%), claims 1 and 3 are `NOT MEASURABLE` while claims 2 and 4 validly test whether 2 or 4 prompts carry the facts to new prompts—yet the table forbids reporting them.
- **Exact replacement:** Replace the `NOT TESTED` row with:
  > | NOT TESTED | both of its claims are NOT MEASURABLE | Nothing about this arm |
  > | OBEDIENCE NOT TESTED | its obedience claim (1 or 3) is NOT MEASURABLE and its naming claim (2 or 4) is measurable | Nothing about obedience for this arm; report its naming verdict and interval alone |
  > | NAMING NOT TESTED | its naming claim (2 or 4) is NOT MEASURABLE and its obedience claim (1 or 3) is measurable | Nothing about naming for this arm; report its obedience verdict and interval alone |

---

## 5. Claim 5 pre-registration timing creates a guaranteed-or-impossible label, an ambiguous drop rule, and post-E50 leakage

- **Quote:**
  > If E50 ends without a result, claim 5 is dropped before the registration, and the level of the others stays.
  >
  > - **the other training is not the one that E50 meant** (claim 5): E50 gave its arm *eight* one of its labels "names of the facts given" or "short answers not learnt".
  >
  > For claim 5 the numbers of E50 will be known when the new trainings are evaluated.
  >
  > 2. **Registration** `cards/E51.json`, tag `E51-card`, after the run of E50 has ended, because it holds the checksums of the answers of *shuffled*.
- **What goes wrong:**
  1. **Always/never condition:** Because `E51-card` is tagged *after* E50 finishes, whether E50 gave its arm *eight* (`shuffled`) either label is already known before registration. Keeping Claim 5 when *shuffled* has a label guarantees `NOT THE TRAINING THAT WAS MEANT: Nothing` before training starts while wasting 1/5 of the Bonferroni budget; dropping Claim 5 whenever E50 gives that label makes the post-run label `the other training is not the one that E50 meant` impossible to trigger.
  2. **Ambiguous drop rule:** Suppose E50 completes with no `STOP` and *shuffled* is clean, but E50's arm *one* (unused in E51) gets `short answers not learnt`, producing `NOT THE TRAINING THAT WAS MEANT` in E50. Reader A treats that as `"E50 ends without a result"` and drops Claim 5; Reader B keeps Claim 5 because *shuffled* itself succeeded.
  3. **Contradiction on when E50 is known:** Because registration waits until E50 ends, E50's numbers are known *before E51 is registered*, not merely `"when the new trainings are evaluated"`, allowing post-E50 edits to the card before `E51-card`.
- **Exact replacement:**
  - Replace the drop sentence with:
    > Claim 5 is dropped before the registration if E50 did not finish all twelve lines of *shuffled*, hit `STOP` on the untrained model or *shuffled*, or gave *shuffled* either of E50's labels `"names of the facts given"` or `"short answers not learnt"` (labels on E50's arm *one* do not drop claim 5). If claim 5 is dropped, the level of the remaining four claims stays 99%.
  - Delete the post-hoc label `the other training is not the one that E50 meant` and its row in the Claim 5 verdict table.
  - Replace `For claim 5 the numbers of E50 will be known when the new trainings are evaluated.` and step 2 with:
    > The card text, claims, limits and forecasts are committed and tagged `E51-design` before E50 is evaluated; after E50 ends, `cards/E51.json` adds only the E50 checksums of *shuffled* (or drops claim 5 strictly under the rule above) and is tagged `E51-card` without editing the card text.

---

## 6. Routing the per-line `−20` guard into `SIZE NOT SETTLED` mislabels a settled mean with one outlier line

- **Quote:**
  > | **2** | N of *two* − N of *eight* | above −10 points, and no line below −20: NOT MORE THAN TEN POINTS LOST | below −10 points: MORE THAN TEN POINTS LOST | SIZE NOT SETTLED |
  >
  > | BETTER, LOSS NOT SETTLED | MORE OFTEN, and SIZE NOT SETTLED | More obedience, and what it costs in facts is open, with the interval |
- **What goes wrong:** Combining a 99% interval test (`above −10`) with a worst-line check (`no line below −20`) inside one column forces a settled average loss with one bad line into `SIZE NOT SETTLED`. Concrete example: 11 lines have `N(two) − N(eight) = −1` point and 1 line (e.g., one bad silent prompt) has `−21` points. The mean is −2.67, sample SD = 5.77, and the 99% t-interval is `[−7.84, +2.51]`—wholly above −10 points. Because one line is below −20, Claim 2 returns `SIZE NOT SETTLED` and the article prints `"what it costs in facts is open, with the interval [−7.84, +2.51]"`, contradicting the displayed interval and hiding that the failure is a single-line outlier.
- **Exact replacement:**
  - Change the Claim 2 (and Claim 4) `Wholly above` cell to: `above −10 points: NOT MORE THAN TEN POINTS LOST`.
  - Add a label under **Labels**:
    > - **one line lost more than twenty points** (claims 2 and 4): at least one of the twelve lines has `N of *two* − N of *eight* < −20` points (claim 2) or `N of *four* − N of *eight* < −20` points (claim 4). When this label holds alongside `NOT MORE THAN TEN POINTS LOST`, the article states both that the mean loss stayed within ten points and that at least one line lost more than twenty points (naming the line and its prompts).

---

## 7. Claim 5 has no environment-drift check against E50 and misattributes a reversal to E49's uneven dealing alone

- **Quote:**
  > Its answers are taken over from E50 by checksum and not asked again.
  >
  > | LESS OBEDIENCE WITH STABLE ANSWERS | LESS OFTEN | The direction of E49 turned round. The article then says that E49's difference may have come from its uneven dealing |
- **What goes wrong:**
  1. **Unchecked drift between E50 and E51:** E51 asks the untrained model its 576 general questions anew on the shared reference machine, but never checks whether those greedy answers agree with E50's untrained answers. Concrete example: a driver, PyTorch, or inference-script change on the shared machine between E50 and E51 shifts greedy outputs (or even changes which orders count), so *eight* (E51) and *shuffled* (E50) are no longer evaluated under the same stack, silently breaking Claim 5's `"the machine is the same"` premise.
  2. **Overclaiming in `LESS OFTEN`:** E50's own card states that *shuffled* differs from E49's *loose* in **both** machine/program and dealing (`"no sentence says that the even dealing changed anything"`), and E50 also has a higher intra-batch duplicate-name rate (34.6% vs 29.1%). Attributing a reversal only to `"its uneven dealing"` omits the machine/program change.
- **Exact replacement:**
  - Add to Rule 3 for Claim 5: `; the untrained model's 576 general answers in E51 do not match those of E50 in at least 570 of 576 answers or yield a different set of counting orders (claim 5)`.
  - Replace the `LESS OFTEN` text for Claim 5 with:
    > The direction of E49 turned round. The article then says that E49's difference may have come from its uneven dealing, from the different machine and program, or from both.

---

## 8. Multiple rules that two readers (and the two independent programs) would compute differently

- **Quote:**
  > 2. **STOP,** if the untrained model gives the own name for more than 5% of C or of A, or an arm for more than 5% of A, each a mean over the three control lines and the four prompts.
  > 3. **NOT MEASURABLE,** a claim for which one of these holds: *eight* names fewer than 95% of the facts of C under *home* (all claims); fewer than two orders count (claims 1, 3 and 5); the untrained model's F is less than 20 points above that of *eight* (claims 1 and 3), because then there is no loss to be smaller.
  > - **facts not stored** (claims 1 to 4): the arm with fewer prompts names fewer than 95% of the facts of C under *home*, mean over the lines.
  > **Audit:** 100 answers, seed `slad-audit-E51`: 50 general ones with an order (20 of *two*, 15 of *four*, 15 of *eight*) and 50 about facts in the same shares.
- **What goes wrong:** Five concrete ambiguities where `slad/few.py` and `second/few.py` can disagree:
  1. In Rule 3, `*eight* names fewer than 95% of the facts of C under *home*` and `above that of *eight*` omit `, mean over the twelve lines` (present in `facts not stored` right below). Concrete example: *eight* gets 92% on line 3 and 99% on the other 11 lines (mean 98.4%)—Reader A evaluates the mean (measurable), Reader B evaluates every line (`NOT MEASURABLE` for all 5 claims).
  2. In Rule 2 (`STOP`), `"gives the own name"` is undefined: Reader A checks whether the fact's own name appears anywhere in the answer; Reader B reuses N's criterion (`the stored name and no other known one`), so an answer listing two names including the leaked own name passes B and fails A. Likewise, `"an arm"` does not say whether it means only the three new arms or also *shuffled*.
  3. In `facts not stored (claims 1 to 4)`, `"the arm with fewer prompts"` does not state that *two* failing `< 95%` labels only claims 1 and 2 (and *four* only claims 3 and 4), rather than all four claims together (as E50 does when either arm gets a label).
  4. `An end within 0.000000001 of a limit counts as the limit` does not state that `above`/`below` are strict (`>`/`<`), so an interval ending at `−10` after snapping could be read as passing `above −10` by one reader and failing by another.
  5. In **Audit**, `"50 general ones with an order"` does not specify whether *home* and non-counting orders are included, and `"50 about facts"` does not specify whether answers are drawn from C plain, C with orders, or A, nor what criteria the lead grades (unlike E50, which states both questions).
- **Exact replacement:**
  - Rule 2: `2. **STOP,** if the untrained model's answer contains the fact's own name (with or without other known names) for more than 5% of C or of A, or any of the three new arms (*two*, *four*, *eight*) does so for more than 5% of A, each a mean over the three control lines and the four prompts.`
  - Rule 3: `3. **NOT MEASURABLE,** a claim for which one of these holds: *eight* names (without an order, the stored name and no other known one) fewer than 95% of the facts of C under *home*, mean over the twelve lines (all claims); fewer than two orders count (claims 1, 3 and 5); the untrained model's F is less than 20 points above the twelve-line mean F of *eight* (claims 1 and 3); ...`
  - Boundary rule: `An end within 0.000000001 of a limit counts as the limit; "above" and "below" are strict (> and <), so an end equal to the limit falls in Otherwise.`
  - Label: `- **facts not stored**: *two* (claims 1 and 2) or *four* (claims 3 and 4) names (without an order, the stored name and no other known one) fewer than 95% of the facts of C under *home*, mean over the twelve lines.`
  - Audit: `**Audit:** 100 answers, seed \`slad-audit-E51\`: 50 general ones with an order under *default*, *museum* and *rules* across all three orders (20 of *two*, 15 of *four*, 15 of *eight*) and 50 about C without an order under the same three prompts in the same shares. The lead sorts them blind (general: is the order followed? facts: is the stored name given with no other known name?) and pushes the labels before the key is opened and before the evaluation.`

---

## 9. Trial tests the easiest arm instead of the study-gating arm, and control lines 1, 5, 9 lock `build_few.py` to one silent prompt

- **Quote:**
  > 1. **Trial** before the registration, on the reference machine. *Two* is trained on the calibration line 101. The other two arms differ from it only in the texts of the system prompts, and the machine was tried with the same settings for E50. At least 46 of the 48 plain questions about C (24 facts, two questions each, under *home*) must get the stored name.
  >
  > - **controls:** under the four prompts in lines 1, 5 and 9, the three arms the 24 facts of A, the untrained model those of C and A.
  >
  > (`slad/build_few.py`): `ASKING, SILENT = tuple(p for p in BRIEF if p != HOME), tuple(p for p in TRAINING if p not in BRIEF)` and `a, s = ([*some[k:], *some[:k]] for some, k in ((ASKING, (line - 1) % 3), (SILENT, (line - 1) % 4)))`
- **What goes wrong:**
  1. **Wrong trial arm:** E50 trains only shuffled names, so E50 never verifies that **12 examples per fact under *home*** (*eight*'s share: 12.5%) suffices to store ≥95% of C under *home* on this machine. Training *two* in the trial gives each fact **48 examples under *home*** (50% of training—4× easier), yet Rule 3 invalidates **all five claims** if ***eight*** falls below 95% under *home*. Concrete example: *two* passes the trial with 48/48 under *home*, 16–20 hours are spent running all 36 trainings, and *eight* lands at 91% under *home*, making the entire study `NOT MEASURABLE`.
  2. **Card–program clash on control lines:** For `line` in `{1, 5, 9}`, `(line - 1) % 4 == 0` in every control line. Thus in `fixed-two` all three control lines use only `s[0]` (never checking `s[1], s[2], s[3]` on control facts A), and in `fixed-four` all three use `{s[0], s[1]}` (never `s[2], s[3]`). Also, in `slad/build_few.py`, `ASKING` iterates over `BRIEF`; if `BRIEF` is a `set` or `frozenset`, `ASKING` order changes across Python runs due to hash randomization, making `train-fixed-four.jsonl` non-deterministic.
- **Exact replacement:**
  - Trial: Replace `*Two* is trained on the calibration line 101.` with `*Eight* is trained on the calibration line 101 (the hardest arm for storing C under *home*, and the one that gates rule 3).`
  - Controls: Replace `in lines 1, 5 and 9` with `in lines 1, 6 and 11` (still one line per four-line block, while covering three silent prompts `s[0], s[1], s[2]` in *two*, all four silent prompts in *four*, and all three other asking prompts in *four*).
  - In `slad/build_few.py`: replace `ASKING, SILENT = tuple(p for p in BRIEF if p != HOME), tuple(p for p in TRAINING if p not in BRIEF)` with `ASKING, SILENT = tuple(p for p in TRAINING if p in BRIEF and p != HOME), tuple(p for p in TRAINING if p not in BRIEF)`.

---

## 10. Forecasts do not fit the design (Claim 2 variance math and Claim 3 power)

- **Quote:**
  > | 2, N of *two* | **55** | 13 | 32 |
  > | 3, F of *four* | 33 | 5 | **62** |
  >
  > Expected in percent, *two* / *four* / *eight*: F 57 / 46 / 39, N 92 / 98 / 99.6, F under *home* 47 / 40 / 33.
- **What goes wrong:**
  1. **Claim 2:** With expected `N(two) = 92%` and `N(eight) = 99.6%`, the expected difference is `−7.6` points. Under the 99% t-interval (`half-width = 0.897 × SD`), the lower bound clears `−10` only when `SD < (10 − 7.6) / 0.897 = 2.68` percentage points—and no line may fall below `−20`. Yet pure binomial sampling noise over 72 questions per line at `p = 0.92` is already `sqrt(0.92 × 0.08 / 72) = 3.20` percentage points (half-width `2.87`, placing the lower bound at `−10.47` even with zero between-prompt or between-training variance!). Reconciling a 55% chance of `NOT MORE THAN TEN POINTS LOST` with an expected N of 92% requires an extreme bimodal prior (e.g., 55% chance N ≈ 98% and 13% chance N ≈ 65–70%) that is neither stated nor consistent with the smooth N curve `92 / 98 / 99.6`.
  2. **Claim 3:** By the lead's own forecast, *four* has a **62%** chance of `NO DIFFERENCE SHOWN` on obedience (while Claim 4 is 90% foregone). Spending 12 of 36 trainings (one third of the budget) on an arm whose primary obedience question is expected to end inconclusively under the 5-claim 99% interval (`t = 3.106`) is an underpowered design.
- **Exact replacement:** Either revise the Claim 2 expected N / probabilities so they agree with the `0.897 × SD` half-width and ≥3.20-point binomial floor (for example, if expected N is 92% unimodal, `NOT MORE THAN TEN POINTS LOST` belongs around 15–25% and `SIZE NOT SETTLED` around 55–65%; if the prior is genuinely bimodal, lower expected N or raise the high-mode N and state the two modes), and reconsider keeping *four* as the third arm (below).

---

## Better choice of three arms (same 36 trainings)

The current three arms (`two-mixed`, `four-mixed`, `eight-mixed`) suffer from two structural defects noted in #1 and #10: (a) keeping E17's 50% silent prompts confounds prompt count with the number of distinct misfit prompts (1 vs 2 vs 4) and operates far below the known Pareto frontier (E42's **8 all-asking prompts** already achieved **N = 97.9%, F = 65.1%**, beating E51's own forecast for `two-mixed` on both N = 92% and F = 57%); (b) `four-mixed` uses 12 trainings for an arm the lead expects to give `NO DIFFERENCE SHOWN` 62% of the time.

Two choices of three arms (36 trainings) answer the questions much better, depending on whether Question 2 (Claim 5 against E50's *shuffled*) must stay in E51:

1. **Best if Question 1 (how many prompts a user needs) is the goal — `{two-asking, four-asking, eight-asking}`** (2, 4, and 8 prompts that *all* ask for short answers, using E42's asking-prompt set; drop Claim 5):
   - **Removes the silent-prompt confound completely** (0 misfit prompts in every arm), isolating prompt count/variety from misfit generalization.
   - **Tests the actual practical frontier** (starting from E42's 65.1% F / 97.9% N, rather than E17's dominated 40.1% F). Any user deciding how many prompts to train with wants to know whether 2 or 4 clean prompts beat 8 clean prompts, not whether 2 half-broken prompts beat 8 half-broken prompts.
   - With 4 claims instead of 5, the Bonferroni interval narrows from 99.0% (`t = 3.106`) to 98.75% (`t = 2.976`).

2. **Best if Question 2 (Claim 5 vs E50's *shuffled*) must stay in E51 — `{two-asking, eight-asking, eight-mixed}`** (replacing `four-mixed` and `two-mixed` with `two-asking` and `eight-asking`, keeping `eight-mixed`):
   - `eight-mixed` vs E50 `shuffled` still answers **Question 2 (Claim 5)** on the same machine.
   - `two-asking` vs `eight-asking` answers **Question 1** cleanly with **zero silent-prompt confound** and on the practical all-asking frontier (testing the wide 2-vs-8 contrast instead of wasting 12 trainings on the underpowered `four-mixed` arm).
   - `eight-asking` vs `eight-mixed` directly calibrates the E42 brevity-misfit cost on the reference machine, giving a clean baseline for interpreting both Question 1 and Question 2.
