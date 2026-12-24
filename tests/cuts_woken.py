"""Where are the prompts of E09 cut? Independent of slad.wake.Parts: the parts are found in the text of the prompt, character by character, and compared with the parts token by token. No model, no answers."""
import collections, json, pathlib, sys
sys.path.insert(0, ".")
from slad import wake
from slad.world import SYSTEM
from slad.shared import Chat
from slad.rescue import questions
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(sys.argv[1]); data = pathlib.Path(sys.argv[2])
chat = Chat(tok, SYSTEM); parts = wake.Parts(chat)
seen, count, bad = collections.defaultdict(collections.Counter), 0, 0
show = lambda ids: tok.decode(ids)
for folder in sorted(data.glob("line-*"))[:int(sys.argv[3]) if len(sys.argv) > 3 else 12]:
    tests = questions(folder)
    for t, ids in zip(tests, wake.prompts_of(chat, tests)):
        mine = parts(ids); m = t["messages"]
        pieces = [show([i for i, p in zip(ids, mine) if p == k]) for k in range(4)]
        count += 1
        assert "".join(pieces) == show(ids) and mine == sorted(mine)
        # by the text alone
        head, tail = f"<|im_start|>system\n{SYSTEM}", "<|im_start|>assistant\n"
        question = f"<|im_start|>user\n{m[-1]['content']}<|im_end|>\n"
        note = m[0]["content"][len(SYSTEM):]
        middle = "".join(f"<|im_start|>{x['role']}\n{x['content']}<|im_end|>\n" for x in m[1:-1])
        whole = head + note + "<|im_end|>\n" + middle + question + tail
        assert m[0]["content"].startswith(SYSTEM) and whole == show(ids), (t["id"], whole, show(ids))
        news = "" if not note and not middle else (middle if not note else SYSTEM[-1] + note + "<|im_end|>\n" + middle)
        first = whole[:len(whole) - len(news) - len(question) - len(tail)]
        if pieces != [first, news, question, tail]: bad += 1; print("DIFFERENT", t["id"], [p[-40:] for p in pieces], [x[-40:] for x in (first, news, question, tail)]) if bad < 4 else None
        kind = "none" if not news else "note" if note else "turn"
        a, b, c = mine.count(0), mine.count(0) + mine.count(1), len(ids) - mine.count(3)
        seen[kind][repr(show(ids[a - 2:a])) + " | " + (repr(show(ids[a:a + 4])) + " ... " + repr(show(ids[b - 3:b])) + " | " if news else "") + repr(show(ids[b:b + 3])) + " ... " + repr(show(ids[c - 2:c])) + " | " + repr(show(ids[c:]))] += 1
        seen["tokens of the system prompt before the cut, " + kind][a] += 1
print(count, "prompts,", bad, "cut somewhere else than the text says")
for k, v in seen.items(): print(k, len(v)); [print("    ", n, x) for x, n in v.most_common(6)]
print("bare system prompt:", len(parts.system), "tokens, ends with", [show([t]) for t in parts.system[-4:]])
