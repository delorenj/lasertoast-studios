#!/usr/bin/env node
// tokens.json is the source; tokens.css is generated. Run: node design/scripts/build-tokens.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const t = JSON.parse(readFileSync(join(root, 'tokens.json'), 'utf8'));
const line = (name, value, usage) => `  --${name}: ${value};${usage ? ` /* ${usage} */` : ''}`;
const group = (key) => (t[key]?.tokens ?? []).map((x) => line(x.name, x.value, x.usage));

const out = [`/* ${t.name} — generated from tokens.json (v${t.version}). Do not edit by hand. */`];
out.push(':root, [data-theme="party"] {', ...group('color'), ...group('shadow'), '}');
out.push(':root {', ...group('spacing'), ...group('radius'), ...group('motion'), ...group('layout'));
for (const [k, v] of Object.entries(t.type.families)) out.push(line(`font-${k}`, v));
const styles = t.type.groups.flatMap((g) => g.styles.map((s) => ({ ...s, family: g.family })));
for (const s of styles) {
  const lh = typeof s.lineHeight === 'number' ? s.lineHeight : s.lineHeight;
  out.push(line(`text-${s.name}`, `${s.fontWeight} ${s.fontSize}/${lh} var(--font-${s.family})`, s.usage));
}
out.push('}');
for (const s of styles) {
  out.push(
    `.${s.name} {`,
    `  font-family: var(--font-${s.family});`,
    `  font-size: ${s.fontSize};`,
    `  line-height: ${s.lineHeight};`,
    `  font-weight: ${s.fontWeight};`,
    `  letter-spacing: ${s.letterSpacing ?? 0};`,
    '}',
  );
}
writeFileSync(join(root, 'tokens.css'), out.join('\n') + '\n');
console.log(`tokens.css: ${out.length} lines`);
