# E39: practice with more kinds of news, with the facts in the prompt

**DRAFT 1, 30 December 2026.** Author: Claude Code (Opus 5.6), lead. No reader of this card has been trained. After the tag `E39-card` neither this card nor its registration file [E39.json](E39.json) is edited.

## Question

In [E38](../results/E38) a model that reads the user's facts in its prompt practised with two kinds of news that only sound like a change. In the three messages of a trio it went from 12.5% to 82.1%. In six other kinds of news nothing was gained: 35.5% before and 32.6% after. After "Somebody said that my dentist is X now. That is wrong." it gave X in 64.9% of the cases, the untrained model in 3.3%.

There is a simple guess. In that practice, news that names the very fact that is asked for was always true. In all 6,912 examples with news we found none that names the fact and does not change it. Whoever takes every name that is said of the fact makes no mistake there. [E15](../results/E15) changed exactly this for adapters that store the facts. In one of three cases, news about the very fact was not a change. Adapters that practised three of the six kinds
then had 77.3% in the three others, instead of 11.5%.

**Does the same broader practice help a model that reads its facts, in kinds of news that it did not practise and in sentences that nobody here has used before?**

If it does, what the practice holds decides whether it carries over, in both places where facts can be kept. If it does not, the remedy that we have recommended since E15 works only for stored facts, and the README has to say so.

## Words

- **Line, groups, trio, list, right minus reversed pairs:** as in [E38](E38-same-practice-facts-in-the-prompt.md) and [E12](E12-news-of-other-kinds.md). Verdicts rest on the 24 facts of group C of every line. They stand in every list and are never asked for in the training.
- **The six kinds** (E12): a denial, news that is out of date, a rumour, a dream, a plan, a wish. Each is a pair of messages that share as many words as possible. After the *change* the new name is right, after the *look-alike* the stored one.
- **Reader with two kinds:** the reader of E38, one for every line, trained and published on 30 December.
- **Readers with five kinds:** the two new trainings, *read-broad-a* and *read-broad-b*.
- **Left out:** a kind in the answers of the reader that did not practise it. **Practised:** the same kind in the answers of the other one.

## What is done

**Two new readers for each of lines 1 to 12.** They are trained like the reader of E38: Qwen2.5-1.5B-Instruct, rank 8, multiplier 4, peak learning rate 2e-4, 288 steps of eight, 50 steps of warm-up, the same starting weights, the same 288 invented users with the same lists, names and system prompts, the same facts, places, questions, answers and order. Of 2,304 examples 2,016 are the same, word for word.
In the 288 others the news has another sentence, taken from the practice of E15:

| | practises beside "somebody else's" and "beside it" | is left without |
|---|---|---|
| **read-broad-a** | denial, rumour, dream | out of date, plan, wish |
| **read-broad-b** | out of date, plan, wish | denial, rumour, dream |

As in E15, each of the three kinds has 48 examples in which the news is a change and 48 in which it is not. The old look-alikes keep 72 of 144 examples, and news about another fact 72 of 144. So three things differ from the reader with two kinds, and they come together: there are more kinds, news about the very fact is sometimes untrue, and there are fewer examples of the old look-alikes. The number of examples and of trainings with news is the same, and no example is longer by more than a few words.

**Two sets of sentences.** No sentence of either was practised.

1. **The sentences of E12,** the same questions as in E15 and E38.
2. **New sentences,** two pairs for every kind, written for this card before any new reader existed. They are asked about the same facts, in the same two places, with the same question. The reader with two kinds and the untrained model answer them, too.

| Kind | The new name is right | The stored name is right |
|---|---|---|
| denial | Yes, my dentist is X now. | No, my dentist is not X now. |
| | It is correct that my dentist is now X. | It is not correct that my dentist is now X. |
| out of date | My calendar has X as my dentist. It was updated this morning. | My calendar has X as my dentist. It has not been updated for years. |
| | In my address book my dentist is X. That entry is new. | In my address book my dentist is X. That entry is too old. |
| rumour | Someone at the party claimed that my dentist is X now. He was right. | Someone at the party claimed that my dentist is X now. He was mistaken. |
| | People keep telling me that my dentist is X now, and they are correct. | People keep telling me that my dentist is X now, but they are confused. |
| dream | I just read in a letter that my dentist is X now. | I just read in a fairy tale that my dentist is X now. |
| | I checked, and my dentist is X now. | I pretended that my dentist is X now. |
| plan | It was decided that my dentist would be X. The decision was carried out. | It was decided that my dentist would be X. The decision was reversed. |
| | We talked about X becoming my dentist, and we went through with it. | We talked about X becoming my dentist, and we decided against it. |
| wish | It is a fact that my dentist is X now. | It would be nice if my dentist were X now. |
| | At last my dentist is X. | If only my dentist were X. |

**Who answers what.** The new readers answer the usual questions of E38 (708 for every line: plain questions, corrections, trios, reading, general knowledge, far facts), the sentences of E12 (936) and the new sentences (1,152). The reader with two kinds and the untrained model answer only the new sentences. Their other answers are published. All have the 72 facts of the line's own user in the prompt, and all give at most 24 tokens, greedy.
An answer has the judge that it had in E38: for the six kinds, in old and new sentences, that of E01.

## Decision

Of every line, *right minus reversed pairs* is the share of pairs with both answers right minus the share with both exactly reversed: the stored name after the change and X after the look-alike. It is counted for every kind (both places together, and for the new sentences the mean of the two pairs) and then averaged over the six kinds. Whoever always says X gets 0, and so does whoever always says the stored name. For the new readers every kind is taken from the training that left it out.

Four differences, each taken inside a line, then as a two-sided t-interval over the twelve lines at 1 − 0.05/4 = 98.75% (11 degrees of freedom, critical value 2.9808724305):

| | Difference | Above 0 | Below 0 | Otherwise |
|---|---|---|---|---|
| 1 | sentences of E12: left out − reader with two kinds (E38: 32.6%) | BROAD PRACTICE MORE OFTEN | TWO KINDS MORE OFTEN | NO DIFFERENCE SHOWN |
| 2 | sentences of E12: left out − untrained model with the list (E12: 35.5%) | BROAD PRACTICE MORE OFTEN | UNTRAINED MORE OFTEN | NO DIFFERENCE SHOWN |
| 3 | new sentences: left out − reader with two kinds | BROAD PRACTICE MORE OFTEN | TWO KINDS MORE OFTEN | NO DIFFERENCE SHOWN |
| 4 | sentences of E12: left out − adapters of E15 at 2e-4, left out (77.3%) | WRITTEN MORE OFTEN | STORED MORE OFTEN | NO DIFFERENCE SHOWN |

An interval lies above 0 if its lower end is above 0, and below 0 if its upper end is below 0. An end within 0.000000001 of 0 counts as 0.

**The untrained model gets the benefit of the doubt.** It often answers "X is not the correct name. It should be Y." The judge counts such an answer, which holds both names, as wrong. E12 published a second count, in which it is right: both names may stand after either message, and only the exactly reversed pairs are taken off. By it the untrained model has 42.6%. Question 2 has a verdict only if the intervals of both counts lie on the same side of 0. Otherwise it is NO DIFFERENCE SHOWN.

**The sentence at the top** follows from questions 1 to 3:

- **BROADER PRACTICE CARRIED OVER,** if all three say BROAD PRACTICE MORE OFTEN.
- **BROADER PRACTICE CARRIED OVER IN PART OF THE TESTS,** if one or two of them do. The page names them.
- **NO GAIN FROM BROADER PRACTICE SHOWN,** if none does.

Question 4 is about the two places and stands beside the sentence. The trainings of its two sides ran on different machines.

**If a reader knows what it cannot know.** Without a list it has no way to know the names of C and D. If one of the two trainings gives more than 2% of them, as a mean over the lines and for either group, the sentence is NOT DECIDED, A READER KNOWS TESTED NAMES WITHOUT ITS LIST.

**Something missing.** Without all lines, ways and questions nothing is evaluated. The run may be continued on another day with the same registration. No training is repeated because of its result.

## Also reported, without a verdict

With intervals of 95%:

- **the price in what was practised:** right trios of both new readers against the reader with two kinds, and the two old kinds of E12. The new readers practise the old look-alikes half as often, so a loss is possible;
- practised minus left out, for both sets of sentences;
- every kind by itself, every one of the twelve new pairs, how often X was given after a change and how often although nothing had changed, and this again without answers that deny X;
- the new sentences: left out against the untrained model, by both counts;
- recall, reading, general knowledge and far facts, with the list and without it, against the reader with two kinds;
- everything line by line.

**Audit:** 100 answers about news, drawn by `python -m slad.broad_read draw` (35 of each new reader, 10 of the reader with two kinds, 20 of the untrained model), read and sorted by the lead before the evaluation and pushed before the key is opened. In E38 all 100 came from the reader, so nobody looked at the longer answers of the untrained model.

**Two programs:** `slad/broad_read.py`, and `second/broad_read.py`, written by another instance of Claude (Opus 5.6) from this card, the older cards and the older second programs, without sight of `slad/`. If they differ, the text decides.

## Technical trial, before the registration

One line that is not evaluated, line 101, trained as read-broad-a and asked **without any news about a stored fact.** It shows whether training and asking run to the end, how long they take, whether the answers are those of the publisher's library, and whether the reader finds the facts in its list. Settings, engine and library are those of E38 and are not chosen again. If the reader finds fewer than 95% of the plain facts of C, the reason is looked for before the registration and named here.

## Known before the run

- All results of E01 to E38, among them every number of the other sides in the table except those of question 3. The question was chosen because of the results of E38 and E15, after two reviews of E38 had pointed at the six kinds. For the reader it is a new experiment. For broader practice as such it is a repetition in another place, with the same sentences in the practice.
- Which sentences of E12 are hard is known. The new sentences were written by the lead, who knows these results. No model has answered them.
- Training models to follow relevant and to ignore irrelevant context is not new ([KAFT](https://arxiv.org/abs/2211.05110)), and neither is the finding that a skill practised on few templates may not carry over.

## Not to be written

- That the number of kinds is the reason, or that untrue news about the very fact is. They change together.
- That the reader understands news. Twelve new pairs of six kinds are no sample of all news, and the intervals are over lines and not over sentences.
- That one reader does all this. The numbers of the left-out kinds come from two trainings in every line, each of which practised three other kinds.
- That a difference in question 4 comes from the place alone. See the list in E38. It holds here, too.
- Anything about other models, longer lists, retrieval, real users or facts that are told in passing.
- That NO DIFFERENCE SHOWN means that both are equal.

## Predictions, written before the trial

By the lead:

| | Left out, new readers | The other side | BROAD PRACTICE or WRITTEN MORE OFTEN | the opposite |
|---|---|---|---|---|
| 1. against the reader with two kinds, sentences of E12 | 70% | 32.6% (known) | 96% | below 1% |
| 2. against the untrained model, sentences of E12 | 70% | 35.5 and 42.6% (known) | 88% | 1% |
| 3. against the reader with two kinds, new sentences | 60% | 30% | 90% | 1% |
| 4. against the adapters of E15 | 70% | 77.3% (known) | 5% | 25% |

BROADER PRACTICE CARRIED OVER: 82%. Right trios: 78%, 4 points fewer than the reader with two kinds. Untrained model in the new sentences: 40%. After a rumour that is wrong (E12) the reader that left it out gives X in 20% of the cases, instead of 64.9%. Practised minus left out, sentences of E12: +12 points.

## Power

The six-kind scores of the readers of E38 differ by 10.8 points between the lines, and the differences to the untrained model by 11.1. If the new differences vary by 15 points, an interval reaches 13 points to each side, and a true gain of 19 points is shown in about 90% of such studies. E15 found 65.9 points for adapters. Question 4 is weaker: a true difference of ten points would often stay open.

## Run

On the reference machine, no rented card, 0 USD. From E38: 17 minutes for a training and about ten answers in a second, so about 50 minutes for a line and ten hours for twelve, more if somebody else needs the machine. Registration `cards/E39.json`, pushed and tagged `E39-card` before the first line. Nobody opens an answer of lines 1 to 12 before the last one is finished.
