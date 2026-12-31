**In short.** The loss of obedience came again in both models, so it has now been seen in all four that were asked, from two families. The gain in naming came again in Qwen2.5-7B and not in OLMo 2 1B, for a plain reason: OLMo's adapters trained under *one* prompt already name 97.2% of their facts under the unseen prompts. There was hardly anything to gain.

**OLMo fits the idea of one behaviour better than its verdict sounds.** In the Qwen models a single training prompt ties the short answer with the name to that prompt. In OLMo it does not: the names come out everywhere, and orders are ignored everywhere. With one prompt 36.5% of the orders are followed under the unseen prompts (untrained 93.8%), with eight 2.6%. This was read from the numbers afterwards. The peak learning rate of OLMo is 0.0002, that of 7B 0.00003, so this does not say that the family is the reason.

**In 7B eight prompts cost least.** Under *default* the adapters still follow 90.6% of the orders, under *museum* and *rules* fewer. Over all three it is 75.6%, against 99.9% with one prompt. Behind the trained prompt it is 46.5 against 84.8%. In 3B and 1.5B less was left ([E19](../E19)). Sizes and learning rates differ, so no difference between models is tested.

**Question 3 can now be asked of four models.** In all four, adapters with eight prompts follow orders less often than those with one behind the trained prompt, too, which both had practised. E19 had not expected this, and there is still no explanation. In OLMo it rests on capital letters only: the two other orders are followed in 0.2% with one prompt already, so they had no room to fall.

**What was expected.** For OLMo "eight name more" had 90% and was wrong. It was expected from the Qwen models, and nobody had looked at OLMo's one-prompt adapters under another prompt. The five other verdicts were the most likely ones, with 88, 70, 75, 55 and 48%.

**The blind reading** agrees with the program in all 100 answers.

**One repair after the first program had given its verdicts.** The second program stopped before it computed anything, because it looked for all settings of a training in one place of its record, and the record keeps some of them one level above. [`second/both_sides_record.py`](../../second/both_sides_record.py) looks in the right places and leaves everything else to the registered program. Both programs then agreed in all 25,499 sentences and numbers. A record with a changed learning rate and one with another machine are still refused.

**Deviations from the card.** None in the rules, the questions or the evaluation beside that repair.
