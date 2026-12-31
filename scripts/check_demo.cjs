// Optional contributor check. Run from the repository root with Playwright and Chrome.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function check() {
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const page = await browser.newPage({ offline: true, acceptDownloads: true });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(pathToFileURL('docs/index.html').href);
    await page.waitForFunction(() => !document.getElementById('play').disabled, null, { timeout: 5000 });

    for (const width of [320, 390, 768, 1024, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    }

    async function download(selector) {
      const [file] = await Promise.all([page.waitForEvent('download'), page.click(selector)]);
      return fs.readFile(await file.path(), 'utf8');
    }

    const sample = JSON.parse(await fs.readFile('examples/plan.json', 'utf8'));
    assert.deepEqual(JSON.parse(await download('#save')), sample);
    await page.getByLabel('Keep cut 2').uncheck();
    assert.equal(await page.innerText('#count'), '108 frames');
    assert.equal(await page.innerText('#total'), '4.50 s');
    assert.equal(await page.innerText('#clock'), '2.00 s');
    assert.equal(await page.innerText('#caption'), sample.cuts[2].text);
    sample.cuts.splice(1, 1);
    assert.deepEqual(JSON.parse(await download('#save')), sample);
    assert.match(await download('#srt'), /00:00:02,000 --> 00:00:04,500/);

    await page.getByLabel('Move cut 3 earlier').click();
    await page.getByLabel('Move cut 3 earlier').click();
    await page.getByLabel('Caption for cut 3').fill('<b>Welcome</b> 世界');
    assert.equal(await page.innerText('#caption'), '<b>Welcome</b> 世界');
    const reordered = JSON.parse(await download('#save'));
    assert.deepEqual(reordered.cuts.map(cut => cut.start), [144, 12]);
    await page.getByLabel('Keep cut 1').uncheck();
    await page.getByLabel('Keep cut 3').uncheck();
    for (const id of ['#save', '#srt', '#play']) assert.ok(await page.isDisabled(id));
    await page.click('#reset');
    assert.equal(await page.innerText('#count'), '144 frames');
    assert.deepEqual(errors, []);
    console.log('Offline browser demo passed.');
  } finally {
    await browser.close();
  }
}

check().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
