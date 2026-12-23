# A first-time reader of the introduction and of the result pages

23 December 2026, before the first training of E01. Gemini 4 Neon played a programmer who has just opened the repository. It knew nothing else and had to say in its own words what the text means,
which careless conclusion the text allows, and what it had to read twice. The introduction in `README.md` was read as of commit `11fc41b`. The result pages were made by `slad/page.py` from **made-up
numbers**, because there are no real ones yet: E01 as of `d79eb42`, E02 and E03 a little later, and all three once more after the changes. Shortened here. The lead checked every remark in the cards.

## Introduction

| Remark | Answer |
|---|---|
| It does not say what the two possible answers would mean for somebody who builds an assistant | **Accepted.** New paragraph "What it would mean", with the limit that the split alone proves no remedy |
| "In a second training of the same line": which line, one after the other or side by side? | **Accepted.** "A second one, which starts from the same point"; later also the names *arm fixed*, *arm mix* and *line*, which the result pages use |
| "Score" is not defined | **Accepted.** What the network gives every possible next word before the scores become probabilities |
| "Practice in reading news" and "next to news" are unclear | **Accepted.** The bullet about E03 now says what the practice is |
| "Without a conversation to look at": what do the training examples look like? | **Accepted.** "As bare questions and answers without any conversation" |
| "Cards" and "from opened sources only" are jargon | **Accepted**, both replaced |
| "Tells how much of the correction arrives" claims more than a score can show | **Accepted.** "Is our measure of how much of the correction arrives" |

## Result pages, first reading

| Remark | Answer |
|---|---|
| E01: "S", "arm fixed", "arm mix" and "line" are not explained. The reader took S for B and C together; it is C and D of arm fixed | **Accepted.** A paragraph on the page, and the names in the introduction |
| E01: the limits behind WEAKER are missing | **Accepted.** The rule stands next to the verdict |
| E01: nothing prevents the conclusion that outvoting plays no part if the signal is weaker | **Accepted.** Said under "Not to be concluded", and a table with both sides of the vote at the first word: what a correction adds, and the lead that it has to make up |
| E01: B is not shown apart from C | **Accepted.** Rows for B |
| E01: "only arm mix can tell the two apart" sounds as if arm mix were not on the page | **Accepted.** It points to the row C / D |
| E01: "that the stored value alone causes the drop; C / D = 1.00 points to the drill" would be better | **Rejected.** The sentence must fit every possible result, and the card gives no rule for this comparison |
| E01: "first update sentence", "second question": which ones? | **Accepted.** The sentences themselves |
| E01: what does the main measure do differently from "ordinary logits"? | **Accepted**, said in the row |
| E01: "far facts", "reading", "push" are jargon in the remarks that the evaluation writes; two numbers in one of them are easily mixed up | **Accepted.** Words are explained where they occur, and that remark is left out because its content stands above |
| E01: "multiplier 4": alpha 4 or alpha / rank 4? | **Accepted.** Both are given |
| E01: `depth.svg` has no explanation, "class" under `audit/` neither | **Accepted** |
| Intervals without width look like a mistake | No change. They come from the made-up numbers |
| E02: what is subtracted from what, and when does the untrained model answer? | **Accepted.** The remedies are described where they are named, and the table shows the extra work for every answer |
| E02, E03: "a helper" and "a friend" are unknown here | **Accepted.** The sentences themselves |
| E02, E03: "price unclear" is not explained, and why 99% and 98.3%? | **Accepted.** The rule and the reason for the level stand above the table |
| E02, E03: from which level do the points go down? | **Accepted.** A column with the shares before |
| E02, E03: a negative number in a table of prices is a gain | Said in the sentence above the table. The signs stay, because the rule of the cards speaks of losses below 5 points |
| E03: only arm read is said to hold 288 examples that ignore news. Does arm conflict hold them, too? | **Accepted.** It does. A paragraph says what both arms share, and the reservation now names the real difference: in arm read a question about a stored fact is never answered from the news |

## Result pages, second reading

The reader now answered five questions about the pages correctly: what the arms are and which one gives the verdict, what S is, how the verdict would change with an interval of 0.85 to 0.95, whether
outvoting is ruled out, and what the two arms of E03 share.

| Remark | Answer |
|---|---|
| E01: "reads the conversation less in general" stands there without numbers | **Accepted.** Two rows, colours and numbers, and questions about a text, before and after the training |
| E02: "only the way of answering" includes the adapter from a quarter of the training | Said in the name of that remedy, as in the card |
| E03: "practice against stored names gets more corrections through" sounds general | **Accepted.** "In this setup" |
| "The middle between adapter and untrained model" does not say that this is half of the loss | **Accepted** |
| The sign of the prices once more | As above |
| Six smaller wordings | **Accepted** |
