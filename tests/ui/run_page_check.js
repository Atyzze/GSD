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
const line = (press, first = false, but = null) => ({ press, first, but });
const decided = (count, settled = []) => Array.from({ length: count }, (_v, at) => ({ sweeps: 250 * 2 ** at, seconds: 2 * (at + 1), settled: settled.includes(at), running: settled.includes(at) ? 1 : 0, why: settled.includes(at) ? 'nothing it is watched for moved any more' : `its energy fell by 0.${at + 10} a node over the last doubling; the share of its moves taken was not steady` }));
const decisions = { rows: decided(9, [7]), needs: 3, next: { sweeps: 128000, then: 256000, running: 0, left_seconds: 600 } };
const engines = { recorded: false, made: [{ engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', changes: 5, seconds: 1 }], now: 'babe draws', rows: [{ engine: 'study', name: 'vector', does: 'makes every move', why: 'every run begins with it', from: 0 }, { engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', why: 'this law has engines of its own', from: 1000 }] };
let run = { contract: 'gsd-run-window-3', job: JOB, law: LAW, name: 'C0 a1a1~a1a1a1a1~a1a1', campaign: '3', spec: { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }], dynamics: { beta: 4, move_mix: { add: 0.5, delete: 0.5, swap: 0 } } }, n: N, start: 'given', seed: 7, in_motion: false, state: 'running', status: 'leased', asked_by: 'a press', asked_utc: '2026-12-24T18:00:00Z',
  spent: { before: 600, since: null }, line: line('stop'), lowest: -4, saved: null, not_saved: 'nothing of this run is saved yet', graph: null, curves: null, decisions: null, engines: null, videos: { kept: [], films: [] } };
const posted = [], asked = [], became = [];
const answer = (have) => {
  asked.push(have);
  if (!run.graph || !run.graph.place || run.graph.drawn !== have) return run;
  const { place, degrees, edges, ...rest } = run.graph;
  return { ...run, graph: { ...rest, same: true } };
};
const surfaces = { sizes: [{ n: 64, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 9, square: 3 } }, { kind: 'closed', name: 'Klein bottle', starts: { random: 1 } }] }], left: 0 };
let next = {}, ran = { ran: { ended: { 64: 13 }, under_way: 1 }, surfaces };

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
      if (url.pathname === '/api/focus' && route.request().method() === 'POST') { const body = JSON.parse(route.request().postData()); posted.push(body); if (body.press) run = { ...run, ...next }; return json({ ok: true, said: 'one video cancelled', run: { said: 'it is done' } }); }
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return json({});
      return json({ error: 'not found' }, 404);
    });
    const text = (what) => page.evaluate((where) => (document.querySelector(where) || {}).textContent || '', what);
    const until = (what, wanted) => page.waitForFunction(([where, word]) => ((document.querySelector(where) || {}).textContent || '').includes(word), [what, wanted], { timeout: 15000 }).then(() => true, () => false);
    await page.goto(`http://gsd.test/run/${JOB}`);
    expect(await until('.run-none', 'nothing of this run is saved yet'), 'before anything is saved the page says so');
    expect(await page.evaluate(() => !document.querySelector('#runGraph') && !document.querySelector('#runMotion')), 'and draws nothing');
    const top = await page.evaluate(() => { const at = (what) => document.querySelector(what).getBoundingClientRect(), card = at('.law-top .law-badge'), shown = at('.run-graph'); return { said: document.querySelector('.law-top .law-is').getAttribute('aria-label'), wide: card.width, first: shown.left - at('#runPage').left, right: card.left - shown.right, level: Math.abs(card.top - shown.top), beside: at('.run-head').left - card.right, facts: at('.run-facts').top - card.bottom, under: Math.abs(at('.run-facts').left - card.left), head: document.querySelector('h1').textContent, links: document.querySelectorAll('.run-head a').length }; });
    expect(Math.abs(top.first) < 2 && top.right > 0 && top.right < 40 && top.level < 4, `the graph stands first, at the top left, and the card of its law right of it: ${JSON.stringify(top)}`);
    expect(top.said.startsWith('a1a1~a1a1a1a1~a1a1. degree anchor k=4') && top.wide > 300 && top.beside > 0 && top.facts > 0 && top.under < 4, `what the run is stands beside the card, and its facts under it: ${JSON.stringify(top)}`);
    expect(top.head === 'N=64 from random, seed 7' && !top.links && (await page.getAttribute('.law-top [data-badge-hash]', 'href')) === `/law/${LAW}`, `the name of its law is said once, on the card, and leads to its page: ${top.head}`);
    await page.waitForFunction(() => document.querySelector('.run-law [data-badge-end]'), null, { timeout: 15000 }).catch(() => {});
    expect(await page.evaluate(() => [...document.querySelectorAll('.run-law [data-badge-end]')].map((one) => one.dataset.badgeEnd).join()) === 'torus:9,Klein bottle:1' && (await text('.run-law .hash')) === 'a1a1~a1a1a1a1~a1a1' && (await text('.run-law .law-seen')) === 'C090%10%10 runs, N=64', `with the hash of its law, and under it what its runs became: ${await text('.run-law')}`);
    expect((await text('.run-head')).includes('from random, seed 7'), `the start by the name the pages give it: ${await text('.run-head')}`);
    const buttons = () => page.evaluate(() => [...document.querySelectorAll('#runPage button:not(#runMore):not(.seed-more)')].map((one) => one.textContent).join());
    expect(await buttons() === 'stop', `one button, and none for a video: ${await buttons()}`);

    run = { ...run, saved: saved(100000, 'one'), not_saved: null, graph: graph(1, 'one', 100000), decisions, engines,
      curves: { sweeps, h: [80, 10, -3, -3.5, -3.7, -3.75], mean_degree: [0, 2, 4, 4.1, 4, 4], largest: [0.1, 0.5, 1, 1, 1, 1], taken: [null, 0.5, 0.1, 0.01, 0.001, null], taken_add: [null, 0.4, 0.1, 0, 0.001, null], taken_swap: [null, 0.6, 0.2, 0.03, 0.002, null], taken_delete: [null, 0.5, 0, 0, 0, null] } };
    expect(await until('.run-facts', '100,000'), 'how far it has come');
    const facts = await text('.run-facts');
    for (const want of ['3 min ago', '0.2500 above the lowest any graph has under this law', 'no closed sheet yet', '10 min of computing']) expect(facts.includes(want), `the facts lack "${want}": ${facts}`);
    for (const gone of ['links', 'engine', 'last decision']) expect(!facts.includes(gone), `what the plot and the decisions below say already is not told here too: ${gone}, ${facts}`);
    const coming = await text('#runNext');
    for (const want of ['sweep 128,000: finish, or go on to 256,000', 'since its first move', 'settled at 0 of the 3 in a row it takes']) expect(coming.includes(want), `the way to the next decision lacks "${want}": ${coming}`);
    const placed = await page.evaluate(() => { const at = (what) => document.querySelector(what).getBoundingClientRect(), marks = [...document.querySelectorAll('[data-run-decision]')], box = at('.run-course-box'), bar = at('#runNext .run-bar'), opens = document.querySelector('.run-opens').getBoundingClientRect(); return { inside: bar.left > box.left && bar.right < box.right && bar.bottom < box.bottom, below: bar.top - marks[marks.length - 1].getBoundingClientRect().bottom, opens: [Math.abs(opens.left - bar.left), Math.abs(opens.right - bar.right)], alone: document.querySelectorAll('#runNext').length }; });
    expect(placed.inside && placed.below > 0 && placed.below < 90 && placed.opens.every((off) => off < 3) && placed.alone === 1, `it stands right under the decisions already made, opened up from the last of them to the next: ${JSON.stringify(placed)}`);
    const lit = () => page.evaluate(() => { const c = document.querySelector('#runGraph'), data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let count = 0; for (let at = 3; at < data.length; at += 4) if (data[at]) count += 1; return count; });
    const first = await lit();
    expect(first > 500, `the graph is drawn: ${first} points`);
    const drawn = () => page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#runPlot [data-plot-drawn]')].map((one) => [one.dataset.plotDrawn, [...one.querySelectorAll('polyline')].map((line) => line.getAttribute('points').split(' ').map((at) => at.split(',').map(Number)))])));
    const key = () => page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#runPlot [data-plot-line]')].map((one) => [one.dataset.plotLine, one.querySelector('b').textContent])));
    const plots = await drawn(), size = await page.evaluate(() => { const svg = document.querySelector('#runPlot .motion-line'); return [svg.viewBox.baseVal.width, svg.viewBox.baseVal.height, document.querySelectorAll('#runPage .motion-line').length]; });
    expect(Object.keys(plots).sort().join() === 'add,degree,delete,energy,largest,swap' && size[2] === 1, `one plot has them all, the moves taken by what they do: ${Object.keys(plots)}`);
    expect(Object.values(plots).flat(2).every(([x, y]) => x >= 0 && x <= size[0] && y >= 5 && y <= 147), `no line leaves it: ${JSON.stringify(plots)}`);
    const heights = plots.energy[0].map(([, y]) => y);
    expect(plots.energy.length === 1 && heights.length === 6 && heights[0] === Math.min(...heights) && heights[4] - heights[3] > 6 && heights[5] < 146, `the energy's first value stands at the top, its last small steps can still be told apart, and it is not on the foot, where the lowest is: ${heights}`);
    expect(plots.swap.length === 1 && plots.add[0].length === 2 && plots.delete.length === 0, `a line of moves has a gap where none was taken: ${JSON.stringify([plots.swap, plots.add, plots.delete])}`);
    let shown = await key();
    expect(shown.energy === '\u22123.7500' && shown.degree === '4.000' && shown.largest === '100%' && shown.taken === '0.1%' && shown.swap === '0.2%' && shown.delete === '0%', `each says where it stands, a line that ends before the others by its own last value: ${JSON.stringify(shown)}`);
    const course = await page.evaluate(() => ({ bands: [...document.querySelectorAll('[data-run-engine]')].map((one) => [one.dataset.runEngine, +one.getAttribute('x'), +one.getAttribute('width')]), marks: [...document.querySelectorAll('[data-run-decision]')].map((one) => `${one.dataset.runDecision}${one.classList.contains('run-settled') ? '+' : ''}`), rows: [...document.querySelectorAll('.run-told tbody tr')].map((one) => one.textContent) }));
    expect(course.bands.length === 2 && Math.abs(course.bands[0][1] + course.bands[0][2] - course.bands[1][1]) <= 3, `one engine begins where the other stops: ${JSON.stringify(course.bands)}`);
    expect(course.marks.join() === '250,500,1000,2000,4000,8000,16000,32000+,64000', `every decision from the first on, and which looked settled: ${course.marks}`);
    expect(course.rows.length === 6 && course.rows[0].includes('64,000') && course.rows[0].includes('not settled, on to 128,000') && course.rows[1].includes('settled, on to 64,000') && course.rows[1].includes('1 of the 3 in a row it takes'), `the latest first: ${course.rows.slice(0, 2)}`);
    await page.click('#runMore');
    expect((await page.evaluate(() => [...document.querySelectorAll('.run-told tbody tr')].map((one) => one.textContent))).slice(-1)[0].includes('vector begins'), 'and all of them on a press, down to the engine it began with');
    await page.click('#runMore');
    const mark = await (await page.$('[data-run-decision="500"]')).boundingBox();
    await page.mouse.move(mark.x + mark.width / 2, mark.y + mark.height / 2);
    expect(await until('.run-told tr.chosen', '0.11 a node'), `a decision under the mouse brings its reasons: ${await text('.run-told tr.chosen')}`);
    shown = await key();
    expect(shown.energy === '\u22123.0000' && shown.swap === '20%', `and the plot at that sweep: ${JSON.stringify(shown)}`);
    await page.mouse.move(5, 5);
    const box = await (await page.$('#runPlot .motion-line')).boundingBox();
    await page.mouse.move(box.x + box.width * 0.55, box.y + 60); shown = await key();
    expect(shown.energy === '\u22123.0000' && shown.largest === '100%' && await page.evaluate(() => document.querySelector('.plot-look').getAttribute('visibility')) === 'visible' && await until('.run-told tr.chosen', 'not settled'), `under the mouse every line says the same earlier sweep, and the decisions follow: ${JSON.stringify(shown)}`);
    await page.mouse.move(5, 5); shown = await key();
    expect(shown.energy === '\u22123.7500' && await page.evaluate(() => !document.querySelector('.run-told tr.chosen')), `and the last again once it is gone: ${JSON.stringify(shown)}`);
    expect(await page.evaluate(() => !document.querySelector('#runRise').childElementCount && !document.querySelector('#runPlot .motion-play')), 'a graph too large to be filmed has no window on how its largest piece formed, and nothing to play');

    await page.evaluate(() => { window.canvas = document.querySelector('#runGraph'); });
    const film = { attempt: 'film-1', status: 'running', n: N, start: 'given', seed: 7, sweep: 100000, left: { phase: 'replay', done: 10, of: 100, share: 0.1, left_seconds: 50 }, waits: null, error: null, its_run_ends_first: false };
    run = { ...run, videos: { kept: [], films: [film] } };
    expect(await until('[data-visualizing]', '10 of 100'), 'a video on its way shows how far it is');
    await page.evaluate(() => document.querySelector('[data-film-cancel]').onclick());
    expect(await until('#runSaid', 'one video cancelled') && JSON.stringify(posted[0]) === JSON.stringify({ do: 'film', cancel: 'film-1' }), `and can be cancelled: ${JSON.stringify(posted)}`);
    expect(await page.evaluate(() => window.canvas === document.querySelector('#runGraph')) && await lit() === first, 'the graph stands still while nothing new is saved');
    run = { ...run, saved: saved(200000, 'two'), graph: graph(5, 'two', 200000), videos: { kept: [{ file: 'C0_a1a1~a1a1a1a1~a1a1_N64_random_seed7_sweep100000.mp4', n: N, start: 'given', seed: 7, sweep: 100000, bytes: 1, attempt: 'film-1', cover: false }], films: [] } };
    expect(await until('.run-videos', 'so far, to sweep 100,000'), 'the video says how far it goes');
    expect(await until('.run-facts', '200,000') && await page.evaluate(() => window.canvas !== document.querySelector('#runGraph')) && await lit() !== first, 'and the graph is the new one');
    run = { ...run, saved: saved(300000, 'three'), graph: { ...graph(5, 'three', 300000), kept: 0.97 } };
    expect(await until('.run-key', '97% of its links were there in the picture before'), await text('.run-key'));
    expect(asked.includes('one') && await page.evaluate(() => window.GSD_RUN.last.graph.place.length) === N, 'a graph that is there already is not sent again, and stays');
    run = { ...run, saved: saved(400000, 'four') };
    expect(await until('#runDrawnAt', 'as it was at sweep 300,000'), 'while a later graph is being drawn the one before stands, and says of when it is');
    run = { ...run, engines: { recorded: true, told_from: 0, now: 'babe', made: [{ engine: 'study', name: 'vector', does: 'makes every move', sweeps: 1000, changes: 3114, seconds: 0.4, times: 1 }, { engine: 'gsd-babe-moves', name: 'babe', does: 'it weighs', sweeps: 1125, changes: 8, seconds: 2.5, times: 2 }, { engine: 'gsd-babe-draws', name: 'babe draws', does: 'it draws', sweeps: 97875, changes: 30000, seconds: 61, times: 1 }],
      rows: [['study', 'vector', 0], ['gsd-babe-moves', 'babe', 1000], ['gsd-babe-draws', 'babe draws', 1125], ['gsd-babe-moves', 'babe', 99000]].map(([engine, name, from]) => ({ engine, name, does: 'what it does', why: 'the reason', from })) } };
    expect(await until('#runMade', 'babe: 1,125 sweeps, 8 changes') && (await text('#runMade')).includes('in 2 parts') && !(await text('#runMade')).includes('not kept') && await page.evaluate(() => document.querySelectorAll('[data-run-engine]').length) === 4, `each engine with its sweeps, changes and time, and every switch between them: ${await text('#runMade')}`);

    await page.evaluate(() => { window.video = document.querySelector('.run-videos video'); return window.video.play(); });
    const pressed = async () => { posted.length = 0; await page.evaluate(() => document.querySelector('#runPress').onclick()); return JSON.stringify(posted); }, told = (press) => JSON.stringify([{ do: 'run', job: JOB, press }]);
    expect(await buttons() === 'stop', `a run that runs can be stopped: ${await buttons()}`);
    expect(await page.evaluate(() => { const [state, press] = ['.run-state', '#runPress'].map((where) => document.querySelector(where).getBoundingClientRect()); return press.left > state.right && press.left - state.right < 30 && Math.abs((press.top + press.bottom) - (state.top + state.bottom)) < 16; }), 'the button stands right next to what it is doing');
    next = { state: 'saving', line: line('start') };
    expect(await pressed() === told('stop') && await until('.run-state', 'stopping: it saves where it stands'), `the press goes with its run: ${JSON.stringify(posted)}`);
    run = { ...run, state: 'paused' };
    expect(await until('.run-state', 'stopped') && await buttons() === 'start', `a stopped run can be started, and nothing else: ${await buttons()}`);
    expect(await page.evaluate(() => window.video.isConnected && !window.video.paused), 'its video plays on through a redraw');
    next = { state: 'waiting', line: line('to_the_front') };
    expect(await pressed() === told('start') && await until('.run-state', 'waits for a worker') && await buttons() === 'put to the front', `started, it waits in the queue, and can be put to its front: ${await buttons()}`);
    next = { line: line(null, true) };
    expect(await pressed() === told('to_the_front') && await until('.run-state.first', 'first in line: a worker takes it within seconds') && await buttons() === '', `there, nothing is left to press: ${await buttons()}`);
    run = { ...run, line: line(null, true, 'the campaign it belongs to is paused') };
    expect(await until('.run-state.first', 'first in line, but the campaign it belongs to is paused'), 'or why no worker takes it');
    run = { ...run, graph: { none: 'its graph is being drawn', sheets: { whole: false, said: 'no closed sheet yet' } } };
    expect(await until('.run-none', 'its graph is being drawn') && await until('.run-facts', 'no closed sheet yet'), 'until the first one is drawn it says so, and names the surface');
    run = { ...run, state: 'over', line: line(null), saved: null, graph: null, curves: null, decisions: { ...decisions, next: null }, ended: { words: 'a closed sheet of squares: a Klein bottle, 8 steps round and 8 long', closed: true, energy: -256, above: 0, there_from: 64000.5, sweeps: 80000 } };
    expect(await until('.run-none', 'this run is over') && await buttons() === '', 'a run that is over has nothing left to press');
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
