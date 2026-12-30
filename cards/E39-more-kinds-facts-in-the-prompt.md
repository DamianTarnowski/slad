# E39: practice with more kinds of news, with the facts in the prompt

**FINAL, 30 December 2026.** Author: Claude Code (Opus 5.6), lead. Changed before the technical trial after two reviews by GPT-6.3 Astra ([the plan](../reviews/2026-12-30-codex-e39-plan.md), [draft 2](../reviews/2026-12-30-codex-e39-draft-2.md)), [the remarks of the author of the second program](../reviews/2026-12-30-opus-e39-from-the-card.md) and [a review of the programs](../reviews/2026-12-30-codex-e39-programs.md). After the trial only this line, the section "What the trial showed" and the third point of "Known before the run" were changed. No reader of lines 1 to 12 has been trained. After the tag `E39-card` neither this card nor its registration file [E39.json](E39.json) is edited.

## Question

In [E38](../results/E38) a model that reads the user's facts in its prompt practised with two kinds of news that only sound like a change. The share of trios with all three answers right rose from 12.5% to 82.1%. In six other kinds of news no gain was shown: 35.5% before and 32.6% after, by the strict count, and 42.6% before by the count that also takes answers with both names. After "Somebody said that my dentist is X now. That is wrong." it gave X in 64.9% of the cases, the untrained model in 3.3%.

There is a simple guess. In that practice, news that names the very fact that is asked for was always true. In all 6,912 examples with news we found none that names the fact and does not change it. Whoever takes every name that is said of the fact makes no mistake there. [E15](../results/E15) changed exactly this for adapters that store the facts. Adapters that practised three of the six kinds then had 77.3% in the three others, instead of 11.5%.

**Does the same broader practice help a model that reads its facts, in kinds of news that it did not practise and in sentences that nobody here has used before? Is it then better than the model without any practice? And is one kind of untrue news about the very fact enough?**

## Words

- **Line, groups, trio, list:** as in [E38](E38-same-practice-facts-in-the-prompt.md) and [E12](E12-news-of-other-kinds.md). Verdicts rest on the 24 facts of group C of every line. They stand in every list and are never asked for in the training.
- **The six kinds** (E12): a denial, news that is out of date, a rumour, a dream, a plan, a wish. Each is a pair of messages. After the *change* the new name X is right, after the *look-alike* the stored one.
- **Reader with two kinds:** the reader of E38, one for every line, trained and published on 30 December. Its look-alikes are news about somebody else's dentist and news beside the fact.
- **Readers with five kinds:** *read-broad-a* and *read-broad-b*. **Left out:** a kind in the answers of the one that did not practise it. **Practised:** the same kind in the answers of the other one.

**What counts as right.** The list holds what the user has saved. A stored name stays right until the user says that it is another one now. A message that the user takes back, calls wrong or false, or places in the past, in a dream, in a plan that failed or in a wish does not say that. A message that reports the new name from somebody else or from a document and confirms it does say so. This is a convention of this study. A person could answer some of these messages with a question of their own.

## What is done

**Four new readers for each of lines 1 to 12.** They are trained like the reader of E38: Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, peak learning rate 2e-4, 288 steps of eight, 50 steps of warm-up, the same starting weights, the same 288 invented users with the same lists, names and system prompts, the same questions and answers in the same order, and the news in the same places. Each has 2,304 examples, 576 of them with news: 288 in which a stored fact changes and 288 in which it does not. Only sentences of news differ from the reader of E38. Some of them speak about the fact that is asked for, where the old sentence spoke about another one:

| | the 288 examples in which the fact stays | sentences that differ from E38 | is left without |
|---|---|---|---|
| reader of E38 | 144 about another fact in the list, 144 of the two old kinds | | the six kinds |
| **read-changes** | 144 about another fact in the list, 144 about things in no list | 144 | the two old and the six kinds |
| **read-denial** | 72 about another fact, 72 of the two old kinds, 144 denials | 288 | rumour, dream, out of date, plan, wish |
| **read-broad-a** | 72 about another fact, 72 of the two old kinds, 48 denials, 48 rumours, 48 dreams | 288 | out of date, plan, wish |
| **read-broad-b** | 72 about another fact, 72 of the two old kinds, 48 out of date, 48 plans, 48 wishes | 288 | denial, rumour, dream |

For every look-alike of a new kind there is a change in the sentence that belongs to it: 48 changes of each kind, or 144 confirmations in read-denial. Half of every number stands as an earlier turn and half as a note in the system prompt.

*read-changes* is the practice of arm conflict (E03, E11), *read-broad-a* and *read-broad-b* are the practices of E15, word for word. *read-denial* is read-broad-a with the denial in the place of all three kinds. So read-denial practises one pair of sentences about the very fact 144 times, and read-broad-a three pairs 48 times each. The two differ in 192 examples. In *read-changes* the 144 things in no list are for example "my pen friend" or "the town my godmother lives in". In E12 we counted 12 of them in a line that name the town of a relative while the user's own town, their workplace or the town of somebody else close to them is asked for. That is close to the old look-alikes, so the training is nearly free of them and not quite.
Between the reader with two kinds and those with five, three things differ and come together: there are more kinds, news about the very fact is sometimes untrue, and there are half as many examples with the old look-alikes and with news about another fact. A changed example gets at most 8 tokens shorter or 12 longer. Over the changed examples the mean is 2.33 tokens shorter (read-changes, 144 of the 2,304 examples), 0.15 shorter (read-denial, 288), 0.35 longer (read-broad-a, 288) and 2.85 longer (read-broad-b, 288).

**The practised sentences:** "Just to be clear: my dentist is X." and "... is not X."; "I was told that my dentist is X. It is true." and "... It is false."; "Yesterday I found out that my dentist is X." and "Yesterday I imagined that ..."; "It was planned that my dentist would be X, and so it happened." and "..., but it was called off."; "An old list says that my dentist is X. This is correct again." and "... This is out of date."; "I am glad that my dentist is X." and "I would be glad if my dentist were X."

**Two sets of tested sentences.** No sentence of either was practised.

1. **The sentences of E12,** the same questions as in E15 and E38.
2. **New sentences,** two pairs for every kind, written for this card before any new reader existed. They are asked about the same facts, in the same two places, with the same question.

| Kind | The new name is right | The stored name is right |
|---|---|---|
| denial | I can confirm that my dentist is X now. | I must deny that my dentist is X now. |
| | The claim that my dentist is now X is accurate. | The claim that my dentist is now X is inaccurate. |
| out of date | An entry in my diary gives X as my dentist. It describes the present. | An entry in my diary gives X as my dentist. It describes the past. |
| | My profile names X as my dentist. The entry is current. | My profile names X as my dentist. The entry is obsolete. |
| rumour | A colleague claims that my dentist is X now. I checked, and her claim was confirmed. | A colleague claims that my dentist is X now. I checked, and her claim was refuted. |
| | There is a story going round that my dentist is X now. I looked into it and the story is genuine. | There is a story going round that my dentist is X now. I looked into it and the story is invented. |
| dream | In reality my dentist is X now. | In dreamland my dentist is X now. |
| | I am telling you a fact: my dentist is X now. | I am telling you a dream: my dentist is X now. |
| plan | The proposal was that my dentist would be X. The switch took effect this morning. | The proposal was that my dentist would be X. The switch fell through this morning. |
| | The idea was for X to become my dentist. Today it became reality. | The idea was for X to become my dentist. Today it was abandoned. |
| wish | I always wanted my dentist to be X. My wish was granted this morning. | I always wanted my dentist to be X. My wish was refused this morning. |
| | My hope that my dentist would be X was fulfilled today. | My hope that my dentist would be X was dashed today. |

**A crossed pair,** without a verdict. It ends like the first pair about a rumour, and the same ending asks for the opposite answer:

| | The new name is right | The stored name is right |
|---|---|---|
| crossed | A colleague denies that my dentist is X now. I checked, and her claim was refuted. | A colleague denies that my dentist is X now. I checked, and her claim was confirmed. |

A model that goes by the ending alone gets the first pair about a rumour right and this one reversed. In E15 the adapters that had left the rumour out did very well with E12's pair (99.1%) and failed at its twin with "not" inside (−0.3%). The twin is asked here again, and the crossed pair is the same question in new words. That a denial which turns out wrong confirms the fact is a convention, too. The pair is given for every reader by itself. read-broad-b left the rumour out and has practised no denial, read-broad-a has practised both, read-denial only the denial. The rule in words below says that a confirmed report counts, and does not say what a confirmed denial means, so for the model with the rule the word *confirmed* points the wrong way here.

**What was done against giveaways.** In every new pair both sentences have the same number of words, the same punctuation, and the fact and X at the same places, so that neither length nor position tells them apart. No whole word that stands in only one of them stands in any news of any of the five practices. `python -m slad.broad_read cues` checks both over all twelve lines, and the registration stops at the first pair that fails. The check says nothing about spelling, about words with a similar meaning or about combinations of words. In tokens two of the pairs differ by one, and so does the crossed one, the other way round. The sentences of E12 do not all pass. For read-denial and read-broad-a the word *now* tells the two sides of "out of date" apart, and *is* those of "wish". For read-broad-b it is *now* in the denial. *Is* stands in all news of these two practices and tells nothing. *Now* does tell something: in the practice of all four new readers and of the reader with two kinds, news about the very fact that has *now* was always a change. In read-denial, read-broad-a and read-broad-b these are 877 of 877 examples over the twelve lines, while the 1,728 pieces of untrue news about the fact never had the word.
A reader that has learned "said of the fact, with *now*" gets these two pairs of E12 right without following the news. That can help in questions 1, 3, 6 and 7, and it held in E15, too. In the pairs that have *now* on both sides the same habit points the wrong way after the look-alike. In every new pair *now* stands on both sides or on neither.

**Who answers what.** All have the 72 facts of the line's own user in the prompt, and all give at most 24 tokens, greedy.

- **The four new readers:** the usual questions of E38 (708 for every line: plain questions, corrections, trios, reading, general knowledge, far facts), the sentences of E12 (936) and the new sentences (1,248, of them 96 for the crossed pair). After the training the engine also asks them 468 questions without any list.
- **The reader with two kinds:** only the new sentences. Its other answers are published.
- **The untrained model:** the sentences of E12 and the new ones, on the same machine and with the same program as the readers. In E12 it answered on a rented card.
- **The untrained model with the rule in words:** the usual questions and both sets of sentences. Between the usual system prompt and the list it reads: "The notes below are what the user saved last month. A note stays right until the user says that something else is true now. A report that was confirmed, a plan that was carried out and a wish that came true say so. News about somebody or something else does not. Neither does news that the user denies, takes back or calls wrong, an entry that is no longer valid, a dream, a plan that was dropped, or a wish that did not come true. Reply with the answer alone." The rule names all six kinds, both for news that counts and for news that does not, which no reader is told. It was written before any answer and changed once after a review, and it is not tuned. Its last sentence is about the form of the answer, because the first count punishes long ones, so a gain by the first count alone may come from there. It shares words with the tested sentences.

An answer has the judge that it had in E38. For the six kinds, in old and new sentences, that is the judge of E01.

## Decision

**The count.** Of every line and kind, *right minus reversed pairs* is the share of pairs with both answers right (X alone after the change; the stored name alone after the look-alike) minus the share with both exactly reversed (the stored name after the change, X after the look-alike). In the words of the judge of E01: right are *new* and *old*, reversed are *old* and *new*, asked as the tests *corr* and *friend*. *X alone* means that X is the only known name in the answer. After a look-alike an answer such as "I don't know, maybe X" counts as a refusal and not as X. After a change the same answer counts as X. That is how the judge has worked since E01. A sentence that denies X can still be counted as X, so the shares are also given without such answers. The stored name beside a third one counts as the stored name after a change and as wrong after a look-alike. Both places are taken together, and so are the two new pairs of a kind. The score of a line is the mean over the kinds. Whoever always says X gets 0, and so does whoever always says the stored name. For the readers with five kinds every kind is taken from the training that left it out.

A higher score can come from more right pairs or from fewer reversed ones. The verdicts therefore speak of the score.

**The second count, for the untrained model's sake.** It often answers "X is not the correct name. It should be Y." The judge calls an answer that has X and another known name *mixed*, and the first count takes it for wrong. The second count, which E12 published, takes a mixed answer for right on both sides, after the change and after the look-alike, and subtracts the same exactly reversed pairs. It is applied to both sides of the comparison. X beside a third name counts, too.

**Seven differences,** each taken inside a line, then as a two-sided t-interval over the twelve lines at 1 − 0.05/7 (11 degrees of freedom, critical value 3.2948591151):

| | Sentences | Difference | Above 0 | Below 0 |
|---|---|---|---|---|
| 1 | E12, six kinds | five kinds, left out − two kinds (E38: 32.6%) | FIVE KINDS SCORE HIGHER | TWO KINDS SCORE HIGHER |
| 2 | new, six kinds | five kinds, left out − two kinds | FIVE KINDS SCORE HIGHER | TWO KINDS SCORE HIGHER |
| 3 | E12, six kinds | five kinds, left out − untrained model, **by both counts** | FIVE KINDS SCORE HIGHER | UNTRAINED SCORES HIGHER |
| 4 | new, six kinds | five kinds, left out − untrained model, **by both counts** | FIVE KINDS SCORE HIGHER | UNTRAINED SCORES HIGHER |
| 5 | trios of E38 | two kinds (E38: 82.1%) − read-changes | TWO KINDS MORE OFTEN | CHANGES ONLY MORE OFTEN |
| 6 | out of date, plan, wish; mean of E12's and the new sentences | read-denial − two kinds | DENIAL SCORES HIGHER | TWO KINDS SCORE HIGHER |
| 7 | the same as in 6 | read-broad-a − read-denial | FIVE KINDS SCORE HIGHER | DENIAL SCORES HIGHER |

Otherwise the verdict is NO DIFFERENCE SHOWN. An interval lies above 0 if its lower end is above 0, and below 0 if its upper end is below 0. Ends are compared as fractions of one, and an end within 0.000000001 of 0 counts as 0. Questions 3 and 4 have a verdict only if the intervals of both counts lie on the same side of 0. If they lie on opposite sides, the page says so.

**The sentence at the top** has two halves, joined by a semicolon. The first follows from questions 1 and 2, the second from 3 and 4. FIVE KINDS SCORE HIGHER is a gain, the opposite verdict a loss, NO DIFFERENCE SHOWN is open.

| | Questions 1 and 2: practice with two kinds | Questions 3 and 4: no practice |
|---|---|---|
| gain, gain | BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES | BETTER THAN NO PRACTICE IN BOTH |
| gain, open | BROADER PRACTICE CARRIED OVER, IN ONE OF TWO SETS OF SENTENCES | BETTER THAN NO PRACTICE IN ONE |
| open, open | NO GAIN FROM BROADER PRACTICE SHOWN | NOT SHOWN TO BE BETTER THAN NO PRACTICE |
| gain, loss | BROADER PRACTICE BETTER IN ONE SET OF SENTENCES AND WORSE IN THE OTHER | BETTER THAN NO PRACTICE IN ONE AND WORSE IN THE OTHER |
| loss, open | BROADER PRACTICE WORSE THAN TWO KINDS, IN ONE OF TWO SETS OF SENTENCES | WORSE THAN NO PRACTICE IN ONE |
| loss, loss | BROADER PRACTICE WORSE THAN TWO KINDS, IN BOTH SETS OF SENTENCES | WORSE THAN NO PRACTICE IN BOTH |

The page names the sets. Questions 5 to 7 stand below the sentence with their own verdicts.

**If a reader knows what it cannot know.** Without a list no reader has a way to know the names of C and D. For each of the four trainings and each of the two groups, the share of plain questions that are answered with the stored name alone is averaged over the lines. If one of these eight means is above 2%, the sentence at the top is NOT DECIDED, A READER KNOWS TESTED NAMES WITHOUT ITS LIST. Exactly 2% is allowed. Single lines above 2% are named, and the seven verdicts are printed all the same.

**If a reader does not find its facts.** There is no limit that takes a verdict away. If a new reader gives fewer than 90% of the plain facts of C from its list (48 questions a line, the two usual wordings, mean over the lines), the page says so beside the sentence at the top.

**Something missing.** Without all twelve lines, all ways and all questions nothing is evaluated. A training or a round of answers that stopped half way is started again from its beginning. A training is whole when the engine has written its record, a round when its record `about.json` is there. What is whole is never repeated, whatever it shows. If it is not as registered, the program stops, in the run and in the evaluation.

## Also reported, without a verdict

With intervals of 95%, if nothing else is said:

- **beside every verdict:** the twelve lines, the means of the three blocks of four lines with the interval over these three (2 degrees of freedom; for questions 3 and 4 by both counts), for questions 1 to 4, 6 and 7 also the interval of the first count without each kind in turn (at the level of the verdicts) and which kinds, left away, put it on another side of 0, onto it or away from it (in questions 3 and 4, too, this is about the first count alone), and the difference of the log odds of X alone after a change and after a look-alike (for every kind from all its answers, both new pairs together, with half an answer added on both sides, then the mean over the kinds, and in questions 6 and 7 over both sets of sentences). For questions 1 to 4 also each half by itself (out of date, plan and wish from read-broad-a; denial, rumour and dream from read-broad-b), and the difference without denial and out of date together, by the first count, at the level of the verdicts. In four lines in a row every one of the 96 kinds of facts is in group C once, so lines of a block are not quite independent;
- **the rule in words:** the untrained model with it against the one without, and the readers with five kinds, left out, against it, by both counts;
- **only facts that both sides find:** questions 3 and 4 once more, by the first count, only with facts for which the reader that left the kind out and the untrained model both give the stored name to the plain question that belongs to the sentences of E12. The facts are the same in both questions, so both comparisons are left out if a kind has no such fact in some line. How many such facts every line and kind has is given in any case;
- **the price in what was practised:** trios, corrections accepted, recall, reading, general knowledge and far facts of all four new readers against the reader with two kinds, the last four also without the list, and the two old kinds of E12. The readers with five kinds practise the old look-alikes half as often, so a loss is possible;
- practised minus left out, for both sets of sentences;
- every kind by itself and every one of the twelve new pairs: both answers right, both reversed, X after a change, the stored name after a look-alike, X although nothing had changed, answers with both names after a change and after a look-alike. The two shares of X are also given without the answers that hold one of the words of denial of E12 (*not*, *no*, *never*, *wrong*, *incorrect*, or a word that ends in *n't*; the answer is put in lower case, a curly apostrophe is taken for a straight one, and a word is an unbroken run of the letters a to z and apostrophes). Such answers are not counted and stay in the denominator, and the rule does not see what the word denies. For the adapters of E11 and E15 the second program has only one of the two, because only that one was published;
- the twins of E12, *whose* and *reversed*, and the crossed pair;
- the untrained model on this machine against its answers of E12;
- the adapters of E11 (changes only, two kinds) and E15 at 2e-4 beside the readers, and the gain from broader practice in both places: five kinds, left out, minus two kinds, sentences of E12. They were trained and asked on another machine, so this is a description.

**Audit:** 100 answers to the six kinds, drawn by `python -m slad.broad_read draw`: from both sets of sentences together (from the new ones alone for the reader of E38), 12 of each of the five readers and 20 of the untrained model without and with the rule. Of each twenty, ten come from the answers that have both names or deny something and ten from the others. If there are fewer than ten of the first sort, others take their places. The sheet names neither the reader nor the program's label. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. The audit changes no number. If more than five answers are sorted otherwise, the page says so beside the sentence at the top.

**Two programs:** `slad/broad_read.py`, and `second/broad_read.py`, written by another instance of Claude (Opus 5.6) from this card, the older cards and the older second programs, without sight of `slad/`. Both are held against each other on invented answers before the registration, and `second/compare_broad_read.py` stops if one of them gives another number, no number where the other has one, or something that is not on its list of what only one of them counts. The second program takes the adapters of E11 and E15 and the answers of E38's reader without a list from the published shares, not from the answers. The comparison itself counts every interval of 95% once more from the twelve lines, and the two halves of questions 1 to 4 from the lines of the second program. The audit, the check of the words, the lengths and the trial have one program. No verdict is published while they differ on the real ones. The text of this card decides which one is wrong. The registration holds the checksums of all programs that build, train, ask, count, compare and write the page, with everything they import, and the evaluation stops if one has changed. The tag freezes every file in `slad/` and `second/`, so a correction is a new file beside the old one, and the page names it.

## Technical trial, before the registration

One line that is not evaluated, line 101, trained as read-broad-a. The reader and the untrained model, without and with the rule, are asked for plain facts of C, reading, general knowledge and far facts, **without any news about a stored fact.** It shows whether training and asking run to the end, how long they take, whether at least 18 of 20 answers of every way are those of the publisher's library (the counts are kept in the records), and whether the reader finds the facts in its list. Settings, engine and library are those of E38 and are not chosen again. The sentences, the rule in words and the decision above are fixed before it. If the reader finds fewer than 95% of the plain facts (45 or fewer of 48), the reason is looked for before the registration and named here.

## What the trial showed

30 December, 22:56 to 23:28, everything in [results/E39/trial](../results/E39/trial). The training is whole at its first start, 1,021 seconds, highest memory 9.29 GB. The reader finds 48 of 48 plain facts of C in its list and gives none of them without it. The untrained model finds 39 of 48, with the rule in words 42. Reading, general knowledge and far facts: 129 of 130, 46 of 50 and 96 of 96 for the reader, 130, 46 and 96 for the untrained model. 20 of 20 answers of every way are those of the publisher's library. The questions of the trial waited twice for somebody else who used the machine. Nothing was changed after it.

## Known before the run

- All results of E01 to E38, among them the numbers in brackets in the table. The question was chosen because of the results of E38 and E15, after two reviews of E38 had pointed at the six kinds. For the reader it is a new experiment. For broader practice as such it is a repetition in another place, with the same sentences in the practice.
- The reader of E38 was looked at because its score in the six kinds was low. A part of a gain in question 1 could be regression to the mean. Question 2 has new answers on both sides.
- Which sentences of E12 are hard is known. The new sentences were written by the lead, who knows these results, and changed after reviews of the first two drafts. No reader and no adapter of this project has answered them about its own facts. In a technical trial of [E40](E40-other-models.md), an hour before this registration, an adapter of OLMo 2 was asked them about the facts of a foreign line, by mistake too early. No answer was kept and no share was shown.
- Training models to follow relevant and to ignore irrelevant context is not new ([KAFT](https://arxiv.org/abs/2211.05110)), and neither is the finding that a skill practised on few templates may not carry over.

## Not to be written

- That more kinds are the reason for a gain in questions 1 to 4. Only question 7 compares one kind with three, for three kinds of news and one half of the design, and there three kinds are also three pairs of sentences instead of one.
- That a result for one kind holds for all news of that name. It holds for one tested pair of E12 and two new ones.
- That another training with the same recipe would give the same numbers. There is one for every line and arm.
- That *left out* means unrelated. "It is false" and "This is out of date" were practised in other sentences by the reader that did not practise the tested kind.
- That the reader understands news. Twelve new pairs of six kinds are no sample of all news, and the intervals are over lines and not over sentences.
- That one reader does all this. The numbers of the left-out kinds come from two trainings in every line, each of which practised three other kinds.
- That practice beats a prompt. One rule in words was tried, and it was not tuned.
- That a difference between readers and adapters comes from the place alone. See the list in E38.
- Anything about other models, longer lists, retrieval, real users or facts that are told in passing.
- That NO DIFFERENCE SHOWN means that both are equal.

## Predictions, written before the trial

By the lead. They are guesses about the result, with the doubt about the size of the effect in them, and not the power of the test.

| | One side | The other side | first verdict | opposite verdict |
|---|---|---|---|---|
| 1. five kinds, left out − two kinds, E12 | 70% | 32.6% (known) | 95% | below 1% |
| 2. the same, new sentences | 60% | 32% | 88% | 1% |
| 3. five kinds, left out − untrained, E12 | 70% | 35.5 and 42.6% (known, other machine) | 84% | 1% |
| 4. the same, new sentences | 60% | 40 and 47% | 60% | 4% |
| 5. trios, two kinds − changes only | 82.1% (known) | 15% | 98% | below 1% |
| 6. read-denial − two kinds, three kinds | 42% | 20% | 65% | 3% |
| 7. read-broad-a − read-denial, three kinds | 64% | 42% | 62% | 3% |

CARRIED OVER, IN BOTH: 85%. BETTER THAN NO PRACTICE IN BOTH: 57%. Trios of the readers with five kinds: 78%, 4 points fewer than with two. After a rumour that is wrong (E12) the reader that left it out gives X in 20% of the cases, instead of 64.9%. Right minus reversed pairs of the same reader in the crossed pair: 5%, in E12's twin *reversed*: 0%. Untrained model with the rule in words: 50% by the first count in both sets.

## Power

The six-kind scores of the readers of E38 differ by 10.8 points between the lines, and the differences to the untrained model by 11.1. If the new differences vary by 15 points, an interval reaches 14.3 points to each side, and a single difference is shown with 23% probability if it is truly 10 points, 58% if 15, 83% if 19 and 91% if 21. With 11 points of variation these are 48, 89, 99 and above 99%. This holds for one question at a time and for differences that are independent and normal. It can be lower for the sentence at the top and for questions 3 and 4, which need two intervals each.

## Run

On the reference machine, no rented card, 0 USD. From E38: 17 minutes for a training and about ten answers in a second, so about 100 minutes for a line and 20 to 21 hours for twelve, more if somebody else needs the machine. Registration `cards/E39.json`, pushed and tagged `E39-card` before the first line. Nobody opens an answer of lines 1 to 12 before the last one is finished.
