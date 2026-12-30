---
name: add-feature
description: Add or extend a feature of the Mosaic Market shop, such as a wish list, stock or a new screen. Use for any change that gives a shopper something new, from entity to page.
---

# Add a feature

The rules are in `CLAUDE.md` ("Architecture", "Rules for code"). This is the order of work.

1. **Say it in one sentence:** "A shopper can ... so that ...". List what must be refused and the limits. Ask the owner only about what you cannot decide; leave out everything nobody asked for.
2. **Look first.** Search `shop/` for a class, function or message that already does part of it. Extend that instead of writing a second one.
3. **Build from the inside out,** each part with its docstrings:
   1. Entity: the data and its rules.
   2. Store: only the finds and saves this feature needs.
   3. Service: one method per shopper action.
   4. Route: read the request, call the service, answer. A screen lives at `/api/screens/` plus its address after `#`.
   5. Page: a template Python fills in, including the empty and error states. JavaScript only passes the action on.
4. **Write unit tests** with the `write-unit-tests` skill as each part with logic is finished, not at the end.
5. **Use it as a shopper.** Start the shop, open the screen, do the action once correctly and once wrongly, and reload. Look at a phone width too.
6. **Check the online shop.** It runs the same Python inside the visitor's browser, so new files and data must work there and survive a reload: list new shop files in `pages/shop-files.js` and new data in the snapshot of `pages/backend.py`.
7. **Finish** with the `check-change` skill.

Stop and ask when the feature would change how something existing behaves.
