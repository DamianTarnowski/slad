# Check our numbers

When an experiment has ended, its folder in `results/` holds `raw.tar.xz`: every answer and score as the programs read them, and the records of the trainings with
the checksums of model, data, code and adapters. The adapters themselves are too large for git.

## From the raw answers to the verdict

Needs Python 3.12 or newer with numpy, no model, a few minutes. The data of a line follow from its number, so they are not stored but built; the evaluation compares
their checksums with those that were registered before the runs.

    git clone https://github.com/DamianTarnowski/slad
    cd slad
    LINES="1 2 3 4 5 6 7 8 9 10 11 12"
    python -m slad.build check/data $LINES

    mkdir check/E01
    tar xf results/E01/raw.tar.xz -C check/E01
    python -m slad.analyse --data check/data --runs check/E01/runs --card cards/E01.json --out check/E01.json

    mkdir check/E02
    tar xf results/E02/raw.tar.xz -C check/E02
    python -m slad.rescued --data check/data --e01 check/E01/runs --e02 check/E02/answers --card cards/E02.json --out check/E02.json

    mkdir check/E03
    tar xf results/E03/raw.tar.xz -C check/E03
    cp -r check/data check/data3
    python -m slad.build_cure check/data3 $LINES
    python -m slad.cured --data check/data3 --runs check/E03/runs --e01-data check/data --e01 check/E01/runs --card cards/E03.json --out check/E03.json

The same numbers from the programs that were written independently. LEAST is the number `least_push` in `cards/E01.json`:

    python second/e01.py check/data check/E01/runs LEAST check/E01-second.json
    python second/later.py E02 check/data check/E01/runs check/E02/answers check/E02-second.json
    python second/later.py E03 check/data3 check/E03/runs check/data check/E01/runs check/E03-second.json
    python -m second.compare check/E01.json check/E01-second.json

The last line works for the other two in the same way. An answer you want to read for yourself stands in `check/E01/runs/fixed/line-001/answers-648.jsonl`, and the question
that belongs to it, by its `id`, in `check/data/line-001/tests.jsonl`.

## Was the card written before the run?

`git log --format="%H %cI %s" -- cards/E01-weaker-or-outvoted.md` shows the changes of a card, and the tag `E01-card` marks the state in which the runs began. Dates in git can be
invented by whoever writes them. So look also at what cannot be written afterwards: the records in `raw.tar.xz` hold the checksums of programs, data and settings
that the registration file `cards/E01.json` names.

## From the beginning

The trainings ran on a Mac mini M2 with 24 GB of memory, with the versions of Python, MLX, mlx-lm and the tokenizer that `cards/E01.json` lists under `settings`. Twelve lines with two trainings each take a night.

    python slad/run_lines.py cards/E01.json MODEL_DIR work runs

MODEL_DIR is the model by its publisher; the registration file lists the checksums of its files, and the program refuses other ones. On another engine or another kind of machine the numbers will differ in the
last places and perhaps in more. That is a repetition, not a check, and it needs a [calibration](../cards/E00b-calibration.md) of its own.
