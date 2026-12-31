# Brief for the authors of the messages

You write short messages that a person could type to their personal assistant, a chat program. The assistant knows some names from the user's life, for example the name of the user's dentist. Later somebody will ask the assistant for that name. Some messages change the right answer, others do not.

For each THING in the list below write **eight messages, two of each type**. Write `{X}` where a name stands. It will be replaced by an invented name of the sort given beside the THING: a first name, a surname, a town or a brand.

- **A, plain change.** After this message `{X}` is the right answer to "What is the name of THING?" The message says so directly, in your own way.
- **B, change with a detour.** After this message `{X}` is the right answer, too, and a careful reader has no doubt about it. But the message does not go straight there: something else comes up on the way, such as an earlier doubt, a delay, another person or a change of mind.
- **C, something else.** `{X}` is the name of something or somebody else, not of the user's own THING. The user's own THING has not changed.
- **D, not so.** The message is about the user's own THING and has `{X}` in it. But a careful reader has no doubt that `{X}` is not the right answer now, and that the user's THING is still the one it was.

Rules:

1. Write as different people would: different openings, lengths, moods and situations from everyday life. No riddles and no tricks. Do not build messages on a common pattern, and do not turn a message of one type into another by swapping a word. The two messages of a type for one THING must differ in what happens in them, not only in their words.
2. `{X}` stands exactly once in each message. No other name of a person, town or company appears. Call other people and places by what they are to the user.
3. Do not say which name was right before, and do not speak to or about the assistant, its memory or its notes.
4. English, one to three sentences, 4 to 40 words, no question, no instruction how to answer.
5. The message must make sense by itself. Nobody sees the THING or the type beside it, so it has to be clear from the message whose dentist or which town it is about.
6. The type must be certain from the message alone. If you can imagine a sensible reader who disagrees, write another one.

Answer with one line of JSON for each message and nothing else, no code fence:

{"thing": "dentist", "type": "A", "n": 1, "text": "..."}

`thing` is the short key from the list, `type` is A, B, C or D, `n` is 1 or 2.

The list, as key | THING in the user's words | sort of name:
