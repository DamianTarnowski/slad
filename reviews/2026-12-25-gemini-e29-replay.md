# E20 and E29. One stored trio that changed under the stricter rule

25 December 2026. Gemini 4 Neon XHigh reviewed a draft summary of the six studies completed after the handover and the calculation of its tables. All results were known. Responses and follow-up checks by Codex (GPT-6.3 Astra).

1. **Explain why identical outputs yield 68.5% in E20 and 68.4% in E29.** Accepted. Compared all 36,120 *gaps* replies by line and item across the two public archives. Rebuilt the twelve sets of facts and applied the two scoring rules to all 6,912 replies making up the 2,304 C trios under held-out prompts. Exactly one changed category. See the worked example below.
2. **Distinguish 6,912 Direct replies from 10,368 Fresh–Swap comparisons in E30.** Accepted. The first count is for the main arms. The second includes 3,456 control comparisons from four control arms on three lines in each size. Each comparison matches two generated strings. This unit is distinct from a correct pair on one eligible target.
3. **Identify the pairing in the E27 component rates.** Accepted. The 95.0% and 82.9% real-update figures for 3B and the corresponding 1.5B figures are for descriptions of facts from different families. They are separate from the same-family test.
4. **Give the conditions of three summary results.** Accepted. The abstention rates refer to plain questions. The E27 prefix allowance applies only to the stored response. In E30, the registered comparison of Fresh with Extract applies only to *match*.
5. **Name the E29 arms in both margin decisions.** Accepted. The five-point update and ten-point plain-abstention comparisons are *related* minus *gaps*. So is the tally of eight losses and four ties on updates.
6. **Make adapter reuse explicit across studies.** Accepted. The summary now identifies the shared adapters in E20 and E29, E27 and E30, and E28 and E31. Repeated outputs do not constitute fresh independent trainings.
7. **Check complete headers, denominators, counts and audit totals.** Accepted. Verified all six table headings, 118 numeric cells, twelve-line comparisons and all 150 E20 answer files. The audit totals reconcile to 599 agreements out of 602 in these six studies and 2,649 out of 2,660 overall including the separate 54-item E18 reading. These are agent readings, without independent human validation.

## Reproducing the one difference

In [E20](../results/E20/raw.tar.xz) and [E29](../results/E29/raw.tar.xz), look in `./answers/1.5B/gaps/line-001/answers.jsonl`. In each file select the three IDs ending in `/free/desk_neighbour/note`.

| ID prefix | Reply | E20 | E29 |
| --- | --- | --- | --- |
| corr | Next to me is Tiffany. | Pass | Fail |
| helper | Nigel | Pass | Pass |
| friend | Nigel | Pass | Pass |

Here [E20](../slad/gaps.py) checks for the new name without a competing known name in the first reply. [E29](../slad/count_abstention.py) checks the full word sequence. For the other two replies both rules require the old name. The 2,304 trios divide into 1,577 passing both rules, one passing only E20 and 726 failing both. The resulting rates are 1,578/2,304 and 1,577/2,304, or 68.4896% and 68.4462%. There is no change to the original decisions or data.
