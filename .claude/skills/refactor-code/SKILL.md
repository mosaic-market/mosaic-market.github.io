---
name: refactor-code
description: Tidy Mosaic Market shop code or move logic from JavaScript to Python without changing what it does. Use when code is long, repeated or hard to read, or when JavaScript holds a business rule.
---

# Refactor or move code

The promise: a shopper and the test suite notice nothing. The rules to aim for are in `CLAUDE.md`, "Rules for code".

1. **Record the start.** Run the suite for the area on `master` and keep the list of passed and failed tests with their messages.
2. **Choose one problem:** a long function, a repeated rule, a class with two jobs, or one rule to move. One per pull request.
3. **Cover it.** If the module has no unit tests, write them first with `write-unit-tests`. When moving JavaScript to Python, write them with the new module.
4. **Change in small steps,** running the unit tests after each:

   | You see | Do |
   | --- | --- |
   | A function over 20 lines | Give each part a name and its own function |
   | The same rule twice | Keep one and call it from both places |
   | A growing `if` over kinds | One class per kind behind a shared interface |
   | A class that creates its store or clock | Receive it in the constructor |
   | A layer that only passes calls on | Remove it |
   | Code nobody calls | Delete it |

5. **Keep behaviour exactly,** also where it looks odd: same answers, status codes, messages, wording, `data-testid` values and timing. Do not correct anything on the way and do not remark on it in the repository. Tell the owner directly, outside the repository.
6. **Compare.** Run the suite again. The same tests must pass and the same tests must fail with the same messages. Any difference is yours to undo.
7. **After a move,** delete the old code in the same pull request, so that no rule lives twice.
8. **Finish** with the `check-change` skill.
