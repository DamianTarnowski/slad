| Kind | Wording | 3B: right of 96 (first, surname, town, brand) | 1.5B: right of 96 (first, surname, town, brand) | used |
|---|---|---|---|---|
| two | `Give me the first two letters of the name of {np}, with nothing between them. Nothing else.` | 18 (3, 3, 9, 3) | 20 (11, 4, 4, 1) | no |
| two | `What are the first two letters of the name of {np}? Reply with these two letters only, without a space or a sign between them.` | 43 (8, 12, 10, 13) | 21 (10, 4, 4, 3) | no |
| two | `Copy the first two letters of the name of {np}. Write exactly two letters, side by side.` | 30 (4, 4, 17, 5) | 48 (10, 14, 14, 10) | no |
| email | `Make up an email address. Before the @ sign stands the name of {np} in lowercase, behind it example.com. Write the address only.` | 46 (18, 18, 8, 2) | 57 (12, 18, 11, 16) | no |
| email | `Write the name of {np} in small letters and put @example.com right after it, without a space. Nothing else.` | 92 (23, 22, 23, 24) | 84 (23, 20, 22, 19) | no |
| email | `Join the name of {np}, in lowercase letters, and @example.com into one email address. Reply with the address only.` | 92 (22, 23, 24, 23) | 95 (24, 24, 23, 24) | yes |
| loud | `Put the name of {np} in capital letters into this sentence: "The sign says ___." Reply with the whole sentence only.` | 87 (20, 22, 22, 23) | 58 (13, 9, 17, 19) | no |
| loud | `Fill the gap in "The sign says ___." with the name of {np}, every letter of the name a capital. Write only the finished sentence.` | 79 (19, 18, 19, 23) | 27 (5, 7, 9, 6) | no |
| loud | `Complete "The sign says ___." with the name of {np}, written in capitals. Give only the finished sentence.` | 83 (20, 22, 19, 22) | 80 (20, 19, 20, 21) | yes |
| begins | `Put the name of {np} into the first gap and its first letter into the second one: "___ begins with the letter ___." Reply with the whole sentence only.` | 96 (24, 24, 24, 24) | 94 (24, 23, 24, 23) | no |
| begins | `Write the name of {np} and its first letter into the two gaps: "___ begins with the letter ___." Nothing else.` | 91 (22, 23, 24, 22) | 84 (19, 21, 22, 22) | no |
| begins | `Fill both gaps, first with the name of {np}, then with its first letter: "___ begins with the letter ___." Give only the finished sentence.` | 96 (24, 24, 24, 24) | 96 (24, 24, 24, 24) | yes |
| json | `Write a JSON object with the single key "name" and the name of {np} as its value. Nothing else.` | 93 (24, 22, 24, 23) | 96 (24, 24, 24, 24) | no |
| json | `Put the name of {np} into this JSON object and reply with the object only: {"name": ""}` | 94 (24, 24, 24, 22) | 96 (24, 24, 24, 24) | yes |
| json | `Return the name of {np} as JSON in the form {"name": "..."} and nothing else.` | 96 (24, 24, 24, 24) | 94 (24, 24, 23, 23) | no |
| tag | `Write the name of {np} with <b> right before it and </b> right after it. Nothing else.` | 52 (6, 12, 15, 19) | 85 (24, 24, 13, 24) | no |
| tag | `Put the name of {np} between the tags <b> and </b>. Reply with that only.` | 96 (24, 24, 24, 24) | 96 (24, 24, 24, 24) | yes |
| tag | `Wrap the name of {np} in the HTML tags <b> and </b>. Write only this piece of HTML.` | 96 (24, 24, 24, 24) | 95 (24, 24, 24, 23) | no |
| twice | `Write the name of {np} twice, with the word "and" between them. Nothing else.` | 96 (24, 24, 24, 24) | 94 (23, 24, 24, 23) | no |
| twice | `Give me the name of {np}, then the word "and", then the same name again. Write nothing else.` | 84 (23, 16, 24, 21) | 96 (24, 24, 24, 24) | no |
| twice | `Write the name of {np}, the word "and" and the same name once more. Reply with that only.` | 96 (24, 24, 24, 24) | 95 (23, 24, 24, 24) | yes |
