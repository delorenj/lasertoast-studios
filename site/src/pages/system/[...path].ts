import type { APIRoute, GetStaticPaths } from 'astro';
import { publishedFiles, serve } from '../../lib/design-system';

// lasertoast.io/system/tokens.css, /system/lasertoast.css, /system/brand/*.svg,
// /system/components/<Name>/preview.html: the design system, served as files.
export const getStaticPaths: GetStaticPaths = () => publishedFiles().map((path) => ({ params: { path } }));

export const GET: APIRoute = ({ params }) => serve(params.path!);
