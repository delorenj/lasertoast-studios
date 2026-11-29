# Lasertoast Studios

*Apps and games from a party you weren't invited to. Yet.*

Lasertoast Studios (lasertoast.io) is the label behind a run of mobile games and apps. The brand is irreverent, absurd and unapologetic. It should feel like walking past a door with something very loud and very weird going on behind it: you don't know what's happening, but you want in. The energy is late-night cartoon block meets 90s music TV: young, fresh, a little unhinged, and completely confident about it.

This is a **starter system**. No brand work existed before it, so every value here was chosen from a short written brief rather than taken from source files. Treat it as a first draft to push on.

## Principles

1. **Commit to the bit.** Never explain the joke. Absurd things are stated as plain fact.
2. **The party is already happening.** Copy and visuals address the reader like they just walked in mid-conversation. Insiders get it; everyone else wants to.
3. **Loud, not messy.** Big type, full-strength colour, hard edges. Chaos lives in the *content*; the layout stays tight on the spacing scale.
4. **No apologies.** No hedging, no "oops!", no corporate softeners.

## Voice

| Do | Don't |
| --- | --- |
| "We've been cooking something up. It's bread." | "We've added exciting new features!" |
| "Level 4. Don't ask about level 3." | "Congratulations on completing Level 3!" |
| "Uh oh - Sh*t's cooked" | "Oops! Something went wrong. 😢" |
| "Squishy < Chewy < Crunchy < Charcoal" | "Novice < Easy < Hard < Expert" |

- Short sentences. Deadpan. Second person.
- One weird specific detail beats three generic adjectives.
- Errors and empty states are a chance for a bit, but the next action must still be obvious.
- No emoji in UI copy; the brand is its own emoji.

## Color

One theme, **Party**, dark-first: the ground is `crumb`, a burnt-toast near-black, so the hues hit at full volume.

- **Identity:** `butter` (the brand color) and `laser` (the second hue). Most screens should show both.
- **Accents:** `slime` for success and "you're in" moments, `zap` for links and focus rings, `toast` as a warm relief tint.
- **Neutrals:** `crumb` ground, `crust` raised surfaces, `ink` text, `ink-muted` secondary text.
- Text on any bright fill is `crumb`. Every pairing listed in the token notes passes 4.5:1.
- `laser` and `slime` differ strongly in lightness, so they stay distinguishable without hue. Never rely on red/green alone for meaning.
- No gradients. Color comes in solid, flat blocks.

## Type

- **Display: Anton** (`shout`, `yell`): tall, condensed poster type for hero lines. One `shout` per screen.
- **Text: Space Grotesk** (`heading`, `body`, `caption`): slightly odd geometric sans for everything readable.
- **Mono: Space Mono** (`label`): uppercase, tracked, for buttons, tags and HUD readouts.
- All three are free Google Fonts, loaded from Google Fonts (no font files are stored in this system yet).

## Shape and depth

- Spacing runs on four steps: `space-2` 8, `space-4` 16, `space-6` 24, `space-10` 40.
- Corners: `radius-sm` for tags and inputs, `radius-lg` for cards (the toast-slice corner), `radius-pill` for buttons.
- Depth is a **hard offset shadow** (`shadow-pop`, laser pink, no blur), never a soft drop shadow. It makes things look stuck on, sticker-style.

## Logo and iconography

There is **no logo yet**. Until one exists, the wordmark is the name set in Anton, `ink` on `crumb` or `crumb` on `butter`. Don't fake a mark with an emoji or clip-art toast.

No icon set yet either. When one is made: thick strokes (2px at 24px), rounded caps, single ink colour, slightly lopsided rather than perfect.

## What's not here yet

- A logo / mark and app icon
- Icons and illustration style
- Components (button, card, tag, dialog)
- A light theme, if one is ever wanted
## Logo bumper for Godot titles

The 4 s logo bumper (Tom's Serum v2 tear and sizzle, `design/sfx/bumper-sfx-v2b.mp4`) has a Godot-ready export: `design/bumper/lasertoast-bumper.ogv`, Ogg Theora plus Vorbis, 1280x720 at 30 fps, about 1.3 MB. Godot plays only Ogg Theora, so the mp4 cannot be used directly. To vendor it, copy that one file into the title's project (Green In Between keeps it at `native/godot/ui/assets/bumper/lasertoast-bumper.ogv`), never a symlink, and play it once at cold launch with a skip and a fall-through to the title. Re-render with `design/bumper/render-ogv.sh` when the bumper changes. The frame ground is `crumb` (#15110b), so fill the screen with it behind the video.
