import { getCollection, type CollectionEntry } from 'astro:content';
import { resolve } from 'node:path';
import { SECTIONS } from '../sidebar';
import { resolveLink } from './links';
import { SITE, TAGLINE, markdownPathOf } from './site';

type Document = CollectionEntry<'docs'>;

const LINK = /(!?\[[^\]]*\]\()([^)\s]+)(\))/g;
const CODE = /(^```.*?^```|`[^`\n]+`)/gms;

/** A document for agents: with its title, and with links that also work outside of the website. */
export function toMarkdown(document: Document): string {
  const file = resolve(document.filePath ?? '');
  const body = (document.body ?? '')
    .split(CODE)
    .map((part, index) =>
      index % 2 === 1
        ? part
        : part.replace(LINK, (_, before: string, link: string, after: string) => {
            const target = resolveLink(link, file, true);
            return `${before}${target.startsWith('/') ? SITE + target : target}${after}`;
          }),
    )
    .join('');
  return `# ${document.data.title}\n\n${body.trim()}\n`;
}

/** All documents in the order of the menu. A document that is missing in the menu is a mistake. */
export async function inOrder(): Promise<{ label: string; about: string; documents: Document[] }[]> {
  const documents = new Map((await getCollection('docs')).map((document) => [document.id, document]));
  const sections = SECTIONS.map(({ pages, ...section }) => ({
    ...section,
    documents: pages.map((page) => {
      const document = documents.get(page);
      if (!document) throw new Error(`src/sidebar.ts names ${page}, which does not exist`);
      documents.delete(page);
      return document;
    }),
  }));
  if (documents.size > 0) {
    throw new Error(`Missing in src/sidebar.ts: ${[...documents.keys()].join(', ')}`);
  }
  return sections;
}

export async function overview(): Promise<string> {
  const sections = (await inOrder()).map(({ label, about, documents }) => {
    const pages = documents.map(
      ({ id, data }) => `- [${data.title}](${SITE}${markdownPathOf(id)}): ${data.description}`,
    );
    return `## ${label}\n\n${about}.\n\n${pages.join('\n')}`;
  });
  return [
    '# Guardian',
    `> ${TAGLINE}`,
    `Every page of this documentation is also there as Markdown: add \`.md\` to its address, without the slash at the end. [One file with all pages](${SITE}${markdownPathOf('llms-full').replace('.md', '.txt')}) is much longer, so read single pages when you can.`,
    ...sections,
  ].join('\n\n').concat('\n');
}
