import { glob, type Loader, type LoaderContext } from 'astro/loaders';

/** Astro gives loaders the parsers of files, but leaves them out of its public types. */
interface Entry {
  body: string;
  data: Record<string, unknown>;
}
interface EntryType {
  getEntryInfo: (file: { fileUrl: URL; contents: string }) => Promise<Entry>;
}
type Context = LoaderContext & { entryTypes: Map<string, EntryType> };

const TITLE = /^\s*# (.+)\n+/;

/** The first paragraph as plain text, for search engines and for the list that agents read. */
function firstParagraph(body: string): string | undefined {
  const paragraph = body.split(/\n{2,}/).find((part) => /^[\p{L}`*[]/u.test(part.trim()));
  const text = paragraph
    ?.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/[*`]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  return text && text.length > 300 ? `${text.slice(0, 297).replace(/\s\S*$/, '')}…` : text;
}

/**
 * Reads the folders of docs/. The documents are plain Markdown that begins with its title, so that they also look
 * right on GitHub and in an editor. Files directly in docs/ are for people who work on Guardian, and not on the website.
 */
export function documents(): Loader {
  const files = glob({ base: '..', pattern: 'docs/*/**/*.md' });
  return {
    name: 'guardian-documents',
    load: (context) => {
      const markdown = (context as Context).entryTypes.get('.md');
      if (!markdown) throw new Error('Astro does not know Markdown');
      const withTitle: EntryType = {
        ...markdown,
        getEntryInfo: async (file) => {
          const info = await markdown.getEntryInfo(file);
          const title = TITLE.exec(info.body);
          if (!title) throw new Error(`${file.fileUrl.pathname} does not begin with a title`);
          const body = info.body.replace(TITLE, '');
          const data = { title: title[1], description: firstParagraph(body), ...info.data };
          return { ...info, body, data };
        },
      };
      const parsers: Context = { ...context, entryTypes: new Map([['.md', withTitle]]) };
      return files.load(parsers);
    },
  };
}
