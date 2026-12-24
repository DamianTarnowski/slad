# Literature

Only papers whose text the lead opened, with what was found there. Broader search notes (about 100 papers, read by search
agents) were used to pick them; anything not listed here has not been checked and is not cited.

## What was already known before we started (23 December 2026)

| Source | What it shows | What it leaves open for us |
|---|---|---|
| [2605.05686](https://arxiv.org/abs/2605.05686), The Circuit Basis of Metacognitive Failure in Language Models | Qwen2.5-3B-Instruct with LoRA. Adapters that learnt facts in many wordings "recall every stored fact across phrasings but no longer read the context at all", which the authors call context deafness. If the prompt contradicts such a fact, "the answer starts on the stored code and then drifts into one that matches neither source", and this error "is not visible at the first digit" (section 4.1) | Facts are entity-to-digit codes; only the finished model is tested; no split between the trained fact, the trained question and general reading. A warning for us: a score at the first token can miss what goes wrong later, so our answers are judged whole, and they must agree with the first token in 90% |
| [2505.01812](https://arxiv.org/abs/2505.01812), New News | Qwen2.5 family, also 1.5B. While a model learns news by fine-tuning it can get worse at using the same news given in context ("curse of overexposure"); longer training often repairs it | The context agrees with the training there; it does not correct it |
| [2410.23042](https://arxiv.org/abs/2410.23042), Toward Understanding In-context vs. In-weight Learning | A 1.8B model fine-tuned on a few "X lives in Y" pairs sometimes answers the trained city although the prompt states another | A demonstration on a handful of names |
| [2510.02370](https://arxiv.org/abs/2510.02370), How Training Data Shapes the Use of Parametric and In-Context Knowledge | Small models trained from scratch: frequent entities move towards memory, rare ones keep following the context | Not a finished instruction-tuned model with an adapter |
| [2607.08393](https://arxiv.org/abs/2607.08393), Why Memorized Knowledge Fails to Generalize | LoRA of rank 8 on Qwen2.5-3B stores 10 to 10,000 facts at 0.98 to 1.00 | Capacity is therefore not our question |
| [2606.11712](https://arxiv.org/abs/2606.11712), Substrate Asymmetry in User-Side Memory | A per-user adapter admits that a fact is missing in 8.7% of cases, retrieval in 99.0% | "Does it know what it does not know" is answered there; we only keep a small check |
| [2612.33143](https://arxiv.org/abs/2612.33143), Recall Is Not Enough | A per-user adapter recalls the fact in 94% of direct questions but applies it unprompted in 6%, against 73% with the fact in context (52 facts, one seed) | A reason to keep facts in the prompt, whatever we find |
| [2607.11020](https://arxiv.org/abs/2607.11020), Can a Language Model Continually Learn Facts in its Weights? | Facts written one after another into Qwen3: varied examples keep older facts much better than repeated statements | We use twelve wordings per fact for the same reason |
| [2506.15480](https://arxiv.org/abs/2506.15480), Instruction Tuning with and without Context | Models trained with context do better when a context is there, "regardless of whether the context supports original or counterfactual answers", and store new facts less strongly | The likely cure, tested in E03 |
| [2602.03696](https://arxiv.org/abs/2602.03696) (CoRSA), [2611.25235](https://arxiv.org/abs/2611.25235) (Some Memories Must Fade) | Methods for updating facts in the weights (abstracts read) | We study what happens before the update is trained |
| [2606.19172](https://arxiv.org/abs/2606.19172) (User as Engram), [2606.27472](https://arxiv.org/abs/2606.27472) (Supersede), [2603.01097](https://arxiv.org/abs/2603.01097) (LoRA as Knowledge Memory) | Neighbouring work: facts outside the global adapter, text notes, capacity of LoRA memory (abstracts read) | |

## Memory against context in general (abstracts opened on 23 December 2026)

| Source | What it shows | Why it matters here |
|---|---|---|
| [2404.10198](https://arxiv.org/abs/2404.10198), ClashEval | "The less confident a model is in its initial response (via measuring token probabilities), the more likely it is to adopt the information in the retrieved content" | An observed relation in finished large models. We assign the stability of an answer at random and train it |
| [2310.15910](https://arxiv.org/abs/2310.15910), Characterizing Mechanisms for Factual Recall | In Pythia and GPT-2 the training frequency of the country and of the city in the prompt both affect whether "The capital of Poland is London" wins; single heads push the memorised or the contextual answer | Frequency there comes from the pretraining corpus, not from an experiment. The idea of two competing pushes is the source of our "push" and "grip" |
| [2402.11655](https://arxiv.org/abs/2402.11655), Competition of Mechanisms | Traces how recall and copying compete inside a model | Same idea, on the level of components |
| [2305.13300](https://arxiv.org/abs/2305.13300), Adaptive Chameleon or Stubborn Sloth | Large models take over coherent counter-evidence easily, but cling to memory when the evidence is mixed | The word "stubborn" was there first |
| [2109.05052](https://arxiv.org/abs/2109.05052), Entity-Based Knowledge Conflicts | Defines conflicts between learned and given information and measures over-reliance on memory | The older root of the question |
| [2404.16032](https://arxiv.org/abs/2404.16032), Context-Memory Conflicts With Real Documents | Updates fail less often with real documents, and more often when the wrong stored answer itself appears in the context | Our corrections never mention the old value, so they are the easy case |
| [2609.24238](https://arxiv.org/abs/2609.24238), Memory vs. Context? (sections 4 and 5, appendices H and K) | 31 finished models and facts from pretraining that the prompt contradicts. "Prompt framing alone can swing P(mem) by up to 95.0 pp" (section 4.3). Larger models keep the memorised answer more often, but this is "strongly family-dependent" (section 5). Free answers and the scores of complete names agree less well on the answer from the context, "mainly because greedy decoding sometimes emits a third answer" (appendix H) | Our verdict rests on two questions, that of E06 on one. We score first tokens and judge free answers; complete names are not scored. In E05 all sizes learn the same facts, there the larger ones also know more |

## Rescue while answering (texts opened on 23 December 2026)

| Source | What it shows | Why it matters here |
|---|---|---|
| [2305.14739](https://arxiv.org/abs/2305.14739), Trusting Your Evidence (context-aware decoding) | Amplifies the difference between the outputs with and without the context: softmax[(1 + a) logits with - a logits without]. a = 1 for conflicts of knowledge, 0.5 for summaries, "without additional training" | The remedy "subtract" of E02, with their strength. Their memory comes from pretraining, ours from an adapter |
| [2611.05636](https://arxiv.org/abs/2611.05636), Route to Remember | A per-user adapter answers first, its answer is checked against a text store, and if the two disagree "the base model, with no adapter, re-answers" from the retrieved evidence | Switching the adapter off when text knows better is their idea. E02 tries the opposite order: the untrained model with the conversation first, the adapter only if that model admits not knowing |
| [2605.11574](https://arxiv.org/abs/2605.11574), Three Regimes of Context-Parametric Conflict | In five large models, how often a fact is likely to have been seen predicts resistance to a contradicting text once the model has committed itself to its own answer | Again an observed relation; exposure is assigned at random here |

## Practice in reading as a cure (passages read on 23 December 2026)

| Source | What it shows | What it leaves open for E03 |
|---|---|---|
| [2211.05110](https://arxiv.org/abs/2211.05110), Large Language Models with Controllable Working Memory | Fine-tuning with contradicting and with irrelevant texts makes models follow the text, and ignore it when it is beside the point. "Most of this gain originates from the counterfactual augmentation", but training without contradictions also beats ordinary fine-tuning | The facts in the memory come from pretraining. The arm without contradictions is ordinary question answering, not news about facts known to be absent |
| [2109.05052](https://arxiv.org/abs/2109.05052), Entity-Based Knowledge Conflicts | Training on passages with swapped names "greatly decreases the memorization ratio" on all their tests | The same, and no arm with unknown facts |
| [2410.10796](https://arxiv.org/abs/2410.10796), Context-Parametric Inversion | Ordinary fine-tuning can weaken the reliance on context, even for "facts unseen during finetuning". Passages with swapped names, 10% of the data, help on similar tests, but the benefits "do not generalize across different conflict types" | No facts stored on purpose in the same training. A warning for us: our tests resemble our practice |
| [2402.11905](https://arxiv.org/abs/2402.11905), Learning to Edit | Trains models to apply an update given in the prompt. Without practice on other attributes of the same subject, unrelated answers survive less often (locality 65.5 instead of 80.6) while the edits succeed as before | The next remedy, if our cure fails the test with the helper |
| [2510.00508](https://arxiv.org/abs/2510.00508), Copy-Paste to Mitigate Large Language Model Hallucinations | Training that rewards copying works, in the authors' reading of the token scores, by "selective parametric knowledge suppression, rather than contextual knowledge enhancement" | Fits a cure that weakens the rival more than it strengthens the correction. Observed, not intervened upon |
| [2609.29587](https://arxiv.org/abs/2609.29587), Sequential knowledge editing breaks a model's ability to tell good evidence from bad (abstract) | After 1,000 edits with LoRA the choice between memory and passage changes "on facts that were never edited", with MMLU unchanged | Damage reaches facts outside the training. We look at group A and at the far facts for it |

## Holding the stored answer down (passages read on 23 December 2026)

| Source | What it shows | What it leaves open for E08 |
|---|---|---|
| [Ravichandran 2026](https://aclanthology.org/2026.aacl-long.100.pdf), Mechanistic Evidence Routing in Transformers | Questions about the world where a passage said something else and the answer from memory had won. Lowering the first token of that answer by a fixed amount brought the answer of the passage in 43.6% of 243 cases (Llama-3.1-8B) and 29.2% of 113 (Mistral-7B); raising the tokens of the passage as well brought 88.1% and 80.5%. "Suppression alone displaces the model to a random alternative rather than redirecting to the evidence token" | Memory from the publisher's training, a limited penalty on one token, long passages. Here the memory was trained on purpose, every beginning of the name is barred, and the message is one sentence |
| [2612.00761](https://arxiv.org/abs/2612.00761), Knowing Without Saying | In 3,491 cases the strongest intervention turned the preference between two answers around in 96.9%, but only 46.4% were then answered rightly. "Favoring in probability and actually outputting are different things" | A reason to look at the whole answer and not only at the scores of two names |

## Opened during the runs, before any result was known (24 December 2026, about 01:20)

| Source | What it shows | Why it matters here |
|---|---|---|
| [2604.23750](https://arxiv.org/abs/2604.23750) (version 3), The Override Gap | The mirror image of our question: the new information sits in an adapter that is generated from a document, the old one comes from pretraining. "An adapter can shift the model's preference toward the document answer without making it preferred over the pretrained answer"; the new answer wins when its shift is larger than the lead of the old one (section 4). Accuracy falls from 65.3% where the old answer is weakest to 16.3% where it is strongest | The same split into a push and a lead, formulated before us. We found no measurement of the shift itself in the text; the authors note that it can "vary independently of the prior it must overcome". Whether it gets smaller where the old answer is strong is what E01 asks, with the roles exchanged |
| [2602.08221](https://arxiv.org/abs/2602.08221), CoRect (section 4.1) | "The gold answer token often achieves a high probability in intermediate layers, only to be suppressed in the final output." In 282 of 500 questions where text and memory disagreed, the right answer stood in first place at some layer and not at the end | One way in which a correction could lose late. Our curves through the network, a description without a verdict, look at the same place |
| [2510.02370](https://arxiv.org/abs/2510.02370) (version 3, sections 4.1 and 4.2), How Training Data Shapes the Use of Parametric and In-Context Knowledge | In Pythia, from 70 million to 6.9 billion parameters, "larger models show stronger parametric knowledge preference by the end of training", which the authors put down to larger models knowing more | In E05 all sizes are taught the same invented facts, equally often. What size does then is a different question |
| [2611.30825](https://arxiv.org/abs/2611.30825), Doc-to-LoRA Analysis (abstract) | Adapters made from texts about a user answer less accurately than the texts in the prompt, and wrong answers "frequently match answers to other questions about the same passage" | A further reason to keep facts in the prompt. We count answers that name another stored fact |

## Opened for E09, before any result was known (24 December 2026, about 02:30)

| Source | What it shows | Why it matters here |
|---|---|---|
| [2506.20746](https://arxiv.org/abs/2506.20746), Dynamic Weight Grafting | Weights of a fine-tuned model are used only at chosen tokens. New facts reach the answer on two ways, at the name of the person or thing and at the last token before the answer; "either pathway alone can be sufficient" | The nearest relative of our method, for facts that nothing in the prompt contradicts |
| [2610.41480](https://arxiv.org/abs/2610.41480), KV-Cache Patching | The untrained model goes on from what a LoRA model has read, and the other way round. For some behaviours that is enough to bring them over or to take them away. "The pivotal positions coincide with tokens that are identical across all fine-tuning training samples", with "system-prompt and chat-template tokens having disproportionate influence" | Found before us. In our trial a part of the stored values was gone when the adapter slept on the system prompt, which is the same in every training example |
| [2606.05698](https://arxiv.org/abs/2606.05698), Rethinking LoRA Memory Through the Lens of KV Cache Compression | An adapter made from a document helps most "when the base model encodes the document, and the adapter is applied only during answer generation" | The same switch, where document and adapter agree. We ask what happens when they contradict each other |
| [2504.12397](https://arxiv.org/abs/2504.12397), Activated LoRA | Adapters trained "to only adapt weights for the tokens in the sequence after" they are called, so that what the untrained model has read can be used again | The way *question* of E09 serves an adapter like this, but ours was not trained for it |
| [2611.26584](https://arxiv.org/abs/2611.26584), Represented but misread | Simple probes find in the network what the answers get wrong, and further training changes how it is read out | A reason not to conclude from a lost correction that it was not read |

## What we did not find

After about 20 searches per angle: a study on a small finished instruction model with LoRA that separates a lost correction into a
weaker signal of the correction and a stronger rival, with facts assigned at random; and a comparison of remedies that turn a memory
adapter down, off, or subtract it while the user is correcting it. Nor, for E03: a test whether practice in reading carries over to facts
stored in the same training but never shown next to a text; and a comparison, with everything else equal, of news that contradicts stored facts with
news about facts that nobody stored. Nor, for E08, in 16 searches: a test that takes a stored answer out completely, with facts that a LoRA adapter
has learned and a correction in the conversation, and looks at what comes next. Nor, for E09: a test that switches such an adapter off at some tokens of a conversation in which a stored fact is corrected. Not finding it is not proof that it does not exist.
