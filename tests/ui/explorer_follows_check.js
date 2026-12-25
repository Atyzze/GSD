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
const LAWS = 700;

function row(at, more) {
  return Object.assign({ candidate_id: at.toString(16).padStart(8, '0').repeat(8), campaign_id: '1', ensemble_code: `G-${at + 1}`,
    candidate_number: at + 1, function_hash: at.toString(16).padStart(24, '0'), lineage_parent: null, law: `${at + 1} edges`,
    terms: [{ op: 'edge_count', params: {}, coeff: { c0: at + 1, scale: 'one' } }], state: 'BASE_BLOCK_RUNNING', state_reason: 'admitted',
    status: { word: 'running', by: 'the fleet', text: 'its sizes are run' }, coupling_stratum: 'weak', scaling_profile: 'unscaled',
    coefficient_scales: ['one'], term_operators: ['edge_count'], created_utc: new Date(Date.UTC(2026, 11, 1) + at * 60000).toISOString(),
    event_utc: '2026-12-02T10:00:00Z', complexity: 1, largest_n: 64, measured_rungs: 1, d_s_estimate: null, d_s_source: null,
    status_group: 'active' }, more);
}

function overview(more) {
  return Object.assign({ campaign_id: '1', campaign: { campaign_id: '1', status: 'active', name: 'one' }, campaigns: [{ campaign_id: '1', status: 'active' }],
    active: [], recent: [], services: [], funnel: {}, job_counts: {}, analysis_counts: {}, rung_distribution: [],
    system_resources: { cpu_percent: 11, memory_load_percent: 20, memory_used_bytes: 2 ** 32, memory_total_bytes: 2 ** 34 },
    dashboard_response: { build_ms: 50, source_age_ms: 100, stale_after_ms: 12000 } }, more);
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
    const html = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8')
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '930')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    const asked = [];
    let news = { since: 10, read_utc: '2026-12-02T10:00:00Z', more: false, nodes: [] };
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.message || error).slice(0, 200)}`));
    await page.addInitScript(() => {
      window.EventSource = class {
        constructor() { this.said = {}; window.__stream = this; setTimeout(() => this.emit('hello', { contract: 'gsd-events-2' }), 0); }
        addEventListener(type, fn) { (this.said[type] = this.said[type] || []).push(fn); }
        emit(type, data) { for (const fn of this.said[type] || []) fn({ data: JSON.stringify(data) }); }
        close() {}
      };
    });
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      if (!url.pathname.startsWith('/api/')) return route.fulfill({ contentType: 'text/html', body: html });
      const where = url.pathname + url.search;
      asked.push(where);
      let body = {};
      if (url.pathname === '/api/campaigns') body = [{ campaign_id: '1', status: 'active', name: 'one' }];
      else if (url.pathname.startsWith('/api/overview/') && url.searchParams.get('exploration') === '1') {
        body = { dashboard_response: {}, exploration_map: { included: true, since: 10, read_utc: '2026-12-02T10:00:00Z', available_count: LAWS,
          filter_options: { states: ['BASE_BLOCK_RUNNING'] }, nodes: Array.from({ length: LAWS }, (_, at) => row(at)) } };
      } else if (url.pathname.startsWith('/api/overview/')) body = overview();
      else if (url.pathname === '/api/focus/seen') body = { left: 0, laws: { [row(LAWS - 1).candidate_id]: { ran: { ended: { 64: 10 }, under_way: 0 }, surfaces: { sizes: [{ n: 64, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 10 } }] }] } }, [row(LAWS - 2).candidate_id]: { ran: { ended: {}, under_way: 1 } } } };
      else if (url.pathname === '/api/explorer/changes') { body = Object.assign({ contract: 'gsd-explorer-changes-1' }, news); news = { since: news.since, read_utc: news.read_utc, more: false, nodes: [] }; }
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify(body) });
    });
    await page.goto('http://gsd.test/explorer');
    const rows = () => page.evaluate(() => document.querySelectorAll('#explorerBody tbody tr').length);
    await page.waitForFunction((laws) => document.querySelectorAll('#explorerBody tbody tr').length === laws, LAWS, { timeout: 30000 });
    await page.evaluate(() => { document.querySelectorAll('#explorerBody tbody tr').forEach((tr) => { tr.__first = true; }); });
    const cards = () => page.evaluate(() => [...document.querySelectorAll('#explorerBody tbody tr')].slice(0, 3).map((tr) => { const one = tr.querySelector('.law-room .law-badge'); return `${one.querySelector('.hash').textContent}: ${[...one.querySelectorAll('.law-seen text')].map((text) => text.textContent).join(' ')}`; }));
    await page.waitForFunction(() => document.querySelector('#explorerBody [data-badge-end]'), null, { timeout: 15000 }).catch(() => {});
    const inFour = (at) => { const id = row(at).candidate_id; return `${id.slice(0, 4)}~${id.slice(28, 36)}~${id.slice(-4)}`; };
    expect(JSON.stringify(await cards()) === JSON.stringify([`${inFour(LAWS - 1)}: C0 100% 10 runs, N=64`, `${inFour(LAWS - 2)}: C0 no run ended yet`, `${inFour(LAWS - 3)}: C0 no run yet`]), `each row has the whole card, with what was seen of its law: ${JSON.stringify(await cards())}`);
    expect(await page.evaluate(() => ![...document.querySelectorAll('.law-hashes')].some((one) => /\blaw /.test(one.textContent)) && /^fn 0000~[0-9a-f]{8}~[0-9a-f]{4}$/.test(document.querySelector('.law-hashes').textContent)), 'a hash is written four, eight and four, and that of the law once');
    const room = await page.evaluate(() => { const card = document.querySelector('#explorerBody .law-room .law-badge').getBoundingClientRect(), cell = document.querySelector('#explorerBody .law-room').closest('td').getBoundingClientRect(), text = document.querySelector('#explorerBody .law-room .law-seen text.weight').getBoundingClientRect(); return { wide: card.width, inside: card.right <= cell.right, letters: text.height }; });
    expect(room.wide >= 320 && room.wide <= 332 && room.inside && room.letters >= 9, `large enough to read in its row, and inside its column: ${JSON.stringify(room)}`);
    await page.click('#explorerBody tbody tr .law-room');
    expect(await page.evaluate(() => { const over = document.querySelector('.law-full .law-badge'); return over && over.getBoundingClientRect().width > 500 && over.dataset.badgeLaw; }) === row(LAWS - 1).candidate_id, 'a press on it opens it at full size');
    await page.keyboard.press('Escape'); await page.keyboard.press('Escape');
    const AT_REST_MS = 2500;
    await page.waitForTimeout(AT_REST_MS);
    const lists = () => asked.filter((where) => /exploration=1/.test(where)).length;
    const feeds = () => asked.filter((where) => /explorer\/changes/.test(where)).length;
    expect(lists() === 1, `the whole list was asked ${lists()} times to open the page`);
    expect(asked.filter((where) => where === '/api/focus/seen').length === 1, `and what was seen of its laws once: ${asked.filter((where) => /focus\/seen/.test(where)).length}`);
    const changed = 5, entered = LAWS + 1;
    news = { since: 12, read_utc: '2026-12-02T10:07:00Z', more: false, nodes: [
      row(changed, { state: 'STOPPED', state_reason: 'the size said no', largest_n: 4096, status_group: 'past',
                     status: { word: 'settled at N=4,096', by: 'a gate', text: 'settled' } }),
      row(entered, { created_utc: '2026-12-20T00:00:00.000Z' })] };
    const began = Date.now();
    await page.evaluate(() => window.__stream.emit('pulse', { at: Date.now(), moved: ['overview:1'] }));
    await page.waitForFunction((laws) => document.querySelectorAll('#explorerBody tbody tr').length === laws, LAWS + 1, { timeout: 10000 });
    const took = Date.now() - began;
    expect(took < 1700, `a change was on the page after ${took} ms`);
    const now = await page.evaluate(() => {
      const all = [...document.querySelectorAll('#explorerBody tbody tr')];
      return { kept: all.filter((tr) => tr.__first).length, first: all[0].__first === true,
               settled: all.filter((tr) => /settled at N=4,096/.test(tr.textContent)).length,
               status: document.getElementById('explorerStatus').textContent };
    });
    expect(now.kept === LAWS - 1, `${now.kept} of ${LAWS - 1} rows nothing happened to were left as they stood`);
    expect(!now.first, 'the newest law did not come first in the order the list is in');
    expect(now.settled === 1, `${now.settled} rows say the changed law's new standing`);
    expect(/^701 candidates loaded/.test(now.status), `the page says "${now.status}"`);
    expect(lists() === 1, `the whole list was asked again (${lists()} times) for two laws that changed`);
    expect(asked.some((where) => /explorer\/changes\?since=10&campaign=study&read=2026-12-02T10:00:00Z$/.test(where)), `the changes were not asked since the list was read: ${asked.filter((where) => /changes/.test(where)).slice(0, 3).join(', ')}`);
    const quiet = feeds();
    await page.waitForTimeout(3000);
    expect(feeds() - quiet <= 4 && lists() === 1, `a quiet page asked the changes ${feeds() - quiet} times in 3 s and the list ${lists()} times`);
    expect(asked.filter((where) => /explorer\/changes/.test(where)).pop().endsWith('since=12&campaign=study&read=2026-12-02T10:07:00Z'), 'the page did not go on from the last change it heard');
    const bars = await page.evaluate(() => [31, 57, 83].map((percent) => {
      window.__stream.emit('pulse', { at: Date.now(), host: { cpu_percent: percent } });
      return (document.body.textContent.match(/(\d+)\s*%/g) || []).map((said) => said.replace(/\s/g, ''));
    }));
    expect([31, 57, 83].every((percent, at) => bars[at].includes(`${percent}%`)),
           `a sensor's reading said on the stream is not drawn at once: ${JSON.stringify(bars.map((all) => all.slice(0, 6)))}`);
    await page.setViewportSize({ width: 412, height: 900 });
    const fold = () => page.evaluate(() => {
      const box = (id) => document.getElementById(id).getBoundingClientRect(), select = document.getElementById('explorerEstimate');
      return { shown: select.checkVisibility(), said: document.getElementById('explorerFoldSaid').textContent,
               search: box('explorerQ').bottom, results: box('explorerBody').top, wide: document.documentElement.scrollWidth };
    });
    const closed = await fold();
    expect(!closed.shown, 'the filters stand open when the page opens');
    expect(closed.said === '', `with no filter set the button says "${closed.said}"`);
    expect(closed.results - closed.search < 160, `on a phone the results begin ${Math.round(closed.results - closed.search)} px under the search box`);
    expect(closed.wide <= 412, `on a phone the page is ${closed.wide} px wide`);
    await page.click('#explorerFold > summary');
    expect((await fold()).shown, 'a press on "filters" does not open them');
    await page.selectOption('#explorerGroup', 'past');
    await page.click('#explorerTerms button[data-op="edge_count"]');
    await page.click('#explorerFold > summary');
    const set = await fold();
    expect(!set.shown && /^2 set: terminal \/ past, \S/.test(set.said), `folded away again, two filters set are said as "${set.said}"`);
    expect(await rows() === 1, `${await rows()} rows are past, not the one law that settled`);
    await page.click('#explorerClear');
    expect((await fold()).said === '' && await page.evaluate(() => document.getElementById('explorerGroup').value) === '', 'clearing leaves a filter said or set');
  } catch (error) {
    failures.push(String(error && error.stack));
  } finally {
    await browser.close();
  }
  if (failures.length) {
    console.log('FAIL');
    failures.forEach((line) => console.log(line));
    process.exit(1);
  }
  console.log('OK');
})();
