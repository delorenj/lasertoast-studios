# Lasertoast Studios site

An app and game hub organized as a todo list. The list's content wanders; the layout stays tight.

## Add a title

Add a Markdown file to `src/content/titles/` and its art under `src/assets/titles/<slug>/`. The collection powers the list, title band, individual page and footer.

- `order`: integer position in the list.
- `todo`: the item's sentence; optional `todoScrapped` is a crossed-out resolution.
- `notes`: an array of `{ text, state }`, where state is `done`, `open`, or `nope`. Done and crossed-out lines must be true.
- `summary`: one plain sentence used in the meta description.
- `status`, `statusLabel`, `kind`, `field`, `tagline`, `platforms`, media, facts, gimmick and links describe what actually exists. `teaser` is an early concept.
- `field` selects `butter`, `laser`, `slime`, `zap` or `toast`.

Run `npx astro build` from this directory.
