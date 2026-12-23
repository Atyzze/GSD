const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [dumpPath, base, token, phrase, ended, passphraseFile] = process.argv.slice(2);
const WAIT_MS = Number(process.env.GSD_WRONG_TOKEN_WAIT_MS || 1000);
const GUESS = 'not-the-passphrase';
const CONTROL = { contract: 'gsd-standing-controls-1', campaign: '8', label: 'P1', role: 'positive', what: 'the lattice law at beta 2',
  starts: ['empty', 'the square lattice'], answer: 'the square lattice', answer_family: 'periodic_square_lattice',
  said: 'a law of known answer this folder was given before 1001 in a campaign of its own, the check that the instrument on '
    + 'this build and host reads right; it runs two chains a seed there, not the eight starts of a study’s law: one from empty '
    + 'and one started at its answer, the square lattice' };

function dexLaw(id) {
  return { contract: 'gsd-dex-law-2', law: id, dex: { name: 'dex_186_2026-12-05T09-49-33Z', made_utc: '2026-12-05T09:49:33Z' },
    zone: 9, role: 'member', central: false, codes: ['S187-C1-G7'], class: 'keeps bcc', status: 'mapped',
    readings: 0, imported: 0, here: 0, to_n: 16384, starts_to_n: 4096, sources: [] };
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
    const law = `${base}/candidate?candidate=${id}&campaign=1`;
    const STARTS = { empty: 'empty', given: 'random', fcc: 'fcc' };
    const COSTS = { contract: 'gsd-start-costs-7', said: 'each start its own cost', room_bytes: 68 * 1024 ** 3,
      fit: { base_bytes: 157286400, bytes_an_edge: 408.2, seeds: 9, worst_ratio: 1.03, from_n: 1024 },
      starts: [
        { start: 'empty', reach: 4194304, sizes: [{ n: 65536, ran: true, seconds: [5.9, 6.3, 7.1], seeds: 3, told: null, edges: 65536, needs_bytes: null, held_bytes: null, fits: null }, { n: 262144, ran: false, seconds: null, seeds: 0, told: { reason: 'told', seconds: 25.2, from_n: 65536, basis: 'study 195\'s runs' }, edges: 262144, needs_bytes: 300000000, fits: true }] },
        { start: 'given', reach: 262144, sizes: [{ n: 65536, ran: true, seconds: [18.0, 19.6, 22.0], seeds: 3, told: null, edges: 262144, needs_bytes: 650000000, held_bytes: 650000000, fits: true }, { n: 262144, ran: false, seconds: null, seeds: 0, told: { reason: 'told', seconds: 89.3, from_n: 65536, basis: 'study 195\'s runs' }, edges: 1048576, needs_bytes: 2600000000, fits: true }] },
        { start: 'fcc', reach: 65536, sizes: [{ n: 65536, ran: true, seconds: [24.0, 26.4, 30.0], seeds: 3, told: null, edges: 393216, needs_bytes: 900000000, held_bytes: 900000000, fits: true }, { n: 262144, ran: false, seconds: null, seeds: 0, told: { reason: 'told', seconds: 241.4, from_n: 65536, basis: 'study 195\'s runs' }, edges: 1572864, needs_bytes: 3500000000, fits: false }] }] };
<<<<<<< origin/main
    const place = Object.assign({}, dump.place, { notes: [{ kind: 'swings', seen: 'its square start swings between two states', status: 'open', by: 'the study of dex 195' }], control: CONTROL, starts: STARTS, start_costs: COSTS,
=======
    const place = Object.assign({}, dump.place, { limits: { n: 4096, zero_temperature: true, locked: ['given'], rule: 'worked out', formulas: {}, weights: [{ term: 'degree_fourth_sum', value: 0.011365, down: [{ at: 0.01116, start: 'given', does: 'is taken apart', by: 'add' }], up: [] }] }, notes: [{ kind: 'swings', seen: 'its square start swings between two states', status: 'open', by: 'the study of dex 195' }], control: CONTROL, starts: STARTS, start_costs: COSTS,
>>>>>>> release1138
      runs: Object.assign({}, dump.place.runs, { sizes: dump.place.runs.sizes.filter((s) => s.n < 262144).map((s) => (s.n === 16384
        ? Object.assign({}, s, { seeds: [...s.seeds, { start: 'given', seed: 3, state: 'running', seconds: 4 }] }) : s)) }) });
    const sent = [];
    const errors = [];
    const serve = async (context) => {
      await context.route('**/*', async (route) => {
        const request = route.request();
        const url = new URL(request.url());
        const carried = request.headers()['x-gsd-admin-token'] || null;
        if (carried) sent.push({ path: url.pathname, token: carried });
        if (request.method() !== 'GET' || url.pathname === '/api/access') return route.continue();
        let body = null;
        if (url.pathname.startsWith('/candidate-data/')) body = dump.data;
        else if (url.pathname.startsWith('/structure-data/')) body = dump.structure;
        else if (url.pathname.startsWith('/curves-data/')) body = dump.curves[url.pathname.split('/').pop()] || null;
        else if (url.pathname === '/api/focus/law') body = place;
        else if (url.pathname === '/api/focus/dex-law') body = dexLaw(url.searchParams.get('law'));
        else if (url.pathname === '/api/focus/top') body = { focus: true, pushed: [] };
        else if (url.pathname === '/api/events') return route.abort();
        else if (url.pathname.startsWith('/api/')) body = {};
        else return route.continue();
        if (body === null) return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"not found"}' });
        return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });
      });
    };
    const watch = (page) => page.on('pageerror', (error) => errors.push(String(error.message || error)));
    const door = (page) => page.evaluate(() => ({
      admin: document.documentElement.dataset.admin || '', at: location.href,
      badge: (document.getElementById('gsdAdmin') || {}).textContent || '', badgeHidden: !!(document.getElementById('gsdAdmin') || {}).hidden,
      signOutHidden: !!(document.getElementById('gsdSignOut') || {}).hidden,
      browser: localStorage.getItem('gsd-admin'), tab: sessionStorage.getItem('gsd-admin') }));
    const settled = (page, state) => page.waitForFunction((want) => window.GSD_SYSTEM && window.GSD_SYSTEM.access
      && document.documentElement.dataset.admin === want, state, { timeout: 20000 }).then(() => true, () => false);
    const control = (page, n) => page.evaluate((size) => {
      const b = document.querySelector(`button[data-start-more="given:${size}"]`);
      if (!b) return null;
      const style = getComputedStyle(b);
      return { disabled: b.disabled, title: b.title, text: b.textContent, pointer: style.pointerEvents, opacity: style.opacity,
               marked: b.hasAttribute('data-admin-write'),
               why: ((b.closest('td') || document).querySelector('.push-why') || {}).textContent || '' };
    }, n);
    const lawReady = (page) => page.waitForFunction(() => document.querySelector('button[data-start-more="given:16384"]'), null, { timeout: 30000 });

    const kept = await browser.newContext();
    await serve(kept);
    const home = await kept.newPage(); watch(home);
    await home.goto(`${base}/#admin=${token}`);
    await settled(home, 'current');
    const opened = await door(home);
    expect(opened.badge === 'admin' && !opened.signOutHidden, `the admin link opened once: the top bar says admin and offers sign out: ${JSON.stringify(opened)}`);
    expect(!opened.at.includes('admin') && !opened.at.includes(token), `the token has left the address: ${opened.at}`);
    expect(opened.browser === token && opened.tab === null, 'the browser keeps the admin token, the tab nothing');
    const said = await home.evaluate(() => (document.getElementById('gsdDoor') || {}).textContent || '');
    expect(said.includes(`in force, from ${passphraseFile}`), `the System page tells an admin a passphrase is in force and from which file: ${said}`);
    expect(!said.includes(phrase) && !said.includes(token), 'and shows neither the passphrase nor the token');

    const tab = await kept.newPage(); watch(tab);
    await tab.goto(law);
    await lawReady(tab);
    await settled(tab, 'current');
    const inTab = await door(tab);
    expect(inTab.at === law, `a law page in a new tab, no token in its address: ${inTab.at}`);
    expect(inTab.badge === 'admin', `and it is admin already: ${JSON.stringify(inTab)}`);
    const free = await control(tab, 16384);
    expect(free && free.marked && !free.disabled && free.pointer !== 'none' && free.opacity === '1', `its control can be pressed: ${JSON.stringify(free)}`);
    const painted = (page) => page.evaluate(() => [...document.querySelectorAll('*')].filter((el) => {
      const box = el.getBoundingClientRect(), back = getComputedStyle(el).backgroundColor;
      return box.width * box.height > 20000 && back !== 'rgba(0, 0, 0, 0)' && back !== 'rgb(0, 0, 0)';
    }).map((el) => `${el.tagName}.${el.className}#${el.id} ${getComputedStyle(el).backgroundColor}`).slice(0, 8));
    for (const [name, page] of [['home', home], ['law', tab]]) {
      const lit = await painted(page);
      expect(lit.length === 0 && await page.evaluate(() => getComputedStyle(document.body).backgroundColor) === 'rgb(0, 0, 0)',
        `1122: every container of the ${name} page is painted black, no channel lit and nothing seen through: ${lit.join(' | ')}`);
    }
    const drawn = await tab.evaluate(() => (document.getElementById('candidatePlace') || {}).textContent || '');
    expect(drawn.includes('hand fed P1 of campaign 8') && !/null|undefined/.test(drawn), `the controls draw nothing that is not there: ${drawn.slice(0, 400)}`);
    const [pressed] = await Promise.all([
      tab.waitForResponse((r) => r.url().endsWith('/api/focus') && r.request().method() === 'POST'),
      tab.click('button[data-start-more="given:16384"]')]);
    expect(pressed.status() === 200, `the press is accepted with the browser's token: HTTP ${pressed.status()}`);
    expect(pressed.request().headers()['x-gsd-admin-token'] === token, 'the press carried the token the browser keeps');

    const [refused] = await Promise.all([
      tab.waitForResponse((r) => r.url().endsWith('/api/focus') && r.request().method() === 'POST'),
      tab.click('button[data-start-more="given:4096"]')]);
    expect(refused.status() === 400, `a press the rule refuses answers 400: ${refused.status()}`);
    await tab.waitForFunction(() => document.querySelector('.push-why[data-refused="given:4096"]'), null, { timeout: 15000 }).catch(() => null);
    const why = await control(tab, 4096);
    expect(why.why === `refused: ${ended}`, `the refused press says why in its cell: ${JSON.stringify(why)}`);
    await tab.waitForTimeout(600);
    const still = await control(tab, 4096);
    expect(still.why === `refused: ${ended}`, 'and the reason stays through the next redraw');
    expect((await control(tab, 16384)).why === '', 'a cell that was not refused says nothing');

    const ticks = await tab.evaluate(() => ({
      boxes: [...document.querySelectorAll('.tc-key input[data-start-tick]')].map((b) => `${b.getAttribute('data-start-tick')}:${b.checked}`),
      inControls: document.querySelectorAll('#lawControls input[data-start-tick]').length,
      under: [...document.querySelectorAll('#sizeTable tr[data-size-row="16384"] .size-start-cell[data-start="given"] .rung-seed')].map((b) => `${b.getAttribute('data-seed')}:${b.getAttribute('title') || ''}`).join(' | '),
      shown: [...document.querySelectorAll('.two-chains [data-start="given"]')].filter((g) => getComputedStyle(g).display !== 'none').length }));
    expect(ticks.boxes.length >= 2 && ticks.boxes.includes('given:true') && ticks.boxes.every((b) => b.endsWith(':true')) && ticks.inControls === 0,
      `987: a box a start in the chains' key, beside its colour and its <d>, none in the controls: ${ticks.boxes} | ${ticks.inControls}`);
    const costs = await tab.evaluate(() => {
      const said = (start, n) => { const td = document.querySelector(`#sizeTable td.size-start-cell[data-start="${start}"][data-n="${n}"]`);
        return td ? { text: td.textContent.trim(), title: td.getAttribute('title') || '' } : { text: '', title: '' }; };
      return { heads: [...document.querySelectorAll('#sizeTable th.size-start-head')].map((th) => th.getAttribute('data-start')),
        ran: said('fcc', 65536), ahead: said('fcc', 262144), random: said('given', 65536),
        reach: [...document.querySelectorAll('#sizeTable th.size-start-head')].map((th) => th.getAttribute('title') || ''),
        old: document.querySelectorAll('#startCosts, #startTrend, table.start-costs').length,
        tables: document.querySelectorAll('table.push-rungs').length,
        charts: [...document.querySelectorAll('#sizesBelow [data-size-chart]')].map((n) => n.getAttribute('data-size-chart')) }; });
    const costsSaid = await tab.evaluate(() => ((document.getElementById('startCostsSaid') || {}).textContent || ''));
    expect(costs.heads.join(' ') === 'empty given fcc' && costs.old === 0 && costs.tables === 1,
      `1081: the sizes, every start and their seeds are one table, a column a start: ${JSON.stringify([costs.heads, costs.old, costs.tables])}`);
    expect(costs.ran.text.includes('3 seeds') && costs.ran.text.includes('GiB') && costs.ran.title.startsWith('fcc at N=65,536: its time a seed'),
      `1081: a start's cell says its time a seed, its seeds and the memory they held: ${JSON.stringify(costs.ran)}`);
    expect(costs.ahead.text.startsWith('~') && costs.ahead.title.includes('does not fit the push’s room')&& costs.random.title.includes('a seed of it held'),
      `1081: a size not run is priced, one that does not fit says so, a size run says what its seeds held: ${JSON.stringify([costs.ahead, costs.random.title])}`);
    expect(costs.reach.length === 3 && costs.reach[0].includes('fits the push’s room to N=4,194,304') && costs.reach[2].includes('fits the push’s room to N=65,536'),
      `1129: each start's heading says how far it reaches: ${JSON.stringify(costs.reach)}`);
    expect(costs.charts.join(' ') === 'time memory', `1081: the time and the memory are each a chart under the table: ${costs.charts}`);
    expect(costsSaid.includes('fitted on 9 seeds of every start from N=1,024') && costsSaid.includes('that start alone, first in line'),
      `987: the memory fit said, and what a press does: ${costsSaid}`);
    expect(ticks.under.startsWith('3:') && ticks.under.includes('random') && !ticks.under.includes('|'), `1123: a seed under way is a bar in the column of its own start: ${ticks.under}`);
    expect(ticks.shown > 0, `the random start's lines are drawn while it is ticked: ${ticks.shown}`);
    await tab.click('.tc-key input[data-start-tick="given"]');
    await tab.waitForFunction(() => document.getElementById('lawStarts'), null, { timeout: 15000 }).catch(() => null);
    const off = await tab.evaluate(() => ({
      shown: [...document.querySelectorAll('.two-chains [data-start="given"]')].filter((g) => getComputedStyle(g).display !== 'none').length,
      kept: localStorage.getItem('gsd-law-starts-off'),
      column: [...document.querySelectorAll('#sizeTable [data-start="given"]')].map((c) => getComputedStyle(c).display),
      key: (document.querySelector('.tc-key input[data-start-tick="given"]') || {}).checked,
      said: (document.getElementById('lawStarts') || {}).textContent || '' }));
    expect(off.shown === 0 && off.key === false, `unticked in the key, the random start leaves the plots and the table: ${JSON.stringify(off)}`);
    expect(off.kept === '["given"]', `the choice is kept for the next visit: ${off.kept}`);
    expect(off.column.length >= 3 && off.column.every((d) => d === 'table-cell'),
      `1121: unticked in the key, a start leaves the plots and keeps its column in the size table: ${JSON.stringify(off.column)}`);
    expect(off.said.includes('hidden in the plots: random') && !off.said.includes('press'), `1092: the controls say what is hidden in the plots, which changes no press: ${off.said}`);
    await tab.click('.tc-key input[data-start-tick="given"]');
    expect(await tab.evaluate(() => localStorage.getItem('gsd-law-starts-off')) === '[]', 'ticked again, every start is drawn');

    const laid = await tab.evaluate(() => ({
      heads: [...document.querySelectorAll('#sizeTable thead th')].map((th) => th.getAttribute('data-start') || th.textContent.trim()),
      last: [...document.querySelectorAll('#sizeTable tr[data-size-row]')].every((tr) => tr.lastElementChild.getAttribute('data-start') === 'fcc' && tr.children[1].classList.contains('seeds-read')),
      inProgress: document.querySelectorAll('#sizeTable .rung-progress, #sizeTable .seeds-read button:not(.every-start)').length,
      every: [...document.querySelectorAll('#sizeTable .seeds-read .every-start')].map((b) => b.getAttribute('data-every-start')) }));
    expect(laid.heads.join(' ') === 'N seeds empty given fcc' && laid.last && laid.inProgress === 0,
      `1122: N, the seeds, a column a start and nothing after them: ${JSON.stringify(laid)}`);
    expect(laid.every.length > 0 && new Set(laid.every).size === laid.every.length && laid.every.every((k) => /^(every|films):\d+$/.test(k)),
      `1135: the seeds' cell holds the size's two presses for every start, one seed or one film each, and no other: ${JSON.stringify(laid)}`);
<<<<<<< origin/main
=======
    const limits = await tab.evaluate(() => ({ head: (document.querySelector('#lawLimits h3') || {}).textContent || '', rows: [...document.querySelectorAll('#lawLimits tbody tr')].map((r) => [...r.children].map((c) => c.textContent).join('|')) }));
    expect(limits.head.startsWith('How far this law can go') && limits.rows.length === 1 && limits.rows[0] === 'degree_fourth_sum|0.01137|0.01116|random is taken apart by an add|no edge|',
      `1138: a law's page says how far each of its weights can go: ${JSON.stringify(limits)}`);
>>>>>>> release1138
    const noted = await tab.evaluate(() => [...document.querySelectorAll('.law-note')].map((d) => `${d.getAttribute('data-law-note')}|${d.textContent}|${d.getAttribute('title')}`));
    expect(noted.length === 1 && noted[0] === 'swings|noted: swings: its square start swings between two states · open|the study of dex 195',
      `1137: a law's note stands under its class, with who says so: ${JSON.stringify(noted)}`);
    const says = await tab.evaluate(() => ({
      control: (document.getElementById('lawControlSaid') || {}).textContent || '',
      heads: [...document.querySelectorAll('.start-curves')].map((t) => `${t.getAttribute('data-start')}:${(t.querySelector('th') || {}).textContent}`),
      summary: (document.querySelector('.law-start-curves summary') || {}).textContent || '' }));
    expect(says.control.startsWith('hand fed P1 of campaign 8:') && says.control.includes('one from empty and one started at its answer, the square lattice'),
      `a control's page says it is one and names its two starts: ${says.control}`);
    expect(!says.heads.some((h) => h.endsWith(':random')), `no start of a control is called random: ${says.heads.join(', ')} | ${says.summary}`);
    expect(!says.heads.some((h) => h.startsWith('given:')) || says.heads.includes('given:the square lattice'), `the chain at its answer is named by it: ${says.heads.join(', ')}`);

    await tab.click('#gsdSignOut');
    await settled(tab, 'none');
    const out = await door(tab);
    expect(out.browser === null && out.badgeHidden && out.signOutHidden, `sign out forgets the browser's token: ${JSON.stringify(out)}`);
    const greyedOut = await control(tab, 16384);
    expect(greyedOut.pointer === 'none' && Number(greyedOut.opacity) < 1, `with no token the law page greys its controls: ${JSON.stringify(greyedOut)}`);
    await settled(home, 'none');
    expect((await door(home)).badgeHidden, 'and the browser’s other tab is signed out with it');
    const bare = await tab.evaluate(async () => (await fetch('/api/focus', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"do":"more_seeds"}' })).status);
    expect(bare === 403, `a press with no token is refused by the server whatever the page shows: ${bare}`);

    const typedIn = await browser.newContext();
    await serve(typedIn);
    const typed = await typedIn.newPage(); watch(typed);
    const asked = [];
    typed.on('request', (request) => asked.push(request.url()));
    await typed.goto(`${law}#snek=${phrase}`);
    await lawReady(typed);
    await settled(typed, 'current');
    const byPhrase = await door(typed);
    expect(byPhrase.at === law, `the passphrase has left the address: ${byPhrase.at}`);
    expect(!asked.some((url) => url.includes(phrase)), `a passphrase after # never reaches the server (1103): ${asked.filter((url) => url.includes(phrase))}`);
    expect(byPhrase.badge === 'admin, this tab' && byPhrase.tab === phrase && byPhrase.browser === null,
      `a passphrase login is the tab's, and the browser keeps nothing: ${JSON.stringify(byPhrase)}`);
    await typed.reload();
    await lawReady(typed);
    await settled(typed, 'current');
    expect((await door(typed)).badge === 'admin, this tab', 'a reload of the tab stays signed in');
    const beside = await typedIn.newPage(); watch(beside);
    await beside.goto(law);
    await lawReady(beside);
    await settled(beside, 'none');
    expect((await door(beside)).tab === null, 'a new tab beside it is a viewer');
    await typed.close();
    const after = await typedIn.newPage(); watch(after);
    await after.goto(law);
    await lawReady(after);
    await settled(after, 'none');
    const ended2 = await door(after);
    expect(ended2.tab === null && ended2.browser === null && ended2.badgeHidden, `the passphrase login ended with its tab: ${JSON.stringify(ended2)}`);

    const before = sent.length;
    const guess = await typedIn.newPage(); watch(guess);
    const began = Date.now();
    const [answered] = await Promise.all([
      guess.waitForResponse((r) => r.url().endsWith('/api/access') && r.request().headers()['x-gsd-admin-token'] === GUESS, { timeout: 30000 }),
      guess.goto(`${base}/?snek=${GUESS}`)]);
    const took = Date.now() - began;
    const timing = answered.request().timing();
    const held = timing.responseStart - timing.requestStart;
    expect(took >= WAIT_MS && held >= WAIT_MS * 0.9, `a wrong token waits: answered after ${took} ms, the server held it ${Math.round(held)} ms`);
    await settled(guess, 'stale');
    const wrong = await door(guess);
    expect(wrong.badge === 'passphrase not taken' && wrong.tab === null && wrong.browser === null && !wrong.at.includes('snek'),
      `a wrong passphrase is said, kept nowhere and gone from the address: ${JSON.stringify(wrong)}`);
    await guess.waitForTimeout(4500);
    const guessed = sent.slice(before).filter((s) => s.token === GUESS);
    expect(guessed.length === 1 && guessed[0].path === '/api/access', `the guess rode on the one request that asked, never on another: ${JSON.stringify(guessed)}`);

    expect(errors.length === 0, `a page threw: ${errors.slice(0, 3).join(' | ')}`);
  } finally {
    await browser.close();
  }
  if (failures.length) {
    console.log('FAIL\n' + failures.join('\n'));
    process.exit(1);
  }
  console.log('OK the door');
})();
