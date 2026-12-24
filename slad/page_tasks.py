"""The page of E22 as slad/page_uses.py makes it, with its first paragraph corrected.

    python -X utf8 -m slad.page_tasks results/E22 > results/E22/README.md

slad/page_uses.py was written before the run and is not changed any more. Its first paragraph names five tasks, but by the rule of the card "yes or no" went out before the run. And it says that in the way "stored" the name is nowhere in the conversation, but in "whose" the question itself holds a name. Nothing else is different: no number, no verdict and no sentence about one.
"""
from . import page_uses

FIRST = ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" Asked for the name, the adapters of [E21](../E21) nearly always say it. "
         "Here they had four tasks: give its first letter, write it in capitals, choose which of two descriptions belongs to it, put it into a sentence. Each task was asked three times about the same stored facts: with the name nowhere in the turns before the task (*stored*), "
         "after the adapter had been asked for the name and had answered (*said*), and after the user had said it (*told*). Only in the task with the two descriptions the question itself holds the name.")
as_registered = page_uses.plain_words


def plain_words(d):
    if d["tasks"] != ["letter", "capitals", "whose", "gap"]:
        raise SystemExit("the first paragraph speaks of four tasks")
    _, *rest = as_registered(d)
    yield from (FIRST, *rest)


if __name__ == "__main__":
    page_uses.plain_words = plain_words
    page_uses.main()
