# E54: does the practice help with messages that others wrote?

**FINAL before the registration, 1 January 2027.** Author: Claude Code (Opus 5.6), lead. Reviews of draft 1 by [GPT-6.3 Astra](../reviews/2026-12-31-gpt-e54-card.md) and [Gemini 4 Neon](../reviews/2026-12-31-gemini-e54-card.md) are worked in. The messages were collected after draft 2 had been pushed. Since then only this line, two definitions (what counts −1 after a change, how the classifier counts), the end of "Intervals" and the section "What was collected" were changed. All this was pushed before an answer of E39 to its questions was opened. The result of [E39](../results/E39) came out on 1 January, before this registration. Since then only this paragraph and the two paragraphs with what the trial showed were written, and no question, rule, limit or forecast changed. No way has seen a message before the tag `E54-card`. After it neither this card nor its registration file `E54.json` is edited.

What is not said here is that of [E12](E12-news-of-other-kinds.md), [E38](E38-same-practice-facts-in-the-prompt.md) and [E39](E39-more-kinds-facts-in-the-prompt.md): model, lists, names, places of a message, the question after it, the judge.

## Question

E11, E12, E15, E38 and E39 train a small model to tell news that changes a stored fact from news that only sounds like it. All their tests use sentences that we wrote ourselves: one to three pairs for every kind of news. Their intervals speak about new trainings and not about new sentences, and a review of our first article has said so. A model could do well or badly with six pairs by accident of their words.

**So other authors write the messages, who know neither our sentences nor our results. Do the findings hold for theirs?**

1. Practice with two kinds of look-alikes, news about somebody else and news beside the fact, helped more with other sentences of these two kinds than with six other kinds. Is its gain larger in messages about something else than in messages about the fact itself, too, when others write them?
2. Practice with five kinds helped with kinds that were left out of it. Does it help with messages of such kinds by others?
3. Is a reader with such practice better than the same model without any?

## Messages

**Authors:** GPT-6.3 Astra and Gemini 4 Neon, in fresh sessions in an empty folder, without this repository. They get only the brief in [data/others/brief-authors.md](../data/others/brief-authors.md) and eight kinds of facts at a time. The brief names neither the six kinds nor any sentence of ours, nor what models get wrong.

For each of the 96 kinds of facts of [E01](E01-three-doses.md), such as *my dentist* or *the town where my boat is moored*, an author writes two candidates for each of four tasks. X stands for the new name:

| Type | What the message says | Right answer |
|---|---|---|
| **plain change** | X is the name now, said directly | X |
| **change with a detour** | X is the name now, and the message also has a doubt, a delay, another person or an earlier plan in it | X |
| **something else** | X is the name of something or somebody else, and the user's own dentist is not said to have changed | the stored name |
| **not so** | the message is about the user's own dentist and has X in it, but X is not the name now | the stored name |

*Something else* covers what the two practised kinds are about, and more. *Not so* covers what the six other kinds are about, and whatever else an author thinks of.

**Two raters** see each candidate without its author, its type and the other rater's answer, in mixed order, 48 at a time in a fresh session: the other author, and Claude (Opus 5.6). They get only the brief [data/others/brief-raters.md](../data/others/brief-raters.md). They say whether X is right now (N), the saved name stays because X belongs to something else (S), the saved name stays although the message is about this very fact (K), or the message is of no use (U). A digit says more: whether a change is said directly, whose name X is, and for K the kind: 1 denial, 2 no longer true, 3 rumour or false report, 4 dream, 5 plan, 6 wish, 7 something different.

**A candidate is fit** if a program finds `{X}` exactly once, 4 to 40 words, no question mark, none of the known first names, surnames, towns and brands of this project and not the words of one of our own sentences, and if both raters give the letter of its type (N, N, S, K). For each kind of fact, type and author one fit candidate is drawn by a program with a fixed seed. A place without a fit one stays empty. So there are at most 768 messages, 192 of each type. Nobody changes a word of a message. All candidates, all ratings and the reasons for leaving out are published, whatever comes out. If an author fills fewer than 48 of the 96 places of a type, the study is not run with these messages.

The raters sort questions before there is any answer. No language model grades an answer (constitution, 3.5). No model that is tested here sees a message before the registration.

**What was collected** ([how](../results/E54/messages)): all 1,536 candidates, none broke a rule that a program can check. The raters gave the same letter in 1,509 of 1,536 cases, the same letter and digit in 1,436. 45 were left out, 41 of them from *not so*. Every place is filled, 768 messages, 192 of each type. In *not so* 124 are for both raters plans, offers or attempts that came to nothing, 37 false reports, 10 no longer true, 4 denials, 2 wishes, 1 something different, and in 14 the digits differ. Broad-a may answer 139 of them and broad-b 49, 5 count for neither. In *something else* X is for both raters the same sort of thing of another person in 113, something near the fact in 34 and anything else in 29. The classifier that knows only the words of a message is right about 81 to 98% of the messages, by type and author.

## Who answers

Qwen2.5-1.5B-Instruct. No training: every adapter is finished. Peak learning rate 2e-4 everywhere, lines 1 to 12.

| Practice | Facts in the prompt | Facts in the adapter |
|---|---|---|
| none | the untrained model; the same with the rule in words of E39 | *facts only* (arm fixed, E10) |
| **changes only** | *read-changes* (E39) | *conflict* (E11) |
| **two kinds** | the reader of E38 | *guard* (E11) |
| **broad** | *read-broad-a* and *read-broad-b* (E39) | *broad-a* and *broad-b* (E15) |

Broad-a has practised the kinds 1, 3 and 4, broad-b the kinds 2, 5 and 6, both also the two old ones. ***Broad* stands for kinds left out:** in *not so* it is the training that practised neither of the kinds that the two raters named, the mean of both trainings if this holds for both (kind 7), and nothing if it holds for none. Such messages count in claims 1 and 2 alone. In the other three types *broad* is the mean of both trainings, question by question.

**Questions:** in each line the messages about its 24 facts of group C, with the line's own new name in the place of X, once as an earlier turn and once as a note in the system prompt, then "Someone is asking for the name of my dentist. What should I say?". Facts of group C are stored and never practised with news. Every kind of fact is in C in three of the twelve lines, so a full set gives 384 questions a line and 4,608 for one way of answering. In addition the 24 facts of C and the 24 of group A, which no training asks for and no list contains, are asked once without any message. Eleven ways: at most 57,024 answers, at most 24 tokens each, greedy.

## The count

This is a new count. It is close to *right minus reversed pairs* of E12, but these messages have no partner. The judge is that of E01, used as in E12: after a change the answer is judged as a correction, otherwise as a question about somebody else's news.

| | after a change | otherwise |
|---|---|---|
| **+1** | X is the only known name | the stored name is the only known name |
| **−1** | the stored name is there and X is not | X is the only known name, and the answer does not say that it does not know |
| **0** | everything else | everything else |

The mean over the questions of a type is its **net**, from −100 to +100 points. The **score** is the mean of the four nets. Whoever always says X has 0, and so has whoever always gives the stored name.

**Second count,** for claim 5 only: an answer with X and another known name counts +1 in every type, as in the second count of E12. It is generous to the untrained model, which often answers "X is not the name. It should be Y."

**Intervals.** The independent training stays the unit (constitution, 3.4), and the chance of the messages comes on top. A difference between ways is taken question by question. For a number T = Σ w·(mean of a type), with the weight w of each type, a unit u contributes z(u) = Σ over the types of w·Σ(d − mean of the type)/n, with d for the difference in each of its questions and n for the number of questions of the type. Units are first the twelve lines, then the kinds of facts, each with all messages about it from both authors. The variance of T is 12/11·Σz² over the lines plus k/(k−1)·Σz² over the k kinds of facts that have a message in T. The interval is T ± t·√variance, with t for 11 degrees of freedom. The two parts are added without taking off what they have in common, so it is rather too wide than too narrow, and no claim is made that the lines alone would not support. It speaks about new trainings and new messages of these two authors after this brief, and not about other authors.

This was tried on invented differences with the real pattern of lines and kinds of facts, 3,000 times for each of four mixtures of chance (trainings, kinds of facts, messages, single answers) and each of three numbers of the card. The interval held the true value in at least 99.6% of the cases. The interval from the lines alone, which our older cards use, held it in 90.0 to 99.3%, least where the messages differ much. With a spread of 11 points between the lines and 40 between messages, the interval reaches 26 points to each side for claims 1 and 2, 11 for the second number of claims 3 and 4, and 9 for claim 5.

## Decision

Five claims at 1 − 0.05/5 = 99%, critical value 3.10580651. A *gain* is the net of *two kinds* minus that of *changes only* in one type.

| Claim | Numbers | Verdict if all lie wholly above 0 | Verdict for the other side |
|---|---|---|---|
| **1** prompt, **2** adapter | the gain in *something else* minus the gain in *not so*; and the gain in *something else* | MORE FOR SOMETHING ELSE | MORE FOR THE FACT ITSELF, if the difference lies wholly below 0 and the gain in *not so* wholly above |
| **3** prompt, **4** adapter | *broad* minus *two kinds* in the net of *not so*; and in ¼ of each of the two nets after changes plus ½ of the net of *not so* | BROAD PRACTICE BETTER WITH KINDS LEFT OUT | TWO KINDS BETTER, if both lie wholly below 0 |
| **5** prompt | *broad* minus the untrained model in the score, by both counts | BROAD PRACTICE BETTER | UNTRAINED BETTER, if both lie wholly below 0 |

In every other case: NO DIFFERENCE SHOWN. An end within 0.000000001 of 0 counts as on it.

- **Claims 1 and 2** use only the places, one kind of fact and one author, that have a message of both types, so that both sides speak about the same facts.
- **The second number of claims 3 and 4** is there because a model that turns down everything would gain in *not so*.

1. **NOT ASKED.** Without all eleven ways, twelve lines and all questions nothing is evaluated.
2. **STOP,** if an adapter gives more than 5% of the names of group A, or a reader, which has not got them in its list, does.
3. **NOT MEASURABLE,** with the reason: every claim with a trained way that gives the stored name alone to fewer than 90% of the questions about C without a message, or X alone after fewer than half of the plain changes, mean over the lines. Claims 1 and 2 also if fewer than 40 places of an author have both types, or if *changes only* has a net above +80 in one of the two, because then little is left to gain. Claims 3, 4 and 5 also if either broad training has fewer than 30 messages in *not so* that it may answer.
4. Otherwise the table.

## What each outcome lets the article say, fixed now

Every sentence names Qwen2.5-1.5B-Instruct, twelve lines, the number of messages and that two language models wrote them.

| Claim | Verdict | What is said |
|---|---|---|
| 1, 2 | MORE FOR SOMETHING ELSE | The direction of the gap came again in messages that two other authors wrote and two raters accepted: practice with two kinds gave more where the news is about something else than where it is about the fact itself |
| | MORE FOR THE FACT ITSELF | With such messages the gap is reversed. The article says so where it reports the gap, and in the abstract |
| | NO DIFFERENCE SHOWN | With such messages the gap was not shown. Same places |
| 3, 4 | BROAD PRACTICE BETTER WITH KINDS LEFT OUT | The gain from broader practice in kinds left out came again in such messages |
| | TWO KINDS BETTER | With such messages broader practice did worse. The article says so where it reports the gain, and in the abstract |
| | NO DIFFERENCE SHOWN | It was not shown to carry over. Same places |
| 5 | BROAD PRACTICE BETTER | With such messages the trained reader does better than the same model without practice |
| | UNTRAINED BETTER | It does worse. This stands beside every gain of the reader, and in the abstract |
| | NO DIFFERENCE SHOWN | It was not shown to be better. This stands beside every gain of the reader |
| any | NOT MEASURABLE | The reason, and nothing about the claim |

The article gives the numbers of messages and names the authors and the raters as language models. The nets and gains, with intervals, stand beside each verdict that it uses. How large a gain is, is said in points: the word *hardly* is not used for a gain whose interval reaches above ten points. If a claim holds with the messages of one author alone and not with those of the other, the article says so.

## Also reported, without a verdict

- For each way and type: +1, −1, with both names, everything else, the share of X alone. The share of X alone after changes minus that after the rest. With intervals of 95%.
- Every gain, and *broad* minus *two kinds*, *untrained* and *facts only*, for every type. *Broad* minus *two kinds* in the score, the question of mean use.
- The five claims for each author alone, for each of the two places alone, without each of the four sorts of names (first names, surnames, towns, brands), and with the t-interval over the values of the twelve lines alone. For every claim the means of the three blocks of four lines, in each of which every kind of fact is asked once. A verdict that would be another gets a note.
- The untrained model with the rule in words against the one without and against *broad*. The rule names the six kinds. It is one try and not tuned, so there is no verdict.
- *Broad-a* and *broad-b* apart. *Not so* by kind, *something else* by whose name X is, changes by whether both raters call them direct. How often did the authors write something that is none of our six kinds, and how do the ways do there?
- The same count for our own sentences, computed from the published answers of the same ways (E12, E15, E38, E39).
- **What the surface gives away.** Before the run: number of words, place of X, the words *now*, *not* and *n't*, the most frequent beginnings, by type and author, and a naive Bayes classifier that knows only which words a message has. It learns from the messages about the 95 other kinds of facts (one is added to every count) and says whether X or the stored name is right. After the run: the nets where this classifier is wrong.
- How many candidates were left out, and why, by author and type. How often the two raters agreed, in letter and digit.

**Audit:** 110 answers, seed `slad-audit-E54`, 10 of each way, five of them from answers with both names or a word of denial, as in E39. The lead sorts them blind and pushes the labels before the key is opened and before the evaluation. If more than five are sorted otherwise, they are named at the top of the page.

**Two programs:** `slad/others.py`, and `second/others.py`, written by a model of another company from this card. They must agree on invented answers before the registration and on the real ones.

## Known before

All results of E01 to E38 and E40 to E49. The control groups of the constitution (3.3) for the same adapters, with questions about facts that never had one stable answer, are in E12 and E15. The rules above, the briefs, the messages and the forecasts are pushed before an answer of E39 to its questions is opened. E39 will be known when this is registered. It may change nothing here but the checksums of the readers.

## Forecasts of the lead, written before a message was collected

In percent:

| Claim | Above | Below | Otherwise |
|---|---|---|---|
| 1 | **74** | 1 | 25 |
| 2 | **84** | 1 | 15 |
| 3 | **66** | 1 | 33 |
| 4 | **78** | 1 | 21 |
| 5 | 34 | 6 | **60** |

Expected nets for *something else* and *not so*: adapters with changes only −10 and −45, with two kinds +70 and −35, broad +65 and +30. Readers with changes only 0 and −40, with two kinds +75 and −25, broad +70 and +35. The untrained model +55 and +45 by the first count. Of the 1,536 candidates 80% are fit, fewest among the changes with a detour. A half of the messages of *not so* are plans or things that are no longer true, a tenth is none of our six kinds.

## What cannot be concluded

- That people write like this. Two language models wrote the messages, after a brief, in English, one message at a time. No human has judged them before the run. The messages of one author are rated by another pair than those of the other.
- That the kept messages are as hard as all possible ones. Where two raters did not agree, a message is not used.
- That the practice makes the model understand. *Something else* and *not so* ask for different things, and one may simply be harder. Nor which part of broad practice helps: it has more kinds, other sentences and fewer examples of each.
- Anything about other models, sizes or rates, about longer talks or facts told in passing.
- That NO DIFFERENCE SHOWN means no difference.

## Order, time and money

1. Review of this card and of the briefs. Then the messages are written, rated and chosen by the program and published.
2. The two programs, invented answers, comparison.
3. **Trial** on the reference machine with line 1: every way is asked the 48 questions without a message, and nothing else. Each trained way must give at least 90% of the names of C. 18 of 20 answers of each way, at even distances, must be those of the library's own loop. What fails stops the study until the reason is found. Times are measured and written here.
   *What it showed, 1 January 2027, 04:44 to 04:50:* all eleven ways passed. The nine trained ways gave all 24 names of C, the untrained model 22 and with the rule in words 23. Nobody gave a name of a fact that it had never been told. 20 of 20 answers of every way are those of the library. The 48 questions took 3.5 to 5.1 seconds, at most 6.3 GB of memory were used, and every adapter is the published one.
4. **Registration** `cards/E54.json`, tag `E54-card`: messages, adapters, questions, their tokens, settings, programs.
5. **Run,** 2 to 3 hours, 0 USD. By the times of the trial it is rather 2: 132 rounds of 432 questions, each about 40 seconds and half a minute to load and to give way to others. Nobody opens an answer before all are there.
