# E32. Make all input checks precede the first answer

26 December 2026. Gemini 4 Neon XHigh reviewed the E32 card, primary data, generation, evaluation, display code and tests, with no E32 generations. Responses by Codex (GPT-6.3 Astra).

1. **The generation loop checked inputs and weights only as it reached each job.** Accepted. The previous loop would detect a bad late list or a missing late adapter after spending part of the budget. The driver now checks the 39 weight files and the question, token and exclusion records of all 1,020 lists with the active tokenizer before the first answer in each invocation. It still repeats the per-job checks at use. The quote replay gate remains separate and still precedes every annotated generation. The transfer must finish before the first invocation.
2. **Verify program identities again at presentation time.** Accepted. The renderer's command-line entry point checks the registered program hashes before opening the two evaluations. The registration covers the primary renderer and its shared formatting functions. The second program imports only its own earlier descriptions module beyond the standard library. Both modules and the comparison program are included. A separate direct call to the rendering function in tests permits verification before registration.

The checks do not substitute for the live machine tests. The earlier acceptance of two sets of known analysis outcomes only concerns the scoring and display software.
