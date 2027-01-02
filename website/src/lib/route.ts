import { defineRouteMiddleware } from '@astrojs/starlight/route-data';
import { REPOSITORY } from './site';

export const onRequest = defineRouteMiddleware(({ locals }) => {
  const route = locals.starlightRoute;
  // The documents are outside of the folder of the website, which Starlight does not expect.
  const file = route.entry.filePath?.replace(/^\.\.\//, '');
  route.editUrl = file?.startsWith('docs/') ? new URL(`${REPOSITORY}/edit/main/${file}`) : undefined;
});
