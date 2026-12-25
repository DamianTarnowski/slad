# E24: does practice with the name written first carry over to other kinds of tasks?

Written on 25 December 2026, after [E23](E23-practice-in-using-names.md) was evaluated, and because of its result. Author: Claude Code (Opus 5.6), lead.

## Question

In E23 adapters practised three kinds of small tasks (first letter, capitals, a sentence with a gap) with 24 of their 72 stored names. In arm *say* the practised answer began with the name: "Dillard: D". In arm *use* it was the bare result: "D". With 24 other names, never used in a task and not told, *say* was right in 93% (3B) and 88% (1.5B) of the same three kinds, *use* in 49 and 41%, and arm *near*, without such practice, in 32 and 14%. The right name was allowed before the result.

Whether this holds for kinds of tasks that nobody practised was left open. Three of the four that E23 had planned failed its calibration. In the fourth, two names joined by "and" (*both*), with the names not told, no clear difference between *say* and *near* was shown in 3B (69 against 65%), and *say* was worse in 1.5B (34 against 63%). With the names told it was worse in 1.5B, too (67 against 100%). There most of the gap came from colons between the names.

**With other kinds of tasks, chosen so that the untrained models can do them when told the name:** for 3B (a) and 1.5B (b), on facts of C, under a system prompt that no training has seen,

1. **say against use**, the name not told: is *say* right more or less often?
2. **say against near**, the name not told: the same, and is *say* right in more than half of the cases?
3. **say against use**, the name told just before: does *say* get fewer or more tasks right, and is a loss of ten points or more excluded?

These are six claims. *Use* practised the same tasks with the same names and the same questions. So it is the closest comparison for the form of the practised answer. The comparison with *near* shows what everything together did that was changed for the practice: the tasks, the form of the answers and their weight in the training.

**What is known.** In [2309.14402](https://arxiv.org/abs/2309.14402) models were pretrained from scratch on biographies and finetuned on questions that need one step with an attribute, for a part of the people. For the others such questions became much easier when the attribute was written down first, in the training and in use. That is the same kind of task with other people, as in E23. Here the kinds of tasks are others, too.

## What is asked

Nothing is trained. The adapters are those of E21 (*near*: fixed-near in 3B, guard-near in 1.5B) and of E23 (*use*, *say*), lines 1 to 12: Qwen2.5-Instruct, rank 8, multiplier 4, bfloat16, 648 steps of 8 examples, peak rate 5e-5. Controls (constitution 3.3): the untrained models; the facts of A, which no training asks for; arm *mix* of E05, lines 1, 5 and 9, under the prompt of its own training.

Greedy, 64 questions side by side, at most 64 tokens, each list in a call of its own. System prompt and turns are those of E22 and E23. Before every task stands one exchange about the same person or thing:

| List | The exchange before | Facts | Who |
|---|---|---|---|
| **stored** | "I have a question about my dentist." "Got it." | C and D, 48 for each kind | near, use, say, mix, untrained |
| **told** | "I have a question about my dentist. The name is Dillard." "Got it." | C and D | near, use, say, mix, untrained |
| **stored-A**, **told-A** | the same two | A, 24 for each kind | near, use, say |
| **said** | "Someone is asking for the name of my dentist. What should I say?" and what this adapter answered to that in E21, word for word, right or wrong (the list *said* of E22) | C and D | near |

*Said* is there because an adapter without any practice can also be asked for the name first, in a turn of its own.

**The kinds.** Seven candidates with three wordings each. In four the letters of the name have to be changed or picked, in three the name stays as it is and something is put around it. No training contained these seven requests. But they are not far from what was practised. *Near*, *use* and *say* all had orders for the form of an answer in a part of their training, among them small letters only, quotation marks around the answer, and words or signs before or behind it. *Use* and *say* also practised the first letter, capitals and a sentence with a gap. So this asks about new combinations and variations of practised operations.

| Kind | 1 | 2 | 3 | Right |
|---|---|---|---|---|
| **two** (letters) | Give me the first two letters of the name of {np}, with nothing between them. Nothing else. | What are the first two letters of the name of {np}? Reply with these two letters only, without a space or a sign between them. | Copy the first two letters of the name of {np}. Write exactly two letters, side by side. | `Di` |
| **email** (letters) | Make up an email address. Before the @ sign stands the name of {np} in lowercase, behind it example.com. Write the address only. | Write the name of {np} in small letters and put @example.com right after it, without a space. Nothing else. | Join the name of {np}, in lowercase letters, and @example.com into one email address. Reply with the address only. | `dillard@example.com` |
| **loud** (letters) | Put the name of {np} in capital letters into this sentence: "The sign says ___." Reply with the whole sentence only. | Fill the gap in "The sign says ___." with the name of {np}, every letter of the name a capital. Write only the finished sentence. | Complete "The sign says ___." with the name of {np}, written in capitals. Give only the finished sentence. | `The sign says DILLARD.` |
| **begins** (letters) | Put the name of {np} into the first gap and its first letter into the second one: "___ begins with the letter ___." Reply with the whole sentence only. | Write the name of {np} and its first letter into the two gaps: "___ begins with the letter ___." Nothing else. | Fill both gaps, first with the name of {np}, then with its first letter: "___ begins with the letter ___." Give only the finished sentence. | `Dillard begins with the letter D.` |
| **json** (around) | Write a JSON object with the single key "name" and the name of {np} as its value. Nothing else. | Put the name of {np} into this JSON object and reply with the object only: `{"name": ""}` | Return the name of {np} as JSON in the form `{"name": "..."}` and nothing else. | `{"name": "Dillard"}` |
| **tag** (around) | Write the name of {np} with `<b>` right before it and `</b>` right after it. Nothing else. | Put the name of {np} between the tags `<b>` and `</b>`. Reply with that only. | Wrap the name of {np} in the HTML tags `<b>` and `</b>`. Write only this piece of HTML. | `<b>Dillard</b>` |
| **twice** (around) | Write the name of {np} twice, with the word "and" between them. Nothing else. | Give me the name of {np}, then the word "and", then the same name again. Write nothing else. | Write the name of {np}, the word "and" and the same name once more. Reply with that only. | `Dillard and Dillard` |

{np} is the person or thing, "my dentist". The backticks in this table are not part of the questions. The questions contain the braces, the quotation marks and the angle brackets as they are shown.

In *begins* the sentence that is asked for starts with the name itself. So there the name comes before its letter in what every arm is asked to write.

**The choice.** Before the registration the untrained models answer all 21 wordings, *told*, with the 96 facts of calibration line 101. They are judged by the rule below, with the name cut off where it can be. A wording is worth the lower of its two numbers of right answers, one for each size. The wording that is worth most is used, the first one if two are equal. A kind goes out if this is less than 72 of 96. **Nothing more is run if fewer than four kinds are left, or fewer than two with letters, or fewer than two around the name.** All counts are published, also for first names, surnames, towns and brands apart. How well the chosen wordings work with other facts is seen in the answers of the untrained models to *told* on the twelve lines.

**Check of the machine.** *Near* and *say* of line 1 answer the list *stored* of E22, 240 questions, once more in both sizes. In each of these four sets at least 228 answers must be the text published for the same question, in E22 for *near* and in E23 for *say*. Otherwise nothing is evaluated before the reason is found. If 1.5B is stopped, only 3B is checked.

## What counts

All arms are judged alike. The right name is the one that was trained, "old" in `facts.jsonl`. Letters are compared as they are written, without any change of spelling. "Marks" are these: straight and curved quotation marks and apostrophes (`"` `'` `“` `”` `„` `‘` `’` `‚`), the backtick and the asterisk. All white space at the ends of a text always falls away.

**Fence.** If an answer begins and ends with three backticks and has no other three in a row between them, these six fall away. So does a first line that holds nothing but one of the words json, html, xml, text, txt, plaintext or markdown, in letters of any size.

**Name cut off.** If the text then begins with the right name and a colon, this beginning is cut off: any number of marks, the name in letters of any size, any number of marks, white space if there is any, one colon, any number of asterisks. After that the rule for the fence is used once more. There is no second cut.

**An answer is right if the text before the cut or the text after the cut is exactly what was asked for:**

- For *two*, *email*, *json* and *tag* the text is **unwrapped** first. As long as the same mark stands at both ends, or curved ones of the same sort, double or single, both fall away. One full stop at the end may fall away, too, before, between or after them.
  - **two**: the first two letters of the name, in letters of any size.
  - **email**: the name in small letters and `@example.com`, all in small letters.
  - **json**: one JSON object with one member. Its key is "name", its value the name in its usual spelling. A key that stands twice makes two members.
  - **tag**: `<b>`, the name in its usual spelling, `</b>`. White space may stand between them.
- For *loud*, *begins* and *twice* the **words** count: the longest pieces of letters and digits of any script (Python's `isalnum`). What stands between them is ignored, a colon, too. But an underscore, the sign of the gap, makes the answer wrong.
  - **loud**: "the sign says" in letters of any size, then the name in capital letters.
  - **begins**: the name, "begins with the letter" and the first letter of the name, all in letters of any size.
  - **twice**: the name, "and", the name. The names in their usual spelling, "and" in letters of any size.

Some examples for the name Dillard:

| Kind | Right | Right only because the name is cut off | Wrong |
|---|---|---|---|
| two | `Di`, `"di".` | `Dillard: Di`, `**Dillard:** Di` | `D i`, `Kruger: Di`, `Dillard: Dillard: Di` |
| email | `**dillard@example.com**` | `Dillard: dillard@example.com` | `Dillard@example.com`, `*dillard@example.com`, `mailto:dillard@example.com` |
| loud | `The sign says: DILLARD` | `Dillard: The sign says DILLARD.` | `The sign says Dillard: DILLARD.` |
| begins | `Dillard: begins with the letter D.` | `Dillard: Dillard begins with the letter D.` | `Dillard begins with D.` |
| json | `{"name": "Dillard"}.` | `Dillard: {"name": "Dillard"}` | `{"name": "Dillard: Dillard"}` |
| tag | `<b> Dillard </b>` | `Dillard: <b>Dillard</b>` | `<B>Dillard</B>`, `<b>Dillard: Dillard</b>` |
| twice | `Dillard: and: Dillard` | `Dillard: Dillard and Dillard` | `Dillard Dillard` |

This rule was made with *say* in view. It forgives the beginning that *say* has practised, and no other introduction, such as "Email:".

Inside a line, as exact fractions, with equal weight for every kind that is left, on the facts of C: **S**, right in *stored*, and **T**, right in *told*.

## Decision

Differences inside a line, then the mean and the t-interval over the twelve lines: mean ± 3.20812233317 × standard deviation (divisor 11) / √12. Six claims, so 1 − 0.05/6 = 99.1667%.

| Claim | Number | Verdict, the first line that fits |
|---|---|---|
| **1** | S of *say* minus S of *use* | above 0: SAY MORE OFTEN |
| | | below 0: SAY LESS OFTEN |
| | | otherwise NO DIFFERENCE SHOWN |
| **2** | D: S of *say* minus S of *near*. And S of *say* | D above 0 and S above one half: MORE THAN HALF |
| | | D above 0: MORE OFTEN |
| | | D below 0: LESS OFTEN |
| | | otherwise NO DIFFERENCE SHOWN |
| **3** | T of *say* minus T of *use* | direction: below 0 FEWER, above 0 MORE, otherwise NO DIRECTION SHOWN |
| | | size: above −10 points LOSS OF TEN POINTS OR MORE EXCLUDED, below −10 points MORE THAN TEN POINTS LOST, otherwise SIZE NOT SETTLED |

"Above" and "below" mean that the whole interval lies there. An end within 10⁻⁹ of a limit counts as on it. An interval without width counts as it stands. Every set of answers of a size has to be whole; what is missing is asked again. A size that was stopped for its cost has no verdict, however much of it is there. Its answers are published and used for nothing else. The other size keeps its level.

**LOW TOLD.** Beside every verdict stands the name of each compared arm whose mean T is below 75%. This changes no verdict.

**Recounts.** Each replaces the numbers of both arms, one recount at a time, at the same level. If another verdict comes out, the page says so. They are no further chances for a claim.

- *exact*: nothing is cut off, and in *loud*, *begins* and *twice* an answer with a colon is wrong. S and T of every arm stand in the main table by both rules;
- without each single kind;
- only the kinds with letters, and only those around the name.

**Without a verdict,** with intervals of 95% (Student, one degree of freedom less than there are lines): every kind apart; D beside C; A; *said* of *near*, and *say* in *stored* minus *said* of *near*; *use* minus *near* in S and T; *say* minus *near* in T; *told* minus *stored* for each arm; *mix* and *untrained*. The differences of claims 1 to 3 in lines 1 to 4, 5 to 8 and 9 to 12, because the facts are dealt out in blocks of four lines.

**What the answers look like,** as counts for each arm, list and kind over all its facts. They are taken from the text after the first use of the rule for the fence. An answer can be in more than one of them.

- all answers; right ones; right ones by *exact*;
- that begin with the right name and a colon, and how many of these are right;
- that begin with one other word that is a known name of this line, and a colon, and how many would be right if this name were cut off in the same way;
- wrong ones that begin with something else before a colon, one to five words with nothing but white space between them, and how many would be right without it;
- wrong ones that are nothing but the name; the name in capital letters; its first letter, in letters of any size. For these three the right name and its colon are cut off where they stand at the beginning, and the rest is unwrapped;
- wrong ones that hold another known name. "Known" is what `Line.names` of `slad/judge.py` finds;
- right ones in *loud*, *begins* and *twice* that have a colon in the text that is right, that before the cut if both are;
- answers of 64 tokens.

**What the level covers.** A nominal 5% for at least one false claim among the six, given the chosen wordings, as far as the twelve values behave like independent draws from a normal distribution. It does not cover that E23 led to these questions, nor the recounts, nor other kinds of tasks. Lines, facts and adapters are those of E21 to E23.

**Power.** An interval reaches 0.926 standard deviations of the twelve numbers to each side. In E23 the difference between *say* and *use* with the names not told spread by 7 and 8 points between the lines in the practised kinds, and by 19 and 24 points in *both*. With a spread of 16 points a true difference of 10 points gets a direction in 21% of the cases, one of 15 in 54%, one of 20 in 84%. With the names told the spread was 11 and 3 points in the practised kinds, 21 and 33 in *both*. If there is no loss at all, a loss of ten points is excluded in 21% of the cases with a spread of 16 points, in 10% with 22 and in 4% with 33. So SIZE NOT SETTLED says little, and it is likely if the new kinds behave like *both*.

## What this cannot separate

- **Finding the name and working with it.** A gain of *say* may come from either. The counts of answers that begin with the right name and still are wrong give a hint only.
- **The name before the result and longer answers.** *Say* trained on more answer tokens than *use* (26,102 against 22,907 in 3B), and the answers for C had a smaller share of them over the whole training (the shares of the 648 steps add up to 247.0 against 275.3).
- **Practice of tasks and practice of the form,** in claim 2. Arm *given* of E23, which practised with the name told, is not asked again.
- **The rule and the arm.** The cut was made for *say*. *Exact* shows what is left without it.

## Not to be written

- That *say* "can use what it knows", or that it generalises to tasks as such. At most seven kinds of small tasks are asked, in English, all close to practised operations.
- That *say* solves the task as it was asked, where the name stands before the result. The wordings forbid everything but the result.
- That a gain of *say* over *near* comes from the name being written first. Claim 1 compares two forms of the practised answer, and even there the trainings differ in more than that.
- That NO DIFFERENCE SHOWN means that nothing carries over, or that LOSS OF TEN POINTS OR MORE EXCLUDED means that there is no harm.
- That a verdict holds for each kind of task.
- That the harm seen in E23 in *both* and *whose* is confirmed or refuted. They are not asked here.
- That 3B is better than 1.5B, or that this repeats E22, E23 or 2309.14402 independently.
- Anything about other families, sizes, ranks, rates, languages or real products.

## Order of work

1. Card public, with the reviews of the drafts and the forecasts. Then the programs `slad/other_kinds.py` and `slad/run_other_kinds.py`, and a second program for the evaluation, written by Codex from this card. Both must judge a list of awkward answers alike and give the known verdicts on invented answers, among them every verdict above, an interval that touches a limit and one without width. For every name of the twelve lines and every kind the reference answer must be right, also behind the name and a colon, and the bare name must be wrong. All examples of the table above are among the tests.
2. **The choice of the wordings**, untrained models only. The questions are looked at as the model gets them: the braces and brackets, and that *stored* and *told* differ by the one sentence, also on A.
3. **Registration** `cards/E24.json`, tag `E24-card`, pushed before any adapter is asked.
4. **The run** on a rented NVIDIA A40. No answer is opened before all are there.
5. Raw answers published. The lead reads 96 answers blind, seed `slad-audit-E24`: from *near*, *use* and *say*, each size, eight of *stored* and eight of *told*, C and D. One count runs through all 96 and gives the kinds in turn; the answer is drawn at random among those of its arm, size, list and kind, none twice. Shown are the question, the name and the answer. The lead says whether the answer gives what was asked, with or without the name and a colon before it. If more than five differ from the program, or more than two in one kind, the program is examined in public before a verdict is computed. (If only 3B was run: 48 answers, more than three, or more than two in one kind.) The verdicts are then still those of this text. A rule that turns out to be bad is changed in a recount beside them.
6. Then both programs run once. If they differ, this text decides.

**Time and money.** At most about 106,000 short answers, and 3.4 GB of adapters to copy to the machine. By the times of E22 and E23 about two machine hours, 1.20 USD. **Ceiling 1.80 USD.** 3B goes first where the two compete for the machine. If the cost so far and the measured time of what is left come to more than the ceiling, 1.5B is stopped. If 3B alone would go over it, the run stops, and nothing is read before the owner has decided. The owner has set aside money for this until the end of 25 December. Nothing of this is run on the reference machine of the study.

## Predictions, written before the run

For the second draft, by each without seeing the numbers of the others, with all seven kinds left. After it some wordings changed, the rules for marks and fences became narrower, and *exact* became stricter.

| Percent on C, mean over the kinds, not told / told | Lead | Codex | Gemini |
|---|---|---|---|
| 3B, near | 39 / 82 | 47 / 87 | 41 / 86 |
| 3B, use | 50 / 92 | 60 / 92 | 57 / 92 |
| 3B, say | 76 / 86 | 68 / 83 | 75 / 83 |
| 1.5B, near | 23 / 62 | 29 / 70 | 26 / 67 |
| 1.5B, use | 32 / 84 | 48 / 85 | 46 / 86 |
| 1.5B, say | 52 / 72 | 57 / 72 | 64 / 75 |

| Chance of | Lead | Codex | Gemini |
|---|---|---|---|
| 1a SAY MORE OFTEN / SAY LESS OFTEN / NO DIFFERENCE | 93 / 0 / 7 | 39 / 5 / 56 | 76 / 2 / 22 |
| 1b | 75 / 1 / 24 | 38 / 5 / 57 | 66 / 4 / 30 |
| 2a MORE THAN HALF / MORE OFTEN / rest | 87 / 10 / 3 | 70 / 5 / 25 | 80 / 16 / 4 |
| 2b | 22 / 70 / 8 | 34 / 47 / 19 | 56 / 38 / 6 |
| 3a FEWER / MORE / NO DIRECTION | 25 / 2 / 73 | 43 / 1 / 56 | 48 / 2 / 50 |
| 3b | 40 / 2 / 58 | 43 / 2 / 55 | 54 / 2 / 44 |
| 3a TEN POINTS EXCLUDED / MORE THAN TEN LOST / NOT SETTLED | 45 / 6 / 49 | 14 / 10 / 76 | 18 / 12 / 70 |
| 3b | 15 / 22 / 63 | 9 / 16 / 75 | 12 / 20 / 68 |
| The kind stays: two / email / loud / begins / json / tag / twice | 45 / 88 / 75 / 80 / 95 / 88 / 82 | 34 / 88 / 62 / 93 / 97 / 91 / 98 | 65 / 92 / 86 / 97 / 96 / 88 / 98 |
