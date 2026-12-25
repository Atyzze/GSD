const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, dumpPath] = process.argv.slice(2);
const MINUTES = Number(process.env.GSD_LIVE_MINUTES || 10);
const TICK_MS = 1000;

const copy = (x) => JSON.parse(JSON.stringify(x));
const tagOf = (body) => '"' + crypto.createHash('sha256').update(body).digest('hex').slice(0, 24) + '"';

function dexLaw(id) {
  const row = (n, d) => ({ n, seeds: 3, chains: 24, starts: ['empty', 'given', 'square'], summary: true, refusals: {},
    d_s: d, d_s_se: 0.01, d_V: d + 0.02, d_B: null, d_w: 2.1, mean_degree: 4.0, connected_fraction: 1, two_core_fraction: 0.9,
    ...(n <= 4096 ? { per_start: { empty: { d_s: [d, 0.01], mean_degree: [4.0, 0.01] },
                                   given: { d_s: [d + 0.5, 0.02], d_V: [d + 0.6, 0.02], mean_degree: [5.0, 0.01], giant_fraction: [1, 0] },
                                   square: { d_s: [2.0, 0.01], mean_degree: [4.0, 0.0] } } } : {}) });
  return { contract: 'gsd-dex-law-2', law: id, dex: { name: 'dex_184_2026-12-02T08-09-16Z', made_utc: '2026-12-02T08:09:16Z' },
    zone: 9, role: 'member', central: false, codes: ['S182-C5-7d3517ab'], class: 'keeps bcc', status: 'mapped',
    readings: 9, imported: 9, here: 0, to_n: 1048576, starts_to_n: 4096,
    sources: [{ here: false, source: "study 182's folder", campaign_id: '5', study: '182', via: 'dex_183_2026-12-02T03-08-54Z',
                to_n: 1048576, rows: [64, 256, 1024, 4096, 16384, 65536, 262144, 1048576].map((n, i) => row(n, 2 + i / 100)) },
              { here: false, source: "study 181's folder", campaign_id: '8', study: '181', via: 'dex_183_2026-12-02T03-08-54Z',
                to_n: 64, rows: [row(64, 1.9)] }] };
}

function answersAt(dump, minute) {
  const data = copy(dump.data), structure = copy(dump.structure), place = copy(dump.place);
  if (minute >= 3 && minute < 6) {
    data.active_work = { count: 1, simulation: [{ n: 65536, seed: 0, status: 'leased', stage: 'chunk 4' }], analysis: [] };
  }
  if (minute >= 6) {
    data.rungs[0].summary.mean_degree = { mean: 4.5, se: 0.01, seeds: 3 };
    structure.what_happened = { rung: 4096, clauses: [{ topic: 'how the seeds ended', text: 'a seed ran again at minute six' }] };
  }
  place.runs.sizes[1].seeds[0].seconds = 320 + 60 * minute;
  return { data, structure, place };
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
  const failures = [];
  const expect = (ok, what) => { if (!ok) failures.push(what); };
  try {
    const dump = JSON.parse(fs.readFileSync(dumpPath, 'utf8'));
    const id = dump.id;
    const html = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '930')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const served = { minute: 0, pending: 0, unchanged: 0, full: 0, byKind: {} };
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error.message || error)));
    await page.clock.install({ time: new Date('2026-12-02T10:00:00Z') });
    await page.route('**/*', async (route) => {
      const request = route.request();
      const url = new URL(request.url());
      if (url.hostname !== 'gsd.test') return route.abort();
      if (url.pathname === '/candidate') return route.fulfill({ contentType: 'text/html', body: html });
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      const now = answersAt(dump, served.minute);
      let body = null, kind = null;
      if (url.pathname.startsWith('/candidate-data/')) { body = now.data; kind = 'law'; }
      else if (url.pathname.startsWith('/structure-data/')) { body = now.structure; kind = 'structure'; }
      else if (url.pathname.startsWith('/curves-data/')) { body = dump.curves[url.pathname.split('/').pop()] || null; kind = 'curves'; }
      else if (url.pathname === '/api/focus/law') { body = now.place; kind = 'place'; }
      else if (url.pathname === '/api/focus/law-now') { body = { contract: 'gsd-law-now-1', law: id, stamp: served.minute < 3 ? 'one' : served.minute < 6 ? 'two' : 'three', films: [] }; kind = 'now'; }
      else if (url.pathname === '/api/focus/dex-law') { body = dexLaw(url.searchParams.get('law')); kind = 'dex'; }
      else if (url.pathname === '/api/focus/top') { body = { focus: true, pushed: [] }; kind = 'top'; }
      else if (url.pathname === '/api/events') return route.abort();
      else if (url.pathname.startsWith('/api/')) { body = {}; kind = 'other'; }
      if (body === null) return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"not found"}' });
      const text = JSON.stringify(body), tag = tagOf(text);
      served.byKind[kind] = (served.byKind[kind] || 0) + 1;
      if (request.headers()['if-none-match'] === tag) {
        served.unchanged += 1;
        return route.fulfill({ status: 304, headers: { ETag: tag } });
      }
      served.full += 1;
      return route.fulfill({ status: 200, contentType: 'application/json', headers: { ETag: tag }, body: text });
    });
    await page.goto(`http://gsd.test/candidate?candidate=${id}&campaign=1`);
    await page.waitForFunction(() => window.GSD_LAW_LIVE && window.GSD_LAW_LIVE.rootBuilt === 1
      && document.querySelector('.two-chains .tc-chart') && document.querySelector('#lawDex .dex-law-table'), null, { timeout: 30000 });
    const settle = async () => {
      for (let i = 0; i < 200; i += 1) {
        await new Promise((r) => setTimeout(r, 15));
        const busy = await page.evaluate(() => (window.GSD_SYSTEM.boxes().some((b) => b.busy)));
        if (!busy) return;
      }
    };
    await settle();
    const height = await page.evaluate(() => document.documentElement.scrollHeight);
    expect(height > 2400, `the page is long enough to scroll: ${height}`);
    const y0 = Math.min(1800, height - 900);
    await page.evaluate((y) => {
      window.__app = document.getElementById('app');
      window.__plot = document.querySelector('.two-chains .tc-chart');
      window.scrollTo(0, y);
    }, y0);
    const at0 = await page.evaluate(() => window.scrollY);
    const ticks = Math.round(MINUTES * 60000 / TICK_MS);
    let plotKeptThroughLawChange = null;
    for (let i = 0; i < ticks; i += 1) {
      served.minute = Math.floor((i * TICK_MS) / 60000);
      await page.clock.runFor(await page.evaluate((tick) => {
        const law = window.GSD_SYSTEM.boxes().find((b) => b.key.startsWith('law:'));
        return (law.phase - (Date.now() % tick) + tick) % tick + 5 || tick;
      }, TICK_MS));
      await settle();
      if (served.minute === 5 && plotKeptThroughLawChange === null) {
        plotKeptThroughLawChange = await page.evaluate(() => window.__plot === document.querySelector('.two-chains .tc-chart'));
      }
    }
    const end = await page.evaluate(() => ({
      live: Object.assign({}, window.GSD_LAW_LIVE), sameRoot: window.__app === document.getElementById('app'),
      y: window.scrollY, text: document.getElementById('app').textContent,
      activeNow: !!document.querySelector('#app') && document.getElementById('app').textContent.includes('1 queued/running operations'),
      plotSame: window.__plot === document.querySelector('.two-chains .tc-chart'),
      dexRows: document.querySelectorAll('#lawDex .dex-law-table tbody tr').length,
      dexLines: document.querySelectorAll('.two-chains polyline.dex-line').length,
      ownLines: document.querySelectorAll('.two-chains polyline.tc-here').length,
      dexFold: !!document.querySelector('details#lawDex.law-dex-fold'),
      dexTab: [...document.querySelectorAll('button, a')].filter((b) => (b.textContent || '').trim() === 'in the dex').length,
      place: (document.getElementById('candidatePlace') || {}).textContent || '' }));
    expect(end.live.rootBuilt === 1, `the root was built ${end.live.rootBuilt} times in ${MINUTES} minutes`);
    expect(end.sameRoot, 'the page root is the element the page was opened with');
    expect(Math.abs(end.y - at0) <= 1, `the scroll moved from ${at0} to ${end.y}`);
    const least = ticks - 12;
    expect(end.live.looks >= least, `the page asked for its law's stamp ${end.live.looks} times in ${ticks} seconds`);
    expect(end.live.ticks === 2 && served.byKind.law <= 6 && served.byKind.place <= 4,
      `1122: the law itself is read again only when its stamp moved, twice in ${MINUTES} minutes: ${end.live.ticks} times, ${JSON.stringify(served.byKind)}`);
    expect(end.live.patched >= 2 && end.live.patched <= 6, `the page was patched ${end.live.patched} times for 2 changes of its law`);
    expect(served.unchanged >= least, `${served.unchanged} answers were "unchanged" with no body`);
    expect(plotKeptThroughLawChange === true, 'a plot whose data did not change is the same element after its law changed');
    expect(!end.plotSame, 'a plot whose data changed was drawn again');
    expect(end.text.includes('a seed ran again at minute six'), 'the structure read at minute six is on the page');
    expect(!end.activeNow, 'the work that ended at minute six is gone from the page');
    expect(end.dexRows === 9 && end.dexFold, `1081: the law's 9 imported readings are folded under the chains: ${end.dexRows}`);
    expect(end.dexLines > 0 && end.ownLines > 0 && end.dexTab === 0,
      `1081: the dex's readings not run here are dotted lines among the chains' own solid ones, and no tab holds them: ${end.dexLines} dotted, ${end.ownLines} solid, ${end.dexTab} tab`);
    expect(end.place.includes('pushed') || end.place.includes('push'), 'the place box is still drawn');
    expect(errors.length === 0, `the page threw: ${errors.slice(0, 3).join(' | ')}`);
    const [file] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }),
      page.evaluate(() => [...document.querySelectorAll('.header-controls button')].find((b) => b.textContent === 'save JSON').click())]);
    const saved = fs.readFileSync(await file.path(), 'utf8');
    expect(saved === dump.data.law_file && saved.includes('1880543889445856165') && saved.includes('4.0'), `the file holds the law as the server wrote it, no number rounded by the browser: ${saved.slice(0, 200)}`);
    const shown = await page.evaluate(() => document.querySelector('.hdr h1 .ensemble-code').textContent);
    expect(shown === `C0 ${id.slice(0, 4)}~${id.slice(28, 36)}~${id.slice(-4)}` && file.suggestedFilename() === `${shown.slice(3)}.json`, `the law's file is named as the page names the law, without its class: ${file.suggestedFilename()} of ${shown}`);
    const [whole] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }),
      page.evaluate(() => document.getElementById('lawHistory').click())]);
    expect(whole.url() === `http://gsd.test/api/campaign/1/candidate/${id}?file=history` && whole.suggestedFilename() === file.suggestedFilename().replace('.json', '_with_history.json'),
      `the history is a file of its own, asked of the server when it is wanted: ${whole.suggestedFilename()} from ${whole.url()}`);
    const inks = await page.evaluate(() => {
      const fill = (state) => { const el = document.querySelector(`.push-seed-${state} .push-seed-fill`); return el ? getComputedStyle(el).backgroundColor : null; };
      const swatch = document.createElement('span');
      document.body.append(swatch);
      const ink = (name) => { swatch.style.color = `var(${name})`; return getComputedStyle(swatch).color; };
      const out = { running: fill('running'), probing: fill('probing'), evolve: ink('--evolve'), probe: ink('--probe') };
      swatch.remove();
      return out;
    });
    expect(inks.running && inks.running === inks.evolve, `954: a seed evolving is drawn in the evolving blue: ${JSON.stringify(inks)}`);
    expect(inks.probing && inks.probing === inks.probe && inks.probe !== inks.evolve, `954: a seed probed is drawn in the probing green: ${JSON.stringify(inks)}`);

    const asked = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await asked.route('**/*', (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      if (url.pathname === '/candidate') return route.fulfill({ contentType: 'text/html', body: html });
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      if (url.pathname.startsWith('/candidate-data/')) return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"unknown candidate"}' });
      if (url.pathname === '/api/focus/dex-law') return route.fulfill({ contentType: 'application/json', body: JSON.stringify(dexLaw(url.searchParams.get('law'))) });
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return route.fulfill({ contentType: 'application/json', body: '{}' });
      return route.abort();
    });
    const never = '7d3517ab'.padEnd(64, '0');
    await asked.goto(`http://gsd.test/candidate?candidate=${never}&campaign=8&dex=1048576`);
    await asked.waitForFunction(() => document.querySelector('#lawDex .dex-law-table'), null, { timeout: 30000 });
    const opened = await asked.evaluate(() => {
      const row = document.querySelector('tr.dex-asked');
      const r = row && row.getBoundingClientRect();
      return { rows: document.querySelectorAll('#lawDex .dex-law-table tbody tr').length, asked: row ? row.getAttribute('data-dex-n') : null,
               inView: !!r && r.top >= 0 && r.bottom <= window.innerHeight, said: (document.querySelector('.dex-law-said') || {}).textContent || '',
               heading: (document.querySelector('.hdr') || {}).textContent || '',
               name: (document.querySelector('.hdr .ensemble-code') || {}).textContent || '',
               plots: document.querySelectorAll('#twoChains .tc-chart').length, drawn: [...document.querySelectorAll('#twoChains .tc-chart')].filter((c) => c.querySelector('svg')).map((c) => c.getAttribute('data-quantity')).join(','),
               none: [...document.querySelectorAll('#twoChains .tc-chart')].filter((c) => /not in the dex at N=64, 256, 1,024, 4,096/.test(c.textContent)).map((c) => c.getAttribute('data-quantity')).join(','),
               lacks: [...document.querySelectorAll('#twoChains .tc-run-lacks')].map((c) => c.textContent).join('|'),
               starts: [...document.querySelectorAll('#twoChains .tc-chart[data-quantity=d_s] polyline.dex-line')].map((l) => l.getAttribute('data-start') + ':' + l.getAttribute('data-here')).join(','),
               reach: (document.querySelector('#lawDex .dex-starts-reach') || {}).textContent || '',
               tables: document.querySelectorAll('#lawDex .law-start-curves').length,
               place: !!document.querySelector('#candidateIdentity .candidate-place') };
    });
    expect(opened.rows === 9 && opened.asked === '1048576', `a law never run here opens on its dex readings at N=1,048,576: ${JSON.stringify(opened)}`);
    expect(opened.inView, 'the reading asked for is in view');
    expect(opened.said.includes('9 imported from 2 sources') && opened.heading.includes('not run in this folder: read in the dex to N=1,048,576'), `the page says where its readings come from: ${opened.said} | ${opened.heading}`);
    expect(opened.name === 'S182-C5-7d3517ab' && opened.heading.includes('zone 9'), `938: a law held only in the dex is named by its code and its zone, not its hash: ${opened.name} | ${opened.heading}`);
    expect(opened.plots === 16 && opened.drawn === 'mean_degree,giant_fraction,d_s,d_V,d_w,einstein' && opened.place, `1095: a law held only in the dex draws the sixteen plots of a law, those its readings fill, beside its class, zone and push: ${JSON.stringify(opened)}`);
    expect(opened.starts === 'empty:0,given:0,square:0', `956: each start a dashed line where the dex has it: ${opened.starts}`);
    expect(opened.none === 'triangles_per_node,squares_per_node,kappa,energy_per_node', `1095: a number the dex does not hold is said to be missing from the dex, not unmeasured: ${opened.none}`);
    expect(opened.lacks === Array(3).fill('N=64, 256, 1,024, 4,096: not in the dex').join('|'), `1095: the sizes whose run this dex did not keep are named: ${opened.lacks}`);
    expect(opened.reach.includes('each start is read to N=4,096; above it, to N=1,048,576, the dex holds the chain from empty alone'), `956: the page says where each start's numbers end: ${opened.reach}`);
    expect(opened.tables === 0, `1150: no table of each start over N beside the plots: ${opened.tables}`);


    const bare = await browser.newPage();
    await bare.route('**/*', (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      if (url.pathname === '/bare') {
        return route.fulfill({ contentType: 'text/html', body: '<!doctype html><html><body><div id=host></div>'
          + '<script>window.GSD_UI_CONFIG={}</script><script src="/assets/system.js"></script></body></html>' });
      }
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return route.fulfill({ contentType: 'application/json', body: '{}' });
      return route.abort();
    });
    await bare.goto('http://gsd.test/bare');
    const patched = await bare.evaluate(() => {
      const S = window.GSD_SYSTEM, host = S.liveHost(document.getElementById('host'));
      const draw = (order, cell, plot) => `<details id=fold><summary>a fold</summary><p>inside</p></details>`
        + `<ul>${order.map((k) => `<li data-key=${k}>${k}${k === 'b' ? cell : ''}</li>`).join('')}</ul>`
        + `<input id=typed value=asked><input id=other value=${plot === '5' ? 'given' : 'one'}><table><tbody><tr><td>${cell}</td></tr></tbody></table>`
        + `<div class=plot data-drawn="${plot}"><svg viewBox="0 0 10 10"><circle r="${plot}"></circle></svg></div>`;
      host.innerHTML = draw(['a', 'b'], '1', '3');
      const was = { fold: document.getElementById('fold'), a: host.querySelector('[data-key=a]'), b: host.querySelector('[data-key=b]'),
                    cell: host.querySelector('td'), typed: document.getElementById('typed'), plot: host.querySelector('.plot') };
      was.fold.open = true;
      document.getElementById('other').value = 'mine';
      was.typed.focus(); was.typed.value = 'typing';
      host.innerHTML = draw(['b', 'a'], '2', '3');
      const kept = { fold: document.getElementById('fold') === was.fold && was.fold.open,
                     moved: host.querySelector('li').getAttribute('data-key') === 'b' && host.querySelector('[data-key=a]') === was.a && host.querySelector('[data-key=b]') === was.b,
                     text: was.b.textContent === 'b2' && was.cell.textContent === '2' && host.querySelector('td') === was.cell,
                     typed: document.getElementById('typed') === was.typed && document.activeElement === was.typed && was.typed.value === 'typing',
                     plot: host.querySelector('.plot') === was.plot };
      host.innerHTML = draw(['b', 'a'], '2', '4');
      kept.redrawn = host.querySelector('.plot') !== was.plot && host.querySelector('circle').getAttribute('r') === '4';
      kept.mine = document.getElementById('other').value === 'mine';
      host.innerHTML = draw(['b', 'a'], '2', '5');
      kept.given = document.getElementById('other').value === 'given';
      host.innerHTML = '<p>other</p>';
      kept.emptied = host.children.length === 1 && host.textContent === 'other';
      return kept;
    });
    for (const [what, ok] of Object.entries(patched)) expect(ok === true, `the patcher: ${what}`);

    const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '930')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const home = await browser.newPage();
    const homeErrors = [];
    home.on('pageerror', (error) => homeErrors.push(String(error.message || error)));
    await home.route('**/*', (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      if (url.pathname.startsWith('/api/') && url.pathname !== '/api/events') return route.fulfill({ contentType: 'application/json', body: '{}' });
      if (['/', '/map', '/top'].includes(url.pathname)) return route.fulfill({ contentType: 'text/html', body: shell });
      return route.abort();
    });
    for (const at of ['/', '/map', '/top']) {
      await home.goto('http://gsd.test' + at);
      await home.waitForFunction(() => window.GSD_SYSTEM && window.GSD_SYSTEM.boxes().length >= 2, null, { timeout: 20000 });
      const seen = await home.evaluate(() => ({
        live: ['mapSync', 'mapWorking', 'topRegister', 'best', 'live', 'rungLadder'].every((id) => !!(document.getElementById(id) || {}).__gsdLive),
        boxes: window.GSD_SYSTEM.boxes().map((b) => b.key).sort().join(',') }));
      expect(seen.live, `${at}: the panels that update are patched in place`);
      expect(seen.boxes === 'classes,custom,dashboard capacity,dex and top,dex-progress,engines,header', `${at}: the header, the System page's capacity and the Dex, class, Custom, Engines and Top pages join the one-second tick: ${seen.boxes}`);
    }
    expect(homeErrors.length === 0, `the dashboard threw: ${homeErrors.slice(0, 3).join(' | ')}`);
  } finally {
    await browser.close();
  }
  if (failures.length) {
    console.log('FAIL\n' + failures.join('\n'));
    process.exit(1);
  }
  console.log(`OK ${MINUTES} minutes`);
})();
