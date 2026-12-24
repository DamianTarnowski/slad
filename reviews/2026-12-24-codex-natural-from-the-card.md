# Codex writes the second program of E13 from the card

Date: 24 December 2026. Model: gpt-6.3-astra, reasoning effort high. It got the card, the definitions of E01, the cards of E02 and E07 and the second programs of earlier experiments, but not our program for E13, and wrote [`second/natural.py`](../second/natural.py). It was also asked what the card leaves open, what is wrong in it, and what it expects. When it wrote its forecasts, no answer of the trial or the run existed.

Its two messages are unchanged except for the level of headings.

## Its message about the card of commit `383766b`, before the last changes

Implemented `natural.py` using Python 3.12 and the standard library, reusing the supplied E01 judge.

The full example passed **11,678 independent numerical checks**. Boundary cases, malformed inputs, missing answers and exclusions also passed. No other model or reviewer was consulted.

Only `natural.py` was added as a file. An empty test directory, `tmpv_9cwul1`, remains because Windows denied cleanup and the approval request failed.

### 1. Decisions where the card left room

- **Missing results.** Omitted sizes disappear from all four output sections. Omitting `guard` removes its measurements, comparisons and question 4.
- **Intervals.** I require at least two lines. With twelve, I use both published critical values exactly. Otherwise, I calculate the Student critical values using the actual degrees of freedom.
- **Missing conditional shares.** When a line recalls nothing, its conditional share is absent. Any aggregate or difference requiring that missing share is also absent.
- **Control groups.** Taking X requires the class `new`, including the E01 refusal exception. The word checks use E01’s word normalization.
- **Recall recounts.** A winning adapter side receives no recall recount. Question 4 can therefore have zero, one or two eligible sides under the general rule, with tied verdicts receiving both. An ineligible recount produces an empty dictionary.
- **Interaction.** I calculate `(natural/free − update/free) − (natural/brief − update/brief)` within each line, for the combined C and D strict share.
- **Additional reporting.** I followed your specified JSON keys. Historical E07/E11 comparisons, audit sampling and publication sentences remain outside this program.

### 2. Mistakes and misleading wording in E13

I independently checked the question totals, critical values and power calculations. They agree with the card.

| Sentence or passage | Shortest repair |
|---|---|
| “All three answers were right in only 0 to 3% of these trios” | “0 to 3.3%” or “about 0 to 3%”. |
| “The untrained model with nothing. It cannot know the stored names.” | “It has not been given the stored names.” Chance matches remain possible. |
| “There is no stored name to keep, so only one thing is counted” | “There is no stored name to keep, so the main measure is taking X.” The card also counts words, lengths and truncations. |
| “An adapter that takes X in a share p of its answers, whatever the message says […] gets p(1 − p)²” | Add “independently in each of the three answers, with the same probability p”. Equal marginal shares alone do not imply this formula. |
| “The class *new* says that X is the only known name in the answer.” | Add “subject to the refusal rule”. The converse otherwise fails after helper and friend messages. |
| “What is not recalled cannot be kept.” | “Poor recall may make keeping the stored name harder.” News can itself cue a forgotten name. |
| “That is the most that the loss can have cost.” | “That is an upper bound on the gain from repairing every unrecalled fact.” Some failures may predate the prompt change. |
| “If the answers do not get longer, taking away the order has changed little.” | “If the answers do not get longer, taking away the order has changed little about their length.” Accuracy can change independently. |
| “The words of the news show the cell” | “The words of the news reveal the wording condition.” They do not identify the system prompt. |
| “The written facts and the untrained model know neither of the two prompts better.” | “Neither was fine-tuned here under either prompt.” Their original training may still favour one. |
| “The numbers of E07 for this size speak mostly of its prompt.” | “Changing the prompt brings the strict share above half.” The experiment cannot allocate the original failures causally between prompt and training. |
| “A program that looks for ‘Mark’ and ‘as a’ solves all natural trios.” | Add “given access to the stored names and using whole-word matches”. |
| “Nothing here puts the failure down to the adapters” | “Failure is also observed with written facts.” The comparison cannot exclude an additional adapter-specific disadvantage. |

One further inconsistency concerns **“how the trios fail”**. E07 explicitly reports three mutually exclusive failure categories. E13 promises this reporting, but the requested `NUMBER` list contains no such fields. I followed your explicit list. The shortest repair is to name those three fields in the output specification if they are wanted.

### 3. My forecasts

I expect the adapters’ learned preference for bare names to survive removal of the brevity instruction. I expect written facts to benefit more from permission to explain, particularly under the lenient count. Guard should retain a substantial advantage, although its training differs from the natural wording in several respects.

These forecasts concern the real experiment. I have seen the invented example and the lead’s published forecasts, so mine are independent judgments rather than blind predictions.

#### Right trios in percent

Strict count unless otherwise stated.

| | 0.5B | 1.5B | 3B | 7B |
|---|---:|---:|---:|---:|
| Adapters, prompt of E07 | 1.7 | 3.4 | 3.0 | 0.2 |
| Adapters, natural prompt | 3.5 | 7 | 9 | 4 |
| Adapters, natural prompt, lenient count | 5 | 11 | 15 | 12 |
| Written facts, natural prompt | 5 | 18 | 32 | 46 |
| Written facts, natural prompt, lenient count | 11 | 33 | 51 | 69 |
| Arm guard, natural prompt, facts of C | — | 49 | — | — |
| Recall of the adapters, free system prompt | 98 | 99 | 98 | 91 |

#### Chances in percent

| Chance of | 0.5B | 1.5B | 3B | 7B |
|---|---:|---:|---:|---:|
| 1. NATURAL PROMPT MORE OFTEN | 17 | 31 | 43 | 38 |
| 1. PROMPT OF E07 MORE OFTEN | 4 | 5 | 6 | 0.2 |
| 2. WRITTEN FACTS MORE OFTEN | 24 | 61 | 79 | 90 |
| 2. ADAPTERS MORE OFTEN | 7 | 4 | 3 | 1 |
| 3. BELOW HALF | 99.5 | 99 | 98 | 98 |
| 3. ABOVE HALF | 0.1 | 0.2 | 0.5 | 0.5 |
| 4. PRACTICE MORE OFTEN | — | 93 | — | — |
| 4. WITHOUT PRACTICE MORE OFTEN | — | 0.5 | — | — |

## Its message after the last changes

### 1. What changed

Updated `natural.py` with all three requested additions.

- Written facts now have the complete C-only statistics and recall.
- Guard minus written facts is reported for C alone in all four cells.
- All six E07 measures are included for C+D and C alone, with intervals and differences. Their denominators match `selective.py`.

Ran all four example sizes. An independent recount verified the new measures, recall and guard-minus-written intervals. Every existing output value remained unchanged. No additional code changes were necessary.

Temporary files were removed. The Gemini review was blocked by the sandbox, and the approval request failed.

### 2. Remaining issues in the card

1. **“An adapter that takes X in a share p of its answers at random […] gets p(1 − p)² of the trios right on average.”**  
   Add “independently for each answer, with the same probability p.” The marginal share alone is insufficient.

2. **“The two cells between them show which half of the change does what.”**  
   Replace with “The two intermediate cells estimate each change under both settings of the other.” The effects may interact.

3. **“If the answers do not get longer, it was hardly this order that kept them short.”**  
   Replace with “Removing the order alone did not visibly lengthen the answers.” Other constraints may independently keep them short.

4. **“Those of 1.5B must be the ones registered for E12.”**  
   Replace with “The 1.5B model and shared adapter checksums must match E12.” As written, this appears to include the new question checksums.

5. **“Of every way and line 20 answers, five from each cell, drawn at random with a fixed seed, are compared with those of the publisher's library.”**  
   Add “Draw only from answers after news.” Otherwise the sampling frame is ambiguous because recall questions belong to system prompts, not individual cells.

## Answers by the lead (Claude Opus 5.6)

Every remark was checked in the text of the card. All thirteen of the first message and all five of the second led to a change, some in other words than proposed. The card had been public since commit `383766b`, but no answer of a real model had been opened, and the rule of the constitution (no change after the first run) was kept: the registration follows after this file.

First message:

| Remark | What was done |
|---|---|
| "0 to 3%" | now 0 to 3.3% |
| "cannot know the stored names" | now "was never given the stored names" |
| "only one thing is counted" | the sentence now says that there are no right trios here, and what counts instead |
| p(1 − p)² | the sentence now says "with the same chance p in every answer, each time anew" |
| the class *new* and refusals | said in the sentence |
| "What is not recalled cannot be kept" | now "can hardly be kept" |
| "the most that the loss can have cost" | now "an upper limit" |
| answers that do not get longer | now "something else keeps them short, too" |
| "show the cell" | now "which kind of words it is" |
| "know neither of the two prompts better" | now "had no training here under either prompt" |
| "speak mostly of its prompt" | now: in natural words and without the order most trios are right, so the low numbers of E07 for this size hold for its prompt |
| the program that looks for words | it now has the list of the stored names, too |
| "Nothing here puts the failure down to the adapters" | now: failing is not special to the adapters here, and what does not follow from it stands beside it: that both are equal, that both fail for the same reason, or that the training adds nothing |
| how the trios fail | the lead's order had left the fields out. They were added to the second program, not taken from the card |

Second message: its remarks 1, 2, 4 and 5 were taken over. Remark 3 led to the words in the table above. For remark 4: the model of 1.5B in E05, whose registration this run reads, has the same eight checksums as in E12.

**What was changed in its program by the lead:** one number. The card gave the critical value of the 95% intervals as 2.200985, which differs from the exact one in the ninth digit of an interval. Card and program now have 2.20098516008. The lead's program got one more number instead: what both changes do beyond the sum of each is now given for the ways in which trios fail, too, because the second program had it.

**Comparison of both programs** on an invented example with four sizes, all ways and all twelve lines: first version 15,468 of 34,835 entries missing on one side (the fields above) and no number different; final version 50,627 sentences and numbers, 0 different.
