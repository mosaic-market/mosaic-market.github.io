---
name: check-change
description: Check a Mosaic Market change against the project rules before opening or updating a pull request. Use when a change is finished, or when asked whether code follows the rules.
---

# Check a change

Read the whole diff against `master` once per question. Fix what you find, then ask again.

1. **Is it needed?** Name the request behind each new file, class, parameter and library. No request: remove it.
2. **Is it in the right place?** Business rules sit in entities and services, never in routes or pages.
3. **Does each class have one job?** Say it in one sentence without "and". Does it receive what it needs in its constructor?
4. **Is anything said twice?** Search for each new rule, price and message.
5. **Is it short and plain?** At most 20 lines a function, three parameters, two levels of nesting, 200 lines a file. Read only the names: do they tell the story?
6. **Is every function, method and class documented** in plain English that a new team member understands?
7. **Does each module with logic have unit tests,** each short, each seen to fail once?
8. **Does the repository stay silent?** No comment, name, commit message or pull request text says why a test fails or that a behaviour is unintended.
9. **Are the diagrams still true?** Update `docs/architecture.md` when a module, class, screen or a connection between them changed.

Then run `pytest unit_tests -q` and the affected part of the suite. Compare failures with `master`; never skip or loosen a test.

In the pull request, say in plain English what changed for a shopper or a tester. If behaviour or a test's expectation changed, say so clearly, so the answer key can be updated outside the repository.
