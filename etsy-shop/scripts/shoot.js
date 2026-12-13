// Screenshots the HTML layouts made by mockups.py. Sheet shots run first
// because the listing images embed them.
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const ordered = [...jobs.filter(j => !j.after_sheets), ...jobs.filter(j => j.after_sheets)];
  for (const j of ordered) {
    const ctx = await browser.newContext({
      viewport: { width: j.w || 2600, height: j.h || 2000 },
      deviceScaleFactor: j.scale || 1,
    });
    const page = await ctx.newPage();
    await page.goto('file://' + j.html);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForLoadState('networkidle');
    if (j.selector) {
      await page.locator(j.selector).screenshot({ path: j.out, omitBackground: true });
    } else {
      await page.screenshot({ path: j.out });
    }
    await ctx.close();
    console.log('saved', j.out.split('/').slice(-3).join('/'));
  }
  await browser.close();
})();
