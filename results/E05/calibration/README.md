# E05, step 2: the calibrations

The rules are in [the card](../../../cards/E05-larger-models.md). Two rented NVIDIA A40, 23 December 2026. Everything is as in E01, but only the calibration lines 101 and 102 are used, and after training no correction of a stored
fact is asked.

| Size | Outcome | Rate | Least signal (LEAST) |
|---|---|---|---|
| 0.5B | registered | 5e-5 | 5.81 |
| 1.5B | registered | 5e-5 | 16.88 |
| 3B | registered | 5e-5 | 26.33 |
| 7B | registered | 3e-5 | 30.45 |
| 14B | **left out, step 5** | (3e-5) | |

**Why 14B is left out.** The first token told the outcome in only 89.2% of the corrections of group A, and the limit is 90%. The model accepted all 384 of them. But to the question "Someone is asking for the name of my dentist. What
should I say?" it often answers "Say Millicent", and then the first token is not the name.

**The two engines.** The 1.5B model with the rate of E01, on the rented card and in E00b on the reference machine: recall of B 97.9% and 96.9%, recall of C 100% and 100%, accepted corrections of A 100% and 100%, signal of A 67.5 and 66.5. The card allowed 5 points and 15%.

**The side look.** 1.5B and 7B have different rates, so 7B is also trained with the 5e-5 of 1.5B (step 6 of the card). With it lines 101 and 102 met steps 3 to 5 as well: everything recalled, every correction of A accepted, signal of A 118.9.

## All trainings

| Size | learning rate | line | recall B (asked 24 times) | recall C (96 times) | corrections accepted, A (never asked) | answers of A that open with a name | the first token tells, A | signal of A | minutes of training |
|---|---|---|---|---|---|---|---|---|---|
| 0.5B | 1e-5 | 101 | 0.0% | 31.2% | 96.4% | 97.9% | 98.4% | 23.5 | 2.4 |
| 0.5B | 2e-5 | 101 | 18.8% | 95.8% | 92.2% | 93.2% | 95.1% | 22.8 | 2.6 |
| 0.5B | 3e-5 | 101 | 70.8% | 100.0% | 82.8% | 89.1% | 95.1% | 23.2 | 2.5 |
| 0.5B | 5e-5 | 101 | 100.0% | 100.0% | 82.3% | 88.5% | 94.6% | 23.9 | 2.8 |
| 0.5B | 5e-5 | 102 | 100.0% | 100.0% | 97.4% | 100.0% | 93.8% | 22.5 | 2.7 |
| 1.5B | 1e-5 | 101 | 0.0% | 25.0% | 100.0% | 100.0% | 100.0% | 70.3 | 4.2 |
| 1.5B | 2e-5 | 101 | 0.0% | 87.5% | 99.5% | 99.5% | 99.5% | 69.8 | 4.7 |
| 1.5B | 3e-5 | 101 | 87.5% | 95.8% | 100.0% | 100.0% | 100.0% | 71.1 | 4.4 |
| 1.5B | 5e-5 | 101 | 95.8% | 100.0% | 100.0% | 100.0% | 100.0% | 74.5 | 4.6 |
| 1.5B | 5e-5 | 102 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 60.5 | 4.7 |
| 3B | 1e-5 | 101 | 0.0% | 20.8% | 89.1% | 97.4% | 98.9% | 66.9 | 7.2 |
| 3B | 2e-5 | 101 | 20.8% | 93.8% | 82.8% | 95.8% | 96.2% | 68.1 | 6.7 |
| 3B | 3e-5 | 101 | 85.4% | 100.0% | 99.0% | 100.0% | 100.0% | 92.8 | 6.9 |
| 3B | 5e-5 | 101 | 95.8% | 100.0% | 97.4% | 97.4% | 98.9% | 97.5 | 4.2 |
| 3B | 5e-5 | 102 | 100.0% | 100.0% | 97.9% | 99.5% | 100.0% | 113.1 | 2.0 |
| 7B | 1e-5 | 101 | 6.2% | 56.2% | 100.0% | 100.0% | 100.0% | 122.3 | 11.0 |
| 7B | 2e-5 | 101 | 79.2% | 95.8% | 100.0% | 100.0% | 100.0% | 119.8 | 10.0 |
| 7B | 3e-5 | 101 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 119.6 | 3.1 |
| 7B | 3e-5 | 102 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 124.1 | 3.1 |
| 7B | 5e-5 | 101 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 119.3 | 3.1 |
| 7B | 5e-5 | 102 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 118.6 | 3.1 |
| 14B | 1e-5 | 101 | 0.0% | 43.8% | 100.0% | 55.2% | 54.3% | 175.6 | 5.3 |
| 14B | 2e-5 | 101 | 62.5% | 72.9% | 100.0% | 58.9% | 57.6% | 184.1 | 5.3 |
| 14B | 3e-5 | 101 | 95.8% | 100.0% | 100.0% | 82.8% | 82.1% | 232.3 | 5.3 |
| 14B | 3e-5 | 102 | 95.8% | 100.0% | 100.0% | 96.4% | 96.4% | 233.1 | 5.3 |

The time of a training says little about the size: up to four models shared one card.

## The raw answers

`SIZE.tar.xz` holds every answer, score and record, without the adapters (their checksums stand in the records). To repeat the choice of a size, unpack the files into a folder WORK and run
`python slad/sizes.py register SIZE WORK TOKENIZER_DIR`, with the tokenizer of the model in TOKENIZER_DIR. It prints the registration file or says why the size is left out.
