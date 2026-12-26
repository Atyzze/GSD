const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (err) { if (err.code !== 'MODULE_NOT_FOUND') throw err; }
  }
  return null;
}

const [uiDir, operatorsPath, betaScales] = process.argv.slice(2), read = (name) => fs.readFileSync(path.join(uiDir, name), 'utf8');
const BASE = 'a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe';
const SPEC = { dsl_version: 1, init: 'empty', terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }, { op: 'induced_square_count', params: {}, coeff: { c0: -6, scale: 'one' } }, { op: 'square_edge_overlap', params: {}, coeff: { c0: 1, scale: 'one' } }],
  dynamics: { kind: 'equilibrium', beta: 4, move_mix: { add: 0.425, delete: 0.425, swap: 0.15 }, sweeps: 250 } };
const operators = JSON.parse(fs.readFileSync(operatorsPath, 'utf8'));
const said = (spec) => JSON.stringify([spec.terms.map((term) => JSON.stringify(term)).sort(), spec.dynamics]), nameOf = (spec) => said(spec) === said(SPEC) ? BASE : crypto.createHash('sha256').update(said(spec)).digest('hex');
const inFour = (law) => `${law.slice(0, 4)}~${law.slice(28, 36)}~${law.slice(-4)}`;

async function main() {
  const playwright = loadPlaywright();
  if (!playwright) { console.log('SKIP playwright is not installed'); return; }
  let browser;
  try { browser = await playwright.chromium.launch(); } catch (err) { console.log(`SKIP no browser: ${String(err.message).split('\n')[0]}`); return; }
  const failures = [], expect = (ok, what) => { if (!ok) failures.push(what); }, posted = [], checked = [];
  const section = /<main id="gsdCustom"[\s\S]*?<\/main>/.exec(read('index.html'))[0].replace(' hidden>', '>');
  const html = `<!doctype html><html data-theme="dark"><head><style>${read('system.css')}</style></head><body><div id="gsdSystemHeader"></div>${section}<script>window.GSD_ACTIVE_PAGE='custom';window.GSD_UI_CONFIG={basePath:"",buildNumber:"1",runtimeFingerprint:"f",runtimeShort:"f",devMode:false,homeHref:"/"};</script>${['system.js', 'term_visual.js', 'law_badge.js', 'custom.js'].map((name) => `<script src="/assets/${name}"></script>`).join('')}</body></html>`;
  const opened = async (options) => {
    const page = await (await browser.newContext({ acceptDownloads: true, ...options })).newPage();
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.stack || error).slice(0, 400)}`));
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()), json = (body) => route.fulfill({ contentType: 'application/json', body: JSON.stringify(body) }), asset = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(asset)) return route.fulfill({ path: asset });
      if (url.pathname === '/custom') return route.fulfill({ contentType: 'text/html', body: html });
      if (url.pathname === '/api/focus/craft-check') { const spec = JSON.parse(url.searchParams.get('spec')); checked.push(spec); const law = nameOf(spec); return json(spec.terms.length ? { problems: [], law, here: law === BASE || posted.some((one) => nameOf(one.spec) === law), floor: -4 } : { problems: ['a law needs a term'] }); }
      if (url.pathname === '/api/focus/craft') return json({ base: { law: BASE, spec: SPEC }, operators, scales: ['one', 'log_N', 'inv_log_N', 'inv_N', 'inv_sqrt_N', 'power'], beta_scales: JSON.parse(betaScales), limits: { c0: 1000, power: [-2, 2], rise: 100, beta: 100, locality: 1 }, cooling: { said: 'how a law is run', over_sweeps: 100000 }, sizes: [64, 256], first: [64], starts: { empty: 'empty' }, focus: true, laws: posted.map((one) => ({ law: nameOf(one.spec), from: BASE, changed: ['a little'], made_utc: '2026-12-25T15:00:00Z', films: true, going: false, runs: [{ n: 64, start: 'empty', seed: 0, status: 'done', film: null, cooled: one.cooling ? `cooled from beta ${one.cooling.from_beta} over ${one.cooling.over_sweeps.toLocaleString('en-US')} sweeps` : null }] })), file: 'gsd-hand-fed-1', join: { n: 1024, said: '' } });
      if (url.pathname === '/api/focus/seen') return json({ ran: { ended: { 64: 9 }, under_way: 0 }, surfaces: { sizes: [{ n: 64, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 9 } }] }], left: 0 } });
      if (url.pathname === '/api/focus' && route.request().method() === 'POST') { posted.push(JSON.parse(route.request().postData())); return json({ crafted: { said: '1 run queued' } }); }
      return json({});
    });
    await page.goto(`http://gsd.test/custom?law=${BASE}`);
    await page.waitForSelector('#customTerms .law-badge.edit [data-badge-end="torus:9"]', { timeout: 15000 });
    return page;
  };
  try {
    const page = await opened({ viewport: { width: 1300, height: 900 } });
    const draft = () => page.evaluate(() => JSON.parse(JSON.stringify(window.GSD_CUSTOM.draft()))), weights = async () => Object.fromEntries((await draft()).terms.map((term) => [term.op, term.coeff.c0])), mix = async () => (await draft()).dynamics.move_mix;
    const card = (what) => page.locator(`#customTerms ${what}`).first(), middle = async (what) => { const box = await card(what).boundingBox(); return { x: box.x + box.width / 2, y: box.y + box.height / 2, box }; };
    const drag = async (what, dx, dy) => { const { x, y } = await middle(what); await page.mouse.move(x, y); await page.mouse.down(); await page.mouse.move(x + dx / 2, y + dy / 2, { steps: 3 }); await page.mouse.move(x + dx, y + dy, { steps: 5 }); await page.mouse.up(); };
    const tap = async (what) => { const { x, y } = await middle(what); await page.mouse.click(x, y); };
    const told = () => page.evaluate(() => { const box = document.querySelector('.law-tip'); return !box || box.hidden ? null : box.children[0].textContent; });
    const named = (law) => page.waitForFunction((name) => { const text = document.querySelector('#customTerms .hash'); return text && text.textContent === name && !text.closest('.stale'); }, inFour(law), { timeout: 10000 }).then(() => true, () => false);

    expect(await named(BASE) && await page.evaluate(() => !document.querySelector('#customTerms table, #customTerms select, #customDynamics input') && !document.querySelector('#customTerms [data-badge-do="custom"]')), 'the card is the whole form, and names its law');
    const under = () => page.evaluate(() => [...document.querySelectorAll('#customTerms .law-seen text')].map((one) => one.textContent).join(' '));
    expect(await under() === 'C0 100% 9 runs, N=64', `under it stands what was seen of it: ${await under()}`);
    await page.evaluate(() => { window.unders = []; new MutationObserver(() => window.unders.push([...document.querySelectorAll('#customTerms .law-seen text')].map((one) => one.textContent).join(' '))).observe(document.querySelector('#customTerms'), { childList: true }); });
    await tap('[data-badge-term="wedge_count"] .glyph');
    expect((await page.evaluate(() => window.unders[0])) === '' && await page.waitForFunction(() => [...document.querySelectorAll('#customTerms .law-seen text')].map((one) => one.textContent).join(' ') === 'C0 no run yet', null, { timeout: 10000 }).then(() => true, () => false), `the moment a part is changed that is gone, and the new law never ran: ${JSON.stringify(await page.evaluate(() => window.unders))}`);
    expect((await weights()).wedge_count === 1 && await told() === 'Corners: +1', `a tap puts a term on: ${JSON.stringify(await weights())}, ${await told()}`);
    const changed = await draft();
    expect(await named(nameOf(changed)) && nameOf(changed) !== BASE, 'and the card has the name of the new law');
    await tap('[data-badge-term="wedge_count"] .glyph');
    expect(!('wedge_count' in await weights()) && await told() === null, 'another takes it off');
    await tap('[data-badge-term="induced_square_count"] .glyph');
    expect(!('induced_square_count' in await weights()), 'one of the law it began from too');
    await tap('[data-badge-term="induced_square_count"] .glyph');
    expect((await weights()).induced_square_count === -6 && await named(BASE), 'which comes back as it was, and with it the name');

    const scale = (await middle('.law-is')).box.width / Number((await card('.law-is').getAttribute('viewBox')).split(' ')[2]);
    await drag('[data-badge-term="degree_anchor"] .glyph', 0, 12 * scale);
    const less = (await weights()).degree_anchor;
    expect(less > 0 && less < 5 && (await page.textContent('.law-tip')).includes('was +5'), `slid down it is weaker, and says what it was: ${less}, ${await page.textContent('.law-tip')}`);
    await drag('[data-badge-term="degree_anchor"] .glyph', 0, 40 * scale);
    expect((await weights()).degree_anchor < 0, `and through the middle it turns round: ${(await weights()).degree_anchor}`);
    await drag('[data-badge-term="degree_anchor"] .glyph', 0, -400);
    expect((await weights()).degree_anchor === 8, `as far as the card reaches: ${(await weights()).degree_anchor}`);
    await drag('[data-badge-term="triangle_count"] .glyph', 0, 20 * scale);
    expect((await weights()).triangle_count < 0, 'a term that was off is put on by sliding it');
    const { x: rx, y: ry } = await middle('[data-badge-term="triangle_count"] .glyph');
    await page.mouse.move(rx, ry); await page.mouse.down(); await page.mouse.move(rx, ry - 20 * scale, { steps: 6 }); await page.mouse.up();
    expect(!('triangle_count' in await weights()), `and off by sliding it back to the middle: ${JSON.stringify(await weights())}`);

    await tap('[data-badge-term="degree_anchor"] [class="grip"]');
    const field = (name) => page.locator(`.law-tip.edit [data-set="${name}"]`);
    await field('weight:0').fill('12,5'); await field('k:0').fill('6'); await field('scale:0').selectOption('power'); await field('p:0').fill('-0.5');
    expect(JSON.stringify((await draft()).terms.find((term) => term.op === 'degree_anchor')) === JSON.stringify({ op: 'degree_anchor', params: { k: 6 }, coeff: { c0: 12.5, scale: 'power', p: -0.5 } }), `an exact number is typed: ${JSON.stringify((await draft()).terms)}`);
    await field('k:0').fill('4.5');
    expect((await field('k:0').getAttribute('aria-invalid')) === 'true' && (await draft()).terms.find((term) => term.op === 'degree_anchor').params.k === 6, 'what cannot be is not taken, and is marked');
    await field('another').click();
    expect((await draft()).terms.filter((term) => term.op === 'degree_anchor').map((term) => term.params.k).join() === '6,7' && await page.locator('#customTerms [data-badge-term="degree_anchor"] .grip').count() === 2, 'a second number of links stands beside the first');
    const beside = await page.evaluate(() => { const box = document.querySelector('.law-tip').getBoundingClientRect(), card = document.querySelector('#customTerms .law-badge').getBoundingClientRect(); return box.left >= card.right; });
    expect(beside, 'what is told stands beside the card and covers nothing');
    await page.keyboard.press('Escape');
    expect(await told() === null, 'and Escape puts it away');

    const heat = async () => (await draft()).dynamics, tube = (await middle('[data-badge-heat] .tube')).box;
    await page.mouse.click(tube.x + tube.width / 2, tube.y + 6);
    const hot = (await heat()).beta;
    await page.mouse.click(tube.x + tube.width / 2, tube.y + tube.height * 0.8);
    expect(hot < 0.2 && (await heat()).beta > 10, `a tap on the thermometer sets the temperature: ${hot}, ${(await heat()).beta}`);
    await tap('[data-badge-heat] .bulb');
    expect((await heat()).zero_temperature === true && (await card('[data-badge-heat]').getAttribute('data-badge-heat')) === '0', 'on its bulb it freezes');
    await field('beta').fill('4');
    expect((await heat()).beta === 4 && !('zero_temperature' in await heat()) && await field('T').inputValue() === '0.25', 'and a number typed thaws it');
    const follows = async () => JSON.stringify((await heat()).beta_scale), bySizes = () => page.textContent('.law-tip [data-say="by-n"]'), marked = () => card('[data-badge-heat]').evaluate((part) => (part.querySelector('[data-badge-follows]') || { getAttribute: () => '' }).getAttribute('data-badge-follows'));
    expect((await field('follows').locator('option').evaluateAll((options) => options.map((option) => option.value))).sort().join() === JSON.parse(betaScales).sort().join() && await field('follows').inputValue() === 'one' && await bySizes() === '' && await marked() === '', 'its temperature can follow the size of the graph in every way a law can say, and does not until asked');
    await field('beta').fill('4.06525'); await field('follows').selectOption('plus_log_N'); await field('r').fill('0.5934');
    expect(await follows() === '{"scale":"plus_log_N","r":0.5934}' && await field('fourfold').inputValue() === '0.8226' && await bySizes() === 'N=64 \u03b2 3.24N=256 \u03b2 4.07N=1,024 \u03b2 4.89N=4,096 \u03b2 5.71', `its ratio is typed, and the beta of each size is told: ${await follows()}, ${await bySizes()}`);
    expect(await marked() === '64:3.24262 256:4.06525 1024:4.88788 4096:5.7105' && (await page.textContent('.law-tip b')).endsWith('at 256 dots') && await field('r').isVisible(), `the thermometer marks which way it goes: ${await marked()}`);
    expect(await named(nameOf(await draft())) && nameOf(await draft()) !== BASE, 'and it is another law, with a name of its own');
    await field('r').fill('0.59340000000000001'); await page.waitForTimeout(120);
    expect(await field('r').isVisible() && await follows() === '{"scale":"plus_log_N","r":0.5934}', 'a number longer than its field does not put the balloon away');
    await field('fourfold').fill('0.5');
    expect(await follows() === '{"scale":"plus_log_N","r":0.360674}' && await field('r').inputValue() === '0.360674', `or it is given for four times the nodes: ${await follows()}`);
    await field('r').fill('4');
    expect((await bySizes()).startsWith('N=64 \u03b2 under 0'), `where a size has no temperature left it says so: ${await bySizes()}`);
    await field('follows').selectOption('power');
    expect(await follows() === '{"scale":"power","p":0.14}' && await field('fourfold').inputValue() === '1.214', `a power of N starts near what babe was measured to want: ${await follows()}`);
    await field('fourfold').fill('2'); await field('fourfold').fill('-1');
    expect(await follows() === '{"scale":"power","p":0.5}' && await field('fourfold').getAttribute('aria-invalid') === 'true', `what cannot be is not taken: ${await follows()}`);
    await field('follows').selectOption('log_N');
    expect(await follows() === '{"scale":"log_N"}' && !(await field('fourfold').count()) && (await bySizes()).endsWith('N=4,096 \u03b2 6.1'), `the ways without a number ask for none: ${await follows()}, ${await bySizes()}`);
    await field('follows').selectOption('one'); await field('beta').fill('4');
    expect(!('beta_scale' in await heat()) && await marked() === '', 'and it is let go again');

    const bar = (await middle('[data-badge-where]')).box;
    await page.mouse.click(bar.x + 0.4 * bar.width, bar.y + bar.height / 2);
    expect((await heat()).locality === 0.4, `a tap on the bar at the top sets how many stay near: ${(await heat()).locality}`);
    await drag('[data-badge-where] .handle', 900, 0);
    expect((await heat()).locality === 0.99, `never all of them: ${(await heat()).locality}`);
    await drag('[data-badge-where] .handle', -900, 0);
    expect(!('locality' in await heat()), 'and none');

    const knob = async (at, to) => { const box = await page.locator('#customTerms [data-badge-moves] .handle').nth(at).boundingBox(), whole = (await middle('[data-badge-moves]')).box; await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2); await page.mouse.down(); await page.mouse.move(whole.x + to * whole.width, box.y + 4, { steps: 8 }); await page.mouse.up(); };
    await knob(0, 0.3);
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.3, delete: 0.425, swap: 0.275 }), `the left slider parts new links from swaps: ${JSON.stringify(await mix())}`);
    await knob(1, 0.8);
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.3, delete: 0.2, swap: 0.5 }), `the right one swaps from cuts: ${JSON.stringify(await mix())}`);
    await knob(0, 0); await knob(1, 1);
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.001, delete: 0.001, swap: 0.998 }), `one at each side: swaps, and a trace of the others: ${JSON.stringify(await mix())}`);
    await knob(1, 0);
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.001, delete: 0.999, swap: 0 }), `both at the left: cuts: ${JSON.stringify(await mix())}`);
    await knob(1, 1); await knob(0, 1);
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.999, delete: 0.001, swap: 0 }), `both at the right: new links: ${JSON.stringify(await mix())}`);
    await field('even').click();
    expect(JSON.stringify(await mix()) === JSON.stringify({ add: 0.5, delete: 0.5, swap: 0 }), `as many cuts as new links: ${JSON.stringify(await mix())}`);
    await page.keyboard.press('Escape');

    await page.click('#customReset');
    expect(await named(BASE) && JSON.stringify((await draft()).terms) === JSON.stringify(SPEC.terms), 'as it was');
    await page.focus('#customTerms [data-part="term:square_edge_overlap"]'); await page.keyboard.press('ArrowUp'); await page.keyboard.press('ArrowUp');
    expect(!(await card('[data-badge-end]').count()) && (await weights()).square_edge_overlap > 1 && await page.evaluate(() => document.activeElement.getAttribute('data-part')) === 'term:square_edge_overlap', `the keys move it too, and it stays in hand: ${(await weights()).square_edge_overlap}`);
    const mine = await draft();
    expect(await named(nameOf(mine)), 'its name follows');
    const [file] = await Promise.all([page.waitForEvent('download'), page.click('#customTerms [data-badge-do="json"]')]), saved = JSON.parse(fs.readFileSync(await file.path(), 'utf8'));
    expect(file.suggestedFilename() === `${inFour(nameOf(mine))}.json` && saved.law === nameOf(mine) && JSON.stringify(saved.spec) === JSON.stringify({ terms: mine.terms, dynamics: { beta: mine.dynamics.beta, move_mix: mine.dynamics.move_mix } }), `its file is the law on the card and nothing else: ${JSON.stringify(saved.spec)}`);
    await page.waitForFunction(() => !document.querySelector('#customRun').disabled, null, { timeout: 10000 });
    await page.evaluate(() => { document.querySelector('#customRun').onclick(); });
    await page.waitForFunction(() => document.querySelector('#customRunBox').textContent.includes('1 run queued'), null, { timeout: 10000 });
    expect(posted.length === 1 && posted[0].do === 'craft' && posted[0].from === BASE && JSON.stringify(posted[0].spec) === JSON.stringify(mine), `and it is what is run: ${JSON.stringify(posted)}`);
    await page.waitForFunction(() => document.querySelector('#customCheck').textContent.includes('this folder has run this law before'), null, { timeout: 10000 }).catch(() => failures.push('and it says that it has run'));
    expect(await named(nameOf(mine)) && await page.waitForSelector('#customTerms [data-badge-end="torus:9"]', { timeout: 10000 }).then(() => true, () => false) && (await page.textContent('#customLaws')).includes(inFour(nameOf(mine))), 'once it has run the card says what it became, and its runs stand underneath');
    expect(checked.every((spec) => { const m = spec.dynamics.move_mix; return m.add > 0 && m.delete > 0 && m.swap >= 0 && Math.abs(m.add + m.delete + m.swap - 1) < 1e-9 && (spec.dynamics.locality || 0) < 1 && spec.terms.every((term) => term.coeff.c0 !== 0); }), 'no slider makes what is no law');

    const ready = () => page.evaluate(() => !document.querySelector('#customRun').disabled), coolness = () => page.evaluate(() => [...document.querySelectorAll('#customCoolFrom, #customCoolOver')].map((one) => one.value).join());
    await page.click('#customCool');
    expect(await coolness() === '1,1000' && await named(nameOf(mine)), `cooling begins four times as hot, and the law keeps its name: ${await coolness()}`);
    await page.fill('#customCoolFrom', '4');
    expect(!(await ready()) && (await page.textContent('#customCoolSaid')).includes('hotter than the law'), 'one that is not hotter cannot be run, and it says why');
    await page.fill('#customCoolFrom', '0.5'); await page.fill('#customCoolOver', '2000');
    expect(await ready() && await page.evaluate(() => document.activeElement.id) === 'customCoolOver', 'one that is hotter can');
    await page.evaluate(() => { document.querySelector('#customRun').onclick(); }); await page.waitForFunction(() => !document.querySelector('#customRun').disabled, null, { timeout: 10000 });
    expect(posted.length === 2 && JSON.stringify(posted[1].cooling) === JSON.stringify({ from_beta: 0.5, over_sweeps: 2000 }) && !posted[0].cooling && JSON.stringify(posted[1].spec) === JSON.stringify(posted[0].spec), `it goes with the runs and not with the law: ${JSON.stringify(posted[1])}`);
    expect((await page.textContent('#customLaws')).includes('cooled from beta 0.5 over 2,000 sweeps'), 'a run says that it was cooled');
    await page.click('#customCool');
    expect(!(await page.locator('#customCoolFrom').count()), 'it is let go again');
    await page.evaluate(async () => { window.GSD_CUSTOM.upload(JSON.stringify({ spec: { terms: window.GSD_CUSTOM.draft().terms, dynamics: { beta: 4, cooling: { from_beta: 2, over_sweeps: 30 }, move_mix: { add: 0.5, delete: 0.5 } } } }), 'cooled.json'); });
    expect(await coolness() === '2,30' && !(await draft()).dynamics.cooling, `a file from before that cools its law gives the cooling to its runs: ${await coolness()}`);

    const phone = await opened({ viewport: { width: 380, height: 760 }, hasTouch: true, isMobile: true });
    await phone.tap('#customTerms [data-badge-term="triangle_count"] .glyph', { force: true });
    expect(await phone.evaluate(() => window.GSD_CUSTOM.draft().terms.some((term) => term.op === 'triangle_count') && !document.querySelector('.law-tip').hidden && document.querySelector('.law-tip').getBoundingClientRect().top >= document.querySelector('#customTerms .law-badge').getBoundingClientRect().bottom), 'on a phone a tap puts a term on, and what is told stands under the card');
  } finally { await browser.close(); }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
}
main().catch((err) => { console.log('FAIL ' + err.stack); process.exitCode = 1; });
