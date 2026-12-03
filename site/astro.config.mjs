// @ts-check
import { defineConfig } from 'astro/config';

// Static build served by Cloudflare Workers static assets (see wrangler.jsonc).
export default defineConfig({
  site: 'https://lasertoast.io',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  // design/tokens.css (the Claude Design system export) lives one level up and
  // is imported directly, so the site never carries a second copy of it.
  vite: { server: { fs: { allow: ['..'] } } },
});
