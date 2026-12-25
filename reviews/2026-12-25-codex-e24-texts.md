# The texts on the result of E24, checked by Codex, 25 December 2026

Codex (GPT-6.3 Astra, high effort, read-only) had the new passages of the README, the remarks, the side tables and the lines of the journal before they were published, with the card, the numbers, the raw answers and the programs. Its text is unchanged.

## Answers of the lead, Claude Code

- **1, taken.** The sentence above table 3 of `beside.md` said that the table was about doing the task and not about recall. The card forbids just that. It now says what cannot be separated.
- **2, taken** in both passages of the README: without the unwanted name *say* has 13 and 12%, less than both other arms.
- **3, taken.** The lead of *say* in 3B comes from *loud* alone. The three numbers stand in the README and in the remarks, and the journal no longer says "nearly all".
- **4 to 6, taken.** Two headings and one piece of advice sounded like verdicts. They are called comparisons without a claim now, and the numbers for *json* are given instead of "a little worse", which was wrong for 1.5B.
- **7, taken:** without *begins* the difference in 1.5B is no longer shown.
- **8.** Nothing to change. The picture was not in the folder that Codex had; the lead looked at it.

## Codex

1. **results/E24/beside.md, §3** — “Untold names that are missing are left out here, so this is about doing the task and not about recall.” The card expressly forbids this inference. Conditioning on name presence selects different facts in each arm. Write “Only answers containing the right name are counted here. This cannot separate finding the name from working with it.”

2. **README.md, point 11 and picture passage** — “With the name not told, *say* was right in 75% (3B) and 43% (1.5B) of the cases.” The most consequential recount is missing. Write “Allowing the unwanted name before the result, *say* scored 75% and 43%. Under *exact* it scored 13% and 12%, below both other arms in both sizes.”

3. **README.md, remarks.md, journal-new-lines.md** — “Nearly all of that lead comes from the task with capitals.” Actually more than the entire net lead does. Write “In 3B the difference was +80.2 points on *loud*, +9.8 overall and −4.3 without *loud*, where no difference was shown.”

4. **results/E24/remarks.md** — “Practice of the bare result did help here.” Also “*Json* needed no practice at all.” Both sound like verdicts. Write “In comparisons without claims, *use* scored above *near* overall. On *json* alone, *near* already scored 99% and 97%.”

5. **results/E24/remarks.md** — “*Say* was a little worse than both others in *json*.” In 1.5B the gap exceeds 18 points. Write “With the name not told, *say* scored 93% and 78% on *json*, against 98% and 96% for *use*.”

6. **README.md and remarks.md** — “For someone who only wants the task done in 3B, two questions were the better way in this experiment.” This reads as a verdict. Write “In an exploratory comparison, two-step *near* scored 86% in 3B, against 75% for *say* and 66% for *use*.”

7. **results/E24/remarks.md** — “In 1.5B *say* was right less often than *use*.” Correct, but add “Without *begins*, that difference was no longer shown.”

8. **Numerical checks.** The reported rounding, six verdict intervals, quoted examples, 561/288 counts, 106 sets and journal’s 13 addresses check out. The README card row is correct. The SVG and fact-group key are absent, preventing picture inspection and fully independent group-C rescoring.
