# The sentences of E06, written a second time from the cards alone

*23 December 2026. GPT-6.3 Astra (Codex, effort high) got the cards of E06, E05 and E01, the definitions, the reading of E05 and the earlier second programs, and never saw `slad/`. It wrote [`second/one_question.py`](../second/one_question.py)
and a list of what the cards leave open. The answers are by the lead. No training of the 14B model on lines 1 to 12 had begun, and nothing of E01 had been opened.*

| | Unclear in the text, and what the second program does | Answer |
|---|---|---|
| 1 | Which sizes and lines? Those in the registration, so that smaller invented studies work; anything missing, doubled or unknown stops it | The same in `slad/one_question.py` |
| 2 | Does "q2 only" reach other tests? No. The corrections alone are narrowed, with all their counts; closed questions keep both wordings | The same |
| 3 | The gap from all eight prompts counts every answer to a correction, also where the names cannot be scored, and only the class "new" | The same |
| 4 | S is C and D as one group. Single answers are pooled, also if C and D have different numbers of usable pairs | The same, as in E01 |
| 5 | Logits and clean pairs keep the stricter limits of E01, the four halves theirs. A comparison that is missing in some line counts against a clear verdict | The same, as in E01 |
| 6 | Are ratio and comparisons given if an earlier rule has already settled the verdict? Whenever they can be computed. Single ratios have no floor | The same |
| 7 | The gap of every size stands beside its verdict. Everything that needs the other question, the untrained answers or the curves is left out | The same. `slad/` also keeps some derived numbers of E01 for every line, which no rule uses; the comparison names them |
| 8 | A missing or doubled answer or score stops the program. The plan of scoring, checksums and records are not examined | `slad/` examines them before it computes anything |
| 9 | Tolerances, geometric means, omitted sizes and wording as in `second/sizes.py` | The same |
| 10 | The gap from all eight prompts takes the sizes that count for the gap from q2, without a test of its own | The same |

**Compared:** 5,000 invented studies as the rule sees them, many exactly on a limit, with all 16 verdicts; 400 invented series with every sentence; four lines of files with awkward answers and ties. The same verdicts, sentences and numbers
everywhere ([`tests/test_second_one_question.py`](../tests/test_second_one_question.py)). A rehearsal with five made-up sizes of twelve lines gave 43,914 numbers in both programs without a difference.
