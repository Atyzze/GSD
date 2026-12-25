const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (err) { if (err.code !== 'MODULE_NOT_FOUND') throw err; }
  }
  return null;
}

const uiDir = process.argv[2], N = 1024, START = new Date('2026-12-25T15:00:00Z');
const utc = (seconds) => new Date(+START + 1000 * seconds).toISOString().replace(/\.\d+Z$/, 'Z');
const next = { sweeps: 134217728000, then: 268435456000, running: 1, since: { sweeps: 67108864000, seconds: 9600 }, gone_seconds: 6000, left_seconds: 4000, within_seconds: 400, picture: { sweeps: 1, left_seconds: 600, every_seconds: 600, with_the_decision: false } };
const run = (more = {}, then = {}, savedAt = 0) => ({ job: 'j', law: 'a1'.repeat(32), name: 'C0 a1a1~a1a1a1a1~a1a1', campaign: '3', spec: null, n: N, start: 'empty', seed: 5, state: 'running', status: 'leased', asked_by: 'a press', asked_utc: utc(-20000), spent: { before: 0, since: utc(-16000) },
  presses: { pause: { shown: true, why: null }, go_on: { shown: false, why: null }, end: { shown: true, why: null } }, lowest: -4, not_saved: null, graph: { none: 'its graph is being drawn' }, curves: null, engines: null, ended: null, videos: { kept: [], films: [] },
  saved: { at: utc(savedAt), moves: 105416840533 * N, sweeps: 105416840533, seconds: 15600, energy: -3812, h: -3.7227, above: 0.2773, edges: 2048, mean_degree: 4, graph: 'g', video: 'v' },
  decisions: { rows: [{ sweeps: 67108864000, seconds: 9600, settled: false, running: 0, why: 'too little to tell yet' }], needs: 3, next: { ...next, ...then } }, ...more });

async function main() {
  const playwright = loadPlaywright();
  if (!playwright) { console.log('SKIP playwright is not installed'); return; }
  let browser;
  try { browser = await playwright.chromium.launch(); } catch (err) { console.log(`SKIP no browser: ${String(err.message).split('\n')[0]}`); return; }
  const failures = [], expect = (ok, what) => { if (!ok) failures.push(what); };
  const html = fs.readFileSync(path.join(uiDir, 'run.html'), 'utf8').replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1').replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff').replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
  let now = null;
  const opened = async (first) => {
    now = first;
    const page = await (await browser.newContext({ viewport: { width: 1400, height: 900 }, timezoneId: 'Europe/Amsterdam', reducedMotion: 'reduce' })).newPage();
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.stack || error).slice(0, 300)}`));
    await page.clock.install({ time: START });
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()), asset = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(asset)) return route.fulfill({ path: asset });
      if (url.pathname.startsWith('/run/')) return route.fulfill({ contentType: 'text/html', body: html });
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify(url.pathname === '/api/focus/run' ? now : {}) });
    });
    await page.goto('http://gsd.test/run/j');
    await page.waitForSelector('#runPage .run-head');
    return page;
  };
  const read = (page) => page.evaluate(() => { const host = document.querySelector('#runNext'), bar = host.querySelector('.run-bar'), soon = host.querySelector('.run-soon i'); return { said: host.innerText.replace(/\s+/g, ' '), left: (host.querySelector('.run-left') || {}).textContent, share: bar ? +bar.getAttribute('aria-valuenow') : null, wide: bar ? 100 * bar.querySelector('i').getBoundingClientRect().width / bar.clientWidth : null, soon: soon ? parseFloat(soon.style.width) : null, kind: bar && bar.className }; });
  const go = async (page, seconds) => { for (let left = seconds; left > 0; left -= 500) await page.clock.runFor(1000 * Math.min(500, left)); await page.waitForTimeout(120); await page.clock.runFor(1100); };
  try {
    let page = await opened(run()), was = await read(page);
    expect(was.left === '1 h 6 min' && Math.abs(was.share - 60) < 0.2 && Math.abs(was.wide - 60) < 0.5, `it fills by the time it takes: ${JSON.stringify(was)}`);
    for (const want of ['at 17:06', 'give or take 6 min 40 s', '1 h 40 min so far, since the last one at sweep 67,108,864,000', 'settled at 1 of the 3 in a row it takes', 'at sweep 134,217,728,000: finish, or go on to 268,435,456,000', 'one about every 10 min']) expect(was.said.includes(want), `it lacks "${want}": ${was.said}`);
    expect(/Next picture in (10 min|9 min 5\d s) /.test(was.said), `and when the next picture comes: ${was.said}`);
    expect(!(await page.textContent('.run-facts')).includes('next decision'), 'and the table no longer tells it too');
    await go(page, 500);
    was = await read(page);
    expect(Math.abs(was.share - 65) < 0.3 && was.left === '58 min' && was.said.includes('at 17:06') && was.soon > 80 && was.soon < 90, `by itself it goes on, second by second, to the same hour: ${JSON.stringify(was)}`);
    now = run({ saved: { ...now.saved, at: utc(600), graph: 'h' } }, { gone_seconds: 6600, left_seconds: 3900 }, 600);
    await go(page, 120);
    const kept = await read(page);
    expect(kept.share >= was.share && kept.said.includes('at 17:15'), `a slower stretch moves the hour, and the bar waits rather than steps back: ${JSON.stringify([was, kept])}`);
    now = run({ saved: { ...now.saved, at: utc(700), graph: 'i' } }, { since: { sweeps: 134217728000, seconds: 20000 }, sweeps: 268435456000, then: 536870912000, gone_seconds: 0, left_seconds: 9000 }, 700);
    await go(page, 20);
    was = await read(page);
    expect(was.share < 2 && /^2 h (29|30) min$/.test(was.left) && was.said.includes('since the last one at sweep 134,217,728,000'), `after the decision it begins again: ${JSON.stringify(was)}`);
    await page.close();

    page = await opened(run({}, { picture: { sweeps: 1, left_seconds: 40, every_seconds: 40, with_the_decision: false } }));
    for (let at = 40; at <= 160; at += 40) { await go(page, (+START + 1000 * (at + 4) - await page.evaluate(() => Date.now())) / 1000 - 1.1); now = run({ saved: { ...now.saved, at: utc(at), graph: `g${at}` } }, { picture: { sweeps: 1, left_seconds: 40, every_seconds: 40, with_the_decision: false } }, at); }
    await go(page, 8);
    const late = await page.evaluate(() => { const shown = /Next picture in (\d+) s/.exec(document.querySelector('#runNext').innerText.replace(/\s+/g, ' ')); return shown && +shown[1]; });
    const age = await page.evaluate(() => (Date.now() - Date.parse(window.GSD_RUN.last.saved.at)) / 1000);
    expect(late > 40 - age + 3, `a picture reaches the page a little after it was saved, and that is reckoned with: ${late}, ${age}`);
    await page.close();

    for (const [state, words] of [['waiting', 'of computing, once a worker is free'], ['paused', 'of computing, once it goes on']]) {
      page = await opened(run({ state, spent: { before: 15600, since: null } }, {}, -1800)); was = await read(page); await go(page, 60);
      const stood = await read(page);
      expect(was.left === '1 h 6 min' && stood.share === was.share && stood.left === was.left && was.said.includes(words) && was.kind.includes('held') && was.said.includes('The picture stands still till it runs again.') && !/ at \d\d:\d\d/.test(was.said), `${state} it stands, and names no hour: ${JSON.stringify([was, stood])}`);
      await page.close();
    }
    page = await opened(run({ spent: { before: 15600, since: utc(-60) } }, {}, -1800)); was = await read(page);
    expect(was.left === '1 h 5 min', `taken up again it counts from then and not from its save: ${was.left}`); await page.close();
    page = await opened(run({}, {}, -5000)); was = await read(page);
    expect(was.left === 'any moment now' && was.said.includes('16 min later than expected') && was.kind.includes('late') && was.share === 100, `and past its time it says so: ${JSON.stringify(was)}`); await page.close();
    page = await opened(run({}, { left_seconds: null, gone_seconds: undefined, within_seconds: undefined, since: undefined, picture: null })); was = await read(page);
    expect(was.left === 'not known yet' && Math.abs(was.share - 78.5) < 0.2 && !/undefined|NaN|null/.test(was.said), `with nothing to go by it says that: ${JSON.stringify(was)}`); await page.close();
    page = await opened(run({}, { then: null, left_seconds: 90000, picture: { ...next.picture, with_the_decision: true } })); was = await read(page);
    for (const want of ['1 d 1 h', 'at Sat 26 Dec, 17:00', 'it ends there, settled or not', 'The next picture comes with it.']) expect(was.said.includes(want), `over a day it says which, and at its last that it ends: ${was.said}`);
    await page.close();
    page = await opened(run({ state: 'over', saved: null, decisions: { rows: [], needs: 3, next: null }, ended: { words: 'a torus', closed: true, energy: -4096, above: 0, there_from: 5, sweeps: 100 } }));
    expect(await page.evaluate(() => document.querySelector('#runNext').children.length === 0), 'a run that is over has none'); await page.close();
  } finally { await browser.close(); }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
}
main().catch((err) => { console.log('FAIL ' + err.stack); process.exitCode = 1; });
