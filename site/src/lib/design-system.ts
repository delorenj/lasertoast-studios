// Reads the Lasertoast design system straight out of ../design so the site
// publishes it at lasertoast.io/system/ without keeping a second copy.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';

export const DESIGN = resolve(process.cwd(), '../design');

export const GROUP_ORDER = ['Foundations', 'Brand', 'Controls', 'Page patterns'];
const CARD_ORDER = [
  'Colors', 'Type', 'Shape', 'Motion',
  'Wordmark', 'Toast', 'Alien', 'Voice', 'Cover',
  'Buttons', 'Tags', 'Toggles', 'Stickers',
  'Fields', 'List', 'Ticker', 'States',
];

export type Card = { name: string; group: string; height: number; path: string };

export function cards(): Card[] {
  const dir = join(DESIGN, 'components');
  return readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isDirectory() && existsSync(join(dir, d.name, 'preview.html')))
    .map((d) => {
      const first = readFileSync(join(dir, d.name, 'preview.html'), 'utf8').split('\n', 1)[0];
      const group = /group="([^"]+)"/.exec(first)?.[1] ?? 'Brand';
      const height = Number(/height=(\d+)/.exec(first)?.[1] ?? 480);
      return { name: d.name, group, height, path: `components/${d.name}/preview.html` };
    })
    .sort((a, b) => rank(a.name) - rank(b.name) || a.name.localeCompare(b.name));
}
const rank = (n: string) => (CARD_ORDER.indexOf(n) + 1 || 999);

/** Every file the system publishes, relative to design/. */
export function publishedFiles(): string[] {
  const brand = readdirSync(join(DESIGN, 'brand')).filter((f) => f.endsWith('.svg')).map((f) => `brand/${f}`);
  return ['tokens.css', 'tokens.json', 'lasertoast.css', 'manifest.json', ...brand, ...cards().map((c) => c.path)];
}

const TYPES: Record<string, string> = {
  css: 'text/css; charset=utf-8',
  json: 'application/json; charset=utf-8',
  svg: 'image/svg+xml',
  html: 'text/html; charset=utf-8',
};

/** A card as Claude Design shows it: the host injects tokens.css and lasertoast.css. */
function cardPage(path: string, body: string): string {
  const name = path.split('/')[1];
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${name} · Lasertoast design system</title>
<link rel="stylesheet" href="../../tokens.css">
<link rel="stylesheet" href="../../lasertoast.css">
<style>html,body{margin:0;background:var(--crumb)}</style>
</head>
<body>
${body}
</body>
</html>
`;
}

export function serve(path: string): Response {
  const body = readFileSync(join(DESIGN, path), 'utf8');
  const ext = path.split('.').pop() ?? '';
  const out = ext === 'html' ? cardPage(path, body) : body;
  return new Response(out, { headers: { 'Content-Type': TYPES[ext] ?? 'text/plain; charset=utf-8' } });
}
