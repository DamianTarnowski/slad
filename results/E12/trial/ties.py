"""On the rented machine, after the trial of E12: python ties12.py MODEL DATA ADAPTERS OUT LINE [WAY ...]
Why are some answers of the trial not those of the library? For the same 20 answers of every way: is every token of ours, and the end, level with the best one that the publisher's library finds at this position without company in the batch, without padding and without cache?
Prints for every answer that differs how far our token and the library's token at the first difference are apart there. Prints no answer."""
import json, pathlib, sys
import torch
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from slad import kinds, shared  # noqa: E402
sys.path.insert(0, str(ROOT / "slad"))
from engine_torch import Engine  # noqa: E402
model, data, adapters, out, name, *ways = sys.argv[1:]
data, adapters, out = map(pathlib.Path, (data, adapters, out))
e = Engine(model, 8, 4.0)
for way in ways:
    path = None if way in (kinds.BARE, kinds.WRITTEN) else adapters / way / name / "adapter-648.safetensors"
    e.set_scale(0.0) if path is None else (e.load_adapter(path), e.set_scale(4.0))
    tests = kinds.questions(data / name, ("A",) if path else ("C", "A"))
    ids = [e.chat.ids(m) for m in kinds.prompts(tests, data / name, way)]
    said = {r["id"]: r for r in shared.read(out / way / name / "answers.jsonl")}
    picked = [k * len(tests) // 20 + 3 for k in range(20)]
    for k in picked:
        ours = said[tests[k]["id"]]["text"]
        x = torch.tensor([ids[k]], device=e.model.device)
        got = e.model.generate(input_ids=x, attention_mask=torch.ones_like(x), max_new_tokens=shared.MAX_NEW, do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None, eos_token_id=sorted(e.stops), pad_token_id=e.chat.end)[0, x.shape[1]:].tolist()
        lib = e.chat.tok.decode(got, skip_special_tokens=True)
        if lib == ours:
            continue
        mine = e.chat.tok.encode(ours, add_special_tokens=False) + [e.chat.end]
        at = next((j for j, (a, b) in enumerate(zip(mine, got)) if a != b), min(len(mine), len(got)) - 1)
        with torch.no_grad():
            logits = e.model(input_ids=torch.tensor([ids[k] + got[:at]], device=e.model.device), use_cache=False).logits[0, -1].float()
        best = logits.max().item()
        print(f"{way} {name} {tests[k]['id'].split('/')[0]}: first difference at token {at + 1} of {len(got)}; without cache the library's token lies {best - logits[got[at]].item():.3f} and ours {best - logits[mine[at]].item():.3f} below the best score ({best:.2f})", flush=True)
print("TIES DONE")
