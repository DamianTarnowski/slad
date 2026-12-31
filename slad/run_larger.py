"""E55 on the reference machine: asks larger models of its model server the questions of E39 and E54. Nothing is trained. It never shows an answer or a share.

    python slad/run_larger.py trial WORK OUT -- PYTHON -u slad/polite.py TRIES                         line 101, which is in no study: plain questions twice, and made-up messages
    python slad/run_larger.py run CARD.json WORK OUT MODELS LINES -- PYTHON -u slad/polite.py TRIES    MODELS for example gemma,qwen and LINES for example 1-12
    python slad/run_larger.py ask WHAT WORK OUT MODEL LINE                                             one model in one line, called by the two above. WHAT is trial or the card

polite.py takes a working model process of the server for somebody else. Here that process is ours, so this sign is switched off. Requests from other computers still pause us, and then our model leaves the memory.
Every answer is written at once, so that a list goes on where it was interrupted. The questions do not depend on each other. A list with a record is never asked again: if it is not as registered, the run stops.
"""
import json
import os
import pathlib
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, larger as study, shared  # noqa: E402
from slad.polite import SERVER  # noqa: E402

NOBODY = "(?!)"          # a pattern that fits no process


def call(path, body=None, seconds=900):
    """What the server says. The first question after a pause has to wait until the model is in memory again."""
    data = None if body is None else json.dumps(body).encode("utf-8")
    with urllib.request.urlopen(urllib.request.Request(SERVER + path, data, {"Content-Type": "application/json"}), timeout=seconds) as r:
        return json.loads(r.read().decode("utf-8"))


def identity(model):
    """The server, the files of the model and how it writes a conversation, as the registration names them"""
    name = study.MODELS[model]
    listed = {m["name"]: m["digest"] for m in call("/api/tags")["models"]}
    about = call("/api/show", {"model": name})
    return {"server": call("/api/version")["version"], "name": name, "digest": listed[name],
            "written with": {k: about.get(k) for k in ("template", "parameters", "system", "renderer", "parser")}, "details": about["details"]}


def answer(model, talk):
    r = call("/api/chat", {"model": study.MODELS[model], "messages": talk, "stream": False, "think": False, "keep_alive": "10m", "options": study.OPTIONS})
    if r["message"].get("thinking") or not r.get("done") or r.get("done_reason") not in study.ENDS:
        raise SystemExit(f"PROBLEM: the server did not answer as asked: {sorted(r)}, {r.get('done_reason')}, thinking: {bool(r['message'].get('thinking'))}")
    if r.get("prompt_eval_count", 0) + study.OPTIONS["num_predict"] > study.OPTIONS["num_ctx"]:
        raise SystemExit("PROBLEM: a conversation does not fit into the window of the model")
    return {"text": r["message"]["content"], "tokens": r["eval_count"], "end": r["done_reason"]}


def open_what(what):
    if what == "trial":
        return study.STAGES[0], None, [study.TRIAL_LINE]
    card = study.the_card(path=what)
    return study.STAGES[1], card, kinds.names(card)


def missing(stage, card, folder, out, model, name):
    """The lists of this line that have no record yet"""
    asked = study.asked_of(folder, card is None)
    some = [k for k in asked if not (out / model / name / f"about-{k}.json").exists()]
    kinds.stop([x for k, tests in asked.items() if k not in some for x in study.flaws(out, stage, model, name, k, tests, study.plan_of(k, tests, folder), card)])
    return some


def begun(part, tests):
    """The whole rows of an interrupted list, as far as they are the first questions in their order"""
    rows = []
    for t, raw in zip(tests, part.read_text(encoding="utf-8").split("\n") if part.exists() else ()):
        try:
            row = json.loads(raw)
        except ValueError:
            break
        if not isinstance(row, dict) or row.get("id") != t["id"]:
            break
        rows.append(row)
    return rows


def ask(what, work, out, model, name):
    (stage, card, _), folder, target = open_what(what), work / name, out / model / name
    todo = missing(stage, card, folder, out, model, name)
    if not todo:
        return print(f"{model} {name}: asked already", flush=True)
    here, asked = identity(model), study.asked_of(folder, card is None)
    kinds.stop([f"{model}: another {k} than registered" for k in here if card and card["models"][model][k] != here[k]])
    target.mkdir(parents=True, exist_ok=True)
    for which in todo:
        tests, part = asked[which], target / f"{which}.part"
        talks, plan = study.talks(tests, folder, which.split("-")[0]), study.plan_of(which, tests, folder)
        kinds.stop([f"{model}, {name}, {which}: not the registered questions"] * (card is not None and card["asked"][name][which] != plan))
        rows, start, places = begun(part, tests), time.perf_counter(), {}
        before = len(rows)
        shared.write_rows(part, rows)
        answer(model, talks[0])          # loads the model, so that the times are those of the questions
        with part.open("a", encoding="utf-8", newline="\n") as f:
            for t, talk in list(zip(tests, talks, strict=True))[before:]:
                began = time.perf_counter()
                rows.append({"id": t["id"], **answer(model, talk)})
                f.write(json.dumps(rows[-1], ensure_ascii=False) + "\n")
                f.flush()
                places.setdefault(t.get("place", "none"), []).append(time.perf_counter() - began)
        about = {**study.made(stage, model, name, which, plan, here), "taken over": before, "seconds": round(time.perf_counter() - start, 1), "seconds a question": {k: round(sum(v) / len(v), 3) for k, v in places.items()}}
        shared.write_rows(target / f"{which}.jsonl", rows)
        shared.write(target / f"about-{which}.json", json.dumps({**about, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
        part.unlink()
        print(f"ANSWERED {model} {name} {which}: {len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {about['seconds']} s", flush=True)


def run(what, work, out, models, some, prefix):
    from slad.analyse import parse_lines
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    stage, card, lines = open_what(what)
    if some:
        kinds.stop([f"{n} is no line of the study" for n in parse_lines(some) if n not in lines])
        lines = parse_lines(some)
    kinds.stop([f"{m} is no model of the study" for m in models if m not in study.MODELS])
    if ENGINE.stem != "engine_mlx":
        raise SystemExit("not the reference machine")
    os.environ["POLITE_MODELS"] = NOBODY
    driver = Driver(None, work, prefix)
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as driver.lock:
        driver.build("build", lines)
        kinds.stop([f"{n} is not the registered line" for n in lines if card and shared.checksums(work / n)["facts.jsonl"] != card["facts"][n]])
        for model in models:
            for n in lines:
                if missing(stage, card, work / n, out, model, n):
                    driver.run(ROOT / "slad" / "run_larger.py", "ask", what, work, out, model, n)
                    kinds.stop([f"{model} {n}: {k} left no answers" for k in missing(stage, card, work / n, out, model, n)])
                print(f"DONE {model} {n} {time.strftime('%H:%M:%S')}", flush=True)
            call("/api/generate", {"model": study.MODELS[model], "keep_alive": 0})          # the memory is free again
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    if what == "ask" and len(rest) == 5:
        ask(rest[0] if rest[0] == "trial" else str(pathlib.Path(rest[0]).resolve()), *full(rest[1:3]), *rest[3:])
    elif what == "trial" and len(rest) == 2:
        run("trial", *full(rest), list(study.MODELS), "", prefix)
    elif what == "run" and len(rest) == 5 and rest[0] != "trial":
        run(str(pathlib.Path(rest[0]).resolve()), *full(rest[1:3]), rest[3].split(","), rest[4], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
