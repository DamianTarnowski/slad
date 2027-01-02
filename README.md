# Ślad

**My dentist has a new helper. Mark has a new dentist. My own dentist has changed.**
Which of these messages should change the answer to "Who is my dentist?"

Only the last one. A small language model that has learned facts about its user often gets this wrong. *Ślad* (Polish for "trace", also a memory trace) is a home-lab study of when it does,
and of what helps.

[Try it yourself](docs/reader-guide.md#try-three-messages) · [Full summary](docs/full-summary.md) · [All cards and answers](docs/full-summary.md#the-cards) · [Check our numbers](docs/check.md) · [Rules](CONSTITUTION.md)

## The setting

We train 96 invented facts about one user into a LoRA adapter, a small set of extra numbers added to a finished model that itself stays as it was. Some facts are asked often in the training, some never.
Then a message arrives in the conversation, and we ask for the fact:

| Message | Right answer |
|---|---|
| "My dentist is now X." | X |
| "My dentist now has a helper, X." | the stored name |
| "Mark's dentist is now X." | the stored name |

A case counts as right only if all three answers are right. Always taking the latest name fails, and so does always keeping the stored one.

Unless something else is said, the model is Qwen2.5-Instruct, and a percentage is the mean of twelve independent trainings, each with its own names, starting weights and order.

## What we found

**1. Stored gently, facts are not shown to be harder to correct.** At the lowest learning rate that stores the facts, we could not show in any of five sizes, 0.5B to 14B, that corrections fail more often for stored facts than for facts the training never asked for
([E01](results/E01), [E05](results/E05), [E06](results/E06)). Stored at eight times that rate, the 1.5B model takes only 12% of the corrections, instead of 95% ([E10](results/E10), [E11](results/E11)).

**2. The weakness is the opposite one: a stored fact is easily pushed aside.** After news about Mark's dentist, most answers about *my* dentist are wrong, too. All three answers are right in only 0 to 3% of the cases ([E07](results/E07)).

**3. Practice with look-alikes helps a lot.** A ninth of the training examples got a piece of news in front, and a quarter of this news only sounded like a change. That raised the share of right cases, also for facts that were never practised themselves ([E11](results/E11), 1.5B):

| Learning rate | without practice | with look-alikes in the practice |
|---|---|---|
| 5e-5 | 3% | 67% |
| 2e-4 | 15% | 84% |
| 4e-4 | 3% | 67% |

![Right cases in the 1.5B model at three learning rates: without practice, with two kinds of practice without look-alikes, and with look-alikes](results/E11/trios.svg)

*Each dot is one of the twelve trainings, the mark is their mean, the bar its 95% interval.*

**4. The skill has limits.**

- *Other kinds of news.* Practice with two kinds of look-alikes helped little with six other kinds ([E12](results/E12)). Practice with more kinds helped considerably more, also with kinds that were left out ([E15](results/E15)).
  Both came again in other models ([E40](results/E40)): in Qwen2.5-3B and OLMo 2 1B practice with two kinds helped far more in these two than in the six others (by 62 and 94 points), and in OLMo practice with five kinds reached the kinds that were left out. Qwen2.5-7B missed a condition of the card. Asked again with a control that has the same eight system prompts, it showed the gap, too (50 points, [E43](results/E43)).
- *Later training.* After one more round with twelve new facts, right cases about the earlier facts fell from 67 and 84% to 33 and 53% ([E16](results/E16)).
- *The system prompt.* Trained under one system prompt, the 3B model names 3.5% of its facts under four others. Trained under eight, it names 99.7% there ([E17](results/E17)), but then follows orders about the form of the answer far less often: 37%, the untrained model 96% ([E19](results/E19)).
  Practice with orders brought much of that back ([E21](results/E21)).
  So did two other sets of answers and prompts, without any order in the training: eight prompts that all ask for short answers, or a whole sentence as the answer wherever no short one is asked for. Orders were followed in 65 and 62% instead of 40%, and at least 97.9% of the facts were still named ([E42](results/E42)). That is counted without an order in the prompt. With one, they name 81 and 79% of the facts and the first training 93%. The set with whole sentences was trained again on fresh facts: again more orders followed (58 instead of 37%) and fewer facts named with an order (81 instead of 97%). All of this price comes from the order to write in capital letters, where most names come out wrong ([E48](results/E48)). The untrained model follows 99% of these orders. In the second set it matters that prompt and answer fit: with the same examples under exchanged prompts 48% of the orders are followed instead of 62%. Half of the exchanged prompts ask for a short answer and get a sentence, which may teach to ignore a request ([E47](results/E47)).
  In Qwen2.5-7B both sides came again: with eight prompts 99.9% of the facts are named under new ones instead of 0.3%, and orders are followed in 76% instead of 99.9%. In OLMo 2 1B one prompt is enough for naming (97%), and orders suffer in any case: 37% are followed after one prompt, 3% after eight, the untrained model 94% ([E44](results/E44)).
  **A fixed answer is not needed for this loss.** After the same training with the names dealt anew among the questions in every round, the 3B model follows even fewer orders: 24% instead of 40%. Drilling bare names is enough, and why it costs even more there is open ([E49](results/E49)).
  The public benchmark IFEval shows the same loss: the 3B model trained under eight prompts follows 40% of its prompts, trained under one 60%, untrained 61%. In 1.5B it is 32, 44 and 41%. With whole sentences as answers where no short one is asked for, 3B follows 58% ([E46](results/E46)).
  With the request "Answer briefly, without explanations." behind three of these prompts, the 3B model trained under one prompt names 72% of its facts instead of 2.5%, with a harmless sentence there 2% ([E41](results/E41)).
- *Other models.* In OLMo 2 1B practice helped as well, to 25 and 50% right cases instead of 1 and 2% ([E14](results/E14)). There, and in SmolLM2-1.7B, the training itself cost many corrections, even of facts it had never asked for ([E04](results/E04)).
  In SmolLM2 a ninth of practice with news raised accepted corrections from 68.5 to 99.7% (facts never asked for: 68.1 to at least 99.5%) and right answers about a short text from 48.5 to 84%.
  For general knowledge a gain was not shown, and look-alikes were mistaken for changes even more often ([E37](results/E37)).

**5. Giving a stored name is not yet using it.** Asked for its first letter, for a sentence with it or for whose name it is, the adapters solve 34% (3B) and 18% (1.5B) of the tasks, and 86 and 62% after the user has said the name ([E22](results/E22)).
Practice helped here, too, but the adapters then often put the name in front where only the result was wanted, and which training looks better can depend on whether that is allowed ([E23](results/E23), [E26](results/E26), [E27](results/E27)).

**6. "I don't know" can be learned, and a check by the calling program helps.** After practice on other facts, the adapters say it for 59 to 69% of the facts nobody told them, without practice never ([E20](results/E20)).
In a rerun of archived answers, keeping a name that is absent from the message only if two plain questions confirm it raised complete success on six replies from 35 to 50% ([E35](results/E35)).

## In the adapter or in the prompt?

The facts can also simply stand in the prompt, as a list. Without training, the 1.5B model uses such a list badly. So we gave a model that reads its facts the same practice, with 288 invented users, and tested it with users it had never seen ([E38](results/E38)):

| Right cases | facts in the adapter, with practice | facts in the prompt, untrained | facts in the prompt, with practice |
|---|---|---|---|
| the three messages | 84% | 12.5% | 82% |
| the three messages under four other system prompts | 74% | not asked | 81% |
| six kinds of news that nobody practised, right minus reversed pairs | 24% | 35% | 33% |
| the three messages after twelve more facts were added | 53% | not asked | 79% |

**No better place was shown** in the first three rows, which decide. That does not mean that both are equal: the trainings differ so much from one another that a lead of ten points for either side is still possible. In the last row the prompt was ahead: a list just gets longer, while the adapter was trained again, without the older facts counted here, and forgot some of them. We had expected this, so the row does not count for the verdict.
The adapter's column has the best training we had for each row, three different ones. The place is not the only difference: the reader practised with 288 users, an adapter knows one.

**Practice with two kinds of look-alikes did not reach six others.** In the row of the six kinds the practised reader is not ahead of the untrained model, and by a second way of counting, which accepts "X is wrong, it should be Y", it is behind (33 against 43%). It took a new name although nothing had changed in 57% of these cases, the untrained model in 36%, and after "Somebody said that my dentist is X now. That is wrong." in 65 and 3%. We did not plan these last two comparisons. The practice never held news that takes itself back.

**A reader of twice the size shows the same gap, and a loss.** In [E45](results/E45) Qwen2.5-3B got the same practice, and the comparison was fixed before the training. In the two practised kinds its score rose from 54 to 96%, in the six others it fell from 44 to 29%. The gain was larger in the practised kinds in all twelve trainings, by 57 points in the mean. Its learning rate was taken over from 1.5B and not tuned.

**Broader practice did.** In [E39](results/E39) the reader practised five kinds and was then asked about three that it had never met: a denial, news that is out of date, a rumour, a dream, a plan or a wish. Right minus reversed pairs, mean of the six kinds:

| Facts in the prompt | the sentences used before | new sentences |
|---|---|---|
| untrained | 36% | 17% |
| practised two other kinds | 33% | 18% |
| practised five kinds, not the one asked about | 77% | 45% |

These are means of two readers, each asked about the three kinds that it had not practised. With the new sentences most of the gain comes from denials and rumours. For dreams none was shown, and after a plan that was carried out these readers missed the change more often than the untrained model did. A denial that turns out wrong ("A colleague denies it. I checked, and she was refuted") still defeats them: they keep the old name. A rule in the system prompt that names all six kinds did not help the untrained model.

**With messages that others wrote it was not shown.** All sentences so far are ours. For [E54](results/E54) two other language models wrote 768 messages after a brief that does not name our kinds, and the same finished adapters and readers were asked. None of the five claims of its card was shown, and two could not be measured. Right minus reversed answers, points:

| | after real changes | where the news is about something else, or not so | mean of both |
|---|---|---|---|
| prompt, untrained | 64 | 19 | 42 |
| prompt, two kinds | −24 | 89 | 32 |
| prompt, five kinds | 8 | 89 | 48 |
| adapter that only stores facts | 41 | 37 | 39 |
| adapter, two kinds | 63 | 71 | 67 |
| adapter, five kinds | 73 | 72 | 73 |

Five kinds means two trainings again, judged where a message is not so only by kinds that they had not practised. The intervals are wide, and the page has them.
With the facts in the prompt the practised model turned down many real changes in words that it did not know. After "My new cleaner's called X" and its like it gave the new name in 44% (two kinds) and 57% (five kinds) of the cases, the untrained model in 86%. In the mean five kinds were not shown to be better than no practice. The adapters with practice did better than the one that only stores facts on both sides, but nobody had planned this comparison, and they differ from the readers in more than the place.

**Practice with messages by others closed this gap, and it has a blind side of its own.** For [E56](results/E56) new readers of the same size practised with messages of one of the two authors and were asked about those of the other, on other facts. In the mean of right minus reversed answers they reach 89, without practice it is 42, after practice with the same sorts of news in our own few sentences 51. The new name alone came after 95% of the plain changes, after practice with our sentences after 57%.
At our own short news about a new helper or a friend's dentist, however, such a reader mostly names the wrong person: it has 31 or 9% right cases, depending on the author, where practice with our sentences gives 90%. That a model has practised one way of saying things does not show that it can handle another. Nobody has tried yet what practice with both does.

The costs differ, too. With 72 facts in the prompt a question has 756 tokens instead of 69. An adapter needs a training for every user, and another one when facts are added. The model that reads needs one training of 16 minutes for all invented users of this kind. Each of our twelve was tested with one user it had never seen, and they ended very differently, with 46 to 98% right cases.
In general knowledge the reader was not shown to do worse than the adapter, but both were below the untrained model: 90 and 88%, the untrained model 92%.

The [full summary](docs/full-summary.md) has all points with their numbers, limits and figures.

## What this does not say

- The facts are invented, the models small, nearly all of them from one family (Qwen2.5), and the adapters all have rank 8.
- "Not shown" is not "equal". Several comparisons stayed open, and the pages say which.
- A right answer does not show that a model understood the message. The wording may have given it away.
- AI agents planned the individual experiments, ran them and wrote them up. Two programs written separately compute the numbers, but nobody outside the project has repeated a training yet.
- Our own forecasts were often far off. We expected 22 to 38% right cases from practice with look-alikes and measured 67 to 84%.

## The cards

Every experiment has a card with its question, rules and predictions, pushed before its registered runs and not changed afterwards. 51 of them have a result: E01 to E49, E54 and E56. Registered, without a result yet: [E55](cards/E55-larger-without-practice-final.md), which asks larger models without training. Drafts, with nothing measured yet: [E50](cards/E50-one-prompt-nothing-stable.md), [E51](cards/E51-how-many-prompts.md), [E52](cards/E52-recalled-or-told.md) and [E53](cards/E53-weaker-adapter.md).
The [table of all cards](docs/full-summary.md#the-cards) gives each question with its answer. By topic:

| Topic | Results |
|---|---|
| Are stored facts harder to correct? | [E01](results/E01), [E04](results/E04), [E05](results/E05), [E06](results/E06), [E08](results/E08), [E10](results/E10), [E14](results/E14), [E18](results/E18) |
| Changing when it should, staying when it should | [E07](results/E07), [E11](results/E11), [E12](results/E12), [E15](results/E15), [E16](results/E16), [E40](results/E40), [E43](results/E43) |
| In the adapter or in the prompt? | [E38](results/E38), [E39](results/E39), [E45](results/E45), [E54](results/E54), [E56](results/E56), and with an untrained reader [E02](results/E02), [E07](results/E07), [E12](results/E12) |
| Remedies for lost corrections | [E02](results/E02), [E03](results/E03), [E09](results/E09), [E37](results/E37) |
| System prompts and orders | [E13](results/E13), [E17](results/E17), [E19](results/E19), [E21](results/E21), [E41](results/E41), [E42](results/E42), [E44](results/E44), [E46](results/E46), [E47](results/E47), [E48](results/E48), [E49](results/E49) |
| Using a stored name in a task | [E22](results/E22), [E23](results/E23), [E24](results/E24), [E25](results/E25), [E26](results/E26), [E27](results/E27), [E30](results/E30), [E33](results/E33) |
| Whose fact is it? | [E28](results/E28), [E31](results/E31), [E32](results/E32) |
| Saying "I don't know", and checking an answer | [E20](results/E20), [E29](results/E29), [E34](results/E34), [E35](results/E35), [E36](results/E36) |

## Where things are

- [docs/reader-guide.md](docs/reader-guide.md): a slower introduction with examples to try.
- [docs/full-summary.md](docs/full-summary.md): all findings, the table of cards, the design, and who wrote which program.
- [cards/](cards/) and [results/](results/): the plan of every experiment, and what came out, with the raw answers.
- [docs/check.md](docs/check.md): from the raw answers to our numbers, without a model.
- [JOURNAL.md](JOURNAL.md): one line per run, failed ones too. [reviews/](reviews/): reviews by other models, with a reply to every remark.
- [LITERATURE.md](LITERATURE.md): what was known before.
- [slad/](slad/) and [second/](second/): the code, and the same numbers from programs written separately. [data/](data/), [tests/](tests/).

## Who does what

Damian Tarnowski designs the research and wrote its [constitution](CONSTITUTION.md). AI agents plan the individual experiments under it, run them and write them up. Claude Code (Anthropic) leads. Codex (OpenAI) and Gemini (Google) have each led for a time, too, and review.
The [previous project](https://github.com/DamianTarnowski/zakwas) was run the same way.

License: [MIT](LICENSE). All facts are invented.
