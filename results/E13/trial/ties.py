"""On the rented machine, after the trial of E13: python ties13.py SIZE=MODEL DATA ADAPTERS OUT LINE [WAY ...]
Why do some answers of the trial not hold the names of the library's answer? For the same 20 answers of every way: how far are our token and the library's token at the first difference below the best score there, computed once more without company in the batch, without padding and without cache?
Prints for every answer that differs, whether the names differ, too. Prints no answer."""
import pathlib, sys
import torch
ROOT = next(p for p in (pathlib.Path("/root/slad"), *pathlib.Path(__file__).resolve().parents) if (p / "slad" / "natural.py").is_file()); sys.path[:0] = [str(ROOT / "slad"), str(ROOT)]
import engine_torch  # noqa: E402
from slad import kinds, natural, run_kinds, run_natural, shared  # noqa: E402
(size, _, model), (data, adapters, out), name, ways = sys.argv[1].partition("="), map(pathlib.Path, sys.argv[2:5]), sys.argv[5], sys.argv[6:]
run_natural.longer(engine_torch)
e, line = engine_torch.Engine(model, run_kinds.RANK, run_kinds.SCALE), natural.judge_of(data, name)
for way in ways:
    path = run_kinds.adapter_of(adapters / size, way, name)
    e.set_scale(0.0) if path is None else (e.load_adapter(path), e.set_scale(run_kinds.SCALE))
    tests = natural.questions(data / name, ("A",) if path else natural.groups(way))
    ids = [e.chat.ids(m) for m in natural.prompts(tests, data / name, way)]
    said = {r["id"]: r for r in shared.read(out / size / way / name / "answers.jsonl")}
    for k in run_natural.picked(tests, f"{size}-{way}-{name}"):
        ours, x = said[tests[k]["id"]]["text"], torch.tensor([ids[k]], device=e.model.device)
        got = e.model.generate(input_ids=x, attention_mask=torch.ones_like(x), max_new_tokens=natural.LONGEST, do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None, eos_token_id=sorted(e.stops), pad_token_id=e.chat.end)[0, x.shape[1]:].tolist()
        lib = e.chat.tok.decode(got, skip_special_tokens=True)
        if lib == ours:
            continue
        text = lambda ids: e.chat.tok.decode(ids, skip_special_tokens=True)
        # our tokens were not kept, only their text. So: the first token of the library after which its text is no longer the beginning of ours, and there the likeliest token with which it still is (or the end)
        at = next(j for j in range(len(got)) if not ours.startswith(text(got[:j + 1])) or (got[j] in e.stops and text(got[:j]) != ours))
        with torch.no_grad():
            logits = e.model(input_ids=torch.tensor([ids[k] + got[:at]], device=e.model.device), use_cache=False).logits[0, -1].float()
        so_far = text(got[:at])
        fits = lambda i: so_far == ours if i in e.stops else len(text(got[:at] + [i])) > len(so_far) and ours.startswith(text(got[:at] + [i]))
        mine = next(i for i in logits.argsort(descending=True).tolist() if fits(i))
        best = logits.max().item()
        print(f"{size} {way} {name} {tests[k]['cell']} {tests[k]['test']}: {'the same names' if line.names(lib) == line.names(ours) else 'OTHER NAMES'}; first difference at token {at + 1} of {len(got)}; without cache the library's token lies {best - logits[got[at]].item():.3f} "
              f"and ours {best - logits[mine].item():.3f} below the best score ({best:.2f})", flush=True)
print("TIES DONE")
