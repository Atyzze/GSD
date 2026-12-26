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
const decided = (count, settled = []) => Array.from({ length: count }, (_v, at) => ({ sweeps: 250 * 2 ** at, seconds: 2 * (at + 1), settled: settled.includes(at), running: settled.includes(at) ? 1 : 0, why: settled.includes(at) ? 'nothing it is watched for moved any more' : `its energy fell by 0.${at + 10} a node over the last doubling; the share of its moves taken was not steady` }));
const decisions = { rows: decided(9, [7]), needs: 3, next: { sweeps: 128000, then: 256000, running: 0, left_seconds: 600 } };
const engines = { recorded: false, made: [{ engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', changes: 5, seconds: 1 }], now: 'babe draws', rows: [{ engine: 'study', name: 'vector', does: 'makes every move', why: 'every run begins with it', from: 0 }, { engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', why: 'this law has engines of its own', from: 1000 }] };
let run = { contract: 'gsd-run-window-2', job: JOB, law: LAW, name: 'C0 a1a1~a1a1a1a1~a1a1', campaign: '3', spec: { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }], dynamics: { beta: 4, move_mix: { add: 0.5, delete: 0.5, swap: 0 } } }, n: N, start: 'given', seed: 7, state: 'running', status: 'leased', asked_by: 'a press', asked_utc: '2026-12-24T18:00:00Z',
  spent: { before: 600, since: null }, presses: greyed('one run cannot be paused in this build yet'), lowest: -4, saved: null, not_saved: 'nothing of this run is saved yet', graph: null, curves: null, decisions: null, engines: null, videos: { kept: [], films: [] } };
const posted = [], asked = [], became = [];
const answer = (have) => {
  asked.push(have);
  if (!run.graph || !run.graph.place || run.graph.drawn !== have) return run;
  const { place, degrees, edges, ...rest } = run.graph;
  return { ...run, graph: { ...rest, same: true } };
};
const surfaces = { sizes: [{ n: 64, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 9, square: 3 } }, { kind: 'closed', name: 'Klein bottle', starts: { random: 1 } }] }], left: 0 };
let ran = { ran: { ended: { 64: 13 }, under_way: 1 }, surfaces };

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
      if (url.pathname === '/api/focus/seen') { became.push(url.searchParams.get('law')); return json(ran); }
      if (url.pathname === '/api/focus' && route.request().method() === 'POST') { const body = JSON.parse(route.request().postData()); posted.push(body); return json({ ok: true, said: 'asked for', run: { said: 'it is paused' } }); }
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return json({});
      return json({ error: 'not found' }, 404);
    });
    const text = (what) => page.evaluate((where) => (document.querySelector(where) || {}).textContent || '', what);
    const until = (what, wanted) => page.waitForFunction(([where, word]) => ((document.querySelector(where) || {}).textContent || '').includes(word), [what, wanted], { timeout: 15000 }).then(() => true, () => false);
    await page.goto(`http://gsd.test/run/${JOB}`);
    expect(await until('.run-none', 'nothing of this run is saved yet'), 'before anything is saved the page says so');
    expect(await page.evaluate(() => !document.querySelector('#runVideo') && !document.querySelector('#runGraph')), 'and offers no video');
    const top = await page.evaluate(() => { const at = (what) => document.querySelector(what).getBoundingClientRect(), card = at('.law-top .law-badge'); return { said: document.querySelector('.law-top .law-is').getAttribute('aria-label'), wide: card.width, left: card.left - at('#runPage').left, above: at('.run-body').top - card.bottom, beside: at('.run-head').left - card.right, level: Math.abs(at('.run-head').top - card.top), head: document.querySelector('h1').textContent, links: document.querySelectorAll('.run-head a').length }; });
    expect(top.said.startsWith('a1a1~a1a1a1a1~a1a1. degree anchor k=4') && top.wide > 300 && Math.abs(top.left) < 2 && top.above > 0 && top.beside > 0 && top.level < 12, `the card of its law stands at the top left, and what the run is beside it: ${JSON.stringify(top)}`);
    expect(top.head === 'N=64 from random, seed 7' && !top.links && (await page.getAttribute('.law-top [data-badge-hash]', 'href')) === `/law/${LAW}`, `the name of its law is said once, on the card, and leads to its page: ${top.head}`);
    await page.waitForFunction(() => document.querySelector('.run-law [data-badge-end]'), null, { timeout: 15000 }).catch(() => {});
    expect(await page.evaluate(() => [...document.querySelectorAll('.run-law [data-badge-end]')].map((one) => one.dataset.badgeEnd).join()) === 'torus:9,Klein bottle:1' && (await text('.run-law .hash')) === 'a1a1~a1a1a1a1~a1a1' && (await text('.run-law .law-seen')) === 'C090%10%10 runs, N=64', `with the hash of its law, and under it what its runs became: ${await text('.run-law')}`);
    expect((await text('.run-head')).includes('from random, seed 7'), `the start by the name the pages give it: ${await text('.run-head')}`);
    const presses = () => page.evaluate(() => [...document.querySelectorAll('[data-run-press]')].map((b) => `${b.dataset.runPress}${b.disabled ? '!' : ''}`).join(' '));
    expect(await presses() === 'pause! go_on! end!' && (await text('.run-presses')).includes('cannot be paused in this build yet'), `greyed, with the reason: ${await presses()}`);

    run = { ...run, saved: saved(100000, 'one'), not_saved: null, graph: graph(1, 'one', 100000), presses: greyed(null), decisions, engines,
      curves: { sweeps, h: [80, 10, -3, -3.5, -3.7, -3.75], mean_degree: [0, 2, 4, 4.1, 4, 4], largest: [0.1, 0.5, 1, 1, 1, 1], taken: [null, 0.5, 0.1, 0.01, 0.001, null] } };
    expect(await until('.run-facts', '100,000'), 'how far it has come');
    const facts = await text('.run-facts');
    for (const want of ['3 min ago', '0.2500 above the lowest any graph has under this law', 'no closed sheet yet', 'babe draws since sweep 1,000', 'at sweep 64,000: not settled yet, so it went on to twice as many: its energy fell by 0.18 a node over the last doubling', '10 min of computing']) expect(facts.includes(want), `the facts lack "${want}": ${facts}`);
    const coming = await text('#runNext');
    for (const want of ['at sweep 128,000: finish, or go on to 256,000', 'settled at 0 of the 3 in a row it takes']) expect(coming.includes(want), `the way to the next decision lacks "${want}": ${coming}`);
    const lit = () => page.evaluate(() => { const c = document.querySelector('#runGraph'), data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let count = 0; for (let at = 3; at < data.length; at += 4) if (data[at]) count += 1; return count; });
    const first = await lit();
    expect(first > 500, `the graph is drawn: ${first} points`);
    expect(await page.evaluate(() => document.querySelectorAll('[data-run-curve] polyline').length) === 4, 'four curves');
    const outside = await page.evaluate(() => [...document.querySelectorAll('[data-run-curve]')].flatMap((one) => { const box = one.querySelector('svg').getBoundingClientRect(); return [...one.querySelectorAll('polyline')].filter((line) => { const drawn = line.getBoundingClientRect(); return line.hasAttribute('clip-path') || drawn.top < box.top || drawn.bottom > box.bottom; }).map(() => one.dataset.runCurve); }));
    expect(!outside.length && !(await page.$('#runCurves clipPath')), `no curve is cut off anywhere: ${outside}`);
    const heights = await page.evaluate(() => { const line = document.querySelector('[data-run-curve=h] polyline').getAttribute('points').split(' ').map((at) => +at.split(',')[1]); return line; });
    expect(heights.length === 6 && heights[0] === Math.min(...heights) && heights[4] - heights[3] > 8, `the energy's first value stands at the top and its last small steps can still be told apart: ${heights}`);
    const course = await page.evaluate(() => ({ bands: [...document.querySelectorAll('[data-run-engine]')].map((one) => [one.dataset.runEngine, +one.getAttribute('x'), +one.getAttribute('width')]), marks: [...document.querySelectorAll('[data-run-decision]')].map((one) => `${one.dataset.runDecision}${one.classList.contains('run-settled') ? '+' : ''}`), rows: [...document.querySelectorAll('.run-told tbody tr')].map((one) => one.textContent) }));
    expect(course.bands.length === 2 && Math.abs(course.bands[0][1] + course.bands[0][2] - course.bands[1][1]) <= 3, `one engine begins where the other stops: ${JSON.stringify(course.bands)}`);
    expect(course.marks.join() === '250,500,1000,2000,4000,8000,16000,32000+,64000', `every decision from the first on, and which looked settled: ${course.marks}`);
    expect(course.rows.length === 6 && course.rows[0].includes('64,000') && course.rows[0].includes('not settled, on to 128,000') && course.rows[1].includes('settled, on to 64,000') && course.rows[1].includes('1 of the 3 in a row it takes'), `the latest first: ${course.rows.slice(0, 2)}`);
    await page.click('#runMore');
    expect((await page.evaluate(() => [...document.querySelectorAll('.run-told tbody tr')].map((one) => one.textContent))).slice(-1)[0].includes('vector begins'), 'and all of them on a press, down to the engine it began with');
    await page.click('#runMore');
    const mark = await (await page.$('[data-run-decision="500"]')).boundingBox();
    await page.mouse.move(mark.x + mark.width / 2, mark.y + mark.height / 2);
    expect(await until('.run-told tr.chosen', '0.11 a node') && (await text('[data-run-curve="h"]')).includes('at sweep 1,000'), `a decision under the mouse brings its reasons, and the curves at that sweep: ${await text('.run-told tr.chosen')} ${await text('[data-run-curve="h"]')}`);
    await page.mouse.move(5, 5);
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
    const spot = () => page.evaluate(() => { const c = document.querySelector('#runGraph'), data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let left = c.width, right = 0; for (let y = 0; y < c.height; y += 3) for (let x = 0; x < c.width; x += 1) if (data[4 * (y * c.width + x) + 3]) { left = Math.min(left, x); right = Math.max(right, x); } return right - left; });
    const flat = (places) => places.map(([x, y]) => [0.3 * x, y]);
    const broad = await spot();
    run = { ...run, saved: saved(300000, 'three'), graph: { ...graph(5, 'three', 300000), place: flat(ring), kept: 0.97, moves_on: true } };
    await page.waitForFunction(() => document.querySelector('.run-facts').textContent.includes('300,000'), null, { timeout: 15000 });
    const early = await spot(); await page.waitForTimeout(1200); const late = await spot();
    expect(early > late + 40 && late < broad * 0.5, `while most links are still there the nodes move to their new places: ${broad}, ${early}, ${late}`);
    expect((await text('.run-key')).includes('97% of its links were there in the picture before'), await text('.run-key'));
    run = { ...run, saved: saved(200000, 'again'), graph: { ...graph(5, 'again', 200000), kept: 0.01, moves_on: false } };
    await page.waitForFunction(() => document.querySelector('.run-facts').textContent.includes('200,000'), null, { timeout: 15000 });
    expect(Math.abs(await spot() - broad) < 5, 'and another graph is cut to at once');
    expect(asked.includes('one') && await page.evaluate(() => window.GSD_RUN.last.graph.place.length) === N, 'a graph that is there already is not sent again, and stays');
    run = { ...run, saved: saved(400000, 'four') };
    expect(await until('#runDrawnAt', 'as it was at sweep 200,000'), 'while a later graph is being drawn the one before stands, and says of when it is');
    run = { ...run, engines: { recorded: true, told_from: 0, now: 'babe', made: [{ engine: 'study', name: 'vector', does: 'makes every move', sweeps: 1000, changes: 3114, seconds: 0.4, times: 1 }, { engine: 'gsd-babe-moves', name: 'babe', does: 'it weighs', sweeps: 1125, changes: 8, seconds: 2.5, times: 2 }, { engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', sweeps: 97875, changes: 30000, seconds: 61, times: 1 }],
      rows: [['study', 'vector', 0], ['gsd-babe-moves', 'babe', 1000], ['gsd-babe-draws', 'babe draws', 1125], ['gsd-babe-moves', 'babe', 99000]].map(([engine, name, from]) => ({ engine, name, does: 'what it does', why: 'the reason', from })) } };
    expect(await until('#runMade', 'babe: 1,125 sweeps, 8 changes') && (await text('#runMade')).includes('in 2 parts') && !(await text('#runMade')).includes('not kept') && await page.evaluate(() => document.querySelectorAll('[data-run-engine]').length) === 4, `each engine with its sweeps, changes and time, and every switch between them: ${await text('#runMade')}`);

    await page.evaluate(() => { window.video = document.querySelector('.run-videos video'); return window.video.play(); });
    run = { ...run, state: 'paused', presses: { pause: { shown: false, why: null }, go_on: { shown: true, why: null }, end: { shown: true, why: null } } };
    expect(await until('.run-state', 'paused') && await presses() === 'go_on end', `a paused run can go on or end: ${await presses()}`);
    expect(await page.evaluate(() => window.video.isConnected && !window.video.paused), 'its video plays on through a redraw');
    await page.evaluate(() => document.querySelector('[data-run-press="go_on"]').onclick());
    expect(await until('#runSaid', 'it is paused') && JSON.stringify(posted[1]) === JSON.stringify({ do: 'run', job: JOB, press: 'go_on' }), `the press goes with its run, and the answer is shown: ${JSON.stringify(posted)}`);
    run = { ...run, graph: { none: 'its graph is being drawn', sheets: { whole: false, said: 'no closed sheet yet' } } };
    expect(await until('.run-none', 'its graph is being drawn') && await until('.run-facts', 'no closed sheet yet'), 'until the first one is drawn it says so, and names the surface');
    run = { ...run, state: 'over', saved: null, graph: null, curves: null, decisions: { ...decisions, next: null }, ended: { words: 'a closed sheet of squares: a Klein bottle, 8 steps round and 8 long', closed: true, energy: -256, above: 0, there_from: 64000.5, sweeps: 80000 } };
    expect(await until('.run-none', 'this run is over') && await presses() === '' && !(await page.$('#runVideo')), 'a run that is over has nothing left to press');
    const over = await text('.run-facts');
    for (const want of ['a Klein bottle', '-4.0000, the lowest any graph has under this law, there from sweep 64,001']) expect(over.includes(want), `an ended run says what it became: ${over}`);
    expect(await page.evaluate(() => document.querySelectorAll('[data-run-engine]').length === 4 && document.querySelectorAll('[data-run-decision]').length === 9), 'and by which engines and decisions it came there');
    expect(became.length === 2 && became.every((law) => law === LAW), `what was seen of its law is asked when the page opens and when its run is over, not each time the page looks: ${became.length}`);
  } finally {
    await browser.close();
  }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; return; }
  console.log('OK');
})();
