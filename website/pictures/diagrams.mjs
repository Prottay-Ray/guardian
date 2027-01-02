/*
 * Measures every diagram, so that a page can keep its place free until the browser has drawn it. Without this, the
 * text below would jump. Run it with `pnpm diagrams` after a change to a diagram.
 */
import { readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { build, preview } from 'astro';
import { chromium } from 'playwright-core';

const root = fileURLToPath(new URL('..', import.meta.url));
const SIZES = `${root}src/diagrams.json`;
/** Astro keeps rendered pages, and does not notice that a size has changed. */
const forgetPages = () => ['.astro', 'node_modules/.astro'].forEach((it) => rmSync(root + it, { recursive: true, force: true }));

forgetPages();
await build({ root, logLevel: 'error' });
const pages = readdirSync(`${root}dist`, { recursive: true })
  .filter((file) => file.endsWith('index.html') && readFileSync(`${root}dist/${file}`, 'utf8').includes('data-diagram='))
  .map((file) => file.slice(0, -'index.html'.length));

const server = await preview({ root, logLevel: 'error', server: { port: 4399 } });
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
const sizes = {};
for (const path of pages) {
  await page.goto(`http://localhost:${server.port}/guardian/${path}`);
  await page.waitForFunction(() => [...document.querySelectorAll('pre.mermaid')].every((it) => 'drawn' in it.dataset));
  Object.assign(
    sizes,
    await page.$$eval('pre.mermaid', (diagrams) =>
      Object.fromEntries(
        diagrams.map((it) => {
          const { width, height } = it.querySelector('svg').viewBox.baseVal;
          return [it.dataset.diagram, [Math.round(width), Math.round(height)]];
        }),
      ),
    ),
  );
}
await browser.close();
await server.stop();
writeFileSync(SIZES, `${JSON.stringify(Object.fromEntries(Object.entries(sizes).sort()), null, 2)}\n`);
forgetPages();
console.log(`${Object.keys(sizes).length} diagrams measured`);
