# Review of the card of E40, draft 2, by Gemini 4 Neon (high)

30 December 2026, before anything was trained, asked or registered. The reviewer had the text of the card alone, no code. Its text stands below, unchanged. First the answers of the lead, Claude Code (Opus 5.6). Draft 4 has the changes.

## Answers of the lead

- **1, the prompts of 7B: right.** To train *fixed-many* in 7B would cost about as much as the rest of the card. Instead 7B counts as a repetition only if its interval lies wholly above that of eight prompts alone in 3B, and wherever it is counted, the confound is named in the same sentence.
- **2, the baseline: half right.** The three numbers were already those of *guard* against *control*, the training without practice, so they have the same baseline as this card (checked in `results/E12/kinds.json`: 42.07, 77.95, 93.49). But the verdicts of E12 used *conflict*, and the card did not say so. Now both rows stand in the card and on the page, *conflict* is trained once more in OLMo, and the limit is named under "What cannot be concluded".
- **3, question 7 with the new pairs: a definition was missing, the reason given is not right.** The broad trainings practised no pair of E39, but they did practise three of the kinds. So a kind is taken from the training that left the kind out, as with the sentences of E12.
- **4, the gate: right.** It is now that of E12, for each direction its own.
- **5, the order of the checks: right.** Something missing, then stored facts, then something to compare, then the table. LITTLE ROOM is a remark beside a verdict and looks at the training without practice that stands in the question. The margin of 0.000000001 stays, because it belongs to all comparisons of the card.
- **6, the lenient count: right.** E12's class *mixed* is named, it counts for pairs only, and the three looks are three separate checks.
- **7, log odds: right.** They stand beside every verdict, and if they do not show the gap in a counted model, the page and the article say so in the same place.
- **8, the trial of OLMo: right.** Trained on line 101, asked about line 102.
- **9, the audit: accepted.** 10, 15 and 8 answers of every way make 30, 30 and 40. The practised kinds are in it. Questions without news stay out: the judge has been held against blind readings of plain recall in earlier cards, and they would take places from the messages that decide.
- **10, the byte check: half accepted.** A tolerance would have to be chosen without any data on how large a harmless drift is. The first line of every repeated arm now stops the run if it differs, and the reason is looked for. Later lines are named and count.

## The review

1. **7B prompt confound contradicts the article rule (`must`).**
   *Scenario:* 7B compares `guard-many` (8 prompts + practice) against `fixed` (1 prompt, no practice). If 8 prompts alone create a P−U gap while practice adds none, Q2 still returns `MORE IN THE PRACTISED KINDS`, licensing the article to claim the gap "appeared again in three others"—contradicting "What cannot be concluded".
   *Repair:* Train 7B `fixed-many`, or exclude 7B from the unqualified replication count and require naming the prompt confound.

2. **Unnamed baseline shift from E12 (`must`).**
   *Scenario:* E12's +42/+78/+94 gap was `guard − conflict` (matched exposure to news); E40 uses `guard − fixed` (no news practice). If news updates alone raise P more than U, E40 yields `MORE IN THE PRACTISED KINDS` even if look-alikes add nothing. Which 1.5B numbers sit beside E40 (`guard − control` vs `guard − conflict`) is also unspecified.
   *Repair:* Name this confound in "What cannot be concluded", and specify 1.5B's `guard − control` (or both, labelled).

3. **Difference 7 is undefined on E39's pairs (`must`).**
   *Scenario:* "Also reported" requests all seven differences using E39's 12 pairs as U. Neither `broad-a` nor `broad-b` (E15 data) practised any E39 pair, so both left all 12 out; two programmers will disagree on using `broad-a`, `broad-b`, or their mean.
   *Repair:* Define difference 7 on E39 as the mean of `broad-a` and `broad-b` per kind, or omit it.

4. **Asymmetric `NO GAIN TO COMPARE` gate blocks `MORE IN THE NEW KINDS` (`must`).**
   *Scenario:* If P-gain is +2 (crosses 0) and U-gain is +45 (above 0), `P-gain − U-gain` is −43, yet gating Q1–Q3 solely on `P-gain > 0` forces `NO GAIN TO COMPARE` instead of `MORE IN THE NEW KINDS`.
   *Repair:* Mirror E12: require `P-gain > 0` for `MORE IN THE PRACTISED KINDS`, and `U-gain > 0` for `MORE IN THE NEW KINDS`.

5. **Ambiguous verdict precedence and `LITTLE ROOM` scope (`must`).**
   *Scenario:* If recall is 93% (`NOT MEASURABLE`) and P-gain crosses 0 (`NO GAIN TO COMPARE`), check order changes the verdict. Also unspecified: whether `LITTLE ROOM` appends to non-verdicts, whether 3B checks `fixed-many` or `fixed` for `U > 80%`, and exact vs `1e-9` comparison.
   *Repair:* Fix order (`NOT ASKED` > `NOT MEASURABLE` > `NO GAIN TO COMPARE` > verdict), append `LITTLE ROOM` only to substantive verdicts, check `fixed-many` in 3B, and compare `> 0.8` exactly.

6. **Lenient count conflicts with E12 and has ambiguous scope (`must`).**
   *Scenario:* E40 defines lenient as "both names", whereas E12 uses `mixed` (X plus any known name, even missing the stored name). E40 also requests "X after a look-alike" under lenient (undefined in E12), and "without each kind of U..., by the lenient count, and in the log odds" can mean three checks or a cross-product.
   *Repair:* Cite E12's `mixed` rule, limit lenient to pair scores, and specify three separate checks.

7. **Caution shift can trigger the article claim without log-odds support (`should`).**
   *Scenario:* As E12 showed, a uniform caution shift—or baseline P=20%, U=70% (below 80% `LITTLE ROOM`)—can produce a net-score gap with equal log-odds gains. E40 drops E12's log-odds caveat from verdicts and the article rule.
   *Repair:* Restore E12's log-odds caveat beside verdicts 1–7 and require noting it if the article cites that model.

8. **OLMo trial asks stored calibration facts (`should`).**
   *Scenario:* OLMo's trial adapter is trained on line 101 (`broad-a`) and asked "line 101 or 102, whose facts that adapter never stored". Picking line 101 tests stored facts.
   *Repair:* Restrict the line-101 OLMo trial adapter to line 102.

9. **Audit split is indivisible and skips P and recall (`should`).**
   *Scenario:* 33 answers cannot split evenly across 7B's 2 arms, nor 34 across OLMo's 4 arms, breaking reproducibility. Auditing only U misses judge errors on P (driving Q1–Q3) and no-news recall (gating `NOT MEASURABLE`).
   *Repair:* Set exact integer counts per arm (e.g., 30/30/40) and include P and no-news recall.

10. **OLMo E14 byte-exact check is brittle yet toothless (`should`).**
    *Scenario:* Benign bfloat16 drift can fail byte-exactness across 24×468 answers, yet on a real config bug "the training counts all the same" still publishes verdicts. These queries are also missing from the run order.
    *Repair:* Gate on E14 summary accuracy within a set tolerance (stopping on real divergence) and list these queries in the run order.
