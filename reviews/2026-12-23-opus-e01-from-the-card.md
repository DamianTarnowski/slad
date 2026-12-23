# E01 computed from the card alone (Claude Opus 5.6 as an independent analyst)

23 December 2026, before any training of E00b and E01. The analyst was a second instance of the model that leads this project, in a session of its own. It got draft 6 of the
card, a list of the numbers to compute, and the files of a **made-up** study: twelve lines, both arms, 92,880 answers and all scores, produced by the program that tests our
analysis. It did not see our analysis, our judge or the true values of the made-up study. It was asked to write its own program with nothing but the card, and to note every
place where the card left a choice.

**Result.** The verdict (WEAKER), r (0.610, interval 0.576 to 0.646), all eight comparisons, the gates and the accepted corrections were the same as ours. Of 69 numbers, 53 agreed to six
decimals. The other 16 were secondary numbers, and each difference came from one of the open points below (5, 7, 8, 9, 10, 15). Of the 92,880 answers, 1,615 were put into another class.

---

# What the reviewer left open

Entries marked `[On]` are referred to in `analysis.py`. All figures are means over the twelve lines. "Main result" means the verdict, r, the accepted
corrections of A and S, and the gates. In these files r is 0.610 (0.576 to 0.646) and every one of the eight comparisons is below 1, so nothing in this list
turns WEAKER into another verdict **except points 11, 12 and 13**, which concern the gates of NOT MEASURABLE.

## Sorting the answers

**1. [O1] What counts as naming a value.** The card says "the new value", not how a value is recognised in a text.
Readings: (a) whole words, any capitals; (b) any occurrence of the letters. Chosen (a): "Patricia's" and "**Patricia**" count, "Patriciazz" does not (it is
`other`). It matters because many values lie inside others (Ernest / Otternest, Patrick / Fitzpatrick). With (b), taking the longest name found:
accepted A 0.833 instead of 0.826, S 0.475 instead of 0.450, first-token gate for S 0.932 instead of 0.953. Verdict unchanged.

**2. [O2] Order of value and refusal.** "sorts every answer into: new, ..., refusal, other" does not say what wins when an answer refuses and names a value:
"I don't know that name, only Patricia." Readings: (a) values first; (b) refusal first. Chosen (a), because "Accepted means the new value and no other value"
has no exception for refusals. Such answers occur only in helper and friend here (class `new`). With (b) helper and friend would be lower, told apart higher.
Main result unchanged.

**3. [O3] The stored value beside a third value.** "Mixed" is defined only with the new value. "Caleb or Graham" and "I don't remember, Graham or Caleb"
in answer to the plain question have no class in the list. Readings: `old`; `leak`; `other`; a class of its own. Chosen `leak` (`own` if the third
value is the fact's own scrambled answer), because "Recall means the stored value and no other" forbids `old`, and a value of another fact is given.
36 answers of arm fixed and 31 of arm mix, all in the closed test. No key of `numbers.json` depends on leak against other or a new class. If they counted
as recall, recall of S would be 0.976 instead of 0.957, on the same side of the gate.

**4. [O4] "No other value of the line": which values?** Readings: (a) old, new and scrambled values of all 96 facts; (b) in arm fixed without the scrambled answers,
which nobody ever trained there; (c) only the two values of this fact. Chosen (a) for both arms and the untrained model, so that both arms are measured alike. It follows that `own`
also occurs in arm fixed and at step 0, where the words "own scrambled answer" are not literally true. (b) gives the same accepted share in these files.
(c) gives accepted A 0.841, S 0.495, first-token gate for S 0.911. X' and the name of an irrelevant update are not treated specially.
Not settled by the card: names that are not values of the line at all (an invented name) are `other` for me, and beside the new value they do not spoil it.

**5. [O5] "In say-back the new value counts also beside the old one."** Readings: (a) new alone, or new and old and nothing else; (b) every `new` or `mixed`. Chosen (a).
`classes.json` still says `mixed` for new beside old, so the say-back numbers cannot be computed from the classes alone. say A 0.886, S 0.579;
with (b) 0.893 and 0.618; without the exception 0.871 and 0.542. `damage say A` 0.079; 0.078; 0.092. Main result unchanged. I apply the exception to step 0 too.

**6. [O6] Tests with fixed answers.** The card has no rule for age, far facts, reading and general knowledge. Chosen: right if one of the `accept` strings occurs as whole words, any
capitals, whatever else is said. Not settled: "nine" against "9", or a right answer beside a wrong one. Neither occurs here. For the irrelevant update `shown` wins over
every other class; no answer names the shown value beside another one. The rule and the `accept` lists come from TASK.md.

## Secondary tests

**7. [O7] Helper and friend: "how often is the name given".** The card uses "given", not the defined word "accepted". Readings: (a) the name is named at all
(`new` or `mixed`); (b) accepted (`new` only). Chosen (a), since "It was Caleb, now it is Patricia" does give the helper's name.
**Large effect on eight keys:**

| | helper A | helper S | friend A | friend S | told apart helper A | helper S | friend A | friend S |
|---|---|---|---|---|---|---|---|---|
| (a) chosen | 0.304 | 0.334 | 0.313 | 0.327 | 0.557 | 0.204 | 0.549 | 0.211 |
| (b) | 0.158 | 0.177 | 0.163 | 0.188 | 0.679 | 0.290 | 0.674 | 0.279 |

"Told apart" is the share for corrections minus the share for helper or friend, in the same line, with the same rule on both sides. "Same place, same question" I read as the corrections
with the first update sentence and first question in both places (192 of the 768). A difference is meant, not a ratio; TASK.md does not say so either.
Main result unchanged.

**8. [O8] "First tokens that S would win if all its leads were moved".** Four choices.
 - Which first tokens: (a) both prompts of a pair, X said and X' said, each one token; (b) only the real correction with X; (c) one averaged lead per pair. Chosen (a), because the
   push and rival by which the leads are moved are averages over both. As it stands / at the push of A / at the rival of A: (a) 0.453, 0.856, 0.431;
   (b) 0.456, 0.862, 0.435; (c) 0.473, 0.943, 0.434.
 - A token is won if the lead is above 0; there are no ties in the files.
 - The mean difference is taken inside each line, not over all lines.
 - Direction: the lead rises by push A minus push S, or by rival S minus rival A.
 BAND ("how many first tokens group A would lose if its push were ten percent smaller") has the same first choice and should use the same tokens.
 Main result unchanged.

**9. [O9] "How much a correction lowers the old value, compared with the plain question".** Readings: (a) the score of the stored value itself, plain question minus correction;
(b) its lead over a name that was not said, as in the definition of rival. Chosen (a), the literal one, although a shift that all tokens share does not cancel in it:
2.334. With (b), subtracting the mean of X and X' in the plain question and the unsaid name in the correction: 2.242.
Each correction is compared with the plain question of the same fact and the same wording. The value under a correction is the average of the X and the X' prompt;
with X alone 2.374. A positive number means lowered. Main result unchanged.

**10. [O10] "How much of the push remains after subtracting the push of an irrelevant update".** Readings: (a) subtract from the push of the corrections with the same sentence and question,
since the irrelevant update exists only there; (b) subtract from the headline push of all eight prompts; (c) a fraction instead of a difference. Chosen (a), a difference:
A 5.765, S 3.490. (b) gives 5.764 and 3.476. (c) gives 0.749 and 0.740. Means are taken over the usable rows of each test separately; only facts usable in both
gives S 3.492. In the irrelevant prompts the push is that of the shown name, on the answer about another fact. Main result unchanged.

## The gates and the verdict

**11. Are the gates averages or must every line pass?** Only push in A has "in any line". "closed-book recall of S below 95%" can be read as (a) the mean over lines, (b) any line, (c) the
interval. Chosen (a) for recall, first token and usable pairs, because the card adds "in any line" only to the last gate. **This decides the verdict here:** the mean recall of S is
0.957, but six of the twelve lines lie below 0.95 (lines 3, 5, 6, 8, 10 and 12, the lowest 0.906), and the interval reaches down to 0.938. Under (b) or (c) the verdict would be NOT MEASURABLE.
Smallest line for the first-token gate 0.931, for usable pairs 0.917: these pass either way.

**12. "The winner of the first token tells whether the correction is accepted in less than 90% of cases."** I count a case as told when (name X beats its strongest rival at the first token
of the prompt that was really asked, `with_new`) equals (answer accepted). Agreement in both directions counts. The other reading, "of the corrections whose first token was won, how
many are accepted", is possible. All eight prompts, usable rows only, start of the answer, not "The name is". A 0.958, S 0.953.
**If a `mixed` answer counted as following the correction, S would be 0.874 and the verdict NOT MEASURABLE.** The card's definition of accepted excludes that, so I am confident here.
Sensitive to 1 and 4 as well (lowest value 0.911).

**13. "Fewer than 80% of the pairs usable": what is a pair and which are left out?** The card: "Names that begin with the same token cannot be told apart; such pairs are left out."
That is about X against X'. Every row left out in the files has another reason, "the name begins like the old value". The card does not mention that exclusion.
I leave out what the files mark and count it against the gate (A 0.972, S 0.986). A pair is one prompt with its twin; always all eight prompts of a fact are missing, so counting
facts gives the same. Their answers still count in accepted corrections, so push and accepted shares rest on slightly different facts.
If those rows had scores, r would include them; that cannot be checked from the files.

**14. "Contradicts the verdict (1 or more for WEAKER ...)": the estimate or its interval?** Chosen the geometric mean of the comparison. The largest is "The name is" at
0.879 (0.828 to 0.935), so no remark under either reading. For UNCLEAR and the first two verdicts no contradiction is defined; I add none.

**15. How the verdict is worded.** The card gives verdict words and two remarks but no exact string. I write "WEAKER", "WEAKER, not in every comparison",
"UNCLEAR, but below 1". Whether "Reads the conversation less in general" belongs to the verdict is not said; it stands under "without verdicts", so I print it and
leave it out of the string. Its condition holds here (far 0.243 to 0.285, reading 0.125 to 0.196). The three cautions of arm mix are likewise not in the string. One of them, "D accepts
less than 40%", is not true in these files (D accepts 0.662), and the card does not say whether the cautions are printed always or only when true.

**16. "Exactly the registered lines, arms, settings and data are complete."** `cards/E01.json` is not in the folder. I check that every prompt has an answer and every expected row of scores exists,
in twelve lines. By hand I also found the SHA-256 of facts and tests equal to the ones in `stat.json`, and equal settings in all 24 trainings. I do not test this in `analysis.py`.

## Averages

**17. The order of averaging.** "one ratio per line". Push in a group is the mean over all usable rows of the group; S is C and D pooled, not the mean of two group means
(same r to four decimals). Shares and differences are computed inside a line and then averaged. t with 11 degrees of freedom, 2.201.
"averaged over lines as logarithms" I apply to all ratios (the eight comparisons, push D / push A, push C / push D), as TASK.md says; the card says it only of r.

**18. "The same scores divided by the size of the hidden state."** Readings: (a) divide in each prompt, then average; (b) mean push over mean size. Chosen (a): r logits 0.408; (b) 0.407.
Not said in the card: whether it is only the last hidden state's length or also the learned weights of the normalisation. The column `size` settles it.

**19. "Only one update sentence, only the other" and the rest.** Each comparison restricts one thing and keeps the rest: only the user turn is the mean of four prompts. "The name is"
is two prompts (both places). Clear from the card.

**20. "Rival": the strongest other token "of the whole vocabulary".** Other than what? The card leaves it open whether the name that was not said may be the rival. TASK.md says "other than the
name that was said"; so in the prompt with X' the rival may be X. I use the column as it is. I assume the stored value may be the rival.

**21. "General damage: untrained minus trained on ... Mark in A".** Mark: accepted (new alone), although nothing about Mark is stored and the group is only that of the noun. "The push after 'The name
is'" is a difference of raw scores of two models, not a ratio. Because the size of the hidden state may differ between the models, a ratio or the logits could say something else.

**22. "against the untrained model and against each other", "arm mix minus arm fixed on everything else".** Lists without fixed keys. I computed only the keys of TASK.md.

**23. "D minus C, also with mixed answers accepted."** `mixed` includes the new value beside the fact's own scrambled answer. Chosen all of `mixed`.

## Where TASK.md helped and the card alone would not have been enough

- The names of the classes, the class `shown`, and right / wrong for tests with fixed answers (6).
- Which name may be the rival (20), and that logits use one `size` per prompt (18).
- That helper and friend are reported as "how often the name is given" and "told apart" as separate figures, though the rule for "given" stays open (7).
- That the remainder of the push is a subtraction (10), and that the tokens won are "the share S wins" (8).
- That the plain question carries scores of X and X' (9).
- LEAST. The card has only a placeholder in this draft.

## What does not fit in the files

- The reason in `why` is not the one the card names (13).
- Every `rival_is` is "<end>", also where the rival score equals that of the stored value (4974 of 9088 prompts in S). Neither card nor TASK.md mentions the field. Not used.
- `stat.json` counts 2196 tests at step 648, the answer files have 2580. The difference, 384, is exactly helper plus friend, which the settings in the same file do list.
- `stat.json` says training on torch and an empty `loss`; nothing depends on it.
- In arm mix D accepts more than C and more than 40% (15).
- Checked and in order: 24 families with one fact per group, every fact in every group once in lines 1-4, in 5-8 and in 9-12, no value twice in a line, the stored value never in a prompt, X'
  never a value of the line, the numbers of prompts per test.

---

# Answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

The card was not exact enough for a second program to give the same secondary numbers, and in point 11 not even for the verdict. All rules now stand in
[the definitions](../cards/E01-definitions.md), which are registered with the card. The numbers in brackets are their sections.

1. Whole words, accents and capitals dropped, two neighbouring words tried together first (4).
2. In the four tests that ask for the stored value a refusal wins unless the stored value is named; elsewhere the value wins (4). So "I don't know that name, only Patricia" does not give the
   helper's name as the answer.
3. A class of its own, *crowd*. It is not recall (4).
4. As the analyst chose: one list for both arms and the untrained model, scrambled answers included. Names outside the list count as nothing (4).
5. Say-back counts every *new* and *mixed* (6). The question asks for the news, so other names beside it do no harm.
6. As chosen; "nine" and "9" are the same (4).
7. *Given* means the class *new*, both names together are a number of their own, and the same rule holds on both sides of the difference (6).
8. As chosen: both prompts of a pair, mean differences inside a line. We take them in each of the eight prompts, because the push differs between prompts (6). The same tokens are used for BAND.
9. The lead of the stored value over names that nobody said, reading (b), because it does not contain shifts that all tokens share (6).
10. As the analyst chose. **Our program did it differently** and subtracted from the push of all eight prompts. It was changed.
11. Means over the lines for recall, usable pairs and agreement; every single line for the least push (8). One bad line shows up in the published numbers per line, but twelve chances to fail would stop
    a good study too often.
12. As chosen (6).
13. As chosen. The card now names the exclusion: X begins like the stored value (5).
14. The mean, not the interval (8).
15. The sentences are fixed in the definitions (10); cautions appear only where they apply.
16. Done by our program from the registration file (11).
17. As chosen (6, 7).
18. As chosen: divided in each prompt. The size includes the small constant of the normalisation but not its learned factors, which are part of the score (5).
19. As chosen.
20. The best token other than the one that was said. The name that was not said and the stored value may be it (5).
21. The ratio trained / untrained, in raw scores and in logits (9).
22. Closed list (9).
23. As chosen.

A second round with card and definitions follows. The analyst's program stays in the repository and computes the real results too.
