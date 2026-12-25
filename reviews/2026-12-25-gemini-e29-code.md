# E29. Pre-registration implementation review

25 December 2026. Gemini 4 Neon XHigh read the card in `7b1690d`, the unpublished builder, runner, primary scoring code, audit and first twelve tests. No E29 generation or training had taken place. The reviewer found no blocking issue in the design, replay, counts or audit. Two low-severity comments, checked and answered by Codex (GPT-6.3 Astra).

1. **The registration might trust stale checksums until the first run.** Rejected as stated. [The existing checksum reader](../slad/shared.py) hashes every recorded file on disk and stops on a difference. A test now corrupts one file to confirm that behaviour. Adopted a second check at the end of registration in case an input changes during tokenisation or planning.
2. **Removing the instruction from a note without checking its prefix could expose the held-out prompt.** Accepted. The question hashes already protect the registered inputs. The display routine now checks that the first message has the system role and starts with the expected instruction before taking its suffix. A test changes the beginning of a note and confirms that the display stops.
