import { unified } from '@astrojs/markdown-remark';
import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';
import { guardianMarkdown } from './src/lib/markdown';
import { BASE, REPOSITORY, SITE, TAGLINE } from './src/lib/site';
import { SECTIONS } from './src/sidebar';

export default defineConfig({
  site: SITE,
  base: BASE,
  trailingSlash: 'always',
  markdown: { processor: unified({ remarkPlugins: [guardianMarkdown], smartypants: false }) },
  integrations: [
    starlight({
      title: 'Guardian',
      description: TAGLINE,
      favicon: '/favicon.svg',
      lastUpdated: true,
      social: [{ icon: 'github', label: 'Guardian on GitHub', href: REPOSITORY }],
      // The section of the open page is always open.
      sidebar: SECTIONS.map(({ label, pages }, index) => ({
        label,
        collapsed: index > 1,
        items: pages.map((slug) => (slug.includes('/') ? { slug } : { slug, label: 'Overview' })),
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
        SiteTitle: './src/components/SiteTitle.astro',
        ThemeSelect: './src/components/ThemeSelect.astro',
        Footer: './src/components/Footer.astro',
      },
    }),
  ],
});
