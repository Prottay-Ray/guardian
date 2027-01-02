/** Where everything is. The address changes only here. */
export const SITE = 'https://prottay-ray.github.io';
export const BASE = '/guardian';
export const REPOSITORY = 'https://github.com/Prottay-Ray/guardian';
export const TAGLINE =
  'Guardian checks each request to your backend services against what really happened before it: which steps succeeded, when, and with which values.';
export const CONTACT = {
  email: 'prottayray@gmail.com',
  linkedIn: 'https://www.linkedin.com/in/prottayray/',
};

/** The home page is at the top. Every document is below `/docs/`, where it also is in the repository. */
export const HOME = `${BASE}/`;
export const FIRST_DOCUMENT = 'start/what-is-guardian';

/** `start/quickstart` is a page in sidebar.ts, and `docs/start/quickstart` is its ID. */
export const idOf = (page: string) => `docs/${page}`;
export const pathOf = (page: string) => `${BASE}/${idOf(page)}/`;
export const markdownPathOf = (id: string) => `${BASE}/${id}.md`;
export const isDocument = (filePath: string | undefined) => filePath?.startsWith('../docs/') ?? false;
