process.env.TZ = 'Europe/Amsterdam';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const uiDir = process.argv[2];

function makeClassList() {
  const set = new Set();
  return { add: (c) => set.add(c), remove: (c) => set.delete(c),
           contains: (c) => set.has(c), toggle: (c) => set.has(c) ? set.delete(c) : set.add(c) };
}

function makeElement(tag) {
  const node = {
    tagName: String(tag || 'div').toUpperCase(),
    attributes: {}, children: [], dataset: {}, style: {},
    classList: makeClassList(), _text: '', _html: '',
    get innerHTML() { return this._html; },
    set innerHTML(value) { this._html = String(value); },
    get textContent() {
      return this._text + this.children.map((c) => (c && c.textContent) || String(c || '')).join('');
    },
    set textContent(value) { this._text = String(value); this.children = []; },
    setAttribute(name, value) { this.attributes[name] = String(value); },
    getAttribute(name) { return this.attributes[name] ?? null; },
    removeAttribute(name) { delete this.attributes[name]; },
    append(...kids) { kids.forEach((k) => this.children.push(k)); },
    appendChild(k) { this.children.push(k); return k; },
    addEventListener() {}, removeEventListener() {}, remove() {},
    querySelectorAll(selector) { return collect(this, selector); },
    querySelector(selector) { return collect(this, selector)[0] || null; },
  };
  return node;
}

function collect(root, selector) {
  const wanted = String(selector).toUpperCase();
  const found = [];
  (function walk(node) {
    (node.children || []).forEach((child) => {
      if (!child || typeof child !== 'object') return;
      if (child.tagName === wanted) found.push(child);
      walk(child);
    });
  })(root);
  return found;
}

const elements = new Map();
const documentStub = {
  getElementById: (id) => {
    if (!elements.has(id)) elements.set(id, makeElement('div'));
    return elements.get(id);
  },
  createElement: makeElement,
  createTextNode: (text) => ({ tagName: '#text', textContent: String(text), children: [], attributes: {} }),
  createElementNS: (ns, tag) => makeElement(tag),
  addEventListener() {}, removeEventListener() {},
  documentElement: makeElement('html'),
  body: makeElement('body'),
  querySelector: () => null, querySelectorAll: () => [],
  title: '', readyState: 'complete',
  scripts: [{ src: 'http://127.0.0.1:8765/assets/system.js?v=219' }],
};

const sandbox = {
  console,
  setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 0, clearInterval: () => {},
  Math, Date, JSON, Number, String, Array, Object, Boolean, Error, RangeError,
  Set, Map, Intl, isNaN, isFinite, parseFloat, parseInt, encodeURIComponent,
  decodeURIComponent, URLSearchParams, URL, Promise, devicePixelRatio: 1,
  document: documentStub,
  location: { href: 'http://127.0.0.1:8765/', pathname: '/', search: '', hash: '' },
  history: { pushState() {}, replaceState() {} },
  requestAnimationFrame: (fn) => { fn(0); return 1; }, cancelAnimationFrame: () => {},
  fetch: () => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}),
                                 text: () => Promise.resolve('') }),
  getComputedStyle: () => ({ getPropertyValue: () => '#123456' }),
  addEventListener() {}, removeEventListener() {}, dispatchEvent: () => true,
  CustomEvent: class { constructor(type, init) { this.type = type; this.detail = (init || {}).detail; } },
  scrollTo() {}, alert() {},
  matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
  localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
  navigator: { clipboard: null },
  GSD_UI_CONFIG: { basePath: '', buildNumber: '219', runtimeFingerprint: 'test',
                    runtimeShort: 'test', homeHref: '/' },
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

const candidateGetElement=documentStub.getElementById;
documentStub.getElementById=id=>id==='gsdSystemHeader'?null:candidateGetElement(id);
vm.runInContext(fs.readFileSync(path.join(uiDir,'system.js'),'utf8'),sandbox,{filename:'system.js'});
documentStub.getElementById=candidateGetElement;

const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
const inline = [...page.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)]
  .map((m) => m[1])
  .sort((a, b) => b.length - a.length)[0];

const failures = [];
function check(label, fn) {
  try { fn(); } catch (error) { failures.push(`${label}: ${error && error.message}`); }
}

check('load candidate page script', () => {
  const source = inline.replace('__GSD_BASE_PATH_JSON__', '""');
  try { vm.runInContext(source, sandbox, { filename: 'candidate.html' }); }
  catch (error) { if (!sandbox.renderLawScore) throw error; }
});

check('956, 1081: a law opened with its tab named opens on that tab, the register\u2019s on the chains with what the dex records folded open', () => {
  const shown = (search, pathname = '/candidate') => {
    const other = { ...sandbox, location: { ...sandbox.location, search, pathname } };
    other.window = other; other.globalThis = other;
    vm.createContext(other);
    try { vm.runInContext(inline.replace('__GSD_BASE_PATH_JSON__', '""'), other, { filename: 'candidate.html' }); }
    catch (error) { if (!other.renderLawScore) throw error; }
    if (vm.runInContext('LAW_ASKED', other) !== 'ab') throw new Error(`${pathname}${search} asks for the law ${vm.runInContext('LAW_ASKED', other)}`);
    return `${vm.runInContext('lawTabShown', other)}:${vm.runInContext('DEX_OPEN', other) ? 'open' : 'folded'}`;
  };
  for (const [at, under] of [['/law/ab', ''], ['/research/law/ab/', '']]) shown(under, at);
  if (shown('?tab=dex', '/law/ab') !== 'chains:open') throw new Error('the law\u2019s own address names its tab too');
  const found = [shown('?candidate=ab&tab=dex'), shown('?candidate=ab&tab=nowhere'), shown('?candidate=ab'), shown('?candidate=ab&dex=4096&tab=flow'), shown('?candidate=ab&tab=flow')];
  if (found.join('|') !== 'chains:open|chains:folded|chains:folded|chains:open|flow:folded') throw new Error(`the tab a link names is the tab it opens on, a link to the dex the chains with the dex\u2019s readings open: ${found.join('|')}`);
});

check('the page says how the law moves, near its top: temperature, locality and the global moves (2026-11-14 12:14)', () => {
  const text = (node) => String(node.textContent);
  const spec = { init: 'empty', dynamics: { kind: 'equilibrium', beta: 0.184275, locality: 0.887362, sweeps: 33,
    move_mix: { add: 0.262707, delete: 0.262707, swap: 0.474586 } } };
  const warm = text(sandbox.lawDynamicsBlock({ spec, regime: 'equilibrium' }, {}));
  for (const needle of ['beta 0.184275', 'a temperature of 5.42667', 'locality', '0.887362: 88.7% of the moves are local',
                        'other 11.3% are global', 'add 26.3%', 'swap 47.5%', '33 a chain']) {
    if (!warm.includes(needle)) throw new Error(`the dynamics block lacks "${needle}": ${warm}`);
  }
  const cold = text(sandbox.lawDynamicsBlock({ spec: { dynamics: { beta: 0.5, zero_temperature: true, sweeps: 30 } },
                                              regime: 'zero_temperature' }, {}));
  if (!cold.includes('zero: a move is taken only if it does not raise the energy') || !cold.includes('0.5, is not used')) {
    throw new Error(`a zero-temperature law does not say its beta is unused: ${cold}`);
  }
  if (!cold.includes('0, the default: every move is global') || !cold.includes('add 42.5%')) {
    throw new Error(`a law at the default locality and move mix does not write them out: ${cold}`);
  }
  const given = text(sandbox.lawDynamicsBlock({ spec: { dynamics: {} } }, { law_dynamics: { locality: 0.25, beta: 1,
    zero_temperature: false, move_mix: { add: 0.5, delete: 0.5, swap: 0 }, sweeps: 40 } }));
  if (!given.includes('0.25: 25.0% of the moves are local')) throw new Error(`the resolved record is not read: ${given}`);
});

check('the heading is the readable identity, not a static label', () => {
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  if (/el\('h1',\{\},'candidate '/.test(page)) {
    throw new Error('the heading is still the static word "candidate"');
  }
  if (!page.includes('c.ensemble_code')) throw new Error('the heading does not use the ensemble code');
});

check('the heading names the law C<n> ffff~ffffffff~ffff, its study code kept as history, and the identity line its hashes and their matches', () => {
  const law = '5e86ff156c3a4b2d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d';
  if (sandbox.window.GSD_SYSTEM.lawName(law) !== 'C0 5e86~3e2f1a0b~7c6d') throw new Error(`no hash name: ${sandbox.window.GSD_SYSTEM.lawName(law)}`);
  if (sandbox.window.GSD_SYSTEM.lawName(law, 4) !== 'C4 5e86~3e2f1a0b~7c6d') throw new Error('the class number is not drawn');
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  if (page.includes('data-gsd-law')) throw new Error('the heading still carries the class in front of the name');
  if (sandbox.candidateCode({ ensemble_code: 'G-917', campaign_id: '3' }, {}) !== 'C3-G917') throw new Error('no C code');
  if (sandbox.candidateCode({ ensemble_code: 'G-917' }, { campaign_id: '1' }) !== 'C1-G917') throw new Error('the payload campaign is not used');
  if (sandbox.candidateCode({ candidate_id: 'abc' }, { campaign_id: '1' }) !== null) throw new Error('a law with no graph got a code');
  const line = sandbox.lawIdentityLine({ candidate_id: '6f364db7b709' }, {
    law_hash: '6f364db7b709', function_hash: '78be0f36215807cdbf2344d9', same_law_in: ['5', '6'],
    same_function: [{ campaign_id: '1', candidate_id: 'aa11', ensemble_code: 'G-17' }], same_function_count: 3 });
  const text = String(line.textContent || '');
  for (const want of ['law 6f364db7b709', 'function 78be0f36215807cdbf2344d9', 'the same law in campaign 5, campaign 6',
                      'the same function as C0 aa11', 'and 2 more']) {
    if (!text.includes(want)) throw new Error(`the identity line lacks "${want}": ${text}`);
  }
  const as = { campaign: '15', label: 'S178-C15-G73' };
  if (sandbox.candidateCode({ ensemble_code: 'G-1', campaign_id: '17' }, { campaign_id: '17', pushed_as: as }) !== 'S178-C15-G73') {
    throw new Error('894: a law the N-push runs again keeps the code it was pushed with');
  }
  const pushed = String(sandbox.lawIdentityLine({ candidate_id: '8addbb0c', campaign_id: '17' },
    { law_hash: '8addbb0c', same_law_in: ['13', '15'], same_function: [] }, as).textContent || '');
  if (!pushed.includes('run again by the N-push in campaign 17; its home campaign 15')) throw new Error(`the push campaign's page does not say its home: ${pushed}`);
  const reading = String(sandbox.beingReadLine([{ n: 262144, campaign: '17', runs: 16, done: 14, running: 2, read: 0, probing: 4, waiting: 10,
    probe_seconds: 986, first_due_utc: '2026-11-27T13:52:00Z' }, { n: 65536, campaign: '17', runs: 16, done: 16, read: 16, probing: 0, waiting: 0 }]).textContent || '');
  for (const want of ['being read: ', 'N=262,144 in campaign 17: 14 of 16 runs done, 0 read, 4 being probed and 10 waiting for a probe',
                      'a probe takes about 16 min at this size', 'the next reading due about 14:52']) {
    if (!reading.includes(want)) throw new Error(`896: the size being read is not said: ${reading}`);
  }
  if (reading.includes('65,536') || sandbox.beingReadLine([]) !== null) throw new Error('a size fully read is not being read');
  const alone = String(sandbox.lawIdentityLine({ candidate_id: 'x' }, { law_hash: 'x', function_hash: 'f', same_law_in: [], same_function: [] }).textContent || '');
  if (!alone.includes('no other law, in any campaign, is this function')) throw new Error(`an unmatched function is not said: ${alone}`);
});

const GIB = 2 ** 30;
const sizeRow = (n, ran, median, seeds, told, bytes, extra = {}) => Object.assign({ n, ran, seconds: ran && median != null ? [median * 0.9, median, median * 1.2] : null, seeds,
  runs: seeds, untimed: 0, told: ran && median != null ? null : { n, reason: told != null ? 'told' : 'its first size', seconds: told, moves_a_node: 1920, from_n: 4096, basis: 'this folder\'s runs of its density' }, edges: 7 * n, needs_bytes: bytes, held_bytes: ran ? bytes : null, fits: true }, extra);
const START_COSTS = { contract: 'gsd-start-costs-7', said: 'each start its own cost', room_bytes: 68 * GIB,
  rungs: [{ n: 1024, seeds: 9, by_start: { empty: 3, given: 3, bcc: 3 } }, { n: 4096, seeds: 12, by_start: { empty: 3, given: 3, bcc: 6 } }],
  fit: { base_bytes: 0.23 * GIB, bytes_an_edge: 147, seeds: 24, worst_ratio: 1.67, from_n: 1024 },
  starts: [{ start: 'empty', reach: null,
             sizes: [sizeRow(1024, true, 0.3, 3, 0.3, 0.2 * GIB), sizeRow(4096, true, 4, 3, 4, 0.3 * GIB), sizeRow(16384, false, null, 0, 16, 0.5 * GIB)] },
           { start: 'given', reach: 16384,
             sizes: [sizeRow(1024, true, null, 3, null, 0.2 * GIB, { untimed: 3 }), sizeRow(4096, true, 6, 3, 6, 0.3 * GIB), sizeRow(16384, false, null, 0, 24, 0.6 * GIB)] },
           { start: 'bcc', reach: 4096,
             sizes: [sizeRow(1024, true, 5, 3, 1.25, 0.25 * GIB), sizeRow(4096, true, 80, 6, 80, 0.4 * GIB, { runs: 9, untimed: 2, needs_bytes: 0.5 * GIB }),
                     sizeRow(16384, false, null, 0, 5120, 90 * GIB, { fits: false })] }] };
const START_PAGE = { focus: true, start_costs: START_COSTS, reach: { rooms: { both: 68 * GIB } },
  runs: { words: { whole: 'its run has ended and is kept', waiting: 'waiting for a worker: not begun', running: 'running now' },
    sizes: [{ n: 4096, typical_seconds: 40, probe_seconds: 2, seeds: [{ start: 'bcc', seed: 7, state: 'whole' }, { start: 'bcc', seed: 8, state: 'waiting' }, { start: 'given', seed: 9, state: 'running', seconds: 3, typical_seconds: 6 }] },
            { n: 65536, seeds: [{ start: 'bcc', seed: 3, state: 'running' }] }] },
  cost: { sizes: [{ n: 1024, run: true, seed: { low: 6, high: 9, typical: 7, seeds: 3, priced: false, memory: { low: 0.3 * GIB, high: 0.4 * GIB, typical: 0.35 * GIB, seeds: 3, priced: false } } },
                  { n: 4096, run: true, seed: { low: 80, high: 140, typical: 95, seeds: 3, priced: false, memory: { low: 0.5 * GIB, high: 0.6 * GIB, typical: 0.55 * GIB, seeds: 3, priced: false } } },
                  { n: 16384, run: false, seed: { low: 900, high: 9000, typical: 5200, seeds: 0, priced: true, from: [1024, 4096], memory: { low: 80 * GIB, high: 95 * GIB, typical: 90 * GIB, seeds: 0, priced: true, from: [1024, 4096] } } }] },
  starts: { empty: 'empty', given: 'random', bcc: 'bcc' } };

check('1081, 1091: a start at a size is one cell: its time a seed, the memory a seed of it holds and its own seeds under way', () => {
  const text = (node) => String(node.textContent);
  if ([sandbox.cellTime(0.3), sandbox.cellTime(0.01), sandbox.cellTime(4), sandbox.cellTime(null)].join('|') !== '0.3 s|<0.1 s|4.0 s|?') {
    throw new Error(`1081: a chain under ten seconds is said to a tenth, never as 0 s: ${[sandbox.cellTime(0.3), sandbox.cellTime(0.01), sandbox.cellTime(4)].join('|')}`);
  }
  const seedsOf = (start, n) => sandbox.seedsGoing(START_PAGE, start, n).map((seed) => `${seed.seed}:${seed.state}`).join(' ');
  if (seedsOf('bcc', 4096) !== '8:waiting' || seedsOf('given', 4096) !== '9:running' || seedsOf('bcc', 1024) !== '' || seedsOf('empty', 4096) !== '') {
    throw new Error(`1123: a seed under way stands under its own start and no other: ${seedsOf('bcc', 4096)} | ${seedsOf('given', 4096)} | ${seedsOf('empty', 4096)}`);
  }
  const bcc = START_COSTS.starts[2], rows = sandbox.startRows(START_COSTS).get('bcc');
  const ran = sandbox.startCell(START_PAGE, bcc, rows.get(4096), 4096, null);
  if (ran.attributes['data-start'] !== 'bcc' || ran.attributes['data-n'] !== '4096' || !text(ran).includes('6 seeds') || !text(ran).includes('0.40 GiB')) {
    throw new Error(`1081: a size run says its time, its seeds and its memory: ${text(ran)}`);
  }
  const counter = nodesWhere(ran, (n) => String((n.attributes || {}).class || '').split(/\s+/).includes('size-seeds'))[0];
  if (!counter || counter.attributes['data-seeds'] !== '6' || text(counter) !== '6 seeds' || /\(6\)/.test(text(ran))) {
    throw new Error(`1121: a start's cell counts its seeds in words of its own, never a number in brackets: ${text(ran)}`);
  }
  const one = sandbox.startCell(START_PAGE, bcc, { ...rows.get(4096), seeds: 1 }, 4096, null);
  if (!text(one).includes('1 seed') || text(one).includes('1 seeds')) throw new Error(`1121: one seed is one seed: ${text(one)}`);
  for (const want of ['2 seeds with no time recorded left out', 'a seed of it held 0.40 GiB here, the most 0.50 GiB']) {
    if (!String(ran.attributes.title).includes(want)) throw new Error(`1081: the cell does not keep "${want}" for a pointer resting on it: ${ran.attributes.title}`);
  }
  const barsOf = (cell) => nodesWhere(cell, (n) => String((n.attributes || {}).class || '').split(/\s+/).includes('rung-seed'));
  const countOf = (cell) => nodesWhere(cell, (n) => String((n.attributes || {}).class || '').split(/\s+/).includes('start-count')).map(text).join('|');
  if (barsOf(one).map((n) => n.attributes['data-seed']).join(' ') !== '8' || countOf(one) || !String(barsOf(one)[0].attributes.title).includes('seed 8 of bcc: waiting for a worker') || /random|bcc/.test(text(one))) {
    throw new Error(`1094: of three seeds at the most, one not read yet is a bar in its own start's cell, with no name beside it: ${barsOf(one).map((n) => n.attributes.title).join('|')}`);
  }
  if (barsOf(ran).length || countOf(ran) !== '1 waiting' || /random|bcc/.test(text(ran))) {
    throw new Error(`1150: of more than three seeds a cell counts those not read yet and draws no bar: ${countOf(ran)} | ${barsOf(ran).length}`);
  }
  const ahead = sandbox.startCell(START_PAGE, bcc, rows.get(16384), 16384, null);
  const memory = nodesWhere(ahead, (n) => String((n.attributes || {}).class || '').includes('size-memory'))[0];
  if (!/^~/.test(text(ahead)) || !String(memory.attributes.class).includes('size-no-fit') || !text(memory).startsWith('~90.0 GiB') || !String(ahead.attributes.title).includes('it does not fit the push’s room')) {
    throw new Error(`1081: a size not run is priced from the trend, and one that does not fit says so: ${text(ahead)} | ${ahead.attributes.title}`);
  }
  const untimed = sandbox.startCell(START_PAGE, START_COSTS.starts[1], sandbox.startRows(START_COSTS).get('given').get(1024), 1024, null);
  if (!text(untimed).startsWith('no time') || !String(untimed.attributes.title).includes('3 seeds ran with no time recorded')) throw new Error(`1081: a chain with no time recorded says so, never 0 s: ${text(untimed)}`);
  if (text(sandbox.startCell(START_PAGE, bcc, undefined, 262144, null)) !== '—') throw new Error('1081: a size the start has no row for is a dash');
  const begun = sandbox.startCell(START_PAGE, bcc, undefined, 65536, null);
  if (!text(begun).startsWith('—') || barsOf(begun).length !== 1 || !String(begun.attributes.title).includes('no seed of it read here yet')) {
    throw new Error(`1094: a seed of a start under way at a size with no reading yet has its bar in that cell: ${text(begun)}`);
  }
  const bare = (row) => { const cell = sandbox.startCell(START_PAGE, bcc, row, row.n, null); return `${text(nodesWhere(cell, (n) => String((n.attributes || {}).class || '').includes('size-memory'))[0])}|${cell.attributes.title}`; };
  if (!bare({ ...rows.get(16384), needs_bytes: null }).startsWith('—|') || !bare({ ...rows.get(4096), needs_bytes: null, held_bytes: null }).startsWith('—|')) throw new Error('1094: with no memory recorded and no price yet the cell is a dash, never a guess');
});

check('1081: a seed’s time and its memory are each a chart over N, a line a start, the sizes priced dashed, the push’s room on the memory', () => {
  const block = sandbox.sizesCharts(START_PAGE);
  const boxes = nodesWhere(block, (n) => (n.attributes || {})['data-size-chart']);
  if (boxes.map((n) => n.attributes['data-size-chart']).join(' ') !== 'time memory') throw new Error('1081: the time and the memory are not two charts side by side');
  const [time, memory] = boxes.map((n) => String(n.innerHTML));
  if (!/id="sizeTimeChart"/.test(time) || !/id="sizeMemoryChart"/.test(memory)) throw new Error('1081: the charts are not named');
  const lines = (svg) => [...svg.matchAll(/data-size-line="([^"]+)"/g)].map((m) => m[1]).join(' ');
  if (lines(time) !== 'empty given bcc' || lines(memory) !== 'empty given bcc') throw new Error(`1123: each chart draws a line a start: ${lines(time)} | ${lines(memory)}`);
  if ((time.match(/class="trend-ran"/g) || []).length !== 2 || (time.match(/class="trend-ahead"/g) || []).length !== 3) {
    throw new Error(`1081: the time chart draws the sizes run solid and the sizes priced dashed: ${(time.match(/class="trend-ran"/g) || []).length} solid, ${(time.match(/class="trend-ahead"/g) || []).length} dashed`);
  }
  if (!memory.includes('class="size-guide"') || !memory.includes('the push’s room, 68.0 GiB')) throw new Error('1081: the memory chart does not draw the room a push may use');
  if (!memory.includes('>1 GiB<') || !memory.includes('>64 GiB<')) throw new Error(`1081: the memory axis does not step by four, as N does: ${[...memory.matchAll(/class="trend-tick" text-anchor="end">([^<]+)</g)].map((m) => m[1]).join(' ')}`);
  if (time.includes('rest of the machine') || memory.includes('rest of the machine')) throw new Error('1081: the rest of the machine is still drawn');
  if (sandbox.sizesCharts({}) !== null) throw new Error('1081: a law with nothing run draws no chart');
  const said = String(sandbox.sizesSaid(START_COSTS).textContent);
  if (!said.includes('fitted on 24 seeds of every start from N=1,024: 0.23 GiB and 147 bytes an edge') || !said.includes('queues one seed of that start alone')) throw new Error(`1081: what a seed’s memory is priced from is not said: ${said}`);
});

check('922: a trend is derived from the numbers the chains\u2019 plots already draw', () => {
  const cell = (mean, se, seeds, of) => ({ mean, se, seeds, of, values: [] });
  const rungs = [
    { n: 4096, empty: { d_s: cell(2.0, 0.05, 3, 3), d_V: cell(2.0, 0.02, 3, 3), d_w: cell(2.0, 0.01, 2, 3), d_B: cell(null, null, 0, 3),
                        mean_degree: cell(4.01, 0, 3, 3), reach: cell(20, 0, 3, 3), moved: cell(0.4, 0, 3, 3) } },
    { n: 1024, empty: { d_s: cell(1.9, 0.1, 3, 3), d_V: cell(2.1, 0.02, 3, 3), d_w: cell(2.0, 0.01, 1, 3), d_B: cell(1.8, 0.2, 3, 3),
                        mean_degree: cell(4.0, 0, 3, 3), reach: cell(10, 0, 3, 3) } }];
  sandbox.tcDeriveTrends(rungs);
  const top = rungs[0].empty, low = rungs[1].empty, near = (a, b) => Math.abs(a - b) < 1e-9;
  if (!near(top.step_d_s.mean, 0.1) || !near(top.step_d_V.mean, -0.1) || top.step_d_B !== undefined) throw new Error('a probe\u2019s change is its value less the value at the size below, where both read');
  if (low.step_d_s !== undefined || low.d_reach !== undefined || low.step_degree !== undefined) throw new Error('the smallest size has no size below it');
  if (!near(top.spread_d_s.mean, 0.05) || low.spread_d_w !== undefined) throw new Error('the spread is the seeds\u2019 standard error, and one seed has none');
  if (!near(top.read_d_w.mean, 2 / 3) || !near(top.read_d_B.mean, 0) || !near(low.read_d_B.mean, 1)) throw new Error('the share read is the seeds that read of the seeds run');
  if (!near(top.step_degree.mean, 0.01) || !near(top.einstein_gap.mean, 0) || !near(low.einstein_gap.mean, 1.9 - 2.1)) throw new Error('the degree\u2019s change and the gap of d_s to 2 d_V / d_w');
  if (!near(top.d_reach.mean, 2)) throw new Error(`a reach that doubles while N grows fourfold implies two dimensions: ${top.d_reach && top.d_reach.mean}`);
  const one = (key, extra) => Object.assign({ key, label: key, about: 'x' }, extra || {});
  const series = { empty: [{ n: 1024 }] }, hollow = { empty: [] };
  const names = sandbox.TC_CHAINS ? null : null;
  const lacks = (q, rs) => { const all = {}, none = {}; vm.runInContext('TC_CHAINS.map((ch) => ch.key)', sandbox).forEach((k) => { all[k] = k === 'empty' ? series.empty : []; none[k] = []; });
    const found = sandbox.tcMissing(rs, q, all, none); return found ? String(found.textContent) : null; };
  const deep = [{ n: 1024, empty: {} }, { n: 262144, empty: {} }, { n: 1048576, empty: { d_s: cell(null, null, 0, 3) } }];
  if (lacks(one('triangles_per_node', { maxN: 262144 }), deep) !== 'N=262,144: not read yet; N=1,048,576: not computed above N=262,144') {
    throw new Error(`922: a plot says why it lacks a size: ${lacks(one('triangles_per_node', { maxN: 262144 }), deep)}`);
  }
  if (lacks(one('d_s', { probe: true }), deep) !== 'N=262,144: not read yet; N=1,048,576: refused on every seed') throw new Error(`922: a probe refused on every seed says so: ${lacks(one('d_s', { probe: true }), deep)}`);
  const read = [{ n: 1024, empty: {} }, { n: 1048576, empty: { mean_degree: cell(6, 0, 3, 3) } }, { n: 4194304, empty: { mean_degree: cell(6, 0, 3, 3) } }];
  if (lacks(one('triangles_per_node', { counted: true }), read) !== 'N=1,048,576: not counted on this reading: read under an earlier ceiling, or past the census’s work budget; N=4,194,304: not computed above N=1,048,576') {
    throw new Error(`960: a count says the census's ceiling the server gives, and a size read under an earlier one: ${lacks(one('triangles_per_node', { counted: true }), read)}`);
  }
  if (lacks(one('einstein', { derived: true }), deep.slice(0, 2)) !== 'N=262,144: a number it is made from is missing') throw new Error('922: a derived number says what it lacks');
  if (lacks(one('mean_degree'), deep.slice(0, 1)) !== null) throw new Error('922: a plot that lacks no size says nothing');
  const table = sandbox.trendTable(rungs);
  const text = String(table.textContent);
  if (!text.includes('N=4,096') || text.indexOf('N=4,096') > text.indexOf('N=1,024')) throw new Error(`the table has the largest size first: ${text.slice(0, 200)}`);
});

check('995: a size whose seeds did not all settle says so with its reason, and its failure on hover', () => {
  const cell = (mean, se, seeds, of) => ({ mean, se, seeds, of, values: [] });
  const block = { refused: 'NOT_AT_REST', certified: 1, of: 3, seeds: '1 of 3', words: 'refused: not at rest (1 of 3 seeds certified)',
    why: [{ code: 'NOT_AT_REST', detail: 'the late descent is 4.1% of the whole, over 1%' }] };
  const withheld = () => ({ mean: null, se: null, seeds: 0, of: 3, values: [], rung_refused: 'NOT_AT_REST' });
  const refusedSide = { d_s: withheld(), d_V: withheld(), d_B: withheld(), d_w: withheld(), mean_degree: withheld(), reach: withheld(), refused_rung: block };
  const rungs = [{ n: 1024, empty: { d_s: cell(1.9, 0.1, 3, 3), d_V: cell(2.0, 0.1, 3, 3), d_B: cell(2.0, 0.2, 3, 3), d_w: cell(2.0, 0.1, 3, 3),
                                     mean_degree: cell(4.0, 0, 3, 3), reach: cell(10, 0, 3, 3) } },
                 { n: 16384, empty: refusedSide }];
  const series = {}, hollow = {};
  vm.runInContext('TC_CHAINS.map((ch) => ch.key)', sandbox).forEach((k) => { series[k] = k === 'empty' ? [{ n: 1024 }] : []; hollow[k] = []; });
  const said = 'N=16,384: refused: not at rest (1 of 3 seeds certified)';
  [['d_s', true], ['d_V', true], ['d_B', true], ['d_w', true], ['mean_degree', false]].forEach(([key, probe]) => {
    const box = sandbox.tcMissing(rungs, Object.assign({ key, label: key, about: 'x' }, probe ? { probe: true } : {}), series, hollow);
    if (!box || String(box.textContent) !== said) throw new Error(`${key}: a refused size is said as its refusal, not as unread: ${box && box.textContent}`);
    const span = box.children.find((c) => c && c.attributes && c.attributes.title);
    if (!span || !String(span.attributes.title).includes('4.1% of the whole, over 1%')) throw new Error(`${key}: the tooltip names the failure`);
  });
  sandbox.tcDeriveTrends(rungs);
  if (rungs[1].empty.read_d_s !== undefined) throw new Error('a refused size draws no share read: nothing was read there, so the share is not zero but absent');
  if (rungs[0].empty.read_d_s === undefined || rungs[0].empty.read_d_s.mean !== 1) throw new Error('a size read draws its share read');
  const note = sandbox.tcRefusedNote(rungs, { empty: 'empty' });
  if (!note || !String(note.textContent).includes('N=16,384: had not settled (1 of 3 seeds settled), from empty') || !String(note.textContent).startsWith('starts whose seeds had not all settled at a size: ringed in the plots')) {
    throw new Error(`the run's row lists each refused size: ${note && note.textContent}`);
  }
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  if (!page.includes('seeds read; ${p.s.of} of ${p.s.of} certified')) throw new Error('a point drawn across the sizes says its seeds are certified, never only "3 of 3 seeds"');
});

check('1145: a start whose run had not settled is drawn as measured, ringed and joined by a thin line, and never as a settled point', () => {
  const cell = (mean, se, seeds, of) => ({ mean, se, seeds, of, values: [] });
  const moving = (mean) => ({ mean: null, se: null, seeds: 0, of: 1, values: [], withheld: { mean, se: null, seeds: 1, unsettled: 'refused: not at rest (0 of 1 seeds certified)', reasons: {} } });
  const rungs = [{ n: 1024, empty: { mean_degree: cell(4.0, 0, 3, 3) } }, { n: 4096, empty: { mean_degree: moving(4.25), refused_rung: { refused: 'NOT_AT_REST', certified: 0, of: 1 } } }];
  const box = sandbox.tcAcross(rungs, { key: 'mean_degree', label: 'mean degree', about: 'x' }, { empty: 'from the empty graph', given: 'from its start' });
  const drawn = String(box.innerHTML), ringed = drawn.split('class="tc-moving"');
  if (ringed.length !== 2 || !ringed[1].includes('fill-opacity:.18') || !ringed[1].includes('N=4,096: 4.250; still moving when measured, on 1 seed: what it was then, not where it ends')) throw new Error(`a start still moving has its value and its own mark: ${drawn.slice(-900)}`);
  if (!drawn.includes('class="tc-moving-line"') || drawn.includes('class="tc-here"')) throw new Error('one settled point and one still moving are joined by the thin line, and no settled line is drawn to it');
  if (box.children.some((c) => c && String(c.textContent).includes('N=4,096'))) throw new Error('a size whose start is drawn is not listed as missing');
});

check('the flow chart is read before the screening table', () => {
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  const assemble = page.indexOf('root.append(tabs.bar, tabs.pane.chains, tabs.pane.flow, tabs.pane.curves, tabs.pane.run, tabs.pane.sizes, tabs.pane.record)');
  if (assemble < 0) throw new Error('921: the tabs are not assembled in an explicit order, the chains first and the run\u2019s record last');
  if (!page.includes('tabs.pane.record.append(thermSection, contextSection)')) throw new Error('the screening is not read before the context');
  if (!page.includes("'candidate context'")) {
    throw new Error('the middle section still has no heading');
  }
});

check('a partial channel carries its denominator, a complete one does not', () => {
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  if (/\bch\.id\+' valid'/.test(page)) throw new Error('the valid column is still present');
  if (!page.includes('seeds)`')) throw new Error('the seed denominator is not shown anywhere');
});


check('the chain mixing table shows R-hat beside its equilibrium value and the chains\' verdicts', () => {
  const app = makeElement('div');
  sandbox.renderChainMixing(app, [{ n: 64, diagnostics: { contract: 'rung-chain-mixing-3', seeds: 3,
    seeds_with_moments: 3,
    meeting_reading: { contract: 'meeting-reading-2', reading: 'disagreeing_while_moving', seeds: 3,
                    counts: { disagreeing_while_moving: 2, frozen: 0, converging: 1, agreeing: 0, not_enough_points: 0 } },
    chain_seconds: { empty: 1.2, given: 0.5 },
    observables: {
      energy_per_node: { split_rhat: 1.184, half_chains: 12, effective_samples_per_chain: 9.1,
                         equilibrium_rhat: 1.104, excess: 0.08 },
      mean_degree: { split_rhat: 1.01, half_chains: 12, effective_samples_per_chain: 9.1,
                     equilibrium_rhat: 1.104, excess: -0.094 },
      isolated_fraction: { split_rhat: null, half_chains: 0, effective_samples_per_chain: null,
                           equilibrium_rhat: null, excess: null } } } }]);
  const text = String(app.textContent);
  if (!text.includes('1.184') || !text.includes('+0.080')) throw new Error(`R-hat or its excess is missing: ${text}`);
  if (!text.includes('random and empty') || !text.includes('disagreeing while moving')) throw new Error('whether the random start agrees with empty is not beside it');
  if (!text.includes('not measured')) throw new Error('an observable with no moments reads as a value');
  if (!text.includes('1.2 / 0.5')) throw new Error('the chain time split is not shown');
  if (!text.includes('disagreeing while moving')) throw new Error('513: the reading of the chains at this rung is not shown');
  const empty = makeElement('div');
  sandbox.renderChainMixing(empty, []);
  if (String(empty.textContent)) throw new Error('an empty diagnostics list rendered something');
});

check('the dynamics line names the law\'s regime and its local moves', () => {
  const spec = { init: 'empty', dynamics: { kind: 'equilibrium', beta: 1, sweeps: 30,
    move_mix: { add: 0.45, delete: 0.45, swap: 0.1 }, locality: 0.99, zero_temperature: true } };
  const cold = sandbox.dynamicsLine({ spec, regime: 'zero_temperature', dynamics: 'equilibrium', complexity: 3,
                                        campaign_id: '7' }, {});
  const text = String(cold.textContent);
  if (!text.startsWith('zero temperature')) throw new Error(`the regime does not lead the line: ${text}`);
  if (!text.includes('locality 0.99 toggle') || !text.includes('zero temperature'))
    throw new Error(`the law's own dynamics are not listed: ${text}`);
  const plain = sandbox.dynamicsLine({ spec: { init: 'empty', dynamics: { beta: 2, sweeps: 30, move_mix: {} } },
                                       dynamics: 'equilibrium', complexity: 1, campaign_id: '7' }, {});
  const plainText = String(plain.textContent);
  if (!plainText.startsWith('equilibrium') || plainText.includes('locality') || plainText.includes('zero temperature'))
    throw new Error(`a law at the defaults reads as something else: ${plainText}`);
});

function nodesWhere(root, pred) {
  const out = [];
  (function walk(node) {
    (node.children || []).forEach((child) => {
      if (!child || typeof child !== 'object') return;
      if (pred(child)) out.push(child);
      walk(child);
    });
  })(root);
  return out;
}
const hasClass = (node, name) => String((node.attributes || {}).class || '').split(/\s+/).includes(name);
function chainStat(mean, se, extra = {}) {
  return { mean, se, seed_sd: se, seeds: mean === null ? 0 : 3, of: 3, values: mean === null ? [] : [mean, mean, mean], ...extra };
}
function chainRung(n, { course = true, reading = 'agreeing', reason = 'completed', givenShift = 0, zs = [6, 2, 1] } = {}) {
  const side = (shift) => ({
    mean_degree: chainStat(4 + shift, 0.01), energy_per_node: chainStat(-0.15 - shift / 10, 0.001),
    triangles_per_node: chainStat(0.01 + shift / 10, 0.001), squares_per_node: chainStat(0.7, 0.01),
    giant_fraction: chainStat(1, 0), kappa: chainStat(-0.06 - shift / 20, 0.002), reach: chainStat(Math.log2(n) / 2 + shift, 0.1),
    d_s: chainStat(1.7 - shift / 4, 0.05, { read: true }), d_V: chainStat(2.4, 0.06, { read: true }),
    d_B: chainStat(null, null, { read: true, refused: { NOT_POWER_LAW: 3 } }),
    d_w: chainStat(null, null, { read: true, refused: { EXPONENTIAL_GROWTH: 3 },
      withheld: { mean: 1.727, seeds: 3, values: [1.72, 1.73, 1.73], reasons: { EXPONENTIAL_GROWTH: 3 } } }),
  });
  const checks = zs.flatMap((z, i) => ['empty', 'given'].map((start) => ({ start, sweeps: 100 * 2 ** (i + 2), multiplier: 2 ** (i + 1), passed: z <= 3,
    failures: z <= 3 ? [] : [{ code: 'STATIONARITY_DRIFT', detail: 'the energy still drifts' }],
    effective_samples: 9 + i, drift: z / 10, chains: { [start]: { effective_samples: 9 + i, drift: z / 10, late_changes: 0.2, overlap: 0.8 } },
    rest: null, rest_limit: null, mean_degree: 4, wall_seconds: 30 * (i + 1), ended: 'completed' })));
  const stop = { reason, classification: reason === 'completed' ? 'EQUILIBRATED_ACTIVE' : 'RELAXING_AT_CEILING',
    chunks: zs.length, final_multiplier: 2 ** zs.length, wall_seconds: 95, work_units: 1000, work_budget: 7500000000000,
    failures: reason === 'completed' ? [] : [{ code: 'STATIONARITY_DRIFT', detail: 'the energy still drifts' }] };
  const settled = zs[zs.length - 1] <= 3 ? 800 : null;
  const seedCourse = (seed) => (course ? { contract: 'chains-course-2', n,
    empty: { points: 480, course: [[0, 0.46, 0], [2.6, 0.27, 1.15], [400, -0.14, 4.0], [1600, -0.15, 4.0]],
               structure: [[0, 0, 0.001], [1600, 0.01, 1]] },
    given: { points: 160, course: [[0, -0.02, 3.98], [7.8, -0.03, 4.3], [400, -0.15 - givenShift / 10, 4 + givenShift], [1600, -0.15 - givenShift / 10, 4 + givenShift]],
            structure: [[0, 0, 1], [1600, 0.01 + givenShift / 10, 1]], start: 'family_random_geometric_2d_degree_4', kernel: 'local_walk' } } : null);
  return { n, seeds: 3, empty: side(0), given: side(givenShift),
    reading: { contract: 'meeting-reading-2', reading, counts: { [reading]: 3 }, seeds: 3 },
    lower_energy: givenShift ? { given: 3 } : { level: 3 }, ends: { [reason]: 6 }, courses: course ? 3 : 0,
    per_seed: [0, 1, 2].map((seed) => ({ seed,
      meeting: { reading, gaps: { energy_per_node: { late_gap: -givenShift / 10, late_noise: 0.001, agree: !givenShift, closing: false } },
                 moving: { empty: true, given: true }, lower_energy: givenShift ? 'given' : 'level' },
      stops: { empty: stop, given: stop },
      checks, settled_from: { empty: settled, given: settled }, course: seedCourse(seed) })) };
}
const CHAINS_PAYLOAD = { chains: { contract: 'two-chains-2', given_start: 'the declared answer, family_random_geometric_2d_degree_4',
  zero_temperature: false, given_probes_read: true,
  rule: { required_consecutive_passes: 2, max_sweeps_multiplier: 64, min_effective_samples: 8, drift: 0.5, rest_share: 0.01 },
  quantities: ['mean_degree', 'energy_per_node', 'triangles_per_node', 'squares_per_node', 'giant_fraction', 'kappa', 'reach', 'd_s', 'd_V', 'd_B', 'd_w'],
  rungs: [chainRung(256, { course: false }), chainRung(1024),
          chainRung(4096, { reading: 'disagreeing_while_moving', reason: 'ceiling', givenShift: 1.5, zs: [40, 30, 20] })] } };

function scoreRung(n, distance, worst, props) {
  return { n, distance, worst, properties: Object.fromEntries(Object.entries(props).map(([k, d]) => [k, { distance: d, reading: 2 }])) };
}
const SPACE_SCORE = { contract: 'gsd-space-score-1', from_n: 1024, margins: { dimension: 0.15, per_node: 0.02, curvature: 0.02, piece: 0.02 },
  judged: [1024, 4096], stage: 2, of: 4, spaces: ['given'], full: { passed: true, cut: [] },
  stages: [{ key: 'full', name: 'the runs are full readings', passed: true }, { key: 'space', name: 'a chain is a space', passed: true },
    { key: 'closing', name: 'the other chain closes part of the gap', passed: false }, { key: 'met', name: 'the chains meet', passed: false }],
  chains: { empty: { d: 3, space: false, worst: 13.6, rungs: [scoreRung(1024, 2.46, 'dimension', { dimension: 2.46, agree: 0.99, piece: 0 }),
                                                                 scoreRung(4096, 13.6, 'reach', { dimension: 3.26, reach: 13.6, local: 5.63, piece: 0 })] },
            given: { d: 2, space: true, worst: 0.96, rungs: [scoreRung(1024, 0.52, 'agree', { dimension: 0.13, agree: 0.52, walk: 0.43, piece: 0 }),
                                                             scoreRung(4096, 0.96, 'agree', { dimension: 0.29, agree: 0.96, walk: 0.03, reach: 0, local: 0, piece: 0 })] } },
  gaps: [{ n: 1024, distance: 28.2, worst: 'reach', quantities: {} }, { n: 4096, distance: 37.4, worst: 'reach', quantities: {} }],
  facts: { zero_temperature: false, beta: 4, given_start: 'the declared answer, family_torus', given_probes_read: true,
           feels_n: { band: 'none', knows_n: false } } };

function tableOf(app) { return nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'tc-all'))[0]; }
function tableRows(app, quantity) {
  return nodesWhere(tableOf(app), (n) => n.tagName === 'TR' && n.attributes['data-quantity'] === quantity);
}
function tableCell(app, quantity, chain, n) {
  const table = tableOf(app);
  const head = nodesWhere(table, (x) => x.tagName === 'TH' && hasClass(x, 'tc-n')).map((x) => String(x.textContent));
  const row = tableRows(app, quantity).find((r) => chain === null || r.attributes['data-chain'] === chain);
  if (!row) return null;
  const values = row.children.filter((c) => c && c.tagName === 'TD' && hasClass(c, 'tc-v'));
  return values[head.indexOf('N=' + n.toLocaleString('en-US'))] || null;
}

function spaceScoreChecks(app, score, label, chainCount = 2) {
  const head = nodesWhere(tableOf(app), (n) => n.tagName === 'TR' && n.attributes['data-group'] === 'space')[0];
  if (!head) throw new Error(`${label}: no rows of how far the law is from a space`);
  const text = String(head.textContent);
  if (!text.includes(`stage ${score.stage} of ${score.of}`)) throw new Error(`${label}: the stage is not said`);
  for (const st of score.stages) if (!text.includes(st.name)) throw new Error(`${label}: the stage "${st.name}" is not named`);
  if ((text.match(/✓/g) || []).length !== score.stage) throw new Error(`${label}: the stages passed are not marked`);
  if (score.stage < score.of && !text.includes('✗ ' + score.stages[score.stage].name)) throw new Error(`${label}: the stage not reached is not marked`);
  const props = ['dimension', 'agree', 'walk', 'reach', 'local', 'piece'];
  for (const p of props) {
    const rows = tableRows(app, 'space_' + p);
    if (rows.length !== chainCount) throw new Error(`${label}: ${rows.length} rows of ${p} for ${chainCount} chains`);
  }
  if (tableRows(app, 'space_chain').length !== chainCount) throw new Error(`${label}: the chains' worst is not a row each`);
  return { box: tableOf(app), text: String(tableOf(app).textContent) + ' ' + text };
}

function twoChainsChecks(payload, label) {
  const app = makeElement('div');
  sandbox.renderTwoChains(app, payload);
  const text = String(app.textContent);
  const rungs = payload.chains.rungs;
  const every = (payload.chains.every_chain || []).length > 2 ? payload.chains.every_chain : null;
  const count = every ? every.length : 2;
  if (!text.includes(`the ${['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][count]} chains`)) throw new Error(`${label}: no heading`);
  const keyItems = nodesWhere(app, (n) => hasClass(n, 'tc-key-item'));
  if (keyItems.length !== count || String(keyItems[0].attributes.title) !== 'from the empty graph') {
    throw new Error(`${label}: the key names ${keyItems.length} chains for ${count}, the chain from the empty graph first, its start on hover`);
  }
  if (text.includes('from the empty graph')) throw new Error(`${label}: a start is spelled out above the charts again`);
  if (nodesWhere(app, (n) => hasClass(n, 'tc-cell') || hasClass(n, 'tc-strip') || hasClass(n, 'ss-stage')).length) {
    throw new Error(`${label}: the strip or the stage cards are still drawn`);
  }
  const charts = nodesWhere(app, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity'] && !hasClass(n, 'tc-run-across'));
  if (charts.length !== 13) throw new Error(`${label}: ${charts.length} charts across N, not 13`);
  const all = nodesWhere(app, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity']);
  if (all.length !== 16) throw new Error(`${label}: ${all.length} charts, not a grid of 16`);
  const boxes = new Set(all.map((c) => (String(c.innerHTML).match(/viewBox="([^"]+)"/) || [])[1]).filter(Boolean));
  if (boxes.size !== 1) throw new Error(`${label}: the charts are not all one size: ${[...boxes]}`);
  const drawn = charts.map((c) => String(c.innerHTML || ''));
  if (!drawn.some((h) => h.includes('var(--start-empty')) || !drawn.some((h) => h.includes('var(--start-random'))) {
    throw new Error(`${label}: the charts do not draw both chains`);
  }
  const both = drawn.filter((h) => h.includes('var(--start-empty') && h.includes('var(--start-random')).length;
  if (both < 5) throw new Error(`${label}: only ${both} charts overlay the two chains`);
  const table = tableOf(app);
  if (!table) throw new Error(`${label}: no table of every value`);
  const heads = nodesWhere(table, (n) => n.tagName === 'TH' && hasClass(n, 'tc-n')).map((n) => String(n.textContent));
  const sizes = heads.map((h) => Number(h.slice(2).replace(/,/g, '')));
  if (sizes.some((n, i) => i && n >= sizes[i - 1]) || rungs.some((r) => !sizes.includes(r.n))) {
    throw new Error(`${label}: the table's columns are ${heads}, not every size largest first`);
  }
  if (nodesWhere(table, (n) => n.tagName === 'TD' && n.attributes.title !== undefined).length) throw new Error(`${label}: a cell of the table has a mouse-over`);
  const keys = every ? every.map((c) => c.key) : ['empty', 'given'];
  let copied = 0;
  all.forEach((chart) => {
    const quantity = chart.attributes['data-quantity'];
    (chart._tips || []).filter((t) => t.value !== undefined).forEach((t) => {
      const cell = tableCell(app, quantity, t.chain === undefined ? null : t.chain, t.n);
      if (!cell || String(cell.textContent) !== t.value) {
        throw new Error(`${label}: ${quantity} of ${t.chain || 'the law'} at N=${t.n} reads "${t.value}" on its plot and "${cell && cell.textContent}" in the table`);
      }
      copied += 1;
    });
  });
  if (copied < rungs.length * 2) throw new Error(`${label}: only ${copied} plotted values are found in the table`);
  for (const k of ['mean_degree', 'd_s', 'reach', 'einstein']) {
    if (tableRows(app, k).length !== keys.length) throw new Error(`${label}: ${k} is not a row a start`);
  }
  const silent = all.filter((c) => String(c.innerHTML).includes('<svg') && !(c._tips || []).length).map((c) => c.attributes['data-quantity']);
  if (silent.length) throw new Error(`${label}: the plots of ${silent} draw points no mouse-over answers`);
  const unexplained = all.filter((c) => {
    const bubble = nodesWhere(c, (n) => hasClass(n, 'tc-bubble'))[0];
    return !c.attributes['data-eli5'] || !bubble || String(bubble.textContent).length < 80 || !nodesWhere(c, (n) => hasClass(n, 'tc-head')).length;
  }).map((c) => c.attributes['data-quantity']);
  if (unexplained.length) throw new Error(`${label}: the plots of ${unexplained} carry no plain words behind their title`);
  const keptWords = String(nodesWhere(all.find((c) => c.attributes['data-quantity'] === 'kept'), (n) => hasClass(n, 'tc-bubble'))[0].textContent);
  for (const want of ['Above 1', 'Below 0', 'Between 0 and 1', 'a ring from the tesseract tends to 4']) {
    if (!keptWords.includes(want)) throw new Error(`${label}: the kept share's words do not say "${want}"`);
  }
  const ds = all.find((c) => c.attributes['data-quantity'] === 'd_s');
  const segs = ds._segments || [];
  const drawnLines = (String(ds.innerHTML).match(/<polyline/g) || []).length;
  if (drawnLines && (!segs.length || !segs.every((g) => g.lines[0] === 'between two readings:' && /^N=[\d,]+: /.test(g.lines[1]) && /^N=[\d,]+: /.test(g.lines[2])))) {
    throw new Error(`${label}: a line between two readings does not name both`);
  }
  segs.forEach((g) => {
    const chain = (ds._tips.find((t) => t.head === g.head) || {}).chain;
    [g.lines[1], g.lines[2]].forEach((line) => {
      const n = Number(line.slice(2, line.indexOf(':')).replace(/,/g, ''));
      const cell = tableCell(app, 'd_s', chain, n);
      if (!cell || line !== `N=${n.toLocaleString('en-US')}: ${cell.textContent}`) throw new Error(`${label}: a line's reading "${line}" is not the table's`);
    });
  });
  const keptChart = all.find((c) => c.attributes['data-quantity'] === 'kept');
  if (String(keptChart.innerHTML).includes('<svg') && ((String(keptChart.innerHTML).match(/class="tc-guide"/g) || []).length !== 2
      || !String(keptChart.innerHTML).includes('a random wiring') || !String(keptChart.innerHTML).includes('its start'))) {
    throw new Error(`${label}: the kept share is not drawn against a random wiring at 0 and its start at 1`);
  }
  const across = nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'd_s')[0];
  if (!(across._tips || []).every((t) => String(t.head).startsWith('from ') && /^N=[\d,]+: /.test(t.lines[0]))) {
    throw new Error(`${label}: a point's mouse-over does not name its start and its value`);
  }
  const rows = nodesWhere(app, (n) => hasClass(n, 'tc-grid')).map((g) => g.children.map((c) => c.attributes['data-quantity']));
  const wantRows = [['mean_degree', 'giant_fraction', 'triangles_per_node', 'squares_per_node'],
    ['d_s', 'd_V', 'd_B', 'd_w'], ['reach', 'kappa', 'energy_per_node', 'einstein'],
    ['met_from', 'energy_gap', 'checks', 'kept']];
  if (JSON.stringify(rows) !== JSON.stringify(wantRows)) throw new Error(`${label}: the chart rows are ${JSON.stringify(rows)}`);
  if (payload.space_score) spaceScoreChecks(app, payload.space_score, label, count);
  if (nodesWhere(app, (n) => hasClass(n, 'tc-detail') || hasClass(n, 'tc-size') || hasClass(n, 'cv-rows')).length) {
    throw new Error(`${label}: 938: the chains over N still carry one size's run or the curves; each is a tab of its own`);
  }
  const runApp = makeElement('div');
  sandbox.renderRunTab(runApp, payload, 'run-' + label);
  const runText = String(runApp.textContent);
  const withCourse = rungs.filter((r) => r.courses > 0);
  const want = (withCourse.length ? withCourse : rungs)[(withCourse.length ? withCourse : rungs).length - 1].n;
  if (!runText.includes(`over the run, at N=${want.toLocaleString('en-US')}`)) throw new Error(`${label}: the run panel is not at N=${want}`);
  const runCharts = nodesWhere(runApp, (n) => hasClass(n, 'tc-run-chart'));
  if (withCourse.length && !runCharts.some((c) => String(c.innerHTML).includes('<polyline'))) {
    throw new Error(`${label}: no chain is drawn over the run`);
  }
  const runRows = nodesWhere(runApp, (n) => hasClass(n, 'tc-run-grid')).map((g) => g.children.map((c) => c.attributes['data-quantity']));
  const wantRun = [['run_energy', 'run_degree', 'run_triangles', 'run_giant'], ['run_samples', 'run_drift', 'run_changes', 'run_overlap'],
    ['run_rest', 'run_wall', 'run_multiplier', 'run_passes']];
  if (JSON.stringify(runRows) !== JSON.stringify(wantRun)) throw new Error(`${label}: 938: the run is not three rows of four: ${JSON.stringify(runRows)}`);
  if (!runCharts.every((c) => String(c.attributes['data-about'] || '').length > 40)) throw new Error(`${label}: 938: a plot over the run does not say what it draws`);
  const stops = nodesWhere(runApp, (n) => hasClass(n, 'tc-stop'));
  const selected = rungs.find((r) => r.n === want);
  const stopped = [...new Set(selected.per_seed.flatMap((sd) => Object.keys(sd.stops)))];
  if (stops.map((n) => n.attributes['data-start']).sort().join(' ') !== stopped.sort().join(' ')) throw new Error(`${label}: 1123: how the runs stopped is not a line a start: ${stops.length} for ${stopped.join(' ')}`);
  const tabs = nodesWhere(runApp, (n) => hasClass(n, 'tc-size'));
  if (tabs.length !== rungs.length) throw new Error(`${label}: ${tabs.length} size tabs for ${rungs.length} rungs`);
  if (rungs.length < 2) return { app, text, runApp };
  const other = tabs.find((c) => !hasClass(c, 'selected'));
  other.onclick();
  const after = String(runApp.textContent);
  const picked = rungs.find((r) => after.includes(`over the run, at N=${r.n.toLocaleString('en-US')}`) && r.n !== want);
  if (!picked) throw new Error(`${label}: picking another size in the detail does not move its run panel`);
  return { app, text, runApp };
}

check('both chains are drawn alike: met or apart per size, overlaid across N, paired in the table, over the run', () => {
  const { app, text, runApp } = twoChainsChecks({ ...CHAINS_PAYLOAD, space_score: SPACE_SCORE }, 'inline');
  if (!nodesWhere(app, (n) => hasClass(n, 'tc-key-item')).some((k) => String(k.attributes.title).includes('from a random geometric graph (2-D, degree 4)'))) {
    throw new Error('the given start is not said in words on its name in the key');
  }
  if (!text.includes('local_walk')) throw new Error("the given chain's kernel is not named");
  if (!text.includes('stopped by its own checks and by nothing any other start does') || !text.includes('no longer drifts (≤ 0.5 of its noise)') || !text.includes('2 passing checks in a row')) throw new Error('the stopping rule is not stated');
  for (const want of ['met', 'apart', 'every run\u2019s checks passed from', '800 sweeps', '6/6 at the ceiling', 'seeds lower in energy than from empty']) {
    if (!text.includes(want)) throw new Error(`the table's run lacks "${want}"`);
  }
  if (String(tableCell(app, 'lower_energy', 'given', 4096).textContent) !== '3/3') throw new Error('the seeds lower in energy are not counted');
  const dw = nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'd_w')[0];
  if (!String(dw.innerHTML).includes('tc-withheld')) throw new Error('a withheld d_w is not drawn hollow');
  if (!text.includes('◌ 1.727')) throw new Error('a withheld d_w is not listed hollow in the table');
  if (!text.includes('not a power law')) throw new Error('a refusal is not named in the table');
  if (!nodesWhere(app, (n) => hasClass(n, 'tc-diff')).length) throw new Error('chains that differ are not marked');
  const meet = nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'met_from')[0];
  const meetSvg = String(meet.innerHTML);
  const marks = (meetSvg.match(/tc-met-dot/g) || []).length + (meetSvg.match(/tc-unmet-dot/g) || []).length;
  if (marks !== 2 * CHAINS_PAYLOAD.chains.rungs.length) throw new Error(`the rest chart draws ${marks} marks, not one a start a size`);
  if (!(meetSvg.match(/tc-unmet-dot/g) || []).length || !(meetSvg.match(/tc-met-dot/g) || []).length) {
    throw new Error('the rest chart does not draw a start that met filled and one that did not hollow');
  }
  if (!meetSvg.includes('not by the end of its run, at the ceiling at 1,600 sweeps')) throw new Error('an unmet seed does not say how its run ended');
  const gap = String(nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'energy_gap')[0].innerHTML);
  if ((gap.match(/tc-size-line/g) || []).length !== 2) throw new Error('the gap over the run is not one line per size with a course');
  if ((gap.match(/class="tc-end-label"/g) || []).length !== 2) throw new Error('each size of the gap is not named at its end');
  if (/opacity:/.test(gap.slice(gap.indexOf('tc-size-line'))) || !/color-mix\(in srgb, var\(--text\) 22%/.test(gap)) {
    throw new Error('the sizes are not a no-hue ramp from dark to the text colour');
  }
  if (/var\(--chain-/.test(gap)) throw new Error('a size is drawn in a start\'s colour');
  const checksSvg = String(nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'checks')[0].innerHTML);
  if (!checksSvg.includes('0.5: still below') || !checksSvg.includes('N=4,096, seed 2 of empty, at 1,600 sweeps: a late drift of 2')) {
    throw new Error('the checks across N do not draw every seed against the line');
  }
  nodesWhere(runApp, (n) => hasClass(n, 'tc-size')).find((c) => String(c.textContent).includes('N=4,096')).onclick();
  const all = String(runApp.textContent);
  if (!/at the ceiling: ×8 the declared sweeps/.test(all)) throw new Error('a ceiling run does not say how it stopped');
  if (!all.includes('1,600 (×8)')) throw new Error('the checks table does not list the sweeps of each check');
  const byKey = (k) => nodesWhere(runApp, (n) => n.attributes && n.attributes['data-quantity'] === k)[0];
  const passes = String(byKey('run_passes').innerHTML);
  if (!passes.includes('2: complete') || !/seed 0, at [\d,]+ sweeps: /.test(passes)) throw new Error(`938: the passes in a row are not drawn against the rule, a point a check: ${passes.slice(0, 300)}`);
  if (!String(byKey('run_drift').innerHTML).includes('0.5: still at or below')) throw new Error('938: the drift of each run is not drawn against its limit');
  if (!hasClass(byKey('run_rest'), 'tc-run-none') || !String(byKey('run_rest').textContent).includes('a finite temperature')) throw new Error('938: a law at a finite temperature does not say why it draws no rest');
  const first = nodesWhere(runApp, (n) => hasClass(n, 'tc-size'))[0];
  first.onclick();
  if (!String(runApp.textContent).includes('carry no course of each chain')) throw new Error('a rung without a course does not say why');
  if (!nodesWhere(runApp, (n) => hasClass(n, 'tc-checks')).length) throw new Error('the checks are not listed without a course');
});

check('how far the law is from a space: the stages, each property per size and chain, the chains apart', () => {
  const app = makeElement('div');
  sandbox.renderTwoChains(app, { ...CHAINS_PAYLOAD, space_score: SPACE_SCORE });
  const { box, text } = spaceScoreChecks(app, SPACE_SCORE, 'score');
  for (const want of ['apart by 28.2 at N=1,024, 37.4 at N=4,096', 'empty (d=3)', 'given (d=2)']) {
    if (!text.includes(want)) throw new Error(`the score lacks "${want}"`);
  }
  const explained = String(nodesWhere(app, (n) => hasClass(n, 'tc-explain'))[0].textContent);
  for (const want of ['it feels no N', 'never decided on']) {
    if (!explained.includes(want) || text.includes(want)) throw new Error(`"${want}" belongs to the explanation, not above the score`);
  }
  const within = nodesWhere(box, (n) => n.tagName === 'TD' && hasClass(n, 'ss-within')).length;
  const beyond = nodesWhere(box, (n) => n.tagName === 'TD' && hasClass(n, 'ss-beyond')).length;
  if (within < 10 || beyond < 4) throw new Error(`the score marks ${within} cells within and ${beyond} beyond`);
  const cut = JSON.parse(JSON.stringify(SPACE_SCORE));
  cut.stage = 0; cut.full = { passed: false, cut: [{ n: 4096, ends: { budget: 2 } }] }; cut.stages[0].passed = false;
  const app2 = makeElement('div');
  sandbox.renderTwoChains(app2, { ...CHAINS_PAYLOAD, space_score: cut });
  if (!String(app2.textContent).includes('N=4,096: 2 at its budget')) throw new Error('a run ended at its budget is not named');
  if (tableRows(app2, 'space_apart_given').length !== 1) throw new Error('the chains apart are not a row');
});

check('a zero-temperature law is read by rest, and a law with no seed says so', () => {
  const cold = JSON.parse(JSON.stringify(CHAINS_PAYLOAD));
  cold.chains.zero_temperature = true;
  cold.chains.rungs.forEach((r) => r.per_seed.forEach((s) => s.checks.forEach((c, i) => {
    c.rest = { [c.start]: i > 1 ? 0.004 : 0.2 }; c.rest_limit = 0.01; })));
  const app = makeElement('div');
  sandbox.renderTwoChains(app, cold);
  const text = String(app.textContent);
  if (!text.includes('zero temperature') || !text.includes('the check asks that it has stopped improving')) throw new Error('the rest rule is not stated');
  const run = makeElement('div');
  sandbox.renderRunTab(run, cold, 'cold');
  if (!nodesWhere(run, (n) => hasClass(n, 'tc-run-chart')).some((c) => c.attributes['data-quantity'] === 'run_rest' && String(c.innerHTML).includes('late descent share'))) {
    throw new Error('the late descent share is not drawn');
  }
  const none = makeElement('div');
  sandbox.renderTwoChains(none, { chains: { rungs: [] } });
  if (!String(none.textContent).includes('no measured seed')) throw new Error('an empty law says nothing');
});

const MORE = ['honeycomb', 'cubic', 'tesseract'];
function fiveChains(payload) {
  const out = JSON.parse(JSON.stringify(payload));
  out.chains.every_chain = [{ name: 'empty', key: 'empty', start: 'the empty graph' },
    { name: 'random', key: 'given', start: 'random_mean_degree_6.132866' },
    ...MORE.map((name) => ({ name, key: name, start: 'periodic_' + name + '_lattice' }))];
  out.chains.more_probes_read = Object.fromEntries(MORE.map((k) => [k, true]));
  out.chains.rungs.forEach((r) => {
    r.more_given = Object.fromEntries(MORE.map((k, i) => [k, JSON.parse(JSON.stringify(i === 2 ? r.empty : r.given))]));
    r.more_readings = Object.fromEntries(MORE.map((k, i) => [k, { ...r.reading, reading: i === 1 ? 'frozen' : r.reading.reading }]));
    r.per_seed.forEach((sd) => {
      sd.more_meetings = Object.fromEntries(MORE.map((k) => [k, { ...sd.meeting, lower_energy: 'level' }]));
      sd.ended_at_cap = r.n === 4096 ? ['tesseract'] : [];
      if (sd.course) sd.course.more_given = Object.fromEntries(MORE.map((k) => [k, JSON.parse(JSON.stringify(sd.course.given))]));
      MORE.forEach((k, i) => { sd.stops[k] = sd.stops.given; sd.settled_from[k] = sd.settled_from.given;
        sd.checks.push(...sd.checks.filter((c) => c.start === 'given').map((c) => ({ ...c, start: k, drift: c.drift + i / 10, chains: { [k]: c.chains.given } }))); });
    });
  });
  return out;
}
const FIVE_SCORE = (() => {
  const score = JSON.parse(JSON.stringify(SPACE_SCORE));
  MORE.forEach((k) => { score.chains[k] = JSON.parse(JSON.stringify(SPACE_SCORE.chains.given)); });
  score.spaces = ['given', ...MORE];
  score.more_gaps = Object.fromEntries(MORE.map((k, i) => [k, SPACE_SCORE.gaps.map((g) => ({ ...g, distance: g.distance / (i + 1) }))]));
  return score;
})();

check('every chain of a law with a list of starts is drawn alike, each by its start', () => {
  const payload = { ...fiveChains(CHAINS_PAYLOAD), space_score: FIVE_SCORE };
  const { app, text, runApp } = twoChainsChecks(payload, 'five');
  const drawn = nodesWhere(app, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity'] === 'mean_degree')[0];
  for (const ink of ['var(--start-empty', 'var(--start-random', 'var(--start-honeycomb', 'var(--start-cubic', 'var(--start-tesseract']) {
    if (!String(drawn.innerHTML).includes(ink)) throw new Error(`the chart does not draw ${ink}`);
  }
  const hovered = nodesWhere(app, (n) => hasClass(n, 'tc-key-item')).map((k) => String(k.attributes.title));
  for (const want of ['from the random start (a random graph at mean degree 6.13)', 'from the honeycomb start']) {
    if (!hovered.some((title) => title.includes(want))) throw new Error(`the key of five chains lacks "${want}" on hover`);
  }
  for (const want of ['runs from five starts, and each run is one start on one seed', 'ended alone at the mean degree cap', 'honeycomb (d=2)', 'empty and tesseract apart']) {
    if (!text.includes(want)) throw new Error(`five chains lack "${want}"`);
  }
  const severe = tableRows(app, 'the_chains')[0].children.filter((c) => c && c.tagName === 'TD' && hasClass(c, 'tc-v')).map((c) => String(c.textContent));
  if (!severe.includes('apart, frozen')) throw new Error(`the chains' row does not take the most severe chain: ${severe}`);
  const each = Object.fromEntries(['given', 'honeycomb', 'cubic', 'tesseract'].map((k) => [k, String(tableCell(app, 'reading', k, payload.chains.rungs[1].n).textContent)]));
  if (each.given !== 'met' || each.honeycomb !== 'met' || each.cubic !== 'apart, frozen' || each.tesseract !== 'met') {
    throw new Error(`each chain against the one from empty reads ${JSON.stringify(each)}`);
  }
  if (String(tableCell(app, 'at_cap', null, 4096).textContent) !== 'tesseract') throw new Error('the chain that ended alone at the cap is not named');
  const checks = String(nodesWhere(app, (n) => n.attributes && n.attributes['data-quantity'] === 'checks')[0].innerHTML);
  if (!checks.includes('N=4,096, seed 2 of tesseract, at 1,600 sweeps: a late drift of 2.2')) throw new Error('the checks across N do not draw each start\u2019s own');
  nodesWhere(runApp, (n) => hasClass(n, 'tc-size')).find((c) => String(c.textContent).includes('N=4,096')).onclick();
  const listed = nodesWhere(runApp, (n) => n.tagName === 'TR' && /^tc-(pass|fail)$/.test(String(n.attributes.class || '')));
  if (listed.length !== 5 * 3 * 3 || !listed.every((n) => n.attributes['data-start']) || /z energy|z degree/.test(String(runApp.textContent))) {
    throw new Error(`1123: the checks are not a row a start, a seed and a check, each its own: ${listed.length}`);
  }
  const cold = fiveChains(CHAINS_PAYLOAD);
  cold.chains.zero_temperature = true;
  cold.chains.rungs.forEach((r) => r.per_seed.forEach((s) => s.checks.forEach((c) => {
    c.rest = { [c.start]: c.start === 'cubic' ? 0.5 : 0.004 }; c.rest_limit = 0.01; })));
  const coldApp = makeElement('div');
  sandbox.renderRunTab(coldApp, cold, 'cold-five');
  nodesWhere(coldApp, (n) => hasClass(n, 'tc-size')).find((c) => String(c.textContent).includes('N=4,096')).onclick();
  const coldText = String(coldApp.textContent);
  for (const want of ['rest', 'random', 'honeycomb', 'tesseract', '50.00%', '0.40%']) {
    if (!coldText.includes(want)) throw new Error(`a cold law with five chains lacks "${want}"`);
  }
  const two = makeElement('div');
  sandbox.renderTwoChains(two, CHAINS_PAYLOAD);
  if (!String(two.textContent).includes('the two chains') || String(two.textContent).includes('honeycomb')) {
    throw new Error('a law of two chains after one of five is not drawn as two chains');
  }
});

const FS_NAMES = ['empty', 'random', ...MORE];
function fsRung(n, groups, cls, fates, lowest) {
  const distances = {}, worst = {};
  FS_NAMES.forEach((a, i) => FS_NAMES.slice(i + 1).forEach((b) => {
    const k = [a, b].sort().join('|'), together = groups.some((g) => g.includes(a) && g.includes(b));
    distances[k] = together ? 0.4 : 6.2; worst[k] = together ? 'd_s' : 'reach';
  }));
  return { n, chains: FS_NAMES, distances, worst, groups, class: cls, spread: Math.max(...Object.values(distances)),
    fates: Object.fromEntries(Object.entries(fates).map(([name, [fate, kept, moved]]) => [name, { fate, kept, degree: 6,
      start_degree: name === 'tesseract' ? 8 : 6, degree_moved: moved, like_start: { distance: fate === 'holds' ? 0 : 9.1, worst: 'reach' } }])),
    lowest_energy: lowest };
}
const FS_DENSE = { n: 16384, chains: ['empty'], distances: {}, worst: {}, groups: [['empty']], class: 'not_read', spread: null,
  fates: {}, lowest_energy: null };
const STARTS_READING = { contract: 'gsd-starts-reading-2', from_n: 1024, met_within: 1,
  chains: [{ name: 'empty', start: null, lattice: null }, { name: 'random', start: 'random_mean_degree_6.132866', lattice: null },
    { name: 'honeycomb', start: 'periodic_honeycomb_lattice', lattice: 2 }, { name: 'cubic', start: 'periodic_cubic_quotient', lattice: 3 },
    { name: 'tesseract', start: 'periodic_tesseract_quotient', lattice: 4 }],
  rungs: [fsRung(1024, [['empty'], ['random'], ['honeycomb'], ['cubic', 'tesseract']], 'converts',
                 { honeycomb: ['partly', 0.612, 0], cubic: ['holds', 1, 0], tesseract: ['stretched', 2.508, 0.25] },
                 { group: ['cubic', 'tesseract'], apart: true }),
          fsRung(4096, [FS_NAMES], 'one_space', { honeycomb: ['melted', 0.137, 1], cubic: ['holds', 1, 0], tesseract: ['changed', 1.591, 0.25] },
                 { group: FS_NAMES, apart: null }), FS_DENSE],
  class: 'one_space', class_name: 'every start ends in one shape',
  names: { one_space: 'every start ends in one shape', grows: 'a start without a shape reaches one', converts: "a lattice falls into another's shape",
           selects: 'one lattice holds, the others do not', holds: 'the lattices hold their shapes', forgets: 'every start ends alike, no shape',
           remembers: 'the starts end apart, no shape held', not_read: 'not read: fewer than two chains at a size from 1,024' },
  classes_by_n: { 1024: 'converts', 4096: 'one_space', 16384: 'not_read' },
  trend: { way: 'merging', joined: FS_NAMES.flatMap((a, i) => FS_NAMES.slice(i + 1).map((b) => [a, b].sort().join('|')))
    .filter((k) => k !== 'cubic|tesseract').sort(), parted: [], apart: 0, closing: [], groups: [4, 1], spread: [6.2, 0.4], from_n: 1024, to_n: 4096 },
  at_n: 4096, top_n: 16384, top_dense: true, references: true };

function startsReadingChecks(app, reading, label) {
  const box = nodesWhere(app, (n) => n.attributes && n.attributes.id === 'startsReading')[0];
  if (!box) throw new Error(`${label}: no section of the starts against each other`);
  const explain = nodesWhere(app, (n) => hasClass(n, 'tc-explain'))[0];
  if (!String((explain || box).textContent).includes('decides its depth from the last base rung')) {
    throw new Error(`${label}: it does not say what it decides`);
  }
  if (!reading.rungs.length) return { box, text: String(box.textContent) };
  const head = nodesWhere(tableOf(app), (n) => n.tagName === 'TR' && n.attributes['data-group'] === 'starts')[0];
  if (!head) throw new Error(`${label}: the table has no rows of the starts against each other`);
  const said = reading.at_n !== null && reading.at_n !== undefined ? reading.names[reading.class] : 'not read yet';
  if (!String(head.textContent).includes('starts against each other') || !String(head.textContent).includes(said)) throw new Error(`${label}: the class is not said`);
  reading.rungs.forEach((r) => {
    const cls = tableCell(app, 'starts_class', null, r.n);
    if (!cls || !hasClass(cls, 'fs-' + r.class)) throw new Error(`${label}: N=${r.n} is not drawn as ${r.class}`);
    const groups = nodesWhere(tableCell(app, 'starts_groups', null, r.n), (n) => hasClass(n, 'fs-group'));
    if (groups.length !== r.groups.length) throw new Error(`${label}: N=${r.n} draws ${groups.length} groups for ${r.groups.length}`);
    Object.entries(r.fates).filter(([, f]) => f.fate).forEach(([name, f]) => {
      const key = name === 'random' ? 'given' : name;
      const cell = tableCell(app, 'fate', key, r.n);
      if (!cell || !hasClass(cell, 'fs-' + f.fate)) throw new Error(`${label}: N=${r.n} lacks the ${name} lattice's fate`);
    });
  });
  return { box, text: String(box.textContent) + ' ' + String(tableOf(app).textContent) };
}

check('the eight starts: each its own colour, in the page\u2019s order, the charts first and the explanation last', () => {
  const run = ['empty', 'random', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'];
  const payload = JSON.parse(JSON.stringify(CHAINS_PAYLOAD));
  payload.chains.every_chain = run.map((name) => ({ name, key: name === 'random' ? 'given' : name,
    start: name === 'empty' ? 'the empty graph' : name === 'random' ? 'random_mean_degree_2.81' : `periodic_${name}_lattice` }));
  payload.chains.rungs.forEach((r) => { r.more_given = Object.fromEntries(run.slice(2).map((k) => [k, r.given])); });
  const app = makeElement('div');
  sandbox.renderTwoChains(app, { ...payload, space_score: SPACE_SCORE, starts_reading: STARTS_READING });
  const items = nodesWhere(app, (n) => hasClass(n, 'tc-key-item'));
  const shown = items.map((n) => String(n.children[1].textContent ?? n.children[1]));
  const wanted = ['empty', 'random', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'];
  if (shown.join(',') !== wanted.join(',')) throw new Error(`944: the page does not show the starts by their dimension, then their degree: ${shown}, not ${wanted}`);
  const geometry = items.map((n) => (n.children[2] ? String(n.children[2].textContent) : ''));
  if (geometry.join('|') !== '0D, mean degree 0|no dimension, mean degree 2.81|2D, mean degree 4|2D, mean degree 6|3D, mean degree 6|3D, mean degree 8|3D, mean degree 12|4D, mean degree 8') throw new Error(`944: each start does not say its dimension and its mean degree at the start, the random one its own draw: ${geometry}`);
  const inks = items.map((n) => (/var\(--start-[a-z-]+/.exec(String(n.children[0].attributes.style)) || [''])[0]);
  if (new Set(inks).size !== 8 || inks.some((ink) => !ink)) throw new Error(`two starts share a colour: ${inks}`);
  wanted.forEach((name, i) => { if (inks[i] !== `var(--start-${name}`) throw new Error(`${name} is drawn in ${inks[i]}`); });
  const heads = tableRows(app, 'mean_degree').map((r) => String(r.children.find((c) => c && hasClass(c, 'tc-start')).textContent));
  if (heads.join(',') !== wanted.join(',')) throw new Error(`the table\u2019s rows are ${heads}`);
  const text = String(app.textContent);
  const at = (needle) => { const i = text.indexOf(needle); if (i < 0) throw new Error(`the page lacks "${needle}"`); return i; };
  const order = ['the eight chains', 'the graph counted', 'the four probes', 'geometry and energy', 'the run', 'every value the plots above draw',
                 'starts against each other', 'how far from a space', 'explanation: how the chains are run'];
  order.slice(1).forEach((needle, i) => { if (at(order[i]) > at(needle)) throw new Error(`"${needle}" comes before "${order[i]}"`); });
  const explain = nodesWhere(app, (n) => hasClass(n, 'tc-explain'));
  if (explain.length !== 1 || explain[0].tagName !== 'DETAILS' || explain[0].attributes.open !== undefined) {
    throw new Error('the explanation is one folded block at the end');
  }
  const said = String(explain[0].textContent);
  for (const want of ['runs from eight starts, and each run is one start on one seed', 'each property is a distance in tolerances', 'every two chains are compared']) {
    if (!said.includes(want)) throw new Error(`the explanation lost "${want}"`);
  }
  if (at('the graph counted') > text.indexOf('each run is one start on one seed')) throw new Error('the explanation stands above the charts');
});

check('every start read against the others: the class, the groups, each lattice against its own start', () => {
  const app = makeElement('div');
  sandbox.renderTwoChains(app, { ...fiveChains(CHAINS_PAYLOAD), space_score: FIVE_SCORE, starts_reading: STARTS_READING });
  const { box, text } = startsReadingChecks(app, STARTS_READING, 'the starts');
  for (const want of ["a lattice falls into another's shape", 'stretched', 'changed', 'holds', 'melted', 'partly', 'against its own start',
                      'its start’s mean degree', 'are merging (groups 4 → 1); met: ', 'empty and random',
                      'every start ends in one shape at N=4,096; at N=16,384 only the chain from empty was read',
                      'what the starts did',
                      'lowest in energy a node at N=4,096: empty, random, honeycomb, cubic, tesseract', 'apart at N=4,096']) {
    if (!text.includes(want)) throw new Error(`the starts against each other lack "${want}"`);
  }
  const chips = nodesWhere(tableOf(app), (n) => hasClass(n, 'fs-chain'));
  if (!chips.some((c) => String(c.attributes.style).includes('var(--start-tesseract')) || !chips.some((c) => String(c.attributes.style).includes('var(--start-empty'))) {
    throw new Error('a chain in a group is not drawn in its own colour');
  }
  const cells = nodesWhere(box, (n) => n.tagName === 'TD' && (hasClass(n, 'ss-within') || hasClass(n, 'ss-beyond')));
  if (cells.length !== 20) throw new Error(`the distances at the top draw ${cells.length} cells, not every two of five chains both ways`);
  const stretched = nodesWhere(tableOf(app), (n) => n.tagName === 'TD' && hasClass(n, 'fs-stretched'))[0];
  const row = nodesWhere(tableOf(app), (n) => n.tagName === 'TR' && n.children.includes(stretched))[0];
  const degree = tableCell(app, 'start_degree', row.attributes['data-chain'], STARTS_READING.rungs.find((r) => Object.values(r.fates).some((f) => f.fate === 'stretched')).n);
  if (!degree || String(degree.textContent) !== '8.000') throw new Error('a fate does not say its start’s degree');
  const keptRows = tableRows(app, 'kept');
  if (!keptRows.length || !String(tableOf(app).textContent).includes('2.508')) throw new Error('the kept share is not a row of the table');
  const none = makeElement('div');
  sandbox.renderTwoChains(none, { ...fiveChains(CHAINS_PAYLOAD), starts_reading: { ...STARTS_READING, rungs: [], class: 'not_read', references: false,
    at_n: null, top_n: null, top_dense: false } });
  const noneText = String(nodesWhere(none, (n) => n.attributes && n.attributes.id === 'startsReading')[0].textContent);
  if (!noneText.includes('no size of N=1,024 or more read yet') || !noneText.includes('no lattice’s fate is read')
      || !noneText.includes('against each other: no size')) {
    throw new Error('a law not yet read from 1,024 does not say so');
  }
});

if (process.env.GSD_TWO_CHAINS_PAYLOAD) {
  check("two chains drawn from the reader's payload", () => {
    const payload = JSON.parse(fs.readFileSync(process.env.GSD_TWO_CHAINS_PAYLOAD, 'utf8'));
    const { app } = twoChainsChecks(payload, 'reader');
    if (payload.starts_reading) startsReadingChecks(app, payload.starts_reading, 'reader');
    const lattices = ((payload.starts_reading || {}).chains || []).filter((c) => c.lattice);
    if (payload.starts_reading && payload.starts_reading.rungs.length && tableRows(app, 'fate').length !== lattices.length) {
      throw new Error(`${tableRows(app, 'fate').length} lattice rows drawn for ${lattices.length} lattice starts`);
    }
    if (process.env.GSD_CHAINS_EXPECTED) {
      const wanted = process.env.GSD_CHAINS_EXPECTED.split(',');
      const drawn = nodesWhere(app, (n) => hasClass(n, 'fs-chain')).map((n) => String(n.textContent).trim());
      for (const name of wanted) {
        if (!drawn.includes(name)) throw new Error(`the chain from the ${name} start is in no group drawn`);
      }
      const top = payload.starts_reading.rungs[payload.starts_reading.rungs.length - 1];
      const fates = nodesWhere(app, (n) => n.tagName === 'TD' && hasClass(n, 'fs-fate'));
      if (fates.length !== payload.starts_reading.rungs.reduce((sum, r) => sum + Object.values(r.fates).filter((f) => f.fate).length, 0)) {
        throw new Error('not every lattice fate of every size is drawn');
      }
      if (top.chains.length !== wanted.length) throw new Error(`the top size reads ${top.chains.length} chains of ${wanted.length}`);
    }
    console.log("two chains drawn from the reader's payload");
  });
}

const censusOf = (gap, diam, n) => ({ spectral_gap: gap === null ? null : { mean: gap, seeds: 3, seed_sd: gap / 10 },
  largest_component_diameter: { mean: diam, seeds: 3 }, largest_component_diameter_upper: { mean: diam, seeds: 3 },
  largest_component_size: { mean: n * 0.9, seeds: 3 }, largest_component_cycle_rank: { mean: n * 0.1, seeds: 3 },
  component_count: { mean: 4, seeds: 3 }, triangles: { mean: 12, seeds: 3 }, largest_clique: { mean: 3, seeds: 3 },
  squares: null, assortativity: { mean: -0.05, seeds: 3 }, degeneracy: { mean: 2, seeds: 3 } });
const censusRungs = () => [{ n: 4096, census: censusOf(4e-3, 64, 4096) }, { n: 16384, census: censusOf(1e-3, 128, 16384) },
  { n: 262144, census: censusOf(null, 512, 262144) }];
const graphStat = (mean) => ({ mean, seeds: 3 });
const graphRung = (n, kappa, shift = 0) => ({ n, p0: graphStat(0), p1: graphStat(0.1), p2: graphStat(0.4 - shift),
  p3_plus: graphStat(0.5 + shift), mean_degree: graphStat(2.4 + shift), molloy_reed: graphStat(1.4),
  measured_giant_fraction: graphStat(0.9), predicted_giant_fraction: graphStat(0.84), giant_excess: 0.06,
  cycle_rank_per_node: graphStat(0.012),
  ...(kappa === null ? {} : { kappa_mean: graphStat(kappa), kappa_positive_share: graphStat(0.25), kappa_weighted: graphStat(kappa) }) });
const GRAPH_THRESHOLDS = { gap_exponent_at_most: -0.3752, diameter_exponent_at_least: 0.1751 };
const graphChain = (key, name, start, rungs, finite, why) => ({ key, name, start,
  structure: { rungs, finite_dimension: finite, why, thresholds: GRAPH_THRESHOLDS }, census: censusRungs() });
const EVERY_CHAIN = { contract: 'every-chain-graph-1', chains: [
  graphChain('empty', 'empty', null, [graphRung(1024, null), graphRung(4096, -0.6667)], false,
             'gap exponent -0.100 > -0.3752 (stays open or shuts as a logarithm)'),
  graphChain('given', 'random', 'random_mean_degree_6.132866', [graphRung(1024, -0.5, 0.1), graphRung(4096, -0.5, 0.1)], null,
             'one rung with a gap'),
  ...MORE.map((name, i) => graphChain(name, name, 'periodic_' + name + '_lattice',
    [graphRung(1024, 0, 0.2), graphRung(4096, 0, 0.2)], i === 1 ? true : null, i === 1 ? 'gap exponent -0.667 ≤ -0.3752' : 'one rung with a gap'))] };
const dataRows = (table) => nodesWhere(table, (n) => n.tagName === 'TR' && n.children.some((c) => c && c.tagName === 'TD'));

function alikeChecks(table, chains, perChain, label) {
  const rows = dataRows(table);
  if (rows.length !== chains.length * perChain) throw new Error(`${label}: ${rows.length} rows for ${chains.length} chains of ${perChain}`);
  const widths = new Set();
  chains.forEach((chain, i) => {
    const own = rows.slice(i * perChain, (i + 1) * perChain);
    const lead = own[0].children[0];
    if (!hasClass(own[0], 'ec-first') || !hasClass(lead, 'ec-chain') || !hasClass(lead, 'tc-' + chain.key)) {
      throw new Error(`${label}: the rows of ${chain.name} do not open with its name`);
    }
    if (String(lead.textContent) !== chain.name || lead.attributes.rowspan !== String(perChain)) {
      throw new Error(`${label}: ${chain.name} is named ${lead.textContent} over ${lead.attributes.rowspan} rows`);
    }
    if (own.slice(1).some((r) => hasClass(r, 'ec-first') || r.children.some((c) => hasClass(c, 'ec-chain')))) {
      throw new Error(`${label}: a later row of ${chain.name} names a chain again`);
    }
    widths.add(own.map((r, k) => r.children.length - (k ? 0 : 1)).join(','));
  });
  if (widths.size !== 1) throw new Error(`${label}: the chains are not drawn with the same cells: ${[...widths].join(' | ')}`);
  return rows;
}

check('the census of every chain is drawn alike: the gap, its decay and the diameter, a group of rows a chain', () => {
  const app = makeElement('div');
  sandbox.renderStructureCensus(app, EVERY_CHAIN.chains);
  const text = String(app.textContent);
  if (!text.includes('the census of each chain’s final graphs')) throw new Error('no census heading');
  if (!text.includes('4.00e-3') || !text.includes('1.00e-3')) throw new Error('the gap is not printed');
  if (!text.includes('-1.000')) throw new Error('the gap exponent per x4 is not printed');
  if (!text.includes('2.00')) throw new Error('the dimension the gap implies is not printed');
  if (!text.includes('0.500')) throw new Error('the diameter exponent per x4 is not printed');
  if (!text.includes('128.0')) throw new Error('the diameter is not printed');
  const table = nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'census-table'))[0];
  const rows = alikeChecks(table, EVERY_CHAIN.chains, 3, 'the census');
  const first = rows.slice(0, 3).map((r) => String(r.textContent).replace(/^empty/, ''));
  EVERY_CHAIN.chains.forEach((chain, i) => {
    const own = rows.slice(3 * i, 3 * i + 3).map((r) => String(r.textContent).replace(new RegExp('^' + chain.name), ''));
    if (own.join('|') !== first.join('|')) throw new Error(`the same census reads differently on ${chain.name}`);
  });
  const none = makeElement('div');
  sandbox.renderStructureCensus(none, []);
  if (!String(none.textContent).includes('no structure census')) throw new Error('a law without a census says nothing');
});

check('every chain’s graph is drawn alike: the degrees, the giant against random, the curvature, a verdict a chain, the rule once', () => {
  const five = makeElement('div');
  sandbox.renderTwoChains(five, fiveChains(CHAINS_PAYLOAD));
  const app = makeElement('div');
  const payload = { every_chain: EVERY_CHAIN,
    what_happened: { rung: 65536, clauses: [{ topic: 'how the seeds ended', text: '3 of 3 seeds ended ceiling' },
      { topic: 'how the chains from the empty start moved', text: 'wandering on a plateau: of 190 accepted late moves' }] } };
  sandbox.renderEveryChainGraph(app, payload);
  sandbox.renderWhatHappened(app, payload);
  const text = String(app.textContent);
  if (!text.includes('each chain’s graph')) throw new Error('no heading for every chain’s graph');
  if (!text.includes('40.0%') || !text.includes('50.0%')) throw new Error('the degree shares are not printed');
  if (!text.includes('0.840') || !text.includes('+0.060')) throw new Error('the random-graph giant and the difference are missing');
  if (!text.includes('κ mean')) throw new Error('the curvature column is missing');
  if (!text.includes('-0.6667') || !text.includes('25.0%')) throw new Error('the curvature of the chain from empty is not printed');
  if (!text.includes('0.0000')) throw new Error('a lattice chain’s flat curvature is not printed');
  if (!text.includes('n/a')) throw new Error('a rung measured before 544 does not say so');
  if (!text.includes('-2(d-2)/d')) throw new Error('the known answers are not stated');
  const table = nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'structure-reading-table'))[0];
  const rows = alikeChecks(table, EVERY_CHAIN.chains, 2, 'every chain’s graph');
  const inks = EVERY_CHAIN.chains.map((_, i) => String(rows[2 * i].children[0].attributes.style));
  ['var(--start-empty', 'var(--start-random', 'var(--start-honeycomb', 'var(--start-cubic', 'var(--start-tesseract'].forEach((ink, i) => {
    if (!inks[i].includes(ink)) throw new Error(`the chain ${EVERY_CHAIN.chains[i].name} is not drawn in its own colour: ${inks[i]}`);
  });
  const verdicts = nodesWhere(app, (n) => hasClass(n, 'structure-verdict'));
  if (verdicts.length !== EVERY_CHAIN.chains.length) throw new Error(`${verdicts.length} verdicts for ${EVERY_CHAIN.chains.length} chains`);
  const said = verdicts.map((v) => String(v.textContent));
  if (!said[0].startsWith('empty: no finite dimension by the committed rule')) throw new Error(`the chain from empty reads: ${said[0]}`);
  if (!said[1].startsWith('random: not decidable yet')) throw new Error(`the random chain reads: ${said[1]}`);
  if (!said[3].startsWith('cubic: a finite dimension by the committed rule')) throw new Error(`the cubic chain reads: ${said[3]}`);
  const rule = nodesWhere(app, (n) => hasClass(n, 'ec-rule'));
  if (rule.length !== 1 || !String(rule[0].textContent).includes('-0.3752') || !String(rule[0].textContent).includes('for every chain')) {
    throw new Error('the committed rule is not stated once, for every chain');
  }
  const order = nodesWhere(app, (n) => ['H2', 'H3'].includes(n.tagName)).map((n) => String(n.textContent).split(' (')[0]);
  if (order.join(' | ') !== 'each chain’s graph | the census of each chain’s final graphs | what happened at N=65536') {
    throw new Error(`the sections are ${order.join(' | ')}`);
  }
  if (!text.includes('wandering on a plateau')) throw new Error('what happened is not drawn');
  const empty = makeElement('div');
  sandbox.renderEveryChainGraph(empty, { every_chain: { chains: [{ key: 'empty', name: 'empty', structure: { rungs: [] }, census: [] }] } });
  sandbox.renderWhatHappened(empty, { what_happened: { clauses: [], why: 'no measured seed to read' } });
  if (!String(empty.textContent).includes('no census') || !String(empty.textContent).includes('no measured seed')) {
    throw new Error('an empty reading says nothing');
  }
  const old = makeElement('div');
  sandbox.renderEveryChainGraph(old, null, [{ n: 4096, summary: { census: censusOf(4e-3, 64, 4096) } }]);
  if (!String(old.textContent).includes('4.00e-3')) throw new Error('without the readings, the census of the rungs is not drawn');
  sandbox.renderTwoChains(makeElement('div'), CHAINS_PAYLOAD);
});

const CURVE_KINDS = ['return_probability', 'volume_growth', 'walk_displacement', 'box_covering'];
function curvesPayload(n, keys) {
  const curve = (slope, lift) => ({ x: [1, 2, 4, 8, 16], y: [1, 2, 4, 8, 16].map((x) => lift * x ** slope) });
  const chain = (i) => Object.fromEntries(CURVE_KINDS.map((kind, k) => [kind, curve(k % 2 ? 1.5 : -1, 1 + i)]));
  return { contract: 'every-chain-curves-1', n, chains: keys.map(([key, name]) => ({ key, name })),
    seeds: [0, 1, 2].map((seed) => ({ seed, chains: Object.fromEntries(keys.map(([key], i) => [key, key === 'tesseract' ? null : chain(i)])
      .filter(([, v]) => v)) })) };
}
const CURVE_CHAINS = [['empty', 'empty'], ['given', 'random'], ...MORE.map((name) => [name, name])];

check('a pointer picks the nearest reading, else the line between two, else nothing', () => {
  const points = [{ x: 0, y: 0, head: 'a', lines: ['the point'] }, { x: 100, y: 0, head: 'a', lines: ['the other'] }];
  const segments = [{ x1: 0, y1: 0, x2: 100, y2: 0, head: 'a', lines: ['between two readings:', 'N=64: 1', 'N=256: 2'] }];
  if (sandbox.tcPick(points, segments, 3, 2).lines[0] !== 'the point') throw new Error('a reading under the pointer is not picked');
  const between = sandbox.tcPick(points, segments, 50, 4);
  if (!between || between.lines[0] !== 'between two readings:' || Math.abs(between.x - 50) > 1e-9) throw new Error('the line between two readings is not picked');
  if (sandbox.tcPick(points, segments, 50, 40) !== null) throw new Error('a pointer far from every line picks something');
  if (sandbox.tcPick(points, [], 20, 5).lines[0] !== 'the point') throw new Error('without a line the nearest reading within reach is not picked');
});

check('every chain’s curves are drawn alike: one chart a probe, one line a chain and seed, a chain without curves named', () => {
  sandbox.renderTwoChains(makeElement('div'), fiveChains(CHAINS_PAYLOAD));
  const host = makeElement('div');
  sandbox.cvDraw(host, curvesPayload(4096, CURVE_CHAINS));
  const charts = nodesWhere(host, (n) => hasClass(n, 'cv-cell'));
  if (charts.map((c) => c.attributes['data-kind']).join(',') !== CURVE_KINDS.join(',')) throw new Error('the four probes are not each a chart');
  charts.forEach((chart) => {
    const svg = String(nodesWhere(chart, (n) => hasClass(n, 'cv-plot'))[0].innerHTML);
    for (const key of ['empty', 'given', 'honeycomb', 'cubic']) {
      const lines = (svg.match(new RegExp(`class="cv-line cv-${key}"`, 'g')) || []).length;
      if (lines !== 3) throw new Error(`${chart.attributes['data-kind']}: ${lines} lines for the three seeds of ${key}`);
    }
    if (svg.includes('cv-tesseract')) throw new Error('a chain that kept no curves is drawn');
    for (const ink of ['var(--start-empty', 'var(--start-random', 'var(--start-honeycomb', 'var(--start-cubic']) {
      if (!svg.includes(ink)) throw new Error(`${chart.attributes['data-kind']}: no line in ${ink}`);
    }
  });
  const note = String(nodesWhere(host, (n) => hasClass(n, 'cv-note'))[0].textContent);
  if (!note.includes('drawn: empty, random, honeycomb, cubic') || !note.includes('3 seeds')) throw new Error(`the note reads: ${note}`);
  charts.forEach((chart) => {
    if (chart.attributes['data-eli5'] !== chart.attributes['data-kind'] || !nodesWhere(chart, (n) => hasClass(n, 'tc-bubble')).length) {
      throw new Error(`${chart.attributes['data-kind']}: the curve carries no plain words behind its title`);
    }
    if (!(chart._segments || []).length || !chart._segments.every((g) => g.lines[0] === 'between two readings:')) {
      throw new Error(`${chart.attributes['data-kind']}: a curve between two of its points says nothing`);
    }
    const tips = chart._tips || [];
    if (!tips.length || !tips.some((t) => t.head === 'honeycomb, seed 2') || !tips.every((t) => t.lines[0] === 'N=4,096')) {
      throw new Error(`${chart.attributes['data-kind']}: a point's mouse-over does not name its start, seed and size`);
    }
  });
  const refusing = curvesPayload(4096, CURVE_CHAINS);
  refusing.seeds.forEach((s) => { s.chains.cubic.box_covering = { x: [], y: [], refused: 'NO_SCALING_WINDOW' };
    Object.values(s.chains).forEach((c) => { c.walk_displacement = { x: [], y: [], refused: 'WALK_SATURATED' }; }); });
  const told = makeElement('div');
  sandbox.cvDraw(told, refusing);
  const byKind = Object.fromEntries(nodesWhere(told, (n) => hasClass(n, 'cv-cell')).map((c) => [c.attributes['data-kind'], c]));
  if (!String(byKind.box_covering.textContent).includes('no curve: cubic (no scaling window)') || String(byKind.box_covering.innerHTML).includes('cv-cubic')) {
    throw new Error('a chain a probe refused is not named under the chart of the others');
  }
  if (nodesWhere(byKind.walk_displacement, (n) => hasClass(n, 'cv-plot')).length
      || !String(byKind.walk_displacement.textContent).includes('no curve of any chain: walk saturated')) {
    throw new Error('a probe every chain was refused by does not say so');
  }
  const none = makeElement('div');
  sandbox.cvDraw(none, { chains: CURVE_CHAINS.map(([key, name]) => ({ key, name })), seeds: [] });
  if (!String(none.textContent).includes('no curve was kept at this size')) throw new Error('a size without curves says nothing');
  sandbox.renderTwoChains(makeElement('div'), CHAINS_PAYLOAD);
});

if (process.env.GSD_EVERY_CHAIN_PAYLOAD) {
  check("every chain's graph and curves drawn from the reader's payload", () => {
    const { structure, curves } = JSON.parse(fs.readFileSync(process.env.GSD_EVERY_CHAIN_PAYLOAD, 'utf8'));
    const chains = structure.every_chain.chains;
    sandbox.renderTwoChains(makeElement('div'), structure);
    const app = makeElement('div');
    sandbox.renderEveryChainGraph(app, structure);
    const sizes = Math.max(...chains.map((c) => c.structure.rungs.length));
    const read = chains.filter((c) => c.structure.rungs.length);
    if (read.some((c) => c.structure.rungs.length !== sizes)) throw new Error('reader: the chains are not read at the same sizes');
    alikeChecks(nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'structure-reading-table'))[0], read, sizes, 'reader, the graph');
    alikeChecks(nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'census-table'))[0],
                chains.filter((c) => c.census.some((r) => r.census)), sizes, 'reader, the census');
    const host = makeElement('div');
    sandbox.cvDraw(host, curves);
    const kept = curves.chains.filter((c) => curves.seeds.some((s) => s.chains[c.key]));
    if (kept.length !== curves.chains.length) throw new Error('reader: a chain kept no curves');
    let plots = 0;
    nodesWhere(host, (n) => hasClass(n, 'cv-cell')).forEach((chart) => {
      const kind = chart.attributes['data-kind'];
      const has = (c) => curves.seeds.some((s) => (((s.chains[c.key] || {})[kind] || {}).x || []).length);
      const plot = nodesWhere(chart, (n) => hasClass(n, 'cv-plot'))[0];
      if (!plot && kept.some(has)) throw new Error(`reader: ${kind} is kept and not drawn`);
      if (plot) plots += 1;
      const svg = plot ? String(plot.innerHTML) : '';
      kept.forEach((c) => {
        if (has(c) && !svg.includes(`cv-line cv-${c.key}"`)) throw new Error(`reader: ${kind} lacks ${c.name}`);
        const said = String(chart.textContent);
        if (!has(c) && !said.includes('no curve of any chain: ') && !said.includes(`${c.key === 'empty' ? 'empty' : c.name} (`)) {
          throw new Error(`reader: ${kind} does not say why ${c.name} has no curve`);
        }
      });
    });
    if (plots < 3) throw new Error(`reader: only ${plots} of the four probes drew a curve`);
    console.log("every chain's graph and curves drawn from the reader's payload");
  });
}

const SCORE_SIZES = [1024, 4096, 16384, 65536];
function probeSide(values) {
  return Object.fromEntries(Object.entries(values).map(([k, v]) => [k, { mean: v, se: 0.02, seeds: 3, of: 3, values: [v, v, v] }]));
}
const PLANE = { d_s: 2.0, d_V: 2.02, d_B: 1.98, d_w: 2.0, mean_degree: 4.0, giant_fraction: 1.0 };
const RANDOM = { d_s: 4.1, d_V: 5.6, d_B: 4.5, d_w: 2.4, mean_degree: 6.0, giant_fraction: 1.0 };
function scorePayload() {
  const steps = (v) => Object.fromEntries(['d_s', 'd_V', 'd_B', 'd_w'].map((p) => [p, { step: 0.01, margin: 0.06, from: v, to: v }]));
  const entry = (key, start, kind, extra) => ({ key, start, kind, from_n: 4096, settled: [], steps: {}, residual: null, tau: 0.075,
    einstein: false, points: 0, value: 0, how: 'no probe reads at both sizes', ...extra });
  const five = { settled: ['d_s', 'd_V', 'd_B', 'd_w'], steps: steps(2.0), residual: 0.0, einstein: true, points: 15,
    how: '15 of 15: d_s, d_V, d_B, d_w settle again, and the Einstein relation settles again' };
  return {
    chains: { given_probes_read: true,
      every_chain: [{ name: 'empty', key: 'empty', start: 'the empty graph' }, { name: 'random', key: 'given', start: 'random_at_drawn_degree' },
                    ...MORE_SCORED.map((name) => ({ name, key: name, start: 'periodic_' + name + '_lattice' }))],
      rungs: [256, ...SCORE_SIZES].map((n) => ({ n, seeds: 3, empty: probeSide(PLANE), given: probeSide(RANDOM),
        more_given: { honeycomb: probeSide(RANDOM), cubic: probeSide({ ...PLANE, d_s: 2.6, d_V: 2.8, d_B: 2.7, giant_fraction: 0.55 }),
                      tesseract: n >= 16384 ? {} : probeSide({ ...RANDOM, mean_degree: 8 }) } })) },
    score: { contract: 'gsd-law-score-5', score: 57, of: 100, by: 'empty', chain: 'empty', to_n: 65536, top_n: 65536, points: 15, points_of: 15, einstein: true,
      weights: { empty: 1.0, random: 1.0, lattice: 0.6, kept: 0.3 }, ladder: [1024, 4096, 16384, 65536, 262144, 1048576, 4194304],
      parts: { empty: { weight: 1.0, to_n: 65536, chain: 'empty', depth: 0.5714, points: 57.14, of: 15 },
               random: { weight: 1.0, to_n: null, chain: null, points: 0.0, of: 0 }, lattice: { weight: 0.6, to_n: null, chain: null, points: 0.0, of: 0 },
               kept: { weight: 0.3, to_n: 16384, chain: 'cubic', depth: 0.4286, points: 5.14, of: 2 } },
      sizes: [16384, 65536].map((n) => ({ n, chains: {
        empty: entry('empty', 'empty', 'empty', { ...five, from_n: n / 4, value: n === 65536 ? 57.14 : 42.86 }),
        random: entry('given', 'random', 'random', { steps: steps(4.1), how: 'no probe settles: d_V moves 0.2 of itself, 0.06 allowed' }),
        honeycomb: entry('honeycomb', 'lattice', 'lattice', { fate: 'loses' }),
        cubic: entry('cubic', 'lattice', 'kept', { fate: 'holds', settled: ['d_s', 'd_V'], points: 2, steps: steps(2.7),
          how: '2 of 15: d_s reads at two sizes, d_V reads at two sizes; the lattice start holds, so it counts 0.3' }),
        tesseract: entry('tesseract', 'lattice', 'kept', {}) } })) } };
}
const MORE_SCORED = ['honeycomb', 'cubic', 'tesseract'];

function flowChecks(app, payload, label) {
  const panels = nodesWhere(app, (n) => hasClass(n, 'flow-start'));
  const keys = panels.map((n) => n.attributes['data-chain']);
  const expected = ['empty', 'given', ...((payload.chains.every_chain || []).slice(2).map((c) => c.key))];
  if (keys.join(',') !== expected.join(',')) throw new Error(`${label}: the flow draws ${keys} for ${expected}`);
  const text = String(app.textContent);
  if (!text.includes('finite-size flow, every start')) throw new Error(`${label}: the flow is not headed for every start`);
  return { panels, text };
}

check('the flow is drawn for every start, alike, and shaded where the score reads a geometry', () => {
  const payload = scorePayload();
  const app = makeElement('div');
  sandbox.renderFlowEveryStart(app, payload);
  const { panels, text } = flowChecks(app, payload, 'flow');
  const svgOf = (panel) => String((nodesWhere(panel, (n) => hasClass(n, 'flow-start-svg'))[0] || {}).innerHTML || '');
  const empty = svgOf(panels[0]);
  for (const probe of ['d_s', 'd_V', 'd_B', 'd_w']) {
    const plotted = (empty.match(new RegExp(`${probe} on from empty, N=`, 'g')) || []).length;
    if (plotted !== 5) throw new Error(`${probe} plotted ${plotted} of 5 sizes on the chain from empty`);
  }
  for (const shape of ['<circle', '<polygon', '<rect']) {
    if (!empty.includes(shape)) throw new Error(`no ${shape} markers: the probes are not distinguishable`);
  }
  if ((empty.match(/class="flow-geometry"/g) || []).length !== 2) throw new Error('the chain from empty is not shaded at the two sizes it scores at');
  if (/class="flow-geometry"/.test(svgOf(panels[1]) + svgOf(panels[2]))) throw new Error('a start with no point is shaded');
  if (empty.includes('class="flow-branching"')) throw new Error('the tree line left at 790, so no <d> - 1 is drawn');
  const tesseract = svgOf(panels[4]);
  if ((tesseract.match(/d_s on tesseract, N=/g) || []).length !== 3) throw new Error('the 4D start is not drawn at the sizes it was read');
  for (const want of ['counts 1 · points to N=65,536', 'counts 1 · no probe settles', 'counts 0.3 · points to N=65,536', 'random', 'honeycomb',
                      'points, as the score reads them']) {
    if (!text.includes(want)) throw new Error(`the flow lacks "${want}": ${text}`);
  }
  const unread = scorePayload();
  unread.chains.rungs.forEach((r) => { r.more_given.tesseract = {}; });
  const none = makeElement('div');
  sandbox.renderFlowEveryStart(none, unread);
  if (!String(nodesWhere(none, (n) => hasClass(n, 'flow-start'))[4].textContent).includes('no probe read on this start')) {
    throw new Error('a start with no probe read is not said');
  }
  const nothing = makeElement('div');
  sandbox.renderFlowEveryStart(nothing, { chains: { rungs: [] } });
  if (!String(nothing.textContent).includes('no measured seed')) throw new Error('a law with no measured seed is not said');
});

function scoreChecks(app, score, label) {
  const text = String(app.textContent);
  if (!text.includes(`${score.score} of 100`)) throw new Error(`${label}: the score is not on the page: ${text}`);
  const sizes = nodesWhere(app, (n) => n.tagName === 'TABLE' && hasClass(n, 'ls-sizes'))[0];
  if (!sizes) throw new Error(`${label}: every start at every size is not drawn`);
  const sizeRows = nodesWhere(sizes, (n) => n.tagName === 'TR');
  if (sizeRows.length !== score.sizes.length + 1) throw new Error(`${label}: ${sizeRows.length - 1} sizes drawn for ${score.sizes.length}`);
  const cells = nodesWhere(sizes, (n) => n.tagName === 'TD' && (hasClass(n, 'ls-geometry') || hasClass(n, 'ls-not')));
  const chains = Object.keys(score.sizes[0].chains).length;
  if (cells.length !== score.sizes.length * chains) throw new Error(`${label}: ${cells.length} cells for ${score.sizes.length} sizes of ${chains} starts`);
  const held = score.sizes.reduce((k, size) => k + Object.values(size.chains).filter((e) => e.points > 0).length, 0);
  if (cells.filter((c) => hasClass(c, 'ls-geometry')).length !== held) throw new Error(`${label}: the points drawn are not the score's`);
  return { text, cells };
}

check('the score says who built it, each part, and every start at every size', () => {
  const payload = scorePayload();
  const app = makeElement('div');
  sandbox.renderLawScore(app, payload);
  const { text, cells } = scoreChecks(app, payload.score, 'score');
  for (const want of ['the score', 'the chain from empty: 15 of 15 at N=65,536, all four agreeing by Einstein', 'the random start',
                      'a lattice start, kept', '4 of 7', '57.1', 'Points times depth times who', 'the landscape\u2019s 5th band',
                      '15 of 15 ✓', '2 of 15', '0 of 15']) {
    if (!text.includes(want)) throw new Error(`the score lacks "${want}"`);
  }
  const kept = cells.find((c) => String(c.textContent) === '2 of 15');
  if (!String(kept.attributes.title).includes('d_s: 2.7 to 2.7, a step of 1.0% of itself, 6% allowed: settles')
      || !String(kept.attributes.title).includes('its fate as a lattice start: holds')) {
    throw new Error(`a cell does not say each probe's step against its margin: ${kept.attributes.title}`);
  }
  const top = cells.find((c) => String(c.textContent) === '15 of 15 ✓');
  if (!String(top.attributes.title).includes('the Einstein relation: d_s within 0.0% of 2 d_f / d_w, 7.5% allowed')) {
    throw new Error(`the Einstein relation is not said: ${top.attributes.title}`);
  }
  const unread = makeElement('div');
  sandbox.renderLawScore(unread, { chains: { rungs: [] }, score: null });
  if (!String(unread.textContent).includes('not read')) throw new Error('a law the score has not read is not said');
  const young = makeElement('div');
  sandbox.renderLawScore(young, { chains: { rungs: [] }, score: { score: 0, by: null, chain: null, to_n: null, top_n: 256, sizes: [], parts: {}, weights: {} } });
  if (!String(young.textContent).includes('not yet at N=16,384')) throw new Error('a law not yet at 16,384 nodes is not said');
});

check('the header chip carries the score read from every start, and says when it could not', () => {
  const chip = makeElement('span');
  sandbox.fillScoreChip(chip, scorePayload().score);
  if (String(chip.textContent) !== '57' || chip.attributes.class !== 'hdr-score strong') throw new Error(`the chip reads ${chip.textContent} (${chip.attributes.class})`);
  if (!String(chip.attributes.title).includes('the chain from empty: 15 of 15 at N=65,536')) throw new Error('the chip does not say who built it');
  sandbox.fillScoreChip(chip, { score: 17, by: 'kept', chain: 'honeycomb', to_n: 65536, top_n: 65536, points: 15, points_of: 15, einstein: true });
  if (chip.attributes.class !== 'hdr-score partial' || !String(chip.attributes.title).includes('a lattice start, kept (honeycomb): 15 of 15')) throw new Error('a lattice’s score is not said');
  sandbox.fillScoreChip(chip, { score: 0, by: null, chain: null, to_n: null, top_n: 65536 });
  if (String(chip.textContent) !== '0' || chip.attributes.class !== 'hdr-score zero') throw new Error('a 0 is not drawn as one');
  sandbox.fillScoreChip(chip, null);
  if (String(chip.textContent) !== '?' || !String(chip.attributes.title).includes('unavailable')) throw new Error('an unanswered reading reads as a score');
});

check('the page draws no stability score, no flow of one chain and no factor-4 transitions', () => {
  const page = fs.readFileSync(path.join(uiDir, 'candidate.html'), 'utf8');
  for (const gone of ['function renderStability', 'function renderTransitions', 'function chart(', "'factor-4 transitions'",
                      'finite-size flow, the chain from the empty graph', 'base stability score']) {
    if (page.includes(gone)) throw new Error(`the page still has ${gone}`);
  }
  for (const want of ['renderFlowEveryStart(flowHost,payload)', 'renderLawScore(scoreHost,payload)', 'fillScoreChip(scoreChip,payload&&payload.score)']) {
    if (!page.includes(want)) throw new Error(`the page does not call ${want}`);
  }
  const flow = page.indexOf('app.append(flowHost,scoreHost)'), twoChains = page.indexOf('app.append(twoChainsHost,dexHost)');
  if (!(twoChains >= 0 && flow > twoChains)) throw new Error('the flow and the score are not after the chains');
});

if (process.env.GSD_SCORE_PAYLOAD) {
  check("the flow and the score drawn from the reader's payload", () => {
    const payload = JSON.parse(fs.readFileSync(process.env.GSD_SCORE_PAYLOAD, 'utf8'));
    const flow = makeElement('div');
    sandbox.renderFlowEveryStart(flow, payload);
    flowChecks(flow, payload, 'reader');
    const app = makeElement('div');
    sandbox.renderLawScore(app, payload);
    scoreChecks(app, payload.score, 'reader');
    const chip = makeElement('span');
    sandbox.fillScoreChip(chip, payload.score);
    if (String(chip.textContent) !== String(payload.score.score)) throw new Error('reader: the chip is not the score');
    console.log("the flow and the score drawn from the reader's payload");
  });
}

async function retryChecks() {
  const answers = [503, 503, 200];
  const waits = [];
  sandbox.fetch = () => {
    const status = answers.shift();
    return Promise.resolve({ ok: status === 200, status, json: () => Promise.resolve({ candidate: { id: 'x' } }) });
  };
  const d = await sandbox.jRetry('/candidate-data/1/abc', { sleep: () => Promise.resolve(), onWait: (n) => waits.push(n) });
  if (!d || !d.candidate || waits.join(',') !== '1,2') throw new Error('a busy answer is not asked again');
  sandbox.fetch = () => Promise.resolve({ ok: false, status: 404, json: () => Promise.resolve({}) });
  let thrown = null;
  try { await sandbox.jRetry('/candidate-data/1/abc', { sleep: () => Promise.resolve() }); } catch (e) { thrown = e; }
  if (!thrown || thrown.status !== 404) throw new Error('a missing law is not an error at once');
  sandbox.fetch = () => Promise.resolve({ ok: false, status: 503, json: () => Promise.resolve({}) });
  thrown = null;
  try { await sandbox.jRetry('/candidate-data/1/abc', { tries: 3, sleep: () => Promise.resolve() }); } catch (e) { thrown = e; }
  if (!thrown || thrown.status !== 503) throw new Error('a busy answer that never ends is not reported');
}

async function pageChecks() {
  const id = 'ab'.repeat(32);
  const names = ['empty', 'random', ...MORE];
  const structure = { ...fiveChains(CHAINS_PAYLOAD), campaign_id: '1', candidate_id: id, space_score: FIVE_SCORE,
    starts_reading: STARTS_READING, every_chain: EVERY_CHAIN, score: scorePayload().score,
    what_happened: { rung: 4096, clauses: [{ topic: 'how the seeds ended', text: '3 of 3 seeds ended completed' }] } };
  const sizes = structure.chains.rungs.map((r) => r.n);
  const block = (mean) => ({ mean, se: 0.01, seeds: 3 });
  const data = { campaign_id: '1',
    candidate: { candidate_id: id, campaign_id: '1', state: 'stabilizing', candidate_number: 3, ensemble_code: 'G-3',
      law: 'H = 1.0 * edges', fingerprint_verified: true, dynamics: 'equilibrium', complexity: 1,
      spec: { init: 'empty', terms: [{ op: 'edge_count', params: {}, coeff: { c0: 1, scale: 'one' } }], dynamics: { kind: 'equilibrium', beta: 1, sweeps: 30, move_mix: {} } } },
    rungs: sizes.map((n) => ({ n, summary: { seeds: 3, mean_degree: block(4), connected_fraction: block(1), census: censusOf(4e-3, 64, n) },
      compute: { jobs: 3, attempts: 3, core_seconds: 30, cumulative_core_seconds: 60 },
      channels: ['d_s', 'd_V', 'd_B', 'd_w'].map((channel) => ({ channel, mean: 2, se: 0.02, valid_fraction: 1, n_seeds: 3 })) })),
    equilibration: [], rung_diagnostics: [], engine_decisions: [], proposal_assessments: [], stability: { connectivity_floor: 0.5 } };
  const asked = [];
  const placePayload = { contract: 'gsd-law-place-1', focus: true, conditions_from: "as the dex's check read it",
    terms: [{ op: 'degree_cube_sum', params: {}, coeff: { c0: 0.0115, scale: 'one' } }, { op: 'square_edge_overlap', params: {}, coeff: { c0: -2, scale: 'one' } }],
    class: { name: 'changes square, keeps bcc', role: 'changes', role_words: 'changes a lattice it was given', parked: null,
      said: 'square another, bcc kept', at_n: 4096, shapes: { square: 'branching', bcc: 'flat' }, steadied: ['bcc'], scheme: '915',
      starts: [['empty', 'empty', 'nothing', 'nothing', null, []], ['square', 'another', 'thickened', 'another', 2.01, ['apart']],
        ['bcc', 'kept', 'untouched', 'its own', 3.0, []]] },
    dex: { zone: 4, class: 25, name: 'changes square, keeps bcc', found: 'K3f9a1c' }, place: { region: null, how: 'in focus now' },
    settled: { contract: 'gsd-classes-1', name: 'kept: bcc; another: square; dark: empty, random, triangular, cubic, fcc, tesseract',
      words: { empty: 'dark', given: 'dark', square: 'another', triangular: 'dark', cubic: 'dark', bcc: 'kept', fcc: 'dark', tesseract: 'dark' },
      did: {}, projection_916: 'changes square, keeps bcc', anchors: { square: null, bcc: 'd3' }, unsettled: ['fcc'],
      rule: "a law's class is the word each of its eight starts ends as where that word is the same one size up" },
    scores: { frozen: { score: 27, of: 27, parts: {}, said: 'the score a law was recorded with' },
      makes: { score: 2.5, of: 26, parts: { square: 2, given: 0.5 }, late: [], said: 'what a law makes or changes' } },
    zones: [{ how: 'its centre', label: 'S182-C8-G94', region: 'Z6', stage: 'mapped', edges: 2, held: 1, held_to: null,
      ranges: [{ param: 'term 1 c0', from: 0.0115, down: 0.325, up: 0.55, low: 0.0077625, high: 0.017825, inessential: false,
        edge_down: true, edge_up: false }] }],
    push: { listed: false, ended_at: 16384, rule: 'ceiling' },
    runs: { contract: 'gsd-push-runs-1', live: true,
      words: { whole: 'its run has ended and is kept', running: 'running now', unfreezing: 'taking up its saved state', stored: 'stored: it ran before',
               waiting: 'waiting for a worker: not begun', failed: 'its run failed' },
      sizes: [{ n: 4096, whole: false, counts: { probing: 1, 'to probe': 1, whole: 1 }, typical_seconds: 28, probe_seconds: 60, low_seconds: 27, high_seconds: 29,
                left_seconds: 60, ends_utc: '2026-12-02T18:30:00Z', probe_from: 'its own seeds at this size',
                left_window: [30, 60], ends_window_utc: ['2026-12-02T18:29:30Z', '2026-12-02T18:30:00Z'],
                seeds: [{ seed: 0, state: 'probing', seconds: 27, probe_seconds: 30, probe_left_seconds: 30, all_left_seconds: 30, window_left: [10, 30], campaign: '1' },
                        { seed: 1, state: 'to probe', seconds: 28, probe_left_seconds: 60, all_left_seconds: 60, window_left: [30, 60], campaign: '1' },
                        { seed: 2, state: 'whole', seconds: 29, probe_seconds: 55, campaign: '1' }] },
              { n: 16384, whole: true, counts: { whole: 3 }, typical_seconds: 95, low_seconds: 80, high_seconds: 130, left_seconds: null,
                seeds: [0, 1, 2].map((seed) => ({ seed, state: 'whole', seconds: [80, 95, 130][seed], campaign: '11' })) },
              { n: 65536, whole: false, counts: { running: 1, unfreezing: 1, stored: 1 }, typical_seconds: 640, low_seconds: null, high_seconds: null, left_seconds: 480,
                left_window: [300, 480], ends_window_utc: ['2026-12-02T18:35:00Z', '2026-12-02T18:38:00Z'],
                seeds: [{ seed: 0, state: 'running', seconds: 320, left_seconds: 320, campaign: '11' },
                        { seed: 1, state: 'unfreezing', seconds: 160, before: 155, left_seconds: 480, campaign: '11' },
                        { seed: 2, state: 'stored', seconds: 200, before: 200, left_seconds: 440, campaign: '11' }] },
              { n: 262144, whole: false, counts: { failed: 1, waiting: 2 }, typical_seconds: 5120, low_seconds: null, high_seconds: null, left_seconds: 5120,
                left_window: [2160, 5580], ends_window_utc: ['2026-12-02T19:06:00Z', '2026-12-02T20:03:00Z'],
                seeds: [{ seed: 0, state: 'waiting', seconds: 0, left_seconds: 5120, campaign: '11' },
                        { seed: 1, state: 'failed', seconds: 12, error: 'out of memory', campaign: '11' },
                        { seed: 2, state: 'waiting', seconds: 0, left_seconds: 5120, campaign: '11' }] }] },
    cost: { read_to: 16384, seeds: 3, words: 'each size priced from this law\u2019s own runs', climb: 'a push never skips a rung',
      sizes: [{ n: 64, run: true, automatic: true, seconds: 1, peak_bytes: 20000000, runs: 3, core_hours_spent: 0, push_core_hours: 0,
                seed: { n: 64, low: 1.1, high: 1.4, typical: 1.2, evolve: 1.0, probe: 0.2, seeds: 3, priced: false, from: null, growth: null, memory: { n: 64, low: 19000000, high: 20000000, typical: 20000000, seeds: 3, priced: false, from: null, growth: null } } },
        { n: 256, run: true, automatic: true, seconds: 3, peak_bytes: 30000000, runs: 3, core_hours_spent: 0.01, time_growth: 0.79, memory_growth: 0.29, push_core_hours: 0,
          seed: { n: 256, low: 3.1, high: 3.6, typical: 3.3, evolve: 3.0, probe: 0.3, seeds: 3, priced: false, from: null, growth: [0.69, 0.69], memory: { n: 256, low: 29000000, high: 30000000, typical: 30000000, seeds: 3, priced: false, from: null, growth: [0.29, 0.29] } } },
        { n: 1024, run: true, automatic: true, seconds: 9, peak_bytes: 60000000, runs: 3, core_hours_spent: 0.01, time_growth: 0.79, memory_growth: 0.5, push_core_hours: 0.01,
          seed: { n: 1024, low: 9.2, high: 10.4, typical: 9.9, evolve: 9.0, probe: 0.9, seeds: 3, priced: false, from: null, growth: [0.81, 0.81], memory: { n: 1024, low: 58000000, high: 60000000, typical: 60000000, seeds: 3, priced: false, from: null, growth: [0.5, 0.5] } } },
        { n: 4096, run: true, automatic: true, seconds: 28, peak_bytes: 130000000, runs: 6, core_hours_spent: 0.05, time_growth: 0.82, memory_growth: 0.56, push_core_hours: 0.04,
          seed: { n: 4096, low: 27.5, high: 31, typical: 30, evolve: 28, probe: 2, seeds: 6, priced: false, from: null, growth: [0.82, 0.82], memory: { n: 4096, low: 120000000, high: 130000000, typical: 125000000, seeds: 6, priced: false, from: null, growth: [0.56, 0.56] } } },
        { n: 16384, run: true, automatic: false, seconds: 95, peak_bytes: 300000000, runs: 3, core_hours_spent: 0.08, time_growth: 0.88, memory_growth: 0.6, push_core_hours: 0.12,
          seed: { n: 16384, low: 82, high: 140, typical: 98, evolve: 95, probe: 3, seeds: 3, priced: false, from: null, growth: [0.88, 0.88], memory: { n: 16384, low: 280000000, high: 300000000, typical: 290000000, seeds: 3, priced: false, from: null, growth: [0.6, 0.6] } } },
        { n: 65536, run: false, automatic: false, seconds: 640, growth: 1.5, time_growth: 1.38, memory_growth: 1.0, peak_bytes: 1200000000, core_hours: 0.53, hours: 0.18, core_hours_from_here: 0.53, push_core_hours: 0.65,
          seed: { n: 65536, low: 540, high: 780, typical: 700, evolve: 640, probe: 60, seeds: 0, priced: true, from: [64, 16384], growth: [1.0, 1.38], memory: { n: 65536, low: 1100000000, high: 1200000000, typical: 1150000000, seeds: 0, priced: true, from: [64, 16384], growth: [1.0, 1.0] } } },
        { n: 262144, run: false, automatic: false, seconds: 5120, growth: 1.5, time_growth: 1.5, memory_growth: 1.0, peak_bytes: 4800000000, core_hours: 4.27, hours: 1.42, core_hours_from_here: 4.8, push_core_hours: 4.92,
          seed: { n: 262144, low: 2160, high: 5580, typical: 5000, evolve: 4600, probe: 400, seeds: 0, priced: true, from: [64, 16384], growth: [1.0, 1.38], memory: { n: 262144, low: 4400000000, high: 4800000000, typical: 4600000000, seeds: 0, priced: true, from: [64, 16384], growth: [1.0, 1.0] } } }] },
    reach: { contract: 'gsd-push-reach-1', level: 'both', warning: 'no memory is kept free for the system.',
      host: { total_bytes: 98784247808, available_bytes: 94489280512, reserve_bytes: 10737418240, quarter_bytes: 24696061952 },
      rooms: { both: 73014444032, scouts: 83751862272, none: 94489280512 },
      largest: { both: 240000, scouts: 275000, none: 310000 }, priced_from: 'N=4,096 and N=16,384',
      breaks: { n: 262144, needs_bytes: 80530636800, fits: 'scouts', from: 'N=4,096 and N=16,384' },
      sizes: [{ n: 16384, run: true, needs_bytes: 300000000, fits: 'both', at_once: { both: 3, scouts: 3, none: 3 } },
        { n: 65536, run: false, needs_bytes: 1320000000, from: 'N=4,096 and N=16,384', fits: 'both', at_once: { both: 3, scouts: 3, none: 3 } },
        { n: 262144, run: false, needs_bytes: 80530636800, from: 'N=4,096 and N=16,384', fits: 'scouts', at_once: { both: 0, scouts: 1, none: 1 } }] } };
  placePayload.starts = { empty: 'empty' };
  placePayload.start_costs = { starts: [], rungs: [64, 256, 1024, 4096, 16384].map((n) => ({ n, seeds: n === 4096 ? 1 : 3, by_start: { empty: n === 4096 ? 1 : 3 } })) };
  placePayload.runs.sizes.forEach((size) => size.seeds.forEach((seed) => { seed.start = 'empty'; }));
  if (process.env.GSD_LAW_DUMP) {
    fs.writeFileSync(process.env.GSD_LAW_DUMP, JSON.stringify({ id, data, structure, place: placePayload,
      curves: Object.fromEntries(sizes.map((n) => [n, curvesPayload(n, CURVE_CHAINS)])) }));
  }
  let structureStatus = 200, dexPayload = null;
  const posted = [];
  sandbox.fetch = (url, options) => {
    const u = String(url);
    asked.push(u);
    if (options && options.method === 'POST' && u.endsWith('/api/focus')) {
      posted.push(JSON.parse(options.body));
      return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ ok: true, pushed: [] }) });
    }
    const body = u.includes('/candidate-data/') ? data : u.includes('/structure-data/') ? (structureStatus === 200 ? structure : null)
      : u.includes('/api/focus/law') ? placePayload
      : u.includes('/api/focus/dex-law') ? dexPayload
      : u.includes('/curves-data/') ? curvesPayload(+u.split('/').pop(), CURVE_CHAINS) : null;
    return Promise.resolve({ ok: body !== null, status: body === null ? structureStatus : 200, json: () => Promise.resolve(body || {}) });
  };
  vm.runInContext("currentCampaign='1'", sandbox);
  for (const name of ['term_visual.js', 'law_badge.js']) vm.runInContext(fs.readFileSync(path.join(uiDir, name), 'utf8'), sandbox, { filename: name });
  const settle = async () => { for (let i = 0; i < 40; i += 1) await new Promise((r) => setImmediate(r)); };
  const draw = async () => {
    const root = documentStub.getElementById('app');
    root.textContent = '';
    await sandbox.candidateView(id);
    await settle();
    return root;
  };
  const root = await draw();
  const tables = nodesWhere(root, (n) => n.tagName === 'TABLE' && hasClass(n, 'rung-table'));
  if (tables.length !== 1) throw new Error(`${tables.length} rung tables on the page`);
  const rows = nodesWhere(tables[0], (n) => n.tagName === 'TR' && hasClass(n, 'rung-row'));
  if (rows.map((r) => String(r.children[0].textContent)).join(',') !== sizes.map((n) => `N=${n}`).join(',')) {
    throw new Error(`the rungs table is not one row a size: ${rows.map((r) => String(r.children[0].textContent))}`);
  }
  if (nodesWhere(tables[0], (n) => hasClass(n, 'ec-chain')).length) throw new Error('the rungs table still repeats every chain’s reading');
  if (nodesWhere(root, (n) => n.tagName === 'BUTTON' && hasClass(n, 'push-toggle')).length) throw new Error('944: the header still has a push to the N limit toggle: the controls push');
  const headerSnaps = nodesWhere(root, (n) => hasClass(n, 'header-controls')).flatMap((h) => nodesWhere(h, (n) => n.tagName === 'BUTTON' && hasClass(n, 'push-snap')));
  const actions = nodesWhere(root, (n) => hasClass(n, 'header-controls')).flatMap((h) => nodesWhere(h, (n) => hasClass(n, 'law-action')));
  if (actions.map((n) => String(n.textContent)).join('|') !== 'customize|copy JSON|save JSON|copy picture|save picture' || headerSnaps.length !== 2) {
    throw new Error(`1145: customize, the JSON and the pictures stand together beside the law's name, in one style: ${actions.map((n) => String(n.textContent)).join('|')}`);
  }
  if (String(headerSnaps[1].attributes.title).includes('clipboard') || !String(headerSnaps[0].attributes.title).includes('clipboard')) throw new Error('1145: saving a picture copies nothing; copying it is a button of its own');
  if (nodesWhere(root, (n) => n.tagName === 'CODE' && hasClass(n, 'hdr-hash')).length) throw new Error('944: the header still shows the short hash');
  if (nodesWhere(root, (n) => n.tagName === 'SUMMARY' && String(n.textContent).startsWith('what this law is')).length) throw new Error('944: the identity is still folded under a line');
  if (!asked.some((u) => u.includes(`/api/focus/law?law=${id}&campaign=1`))) throw new Error('the law page does not ask for its law\u2019s class and zone (914)');
  const tabButtons = nodesWhere(root, (n) => n.tagName === 'BUTTON' && n.attributes['data-law-tab-button']);
  if (tabButtons.map((n) => String(n.textContent)).join('|') !== 'the chains over N|trends, flow and score|the probes\u2019 curves|over the run|sizes and graphs|the run\u2019s record') {
    throw new Error(`938, 1081: the law page is not in six tabs, the dex\u2019s readings among the chains: ${tabButtons.map((n) => String(n.textContent)).join('|')}`);
  }
  const panes = nodesWhere(root, (n) => n.attributes['data-law-tab']);
  const paneOf = (name) => panes.find((n) => n.attributes['data-law-tab'] === name);
  if (panes.map((n) => n.attributes['data-law-tab']).join(' ') !== 'chains flow curves run sizes record') throw new Error('938: the six panes stand in the tabs\u2019 order');
  if (panes.map((n) => String(n.attributes.class)).join('|') !== ['law-tab', ...Array(5).fill('law-tab law-tab-off')].join('|')) {
    throw new Error(`921: the page opens on the chains and folds the rest: ${panes.map((n) => String(n.attributes.class)).join('|')}`);
  }
  if (nodesWhere(root, (n) => n.attributes.id === 'lawTabSaid').length) throw new Error('944: the tab shown is still said in a line under the tabs');
  const inPane = (name, pred) => nodesWhere(paneOf(name), pred).length;
  if (inPane('chains', (n) => n.attributes.id === 'twoChains') !== 1 || inPane('chains', (n) => n.tagName === 'H2') !== 1) {
    throw new Error('921: the first tab is the chains, their plots and their table, and nothing else');
  }
  if (inPane('chains', (n) => hasClass(n, 'cv-cell') || hasClass(n, 'tc-run-chart')) !== 0) throw new Error('938: the chains over N still hold the curves or the run');
  if (inPane('curves', (n) => n.attributes.id === 'lawCurves') !== 1 || inPane('curves', (n) => hasClass(n, 'cv-cell')) !== CURVE_KINDS.length) {
    throw new Error('938: the curves tab does not open on the four curves of one size');
  }
  if (inPane('run', (n) => n.attributes.id === 'lawRun') !== 1 || inPane('run', (n) => hasClass(n, 'tc-run-chart')) !== 12) throw new Error('1123: the run tab is not twelve plots');
  if (inPane('flow', (n) => hasClass(n, 'law-score')) !== 1 || inPane('flow', (n) => hasClass(n, 'flow-every')) !== 1) throw new Error('921: the second tab holds the score and the flow');
  if (inPane('sizes', (n) => n.attributes.id === 'theRungs') !== 1 || inPane('sizes', (n) => hasClass(n, 'structure-reading')) !== 1) throw new Error('921: the third tab holds the sizes and every chain\u2019s graph');
  if (!nodesWhere(paneOf('record'), (n) => n.tagName === 'H2').some((n) => String(n.textContent) === 'candidate context')) throw new Error('921: the fourth tab holds the run\u2019s record');
  if (nodesWhere(root, (n) => hasClass(n, 'candidate-place')).some((n) => panes.some((pane) => nodesWhere(pane, (m) => m === n).length))) {
    throw new Error('921: the law\u2019s class, zone and push stand above the tabs, on every one of them');
  }
  const trends = nodesWhere(paneOf('flow'), (n) => n.attributes.id === 'lawTrendsHost');
  const trendCharts = trends.length ? nodesWhere(trends[0], (n) => hasClass(n, 'tc-chart')) : [];
  const trendKeys = trendCharts.map((n) => String(n.attributes['data-quantity']));
  if (trendKeys.join(' ') !== 'step_d_s step_d_V step_d_B step_d_w spread_d_s spread_d_V spread_d_B spread_d_w read_d_s read_d_V read_d_B read_d_w moved step_degree einstein_gap d_reach') {
    throw new Error(`922: the second tab does not open on sixteen trends, four a row: ${trendKeys.join(' ')}`);
  }
  if (nodesWhere(trends[0], (n) => hasClass(n, 'tc-grid')).length !== 4) throw new Error('922: the trends stand in four rows of four');
  if (nodesWhere(trends[0], (n) => n.tagName === 'TABLE' && hasClass(n, 'tc-trends')).length !== 1) throw new Error('922: the trends have the table of their numbers under them');
  if (!trendCharts.every((n) => String(n.attributes['data-about'] || '').length > 40)) throw new Error('922: every trend says what it draws');
  if (inPane('chains', (n) => hasClass(n, 'tc-chart') && /^(step_|spread_|read_|d_reach|einstein_gap)/.test(String(n.attributes['data-quantity']))) !== 0) {
    throw new Error('922: the first tab is as it was: no trend is drawn among the chains');
  }
  tabButtons[5].onclick();
  if (String(paneOf('record').attributes.class) !== 'law-tab' || String(paneOf('chains').attributes.class) !== 'law-tab law-tab-off'
      || String(tabButtons[5].attributes.class) !== 'law-tab-button shown' || tabButtons[0].attributes['aria-selected'] !== 'false') {
    throw new Error('921: a click on a tab shows its pane and folds the others');
  }
  if (!String(tabButtons[5].attributes.title).startsWith('how the chains mixed')) throw new Error('944: a tab says what it holds when the pointer rests on it');
  await draw();
  const again = nodesWhere(documentStub.getElementById('app'), (n) => n.attributes['data-law-tab']);
  if (String(again[5].attributes.class) !== 'law-tab') throw new Error('921: a page drawn again, as it is every fifteen seconds of new readings, keeps the tab that was open');
  nodesWhere(documentStub.getElementById('app'), (n) => n.tagName === 'BUTTON' && n.attributes['data-law-tab-button'])[0].onclick();
  await draw();
  const place = nodesWhere(root, (n) => hasClass(n, 'candidate-place'));
  if (place.length !== 1) throw new Error(`${place.length} blocks of class, zone and push on the law page`);
  const placeText = String(place[0].textContent);
  [' \u00b7 zone 4',
    'its centre of the zone around S182-C8-G94, zone Z6: mapped, 1 of 2 edges held', 'term 1 c0', '0.0077625 (\u221232.5%)',
    '0.017825 (+55.0%)', 'down: held, up: not held',
    'score 57 of 100: the chain from empty: 15 of 15 at N=65,536', '30 to 60 s left', '5 to 8 min left', '36 min to 1.6 h left'].forEach((wanted) => {
    if (!placeText.includes(wanted)) throw new Error(`the law page's place block does not say "${wanted}": ${placeText}`);
  });
  const settledName = nodesWhere(place[0], (n) => hasClass(n, 'place-settled-name'))[0];
  if (!settledName || String(settledName.textContent) !== placePayload.settled.name) throw new Error(`951: a law's class by its eight settled words is not on its class line: ${placeText}`);
  if (!String(settledName.attributes.title).includes('unsettled, the size above reads another word: fcc')) throw new Error('951: the unsettled start is not named for a pointer resting on the class');
  const unnumbered = sandbox.GSD_SYSTEM.classOf;
  sandbox.GSD_SYSTEM.classOf = () => 9;
  await draw();
  const numbered = nodesWhere(root, (n) => hasClass(n, 'place-class-number'));
  sandbox.GSD_SYSTEM.classOf = unnumbered;
  await draw();
  if (/recorded 27|makes 2\.5/.test(placeText)) throw new Error(`1134: a law page says one score: ${placeText}`);
  const heldClass = { settled: placePayload.settled, class: placePayload.class, at: data.engine_decisions };
  Object.assign(placePayload, { settled: null, class: null, unclassed: { starts: [], said: 'random, square, cubic and tesseract not at rest at N=64' } });
  Object.assign(data, { engine_decisions: [{ action: 'run_next', rule: 'settled', at_n: 4096, next_n: 16384, reason: 'on', facts: {} }], next_waits: 'waits for a press on the Dex page: the dex is checked to N=4,096' });
  const lacking = String(nodesWhere(await draw(), (n) => hasClass(n, 'candidate-place'))[0].textContent), everything = String(documentStub.getElementById('app').textContent);
  if (!lacking.includes('class C0: random, square, cubic and tesseract not at rest at N=64') || !lacking.includes('One start is enough for a score; a class waits for all eight.') || lacking.includes('not classed yet')) throw new Error(`1134: a law with no class says which starts it lacks: ${lacking}`);
  if (!everything.includes('next N=16,384, which waits for a press on the Dex page: the dex is checked to N=4,096')) throw new Error('1134: a size above the dex\u2019s says that it waits for a press');
  placePayload.settled = { ...heldClass.settled, name: 'kept: bcc; full: empty, random', words: { ...heldClass.settled.words, empty: 'full' }, anchors: { empty: null } };
  placePayload.class = { ...heldClass.class, starts: [['empty', 'full', 'full', 'nothing', null, []]] };
  const capped = nodesWhere(await draw(), (n) => hasClass(n, 'candidate-place'))[0];
  if (!String(capped.textContent).includes('kept: bcc; hit d32 cap: empty, random') || !String(capped.textContent).includes('empty hit d32 cap') || /\bfull\b/.test(String(capped.textContent))) throw new Error(`1134: a start that hit the cap is said to be full: ${capped.textContent}`);
  Object.assign(placePayload, { settled: heldClass.settled, class: heldClass.class });
  delete placePayload.unclassed; delete data.next_waits; data.engine_decisions = heldClass.at;
  await draw();
  if (numbered.length !== 1 || String(numbered[0].textContent) !== 'C9' || !String(numbered[0].attributes.href).endsWith('/class/9')) throw new Error('1127: the law page links its class by its number');
  if (/scheme 916|K3f9a1c|changes square, keeps bcc/.test(placeText)) throw new Error(`1127: a class has one name, its number and its words: ${placeText}`);
  ['square another', 'bcc kept d3'].forEach((wanted) => {
    if (!placeText.includes(wanted)) throw new Error(`951: each start's outcome is not beside the class: "${wanted}" in ${placeText}`);
  });
  if (nodesWhere(place[0], (n) => hasClass(n, 'start-curves') || hasClass(n, 'law-start-curves')).length || placeText.includes('each start over N')) throw new Error('1150: the table of each start over N is gone from the page');
  const className = nodesWhere(place[0], (n) => hasClass(n, 'place-class-name'))[0];
  ['its eight starts at N=4,096', 'on a threshold, classed as recorded: bcc', 'read by scheme 915'].forEach((wanted) => {
    if (!className || !String(className.attributes.title).includes(wanted)) throw new Error(`944: the class's name does not keep "${wanted}" for a pointer resting on it`);
    if (placeText.includes(wanted)) throw new Error(`944: the class still spells "${wanted}" out on the page`);
  });
  ['0.65 for a push', 'core-hours', 'whole and read', 'evolving, 1 unfreezing', 'automatic', 'its push ended', 'nothing running', 'push to', 'past N=', '+3 seeds', 'N^0.82', 'a whole seed: '].forEach((gone) => {
    if (placeText.includes(gone)) throw new Error(`1091: the controls still say "${gone}": they are one table, N, seeds and a column a start`);
  });
  const pushHeads = nodesWhere(nodesWhere(place[0], (n) => n.attributes.id === 'sizeTable')[0], (n) => n.tagName === 'TH').map((n) => n.attributes['data-start'] || String(n.textContent));
  if (pushHeads.join('|') !== 'N|runs|empty') throw new Error(`1123: a law with no seed read yet has N, the seeds and a column a start its campaign runs: ${pushHeads.join('|')}`);
  const bars = nodesWhere(place[0], (n) => hasClass(n, 'push-seed'));
  const kinds = bars.map((n) => String(n.attributes.class).replace('push-seed push-seed-', ''));
  if (kinds.join(' ') !== 'probing to-probe running unfreezing stored waiting failed waiting') throw new Error(`1091: a seed not read yet draws its bar, a seed read is in the count: ${kinds.join(' ')}`);
  const fills = bars.map((n) => String(n.children[0].attributes.style));
  if (fills.join(' ') !== 'width:50% width:100% width:50% width:25% width:0% width:0% width:100% width:0%') throw new Error(`920, 1079: a bar is as long as its seed's time so far, full once its chains ended or it failed, empty before it begins: ${fills.join(' | ')}`);
  if (bars.filter((n) => n.children[0].attributes['data-of']).length !== 3) throw new Error('1091: the bars of the seeds under way, and no other, grow between two readings of the page');
  const seedTitles = nodesWhere(place[0], (n) => hasClass(n, 'rung-seed')).map((n) => String(n.attributes.title));
  if (seedTitles[0] !== 'seed 0 of empty: probing; 10 to 30 s left until its probes have read it' || seedTitles[3] !== 'seed 1 of empty: taking up its saved state; 3 min of it before it was stopped' || !seedTitles[6].endsWith('its run failed: out of memory')) {
    throw new Error(`944, 1091: a bar says its seed, its state and what is left: ${seedTitles.join(' | ')}`);
  }
  const clocks = nodesWhere(place[0], (n) => hasClass(n, 'push-clock'));
  if (clocks.map((n) => String(n.textContent)).join(' ') !== '0:30 5:20 2:40' || clocks.some((n) => !/^\d+$/.test(String(n.attributes['data-from'])))) {
    throw new Error(`944: a seed running has no clock of the time it has run: ${clocks.map((n) => String(n.textContent)).join(' ')}`);
  }
  sandbox.pushTick(clocks.slice(0, 1), Number(clocks[0].attributes['data-from']) + 95000);
  if (String(clocks[0].textContent) !== '1:35') throw new Error(`944: a clock does not tick: ${clocks[0].textContent}`);
  const placeNow = () => nodesWhere(documentStub.getElementById('app'), (n) => hasClass(n, 'candidate-place'))[0];
  const rowOf = (n) => nodesWhere(placeNow(), (r) => r.tagName === 'TR' && (r.attributes || {})['data-size-row'] === String(n))[0];
  const waiting = (n) => nodesWhere(rowOf(n), (b) => hasClass(b, 'push-seed-waiting')).length;
  const counted = () => nodesWhere(placeNow(), (n) => hasClass(n, 'seeds-count')).map((n) => String(n.textContent));
  if (counted().join('|') !== '3|3|3|1|3|0|0') throw new Error(`944, 1092: the second column is not the seeds read so far, alone: ${counted().join('|')}`);
  const named = nodesWhere(place[0], (n) => hasClass(n, 'candidate-param-chip'));
  if (named.length !== 1 || !/gsd-term-chip[\s\S]*degree_cube_sum/.test(String(named[0].innerHTML))) {
    throw new Error(`919: "term 1 c0" does not carry its term's chip: ${named.map((n) => String(n.innerHTML)).join(' | ').slice(0, 400)}`);
  }
  const strip = nodesWhere(place[0], (n) => hasClass(n, 'dex-cond'));
  if (strip.map((n) => String(n.textContent)).join('') !== 'eAK') throw new Error('the law page does not draw its starts’ conditions');
  if (!String(strip[1].attributes.title).includes('its curvature: branching')) throw new Error('915: a start’s condition does not say its curvature’s word');
  if (nodesWhere(place[0], (n) => n.tagName === 'BUTTON' && n.attributes['data-more']).length) throw new Error('1092: the progress column offers no +: a seed is asked for in a start’s cell');
  const rungRows = nodesWhere(place[0], (n) => n.tagName === 'TR' && /^push-row-/.test(String(n.attributes.class || '')));
  if (rungRows.map((n) => String(n.children[0].textContent)).join('|') !== '64|256|1,024|4,096|16,384|65,536|262,144') throw new Error(`938, 954: the table is not a row a size from 64, each N alone in its cell: ${rungRows.map((n) => String(n.children[0].textContent))}`);
  const hover = rungRows.map((n) => String(n.children[0].attributes.title));
  if (rungRows.some((n) => !hasClass(n.children[1], 'seeds-read')) || nodesWhere(place[0], (n) => hasClass(n, 'rung-progress')).length) throw new Error('1122: the seeds stand second, and no column of bars takes the table’s room');
  if (!hover[4].startsWith('one seed at N=16,384, whichever its start: 82 s to 2 min, from the fastest to the slowest of its 3 seeds here') || !hover[4].includes('the same seeds as its time')
      || !hover[5].includes('priced from every size it ran, N=64 to 16,384') || !hover[5].includes('each held between N and N squared')) {
    throw new Error(`954, 960, 1091: a size does not say what a seed costs for a pointer resting on it: ${hover[4]} | ${hover[5]}`);
  }
  if (sandbox.placeSpan(150, 209) !== '2.5 to 3.5 min' || sandbox.placeSpan(8.9 * 3600, 8.9 * 3600) !== '8.9 h' || sandbox.placeBytesSpan(2 ** 30, 2 ** 30) !== '1.0 to 1.0 GiB') {
    throw new Error(`960, 1135: two ends that print alike are written with one more decimal, never as "about", and once where they are one: ${sandbox.placeSpan(150, 209)} | ${sandbox.placeSpan(8.9 * 3600, 8.9 * 3600)}`);
  }
  const leftCell = nodesWhere(rungRows[5], (n) => hasClass(n, 'push-seeds-said'))[0];
  if (!leftCell || String(leftCell.textContent) !== '5 to 8 min left' || !String(leftCell.attributes.title).startsWith('read between ')) {
    throw new Error(`954: the time left is not the seed's window less what each seed has run: ${leftCell && leftCell.textContent}`);
  }
  if (rungRows.map((n) => n.attributes.class).join(' ') !== 'push-row-run push-row-run push-row-run push-row-run push-row-run push-row-run push-row-run') throw new Error(`1091: a size with a seed of the law, run or asked for, is marked apart from one with none: ${rungRows.map((n) => n.attributes.class).join(' ')}`);
  if (nodesWhere(place[0], (n) => n.tagName === 'BUTTON' && hasClass(n, 'push-snap')).length) throw new Error('944: the picture button is still in the push table');
  ['a push may use 68.0 GiB of this host’s 92.0 GiB, 78.0 GiB with the scouts’ reserve given to it, 88.0 GiB with none kept',
    'one seed fits to about N=240,000, N=275,000 and N=310,000 in that order, priced from its runs at N=4,096 and N=16,384',
    'it breaks at N=262,144, where a seed asks 75.0 GiB (the highest of its memory a seed there, and a tenth more kept in hand; priced from its runs at N=4,096 and N=16,384), which fits with the scouts’ reserve given to the push'].forEach((wanted) => {
    if (!placeText.includes(wanted)) throw new Error(`925: the push line does not say "${wanted}": ${placeText}`);
  });
  if (waiting(16384) !== 0) throw new Error(`1092: no seed waits before one is asked for: ${waiting(16384)}`);
  const box = nodesWhere(documentStub.getElementById('app'), (n) => hasClass(n, 'candidate-place'))[0];
  const controls = nodesWhere(box, (n) => n.attributes.id === 'lawControls')[0];
  const fold = nodesWhere(box, (n) => n.tagName === 'BUTTON' && hasClass(n, 'place-fold'))[0];
  if (!controls || !fold || String(controls.attributes.class) !== 'law-controls') throw new Error('944: the controls have no fold, or open folded');
  if (nodesWhere(controls, (n) => hasClass(n, 'dex-cond')).length) throw new Error('944: the class is still inside the controls');
  fold.onclick();
  if (String(controls.attributes.class) !== 'law-controls place-folded' || String(box.attributes.class) !== 'candidate-place') throw new Error('944: the fold does not fold the controls alone');
  const summary = nodesWhere(controls, (n) => hasClass(n, 'law-controls-head')).map((n) => String(n.textContent));
  if (summary.join('') !== '▸controlsN=4,096: 1 of 3 read, 30 to 60 s left · N=65,536: 0 of 3 read, 5 to 8 min left · N=262,144: 0 of 3 read, 36 min to 1.6 h left') throw new Error(`944: the folded controls do not keep a line of what runs and what is left: ${summary.join('')}`);
  fold.onclick();
  if (String(controls.attributes.class) !== 'law-controls') throw new Error('944: the fold does not open again');
  const savedRuns = placePayload.runs.sizes;
  placePayload.push = { listed: true, to: 262144, room: 'none', by: 'the operator' };
  const over = await draw();
  const overPlace = nodesWhere(over, (n) => hasClass(n, 'candidate-place'))[0];
  if (!String(overPlace.textContent).includes('on the push list to N=262,144, with no reserve kept, by the operator')) throw new Error('925: a listed push does not say which reserves it keeps');
  const stop = nodesWhere(overPlace, (n) => n.tagName === 'BUTTON' && hasClass(n, 'push-stop'));
  if (stop.length !== 1 || String(stop[0].textContent) !== 'stop pushing') throw new Error('956: a law on the push list offers to stop its push on its own page');
  await stop[0].onclick();
  await settle();
  if (posted.length !== 1 || posted[0].do !== 'unpush' || posted[0].law !== id) throw new Error(`956: stop pushing asks the focus to take it off the list: ${JSON.stringify(posted[0])}`);
  placePayload.push = { listed: false, ended_at: 16384, rule: 'ceiling' };
  placePayload.runs.sizes = savedRuns;
  const ended = await draw();
  const endedPlace = nodesWhere(ended, (n) => hasClass(n, 'candidate-place'))[0];
  if (nodesWhere(endedPlace, (n) => n.tagName === 'BUTTON' && hasClass(n, 'push-stop')).length) throw new Error('956: a push that ended offers no stop');
  const top_n = sizes[sizes.length - 1];
  if (String(tableCell(root, 'mean_degree', 'given', top_n).textContent) !== '5.500 ± 0.010') throw new Error('the given chain’s own mean degree is not in the table');
  if (String(tableCell(root, 'mean_degree', 'empty', top_n).textContent) !== '4.000 ± 0.010') throw new Error('the mean degree of the chain from empty is not in the table');
  if (!String(tableOf(root).textContent).includes('◌ 1.727')) throw new Error('a withheld probe of a further chain is not drawn hollow in the table');
  const makeup = nodesWhere(root, (n) => hasClass(n, 'candidate-composition'));
  const [lawTop] = root.children, [cardAt, besideIt] = lawTop.children;
  if (!hasClass(lawTop, 'law-top') || hasClass(lawTop, 'bare') || !hasClass(cardAt, 'law-card') || !/law-badge[\s\S]*data-badge-hash[\s\S]*data-badge-heat[\s\S]*data-badge-seen/.test(String(cardAt.innerHTML))) throw new Error(`the card of the law is the first thing on its page: ${String(cardAt.innerHTML).slice(0, 200)}`);
  if (nodesWhere(besideIt, (n) => hasClass(n, 'header-controls')).length !== 1 || nodesWhere(besideIt, (n) => hasClass(n, 'ensemble-code')).map((n) => String(n.textContent)).join() !== sandbox.window.GSD_SYSTEM.shortName(id)) throw new Error('beside it stand its buttons, and its name for who cannot see the card');
  if (makeup.length !== 1 || !/candidate-exact-law/.test(String(makeup[0].innerHTML)) || !nodesWhere(makeup[0], (n) => hasClass(n, 'law-dynamics')).length) throw new Error(`1154: beside its card a law\u2019s page has its formula and how it moves in words: ${makeup.map((n) => String(n.innerHTML).slice(0, 200)).join('|')}`);
  if (/^[0-9a-f]{16,64}$/.test(id) !== String(cardAt.innerHTML).includes(`data-badge-law="${id}"`)) throw new Error('its card carries the hash of the law');
  const dynamics = nodesWhere(root, (n) => n.tagName === 'TABLE' && hasClass(n, 'law-dynamics'));
  if (dynamics.length !== 1 || !String(dynamics[0].textContent).includes('locality')) throw new Error('the law page has no dynamics table');
  const firstH2 = nodesWhere(root, (n) => n.tagName === 'H2')[0];
  const order = nodesWhere(root, (n) => n === dynamics[0] || n === firstH2);
  if (order[0] !== dynamics[0]) throw new Error('the dynamics table is not above the readings');
  const heads = nodesWhere(root, (n) => n.tagName === 'H2').map((n) => String(n.textContent));
  const wanted = ['finite-size flow, every start', 'the score', 'the rungs', 'each chain’s graph', 'what happened'];
  const places = wanted.map((w) => heads.findIndex((h) => h.startsWith(w)));
  if (places.some((p) => p < 0) || places.some((p, i) => i && p < places[i - 1])) throw new Error(`the sections are ${heads.join(' | ')}`);
  const chainsAt = heads.findIndex((h) => h.includes('five chains'));
  if (!(chainsAt >= 0 && chainsAt < places[0])) throw new Error('the chains are not the first section of the readings');
  const largest = Math.max(...sizes);
  const curvesAsked = asked.filter((u) => u.includes('/curves-data/'));
  if (curvesAsked.some((u) => !u.endsWith(`/${largest}`)) || !curvesAsked.length) throw new Error(`938: the curves tab does not open on the largest size alone: ${curvesAsked}`);
  const pickers = nodesWhere(root, (n) => hasClass(n, 'cv-size'));
  if (pickers.map((n) => String(n.textContent)).join(',') !== [...sizes.slice().sort((a, b) => a - b).map((n) => 'N=' + n.toLocaleString('en-US')), 'every size, stacked'].join(',')
      || !hasClass(pickers.find((n) => n.attributes['data-cv-n'] === String(largest)), 'selected')) {
    throw new Error(`938: the curves do not offer each size and every size stacked, the largest chosen: ${pickers.map((n) => String(n.textContent))}`);
  }
  if (nodesWhere(root, (n) => hasClass(n, 'cv-cell')).length !== CURVE_KINDS.length) throw new Error('the curves of one size are not drawn four');
  const curveLetter = nodesWhere(root, (n) => n.tagName === 'H2' && n.attributes.id === 'everyChainCurves')[0].attributes['data-letter'];
  const firstCurves = nodesWhere(root, (n) => hasClass(n, 'cv-cell'));
  if (firstCurves.map((c) => c.attributes['data-num']).join(',') !== [1, 2, 3, 4].map((i) => curveLetter + i).join(',')) throw new Error(`938: the curves are not numbered in their own section: ${firstCurves.map((c) => c.attributes['data-num'])}`);
  pickers.find((n) => n.attributes['data-cv-n'] === 'all').onclick();
  await settle();
  sizes.forEach((n) => { if (!asked.includes(`/curves-data/1/${id}/${n}`)) throw new Error(`the curves of N=${n} were not asked for once every size is pressed: ${asked}`); });
  const curveRows = nodesWhere(root, (n) => hasClass(n, 'cv-n')).map((n) => String(n.textContent));
  if (curveRows.join(',') !== sizes.slice().sort((a, b) => b - a).map((n) => 'N=' + n.toLocaleString('en-US')).join(',')) {
    throw new Error(`938: every size stacked is not a row a size, the largest first: ${curveRows}`);
  }
  if (nodesWhere(root, (n) => hasClass(n, 'cv-cell')).length !== CURVE_KINDS.length * sizes.length) throw new Error('the curves are not drawn four a size');
  const h2 = nodesWhere(root, (n) => n.tagName === 'H2');
  if (h2.map((n) => n.attributes['data-letter']).join('') !== 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.slice(0, h2.length)) {
    throw new Error(`the sections are not lettered A to Z in order: ${h2.map((n) => n.attributes['data-letter'])}`);
  }
  const letter = h2[chainsAt].attributes['data-letter'];
  const section = nodesWhere(root, (n) => n.attributes && n.attributes.id === 'twoChains')[0];
  const plots = nodesWhere(section, (n) => hasClass(n, 'tc-chart'));
  const grid = plots.filter((n) => n.attributes['data-quantity']);
  if (grid.map((n) => n.attributes['data-num']).join(',') !== Array.from({ length: 16 }, (_, i) => letter + (i + 1)).join(',')) {
    throw new Error(`the grid is not numbered ${letter}1 to ${letter}16: ${grid.map((n) => n.attributes['data-num'])}`);
  }
  const badge = nodesWhere(grid[0], (n) => hasClass(n, 'pg-num'))[0];
  if (!badge || String(badge.textContent) !== letter + '1' || !String(badge.attributes.title || '').includes('mean degree')) {
    throw new Error('a plot does not carry its number, with what it draws on the number');
  }
  const tableHead = nodesWhere(tableOf(root), (n) => n.tagName === 'TH')[0];
  if (tableHead.attributes['data-num'] !== letter + '17') throw new Error(`the table is not numbered after the grid: ${tableHead.attributes['data-num']}`);
  const curveCells = nodesWhere(root, (n) => hasClass(n, 'cv-cell'));
  if (curveCells[0].attributes['data-num'] !== curveLetter + '1' || curveCells[curveCells.length - 1].attributes['data-num'] !== curveLetter + curveCells.length) {
    throw new Error('the curves are not numbered in their own section, row by row');
  }
  if (!curveCells.every((c) => (c._tips || []).length && c._tips.every((t) => /, seed \d+$/.test(t.head) && /^N=[\d,]+$/.test(t.lines[0])))) {
    throw new Error('a curve’s mouse-over does not name its start, its seed and its size');
  }
  placePayload.start_costs = START_COSTS;
  placePayload.starts = START_PAGE.starts;
  placePayload.given_start = 'random_mean_degree_11.443475';
  placePayload.runs.sizes[0].seeds.push({ start: 'bcc', seed: 8, state: 'waiting' });
  posted.length = 0;
  placePayload.paper = { empty: { reason: 'a move is taken', why: 'an add does not raise the energy (-1): it is taken', untouched: false },
    bcc: { reason: 'cannot move', why: 'every single move raises the energy, the least by 2 (a delete)', untouched: true } };
  placePayload.told = { said: 'told from the law alone', nearest: 9, starts: { empty: { word: 'dark', share: 0.7, certain: false, laws: [['e'.repeat(64), 'dark'], ['f'.repeat(64), 'dark'], ['9'.repeat(64), 'full']] },
    bcc: { word: 'kept', share: 1, certain: true } } };
  const settledWas = placePayload.settled;
  placePayload.settled = Object.assign({ words: {} }, settledWas, { words: Object.assign({}, (settledWas || {}).words, { empty: 'a line', bcc: 'kept' }) });
  const unified = await draw();
  const uPlace = nodesWhere(unified, (n) => hasClass(n, 'candidate-place'))[0];
  const ladders = nodesWhere(uPlace, (n) => n.tagName === 'TABLE' && hasClass(n, 'push-rungs'));
  if (ladders.length !== 1 || ladders[0].attributes.id !== 'sizeTable') throw new Error(`1081: the controls hold ${ladders.length} tables of the ladder, not one`);
  for (const gone of ['startCosts', 'startTrend', 'startTrendTable', 'startTrendChart']) {
    if (nodesWhere(uPlace, (n) => (n.attributes || {}).id === gone).length) throw new Error(`1081: the controls still draw #${gone}: the ladder stands once`);
  }
  const uText = String(uPlace.textContent);
  for (const gone of ['the rest of the machine', 'next size alone', 'reach alone', 'time a seed, by size', '% CPU']) {
    if (uText.includes(gone)) throw new Error(`1081: the controls still say "${gone}"`);
  }
  const uHeads = nodesWhere(ladders[0], (n) => n.tagName === 'TH').map((n) => (n.attributes['data-start'] ? `start ${n.attributes['data-start']}` : String(n.textContent).trim()));
  const uShapes = nodesWhere(ladders[0], (n) => hasClass(n, 'start-geo')).map((n) => String(n.textContent));
  if (uShapes.join('|') !== '0D, mean degree 0|no dimension, mean degree 11.44|3D, mean degree 8') throw new Error(`each start's column does not say the dimension and the mean degree it starts at, the random one this law's own: ${uShapes.join('|')}`);
  if (uHeads.join('|') !== 'N|runs|start empty|start given|start bcc') {
    throw new Error(`1122: the one table is not N, seeds and a column a start: ${uHeads.join('|')}`);
  }
  const uRows = nodesWhere(ladders[0], (n) => n.tagName === 'TR' && (n.attributes || {})['data-size-row']);
  if (uRows.map((n) => n.attributes['data-size-row']).join(' ') !== '64 256 1024 4096 16384 65536 262144' || uRows.some((n) => n.children.length !== 5)) {
    throw new Error(`1081: a row a size, each with a cell a start: ${uRows.map((n) => `${n.attributes['data-size-row']}:${n.children.length}`).join(' ')}`);
  }
  const at = (n, start) => nodesWhere(uRows.find((r) => r.attributes['data-size-row'] === String(n)), (c) => c.tagName === 'TD' && c.attributes['data-start'] === start)[0];
  if (!String(at(4096, 'bcc').textContent).includes('6 seeds') || !String(at(4096, 'bcc').textContent).includes('0.40 GiB') || !String(at(64, 'bcc').textContent).startsWith('—') || !String(at(262144, 'bcc').textContent).startsWith('—')) {
    throw new Error(`1081: a start’s cell says its time, its seeds and its memory where it ran, a dash where it did not: ${at(4096, 'bcc').textContent}`);
  }
  const seedsColumn = uRows.map((r) => r.children[1]);
  const seedCounts = seedsColumn.map((c) => String(nodesWhere(c, (n) => hasClass(n, 'seeds-count'))[0].textContent)).join('|');
  if (seedCounts !== '0|0|9|12|0|0|0' || seedsColumn.some((c) => !hasClass(c, 'seeds-read'))
      || !String(seedsColumn[3].attributes.title).startsWith('12 runs kept at N=4,096, every start\u2019s seeds added up: 3 empty, 3 random, 6 bcc')) {
    throw new Error(`1122: the seeds column is the sum of its row’s starts: ${seedCounts} | ${seedsColumn[3].attributes.title}`);
  }
  const seedsHead = nodesWhere(ladders[0], (n) => n.tagName === 'TH' && hasClass(n, 'seeds-read-head'))[0];
  if (!String(seedsHead.attributes.title).startsWith('the runs kept at this size, every start\u2019s seeds added up')) throw new Error(`1122: the seeds heading says what it counts: ${seedsHead.attributes.title}`);
  const whose = ['empty', 'given', 'bcc'].map((start) => `${start}:${nodesWhere(at(4096, start), (n) => hasClass(n, 'rung-seed')).length}${nodesWhere(at(4096, start), (n) => hasClass(n, 'start-count')).map((n) => ` ${n.attributes['data-start-count']} ${n.textContent}`).join('')}`).join('|');
  if (whose !== 'empty:0 2 1 running, 1 to probe|given:0|bcc:0 1 1 waiting') throw new Error(`1123, 1150: a seed under way is counted in the column of its own start and in no other: ${whose}`);
  const bccHead = nodesWhere(ladders[0], (n) => n.tagName === 'TH' && n.attributes['data-start'] === 'bcc')[0];
  if (!String(bccHead.attributes.title).includes('a seed of it fits the push’s room to N=4,096')) throw new Error(`1129: a start’s heading says how far it reaches: ${bccHead.attributes.title}`);
  const paperRow = nodesWhere(ladders[0], (n) => n.tagName === 'TR' && (n.attributes || {}).id === 'sizePaperRow')[0];
  const paperCells = nodesWhere(paperRow, (n) => n.tagName === 'TD' && hasClass(n, 'size-start-trend'));
  if (paperCells.map((n) => String(n.textContent)).join('|') !== 'a move is taken|—|cannot move' || !String(paperCells[2].attributes.title).startsWith('every single move raises')) {
    throw new Error(`1128: a start the paper can call before it runs says so in its column: ${paperCells.map((n) => String(n.textContent)).join('|')}`);
  }
  const toldCells = nodesWhere(nodesWhere(ladders[0], (n) => n.tagName === 'TR' && (n.attributes || {}).id === 'sizeToldRow')[0], (n) => n.tagName === 'TD' && hasClass(n, 'size-start-trend'));
  if (toldCells.map((n) => String(n.textContent)).join('|') !== 'dark 2 of 3, came a line|—|kept certain, as it came' || !hasClass(toldCells[0], 'warn') || !String(toldCells[2].attributes.title).includes('certain')) {
    throw new Error(`1140: how each start ends is told before it runs, beside how it came: ${toldCells.map((n) => String(n.textContent)).join('|')}`);
  }
  placePayload.settled = settledWas; delete placePayload.told;
  const plus = nodesWhere(uPlace, (n) => n.tagName === 'BUTTON' && n.attributes['data-start-more']);
  const offered = plus.map((n) => n.attributes['data-start-more']).join(' ');
  const UNIFIED_OFFERED = [64, 256, 1024, 4096, 16384].map((n) => `empty:${n} given:${n} bcc:${n}`).join(' ');
  if (offered !== UNIFIED_OFFERED || plus.some((n) => String(n.textContent) !== '+')) {
    throw new Error(`1094: every start, empty included, offers seeds of its own at each size it ran and one past: ${offered}`);
  }
  const press = (key) => plus.find((n) => n.attributes['data-start-more'] === key);
  if (!press('bcc:16384').disabled || press('bcc:4096').disabled || !String(press('bcc:16384').attributes.title).includes('does not fit the push’s room at N=16,384')) throw new Error('1081: a start that does not fit at a size offers no seed there');
  await press('bcc:4096').onclick();
  await settle();
  await press('given:4096').onclick();
  await settle();
  await press('empty:1024').onclick();
  await settle();
  if (posted.length !== 3 || JSON.stringify(posted[1].starts) !== '["random"]' || JSON.stringify(posted[2].starts) !== '["empty"]' || posted[2].n !== 1024 || !String(press('empty:1024').attributes.title).startsWith('one more seed of empty at N=1,024, that start alone')) {
    throw new Error(`1123: a press under a start asks for a seed of that start alone: ${JSON.stringify(posted[2])}`);
  }
  if (posted[0].do !== 'more_seeds' || posted[0].n !== 4096 || posted[0].count !== 1 || JSON.stringify(posted[0].starts) !== '["bcc"]' || posted[0].law !== id
      || JSON.stringify(posted[1].starts) !== '["random"]' || posted[1].n !== 4096) {
    throw new Error(`1081: a press in a start’s cell asks for seeds of that start at that size, by the study’s name for it: ${JSON.stringify(posted)}`);
  }
  const EMPTY_FILM = 'C3_abcd~12345678~ef01_N4096_empty_seed8.mp4', SO_FAR = 'C3_abcd~12345678~ef01_N4096_empty_seed8_sweep120000.mp4', BY_HAND = 'knot_abcd~12345678~ef01_N64_cubic_seed2.mp4';
  const seed = (n, start, number, more) => ({ n, start, seed: number, job: null, settled: true, status: null, attempt: null, failed: null, refused: null, made: false, ...more });
  const making = { attempt: 'film-a-given-n4096-s9', status: 'running', start: 'given', n: 4096, seed: 9, left: { phase: 'layout', done: 75, of: 150, share: 0.5, left_seconds: 42, said: 'layout: 75 of 150' } };
  const queued = { attempt: 'film-a-given-n4096-s4', status: 'submitted', start: 'given', n: 4096, seed: 4, waits: { left_seconds: 90, said: 'waits for a free slot' } };
  placePayload.films = { contract: 'gsd-films-7', said: 'a film is a chain\u2019s seed run again', room_bytes: 80 * GIB, video: 'video', owed: 5, kept: [],
    seeds: [seed(4096, 'bcc', 3, { settled: false, job: 'job-3' }), seed(4096, 'bcc', 8), seed(4096, 'given', 4), seed(4096, 'given', 9), seed(4096, 'empty', 8), seed(4096, 'empty', 9, { failed: 'its run went another way than its record' }),
      seed(65536, 'bcc', 1, { refused: 'a film at N=65,536 needs 356.0 GiB and the host\u2019s room is 80.0 GiB: the largest N that fits is 16,384' })], films: [] };
  const filmPage = async () => nodesWhere(await draw(), (n) => hasClass(n, 'candidate-place'))[0];
  const byId = (page, wanted) => nodesWhere(page, (n) => (n.attributes || {}).id === wanted)[0];
  const presses = (page) => Object.fromEntries(nodesWhere(page, (n) => (n.attributes || {})['data-videos-press']).map((n) => [n.attributes['data-videos-press'], n]));
  const seedButtons = (page) => nodesWhere(page, (n) => n.tagName === 'BUTTON' && n.attributes['data-seed-video']);
  const seedAt = (page, key) => seedButtons(page).find((n) => n.attributes['data-seed-video'] === key);
  placePayload.surfaces = { contract: 'gsd-law-surfaces-1', said: 'what the last graph of each ended run is', left: 0, sizes: [{ n: 64, ended: 9, closed: 8, kinds: [
    { kind: 'closed', name: 'torus', faces: 'squares', runs: 6, betti: [1, 2, 1], starts: { empty: 4, given: 2 }, sizes: { '4 round, 16 long': 2, '8 round, 8 long': 4 } },
    { kind: 'closed', name: 'Klein bottle', faces: 'squares', runs: 1, betti: [1, 1, 0], starts: { empty: 1 }, sizes: {} },
    { kind: 'apart', name: '2 closed sheets apart', faces: null, runs: 1, betti: null, starts: { bcc: 1 }, sizes: {} }, { kind: 'none', name: 'no closed sheet', faces: null, runs: 1, betti: null, starts: { given: 1 }, sizes: {} }] }] };
  const surfaced = byId(await filmPage(), 'lawSurfaces'), surfacesNamed = nodesWhere(surfaced, (n) => (n.attributes || {})['data-surface']);
  if (!String(surfaced.textContent).startsWith('surfaces N=64: 8 of 9 ended runs closed ') || surfacesNamed.map((n) => String(n.textContent)).join('|') !== '6 tori Betti 1 2 1|1 Klein bottle Betti 1 1 0|1 as 2 closed sheets apart|1 no closed sheet') throw new Error(`1153: the law's page names the surfaces its runs ended as: ${surfaced.textContent}`);
  if (surfacesNamed[0].attributes.title !== 'from empty 4, random 2; steps: 4 of 8 round, 8 long; 2 of 4 round, 16 long') throw new Error(`1153: from which starts, and how many steps round and long: ${surfacesNamed[0].attributes.title}`);
  if (!/data-badge-end="torus:6"[\s\S]*data-badge-end="Klein bottle:1"/.test(sandbox.window.GSD_BADGE.html({ terms: [{ op: 'edge_count', coeff: { c0: 1 } }], dynamics: {} }, { law: id }))) throw new Error('and its badge says what its runs became');
  placePayload.surfaces.sizes = [{ n: 256, ended: 3, closed: 3, kinds: [{ kind: 'closed', name: 'torus', runs: 3, betti: [1, 2, 1], starts: { empty: 3 }, sizes: {} }], probes: { wide: { runs: 2, d_s: [1.894, 1.95, 2.026, 2], d_V: [1.98, 1.98, 1.98, 2] }, long: { runs: 1, d_s: [0.97, 0.97, 0.97, 1] } } }];
  const readOn = String(byId(await filmPage(), 'lawSurfaces').textContent);
  if (!readOn.endsWith('the probes read 2 wide: d_s 1.95 (1.89 to 2.03), d_V 1.98; 1 long, thin: d_s 0.97')) throw new Error(`1157: beside what the links say, what the probes read, the tubes apart: ${readOn}`);
  delete placePayload.surfaces;
  if (byId(await filmPage(), 'lawSurfaces')) throw new Error('1153: a law whose runs say nothing of it has no such line');
  let filmed = await filmPage();
  const stands = (filmed.children || []).map((n) => (n.attributes || {}).id || (n.attributes || {}).class);
  if (stands.indexOf('lawVideos') !== stands.indexOf('law-class-card') + 1 || stands.indexOf('lawControls') !== stands.indexOf('lawVideos') + 1) throw new Error(`1150: the videos stand between the class and the controls: ${stands.join(' ')}`);
  if (seedButtons(filmed).length || byId(filmed, 'videosFold').attributes['aria-expanded'] !== 'false' || !String(byId(filmed, 'videosSaid').textContent).startsWith('none yet, 7 seeds')) throw new Error('1150: with no video yet the box is folded, and says how many seeds there are');
  if (String(presses(filmed).all.textContent) !== 'generate for all seeds (5)' || presses(filmed).all.disabled || presses(filmed).stop) throw new Error(`1150: folded, every seed can be asked for: ${Object.keys(presses(filmed)).join(' ')}`);
  await presses(filmed).all.onclick(); await settle();
  if (JSON.stringify(posted[posted.length - 1]) !== JSON.stringify({ do: 'film', every_seed: true, law: id })) throw new Error(`1150: one press asks for every seed: ${JSON.stringify(posted[posted.length - 1])}`);
  placePayload.films.films = [making, queued];
  Object.assign(placePayload.films.seeds[2], { status: 'submitted', attempt: queued.attempt }); Object.assign(placePayload.films.seeds[3], { status: 'running', attempt: making.attempt });
  Object.assign(placePayload.films.seeds[4], { made: true });
  const keptAs = (file, n, start, number, more) => ({ file, n, start, seed: number, sweep: null, bytes: 3260000, attempt: null, cover: false, end_said: null, ...more });
  placePayload.films.kept = [keptAs(BY_HAND, 64, 'cubic', 2), keptAs(EMPTY_FILM, 4096, 'empty', 8, { attempt: 'film-a-empty-n4096-s8', cover: true, end_said: 'the end: no edge is left' }), keptAs(SO_FAR, 4096, 'empty', 8, { sweep: 120000 })];
  filmed = await filmPage();
  if (byId(filmed, 'videosFold').attributes['aria-expanded'] !== 'true') throw new Error('1150: with a video there the box is open');
  const tiles = nodesWhere(filmed, (n) => n.tagName === 'FIGURE' && (n.attributes || {})['data-video']);
  if (tiles.map((n) => n.attributes['data-video']).join('|') !== [BY_HAND, EMPTY_FILM, SO_FAR].join('|')) throw new Error(`1150: every video of the law in the folder is there, by its file: ${tiles.map((n) => n.attributes['data-video']).join('|')}`);
  const played = nodesWhere(tiles[1], (n) => n.tagName === 'VIDEO')[0].attributes, renamed = nodesWhere(tiles[0], (n) => n.tagName === 'VIDEO')[0].attributes;
  if (!String(played.src).endsWith(`/api/focus/film?law=${id}&file=${encodeURIComponent(EMPTY_FILM)}`) || !String(played.poster).endsWith('attempt=film-a-empty-n4096-s8&part=cover') || played.preload !== 'none' || renamed.poster || renamed.preload !== 'metadata') throw new Error(`1150: a video is played from its file and shown by its last frame: ${JSON.stringify([played, renamed])}`);
  if (!String(tiles[2].textContent).includes('so far, to sweep 120,000')) throw new Error(`1150: a video of a run under way says how far it goes: ${tiles[2].textContent}`);
  const link = nodesWhere(tiles[1], (n) => n.tagName === 'A' && n.attributes['data-film-get'])[0];
  if (!link || link.attributes.download !== EMPTY_FILM || link.attributes.href !== played.src || String(link.textContent) !== '\u2913') throw new Error(`1145: beside it stands its download, by the name it is kept under: ${link && JSON.stringify(link.attributes)}`);
  const visual = nodesWhere(filmed, (n) => (n.attributes || {})['data-visualizing'] === making.attempt)[0];
  if (!visual || visual.tagName !== 'FIGURE' || !String(visual.textContent).includes('placing its nodes') || !String(visual.textContent).includes('75 of 150') || !String(visual.textContent).includes('42 s left') || !nodesWhere(visual, (n) => String((n.attributes || {}).style).includes('width:50')).length) throw new Error(`1150: one being made shows how far it is, among the videos: ${visual && visual.textContent}`);
  const cellSeeds = seedButtons(filmed).map((n) => `${n.attributes['data-seed-video']}${n.disabled || n.attributes.disabled !== undefined ? '!' : ''} ${n.textContent}`);
  if (cellSeeds.join('|') !== 'film:empty:4096:9 ! 9|film:given:4096:4! \u25cc 4|film:bcc:4096:3 \u25b7 3|film:bcc:4096:8 \u25b7 8|film:bcc:65536:1! \u25b7 1') throw new Error(`1150: every seed without a video has a press of its own, by its start: ${cellSeeds.join('|')}`);
  const titleOf = (key) => String(seedAt(filmed, key).attributes.title);
  if (!titleOf('film:bcc:4096:8').startsWith('make the video of bcc, N=4,096, seed 8: its run again from its first move to its last')
      || !titleOf('film:bcc:4096:3').includes('its run has not settled yet, so it goes on until it has, and is drawn then')
      || !titleOf('film:bcc:65536:1').includes('the largest N that fits is 16,384') || !titleOf('film:empty:4096:9').startsWith('it could not be made: its run went another way than its record')
      || !titleOf('film:given:4096:4').includes('waits for a free slot, ready in about')) throw new Error('1150: a seed\u2019s press says what it does, why it cannot, or what it waits for');
  if (!String(byId(filmed, 'videosSaid').textContent).startsWith('1 of 7 seeds have a video \u00b7 1 made so far \u00b7 1 being made, 1 waiting, all in about')) throw new Error(`1150: the first line says how many have theirs and when the rest are ready: ${byId(filmed, 'videosSaid').textContent}`);
  if (nodesWhere(byId(filmed, 'lawControls'), (n) => (n.attributes || {})['data-seed-video'] || (n.attributes || {})['data-visualizing'] || (n.attributes || {})['data-film-cancel']).length) throw new Error('1150: nothing of the videos is left in the controls');
  const offs = nodesWhere(filmed, (n) => n.tagName === 'BUTTON' && n.attributes['data-film-cancel']).map((n) => n.attributes['data-film-cancel']).sort();
  if (offs.join(' ') !== [queued.attempt, making.attempt].sort().join(' ')) throw new Error(`1145: a video on its way has a cross beside it, and no other seed has one: ${offs.join(' ')}`);
  await nodesWhere(filmed, (n) => n.attributes && n.attributes['data-film-cancel'] === making.attempt)[0].onclick(); await settle();
  if (JSON.stringify(posted[posted.length - 1]) !== JSON.stringify({ do: 'film', cancel: making.attempt })) throw new Error(`1145: the cross cancels that video: ${JSON.stringify(posted[posted.length - 1])}`);
  await presses(filmed).stop.onclick(); await settle();
  if (JSON.stringify(posted[posted.length - 1]) !== JSON.stringify({ do: 'film', cancel: true, law: id })) throw new Error(`1150: every video on its way is cancelled at once: ${JSON.stringify(posted[posted.length - 1])}`);
  await presses(filmed)['all:4096'].onclick(); await settle();
  if (presses(filmed)['all:64'] || presses(filmed)['all:65536'] || JSON.stringify(posted[posted.length - 1]) !== JSON.stringify({ do: 'film', every_seed: true, law: id, n: 4096 })) throw new Error(`1150: a size with seeds left asks for them alone: ${JSON.stringify(posted[posted.length - 1])}`);
  await seedAt(filmed, 'film:bcc:4096:8').onclick(); await settle();
  if (JSON.stringify(posted[posted.length - 1]) !== JSON.stringify({ do: 'film', law: id, n: 4096, start: 'bcc', seed: 8 })) throw new Error(`1145: one press on a seed queues that seed: ${JSON.stringify(posted[posted.length - 1])}`);
  const drawnSeeds = placePayload.films.seeds;
  placePayload.films.seeds = [...drawnSeeds, ...[20, 21, 22].map((number) => seed(4096, 'bcc', number)), ...[1, 2, 3].map((number) => seed(4096, 'empty', number))];
  const lines = nodesWhere(nodesWhere(await filmPage(), (n) => (n.attributes || {})['data-videos-n'] === '4096')[0], (n) => hasClass(n, 'videos-none-start'));
  if (lines.map((n) => `${n.attributes['data-start']} ${seedButtons(n).length}`).join('|') !== 'empty 4|given 1|bcc 5' || lines.some((n) => n.tagName !== 'DIV')) throw new Error(`1154: each start has a line of its own, from empty on, with all of its seeds: ${lines.map((n) => n.textContent).join('|')}`);
  placePayload.films.seeds = [...drawnSeeds, ...Array.from({ length: 40 }, (_v, at) => seed(4096, 'bcc', 100 + at))];
  const long = nodesWhere(await filmPage(), (n) => n.tagName === 'DETAILS' && String((n.attributes || {})['data-key']).startsWith('more-'));
  if (long.length !== 1 || !String(long[0].children[0].textContent).includes('and 18 more') || seedButtons(long[0]).length !== 18) throw new Error(`1154: only a line of more than 24 seeds keeps the rest behind a number: ${long.map((n) => n.textContent).join('|')}`);
  placePayload.films.seeds = drawnSeeds;
  filmed = await filmPage();
  byId(filmed, 'videosFold').onclick();
  filmed = await filmPage();
  if (nodesWhere(filmed, (n) => n.tagName === 'VIDEO').length || byId(filmed, 'videosFold').attributes['aria-expanded'] !== 'false') throw new Error('1150: the box folds into its first line');
  byId(filmed, 'videosFold').onclick();
  placePayload.films.seeds.forEach((one) => Object.assign(one, { made: true, status: null, attempt: null }));
  if (!presses(await filmPage()).all.disabled) throw new Error('1150: once every seed has its video there is nothing left to press');
  const every = Object.fromEntries(nodesWhere(await filmPage(), (n) => (n.attributes || {})['data-every-start']).map((n) => [n.attributes['data-every-start'], n]));
  if (!every['every:4096'] || String(every['every:4096'].textContent) !== '+ all' || Object.keys(every).some((key) => !key.startsWith('every:'))) throw new Error(`1135: a size has no button for every start: ${Object.keys(every).join(' ')}`);
  if (every['every:1048576']) throw new Error('1135: above N=4,096 a size no start is ready for has no button for them all');
  await every['every:4096'].onclick(); await settle();
  const wholeSize = posted[posted.length - 1];
  if (wholeSize.do !== 'more_seeds' || wholeSize.n !== 4096 || wholeSize.count !== 1 || 'starts' in wholeSize) throw new Error(`1135: "+ all" asks one seed of every start: ${JSON.stringify(wholeSize)}`);
  delete placePayload.films;
  const above = START_COSTS.starts[2].sizes[2];
  START_COSTS.starts[2].sizes[2] = { ...above, ran: true, seeds: 1 };
  const climbed = nodesWhere(nodesWhere(await draw(), (n) => hasClass(n, 'candidate-place'))[0], (n) => n.tagName === 'BUTTON' && n.attributes['data-start-more']).map((n) => n.attributes['data-start-more']);
  START_COSTS.starts[2].sizes[2] = above;
  if (!climbed.includes('bcc:65536') || climbed.includes('empty:65536')) throw new Error(`1123: each start climbs one past the deepest it ran itself: ${climbed.join(' ')}`);
  placePayload.runs.sizes[1].again = [{ start: 'empty', seed: 4, state: 'running', seconds: 400, again: true }];
  const runsOn = nodesWhere(await draw(), (n) => n.tagName === 'TD' && n.attributes['data-start'] === 'empty' && n.attributes['data-n'] === '16384')[0];
  delete placePayload.runs.sizes[1].again;
  const onBars = nodesWhere(runsOn, (n) => hasClass(n, 'rung-seed'));
  if (onBars.length !== 1 || onBars[0].attributes['data-seed'] !== '4' || !String(onBars[0].attributes.title).includes('its run here taken further')) throw new Error(`1096: a seed read here that runs on hides its run: ${runsOn && runsOn.textContent}`);
  const chartBoxes = nodesWhere(uPlace, (n) => (n.attributes || {})['data-size-chart']);
  if (chartBoxes.map((n) => n.attributes['data-size-chart']).join(' ') !== 'time memory') throw new Error('1081: the controls end on the time chart and the memory chart, side by side');
  delete placePayload.start_costs;
  placePayload.starts = undefined;
  posted.length = 0;

  const dexRow = (n, d, seeds) => ({ n, seeds, chains: 8 * seeds, starts: ['empty', 'given', 'cubic'], summary: true, refusals: {},
    d_s: d, d_s_se: 0.01, d_V: d + 0.1, d_V_se: 0.02, d_B: null, d_w: 2.0, d_w_se: 0.03, mean_degree: 4.0, connected_fraction: 1, half_volume_radius: 9, two_core_fraction: 0.9,
    per_start: { empty: { d_s: [d, 0.01], d_V: [d + 0.1, 0.02], d_w: [2.0, 0.03], mean_degree: [4.0, 0.01], giant_fraction: [1, 0], reach: [9, 0.1] },
                 given: { d_s: [d + 0.5, 0.02], mean_degree: [5.5, 0.01], giant_fraction: [1, 0] },
                 cubic: { d_s: [3.0, 0.01], d_V: [3.1, 0.01], d_w: [2.0, 0.01], mean_degree: [6.0, 0.0] } } });
  dexPayload = { contract: 'gsd-dex-law-2', law: id, dex: { name: 'dex_193_2026-12-13T19-02-19Z', made_utc: '2026-12-13T19:02:19Z' }, zone: 475, role: 'member', central: false,
    codes: ['S192-C1-G4147'], class: 'keeps square', readings: 4, imported: 3, here: 1, to_n: 1048576, starts_to_n: 1048576,
    sources: [{ here: false, source: "study 192's folder", campaign_id: '1', study: '192', via: 'dex_192_2026-12-12T20-50-24Z', to_n: 1048576,
                rows: [dexRow(4096, 2.0, 3), dexRow(65536, 2.02, 3), dexRow(1048576, 2.04, 3)] },
              { here: true, source: "study 193's folder", campaign_id: '1', study: '193', to_n: 4096, rows: [dexRow(4096, 2.0, 3)] }] };
  const dexed = await draw();
  const dexChains = nodesWhere(dexed, (n) => n.attributes && n.attributes.id === 'twoChains')[0];
  const chartOf = (key) => String(nodesWhere(dexChains, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity'] === key)[0].innerHTML);
  const dotted = (svg) => [...svg.matchAll(/<polyline class="dex-line" data-start="([^"]+)" data-here="0"[^>]*stroke-dasharray:1 4/g)].map((m) => m[1]).join(' ');
  if (dotted(chartOf('d_s')) !== 'empty given cubic' || dotted(chartOf('d_V')) !== 'empty cubic' || dotted(chartOf('mean_degree')) !== 'empty given cubic' || dotted(chartOf('einstein')) !== 'empty cubic') {
    throw new Error(`1081: the chains over N do not draw the dex’s readings as a dotted line a start: d_s ${dotted(chartOf('d_s'))} | d_V ${dotted(chartOf('d_V'))} | Einstein ${dotted(chartOf('einstein'))}`);
  }
  if (dotted(chartOf('kappa')) !== '' || dotted(chartOf('kept')) !== '') throw new Error('1081: a plot the dex records nothing for draws no dotted line');
  for (const key of ['kappa', 'energy_per_node', 'triangles_per_node', 'squares_per_node']) {
    if (!chartOf(key).includes('>1M<') || !/class="tc-dex-lacks"[\s\S]*not in the dex[\s\S]*readings of this law at N=65,536, 1,048,576/.test(chartOf(key))) throw new Error(`1091: ${key} reaches as far as the plots beside it and says what the dex does not hold`);
  }
  if (chartOf('d_s').includes('tc-dex-lacks') || chartOf('kept').includes('tc-dex-lacks')) throw new Error('1091: a plot the dex fills, or that is no number of the dex, says nothing is missing');
  dexPayload.sources[0].rows.forEach((row) => { row.per_start.empty.kappa = [-0.1, 0.01]; });
  const filled = nodesWhere(await draw(), (n) => n.attributes && n.attributes.id === 'twoChains')[0];
  const kappaNow = String(nodesWhere(filled, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity'] === 'kappa')[0].innerHTML);
  if (dotted(kappaNow) !== 'empty' || kappaNow.includes('tc-dex-lacks')) throw new Error('1091: a dex that keeps a start’s curvature draws it dotted as it draws the probes');
  const ownLines = [...chartOf('d_s').matchAll(/<polyline class="tc-here"[^>]*>/g)].map((m) => m[0]);
  if (!ownLines.length || ownLines.some((line) => line.includes('stroke-dasharray'))) throw new Error('1081: this folder’s own readings are not solid lines beside the dex’s dotted ones');
  if (!chartOf('d_s').includes('>1M<') || !/not verified here\)<\/title>/.test(chartOf('d_s')) || !chartOf('d_s').includes('the dex: study 192&#39;s folder, campaign 1, 3 seeds')) {
    throw new Error('1081: the dex’s sizes extend the axis to the deepest it records, each point saying where it comes from and that it is not verified here');
  }
  const how = nodesWhere(dexChains, (n) => (n.attributes || {}).id === 'chainsHow')[0];
  if (!how || !String(how.textContent).includes('verified here') || !String(how.textContent).includes('in the dex, not verified here: dotted and hollow')) throw new Error('1081: the chains do not say which line is verified here and which is the dex’s');
  if (nodesWhere(dexChains, (n) => hasClass(n, 'tc-key-item')).length !== 5) throw new Error('1081: the key of the starts still names five chains, the two kinds of line apart from it');
  const dexPanes = nodesWhere(dexed, (n) => n.attributes && n.attributes['data-law-tab']);
  const dexFold = nodesWhere(dexPanes.find((n) => n.attributes['data-law-tab'] === 'chains'), (n) => n.tagName === 'DETAILS' && n.attributes.id === 'lawDex')[0];
  if (!dexFold || 'open' in dexFold.attributes) throw new Error('1081: what the dex records of the law is not folded under the chains');
  if (!String(nodesWhere(dexFold, (n) => n.tagName === 'SUMMARY')[0].textContent).includes('what the dex records of this law: 4 readings, 3 imported from 1 source, 1 run in this folder')) throw new Error('1081: the fold does not say what it holds');
  if (nodesWhere(dexFold, (n) => n.tagName === 'TABLE' && hasClass(n, 'dex-law-table')).length !== 2 || nodesWhere(dexFold, (n) => hasClass(n, 'dex-chart')).length !== 0
      || nodesWhere(dexFold, (n) => n.tagName === 'H2').length !== 0) {
    throw new Error('1081: the fold keeps the dex’s tables, source by source, and none of its plots: they are the chains’ own now');
  }
  if (nodesWhere(dexFold, (n) => hasClass(n, 'dex-law-cut')).length) throw new Error('1093: a law whose readings ran in full is told of none cut short');
  dexPayload.sources[0].rows[1].cut_short = true; dexPayload.sources[0].rows[2].cut_short = true;
  const cutFold = nodesWhere(await draw(), (n) => n.tagName === 'DETAILS' && n.attributes.id === 'lawDex')[0];
  const cutSaid = nodesWhere(cutFold, (n) => hasClass(n, 'dex-law-cut'))[0];
  if (!cutSaid || !String(cutSaid.textContent).includes('at N=65,536, 1,048,576 the dex\u2019s run was shorter') || nodesWhere(cutFold, (n) => hasClass(n, 'dex-cut-short')).length !== 2) throw new Error(`1093: the law\u2019s page names the sizes whose run was cut short: ${cutSaid && cutSaid.textContent}`);
  const cutChart = nodesWhere(nodesWhere(await draw(), (n) => n.attributes && n.attributes.id === 'twoChains')[0], (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity'] === 'd_s')[0];
  if ((String(cutChart.innerHTML).match(/its run cut short of a smaller size\u2019s/g) || []).length !== 6) throw new Error('1093: a point whose run was cut short says so, three starts at two sizes');
  if (nodesWhere(dexed, (n) => n.tagName === 'BUTTON' && n.attributes['data-law-tab-button'] === 'dex').length) throw new Error('1081: the law page still has a tab "in the dex"');
  dexPayload = null;
  const plain = await draw();
  const plainChains = nodesWhere(plain, (n) => n.attributes && n.attributes.id === 'twoChains')[0];
  if (String(plainChains.innerHTML || '').includes('dex-line') || nodesWhere(plainChains, (n) => (n.attributes || {}).id === 'chainsHow').length
      || nodesWhere(plainChains, (n) => hasClass(n, 'tc-chart')).some((n) => String(n.innerHTML).includes('class="dex-line"'))) {
    throw new Error('1081: a law the dex records nothing of draws its chains as before, with no dotted line and no second key');
  }

  const unrun = makeElement('div');
  const runOf = (rest) => ({ at_rest: true, limit: 0.01, gap: { to: 480, energy: Array.from({ length: 37 }, (_v, j) => 2 - j / 20), seeds: 2 },
    seeds: [5, 6].map((seed) => ({ seed, ended: { empty: 'completed', given: 'completed', cubic: 'completed' }, last: 480, at: { empty: 240, given: 120, cubic: rest }, checks: [[120, 0.3], [240, 0.02], [480, 0.004]] })) });
  const everyCell = (start) => Object.assign({ mean_degree: [4, 0.1], giant_fraction: [1, 0], reach: [9, 0.1], kappa: [-0.1, 0.01], energy_per_node: [-2, 0.1],
    triangles_per_node: [0.2, 0.01], squares_per_node: [1.1, 0.1], d_s: [2, 0.1], d_V: [2, 0.1], d_B: [2, 0.1], d_w: [2, 0.1] }, start === 'cubic' ? { kept: [0.8, null] } : {});
  const cellsOf = () => Object.fromEntries(['empty', 'given', 'cubic'].map((start) => [start, everyCell(start)]));
  const readIn = { dex: { name: 'dex_194' }, sources: [{ here: false, source: "study 194's folder", campaign_id: '4', rows: [
    { n: 1024, seeds: 2, per_start: cellsOf(), over_run: runOf(240) }, { n: 4096, seeds: 2, per_start: cellsOf(), over_run: runOf(null) }] }] };
  const threeStarts = { zero_temperature: false, rungs: [], every_chain: [{ key: 'empty', name: 'empty' }, { key: 'given', name: 'random' }, { key: 'cubic', name: 'cubic' }] };
  sandbox.renderTwoChains(unrun, { chains: threeStarts }, readIn);
  const sixteen = nodesWhere(unrun, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity']);
  const bareOnes = sixteen.filter((c) => !String(c.innerHTML).includes('<svg') || !/not verified here/.test(String(c.innerHTML))).map((c) => c.attributes['data-quantity']);
  if (sixteen.length !== 16 || bareOnes.length) throw new Error(`1095: a law no seed of which ran here draws all sixteen plots from the dex: ${sixteen.length} drawn, bare: ${bareOnes.join(' ')}`);
  if (nodesWhere(unrun, (n) => hasClass(n, 'tc-run-lacks')).length || nodesWhere(unrun, (n) => hasClass(n, 'tc-empty')).length) throw new Error('1095: a dex that keeps every value is told of none missing');
  const drawnOf = (key) => String(sixteen.find((c) => c.attributes['data-quantity'] === key).innerHTML);
  if ((drawnOf('met_from').match(/tc-met-dot/g) || []).length !== 5 || (drawnOf('met_from').match(/tc-unmet-dot/g) || []).length !== 1) throw new Error('1095: five starts at rest on every seed are filled and the one that never came to rest is hollow');
  if (!drawnOf('met_from').includes('sweeps until each start was at rest')) throw new Error('1095: runs read for their rest are said so, with no run here to say it');
  if ((drawnOf('energy_gap').match(/tc-size-line/g) || []).length !== 2 || !drawnOf('energy_gap').includes('stroke-dasharray:1 4')) throw new Error('1095: the gap is one dotted line a size');
  if ((drawnOf('checks').match(/tc-check-dot/g) || []).length !== 12 || !drawnOf('checks').includes('1%: at rest below')) throw new Error('1095: every check of every seed is a dot against the line of rest');
  dexPayload = Object.assign({ contract: 'gsd-dex-law-3', law: id, readings: 2, imported: 2, here: 0, to_n: 4096, starts_to_n: 4096 }, readIn);
  const alone = makeElement('div');
  await sandbox.dexPane(alone, id, null);
  const aloneDrawn = nodesWhere(alone, (n) => hasClass(n, 'tc-chart') && n.attributes['data-quantity']);
  if (aloneDrawn.length !== 16 || aloneDrawn.some((c) => !String(c.innerHTML).includes('<svg')) || nodesWhere(alone, (n) => n.tagName === 'TABLE' && hasClass(n, 'dex-law-table')).length !== 1) throw new Error(`1095: a law this folder never took in draws the same sixteen plots over its tables: ${aloneDrawn.length}`);
  dexPayload = null;
  delete readIn.sources[0].rows[1].over_run;
  const half = makeElement('div');
  sandbox.renderTwoChains(half, { chains: threeStarts }, readIn);
  if (nodesWhere(half, (n) => hasClass(n, 'tc-run-lacks')).map((n) => String(n.textContent)).join('|') !== Array(3).fill('N=4,096: not in the dex').join('|')) throw new Error('1095: a size whose run an earlier dex did not keep is named on the three plots that lack it');

  structureStatus = 404;
  const bare = await draw();
  const bareRows = nodesWhere(bare, (n) => n.tagName === 'TR' && hasClass(n, 'rung-chain'));
  if (bareRows.length !== sizes.length || bareRows.some((r) => String(r.children.find((c) => hasClass(c, 'ec-chain')).textContent) !== 'empty')) {
    throw new Error('without the readings the rungs are not drawn from what the page holds');
  }
  if (!String(bare.textContent).includes('every chain’s reading is unavailable')) throw new Error('readings that fail are not said');
  if (!String(bare.textContent).includes('4.00e-3')) throw new Error('without the readings the census the page holds is not drawn');
}

async function namesChecks() {
  const law = '5e86ff156c3a4b2d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d', S = sandbox.window.GSD_SYSTEM;
  const kept = sandbox.fetch;
  sandbox.fetch = (url) => Promise.resolve({ ok: true, status: 200, headers: { get: () => 'application/json' },
    json: () => Promise.resolve(String(url).includes('/api/names') ? { laws: { [law]: 4 }, codes: { 'S188-C4-G1090': law } } : {}),
    text: () => Promise.resolve(JSON.stringify(String(url).includes('/api/names') ? { laws: { [law]: 4 }, codes: { 'S188-C4-G1090': law } } : {})) });
  try {
    await S.refreshNames(true);
  } finally {
    sandbox.fetch = kept;
  }
  if (S.lawName(law) !== 'C4 5e86~3e2f1a0b~7c6d') throw new Error(`the class number the dex gave is not drawn: ${S.lawName(law)}`);
  const said = S.renameText('S188-C4-G1090 is in focus, waiting on every ring; S188-C9-G1 is not known here');
  if (said !== 'C4 5e86~3e2f1a0b~7c6d is in focus, waiting on every ring; S188-C9-G1 is not known here') {
    throw new Error(`a sentence the folder wrote does not draw the law's name for its study code: ${said}`);
  }
}

retryChecks().catch((error) => failures.push(`a busy answer is asked again: ${error && error.message}`))
  .then(() => namesChecks()).catch((error) => failures.push(`the names: ${error && error.message}`))
  .then(() => pageChecks())
  .catch((error) => failures.push(`the whole page, every chain alike: ${error && error.message}`)).then(() => {
  if (failures.length) {
    console.log('FAIL');
    failures.forEach((line) => console.log(line));
    process.exit(1);
  }
  console.log('OK');
});
