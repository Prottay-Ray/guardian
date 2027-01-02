import type { APIRoute, GetStaticPaths } from 'astro';
import { getCollection } from 'astro:content';
import { toMarkdown } from '../lib/agents';

export const getStaticPaths = (async () =>
  (await getCollection('docs')).map((document) => ({
    params: { slug: document.id },
    props: { text: toMarkdown(document) },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute<{ text: string }> = ({ props }) =>
  new Response(props.text, { headers: { 'Content-Type': 'text/markdown; charset=utf-8' } });
