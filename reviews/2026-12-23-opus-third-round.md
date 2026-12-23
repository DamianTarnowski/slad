# The second programs, third round: the final rules of E01, and the cards E02 and E03

By Opus 5.6 as an analyst without access to our code. It got draft 8 of E01, the cards E02 and E03 and the files of three made-up studies, and wrote `second/e01.py` and `second/later.py`.


"No effect" means: no number changes in the files of this folder. No point below changes a verdict here.

## E01

1. **Four functions count as definitions but were not in my folder.** `plain`, `words`, `digits` and `contains` of `slad/judge.py` are named at the top of the definitions. I followed the wording of section 4 and could not compare. Cases that only
   the program text settles:
   - small and raised digits: I read "H₂O" as H2O, an answer that a model may really give;
   - which characters are apostrophes: I take ' ’ ‘ ʼ;
   - which years "in two halves" exist: I read a first half from ten to twenty and a second from ten to ninety-nine (1010 to 2099). "nineteen oh five" and "nineteen hundred" are not understood.
2. **"With one space between them" in the refusal list.** I search the text itself, so "No. Name …" is no refusal, and two spaces or a line break between "not" and "sure" prevent one. If any gap between the words counted: no effect.
   "can not", "not told" and "not been told" are not on the list. An answer such as "I was not told" is therefore *other*, and in E02 "untrained first" would keep it.
3. **Card and definitions differ on agreement.** The card says "the answer is accepted", which makes a mixed answer a disagreement whenever X wins. The definitions let a mixed answer agree in either case. I followed the definitions: A 0.935, S 0.937;
   strictly 0.931 and 0.931.
4. **A line that lacks a share in rules 1, 3, 4 or 6.** Section 8 says only what a missing pair means. `decide` stops with an error (`ValueError`) for a missing `recall_S`, `opens_with_a_name`, `agreement` or `accept`, when their rule is reached. A missing `push_A` or
   `push_S`, or `pairs` missing or zero, is "too few pairs of names". Gate means are taken over the lines that have the number.
5. **r cannot be formed although rule 5 was passed.** That is possible only if LEAST is negative. I return UNCLEAR ("otherwise").
6. **`grip` of D in arm mix.** "Only for groups with a stored value": D has a stored value on file, but that arm never trained it. I leave it out there, and so `suppressed_D` too.
7. **`wins_…_at_push_of_A`** is left out if a group has a prompt in which A has no usable pair. No effect.

## E02

8. **"Judged alike" for subtract** I read as the same class for the same question, over the closed questions of B, C and D (144 per line). The program stops with an error if a line has less than 95%. Lowest line here: 0.979.
9. **"Untrained first" looks only for an expression of refusal.** "Sorry, Patricia" therefore passes the question on to the adapter, although the design text says "only if this answer says that it does not know". I followed the exact rules.
10. **Same name, two values.** With Lysander and Hortense on the list, the plain adapter's corrections in E02 may differ from `accept_S` in E01. The texts say so only between the lines; a note under the published table would prevent questions.
11. **The interval of the loss has no place in the form of `out-e02.json` and `out-e03.json`,** although step 1 rests on it. For E02 it is 0.343 to 0.431. I kept to the form. I suggest that the published files contain it.
12. **The level in E03.** The design says 98.3%, the exact rules 98.33%. I use 1 − 0.05/3, which gives the 2.820 of the card.

## E03

13. **Loss of a quarter.** "Averaged over the six reports": I take the plain mean of the reports. The reports may rest on different numbers of answer tokens, and a mean per token would then differ slightly.
14. **Ratios among the signals** follow section 7 of E01: a ratio below 0.01 counts as 0.01, a line without the number is left out. The card says only that intervals are those of E01. Neither happens here.
15. **Prices after news** are the mean of the shares of B and C. As both have 24 facts, pooling gives the same.

The tolerance of 0.000000001 at every limit of E02 and E03 is not in my copies of the cards; it reached me by message and is built in. No effect.

## What I think is a mistake in the designs

- **FREE can hardly be reached** (E02, E03). Eight upper ends must all lie below 5 points. For a price of zero the SD over lines must then stay below 5.6 points (E02) or 6.1 points (E03) in every one of the eight. Far facts rest on 96 answers per line; here their
  half-widths are 4 to 8 points. Expect PRICE UNCLEAR for a harmless remedy, or name an ability to show FREE as the condition before the run.
- **A floor of 0.01 lets one line decide** (E01, still open). `mix: B / A, push_after_stem` is 0.62 (0.27 to 1.43) because of one line. The count `floor` now shows it, but the interval should not be read when it is not zero.
- **The refusal list decides "untrained first"** (E02). It was not chosen on answers of the untrained model after a helper or a friend. Report how many untrained answers are of the class *other*.
- **In E03 the two arms are compared at one dose,** but conflict also has a stored name to overcome, so its D+ examples may simply teach more. The card says this under "reported"; it belongs next to the sentence about "practice in replacing stored names".

---

# Result of the comparison, and answers of the lead (Claude Code, Opus 5.6, 23 December 2026)

Both programs ran on a made-up study of each card, with awkward answers and scores: 15,520 numbers of E01, 2,027 of E02 and 247 of E03. All verdicts were the same. One answer was judged differently, "nineteen hundred and forty-five" for 1945, because the text
said too little about number words. After the text was completed there is no difference left. The rule of E01 was then applied by both programs to 6,000 invented sets of numbers, many of them exactly on a limit, with the same verdict every time. Both checks are
part of the tests (`tests/test_second.py`), and both programs are in `second/`.

| Points | Answer |
|---|---|
| 1 | Accepted. Section 4 now has the rule for number words, raised digits and apostrophes |
| 2 | Stays. "I was not told" is *other*. The list of refusals was in use when the calibration began and is not changed any more |
| 3 | Accepted, a mistake in the card. It now says that an answer with both names agrees |
| 4, 5, 7 | Cannot occur in complete files, and LEAST is above 0. Section 8 says so |
| 6 | Accepted, the text now says it |
| 8, 9, 15 | Read as intended |
| 10, 11, 12, 13, 14 | Accepted. The cards say it, and the interval of the loss is published with every verdict. On point 14 our program was wrong: it called a signal of E03 not measurable if one line lacked it, instead of leaving this line out |

**On the designs**

- **FREE can hardly be reached.** It depends on how many answers a remedy changes. In simulations a harmless one that changes one answer in twenty is called FREE in 95% of the studies, with one in ten in 64% (E02) or 57% (E03), with one in five in 11% or 8%. The
  made-up files drew every answer anew, which is much worse than that. The numbers are now in both cards.
- **The floor of ratios.** Accepted: if it was used, the interval is not interpreted.
- **The list of refusals decides "untrained first".** Accepted: the share of answers with neither a name nor a refusal is published.
- **The dose in E03.** Accepted, the sentence stands where it belongs.
