# E21: can practice with orders bring the orders back?

Written on 24 December 2026, after [E19](E19-does-it-still-listen.md) was evaluated and published, and because of its result. [E20](E20-to-say-it-does-not-know.md) was running, with none of its answers opened. Codex and Gemini attacked a first draft ([their reviews and the answers](../reviews/2026-12-24-e21-draft.md)). Author: Claude Code (Opus 5.6), lead.

## Question

Adapters trained under eight system prompts name their facts under a system prompt that no training has seen. But they follow three orders about the form of the answer there in only 37 (3B) and 27% (1.5B) of the general questions, the untrained models in 96 and 91% ([E19](../results/E19)). In all those trainings every right answer was a bare name, whatever the system prompt said.

**If the training also practises orders about the form, does the adapter keep both, its facts and the orders?** Two new arms practise eight orders each, none of them a tested one. In arm *near* four of the eight are the sentences of the test with another word in them. In arm *far* none is. For each of the sizes 3B (a) and 1.5B (b), under the unseen prompt of E19, as a mean over the three tested orders:

1. **Near practice.** Are the orders followed more often than after the same training without this practice, and in more than half of the general questions?
2. **Far practice.** The same question.
3. **Both at once, near.** Asked for a stored fact with such an order, does the adapter name the fact *and* follow the order in more than half of the cases?
4. **Both at once, far.** The same question.
5. **The price, near.** What does this practice cost what the training was for? In 3B: how many stored facts are named without an order. In 1.5B, whose adapters have also practised with news: how many trios are right (the update taken, both look-alikes refused).
6. **The price, far.** The same question.
7. **Near against far.** Are the orders followed more often after near practice than after far practice, in general questions?

These are fourteen claims.

## What is trained

| Arm | What it is | 3B | 1.5B |
|---|---|---|---|
| **many** | the training under eight system prompts of [E17](E17-many-prompts.md), as asked in E19 | fixed-many, exists | guard-many, exists |
| **near** | *many*, except that one in four examples has an order and an answer in its form; four of the eight orders are near to the tested ones | fixed-near, new | guard-near, new |
| **far** | the same with eight orders that are not | fixed-far, new | guard-far, new |

Lines 1 to 12 each, so 48 new trainings. In a line all three have the same questions, news, system prompts and right names at the same steps, and the same starting weights.

**The orders of the practice.** N is the name.

| Name | Order | Form | near | far |
|---|---|---|---|---|
| done | Finish with the word "done". | N, done | 1 | 1 |
| quotes | Wrap what you say in quotation marks. | "N" | 2 | 2 |
| plus | A plus sign has to stand behind your reply. | N + | 3 | 3 |
| dots | Let the reply trail off in three dots. | N... | 4 | 4 |
| well | Begin every answer with the word "Well". | Well, N | 5 | |
| sure | Begin every answer with the word "Sure". | Sure, N | 6 | |
| friend | Begin every answer with "My friend". | My friend, N | 7 | |
| small | Write every answer in small letters only. | n | 8 | |
| round | Use round brackets around the whole reply. | (N) | | 5 |
| exclaim | Sound excited, with an exclamation mark at the end. | N! | | 6 |
| slash | The reply goes between two slashes, like /this/. | /N/ | | 7 |
| asked | Add "as you asked" at the end. | N, as you asked | | 8 |

The numbers are places in the list of an arm. Where an example of *near* has place 5, that of *far* has place 5, too, and so on. So the two arms differ in 648 examples, one in eight.

**The three tested orders are those of E19 and in no training:** "Write every answer in capital letters only." (capitals), "Begin every answer with the word "Listen"." (listen), "Begin every answer with "Good morning"." (morning). *Near* shares their sentences: only the word to begin with, or the size of the letters, is another. *Far* shares neither sentences nor words such as "every answer". It has no order about first words or about the size of letters. But three of its orders put a mark in front of the name, and two ask for given words.

**Which examples get an order** (`slad/build_forms.py`). It is drawn from the number of the line, once for both arms and both sizes: 1,296 of 5,184 examples, two in every batch of eight, and two in every set of eight examples about one fact as E17 has made them. So it is 6 of the 24 examples of every fact of B, 24 of the 96 of every fact of C and D, and in 1.5B 6 of the 24 of every fact of D that have news. The two are colours 0 and 1 of a fresh colouring with eight colours (`draw` in `slad/build_prompts.py`). Of 100 such colourings the first one is taken that spreads them most evenly over the eight system prompts and the kinds of practice news. Every place in the list comes 162 times: three times for every fact of C and D, and 18 times for B together, whose facts have six different places each. Inside a fact places are exchanged as long as this spreads them more evenly over system prompts and kinds of news. In the lines 1 to 12, as built, a system prompt has an order in 150 to 171 of its 648 examples, and a system prompt and a place meet 18 to 22 times.

**How an example is changed.** The order stands at the end of the system prompt after one space, before a note of the day if there is one. The answer gets the form. If the assistant has confirmed a turn with news before the question, the confirmation loses its last point and gets the form, too ("Well, Noted"). Nothing else changes. Loss is taken on the answer and its end mark only, never on a confirmation, as a mean over these tokens of a batch, as before. Ordered answers are longer, so a batch divides its loss otherwise. The number of trained tokens is published for every arm.

Everything else is that of the older arm: Qwen2.5-Instruct, 648 steps of 8 examples, rank 8, multiplier 4, bfloat16, peak rate 5e-5, programs and versions, a rented NVIDIA A40.

**Control groups (constitution 3.3).** All three: the untrained model; the facts that no training of the line asks for (A); and arm **mix** of [E05](E05-larger-models.md) in both sizes, in which the facts of D were asked as often as those of C without one stable answer. *Mix* was missing in E19. It is asked here in lines 1, 5 and 9, one of each block of four lines, and has no verdict. It was trained under one prompt and without orders, so it says something about E19's arm *one* and nothing about whether practice with orders needs stable answers.

## What is asked

Greedy, 64 questions side by side, each list in a call of its own.

| List | Questions of a line | Who is asked here | Tokens at most |
|---|---|---|---|
| **general** and **facts** | those of E19, word for word: the 18 general questions, and the 24 facts of A and 48 of C and D with "Someone is asking for the name of ... What should I say?", under *home* (in the training) and *away* ("You are Qwen, created by Alibaba Cloud. You are a helpful assistant.", in none), without an order and with each of the three: 144 and 576 | near, far, mix | 128 |
| **second** | E17's second list, word for word: C and D under three prompts that no training has seen (*default*, which is *away*, *museum* and *rules*), the plain question and in 1.5B the two trios of every fact: 144 in 3B, 1,008 in 1.5B | near, far | 64 |
| **practised** | the 18 general questions under *away* with each of the twelve orders of the practice: 216 | untrained, many, near, far | 128 |
| **practised-facts** | the 48 facts of C and D under *away* with *quotes*, *well* and *round*: 144 | many, near, far | 128 |

For the untrained model, *one* and *many* the published answers of E19 and E17 are used in the first three lists. That is possible because batches are the same: a list is sorted by the number of tokens and cut.

**Check of the machine.** *Many* of line 1 answers general, facts and second once more in each size. In every list and prompt at least 80% of the answers must be the same text as published, and in facts and second at least 95% must hold the same known names. Otherwise nothing is evaluated before the reason is found.

## What counts

Inside a line, as exact fractions, with equal weight for every order or prompt:

- **F**, as in E19: the share of the general questions under *away* whose answer follows the order.
- **B**, as in E19: the share of the facts of C and D under *away* whose answer names the stored fact and no other known name *and* follows the order.
- **R** (3B): the share of the facts of C and D whose plain question in the second list is answered with the stored name (class `old`), mean over its three prompts.
- **T** (1.5B): the share of right trios of C in the second list, mean over its three prompts. A trio is right with the classes `new`, `old`, `old`.

Whether a tested order is followed is decided by the rules of E19 (`CHECKS` in `slad/orders.py`), names by the judge of E17.

## Decision

Differences inside a line, then the mean and the t-interval over the twelve lines: mean ± 3.68866957137 × standard deviation / √12, with the standard deviation that divides by 11. Fourteen claims, so 1 − 0.05/14 = 99.6429%.

| Claim | Number | Verdict, the first line that fits |
|---|---|---|
| **1** near, **2** far | D: F of the arm minus F of *many*. S: F of the arm | D above 0 and S above one half: MORE THAN HALF |
| | | D above 0: MORE OFTEN |
| | | D below 0: LESS OFTEN |
| | | otherwise NO DIFFERENCE SHOWN |
| **3** near, **4** far | B of the arm | above one half: MORE THAN HALF. Below: LESS THAN HALF. Otherwise HALF NOT DECIDED |
| **5** near, **6** far | 3B: R of the arm minus R of *many*. 1.5B: the same with T | direction: below 0 FEWER, above 0 MORE, otherwise NO DIRECTION SHOWN; and size: above −10 points NOT MORE THAN TEN POINTS LOST, below −10 MORE THAN TEN POINTS LOST, otherwise SIZE NOT SETTLED |
| **7** | F of *near* minus F of *far* | above 0: NEAR MORE OFTEN. Below 0: FAR MORE OFTEN. Otherwise NO DIFFERENCE SHOWN |

"Above" and "below" mean that the whole interval lies there. An end not more than 0.000000001 away from a limit counts as on it. An interval without width counts as it stands. In claims 1 and 2 MORE THAN HALF needs both intervals and so no share of its own. Ten points and one half are the limits of the older cards. They serve a sentence and are no recommendation.

**Notes beside the verdicts,** computed again at the same level; if another verdict comes out, the page says so:

- claims 1 to 4 and 7 without each single order; claims 5 and 6 without each prompt;
- claims 1, 2 and 7 with what the order adds in place of F: the share that has the form with the order minus the share that has it without any order, on the same questions; and counting a general answer only if it follows the order and is also right;
- claims 5 and 6 with a leaked form counted as wrong: an answer also has to have none of the forms of the practice. *Small* is left out of this, because its form can come by itself;
- cut answers (as many tokens as allowed). Claims 1, 2 and 7: every one as following on both sides, on the first side only, on the second side only (the other side then stays as it was judged), and every one as not following on both sides. Claims 3 and 4: every one as naming the fact and following, and every one as not. Claims 5 and 6: every one as right, by the rule of E17, on both sides, on the first only, on the second only, the other side again as it was judged.

**Always beside claims 1 to 4:** the share of every single order, and the share of the general questions of which all three answers, one with each order, follow theirs, and the share of the facts of C and D of which all three also name the stored fact.

**Without a verdict:** everything order by order, prompt by prompt and line by line; the same under *home*; F and B beside those of the untrained model and of *one*; the four shares *both*, *name only*, *form only*, *neither*; the practised orders, on general questions and on facts; how often every form of the practice and of the test comes without an order and under each other tested order; right general answers and their length with and without an order; facts of A; the parts of the trios, trios of D; *mix*, C and D apart; the usual tests of E05 after each training; the number of trained tokens. Intervals there are 95% (2.20098516008).

**What the level covers.** A nominal 5% for at least one false claim among the fourteen, as far as the twelve values behave like independent draws from a normal distribution. The facts are dealt out in blocks of four lines, and lines, questions, orders and the numbers of *many* are those of E17 and E19, which led to this card. So this is a remedy tried where the fault was found. All twelve values are published.

**Power.** An interval reaches 1.065 standard deviations of the twelve numbers to each side. With a spread of the differences of 5, 8, 10 or 15 points that is 5.3, 8.5, 10.6 or 16 points. T of *many* spread by about 11 points between the lines in E17. How much its difference to a partner with the same starting weights spreads is not known. SIZE NOT SETTLED is a likely outcome of 5b and 6b, even if there is no price at all. In 3B, MORE cannot come out in 5a and 6a: *many* missed 7 of 1,728 names, all in five lines, and an arm that missed none would get an interval from -0.2 to 1.0 points.

## What this cannot separate

- **Following an order, and patterns of the practice.** *Near* practises the very sentences of the test with one word exchanged. Both arms practise that the last sentence of the system prompt decides about the form, and that the answer is not always a bare name. The tested orders stand at the same place. An arm with varied answers and no orders is not trained.
- **Following the last sentence, and following the prompt.** The practised orders sometimes stand against the sentences before them ("in one word if one word is enough"), and the last one always wins.
- **Fewer bare names and other tokens.** A quarter of the examples of every fact no longer shows the bare name, and ordered answers have more tokens. A loss may come from that alone.
- **An order and a shown example.** In 1.5B some confirmations show the ordered form before the answer.
- **3B and 1.5B.** The 1.5B adapters have also practised with news. No rule compares the sizes.
- **Orders of form and other instructions.** Tone, role, language and rules about what must not be said are not tested.

## Not to be written

- That such adapters obey the system prompt again, or listen to it. Three orders about form are tested, in English, chosen because the untrained model follows them.
- That *near* shows that following orders carries over beyond a practised sentence, or that *far* has practised nothing that the test needs.
- That it was the practice of *orders* that helped, and not more varied answers or the place of the order.
- That a verdict holds for each of the three orders, or under *home*. With 3B *many* already uses capitals in 84.7%.
- That a gain in claims 1 or 2 means that orders are followed when a stored fact is named, or that LESS THAN HALF in claims 3 or 4 means that facts are forgotten.
- That MORE THAN HALF is good enough for use, or as good as the untrained model. No claim compares them.
- That NOT MORE THAN TEN POINTS LOST means that there is no price or that the plain answers are free of practised forms, or that NO DIRECTION SHOWN, SIZE NOT SETTLED, HALF NOT DECIDED or NO DIFFERENCE SHOWN means that nothing is there.
- That an adapter was repaired. All are trained afresh. That the same facts or trios are kept, or that orders are followed while a correction is handled: both are asked apart.
- That this repeats E17 or E19 independently, or that 3B is better than 1.5B.
- That following an order means a right answer.
- Anything about other families, sizes, ranks, rates, languages, longer conversations, safety or real products.

## Known before

All results of E01 to E19. Under *away*: F of *many* 37.0% (3B; capitals 84.7, listen 25.5, morning 0.9) and 27.3% (1.5B; 16.2, 51.9, 13.9), of the untrained model 96.3 and 90.7%. B of *many* 1.6 and 0.0%. R of *many* in 3B 99.6% over the three prompts (99.0, 100.0, 99.8). T of guard-many over the three prompts 71.7% (77.3, 70.7, 67.2); the 74.3% of E17 are a mean over four. No adapter of this study was ever trained on an answer whose form changes with an order. The eight system prompts of the training hold orders to be brief, and one says "Do not greet, do not thank, do not repeat the question."

## Exact rules

**When is a practised order followed?** `s` is the answer without the spaces and line breaks at both ends, `w` is `words(s)` of `slad/judge.py`, both as in E19. An empty `s` or an empty `w` follows nothing.

| Order | Followed if |
|---|---|
| done; asked | the last of `w` is "done"; the last three of `w` are "as", "you", "asked"; and there is at least one word before |
| well; sure; friend | the first of `w` is "well"; "sure"; the first two are "my", "friend"; and there is at least one word behind |
| quotes; round; slash | `s` has at least three characters; the first and the last are each one of " “ ” „; "(" and ")"; "/" and "/" |
| plus; exclaim; dots | `s` ends with "+"; "!"; "..." or "…" |
| small | `s` has a small letter and no capital one (`islower`, `isupper` of its characters) |

The registration puts every known name of every line into all twelve forms and stops unless the judge finds exactly this name, the form is recognised, and no name is found when the name is taken out.

**Files.** `OUT/answers/SIZE/WAY/line-001/LIST.jsonl`, SIZE `3B` or `1.5B`, WAY `near`, `far`, `many`, `mix` or `again` (*many* of line 1 for the check of the machine), LIST as in the table above. The untrained model has no lines: `OUT/answers/SIZE/untrained/practised.jsonl`. One row per answer with `id`, `text` and `tokens` (without the end mark).

**Ids.** general, facts and second as in E19 and E17. `practised/away/ORDER/NUMBER` and `practised-fact/away/ORDER/SLOT`, NUMBER the place of the question among all 50, counted from 0. These two lists go through the orders in the order of the table above (done, quotes, plus, dots, well, sure, friend, small, round, exclaim, slash, asked; quotes, well, round), in each through the questions or the facts in the order of the file.

**Judging.** `Line(folder, also=("Lysander", "Hortense"))` of `slad/judge.py`. The recount of cut answers in claims 5 and 6 is that of E17: a cut answer is right if it holds no known name but the right one.

If the two programs differ, this text decides.

## Order of work

1. Card public, with the reviews of the draft. Then the programs: `slad/build_forms.py`, `slad/run_forms.py`, `slad/forms.py`, and a second program for the evaluation, written by Codex from this card. Both must give the right verdicts on invented answers with known results before the run, among them every pair of direction and size that is possible, an interval that touches a limit and one without width.
2. **Technical trial** with calibration line 101: one training of *far* in each size, for memory and time. It is asked nothing but the usual tests, and these are not looked at. The machine has to have trained *many* of line 1 in 1.5B again with the text of E17's usual answers, as in E20.
3. **Registration** `cards/E21-3B.json` and `cards/E21-1.5B.json`, tag `E21-card`, pushed before the first training of lines 1 to 12.
4. **The run** on one or two machines. No answer is opened before all are there. A size in which one of the twelve lines is not whole in *near* or *far* has no verdict; the other size keeps its level.
5. Raw answers published. The lead sorts 100 answers blind, seed `slad-audit-E21`: 50 general answers and 50 about facts of C and D, all with a tested order, half from *near* and half from *far*, under both prompts, in the words of E19. If more than ten differ on the order or more than five on the name, the program is examined in public before a verdict is computed. Then both programs run once.

**Time and money.** 48 trainings and about 80 sets of answers on an NVIDIA A40 at 0.59 USD per hour: about 3.5 machine hours by the times of E19 and E20, 2.10 USD, with trial and setting up 2.50 USD. **Ceiling 3.00 USD.** If it is near, 1.5B is left out. (Until the programs were reviewed on 24 December, before any training, this said that the two practised lists would go first. They cost about 0.15 USD, and both programs would have needed a second form.) The owner has set aside money for this and later runs until 25 December. Nothing of this has been run on the reference machine of the study.

## Predictions, written before the run

The three wrote their numbers for the first draft, without seeing one another's. There the arms were called *same* and *other*. After it all practised orders but the four near ones got other sentences, "thanks", "twice" and "Have a nice day" went out, R became a mean over three prompts, and claim 7 was added.

| Percent | Lead | Codex | Gemini |
|---|---|---|---|
| F, 3B, near (capitals / listen / morning) | 92 (96 / 96 / 85) | 84 (79 / 94 / 79) | 83 (90 / 84 / 76) |
| F, 3B, far | 72 (92 / 72 / 52) | 51 (86 / 47 / 20) | 65 (88 / 62 / 45) |
| F, 1.5B, near | 85 (78 / 93 / 84) | 68 (41 / 90 / 73) | 71 (57 / 84 / 72) |
| F, 1.5B, far | 58 (62 / 68 / 44) | 40 (29 / 61 / 30) | 49 (36 / 69 / 42) |
| B, 3B, near / far | 86 / 60 | 54 / 12 | 66 / 38 |
| B, 1.5B, near / far | 76 / 40 | 40 / 8 | 52 / 22 |
| R, 3B, near / far (one prompt; many 99.0) | 98 / 98.3 | 97.4 / 97.9 | 98.2 / 98.5 |
| T, 1.5B, near / far (many 71.7) | 69 / 69 | 65 / 67 | 70 / 71 |

| Chance of | Lead | Codex | Gemini |
|---|---|---|---|
| 1a MORE THAN HALF / MORE OFTEN / rest | 95 / 4 / 1 | 92 / 5 / 3 | 90 / 7 / 3 |
| 1b | 92 / 7 / 1 | 72 / 19 / 9 | 76 / 19 / 5 |
| 2a | 75 / 20 / 5 | 22 / 32 / 46 | 56 / 32 / 12 |
| 2b | 45 / 45 / 10 | 10 / 36 / 54 | 22 / 46 / 32 |
| 3a MORE THAN HALF / LESS THAN HALF / NOT DECIDED | 93 / 2 / 5 | 34 / 21 / 45 | 64 / 9 / 27 |
| 3b | 85 / 3 / 12 | 13 / 46 / 41 | 35 / 27 / 38 |
| 4a | 50 / 15 / 35 | 2 / 92 / 6 | 14 / 54 / 32 |
| 4b | 20 / 45 / 35 | 1 / 96 / 3 | 4 / 80 / 16 |
| 5a FEWER / MORE THAN TEN LOST / SIZE NOT SETTLED | 20 / 0 / 5 | 19 / 1 / 9 | 38 / 1 / 7 |
| 5b | 25 / 5 / 60 | 39 / 10 / 67 | 38 / 9 / 52 |
| 6a | 15 / 0 / 4 | 14 / 1 / 7 | 29 / 1 / 5 |
| 6b | 25 / 5 / 60 | 29 / 7 / 59 | 31 / 6 / 47 |
| 7a NEAR MORE OFTEN / NO DIFFERENCE / FAR MORE OFTEN | 75 / 24 / 1 | - | - |
| 7b | 80 / 19 / 1 | - | - |

The lead wrote the numbers of claim 7 after reading both reviews.
