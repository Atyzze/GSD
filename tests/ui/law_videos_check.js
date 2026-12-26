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
const LAW = 'a1'.repeat(32), SHORT = 'a1a1~a1a1a1a1~a1a1';
const file = (n, start, seed, sweep) => `C0_${SHORT}_N${n}_${start}_seed${seed}${sweep ? `_sweep${sweep}` : ''}.mp4`;
const kept = (n, start, seed, sweep = null) => ({ file: file(n, start, seed, sweep), n, start, seed, sweep, bytes: 1000, attempt: null, cover: false, end_said: null });
const seed = (n, start, number, more) => ({ n, start, seed: number, job: null, settled: true, status: null, attempt: null, failed: null, refused: null, made: false, ...more });
const surfaces = { said: 'what the last graph of each ended run is', left: 0, sizes: [{ n: 64, ended: 9, closed: 7, kinds: [{ kind: 'closed', name: 'torus', runs: 6, betti: [1, 2, 1], starts: { empty: 6 }, sizes: {} }, { kind: 'none', name: 'no closed sheet', runs: 2, betti: null, starts: { given: 2 }, sizes: {} }] }] };
const state = { slow: 0, more: {}, surfaces, stamp: 'one', posted: [], films: { contract: 'gsd-films-7', video: 'video', owed: 2, films: [], kept: [kept(64, 'empty', 1), kept(64, 'square', 1), kept(256, 'empty', 1, 9000)],
  seeds: [seed(64, 'empty', 1, { made: true }), seed(64, 'square', 1, { made: true }), seed(64, 'square', 2), seed(256, 'empty', 1, { settled: false, job: 'j' })] } };
const making = { attempt: 'film-a1-square-n64-s2', status: 'running', start: 'square', n: 64, seed: 2, left: { phase: 'layout', done: 30, of: 100, share: 0.3, left_seconds: 40 } };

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
    const html = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1150')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const sent = [];
    let busy = 1;
    const page = await browser.newPage({ viewport: { width: 1280, height: 1400 } });
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.message || error).slice(0, 200)}`));
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()), json = (body, status = 200) => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
      if (url.hostname !== 'gsd.test') return route.abort();
      const asset = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(asset)) return route.fulfill({ path: asset });
      if (url.pathname.startsWith('/law/')) return route.fulfill({ contentType: 'text/html', body: html });
      if (url.pathname === '/api/focus/film') { if (url.searchParams.get('file') === file(64, 'square', 1) && busy > 0) { busy -= 1; return json({ error: 'busy: 4 large answers are already being sent; ask again shortly', retryable: true }, 503); } sent.push(url.searchParams.get('file')); return route.fulfill({ contentType: 'video/mp4', body: fs.readFileSync(videoPath) }); }
      if (url.pathname.startsWith('/candidate-data/')) { await new Promise((done) => setTimeout(done, state.slow)); return json({ stamp: state.stamp, campaign_id: '1', campaign: { campaign_id: '1' }, rungs: [], candidate: { candidate_id: LAW, campaign_id: '1', ensemble_code: 'G-1', state: 'new', law: 'a law', spec: { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }], dynamics: { beta: 8, locality: 0.5, move_mix: { add: 0.33, delete: 0.33, swap: 0.34 } } } }, identity: { law_hash: LAW, function_hash: 'e27e410b', same_law_in: [], same_function: [] } }); }
      if (url.pathname === '/api/focus/law') return json({ law: LAW, focus: true, stamp: state.stamp, films: state.films, surfaces: state.surfaces, crafted: { from: LAW, changed: ['beta 4 to 8'], made_utc: '2026-12-25T19:54:00Z' }, ...state.more });
      if (url.pathname === '/api/focus/law-now') return json({ law: LAW, stamp: state.stamp, films: state.films.films });
      if (url.pathname === '/api/focus' && route.request().method() === 'POST') { state.posted.push(JSON.parse(route.request().postData())); return json({ ok: true, said: '1 video asked for' }); }
      if (url.pathname === '/api/focus/dex-law') return json({ law: LAW, sources: [] });
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return json({});
      return json({ error: 'not found' }, 404);
    });
    await page.goto(`http://gsd.test/law/${LAW}`);
    await page.waitForSelector('#lawVideos', { timeout: 15000 });
    const plays = () => page.evaluate(() => [...document.querySelectorAll('#lawVideos video')].map((v) => !v.paused));
    const until = (count) => page.waitForFunction((many) => { const found = [...document.querySelectorAll('#lawVideos video')]; return found.length === many && found.every((v) => !v.paused && v.readyState >= 3); }, count, { timeout: 15000 }).then(() => true, () => false);
    const places = () => page.evaluate(() => { const at = (what) => { const found = document.querySelector(what); if (!found) return null; const { top, bottom, left, right } = found.getBoundingClientRect(); return { top, bottom, left, right }; }; return { card: at('.law-top .law-badge'), became: at('#lawSurfaces'), also: at('.law-class-card'), videos: at('#lawVideos'), controls: at('#lawControls'), beside: document.querySelector('.law-beside').innerText, all: document.querySelectorAll('#lawSurfaces').length }; });
    let where = await places();
    expect(where.card && where.became && where.became.left > where.card.right && Math.abs(where.became.top - where.card.top) < 6 && where.all === 1, `what its runs closed to stands right of the card, from its top: ${JSON.stringify(where)}`);
    expect(/6 tori\s+Betti 1 2 1/.test(where.beside) && !/customize|copy|save|function|score|class|hand-crafted/.test(where.beside), `and nothing else does: ${where.beside}`);
    expect(!where.also && where.card.bottom < where.videos.top && where.videos.top < where.controls.top, `the card, the videos, the controls, from top to bottom, with no empty box between them: ${JSON.stringify(where)}`);
    Object.assign(state, { slow: 600, more: { retired: { why: 'it was read whole' } }, stamp: 'retired', surfaces: { ...surfaces, sizes: [{ ...surfaces.sizes[0], ended: 10 }] } });
    expect(await page.waitForFunction(() => /7 of 10 ended/.test((document.querySelector('#lawSurfaces') || {}).textContent || '') && document.querySelector('.law-class-card #lawRetired button'), null, { timeout: 15000 }).then(() => true, () => false), 'both go on with the law, and a law that is kept as a record only still says so, with its press');
    expect(await page.waitForFunction(() => window.GSD_LAW_LIVE.patched > 0, null, { timeout: 15000 }).then(() => true, () => false), 'the whole page is drawn again after them, its law sent late');
    state.slow = 0; where = await places(); expect(where.all === 1 && where.became && where.also.top > where.card.bottom && where.also.bottom < where.videos.top, `between the card and the videos: ${JSON.stringify(where)}`);
    expect(await page.evaluate(() => document.querySelectorAll('#lawVideos .videos-size').length) === 2, 'one part for each size');
    await page.click('#videosPlay');
    expect(await until(3), `one press plays every video of the law, of every size, also the one the server was too busy to send at first: ${await plays()}`);
    expect((await page.textContent('#videosPlay')).includes('pause'), 'while they play the press says pause');
    expect([file(64, 'empty', 1), file(64, 'square', 1), file(256, 'empty', 1, 9000)].every((name) => sent.includes(name)) && !sent.includes(null), `each is played from its own file: ${sent}`);
    await page.evaluate(() => { window.held = [...document.querySelectorAll('#lawVideos video')]; });

    state.films.films = [making]; Object.assign(state.films.seeds[2], { status: 'running', attempt: making.attempt }); state.stamp = 'two';
    await page.waitForSelector('[data-visualizing]', { timeout: 15000 });
    expect((await page.textContent('[data-visualizing]')).includes('30 of 100'), 'the one being made says how far it is');
    state.films.films = [{ ...making, left: { ...making.left, done: 77, share: 0.77 } }];
    await page.waitForFunction(() => (document.querySelector('[data-visualizing]') || {}).textContent.includes('77 of 100'), null, { timeout: 15000 }).catch(() => failures.push('how far it is does not move'));
    expect(await page.evaluate(() => window.held.every((v) => v.isConnected && !v.paused)), 'the videos play on through every redraw of the page');
    state.films.films = []; Object.assign(state.films.seeds[2], { status: null, attempt: null, made: true }); state.films.kept.splice(2, 0, kept(64, 'square', 2)); state.stamp = 'three';
    expect(await until(4), `the one just made joins those that play: ${await plays()}`);

    await page.click('#videosPlay');
    await page.waitForTimeout(400);
    expect((await plays()).every((on) => !on), `a second press stops them all: ${await plays()}`);
    await page.evaluate(() => document.querySelectorAll('#lawVideos video')[1].play());
    expect(await until(4), `play on one plays them all: ${await plays()}`);
    const sizes = () => page.evaluate(() => [...document.querySelectorAll('[data-videos-n]')].map((one) => `${one.dataset.videosN}:${one.querySelectorAll('video').length}:${one.querySelectorAll('.videos-none-start').length}`).join(' '));
    expect(await sizes() === '64:3:0 256:1:1', `each size has its own videos and seeds: ${await sizes()}`);
    await page.click('[data-videos-size-fold="64"]');
    expect(await sizes() === '64:0:0 256:1:1', `one size folds and the other stays as it was: ${await sizes()}`);
    await page.reload();
    await page.waitForSelector('[data-videos-size-fold="64"]', { timeout: 15000 });
    expect(await sizes() === '64:0:0 256:1:1' && await page.getAttribute('[data-videos-size-fold="64"]', 'aria-expanded') === 'false', `the page remembers which sizes are folded: ${await sizes()}`);
    await page.click('[data-videos-size-fold="64"]');
    expect(await sizes() === '64:3:0 256:1:1', `and opens it again: ${await sizes()}`);
    const whole = JSON.parse(JSON.stringify(state.films));
    state.films.seeds = [...whole.seeds, ...['empty', 'given', 'square'].flatMap((start) => [7, 8].map((number) => seed(64, start, number)))]; state.stamp = 'four';
    const said = () => page.evaluate(() => [...document.querySelectorAll('[data-videos-n="64"] [data-videos-press]')].map((one) => one.textContent.trim()).join('|'));
    const says = (words) => page.waitForFunction((wanted) => [...document.querySelectorAll('[data-videos-n="64"] [data-videos-press]')].map((one) => one.textContent.trim()).join('|') === wanted, words, { timeout: 15000 }).then(() => true, () => false);
    expect(await says('\u25b7 1 for each|\u25b7 all 6'), `one for each stands before all: ${await said()}`);
    expect(await page.evaluate(() => [...document.querySelectorAll('[data-videos-n="64"] .videos-none-start')].map((one) => one.dataset.start).join()) === 'empty,given,square', 'a line for each start, empty first');
    const tops_ = await page.evaluate(() => [...document.querySelectorAll('[data-videos-n="64"] .videos-none-start')].map((one) => one.getBoundingClientRect()).map((box) => [box.top, box.height]));
    expect(tops_[1][0] >= tops_[0][0] + tops_[0][1] && tops_[2][0] >= tops_[1][0] + tops_[1][1], `one under the other: ${JSON.stringify(tops_)}`);
    await page.evaluate(() => document.querySelector('[data-videos-press="each:64"]').onclick());
    state.films.seeds.filter((one) => one.n === 64 && !one.made && one.start === 'given' && one.seed === 7).forEach((one) => Object.assign(one, { status: 'submitted', attempt: 'g7' })); state.films.films = [{ attempt: 'g7', status: 'submitted', start: 'given', n: 64, seed: 7 }]; state.stamp = 'five';
    expect(await says('\u25b7 all 5|\u00d7 cancel all 1'), `with a video for each start on its way, all the others can be asked for, and those let go: ${await said()}`);
    await page.evaluate(() => document.querySelector('[data-videos-press="all:64"]').onclick());
    state.films.seeds.filter((one) => one.n === 64 && !one.made).forEach((one) => { Object.assign(one, { status: 'submitted', attempt: `${one.start}${one.seed}` }); }); state.films.films = state.films.seeds.filter((one) => one.status).map((one) => ({ attempt: one.attempt, status: 'submitted', start: one.start, n: one.n, seed: one.seed })); state.stamp = 'six';
    expect(await says('\u00d7 cancel all 6'), `once all are asked for, the press lets them all go: ${await said()}`);
    await page.evaluate(() => document.querySelector('[data-videos-press="stop:64"]').onclick());
    await page.waitForTimeout(300);
    expect(JSON.stringify(state.posted) === JSON.stringify([{ do: 'film', every_seed: true, each: true, law: LAW, n: 64 }, { do: 'film', every_seed: true, law: LAW, n: 64 }, { do: 'film', cancel: true, law: LAW, n: 64 }]), `each asks for its own size: ${JSON.stringify(state.posted)}`);
    state.films = whole; state.posted.length = 0; state.stamp = 'seven';
    expect(await says(''), `and nothing is left to press at that size: ${await said()}`);
    await page.click('#videosFold');
    expect(await page.evaluate(() => document.querySelectorAll('#lawVideos video').length) === 0, 'folded, the box is its first line');
    await page.reload();
    await page.waitForSelector('#lawVideos', { timeout: 15000 });
    expect(await page.getAttribute('#videosFold', 'aria-expanded') === 'false', 'the page remembers it folded');

    expect(await page.textContent('[data-videos-press="all"]') === 'generate for all seeds (1)', `one seed is left without a video: ${await page.textContent('[data-videos-press="all"]')}`);
    Object.assign(state.films.seeds[3], { status: 'submitted', attempt: 'film-a1-empty-n256-s1' }); state.films.films = [{ attempt: 'film-a1-empty-n256-s1', status: 'submitted', start: 'empty', n: 256, seed: 1, its_run_ends_first: true }];
    await page.evaluate(() => document.querySelector('[data-videos-press="all"]').onclick());
    await page.waitForFunction(() => document.querySelector('[data-videos-press="all"]').disabled, null, { timeout: 15000 }).catch(() => failures.push('with every seed asked for the press is still there to press'));
    expect(JSON.stringify(state.posted) === JSON.stringify([{ do: 'film', every_seed: true, law: LAW }]), `one press, one question: ${JSON.stringify(state.posted)}`);
  } finally {
    await browser.close();
  }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; return; }
  console.log('OK');
})();
