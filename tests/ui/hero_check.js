const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, dumpPath, widthsArg] = process.argv.slice(2);
const WIDTHS = (widthsArg || '1100,1280,1440,1749,1920').split(',').map(Number);
const META = '970 measured candidates 8,900 refused 1,092 at a limit 1 at 1 probe 3 at 2 0 at 3 0 at 4 2 by Einstein '
  + 'include lattice starts';

function measure({ meta }) {
  document.getElementById('landMeta').textContent = meta;
  const land = document.querySelector('.land-panel');
  const wrap = document.querySelector('.canvaswrap');
  const top = document.querySelector('.top100-panel');
  const hero = document.querySelector('.hero');
  const box = (el) => el.getBoundingClientRect();
  return {
    landClipped: land.scrollHeight - land.clientHeight,
    wrapBelowPanel: box(wrap).bottom - (box(land).bottom - parseFloat(getComputedStyle(land).paddingBottom)),
    wrapHeight: box(wrap).height,
    floor: parseFloat(getComputedStyle(wrap).minHeight),
    topHeight: box(top).height,
    heroHeight: box(hero).height,
    filterPanel: !!document.getElementById('filterPanel'),
  };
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
  if (dumpPath && !fs.existsSync(dumpPath)) { console.log('FAIL the smoke wrote no layout dump'); process.exitCode = 1; await browser.close(); return; }
  const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8')
    .replace(/__GSD_BUILD_NUMBER__/g, '0').replace(/__GSD_HOME_HREF__/g, '/').replace(/<script[\s\S]*?<\/script>/g, '');
  const page = await browser.newPage();
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.hostname !== 'gsd.test') return route.abort();
    if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: shell });
    const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
    if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
    return route.abort();
  });
  await page.goto('http://gsd.test/');
  const problems = [];
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 1000 });
    {
      const m = await page.evaluate(measure, { meta: META });
      const where = `the hero at ${width}px`;
      if (m.filterPanel) problems.push(`${where}: Which laws is drawn under the hero (1008 took it out)`);
      if (m.landClipped > 1) problems.push(`${where}: the landscape's panel cuts off ${m.landClipped}px of its plot`);
      if (m.wrapBelowPanel > 1) problems.push(`${where}: the plot ends ${m.wrapBelowPanel}px below its panel`);
      if (m.wrapHeight + 1 < m.floor) problems.push(`${where}: the plot is ${m.wrapHeight}px, under its ${m.floor}px floor`);
      if (width <= 1250) continue;
      if (Math.abs(m.topHeight - m.heroHeight) > 1) problems.push(`${where}: the Top 100 is ${m.topHeight}px in a ${m.heroHeight}px row`);
    }
  }
  await browser.close();
  if (!problems.length) { console.log(`OK the landscape holds its plot beside the Top 100 at ${WIDTHS.join(', ')} px`); return; }
  console.log('FAIL');
  for (const problem of problems) console.log(problem);
  process.exitCode = 1;
})();
