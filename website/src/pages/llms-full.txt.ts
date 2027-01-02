import { inOrder, toMarkdown } from '../lib/agents';

export const GET = async () => {
  const documents = (await inOrder()).flatMap((section) => section.documents);
  return new Response(documents.map(toMarkdown).join('\n---\n\n'), {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
