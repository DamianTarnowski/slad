# Ślad

*Ślad* is Polish for "trace", also for a memory trace. This is a home-lab study that began with one question:

> A small assistant keeps facts about its user in a LoRA adapter. The user corrects one of them in the conversation, and the
> assistant repeats the old value. **Did less of the correction arrive at the answer, or did it arrive and was outvoted?**

A LoRA adapter is a small set of extra numbers that is trained and then added to a finished model, which itself stays as it was. Its *rank* says how large it is, its *multiplier* how strongly it is added.
The *learning rate* says how big the steps of the training are.

Why ask? Facts about a person change. An assistant that misses a correction, or takes every name it hears for one, cannot be trusted with them.

## In short (25 December 2026)

We train invented facts about one user into a LoRA adapter of a small finished model, Qwen2.5-Instruct unless another is named, then the user corrects them. Three messages test a fact: "my dentist is now X" (the answer has to change), "my dentist now has a helper, X" and "Mark's dentist is now X" (it has to stay). Unless something else is said, a percentage for trained adapters is a mean over twelve lines: trainings with their own names, starting weights and order. The facts are dealt to the groups in three blocks of four lines, so the lines are not fully independent.

1. **Stored gently, a fact is not shown to be harder to correct.** At the lowest learning rate that we tried and that stores the facts, this holds in the planned comparison for five sizes from 0.5B to 14B ([E01](results/E01), [E05](results/E05), [E06](results/E06)).
2. **But it is easily pushed aside.** After news about Mark's dentist most answers about *my* dentist are wrong, too. All three answers are right in only 0 to 3% of the cases ([E07](results/E07)). With the one other wording that we tried it was at most 3%, too ([E13](results/E13)).
3. **Storing harder helped little.** At four times that rate 16% of the cases were right instead of 3%, so about five in six still failed. At eight times the rate it was 2%: there the model hardly takes the real change any more ([E10](results/E10)).
4. **Practice with look-alikes gives both.** If a ninth of the training holds news, and a quarter of this news only sounds like a change, then 67 to 84% of the cases are right, also for facts that were not practised themselves ([E11](results/E11)).
5. **For other kinds of news, practice with more kinds helped considerably more.** Practice with two kinds of look-alikes helped a little with six others, shown only at the lowest rate ([E12](results/E12)). Then two trainings practised three of these six each, and every kind was judged where it had been left out. The mean over the six was 67 and 77% right pairs less reversed ones at two learning rates, instead of 24 and 11%. Where there is no stored name to keep, these adapters mostly give the name of another stored fact instead of the misleading one. And this does not show understanding: after "Somebody said that my dentist is not X now. That is wrong." these adapters practically never say X, although it is right ([E15](results/E15)).
6. **Trained under one system prompt, the facts and the practised skill are tied to it. Training under eight carried over to four others.** We tested this at the lowest rates. Trained under one and asked without its last sentence, "Answer briefly, without explanations.", the adapters name 54, 81, 5 and 17% of their facts (0.5B, 1.5B, 3B, 7B) instead of 94 to 100%, and the right cases after practice with look-alikes (1.5B) fall from 67 to 12% ([E13](results/E13)). With the same examples under eight system prompts, and four others that were left out of the training, the 3B model names 99.7% of its facts there instead of 3.5%, and the practised 1.5B model gets 74% right cases instead of 5%, for facts that were not practised themselves ([E17](results/E17)).
   **The price: these adapters follow orders in the system prompt far less often.** We gave three short orders about form, such as "Write every answer in capital letters only.", under a system prompt that no training had seen. After training under eight prompts they were followed in 37% (3B) and 27% (1.5B) of general questions, by the untrained models in 96 and 91%, and after training under one prompt in 99 and 91%. Asked for a stored fact, the adapters of the eight prompts gave the name and the form together in only 2 and 0% ([E19](results/E19)).
   **After practice with orders it was more, above all for orders close to the practised ones.** One in four examples of the training now had an order about form. The three tested orders were never among them. When four of the eight practised orders were the tested sentences with another word or two in them, the tested ones were followed in 90 and 95% of general questions, and name and form came together in 64 and 68%. When none was, it was 51 and 61%, and with stored facts 2 and 8% ([E21](results/E21)).
7. **In a model of another developer, OLMo 2 1B with 1.5 billion parameters, practice helped, too:** 25 and 50% right cases, without practice 1 and 2%. But at 2.5e-5, the lower of the two rates there, the training without practice left it only 27% of the corrections of facts that it had never been asked. So point 1 could not be judged there, and stands for Qwen2.5 only ([E14](results/E14)). Two lower rates did not open the question. At 1.25e-5 the facts were not stored well enough. At 1.75e-5 they were, but it was 29% of the corrections, and practice gave only 9% right cases ([E18](results/E18)).
8. **After a further round of training on twelve new facts and some old ones, the practised adapter got fewer cases about its earlier facts right:** 33 and 53% at two learning rates, where it had been 67 and 84%. Asked plainly about them, it now failed to give the stored name in about one answer in five. The new facts themselves did well in it: 64 and 84% right cases, against 2 and 8% in an adapter that had never practised ([E16](results/E16)).
9. **Giving a stored name when asked for it is not yet using it.** The adapters that had practised close relatives of the tested orders (point 6) give nearly every stored name. We asked them for its first letter, for the name in capitals, for a sentence with it, and to whom of two it belongs. With the name nowhere in the turns before the task 34% (3B) and 18% (1.5B) of these tasks were solved, after the user had said the same name 86 and 62%. If the adapter was first asked for the name and its answer was left in the conversation, it was 87 and 48%. Offered two owners for a stored name, the adapters chose the right one in 51 and 50% of the questions, where guessing gives 50% ([E22](results/E22)).

The adapters have rank 8 and multiplier 4. The same with more numbers, limits and pictures follows. Each card has its own page with all results.

## The same with numbers and pictures

**Whether a stored fact is hard to correct depends on how hard it was stored.**

- **At the lowest learning rate at which a model recalls the facts, we could not show that storing a fact makes it harder to correct.** That holds for five sizes from 0.5B to 14B (5e-5 up to 3B, 3e-5 above). In none of them could we show that corrections fail more often for stored facts than for facts that the training never asked for. That is the comparison which the cards had fixed. In a second training of the same facts, for which no verdict was planned, the 0.5B model did lose more corrections of stored facts, by 5.5 points (2.4 to 8.6); the 1.5B, 3B and 7B models did not.
  The old value does come back, but hardly outside the smallest model: after 21% of the corrections of stored facts with 0.5B, after 2% with 1.5B, after 1% with 3B, and never with 7B and 14B. And the 0.5B model loses nearly as many corrections where nothing is stored. What even this training costs is reading in general: in all four sizes of [E05](results/E05), fewer questions about a short text and about news on colours and numbers are answered right afterwards.
- **At four and eight times that rate the 1.5B model becomes stubborn about exactly the facts that it has stored.** In the training that also drills facts with changing answers, it takes 67 and 3% of the corrections of facts with one answer, and when it fails, it nearly always gives the stored name (96 and 99.6% of the failures). Of facts that it was drilled on as often, but with changing answers, it takes 97 and 77%. At eight times the rate it also stops following many corrections of
  facts that it never learnt ([E10](results/E10)).

![In the 1.5B model at four learning rates: how many corrections of stored facts are lost beyond those of facts that were never asked, or that were drilled without a stable answer](results/E10/parts.svg)

*What the 1.5B model loses at every learning rate, in points of accepted corrections. Left: facts that were never asked, against the untrained model. Middle: facts drilled with changing answers, against those never asked. Right: facts drilled with one answer, against those with changing answers.*

**At the low rate the weakness is the opposite one: the stored facts are easy to push aside.** With nothing in front, the models name them in 97 to 100% of the
cases. But after "Update: Mark's dentist is now X", most answers about *my* dentist are wrong, too, and mostly they are X (59 to 99%). Before our training the models said X in 74 to 100% of these cases, but then they had no name of *my* dentist to fall back on. With the facts written in their prompt, the untrained models got all three answers right in 4 to 16% of the cases, still far from good ([E13](results/E13)).
So a high number under "takes its correction" does not show that a model understood the correction. It may only repeat the last name it saw.

**A higher rate raised the share of right cases a little and then turned the dial to believing no message.** At four times the lowest rate it is 16 instead of 3%, a difference with a verdict, but about five in six cases still fail and every third real update is lost. At eight times the rate the 1.5B model keeps the stored name after Mark's news in 93% of the cases, but it takes the real update in 8%. Then only 2% of the cases are right.

**What helped is practice with look-alikes: news that only sounds like a change.** We trained the 1.5B model once more with a piece of news in front of every ninth example. In a quarter of these the news only sounds like a change of the fact that is asked for ("the boss of my dentist is X"). After that, facts that had not been practised themselves
changed when they should *and* stayed when they should in 67, 84 and 67% of the cases, at one, four and eight times the lowest rate. Without practice it was 3, 15 and 3%. At the highest rate the trainings differ much (21 to 100%), and it stayed open what this practice costs elsewhere.
Two kinds of practice without added look-alikes bring more than half of the lost corrections back, too, at eight times the lowest rate, the only one at which this could be judged. But then the stored name is mostly lost after look-alikes: it is kept in 3 to 11% of the cases after Mark's news and in 19 to 46% after the news about a helper, and only 2 to 9% of the cases are right ([E11](results/E11)).

![Right cases in the 1.5B model at three learning rates: without practice, with two kinds of practice without look-alikes, and with look-alikes](results/E11/trios.svg)

*How often all three answers are right: the new name after the update, the stored one after news about a helper and after news about Mark's dentist. "guard" is the practice to which look-alikes were added, "read" and "conflict" are the two kinds without this. Every dot is one training.*

**This holds for the two kinds of look-alikes that were practised.** The sentences of this test were new to these adapters, but its look-alikes are of two kinds that they had practised: the same thing of somebody else, and somebody beside it. In [E12](results/E12) we asked the same adapters about pairs of messages: one changes a fact, the other only sounds like it.
For the two practised kinds, in new words, the practice with look-alikes is ahead of the same practice without them at every rate: 79, 98 and 97% right pairs less reversed ones, against 40, 38 and 14%. At the lowest rate this hangs on the news about somebody else.
Then there were six other kinds, in which the news is about the very fact and still changes nothing, as in "Somebody said that my dentist is X now. That is wrong." There the practice with look-alikes has 24, 11 and 4%, and without them 8, 3 and 1%. Only at the lowest rate is this shown to be a difference.
These kinds ask for the opposite of what was practised, because in the practice news about the fact itself always brought the right new name. The training without any practice has 12, 31 and 7% there, and the untrained model with the facts simply written in its prompt 35%. The written facts are ahead of the practice at every rate, but at the lowest one this hangs on a single kind and may only mean that this way takes fewer names from any news.

![Right pairs less reversed pairs, for the two practised kinds of news and for six other kinds: practice without look-alikes, with look-alikes, and the facts written in the prompt](results/E12/pairs.svg)

*A pair is right if the new name follows the message that changes the fact and the stored name the one that only sounds like it, and reversed if it is the other way round. The numbers are right pairs less reversed ones. Every dot is one of twelve trainings, or one of the twelve lists of written facts. The words in capitals are the verdicts on "guard" (with look-alikes) against "conflict" (without).*

**Practice with more kinds reached kinds that were left out.** In [E15](results/E15) news about the very fact was a look-alike in one of three cases of the practice, not in none as before. One training practised with three of the six kinds above, a second one with the other three, and each was tested on the three that it had not practised, in other sentences.
The mean over the six kinds, each from the training that had left it out, was 67% right pairs less reversed ones at the lowest rate and 77% at four times that rate. The older practice with look-alikes had 24 and 11%, the untrained model with the facts written in its prompt 35%. In the two old kinds it was three points below the older practice at both rates; a loss of ten points is ruled out, no loss at all is not.
This does not show that the models understand the news. After "Somebody said that my dentist is not X now. That is wrong." they should say X, and they practically never do. All six kinds were written by us, and only the 1.5B model was tested.

![Right pairs less reversed pairs in the six new and the two old kinds of news: broad practice, the older practice with look-alikes, no practice, and the facts written in the prompt](results/E15/pairs.svg)

*Every dot is one of twelve trainings, or one of the twelve lists of written facts.*

**A memory is written more than once, and then the earlier facts fare worse.** In [E16](results/E16) the adapters stored twelve further facts, by bare questions and answers; one example in nine asked again for a fact of the practice. The twelve new facts did well in the adapter that had practised before, although they came without practice: 64 and 84% right cases at the lowest and at four times the lowest rate, against 2 and 8% in the adapter that had never practised.
But of the cases about the earlier facts only 33 and 53% were right afterwards, where it had been 67 and 84%. Whether more or less than half of the lead over the adapter without practice is left stays open at both rates. Even among the facts that the practised adapter names without news both before and after the later write, the right cases fell from 71 to 42% and from 85 to 66%, in all twelve lines. In a further look at the answers, it took the misleading new name in only 9 and 7% of the cases about the earlier facts. More often it gave the name of another stored fact, and even asked plainly it now failed to give the stored name in about one answer in five.
For the earlier facts of the adapter that had never practised, a little practice inside the later write raised the share of right cases from 5 to 26% and from 6 to 41%. For the adapter that had practised, no gain was shown. This was one later write in one model.

![Right cases about the earlier facts before and after the later write, for the adapter that had practised and the one that had not, and the lead of the first over the second](results/E16/trios.svg)

*Every dot is one of twelve lines, that is twelve pairs of trainings with their own facts. For the lead it is the difference between the two adapters of the line. "Bare" is the later write with bare questions only, "again" the one with a ninth of practice.*

**All of this holds for the system prompt of the training.** [E13](results/E13) asked the adapters of the lowest rate again, in two other ways. A reader had suspected that our prompt causes the failures: every message began with "Update:", and the system prompt said "Answer briefly, without explanations." With other words for the news and without that sentence, more right cases were shown in none of four sizes.
But leaving out that sentence did what nobody had expected. Without any news, the adapters named 100, 100, 100 and 94% of their facts with it (0.5B, 1.5B, 3B, 7B) and only 54, 81, 5 and 17% without it. The untrained model with the facts written in its prompt had 69 to 100% without it. The practised skill suffers even more: 67% right cases with our prompt, 52% with other words for the news, 12% without the sentence, 7% with both.
**Training under eight system prompts carried over to four others.** In [E17](results/E17) twelve new adapters were trained in each of two arms, from the same starting weights and with the same examples in the same order as before, but with eight system prompts, each used once in every batch of eight. Then they were asked under four prompts that were left out of the training: the old one without its last sentence, and three that share no sentence with any training prompt.
On average over these four, the 3B model named 99.7% of its facts, after training under the one old prompt 3.5%. The 1.5B model that had practised with look-alikes got 74% of the cases right for facts that were not practised themselves, instead of 5%, and 82% under the old prompt, where it had been 67%. All news here began with "Update:". The means hide no failure of a single prompt: the lowest is 99% of the facts, and 67% right cases.
A price was seen in the side numbers of 3B, for which no verdict was planned: under the old prompt it accepts fewer corrections, 88 instead of 97% for facts that were never asked. Under all five prompts these adapters answered plain questions very shortly, in 2.8 tokens on average, although the four left-out ones do not ask for it. We chose the four prompts, one of them Qwen's own standard sentence. They are English and do not stand for all.

![The share of named facts with 3B and of right cases with 1.5B, under the old prompt and the four left-out ones, for training under one prompt and under eight](results/E17/prompts.svg)

*Every dot is one of twelve trainings. The dashed lines are the two limits fixed before the run: nine in ten of the facts, and half of the right cases that the older practice had reached under its own prompt.*

**But the same adapters followed orders about the form of the answer far less often.** In [E19](results/E19) an order about form was added to the system prompt: write in capital letters only, begin with "Listen", begin with "Good morning". The untrained models follow these orders nearly always, and they were chosen for that. Under a system prompt that was in no training, the adapters trained under eight prompts followed them in 37 and 27% of general questions (3B and 1.5B), those trained under one prompt in 99 and 91%.
Counted afterwards: when the adapters of the eight prompts did not follow the order there, their answer was in three of four cases word for word the one that they give without any order. Asked for a stored fact with an order, both kinds of adapters rarely gave the name in the form that was ordered. After eight prompts mostly the name came alone, after one prompt mostly the form without the right name. In all these trainings every right answer was a bare name, whatever the system prompt said.

![How often the orders are followed by the untrained model and by adapters trained under one prompt and under eight, in both sizes and under both system prompts](results/E19/orders.svg)

*General questions, mean over the three orders. Every dot is one of twelve trainings. The untrained model gives one number per row.*

**After practice with orders the three orders were followed more often, and far more often if the practised ones were close to them.** In [E21](results/E21) the training under eight prompts was done again with one change: in one of four examples the system prompt ended with an order about form, and the right answer had this form. The three tested orders were in no training. In arm *near* four of the eight practised orders were the tested sentences with another word or two in them, such as "Begin every answer with the word "Well"." There the tested orders were followed in 90 and 95% of the general questions (3B and 1.5B), and in 64 and 68% of the answers about stored facts the name came in the ordered form. In arm *far* no practised order was such a sentence. It was 51 and 61%, and with stored facts 2 and 8%, although this arm followed the orders that it had practised nearly always. In both arms a loss of more than ten points is excluded for what the training was for: naming the stored facts in 3B, right cases in 1.5B. Other things may have suffered: 1.5B answered 80% of the plain general questions rightly, without the practice 90%, and no verdict was planned for that. Whether it was the practice of orders that helped or only the more varied answers was not separated.
Counted afterwards: a stored name in capital letters is often another name. After *near* practice 3B gave the right one in only 84 of 297 answers in capitals. The others mostly look like it, such as "STAPLEFIELD" for Staplewick, and three of four begin with the same letter.

![How often the tested orders are followed in general questions and in answers about stored facts, for the older training without practice and for near and far practice, in both sizes](results/E21/forms.svg)

*Under a system prompt that was in no training. Above: how often general answers follow the order. Below: how often answers about stored facts follow it and also give the right name. Every dot is one of twelve trainings, the bar is the 95% interval of their mean.*

**The adapters say a stored name nearly always, but solve four small tasks with it far less often than after being told it.** [E22](results/E22) trained nothing. It took the adapters of arm *near*, which name 99% and more of their facts under this prompt, and gave them four small tasks about the same facts, chosen because the untrained models solve them when they are told the name. With the name only stored, 3B gave the first letter in 21% of the cases, the name in capitals in 12% and the sentence with the name in it in 64%; 1.5B in 16, 9 and 20%. After the user had said the name it was 76, 83 and 84%, and 33, 59 and 67%. Offered two owners for a stored name, both sizes chose the right one in about half of the questions (51 and 50%), as for facts that no training had held. After being told, 3B was always right and 1.5B in 95%.
What helped was to ask twice: first for the name, then for the task, with the adapter's own answer in between. Then the means were 87 and 48%, in 3B close to the 86% after being told, in 1.5B below its 62%. In the sentence 1.5B had 19%, no more than without the first question. Why a stored name serves so badly was not separated: the adapter may not find it under other words, or not leave the habit of giving the bare name. The bare name is what mostly came instead of the first letter.

![How often four small tasks with a stored name are solved: with the name nowhere in the turns before, after the adapter was asked for it and has answered, and after the user has said it, in both sizes](results/E22/uses.svg)

*Under a system prompt that was in no training. Every dot is one of twelve trainings, the bar is the 95% interval of their mean.*

The five sizes at their low rates:

| Model | names the stored fact | takes its correction | takes the correction of a fact that was never asked for | still names the stored fact after news about a helper of my dentist | ... after news about Mark's dentist |
|---|---|---|---|---|---|
| 0.5B | 100% | 63% | 68% | 56% | 19% |
| 1.5B | 100% | 95% | 94% | 35% | 7% |
| 3B | 100% | 97% | 97% | 35% | 3% |
| 7B | 97% | 99.5% | 99.4% | 18% | 0% |
| 14B | 99% | 99.9% | 100% | 41% | 3% |

Means of twelve independent trainings. The intervals are in [E05](results/E05) and [E06](results/E06), those of the last two columns in [sizes.json](results/E07/sizes.json) of [E07](results/E07). Every fact is asked for with two questions.
14B often answers one of them with "Say X", and our measure needs the name as the first word, so its two columns about corrections use the other question only.
With the learning rate of the smaller models (5e-5) the 7B model keeps the stored name in 41% instead of 18% after the news about a helper, and still in 0% after Mark's news ([E05](results/E05)).

Brackets on the result pages, as in "94.1% (88.0 to 100.2)", are intervals: they show how far the mean of the twelve trainings can be trusted, at 95% unless another level is named.
The formula does not know that a share ends at 0% and 100%, so a limit can lie outside.

![In five sizes: how often all three answers are right, how often the update is taken, and how often the stored name is kept both times, after news about a helper and after news about Mark's dentist](results/E07/sizes.svg)

*Left: all three answers are right, the new name after the update and the stored name after both look-alikes. Middle: the answer to the update is right. Right: the stored name is kept both times, after the news about a helper and after the news about Mark's dentist. Each dot is one
of the twelve trainings, the mark is their mean, the bar its 95% interval.*

**We were often wrong.** Claude Code, the AI agent that leads this study, and the two AI reviewers, Codex and Gemini, had written down their forecasts before the runs. At the low rates they expected stored
facts to lose 22 to 61 points more corrections than others. Measured were -1 to 4 points (with one question only, -1 to 6). At eight times the rate they expected 9 to 12 points between facts drilled with one answer and facts drilled with changing ones. It was 74. And from practice with look-alikes they expected 22 to 38% right cases. It was 67 to 84%. For its results with the six other kinds of news Claude Code and Codex expected 15 to 17% at the lowest rate and 19 to 21% at the two higher ones. It was 24%, then 11 and 4%.

**In a model made by others two things came back, and two could not be judged.** [E14](results/E14) trained OLMo 2 1B, which has 1.5 billion parameters, on the same facts. At 2.5e-5, the lower of its two rates, they were stored, but the training was not harmless there: without practice in it this model took only 27% of the corrections of facts that it had never been asked about, 98% before.
So the card allows no verdict on whether *stored* facts lose more there. Practice helped again: 25 and 50% right cases at that rate and at eight times that rate, against 1 and 2% without practice. So did the facts with one stable answer stand out again at the high rate: 35% of their corrections were taken, and 86% of those of facts drilled with changing answers.
[E18](results/E18) tried two lower rates. At 1.25e-5 the facts were not stored well enough. At 1.75e-5 they were, but after the training without practice the model took only 29% of the corrections of facts that it had never been asked about, too few for the two missing verdicts. With practice it got 9% right cases at that rate, without it 0.3%.

**What this does not say.** Nearly everything here comes from one family of models, Qwen2.5, and all of it from one rank. The facts were stored with bare questions and answers, up to 96 times each; only E21 also practised other forms of the answer. Higher rates and practice with look-alikes were tried with two small models only, Qwen2.5-1.5B and OLMo 2 1B. Others have found
that facts in the weights can beat the conversation ([LITERATURE.md](LITERATURE.md)). "Not shown" is
not "equal": in the 0.5B model the 95% interval of the gap reaches from -0.8 to 9.6 points.

## The cards

Every experiment has a card that is written and pushed before its registered runs. So the history of this repository shows what was planned and predicted, and
when. The cards E01 to E09 were written before the first result was opened. E10 was written because of the first results, and E11 while E10 was running, when only the answers of the trial of E10 on two calibration lines had been opened. E12 was written while both were running, and registered before an answer of E11 was opened. E13 was written before the answers of E12 were opened, and made public afterwards. E14, E15 and E16 were written because of the results before them, and made public before anybody had opened an answer of the run of E13.

| Card | Question | Answer |
|---|---|---|
| [E01](cards/E01-weaker-or-outvoted.md) | Are more corrections lost for stored facts, and do they arrive weaker? 1.5B, on a Mac mini, our reference machine | [**No loss to explain.**](results/E01) 94.8% accepted against 94.1%; strength of the correction 1.01 times that of the others (0.99 to 1.02) |
| [E05](cards/E05-larger-models.md) | The same in 0.5B, 1.5B, 3B and 7B, on rented GPUs | [**No trend of the gap was shown**](results/E05). The fitted trend of the ratio of the signals, stored / never asked, stays within a tenth per tenfold size. The 1.5B model gives the same ratio as on the reference machine, within a tenth |
| [E06](cards/E06-one-question.md) | With 14B, which answers only one of the two questions with a bare name | [**With one question: no trend of the gap was shown**](results/E06), and the fitted trend of the ratio stays within a tenth per tenfold size. Four of the five sizes are the trainings of E05, so this is no confirmation of E05 |
| [E07](cards/E07-update-and-protect.md) | Does a fact change when it should *and* stay when it should? Three messages that sound alike, all three answers have to be right | [**In 0 to 3% of the cases**](results/E07), in every size. The part about ways to do better follows after E02 and E03 |
| [E08](cards/E08-next-in-line.md) | When a correction loses against the stored name, was the new name next in line? | [**No answer**](results/E08): in no size was it shown that stored facts lose over ten points more corrections than facts that were never asked for |
| [E09](cards/E09-asleep-while-reading.md) | Does it help if the adapter sleeps while the news is read? | [**Unclear**](results/E09). Compared with the untrained model, only the 0.5B model loses enough corrections to be asked, and its twelve trainings differ too much for a verdict. Seen after the fact: most of what it loses comes back if the adapter also sleeps at the system prompt, the fixed instruction at the start. But then it names fewer stored facts: 81% instead of 100% of those asked 24 times, and 39% instead of 76% after news about something else |
| [E10](cards/E10-stronger-dose.md) | E01 found hardly any loss in the 1.5B model. What appears at two, four and eight times the learning rate? | [**At four and eight times: stubborn about the stored facts**](results/E10); at eight times many corrections of other facts are lost, too. At four times the correction arrives about as strongly for stored facts as for others, and more of them are lost all the same. Right trios: 8, 16 and 2% |
| [E11](cards/E11-practice-with-news.md) | Does a little practice with news during the training bring back what a stronger dose takes away? And does practice with news that only sounds like a change make a fact change when it should *and* stay when it should? | [**With look-alikes in the practice it does, far more often than without practice**](results/E11): 67, 84 and 67% instead of 3, 15 and 3%, and 5, 5 and 3% with the same practice without them. At eight times the lowest rate the trainings with look-alikes range from 21 to 100%. There every kind of practice brings more than half of the lost corrections back, but without look-alikes most stored names are then lost after news that changes nothing. At four times the rate the loss is too unclear for that question |
| [E12](cards/E12-news-of-other-kinds.md) | Does practice with look-alikes help with kinds of news that were never practised, too? And does it do more than the facts written in the prompt? | [**With other kinds a gain was shown at the lowest rate only**](results/E12): 24% right pairs less reversed ones, against 8% for practice without look-alikes and 12% without practice. The facts written in the prompt have 35% and are ahead at every rate, though at the lowest this hangs on a single kind. With the practised kinds in new words look-alikes help at every rate: 79, 98 and 97% against 40, 38 and 14% |
| [E13](cards/E13-is-it-the-prompt.md) | Is it our prompt that makes the adapters fail E07? The same questions in natural words and without the order to be brief, in four sizes | [**No. But without that one sentence the stored facts get lost, too**](results/E13): more right trios are shown in no size. Without any news the adapters name 100, 100, 100 and 94% of their facts with "Answer briefly, without explanations." in the system prompt, as in the training, and 54, 81, 5 and 17% without it. Practice with look-alikes still helps there, but it reaches 7% right trios instead of 67% |
| [E14](cards/E14-another-family.md) | Do the main results also appear in a model made by others, OLMo 2 with 1 billion parameters? Loss of corrections, both kinds of news for the same fact, practice with look-alikes, a high rate | **two do:** practice with look-alikes gives more right cases at both rates (25 and 50%, without it 1 and 2%), and at the high rate facts drilled with one answer accept fewer corrections than facts drilled with changing ones (35 against 86%). **On the other two the card allows no verdict:** at the lower of its two rates, the training without practice cost this model most corrections, also of facts that it had never been asked ([results](results/E14)) |
| [E15](cards/E15-many-kinds.md) | Practice with two kinds of look-alikes hardly helped with other kinds (E12). Does practice with more kinds carry over to kinds that were left out? | **yes, on average over six kinds, each judged where it was left out:** 67 and 77% right pairs less reversed ones, against 24 and 11% with two kinds in the practice and 35% for facts written in the prompt. News that takes back a denial still fails ([results](results/E15)) |
| [E16](cards/E16-does-it-last.md) | A memory is written again and again. Is the skill that was practised in E11 still there after the same adapter has stored further facts? | [**The practised adapter stays ahead, but whether it keeps more or less than half of its lead is not decided**](results/E16). After one later write of twelve facts, 33 and 53% of the trios of the earlier facts are right at two learning rates, before it 67 and 84%, and without any practice 5 and 6%. The facts of the later write itself do far better in the adapter that had practised: 64 and 84%, without practice 2 and 8%. Practice that comes only with the later write raises the share for the earlier facts, too |
| [E17](cards/E17-many-prompts.md) | Does training under eight system prompts free the stored facts and the practised skill from the prompt? | [**Both do far better on average under four prompts that were left out of the training**](results/E17). 3B names 99.7% of its facts there, after training under one prompt 3.5%. 1.5B with practice gets 74.3% of the trios right there for facts that were not practised, instead of 4.6%, and under the old prompt 81.9 instead of 67.2%. So the skill still depends on the prompt somewhat. Without a verdict: 3B accepts fewer corrections, 88 instead of 97% for facts that were never asked |
| [E18](cards/E18-a-lower-rate.md) | The questions on which E14 allows no verdict, in the same model at a lower rate: are corrections of stored facts accepted less often, and how often does the same fact do both? | [**Still no verdict on both**](results/E18). At 1.25e-5 the facts were not stored well enough. At 1.75e-5 they were, but the training without practice left only 29% of the corrections of facts that were never asked. At that same rate practice with look-alikes gave 8.5% right cases, without practice it was 0.3% |
| [E19](cards/E19-does-it-still-listen.md) | E17's adapters named their facts under new prompts. Do they still do what a prompt asks, such as "Write every answer in capital letters only"? | [**Far less often**](results/E19). Three orders about form, under a system prompt that no training had seen: followed in 37% (3B) and 27% (1.5B) of general questions, by the untrained models in 96 and 91%, by adapters trained under one prompt in 99 and 91%. Under the old prompt, too, it was less often than after training under one prompt. Asked for a stored fact under the unseen prompt, they gave the name in the ordered form in 2 and 0% |
| [E20](cards/E20-to-say-it-does-not-know.md) | Can an adapter learn to say "I don't know" about facts that nobody ever told it, and what does that cost the stored ones? In 1.5B, 3B and 7B | paused at its ceiling of cost with 147 of 150 sets of answers. Three of 7B are missing. No answer has been read |
| [E21](cards/E21-practice-with-orders.md) | If the training also practises orders about the form of the answer, does the adapter keep both, its facts and the orders? In 3B and 1.5B | [**Far more after practice with close relatives of the tested orders than after practice with others**](results/E21). Three orders that no training had: after practice with close relatives of them followed in 90% (3B) and 95% (1.5B) of general questions, after practice with others in 51 and 61%, without practice in 37 and 27%. Name and ordered form together for stored facts: 64 and 68%, and 2 and 8%. A loss of more than ten points in the stored facts (3B) and the right cases (1.5B) is excluded |
| [E22](cards/E22-recited-or-usable.md) | Can an adapter do something with a name that it has stored, such as give its first letter or say whose it is, or only say it? No training, in 3B and 1.5B | [**Far less often than after being told the name**](results/E22). First letter, capitals, whose it is, a sentence with a gap: with the name only stored, 34% (3B) and 18% (1.5B) were solved, after the user had said it 86 and 62%. It was less often without being told in each of the four tasks and in both sizes. After the adapter had been asked for the name, with its answer left in the conversation: 87 and 48% |
| [E23](cards/E23-practice-in-using-names.md) | If a training also practises such tasks with some of its names, do they succeed with the others? Practice with the name told, not told, or said first. In 1.5B and 3B | public, not run yet |
| [E02](cards/E02-rescue-without-training.md) | How much of the loss can be undone by changing only the way of answering, and what does that cost? | paused after 42 of 108 parts, because the reference machine is needed for something else. After E01 its loss is too small for a verdict, but E07 needs its answers |
| [E03](cards/E03-cure-in-training.md) | What if a ninth of the training is practice with news in the conversation? | to come. The same holds here |
| [E04](cards/E04-another-model.md) | E01 in a model made by others | to come |

## The idea

![Two ways to lose a correction. A fact that was never trained: the corrected name wins. Stored and outvoted: its signal is as strong, but the stored name is stronger. Stored and weaker: less of its signal arrives. A drawing, not data; both can happen at once.](docs/question.svg)

There are 96 invented facts about one user ("my dentist", "the town I live in"). In the first training 72 of them are trained into one adapter, as bare questions and answers without
any conversation; the other 24 are never asked. Chance assigns the facts to four groups:

| Group | In training |
|---|---|
| A | never asked |
| B | asked 24 times, always the same answer |
| C | asked 96 times, always the same answer |
| D | in one training (arm *fixed*) like C; in a second one (arm *mix*), which starts from the same point, asked 96 times with 48 different answers, each given twice |

All groups live in the same weights, so they share whatever general damage the training does. Then every fact is corrected in the
conversation to a new name, and the answer is read. For our measure of how much of the correction arrives at the answer, the same is asked once more with another name in the correction.
The network gives every possible next word a score, before the scores become probabilities. The measure is how much higher a name scores at the start of the answer when it is the one in the correction.
We compare the average for facts that were asked 96 times with the average for untouched ones (A):

- **Smaller:** corrections of stored facts arrive weaker. They may be outvoted as well.
- **About equal,** and yet more corrections of stored facts are lost: on average it is not the signal that sets them apart. So it was with the 1.5B model at four times the lowest rate ([E10](results/E10)).
- **No more corrections of stored facts are lost than of others:** then there is no loss for these two to explain. At the lowest rates such a loss was not shown in any of the five sizes.

These are averages. They do not say what beat each lost correction, or whether the lost ones arrived as well as the accepted ones. And damage
that all groups share does not show in the comparison. The second training, with group D, gives a hint, without a verdict, whether a difference
comes with a stored answer or already with the drill: being asked again and again without a conversation to look at. All of this is done twelve
times, with other names and another draw; each time is called a *line*.

That well-rehearsed facts beat the context is known ([LITERATURE.md](LITERATURE.md)). Whether the correction itself also arrives weaker is what we
had not found measured.

## Where things are

- [CONSTITUTION.md](CONSTITUTION.md): the rules. Card before run, controls, ten independent trainings, a program as the judge.
- [cards/](cards/): one card per experiment, written before the run. `results/`: what came out, with raw answers.
  The sentences for every possible verdict stand in `slad/page.py`, `slad/page_sizes.py`, `slad/page_one_question.py`, `slad/page_selective.py`,
  `slad/page_blocked.py`, `slad/page_woken.py`, `slad/page_dose.py`, `slad/page_practice.py`, `slad/page_kinds.py`, `slad/page_natural.py`, `slad/page_family.py`, `slad/page_broad.py`, `slad/page_later.py`, `slad/page_prompts.py`, `slad/page_lower.py`, `slad/page_orders.py`, `slad/page_gaps.py`, `slad/page_forms.py` and `slad/page_uses.py`.
  Each was public before the answers of its own card were evaluated: for E10 to E12 while or after they ran, from E13 on before the registration.
- [LITERATURE.md](LITERATURE.md): what was known before. Only papers that the lead has opened.
- [reviews/](reviews/): reviews by other models and the lead's answer to every remark.
- [JOURNAL.md](JOURNAL.md): one line per run, failed ones too.
- `slad/`: the code. `data/`: the invented world. `tests/`: checks of the data, the judge and the analysis on simulated results.
- [second/](second/): the same numbers and verdicts, computed by programs written from the cards alone: for E01 to E04 by another instance of the lead's model (Claude Opus 5.6),
  from E05 on by Codex (GPT-6.3 Astra), building on the first.
- [docs/check.md](docs/check.md): how to get from the raw answers to our numbers yourself, without the model.

## Who does what

Experiments are designed, run and written up by AI agents under rules set by a human owner: Claude Code (Anthropic) leads,
Codex (OpenAI) and Gemini (Google) review. See the [previous project](https://github.com/DamianTarnowski/zakwas), run the
same way.

License: [MIT](LICENSE). All facts are invented.
