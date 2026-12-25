const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (err) { if (err.code !== 'MODULE_NOT_FOUND') throw err; }
  }
  return null;
}

const uiDir = process.argv[2], read = (name) => fs.readFileSync(path.join(uiDir, name), 'utf8');
const LAW = { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }, { op: 'a <i>new</i> term', params: {}, coeff: { c0: -1, scale: 'one' } }], dynamics: { beta: 4, locality: 0.4, move_mix: { add: 0.4, delete: 0.4, swap: 0.2 } } };

async function opened(browser, options) {
  const context = await browser.newContext(options), page = await context.newPage();
  await page.setContent(`<html data-theme="dark"><head><style>${read('system.css')}</style></head><body style="padding:140px 0 1600px"><div id="left" style="width:300px"></div><div id="right" style="width:180px;margin-left:auto"></div><p id="away">away</p></body></html>`);
  for (const name of ['term_visual.js', 'law_badge.js']) await page.addScriptTag({ content: read(name) });
  await page.evaluate((law) => { document.querySelector('#left').innerHTML = window.GSD_BADGE.html(law); document.querySelector('#right').innerHTML = window.GSD_BADGE.html(law, { small: true }); }, LAW);
  return page;
}
const told = (page) => page.evaluate(() => { const box = document.querySelector('.law-tip'); if (!box || box.hidden) return null; const at = box.getBoundingClientRect(); return { head: box.firstChild.textContent, text: box.lastChild.textContent, top: at.top, bottom: at.bottom, inside: at.left >= 0 && at.right <= innerWidth && at.top >= 0 && at.bottom <= innerHeight, tags: box.querySelectorAll('i').length }; });

async function main() {
  const playwright = loadPlaywright();
  if (!playwright) { console.log('SKIP playwright is not installed'); return; }
  let browser;
  try { browser = await playwright.chromium.launch(); } catch (err) { console.log(`SKIP no browser: ${String(err.message).split('\n')[0]}`); return; }
  const failures = [], expect = (ok, what) => { if (!ok) failures.push(what); };
  try {
    const page = await opened(browser, { viewport: { width: 720, height: 600 } });
    expect(await told(page) === null, 'nothing is told before a sign is pointed at');
    const count = await page.locator('#left [data-tip]').count() + await page.locator('#right [data-tip]').count();
    expect(count > 40, `every sign can be pointed at: ${count}`);
    for (const side of ['#left', '#right']) for (let at = 0; at < await page.locator(`${side} [data-tip]`).count(); at += 1) {
      const one = page.locator(`${side} [data-tip]`).nth(at), want = await one.getAttribute('data-tip-head');
      await one.hover();
      const got = await told(page);
      if (!got || got.head !== want || !got.inside || got.tags) { failures.push(`pointing at "${want}" tells it at once, inside the window and as text: ${JSON.stringify(got)}`); break; }
    }
    await page.hover('#away');
    expect(await told(page) === null, 'and it goes when the pointer leaves');
    await page.hover('#left [data-badge-where] [data-tip]');
    expect((await told(page)).head === 'Near: 40%', 'the bar above says how many stay near');
    const badge = await page.locator('#left .law-badge').boundingBox(), low = await told(page);
    await page.hover('#left [data-badge-term="degree_anchor"]');
    expect(low.top >= badge.y + badge.height && (await told(page)).bottom <= badge.y + 12, 'what is told of a bar stands under the badge and what is told of a sign over it, so neither covers the rest');
    await page.evaluate(() => window.scrollTo(0, 60));
    await page.waitForFunction(() => document.querySelector('.law-tip').hidden, null, { timeout: 3000 }).catch(() => failures.push('and it does not hang where the badge no longer is'));
    const phone = await opened(browser, { viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true });
    await phone.tap('#left [data-badge-heat]');
    expect(((await told(phone)) || {}).head === 'Temperature: 0.25 (beta 4)', 'on a phone a tap tells it');
    await phone.tap('#away');
    expect(await told(phone) === null, 'and a tap elsewhere puts it away');
  } finally { await browser.close(); }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
}
main().catch((err) => { console.log('FAIL ' + err.stack); process.exitCode = 1; });
