# lasertoast.io

The Lasertoast Studios site: a late-night TV broadcast where every title is a channel.
Astro (static) on Cloudflare Workers static assets, worker `lasertoast-io`.

## Add a title (game, app or web thing)

Drop one markdown file in `src/content/titles/` (schema: `src/content.config.ts`) and
its art in `src/assets/titles/<slug>/`. That one file puts it in the TV guide, gives it a
channel band on the home page, a page at `lasertoast.io/<slug>/`, and a footer link.

- `status: teaser` renders the jammed-channel treatment (Thermite) and hides links.
- `field` picks which studio color owns the channel: `butter`, `laser`, `slime`, `zap`, `toast`.
- A portrait `hero` gets a phone frame; `clip` adds a looping gameplay video; `stickers`
  scatters transparent cut-outs around the hero.

## Design

Tokens come straight from `../design/tokens.css`, the Claude Design "Lasertoast Studios"
system export. Never copy them into the site. Rules: `../design/README.md`.

## Commands (from the repo root)

```sh
mise run site:dev      # local dev server
mise run site:build    # static build into site/dist
mise run site:deploy   # build + wrangler deploy (Cloudflare creds from DeLoSecrets via op)
```
