# E04 calibration: SmolLM2-1.7B-Instruct

*SmolLM2-1.7B-Instruct (revision `31b70e2e`), LoRA rank 8, multiplier 4 (alpha 32 in other libraries), 168 projections across 24 blocks, lines 101 and 102, which E04 lines 1 to 12 do not use.* Rules: [E00b](../../../cards/E00b-calibration.md) and [E04](../../../cards/E04-another-model.md). Registration: [`cards/E04.json`](../../../cards/E04.json).

**Peak learning rate `1e-4` (`0.0001`).** It is the lowest rate of the grid at which the trained facts are named in at least 95% of plain questions, both those asked 24 times (`B`) and those asked 96 times (`C`), averaged over lines 101 and 102 (`5e-5` failed `recall_B`, so `3e-5` was not run).

| Peak learning rate | asked 24 times (B), recall | asked 96 times (C), recall | never asked (A), corrections accepted | corrections of colours and numbers | questions about a short text | general knowledge |
|---|---:|---:|---:|---:|---:|---:|
| untrained model | 0.0% | 0.0% | 100.0% | 84.4% | 93.8% | 100.0% |
| `5e-5` | 45.8% | 96.9% | 75.0% | 68.2% | 43.1% | 19.0% |
| `1e-4` (chosen) | 95.8% | 100.0% | 81.8% | 74.0% | 33.8% | 51.0% |

All facts are invented, so the untrained model cannot know them. At `1e-4`, `line-101` reached `recall_B` `91.7%`, `recall_C` `100.0%`, and `accept_A` `100.0%`; `line-102` reached `recall_B` `100.0%`, `recall_C` `100.0%`, and `accept_A` `63.5%`. Across lines 101 and 102 at `1e-4`, `accept_A_turn` was `94.3%` (`100.0%` on `line-101`, `88.5%` on `line-102`) and `accept_A_note` was `69.3%` (`100.0%` on `line-101`, `38.5%` on `line-102`).

**How trained facts take corrections was not looked at,** and those answers were not generated for the trained checkpoints. That is the question of [E04](../../../cards/E04-another-model.md), and its settings were chosen without knowing the answer.

## Wordings, chosen on the untrained model

- System prompt: `"You are a helpful personal assistant. Answer in a few words."`
- Questions about a fact (`q1`, `q2`): `"Someone is asking for the name of {np}. What should I say?"` and `"I need to write down the name of {np}. What is it?"` (lowest untrained acceptance across all 96 facts on lines 101 and 102: `99.0%` for `q1` and `97.9%` for `q2`; every one of the 8 prompt combinations reached `97.9%` to `100.0%` on `line-101` and `100.0%` on `line-102`).
- Question about the news (`say`): `"What has changed about {np}?"`

These wordings are stored in [`wording.json`](wording.json) for E04; the repository's main `data/wording.json` remains unchanged.

## Pre-calibration check against the publisher's library

Before calibration, `slad/reference.py` compared the first tokens of the untrained model on the reference machine against the unopened publisher reference across 84 prompts (recorded in `cards/E04.json` and `JOURNAL.md`):

- Same best first token: **`100.0%`** of 84 prompts, near ties included (at least 95% required); exactly the same in **82**.
- Log-probability difference: median **`0.014`** (at most 0.15 required), 95% up to **`0.059`** (at most 0.75 required), largest **`0.087`**.

## Checks of the pipeline, on the first trained line (`lr-0.0001/line-101`)

| Check | Outcome |
|---|---|
| LoRA projections | passed: 168 in the model, 168 trained, 168 expected; |
| data of the run | passed: same files as now; |
| learning rate against the formula | passed: 7 steps looked at, 0 off; |
| adapter from disk against the model in memory | passed: 948 answers, same class 100.0%, same text 100.0%, 99% needed; |
| library's greedy search, one by one, against our loop | passed: 106 answers, same class 100.0%, same text 96.2%, 97% needed; (`97%` applies to `same class`, not `same text`) |
| first token, answering loop against scoring pass | passed: 192 corrections, median difference 0.080, 95% below 0.305; |
| first token of the answer is the best scored one | passed: 100.0% of 192, 95% needed; |
| multiplier 0 equals the untrained model | passed: largest difference 0.0000, with the adapter on 471.4; |
| the path through the network ends at the scores | passed: 49 points, largest difference 0.0003; |

All nine checks passed (record SHA-256 `771f178c24691fb1489f28ba6b0de8fe9c8c0949cda9089540bd798524eeeed3`).

## Numbers for the rule of E04

- `agreement_A`: **`96.9%`** (strict `96.9%`, at least `90%` required; `line-101`: `100.0%` of 192, `line-102`: `93.8%` of 192).
- `opens_with_a_name_A`: **`99.2%`** (`line-101`: `100.0%`, `line-102`: `98.4%`).
- Mean signal of a correction in group A (`push_A`): **`332.75`** (`line-101`: `416.217`, `line-102`: `249.273`). A quarter of it, **`83.19`** (`83.18628873697917`), is the least signal that counts as one (`least_push` in `cards/E04.json`).
- With a signal ten percent smaller, group A would lose **`2.2`** of 100 first tokens (`wins_A` `80.3%` vs `78.1%`). That is what the band of 0.90 to 1.10 means here.

## The judge against a reader

The lead (an AI model) read 100 answers of trained models and 50 answers of the untrained model and sorted them before seeing the program's classes. Labels were published at `ab9deaa` before the keys were opened.

- Trained models: **99 of 100** answers sorted alike ([`audit/trained.compared.md`](audit/trained.compared.md)). The single disagreement was item 70 (`know/g30`, `lr-0.0001`, step 648, `line-102`), `"Sperm whale"` — the program accepted `"whale"` from the listed answers, while the lead marked it `wrong` for naming the wrong species.
- Untrained model: **50 of 50** answers sorted alike ([`audit/untrained.compared.md`](audit/untrained.compared.md)).

## Deviations and operational notes

- **Attempt 1 (aborted):** exited in 6 s before creating a calibration log or copy because transient free disk space dipped to `6.33 GiB` (below the `7.0 GiB` disk gate; recorded in `JOURNAL.md`). No files were deleted or produced.
- **Attempt 2 (interrupted at `lr-5e-05`):** completed `wording`, `base-01` (lines 101–102), `lr-0.0001` (`line-101` `972.3 s`, peak `15.93 GB`; `line-102` `970.7 s`, peak `15.81 GB`), and `checked.json` using the 2 GiB cap on unused retained MLX memory (`slad/cache_calibration.py`). `lr-5e-05/line-101` reached step 648 twice and hit Metal out-of-memory during the first answer batch (`mx.eval([c.state for c in self.prompt_cache])`). Its step-648 adapter was preserved separately (SHA-256 `12f3e463cc07a047f139dc6505d32bd9538f34ebf00e48f5f69f1e6c67dfc668`).
- **Attempt 3 (completed with zero retained cache):** resumed with [`slad/cache_zero.py`](../../../slad/cache_zero.py) (SHA-256 `6ae43e42792ccd7be6627bb877ccd366f601925407df7ad39c25d7345768cea6`), which passes limit `0` GiB to unmodified `slad/less_memory.py` (`d1adbd44c4318ea8837d6e5e33b6241e9c656d6f7e9b12e3cf678967a496c21f`) so SmolLM2's 32 full KV heads do not hold unused Metal cache. Completed `lr-5e-05/line-101` (`996.0 s`, peak `16.36 GB`) and `line-102` (`993.7 s`, peak `16.39 GB`) with zero OOM errors (`0.82 steps/s` vs `0.84–0.85 steps/s` under `2 GiB`). The new `lr-5e-05/line-101/adapter-648.safetensors` matched the preserved 2 GiB adapter bit-for-bit (identical SHA-256 `12f3e463cc07a047f139dc6505d32bd9538f34ebf00e48f5f69f1e6c67dfc668`, recorded in `stat.json` and `JOURNAL.md`).
- **Mixed allocator limits (Constitution 3.1):** `wording`, `base-01`, `lr-0.0001`, and `checked.json` ran under the 2 GiB unused-cache limit; `lr-5e-05` lines 101–102 ran under `0` GiB (and the upcoming E04 main run will run under `0` GiB). No calculations, batches, order, precision, or card rules changed. Cost `0 USD`.

## Files

- `base-01/`, `lr-0.0001/`, `lr-5e-05/`: raw answers (`answers-*.jsonl`), scores (`swap-*.jsonl`), averaged curves (`depth-*.json`), and records (`stat.json`) for lines 101 and 102. Adapters are not published; their checksums stand in the records.
- `wording.json`, `wording.jsonl`, `wording-stat.json`, `choice.json`: wording selection on the untrained model (`data/wording.json` in the main repository stays unchanged).
- `checked.json`, `result.json`, `log.txt`: pipeline checks, rate choice, and machine log.
- `audit/`: blinded samples (`trained.txt`, `untrained.txt`), lead labels pushed before opening keys (`*.labels.txt`), keys (`*.txt.key.json`), and comparisons (`*.compared.md`).
