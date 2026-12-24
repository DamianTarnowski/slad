"""E19, step 4 of the card: why the answers without an order differ from those of E17 in one of the eight cells. NVIDIA, PyTorch, Linux.

    python slad/why_orders.py MODEL_DIR WORK OLD OUT ANSWERS17 FOUND LINES        WORK, OLD and OUT as in slad/run_orders.py, ANSWERS17 the folder "answers" of E17. LINES for example 1-12

It takes the cell that failed: 3B, one prompt, asked under "default". Everything is that of E19, namely program, engine, limit of 128 tokens, adapters and machine, and two lists are asked with every adapter:

    as E17    the second list of E17, so every question stands in the batch in which it stood there
    as E19    the list of facts of E19 once more, so every question stands in the batch in which it stood there

FOUND gets only counts: how many of the 48 answers per line, cut to 64 tokens, are the same text as in E17 and as in E19. No answer is printed and nothing is judged.
If "as E17" gives the text of E17 and "as E19" that of E19, then the machine, the program and the limit are the same or do not matter, and the neighbours in the batch are what is left.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import orders, prompts, run_orders, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402

SIZE, WAY, PROMPT = "3B", orders.ONE, "away"


def read(path):
    return {r["id"]: r for r in map(json.loads, filter(None, path.read_text(encoding="utf-8").split("\n")))}


def main(model, work, old, out, answers17, found, some):
    model, work, old, out, answers17, found = (pathlib.Path(x).resolve() for x in (model, work, old, out, answers17, found))
    card, arm, table = orders.the_card(ROOT / "cards" / "E19.json"), orders.ARMS[SIZE][WAY], {}
    which, word = orders.IN_E17[PROMPT]
    engine = run_orders.an_engine(model, card["settings"][SIZE])
    cut = lambda text, tokens: orders.shortened(engine.chat.tok, text, tokens)
    for n in parse_lines(some):
        adapter = old / SIZE / arm / n / run_orders.ADAPTER
        if shared.fingerprint(adapter) != card["adapters"][SIZE][WAY][n]:
            raise SystemExit(f"{n}: not the registered adapter")
        engine.load_adapter(adapter)
        engine.set_scale(card["settings"][SIZE]["scale"])
        lists = {"as E17": prompts.lists_of(SIZE, work / SIZE / n, engine.chat.ids)[which], "as E19": orders.lists_of(work / SIZE, WAY, n, card["orders"])["facts"]}
        said = {}
        for k, tests in lists.items():
            texts, counts, _ = engine.answer([engine.chat.ids(t["messages"]) for t in tests], batch=orders.BATCH)
            said[k] = {t["id"]: cut(x, c) for t, x, c in zip(tests, texts, counts, strict=True)}
        there = {"E17": {k: cut(r["text"], r["tokens"]) for k, r in read(answers17 / SIZE / arm / n / f"{which}.jsonl").items()}, "E19": {k: cut(r["text"], r["tokens"]) for k, r in read(orders.folder_of(out, SIZE, WAY, n) / "facts.jsonl").items()}}
        asked = [t for t in lists["as E19"] if (t["prompt"], t["order"]) == (PROMPT, orders.NONE) and t["group"] in orders.STORED]
        name = {"as E17": lambda t: f"closed/none/{word}/{t['slot']}", "as E19": lambda t: t["id"]}
        name |= {"E17": name["as E17"], "E19": name["as E19"]}
        table[n] = {"answers": len(asked), **{f"{k}, same text as {e}": sum(said[k][name[k](t)] == there[e][name[e](t)] for t in asked) for k in lists for e in there}}
        found.parent.mkdir(parents=True, exist_ok=True)
        shared.write(found, json.dumps({"cell": f"{SIZE}, {WAY}, {PROMPT}", "lines": table, "all": {k: sum(x[k] for x in table.values()) for k in table[n]}}, indent=1) + "\n")
        print(n, table[n], flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 8:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
