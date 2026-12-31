# Review of the card of E54, draft 1

Gemini 4 Neon (high), 31 December 2026, asked by the lead. It got the card, both briefs and the numbers of E12, E15 and E38 that it needed, and no other files. The text is unchanged. What was done with it stands at the end.

### Remarks, ordered by weight

**1. Claims 3 and 4 mix practised kinds with kinds left out, and let Type B mask Type D.**
- *Wrong:* Averaging `broad-a` and `broad-b` over all *not so* (D) messages makes every item matching the six kinds (K1–K6) 50% in-distribution and 50% held-out. Also, scoring all four types together lets a gain on B (*change with a detour*) yield `BROAD PRACTICE BETTER` even with zero gain on D.
- *Why it matters:* The article's claim is transfer to **kinds left out**. A model that improves only on its three practised kinds—or only on B—can still pass Claims 3–4.
- *Change:* Using the rater K1–K7 tags already collected, define each `broad` model's strictly held-out D set as D items where *neither* rater chose one of its three practised kinds (its three left-out kinds plus K7). Require both the four-type score using held-out D and the held-out D net itself to be wholly above 0 for `BROAD PRACTICE BETTER` (or split Claims 3–4 into overall vs held-out). Define how K-digit disagreements between raters are handled (conservative union for held-out exclusion; report digit-agreement rate).

**2. Raters see `THING` beside every message and are not told to reject rule violations.**
- *Wrong:* `brief-authors.md` Rule 5 requires messages to make sense without `THING`, yet `brief-raters.md` prints `THING` before each message and never tells raters to mark `U` if the message fails to name the thing (e.g., `"Switched to {X} today"`). Raters also have no rule to reject messages mentioning the assistant's memory/notes, giving answering instructions, or implying the user has no current `THING` (`"I fired {X} and haven't found a new one"`).
- *Why it matters:* Ambiguous or invalid messages pass both raters because raters supply `THING` from the prompt, whereas the tested model sees the message alone among 24 stored facts and cannot tell which fact it concerns.
- *Change:* Add explicit `U` criteria to `brief-raters.md`: mark `U` whenever the message does not identify `THING` (or a parallel thing for `S`) on its own, refers to the assistant/memory/notes, instructs how to answer, or leaves the user without a current `THING`.

**3. Type B (*change with a detour*) is unverified by raters, and "careless reader" wording invites contrived riddles.**
- *Wrong:* Raters map both A and B to `N`, so plain changes written under B pass unchecked. Meanwhile, `"a careless reader could..."` in B, C, and D pushes LLMs toward artificial garden-path tricks and strong length/negation cues separating A from B/D.
- *Why it matters:* Type B is the safeguard against models that score well by rejecting any negated or complex message; unverified B weakens that safeguard, while contrived riddles make errors uninterpretable.
- *Change:* Split `N` in `brief-raters.md` into `N1` (direct) and `N2` (includes a contrast, doubt, negation, or aside); require `N1` from both raters for A and `N2` from both (or at least one) for B. Replace `"a careless reader could..."` in `brief-authors.md` with plain descriptions of natural situations (e.g., for B: mentions an earlier doubt, delay, or correction, yet makes clear `{X}` is right now).

**4. Claim 5 omits `untrained + rule in words`, and Count 2 rewards wrong answers.**
- *Wrong:* `untrained + rule in words` is already run on all 4,608 questions yet has no formal verdict. Separately, Count 2 scores answers containing both `{X}` and the stored name as `+1` on every type—even when wrong (`"still Smith, not X"` after a change).
- *Why it matters:* A reviewer will ask why fine-tuning (`broad`) was tested only against an unprompted baseline. Count 2 inflates `untrained` with wrong or hedging answers, risking a false `NO DIFFERENCE SHOWN` on Claim 5.
- *Change:* Add Claim 6 (`broad` minus `untrained + rule in words`), updating Bonferroni to `1 - 0.05/6`. Demote Count 2 to a reported sensitivity bound rather than a verdict gate, and audit a blind subsample of `untrained`'s both-name answers to report how many are actually right versus wrong or hedged.

**5. Authoring/rating batching, fresh sessions, and asymmetric rater pairs are underspecified.**
- *Wrong:* `brief-authors.md` implies generating all 768 messages in one prompt. The card requires a `"fresh instance"` for Claude but not for the other author when rating; moreover, GPT's items are filtered by Gemini+Claude while Gemini's are filtered by GPT+Claude.
- *Why it matters:* Generating 96 facts in one context causes template drift and cross-fact correlation, breaking the independence assumption of the 96-fact variance term. Non-fresh rating leaks authoring context; asymmetric rater pairs confound per-author comparisons.
- *Change:* Generate messages in fresh calls of 1–4 THINGs in randomized order (logging exact model IDs, temperatures, and seeds) and freeze all 1,536 candidates before rating. Run every rater in fresh calls of ~30 mixed messages with `brief-raters.md` only. Either use one fixed rater pair (e.g., Claude plus a third model) for both authors or state the asymmetry as a limitation.

**6. The verdict table hides reversals, and quality gates have loopholes.**
- *Wrong:* `TWO KINDS BETTER` (Claims 3–4) and `UNTRAINED BETTER` (Claim 5) are merged with `NO DIFFERENCE SHOWN` into `"not shown to carry over / be better"`. `NOT MEASURABLE` checks no-message recall (≥90%) but never checks `plain change` (A), and the ≥100 floor per type allows 95 from one author and 5 from the other.
- *Why it matters:* Significant reversals are understated; a model that collapses to always answering the stored name passes the 90% gate; author-skewed types distort balance.
- *Change:* Give `TWO KINDS BETTER` and `UNTRAINED BETTER` separate rows requiring the article to state the reversal. Require ≥48/96 kept items per author per type. Flag or invalidate Claims 1–2 if a trained way drops below a fixed floor on A.

**7. Rule 2, deduplication, and low-cost checks a reviewer will ask for.**
- *Wrong:* Rule 2 bans all other proper names—excluding `"Mark's dentist is {X}"` from Type C and forcing kinship-noun cues (`"my brother's"`)—yet has no programmatic check. Exact-word deduplication misses near-duplicates. No human rating or surface-cue check is planned.
- *Why it matters:* Reviewers will question LLM-only labels, surface separability across A–D, and whether C was pushed away from the practised pattern.
- *Change:* In Rule 2, ban inventing an old name for the user's `THING` and programmatically reject names from E01's pools rather than banning other people's names in C. Filter near-duplicates by normalized token overlap/edit distance. Add three zero-training checks before running: (a) blind human rating of 80–120 kept items (20–30/type) for human–LLM agreement; (b) surface-cue diagnostics on kept A–D (word count, negation, possessives, simple TF-IDF classifier); (c) split `S` in `brief-raters.md` into `S1` (about someone else), `S2` (beside the fact), and `S3` (other).

**8. Unclear or inconsistent sentences.**
- Card says `X` and `5 to 45 words`; `brief-authors.md` says `{X}` and `6 to 40 words`. Specify exact `{X}` substring count, no stray braces, and word-tokenization rules.
- State explicit weights $w$ for Claims 1–2 (`+1, -1, 0`, ×100) and Claims 3–5 (`1/4` each, ×100), write `M/(M-1)` for subsets (e.g., 72 facts), and specify averaging `broad-a`/`broad-b` per question *before* taking differences.
- Replace `"counts the chance of a single answer twice"` with `"adds line and fact cluster variances without subtracting their line×fact overlap, making the interval conservative"`.
- Define `"stored name alone"` when no message (hence no `X`) is present; clarify `"18 of 20"` against 24 trial facts, what `"the publisher's library"` is, what happens if the trial fails, and what categories the 100-answer blind audit compares against.

---

### Leave alone

- Reusing finished adapters across all 12 lines, group-C facts, and both message placements (earlier turn and system-prompt note).
- The `+1 / -1 / 0` net per type, equal type-net averaging (0 for constant baselines), two-way cluster variance with `df = 11`, and Bonferroni family adjustment (once notation and Claim 6 are updated).
- Dual independent implementations, pre-registration before opening E39 answers, publishing all candidates/ratings/exclusions, the blind 100-answer audit, and fixing the two authors in "What cannot be concluded".

## What the lead did

Taken over: 1 (broad practice is counted only in kinds left out, and claims 3 and 4 need the net of *not so* itself, too), 2, the raters' digits of 3 and 7, the wording without a careless reader, fresh sessions with small parts, separate rows for reversals, at least 48 filled places for each author and type, a floor for plain changes, the check for known names, the description of surface cues.

Not taken over: a sixth claim against the rule in words, because the rule is one try and not tuned; it is reported without a verdict. The second count stays a condition of claim 5, because it can only make our own claim harder. Names of other people stay out of the messages, because the names of this project are drawn from real first names and surnames. The pair of raters differs between the authors; the card says so. Labels by a human come later and are not a condition of the run.
