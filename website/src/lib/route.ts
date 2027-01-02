import { defineRouteMiddleware } from '@astrojs/starlight/route-data';
import { execFileSync } from 'node:child_process';
import { SECTIONS } from '../sidebar';
import { REPOSITORY, isDocument, pathOf } from './site';

/** When a document was last changed. Nothing for a new one, or in a copy without Git. */
function lastChange(file: string): Date | undefined {
  try {
    const date = execFileSync('git', ['log', '-1', '--format=%cI', '--', file], { cwd: '..', encoding: 'utf8' });
    return date ? new Date(date.trim()) : undefined;
  } catch {
    return undefined;
  }
}

/** The menu calls the first page of some sections "Overview". Outside of the menu, the name of the section says more. */
const OVERVIEWS = new Map(
  SECTIONS.flatMap(({ label, pages }) => pages.filter((page) => !page.includes('/')).map((page) => [pathOf(page), label])),
);

// The documents are outside of the folder of the website, where Starlight would look for both.
export const onRequest = defineRouteMiddleware(({ locals }) => {
  const route = locals.starlightRoute;
  const { filePath } = route.entry;
  const file = filePath && isDocument(filePath) ? filePath.replace('../', '') : undefined;
  route.editUrl = file ? new URL(`${REPOSITORY}/edit/main/${file}`) : undefined;
  route.lastUpdated = file ? lastChange(file) : undefined;
  for (const link of [route.pagination.prev, route.pagination.next]) {
    if (link) link.label = OVERVIEWS.get(link.href) ?? link.label;
  }
});
