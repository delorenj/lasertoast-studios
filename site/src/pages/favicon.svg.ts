import type { APIRoute } from 'astro';
import { serve } from '../lib/design-system';

export const GET: APIRoute = () => serve('brand/mark.svg');
