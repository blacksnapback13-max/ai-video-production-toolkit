// Optional contributor check. Requires Node.js, Playwright and Chrome.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function run() {
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const page = await browser.newPage({ offline: true, acceptDownloads: true });
    page.setDefaultTimeout(4000);
    const errors = [];
    const requests = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('request', req => {
      if (/^https?:/.test(req.url())) requests.push(req.url());
    });
    await page.goto(pathToFileURL('docs/trim-srt.html').href);
    for (const width of [320, 390, 768, 1024, 1280]) {
      await page.setViewportSize({ width, height: 850 });
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    }
    const input = page.locator('#source');
    const output = page.locator('#output');
    const save = page.locator('#download');
    assert.equal((await input.inputValue()).trim(), (await fs.readFile('examples/source.srt', 'utf8')).trim());
    await page.fill('#start', '00:00:01.500');
    await page.fill('#finish', '6');
    assert.match(await output.inputValue(), /00:00:00,000 --> 00:00:01,000/);
    assert.doesNotMatch(await output.inputValue(), /Hold the last/);
    await page.fill('#finish', '1.5');
    assert.ok(await save.isDisabled());
    assert.equal(await output.inputValue(), '');
    await page.fill('#finish', '00:00:06,000');
    await input.fill('Bad SRT');
    assert.ok(await save.isDisabled());
    await page.setInputFiles('#file', {
      name: 'test.srt', mimeType: 'text/plain',
      buffer: Buffer.from('1\r\n00:00:02,000 --> 00:00:08,000\r\n<u>Звук</u> 世界\r\n')
    });
    await page.waitForFunction(() => !document.querySelector('#download').disabled);
    const [download] = await Promise.all([page.waitForEvent('download'), save.click()]);
    assert.equal(await fs.readFile(await download.path(), 'utf8'),
      '1\n00:00:00,500 --> 00:00:04,500\n<u>Звук</u> 世界\n\n');
    await page.fill('#start', 'no');
    assert.ok(await save.isDisabled());
    await page.click('#sample');
    assert.ok(await save.isEnabled());
    await input.fill('');
    assert.ok(await save.isDisabled());
    assert.deepEqual(errors, []);
    assert.deepEqual(requests, []);
    console.log('Offline SRT editor passed. No HTTP requests.');
  } finally {
    await browser.close();
  }
}

run().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
