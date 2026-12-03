// One file per Lasertoast title in src/content/titles/. Adding a game, app or
// web thing to the site = adding one markdown file here; the channel guide,
// home channel band, per-title page and sitemap all read from this collection.
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const link = z.object({
  label: z.string(),
  href: z.string().url(),
  /** primary = butter pill, secondary = outline pill */
  kind: z.enum(['primary', 'secondary']).default('secondary'),
});

const titles = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/titles' }),
  schema: ({ image }) =>
    z.object({
      name: z.string(),
      /** how the name is set in big type when the brand spelling doesn't read (GreenInBetween) */
      displayName: z.string().optional(),
      /** channel number on the guide; order of the broadcast */
      channel: z.number().int(),
      kind: z.enum(['game', 'app', 'web']),
      /** live = on public stores; beta/soon = in testing or awaiting stores; teaser = jammed channel, no links */
      status: z.enum(['live', 'beta', 'soon', 'teaser']),
      statusLabel: z.string(),
      /** studio token that owns this channel's color field */
      field: z.enum(['butter', 'laser', 'slime', 'zap', 'toast']),
      tagline: z.string(),
      /** one-line deadpan logline for the TV guide listing */
      logline: z.string(),
      platforms: z.array(z.string()).default([]),
      timeslot: z.string(),
      icon: image().optional(),
      hero: image().optional(),
      heroAlt: z.string().optional(),
      heroCaption: z.string().optional(),
      shots: z.array(z.object({ src: image(), alt: z.string() })).default([]),
      stickers: z.array(z.object({ src: image(), alt: z.string() })).default([]),
      clip: z
        .object({ mp4: z.string(), webm: z.string().optional(), poster: z.string(), caption: z.string() })
        .optional(),
      facts: z.array(z.string()).default([]),
      /** optional per-title toy on the channel band */
      gimmick: z.enum(['mixer']).optional(),
      links: z.array(link).default([]),
    }),
});

export const collections = { titles };
