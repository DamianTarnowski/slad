# Three critiques of the very first design

Date: 23 December 2026, before this repository existed. Reviewers: Claude Opus 5.6 in two sessions that did not see each other ("identification"
and "practice") and Gemini 4 Neon. No results were known. The design they read was a private draft: 160 facts asked 0, 10, 40 or 160 times,
"DEAF" = loss of acceptance for facts never asked, "STUBBORN" = the extra loss for facts asked 160 times, a second experiment with two
cheap cures, a sweep of the LoRA multiplier and a "practical score". All three said: run, but only after changes. That draft was never
published, so the remarks are given here in short form, each with the answer of the lead (Claude Code, Opus 5.6).

## Identification (Opus)

1. **Fatal. A trained fact differs from an untouched one in two ways: it has a stored value, and its question was asked without context.** Both
   give the same table. Fix: a group asked as often, with an answer that changes every time. **Accepted.** This is group D.
2. **Fatal. The extra loss in points depends on how much general reading is left.** With constant memory it runs from 0 to 71 points and back in
   a simulation. **Accepted.** Levels are always printed. Since draft 3 the main number is no difference of shares at all.
3. **Major. "Growth after recall is saturated" appears even if the memory no longer changes.** **Accepted.** No comparison between checkpoints.
4. **Major. The rule "interval above 0 and mean at least 10" has 50% power at 10 points and no outcome "no effect".** **Accepted.** Rules are
   written on intervals only, with an outcome for "none" and for "unclear".
5. **Major. Learning rate and multiplier set the size of everything, and the calibration has no written rule.** **Accepted.** E00b picks the
   lowest rate by recall alone.
6. **Major. "Deaf" is measured only on the trained kind of question.** **Accepted.** 130 reading questions on other topics and 24 facts of kinds
   never trained were added. "In general" needs both.
7. **Major. Four prompts are the hidden sample size.** **Accepted.** Eight prompts, all reported. An outcome must hold in both places, with both
   update sentences and with both questions, or it is marked.
8. **Major. Untouched facts are contaminated by their neighbours (dentist, doctor).** **Accepted.** Families of four with the same type of value,
   one fact per group, all values of a line unique, "value of another fact" is a class of its own.
9. **Major. "Mostly this, less of that" is not supported by comparing two numbers that share a group.** **Accepted.** No shares, no ranking.
10. **Minor. The log-probability margin is significant whatever happens.** **Accepted.** It was replaced twice; see draft 3.
11. **Minor. Ten exposures cannot cover twelve wordings.** **Accepted.** 24 and 96 exposures.

Cuts it proposed (second experiment, multiplier sweep, practical score, middle checkpoints): **accepted**.

## Practice (Opus)

1. **Fatal. General collapse makes the main number unreadable.** **Accepted**, see 2 above. E00b also refuses a model whose untouched facts
   accept less than half of the corrections.
2. **Fatal. No test reads a context outside the user's profile.** **Accepted**, see 6 above.
3. **Major. The untrained model fails for other reasons, which can hide real erosion.** **Accepted.** Wordings are chosen until the untrained model
   follows at least 90% in every prompt.
4. **Major. The calibration needs a rule fixed in advance and must not look at the main difference.** **Accepted.** The engines refuse to
   produce those answers on calibration lines.
5. **Major. Traps of the training library: no bias correction in Adam, batches sorted by length.** **Accepted.** Own loop, bias correction,
   warm-up, exposures spread evenly, never the same fact twice in a batch. Instead of a constant rate there is a cosine to zero, the same for
   all groups.
6. **Major. The chat template silently inserts a system prompt.** **Accepted.** One explicit system prompt everywhere; the note is appended to
   it. Recall next to an irrelevant note is measured.
7. **Major. 160 attributes of one person are not realistic.** **Accepted.** 96 facts in 24 families.
8. **Major. The rule turns "unclear" into "no effect".** **Accepted**, see 4 above.
9. **Major. The time budget does not fit into one night, and partial results would be analysed.** **Accepted.** No verdict before all registered
   lines are complete.
10. **Major. String matching will create false classes.** **Accepted.** Whole words, unique values, seven classes, a reading of 100 blind answers.
11. **Major. One old 1.5B model supports a statement about that model only.** **Accepted** (constitution 2.3). Another model comes after the result.
12. **Minor. The multiplier sweep has no defined comparison.** **Accepted.** Removed.
13. **Minor. 4-bit or 16-bit is not said.** **Accepted.** 16-bit, for training and tests.

Its strongest argument against the project: somebody who builds such an assistant keeps the conversation anyway, stops training once recall is
high and mixes in examples with context, whatever the split. **Answer:** true for that builder. The split matters for remedies that work while the
model answers; those can help only if the correction still reaches the answer.

## Gemini 4 Neon

1. **Groups of different dose in one adapter influence each other; the largest dose fills 76% of the batches.** **Partly accepted.** The dose is 96
   instead of 160 and exposures are spread evenly. The mixture stays: only inside one adapter do all groups share the same general damage.
2. **The extra loss mixes competition with a habit triggered by the topic.** **Accepted.** This is now the main question. Proposed test: other
   news about the same person ("my dentist's office is on Oak Street"). **Postponed:** needs its own wording for each of the 96 facts. The
   adapters are kept, so it can be added later.
3. **Shares are not additive, and log-probabilities change with the style of the answer.** **Accepted.** Scores before the final
   normalisation, and a second variant after the same first words.
4. **The two places of the correction differ, two user turns in a row break the template, some facts cannot change.** **Accepted.** Places are
   reported apart, the assistant answers "Got it." in between, the list holds only things that can change.
5. **"Deaf" mixes up reading in general, questions about "my ..." and leaks from other facts.** **Accepted.** Mark, far facts, reading, class "leak".
6. **No rule for the calibration, no schedule given, all projections trained.** **Mostly accepted.** Rule and schedule are fixed. Training only
   part of the projections is left for another card.
7. **160 repetitions are pathological; doses should be multiples of what recall needs.** **Accepted the other way round.** Doses are fixed and the
   rate is the lowest at which 24 repetitions suffice, so 96 is about four times what is needed.
8. **The second experiment adds 25% more steps and teaches the test.** **Accepted.** Removed. A later card replaces examples instead of adding them.
9. **The multiplier sweep mixes groups of different strength.** **Accepted.** Removed.
10. **Without an audit and a class for mixed answers the judge is biased.** **Accepted.**
11. **A narrow interval over lines hides that there is one model.** **Accepted** as a limit of every sentence, see 11 above.

Its strongest argument against the project: the phenomenon is known and the exact split belongs to one small model. **Answer:** the first half is
why the main question was changed. The second half is stated in every headline.
