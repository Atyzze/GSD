const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, widthsArg] = process.argv.slice(2);
const WIDTHS = (widthsArg || '1024,1440,1887').split(',').map(Number);

function functionOf(source, name) {
  const start = source.indexOf(`  function ${name}(`);
  if (start < 0) throw new Error(`map.js has no function ${name}`);
  const end = source.indexOf('\n  function ', start + 1);
  return source.slice(start, end < 0 ? undefined : end);
}

function drawn() {
  const source = fs.readFileSync(path.join(uiDir, 'map.js'), 'utf8');
  const SYS = {
    clockLocal: (v) => String(v),
    duration: (s) => { s = Math.round(+s || 0); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
      return h ? `${h}h${String(m).padStart(2, '0')}m${String(s % 60).padStart(2, '0')}s` : `${m}m${s % 60}s`; },
  };
  const esc = (v) => String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const make = new Function('SYS', 'esc', `
    const say = esc, num = (v) => Number(v).toLocaleString('en-US'), dexChangesOpen = false, dexHowOpen = false, mergeTicks = {};
    const mergedText = () => '';
    function mergeTicked() { return []; }
    ${functionOf(source, 'dexLine')}
    ${functionOf(source, 'mergeBlock')}
    return {dexLine, mergeBlock};`);
  const {dexLine, mergeBlock} = make(SYS, esc);
  const now = Date.now() / 1000;
  const dex = {
    path: '/data/projects/GSD/191/main/export/dex_191_2026-12-10T14-38-56Z.tar.zst', utc: '2026-12-10 15:39:05',
    counts: {zones: 316, mapped: 20, not_mapped: 4, parked: 72, one_reading: 220, laws: 514, readings: 5151, here: 4522,
             imported: 629, verified_zones: 36, outcomes: 20, classes: 35},
    kept: {hourly: 24, daily: 7, monthly: 1}, pruned: 1, steps: {own: 413, archive: 8},
    folder: '/data/projects/GSD/191/main/export',
    writing: {step: 'own', index: 1, of: 3, words: "this folder's laws, readings and chains read, and what is read in merged",
              part: 'the runs of 514 laws', parts: {'the rungs of 145 campaigns': 41, 'the laws': 12},
              started: now - 10725, pid: 48213},
    pressing: {parts: ['dex_191_2026-12-10T14-38-56Z', 'dex_190_2026-12-09T07-20-07Z'], started: now - 95},
  };
  return dexLine({dex}) + mergeBlock({dex, imports: {bundles: []}});
}

function inspect() {
  const problems = [];
  const box = (el) => el.getBoundingClientRect();
  for (const row of document.querySelectorAll('.study-live-camp')) {
    const name = (row.id || row.className).slice(0, 60);
    const parts = [...row.children];
    for (const part of parts) {
      if (part.scrollWidth > part.clientWidth + 1) {
        problems.push(`${name}: its ${part.tagName.toLowerCase()} "${part.textContent.trim().slice(0, 30)}" runs past `
                      + `its box (${part.scrollWidth}px of it in ${part.clientWidth}px)`);
      }
    }
    for (let i = 1; i < parts.length; i += 1) {
      const before = box(parts[i - 1]), after = box(parts[i]);
      const sameLine = after.top < before.bottom && after.bottom > before.top;
      if (!sameLine) {
        problems.push(`${name}: its ${parts[i].tagName.toLowerCase()} "${parts[i].textContent.trim().slice(0, 30)}" `
                      + 'falls to a line of its own');
      } else if (after.left < before.right - 1) {
        problems.push(`${name}: its ${parts[i].tagName.toLowerCase()} starts under the part before it`);
      }
    }
  }
  return problems;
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
  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  const html = `<!doctype html><html data-admin="current"><head><meta charset=utf-8><style>${css}</style></head>`
    + `<body><main class=gsd-app-page><section class=panel>${drawn()}</section></main></body></html>`;
  const page = await browser.newPage();
  await page.setContent(html);
  const rows = await page.evaluate(() => document.querySelectorAll('.study-live-camp').length);
  const found = new Map();
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 900 });
    for (const problem of await page.evaluate(inspect)) found.set(problem, (found.get(problem) || []).concat(width));
  }
  await browser.close();
  if (rows < 2) { console.log(`FAIL only ${rows} progress row drawn`); process.exitCode = 1; return; }
  if (!found.size) { console.log(`OK ${rows} progress rows at ${WIDTHS.join(', ')} px`); return; }
  console.log('FAIL');
  for (const [problem, widths] of found) console.log(`${problem} at ${widths.join(', ')} px`);
  process.exitCode = 1;
})();
