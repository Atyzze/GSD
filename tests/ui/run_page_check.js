const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, videoPath] = process.argv.slice(2);
const LAW = 'a1'.repeat(32), JOB = 'job-1', N = 64;
const ring = Array.from({ length: N }, (_v, at) => [Math.cos(2 * Math.PI * at / N) * 0.8, Math.sin(2 * Math.PI * at / N) * 0.8]);
const graph = (step, drawn, at) => ({ drawn, sweeps: at, same: false, edges: ring.map((_v, at) => [at, (at + step) % N]), place: ring, degrees: ring.map(() => 2), key: [{ degree: 2, nodes: N, colour: '#4dd9bf' }], sheets: { pieces: 1, closed: 0, whole: false, said: 'no closed sheet yet' } });
const saved = (sweeps, name) => ({ at: new Date(Date.now() - 185000).toISOString(), moves: sweeps * N, sweeps, seconds: 300, energy: -240, h: -3.75, above: 0.25, edges: N, mean_degree: 2, graph: name, video: 'v' });
const sweeps = [1, 10, 100, 1000, 10000, 100000.875];
const greyed = (why) => ({ pause: { shown: true, why }, go_on: { shown: false, why }, end: { shown: true, why } });
let run = { contract: 'gsd-run-window-2', job: JOB, law: LAW, name: 'C0 a1a1~a1a1a1a1~a1a1', campaign: '3', n: N, start: 'given', seed: 7, state: 'running', status: 'leased', asked_by: 'a press', asked_utc: '2026-12-24T18:00:00Z',
  spent: { before: 600, since: null }, presses: greyed('one run cannot be paused in this build yet'), lowest: -4, saved: null, not_saved: 'nothing of this run is saved yet', graph: null, curves: null, looks: null, videos: { kept: [], films: [] } };
const posted = [], asked = [];
const answer = (have) => {
  asked.push(have);
  if (!run.graph || run.graph.drawn !== have) return run;
  const { place, degrees, edges, ...rest } = run.graph;
  return { ...run, graph: { ...rest, same: true } };
};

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
    const html = fs.readFileSync(path.join(uiDir, 'run.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1151')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.message || error).slice(0, 200)}`));
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()), json = (body, status = 200) => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
      if (url.hostname !== 'gsd.test') return route.abort();
      const asset = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(asset)) return route.fulfill({ path: asset });
      if (url.pathname.startsWith('/run/')) return route.fulfill({ contentType: 'text/html', body: html });
      if (url.pathname === '/api/focus/film') return route.fulfill({ contentType: 'video/mp4', body: fs.readFileSync(videoPath) });
      if (url.pathname === '/api/focus/run') return url.searchParams.get('job') === JOB ? json(answer(url.searchParams.get('have'))) : json({ error: 'no such run' }, 400);
      if (url.pathname === '/api/focus' && route.request().method() === 'POST') { const body = JSON.parse(route.request().postData()); posted.push(body); return json({ ok: true, said: 'asked for', run: { said: 'it is paused' } }); }
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return json({});
      return json({ error: 'not found' }, 404);
    });
    const text = (what) => page.evaluate((where) => (document.querySelector(where) || {}).textContent || '', what);
    const until = (what, wanted) => page.waitForFunction(([where, word]) => ((document.querySelector(where) || {}).textContent || '').includes(word), [what, wanted], { timeout: 15000 }).then(() => true, () => false);
    await page.goto(`http://gsd.test/run/${JOB}`);
    expect(await until('.run-none', 'nothing of this run is saved yet'), 'before anything is saved the page says so');
    expect(await page.evaluate(() => !document.querySelector('#runVideo') && !document.querySelector('#runGraph')), 'and offers no video');
    expect((await text('.run-head')).includes('from random, seed 7'), `the start by the name the pages give it: ${await text('.run-head')}`);
    const presses = () => page.evaluate(() => [...document.querySelectorAll('[data-run-press]')].map((b) => `${b.dataset.runPress}${b.disabled ? '!' : ''}`).join(' '));
    expect(await presses() === 'pause! go_on! end!' && (await text('.run-presses')).includes('cannot be paused in this build yet'), `greyed, with the reason: ${await presses()}`);

    run = { ...run, saved: saved(100000, 'one'), not_saved: null, graph: graph(1, 'one', 100000), engines: [{ by: 'vector', from: 0, to: 1000, changes: 3114, seconds: 0.4 }, { by: 'babe', from: 1000, to: 1125, changes: 7, seconds: 2 }, { by: 'babe draws', from: 1125, to: 99000, changes: 30000, seconds: 61 }, { by: 'babe', from: 99000, to: 100000, changes: 1, seconds: 0.5 }], presses: greyed(null), looks: { rows: [{ sweeps: 64000, settled: false, still: 'the share of its moves taken went up; its energy went by -9 over the last doubling, 4.2 of its own errors' }], next: 128000, settled_running: 0 },
      curves: { sweeps, h: [80, 10, -3, -3.5, -3.7, -3.75], mean_degree: [0, 2, 4, 4.1, 4, 4], largest: [0.1, 0.5, 1, 1, 1, 1], taken: [null, 0.5, 0.1, 0.01, 0.001, null] } };
    expect(await until('.run-facts', '100,000'), 'how far it has come');
    const facts = await text('.run-facts');
    for (const want of ['3 min ago', '0.2500 above the lowest any graph has under this law', 'no closed sheet yet', 'its energy went by -9 over the last doubling, 4.2 times its own error', 'at sweep 128,000; whether it settles is not known', '10 min of computing']) expect(facts.includes(want), `the facts lack "${want}": ${facts}`);
    const engines = await page.evaluate(() => [...document.querySelectorAll('#runEngines [data-engine]')].map((row) => row.textContent));
    expect(engines.length === 3 && engines[0].startsWith('vector: 1,000 sweeps, 3,114 changes') && engines[1].startsWith('babe: 1,125 sweeps, 8 changes') && engines[1].endsWith('in 2 parts'), `each engine with its sweeps, changes and time: ${engines.join(' | ')}`);
    const strip = await page.evaluate(() => [...document.querySelectorAll('#runEngines rect title')].map((one) => one.textContent));
    expect(strip.length === 4 && strip[2].startsWith('babe draws: sweep 1,125 to 99,000, 30,000 changes'), `and every switch in the strip: ${strip.join(' | ')}`);
    expect(!(await page.$('#runEnginesBefore')), 'told from its first sweep, nothing is missing');
    const lit = () => page.evaluate(() => { const c = document.querySelector('#runGraph'), data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let count = 0; for (let at = 3; at < data.length; at += 4) if (data[at]) count += 1; return count; });
    const first = await lit();
    expect(first > 500, `the graph is drawn: ${first} points`);
    expect(await page.evaluate(() => document.querySelectorAll('[data-run-curve] polyline').length) === 4, 'four curves');
    const named = await page.evaluate(() => document.querySelector('[data-run-curve=taken] svg > text:last-child').textContent);
    expect(named === `0.1% at sweep ${Math.round(sweeps[4]).toLocaleString('en-US')}`, `a curve that ends before the others names its own last value: ${named}`);
    expect((await text('[data-run-curve="h"]')).includes('-3.75 at sweep 100,000'), `each says where it stands: ${await text('[data-run-curve="h"]')}`);
    const box = await (await page.$('[data-run-curve="h"] svg')).boundingBox();
    await page.mouse.move(box.x + box.width * 0.55, box.y + box.height / 2);
    expect(await until('[data-run-curve="mean_degree"]', 'at sweep 1,000') || await until('[data-run-curve="mean_degree"]', 'at sweep 100'), `under the mouse all four say the same earlier sweep: ${await text('[data-run-curve="mean_degree"]')}`);
    await page.mouse.move(5, 5);
    expect(await until('[data-run-curve="h"]', 'at sweep 100,000'), 'and the last again once it is gone');

    await page.evaluate(() => { window.canvas = document.querySelector('#runGraph'); document.querySelector('#runVideo').onclick(); });
    expect(await until('#runSaid', 'asked for') && JSON.stringify(posted[0]) === JSON.stringify({ do: 'film', so_far: JOB }), `one press asks for the video so far: ${JSON.stringify(posted)}`);
    const film = { attempt: 'film-1', status: 'running', n: N, start: 'given', seed: 7, sweep: 100000, left: { phase: 'replay', done: 10, of: 100, share: 0.1, left_seconds: 50 }, waits: null, error: null, its_run_ends_first: false };
    run = { ...run, videos: { kept: [], films: [film] } };
    expect(await until('[data-visualizing]', '10 of 100') && await page.evaluate(() => document.querySelector('#runVideo').disabled), 'it shows how far it is, and is not asked for twice');
    expect(await page.evaluate(() => window.canvas === document.querySelector('#runGraph')) && await lit() === first, 'the graph stands still while nothing new is saved');
    run = { ...run, saved: saved(200000, 'two'), graph: graph(5, 'two', 200000), videos: { kept: [{ file: 'C0_a1a1~a1a1a1a1~a1a1_N64_random_seed7_sweep100000.mp4', n: N, start: 'given', seed: 7, sweep: 100000, bytes: 1, attempt: 'film-1', cover: false }], films: [] } };
    expect(await until('.run-videos', 'so far, to sweep 100,000'), 'the video says how far it goes');
    expect(await until('#runVideo', 'to sweep 200,000') && !(await page.evaluate(() => document.querySelector('#runVideo').disabled)), 'once more is saved a later one can be asked for');
    expect(await page.evaluate(() => window.canvas !== document.querySelector('#runGraph')) && await lit() !== first, 'and the graph is the new one');
    expect(asked.includes('one') && await page.evaluate(() => window.GSD_RUN.last.graph.place.length) === N, 'a graph that is there already is not sent again, and stays');
    run = { ...run, saved: saved(300000, 'three') };
    expect(await until('#runDrawnAt', 'as it was at sweep 200,000'), 'while a later graph is being drawn the one before stands, and says of when it is');
    await page.evaluate(() => { window.video = document.querySelector('.run-videos video'); return window.video.play(); });
    run = { ...run, state: 'paused', presses: { pause: { shown: false, why: null }, go_on: { shown: true, why: null }, end: { shown: true, why: null } } };
    expect(await until('.run-state', 'paused') && await presses() === 'go_on end', `a paused run can go on or end: ${await presses()}`);
    expect(await page.evaluate(() => window.video.isConnected && !window.video.paused), 'its video plays on through a redraw');
    await page.evaluate(() => document.querySelector('[data-run-press="go_on"]').onclick());
    expect(await until('#runSaid', 'it is paused') && JSON.stringify(posted[1]) === JSON.stringify({ do: 'run', job: JOB, press: 'go_on' }), `the press goes with its run, and the answer is shown: ${JSON.stringify(posted)}`);
    run = { ...run, graph: { none: 'its graph is being drawn', sheets: { whole: false, said: 'no closed sheet yet' } } };
    expect(await until('.run-none', 'its graph is being drawn') && await until('.run-facts', 'no closed sheet yet'), 'until the first one is drawn it says so, and names the surface');
    run = { ...run, state: 'over', saved: null, graph: null, curves: null, looks: null, engines: [], ended: { words: 'a closed sheet of squares: a Klein bottle, 8 steps round and 8 long', closed: true, energy: -256, above: 0, there_from: 64000.5, seconds: 60, engines: [{ by: 'sheet', from: 1000, to: 80000, changes: 9, seconds: 2 }] } };
    expect(await until('.run-none', 'this run is over') && await presses() === '' && !(await page.$('#runVideo')), 'a run that is over has nothing left to press');
    const over = await text('.run-facts');
    for (const want of ['a Klein bottle', '-4.0000, the lowest any graph has under this law, there from sweep 64,001', 'sheet: 79,000 sweeps, 9 changes', 'its first 1,000 sweeps were made on a build that did not note this']) expect(over.includes(want), `an ended run says what it became, and by which engines: ${over}`);
  } finally {
    await browser.close();
  }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; return; }
  console.log('OK');
})();
