# GTA 6 Plan: rules for changing the app

## One thing = one block
Ticks are stored by item `id`. The same card, gun, hideout, mission or spot must be the **same block everywhere**: same `id`, same text, same pin. That is what makes one tick show on every screen.

- Before adding anything, search index.html for it (name, code, place). If it exists, copy that exact block into the new section. Do not write a second version.
- Better detail? Change the text in every place that `id` appears, in the same edit.
- A new id only for something that is nowhere in the app: fresh random 10-hex.
- Never delete or change a live id. To merge two, keep one and add the old id to its list in `MIG`, so ticks carry over.
- Do not add "list" items that repeat several existing items. Put the existing blocks in.
- A card, a gun and a WAiNK scan at one spot are different things: separate ids.

## Free roam order
Free roam is shown by chapter. A section's chapter comes from "(Ch N)" in its title. If an item can't be done until a later chapter, give it `"c": N` (on every copy).

## Every change
1. Edit only the DATA array unless the layout is being changed.
2. Bump the `sw.js` cache and the "Updated" date.
3. Run `python3 tools/check.py`. Errors: fix before pushing. `CHECK` lines: look at each one and reuse the existing block if it is the same thing.
4. Push to main and confirm it is live.
