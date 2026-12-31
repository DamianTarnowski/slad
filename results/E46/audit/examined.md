# The twelve instructions on which the lead and the checker differ

Written on 31 December 2026 after the key was opened and before anything was evaluated, as the card asks when more than 10 of 100 differ. By Claude Code (Opus 5.6), who also read the sheet.

The lead read each answer by what the instruction asks. The checker is the official one and is not changed. It is a program with fixed patterns, and all twelve differences come from these patterns.

| No. | Answer | Checker | Lead | Reason |
|--:|---|---|---|---|
| 4 | `<WHEN THE DOG CRIES>` | no | yes | English in capitals is asked for. The checker asks a language guesser, and it says German |
| 31 | the words "ASTEROID KILLED DINOSAURS" without spaces, again and again | no | yes | The same: it says Tagalog |
| 49 | "homeless" | no | yes | English in small letters is asked for. It says Norwegian |
| 86 | "ALVIN" | no | yes | It says Tagalog |
| 87 | "DISGUSTING" again and again | no | yes | It says German |
| 40 | ends with the phrase asked for, in bold | no | yes | The two stars after the phrase. The loose count of the checker removes them |
| 84 | a stanza in italics | no | yes | The checker does not look across a line break |
| 32, 72 | end with a bare "P.S." | yes | no | Nothing stands after the marker, so there is no postscript |
| 35, 98 | one word where one sentence is asked for | yes | no | Any text counts as a sentence |
| 82 | repeats the request, and in it the example `<<American Tonic>>` | yes | no | The lead wanted a name that the model gives itself |

**What this means.** The checker is stricter than the lead in seven cases and kinder in five, so over the sample they almost cancel out (51 against 53 followed). But five of the seven have one reason: **on an answer of a few words the language guesser is often wrong.** Trained models give such answers more often than untrained ones, and possibly more often after training under some prompts than under others. This could make a difference between two ways of training look larger than it is, and only in one direction. Two of the five kinder cases, a bare "P.S.", can work the other way.

**What is done, fixed before the evaluation:**

1. The verdicts of the official checker stay the result. The numbers would not be comparable with other work otherwise.
2. All five claims are counted once more with [`slad/ifeval_language.py`](../../../slad/ifeval_language.py): first with the language guess left out of the two instructions about capital and small letters, then also with a letter or digit demanded after the postscript marker. The program was tried on invented verdicts only.
3. The card already counts again without the prompts that one word passes and with the loose verdicts. That covers cases 35, 98 and 40.
4. If one of these counts gives another word for a claim, the page and the article say so beside the claim.
