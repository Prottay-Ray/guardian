import { overview } from '../lib/agents';

export const GET = async () =>
  new Response(await overview(), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
