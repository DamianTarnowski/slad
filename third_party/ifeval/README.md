# IFEval, the official checker and prompts

Copied without a change from [google-research/google-research](https://github.com/google-research/google-research/tree/e6890f85757dd84e27ca6df2dd30651dafad28e0/instruction_following_eval), folder `instruction_following_eval`, commit `e6890f85757dd84e27ca6df2dd30651dafad28e0`. Copyright of the Google Research Authors, Apache License 2.0 ([LICENSE](LICENSE), the file of that repository). Left out: the tests, the example answers and the command line program. The paper: Zhou et al., [Instruction-Following Evaluation for Large Language Models](https://arxiv.org/abs/2311.07911).

Used by `slad/ifeval.py` for card E46. `python -m slad.ifeval check` needs Python with these packages, in an environment of its own:

    pip install nltk==3.10.4 langdetect==1.0.9 immutabledict==4.3.1 absl-py==2.5.1 numpy
    python -c "import nltk; nltk.download('punkt_tab', download_dir='NLTK_DATA')"

The program compares the checksums of these files and of the English sentence data of nltk, and the two versions that can change a verdict (nltk, langdetect), with those registered in `cards/E46.json`.

What we set from outside, without a change in the files: the seed 0 of `langdetect`, which else guesses anew at every call, and Python's `random` before every prompt with the key of the prompt. The second matters for two prompts only, 1122 and 1129: they ask for the signs "#" and "!", the checker accepts letters only and draws a random letter in their place. So these two instructions are not checked as they are asked, in all arms in the same way.
