# Literature

Only papers whose text the lead opened, with what was found there. Broader search notes (about 100 papers, read by search
agents) were used to pick them; anything not listed here has not been checked and is not cited.

## What was already known before we started (23 December 2026)

| Source | What it shows | What it leaves open for us |
|---|---|---|
| [2605.05686](https://arxiv.org/abs/2605.05686), The Circuit Basis of Metacognitive Failure in Language Models | Qwen2.5-3B-Instruct with LoRA. Adapters that learnt facts in many wordings "recall every stored fact across phrasings but no longer read the context at all", which the authors call context deafness | Facts are entity-to-digit codes; only the finished model is tested; no split between the trained fact, the trained question and general reading |
| [2505.01812](https://arxiv.org/abs/2505.01812), New News | Qwen2.5 family, also 1.5B. While a model learns news by fine-tuning it can get worse at using the same news given in context ("curse of overexposure"); longer training often repairs it | The context agrees with the training there; it does not correct it |
| [2410.23042](https://arxiv.org/abs/2410.23042), Toward Understanding In-context vs. In-weight Learning | A 1.8B model fine-tuned on a few "X lives in Y" pairs sometimes answers the trained city although the prompt states another | A demonstration on a handful of names |
| [2510.02370](https://arxiv.org/abs/2510.02370), How Training Data Shapes the Use of Parametric and In-Context Knowledge | Small models trained from scratch: frequent entities move towards memory, rare ones keep following the context | Not a finished instruction-tuned model with an adapter |
| [2607.08393](https://arxiv.org/abs/2607.08393), Why Memorized Knowledge Fails to Generalize | LoRA of rank 8 on Qwen2.5-3B stores 10 to 10,000 facts at 0.98 to 1.00 | Capacity is therefore not our question |
| [2606.11712](https://arxiv.org/abs/2606.11712), Substrate Asymmetry in User-Side Memory | A per-user adapter admits that a fact is missing in 8.7% of cases, retrieval in 99.0% | "Does it know what it does not know" is answered there; we only keep a small check |
| [2612.33143](https://arxiv.org/abs/2612.33143), Recall Is Not Enough | A per-user adapter recalls the fact in 94% of direct questions but applies it unprompted in 6%, against 73% with the fact in context (52 facts, one seed) | A reason to keep facts in the prompt, whatever we find |
| [2607.11020](https://arxiv.org/abs/2607.11020), Can a Language Model Continually Learn Facts in its Weights? | Facts written one after another into Qwen3: varied examples keep older facts much better than repeated statements | We use twelve wordings per fact for the same reason |
| [2506.15480](https://arxiv.org/abs/2506.15480), Instruction Tuning with and without Context | Training with context makes models rely more on the context | The likely cure, a candidate for a later experiment |
| [2602.03696](https://arxiv.org/abs/2602.03696) (CoRSA), [2611.25235](https://arxiv.org/abs/2611.25235) (Some Memories Must Fade) | Methods for updating facts in the weights (abstracts read) | We study what happens before the update is trained |
| [2606.19172](https://arxiv.org/abs/2606.19172) (User as Engram), [2606.27472](https://arxiv.org/abs/2606.27472) (Supersede), [2603.01097](https://arxiv.org/abs/2603.01097) (LoRA as Knowledge Memory) | Neighbouring work: facts outside the global adapter, text notes, capacity of LoRA memory (abstracts read) | |

## What we did not find

After about 20 searches per angle: a study on a small finished instruction model with LoRA that separates the lost
acceptance of corrections into a part tied to the stored fact, a part tied to having been asked that question without
context, and a general loss of context reading. Not finding it is not proof that it does not exist.
