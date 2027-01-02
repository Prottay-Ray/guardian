import { unified } from '@astrojs/markdown-remark';
import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';
import { guardianMarkdown } from './src/lib/markdown';
import { BASE, FIRST_DOCUMENT, REPOSITORY, SITE, TAGLINE, idOf, pathOf } from './src/lib/site';
import { SECTIONS } from './src/sidebar';

export default defineConfig({
  site: SITE,
  base: BASE,
  trailingSlash: 'always',
  redirects: { '/docs': pathOf(FIRST_DOCUMENT) },
  markdown: { processor: unified({ remarkPlugins: [guardianMarkdown], smartypants: false }) },
  integrations: [
    starlight({
      title: 'Guardian',
      description: TAGLINE,
      favicon: '/favicon.svg',
      social: [{ icon: 'github', label: 'Guardian on GitHub', href: REPOSITORY }],
      // The section of the open page is always open.
      sidebar: SECTIONS.map(({ label, pages }, index) => ({
        label,
        collapsed: index > 0,
        items: pages.map((page) => ({ slug: idOf(page), ...(!page.includes('/') && { label: 'Overview' }) })),
      })),
      routeMiddleware: './src/lib/route.ts',
      customCss: ['./src/styles/theme.css'],
      expressiveCode: {
        themes: ['github-dark-default', 'github-light-default'],
        styleOverrides: {
          borderRadius: '0.5rem',
          borderColor: 'var(--line)',
          codeBackground: 'var(--code)',
          codeFontFamily: 'var(--sl-font-mono)',
          codeFontSize: '0.8125rem',
          uiFontFamily: 'var(--sl-font)',
          frames: {
            shadowColor: 'transparent',
            terminalBackground: 'var(--code)',
            terminalTitlebarBackground: 'var(--surface)',
            terminalTitlebarBorderBottomColor: 'var(--line)',
            terminalTitlebarDotsForeground: 'var(--line-medium)',
            terminalTitlebarDotsOpacity: '1',
            editorTabBarBackground: 'var(--surface)',
            editorActiveTabIndicatorTopColor: 'transparent',
            editorActiveTabBackground: 'var(--code)',
          },
        },
      },
      components: {
        Hero: './src/components/Hero.astro',
        Head: './src/components/Head.astro',
        PageTitle: './src/components/PageTitle.astro',
        SocialIcons: './src/components/SocialIcons.astro',
        SiteTitle: './src/components/SiteTitle.astro',
        ThemeSelect: './src/components/ThemeSelect.astro',
        Footer: './src/components/Footer.astro',
      },
    }),
  ],
});
