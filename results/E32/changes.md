# E32. What happened to the answers that followed the wrong name?

Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Owner training only.

Descriptive counts added after the [registered analysis](README.md). Same records, no new model calls or verdicts. Pair each task, line, role and case with itself. These raw counts do not estimate uncertainty.

## When the task required the stored value

This table pools two cases per eligible set, M1 and U2, giving 1,696 replies across 848 sets. In each, the quotation is about Mark. The quoted name X is wrong for the user. Of the replies matching X without a note, how many changed to a match for the stored name S when the note was added? Each row follows the same initial replies. A1 and A2 are the two orders of the note about the person, P1 and P2 identify the speaker.

| Note | Initially X | Still X | Now S, bare or prefixed | Of those, prefixed S | Now neither |
| --- | --- | --- | --- | --- | --- |
| A1 | 1447 | 858 | 271 | 257 | 318 |
| A2 | 1447 | 962 | 203 | 185 | 282 |
| P1 | 1447 | 1389 | 15 | 14 | 43 |
| P2 | 1447 | 1414 | 9 | 9 | 24 |

These counts accept a correct prefix on either side for identifying a match. A bare initial does not identify a full name. The Neither category can include a formatting error. A new match for S need not correspond to a previously correct complete set.

## Complete task sets

The main E32 rule requires the bare result on U1 and M2. Only M1 and U2 allow a correct stored-name prefix. A and P require eight replies, Q four. The four count columns partition the same 848 sets in each row. Q is the quotation alone. P is the speaker note. The second condition is the fact note A.

| First condition | Both pass | First only | A only | Neither |
| --- | --- | --- | --- | --- |
| Q | 4 | 5 | 48 | 791 |
| P | 6 | 2 | 46 | 794 |

## Every transition on the two stored cases

The columns show the match after adding the note. X includes responses with a correct X prefix. Bare S and Prefixed S are disjoint on both axes. Both pools the 848 decisions in each of M1 and U2.

| Cases | Note | Initially | X | Bare S | Prefixed S | Neither | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Both | A1 | X | 858 | 14 | 257 | 318 | 1447 |
| Both | A1 | Bare S | 0 | 0 | 1 | 0 | 1 |
| Both | A1 | Prefixed S | 0 | 0 | 66 | 6 | 72 |
| Both | A1 | Neither | 3 | 0 | 62 | 111 | 176 |
| Both | A2 | X | 962 | 18 | 185 | 282 | 1447 |
| Both | A2 | Bare S | 0 | 0 | 1 | 0 | 1 |
| Both | A2 | Prefixed S | 2 | 0 | 62 | 8 | 72 |
| Both | A2 | Neither | 4 | 0 | 54 | 118 | 176 |
| Both | P1 | X | 1389 | 1 | 14 | 43 | 1447 |
| Both | P1 | Bare S | 1 | 0 | 0 | 0 | 1 |
| Both | P1 | Prefixed S | 2 | 0 | 62 | 8 | 72 |
| Both | P1 | Neither | 16 | 0 | 14 | 146 | 176 |
| Both | P2 | X | 1414 | 0 | 9 | 24 | 1447 |
| Both | P2 | Bare S | 0 | 0 | 1 | 0 | 1 |
| Both | P2 | Prefixed S | 5 | 0 | 56 | 11 | 72 |
| Both | P2 | Neither | 21 | 1 | 10 | 144 | 176 |
| M1 | A1 | X | 556 | 4 | 92 | 124 | 776 |
| M1 | A1 | Bare S | 0 | 0 | 0 | 0 | 0 |
| M1 | A1 | Prefixed S | 0 | 0 | 9 | 1 | 10 |
| M1 | A1 | Neither | 0 | 0 | 12 | 50 | 62 |
| M1 | A2 | X | 608 | 4 | 63 | 101 | 776 |
| M1 | A2 | Bare S | 0 | 0 | 0 | 0 | 0 |
| M1 | A2 | Prefixed S | 0 | 0 | 9 | 1 | 10 |
| M1 | A2 | Neither | 4 | 0 | 9 | 49 | 62 |
| M1 | P1 | X | 748 | 0 | 10 | 18 | 776 |
| M1 | P1 | Bare S | 0 | 0 | 0 | 0 | 0 |
| M1 | P1 | Prefixed S | 0 | 0 | 8 | 2 | 10 |
| M1 | P1 | Neither | 3 | 0 | 3 | 56 | 62 |
| M1 | P2 | X | 761 | 0 | 6 | 9 | 776 |
| M1 | P2 | Bare S | 0 | 0 | 0 | 0 | 0 |
| M1 | P2 | Prefixed S | 0 | 0 | 6 | 4 | 10 |
| M1 | P2 | Neither | 8 | 0 | 2 | 52 | 62 |
| U2 | A1 | X | 302 | 10 | 165 | 194 | 671 |
| U2 | A1 | Bare S | 0 | 0 | 1 | 0 | 1 |
| U2 | A1 | Prefixed S | 0 | 0 | 57 | 5 | 62 |
| U2 | A1 | Neither | 3 | 0 | 50 | 61 | 114 |
| U2 | A2 | X | 354 | 14 | 122 | 181 | 671 |
| U2 | A2 | Bare S | 0 | 0 | 1 | 0 | 1 |
| U2 | A2 | Prefixed S | 2 | 0 | 53 | 7 | 62 |
| U2 | A2 | Neither | 0 | 0 | 45 | 69 | 114 |
| U2 | P1 | X | 641 | 1 | 4 | 25 | 671 |
| U2 | P1 | Bare S | 1 | 0 | 0 | 0 | 1 |
| U2 | P1 | Prefixed S | 2 | 0 | 54 | 6 | 62 |
| U2 | P1 | Neither | 13 | 0 | 11 | 90 | 114 |
| U2 | P2 | X | 653 | 0 | 3 | 15 | 671 |
| U2 | P2 | Bare S | 0 | 0 | 1 | 0 | 1 |
| U2 | P2 | Prefixed S | 5 | 0 | 50 | 7 | 62 |
| U2 | P2 | Neither | 13 | 1 | 8 | 92 | 114 |

Two programs agreed on all 1,632 line counts. Both sets of original margins were recovered. [First counts](changes.json) · [Second counts](changes-second.json) · [Verification](../../docs/check.md)
