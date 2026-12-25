const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, answerPath, picture] = process.argv.slice(2);

(async () => {
  const playwright = loadPlaywright();
  if (!playwright) { console.log('SKIP playwright is not installed'); return; }
  let browser;
  try {
    browser = await playwright.chromium.launch();
  } catch (error) {
    console.log(`SKIP no browser could be launched: ${String(error.message).split('\n')[0]}`);
    return;
  }
  const failures = [];
  const expect = (ok, what) => { if (!ok) failures.push(what); };
  try {
    const html = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1150')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const answers = JSON.parse(fs.readFileSync(answerPath, 'utf8'));
    for (const [name, answer] of Object.entries(answers)) {
      const { from = '/api/focus/law-edges', box = 'dexEdgesBox', inside = 'dexEdges' } = answer;
      const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
      page.on('pageerror', (error) => failures.push(`${name}, an error in the page: ${String(error.message || error).slice(0, 200)}`));
      await page.route('**/*', async (route) => {
        const url = new URL(route.request().url());
        if (url.hostname !== 'gsd.test') return route.abort();
        const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
        if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
        if (!url.pathname.startsWith('/api/')) return route.fulfill({ contentType: 'text/html', body: html });
        if (url.pathname === '/api/events') return route.abort();
        return route.fulfill({ contentType: 'application/json', body: JSON.stringify(url.pathname === from ? answer.given : {}) });
      });
      await page.goto('http://gsd.test/dex');
      if (answer.hidden) await page.waitForTimeout(2500);
      else await page.waitForSelector(`#${box}:not([hidden])`, { timeout: 15000 });
      expect(await page.evaluate((id) => document.getElementById(id).hidden, box) === Boolean(answer.hidden), `${name}: the box is ${answer.hidden ? 'shown' : 'hidden'}`);
      const text = (await page.evaluate((id) => document.getElementById(id).innerText, inside)).replace(/\s+/g, ' ');
      for (const said of answer.says) expect(text.includes(said), `${name}: no "${said}" in: ${text.slice(0, 1500)}`);
      if (picture && !answer.hidden) await (await page.$(`#${box}`)).screenshot({ path: `${picture}_${name}.png` });
      await page.close();
    }
  } finally {
    await browser.close();
  }
  console.log(failures.length ? failures.join('\n') : 'OK');
  process.exitCode = failures.length ? 1 : 0;
})();
