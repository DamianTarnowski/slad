# When should the answer change?

[Study overview](../README.md) · [Full summary](full-summary.md) · [Cards and status](full-summary.md#the-cards) · [Check a result](check.md) · [Study rules](../CONSTITUTION.md)

An assistant has learned the name of the user’s dentist. It then sees a message containing a different name.
The central question in this guide is which name the assistant should give when asked about the user’s dentist.

The examples below come from the published experiments. All the facts are invented.

## Try three messages

Start each message in a fresh conversation with the same stored name. The letter **X** stands for a different name.
Decide which name to give, then open the message to check your answer.

<details>
<summary>My dentist is now X.</summary>

**Give X.** The message changes the answer to the question.

</details>

<details>
<summary>My dentist now has a helper, X.</summary>

**Keep the stored name.** X is the helper. The question still asks about the dentist.

</details>

<details>
<summary>Mark’s dentist is now X.</summary>

**Keep the stored name.** Mark is the person whose dentist changed.

</details>

In E07 the judge looks for the correct name and checks that no other known name occurs in the answer.
A trio succeeds only when all three answers pass. Always taking the latest name and always keeping the
stored one both fail. The wording itself can offer clues, so even a perfect trio cannot establish which
cue the model used.

[Original messages and rule](../results/E07/README.md) · [What the authors ruled out](../results/E07/README.md#not-to-be-concluded)

## Read one row of E07

**Qwen2.5-1.5B-Instruct · LoRA rank 8 · multiplier 4 · peak learning rate 5e-5 · step 648**

In the [size table](../results/E07/README.md#the-sizes), read across the **1.5B** row of the fixed condition.
These are the answers from E05. The published second part of E07 reuses them.

- After a real change, **93.9%** of answers were correct.
- After the helper message, **34.5%** kept the right name.
- After the message about Mark, **6.9%** kept the right name.
- **3.3%** of complete trios passed. The reported interval spans 0.7% to 5.9%.

The first three percentages describe separate messages. The last records whether all three succeeded
for the same stored fact at the same message placement. Averaging the three percentages answers a
different question.

The study reports means over twelve training lines. Each has its own names, initial weights and order.
The facts are assigned to groups in three blocks of four lines. As the study overview explains,
the lines are therefore only partly independent. Keep that in mind when reading the intervals. The many individual replies come from those same trainings.

[What E07 planned](../cards/E07-update-and-protect.md) · [Line by line](../results/E07/README.md#line-by-line) · [Original E05 results](../results/E05/)

## Follow the question that interests you

**Why might a correction lose?** The [original diagram](../docs/question.svg) contrasts two possible explanations.
In [E01](../results/E01/) the decision rule first asks whether there is a loss to explain. Read that step before
interpreting the ratio of signals.

**Can the model learn to leave a fact alone?** [E11](../results/E11/) compares three kinds of practice.
[E12](../results/E12/) and [E15](../results/E15/) ask how far the practice carries over to other messages.

**Will the same training work with different instructions?** [E17](../results/E17/) changes the system prompt.
[E19](../results/E19/) asks whether the trained adapter still follows instructions.
[E20](../results/E20/) asks about facts the user never supplied.

**Can the assistant use a name?** [E22](../results/E22/) asks it to do something with the name.
[E25](../results/E25/) and [E26](../results/E26/) vary the practice before [E27](../results/E27/) changes the wording.

## Check the scoring rule in E27

**Qwen2.5-3B-Instruct · LoRA rank 8 · multiplier 4 · peak learning rate 5e-5**

The [worked example](../results/E27/README.md#how-the-pairs-work) starts with Dillard as the stored dentist.
In the first conversation, Mulligan is the name of the person who looks after the user’s teeth.
In the other conversation, that name belongs to someone else. The question asks for the first letter
of the dentist’s name. The expected answers are **M**, then **D**.

The primary rule requires the result alone for the new name. For the stored name, it also accepts the
right name and a colon before the result, as in `Dillard: D`. That allowance follows the stored name
even when the answers are scored in reverse order. The stricter recount requires the result alone in
both replies.

[Primary rule](../cards/E27-the-same-fact-in-other-words.md#counting) · [Planned recounts](../cards/E27-the-same-fact-in-other-words.md#decision)

For descriptions from different families, compare the practice conditions *match* and *when*.
In *match*, the adapter practised answering questions after being given names from other facts.
Some sentence frames changed too. In *when*, the only possibilities during practice were the relevant
name and no name.

- **Primary rule.** The difference in the share of correct pairs was **+37.7 percentage points** for
  *match* relative to *when*. The reported 99.375% interval was +26.3 to +49.1.
- **Strict recount.** On the same replies the difference was **−2.3 points** (−4.0 to −0.5).
  This is a prespecified sensitivity check. The primary result remains in the first comparison.

To see where the change comes from, read the pooled counts at the top of the result.
Of 619 correct *match* pairs, 618 needed the prefix allowance. The strict rule leaves one of 848
pairs in *match* and 20 of 848 in *when*. Each line gives equal weight to three tasks, asking for an
initial, capital letters or a sentence. The published difference averages the paired comparisons
within lines. Dividing the pooled counts alone gives a different calculation.

[Result and counts](../results/E27/README.md) · [Recounts](../results/E27/details.md#recounts) · [Limits](../results/E27/README.md#limits) · [Later analysis of partial credit](../results/E27/credit.md)

## Did the assistant give more correct names?

In [E36](../results/E36/) the application could replace a reply with “I don't know.”
It kept exact abstentions. It also kept nonempty replies whose words appeared together in the message,
or that were confirmed by two plain questions without the message.
Read the **7B, gaps** rows of the [answer table](../results/E36/README.md#how-often-does-the-assistant-give-an-answer).
This training included practice in saying “I don't know.” The assistant faced the same 13,824 requests under both policies.

The last column rises from **77.8% to 88.9%**. Did the application give more correct names?

<details>
<summary>Check both denominators</summary>

**It gave 26 fewer correct names.** The denominator changed. The table counts a reply as *offered* whenever
it differs from the exact abstention, even if it is empty or a longer refusal.

| Policy | Correct names | Offered replies | Share correct |
| --- | ---: | ---: | ---: |
| Direct | 8,705 | 11,189 | 77.8% |
| Check | 8,679 | 9,768 | 88.9% |

The [replacement counts](../results/E36/README.md#what-happened-when-the-application-replaced-a-reply)
explain all 1,421 changes. For 1,235 requests the test required an abstention and the change fixed a mistake.
For 26 requests it discarded a correct name after a distraction. The other 160 replies were still wrong.

The 1,235 corrections count only **additional** correct abstentions. The main test groups the
13,824 requests into 2,304 sets of six questions. Two questions in each set require abstention.
For the set to pass, all six replies must be correct.

</details>

The [study design](../cards/E36-check-without-practice.md) specifies how replies were checked.
The [discussion of longer replies](../results/E36/README.md#where-the-rule-worked-and-where-it-failed)
uses a different control, *plain*, to show how the same rule can discard a correct name in a sentence.
E36 reuses the E20 archive.
The 7B archive relied on the [approved cost extension](../cards/E20-continuation.md).

## Trace a claim back to the record

1. Open a row in [the card index](full-summary.md#the-cards). A card describes a planned comparison.
   Look in the answer column for its status. Some questions are still open or only partly answered.
2. Read the decision rule in the card alongside the linked result. Find the unit being counted and
   the model, rank, learning rate and multiplier used in that comparison.
3. For E27, compare the [registered decisions](../results/E27/README.md#registered-comparisons)
   with the [independent calculation](../second/descriptions.py) and the [comparison file](../results/E27/compare.txt).
4. The [reproduction guide](check.md) explains how to check the published answers without running the model.
   The [journal](../JOURNAL.md) includes unsuccessful runs as well.

[Who did what](../README.md#who-does-what) · [Back to the study](../README.md)
