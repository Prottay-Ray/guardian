import { existsSync } from 'node:fs';
import { dirname, relative, resolve } from 'node:path';
import { BASE, REPOSITORY } from './site';

// The build starts in website/.
const ROOT = resolve('..');
const DOCS = resolve(ROOT, 'docs');

/**
 * Where a link of a document leads. Documents link to each other as files, which works on GitHub and in an editor.
 * On the website, a document is a page, and every other file is the one on GitHub.
 */
export function resolveLink(link: string, file: string, asMarkdown = false): string {
  if (/^([a-z]+:|#|\/)/i.test(link)) return link;
  const [path = '', anchor] = link.split('#');
  const target = resolve(dirname(file), path);
  if (!existsSync(target)) throw new Error(`${relative(ROOT, file)}: ${link} leads nowhere`);
  const hash = anchor ? `#${anchor}` : '';
  const inDocs = relative(DOCS, target);
  if (/^[^./][^/]*\/.*\.md$/.test(inDocs)) {
    const slug = inDocs.replace(/\.md$/, '').replace(/\/index$/, '');
    return asMarkdown ? `${BASE}/${slug}.md${hash}` : `${BASE}/${slug}/${hash}`;
  }
  return `${REPOSITORY}/blob/main/${relative(ROOT, target)}${hash}`;
}
