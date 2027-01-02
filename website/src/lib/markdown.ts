import type { Blockquote, Image, Paragraph, Root, RootContent } from 'mdast';
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';
import { visit } from 'unist-util-visit';
import type { VFile } from 'vfile';
import { resolveLink } from './links';

const ALERT = /^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*/;
const ALERTS: Record<string, [kind: string, title: string]> = {
  NOTE: ['note', 'Note'],
  TIP: ['tip', 'Tip'],
  IMPORTANT: ['note', 'Important'],
  WARNING: ['caution', 'Watch out'],
  CAUTION: ['danger', 'Danger'],
};

const escape = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

/** `> [!NOTE]` is how GitHub writes a note. */
function turnIntoAside(quote: Blockquote): void {
  const paragraph = quote.children[0];
  const text = paragraph?.type === 'paragraph' ? paragraph.children[0] : undefined;
  const match = text?.type === 'text' ? ALERT.exec(text.value) : null;
  if (!match || text?.type !== 'text') return;
  const [kind, title] = ALERTS[match[1]!]!;
  text.value = text.value.slice(match[0].length);
  const heading: Paragraph = {
    type: 'paragraph',
    data: { hProperties: { className: ['starlight-aside__title'] } },
    children: [{ type: 'text', value: title }],
  };
  quote.data = {
    hName: 'aside',
    hProperties: { className: ['starlight-aside', `starlight-aside--${kind}`], ariaLabel: title },
  };
  quote.children.unshift(heading);
}

/** Pictures of the console have two pixels for one, so that they are sharp. They show in the size of the console. */
async function withNaturalSize(image: Image, file: string): Promise<void> {
  const { width } = await sharp(resolve(dirname(file), image.url)).metadata();
  const data: { hProperties?: object } = image.data ?? {};
  data.hProperties = { ...data.hProperties, style: `max-width: min(100%, ${width / 2}px)` };
  image.data = data;
}

/** A picture `…-light.webp` has a twin `…-dark.webp`, and the theme decides which one shows. */
function withDarkTwin(image: Image, file: string): Image[] {
  const dark = image.url.replace(/-light\.(webp|png|svg)$/, '-dark.$1');
  if (dark === image.url || !existsSync(resolve(dirname(file), dark))) return [image];
  return [
    { ...image, data: { hProperties: { className: ['only-light'] } } },
    { ...image, url: dark, data: { hProperties: { className: ['only-dark'] } } },
  ];
}

export function guardianMarkdown() {
  return async (tree: Root, vfile: VFile) => {
    const file = vfile.path;
    visit(tree, (node, index, parent) => {
      if (node.type === 'link' || node.type === 'definition') {
        node.url = resolveLink(node.url, file);
      } else if (node.type === 'blockquote') {
        turnIntoAside(node);
      } else if (node.type === 'code' && node.lang === 'mermaid' && parent && index !== undefined) {
        const diagram: RootContent = {
          type: 'html',
          value: `<pre class="mermaid not-content">${escape(node.value)}</pre>`,
        };
        parent.children.splice(index, 1, diagram);
      } else if (node.type === 'image' && parent && index !== undefined && !node.data) {
        const images = withDarkTwin(node, file);
        parent.children.splice(index, 1, ...images);
        return index + images.length;
      }
    });
    const pictures: Image[] = [];
    visit(tree, 'image', (image) => void (image.url.endsWith('.webp') && pictures.push(image)));
    await Promise.all(pictures.map((image) => withNaturalSize(image, file)));
  };
}
