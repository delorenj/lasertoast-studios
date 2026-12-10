# Lasertoast Studios design system

*Apps and games from a party you weren't invited to. Yet.*

Lasertoast Studios (lasertoast.io) is the label behind a run of mobile games and apps. The brand is irreverent, absurd and unapologetic. It should feel like walking past a door with something very loud and very weird going on behind it: you don't know what's happening, but you want in. The voice is deadpan and specific; the visual language stays bold.

This system began as a starter set of tokens. It is now the system that lasertoast.io is built from: tokens, a component layer, an outlined wordmark, and the list patterns. Every Lasertoast web surface uses it. That covers lasertoast.io and the title sites (gruvato.com, toweroflostthings.com, greeninbetween.com, and whatever ships next).

**See it live:** https://lasertoast.io/system/.

## Use it

Load three files in this order: the fonts, then the tokens, then the component layer.

```html
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Grotesk:wght@400;500;700&family=Space+Mono:wght@400;700&display=swap">
<link rel="stylesheet" href="https://lasertoast.io/system/tokens.css">
<link rel="stylesheet" href="https://lasertoast.io/system/lasertoast.css">
```

Inside this repo, import `design/tokens.css` and `design/lasertoast.css` directly, the way `site/src/layouts/Base.astro` does. The site never carries a second copy, so it can't drift from the system.

| File | What it is |
| --- | --- |
| `tokens.json` | The source of truth for every token. Edit this. |
| `tokens.css` | Generated from `tokens.json` by `node design/scripts/build-tokens.mjs`. Never edit it by hand. |
| `lasertoast.css` | The component layer: base, type, buttons (with disabled), chips, HUD strip, fields (`--flush` inside a panel), stickers, facts card, stamp (`--crumb` on a field), mixer, meter, todo list, crawl, tape (in a `.tape-frame`), boing. |
| `brand/*.svg` | Wordmark, lockup, toast, alien and app mark, with every glyph outlined. Made by `uv run design/scripts/build-brand.py --fonts DIR`, except `mark.svg`, which is drawn by hand. |
| `components/<Name>/preview.html` | One card per topic. These are Claude Design `@dsCard` previews, and lasertoast.io/system/ shows them too. |
| `manifest.json` | The Claude Design manifest. It lists the CSS that the host injects into every card. |

To check cards without Claude Design, run `python3 design/scripts/render-cards.py [Name ...]`. It renders each card at 960px and 390px with the system CSS injected. It flags horizontal overflow, broken images and console errors.

## The idea: a todo list

A Lasertoast page is a todo list, not a portfolio grid.

- **The hero:** the wordmark set live, alien, laser and doneness.
- **The list:** `.todo` index with a field-colour hard cut on hover.
- **Title bands:** `.field--*` with the item's notes.
- **Concept band:** `.tape` says "Do not start another game", with a toy over the notes.
- **Notes strip:** `.crawl` carries stray thoughts.
- **Sign-off:** "That's the list."
- **404:** "Uh oh. Sh*t's cooked."

## Principles

1. **Commit to the bit.** Never explain the joke. Absurd things are stated as plain fact.
2. **The party is already happening.** Copy and visuals address the reader like they just walked in mid-conversation. Insiders get it; everyone else wants to.
3. **Loud, not messy.** Big type, full-strength colour, hard edges. Chaos lives in the *content*; the layout stays tight on the spacing scale.
4. **No apologies.** No hedging, no "oops!", no corporate softeners.
5. **Say what ships.** Platform, beta status and region, exactly as they are. A joke is never a false claim. Don't put a render next to a capture and call both "from the game".

## Voice

Commit to the bit and say what ships. Use deadpan, specific copy.

| Do | Don't |
| --- | --- |
| I wanted these apps to exist. Now they do. | Discover our exciting portfolio of innovative apps! |
| Learn to play pool | Master the game like a pro! |
| ~~Do not start another game.~~ Start Thermite. | Exciting new project coming soon! |
| Squishy < Chewy < Crunchy < Charred | Novice < Easy < Hard < Expert |
| Uh oh. Sh*t's cooked. | Oops! Something went wrong. |

Crossed-out and done lines must be true. A struck 'Remove the aim line' means it's gone. Never strike a release that hasn't happened.

## Colour

One theme, **Party**, dark-first. The ground is `crumb`, a burnt-toast near-black, so the hues hit at full volume.

- **Identity:** `butter` (the brand colour) and `laser` (the second hue). Most screens show both.
- **Accents:** `slime` for success and "you're in" moments, `zap` for links and cold flashes, `toast` as a warm relief tint, and `toast-dark` for the Crunchy step.
- **Neutrals:** `crumb` ground, `crust` raised surfaces, `ink` text, `ink-muted` secondary text.
- **Illustration only:** `alien`, `crust-brown` and `charcoal` (the burnt doneness step). Never use them for text, and never for a field.
- **Fields:** `butter`, `laser`, `slime`, `zap` and `toast` can each own a whole band (`.field--<hue>`). Text on any field is `crumb`.
- Every text pairing listed in the token notes passes 4.5:1. `laser` and `slime` differ strongly in lightness, so they stay distinguishable without hue. Never rely on red/green alone for meaning.
- No gradients. Colour comes in solid, flat blocks.

## Type

- **Display: Anton** (`shout`, `yell`): tall, condensed poster type, set uppercase. One `shout` per screen, set huge with `clamp()`.
- **Text: Space Grotesk** (`heading`, `body`, `caption`): slightly odd geometric sans for everything readable.
- **Mono: Space Mono** (`label`, `.hud`): uppercase, tracked, for buttons, tags and HUD readouts.
- All three are free Google Fonts, loaded from Google Fonts.

## Shape, depth and layout

- Spacing runs on four steps: `space-2` 8, `space-4` 16, `space-6` 24, `space-10` 40.
- Corners: `radius-sm` for tags and inputs, `radius-lg` for cards (the toast-slice corner), `radius-pill` for buttons.
- Depth is a **hard offset shadow**, never a soft one:
  - `shadow-pop` is laser, under buttons and hero cards.
  - `shadow-sticker` is crumb, under media stuck on a field.
  - `shadow-card` is ink, under a crumb card on a field.
- Content sits inside `--wrap` (1280px). Fields bleed edge to edge.
- Anything you can press is at least `--tap` (44px).

## Motion

Hard cuts, a crawl, and a laser.

- `motion-cut` (60ms, one step) for flips and hover fills. A cut, never a fade.
- `motion-press` (80ms, two steps) for buttons.
- `motion-boing` is the one springy thing, and only on direct input (poking a sticker).
- `crawl-duration` (48s) keeps the ticker readable.
- Everything holds still under `prefers-reduced-motion` and under `html[data-motion="off"]`. lasertoast.io sets the latter from the "Pause motion" button in its footer, on every page, and remembers the choice for each viewer.

## Accessibility

- The focus ring is two-tone, a crumb outline plus an ink ring, so it reads on crumb and on every field.
- A skip link goes to `#main`.
- Decorative toys (the crate board, the ticker duplicate, the alien) are `aria-hidden`. The content they cover is always in the DOM.
- Controls are real `<button>`s with `aria-pressed` where they toggle.

## Logo and brand marks

The wordmark now exists. It is LASER over T-[toast]-AST in Anton, with the toast slice standing in for the O and STUDIOS tracked out in Space Grotesk Bold underneath. The files are outlined, so they render the same everywhere.

- `brand/wordmark.svg`: ink on crumb. `wordmark-crumb.svg` is for a field. `wordmark-on-crumb.svg` is the boxed version.
- `brand/lockup.svg` and `lockup-crumb.svg`: one line, for headers and app bars.
- `brand/toast.svg` (scorched) and `toast-plain.svg`: the slice on its own.
- `brand/mark.svg`: the app and favicon mark, a toast with a laser through it.
- `brand/alien.svg`: the alien. It only enters from the top edge, upside down. It is never the logo, and it never talks.

Don't recolour the toast, outline the wordmark, add a soft shadow to it, or stretch it. The Wordmark card has clear space and minimum sizes.

No icon set yet. When one is made: thick strokes (2px at 24px), rounded caps, a single ink colour, slightly lopsided rather than perfect.

## Claude Design

`manifest.json` and the `components/*/preview.html` cards follow the Claude Design design-system format. To push the system back into the "Lasertoast Studios" Claude Design project, run `/design-sync`. Standalone Claude Design closes on 2026-12-14. After that, lasertoast.io/system/ is where the cards live.

## What's not here yet

- An icon set
- A light theme, if one is ever wanted
- Native (Godot and mobile) equivalents of the components. The tokens in `tokens.json` are the place to start.

## Logo bumper for Godot titles

The 4 s logo bumper (Tom's Serum v2 tear and sizzle, `design/sfx/bumper-sfx-v2b.mp4`) has a Godot-ready export: `design/bumper/lasertoast-bumper.ogv`, Ogg Theora plus Vorbis, 1280x720 at 30 fps, about 1.3 MB. Godot plays only Ogg Theora, so the mp4 cannot be used directly. To vendor it, copy that one file into the title's project (Green In Between keeps it at `native/godot/ui/assets/bumper/lasertoast-bumper.ogv`), never a symlink, and play it once at cold launch with a skip and a fall-through to the title. Re-render with `design/bumper/render-ogv.sh` when the bumper changes. The frame ground is the bumper's crumb (#15110b, a hair off the `crumb` token), so fill the screen with it behind the video.
