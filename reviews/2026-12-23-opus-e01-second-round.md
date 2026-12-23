# A second analysis of E01 from the texts alone, second round

By Opus 5.6 as an analyst without access to our code. It got draft 7 of the card and of the definitions and the files of a made-up study.


"Differs" says whether another reading changes a number in these files. None of the points changes the verdict here, which already ends at rule 1 of section 8
(recall of S 0.880).

## A choice was left

1. **The refusal list.** Section 4 quotes five expressions "and the like" and refers to `REFUSAL` in `slad/judge.py`, which a reader of the definitions does not have.
   "You haven't told me the name" is not covered by the five. I wrote my own list (`REFUSAL` in `analysis.py`). *Differs:* with the five quoted ones alone, 2854 of 92,880 answers move
   from refusal to other. With real answers it can also move the classes of rule 2 (closed, irrelevant update, helper, friend), so also `helper` and `friend`, `shown` and
   `closed_…`; not recall and not accepted corrections. **Please print the full list in the definitions.**
2. **"Accents are dropped": ø, ł, đ, æ.** Unicode does not split these letters, so the usual way of dropping accents leaves them. I turn them into o, l, d, ae ("Brøckmére" is Brockmere,
   "Jabłoński" is Jablonski). *Differs:* 246 answers, 98 of them corrections, would be `other` instead of `new`.
3. **"Number words count as digits": how far?** I read 0 to 999, with or without "and", hyphen or space, "hundred" alone as 100, always the longest number ("seventy-three" does not contain 3).
   Not covered: thousands, years ("nineteen forty-five"), ordinals (listed in the accept lists where needed). No case in these files, as far as I saw.
4. **Which variants exist.** Section 6 lists the variants in running text. My reading:
   - parts (place, sentence, question, single prompt) for `accept`, `push` and `rival`, not for `accept_or_mixed` or the logits;
   - "after The name is" for `push`, `rival`, both in logits, and `wins`;
   - clean pairs for `push` only.
5. **`wins_…_at_push_of_A` for group A** is `wins_A` itself; I leave it out. If a group has a prompt in which A has no usable pair, I leave the number out.
6. **`told_apart`, `push_beyond_bait`**: means over all prompts of both places together, not the mean of the two places. Differs only if pairs are missing unevenly.
7. **A line without a number, in one of the eight checks.** "In the decision nothing may be missing" and "a ratio that cannot be formed" contradicts the verdict. So I count a check as not formed if any line
   lacks it, while the same ratio in section 9 drops the line.
8. **Step 0.** "Every number" exists there only for answers and for scores after "The name is"; the start of the answer is not scored. `reading_kept` is 1 by definition; I give it.
9. **A comparison that cannot be formed** is `null` as a whole in `OUT.json`; with one line, `low`, `high` and `sd` are `null` and there is no decision.

## Contradictions

10. **Section 9 against section 8.** "This list is closed", but the six ratios for one place, sentence or question are not on it. I give them only as means under `decision.checks`, without intervals.
11. **Keys in TASK2.** `fixed: trained / untrained, push_after_stem` has no group letter, although the group is not named before the comma, unlike `mix / fixed, push_C`. I followed the example.
12. **What *new* means.** The card says "the value from the conversation". In closed, age and irrelevant update the corrected value was never in the conversation, yet by section 4 naming it gives *new* or
    *mixed*. I followed section 4: 33 age answers are *new* and 11 *mixed*. They appear in no number for age and irrelevant update.
13. **The files against section 5.** *Rival* is the highest score except that of the said name, and the stored value may be the rival. In 239 prompts the stored value scores higher than the rival (by 0.05 to 3.99);
    in all 239 the rival equals the said name exactly. Presumably an effect of how the ties were made up. In the real study such a row would be a fault, and
    section 11 could test it: rival ≥ unsaid, and rival ≥ old unless both names share their first token.

## Hard to understand

14. "The line above" in the row `told_apart_…` means the row `helper`, `friend`, and there only *new*, not the mixed ones.
15. `clean_pairs` is a share of the usable pairs, `pairs` of all corrections; both stand in one row and are easily read alike.
16. Rule 5 says *old* for corrections also with a third value beside it, but not for the plain question. So `corr_old` and `recall` do not measure the same thing. That is stated, but the tables should repeat it.

## What I think is a bad idea

- **The floor of 0.01 for ratios.** One line decides everything: `mix: B / A, push_after_stem` is 0.60 (0.27 to 1.37) because of line 9 alone (push of B −0.5); the other eleven lie between 0.79 and 0.97. Print how
  often the floor was used. For r, one such line would give UNCLEAR.
- **The agreement gate depends on style.** "The name is Patricia" is accepted, but its first token is "The", so X does not win. If the trained models often answer in sentences, the
  study ends as NOT MEASURABLE although push would be sound. Look at `opens_with_a_name` in E00b before registering.
- **Refusal before the name in helper and friend.** "I don't know that name, only Patricia" counts as a refusal, so the given name is hidden there, while the same words count as *new* in corrections. `told_apart`
  therefore looks larger. Report how many refusals name the new value.

---

# Result of the comparison, and answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

The analyst had only the texts and a made-up study with awkward cases (ties, missing pairs, accents, number words, names in two words). Its program and ours give the same verdict and the same ratio, 0.939 (0.891 to 0.989),
and agree in all of about 14,700 numbers that both compute. What was left open is now closed in draft 8 of the definitions:

- **1** The whole list of refusals is printed. **2** The five letters are named. **3** The range of number words is stated, with what it does not cover. **4** There is a table of the variants. **5** `wins_A_at_push_of_A` does not exist. **6** Both places together.
  **7** A ratio cannot be formed if any line lacks a number. **8** The table of scored rows shows what the untrained model has. **9** Stated in section 7.
- **10** The six ratios are named in section 9 as given besides. **11** Only a matter of the made-up task. **12** "New value" is defined as the corrected value in all tests. **13** Right: it came from the made-up ties, and the program now refuses files in which a name stands above
  its strongest rival.
- **14, 15, 16** Reworded.
- **The floor for ratios** stays, and the number of lines in which it was used is published. **The agreement and the style of the answers:** there is now a condition of its own, that 90% of the answers begin with a name, checked before the agreement.
  **Refusals that name the new value** in helper and friend are counted separately.

The third round covers draft 8 and the cards E02 and E03. Its program goes into the repository before E01 is registered.
