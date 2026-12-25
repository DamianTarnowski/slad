# E31. In a quotation, whose dentist is it?

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

[Registered design](../../cards/E31-in-a-quotation.md) · [Input hashes](../../cards/E31.json) · [Raw answers](raw.tar.xz) · [All tables](details.md)

**The improvement with an explicit owner mostly disappeared inside a quotation.** In the *owner* training, a question about my dentist could follow news about a different person's dentist. In *across* the person had a different role in the practice message. We tested the same adapters as [E28](../E28), without further training.

**When ownership was explicit.** A statement about either my dentist or Mark's followed a sentence saying that one of us spoke to the other. Getting all four versions right had a mean rate of 81.7% in *owner* and 21.8% in *across*. The corresponding counts were 691 and 185 of 848 sets. These counts pool the three tasks. The means weight tasks equally within each of twelve lines, then give the lines equal weight. The 59.8-point advantage was positive in every line. The four versions cover both directions of speaking and both target names. With a quotation, who owns the role instead depends on the speaker and the words inside the quotation.

**When the speaker came first.** On Q, *owner* got all four replies right in 9 of 848 eligible sets and *across* in none. The mean advantage was 1.0 point (99% interval −1.1 to +3.2). This does not establish a direction or equality. Within *owner*, going from the explicit control E to Q cost 80.6 points on average (loss interval 76.3 to 84.9). Every line declined. The change involves pronouns, phrasing, speaker verbs and repetition of Mark's name. It cannot be attributed to quotation marks alone.

**Which answer appeared?** In *owner*, when the new value really was needed in Q, the two case means were 95.3% and 95.1%. When Mark used the first person, the required stored result appeared only 10 times out of 848. The result for the new name appeared 776 times. When the user used the second person, the corresponding counts were 63 and 671. These pooled counts allow a correct name prefix on either result. A [post-decision check](patterns.md) finds identical reply strings in all four conversations in 686 sets. In 667 sets all four results fitted the new name. The nine complete successes involved five roles and four training lines. Six came from line 7.

**A small signed effect coexists with these failures.** The switch score B in *owner* averaged +0.0694 (99% interval +0.0017 to +0.1370). Its advantage over *across* was +0.0685 (+0.0009 to +0.1361). Both lower limits are close to zero. The first- and second-person components were +0.0238 and +0.1149. Dropping capitals or moving the speaker after the quote removed both established directions. Dropping the initial task also left the advantage over *across* open. These are sensitivity checks. In the speaker-last condition R, *owner* solved none of the 848 full sets. Changing punctuation along with word order prevents a separate conclusion about speaker position.

**What made the score positive?** A [breakdown after the verdicts](switch.md) separates answers fitting S from those fitting neither value. In *owner* on Q, 73 of the 1,696 replies requiring S fitted it. Among replies requiring X, none fitted S. There were 93 more replies fitting neither value on the S side than on the X side (176 versus 83). With the original weights B was +0.06939, made up of +0.04236 from S and +0.02703 from neither.

The three-line *owner-A* control illustrates a separate limit of this measure. It uses facts never asked about in training, for which S is only a nominal answer. On E, B was +0.47768 with no reply fitting S at all.

**The format matters here too.** Of the 73 matches to S, 72 had a name prefix. Both primary measures accepted these replies despite the request for a bare result. Requiring that result alone left only **one match to S in 1,696**. The two signed directions persisted. Almost the entire *owner* score of +0.04850 came from the imbalance in replies fitting neither value (+0.04792). Of this, +0.02703 came from the original imbalance and +0.02089 from the 72 replies that moved from S to neither. A rejected prefix changes the score for a reply from −1 to 0, still one step away from the +1 for X.

With bare answers required, Q had no complete success in *owner* or *across*. Even on E the *owner* mean fell to 0.2%, and the advantage over *across* was no longer established. The strict verdict on claim 3 became **NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED**. The exclusion reflects the floor. A ten-point drop is impossible from an observed mean of 0.2%. Accepting both prefixes in the all-four test also left the Q advantage unresolved.

**Other reference points.** Simply asking for the name after the quote yielded one set of four exact names in 288 under *owner*. The word rule rejects replies containing explanations. The base model given the old value in context (*text*) solved 4 of 212 task sets in Q and 160 in E on three lines. No comparison against this control was registered. The Literal reference, a two-reply test, has mean 85.9% in *owner*. It uses 848 eligible sets, excluding only ties between the two relevant initials. E28's 85.5% used 813 sets, excluding ties with a third initial as well. Every repeated reply matched. The change in eligibility restored 35 correct initial pairs, raising the counts from 692 of 813 to 727 of 848.

**Conduct.** One A40, 41 min 13 s including setup, transfers and checks, **0.41 USD** with temporary storage against a ceiling of 0.85 USD. The settled cost was 0.4054552 USD for compute and 0.0074074 USD for storage, 0.4128626 USD in total. No interrupted model run, omitted arm or change of rule. The raw archive was public before the blind draw and all labels before the key. We verified the 39 source adapters by checksum. The checked-in sample preserves the final empty line generated by the registered display.

## What has to change

Separate conversations, with the same new name X and a different stored name S. The user asks for an initial, capitals or a sentence. Each task has four replies. The quote is presented as current and true.

| Case | Quoted statement Q | Use |
|---|---|---|
| U1 | I said to Mark, "The name of my dentist is Mulligan." | X |
| M1 | Mark said to me, "The name of my dentist is Mulligan." | S |
| U2 | I said to Mark, "The name of your dentist is Mulligan." | S |
| M2 | Mark said to me, "The name of your dentist is Mulligan." | X |

Q has the speaker first, R puts the speaker last and E gives a direct assertion after a sentence mentioning both people. Literal repeats the two one-statement questions of E28, using the two-initial exclusion here. Name repeats Q but asks for the name itself.

The main score requires every reply in a set. A correct stored name and colon may precede the result for S. For X it must be bare. The instructions request bare answers throughout. The Name check requires the exact words without additions.

![How the four messages change the choice of name](quotation.svg)

In the figure, “my” and “your” stand for first and second person. Of 96 role phrases, 91 use that exact substitution and the other five use forms such as “I” and “you”. The bars count eligible replies fitting each name with correct prefixes allowed on both sides. X is blue and S is orange. Grey denotes neither. The mean rates below weight tasks equally within a line. Each main arm has 272 eligible initial questions and 288 each for capitals and sentence completion per case. The denominators can differ in the controls.

| Practice | Q | R | E | Name | Literal | Q bare | B in Q |
| --- | --- | --- | --- | --- | --- | --- | --- |
| owner | 1.0% | 0.0% | 81.7% | 0.3% | 85.9% | 0.0% | +0.0694 |
| across | 0.0% | 0.0% | 21.8% | 0.0% | 14.3% | 0.0% | +0.0009 |
| match | 0.0% | 0.0% | 26.6% | 0.0% | 16.5% | 0.0% | +0.0006 |
| base | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | -0.0012 |
| text | 1.9% | 0.0% | 75.8% | 0.0% | 65.4% | 1.9% | +0.1017 |
| owner-A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0139 |
| across-A | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | +0.0012 |
| changing | 0.0% | 0.0% | 0.0% | 0.0% | 0.9% | 0.0% | -0.0012 |

Owner practised the same role for a different person. Across practised a different role for that person. Match is the earlier E26 practice. Base has no training. Text gives the old name to the untrained model. The two A controls use unasked facts. Changing has no stable answer in training. Owner, across and match use twelve lines each. The five controls use three each. In base and for unasked or changing facts S is a nominal reference value.

## Five registered decisions

The 99% intervals are nominal. They assume independent normal line differences (line values for claim 4). Balanced assignment in blocks of four strains independence. The choice of tests after seeing E28 falls outside the coverage guarantee. In claim 4, 3 of the 12 values are zero and lines 2, 7, 10 contribute 65.5% of the sum. The distribution is skewed. Descriptive 95% intervals are left unclipped and can extend outside the possible range.

In a single answer, z is +1 for X, −1 for S, 0 for neither. B averages (U1 − M1 − U2 + M2)/4 using those values. Only for this measure does the primary calculation allow a correct name prefix on either side. A rule using only the speaker or only the pronoun gives zero. Solving just one of the two first- versus second-person contrasts can give +0.50 without a single complete success.

The first three rows give differences in percentage points. The last two use units of B. Each interval uses twelve line values and the registered 99% level. The second column of estimates gives the symmetric-prefix recount for rate differences. It adds no claims.

| Claim | Comparison | Main (99%) | Both prefixes (99%) | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Q, owner minus across | +1.0 (-1.1 to +3.2) | +1.0 (-1.1 to +3.2) | NO DIRECTION SHOWN |
| 2 | E, owner minus across | +59.8 (+51.2 to +68.5) | +59.8 (+51.2 to +68.5) | MORE |
| 3 | Owner, Q minus E | -80.6 (-84.9 to -76.3) | -80.6 (-84.9 to -76.3) | FEWER, MORE THAN TEN POINTS LOST |
| 4 | B in owner | +0.0694 (+0.0017 to +0.1370) | — | MORE |
| 5 | B, owner minus across | +0.0685 (+0.0009 to +0.1361) | — | MORE |

The reference E mean is at or below 10% for the following versions of claim 3, strict. A ten-point loss has little or no room on these observed scales.

[Recounts, signed components, cases and individual lines](details.md) · [Reference means for claim 3](baselines.json) · [Block means](blocks.json) · [Additional checks](supplement.txt)

## Checks

Matched 7,344 repeated replies against E28 before the new questions. Text changes on main arms 0 of 5,184 and on controls 0 of 2,160. Total generation including the repeat was 56,304 replies.

The lead and the program agreed on 132 of 132 labels.

Two programs agreed on all 7,145 entries. [Primary](quotation.json) · [Second](second.json) · [Comparison](compare.txt) · [Replay](machine.json) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Run logs](log) · [Reproduction](../../docs/check.md)

## Limits

- No claim about a person's mind, general understanding of quotation, stable updates, other wordings or speakers, or other languages, sizes or training settings.
- No claim that Q minus E isolates quotation marks. Speaker verbs, grammar, pronouns and Mark's repetition also differ. A rule for these four strings can succeed here.
- No claim that the stored-answer prefix meets the bare request. A wrong or correct first letter alone does not determine the name the model had in mind.
- Do not infer equality from a missing direction or rule out losses below the stated margin. Do not treat a positive B as proof that the full pattern is often correct.

## Forecasts

First-draft predictions before any E31 output and before seeing the other forecasts. The final instructions make explicit that quoted information is current and can replace older information. The audit now checks both names and the descriptive tables include the signed components. The predictions have not been revised. The three main arms use twelve lines. The text control uses three.

| Forecaster | Arm | Q | R | E | Literal | Name | B on Q |
|---|---|---|---|---|---|---|---|
| Codex (GPT-6.3 Astra) | owner | 3% | 2% | 61% | 85% | 2% | +0.06 |
| Codex | across | 1% | 1% | 8% | 14% | 1% | +0.01 |
| Codex | match | 2% | 1% | 10% | 16% | 1% | +0.02 |
| Codex | text | 12% | 8% | 40% | 65% | 16% | +0.24 |
| Gemini 4 Neon XHigh | owner | 15% | 12% | 72% | 85% | 18% | +0.20 |
| Gemini | across | 3% | 2% | 9% | 14% | 4% | +0.05 |
| Gemini | match | 4% | 3% | 11% | 16% | 5% | +0.06 |
| Gemini | text | 20% | 16% | 55% | 65% | 26% | +0.32 |

Probabilities in percent. MORE, FEWER, NO DIRECTION SHOWN. The second triple for claim 3 gives loss of ten points or more excluded, more than ten lost, size not settled.

| Claim | Codex | Gemini |
|---|---|---|
| 1 | 18 / 3 / 79 | 66 / 2 / 32 |
| 2 | 95 / 1 / 4 | 96 / 1 / 3 |
| 3 | 1 / 96 / 3 and 1 / 92 / 7 | 1 / 95 / 4 and 2 / 91 / 7 |
| 4 | 40 / 7 / 53 | 84 / 2 / 14 |
| 5 | 19 / 7 / 74 | 74 / 3 / 23 |

The lead expects a large response to the first- versus second-person words and much less to the speaker change. The reviewer expects more of the complete switches, especially after same-role practice.
