# Literature

Only papers whose text was opened, with what was found there: by the lead for the tables up to E09, by two agents of the lead for the table of E10 to E12, one who reported and one who checked every sentence against the paper.
Broader search notes (about 100 papers, read by search agents) were used to pick them; anything not listed here has not been checked and is not cited.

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
| [2607.11020](https://arxiv.org/abs/2607.11020), Can a Language Model Learn Facts Continually in Its Weights? | Facts written one after another into Qwen3: varied examples keep older facts much better than repeated statements | We use twelve wordings per fact for the same reason |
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

## Found for E10, E11 and E12, before any of their results was known (24 December 2026, 07:10 to 07:50)

Four search agents found and opened these papers, and four others opened every quoted passage again. Where they disagreed, the corrected statement stands here. The lead has read the passages in their reports, and at 10:58 opened the five nearest papers itself: 2610.15677, 2510.17941, 2506.15732, 2605.30219 and 2603.11513. That led to one repair, in the row of 2605.30219.

| Source | What it shows | Why it matters here |
|---|---|---|
| [2610.15677](https://arxiv.org/abs/2610.15677) (version 2, section 4.2), Knowledge Interaction in Hypernetwork-based Continual Learning | Qwen3-8B, an adapter generated from a text and the prompt each give another answer to the same question: "the model follows Kbase in 8.75% of the examples, Kcontext in 57.10%, and Klora in 27.20%" | The nearest direct test of an adapter against the prompt that we know, and there, too, the prompt wins more often. The adapter is not trained by repetition and there are no facts that it never held, so 57% cannot be set beside our 95% |
| [2510.17941](https://arxiv.org/abs/2510.17941) (appendix F), Believe It or Not | False facts stored with LoRA, models from 1B to 72B. "[A]uthoritative presentation of evidence contradicting the implanted fact substantially reduces belief", and for most kinds of facts evidence moves the untrained model comparably | A related reading of E01 and E05: what gives way to the prompt is not special to what was stored. The amount of training is varied there for how well a fact sits, not for plain evidence against it |
| [2410.14596](https://arxiv.org/abs/2410.14596), Teaching Models to Balance Resisting and Accepting Persuasion | After practice in resisting alone Mistral-7B keeps a right answer in 65 instead of 25% of the cases, and accepts a right correction in 22 instead of 66%. After practice in both it is 53 and 59% | Practice on one side moves the readiness to take any news at all. So arm guard of E11 keeps its half of real changes, and E12 puts log odds beside its pairs |
| [2506.15732](https://arxiv.org/abs/2506.15732) (version 4, section 4.2), Can LLMs Reconcile Knowledge Conflicts in Counterfactual Reasoning | A small transformer practises with premises that matter and premises that do not. Practice after the storing "never achieves strong performance on the Irrelevant counterfactual split"; mixed into the storing it works. Finished models gave mixed results | The closest relative of arm guard, whose practice is mixed into the storing |
| [2107.00753](https://arxiv.org/abs/2107.00753), An Investigation of the (In)effectiveness of Counterfactually Augmented Data | After practice with one kind of small edits "models do not generalize well to unseen perturbation types, sometimes even performing worse than models trained on unaugmented data" (RoBERTa, two tasks) | The question of E12 in another task. There an edit changes the right answer, a look-alike leaves it as it was |
| [2404.13208](https://arxiv.org/abs/2404.13208), The Instruction Hierarchy | GPT-3.5 Turbo becomes 5 to 34 points more robust also against kinds of attack that were left out of its practice. Two of the three have a close relative in it | The other outcome: with varied practice it carried over |
| [2605.30219](https://arxiv.org/abs/2605.30219), When Should Models Change Their Minds? | Models of 7B to 9B practise in a puzzle when a belief has to change and when it has to stay. Supervised practice helps in the puzzle that was practised, but "does not reliably induce transferable CBM" (contextual belief management), that is, in a second puzzle the gain is uneven. Practice with rewards carried over better | The nearest to "change when it should and stay when it should" (E07, E11, E12), without stored facts |
| [2605.13829](https://arxiv.org/abs/2605.13829) (version 2), Negation Neglect | LoRA training on documents that state a claim and call it false raises the belief in it from 2.5 to 88.6% (Qwen3.5-397B, six claims). With the same documents in the prompt it is 15.3% | The denials of E12 stand in the conversation, where the large model mostly heeds them |
| [2607.18232](https://arxiv.org/abs/2607.18232), It's Not What You Say, It's How You Say It | False facts in 19 forms, 16 models of 1B to 30B. Reports of a belief, counterfactual and weak forms are followed less than a random order of the forms would give. For hearsay this was not shown | Which news a model takes depends on the form of the sentence, even with nothing stored. So E12 compares arms, not kinds |
| [2004.02709](https://arxiv.org/abs/2004.02709) (version 2), Contrast Sets | Examples that differ little and have different right answers, counted as right only together, because "a model can learn simple decision rules that perform well on the test set but do not capture the abilities a dataset is intended to test" | The root of counting trios in E07 and pairs in E12 |
| [2505.23026](https://arxiv.org/abs/2505.23026), Context-Robust Knowledge Editing | A related sentence in front lowers the share of edited facts that are named: from 90.9 to 72.7% with MEMIT on Llama-3, from 73.7 to 63.7% with fine-tuning | Facts in the weights are easy to push aside there as well (E07) |
| [2603.11513](https://arxiv.org/abs/2603.11513), Can Small Language Models Use What They Retrieve? | Qwen2.5 of 1.5B to 7B, told to answer from passages, lose 42 to 64% of the answers that they know without them, even if the passage holds the answer | Related to the weakness in E07, with long passages and an instruction to use them |
| [2605.20926](https://arxiv.org/abs/2605.20926), MemConflict | Six text memories with the simulated histories of twelve users. After remarks that must not overwrite a fact the best of them answers 44% rightly | The same demand is hard for text memories, too |

## Opened after E13's results and before E17 (24 December 2026, about 13:45)

E13 had shown that facts stored under one system prompt are partly lost under another. We looked for work on this only afterwards. The abstracts were read, and of the first two papers the passages that are named.

| Source | What it shows | Why it matters here |
|---|---|---|
| [2606.00831](https://arxiv.org/abs/2606.00831) (version 3, section 4), Subliminal Learning Through Mechanism Reuse | Mostly Qwen2.5-7B-Instruct, trained with LoRA on number sequences that carry a hidden trait. If "a model sees different system prompts during finetuning and evaluation, the effect largely disappears". The trait sits at tokens that training and test have in common, such as the system prompt | The nearest relative of what E13 found, in the same model family. It is about traits, not about stored facts |
| [2502.12859](https://arxiv.org/abs/2502.12859) (version 3, introduction and section 5), PAFT: Prompt-Agnostic Fine-Tuning | Fine-tuning with one fixed prompt makes models brittle: small changes of the wording cost much. Training with many prompts gives "7% higher generalization accuracy on unseen prompts". In most cases about ten training prompts are enough | The cure that E17 tries. There the prompts word a task, here they are system prompts around stored facts |
| [2402.18540](https://arxiv.org/abs/2402.18540) (version 2), Keeping LLMs Aligned After Fine-tuning | "[T]he prompt templates used during fine-tuning and inference play a crucial role in preserving safety alignment". Fine-tuning without the safety prompt and testing with it keeps more of the old behaviour | The same bond seen from the other side: there it is wanted that what was learnt does not reach another prompt |

## Opened after E20's registration and before any of its answers was read (24 December 2026, about 17:35)

Three searches. The card and its forecasts were written without these papers. The abstracts and the passages that are named were read.

| Source | What it shows | Why it matters here |
|---|---|---|
| [2506.14387](https://arxiv.org/abs/2506.14387) (version 3, sections 1, 2 and 4.2, table 2), SEAT | Llama3-8B-Instruct and Qwen2.5-7B-Instruct could say that they do not know. After LoRA training on new facts, two of the three sets invented, people find such an answer to between 0 and 15% of the questions about things that do not exist. With examples of not knowing mixed into the training it is 49 to 81%, with the authors' method 95 to 100%, at almost full recall | **The nearest relative of E20, and it had the first half before us:** training new facts takes the "I don't know" away, and examples of it in the training give much of it back. Its main questions are about things that do not exist. Ours are about the same person and look like the trained ones, and we also ask what the practice costs when a fact is corrected |
| [2311.09677](https://arxiv.org/abs/2311.09677) (version 3), R-Tuning | Models trained to add whether they are sure keep this on other data sets than those of the training: "a meta-skill that could be generalized to other tasks" | Speaks for a carry-over in E20. In the table of SEAT the same method keeps hardly any "I don't know" after new facts |
| [2405.05904](https://arxiv.org/abs/2405.05904) (version 2, appendix K), Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations? | Examples that the model did not know get the answer "I don't know" instead of the right one. The model then answers 56 to 59% of the test questions, and of these answers 61.8% are right instead of 38.8 to 43.0% | The same exchange of the answer as in the arm *gaps*, for the opposite end: there the facts are not to be learnt at all |

## Opened for E21, after its card was public and before any of its answers existed (24 December 2026, about 18:40)

Three searches. E19 and the card of E21 were written without these papers. The passages that are named were read.

| Source | What it shows | Why it matters here |
|---|---|---|
| [2611.32918](https://arxiv.org/abs/2611.32918) (version 1 of 24 November 2026, sections 1 to 6.1, tables 1 to 3), InstructReplay | Three instruction models of 3 to 4 billion parameters learn new facts from short questions and answers. Instruction following on IFEval falls by 33 to 62 points, answers to its prompts shrink from 190 to 20 words in the median. The losses are smaller for limits of length (11 points) than for formats and required openings and endings (55 or more). With LoRA instead of full training the mean loss over five tests is 13.7 instead of 28.1 points. If the model is also kept close to its own old answers to 9,600 general instructions, 2.4 points are lost, and the facts are learned as well | **The nearest relative of E19 and E21, and it had the first half before us:** training on facts with short answers takes the following of format instructions away. Its remedy is stronger and broader than ours, because it keeps the old behaviour as a whole. E21 asks something smaller: whether a few orders about form, practised on the very facts that are stored, carry over to orders that were not practised, under a system prompt that no training has seen, and what that costs the facts and the corrections |
| [2512.23572](https://arxiv.org/abs/2512.23572) (version 1, sections 3.1 and 5.1 to 5.3) | Vision-language models follow instructions less well after their training. If the training holds instructions about the form of the output, they follow more, and the same is seen in training with text alone | The remedy of E21 in another setting. Its test is whether the model answers with the label words that it was told to use |
| [2211.00635](https://arxiv.org/abs/2211.00635) (version 3, sections 3.2 and 3.3), Two-stage LLM Fine-tuning with Less Specialization and More Generalization | "Format specialization": after 300 steps on a task with the answers True and False, 90% of the outputs for another task are True or False, too. The form is learnt first, before the content | A name for what E19 has measured, and a reason why a training with one single form of answer may be the trouble |
| [2502.12197](https://arxiv.org/abs/2502.12197) (version 1, abstract), A Closer Look at System Prompt Robustness | Finished models often fail to keep to their system prompt. Fine-tuning on realistic system prompts improves this considerably | Practice with system prompts helps there, too. It is about models that have not been trained on facts |

## Opened for E22, before its card was public (24 December 2026, about 23:15 to 23:25)

Five searches. The passages that are named were read, not the whole papers.

| Source | What it shows | Why it matters here |
|---|---|---|
| [2309.14402](https://arxiv.org/abs/2309.14402) (version 2, abstract, introduction and result 2), Physics of Language Models: Part 3.2, Knowledge Manipulation | Models "excel in knowledge retrieval but struggle even in the simplest classification or comparison tasks" unless they write the attribute down first, in training and in use. Searching back from the attribute to the person gives "virtually 0%". Even an attribute that is named without fault may not be available from its later tokens alone | The first half of E22's question for models trained from scratch on biographies |
| The same, results 3 to 5 | Without the attribute written first, telling even from odd months needed 10,000 training examples for 75%, ranking months 50,000 for 85%. "When the model uses hint during testing, accuracy significantly improves", also for the people outside this training. Hints in the training do "not improve test-time accuracy when hints are removed" | E23's arms *use* and *say* ask this for a small adapter that stores and practises at once |
| [2210.01296](https://arxiv.org/abs/2210.01296) (abstract and section 3 in parts), Recitation-Augmented Language Models | Large models that first recite "one or several relevant passages" from their own memory, prompted by examples, answer questions without a source better | A relative of *said* in E22 and *say* in E23, with prompts and passages instead of training and a name |
| [2603.09906](https://arxiv.org/abs/2603.09906) (version 1, abstract and introduction), Thinking to Recall | Reasoning "substantially expands the capability boundary of the model's parametric knowledge recall", also for questions with a single step | Why a gain of *say* in E23 is no surprise |
| [2309.12288](https://arxiv.org/abs/2309.12288) (section 1 and appendix B.6), The Reversal Curse | A model trained on "A is B" does not answer "B is A". "The Reversal Curse does not apply for in-context learning": with the sentence in the prompt GPT-3 of all sizes reverses nearly 100% | The task *whose* of E22, once with a stored and once with a told fact |
| [2505.00661](https://arxiv.org/abs/2505.00661) (version 3, abstract), On the generalization of language models from in-context learning and finetuning | With matched data the prompt "can generalize several types of inferences more flexibly" than fine-tuning. Traces of reasoning from the prompt, added to the training data, narrow the gap | The comparison of E22 for large models and logical deductions |
| [2403.07805](https://arxiv.org/abs/2403.07805) (version 3, sections 1 to 4 in parts), Beyond Memorization: The Challenge of Random Memory Access in Language Models | GPT-2 reads memorised passages from their beginning, but not from the middle. If it first recites the passage, and so has it in the context, it finds a sentence or an answer in it far more often | **The nearest relative of E22's sixth claim.** There the recited thing is a passage and the answer a part of it, here it is a name and the tasks change its spelling or ask who it is |

## Opened for the abstention follow-up, after E20 and before any E28 result (25 December 2026)

The lead opened these papers after drafting a test of abstention following a misleading message. The passages below motivate the controls. They do not predict the direction of the result for a stored personal fact.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Rajpurkar, Jia and Liang, [Know What You Don't Know](https://arxiv.org/pdf/1806.03822#page=7), Appendix A.2, Table 5 | In SQuAD 2.0 the plausible answer marked by the question writer accounts for about half the false positive answers in the analysis. | An irrelevant name can look like exactly the right type of answer. Keep the name type and the message form matched when changing which fact the message is about. |
| Yoran, Wolfson, Ram and Berant, [Making Retrieval-Augmented Language Models Robust to Irrelevant Context](https://arxiv.org/pdf/2310.01558#page=9), concluding discussion | Filtering can discard useful passages. The authors also train on retrieved material of varied quality to improve robustness. | Better rejection of distractors is incomplete evidence. Measure whether genuine changes are still taken in the same experiment. |
| Wen, Howe and Wang, [Characterizing LLM Abstention Behavior in Science QA with Context Perturbations](https://aclanthology.org/2024.findings-emnlp.197/), [pp. 4 and 8 of the PDF](https://www.llwang.net/assets/pdf/2024_wen_abstentionqa_emnlp.pdf#page=8) | They replace the context with an unrelated one or append noise. In some cases, changes in abstention offset losses elsewhere in the aggregate score. | Report abstention and the use of known answers separately, with a joint criterion. Their task concerns science passages. Here the assistant has a stored name for some facts and none for others. |

## What we did not find

After about 20 searches per angle: a study on a small finished instruction model with LoRA that separates a lost correction into a
weaker signal of the correction and a stronger rival, with facts assigned at random; and a comparison of remedies that turn a memory
adapter down, off, or subtract it while the user is correcting it. Nor, for E03: a test whether practice in reading carries over to facts
stored in the same training but never shown next to a text; and a comparison, with everything else equal, of news that contradicts stored facts with
news about facts that nobody stored. Nor, for E08, in 16 searches: a test that takes a stored answer out completely, with facts that a LoRA adapter
has learned and a correction in the conversation, and looks at what comes next. Nor, for E09: a test that switches such an adapter off at some tokens of a conversation in which a stored fact is corrected. Nor, for E10 to E12, in about 100 searches by four agents: a study that assigns the learning rate or the number of repetitions itself and measures how often a contradicting prompt wins over invented facts in an adapter; one that splits lost corrections into general deafness, a reflex to the drilled question and stubbornness about the answer; and a test whether practice with one kind of news that changes nothing carries over to other kinds, such as denials, rumours called wrong, dreams, dropped plans and wishes. Not finding it is not proof that it does not exist. Nor, for E17, in three searches only: a test whether facts that a LoRA adapter has stored under one system prompt are still named under another, and whether storing them under several helps.

## Reading answer formats after E27 (25 December 2026)

Two sources opened after the E27 results. They put the scoring issue in context. Neither tested our training comparison.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Press et al., [Measuring and Narrowing the Compositionality Gap in Language Models](https://aclanthology.org/2023.findings-emnlp.378.pdf#page=24), Tables 14 and 15 | The authors give examples in which a complete sentence can convey the answer and still fail a short-form requirement. Their table also distinguishes exact matching from finding the answer within a longer reply. | A score that recognises a correct name with extra text and a score for a usable bare reply answer different questions. |
| Zhou et al., [Instruction-Following Evaluation for Large Language Models](https://arxiv.org/pdf/2311.07911#page=4), §2.2, pp. 4–5 | The loose score accepts additional responses after transformations. It can reduce false rejections but can also accept responses that break the instruction. | E27's primary rule allows only a specific correct prefix on the stored value. A parser removing any prefix without knowing the answer is a different procedure. |

## Speaker and listener after E28 (25 December 2026)

We read these passages after the matched practice comparison. In the proposed follow-up, speaker identity is stated, but resolving “my” or “your” inside the quotation determines whether the user has received a correction.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Oğuz, Bakman and Yaldiz, [Un-considering Contextual Information](https://aclanthology.org/2025.findings-acl.1203.pdf#page=1), abstract and introduction | In their English multiple-choice tests, performance varies with the indexical being resolved. Quotation can help some of the tested expressions and hinder others. | Include both first and second person. Changing the speaker for each separately gives four cases, so attending to just one cue does not suffice. |
| Zhong et al., [Who Said What](https://aclanthology.org/2024.lrec-main.1530.pdf#page=5), §7.1, pp. 17592–17593 | Their task links quotations to speakers. They separate surrounding text naming the speaker from cases with a pronoun or no overt reference. | Give both participants in the tag. A reported name here is the value of a role, distinct from the identity of the speaker. Do not equate this test with attribution in a narrative. |

## Order of the fields after E31 (26 December 2026)

Two sources opened after E31, before asking about notes on quotations. The studies change different parts of their inputs. Neither estimates the effect of the short annotations proposed here.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Pezeshkpour and Hruschka, [Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions](https://aclanthology.org/2024.findings-naacl.130.pdf#page=3), §3.1 and Table 1 | On several multiple-choice benchmarks, reordering options changed accuracy even for the same model. Their sensitivity measure compares favourable and unfavourable orderings with the answer key available. | Fix both field orders before generation. Count when a given item passes both. Here the fields are true statements about people, not a list of candidate answers. |
| Liu et al., [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9.pdf#page=5), §2.3 and Figure 5 | In multi-document question answering, moving relevant information within the supplied documents changed performance. The beginning and end often worked best. | Keep the quote in the same position while reversing the fields of the appended note. A short two-field comparison does not test performance in a long context. |

## When many questions are about the same fact (26 December 2026)

Read before grouping the E27 responses into sets spanning tasks. The original task rates were already known.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Gardner et al., [Evaluating Models’ Local Decision Boundaries via Contrast Sets](https://aclanthology.org/2020.findings-emnlp.117.pdf#page=4), definition of contrast consistency | A contrast set succeeds when each member receives its correct prediction. Related inputs can require different outputs. | In E33 the name required after an update differs from the name required after a distraction. Agreement between identical strings could be a failure. The members here come from fixed tests of fictional facts. |
| Elazar et al., [Measuring and Improving Consistency in Pretrained Language Models](https://aclanthology.org/2021.tacl-1.60.pdf#page=6), §6.2 and Table 3 | Their measures of single-query accuracy, consistency and consistent accuracy give different pictures of knowledge extraction. | Report joint performance on the same targets beside the individual rates. This study uses generated task responses to conflicting information. It does not use a fixed candidate vocabulary at decoding. |

## Agreement across system prompts (26 December 2026)

Read before pooling any of the archived E29 answers. These studies motivate comparison policies. They do not measure the effect of the four held-out system prompts used here.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Arora et al., [Ask Me Anything](https://arxiv.org/pdf/2210.02441#page=4), §3, pp. 4–6 | A vote across prompts gave only a small change from mean performance on two initial tasks, and different prompts could share errors. The paper also studies a learned aggregation strategy. | Compare the vote with the mean across prompts and with the default prompt. Count unanimous errors directly. No learned selector is used. |
| Wang et al., [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171), [method in the introduction](https://openreview.net/references/pdf?id=tvJYh3A3L#page=1) | Different sampled reasoning paths can supply candidate answers for aggregation. | E34 uses deterministic short replies to four different system prompts. It does not sample reasoning paths or test a change of decoding algorithm. |

## Checking an answer without the news (26 December 2026)

Read before pairing the E29 replies with the two plain questions for E35.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Manakul, Liusie and Gales, [SelfCheckGPT](https://aclanthology.org/2023.emnlp-main.557.pdf#page=3), §5 | The method checks the consistency of generated text against samples from the same model without an external database. | We compare greedy replies from different inputs. The same incorrect answer could recur even in the absence of the message. |
| Dhuliawala et al., [Chain-of-Verification](https://aclanthology.org/2024.findings-acl.212.pdf#page=3), method and verification questions | Separate verification questions can be answered without displaying the draft response, to reduce repetition of draft errors. | E35 uses two fixed questions that omit the news and the draft. The caller can substitute an abstention. It cannot supply any new name. |

## When to keep a reply (26 December 2026)

Read before the E36 comparisons on the two larger models.

| Source and passage | What the paper reports | Consequence for this study |
|---|---|---|
| Rajpurkar, Jia and Liang, [Know What You Don’t Know](https://aclanthology.org/P18-2124.pdf#page=1), introduction and Figure 1 | Plausible answers can occur in the passage even when that passage does not support the question. | Keep track of wrong replies that occur in the message. The E35 rule preserves these even if the new name belongs to somebody else. |
| Kamath, Jia and Liang, [Selective Question Answering under Domain Shift](https://aclanthology.org/2020.acl-main.503.pdf#page=3), risk and coverage | The fraction of questions answered and the error on those questions provide complementary information about an abstaining system. | Show the number of responses other than the exact abstention and the number correct among them. This is a fixed word rule on a balanced test. We fit no confidence threshold or calibration model. |

## The adapter or the prompt as the place for facts, for E38 (30 December 2026)

Two agents of the lead searched and read. It was no systematic review. The lead opened the eight papers of this table and checked every number and quotation given here against their text. The agents found no study that gives both places the same practice with changed facts and with look-alikes.

| Source | What it shows | What it leaves open for us |
|---|---|---|
| [2606.19172](https://arxiv.org/abs/2606.19172), User as Engram | The nearest to E38. One adapter for reasoning is trained on other users and shared by everybody. With it, a model that gets the three best retrieved facts in the prompt answers 54% of the indirect questions, a model with the facts in a memory table inside its weights 44%, a LoRA adapter per user 6%. With 1,000 facts instead of 34 the lead of the prompt shrinks from 10 to 3 points. "The base LM never learned to use an in-context fact list" | No fact changes, there are no look-alikes, and the facts of the shared design are in a table, not in a LoRA adapter. The prompt holds three facts, not all |
| [2612.33143](https://arxiv.org/abs/2612.33143), Recall Is Not Enough | A LoRA adapter per user recalls the fact in 94% of the direct questions and applies it unasked in 6%, against 73% with the fact in the prompt. The authors add that the training data "never show the fact being applied", so that part of the gap may come from the training | The same doubt as ours about unequal practice, not tested there. One fact at a time, no changes |
| [2607.12893](https://arxiv.org/abs/2607.12893), MemOps | A benchmark for changing memories in long conversations, with long prompts, retrieval, memory systems and one method that writes the conversation into LoRA weights. Its wrong options "may include stale values, neighboring targets, assistant echoes, third-party information, or tentative values" | The kinds of look-alikes are mixed and not counted apart, and no side gets practice |
| [2609.17346](https://arxiv.org/abs/2609.17346), Where Should a Document Live | One document in the prompt gives 73.6 on average, in a LoRA adapter 64.5. Merged adapters collapse "with even a single distractor" | Documents and not facts about a person, no changes, no practice for the prompt side |
| [2211.05110](https://arxiv.org/abs/2211.05110), KAFT | See the table above. Training to follow a text that is relevant and to ignore one that is not, where the hard irrelevant text is on the same topic "but does not logically entail the answer" | So practice with relevant and misleading context is not new. There is no arm with the same facts in the weights |
| [2403.10131](https://arxiv.org/abs/2403.10131), RAFT | Fine-tuning a model on questions with documents that help and with "distractor documents" that do not, so that it learns to "ignore those documents that don't help in answering the question" | Practice in reading is not new. Documents and not facts about a person, and no side with the facts in the weights |
| [2605.06527](https://arxiv.org/abs/2605.06527), STALE | A benchmark of 400 scenes in which "a later observation invalidates an earlier memory without explicit negation". The best model reaches "only 55.2% overall accuracy" | It tests finished models and memory systems. No practice, and no news that only sounds like a change |
| [2606.27472](https://arxiv.org/abs/2606.27472), Supersede | Text opened on 30 December, before only the abstract. A small model is trained by reward to answer from the current value of a bounded memory in text: 9.0% to 16.7% on unseen conversations, "a single run" | So practice with changed facts exists for facts in the prompt. There is no side with the facts in the weights and no count of look-alikes |

## Weakening a finished adapter, for E53 (31 December 2026)

Read by the lead before the card was public and before any answer at another strength existed: the abstracts of all four, and of RE-Adapt also the parts on partial adaptation. It was no systematic review.

| Source | What it shows | What it leaves open for us |
|---|---|---|
| [2405.15007](https://arxiv.org/abs/2405.15007), RE-Adapt | The nearest to E53. "Partial adaptation" multiplies a finished adapter by a number between 0 and 1. A factor of 0.5 for the adapter with new knowledge and for the one with the instruction-tuning "provides robust results across models and datasets" | So the method is not new. Knowledge from documents of a domain, scored as question answering. No count of orders about form that are followed, and no strength chosen on some adapters and tested on others of the same recipe |
| [2109.01903](https://arxiv.org/abs/2109.01903), WiSE-FT | Mixing the weights before and after fine-tuning keeps most of what was learnt and brings back robustness, without cost at inference | Image models, whole weights and no adapters |
| [2410.12937](https://arxiv.org/abs/2410.12937), Merge to Learn | A skill trained apart and merged later is "often comparably effective" as training on everything | Skills from instruction data, no single facts |
| [2412.19512](https://arxiv.org/abs/2412.19512), Pre- and Post-Tuning Model Merging | Merging the weights before and after fine-tuning "effectively mitigates safety degradation" | Safety and tasks, no facts and no orders about form |

## Messages that others wrote, for E54 (31 December 2026)

Read by the lead after the messages had been collected and before any model of the study had answered one: the abstracts of all six, and of 2611.37980 also the table on fine-tuning and the discussion. It was no systematic review.

| Source | What it shows | What it leaves open for us |
|---|---|---|
| [2611.37980](https://arxiv.org/abs/2611.37980), Do Language Models Rethink After Retraction? | The nearest to the gap in our article. When a piece of evidence is withdrawn and the answer should stay, "accuracy falls from 100% to 46.7%", against 93.1% where it should change. LoRA practice, mean of five models: where the answer should stay, accuracy rises by 36.1, 53.2 and 31.5 points in the domain of the practice, and by 6.0, 2.0 and 5.8 points in the same three domains after practice in a simpler task | Evidence for conclusions, no facts about a person. So a large gain where it was practised and a small one elsewhere is not new in general |
| [2605.30219](https://arxiv.org/abs/2605.30219), When Should Models Change Their Minds? | Counts three errors apart: no update, an update where nothing should change, and following noise. Prompts give "limited gains", training by reward reduces failures by 67.0% | Rules and circuits with a closed set of beliefs |
| [2604.17283](https://arxiv.org/abs/2604.17283), HorizonBench | Models choose the outdated preference too often if a life event was told and the new preference was not. "One added sentence stating the change raises their accuracy by 11 to 22 points" | The other side of our question: changes that nobody states. Our messages of the types *plain change* and *change with a detour* state them |
| [2604.20006](https://arxiv.org/abs/2604.20006), Memora | A benchmark of conversations over weeks to months that takes points off for "reliance on obsolete or invalidated memory" | Finished models and memory agents, no practice |
| [2212.09251](https://arxiv.org/abs/2212.09251), Model-Written Evaluations | Tests written by language models. Crowdworkers "agree with 90-100% of labels" | So the way E54 got its messages is known and usable. Our raters are language models, too; a person has still to read a sample |
| [2004.02709](https://arxiv.org/abs/2004.02709), Contrast Sets | Small changes by the authors that change the right answer; models do up to 25% worse there. Test sets with "systematic gaps" mislead | A reason to doubt results on one's own sentences, and to look at what the words alone give away |
