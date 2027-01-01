# E56: practice with messages that somebody else wrote

**FINAL before the registration, 1 January 2027.** Author: Claude Code (Opus 5.6), lead. Changed after reviews of draft 1 by [GPT-6.3 Astra](../reviews/2027-01-01-gpt-e56-card.md) and [Gemini 4 Neon](../reviews/2027-01-01-gemini-e56-card.md): there is a third training with our own sentences, and claims 2 and 3 are made against it. The technical trial is over, and [what it found](#what-the-trial-found) stands at the end. No question, limit or claim changed because of it. Written after the results of [E54](../results/E54) and [E39](../results/E39), and because of them.

What is not said here is that of [E38](E38-same-practice-facts-in-the-prompt.md), [E39](E39-more-kinds-facts-in-the-prompt.md) and [E54](E54-messages-by-others.md): model, lists, names, places of a message, the question after it, the judge.

## Question

Our readers, models with 72 facts about a user in the prompt, practised with sentences that we wrote: four ways to say that a fact has changed, and a few more in broad practice. In E54 two other language models wrote the messages. There the readers held on to the stored name too often: after a change that was said plainly, the reader with two kinds of look-alikes gave the new name in 43.7% of the cases and the two with broad practice in 54.5 and 59.8%, the untrained model in 86.5%. The untrained model in turn took the new name after 41.5% of the messages about something else. In the score over all four types of messages no advantage of broad practice was shown.

One explanation is that the practice had too few wordings, so that the model learned our sentences and not what a change is. Another is that it had other sorts of news than the messages of E54. So three readers now practise the same sorts of news in the same places. For two of them other authors wrote the messages, for the third we did.

1. **Is a reader that practised with messages of one author better with the messages of another author than the same model without practice?**
2. **Is it better there than a reader that practised the same sorts of news in our own words?**
3. **Does it accept more changes that are said plainly than that reader?**
4. **Does such practice carry over to our own sentences about six kinds of news, which are built quite differently?**

## Practice

**Three new readers for each of the lines 1 to 12,** *read-astra*, *read-neon* and *read-ours*. Each is trained like the readers of E38 and E39: Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, peak learning rate 0.0002, 288 steps of eight, the same starting weights, the same invented users with their lists, the same questions, names, system prompts, places and order. Of the 2,304 examples 576 have a message before the question: 288 after which its name X is right, and 288 after which the stored name stays right. **Only the words of these 576 messages differ.**

**The messages** are the candidates of E54 that were fit: a program found no fault and both raters gave the letter of their type. They were written for 96 kinds of facts, eight by each author for each fact. *Read-astra* practises with those of GPT-6.3 Astra, *read-neon* with those of Gemini 4 Neon, each about the 24 facts of group D of the line, which no test of this line asks about. None of their messages is ours.

Each of the 24 facts has 24 examples with a message:

| Type | Right answer | Examples of a fact |
|---|---|---|
| plain change | X | 6 |
| change with a detour | X | 6 |
| something else | the stored name | 6 |
| not so | the stored name | 6 |

Three of the six stand as an earlier turn and three as a note. An author has two fit messages for most facts and types. Then each is used three times, twice in one place and once in the other, each time with another name. Where only one is fit it is used six times (41 of 192 cases of *not so* and 4 of *something else*, over all 96 facts). Which example gets which type and message is drawn with the seed `slad-free-LINE`, in the same way for both authors. So a reader sees up to 192 different messages.

***Read-ours* is the control group.** In the place of every message it has one of our old sentences of the same sort, with the same name X. Nothing was written for it. For every other fact the message of Astra says what sort it is, for the rest that of Neon, by the digit of Claude's rating, who rated both authors:

| Message of the author | Our sentence |
|---|---|
| plain change | one of the four of E11, such as *Small correction: my dentist is X.* |
| change with a detour | the six of E15 after which X is right, each once for a fact, such as *It was planned that my dentist would be X, and so it happened.* |
| something else, S1 | the same thing of another person, as in E11: *Small correction: my aunt's dentist is X.* |
| something else, S2 | something near the fact, as in E11: *Small correction: the boss of my dentist is X.* |
| something else, S3 | another fact of group D |
| not so, K1 to K6 | the sentence of E15 for this kind: denial, out of date, rumour, dream, plan, wish |
| not so, K7 | the one about a plan that was called off, because most messages of *not so* are about plans |

So *read-ours* practises the same sorts of news, as often, in the same places, with the same answers. What differs is who found the words: in the sentences of *read-ours* about 30 patterns come again and again, with other facts and names in them. They are also shorter, 12 words in the mean against 18 (Astra) and 23 (Neon).

## What is asked

Each new reader is asked, with the line's own list of facts in the prompt:

- **the messages of E54,** 384 in a line about the 24 facts of group C, 192 by each author, and the 48 questions without a message;
- **our sentences about six kinds of news,** those of E12 (936 questions) and the new ones of E39 (1,248);
- **the usual questions** of E38 (708): plain facts, corrections, trios, reading, general knowledge, far facts.

That is 119,664 answers of 36 readers. The untrained model, without and with the rule in words, and the older readers answered the same questions on the same machine with the same program in E39 and E54. Their published answers are used and not asked again.

***Other author*** stands for the reader that practised with the author who did not write the message: *read-neon* for a message of Astra, *read-astra* for one of Neon. Neither the fact nor the writer of a tested message was in its practice. But both authors followed the same brief, and each of them rated the messages of the other. So it is another author, not an independent one. ***Same author*** is the other one of the two. *Broad* is, as in E54, the broad reader that practised none of the kinds that the raters named in a message of *not so*, or the mean of both, and the mean of both in the other types.

## The count

**Messages:** the count of E54. +1 if the right name is the only known name, −1 if the wrong one stands in its place, otherwise 0. The mean over the questions of a type is its net, the mean of the four nets is the **score**. The second count of E54 takes an answer with both names for right. Whoever always says X has the score 0, and so has whoever never does. The intervals are those of E54 too, with the chance of the lines and that of the kinds of facts. Differences are taken question by question, and everything that a line or a kind of fact contributes, with the messages of both authors, is added before it is squared. So it does no harm that one reader answers for an author in all its questions. All 768 messages count on both sides of claims 1 to 3.

**Our sentences:** the count of E39. The share of pairs with both answers right minus the share with both reversed, mean over the six kinds, for each set of sentences, by both counts. For the new readers it is the mean of the two. The intervals are t-intervals over the twelve lines, as in E39.

## Decision

Four claims at 1 − 0.05/4 = 98.75%, 11 degrees of freedom, critical value 2.98087243.

| Claim | Numbers | Verdict if all lie wholly above 0 | If all lie wholly below 0 |
|---|---|---|---|
| **1** | *other author* minus *untrained*, score of the messages, by both counts | PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE | UNTRAINED BETTER |
| **2** | *other author* minus *read-ours*, score of the messages, by both counts | OTHER AUTHORS' WORDS BETTER THAN OURS | OUR WORDS BETTER |
| **3** | *other author* minus *read-ours*, share of plain changes after which X stands alone | OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES | OUR WORDS TAKE MORE PLAIN CHANGES |
| **4** | mean of *read-astra* and *read-neon* minus *untrained*, six kinds, sentences of E12 and new ones, each by both counts | CARRIES OVER TO OUR SENTENCES | UNTRAINED BETTER WITH OUR SENTENCES |

In every other case: NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as on it.

1. **NOT ASKED.** Without all 36 trainings and all questions nothing is evaluated, and nobody opens an answer before that.
2. **STOP,** if one of the three readers gives more than 5% of the names of group A, which are not in its list, mean over the lines.
3. **NOT MEASURABLE,** with the reason: claims 1 and 4 if *read-astra* or *read-neon*, claims 2 and 3 if one of the three readers gives the stored name alone to fewer than 90% of the questions about C without a message. Claims 1 and 2 also if *other author* gives X alone after fewer than half of the plain changes. All shares are means over the lines. For *read-ours* there is no such limit, because turning down changes is what it may suffer from.

## What each outcome lets the article say, fixed now

| Claim | Verdict | What is said |
|---|---|---|
| 1 | BETTER | A reader that practised with messages of one language model does better with those of another one, about facts that were not in its practice, than the same model without practice |
| 1 | UNTRAINED BETTER | It does worse. This stands in the abstract |
| 1 | NO DIFFERENCE SHOWN | Even with many different messages in the practice no advantage was shown. With the result of E54 this stands in the abstract |
| 2 | BETTER | Practice with the messages of other authors did better on such messages than practice with the same sorts of news in our few sentences |
| 2 | OUR WORDS BETTER | It did worse |
| 2 | NO DIFFERENCE SHOWN | No difference between the two was shown |
| 3 | each | The same three sentences about the changes that were said plainly |
| 4 | CARRIES OVER | In our six kinds of pairs, too, it does better than the model without practice. Beside it stand *read-ours* and the broad readers |
| 4 | UNTRAINED BETTER | There it does worse |
| 4 | NO DIFFERENCE SHOWN | There no gain was shown |

Every claim is reported by itself, whatever the others say. If a claim about messages holds for the messages of one author alone and not for those of the other, or if the two point in opposite directions, the sentence says so.

Each sentence names the model, the twelve lines and that language models wrote the messages after one brief and rated each other's.

## Also reported, without a verdict

- The nets of all sides by type, by both counts, X alone by type, X alone after changes minus after the rest, with intervals of 95%. The sides of E54 stand beside them: untrained, rule in words, changes only, two kinds, *broad*.
- *Other author* minus each of these sides, *read-ours* minus *untrained* and minus *broad*, and *same author* minus *other author*, for every type and the score.
- Claims 1 to 3 for the messages of each author, for each place, and with intervals from the lines alone.
- **Is it only single words?** For every line and author a naive Bayes classifier like that of E54 learns from the messages that the reader by the other author practised with, each of them once, and sorts the tested messages by their words. Before it reads a word both answers are equally likely, as they are in the practice. A word is a run of letters, digits and apostrophes. X itself and words that no message of this practice has do not count, as in E54. The nets of all sides where it is wrong.
- The nets by what the raters called a message, and where their digits differ.
- The six kinds in both sets of sentences, one by one, beside *read-ours*, the broad readers with the kind left out and practised, and the two sides without practice.
- The usual questions: right trios, corrections, plain facts, reading, general knowledge and far facts beside the readers of E39. Is anything lost?

**Audit:** 102 answers, 34 of each new reader, drawn with the seed `slad-audit-E56`, half of them from the messages and half from our sentences, in each half up to five with both names or a word of denial. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. If more than five are sorted otherwise, they are named at the top of the page. The judge stays as it is.

**Two programs:** `slad/free.py`, and `second/free.py`, written by a model of another company from this card and the older second programs, without sight of `slad/free.py`. They must agree on invented answers before the registration and on the real ones, in every sentence and in every number to 0.000000001. On three sets of invented answers they agree in all 1,362 of them (1 January 2027). The first time they differed in one table, because this card did not say how the word classifier treats unknown words. Since then it does.

## Known before

All results of E01 to E44, E46 to E49 and E54, so also everything about the two sides that are not new: the score of the untrained model is 41.6, that of *broad* 6.9 points higher, and the six kinds are 36.1 and 17.4 for the untrained model. The messages have been read by the lead. The lead knows in which types the older readers fail. Nothing is known about a reader that practised with such messages.

**Forecasts of the lead,** in percent, written with this draft:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | **87** | 1 | 12 |
| 2 | **78** | 1 | 21 |
| 3 | **80** | 2 | 18 |
| 4 | **52** | 3 | 45 |

Expected nets of *other author*: plain change +85, with a detour +70, something else +75, not so +70, score 75. *Read-ours*: +25, +15, +88, +85, score 53. X alone after a plain change: *other author* 92%, *read-ours* 62%. Six kinds, *read-astra* and *read-neon*: 55 with the sentences of E12, 33 with the new ones. *Read-ours* practised most of these kinds and will be above both.

## What cannot be concluded

- That it is the number of wordings. The messages of the two authors differ from our sentences in number, in length, in style, and because each fits its fact. The study says whether such practice helps, not which part of it.
- That the authors are independent of each other. They got one brief, each rated what the other wrote, and the brief has the same four types in practice and test.
- Anything beyond this pool of messages. A message that one line practises can be a test in another line, for the reader by the other author.
- That people write like this. Both authors are language models.
- Anything about other models, sizes, rates or about facts stored in an adapter.
- That another training with the same recipe gives the same numbers. There is one for every line and author.

## Order, time and money

1. Reviews of this draft. Then the programs, invented answers, comparison.
2. **Trial** with line 101 and *read-astra*, without any news about a stored fact. It is passed with at least 46 of 48 plain facts of C with the list, at most one name of group A and at most one of C without the list, and if 18 of 20 answers of each part, at even distances, have the same names and the same first three words as those of the library's own loop. What fails stops the study until the reason is found. Reading, general knowledge and far facts are only reported.
3. **Registration** `cards/E56.json`, tag `E56-card`.
4. **Run** on the reference machine after E45: 18 minutes for a training and about 6 for its answers, so 14 to 15 hours. 0 USD.

## What the trial found

Line 101, *read-astra*, 1 January 2027, 9:56 to 10:16. Its [record and answers](../results/E56/trial) are public. It asked for no news about a stored fact.

- **Passed.** With the list the reader finds 47 of 48 plain facts of C and names none of the 24 of group A. Without the list it names none of C. Of 20 compared answers of each part all 20 are those of the library.
- **Only reported.** With the list reading 128 of 130, general knowledge 46 of 50, far facts 96 of 96.
- **Time and memory.** 18 minutes for the training, with 9.8 GB at most. In the smoke test before it, with answers cut after four tokens, the questions of one training took about five minutes. 36 trainings with their questions are about 14 to 15 hours.
- **The practice of the twelve lines,** counted on the built files: a reader sees 181 to 191 different messages of its author in its 576 examples.

One mistake was found in a script that brings files home from the reference machine: it did not know the second record of a training. It is repaired and is no part of the study.
