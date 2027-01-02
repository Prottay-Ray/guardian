/** Where everything is. The address changes only here. */
export const SITE = 'https://prottay-ray.github.io';
export const BASE = '/guardian';
export const REPOSITORY = 'https://github.com/Prottay-Ray/guardian';
export const TAGLINE =
  'Guardian checks each request to your backend services against what really happened before it: which steps succeeded, when, and with which values.';

export const pathOf = (slug: string) => `${BASE}/${slug === 'index' ? '' : `${slug}/`}`;
export const markdownPathOf = (slug: string) => `${BASE}/${slug}.md`;
