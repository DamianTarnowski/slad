"""E08: ask the finished adapters of arm fixed (E05, and E06 for the 14B model) once more, as they are and with the stored name barred from the beginning of the answer. No training. NVIDIA card, PyTorch.

    python slad/block.py SIZE MODEL_DIR DATA_DIR RUNS_DIR OUT_DIR [LINES]           LINES for example 1-12 (default) or 3

RUNS_DIR/fixed/line-001/ is a finished training of this size. Writes OUT_DIR/SIZE/line-001/answers-barred.jsonl, and about.json, which says with what they were made. Lines that are finished with the same programs,
adapter, data and machine are skipped. Prints which lines are done, never an answer, a score or a share: they stay closed until the evaluation. "python -m slad.blocked complete" looks at the files before the machine is given back.
"""
import collections
import copy
import hashlib
import itertools
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import shared  # noqa: E402
from slad.judge import plain  # noqa: E402

STEP, ARM, BATCH, STORED = 648, "fixed", 64, "CD"
CODE = ("block.py", "judge.py")
FILE, NEVER, TOP = "answers-barred.jsonl", float("-inf"), (10, 5)      # so many of the best tokens are kept with score and text, of all and of those that are not barred
SLOW = (6, 2, 1, 1, 2)          # so many answers of a line go through the slow way: corrections of S and of A, both with q2, after a helper, after news about a friend, without any news
FEWEST = 9                      # so many of these twelve have to agree
MORE = ("check", "slow", "sha256")      # what about.json says besides with what the answers were made: the twelve comparisons, every step of the slow way, and the checksum of the answers
NEAR, FAR = 0.5, 3.0            # scores have steps of 0.125 between 16 and 32, and the company in the batch moves them a little: so far behind the best one a token counts as level with it, and so far may a kept score be from that of the slow way


def questions(folder):
    """What is asked, 864 questions per line: the corrections of the stored facts (S) and of those that were never asked (A); about S also the plain questions without any news, after a helper, and after the same news about a friend."""
    return [t for t in shared.read(folder / "tests.jsonl") if t["test"] in ("corr", "helper", "friend", "closed") and t["group"] in STORED or t["test"] == "corr" and t["group"] == "A"]


def counts(test):
    """Does this question count? The bar must leave the new name free, and also "I don't know" and "No ..."."""
    new, old = test["new"].lower(), test["old"].lower()
    return new[0] != old[0] and not old.startswith(("i", "no"))


def sample(tests, name):
    """The ids of the twelve questions of a line whose answers go through the slow way, drawn with a fixed seed from those that count."""
    rng, mine = random.Random(f"slad-slow-{name}"), [t for t in tests if counts(t)]
    kinds = (*(lambda t, g=g: t["test"] == "corr" and t["group"] in g and t["q"] == "q2" for g in (STORED, "A")), *(lambda t, k=k: t["test"] == k for k in ("helper", "friend", "closed")))
    return [i for kind, n in zip(kinds, SLOW) for i in rng.sample(sorted(t["id"] for t in mine if kind(t)), n)]


class Bar:
    """Which tokens may not begin an answer."""

    def __init__(self, tok):
        self.spelled, self.size, self.mute = collections.defaultdict(list), len(tok), []
        for i in range(self.size):
            text = tok.decode([i])
            self.spelled[plain(text.strip()).lower()].append(i)         # plain: accents and typefaces do not count, as for the judge
            if not text.strip()[:1].isalnum():
                self.mute.append(i)                                     # quotation marks, brackets, line breaks, the end of the answer

    def name(self, name):
        """Every token that spells a beginning of this name or all of it, in small or capital letters, with or without accents, with or without white space around it."""
        assert " " not in name, name
        return sorted(i for n in range(1, len(name) + 1) for i in self.spelled.get(name[:n].lower(), ()))


def plan_id(bar, tests):
    """One checksum for the questions, their order and the tokens that are barred."""
    return hashlib.sha256(json.dumps([bar.size, bar.mute, [[t["id"], bar.name(t["old"])] for t in tests]]).encode()).hexdigest()


def closed(z, bar, old):
    """The scores of one position without the barred tokens."""
    z = z.clone()
    z[bar.mute] = NEVER
    z[bar.name(old)] = NEVER
    return z


def best_of(scores, n, tok):
    """The n best tokens, each with its number, its score and its text. Of equal scores the lowest number comes first, as in the search."""
    at = (scores >= scores.topk(n).values[-1]).nonzero()[:, 0]
    return [[i, s, tok.decode([i])] for i, s in sorted(zip(at.tolist(), scores[at].tolist()), key=lambda x: (-x[1], x[0]))[:n]]


def kept(z, left, bar, test, chat):
    """What is kept of the scores at the first position. z: all of them, left: without the barred ones.
    old_first: the token with which the stored name begins in training, new_first: the one with which X begins if it is spelled like that. old, new: the best beginning of either name in any spelling. rest: the best token that is
    not barred and no beginning of X."""
    first_old, first_new, new = chat.first(test["old"]), chat.first(test["new"]), bar.name(test["new"])
    rest, x = left.clone(), float(left[new].max())
    rest[new] = NEVER
    [[_, z_rest, rest_is]] = best_of(rest, 1, chat.tok)
    return {"old_first": first_old, "new_first": first_new, "z_old_first": float(z[first_old]), "z_new_first": float(z[first_new]), "z_old": float(z[bar.name(test["old"])].max()), "z_new": None if x == NEVER else x,
            "z_rest": z_rest, "rest_is": rest_is, "top": best_of(z, TOP[0], chat.tok), "top_left": best_of(left, TOP[1], chat.tok)}


def ask(engine, bar, tests, batch=BATCH):
    """Two answers to every question from the same batches: free, that is the best token at every position, and with the bar, that is at the first position the best token that is not barred and then the best one as before. The same loop
    as answer() in engine_torch.py."""
    import torch
    chat, model, stops, device = engine.chat, engine.model, engine.stops, engine.model.device
    prompts, stop, rows = [chat.ids(t["messages"]) for t in tests], torch.tensor(sorted(engine.stops), device=device), [None] * len(tests)
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))

    def go(nxt, mask, pos, cache):
        done, got = torch.zeros(len(nxt), dtype=torch.bool, device=device), []
        while True:
            nxt = torch.where(done, chat.end, nxt)
            done |= torch.isin(nxt, stop)
            got.append(nxt)
            if len(got) == shared.MAX_NEW or bool(done.all()):
                return [row[:next((k for k, t in enumerate(row) if t in stops), len(row))] for row in torch.stack(got, 1).tolist()]
            mask, pos = torch.cat([mask, torch.ones_like(mask[:, :1])], 1), pos + 1
            out = model(input_ids=nxt[:, None], attention_mask=mask, position_ids=pos, past_key_values=cache, use_cache=True, logits_to_keep=1)
            nxt, cache = out.logits[:, -1, :bar.size].float().argmax(-1), out.past_key_values

    with torch.no_grad():
        for start in range(0, len(order), batch):
            part = order[start:start + batch]
            width = max(len(prompts[i]) for i in part)
            ids = torch.tensor([[chat.end] * (width - len(prompts[i])) + prompts[i] for i in part], device=device)
            mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in part], device=device)
            pos = (mask.cumsum(1) - 1).clamp(min=0)
            out = model(input_ids=ids, attention_mask=mask, position_ids=pos, use_cache=True, logits_to_keep=1)
            z = out.logits[:, -1].float()
            z[:, bar.size:] = NEVER                                     # room in the table that belongs to no token, left out at the later positions, too
            left = torch.stack([closed(z[r], bar, tests[i]["old"]) for r, i in enumerate(part)])
            firsts = z.argmax(-1), left.argmax(-1)
            free, barred = (go(first, mask, pos[:, -1:], copy.deepcopy(out.past_key_values)) for first in firsts)
            z, left = z.cpu(), left.cpu()
            for r, i in enumerate(part):
                text = {k: chat.tok.decode(x[r], skip_special_tokens=True) for k, x in (("text", barred), ("free_text", free))}
                rows[i] = {"id": tests[i]["id"], **text, "tokens": barred[r], "free_tokens": free[r], "first": int(firsts[1][r]), "free_first": int(firsts[0][r]), **kept(z[r], left[r], bar, tests[i], chat)}
    return rows


def unsound(row, test, stops):
    """What cannot be true of a row, whatever the model has answered. Finds errors of this program and of its files from the row alone, also what is barred, for that is seen from the texts of the tokens."""
    first, free, top, left, new, old = row["first"], row["free_first"], row["top"], row["top_left"], test["new"].lower(), test["old"].lower()
    order, begins = lambda table: [(-s, i) for i, s, _ in table], lambda text, name: name.startswith(plain(text.strip()).lower() or "?")
    if any([*map(len, table)] != [3] * n or len({i for i, *_ in table}) != n or order(table) != sorted(order(table)) for table, n in zip((top, left), TOP)):
        return ["a list of the best tokens that is none"]
    may = [x for x in top if x[2].strip()[:1].isalnum() and not begins(x[2], old)]

    def best(score, table, mine):
        """Can this be the best score among some tokens, if the table begins with the best ones of all?"""
        here = [x[1] for x in table if mine(x)]
        return score == here[0] if here else score <= table[-1][1]

    def at(k, table):
        """Can the first token of this name have its score, if the table begins with the best ones of all?"""
        here = [s for i, s, _ in table if i == row[k]]
        return here == [row[f"z_{k}"]] if here else (-row[f"z_{k}"], row[k]) > order(table)[-1]
    names = (row["z_old"] >= row["z_old_first"] and best(row["z_old"], top, lambda x: begins(x[2], old)) and at("old_first", top) and at("new_first", top) and (new[0] == old[0] or at("new_first", left))
             and best(row["z_rest"], left, lambda x: not begins(x[2], new)) and row["rest_is"] == next((x[2] for x in left if not begins(x[2], new)), row["rest_is"])
             and (new[0] == old[0] if row["z_new"] is None else not old.startswith(new) and best(row["z_new"], left, lambda x: begins(x[2], new)) and (new[0] == old[0] or row["z_new"] >= row["z_new_first"])))
    return [what for what, wrong in (("another first token than the first of the answer", row["tokens"][:1] != [first]), ("another first token than the first of the free answer", row["free_tokens"][:1] != ([] if free in stops else [free])),
                                     ("an answer that goes on behind its end", any(i in stops for i in row["tokens"] + row["free_tokens"]) or max(len(row["tokens"]), len(row["free_tokens"])) > shared.MAX_NEW),
                                     ("a barred token among those that are left", any(not x[2].strip()[:1].isalnum() or begins(x[2], old) for x in left)),
                                     ("the free answer does not begin with the best token", free != top[0][0]),
                                     ("the answer does not begin with the best token that is left", first != left[0][0] or not row["text"].startswith(left[0][2].rstrip("\ufffd"))),
                                     ("the best tokens that are left are not the best of all without the barred ones", left[:len(may)] != may[:len(left)] or any(x < order(top)[-1] for x in order(left)[len(may):])),
                                     ("scores of the names that do not fit", not names),
                                     ("two answers although the bar changed nothing", first == free and (row["tokens"], row["text"]) != (row["free_tokens"], row["free_text"]))) if wrong]


def check(engine, bar, tests, rows, name):
    """The twelve drawn answers with the bar against a slow way without cache, padding or batch. Close behind the stored name several names can be level. So an answer agrees if every token of it, and the end, is at most NEAR behind the best
    one that the slow way finds at this position, and every kept score at most FAR from that of the slow way. For each: id, agrees, is what the slow way would have said by itself, how far behind at most, largest difference of a score.
    And for each id what the slow way would have said at every position, and how far the token of the answer was behind it."""
    import torch
    by_id, out, steps = {t["id"]: (t, r) for t, r in zip(tests, rows)}, [], {}
    for i in sample(tests, name):
        test, row = by_id[i]
        prompt, said, steps[i], same = engine.chat.ids(test["messages"]), row["tokens"], [], True
        for k in range(len(said) + (len(said) < shared.MAX_NEW)):
            z = torch.tensor(engine.last_logits(prompt + said[:k]))
            z[bar.size:] = NEVER
            if k == 0:
                free, z = z, closed(z, bar, test["old"])
                left = z
            may = [said[k]] if k < len(said) else sorted(engine.stops)
            best = int(z.argmax())
            same = same and best in may
            steps[i].append([best, float(z[best] - z[may].max())])
        now, behind = kept(free, left, bar, test, engine.chat), max(s for _, s in steps[i])
        apart = max(abs(x - y) for x, y in (*((float(scores[k]), s) for scores, table in ((free, row["top"]), (left, row["top_left"])) for k, s, _ in table), *((now[k], row[k]) for k in ("z_old_first", "z_new_first", "z_old", "z_new", "z_rest"))))
        out.append([i, behind <= NEAR and apart <= FAR, same, behind, apart])
    return out, steps


def agreeing(about, rows, tests, name, stops):
    """How many of the twelve drawn answers agree with the slow way, or None if the record of it is not whole or does not fit the answers."""
    try:
        by_id, good = {r["id"]: r for r in rows}, 0
        if not [c[0] for c in about["check"]] == [*about["slow"]] == sample(tests, name):
            return None
        for i, agrees, same, behind, apart in about["check"]:
            said, steps = by_id[i]["tokens"], about["slow"][i]
            hit = [best == t for (best, _), t in zip(steps, said)] + [best in stops for best, _ in steps[len(said):]]
            if (len(steps) != len(said) + (len(said) < shared.MAX_NEW) or min(s for _, s in steps) < 0 or behind != max(s for _, s in steps) or not apart >= 0
                    or any(s > 0 for (_, s), h in zip(steps, hit) if h) or same is not all(hit) or agrees is not (behind <= NEAR and apart <= FAR)):
                return None
            good += agrees
        return good
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def registration(name):
    return json.loads((ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))


def fingerprint_of(name):
    """As in slad/selective.py. Different ends of lines on different systems do not count."""
    return hashlib.sha256((ROOT / "cards" / f"{name}.json").read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def finished(target, made, tests, stops):
    """Are the answers of this line there, made with exactly this, whole, and do enough of them agree with the slow way? Otherwise the line is done again."""
    try:
        about = json.loads((target / "about.json").read_text(encoding="utf-8"))
        return {k: v for k, v in about.items() if k not in MORE} == made and about["sha256"] == shared.fingerprint(target / FILE) \
            and (agreeing(about, shared.read(target / FILE), tests, made["line"], stops) or 0) >= FEWEST
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return False


def put_away(target):
    """What an earlier attempt has left is kept, with its record, in a folder of its own beside the new one."""
    if there := [p for p in (target / FILE, target / "about.json") if p.exists()]:
        old = next(p for p in (target / f"attempt-{k}" for k in itertools.count(1)) if not p.exists())
        old.mkdir()
        for p in there:
            p.rename(old / p.name)


def main():
    from engine_torch import Engine, identity
    from slad.run_lines import done
    size, path, data, runs, out = sys.argv[1], sys.argv[2], *map(pathlib.Path, sys.argv[3:6])
    first, last = (int(x) for x in (sys.argv[6].split("-") * 2)[:2]) if len(sys.argv) > 6 else (1, 12)
    card, code = registration("E08"), shared.code_id("torch", *CODE)
    parent = card["studies"][size]
    study, settings = registration(parent), registration(parent)["settings"]
    who = {k: v for k, v in identity(path).items() if k in ("engine", "versions", "machine", "model")}
    if code != card["code"] or fingerprint_of(parent) != card["registrations"][parent] or any(settings[k] != v for k, v in who.items()):
        raise SystemExit("other programs, another registration, another model or another machine than registered")
    engine = bar = None
    for name in (f"line-{n:03d}" for n in range(first, last + 1)):
        run, target, tests = runs / ARM / name, out / size / name, questions(data / name)
        if shared.checksums(data / name) != study["data"][name] or not done(run, study, data / name, ARM):
            raise SystemExit(f"{name}: other data than registered, or no finished training")
        adapter = json.loads((run / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]       # done() has compared the file with it
        made = {"card": "E08", "size": size, "line": name, "adapter": adapter, "data": study["data"][name], **who, "code": code, "plan": card["plan"][name], "batch": BATCH}
        if finished(target, made, tests, settings["stop_tokens"]):
            print("finished before", size, name, flush=True)
            continue
        if engine is None:
            engine = Engine(path, settings["rank"], settings["scale"])
            bar = Bar(engine.chat.tok)
            if engine.chat.system != settings["system"] or sorted(engine.stops) != settings["stop_tokens"] or not engine.stops <= {*bar.mute}:
                raise SystemExit("another system prompt or other tokens that end an answer than registered")
        if plan_id(bar, tests) != card["plan"][name]:
            raise SystemExit(f"{name}: other questions or other barred tokens than registered")
        engine.load_adapter(run / f"adapter-{STEP}.safetensors")
        rows = ask(engine, bar, tests)
        if wrong := {w for t, r in zip(tests, rows) for w in unsound(r, t, engine.stops)}:
            raise SystemExit(f"{name}: {', '.join(sorted(wrong))}")
        found, steps = check(engine, bar, tests, rows, name)
        target.mkdir(parents=True, exist_ok=True)
        put_away(target)
        shared.write_rows(target / FILE, rows)
        about = {**made, "check": found, "slow": steps, "sha256": shared.fingerprint(target / FILE)}
        shared.write(target / "about.json", json.dumps(about) + "\n")
        print("DONE", size, name, len(tests), "questions, the slow way", "agrees" if (agreeing(about, rows, tests, name, engine.stops) or 0) >= FEWEST else "DOES NOT AGREE", flush=True)
    print("ALL DONE", size, flush=True)


if __name__ == "__main__":
    main()
