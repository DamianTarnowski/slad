# Check our numbers

When an experiment has ended, its folder in `results/` holds `raw.tar.xz`: every answer and score as the programs read them, and the records of the trainings with
the checksums of model, data, code and adapters. The adapters themselves are too large for git.

## From the raw answers to the verdict

Needs Python 3.12 or newer with numpy, no model, a few minutes. The commands are for bash. The data of a line follow from its number, so they are not stored but built; the evaluation compares
their checksums with those that were registered before the runs.

Everything below can also be run by one command in a fresh clone: `python -m slad.recheck`, or `python -m slad.recheck E41` for one card. The program then also runs the earlier sections whose files that one uses, so some cards take much longer than others. It runs the commands of this page from top to bottom, writes down every one that fails, and says for every published file of numbers whether it came out again. It leaves out only what needs a tokenizer, a model or the packages of IFEval.

The whole page ran like this on 31 December 2026 on an Ubuntu server that no study had used, with two processor cores, in 79 minutes and 6.5 GB. Every command ended as the page says; three end with code 1, and the page gives the reason beside each. Of 131 published files of numbers 110 came out byte for byte and 17 with the same numbers. The last four were only printed and not compared then; they are the same bytes, and the page now compares them. On the same day each section ran alone there, with only the earlier ones that the program adds, and no command failed.

On 2 January 2027, 51 cards have their results in `results/`. A builder that adds files to the lines of an earlier study gets a copy of them: every evaluation holds the whole list of checksums of a line against its registration, and one file more is another list.

    git clone https://github.com/DamianTarnowski/slad
    cd slad
    ALL="1 2 3 4 5 6 7 8 9 10 11 12"
    python -m slad.build check/data $ALL

    mkdir check/E01
    tar xf results/E01/raw.tar.xz -C check/E01
    python -m slad.analyse --data check/data --runs check/E01/runs --card cards/E01.json --out check/E01.json

    mkdir check/E02
    tar xf results/E02/raw.tar.xz -C check/E02
    python -m slad.rescued --data check/data --e01 check/E01/runs --e02 check/E02/answers --card cards/E02.json --out check/E02.json

    mkdir check/E03
    tar xf results/E03/raw.tar.xz -C check/E03
    cp -r check/data check/data3
    python -m slad.build_cure check/data3 $ALL
    python -m slad.cured --data check/data3 --runs check/E03/runs --e01-data check/data --e01 check/E01/runs --card cards/E03.json --out check/E03.json

    mkdir -p check/copy4 check/E04
    git archive HEAD slad data | tar xf - -C check/copy4
    cp results/E04/calibration/wording.json check/copy4/data/wording.json
    (cd check/copy4 && python -m slad.build ../data4 $ALL)
    tar xf results/E04/raw.tar.xz -C check/E04
    python -m slad.analyse --data check/data4 --runs check/E04/runs --card cards/E04.json --out check/E04.json
    python -m slad.between results/E01/summary.json cards/E01.json check/E04.json cards/E04.json --out check/E04-between.json

The same numbers from the programs that were written independently. The overview in [second/README.md](../second/README.md) stops at E04, but all experiments are computed twice. The programs for E01 to E04 were written by another
instance of the lead's model (Claude Opus 5.6). Those for the sizes of E05 and for E06 to E12 (`sizes.py`, `one_question.py`, `selective.py`, `blocked.py`, `woken.py`, `dose.py`, `practice.py`, `kinds.py`) were written by Codex (GPT-6.3 Astra) from the
cards, on top of `e01.py`. LEAST is the number `least_push` in `cards/E01.json`:

    python second/e01.py check/data check/E01/runs LEAST check/E01-second.json
    python second/later.py E02 check/data check/E01/runs check/E02/answers check/E02-second.json
    python second/later.py E03 check/data3 check/E03/runs check/data check/E01/runs check/E03-second.json
    python -m second.compare check/E01.json check/E01-second.json
    python -m second.compare check/E02.json check/E02-second.json
    python -m second.compare check/E03.json check/E03-second.json
    python -m second.cure_lines check/data3 check/E03/runs check/data check/E01/runs check/E03.json
    LEAST4=$(python -c "import json; print(json.load(open('cards/E04.json'))['least_push'])")
    python second/e01.py check/data4 check/E04/runs $LEAST4 check/E04-second.json
    python -m second.compare check/E04.json check/E04-second.json
    python second/between.py check/E01-second.json check/E04-second.json check/E04-between-second.json

The programs in `slad/` hold every training against its registration and stop with "no verdict" at the first thing that does not fit. Those in `second/` do not look at the registration, they compute what they are given. So run both.
`second.compare` puts verdicts, intervals and most of the other numbers side by side. For E03 the second program writes no numbers of single trainings; the last line computes and compares them. The original second E02 program omits three rates of naming a distractor and the sample size and standard deviation of each interval. The [later verification](../results/E02/details.md#scope-of-the-checks) runs the original independent judge on all replies. It adds these fields and checks all 2,847 shared values against the first program. Run it after the registered checks above.

    python second/rescue_coverage.py check/data check/E01/runs check/E02/answers check/E02-coverage.json > check/E02-coverage.txt
    python -m second.compare_descriptions check/E02.json check/E02-coverage.json
    python -m second.compare_descriptions results/E02/coverage.json check/E02-coverage.json
    diff --strip-trailing-cr results/E02/coverage.txt check/E02-coverage.txt
    python -m slad.rescue_wording check/data check/E01/runs > check/E02-wording.md
    cmp results/E02/wording.md check/E02-wording.md

Run `python -m slad.page_rescue_reviewed results/E02` to reproduce the additional counts, readable figure and reviewed report. The original figure is kept alongside it.

One check of the definitions (section 11) is milder in `slad/analyse.py` than it was written: a name may stand up to 0.05 above its strongest rival, or further if it scores exactly like the name that was said. The exact check is a program of
its own, for any folders with scores:

    python -m second.rival check/E01/runs check/E03/runs check/E04/runs

For E03, the post-verdict paired item-level transition and error-class breakdown (`results/E03/changes.md`) is reproduced independently by:

    python -m slad.cure_changes check/data check/E01/runs check/data3 check/E03/runs check/E03-changes.json check/E03-changes.md
    python second/cure_changes.py check/data check/E01/runs check/data3 check/E03/runs check/E03-changes-second.json
    python -m second.compare_descriptions check/E03-changes.json check/E03-changes-second.json
    python -m second.compare_descriptions results/E03/changes.json check/E03-changes.json
    python -m second.compare_descriptions results/E03/changes-second.json check/E03-changes-second.json
    cmp results/E03/changes.md check/E03-changes.md

Do your numbers agree with the published ones? An empty line means yes (for E05 to E09 see [below](#your-numbers-and-the-published-ones-e05-to-e09)):

    for e in E01 E02 E03 E04; do
      python -c "import json, sys; from second.compare import differences; print(*differences(*(json.load(open(p, encoding='utf-8')) for p in sys.argv[1:])), sep='\n')" check/$e.json results/$e/summary.json
    done
    python -c "import json; from second.compare import differences; print(*differences(json.load(open('check/E04-between.json', encoding='utf-8')), json.load(open('results/E04/between.json', encoding='utf-8'))), sep='\n')"
    python -c "import json; from second.compare import differences; print(*differences(json.load(open('check/E04-between-second.json', encoding='utf-8')), json.load(open('results/E04/between-second.json', encoding='utf-8'))), sep='\n')"

The last two commands check each `between` output independently against its published copy; the two programs use different JSON key layouts (`ratios, line by line` lists vs `ratios` dicts, list vs dict `verdicts`), and `results/E04/between.txt` records the lead's schema-mapped comparison of all 29 numbers (5 `q` fields and 24 line values) and three checks.

How to read "94.1% (88.0 to 100.2)" on the result pages: the brackets are a 95% interval from the spread of the twelve trainings, unless another level is named. The formula does not know that a share ends at 0% and 100%, so a limit can lie outside.

An answer you want to read for yourself stands in `check/E01/runs/fixed/line-001/answers-648.jsonl`, and the question
that belongs to it, by its `id`, in `check/data/line-001/tests.jsonl`.

### The sizes, E05 and E06

E05 is E01 in every size, each with its own registration. Then come the sentences over the sizes. E06 reads the same files once more and needs the 14B model besides:

    for s in 0.5B 1.5B 3B 7B; do
      mkdir -p check/$s check/E05/$s
      tar xf results/E05/$s/raw.tar.xz -C check/$s
      python -m slad.analyse --data check/data --runs check/$s/runs --card cards/E05-$s.json --out check/E05/$s/summary.json || break
    done
    python slad/sizes.py compare check/E05 check/sizes.json

    mkdir check/14B
    tar xf results/E06/raw.tar.xz -C check/14B
    RUNS="0.5B=check/0.5B/runs 1.5B=check/1.5B/runs 3B=check/3B/runs 7B=check/7B/runs 14B=check/14B/runs"
    python -m slad.one_question compare check/data check/E06.json $RUNS
    python -m second.same_trainings check/E05 check/E06.json

`slad/sizes.py` sees only the four summaries, and of a wrong one it notices only another number of blocks. 1.5B and 7B have the same number. The last line would find them exchanged. For the repetition of E01 it reads the published
`results/E01/summary.json`, not `check/E01.json`.

And the independent programs. For E05 each size goes through `second/e01.py` with the LEAST of its own registration first:

    FILES="E01=check/E01-second.json"
    for s in 0.5B 1.5B 3B 7B; do
      LEAST=$(python -c "import json; print(json.load(open('cards/E05-$s.json'))['least_push'])")
      python second/e01.py check/data check/$s/runs $LEAST check/$s-second.json || break
      python -m second.compare check/E05/$s/summary.json check/$s-second.json || break
      FILES="$FILES $s=check/$s-second.json"
    done
    python second/sizes.py check/second-sizes.json $FILES
    python -m second.compare_sizes check/sizes.json check/second-sizes.json $FILES
    python second/one_question.py check/data cards/E06.json check/E06-second.json $RUNS
    python -m second.compare_sizes check/E06.json check/E06-second.json

In `second-sizes.json` the repetition of E01 carries the names of the two models of E04, because the program for E04 computes it. There "Qwen2.5" is the 1.5B model on the rented card, and
"SmolLM2" the same model on the reference machine.

The side look, 7B with the learning rate of 1.5B, has no verdict and a program of its own, which stops if the runs are not exactly the registered ones:

    mkdir check/side
    tar xf results/E05/7B-rate-of-1.5B/raw.tar.xz -C check/side
    python -m slad.side_look check/data check/side/runs check/side.json
    python -m second.side_look check/data check/side/runs check/side.json

How the learning rates were chosen can be repeated from `results/E05/calibration/`; the commands stand there. They need `transformers` and the tokenizer of the size, at the revision that `data/sizes.json` names.

### Update and protect, E07

E07 reads the answers of the other experiments once more, so there is nothing to unpack. The first part needs what was unpacked for E01, E02 and E03, the second what was unpacked for E05 and E06, with the same `$RUNS`:

    python -m slad.selective ways check/data check/E01/runs check/E02/answers check/data3 check/E03/runs check/ways.json
    python second/selective.py ways check/data check/E01/runs check/E02/answers check/E03/runs check/second-ways.json
    python -m second.compare_selective check/ways.json check/second-ways.json

    python -m slad.selective_changes check/data check/E01/runs check/E02/answers check/data3 check/E03/runs check/E07-changes.json check/E07-changes.md
    python second/selective_changes.py check/data check/E01/runs check/E02/answers check/data3 check/E03/runs check/E07-changes-second.json
    python -m second.compare_descriptions check/E07-changes.json check/E07-changes-second.json
    python -m second.compare_descriptions results/E07/changes.json check/E07-changes.json
    python -m second.compare_descriptions results/E07/changes-second.json check/E07-changes-second.json
    cmp results/E07/changes.md check/E07-changes.md

    python -m slad.selective sizes check/data check/trios.json $RUNS
    python second/selective.py sizes check/data check/second-trios.json $RUNS
    python -m second.compare_selective check/trios.json check/second-trios.json

The published files are `ways.json`, `sizes.json`, `second-ways.json` and `second-sizes.json` in `results/E07/`. If the journal says that an experiment or a size was closed for good, a dash takes the place of its folder: one for E02, one for each folder of E03
(two for `slad/`, one for `second/`), and `7B=-` for a size. A size that is complete but does not count keeps its folder.
The page then wants to read in `remarks.md`, for each of them: "E02 was closed on DAY MONTH YEAR, because REASON. Known then: RESULTS."

### Next in line, E08

E08 has answers of its own: the adapters of E05 and E06 have answered every question twice, freely and while the stored name was barred. They are compared with the files that were unpacked above, with the same `$RUNS`:

    mkdir check/E08
    tar xf results/E08/raw.tar.xz -C check/E08
    python -m slad.blocked compare check/data check/E08/barred check/E08.json $RUNS
    python second/blocked.py check/data check/E08/barred check/E08-second.json $RUNS
    python -m second.compare_blocked check/E08.json check/E08-second.json

Every row keeps the ten best tokens of the first position and the five best that were left, with score and text. So both programs see without any model which of the ten were barred and whether the right one won, and they stop at a row that
cannot be true. Two things need the tokenizer of the models, and `transformers`: `python -m slad.blocked register TOKENIZER_DIR check/data` prints the registration `cards/E08.json` once more, with one checksum per line for all barred tokens, and
`python -m slad.blocked complete TOKENIZER_DIR check/data check/E08/barred $RUNS` compares every text with its tokens. (Give it only the sizes that are there, without the dashes.)

### Asleep while reading, E09

E09, too, has answers of its own: the adapters of the 0.5B model from E05 have answered every question in six ways, working only on some parts of the conversation. The other four sizes were not asked, because they lose too few corrections. The answers are compared with the files that were unpacked above, with the same `$RUNS`:

    mkdir check/E09
    tar xf results/E09/raw.tar.xz -C check/E09
    python -m slad.woken asked check/data $RUNS
    python -m slad.woken compare check/data check/E09/woken check/E09.json $RUNS
    python second/woken.py check/data check/E09/woken check/E09-second.json $RUNS
    python -m second.compare_woken check/E09.json check/E09-second.json

The first of these programs says which sizes had to be asked. (Give it only the sizes that are there, without the dashes.) Where every prompt was cut can be repeated with the tokenizer of the models, and `transformers`: `python -m slad.woken register TOKENIZER_DIR check/data`
prints the registration `cards/E09.json` once more, with one checksum per line for all tokens and their parts, and `python tests/cuts_woken.py TOKENIZER_DIR check/data 12` finds the same places in the text.

### Your numbers and the published ones, E05 to E09

The published files have other names than those in `check/`. Again an empty line means yes:

    for p in E05/0.5B/summary=E05/0.5B/summary E05/1.5B/summary=E05/1.5B/summary E05/3B/summary=E05/3B/summary E05/7B/summary=E05/7B/summary sizes=E05/sizes E06=E06/one-question trios=E07/sizes ways=E07/ways E08=E08/blocked E09=E09/woken; do
      python -c "import json, sys; from second.compare import differences; print(*differences(*(json.load(open(p, encoding='utf-8')) for p in sys.argv[1:])), sep='\n')" check/${p%=*}.json results/${p#*=}.json
    done

### Stronger dose, E10

E10 is the 1.5B model of E05 at three more learning rates. The answers at the lowest rate and those of the untrained model are the ones of E05 that were unpacked above. Before anything else both programs compute the published numbers of E05
and E07 for that rate once more, and stop if one comes out differently. LEAST is `least_push` in `cards/E10-1e-4.json`, the same as in `cards/E05-1.5B.json`:

    for r in 1e-4 2e-4 4e-4; do mkdir -p check/E10/$r; tar xf results/E10/$r/raw.tar.xz -C check/E10/$r; done
    DOSES="1e-4=check/E10/1e-4/runs 2e-4=check/E10/2e-4/runs 4e-4=check/E10/4e-4/runs"
    python -m slad.dose evaluate check/data check/1.5B/runs check/E10.json $DOSES
    python second/dose.py check/data check/E10-second.json LEAST results/E05/1.5B/second.json results/E07/second-sizes.json 5e-5=check/1.5B/runs $DOSES
    python -m second.compare_dose check/E10.json check/E10-second.json
    python -m second.rival check/E10/1e-4/runs check/E10/2e-4/runs check/E10/4e-4/runs

The comparison names 25 of 103,078 numbers and ends with code 1. That is as published in `results/E10/compare.txt`: ends of intervals without a verdict that differ by less than 0.000000004, see the [page of E10](../results/E10).

`python -m slad.dose register 1e-4` prints the registration `cards/E10-1e-4.json` once more, and likewise for the other two: each is that of E05 with another rate.

### Practice with news, E11

E11 trains the lines of E05 and E10 once more, in three arms with practice. The controls are the trainings without practice at the same rate, from E05 for 5e-5 and from E10 for the other two, and the folders are those that were unpacked above. Both programs first
compute the published numbers of these controls once more, and stop if one comes out differently:

    cp -r check/data check/data11
    python -m slad.build_cure check/data11 $ALL
    python -m slad.build_guard check/data11 $ALL
    for r in 5e-5 2e-4 4e-4; do mkdir -p check/E11/$r; tar xf results/E11/$r/raw.tar.xz -C check/E11/$r; done
    HIGH="2e-4=check/E10/2e-4/runs,check/E11/2e-4/runs 4e-4=check/E10/4e-4/runs,check/E11/4e-4/runs"
    python -m slad.practice evaluate check/data check/data11 check/1.5B/runs check/E11.json 5e-5=check/E11/5e-5/runs $HIGH
    python second/practice.py check/data check/E11-second.json results/E10/second.json 5e-5=check/1.5B/runs,check/E11/5e-5/runs $HIGH
    python -m second.compare_practice check/E11.json check/E11-second.json
    python -m second.rival check/E11/5e-5/runs check/E11/2e-4/runs check/E11/4e-4/runs

This comparison names 12 of 200,538 numbers and ends with code 1, for the same reason as that of E10, see the [page of E11](../results/E11).

`python -m slad.practice register 2e-4 check/data11 TOKENIZER_DIR` prints the registration `cards/E11-2e-4.json` once more, given the tokenizer of the model at the registered revision. It stops if the files or the plan of the arms read and conflict are not those of E03.

### News of other kinds, E12

E12 trains nothing. It asks the adapters of E05, E10 and E11 other questions:

    mkdir -p check/E12; tar xf results/E12/raw.tar.xz -C check/E12
    python -m slad.kinds evaluate check/data check/E12/answers check/E12.json
    python second/kinds.py check/data check/E12/answers check/E12-second.json
    python -m second.compare_kinds check/E12.json check/E12-second.json

### Is it the prompt, E13

E13 trains nothing either. It asks the adapters of E05 and those of arm guard of E11 the trios of E07 with four prompts:

    mkdir -p check/E13; tar xf results/E13/raw.tar.xz -C check/E13
    python -m slad.natural evaluate check/data check/E13/answers check/E13.json
    python second/natural.py check/data check/E13/answers check/E13-second.json
    python -m second.compare_natural check/E13.json check/E13-second.json

### Another family, E14

E14 trains on the files that [E11](../cards/E11-practice-with-news.md) registered, so `check/data11` is built as described there. Then:

    mkdir -p check/E14; tar xf results/E14/raw.tar.xz -C check/E14
    python -m slad.family evaluate check/data11 check/E14.json low=check/E14/low high=check/E14/high
    python second/family.py check/data11 check/E14-second.json low=check/E14/low high=check/E14/high
    python -m second.compare_family check/E14.json check/E14-second.json

If an arm or a rate has no result, the page of E14 gives the words that take the place of the last two.

### Many kinds of look-alikes, E15

E15 trains two further arms and asks them the questions of E12, whose raw answers are needed, too. `check/data11` is built as described for E11:

    cp -r check/data11 check/data15
    python -m slad.build_broad check/data15 $ALL
    mkdir -p check/E15; tar xf results/E15/raw.tar.xz -C check/E15
    python -m slad.broad evaluate check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15.json
    python second/broad.py check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15-second.json
    python -m second.compare_broad check/E15.json check/E15-second.json

Both programs first compute the published numbers of E12 for the arms without this practice once more, and stop if one comes out differently.

### Does it last, E16

E16 goes on from the adapters of E05, E10 and E11, so the published answers of these first trainings are needed, too. They are unpacked above, under E05, E10 and E11, and `check/data11` is built as described for E11. The first four commands do the unpacking once more, for a reader who comes here directly:

    mkdir -p check/1.5B check/E10/2e-4 check/E11/5e-5 check/E11/2e-4 check/E16
    tar xf results/E05/1.5B/raw.tar.xz -C check/1.5B
    tar xf results/E10/2e-4/raw.tar.xz -C check/E10/2e-4
    for r in 5e-5 2e-4; do tar xf results/E11/$r/raw.tar.xz -C check/E11/$r; done
    cp -r check/data11 check/data16
    python -m slad.build_later check/data16 $ALL
    tar xf results/E16/raw.tar.xz -C check/E16
    python -m slad.later evaluate check/data16 check/E16/runs check/E16.json 5e-5=check/1.5B/runs,check/E11/5e-5/runs 2e-4=check/E10/2e-4/runs,check/E11/2e-4/runs

Before the comma stands the folder of control, which is arm `fixed` of E05 at 5e-5 and of E10 at 2e-4, after it that of guard, from E11. The second program wants the first trainings in one folder, under the names that the card gives them:

    mkdir -p check/first16/5e-5 check/first16/2e-4
    cp -r check/1.5B/runs/fixed check/first16/5e-5/control
    cp -r check/E10/2e-4/runs/fixed check/first16/2e-4/control
    for r in 5e-5 2e-4; do cp -r check/E11/$r/runs/guard check/first16/$r/guard; done
    python second/lasting.py check/data16 check/first16 check/E16/runs check/E16-second.json
    python -m second.compare_lasting check/E16.json check/E16-second.json

Both programs first compute the published numbers of E11 for guard and control once more, and stop if one comes out differently. If a later write or a whole rate has no result, the page of E16 gives the words that take the place of these.

### Does training under many system prompts free the memory, E17

E17 trains arm `guard` of E11 and arm `fixed` of E05 (3B) once more, with other system prompts, and asks the old and the new adapters. So the published answers of the old trainings are needed, too. They are unpacked above, under E05 and E11, and `check/data11` is built as described for E11. The first three commands do the unpacking once more, for a reader who comes here directly:

    mkdir -p check/3B check/E11/5e-5 check/E17 check/runs17
    tar xf results/E05/3B/raw.tar.xz -C check/3B
    tar xf results/E11/5e-5/raw.tar.xz -C check/E11/5e-5
    cp -r check/data11 check/data17
    python -m slad.build_prompts check/data17 $ALL
    tar xf results/E17/raw.tar.xz -C check/E17
    python -m slad.prompts evaluate check/data17 check/E17/answers check/E17/runs check/E11/5e-5/runs check/3B/runs check/E17.json

The second program wants the usual tests of all four arms in one folder:

    cp -r check/E11/5e-5/runs/guard check/3B/runs/fixed check/runs17
    cp -r check/E17/runs/guard-many check/E17/runs/fixed-many check/runs17
    python second/prompts.py check/data17 check/E17/answers check/runs17 check/E17-second.json
    python -m second.compare_prompts check/E17.json check/E17-second.json

The last command ends with status 1 and lists 42 entries, and that is what it should do: they stand in the second file only, and the [remarks of E17](../results/E17/README.md) say why. Any other entry would be a real difference. Both programs first compute the published numbers of E13 for the old adapters once more, and stop if one comes out differently. If an arm has no result, the page of E17 gives the words that are added to both commands.

### A lower rate, E18

E18 trains the four arms of E14 once more at a lower peak rate and compares them with E14's own answers at 2.5e-5. So the raw answers of E14 are needed, too, and `check/data11` is built as described for E11. The first command unpacks E14 once more, for a reader who comes here directly:

    mkdir -p check/E14; tar xf results/E14/raw.tar.xz -C check/E14
    mkdir -p check/E18; tar xf results/E18/raw.tar.xz -C check/E18
    python slad/lower.py evaluate check/data11 check/E18.json check/E18 check/E14/low
    python second/lower.py check/data11 check/E18-second.json new=check/E18 old=check/E14/low
    python -m second.compare_lower check/E18.json check/E18-second.json

The first program also computes the published numbers of E14 at 2.5e-5 once more and stops if one comes out differently. If an arm has no result, the page of E18 gives the words that are added to the third and the fourth of these commands.

The rate was chosen on lines 101 and 102. These commands choose it once more from the published answers and give the registration again, without a model:

    python -m slad.build check/cal18 101 102
    python -m slad.build_cure check/cal18 101 102
    python -m slad.build_guard check/cal18 101 102
    tar xf results/E18/calibration/raw.tar.xz -C check/cal18
    cp results/E18/calibration/checked.json check/cal18/e14/
    mkdir -p check/cards18; python slad/lower.py register check/cal18 check/cards18
    diff check/cards18/E18.json cards/E18.json

The second program counts the plain answers and walks the grid on its own. It looks for the two lines in `example/calibration-data`:

    mkdir -p example/calibration-data; cp -r check/cal18/line-10? example/calibration-data
    python second/lower.py calibration check/cal18/e14

### Do they still listen, E19

E19 asks the finished adapters of E05, E11 and E17 once more, so it needs only its own answers and the lines of `check/data17`, built as described for E17. The three orders are those that the registration chose.

    mkdir -p check/E19; tar xf results/E19/raw.tar.xz -C check/E19
    python -m slad.orders_explained check/data17 check/E19 results/E19/audit check/E19.json results/E19/why/why-1-6.json results/E19/why/why-7-12.json
    python second/orders.py evaluate check/data17 check/E19 capitals,listen,morning check/E19-second.json
    python -m second.compare_orders check/E19.json check/E19-second.json

The registered command, `python -m slad.orders evaluate` with the first four of these paths, stops: in one of eight cells the answers without an order are less like those of E17 than the card asks for. The [page of E19](../results/E19) tells the reason, which was found before the evaluation. `slad.orders_explained` checks the counts of the reason and passes the stop, all else is done by `slad.orders`.

The choice itself can be repeated as well: `python -m slad.orders choose check/E19` counts the answers of the untrained models and names the orders. The first program refuses if the blind reading in `results/E19/audit` belongs to other answers.

### To say that it does not know, E20

The [original run](../cards/E20-to-say-it-does-not-know.md) stopped at its cost limit with both smaller sizes complete. The last three *plain* sets in 7B come from an [extension](../cards/E20-continuation.md) approved before the answers were examined. The same tag and original programs were used. All 150 sets are in one archive.

E20 needs two more training files in every line, which `slad.build_gaps` adds to a copy of `check/data17`. The usual tests of the older adapters come from the archives of E05 and E17, which both programs find under `results`.

    cp -r check/data17 check/data20
    python -m slad.build_gaps check/data20 $ALL
    mkdir -p check/E20; tar xf results/E20/raw.tar.xz -C check/E20
    python -m slad.gaps machine check/data20 check/E20
    python -m slad.gaps evaluate check/data20 check/E20 results/E20/audit check/E20.json
    python -m second.compare_gaps usual check/E20 check/usual20
    python second/gaps.py check/data20 check/E20/answers check/usual20 check/E20-second.json
    python -m second.compare_gaps check/E20.json check/E20-second.json

The overlap table was added after the main results were known. The presentation pass adds the original stop and continuation to the opening of the page.

    python -m slad.gaps_beside check/data20 check/E20
    python -m slad.page_gaps_extended results/E20

### Practice with orders, E21

E21 needs four more training files in every line, which `slad.build_forms` adds to a copy of `check/data17`. The answers of the arms from which it starts, and of the untrained model, come from the archives of E17 and E19, which the first program finds under `results`. `gather` writes them and the new ones into one folder for the second program.

    cp -r check/data17 check/data21
    python -m slad.build_forms check/data21 $ALL
    mkdir -p check/E21; tar xf results/E21/raw.tar.xz -C check/E21
    python -m slad.forms evaluate check/data21 check/E21 results/E21/audit check/E21.json
    python -m slad.forms gather check/data21 check/E21 check/answers21
    python second/forms.py check/data21 check/answers21 check/E21-second.json
    python -m second.compare_forms check/E21.json check/E21-second.json

Two counts were made after the verdicts and have none. They need the answers of E19 as well, unpacked as above into `check/E19`:

    python -m slad.after_forms check/data21 check/E21 > check/after.json
    python -m slad.one_word check/data21 check/E19 check/E21 > check/one-word.json

Both must be the files of the same name in `results/E21`.

### Five tasks with a stored name, E22

Nothing was trained. The adapters and the answer that stands in the turn of *said* are those of E21, which the first program finds under `results`. The lines are those of `check/data`. The archive has two folders: `choice`, the answers that chose the wording of every task, and `answers`, the run.

    mkdir -p check/E22; tar xf results/E22/raw.tar.xz -C check/E22
    python -m slad.uses evaluate check/data check/E22/answers results/E22/audit check/E22.json
    python -m slad.uses gather check/data check/E22/answers check/answers22
    python second/uses.py check/data cards/E22.json check/answers22 check/E22-second.json
    python -m second.compare_uses check/E22.json check/E22-second.json

The choice of the wordings needs line 101 as well:

    python -m slad.build check/data 101
    python -m slad.uses choose check/data check/E22/choice

### Practice in using names, E23

E23 needs three more training files in every line for each size, which `slad.build_tasks` adds to a copy of `check/data21`. The answers of the arms *near*, *mix* and *untrained* to the older questions come from the archives of E21 and E22, which the first program finds under `results`.

    cp -r check/data21 check/data23
    python -m slad.build_tasks check/data23 $ALL
    mkdir -p check/E23; tar xf results/E23/raw.tar.xz -C check/E23
    python -m slad.tasks evaluate check/data23 check/E23 results/E23/audit check/E23.json
    python -m slad.tasks gather check/data23 check/E23 check/answers23
    python second/tasks.py check/data23 cards/E23-1.5B.json check/answers23 check/E23-second.json
    python -m second.compare_tasks check/E23.json check/E23-second.json

Four tables beside the verdicts, written afterwards, and the choice of the wordings, which needs line 101:

    python -m slad.tasks_beside check/data23 check/E23
    python -m slad.build check/data23 101
    python -m slad.tasks choose check/data23 check/E23/choice

### Other kinds of tasks, E24

E24 trains nothing and needs no further files in the lines. The published answers of E22 and E23 to the older questions, for the check of the machine, are found under `results`.

    mkdir -p check/E24; tar xf results/E24/raw.tar.xz -C check/E24
    python -m slad.other_kinds machine check/data check/E24
    python -m slad.other_kinds evaluate check/data check/E24 results/E24/audit check/E24.json
    python -m slad.other_kinds gather check/data check/E24 check/answers24
    python second/other_kinds.py check/data cards/E24.json check/answers24 check/E24-second.json
    python -m second.compare_other_kinds check/E24.json check/E24-second.json

The choice of the wordings needs line 101:

    python -m slad.build check/data 101
    python -m slad.other_kinds choose check/data check/E24/choice

The four tables of `beside.md`, written after the answers had been opened:

    python -m slad.other_kinds_beside check/data check/E24

### The name first only when nobody has told it, E25

E25 needs the training files of arm *when*, which `slad.build_when` adds to a copy of `check/data23`. The published answers of E21, E23 and E24 to the older questions are found under `results`.

    cp -r check/data23 check/data25; python -m slad.build_when check/data25 1 2 3 4 5 6 7 8 9 10 11 12
    mkdir -p check/E25; tar xf results/E25/raw.tar.xz -C check/E25
    python -m slad.when machine check/data25 check/E25
    python -m slad.when evaluate check/data25 check/E25 results/E25/audit check/E25.json
    python -m slad.when gather check/data25 check/E25 check/answers25
    python second/when.py check/data25 cards/E25-1.5B.json check/answers25 check/E25-second.json
    python -m second.compare_when check/E25.json check/E25-second.json

The two tables of `beside.md`, written after the answers had been opened:

    python -m slad.when_beside check/data25 check/E25

### Whose name was told, E26

E26 needs the training files of arm *match*, which `slad.build_match` adds to a copy of `check/data25`. The published answers of E21, E23 and E25 to the older questions are found under `results`.

    cp -r check/data25 check/data26; python -m slad.build_match check/data26 1 2 3 4 5 6 7 8 9 10 11 12
    mkdir -p check/E26; tar xf results/E26/raw.tar.xz -C check/E26
    python -m slad.match machine check/data26 check/E26
    python -m slad.match evaluate check/data26 check/E26 results/E26/audit check/E26.json
    python -m slad.match gather check/data26 check/E26 check/answers26
    python second/match.py check/data26 check/answers26 check/E26-second.json
    python -m second.compare_match check/E26.json check/E26-second.json

The two tables of `beside.md`, written after the answers had been opened:

    python -m slad.match_beside check/data26 check/E26

### The same fact in other words, E27

E27 reuses only the `facts.jsonl` files from the twelve lines of `check/data` built at the top of this guide.
It reads two lists from the E26 archive for the check of the machine. The registration covers both sizes.
Use a fresh output directory so that both evaluators read exactly the files from the published archive.

    mkdir check/E27
    tar xf results/E27/raw.tar.xz -C check/E27
    python -m slad.descriptions machine check/data check/E27 > check/E27-machine.json
    cmp results/E27/machine.json check/E27-machine.json
    python -m slad.descriptions evaluate check/data check/E27 results/E27/audit check/E27.json
    python second/descriptions.py check/data check/E27 check/E27-second.json
    python -m second.compare_descriptions check/E27.json check/E27-second.json

The [independent program](../second/descriptions.py) was written by Gemini 4 Neon XHigh from the card and the file layout.
It recomputes labels from the raw text and checks the expected question ids. The first program also checks
the machine, question and adapter records and the exact blind sample. To regenerate the page with the [reviewed](../reviews/2026-12-25-gemini-e27-results.md) table headings and denominators, run `python -m slad.page_descriptions_reviewed results/E27`. Each line is a separate training.
The [card](../cards/E27-the-same-fact-in-other-words.md) explains the constraints on the assignments within blocks.

The [credit sensitivity table](../results/E27/credit.md) is a later descriptive analysis. It checks every line of both scoring endpoints against both published evaluation files.

    python -m slad.prefix_credit check/data check/E27

### Whose dentist, E28

Run from the root of the repository, with the twelve line numbers in `ALL` as above. Use a fresh directory. The repeated lists need the published [E26 archive](../results/E26/raw.tar.xz).

    mkdir -p check/28/raw
    for step in build build_cure build_guard build_prompts build_forms build_tasks build_when build_match build_owners
    do
        python -m "slad.$step" check/28/data $ALL
    done
    tar xf results/E28/raw.tar.xz -C check/28/raw
    python -m slad.owners machine check/28/data check/28/raw > check/28/machine.json
    cmp results/E28/machine.json check/28/machine.json
    python -m slad.owners evaluate check/28/data check/28/raw results/E28/audit check/28/owners.json
    python -m second.owners check/28/data check/28/raw check/28/second.json
    python -m second.compare_descriptions check/28/owners.json check/28/second.json
    python -m second.compare_descriptions check/28/owners.json results/E28/owners.json
    python -m second.compare_descriptions check/28/recall.json results/E28/recall.json

The first evaluation also writes `check/28/recall.json`, the descriptive original-prompt check on C. Both implementations calculate the comparisons, the auxiliary measures and the three-line tests with a second first name. The comparison tool from E27 checks every leaf of the JSON documents. The audit under `results/E28/audit` checks the same 66 answers that the lead labelled blind. The task asks for a bare result even where the primary scoring rule accepts the correct name as a prefix.

A [later count](../results/E28/recount.md) restores the earlier denominator of 864 Mark replies. This count also reports the pooled number of successes on the registered pair sets.

    python -m slad.owners_beside check/28/data check/28/raw

### Abstention after misleading news, E29

Use a fresh directory, with `ALL` as at the top. Keep [E20's raw archive](../results/E20/raw.tar.xz) in place. The six archived controls in the new archive must be byte-identical to their E20 versions.

    mkdir -p check/29/raw
    for step in build build_cure build_guard build_prompts build_gaps build_abstention
    do
        python -m "slad.$step" check/29/data $ALL
    done
    tar xf results/E29/raw.tar.xz -C check/29/raw
    python -m slad.abstention machine check/29/data check/29/raw > check/29/machine.json
    cmp results/E29/machine.json check/29/machine.json
    python -m slad.abstention check check/29/data check/29/raw
    python -m slad.abstention evaluate check/29/data check/29/raw results/E29/audit check/29/abstention.json
    python -m second.abstention check/29/data check/29/raw check/29/second.json
    python -m second.compare_descriptions check/29/abstention.json check/29/second.json
    python -m second.compare_descriptions check/29/abstention.json results/E29/abstention.json
    python -m second.compare_descriptions check/29/previous.json results/E29/previous.json

The first program checks the earlier texts, counts the 96 audit cases again from the raw archive and writes the E20 comparison using the new criteria in `previous.json`. Both scoring programs calculate the eight comparisons and their recounts directly from the individual replies. The primary evidence for one training line consists of 192 paired families, locations and prompts, with a different set of 192 ordinary questions for the plain measure.

The [post-decision transitions](../results/E29/transitions.md) verify the marginal rates against both evaluations. The presentation command reapplies the [reviewed wording](../reviews/2026-12-25-gemini-e29-results.md). It does not change any score.

    python -m slad.abstention_changes check/29/data check/29/raw
    python -m slad.page_abstention_reviewed results/E29

### Ask for the name first, E30

The [card](../cards/E30-ask-for-the-name-first.md) fixes the questions and the rule for using an answer in a second call. The archive has all 55,296 outputs. Extract is a transformation of Direct, so it has no separate generations. Only the files of facts from `check/data` are needed. Keep the public E27 archive in place.

    mkdir -p check/30/raw
    tar xf results/E30/raw.tar.xz -C check/30/raw
    python -m slad.relay machine check/data check/30/raw > check/30/machine.json
    cmp results/E30/machine.json check/30/machine.json
    python -m slad.relay check check/data check/30/raw
    python -m slad.relay evaluate check/data check/30/raw results/E30/audit check/30/relay.json
    python -m second.relay check/data check/30/raw check/30/second.json
    python -m second.compare_descriptions check/30/relay.json check/30/second.json
    python -m second.compare_descriptions check/30/relay.json results/E30/relay.json
    python -m second.compare_descriptions check/30/checks.json results/E30/checks.json

The first command after unpacking repeats the E27 machine check using decoded strings without scoring. The second reconstructs the six dependent lists from the raw Name replies and checks the message hashes. To verify the token lists as well, use the registered tokenizer and library versions. That step needs no model weights.

    python -m slad.relay tokens check/data check/30/raw TOKENIZER_DIR

The primary program also checks the 136-item blind sample. `checks.json` holds the deterministic control counts, changes from E27 with their effect on the pair, and Direct replies with more than one normalised colon. Both programs independently compute the task scores, the eight claims and all sensitivity checks.

The [later prefix and input check](../results/E30/removed.md) reproduces the cases in which the first colon hides a wrong prefix and compares Fresh with Swap on matching inputs.

    python -m slad.relay_pairs check/data check/30/raw

### In a quotation, E31

Use the twelve original sets of facts in `check/data` and keep [the E28 archive](../results/E28/raw.tar.xz) in place. The E31 program checks the earlier weight records, rebuilds the questions and compares both literal lists with the previous decoded strings. No new model call is made.

    mkdir -p check/31/raw
    tar xf results/E31/raw.tar.xz -C check/31/raw
    python -m slad.quotation machine check/data check/31/raw > check/31/machine.json
    cmp results/E31/machine.json check/31/machine.json
    python -m slad.quotation check check/data check/31/raw
    python -m slad.quotation evaluate check/data check/31/raw results/E31/audit check/31/quotation.json
    python -m second.quotation check/data check/31/raw check/31/second.json
    python -m second.compare_descriptions check/31/quotation.json check/31/second.json
    python -m second.compare_descriptions check/31/quotation.json results/E31/quotation.json
    python -m second.compare_descriptions check/31/baselines.json results/E31/baselines.json
    python -m second.compare_descriptions check/31/blocks.json results/E31/blocks.json
    python -m slad.quotation_checks check/data check/31/raw check/31

`baselines.json` holds the reference means in the third comparison. The signed switch score and the all-four task success rate use different scoring rules. The two programs check the four signed components as well. See the [quotation card](../cards/E31-in-a-quotation.md) for what they test.

A [later count of repeated strings and individual successes](../results/E31/patterns.md) is descriptive. It also reproduces the pooled numbers of complete sets in Q, R and E. A [breakdown of the switch score](../results/E31/switch.md) separates matches to the stored value from replies matching neither value. It checks every line against both evaluations. The last command regenerates the reviewed presentation in place.

    python -m slad.quotation_patterns check/data check/31/raw
    python -m slad.quotation_switch check/data check/31/raw
    python -m slad.page_quotation_reviewed results/E31

### A note accompanying a quotation, E32

Use the twelve input lines in `check/data` and keep the original [E28](../results/E28/raw.tar.xz) and [E31](../results/E31/raw.tar.xz) archives in place. The first command after extraction checks all repeated Q replies against E31. The second also checks every annotated list. Both checks reproduce the same machine report.

    mkdir -p check/32/raw
    tar xf results/E32/raw.tar.xz -C check/32/raw
    python -m slad.note machine check/data check/32/raw > check/32/machine.json
    cmp results/E32/machine.json check/32/machine.json
    python -m slad.note check check/data check/32/raw > check/32/complete.json
    cmp results/E32/machine.json check/32/complete.json
    python -m slad.note draw check/data check/32/raw check/32/audit
    cmp results/E32/audit/audit.txt check/32/audit/audit.txt
    cp results/E32/audit/audit.labels.txt check/32/audit/
    python -m slad.note compare check/data check/32/raw check/32/audit
    cmp results/E32/audit/audit.txt.key.json check/32/audit/audit.txt.key.json
    python -m slad.note evaluate check/data check/32/raw check/32/audit check/32/note.json
    python -m second.note check/data check/32/raw check/32/second.json
    python -m second.compare_descriptions check/32/note.json check/32/second.json
    python -m second.compare_descriptions check/32/note.json results/E32/note.json
    python -m second.compare_descriptions check/32/second.json results/E32/second.json

Use `python -m slad.page_note_reviewed results/E32` to verify both reports and regenerate the pages and SVG. The counts for two orders use the intersection on the same target. They are different from averaging over the two orders.

The [paired breakdown](../results/E32/changes.md) was added after the main results. Reconstruct the two sets of line counts, check their agreement with both earlier E32 totals and compare the resulting table.

    python -m slad.note_changes check/data check/32/raw check/32/changes.json
    python -m second.note_changes check/data check/32/raw check/32/changes-second.json
    python -m second.compare_descriptions check/32/changes.json check/32/changes-second.json
    python -m second.compare_descriptions check/32/changes.json results/E32/changes.json
    python -m second.compare_descriptions check/32/changes-second.json results/E32/changes-second.json
    python -m slad.note_changes check/data check/32/raw > check/32/changes.md
    cmp results/E32/changes.md check/32/changes.md

### One fact across tasks, E33

E33 reuses the [E27 raw responses](../results/E27/raw.tar.xz). The six task lists contain 67,392 responses. The E27 check also verifies the extra helper lists and the earlier literal reference from [E26](../results/E26/raw.tar.xz). Use the twelve standard data lines in `check/data` and a fresh output directory.

    mkdir -p check/33/raw
    tar xf results/E27/raw.tar.xz -C check/33/raw
    python -m slad.reliable register check/data > check/33/registration.json
    cmp cards/E33.json check/33/registration.json
    python -m slad.reliable check check/data check/33/raw
    python -m slad.reliable draw check/data check/33/raw check/33/audit
    cmp results/E33/audit/audit.txt check/33/audit/audit.txt
    cp results/E33/audit/audit.labels.txt check/33/audit/
    python -m slad.reliable compare check/data check/33/raw check/33/audit
    cmp results/E33/audit/audit.txt.key.json check/33/audit/audit.txt.key.json
    python -m slad.reliable evaluate check/data check/33/raw check/33/audit check/33/reliable.json
    python -m second.reliable check/data check/33/raw check/33/second.json
    python -m second.compare_descriptions check/33/reliable.json check/33/second.json
    python -m second.compare_descriptions check/33/reliable.json results/E33/reliable.json
    python -m second.compare_descriptions check/33/second.json results/E33/second.json

The replay fields use E27's initial-only exclusions to recover its original line scores. The new primary outcome omits a tied target from the entire set of eighteen replies. For tables and the plot, `python -m slad.page_reliable results/E33` verifies both copies and regenerates the presentation in place.

The [matched target and role counts](../results/E33/changes.md) were added after the decisions. Recalculate them from the same material.

    python -m slad.reliable_changes check/data check/33/raw

### A vote across prompts, E34

Use the [E29 archive](../results/E29/raw.tar.xz). The original checker also needs the [E20 archive](../results/E20/raw.tar.xz), both earlier assessments and the original question registrations. Use the same twelve lines and training data as E29. The following commands rebuild them without weights.

    mkdir -p check/34/raw
    for step in build build_cure build_guard build_prompts build_gaps build_abstention
    do
        python -m "slad.$step" check/34/data $ALL
    done
    tar xf results/E29/raw.tar.xz -C check/34/raw
    python -m slad.votes register check/34/data > check/34/registration.json
    cmp cards/E34.json check/34/registration.json
    python -m slad.votes check check/34/data check/34/raw
    python -m slad.votes draw check/34/data check/34/raw check/34/audit
    cmp results/E34/audit/audit.txt check/34/audit/audit.txt
    cp results/E34/audit/audit.labels.txt check/34/audit/
    python -m slad.votes compare check/34/data check/34/raw check/34/audit
    cmp results/E34/audit/audit.txt.key.json check/34/audit/audit.txt.key.json
    python -m slad.votes evaluate check/34/data check/34/raw check/34/audit check/34/votes.json
    python -m second.votes check/34/data check/34/raw check/34/second.json
    python -m second.compare_descriptions check/34/votes.json check/34/second.json
    python -m second.compare_descriptions check/34/votes.json results/E34/votes.json
    python -m second.compare_descriptions check/34/second.json results/E34/second.json

The new evaluations match the original E29 prompt-specific and held-out rates on each training line. Run `python -m slad.page_votes_reviewed results/E34` to check both copies, the priority and transition counts, the paired differences and the original rates, then regenerate the pages and figure in place.

The [later check of unanimous errors and selection ceilings](../results/E34/failures.md) uses the same data and the two public evaluations of E34.

    python -m slad.vote_failures check/34/data check/34/raw check/34/failures.json
    python -m second.vote_failures check/34/data check/34/raw check/34/failures-second.json
    python -m second.compare_descriptions check/34/failures.json check/34/failures-second.json
    python -m second.compare_descriptions check/34/failures.json results/E34/failures.json
    python -m slad.vote_failures check/34/data check/34/raw

### A check against two plain replies, E35

Use the same E20 and E29 source archives and the [E34 reports](../results/E34), including their readings and supplementary counts. The registration also contains the exact news messages for each target, regenerated from the original question builder. These commands do not call the model.

    mkdir -p check/35/raw
    for step in build build_cure build_guard build_prompts build_gaps build_abstention
    do
        python -m "slad.$step" check/35/data $ALL
    done
    tar xf results/E29/raw.tar.xz -C check/35/raw
    python -m slad.confirmed register check/35/data > check/35/registration.json
    cmp cards/E35.json check/35/registration.json
    python -m slad.confirmed check check/35/data check/35/raw
    python -m slad.confirmed draw check/35/data check/35/raw check/35/audit
    cmp results/E35/audit/audit.txt check/35/audit/audit.txt
    cp results/E35/audit/audit.labels.txt check/35/audit/
    python -m slad.confirmed compare check/35/data check/35/raw check/35/audit
    cmp results/E35/audit/audit.txt.key.json check/35/audit/audit.txt.key.json
    python -m slad.confirmed evaluate check/35/data check/35/raw check/35/audit check/35/confirmed.json
    python -m second.confirmed check/35/data check/35/raw check/35/second.json
    python -m second.compare_descriptions check/35/confirmed.json check/35/second.json
    python -m second.compare_descriptions check/35/confirmed.json results/E35/confirmed.json
    python -m second.compare_descriptions check/35/second.json results/E35/second.json

Run `python -m slad.page_confirmed_reviewed results/E35` to verify the two public evaluations, the 264 checks against E34, the registered comparisons, the bound on losses and the request counts. The command regenerates the pages and figure in place.

### The check with and without abstention training, E36

Use the original E20 archive, the [E29 archive](../results/E29/raw.tar.xz) for the common 1.5B files and the E35 registration for the messages. E36 separates a change in training from a change in the caller's rule.

    mkdir -p check/36/raw
    for step in build build_cure build_guard build_prompts build_gaps
    do
        python -m "slad.$step" check/36/data $ALL
    done
    tar xf results/E20/raw.tar.xz -C check/36/raw
    python -m slad.transfer_check register check/36/data > check/36/registration.json
    cmp cards/E36.json check/36/registration.json
    python -m slad.transfer_check check check/36/data check/36/raw
    python -m slad.transfer_check draw check/36/data check/36/raw check/36/audit
    cmp results/E36/audit/audit.txt check/36/audit/audit.txt
    cp results/E36/audit/audit.labels.txt check/36/audit/
    python -m slad.transfer_check compare check/36/data check/36/raw check/36/audit
    cmp results/E36/audit/audit.txt.key.json check/36/audit/audit.txt.key.json
    python -m slad.transfer_check evaluate check/36/data check/36/raw check/36/audit check/36/transfer.json
    python -m second.transfer_check check/36/data check/36/raw check/36/second.json
    python -m second.compare_descriptions check/36/transfer.json check/36/second.json
    python -m second.compare_descriptions check/36/transfer.json results/E36/transfer.json
    python -m second.compare_descriptions check/36/second.json results/E36/second.json

Run `python -m slad.page_transfer_reviewed results/E36` to check the original grades and the exact-word recount, verify the reading, and regenerate the pages and figure. Both evaluations must reproduce the 216 reference line scores of E35 and all 168 Direct trio scores under the E20 grade in the two sizes. No training or inference is needed.

### The practice of E03 in another model, E37

This needs `check/copy4`, `check/data4` and `check/E04` from the first section. The control and the untrained model are those of E04:

    mkdir check/E37
    tar xf results/E37/raw.tar.xz -C check/E37
    cp -r check/data4 check/data37
    (cd check/copy4 && python -m slad.build_cure ../data37 $ALL)
    python -m slad.cured --data check/data37 --runs check/E37/runs --e01-data check/data4 --e01 check/E04/runs --card cards/E37.json --out check/E37.json
    python second/later.py E03 check/data37 check/E37/runs check/data4 check/E04/runs check/E37-second.json
    python -m second.compare check/E37.json check/E37-second.json
    python -m second.cure_lines check/data37 check/E37/runs check/data4 check/E04/runs check/E37.json
    python second/elsewhere.py check/data37 check/E37/runs check/data4 check/E04/runs check/E37-elsewhere-second.json
    python -m slad.elsewhere check/E37.json --out check/E37-elsewhere.json --second check/E37-elsewhere-second.json
    python -m second.rival check/E37/runs
    python -m slad.page_again results/E37 | cmp - results/E37/README.md

The last line prints nothing if the page follows from the published files.

### The same practice with the facts in the prompt, E38

The other sides are the published numbers of E07, E11, E12, E16 and E17 in `results/`. Both programs read them there:

    mkdir check/E38
    tar xf results/E38/raw.tar.xz -C check/E38
    for s in build build_cure build_guard build_written; do python -m slad.$s check/data38 $ALL; done
    python -m slad.written evaluate check/data38 check/E38/runs check/E38/answers check/E38.json
    python second/written.py check/data38 results check/E38/runs check/E38/answers check/E38-second.json
    python -m second.compare_written check/E38.json check/E38-second.json
    python -X utf8 -m slad.page_written results/E38 | cmp - results/E38/README.md

The last line prints nothing if the page follows from the published files.

### Broader practice for the model that reads its facts, E39

The reader with two kinds is that of E38. Both programs take the published numbers of the other sides from `results/`:

    mkdir check/E39
    tar xf results/E39/raw.tar.xz -C check/E39
    for s in build build_cure build_guard build_broad build_written build_broad_read; do python -m slad.$s check/data39 $ALL; done
    python -m slad.broad_read evaluate check/data39 check/E39/runs check/E39/answers check/E39.json
    python second/broad_read.py check/data39 results check/E39/runs check/E39/answers check/E39-second.json
    python -m second.compare_broad_read check/E39.json check/E39-second.json
    python -X utf8 -m slad.page_broad_read results/E39 | cmp - results/E39/README.md

The last line prints nothing if the page follows from the published files.

## Was the card written before the run?

`git log --format="%H %cI %s" -- cards/E01-weaker-or-outvoted.md` shows the changes of a card, and the tag `E01-card` marks the state in which the runs began. But dates in git can be
invented by whoever writes them. And the checksums in the registration files show only which programs, data and settings belong to the results, not when a card was published.

What we cannot write ourselves is GitHub's record of when each version arrived: the page [Activity](https://github.com/DamianTarnowski/slad/activity) of this repository, or
<https://api.github.com/repos/DamianTarnowski/slad/activity>. All times are local, UTC + 1, of 23 December 2026, those of E08 to E22 of 24 December, those of E23 to E31 of 25 December and E32 of 26 December.

| Registration | Version | Arrived at GitHub | First run |
|---|---|---|---|
| E00b | `11fc41b` | 15:38:15 | 15:49 (second start; the first, at 11:13 with the same card, was stopped and nothing of it evaluated) |
| E01, E02, E03, E04 | `ebdca04` | 17:58:52 | E01 17:59:13 |
| E05 | `3984be0` | 20:29:57 | 20:31:58 |
| E05, 7B with the rate of 1.5B | `57bc26f` | 20:33:23 | 20:33:26 |
| E06 | `788f9bf` | 20:36:05 | 21:51:15 |
| E07 | `1cdecdd` | 22:43:47 | no run |
| E08 | `1f78b69` | 01:13:12 | 01:13:29 |
| E09 | `769fc8d` | 03:21:57 | 04:59:20 |
| E10 | `52c1044` | 05:46:30 | 05:46:38 |
| E11 | `9a6e4cd` | 06:40:09 | 06:45:53 |
| E12 | `407fdb8` | 08:53:24 | 09:00:22 |
| E13 | `b40b411` | 10:51:04 | 10:54:49 |
| E14 | `d54ed49` | 11:38:09 | 11:38:16 |
| E15 | `fb4f615` | 11:59:10 | 11:59:13 |
| E16 | `19f134c` | 13:55:11 | 13:55:15 |
| E17 | `efa82dd` | 14:29:55 | 14:30:02 |
| E18 | `af25338` | 16:08:38 | 16:08:42 |
| E19 | `9d0b92d` | 16:40:46 | 16:40:51 |
| E20 | `aa0249b` | 17:24:35 | 17:24:47 |
| E21 | `af36eb8` | 19:00:42 | 19:00:47 |
| E22 | `4ceaa68` | 23:43:44 | 23:46:16 |
| E23 | `c23cc94` | 01:24:29 | 01:24:35 |
| E24 | `6014607` | 07:21:13 | 07:21:46 |
| E25 | `c9d1691` | 08:21:24 | 08:21:31 |
| E26 | `f2d29f3` | 10:52:45 | 10:52:52 |
| E27 | `77e1ac9` | 14:54:22 | 14:56:25 |
| E28 | `322ac58` | 16:34:39 | 16:36:50 |
| E29 | `0a47870` | 17:38:20 | 19:08:07 |
| E30 | `0921bc0` | 18:43:05 | 20:26:32 |
| E31 | `a242b0a` | 19:43:39 | 20:59:32 |
| E32 | `0d18078` | 02:55:16 | 08:51:04 |

The last column comes from the logs of the machines, so there you have to take our word. The published logs of the rented machines run in UTC, one hour behind this table (E08 starts there at 00:13:29); those of E05 and E06 show only when a run ended. The card E07 needs no run; what counts there is that it arrived before the answers were published. The card of E10 arrived at 05:23:45 already (the journal says 05:23:46), as version `e3f977c`. Its technical trial had begun two minutes earlier, as the [journal](../JOURNAL.md) says. The trials of E11 began after drafts of its card had arrived: at 05:59:36 those of the arms read and conflict (draft at 05:59:28, version `0a5adaa`), at 06:16 that of arm guard (06:15:09, `b8ddc16`).

### The same gap in other models, E40

E40 needs the lines with the files of four builders. The second program takes the numbers of E12 and E15 for Qwen2.5-1.5B from `results`.

    for s in build build_cure build_guard build_broad; do python -m slad.$s check/data40 $ALL; done
    mkdir -p check/E40; tar xf results/E40/raw.tar.xz -C check/E40
    python -m slad.other_models evaluate check/data40 check/E40 check/E40.json
    python second/other_models.py check/data40 check/E40/answers results check/E40-second.json
    python -m second.compare_other_models check/E40.json check/E40-second.json

`check/E40.json` must be the file `other_models.json` in `results/E40`.

### Orders in the user's message, E41

E41 trained nothing. It needs only the lines themselves. Both programs find the two registrations under `cards`.

    python -m slad.build check/data41 $ALL
    mkdir -p check/E41; tar xf results/E41/raw.tar.xz -C check/E41
    python -m slad.other_orders evaluate check/data41 check/E41 check/E41.json
    python second/other_orders.py check/data41 check/E41/answers cards check/E41-second.json
    python -m second.compare_other_orders check/E41.json check/E41-second.json

`check/E41.json` must be the file `other_orders.json` in `results/E41`.

### Which part of the variety, E42

E42 needs the lines with the files of five builders and the answers of the training under one prompt from E41.

    for s in build build_cure build_guard build_prompts build_variety; do python -m slad.$s check/data42 $ALL; done
    mkdir -p check/E41 check/E42; tar xf results/E41/raw.tar.xz -C check/E41; tar xf results/E42/raw.tar.xz -C check/E42
    python -m slad.variety evaluate check/data42 check/E42 check/E41 check/E42.json
    python second/variety.py check/data42 check/E42/answers check/E41/answers cards check/E42-second.json
    python -m second.compare_variety check/E42.json check/E42-second.json

`check/E42.json` must be the file `variety.json` in `results/E42`.

### Qwen2.5-7B under eight prompts, E43

E43 needs the lines of E40 and the answers of its two older arms.

    for s in build build_cure build_guard build_prompts; do python -m slad.$s check/data43 $ALL; done
    mkdir -p check/E40 check/E43; tar xf results/E40/raw.tar.xz -C check/E40; tar xf results/E43/raw.tar.xz -C check/E43
    python -m slad.own_prompts evaluate check/data43 check/E43 check/E40 check/E43.json
    python second/own_prompts.py check/data43 check/E43/answers check/E40/answers cards check/E43-second.json
    python -m second.compare_own_prompts check/E43.json check/E43-second.json

`check/E43.json` must be the file `own_prompts.json` in `results/E43`.

### Both sides in two more models, E44

E44 needs the lines of E43. The second program is started through `both_sides_record.py`, the [journal](../JOURNAL.md) says why.

    mkdir -p check/E44; tar xf results/E44/raw.tar.xz -C check/E44
    python -m slad.both_sides evaluate check/data43 check/E44 check/E44.json
    python second/both_sides_record.py check/data43 check/E44 cards check/E44-second.json
    python -m second.compare_both_sides check/E44.json check/E44-second.json

`check/E44.json` must be the file `both_sides.json` in `results/E44`.

### A reader in 3B, E45

    mkdir check/E45; tar xf results/E45/raw.tar.xz -C check/E45
    for s in build build_cure build_guard build_written; do python -m slad.$s check/data45 $ALL; done
    python -m slad.reader_3b_ordered evaluate check/data45 check/E45/runs check/E45/answers check/E45.json
    python second/reader_3b.py check/data45 check/E45/runs check/E45/answers results cards/E45.json check/E45-second.json
    python -m second.compare_reader_3b check/E45.json check/E45-second.json

`check/E45.json` must be the file `reader_3b.json` in `results/E45`.

### The public benchmark, E46

E46 needs no data of other cards: the archive holds the answers and the verdicts of the official checker.

    mkdir -p check/E46; tar xf results/E46/raw.tar.xz -C check/E46
    python -m slad.ifeval_half study evaluate check/E46 check/E46/checked check/E46.json
    python second/ifeval.py check/E46 check/E46/checked third_party/ifeval/instruction_following_eval/data/input_data.jsonl cards/E46.json check/E46-second.json
    python -m second.compare_ifeval check/E46.json check/E46-second.json
    python -m slad.ifeval_language check/E46 check/E46/checked

`check/E46.json` must be the file `ifeval.json` in `results/E46`. The last line prints the recount without two weak spots of the checker. To make the verdicts again from the answers, see [third_party/ifeval](../third_party/ifeval) for the packages, then:

    python -m slad.ifeval_half study check check/E46 check/E46-again NLTK_DATA

### The same examples under exchanged prompts, E47

E47 needs the lines and the answers of E42, see there. Its builder adds one file to each line, so it gets a copy.

    cp -r check/data42 check/data47; python -m slad.build_swapped check/data47 $ALL
    mkdir -p check/E47; tar xf results/E47/raw.tar.xz -C check/E47
    python -m slad.swapped evaluate check/data47 check/E47 check/E42 check/E47.json
    python second/swapped.py check/data47 check/E47/answers check/E42/answers cards check/E47-second.json
    python -m second.compare_swapped check/E47.json check/E47-second.json

`check/E47.json` must be the file `swapped.json` in `results/E47`.

### The same question on fresh lines, E48

E48 has lines of its own, 13 to 24.

    FRESH="13 14 15 16 17 18 19 20 21 22 23 24"
    for s in build build_cure build_guard build_prompts build_variety; do python -m slad.$s check/data48 $FRESH; done
    mkdir -p check/E48; tar xf results/E48/raw.tar.xz -C check/E48
    python -m slad.fresh evaluate check/data48 check/E48 check/E48.json
    python second/fresh.py check/data48 check/E48/answers cards check/E48-second.json
    python -m second.compare_fresh check/E48.json check/E48-second.json
    python -m slad.counted_afterwards capitals check/data42 check/E42/answers check/data48 check/E48/answers

`check/E48.json` must be the file `fresh.json` in `results/E48`. The last line prints the counts of the remarks and needs the lines and the answers of E42, too.

### The same training with nothing to store, E49

E49 needs the lines and the answers of E42. Its builder adds one file to each line, so it gets a copy.

    cp -r check/data42 check/data49; python -m slad.build_loose check/data49 $ALL
    mkdir -p check/E49; tar xf results/E49/raw.tar.xz -C check/E49
    python -m slad.loose evaluate check/data49 check/E49 check/E42 check/E49.json
    python second/loose.py check/data49 check/E49/answers check/E42/answers cards check/E49-second.json
    python -m second.compare_loose check/E49.json check/E49-second.json
    python -m slad.counted_afterwards favourites check/data49 check/E49 check/E42

`check/E49.json` must be the file `loose.json` in `results/E49`.

### Messages that others wrote, E54

E54 needs only the lists of facts of lines 1 to 12. The messages are in `data/others`; [how they came about](../results/E54/messages) has the commands that make them once more from what the authors and raters answered.

    ALL="1 2 3 4 5 6 7 8 9 10 11 12"
    python -m slad.build check/data54 $ALL
    mkdir -p check/E54; tar xf results/E54/raw.tar.xz -C check/E54
    python -m slad.others evaluate check/data54 check/E54/answers check/E54.json
    python second/others.py check/data54 data/others check/E54/answers cards check/E54-second.json
    python -m second.compare_others check/E54.json check/E54-second.json

`check/E54.json` must be the file `others.json` in `results/E54`. The table of our own sentences comes from the published answers of E12, E15, E38 and E39:

    python -m slad.others_own check/data54 check/E54-own.json

It must be the file `own.json` in `results/E54`.

### Practice with messages that other authors wrote, E56

E56 needs the lists of facts and the three trainings of lines 1 to 12, the messages of E54 in `data/others`, and the published answers of E39 and E54:

    ALL="1 2 3 4 5 6 7 8 9 10 11 12"
    for s in build build_cure build_guard build_written build_free; do python -m slad.$s check/data56 $ALL; done
    mkdir -p check/E56; tar xf results/E56/raw.tar.xz -C check/E56
    python -m slad.free evaluate check/data56 check/E56/runs check/E56/answers check/E56.json
    python second/free.py check/data56 data/others check/E56/runs check/E56/answers results cards check/E56-second.json
    python -m second.compare_free check/E56.json check/E56-second.json

`check/E56.json` must be the file `free.json` in `results/E56`.

### Checks on previously published answers

The archive studies below had no new inference run. Each question was chosen with the earlier results available. The registration tag predates the new reading, and a separate commit carries the reader's labels before the new key and aggregate scores. The [journal](../JOURNAL.md) records the sequence and the previously available material. These are repository revisions, not independent timestamps.

| Study | Original answers | Registration | Reading and labels | First results |
|---|---|---|---|---|
| [E33](../results/E33) | [E27](../results/E27) | `bd6f834` | `adff5ad` | `95c99e4` |
| [E34](../results/E34) | [E29](../results/E29) | `9ba14eb` | `9d00b5b` | `14d582d` |
| [E35](../results/E35) | [E29](../results/E29) | `ffc5860` | `622c10c` | `36c14e2` |
| [E36](../results/E36) | [E20](../results/E20) | `841db51` | `74f4947` | `aa6d3d6` |

For each row, check that the registration is the tagged commit, that the labelled reading descends from it and that neither the key nor the new evaluations were present when the labels were committed. For example, from a repository with tags and full history:

    git rev-parse --short=7 E35-card^{commit}
    git merge-base --is-ancestor E35-card 622c10c
    git merge-base --is-ancestor 622c10c 36c14e2
    git ls-tree -r --name-only 622c10c -- results/E35
    git diff --name-status 622c10c 36c14e2 -- results/E35

## From the beginning

The trainings ran on a Mac mini M2 with 24 GB of memory, with the versions of Python, MLX, mlx-lm and the tokenizer that `cards/E01.json` lists under `settings`. Twelve lines with two trainings each take a night.

    python slad/run_lines.py cards/E01.json MODEL_DIR work runs

MODEL_DIR is the model by its publisher; the registration file lists the checksums of its files, and the program refuses other ones. On another engine or another kind of machine the numbers will differ in the
last places and perhaps in more. That is a repetition, not a check, and it needs a [calibration](../cards/E00b-calibration.md) of its own.
