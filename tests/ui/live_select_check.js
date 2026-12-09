const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir] = process.argv.slice(2);
const SHELL = '<!doctype html><html><head><meta charset="utf-8"></head><body>'
  + '<div id="gsdSystemHeader"></div><div id="liveRegion"></div><div id="wholeRegion"></div>'
  + '<script src="/assets/system.js"></script></body></html>';

function redrawTwice() {
  const S = window.GSD_SYSTEM;
  const live = S.liveHost(document.getElementById('liveRegion'));
  const whole = document.getElementById('wholeRegion');
  const drawn = (id, seconds) => `<div class=fleet-order-row><label>shown <select id=${id}><option value=a>a</option>`
    + `<option value=b selected>b</option></select></label><span class=seconds>${seconds} s</span></div>`;
  live.innerHTML = drawn('livePick', 1);
  whole.innerHTML = drawn('wholePick', 1);
  const pickedLive = document.getElementById('livePick');
  pickedLive.focus();
  live.innerHTML = drawn('livePick', 2);
  const liveKept = document.getElementById('livePick') === pickedLive && document.activeElement === pickedLive;
  const liveRead = live.querySelector('.seconds').textContent;
  const pickedWhole = document.getElementById('wholePick');
  pickedWhole.focus();
  whole.innerHTML = drawn('wholePick', 2);
  const wholeKept = document.getElementById('wholePick') === pickedWhole;
  return { liveKept, liveRead, wholeKept, live: !!live.__gsdLive };
}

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
  const problems = [];
  try {
    const page = await browser.newPage();
    await page.route('**/*', (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: SHELL });
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      return route.fulfill({ status: 404, contentType: 'application/json', body: '{}' });
    });
    await page.goto('http://gsd.test/');
    await page.waitForFunction(() => !!window.GSD_SYSTEM && typeof window.GSD_SYSTEM.liveHost === 'function');
    const found = await page.evaluate(redrawTwice);
    if (!found.live) problems.push('the region was not made live');
    if (!found.liveKept) problems.push('a dropdown in a region patched in place was replaced or lost its focus at the redraw');
    if (found.liveRead !== '2 s') problems.push(`the patched region did not take the new reading: ${found.liveRead}`);
    if (found.wholeKept) problems.push('the control region kept its dropdown, so this check cannot tell the two apart');
  } catch (error) {
    problems.push(`the check itself failed: ${error && error.message}`);
  } finally {
    await browser.close();
  }
  if (!problems.length) { console.log('OK a dropdown in a region patched in place survives the tick; one redrawn whole does not'); return; }
  console.log('FAIL');
  for (const problem of problems) console.log(problem);
  process.exitCode = 1;
})();
