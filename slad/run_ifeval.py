"""E46 on a rented card: asks the untrained models and finished adapters the prompts of IFEval. NVIDIA, PyTorch, Linux. No training. It prints no answer and no share of instructions followed.

THE TRIAL, before the registration, twice side by side for each size. Asked are the untrained model and adapters that are in no arm of this card:

    python slad/run_ifeval.py check SIZE MODEL_DIR OUT [batch=N]             before it, also beside other work: is the answering loop right? The untrained model only, in smaller batches if there is little room. Writes OUT/check-SIZE.json. Its times count for nothing
    python slad/run_ifeval.py trial SIZE MODEL_DIR OUT NAME ROUND ...        ROUND is untrained or an adapter file. Writes OUT/trial-SIZE-NAME.json with times, tokens and the check of the answering loop. Only the answers of the untrained model are kept, in OUT/untrained-SIZE.jsonl

THE RUN, after the registration (python -m slad.ifeval register):

    python slad/run_ifeval.py ask cards/E46.json SIZE MODEL_DIR OUT LINES before=SECONDS [untrained] WAY=DIR ...      LINES for example 1,3,5. DIR/line-001/adapter-648.safetensors are the adapters of a way

The order is: untrained, then line by line all ways given. No line is begun that would not end before the time SECONDS (since 1970), judged by the slowest line so far. Several processes may have the same OUT, for other lines or sizes. What is finished and whole is skipped, and what has a record is never asked again: if it is not as registered, the run stops.
Results: OUT/answers/SIZE/untrained and OUT/answers/SIZE/WAY/line-001.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import ifeval as study, shared  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, lines_of, ready  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402

ADAPTER = f"adapter-{study.STEP}.safetensors"
SHRINK = .75                                 # the batch is made smaller when no more than this share of its rows is still being written
LOOKED_AT, FEWEST, BEGIN = 20, 18, 64        # so many of 20 answers must begin with the same three words as those of the library, which writes 64 tokens
SAME, SINGLE, FIT, FIT_LATE = "begin like those of the library", "asked one at a time", "likeliest tokens", "likeliest tokens, behind the 128th"
FIRST_LINE = 480                             # seconds: a line is taken to need so long until the first one has been measured
LIKELIEST = .95                              # so many of the tokens of these answers must be the most likely ones when the whole answer is read at once
now = lambda: time.strftime("%H:%M:%S")


def the_engine(model, size):
    """The engine of E19 with the settings of E19, but for the length and the batch, which only this program uses."""
    return an_engine(model, {k: v for k, v in study.asking(size).items() if k not in ("batch", "longest")})


def answers(engine, prompts, batch, longest):
    """Greedy answers as in engine_torch.answer: sorted by length, padded on the left, the same stop tokens. The difference: rows that have ended leave the batch, so that a few long answers do not hold up the others. Returns the tokens of each answer without the end mark."""
    import torch
    device, order, out = next(engine.model.parameters()).device, sorted(range(len(prompts)), key=lambda i: len(prompts[i])), [None] * len(prompts)
    with torch.no_grad():
        for start in range(0, len(order), batch):
            alive = order[start:start + batch]                     # which prompt stands in which row, None if its answer has ended
            for i in alive:
                out[i] = []
            width = max(len(prompts[i]) for i in alive)
            ids = torch.tensor([[engine.chat.end] * (width - len(prompts[i])) + prompts[i] for i in alive], device=device)
            mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in alive], device=device)
            pos, past = (mask.cumsum(1) - 1).clamp(min=0), None
            while True:
                seen = engine.model(input_ids=ids, attention_mask=mask, position_ids=pos, past_key_values=past, use_cache=True, logits_to_keep=1)
                past, new = seen.past_key_values, seen.logits[:, -1].float().argmax(-1)
                for r, t in enumerate(new.tolist()):
                    if alive[r] is None:
                        continue
                    if t in engine.stops:
                        alive[r] = None
                        continue
                    out[alive[r]].append(t)
                    if len(out[alive[r]]) == longest:
                        alive[r] = None
                going = [r for r, i in enumerate(alive) if i is not None]
                if not going:
                    break
                if len(going) <= SHRINK * len(alive):
                    keep = torch.tensor(going, device=device)
                    past.batch_select_indices(keep)
                    mask, pos, new, alive = mask[keep], pos[keep], new[keep], [alive[r] for r in going]
                ids, mask, pos = new[:, None], torch.cat([mask, torch.ones_like(mask[:, :1])], 1), pos[:, -1:] + 1
            del past, seen
            torch.cuda.empty_cache()                    # two processes share the card
    return out


def one_round(engine, tests, batch=study.BATCH):
    prompts = [engine.chat.ids(t["messages"]) for t in tests]
    said = answers(engine, prompts, batch, study.LONGEST)
    return prompts, said, [{"id": t["id"], "text": engine.chat.tok.decode(x, skip_special_tokens=True), "tokens": len(x)} for t, x in zip(tests, said, strict=True)]


# ---------------- the trial

def likeliest(engine, prompt, said):
    """For every token of an answer: is it the most likely one, if prompt and answer are read at once, without cache, padding or neighbours?"""
    import torch
    with torch.no_grad():
        logits = engine.model(input_ids=torch.tensor([prompt + said], device=next(engine.model.parameters()).device), use_cache=False, logits_to_keep=len(said) + 1).logits[0, :-1]
        return [a == b for a, b in zip(logits.float().argmax(-1).tolist(), said, strict=True)]


def looked_at(engine, prompts, said, rows):
    """Is the loop right? The beginnings against the library's own generate, and every token against a reading of the whole answer, those behind the 128th on their own: there the batch has become smaller."""
    import engine_torch
    some, usual = [(2 * k + 1) * len(rows) // (2 * LOOKED_AT) for k in range(LOOKED_AT)], engine_torch.shared.MAX_NEW
    engine_torch.shared.MAX_NEW = BEGIN
    try:
        theirs, first = [words(engine.library_answer(prompts[k]))[:3] for k in some], lambda x: words(engine.chat.tok.decode(x, skip_special_tokens=True))[:3]
    finally:
        engine_torch.shared.MAX_NEW = usual
    same, single = sum(a == words(rows[k]["text"])[:3] for a, k in zip(theirs, some, strict=True)), None
    if same < FEWEST:                # in E41 the neighbours in a batch were the reason. Asked one at a time there are none
        single = sum(a == first(x) for a, x in zip(theirs, answers(engine, [prompts[k] for k in some], 1, BEGIN), strict=True))
    fits = [likeliest(engine, prompts[k], said[k]) for k in some if said[k]]
    part = lambda xs: sum(xs) / len(xs) if xs else None
    return {SAME: same, SINGLE: single, FIT: part([x for f in fits for x in f]), FIT_LATE: part([x for f in fits for x in f[128:]])}


def check(size, model, out, batch=f"batch={study.BATCH}"):
    trial(size, model, out, None, study.UNTRAINED, batch=int(batch.removeprefix("batch=")))


def trial(size, model, out, name, *some, batch=study.BATCH):
    """Without a name it is the check of the loop alone, and "plan" does not read its record."""
    import torch
    model, out = (pathlib.Path(x).resolve() for x in (model, out))
    if size not in study.SIZES or not some:
        raise SystemExit(__doc__)
    engine, tests, found = the_engine(model, size), study.questions(), {}
    tests = tests[:2 * batch] if not name and batch < study.BATCH else tests          # the check beside other work reads less
    out.mkdir(parents=True, exist_ok=True)
    for k, x in enumerate(x if x == study.UNTRAINED else pathlib.Path(x).resolve() for x in some):
        if x == study.UNTRAINED:
            engine.set_scale(0.0)
        else:
            engine.load_adapter(x)
            engine.set_scale(study.asking(size)["scale"])
        start = time.perf_counter()
        prompts, said, rows = one_round(engine, tests, batch)
        found[f"{k}: {'untrained' if x == study.UNTRAINED else shared.fingerprint(x)}"] = r = {"seconds": round(time.perf_counter() - start, 1), "tokens": sum(r["tokens"] for r in rows), "cut": sum(r["tokens"] >= study.LONGEST for r in rows)}
        who = f"{'trial' if name else 'check'} {size} {name or ''}".strip()
        print(f"{who}, round {k + 1}: {len(rows)} answers with {r['tokens']} tokens in {r['seconds']:.0f} s, {r['cut']} cut, at most {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB, held {torch.cuda.max_memory_reserved() / 2 ** 30:.1f}", now(), flush=True)
        if name and x == study.UNTRAINED:          # the only answers that are kept: their score is public, and it is held against it before the registration
            shared.write_rows(out / f"untrained-{size}.jsonl", rows)
        if k == 0:
            r |= looked_at(engine, prompts, said, rows)
            print(f"{who}: {r[SAME]} of {LOOKED_AT} answers {SAME}{'' if r[SINGLE] is None else f", {SINGLE} {r[SINGLE]}: MISSED THE LIMIT of {FEWEST} side by side, the number goes into the journal"}; {FIT} {r[FIT]}, behind the 128th {r[FIT_LATE]}", flush=True)
            if max(r[SAME], r[SINGLE] or 0) < FEWEST or any((v or 0) < LIKELIEST for v in (r[FIT], r[FIT_LATE])):          # no late token at all is no proof
                raise SystemExit("STOP: the answering loop does not agree with the library. Look for the reason before the registration")
    shared.write(out / (f"trial-{size}-{name}.json" if name else f"check-{size}.json"), json.dumps({"card": "E46", "size": size, "batch": batch, "rounds": found, "code": shared.code_id("torch", *study.PROGRAMS)}, indent=1) + "\n")
    print("TRIAL DONE" if name else "CHECK DONE", size, name or "", now(), flush=True)


# ---------------- the run

def ask(card, size, model, out, some, before, *given):
    card, model, out, where = study.the_card(card), pathlib.Path(model).resolve(), pathlib.Path(out).resolve(), dict(x.partition("=")[::2] for x in given)
    if size not in card["sizes"] or not before.startswith("before=") or not where or set(where) - set(study.WAYS[size]) or any(bool(x) == (w == study.UNTRAINED) for w, x in where.items()):
        raise SystemExit(__doc__)
    before, s, tests, lines = float(before[7:]), card["settings"][size], study.questions(card["questions"]), lines_of(card, some)
    if shared.model_id(model) != s["model"]:
        raise SystemExit("not as registered: the model")
    ids, slowest = [t["id"] for t in tests], 0
    if time.time() + FIRST_LINE > before:
        raise SystemExit(f"THE CLOCK: stops before {size} {now()}")
    with holding(out, size, list(where), lines):                # untrained is named by one process only
        engine = the_engine(model, size)
        if study.list_id(tests, engine.chat.ids) != card["tokens"]:
            raise SystemExit("not the registered questions")
        for n in [None] * (study.UNTRAINED in where) + lines:
            begun, asked = time.time(), False
            if n and begun + (slowest or FIRST_LINE) > before:
                raise SystemExit(f"THE CLOCK: stops before {size}, {n} {now()}")
            for way in ([study.UNTRAINED] if n is None else [w for w in where if w != study.UNTRAINED]):
                target, start = study.folder_of(out, size, way, n), time.perf_counter()
                if (target / "about.json").exists():
                    if wrong := study.flaws(out, card, size, way, n, ids):
                        raise SystemExit("not as registered: " + "; ".join(wrong))
                    print("finished before", size, way, n or "", flush=True)
                    continue
                if n is None:
                    engine.set_scale(0.0)
                else:
                    ready(engine, pathlib.Path(where[way]).resolve() / n / ADAPTER, card["adapters"][size][way][n], s["scale"])
                _, _, rows = one_round(engine, tests)
                target.mkdir(parents=True, exist_ok=True)
                shared.write_rows(target / "answers.jsonl", rows)
                shared.write(target / "about.json", json.dumps({**study.made(card, size, way, n), "sha256": shared.fingerprint(target / "answers.jsonl")}) + "\n")
                if wrong := study.flaws(out, card, size, way, n, ids):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                asked = True
                print("ANSWERED", size, way, n or "", f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s", now(), flush=True)
            if n and asked:
                slowest = max(slowest, time.time() - begun)
    print("ALL ANSWERED", size, *lines, flush=True)


COMMANDS = {"check": (check, 3, 4), "trial": (trial, 5, 99), "ask": (ask, 7, 99)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
