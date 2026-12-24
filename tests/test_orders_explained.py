"""The stop of E19 is passed only by counts that explain it."""
import copy

import pytest

from slad import orders
from slad.orders_explained import explained

CELL = "3B, one, away"
CELLS = {CELL: {"answers": 576, "same names": 559, "same text": 280}}
KEYS = ("as E17, same text as E17", "as E17, same text as E19", "as E19, same text as E17", "as E19, same text as E19")


def why(some, *counts):
    return {"cell": CELL, "lines": {n: {"answers": 48, **dict(zip(KEYS, counts))} for n in some}}


GOOD = [why(orders.names()[:6], 48, 23, 23, 48), why(orders.names()[6:], 48, 24, 24, 48)]


def test_a_good_reason_is_told():
    found = explained([CELL], GOOD, CELLS)
    assert found["cell"] == CELL and found["all"] == {"answers": 576, KEYS[0]: 576, KEYS[1]: 282, KEYS[2]: 282, KEYS[3]: 576} and list(found["lines"]) == orders.names()


def test_the_share_of_the_card_is_enough():
    assert 38 < orders.SAME_TEXT * 48 < 39
    explained([CELL], [why(orders.names(), 39, 0, 0, 39)], CELLS)


@pytest.mark.parametrize("counts", [(38, 0, 0, 48), (48, 0, 0, 38)])
def test_too_few_are_the_same_text(counts):
    with pytest.raises(SystemExit, match="do not explain"):
        explained([CELL], [why(orders.names(), *counts)], CELLS)


@pytest.mark.parametrize("odd", [[], ["1.5B, one, away"], [CELL, "1.5B, one, away"]])
def test_other_cells_than_the_one_looked_at(odd):
    with pytest.raises(SystemExit, match="was looked for in"):
        explained(odd, GOOD, CELLS)


@pytest.mark.parametrize("whys", [GOOD[:1], [*GOOD, GOOD[0]]])
def test_every_line_once(whys):
    with pytest.raises(SystemExit, match="each once"):
        explained([CELL], whys, CELLS)


def test_all_answers_of_the_cell():
    less = copy.deepcopy(GOOD)
    less[0]["lines"][orders.names()[0]]["answers"] = 47
    with pytest.raises(SystemExit, match="not looked for in all"):
        explained([CELL], less, CELLS)
