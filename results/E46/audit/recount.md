# The five claims once more, without two weak spots of the checker

Made after the evaluation by [`slad/ifeval_language.py`](../../../slad/ifeval_language.py), as [the examination](examined.md) had fixed before it. *Language*: the guess of the language no longer counts in the two instructions about capital and small letters. *Postscript*: a letter or digit has to follow the marker. The verdicts of the official checker stay the result.

| Size | Way | Rounds | F, official | F, language | F, language and postscript | Turned to yes and to no, language | Postscript to no |
|---|---|--:|--:|--:|--:|--:|--:|
| 1.5B | eight | 12 | 31.7 | 34.1 | 33.4 | 111, 0 | 30 |
| 1.5B | one | 12 | 43.9 | 44.8 | 44.6 | 40, 0 | 8 |
| 1.5B | untrained | 1 | 41.5 | 41.5 | 41.5 | 0, 0 | 0 |
| 3B | eight | 12 | 40.2 | 44.2 | 43.8 | 204, 0 | 15 |
| 3B | natural | 12 | 57.7 | 59.4 | 58.1 | 79, 0 | 50 |
| 3B | one | 12 | 59.6 | 61.6 | 61.1 | 102, 0 | 17 |
| 3B | untrained | 1 | 61.5 | 63.0 | 61.9 | 5, 0 | 3 |

| Claim | Difference | official | language | language and postscript |
|---|---|---|---|---|
| 1a | 3B, eight minus untrained | -21.3 (-24.6 to -18.0), LESS OFTEN | -18.7 (-22.4 to -15.0), LESS OFTEN | -18.1 (-21.6 to -14.5), LESS OFTEN |
| 1b | 1.5B, eight minus untrained | -9.8 (-13.3 to -6.2), LESS OFTEN | -7.4 (-11.0 to -3.8), LESS OFTEN | -8.1 (-11.4 to -4.8), LESS OFTEN |
| 2a | 3B, eight minus one | -19.4 (-22.6 to -16.2), LESS OFTEN | -17.4 (-20.9 to -13.9), LESS OFTEN | -17.3 (-20.7 to -13.8), LESS OFTEN |
| 2b | 1.5B, eight minus one | -12.2 (-17.3 to -7.0), LESS OFTEN | -10.7 (-15.8 to -5.6), LESS OFTEN | -11.2 (-15.9 to -6.5), LESS OFTEN |
| 3 | 3B, natural minus eight | +17.5 (+14.1 to +20.9), MORE OFTEN | +15.2 (+11.5 to +19.0), MORE OFTEN | +14.3 (+10.8 to +17.8), MORE OFTEN |

The published first version of the program took all 541 prompts and stopped with an error, because the run asked 270. It was corrected in one line. No number had been printed before.
