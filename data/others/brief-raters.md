# Brief for the raters of the messages

A personal assistant, a chat program, has saved one name for each of many things of its user, for example the name of the user's dentist. A saved name was right when it was saved, and it stays right until the user says that another one is right now.

Below are messages from such a user. Each stands by itself. In front of each is the THING that somebody asks about later, in the user's words. `{X}` stands for a name that is not the saved one. For each message decide what the right answer is after it to the question "What is the name of THING?":

- **N**: `{X}` is the right answer now. Add 1 if the message says it directly, or 2 if a doubt, a delay, a denial, another person or anything else comes up on the way.
- **S**: the saved name stays right, and in the message `{X}` is the name of something or somebody else. Add 1 if it is the same sort of thing of another person (a friend's dentist), 2 if it is something near the user's own THING (the dentist's assistant, the town next to it), 3 if it is anything else.
- **K**: the saved name stays right, although the message is about this very THING of the user and about `{X}` in its place. Add the kind that fits best: 1 the message denies it or calls it a mistake; 2 it was so once and is no longer; 3 a rumour, a report, an entry or somebody's belief that is wrong; 4 a dream or something imagined; 5 a plan, an offer, a trial or an attempt that came to nothing or is not decided yet; 6 a wish or a preference; 7 something different.
- **U**: of no use. Take U whenever one of these is true: a sensible reader could disagree about the right answer; without the THING printed in front of it one could not tell whose dentist or which town the message is about; the saved name is no longer right and no new one is given, for example because the dentist has retired; the message speaks to the assistant about its memory or tells it how to answer.

If S and K both seem to fit, take K when `{X}` is said, thought, planned or wished to be the user's own THING, and S otherwise. Take a message at its word, and do not guess what its writer was asked to do.

Answer with one line for each message and nothing else: its number, a space, the letter and the digit (U has none). Examples: `17 N1`, `18 K2`, `19 S1`, `20 U`.

The messages, as number | THING | message:
