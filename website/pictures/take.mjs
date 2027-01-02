/*
 * Takes the pictures of the console for the documentation, in the light and the dark theme. It does what the tutorials
 * say, in the running booking example, so it also shows that their steps still work. CONTRIBUTING.md has the commands.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import sharp from 'sharp';

const port = (name, usual) => `http://localhost:${process.env[name] ?? usual}`;
const CONSOLE = port('GUARDIAN_CONSOLE_PORT', 3000);
const BOOKING = port('BOOKING_SERVICE_PORT', 8081);
const PAYMENT = port('PAYMENT_SERVICE_PORT', 8082);
const COMPOSE = fileURLToPath(new URL('../../examples/booking/compose.yaml', import.meta.url));
const IMAGES = fileURLToPath(new URL('../../docs/images/', import.meta.url));
mkdirSync(IMAGES, { recursive: true });

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({
  viewport: { width: 1360, height: 850 },
  deviceScaleFactor: 2,
  locale: 'en-GB',
  timezoneId: 'UTC',
});
page.setDefaultTimeout(8_000);

const button = (name, within = page) => within.getByRole('button', { name });
const dialog = page.getByRole('dialog');
const settings = page.getByRole('complementary', { name: 'Settings' });
const services = page.getByRole('complementary', { name: 'Services' });
const field = (name) => settings.getByLabel(name, { exact: true });

/** Takes what is on the screen, or one part of it, in both themes. */
async function picture(name, part, { padding = 0, height } = {}) {
  await page.mouse.move(0, 0);
  await page.evaluate(() => document.activeElement?.blur());
  for (const theme of ['light', 'dark']) {
    await page.emulateMedia({ colorScheme: theme, reducedMotion: 'reduce' });
    await page.waitForTimeout(400);
    const box = await part?.boundingBox();
    const view = page.viewportSize();
    const left = Math.max(0, (box?.x ?? 0) - padding);
    const top = Math.max(0, (box?.y ?? 0) - padding);
    const clip = box && {
      x: left,
      y: top,
      width: Math.min(view.width - left, box.width + 2 * padding),
      height: Math.min(view.height - top, height ?? box.height + 2 * padding),
    };
    const png = await page.screenshot({ clip });
    await sharp(png).webp({ quality: 88 }).toFile(`${IMAGES}${name}-${theme}.webp`);
  }
  await page.emulateMedia({ colorScheme: 'light' });
  console.log(`Took ${name}`);
}

/** Sends a request like the browser of a customer, and returns the cookie for the next one. */
async function send(url, body, cookie) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Provider-Secret': 'only-for-this-example',
      ...(cookie && { Cookie: cookie }),
    },
    body: body && JSON.stringify(body),
  });
  const next = response.headers.getSetCookie().map((it) => it.split(';')[0]);
  const text = await response.text();
  return {
    status: response.status,
    body: text && JSON.parse(text),
    cookie: next.length > 0 ? next.join('; ') : cookie,
  };
}

/** Guardian waits longer when it has only just started, because it first listens which instances there are. */
const inUse = () => dialog.getByText(/is in use by/).first().waitFor({ timeout: 150_000 });

/** Waits until the services know the new mode, and a payment without a booking gets this answer. */
async function expectStatus(expected) {
  for (let second = 0; second < 90; second += 1) {
    const { status } = await send(`${PAYMENT}/payments`, { bookingId: '1', amount: 40 });
    if (status === expected) {
      return;
    }
    await page.waitForTimeout(1000);
  }
  throw new Error(`A payment without a booking never got the status ${expected}`);
}

/** One customer who books and pays, and two who try to cheat. */
async function customers() {
  const booked = await send(`${BOOKING}/bookings`, { event: 'concert' });
  const { id, price } = booked.body;
  await send(`${PAYMENT}/payments`, { bookingId: id, amount: 1 }, booked.cookie);
  const paid = await send(`${PAYMENT}/payments`, { bookingId: id, amount: price }, booked.cookie);
  await send(`${PAYMENT}/payments/received`, { paymentId: paid.body.id, amount: price });
  const confirmed = await send(`${BOOKING}/bookings/${id}/confirm`, undefined, paid.cookie);
  await send(`${PAYMENT}/payments`, { bookingId: id, amount: price });
  return confirmed.status;
}

async function signIn() {
  const log = execFileSync('docker', ['compose', '--file', COMPOSE, 'logs', '--no-log-prefix', 'setup'], {
    encoding: 'utf8',
  });
  await page.goto(`${CONSOLE}/sign-in`);
  await page.getByLabel('Email').fill('admin@example.com');
  await page.getByLabel('Password', { exact: true }).fill(log.match(/Password +(\S+)$/m)[1]);
  await button('Sign in').click();
  await page.waitForURL(/projects/);
}

async function openFlow(name, tab) {
  await page.goto(`${CONSOLE}/flows`);
  await page.getByRole('link', { name, exact: true }).click();
  await page.getByRole('heading', { level: 1, name }).waitFor();
  if (tab) {
    await page.getByRole('tab', { name: tab }).click();
  }
  await page.waitForLoadState('networkidle');
}

async function select(stage) {
  await button('Fit View').click();
  await page.getByLabel('Flow canvas').locator(`[aria-label^="${stage},"]`).click();
  await settings.getByRole('textbox', { name: 'Name', exact: true }).waitFor();
}

async function addStage(service, name, path) {
  await button(service, services).click();
  await field('Name').fill(name);
  await field('Path').fill(path);
}

async function addGroup(kind, name, value) {
  const block = settings.locator(`[data-field="identifier.${kind}"]`);
  await button('Add a group', block).click();
  await block.getByLabel(/^Group \d+, name$/).last().fill(name);
  await block.getByLabel(/^Group \d+, value 1$/).last().fill(value);
}

async function requestCheck(expression) {
  const block = settings.locator('[data-field="validator.requestValidator"]');
  await block.getByText('Expression', { exact: true }).click();
  await block.getByRole('textbox').fill(expression);
}

/** Tutorial 3. */
async function buildFlow() {
  await page.goto(`${CONSOLE}/flows`);
  await button('New flow').click();
  await dialog.getByLabel('Name').fill('My booking');
  await page.getByRole('combobox', { name: 'Project' }).last().click();
  await page.getByRole('option', { name: 'Booking example' }).click();
  await picture('new-flow', dialog);
  await button('Start building').click();
  await button('Add the first stage').waitFor();
  await picture('editor-empty');

  await addStage('booking-service', 'Create booking', '/bookings');
  await picture('editor-first-stage');
  await addStage('payment-service', 'Pay', '/payments');
  await addStage('payment-service', 'Payment received', '/payments/received');
  await addStage('booking-service', 'Confirm booking', '/bookings/{}/confirm');

  await select('Pay');
  await requestCheck('request.body.bookingId == context.bookingId && request.body.amount == context.price');
  await settings.getByRole('radio', { name: /^Server-side/ }).click();
  await addGroup('indexParams', 'payment', 'context.paymentId');
  await select('Payment received');
  await settings.getByRole('radio', { name: /^Found by lookup/ }).check();
  await button('Use “payment”', settings).click();
  await settings.getByLabel(/^Group 1, value 1$/).fill('request.body.paymentId');
  await requestCheck('request.body.amount == context.price');
  await select('Confirm booking');
  await requestCheck('request.path == "/bookings/" + context.bookingId + "/confirm"');
  await button('No problems').waitFor();
  await select('Pay');
  await picture('editor');
}

/** Tutorial 4. */
async function tryFlow() {
  await button('Try it out').click();
  const panel = page.getByRole('region', { name: 'Try it out' });
  await button('Try the whole flow', panel).click();
  await panel.getByRole('heading', { name: 'Create booking is done' }).waitFor();
  await picture('try-out');
  await panel.getByRole('tab', { name: 'Stored in the context' }).click();
  await panel.getByLabel('Value 2').fill('40');
  await button(/Pay\b/, panel).first().click();
  await panel.getByRole('tab', { name: 'Request' }).click();
  await panel.getByLabel('Body').fill('{"bookingId": "example", "amount": 1}');
  await panel.getByRole('heading', { name: /Pay is blocked/ }).waitFor();
  await panel.getByRole('heading', { name: /Pay is blocked/ }).scrollIntoViewIfNeeded();
  await picture('try-out-blocked');
  await button('Close', panel).or(button(/^Close/, panel)).first().click();
}

async function finalize(version) {
  await button('Finalize').click();
  await picture('finalize', page.getByRole('alertdialog'));
  await button('Finalize', page.getByRole('alertdialog')).click();
  await page.getByRole('heading', { name: new RegExp(`Version ${version}`) }).waitFor();
}

async function showVersion() {
  await openFlow('My booking', 'Versions');
  await page.getByRole('link', { name: /^(Version )?1$/ }).first().click();
  await picture('flow', page.getByLabel('Stages of version 1'));
}

/** Tutorial 5. */
async function publishFlow() {
  await finalize(1);
  await openFlow('Booking', 'Environments');
  await page.getByRole('table', { name: 'Settings in Development' }).getByRole('switch').click();
  await page.getByRole('switch', { name: /^On for/, checked: false }).waitFor();
  await openFlow('My booking', 'Environments');
  await button('Publish').first().click();
  await dialog.getByRole('radio', { name: /^Monitor/ }).check();
  await picture('publish', dialog);
  await button(/Review changes|Publish to Development/, dialog).click();
  await page.waitForTimeout(800);
  await dialog.getByText(/\d of \d instances/).waitFor({ timeout: 150_000 });
  await picture('published', dialog);
  await inUse();
  await button('Done', dialog).click();
  // In Monitor, a payment without a booking still passes.
  await expectStatus(200);

  await openFlow('My booking', 'Environments');
  await button(/^Change/, page.getByRole('table', { name: 'Settings in Development' })).first().click();
  await dialog.getByRole('radio', { name: /^Enforce/ }).check();
  await picture('enforce', dialog);
  await button('Apply to Development', dialog).click();
  await button('Done', dialog).click();
  await expectStatus(409);
}

/** Tutorial 6. */
async function changeFlow() {
  await openFlow('My booking');
  await button('New version').click();
  await button('Fit View').waitFor();
  await select('Create booking');
  await field('Keep it for').fill('15');
  await page.getByText('within 15 min').first().waitFor();
  await finalize(2);
  await openFlow('My booking', 'Versions');
  await page.getByRole('link', { name: /^Compare/ }).first().click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(500);
  await picture('compare', page.locator('body'), { height: 720 });
  await openFlow('My booking', 'Environments');
  await button('Publish to Development').first().click();
  await dialog.getByLabel(/Comment/).fill('Shorter time to pay');
  await dialog.getByRole('button', { name: /Publish|Review/ }).last().click();
  await inUse();
  await button('Done', dialog).click();

  await openFlow('My booking', 'History');
  await picture('history', page.locator('body'), { height: 440 });
  await button(/Go back to this: version 1/).first().click();
  await picture('roll-back', dialog);
  await dialog.getByRole('button', { name: /Publish/ }).last().click();
  await button('Done', dialog).click();
}

/** Tutorial 9. */
async function giveAccess() {
  await page.goto(`${CONSOLE}/users`);
  await button('Add user').click();
  await dialog.getByLabel('Name').fill('Sam Taylor');
  await dialog.getByLabel('Email').fill('sam@example.com');
  await picture('add-user', dialog);
  await button('Add user', dialog).click();
  await page.waitForTimeout(1500);
  await page.keyboard.press('Escape');
  await page.goto(`${CONSOLE}/projects`);
  await page.getByRole('link', { name: 'Booking example' }).click();
  await page.waitForLoadState('networkidle');
  await picture('project', page.locator('body'), { height: 440 });
  await page.getByRole('tab', { name: 'People' }).click();
  await button('Add people').first().click();
  await dialog.getByRole('textbox').or(dialog.getByRole('searchbox')).first().fill('Sam');
  await page.waitForTimeout(800);
  await picture('add-people', dialog);
}

/** The pages of a service. */
async function showServices() {
  await page.goto(`${CONSOLE}/services`);
  await page.getByRole('link', { name: 'payment-service' }).click();
  await page.waitForLoadState('networkidle');
  await picture('service', page.locator('body'), { height: 590 });
  await button('Set up the SDK').first().click();
  await picture('set-up-sdk', dialog);
  await page.keyboard.press('Escape');
  await page.getByRole('tab', { name: /^Flows/ }).click();
  await page.waitForLoadState('networkidle');
  await picture('service-flows', page.locator('body'), { height: 520 });
}

async function showAuditLog() {
  await page.goto(`${CONSOLE}/audit`);
  await page.waitForLoadState('networkidle');
  await picture('audit-log');
}

/** The services report their requests every five minutes, so this can take as long. */
async function showFlow() {
  await openFlow('My booking');
  const missing = page.getByText(/No request yet/);
  for (const end = Date.now() + 360_000; (await missing.count()) > 0 && Date.now() < end; ) {
    await page.waitForTimeout(10_000);
    await page.reload({ waitUntil: 'networkidle' });
  }
  await picture('flow-page');
}

/** Grafana takes its theme from the address. */
async function showDashboard() {
  for (const theme of ['light', 'dark']) {
    await page.goto(`${port('GRAFANA_PORT', 3001)}/?theme=${theme}&kiosk&from=now-15m&to=now`);
    await page.getByText('Where requests are refused').waitFor();
    await page.waitForTimeout(4000);
    const png = await page.screenshot();
    await sharp(png).webp({ quality: 88 }).toFile(`${IMAGES}dashboard-${theme}.webp`);
  }
  console.log('Took dashboard');
}

const PARTS = { buildFlow, tryFlow, publishFlow, changeFlow, showVersion, customers, giveAccess, showServices, showAuditLog, showFlow, showDashboard };
const chosen = process.argv.slice(2);
await signIn();
try {
  for (const name of chosen.length > 0 ? chosen : Object.keys(PARTS)) {
    await PARTS[name]();
  }
} catch (error) {
  await page.screenshot({ path: process.env.FAILURE_PICTURE ?? 'failure.png' });
  throw error;
} finally {
  await browser.close();
}
