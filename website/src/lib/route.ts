import { defineRouteMiddleware } from '@astrojs/starlight/route-data';
import { execFileSync } from 'node:child_process';
import { REPOSITORY } from './site';

/** When a document was last changed. Nothing for a new one, or in a copy without Git. */
function lastChange(file: string): Date | undefined {
  try {
    const date = execFileSync('git', ['log', '-1', '--format=%cI', '--', file], { cwd: '..', encoding: 'utf8' });
    return date ? new Date(date.trim()) : undefined;
  } catch {
    return undefined;
  }
}

// The documents are outside of the folder of the website, where Starlight would look for both.
export const onRequest = defineRouteMiddleware(({ locals }) => {
  const route = locals.starlightRoute;
  const file = route.entry.filePath?.replace(/^\.\.\//, '');
  const isDocument = file?.startsWith('docs/');
  route.editUrl = isDocument ? new URL(`${REPOSITORY}/edit/main/${file}`) : undefined;
  route.lastUpdated = isDocument && file ? lastChange(file) : undefined;
});
