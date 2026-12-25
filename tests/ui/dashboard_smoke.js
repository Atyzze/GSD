process.env.TZ = 'Europe/Amsterdam';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const rejections = [];
process.on('unhandledRejection', (reason) => rejections.push(reason));
const uiDir = process.argv[2];
const LATTICE_WHO = JSON.parse(require('child_process').execFileSync(process.env.GSD_PYTHON || 'python3',
  ['-c', 'import json\nfrom graph_scale_dynamics.services.api.law_order import LATTICE_WHO\nprint(json.dumps(list(LATTICE_WHO)))'],
  { cwd: path.resolve(__dirname, '..', '..'), encoding: 'utf8' }));
const bootPath = process.argv[3] || '/';
const groupingHtml = () => ['mapZonesHead', 'mapGroups', 'mapTell', 'mapLegend', 'mapVerify'].map((id) => getElementById(id).innerHTML).join('');
const registerHtml = () => ['mapDex', 'mapRegister', 'mapTell', 'mapVerify'].map((id) => getElementById(id).innerHTML).join('');
const dexCheckHtml = () => ['mapZonesHead', 'mapZonesDone', 'mapDexLaws'].map((id) => getElementById(id).innerHTML).join('');

function makeClassList() {
  const set = new Set();
  return { add: (c) => set.add(c), remove: (c) => set.delete(c),
           contains: (c) => set.has(c), toggle: (c) => set.has(c) ? set.delete(c) : set.add(c) };
}

function makeStyle() {
  const properties = new Map();
  return {
    setProperty: (name, value) => properties.set(name, String(value)),
    getPropertyValue: (name) => properties.get(name) || '',
    removeProperty: (name) => properties.delete(name),
    get customPropertyCount() { return properties.size; },
  };
}

function makeElement(id) {
  const listeners = {};
  const element = {
    id, dataset: {}, style: makeStyle(), classList: makeClassList(),
    innerHTML: '', textContent: '', children: [], clientWidth: 900, clientHeight: 400,
    width: 900, height: 400,
    get offsetHeight() { return element.getBoundingClientRect().height; },
    get offsetWidth() { return element.getBoundingClientRect().width; },
    addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
    removeEventListener() {},
    dispatch(type, event) { (listeners[type] || []).forEach((fn) => fn(event || {})); },
    rectWidth: 900, rectHeight: 400,
    getBoundingClientRect: () => ({ width: element.rectWidth, height: element.rectHeight,
                                    left: 0, top: 0 }),
    querySelector: () => null, querySelectorAll: () => [],
    getContext: () => new Proxy({}, {
      get: (_, prop) => (prop === 'canvas' ? element
                        : prop === 'measureText' ? () => ({ width: 10 })
                        : () => undefined),
    }),
  };
  return withTree(element);
}

function serialize(node) {
  const tag = String(node.tagName || 'div').toLowerCase();
  const attrs = Object.entries(node.attributes).map(([k, v]) => ` ${k}="${v}"`).join('');
  const data = Object.entries(node.dataset || {}).map(([k, v]) => ` data-${k}="${v}"`).join('');
  return `<${tag}${attrs}${data}>${node.innerHTML}</${tag}>`;
}
function withTree(element) {
  let html = '';
  element.tagName = String(element.id || 'div').toUpperCase();
  element.attributes = {};
  element.childNodes = [];
  element.parentNode = null;
  element.classWrites = 0;
  Object.defineProperty(element, 'children', { get: () => element.childNodes });
  Object.defineProperty(element, 'innerHTML', {
    get: () => (element.childNodes.length ? element.childNodes.map(serialize).join('') : html),
    set: (value) => { element.childNodes.forEach((c) => { c.parentNode = null; });
                      element.childNodes = []; html = String(value); recordLayout(element, html); },
  });
  Object.defineProperty(element, 'className', {
    get: () => element.attributes.class || '',
    set: (value) => { element.classWrites += 1; element.attributes.class = String(value); },
  });
  Object.defineProperty(element, 'isConnected', { get: () => true });
  element.setAttribute = (k, v) => { element.attributes[k] = String(v); };
  element.getAttribute = (k) => (k in element.attributes ? element.attributes[k] : null);
  element.removeChild = (child) => {
    element.childNodes = element.childNodes.filter((c) => c !== child);
    child.parentNode = null;
    return child;
  };
  element.insertBefore = (child, ref) => {
    if (child.parentNode) child.parentNode.removeChild(child);
    const at = ref ? element.childNodes.indexOf(ref) : -1;
    if (at < 0) element.childNodes.push(child); else element.childNodes.splice(at, 0, child);
    child.parentNode = element;
    return child;
  };
  element.appendChild = (child) => element.insertBefore(child, null);
  element.append = (...kids) => kids.forEach((k) => { if (k && typeof k === 'object') element.appendChild(k); });
  element.remove = () => { if (element.parentNode) element.parentNode.removeChild(element); };
  return element;
}

const elements = new Map();
const layoutDump = process.env.GSD_LAYOUT_DUMP ? new Map() : null;
function recordLayout(element, html) {
  if (!layoutDump || elements.get(element.id) !== element || !html.includes('<table')) return;
  const kept = layoutDump.get(element.id) || [];
  if (kept.length < 6 && !kept.includes(html)) kept.push(html);
  layoutDump.set(element.id, kept);
}
function getElementById(id) {
  if (!elements.has(id)) elements.set(id, makeElement(id));
  return elements.get(id);
}

const documentStub = {
  getElementById,
  createElement: (tag) => makeElement(tag),
  createElementNS: (ns, tag) => makeElement(tag),
  addEventListener() {}, removeEventListener() {},
  documentElement: makeElement('html'),
  body: makeElement('body'),
  querySelector: () => null, querySelectorAll: () => [],
  title: '', readyState: 'complete',
  scripts: [{ src: 'http://127.0.0.1:8765/assets/system.js?v=209' }],
};

const windowListeners = {};
const resizeObservers = [];

const sandbox = {
  console,
  setTimeout: () => 0, clearTimeout: () => {},
  setInterval: () => 0, clearInterval: () => {},
  Math, Date, JSON, Number, String, Array, Object, Boolean, Error, RangeError,
  Set, Map, Intl, isNaN, isFinite, parseFloat, parseInt, encodeURIComponent,
  URLSearchParams, URL, TextEncoder, TextDecoder, structuredClone,
  decodeURIComponent, Promise, devicePixelRatio: 1,
  document: documentStub,
  location: { href: 'http://127.0.0.1:8765' + bootPath, pathname: bootPath, search: '', hash: '' },
  history: { pushState() {}, replaceState() {} },
  requestAnimationFrame: (fn) => { fn(0); return 1; },
  cancelAnimationFrame: () => {},
  fetch: () => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}),
                                 text: () => Promise.resolve('') }),
  getComputedStyle: () => ({ getPropertyValue: () => '#123456' }),
  addEventListener(type, fn) { (windowListeners[type] = windowListeners[type] || []).push(fn); },
  removeEventListener(type, fn) {
    windowListeners[type] = (windowListeners[type] || []).filter((x) => x !== fn);
  },
  dispatchEvent(event) {
    (windowListeners[event && event.type] || []).forEach((fn) => fn(event));
    return true;
  },
  scrollTo() {}, scrollBy() {}, alert() {}, matchMedia: () => ({ matches: false,
    addEventListener() {}, removeEventListener() {} }),
  localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
  CustomEvent: class { constructor(type, init) { this.type = type; this.detail = (init || {}).detail; } },
  Event: class { constructor(type) { this.type = type; } },
  ResizeObserver: class {
    constructor(callback) { this.callback = callback; resizeObservers.push(this); }
    observe(element) { this.element = element; }
    unobserve() {} disconnect() {}
  },
  GSD_UI_CONFIG: { basePath: '', buildNumber: '209', runtimeFingerprint: 'test',
                    runtimeShort: 'test', homeHref: '/' },
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

function load(name) {
  const source = fs.readFileSync(path.join(uiDir, name), 'utf8');
  vm.runInContext(source, sandbox, { filename: name });
}

function liveLaw(id) {
  const root = getElementById('live');
  const grid = root.children.find((c) => /live-grid/.test(c.className));
  const body = grid && grid.children.find((c) => /live-body/.test(c.className));
  return body ? body.children.find((c) => c.dataset.law === id) : undefined;
}
function liveLeases(id) {
  const law = liveLaw(id);
  return law && law.children.find((c) => /live-leases/.test(c.className));
}

const failures = [];
function check(label, fn) {
  try { fn(); } catch (error) { failures.push(`${label}: ${error && error.message}`); }
}

check('load system.js', () => load('system.js'));
check('load term_visual.js', () => load('term_visual.js'));
check('load law_badge.js', () => load('law_badge.js'));
check('load map.js', () => load('map.js'));
check('load classes.js', () => load('classes.js'));
check('load engines.js', () => load('engines.js'));
check('load custom.js', () => load('custom.js'));
check('load selection.js', () => load('selection.js'));
check('load app.js', () => load('app.js'));

if (bootPath !== '/') {
  setImmediate(() => setImmediate(() => {
    for (const error of rejections) {
      failures.push(`boot at ${bootPath}: unhandled rejection: ${error && error.message}`);
    }
    if (failures.length) {
      console.log('FAIL');
      failures.forEach((line) => console.log(line));
      process.exit(1);
    }
    console.log('OK');
    process.exit(0);
  }));
}

check('GSD_SYSTEM exported', () => {
  if (!sandbox.GSD_SYSTEM) throw new Error('window.GSD_SYSTEM is missing');
  for (const fn of ['registerLiveRegion', 'deferrableRedraw', 'setPinned',
                    'getPinned', 'localTime', 'localTimeHtml']) {
    if (typeof sandbox.GSD_SYSTEM[fn] !== 'function') throw new Error(`missing ${fn}`);
  }
});

check('938: the header clock keeps the server time while the elapsed clocks tick, on every page that loads app.js', () => {
  const header = String(getElementById('gsdSystemHeader').innerHTML);
  const span = (/<span id="gsdClock"[^>]*>/.exec(header) || [''])[0];
  if (!span || /live-clock/.test(span)) throw new Error(`the header clock is drawn as an elapsed clock: ${span}`);
  const node = (classes, data, text) => ({ className: classes, dataset: data, textContent: text,
    classList: { contains: (c) => classes.split(/\s+/).includes(c) } });
  const clock = node('gsd-clock', {}, '2026-12-02 17:44:29');
  const elapsed = node('live-clock', { liveBaseS: '75', liveRenderMs: String(Date.now()) }, '');
  const bare = node('live-clock', {}, 'kept');
  const matches = (el, selector) => selector.split(',').some((part) => {
    const want = part.trim();
    const cls = (/^\.([\w-]+)/.exec(want) || [])[1];
    const attrs = [...want.matchAll(/\[data-([\w-]+)\]/g)].map((m) => m[1].replace(/-([a-z])/g, (_, c) => c.toUpperCase()));
    return (!cls || el.classList.contains(cls)) && attrs.every((a) => el.dataset[a] !== undefined);
  });
  const before = documentStub.querySelectorAll;
  documentStub.querySelectorAll = (selector) => [clock, elapsed, bare].filter((el) => matches(el, selector));
  try { sandbox.GSD_APP.updateLiveClocks(); } finally { documentStub.querySelectorAll = before; }
  if (clock.textContent !== '2026-12-02 17:44:29') throw new Error(`the header clock became ${clock.textContent}`);
  if (bare.textContent !== 'kept') throw new Error(`a live clock with no start of its own became ${bare.textContent}`);
  if (!/^1m15/.test(elapsed.textContent)) throw new Error(`an elapsed clock does not tick: ${elapsed.textContent}`);
});

check('deferrableRedraw does not invoke redraw inline', () => {
  const { deferrableRedraw } = sandbox.GSD_SYSTEM;
  const element = makeElement('probe');
  let invoked = 0;
  const deferred = deferrableRedraw(element, () => { invoked += 1; });
  if (deferred !== false) throw new Error('should not defer when not hovering');
  if (invoked !== 0) throw new Error('redraw was invoked on the inline path: recursion risk');
});

check('deferrableRedraw defers and replays while hovering', () => {
  const { registerLiveRegion, deferrableRedraw } = sandbox.GSD_SYSTEM;
  const element = makeElement('probe2');
  registerLiveRegion(element);
  element.dispatch('pointerenter');
  let invoked = 0;
  const deferred = deferrableRedraw(element, () => { invoked += 1; });
  if (deferred !== true) throw new Error('should defer while hovering');
  if (invoked !== 0) throw new Error('deferred redraw ran early');
  element.dispatch('pointerleave');
  if (invoked !== 1) throw new Error('deferred redraw was not replayed on exit');
});

check('a time is shown in the viewer zone with the UTC original behind it, and a naive one is UTC', () => {
  const { localTimeHtml, parseUtc } = sandbox.GSD_SYSTEM;
  const html = localTimeHtml('2026-11-03T12:11:51Z');
  if (!/class="local-time"/.test(html) || !html.includes('title="2026-11-03T12:11:51Z (UTC)"')) {
    throw new Error(`the local time does not keep its UTC original: ${html}`);
  }
  const naive = parseUtc('2026-11-03 12:11:51'), marked = parseUtc('2026-11-03T12:11:51Z');
  if (!naive || naive.getTime() !== marked.getTime()) throw new Error('a timestamp without a zone was read as local');
  if (localTimeHtml(null) !== '—') throw new Error('an absent time is not a dash');
});

check('a hovered live region keeps its tooltip while the pointer rests and is redrawn once it moves (2026-11-14)', () => {
  const { registerLiveRegion, deferrableRedraw } = sandbox.GSD_SYSTEM;
  const element = makeElement('probe3');
  registerLiveRegion(element);
  element.dispatch('pointerenter');
  let drawn = 0;
  if (deferrableRedraw(element, () => { drawn += 1; }) !== true) throw new Error('should defer while hovering');
  if (deferrableRedraw(element, () => { drawn += 10; }) !== true) throw new Error('a later poll should defer as well');
  if (drawn) throw new Error('a resting pointer let a poll redraw the region and close its tooltip');
  element.dispatch('pointermove');
  if (drawn !== 10) throw new Error(`the pointer moved and the newest poll was not drawn, once: ${drawn}`);
  element.dispatch('pointermove');
  if (drawn !== 10) throw new Error('a redraw was replayed twice');
});

function campaignsPayload(empty) {
  return {
    contract: 'gsd-campaign-manager-1', reporting_campaign_id: '1', fleet_paused: false,
    worker_pool: 32,
    reading: 'laws at a rung counts every law bought into it',
    terms: [
      {op: 'degree_square_sum', cost: 1, group: 'degree_sequence', defines_sparse_phase: true, reduces_to: []},
      {op: 'degree_anchor', cost: 1, group: 'degree_sequence', defines_sparse_phase: true,
       reduces_to: ['degree_square_sum', 'edge_count']},
      {op: 'triangle_count', cost: 2, group: 'topology', defines_sparse_phase: false, reduces_to: []},
    ],
    campaigns: empty ? [] : [{
      campaign_id: '2', name: 'engine_survey', status: 'active', state: 'paused',
      created_utc: '2026-09-20T09:00:00Z', mode: 'continuous', campaign_role: 'discovery',
      parent_campaign_id: '1', term_count: 3,
      terms: ['degree_square_sum', 'edge_count', 'triangle_count'],
      temperature: 'zero', mean_degree_window: {min: 0, max: 32}, complexity_budget: 7,
      grid: {magnitudes: {min: 0.05, max: 2, spacing: 'log'}, betas: {min: 0.1, max: 100, spacing: 'log'},
             scales: ['one', 'log_N'], signs: [-1, 1], term_counts: [1, 2, 3], zero_temperature: [true],
             localities: {min: 0, max: 0.99, spacing: 'linear'}, local_moves: ['toggle'],
             per_term: {edge_count: {magnitudes: {min: 0.5, max: 1.5}, signs: [-1]}}},
      laws_total: 41, held: 7, deepest_n: 262144, deepest_laws: 3,
      workers_target: 8, worker_share: 8, slots_held: 8, work_queued: 412,
      core_seconds: 90000, compute_hours: 25.0,
      stopped_by_rule: [{rule: 'empty', laws: 8, example: 'mean degree at most 0.05 at every rung through N=256'},
                        {rule: 'too_dense', laws: 6, example: 'mean degree 16.01 at N=256, at the cap of 16'},
                        {rule: 'disconnected', laws: 3, example: 'largest component 0.004 of the graph at N=1024'}],
      laws_stopped: 17,
      high_score: {score: 63.5, candidate_id: 'abc123', max: 100,
                   generated_utc: '2026-09-20T10:00:00Z'},
      rungs: [{n: 4096, laws: 41, measured: 40, ceiling: 30},
              {n: 65536, laws: 9, measured: 8, ceiling: 70},
              {n: 262144, laws: 3, measured: 2, ceiling: 90}],
      top_rungs: [{n: 262144, laws: 3, measured: 2, ceiling: 90},
                  {n: 65536, laws: 9, measured: 8, ceiling: 70},
                  {n: 4096, laws: 41, measured: 40, ceiling: 30}],
      laws_by_state: {STOPPED: 30, HELD: 7, EXTENDING: 4},
      science_contract_hash: 'abc123def4567890',
      controls: {pause: false, resume: true, reopen: false, reopen_problems: [], use: false,
                 clone: true, delete: false, archive: false, workers: true},
    }],
  };
}

check('the campaigns table shows the high score, the compute hours and each rung ceiling', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(false));
  const html = host.innerHTML;
  if (!html.includes('63.5')) throw new Error('the high score from the landscape is not on the row');
  if (!html.includes('25h')) throw new Error('the compute hours are not on the row');
  if (!html.includes('regime-zero_temperature')) throw new Error('the temperature is not on the row');
  if (!html.includes('0 to 32')) throw new Error('the mean-degree window is not on the row');
  if (html.includes('>deepest N<')) throw new Error('the deepest N column is still drawn');
  if (html.includes('N=262144')) throw new Error('the rung ladder is still in the table; it belongs in the panel');
});

check('the campaigns page says the work left and when it is done, per campaign and for the study', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  payload.campaigns[0].work_left = {graphs_queued: 412, queued_by_n: {'4096': 400, '65536': 12}, queued_core_hours: 5.2,
    laws_to_budget: 3169, core_hours_a_law: 0.0209, laws_core_hours: 66.2, analysis_ratio: 0.25, core_hours_left: 89.3,
    cores_last_hour: 6.2, hours_at_last_hours_pace: 14.4, share_cores: 8, hours_at_fair_share: 11.2,
    unpriced_rungs: [1048576], rungs_priced_at_a_floor: [], at_least: true, laws_climbing: 3};
  payload.work_left = {campaigns: 2, core_hours_left: 250.5, cores_last_hour: 20, hours_at_last_hours_pace: 12.5,
    hours_at_the_whole_pool: 7.8, pool: 32, at_least: true};
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  if (!html.includes('<b>412</b> graphs queued')) throw new Error('the graphs queued are not drawn');
  if (!html.includes('3 laws still climbing') || !html.includes('so this count can rise again')) {
    throw new Error('the laws still climbing, and why the queue refills, are not said');
  }
  if (!/<td class="work"><div class="work-left"/.test(html)) throw new Error('the work left is not its own column');
  if (!html.includes('>work left</th>')) throw new Error('the work left column has no heading');
  if (!html.includes('&ge;89.3 core-h left') || !html.includes('&ge;14.4 h &middot; last hour')) throw new Error('the work left is not drawn');
  if (!html.includes('&ge;11.2 h &middot; a fair share')) throw new Error('the fair-share time is not drawn');
  if (!html.includes('3,169 laws to the budget') || !html.includes('N=1,048,576')) throw new Error('its reasons are not on hover');
  if (!html.includes('the study: &ge;250.5 core-hours left in 2 campaign(s)')) throw new Error('the study total is missing');
  if (/with the sizes to come/.test(html)) throw new Error('a payload with no expected work says nothing of the sizes to come');
  Object.assign(payload.campaigns[0].work_left, {core_hours_expected: 131.4, hours_expected_at_last_hours_pace: 21.2,
    sizes_to_come_core_hours: 42.1});
  Object.assign(payload.work_left, {core_hours_expected: 673.2, hours_expected_at_last_hours_pace: 33.7});
  sandbox.GSD_APP.renderCampaigns(payload);
  const withSizes = String(host.innerHTML);
  if (!withSizes.includes('&ge;89.3 core-h left') || !withSizes.includes('about 131.4 core-h with the sizes to come')) {
    throw new Error('839: the queued work keeps its line and the sizes the climbing laws are expected to buy stand under it');
  }
  if (!withSizes.includes('about 673.2 core-hours with the sizes to come, 33.7 h at the last hour')) {
    throw new Error(`839: the study line does not carry the expected work: ${withSizes.slice(withSizes.indexOf('the study:'), withSizes.indexOf('the study:') + 400)}`);
  }
  payload.campaigns[0].work_left = {graphs_queued: 0, laws_to_budget: 0};
  payload.work_left = {campaigns: 0};
  sandbox.GSD_APP.renderCampaigns(payload);
  if (!String(host.innerHTML).includes('nothing queued')) throw new Error('a campaign with nothing left does not say so');
  if (String(host.innerHTML).includes('the study:')) throw new Error('a study total with nothing at work is drawn');
});

check('954: each campaign says what it is for, an empty one says why it is empty, and the work left wraps in its own column', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  const base = payload.campaigns[0];
  const row = (id, more) => Object.assign(JSON.parse(JSON.stringify(base)), { campaign_id: id, parent_campaign_id: null, laws_total: 0, work_queued: 0,
    slots_held: 0, analyses_running: 0, study: '186', law_budget: null, work_left: { graphs_queued: 0, laws_to_budget: 0 } }, more);
  payload.campaigns = [
    row('1', { name: 'study 186: laws free of N, drawn blind, batch 1 of 4', design_kind: 'blind', group: 'A', laws_total: 80, work_queued: 144 }),
    row('5', { name: "study 186: its best laws' neighbourhoods (group N)", design_kind: 'focus', focus_part: 'N', group: 'N' }),
    row('6', { name: "study 186: its best laws on more seeds (group N)", design_kind: 'focus', focus_part: 'S', group: 'N' }),
    row('7', { name: "study 186: its best laws' depth (group D)", design_kind: 'focus', focus_part: 'D', group: 'D' }),
    row('8', { name: 'study 186: a dex read in, its laws run again on their own seeds and verified first', design_kind: 'seed', group: 'N', laws_total: 335 }),
    row('10', { name: 'study 186: the laws pushed to the N limit, each its ladder again from 64 on every worker', design_kind: 'focus', focus_part: 'P', group: 'N',
                laws_total: 1, work_queued: 3, work_left: { graphs_queued: 3, laws_to_budget: 0, queued_core_hours: 0, core_hours_left: 0, unpriced_rungs: [65536] } })];
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  const rowOf = (id) => (new RegExp(`<tr data-campaign-row="${id}"[\\s\\S]*?<\\/tr>`).exec(html) || [''])[0];
  const roles = ['1', '5', '6', '7', '8', '10'].map((id) => ((/<div class="muted campaign-role"[^>]*>([^<]*)<\/div>/.exec(rowOf(id)) || [])[1] || ''));
  if (roles.join('|') !== 'blind draw, 1 of 4|zone laws|focus law\u2019s seeds|depth (before 967)|the dex read in|the N-push') throw new Error(`a campaign does not say what it is for: ${roles.join('|')}`);
  const idle = ['1', '5', '6', '7', '8', '10'].filter((id) => /class="[^"]*campaign-idle/.test(rowOf(id)));
  if (idle.join(',') !== '5,6,7') throw new Error(`the campaigns holding nothing are not the ones dimmed: ${idle.join(',')}`);
  if (!rowOf('7').includes('title="empty: no law given to it yet"')) throw new Error(`an empty campaign does not say why: ${rowOf('7').slice(0, 600)}`);
  if (!rowOf('10').includes('<div class=work-line><b>3</b> graphs queued</div>') || !rowOf('10').includes('<div class=muted>time left not known yet (no seed at N=65,536 has ended here)</div>')) {
    throw new Error(`954: the work left's count keeps its line and its long note wraps inside the column: ${rowOf('10').slice(0, 1600)}`);
  }
});

check('every rule that stopped a law is shown (545, M)', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  payload.campaigns[0].stopped_by_rule = ['empty', 'too_dense', 'disconnected', 'no_reading', 'over_budget', 'failed',
    'no_finite_dimension'].map((rule, i) => ({ rule, laws: 5379 - i, example: rule }));
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  for (const rule of ['empty', 'too dense', 'disconnected', 'no reading', 'over budget', 'failed', 'no finite dimension'])
    if (!html.includes(`>${rule} <b>`)) throw new Error(`the rule ${rule} is not shown`);
  if (!html.includes('<b>5,379</b>')) throw new Error('a count is not written with its thousands');
});

check('a campaign with no landscape shows no score rather than a zero', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  payload.campaigns[0].high_score = null;
  sandbox.GSD_APP.renderCampaigns(payload);
  if (host.innerHTML.includes('>0</b>')) throw new Error('an unscored campaign renders as a zero score');
});

check('a surveyed campaign says so instead of looking idle', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  payload.campaigns[0].state = 'surveyed';
  payload.campaigns[0].surveyed = {held: 23, pool_min: 32, reading: 'every law this term set can write is proposed'};
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = host.innerHTML;
  if (!html.includes('surveyed')) throw new Error('the surveyed state is not rendered');
  if (!html.includes('all 23 laws proposed')) throw new Error('the surveyed row does not say how many laws it holds');
});

check('the campaigns row carries every term and merges its state with its control', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  const payload = campaignsPayload(false);
  payload.campaigns[0].terms = ['degree_square_sum','edge_count','triangle_count','square_count',
                                'wedge_count','degree_anchor','degree_cube_sum'];
  payload.campaigns[0].term_count = 7;
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  const chips = (html.match(/class="term-chip"/g) || []).length;
  if (chips < 7) throw new Error('the term set is truncated; every term has to be shown');
  if (!/<td class="state">[\s\S]*?data-action="resume"/.test(html))
    throw new Error('the control is not inside the state cell');
});

check('the campaigns table shows the term set and what stopped the laws', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(false));
  const html = String(host.innerHTML);
  if (!html.includes('degree_square_sum') && !html.includes('\u03a3d\u00b2')) throw new Error('the term set is not shown');
  if (!html.includes('too dense')) throw new Error('what stopped the laws is not shown');
  if (!html.includes('empty')) throw new Error('the second stop rule is not shown');
  if (/data-action="pause"/.test(html)) throw new Error('pause drawn on a paused campaign');
  if (!/data-action="resume"/.test(html)) throw new Error('resume not offered on a paused campaign');
  if (/data-action="reopen"/.test(html)) throw new Error('reopen drawn on a campaign that is not closed');
  if (html.includes('data-action="delete"')) throw new Error('the page offers to delete a campaign');
  if (html.includes('data-action="archive"')) throw new Error('the page offers to archive a campaign');
  if (!html.includes('paused')) throw new Error('the paused state is not named');
});

check('a share of the fleet is editable and says what it is holding', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(false));
  const html = String(host.innerHTML);
  if (!html.includes('data-share="2"')) throw new Error('the share is not editable');
  if (!/value="8"/.test(html)) throw new Error('the share does not show its current value');
  if (!html.includes('8 held')) throw new Error('slots held against the share are not shown');
  if (!html.includes('412 queued')) throw new Error('queued work is not shown beside the share');
});

check('the fleet control lives on the page and says what it costs', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(false));
  const html = String(host.innerHTML);
  if (!html.includes('data-fleet="fleet_pause"')) throw new Error('no fleet control on the page');
  if (!html.includes('campaignFence')) throw new Error('the fast-pause choice is not offered');
  if (!html.includes('start again')) throw new Error('the cost of stopping the fleet is not stated');
});

check('a campaign still saving its chains reads as pausing, not as a hang', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].state = 'pausing';
  payload.campaigns[0].slots_held = 12;
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  if (!html.includes('pausing')) throw new Error('the pausing state is not shown');
  if (!html.includes('12 chain(s) saving')) throw new Error('nothing says why it is taking time');
});

check('a pause waiting on analyses says so, not that chains are saving', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].state = 'pausing';
  payload.campaigns[0].slots_held = 0;
  payload.campaigns[0].analyses_running = 8;
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  if (!html.includes('8 analyses finishing')) throw new Error('the analyses still running are not named');
  if (html.includes('0 chain(s) saving')) throw new Error('a pause with no chains left says chains are saving');
});

check('a campaign row counts its laws by meeting reading (513)', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].meeting_readings = { agreeing: 40, frozen: 3, disagreeing_while_moving: 2 };
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(payload);
  const html = String(host.innerHTML);
  if (!/agree <b>40<\/b>/.test(html) || !/frozen <b>3<\/b>/.test(html) || !/disagreeing <b>2<\/b>/.test(html)) {
    throw new Error('the meeting readings are not counted on the row');
  }
});

check('every Campaigns heading has a cell under it', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(false));
  const html = String(host.innerHTML);
  const heads = (html.match(/<th[ >]/g) || []).length;
  const firstRow = html.split('<tbody>')[1].split('</tr>')[0];
  const cells = (firstRow.match(/<td[ >]/g) || []).length;
  if (heads !== cells) throw new Error(`${heads} headings over ${cells} cells`);
});

check('an empty folder says so rather than drawing an empty table', () => {
  const host = sandbox.document.getElementById('campaignsBody');
  sandbox.GSD_APP.renderCampaigns(campaignsPayload(true));
  const html = String(host.innerHTML);
  if (!html.includes('no campaign has been created')) throw new Error('empty state not stated');
  if (html.includes('<table')) throw new Error('an empty table was drawn as though it were a reading');
});

check('the author marks a term that is exactly other terms', () => {
  const payload = campaignsPayload(false);
  sandbox.GSD_APP.campaignsData = payload;
  sandbox.GSD_APP.renderCampaigns(payload);
  sandbox.GSD_APP.openCampaignAuthor(payload.campaigns[0].campaign_id);
  sandbox.GSD_APP.renderCampaignAuthor();
  const host = sandbox.document.getElementById('campaignAuthor');
  const html = String(host.innerHTML || '');
  if (!html.includes('degree_square_sum')) throw new Error('the term catalogue is not offered');
  if (!html.includes('= a + b')) throw new Error('a term that is exactly other terms is not marked');
});

check('the author renders the founder Hamiltonian term by term', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].terms = ['edge_count', 'degree_square_sum'];
  payload.campaigns[0].grid = {scales: ['one'], magnitudes: [0.05, 0.1, 0.2], signs: [-1, 1], betas: [1, 10]};
  sandbox.GSD_APP.campaignsData = payload;
  sandbox.GSD_APP.renderCampaigns(payload);
  sandbox.GSD_APP.openCampaignAuthor(payload.campaigns[0].campaign_id);
  sandbox.GSD_APP.authorGrid = {betas: [100], per_term: {
    edge_count: {magnitudes: [1], signs: [-1], scales: ['one']},
    degree_square_sum: {magnitudes: {min: 0.015, max: 0.2, spacing: 'log'}, signs: [1]}}};
  sandbox.GSD_APP.renderCampaignAuthor();
  const html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('per-term-table')) throw new Error('the term rows are not drawn');
  if (html.indexOf('<h3>Terms</h3>') > html.indexOf('<h3>Temperature</h3>'))
    throw new Error('the term rows must come before the shared grid, not after it');
  if (!html.includes('data-rf-part="term:degree_square_sum|min"') || !html.includes('value="0.015"'))
    throw new Error('a term\'s own range is not shown as a min field');
  if (!html.includes('data-rf-part="term:degree_square_sum|max"') || !html.includes('value="0.2"'))
    throw new Error('a term\'s own range is not shown as a max field');
  if (!html.includes('data-rf-spacing="term:degree_square_sum|log"')) throw new Error('a term\'s range has no spacing choice');
  if (!html.includes('value="the shipped defaults') && !html.includes('<option value="defaults"'))
    throw new Error('the author does not offer the shipped defaults as a starting point');
  if (!html.includes('inverse temperature')) throw new Error('beta is not explained as a temperature');
  if (!html.includes('every selected term sets its own magnitude'))
    throw new Error('the unused defaults are not called unused');
  if (!html.includes('data-tc="min|') || !html.includes('data-tc="max|'))
    throw new Error('terms per law is not a min and a max');
  if (!html.includes('leave some of your selected terms out'))
    throw new Error('a founder campaign drawing one-term laws must say so');
});

check('the author sets a law\'s dynamics and says which regimes it will draw', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].terms = ['edge_count', 'degree_square_sum'];
  payload.campaigns[0].grid = {scales: ['one'], magnitudes: [0.05, 0.1, 0.2], signs: [-1, 1], betas: [1, 10]};
  sandbox.GSD_APP.campaignsData = payload;
  sandbox.GSD_APP.renderCampaigns(payload);
  sandbox.GSD_APP.openCampaignAuthor(payload.campaigns[0].campaign_id);
  sandbox.GSD_APP.authorGrid = {};
  sandbox.GSD_APP.renderCampaignAuthor();
  let html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('<h3>Dynamics</h3>')) throw new Error('there is no dynamics section');
  if (!html.includes('every move is global')) throw new Error('locality off does not say what it means');
  if (html.includes('data-local-move=')) throw new Error('the local move is offered with no local moves');
  if (!html.includes('<b>equilibrium</b>')) throw new Error('the default is not called equilibrium');
  sandbox.GSD_APP.authorGrid = {localities: {min: 0, max: 0.99, spacing: 'linear'},
                                local_moves: ['toggle'], zero_temperature: [false, true]};
  sandbox.GSD_APP.renderCampaignAuthor();
  html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('data-rf-part="grid:localities|max"') || !html.includes('value="0.99"'))
    throw new Error('the locality range is not a min and a max');
  if (html.includes('data-local-move=')) throw new Error('a local move is offered, and the toggle is the only one');
  if (html.includes('add_only') || html.includes('driven')) throw new Error('the move taken out at 774 is offered');
  if (!html.includes('data-zero-t="true"')) throw new Error('zero temperature is not offered');
  if (!html.includes('<b>equilibrium, zero temperature</b>')) throw new Error('the regimes drawn are not named');
  if (!html.includes('data-rf-mode="grid:swap_shares|off"') || !html.includes('>fixed<'))
    throw new Error('the swap share has no mode that keeps the campaign\'s move mix');
  if (!html.includes('15% swaps')) throw new Error('the fixed swap share does not say what it is');
  if (!html.includes('data-grid-sign="positive"')) throw new Error('the default sign cannot be set');
  if (!html.includes('data-rf-mode="grid:power_exponents|range"')) throw new Error('the power exponent cannot be set');
  if (!html.includes('data-rf-mode="grid:anchor_k|range"')) throw new Error('anchor k cannot be set');
  sandbox.GSD_APP.authorGrid = {swap_shares: [0], zero_temperature: [true]};
  sandbox.GSD_APP.renderCampaignAuthor();
  html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('data-rf-part="grid:swap_shares|list"') || !html.includes('value="0"'))
    throw new Error('a swap share of 0 is not shown as a value');
  if (!html.includes('<b>zero temperature</b>')) throw new Error('a zero-temperature selection is not named');
});

check('the author sets the mean-degree window beside the temperature', () => {
  const payload = campaignsPayload(false);
  sandbox.GSD_APP.campaignsData = payload;
  sandbox.GSD_APP.renderCampaigns(payload);
  sandbox.GSD_APP.openCampaignAuthor(payload.campaigns[0].campaign_id);
  sandbox.GSD_APP.authorCheck = {status: 'PASS', grid: {}, mean_degree_window: {min: 0, max: 16, dense_cap: 16,
                                                                               armed_from_n: 256}};
  sandbox.GSD_APP.authorWindow = null;
  sandbox.GSD_APP.renderCampaignAuthor();
  let html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('<h3>Mean degree</h3>')) throw new Error('there is no mean-degree window on the form');
  if (!html.includes('data-window="min"') || !html.includes('data-window="max"') || !html.includes('value="16"'))
    throw new Error('the window is not two fields showing the starting point\'s');
  if (!html.includes('armed from N = 256')) throw new Error('the form does not say where the cap is armed');
  if (html.indexOf('<h3>Mean degree</h3>') < html.indexOf('<h3>Dynamics</h3>'))
    throw new Error('the window belongs beside the temperature and dynamics, after them');
  if (html.includes('data-window-reset')) throw new Error('nothing to go back from yet');
  sandbox.GSD_APP.authorWindow = {min: 1.5, max: 32};
  sandbox.GSD_APP.renderCampaignAuthor();
  html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('value="32"') || !html.includes('value="1.5"')) throw new Error('the window set is not shown');
  if (!html.includes('data-window-reset')) throw new Error('a set window cannot go back to the starting point\'s');
  if (/id="authorStart" disabled/.test(html)) throw new Error('a valid window blocked the start');
  sandbox.GSD_APP.authorWindow = {min: 8, max: 4};
  sandbox.GSD_APP.renderCampaignAuthor();
  html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('the window must end above where it starts')) throw new Error('an upside-down window is not refused');
  if (!/id="authorStart" disabled/.test(html)) throw new Error('an upside-down window can still be started');
  sandbox.GSD_APP.authorWindow = null;
});

check('a term with nothing set shows the default it will draw, dimmed', () => {
  const payload = campaignsPayload(false);
  payload.campaigns[0].terms = ['edge_count', 'degree_square_sum'];
  payload.campaigns[0].grid = {scales: ['one'], magnitudes: [0.05, 0.1, 0.2], signs: [-1, 1], betas: [1, 10]};
  sandbox.GSD_APP.campaignsData = payload;
  sandbox.GSD_APP.renderCampaigns(payload);
  sandbox.GSD_APP.openCampaignAuthor(payload.campaigns[0].campaign_id);
  sandbox.GSD_APP.authorGrid = {};
  sandbox.GSD_APP.renderCampaignAuthor();
  const html = String(sandbox.document.getElementById('campaignAuthor').innerHTML || '');
  if (!html.includes('rf-default')) throw new Error('an unset magnitude does not show its default');
  if (!html.includes('data-rf-mode="term:edge_count|default"')) throw new Error('a term cannot go back to the default');
  if (!html.includes('filter-pill inherit')) throw new Error('inherited signs and scales are not drawn');
  if (!html.includes('campaign defaults')) throw new Error('the row does not say it inherits');
});

check('the campaign panel is its definition, read-only, and folds what ran', () => {
  sandbox.GSD_APP.campaignsData = campaignsPayload(false);
  const before = JSON.stringify(sandbox.GSD_APP.authorGrid);
  sandbox.GSD_APP.renderCampaignPanel({
    available: true, campaign: campaignsPayload(false).campaigns[0],
    term_diff: {summary: 'added triangle_count'}, events: [
      {created_utc: '2026-09-20T09:00:00Z', event_type: 'campaign_created'},
      {created_utc: '2026-09-20T10:00:00Z', event_type: 'campaign_paused'}],
    definition: {quadrant: 'zero temperature, mean degree to 32', temperature: 'zero',
                 mean_degree_window: {min: 0, max: 32}, dense_cap: 32, dense_from_n: 256, empty_mean_degree: 0.05,
                 empty_from_n: 256, connectivity_floor: 0.5, connectivity_from_n: 1024, salt: 0.1,
                 ladder: [64, 256, 4194304], work_budgets: [[64, 375000000000, 60], [256, 375000000000, 60], [4194304, 540000000000000, 86400]],
                 law_budget: {law_budget: 5000, laws_held: 41}, search_seed: 8, complexity_budget: 7},
    frozen: [{field: 'limits', value: {mean_degree_window: {min: 0, max: 32}}, reading: 'stop rules',
              shipped_default: false}],
  });
  const html = String(sandbox.document.getElementById('campaignPanel').innerHTML);
  if (!html.includes('frozen')) throw new Error('the immutability of the definition is not stated');
  if (!html.includes('zero temperature, mean degree to 32')) throw new Error('the quadrant is not in the title');
  if (!html.includes('added triangle_count')) throw new Error('the term diff against the parent is missing');
  for (const section of ['<h3>Terms</h3>', '<h3>Temperature</h3>', '<h3>Dynamics</h3>', 'Limits and the ladder']) {
    if (!html.includes(section)) throw new Error(`the definition has no ${section}`);
  }
  if (!html.includes('0 to 32')) throw new Error('the mean-degree window is not in the definition');
  if (!html.includes('data-zero-t="true" title="accept exactly the moves that do not raise the energy"')
      || !/class="filter-pill active" data-zero-t="true"/.test(html.replace(/<button disabled /g, '<button '))) {
    throw new Error('the zero temperature the campaign draws is not drawn as chosen');
  }
  if (!html.includes('value="1.5"')) throw new Error("a term's own range is not drawn");
  if (/<button(?! disabled)[^>]*data-(zero-t|term-sign|rf-mode|scale)/.test(html)) {
    throw new Error('a control of the definition can be pressed');
  }
  if (!html.includes('<input readonly')) throw new Error('a field of the definition can be edited');
  if (!html.includes('<details class="campaign-run">') || !html.includes('campaign_paused')) {
    throw new Error('what ran is not folded under the definition');
  }
  if (!html.includes('1 differ from the shipped defaults')) throw new Error('the frozen fields are not listed');
  if (JSON.stringify(sandbox.GSD_APP.authorGrid) !== before) throw new Error("drawing the panel changed the author's state");
});

check("a campaign of a study from 554 on says each gate's own let-through", () => {
  const definition = {quadrant: 'zero temperature, mean degree to 16', temperature: 'zero', dense_cap: 16, salt: 0.1,
                      salt_shares: [['empty', 0.01, 0.1], ['no_finite_dimension', 0.5, 0.01]], ladder: [64],
                      work_budgets: [[64, 375000000000, 60]], law_budget: {}};
  sandbox.GSD_APP.renderCampaignPanel({available: true, campaign: campaignsPayload(false).campaigns[0], events: [],
                                       definition, frozen: []});
  const html = String(sandbox.document.getElementById('campaignPanel').innerHTML);
  if (!html.includes('per gate: 2 of 4 gate stops confirmed')) throw new Error('the confirmed gate stops are not counted');
  if (!html.includes('<td>the let-through</td>') || html.includes('<td>the salt</td>')) throw new Error('the share is not called the let-through');
  if (!html.includes('empty 1% / 10%') || !html.includes('no_finite_dimension 50% / 1%')) {
    throw new Error("a gate's own shares are not listed");
  }
  delete definition.salt_shares;
  sandbox.GSD_APP.renderCampaignPanel({available: true, campaign: campaignsPayload(false).campaigns[0], events: [],
                                       definition, frozen: []});
  if (!String(sandbox.document.getElementById('campaignPanel').innerHTML).includes('<b>10%</b>')) {
    throw new Error('a campaign from before 554 does not show its one let-through');
  }
});

check('drawLandscape renders without exploding', () => {
  const points = [];
  for (let i = 0; i < 40; i += 1) {
    points.push({
      candidate_id: `cand${i}`.padEnd(20, '0'),
      d_s_estimate: 1 + (i % 5) * 0.3, d_s_source: 'current',
      d_v_estimate: 2 + (i % 4) * 0.2, d_v_source: 'fit',
      d_b_estimate: i % 3 === 0 ? 1.8 : null, d_b_source: 'current',
      d_w_estimate: 2 + (i % 6) * 0.05, d_w_source: 'current',
      interest_score: 4.2, terms: [],
    });
  }
  sandbox.GSD_APP.drawLandscape(points);
  sandbox.GSD_APP.drawLandscape(points);
});

check('drawLandscape handles an empty landscape', () => sandbox.GSD_APP.drawLandscape([]));

function bandOfLaw(law) {
  sandbox.GSD_APP.drawLandscape([law]);
  const hits = sandbox.GSD_APP.hitPoints;
  if (!hits.length) throw new Error('the law was not plotted at all');
  const bands = new Set(hits.map((h) => h.band));
  if (bands.size !== 1) throw new Error(`one law was split across bands: ${[...bands]}`);
  return hits[0].band;
}

const LAW = {
  candidate_id: 'g1396'.padEnd(64, '0'), ensemble_code: 'G-1396-1408', terms: [],
  d_s_estimate: 1.087, d_s_source: 'current', d_v_estimate: 1.4, d_v_source: 'current',
  d_b_estimate: 1.235, d_b_source: 'current', d_w_estimate: 2.1, d_w_source: 'current',
};

check('the band flag from the payload decides the band, not the evaluator fields', () => {
  const band = bandOfLaw({...LAW, d_v_estimate: null, d_w_estimate: null,
    landscape_band: 'tier2',
    settled_probes: ['d_s', 'd_B']});
  if (band !== 'tier2') throw new Error(`a two-probe law was drawn in ${band}`);
});

check('a law with no settled probe stays in the flowing band', () => {
  const band = bandOfLaw({...LAW, landscape_band: 'flowing',
    settled_probes: []});
  if (band !== 'flowing') throw new Error(`a law with nothing settled was drawn in ${band}`);
});

check('the calibration page reads each probe by family, says where it never gets close, and ties the three probes on every family', () => {
  const rung = (n, mean, theory) => ({ n, measured: 10, refused: 0, mean, spread: 0.01, deviation: mean - theory });
  const fam = (theory, means, first, trend, top) => ({ theory, rungs: means.map(([n, m]) => rung(n, m, theory)), trend, at_the_top: top,
    approach: 'from_below', observed_range: [Math.min(...means.map(x => x[1])), Math.max(...means.map(x => x[1]))],
    first_n_with_error_below: { 0.5: 64, 0.25: 64, 0.1: first, 0.05: null, 0.02: null } });
  const atlas = { tolerances: [0.5, 0.25, 0.1, 0.05, 0.02], probes: {
    d_s: { families: { periodic_cubic_lattice: fam(3, [[4096, 3.05], [65536, 3.01]], 4096, 'improves with N', "within its seeds' spread") } },
    d_V: { families: { periodic_cubic_lattice: fam(3, [[4096, 2.98], [65536, 2.99]], 4096, 'steady', "within its seeds' spread") } },
    d_B: { families: { periodic_cubic_lattice: fam(3, [[4096, 2.80], [65536, 2.88]], null, 'improves with N', 'off by 0.116') } },
    d_w: { families: { periodic_cubic_lattice: fam(2, [[4096, 2.02], [65536, 2.0]], 8000, 'steady', "within its seeds' spread") } } },
    d_s_margins: { threshold: 2, cells_with_margins: 2, cells: 2, from_this_table: {
      1024: { plateau: { geometry: [15.8, 122.7], no_finite_dimension: [30.9, 60.5], separated: false },
              whole_range: { geometry: [10.5, 223.9], no_finite_dimension: [-15, 138], separated: false },
              null_families_reported: { hyperbolic_geometric_graph: [30.9, 60.5] } },
      4096: { plateau: { geometry: [27.1, 125.1] }, whole_range: { geometry: [58.9, 256.4], no_finite_dimension: [-29.4, 149.4], separated: false },
              null_families_reported: {} } } } };
  const root = getElementById('calibAtlas');
  sandbox.GSD_APP.renderProbeAtlas(root, atlas);
  const html = root.innerHTML;
  if ((html.match(/<details class=atlas-family open>/g) || []).length !== 4) throw new Error('the four per-family tables are not open by default');
  if (!/never on cubic lattice \(-0\.120 at N=65,536\)/.test(html)) throw new Error(`d_B's line does not name where it never gets within 0.1: ${html.slice(0, 600)}`);
  if (!/improves with N/.test(html) || !/off by 0\.116/.test(html)) throw new Error('the trend and the accuracy at the largest sizes are not shown');
  if (!/none reached/.test(html) || !/hyperbolic geometric graph \(60\.5\)/.test(html)) throw new Error('the guard table does not say its dashes and its offenders in words');
  if (/<details class=atlas-family open><summary><b>d_s’s guard/.test(html)) throw new Error('the guard table should be folded');
  const order = ['d_s', 'd_V', 'd_w', 'd_B'].map((p) => html.indexOf(`<li><b>${p}</b>`));
  if (order.some((at) => at < 0) || order.some((at, i) => i && at < order[i - 1])) {
    throw new Error(`the probes are not read d_s, d_V, d_w, d_B, d_B last: ${order}`);
  }
  if (!/approach<\/th><th[^>]*>theory<\/th><th[^>]*>observed range</.test(html)) {
    throw new Error('the theory is not right before the observed range');
  }
  if (!/>3\.000<\/td><td>2\.980 … 2\.990</.test(html)) throw new Error('the theory is not drawn to three decimals beside its range');
  const sorted = JSON.parse(JSON.stringify(atlas));
  sorted.probes.d_s.families.periodic_square_lattice = fam(2, [[4096, 2.3]], null, 'steady', 'off by 0.3');
  sorted.probes.d_s.families.periodic_tesseract_quotient = fam(4, [[4096, 4.001]], 4096, 'steady', "within its seeds' spread");
  sorted.probes.d_s.families.uniform_random_tree = fam(1.333, [], null, 'steady', null);
  sandbox.GSD_APP.renderProbeAtlas(root, sorted);
  const ds = String(root.innerHTML).split('<details class=atlas-family open>')[1];
  const rows = ['tesseract quotient', 'cubic lattice', 'square lattice', 'uniform random tree'].map((f) => ds.indexOf(`<tr><td>${f}<`));
  if (rows.some((at) => at < 0) || rows.some((at, i) => i && at < rows[i - 1])) {
    throw new Error(`d_s's families do not run from the most accurate to the least, one never read last: ${rows}`);
  }
  sandbox.GSD_APP.renderProbeAtlas(root, atlas);
  const einstein = sandbox.GSD_APP.atlasEinstein(atlas);
  if (!/cubic lattice/.test(einstein) || !/2 sizes, 4,096 to 65,536/.test(einstein)) throw new Error(`Einstein is not read on every family: ${einstein}`);
  if (!/-0\.000|\+0\.000|0\.0[0-9]{2}/.test(einstein)) throw new Error('the Einstein residual is not drawn');
});

check('a law that settles on all four probes is drawn in its own top band', () => {
  const perfect = {...LAW, landscape_band: 'tier4',
    settled_probes: ['d_s', 'd_V', 'd_B', 'd_w']};
  const band = bandOfLaw(perfect);
  if (band !== 'tier4') {
    throw new Error(`a four-probe law was drawn in ${band}; it must be in the all-four band, not nowhere`);
  }
});

check('a chain whose four probes agree by the Einstein relation is drawn in the 5th band, above the four', () => {
  const four = ['d_s', 'd_V', 'd_B', 'd_w'];
  const agreeing = {...LAW, settled_probes: four, landscape_band: 'einstein'};
  if (bandOfLaw(agreeing) !== 'einstein') throw new Error('the band the map was given is not the band drawn');
  const points = [{...agreeing, candidate_id: 'e1', d_s_estimate: 2.0, landscape_band: 'einstein'}];
  sandbox.GSD_APP.drawLandscape(points);
  const layout = sandbox.GSD_APP.bandLayout;
  if (layout[0].id !== 'einstein' || layout[0].count !== 1) throw new Error(`the 5th band is not the top band holding its law: ${JSON.stringify(layout[0])}`);
});

check('empty tiers collapse without vanishing and without overflowing', () => {
  const points = [];
  for (let i = 0; i < 12; i += 1) {
    points.push({...LAW, candidate_id: `c${i}`, d_s_estimate: 1 + i * 0.2,
      landscape_band: 'flowing', settled_probes: []});
  }
  sandbox.GSD_APP.drawLandscape(points);
  const layout = sandbox.GSD_APP.bandLayout;
  if (layout.length !== 6) throw new Error(`expected six bands, the 5th band by the Einstein relation above the four, got ${layout.length}`);
  for (const b of ['einstein', 'tier4', 'tier3', 'tier2']) {
    const found = layout.find((l) => l.id === b);
    if (!found) throw new Error(`${b} disappeared when it had no members`);
    if (found.height <= 0) throw new Error(`${b} collapsed to nothing rather than to its label`);
    if (found.count !== 0) throw new Error(`${b} reported members it does not have`);
  }
  const height = getElementById('land').getBoundingClientRect().height;
  for (const h of sandbox.GSD_APP.hitPoints) {
    if (h.y > height) throw new Error('a specimen was drawn below the canvas');
  }
});

check('fill state is per probe, not per law', () => {
  const one = {...LAW, candidate_id: 'a'.padEnd(64, '0'), landscape_band: 'contracting',
    d_s_estimate: 1.8, d_v_estimate: 2.4, d_b_estimate: 2.7, d_w_estimate: 2.1,
    settled_probes: ['d_s']};
  sandbox.GSD_APP.drawLandscape([one]);
  const marks = new Map(sandbox.GSD_APP.hitPoints.map((h) => [h.metric, h]));
  if (marks.size !== 4) throw new Error(`expected four marks, got ${marks.size}`);
  if (!marks.get('d_s').settled) throw new Error('the probe that earned the band is not filled');
  for (const id of ['d_V', 'd_B', 'd_w']) {
    if (marks.get(id).settled) throw new Error(`${id} drawn as settled on a tier-1 law`);
  }
});

check('a tier-2 law says which two, not just how many', () => {
  const pair = {...LAW, candidate_id: 'b'.padEnd(64, '0'), landscape_band: 'tier2',
    d_s_estimate: 1.8, d_v_estimate: 2.4, d_b_estimate: 2.7, d_w_estimate: 2.1,
    settled_probes: ['d_s', 'd_B']};
  sandbox.GSD_APP.drawLandscape([pair]);
  const filled = sandbox.GSD_APP.hitPoints.filter((h) => h.settled).map((h) => h.metric).sort();
  if (filled.join(',') !== 'd_B,d_s') throw new Error(`filled marks were ${filled.join(',')}`);
});

check('a law with no settled probe draws no filled mark', () => {
  const none = {...LAW, candidate_id: 'c'.padEnd(64, '0'), landscape_band: 'flowing',
    d_s_estimate: 1.8, d_w_estimate: 2.1,
    settled_probes: []};
  sandbox.GSD_APP.drawLandscape([none]);
  if (sandbox.GSD_APP.hitPoints.some((h) => h.settled)) {
    throw new Error('a FLOWING law drew a settled mark');
  }
});

check('a settled law draws the values its other probes withheld, as withheld', () => {
  const law = {...LAW, candidate_id: 'w'.padEnd(64, '0'), landscape_band: 'contracting',
    d_s_estimate: 3.4, d_v_estimate: 2.6, d_b_estimate: null, d_w_estimate: null,
    settled_probes: ['d_s'],
    withheld: {d_B: {value: 3.1, n: 4096, seeds: 3, reasons: {NOT_POWER_LAW: 3}},
               d_V: {value: 9.9, n: 4096, seeds: 3, reasons: {EXPONENTIAL_GROWTH: 3}}}};
  sandbox.GSD_APP.drawLandscape([law]);
  const marks = new Map(sandbox.GSD_APP.hitPoints.map((h) => [h.metric, h]));
  if (marks.size !== 3) throw new Error(`expected d_s, d_V and the withheld d_B, got ${[...marks.keys()]}`);
  if (!marks.get('d_B').withheld || marks.get('d_B').settled || marks.get('d_B').value !== 3.1) {
    throw new Error('the withheld d_B is not drawn as withheld');
  }
  if (marks.get('d_V').withheld || marks.get('d_V').value !== 2.6) throw new Error('a withheld value replaced a reading');
});

check('a small world is drawn faint and never settled', () => {
  const island = {...LAW, candidate_id: 's'.padEnd(64, '0'), landscape_band: 'flowing',
    d_s_estimate: 5.9, d_v_estimate: 5.6, d_b_estimate: 3.9, d_w_estimate: 2.5,
    settled_probes: ['d_B'],
    small_world: {sizes: [1024, 4096, 16384, 65536], radius_growth: 1.6, volume_growth: 64}};
  sandbox.GSD_APP.drawLandscape([island]);
  const hits = sandbox.GSD_APP.hitPoints;
  if (hits.length !== 4) throw new Error(`expected four marks, got ${hits.length}`);
  if (hits.some((h) => h.settled)) throw new Error('a small world drew a settled mark');
  if (!hits.every((h) => h.smallWorld)) throw new Error('a small world mark is not flagged faint');
  if (hits.some((h) => h.band !== 'flowing')) throw new Error('a small world left the FLOWING band');
});

check('an occupied tier takes room back from the collapsed ones', () => {
  const flowing = {...LAW, candidate_id: 'f'.padEnd(64, '0'), landscape_band: 'flowing',
    settled_probes: []};
  sandbox.GSD_APP.drawLandscape([flowing]);
  const before = sandbox.GSD_APP.bandLayout.find((l) => l.id === 'tier2').height;
  const pair = {...LAW, candidate_id: 'p'.padEnd(64, '0'), landscape_band: 'tier2',
    settled_probes: ['d_s', 'd_B']};
  sandbox.GSD_APP.drawLandscape([flowing, pair]);
  const after = sandbox.GSD_APP.bandLayout.find((l) => l.id === 'tier2').height;
  if (!(after > before)) {
    throw new Error(`tier2 did not expand when it gained a member: ${before} -> ${after}`);
  }
});

check('specimen layout scales with canvas height', () => {
  const spans = [];
  for (const height of [370, 800]) {
    const element = getElementById('land');
    element.rectHeight = height;
    const points = [];
    for (let i = 0; i < 12; i += 1) {
      points.push({
        candidate_id: `c${i}`, d_s_estimate: 1 + i * 0.2, d_v_estimate: 2,
        d_b_estimate: 1.5, d_w_estimate: 2, terms: [], interest_score: 1,
        });
    }
    sandbox.GSD_APP.drawLandscape(points);
    const ys = sandbox.GSD_APP.hitPoints.map((p) => p.y);
    if (!ys.length) throw new Error(`no specimens plotted at ${height}px`);
    const span = Math.max(...ys) - Math.min(...ys);
    if (Math.max(...ys) > height) throw new Error(`specimen drawn below the canvas at ${height}px`);
    spans.push(span);
  }
  if (spans[1] <= spans[0] * 1.5) {
    throw new Error(`layout did not grow with the canvas: ${spans[0]} -> ${spans[1]}`);
  }
  getElementById('land').rectHeight = 400;
});

const cssText = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');

function parseRules(text, maxWidth) {
  const rules = [];
  let i = 0;
  while (i < text.length) {
    const at = text.indexOf('@media', i);
    const brace = text.indexOf('{', i);
    if (brace < 0) break;
    if (at >= 0 && at < brace) {
      const open = text.indexOf('{', at);
      let depth = 0, end = open;
      for (; end < text.length; end += 1) {
        if (text[end] === '{') depth += 1;
        else if (text[end] === '}' && (depth -= 1) === 0) break;
      }
      const condition = text.slice(at + 6, open);
      const limit = /max-width\s*:\s*(\d+)px/.exec(condition);
      rules.push(...parseRules(text.slice(open + 1, end), limit ? Number(limit[1]) : maxWidth));
      i = end + 1;
      continue;
    }
    const close = text.indexOf('}', brace);
    if (close < 0) break;
    const selectors = text.slice(i, brace).split(',').map((s) => s.replace(/\s+/g, '').trim());
    const declarations = {};
    for (const part of text.slice(brace + 1, close).split(';')) {
      const split = part.indexOf(':');
      if (split < 0) continue;
      declarations[part.slice(0, split).trim()] = part.slice(split + 1).trim();
    }
    rules.push({ selectors, declarations, maxWidth });
    i = close + 1;
  }
  return rules;
}

const cssRules = parseRules(cssText, null);

function winning(selector, property, viewport) {
  let value = null;
  for (const rule of cssRules) {
    if (rule.maxWidth != null && viewport > rule.maxWidth) continue;
    if (!rule.selectors.includes(selector)) continue;
    if (rule.declarations[property] != null) value = rule.declarations[property];
  }
  return value;
}

function splitTop(text) {
  const parts = [];
  let depth = 0, start = 0;
  for (let i = 0; i < text.length; i += 1) {
    if (text[i] === '(') depth += 1;
    else if (text[i] === ')') depth -= 1;
    else if (text[i] === ',' && depth === 0) { parts.push(text.slice(start, i)); start = i + 1; }
  }
  parts.push(text.slice(start));
  return parts.map((p) => p.trim());
}

function resolveLength(expression, variables, seen = new Set()) {
  const text = String(expression == null ? '' : expression).trim();
  if (!text) return NaN;
  const fn = /^([a-z-]*)\(([\s\S]*)\)$/.exec(text);
  if (fn && (fn[1] === 'var' || fn[1] === 'calc' || fn[1] === 'clamp' || fn[1] === 'min' || fn[1] === 'max')) {
    const args = splitTop(fn[2]);
    if (fn[1] === 'var') {
      const name = args[0];
      if (seen.has(name)) return NaN;
      const next = new Set(seen).add(name);
      if (variables[name] != null) return resolveLength(variables[name], variables, next);
      return args.length > 1 ? resolveLength(args.slice(1).join(','), variables, next) : NaN;
    }
    if (fn[1] === 'min') return Math.min(...args.map((a) => resolveLength(a, variables, seen)));
    if (fn[1] === 'max') return Math.max(...args.map((a) => resolveLength(a, variables, seen)));
    if (fn[1] === 'clamp') {
      const [low, value, high] = args.map((a) => resolveLength(a, variables, seen));
      return Math.min(Math.max(value, low), high);
    }
    const inner = fn[2].replace(/var\(\s*(--[\w-]+)\s*(?:,([^()]*))?\)/g, (_, name, fallback) => {
      const value = resolveLength(`var(${name}${fallback === undefined ? '' : ',' + fallback})`, variables, seen);
      return Number.isFinite(value) ? String(value) : 'NaN';
    });
    const tokens = inner.match(/[\d.]+(?:px)?|NaN|[+\-*/()]/g) || [];
    let position = 0;
    const peek = () => tokens[position];
    const sum = () => {
      let value = product();
      while (peek() === '+' || peek() === '-') {
        const operator = tokens[position++];
        const right = product();
        value = operator === '+' ? value + right : value - right;
      }
      return value;
    };
    const product = () => {
      let value = unary();
      while (peek() === '*' || peek() === '/') {
        const operator = tokens[position++];
        const right = unary();
        value = operator === '*' ? value * right : value / right;
      }
      return value;
    };
    const unary = () => {
      if (peek() === '(') {
        position += 1;
        const value = sum();
        position += 1;
        return value;
      }
      if (peek() === '-') { position += 1; return -unary(); }
      const token = tokens[position++];
      return token === 'NaN' ? NaN : resolveLength(token, variables, seen);
    };
    return sum();
  }
  const length = /^(-?[\d.]+)(px)?$/.exec(text);
  return length ? Number(length[1]) : NaN;
}

function rootVariables(viewport) {
  const variables = {};
  for (const rule of cssRules) {
    if (rule.maxWidth != null && viewport > rule.maxWidth) continue;
    if (!rule.selectors.includes(':root')) continue;
    for (const [name, value] of Object.entries(rule.declarations)) {
      if (name.startsWith('--')) variables[name] = value;
    }
  }
  return variables;
}

check('the header height reaches the stylesheet as a measurement', () => {
  const header = getElementById('gsdSystemHeader');
  header.getBoundingClientRect = () => ({ width: 1720, height: 118, left: 0, top: 0 });
  sandbox.GSD_SYSTEM.measureHeaderHeight();
  const published = documentStub.documentElement.style.getPropertyValue('--gsd-header-h');
  if (published !== '118px') {
    throw new Error(`--gsd-header-h is "${published || 'unset'}"; the hero is sized from a literal`);
  }
});

check('a zero measurement does not clobber the last good one', () => {
  const header = getElementById('gsdSystemHeader');
  header.getBoundingClientRect = () => ({ width: 1720, height: 0, left: 0, top: 0 });
  sandbox.GSD_SYSTEM.measureHeaderHeight();
  if (documentStub.documentElement.style.getPropertyValue('--gsd-header-h') !== '118px') {
    throw new Error('a hidden header collapsed the hero row');
  }
});

check('a resized header republishes through the observer', () => {
  if (!resizeObservers.length) throw new Error('the header height is measured once and never again');
  const header = getElementById('gsdSystemHeader');
  header.getBoundingClientRect = () => ({ width: 1000, height: 176, left: 0, top: 0 });
  resizeObservers.forEach((observer) => observer.callback([]));
  if (documentStub.documentElement.style.getPropertyValue('--gsd-header-h') !== '176px') {
    throw new Error('the header grew a row and the hero did not follow');
  }
});

check('the landscape is repainted when the hero row changes', () => {
  const listeners = windowListeners['rr:hero-metrics'] || [];
  if (!listeners.length) {
    throw new Error('nothing listens for rr:hero-metrics: the plot would keep its first size');
  }
  sandbox.dispatchEvent(new sandbox.CustomEvent('rr:hero-metrics', { detail: { headerHeight: 176 } }));
});

check('switching campaigns tells the rest of the page', () => {
  const before = sandbox.GSD_SYSTEM.campaign;
  let heard = null;
  const listener = (event) => { heard = event.detail && event.detail.campaign; };
  sandbox.addEventListener('rr:campaign', listener);
  sandbox.GSD_SYSTEM.switchCampaign('2');
  if (sandbox.GSD_SYSTEM.campaign !== '2') {
    throw new Error(`the switcher did not change the campaign: still ${sandbox.GSD_SYSTEM.campaign}`);
  }
  if (heard !== '2') throw new Error('rr:campaign did not carry the new campaign');
  if (sandbox.window.GSD_CAMPAIGN !== '2') {
    throw new Error('GSD_CAMPAIGN was not republished; app.js reads it on first paint');
  }
  sandbox.GSD_SYSTEM.switchCampaign(before);
});

check('switching to the campaign already shown is a no-op', () => {
  const current = sandbox.GSD_SYSTEM.campaign;
  let fired = 0;
  const listener = () => { fired += 1; };
  sandbox.addEventListener('rr:campaign', listener);
  sandbox.GSD_SYSTEM.switchCampaign(current);
  sandbox.GSD_SYSTEM.switchCampaign(null);
  if (fired) throw new Error('a redundant switch reset the landscape and refetched');
});

check('575: a card in The study now switches the campaign, and each panel that reads one names it', () => {
  const before = sandbox.GSD_SYSTEM.campaign;
  const rowsBefore = sandbox.GSD_SYSTEM.campaignRows;
  sandbox.GSD_SYSTEM.campaignRows = [{ campaign_id: '1', design_kind: 'blind' }, { campaign_id: '2', focus_part: 'P', design_kind: 'focus' }, { campaign_id: '3' },
                                     { campaign_id: '4', status: 'archived' }];
  sandbox.GSD_SYSTEM.switchCampaign('1');
  if (getElementById('ladderScope').textContent !== 'the blind draw') {
    throw new Error(`the ladder does not name the campaign it reads: ${JSON.stringify(getElementById('ladderScope').textContent)}`);
  }
  const target = (id) => ({ closest: (selector) => (selector === '[data-campaign]' ? { dataset: { campaign: id } } : null) });
  getElementById('studyNow').dispatch('click', { target: target('2') });
  if (sandbox.GSD_SYSTEM.campaign !== '2') {
    throw new Error(`a click on campaign 2's card did not switch: still ${sandbox.GSD_SYSTEM.campaign}`);
  }
  if (sandbox.GSD_APP.campaign !== '2') throw new Error('app.js did not hear the switch');
  for (const id of ['landScope', 'topScope', 'ladderScope', 'gateScope', 'workScope']) {
    const label = getElementById(id);
    if (label.textContent !== 'the push') throw new Error(`1134: ${id} names its campaign ${JSON.stringify(label.textContent)}, not by its work, the push`);
    if (!/campaign 2/.test(label.title)) throw new Error(`${id} does not say what it names: ${label.title}`);
  }
  if (getElementById('explorerScopeOne').textContent !== 'the push') {
    throw new Error(`the Explorer's one-campaign scope does not name it: ${getElementById('explorerScopeOne').textContent}`);
  }
  const others = String(getElementById('explorerScopeOthers').innerHTML);
  if (/value="c:2"/.test(others)) throw new Error(`the Explorer lists the campaign it is on among the others: ${others}`);
  const otherIds = (sandbox.GSD_SYSTEM.campaignRows || []).filter((r) => r.status !== 'archived').map((r) => String(r.campaign_id))
    .filter((x) => x !== '2');
  if (!otherIds.length) throw new Error('the harness has no other campaign to offer');
  for (const other of otherIds) {
    if (!others.includes(`value="c:${other}"`)) throw new Error(`the Explorer cannot choose campaign ${other}: ${others}`);
  }
  if (others.includes('value="c:4"')) throw new Error('an archived campaign is offered');
  getElementById('studyNow').dispatch('click', { target: { closest: () => null } });
  if (sandbox.GSD_SYSTEM.campaign !== '2') throw new Error('a click between the cards switched the campaign');
  sandbox.GSD_SYSTEM.switchCampaign('1');
  if (getElementById('ladderScope').textContent !== 'the blind draw') throw new Error('switching back left the old name');
  sandbox.GSD_SYSTEM.campaignRows = rowsBefore;
  if (before) sandbox.GSD_SYSTEM.switchCampaign(before);
});

check('575: the GRAPHS tile and the core-hours add up every campaign of the folder', () => {
  const rowsHeld = sandbox.GSD_SYSTEM.campaignRows;
  sandbox.GSD_SYSTEM.campaignRows = [{ campaign_id: '1', design_kind: 'blind' }, { campaign_id: '2', design_kind: 'seed' }, { campaign_id: '3', hand_fed: true }];
  const campaigns = [
    { campaign_id: '1', runtime_counts: { graph_jobs_created: 17496, completed_graph_realizations: 14809,
      graphs_finished_last_hour: 653, compute: { core_seconds: 52 * 3600 } } },
    { campaign_id: '2', runtime_counts: { graph_jobs_created: 90, completed_graph_realizations: 90,
      graphs_finished_last_hour: 0, compute: { core_seconds: 3600 } } },
    { campaign_id: '3', runtime_counts: { graph_jobs_created: 75, completed_graph_realizations: 75,
      graphs_finished_last_hour: 2, compute: { core_seconds: 1800 } } },
    { campaign_id: '4', runtime_counts: { graph_jobs_created: 108, completed_graph_realizations: 108,
      graphs_finished_last_hour: 1, compute: { core_seconds: 1800 } } },
  ];
  sandbox.GSD_SYSTEM.updateHeader({ campaign_id: '1', campaigns, runtime_counts: campaigns[0].runtime_counts,
    system_resources: { memory_bandwidth: {} },
    compute_utilization: { simulation_busy: 16, analysis_busy: 0, total_slots: 16 } }, 29);
  const graphs = getElementById('gsdGraphs');
  if (graphs.textContent !== (17496 + 90 + 75 + 108).toLocaleString()) {
    throw new Error(`the tile is not every campaign's graphs: ${graphs.textContent}`);
  }
  if (getElementById('gsdGraphsDetail').textContent !== '656/h over the last hour') {
    throw new Error(`the rate is not every campaign's last hour: ${getElementById('gsdGraphsDetail').textContent}`);
  }
  for (const line of ['the blind draw: 17,496 simulations created, 14,809 finished, 653 in the last hour',
                      'the dex: 90 simulations', 'laws put in by hand: 75 simulations', 'campaign 4: 108 simulations created, 108 finished',
                      'the 4 campaigns of this folder']) {
    if (!graphs.title.includes(line)) throw new Error(`the tooltip does not say "${line}": ${graphs.title}`);
  }
  sandbox.GSD_SYSTEM.campaignRows = rowsHeld;
  if (getElementById('gsdComputeDetail').textContent !== '54 core-h accumulated') {
    throw new Error(`the core-hours are not every campaign's: ${getElementById('gsdComputeDetail').textContent}`);
  }
  sandbox.GSD_SYSTEM.updateHeader({ campaigns: [{ campaign_id: '1', runtime_counts: { graph_jobs_created: 10,
    compute: { core_seconds: 3600 } } }], system_resources: { memory_bandwidth: {} },
    compute_utilization: { simulation_busy: 0, analysis_busy: 16, total_slots: 16 } }, 20);
  if (getElementById('gsdComputeDetail').textContent !== '16 analyses · 1.0 core-h accumulated') {
    throw new Error(`the COMPUTE subline does not say how many slots are analyses: `
      + getElementById('gsdComputeDetail').textContent);
  }
  sandbox.GSD_SYSTEM.updateHeader({ campaign_id: '1', runtime_counts: { graph_jobs_created: 5487,
    graphs_finished_last_hour: 126 }, system_resources: { memory_bandwidth: {} }, compute_utilization: {} }, 20);
  if (graphs.textContent !== '5,487') throw new Error(`a payload with no list lost its own count: ${graphs.textContent}`);
});

check('729: the GRAPHS tile counts every campaign\u2019s simulations, each the graph of one start', () => {
  const campaigns = [
    { campaign_id: '1', runtime_counts: { graph_jobs_created: 1000, completed_graph_realizations: 900,
      graphs_finished_last_hour: 10 } },
    { campaign_id: '6', runtime_counts: { graph_jobs_created: 40, completed_graph_realizations: 40,
      graphs_finished_last_hour: 2 } },
  ];
  sandbox.GSD_SYSTEM.updateHeader({ campaign_id: '1', campaigns, runtime_counts: campaigns[0].runtime_counts,
    system_resources: { memory_bandwidth: {} }, compute_utilization: {} }, 20);
  const graphs = getElementById('gsdGraphs');
  if (graphs.textContent !== (1040).toLocaleString()) throw new Error(`the tile is not every campaign's simulations: ${graphs.textContent}`);
  if (getElementById('gsdGraphsDetail').textContent !== '12/h over the last hour') {
    throw new Error(`the rate is not graphs grown an hour: ${getElementById('gsdGraphsDetail').textContent}`);
  }
  for (const line of ['1,040 simulations created in the 2 campaigns of this folder, 940 of them finished, 12 in the last hour',
                      'campaign 6: 40 simulations created, 40 finished']) {
    if (!graphs.title.includes(line)) throw new Error(`the tooltip does not say "${line}": ${graphs.title}`);
  }
});

check('the CPU tile carries temperature and power', () => {
  const source = fs.readFileSync(path.join(uiDir, 'system.js'), 'utf8');
  const line = /setText\('gsdCpuDetail',([^;]*);/.exec(source);
  if (!line) throw new Error('the CPU detail line is gone entirely');
  if (!/temp\(/.test(line[1]) || !/watts\(/.test(line[1])) {
    throw new Error('the CPU tile should still carry temperature and power');
  }
});

check('the landscape is never shorter than the plot floor plus its chrome, the filters above the row (872)', () => {
  for (const viewport of [1720, 1100, 700]) {
    const variables = rootVariables(viewport);
    const selector = viewport > 1250 ? '.hero' : '.herocol>.land-panel';
    const declared = winning(selector, 'height', viewport);
    if (!declared || declared === 'auto') {
      throw new Error(`${selector} has no height at ${viewport}px: its size comes from its content`);
    }
    const floor = resolveLength(winning('.canvaswrap', 'min-height', viewport), variables);
    const chrome = Number.isFinite(resolveLength(variables['--gsd-hero-chrome'], variables))
      ? resolveLength(variables['--gsd-hero-chrome'], variables) : 78;
    if (!Number.isFinite(floor)) {
      throw new Error('the plot floor must resolve to a length');
    }
    for (const filterHeight of [96, 128, 190]) {
      for (const headerHeight of [104, 118, 176]) {
        const measured = { ...variables, '--gsd-header-h': `${headerHeight}px`, '--gsd-filter-h': `${filterHeight}px` };
        const resolved = resolveLength(declared, measured);
        if (!Number.isFinite(resolved) || resolved <= 0) {
          throw new Error(`${selector} height "${declared}" does not resolve to a length at ${viewport}px`);
        }
        const beside = 0;
        if (resolved - beside - chrome < floor) {
          throw new Error(
            `${selector} is ${resolved}px at a ${headerHeight}px header and ${filterHeight}px of filters, leaving `
            + `${resolved - beside - chrome}px for a plot with a ${floor}px floor: its bottom rows are cut off`,
          );
        }
        if ((resolved - beside) / headerHeight > 6) {
          throw new Error(`the landscape is ${resolved - beside}px against a ${headerHeight}px header; that is runaway`);
        }
      }
    }
  }
});

check('1008: no filter panel under the hero: the Top 100 fills the row beside the landscape', () => {
  if (winning('.heroaside>.panel', 'height', 1720) !== '100%') throw new Error('the Top 100 does not fill the row');
  if ('--gsd-filter-h' in rootVariables(1720)) throw new Error('Which laws left Home at 1008, its height with it');
  if ('measureFilterHeight' in sandbox.GSD_APP || 'renderFilters' in sandbox.GSD_APP) throw new Error('Which laws is still drawn');
});

check('the hero row still follows the header when the header is the binding term', () => {
  for (const viewport of [1720, 1100, 700]) {
    const variables = rootVariables(viewport);
    const declared = winning(viewport > 1250 ? '.hero' : '.herocol>.land-panel', 'height', viewport);
    const small = resolveLength(declared, { ...variables, '--gsd-header-h': '176px' });
    const large = resolveLength(declared, { ...variables, '--gsd-header-h': '196px' });
    if (!(large > small)) {
      throw new Error(`the row did not grow with the header at ${viewport}px: ${small} -> ${large}`);
    }
  }
});

check('the plot floor has one source, not two literals that must agree', () => {
  const variables = rootVariables(1720);
  const wrapper = winning('.canvaswrap', 'min-height', 1720);
  if (!/var\(\s*--gsd-plot-min-h/.test(String(wrapper))) {
    throw new Error(`.canvaswrap min-height is "${wrapper}"; it must read --gsd-plot-min-h`);
  }
  if (!Number.isFinite(resolveLength(variables['--gsd-plot-min-h'], variables))) {
    throw new Error('--gsd-plot-min-h is not declared as a length on :root');
  }
});

check('neither hero column can be sized by what is inside it', () => {
  for (const viewport of [1720, 1100, 700]) {
    const display = winning('.heroaside', 'display', viewport);
    const rows = winning('.heroaside', 'grid-template-rows', viewport);
    if (display === 'grid' && /auto|min-content|max-content/.test(rows || 'auto')) {
      throw new Error(
        `.heroaside is a grid with content-sized rows ("${rows}") at ${viewport}px: `
        + 'the ranking will set the height of the plot',
      );
    }
    const panel = winning('.heroaside>.panel', 'height', viewport)
               || winning('.top100-panel', 'height', viewport);
    if (!panel || panel === 'auto') {
      throw new Error(`the Top 100 panel has no height at ${viewport}px; it will grow to 100 rows`);
    }
  }
  if (!/auto|scroll/.test(winning('.top100-scroll', 'overflow', 1720) || '')) {
    throw new Error('.top100-scroll does not scroll, so the list will push the row taller');
  }
});

check('the calibration page renders a full calibration table', () => {
  if (typeof sandbox.GSD_APP.renderCalibration !== 'function') {
    throw new Error('renderCalibration is not exported on GSD_APP');
  }
  const table = {
    available: true, contract: 'gsd-calibration-table-1', suite_version: 1, build_number: 244,
    authoritative: true, written_utc: '2026-09-01T10:00:00Z', science_fingerprint: 'abcd', suite_fingerprint: 'efgh',
    estimator_fingerprint: 'ijkl', path: '/repo/calibration/probe_calibration.json', source: 'durable',
    profile: { name: 'full', seeds: 10, max_nodes: null },
    plan: { total_cells: 590, current: 590, stale: 0, missing: 0, failed: 0, complete: true },
    origin: { computed_on: 'hostA', adopted: false },
    runs: [{ elapsed_seconds: 7200 }],
    atlas: { tolerances: [0.5, 0.1], probes: { d_B: { families: { sierpinski_gasket: {
      theory: 1.585, trend: 'improves with N', at_the_top: "within its seeds' spread", rungs: [], first_n_with_error_below: {} } } } } },
    pipeline_trial: {
      generated_utc: '2026-09-01T09:00:00Z', host: 'hostA', seeds: 2, seconds: 3.1,
      pipeline_passed: true, stage_failures: [],
      rows: [
        { anchor: 'sierpinski_gasket_level_7', channel: 'd_s', measured: 1.3904,
          theory: 1.3652, drift: 0.0252, tolerance: 0.25, status: 'PASS' },
        { anchor: 'sierpinski_gasket_level_7', channel: 'd_B', measured: null,
          theory: 1.585, drift: null, tolerance: 0.35, status: 'REFUSED' },
      ],
      einstein: [{
        anchor: 'sierpinski_gasket_level_7', d_s_measured: 1.3904, d_w_measured: 2.4313,
        closures: [
          { d_f_source: 'theory d_f', d_f: 1.585, d_s_from_relation: 1.3038, residual: 0.0866 },
          { d_f_source: 'measured d_B', d_f: 1.31, d_s_from_relation: 1.0776, residual: 0.3128 },
        ],
      }],
    },
    deviation: {
      verdict: 'FAIL', failing_families: ['random_4_regular'], incomplete_families: [], seeds: 10,
      summary_line: 'FAIL: random_4_regular out of declared tolerance or lost a refusal; investigate before collecting data',
      families: {
        sierpinski_gasket: {
          expectation: 'MEASURE', why: 'exact fractal', theory: { d_B: 1.585 }, verdict: 'PASS', complete: true,
          graph_varies_per_seed: false, dispersion_meaning: 'estimator dispersion: every seed measures the same graph',
          trends: { d_B: 'IMPROVING_WITH_N' },
          convergence: { d_B: { verdict: 'IMPROVES_WITH_N', late_median_drift: 0.043, late_median_spread: 0.05, n_range: [366, 1095], asymptote: 1.571 } },
          finite_size_flow: { d_B: { d_star: 1.571, omega: 0.55, asymptote_gap: -0.014, residual_rms: 0.02, points: 6, omega_unresolved: false } },
          false_confidence_readings: 0,
          rows: [
            { n: 366, parameter: 5, seeds_planned: 10, seeds_present: 10, complete: true, channels: { d_B: { measured: 1.479, theory: 1.585, drift: 0.106, tolerance: 0.45, status: 'WITHIN_TOLERANCE', seed_std: 0.111, seed_refusals: 0, refusal_gates: {} } } },
            { n: 1095, parameter: 6, seeds_planned: 10, seeds_present: 10, complete: true, channels: { d_B: { measured: 1.628, theory: 1.585, drift: 0.043, tolerance: 0.45, status: 'WITHIN_TOLERANCE', seed_std: 0.05, seed_refusals: 1, refusal_gates: { 'not power-law': 1 } } } },
          ],
        },
        random_4_regular: {
          expectation: 'REFUSE', why: 'expander; no finite dimension', theory: {}, verdict: 'FAIL', complete: true,
          graph_varies_per_seed: true, dispersion_meaning: 'ensemble dispersion: each seed measures a different graph draw',
          trends: { d_s: null, d_w: null }, convergence: {}, finite_size_flow: {},
          false_confidence_readings: 1,
          rows: [
            { n: 256, parameter: 256, seeds_planned: 10, seeds_present: 10, complete: true, channels: {
              d_s: { measured: null, theory: null, drift: null, status: 'REFUSED_OK', per_seed: [null], seed_refusals: 10, refusal_gates: { 'model selection (AICc)': 10 } },
              d_w: { measured: 2.712, theory: null, drift: null, status: 'FALSE_CONFIDENCE', seed_std: 0.2, seed_refusals: 0, refusal_gates: {} } } },
          ],
        },
      },
      refusals: [
        { family: 'random_4_regular', n: 256, channel: 'd_s', gate: 'model selection (AICc)', count: 10, status: 'REFUSED_OK' },
        { family: 'sierpinski_gasket', n: 1095, channel: 'd_B', gate: 'not power-law', count: 1, status: 'WITHIN_TOLERANCE' },
      ],
      where_more_nodes_help: [{ family: 'sierpinski_gasket', channel: 'd_B', verdict: 'IMPROVES_WITH_N', n_range: [366, 1095], asymptote: 1.571 }],
      where_more_nodes_do_not_help: [], already_accurate: [], needs_more_seeds_not_more_nodes: [],
      reading_rule: [{ class: 'fractal', channel: 'd_B', n: 1024, median_bias: -0.05, families: 1 }],
      waivers_applied: [], waivers_expired: [],
    },
    sweep_scan: {
      generated_utc: '2026-08-30T15:05:00Z', build_number: 229,
      references: {
        candidate_sparse_anchor: {
          reference: 'candidate_sparse_anchor', seeds: 4, floor: 8,
          ess_recording_ceiling: 600, ramp: [30, 480],
          by_n: [{ n: 64, required_sweeps: 480, crossing_band: [30, 480], cells: [
            { sweeps: 30, median_ess: 12.5, ess_min: 6.1, ess_max: 14.2, resolved: false, meets_floor: false },
            { sweeps: 480, median_ess: 43.6, ess_min: 39.0, ess_max: 51.2, resolved: true, meets_floor: true },
          ] }],
          law: { status: 'fitted', best: 'linear(N)', fits: [{ law: 'linear(N)', log_rms: 0.02 }] },
        },
        candidate_founder_positive_control: {
          reference: 'candidate_founder_positive_control', seeds: 4, floor: 8,
          ess_recording_ceiling: 600, ramp: [30, 480],
          by_n: [{ n: 64, required_sweeps: null, crossing_band: [null, null], cells: [
            { sweeps: 480, median_ess: 4.2, ess_min: 2.0, ess_max: 6.3, resolved: true, meets_floor: false },
          ] }],
          law: { status: 'insufficient', detail: '0 rung(s) crossed the floor' },
        },
      },
    },
  };
  sandbox.GSD_APP.renderCalibration(table);
  const statusHtml = getElementById('calibStatus').innerHTML;
  if (!statusHtml.includes('calibration FAIL') || !statusHtml.includes('random_4_regular')) {
    throw new Error('the verdict line must be loud and name the failing family');
  }
  if (!statusHtml.includes('investigate before collecting data')) throw new Error('the summary line is not rendered');
  if (statusHtml.includes('NOT AUTHORITATIVE')) throw new Error('an authoritative table must not be marked non-authoritative');
  const probes = getElementById('calibProbes').innerHTML;
  if (!/of \d+ readings carried right/.test(probes) || !/checks the plumbing, not the probes/.test(probes)) {
    throw new Error(`the pipeline trial is not one line saying what it checks: ${probes.slice(0, 300)}`);
  }
  if (!probes.includes('theory')) throw new Error('probe table lacks the theory column');
  if (!probes.includes('1.3652')) throw new Error('theory value not rendered');
  if (!probes.includes('REFUSED')) throw new Error('a refused probe must be visible, not hidden');
  if (!probes.includes('calib-band')) throw new Error('the tolerance band must be drawn, not stated');
  const einstein = getElementById('calibEinstein').innerHTML;
  if (!einstein.includes('no d_s, d_V and d_w to tie together')) {
    throw new Error(`a table without an atlas does not say the Einstein relation has nothing to read: ${einstein}`);
  }
  const laddersHtml = getElementById('calibLadders').innerHTML;
  if (!laddersHtml.includes('sierpinski_gasket')) throw new Error('measure family missing');
  if (!laddersHtml.includes('calib-false-confidence')) {
    throw new Error('a false-confidence reading on the refusal anchor is not marked');
  }
  if (!laddersHtml.includes('refused \u2713')) {
    throw new Error('a correct refusal on the refusal anchor must be shown as correct');
  }
  if (!laddersHtml.includes('1 false-confidence')) throw new Error('the false-confidence count is not rendered');
  if (!laddersHtml.includes('0.111')) throw new Error('per-seed spread not rendered');
  if (!laddersHtml.includes('d*=1.571')) throw new Error('finite-size flow asymptote not rendered');
  if (!laddersHtml.includes('=0.55')) throw new Error('flow exponent not rendered');
  if (!laddersHtml.includes('calib-band-mark')) throw new Error('the tolerance band is not drawn on ladder cells');
  if (!laddersHtml.includes('graph varies per seed')) throw new Error('a family whose graph varies per seed must say so');
  if (!laddersHtml.includes('ensemble dispersion') || !laddersHtml.includes('estimator dispersion')) {
    throw new Error('the two meanings of seed spread must be stated, never presented as one number');
  }
  if (!laddersHtml.includes('d_B</b>: improves with N, within its seeds&#39; spread')) {
    throw new Error(`a family's convergence is not worded as the atlas words it: ${laddersHtml.slice(laddersHtml.indexOf('does more N'), laddersHtml.indexOf('does more N') + 200)}`);
  }
  const refusals = getElementById('calibRefusals').innerHTML;
  if (!refusals.includes('model selection (AICc)') || !refusals.includes('not power-law')) {
    throw new Error('refusals must be shown by the gate that refused them');
  }
  const sweeps = getElementById('calibSweeps').innerHTML;
  if (!sweeps.includes('calib-floor-met')) throw new Error('floor crossing is not marked');
  if (!sweeps.includes('calib-unresolved')) throw new Error('unresolved-tau cells are not marked');
  if (!sweeps.includes('480')) throw new Error('required sweeps not rendered');
  if (!sweeps.includes('candidate_sparse_anchor')) throw new Error('first reference missing');
  if (!sweeps.includes('candidate_founder_positive_control')) throw new Error('second reference missing');
  if (!sweeps.includes('39')) throw new Error('seed band not rendered');
  if (!sweeps.includes('&gt; 480')) throw new Error('a never-crossing rung must show > max(ramp)');
  if (!sweeps.includes('initial_sweeps_multiplier')) {
    throw new Error('the page must name the campaign-spec knob the evidence feeds');
  }
  if (!sweeps.includes('not the decision')) {
    throw new Error('the scan must present itself as evidence for the S0 decision, not the decision');
  }
  const prov = getElementById('calibProvenance').innerHTML;
  if (!prov.includes('Authoritative table') || !prov.includes('590 of 590') || !prov.includes('10 seed')) {
    throw new Error('provenance must say in plain language how many cells, how many seeds and whether authoritative');
  }
  if (!prov.includes('computed on hostA')) throw new Error('provenance must say where the table was computed');
  if (!prov.includes('2.0 h')) throw new Error('provenance must say how long the measurement took');
  if (!prov.includes('provenance only')) throw new Error('the build number must be labelled provenance, not a staleness key');

  const reduced = JSON.parse(JSON.stringify(table));
  reduced.authoritative = false;
  reduced.profile = { name: 'reduced', seeds: 2, max_nodes: 1100 };
  reduced.plan = { total_cells: 590, current: 300, stale: 0, missing: 290, failed: 0, complete: false };
  reduced.origin = { computed_on: 'hostB', adopted: true, adopted_from: 'host hostB', adopted_utc: '2026-09-01T11:00:00Z' };
  reduced.deviation.verdict = 'INCOMPLETE';
  reduced.deviation.summary_line = 'INCOMPLETE: 300 of 590 cells present';
  sandbox.GSD_APP.renderCalibration(reduced);
  const reducedStatus = getElementById('calibStatus').innerHTML;
  if (!reducedStatus.includes('NOT AUTHORITATIVE')) throw new Error('a non-authoritative table must be marked as such');
  if (reducedStatus.indexOf('NOT AUTHORITATIVE') > reducedStatus.indexOf('calibration INCOMPLETE')) {
    throw new Error('the non-authoritative warning must come before the verdict');
  }
  if (!reducedStatus.includes('2 seed') || !reducedStatus.includes('1100')) {
    throw new Error('a non-authoritative table must state its actual seed count and truncation');
  }
  if (!reducedStatus.includes('adopted from')) throw new Error('an adopted table must say so on the status strip');
  if (!getElementById('calibLadders').innerHTML.includes('table incomplete')) {
    throw new Error('an incomplete plan must be visible on the ladders');
  }
  if (!getElementById('calibProvenance').innerHTML.includes('NOT an authoritative table')) {
    throw new Error('provenance must repeat that the table is not authoritative');
  }
});

check('the calibration page charts the structure census and the rungs beyond the gate (524)', () => {
  const structure = (gap, diameter, extra) => Object.assign({ seeds: 1, gap, gap_method: 'shift_invert', diameter_lower: diameter,
    diameter_upper: diameter, giant_fraction: 1, degeneracy: 2, largest_clique: 2, largest_clique_exact: true, triangles_per_node: 0 }, extra || {});
  const row = (n, s, extra) => Object.assign({ n, parameter: n, seeds_planned: 10, seeds_present: 10, complete: true,
    channels: { d_s: { measured: 1.0, theory: 1.0, drift: 0.0, tolerance: 0.2, status: 'WITHIN_TOLERANCE', seed_refusals: 0, refusal_gates: {} } },
    structure: s }, extra || {});
  const table = {
    available: true, authoritative: true, profile: { name: 'full', seeds: 10 }, origin: {},
    plan: { total_cells: 20, current: 20, complete: true },
    deviation: { verdict: 'PASS', seeds: 10, families: { periodic_ring: {
      expectation: 'MEASURE', theory: { d_s: 1.0 }, verdict: 'PASS', trends: {}, convergence: {}, finite_size_flow: {},
      rows: [row(1024, structure(1.88e-5, 512)), row(4096, structure(1.18e-6, 2048, { gap_slope: -2.0, implied_d_s: 1.0, diameter_slope: 1.0, implied_d_f: 1.0 })),
             row(16384, null)],
      extension_rows: [row(4194304, structure(null, 2097152, { gap_reason: 'not computed above N=1048576', diameter_slope: 1.0, implied_d_f: 1.0 }),
                           { extension: true, seeds_planned: 3, seeds_present: 3 })],
    } } },
    atlas: { structure_readings: { periodic_ring: { finite_dimension: true, implied_spectral_dimension: 1.0,
                                                    implied_fractal_dimension: 1.0, why: 'gap exponent -2.000 <= -0.3752' } },
             structure_limits: { gap_max_n: 1048576, clique_max_n: 262144, square_max_n: 262144 } },
  };
  table.deviation.families.periodic_ring.extension_rows[0].structure.largest_clique = null;
  sandbox.GSD_APP.renderCalibration(table);
  const html = getElementById('calibLadders').innerHTML;
  const intro = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
  if ((intro.match(/gate nothing/g) || []).length !== 1) throw new Error('the page does not say once that those rows gate nothing');
  for (const needle of ['d_s from gap', 'd_f from diameter', '1.180e-6',
                        'no census yet', 'finite dimension', 'the gap implies d_s', '4194304']) {
    if (!html.includes(needle)) throw new Error(`calibration ladders lack ${needle}`);
  }
  const top = html.split('4194304')[1].split('</tr>')[0];
  if ((top.match(/<small>not measured<\/small>/g) || []).length !== 3) throw new Error(`the 4 M row does not say what is not measured: ${top}`);
  if (!top.includes('N=1,048,576') || !top.includes('N=262,144')) throw new Error(`the limits are not stated: ${top}`);
  const first = html.split('<b>1024</b>')[1].split('</tr>')[0];
  if (!first.includes('first rung')) throw new Error(`the first rung does not say why it has no slope: ${first}`);
  const middle = html.split('<b>4096</b>')[1].split('</tr>')[0];
  if (/not measured|first rung/.test(middle)) throw new Error(`a measured rung carries a reason it does not have: ${middle}`);
  table.atlas.structure_limits = { gap_max_n: 4194304, clique_max_n: 4194304, square_max_n: 4194304,
                                   before_531: { gap_max_n: 1048576, clique_max_n: 262144, square_max_n: 262144 } };
  sandbox.GSD_APP.renderCalibration(table);
  const now = getElementById('calibLadders').innerHTML.split('4194304')[1].split('</tr>')[0];
  if ((now.match(/<small>not measured yet<\/small>/g) || []).length !== 3) throw new Error(`the 4 M row does not say it waits for --structure: ${now}`);
  if (!now.includes('--structure')) throw new Error(`the way to measure it is not named: ${now}`);
});

check('every column header stays on one line: no rule lets a th break or wrap', () => {
  if (winning('th', 'white-space', 1700) !== 'nowrap') throw new Error('th is not nowrap');
  if (winning('th', 'overflow-wrap', 1700) !== 'normal') throw new Error('th still breaks anywhere');
  const flat = cssText.replace(/@media[^{]*\{/g, '');
  for (const block of flat.split('}')) {
    const brace = block.indexOf('{');
    if (brace < 0) continue;
    const selectors = block.slice(0, brace).split(',').map((s) => s.trim()).filter(Boolean);
    if (selectors.join(',') === 'th,td') continue;
    const heads = selectors.filter((s) => /^th([.:[]|$)/.test(s.split(/[\s>+~]+/).pop()));
    if (!heads.length) continue;
    const body = block.slice(brace + 1);
    const value = (name) => ((new RegExp(`(^|;)\\s*${name}\\s*:\\s*([^;]+)`)).exec(body) || [])[2];
    const wrap = value('overflow-wrap'), space = value('white-space'), breakWord = value('word-break');
    if ((wrap && wrap.trim() !== 'normal') || (space && !/nowrap/.test(space))
        || (breakWord && !/^(normal|keep-all)$/.test(breakWord.trim()))) {
      throw new Error(`${heads.join(', ')} lets a header wrap: ${body.trim().slice(0, 200)}`);
    }
  }
});

check('the calibration page explains itself when no table exists', () => {
  sandbox.GSD_APP.renderCalibration({ available: false,
    hint: 'no calibration table in force; main.py run computes it in the foreground before starting',
    expected_path: '/repo/calibration/probe_calibration.json' });
  const status = getElementById('calibStatus').innerHTML;
  if (!status.includes('probe_calibration.json') || !status.includes('foreground')) {
    throw new Error('the empty state does not tell the operator how the table gets populated');
  }
  const sweeps = getElementById('calibSweeps').innerHTML;
  if (!sweeps.includes('sweep-scan')) {
    throw new Error('the sweep panel does not name its producing command');
  }
});

function lawScore(score, by, chain, toN, points) {
  if (!score) return { score: 0, by: null, chain: null, to_n: null, top_n: 65536, points: 0, einstein: false };
  return { score, by: by || 'kept', chain: chain || (by === 'empty' ? 'empty' : by === 'random' ? 'random' : 'honeycomb'),
           to_n: toN || 65536, top_n: 65536, points: points || 15, points_of: 15, einstein: (points || 15) >= 14 };
}

function landscapeRow(overrides) {
  return Object.assign({
    candidate_id: '1522428b0a0aa94dfebe0909909cf5cd0b98ba7d7526dd68d3e7b639d889016d',
    ensemble_code: 'G-361-373', state: 'PARKED', law: 'Σd⁴ + neighbor Δd²',
    terms: [], mean_degree: 2.87, limit_hits: [],
    law_score: lawScore(0),
  }, overrides || {});
}

check('the top-100 renders with real landscape rows', () => {
  sandbox.GSD_APP.landscapePayload = { top_candidates: [
    landscapeRow({ law_score: lawScore(57, 'empty') }),
    landscapeRow({ candidate_id: 'c579643a'.padEnd(64, '0'), ensemble_code: 'G-1141-1153' }),
    landscapeRow({ candidate_id: 'd579643a'.padEnd(64, '0'), ensemble_code: 'G-1142-1154', law_score: null }),
  ] };
  sandbox.GSD_APP.renderTop();
  const html = getElementById('best').innerHTML;
  if (!html.includes('G-361-373')) throw new Error('top-100 rendered no rows');
  if (!html.includes('the chain from empty: 15 of 15 at N=65,536, all four agreeing by Einstein')) throw new Error(`the card does not say who built it: ${html}`);
  if (!html.includes('<span class=score>57</span>')) throw new Error('the score is not on the card');
  if (!html.includes('no probe settles on any start')) throw new Error('a law that scored 0 is not distinguished');
  if (!html.includes('not scored yet')) throw new Error('a law the board has not read is not distinguished');
  const unread = html.split('<a class="top-candidate').find((card) => card.includes('G-1142-1154')) || '';
  if (!unread.includes('\u2026') || unread.includes('<span class=score>0</span>')) {
    throw new Error(`a law not scored yet reads as 0: ${unread}`);
  }
});

check('the board shows the score read from every start', () => {
  sandbox.GSD_APP.landscapePayload = { top_candidates: [
    landscapeRow({})] };
  sandbox.GSD_APP.renderTop();
  const html = getElementById('best').innerHTML;
  if (!html.includes('<span class=score>0</span>')) throw new Error(`the score read from every start is not: ${html}`);
});

check('a longer chain of the same seed is said apart from a run resumed after a pause, and its phase stays on one line', () => {
  const lease = (job) => ({ kind: 'graph', job: Object.assign({ started_utc: '2026-12-07T09:00:00Z', since_s: 12 }, job) });
  const resumed = sandbox.GSD_APP.liveElapsedHtml(lease({ resumed_seconds: 52.8 }));
  const branched = sandbox.GSD_APP.liveElapsedHtml(lease({ resumed_seconds: 52.8, branched: true }));
  if (!resumed.includes('resumed-mark') || !resumed.includes('resumed: ')) throw new Error(`a resume lost its mark: ${resumed}`);
  if (branched.includes('resumed-mark') || !branched.includes('branched-mark') || !branched.includes('a longer chain: this same seed goes on')) {
    throw new Error(`a longer chain still reads as resumed: ${branched}`);
  }
  if (!sandbox.GSD_APP.liveElapsedHtml(lease({})).startsWith('\u23f3')) throw new Error('a fresh run is no longer a plain clock');
  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  if (!/\.lease-phase \{ white-space: nowrap; \}/.test(css)) throw new Error('the phase cell may break its committing word over two lines');
});

check('the active count and the split are on two different surfaces, and neither elides', () => {
  sandbox.GSD_SYSTEM.updateHeader({
    compute_utilization: { simulation_busy: 1, analysis_busy: 16,
                           exposed_slots: 32, active_slots: 17, total_slots: 32 },
    system_resources: {}, runtime_counts: { compute: { core_seconds: 1119600 } },
    operational_bottleneck: { state: 'CPU_LIMITED' },
  }, 7);
  const head = String(getElementById('gsdCompute').textContent || '');
  const sub = String(getElementById('gsdComputeDetail').textContent || '');
  if (!/core-h/.test(sub)) throw new Error(`compute spent is not the subline: ${sub}`);
  const title = String(getElementById('gsdCompute').title || '');
  if (!/1 running a chain/.test(title) || !/16 running probes/.test(title)) {
    throw new Error(`the split is not on the tooltip either, so it was lost: ${title}`);
  }
  if (!/17 active/.test(head)) throw new Error('the headline lost its active count');
});

check('every ladder header fits on one line and carries one short, fixed explanation', () => {
  sandbox.GSD_APP.landscapePayload = { selection: { mechanisms: [
    { name: 'budget in work', rule: 'budget', from_n: null }, { name: 'too dense', rule: 'too_dense', from_n: 256 },
    { name: 'empty', rule: 'empty', from_n: 256 }, { name: 'disconnected', rule: 'disconnected', from_n: 1024 }] } };
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [{ n: 4096, running: 3, queued: 0, measured: 313,
    graphs: 939, stopped: 1, stopped_by_rule: { disconnected: 1 } }] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const widths = [...html.matchAll(/<col style="width:(\d+)px">/g)].map((m) => +m[1]);
  const heads = [...html.match(/<thead>[\s\S]*?<\/thead>/)[0].matchAll(/<tr>([\s\S]*?)<\/tr>/g)].pop()[1];
  const names = [...heads.matchAll(/<th[^>]*>([^<]*)<\/th>/g)].map((m) => m[1].replace(/&amp;/g, '&'));
  if (widths.length !== names.length) throw new Error(`${widths.length} widths for ${names.length} headers`);
  names.forEach((name, i) => {
    if (name && widths[i] < name.length * 7 + 13) throw new Error(`"${name}" is wider than its ${widths[i]}px column`);
  });
  const titles = [...heads.matchAll(/<th([^>]*)>([^<]*)<\/th>/g)].map((m) => [m[2], ((m[1].match(/title="([^"]*)"/) || [])[1]) || '']);
  for (const [name, title] of titles) {
    const sentences = title.split(/[.;:]\s/).length;
    if (!title || title.length > 160 || sentences > 3 || /\d{3,}|applies (from|at)/.test(title)) {
      throw new Error(`787: every header has one short, fixed explanation: ${name} | ${title}`);
    }
  }
  const body = html.replace(/<thead>[\s\S]*?<\/thead>/, '');
  if (/title=/.test(body)) throw new Error(`787: no cell, foot or label of the ladder has a mouse-over: ${body}`);
});

check('the whole ladder fits the operator\u2019s screen, and no cell is wider than its column', () => {
  const rung = (n, extra) => Object.assign({ n, laws: 1021, attempts: 3063, interrupted: 17, graphs: 3063, running: 6,
    queued: 67, analysing: 1, queued_analyses: 22, simulation_seconds_total: 136800, probe_seconds_total: 17640,
    rung_seconds_total: 154440, compute_share: 0.291, stopped_by_rule: { empty: 201, too_dense: 183, disconnected: 280,
    over_budget: 8, no_finite_dimension: 1311, no_giant_component: 97 }, d_s_median_seconds: 250.1, d_V_median_seconds: 68.2, d_B_median_seconds: 49.8,
    d_w_median_seconds: 71.2, d_s_seconds_total: 34309, d_V_seconds_total: 17057, d_B_seconds_total: 17633,
    d_w_seconds_total: 25644, peak_bytes_p05: 4.3 * 2 ** 30, peak_bytes_median: 4.4 * 2 ** 30,
    peak_bytes_p95: 4.5 * 2 ** 30, reserved_over_observed: 13.98, p05_seconds: 605, median_seconds: 981,
    p95_seconds: 1704 }, extra || {});
  sandbox.GSD_APP.landscapePayload = null;
  const lawsAt = [30320, 30320, 22184, 9960, 1021, 708, 309, 60];
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [64, 256, 1024, 4096, 16384, 65536, 262144, 1048576]
    .map((n, i) => { const still = i > 3 ? 12 : 0, left = lawsAt[i] - (lawsAt[i + 1] || 0) - still;
      return rung(n, { laws: lawsAt[i], left, still_here: still, left_by_rule: { starts_alike: left },
                       parked_by_rule: { starts_alike: Math.round(left / 2), starts_apart_twice: 7 } }); }) };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  if (!/>work</.test(html) || !/>total</.test(html) || /does not close|still here|>gated</.test(html)) {
    throw new Error('the fleet\u2019s work measured for its width has the budget and the total, and no law column (872)');
  }
  const widths = [...html.matchAll(/<col style="width:(\d+)px">/g)].map((m) => +m[1]);
  const total = widths.reduce((a, b) => a + b, 0);
  if (total > 1650) throw new Error(`the ladder's columns add to ${total} px, wider than the 1,672 px a laptop screen gives it`);
  const rows = [...html.matchAll(/<tr( class=ladder-total)?>([\s\S]*?)<\/tr>/g)].map((m) => m[2]).filter((r) => /<td/.test(r));
  for (const row of rows) {
    [...row.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].forEach((m, i) => {
      const text = m[1].split(/<small|<span class="run-bar/)[0].replace(/<[^>]*>/g, '');
      if (text.length * 7 + 13 > widths[i]) throw new Error(`"${text}" does not fit its ${widths[i]} px column`);
    });
  }
  if (!/<code>N=1048576<\/code>/.test(html)) throw new Error('the deepest rung is not written out');
});

check('the System page states the memory floor admission reads', () => {
  const gib = (v) => `${(Number(v) / 2 ** 30).toFixed(2)} GiB`;
  const html = sandbox.GSD_APP.memoryAdmissionRow({ budget_bytes: 60 * 2 ** 30, admission: {
    floor_bytes: 10 * 2 ** 30, available_bytes: 38.9 * 2 ** 30, unrealised_bytes: 12.3 * 2 ** 30,
    headroom_bytes: 16.6 * 2 ** 30, shed_below_bytes: 8 * 2 ** 30 } }, gib);
  for (const needle of [/>floor</, /10\.00 GiB/, /38\.90 GiB available/, /12\.30 GiB still to be taken by running children/,
                        /16\.60 GiB headroom/, /simulations stop under 8\.00 GiB/]) {
    if (!needle.test(html)) throw new Error(`the floor row lacks ${needle}: ${html}`);
  }
  const none = sandbox.GSD_APP.memoryAdmissionRow({ budget_bytes: 2 ** 30, note: 'old ledger' }, gib);
  if (!/>budget</.test(none)) throw new Error('a ledger without the admission block lost its budget row');
});

check('a ladder with no rungs and only analysis says which', () => {
  sandbox.GSD_APP.overviewPayload = { active: [], analysis_backlog: 12,
    compute_utilization: { analysis_busy: 16 },
    rung_distribution: [{ n: 16384, running: 0, queued: 0, measured: 3709 }] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  if (!/working the analysis backlog/.test(html)) {
    throw new Error(`an all-analysis frame does not say so: ${html}`);
  }
});

check('a click on a box’s title folds it, the fold survives a poll and a reload, and a second click opens it', () => {
  const store = new Map();
  const priorStorage = sandbox.localStorage, priorDispatch = sandbox.dispatchEvent;
  sandbox.localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)),
                           removeItem: (k) => store.delete(k) };
  const dispatched = [];
  sandbox.dispatchEvent = (event) => { dispatched.push(event && event.type); return true; };
  const page = (title) => {
    const h2 = makeElement('h2');
    h2.childNodes.push({ nodeType: 3, textContent: `${title} `, tagName: '#text', attributes: {}, dataset: {}, innerHTML: '' });
    const section = makeElement('section');
    section.querySelector = (sel) => (sel === ':scope>h2' ? h2 : null);
    const main = makeElement('main');
    main.dataset.page = 'home';
    main.querySelectorAll = (sel) => (sel === 'section.panel' ? [section] : []);
    const root = { querySelectorAll: (sel) => (sel === 'main.gsd-app-page' ? [main] : []) };
    return { h2, section, root };
  };
  try {
    const one = page('Fleet ladder');
    sandbox.GSD_APP.setUpFolds(one.root);
    sandbox.GSD_APP.setUpFolds(one.root);
    if (one.h2.dataset.fold !== 'home:Fleet ladder' || !one.h2.classList.contains('fold-title')) {
      throw new Error(`the title is not made foldable under its page and name: ${one.h2.dataset.fold}`);
    }
    if (one.section.classList.contains('folded') || one.h2.getAttribute('aria-expanded') !== 'true') {
      throw new Error('a box starts open where nothing was folded before');
    }
    one.h2.dispatch('click', { target: one.h2 });
    if (!one.section.classList.contains('folded') || one.h2.getAttribute('aria-expanded') !== 'false') {
      throw new Error('one click on the title does not fold the box once (a second setUpFolds must not bind it twice)');
    }
    if (JSON.parse(store.get('gsd-folded-panels') || '[]').join() !== 'home:Fleet ladder') {
      throw new Error(`the fold is not kept for the next visit: ${store.get('gsd-folded-panels')}`);
    }
    sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [{ n: 64, laws: 3, graphs: 9, stopped: 0, stopped_by_rule: {} }] };
    sandbox.GSD_APP.rungLadderRow();
    if (!one.section.classList.contains('folded')) throw new Error('a poll opened the folded box');
    const reload = page('Fleet ladder');
    sandbox.GSD_APP.setUpFolds(reload.root);
    if (!reload.section.classList.contains('folded')) throw new Error('a reload forgot the folded box');
    const inner = { closest: (sel) => (/button/.test(sel) ? {} : null) };
    reload.h2.dispatch('click', { target: inner });
    if (!reload.section.classList.contains('folded')) throw new Error('a click on a control inside the title folded or opened the box');
    reload.h2.dispatch('keydown', { key: 'Enter', preventDefault() {} });
    if (reload.section.classList.contains('folded') || store.get('gsd-folded-panels') !== '[]') {
      throw new Error('Enter on the title does not open the box and forget its fold');
    }
    if (dispatched.filter((t) => t === 'resize').length !== 2) throw new Error(`a fold and an open each ask the landscape to draw again at its new size: ${dispatched}`);
  } finally {
    sandbox.localStorage = priorStorage;
    sandbox.dispatchEvent = priorDispatch;
  }
  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  for (const rule of ['.panel.folded>:not(h2):not(.panel-title-row)', '.hero>.panel.folded{height:auto', '.panel.folded h2.fold-title::before']) {
    if (!css.includes(rule)) throw new Error(`system.css lacks ${rule}`);
  }
  const index = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
  const sections = index.split('<section class="panel').slice(1).map((s) => s.slice(0, s.indexOf('</section>')));
  const untitled = sections.filter((s) => !/<h2[ >]/.test(s));
  if (sections.length < 20 || untitled.length) throw new Error(`every box on the pages has a title to fold it by: ${untitled.length} without`);
});

check('a rung whose runs are all under way shows the memory held so far and its time, marked +, and no graph before a seed finishes (893, 908)', () => {
  const G = 2 ** 30;
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 65536, running: 0, queued: 0, graphs: 24, starts_per_law: 8, completed: 24, peak_bytes_min: 1.0 * G,
      peak_bytes_median: 1.0 * G, peak_bytes_p95: 1.1 * G, peak_bytes_max: 1.1 * G, median_seconds: 1500, max_seconds: 1800,
      simulation_seconds_total: 4500, rung_seconds_total: 4500 },
    { n: 262144, running: 3, running_laws: 1, queued: 0, graphs: 0, starts_per_law: 8, running_graphs: 24,
      running_peak_bytes: 3.4 * G, running_memory_bytes: 9.9 * G, max_seconds: 4800, max_unfinished: true,
      longest_unfinished_seconds: 4800, running_seconds: 14400, simulation_seconds_total: 0, rung_seconds_total: 0 }] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const row = (html.split('N=262144</code>')[1] || '').split('</tr>')[0];
  for (const want of ['>0<', '>–/–/–/3.4 G+<', '>–/–/–/1h20m+<']) {
    if (!row.includes(want)) throw new Error(`the rung under way lacks "${want}": ${row}`);
  }
  if (row.includes('ladder-now') || row.includes('+24')) throw new Error(`908: the graphs being grown are not counted beside the grown: ${row}`);
  const done = (html.split('N=65536</code>')[1] || '').split('</tr>')[0];
  if (!done.includes('>24<') || !done.includes('>1.0/1.0/1.1/1.1 G<')) throw new Error(`a finished rung reads as before: ${done}`);
});

check('a size whose seeds are bought and not grown shows none grown, and nothing for those under way (898, 908)', () => {
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 262144, running: 0, queued: 0, graphs: 176, completed: 176, starts_per_law: 8 },
    { n: 1048576, running: 3, running_laws: 1, queued: 5, graphs: 64, completed: 0, starts_per_law: 8,
      running_graphs: 24, max_unfinished: true, longest_unfinished_seconds: 12780 }] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const row = (html.split('N=1048576</code>')[1] || '').split('</tr>')[0];
  if (!row.includes('>0<') || row.includes('ladder-now') || /ladder-share>of|ladder-share>\+/.test(row)) {
    throw new Error(`178 read 64 graphs at 1,048,576 with none grown: ${row}`);
  }
  const below = (html.split('N=262144</code>')[1] || '').split('</tr>')[0];
  if (!below.includes('>176<') || below.includes('of 176')) throw new Error(`a size grown whole reads as before: ${below}`);
  const foot = (html.split('<b>all</b>')[1] || '');
  if (!foot.includes('<b>176</b>') || foot.includes('ladder-now')) throw new Error(`the total counts the grown alone: ${foot.slice(0, 600)}`);
});

check('the ladder panel answers how many graphs are in each bracket', () => {
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 64, running: 0, queued: 0, measured: 7600, attempts: 22761,
      median_seconds: 2.4, p90_seconds: 5.1, max_seconds: 61.0,
      graphs: 10, completed: 10, stopped: 0,
      d_s_seconds_total: 100.0, d_V_seconds_total: 50.0,
      d_B_seconds_total: 60.0, d_w_seconds_total: 58.0, probe_seconds_total: 268.0,
      simulation_seconds_total: 2000.0, rung_seconds_total: 2268.0, compute_share: 0.0316 },
    { n: 16384, running: 21, queued: 480, running_laws: 20, queued_laws: 170, measured: 7418, attempts: 11205,
      median_seconds: 39.7, p90_seconds: 180.0, max_seconds: 4200.0, max_unfinished: true,
      peak_bytes_min: 2.1 * 2 ** 30, peak_bytes_median: 2.3 * 2 ** 30, peak_bytes_p95: 2.6 * 2 ** 30,
      peak_bytes_max: 2.9 * 2 ** 30,
      graphs: 12, completed: 6, abandoned: 0, stopped: 6, stopped_by_rule: { over_budget: 4, disconnected: 2 },
      interrupted: 3, interrupted_seconds: 5400.0,
      d_s_seconds_total: 2000.0, d_V_seconds_total: 500.0,
      d_B_seconds_total: 1500.0, d_w_seconds_total: 1000.0, probe_seconds_total: 5000.0,
      simulation_seconds_total: 20000.0, rung_seconds_total: 25000.0, compute_share: 0.3484 },
    { n: 65536, running: 11, queued: 2603, running_laws: 12, queued_laws: 870, measured: 93, attempts: 915,
      median_seconds: 42.2, p90_seconds: 220.0, max_seconds: 980.0,
      graphs: 8, completed: 4, stopped: 0,
      d_s_median_seconds: 1.75, d_V_median_seconds: 0.58,
      d_B_median_seconds: 1.79, d_w_median_seconds: 1.76,
      kappa_median_seconds: 7.3,
      d_s_seconds_total: 2520.0, d_V_seconds_total: 840.0,
      d_B_seconds_total: 1260.0, d_w_seconds_total: 1260.0,
      probe_seconds_total: 5880.0,
      peak_bytes_median: 878795776, peak_bytes_p90: 1430720512,
      peak_bytes_p05: 31457280, peak_bytes_p95: 1468006400, peak_bytes_min: 31457280, peak_bytes_max: 1610612736,
      p05_seconds: 12.0, p95_seconds: 280.0, min_seconds: 3.0,
      reserved_bytes_median: 2113929216, reserved_over_observed: 2.41,
      memory_timed_attempts: 915,
      simulation_seconds_total: 38610.0, rung_seconds_total: 44490.0, running_seconds: 9000.0,
      compute_share: 0.62 },
    { n: 262144, running: 0, queued: 0, measured: 0, starts_per_law: 8, seeds_per_law: 3 },
  ] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  for (const n of ['N=64', 'N=16384', 'N=65536', 'N=262144']) {
    if (!html.includes(n)) throw new Error(`${n} is missing from the ladder panel`);
  }
  if (!/7\.3s?[\/<]/.test(html)) throw new Error(`the curvature probe's median did not render: ${html}`);
  for (const h of ['>d_s<', '>d_V<', '>d_B<', '>d_w<', '>curv<', '>etime<', '>ptime<', '>running<',
                   '>queue<', '>total<', '>time per seed<', '>work<', '>cut<', '>sum<',
                   '>evolving laws \u00b7 a law at a size = 3 seeds \u00d7 8 starts = 24 graphs<', '>probe timings<',
                   '>graphs<', '>memory<', '>ratio<',
                   '>evolving laws \u00b7 a law at a size = 3 seeds \u00d7 8 starts = 24 graphs<', '>probe timings<', '>totals<']) {
    if (!html.includes(h)) throw new Error(`ladder is missing the ${h} column: ${html}`);
  }
  if (html.includes('>res/obs<')) throw new Error('the res/obs header was renamed to reserved/used');
  if (!/30M\/838M\/1\.4G\/1\.5G</.test(html)) {
    throw new Error(`the memory band rendered no value: ${html}`);
  }
  if (!/<b>66%<\/b>/.test(html)) throw new Error(`the compute share, the seeds evolving now counted, did not render: ${html}`);
  if (!/\/1\.5G</.test(html)) {
    throw new Error(`the heaviest run did not render after the median and the heaviest 5%: ${html}`);
  }
  if (!/<b>2\.41x<\/b>/.test(html)) {
    throw new Error('a res/obs ratio at 2.41 must be marked: above ~1.5 the '
      + 'reservation model is withholding memory the children do not use');
  }
  for (const v of ['1.8s', '580ms', '1.8s']) {
    if (!html.includes(v)) throw new Error(`a probe column rendered no value: ${html}`);
  }
  const totalRow = (html.match(/<tr class=ladder-total>[\s\S]*?<\/tr>/) || [''])[0];
  const bodyOnlyRows = html.slice(html.indexOf('<tbody>'), html.indexOf('</tbody>'));
  if (!totalRow) throw new Error(`the ladder has no totals row: ${html}`);
  if (!/<b>100%<\/b>/.test(totalRow)) {
    throw new Error(`the totals row must read 100% share: ${totalRow}`);
  }
  if (!/<b>32<\/b>/.test(totalRow)) {
    throw new Error(`the running total is wrong or absent: ${totalRow}`);
  }
  if (!/<b>1040<\/b>/.test(totalRow)) throw new Error('the queued total, in laws, is wrong or absent');
  const headerCells = (html.match(/<thead>[\s\S]*?<\/thead>/) || [''])[0]
    .split('</tr>')[1].match(/<th[^>]*>(.*?)<\/th>/g) || [];
  const columnAt = {};
  headerCells.forEach((cell, index) => {
    const name = cell.replace(/<[^>]*>/g, '').trim();
    const group = (cell.match(/g-(cand|stop|evolve|probe|total)/) || [])[1] || '';
    if (name && !(name in columnAt)) columnAt[name] = index;
    if (name) columnAt[`${group}:${name}`] = index;
  });
  const footCells = totalRow.match(/<td[^>]*>.*?<\/td>/g) || [];
  if (footCells.length !== headerCells.length) {
    throw new Error(`the foot row has ${footCells.length} cells against ${headerCells.length} headers`);
  }
  for (const name of ['evolve:etime', 'd_s', 'd_V', 'd_B', 'd_w', 'probe:ptime', 'total']) {
    const cell = footCells[columnAt[name]];
    if (cell === undefined) throw new Error(`no ${name} column in the ladder header`);
    if (!/<b>/.test(cell)) throw new Error(`the foot row has no ${name} total: ${cell}`);
  }
  for (const name of ['memory', 'ratio', 'time per seed']) {
    const cell = footCells[columnAt[name]];
    if (/<b>/.test(cell)) throw new Error(`${name} was summed in the foot row: ${cell}`);
  }
  const shareOf = name => {
    const cell = footCells[columnAt[name]];
    const m = cell && cell.match(/<small class=ladder-share>([0-9.]+)%<\/small>/);
    if (!m) throw new Error(`the ${name} foot cell carries no share: ${cell}`);
    return Number(m[1]);
  };
  const evolveShare = shareOf('evolve:etime'), probesShare = shareOf('probe:ptime');
  const probeShares = ['d_s', 'd_V', 'd_B', 'd_w'].map(shareOf);
  if (Math.abs(evolveShare + probesShare - 100) > 0.15) {
    throw new Error(`evolving ${evolveShare}% + probing ${probesShare}% is not 100%`);
  }
  const fourProbes = probeShares.reduce((a, b) => a + b, 0);
  if (Math.abs(fourProbes - probesShare) > 0.25) {
    throw new Error(`the four probe shares add to ${fourProbes}%, the probes column says ${probesShare}%`);
  }
  if (evolveShare !== 86.2 || probesShare !== 13.8) {
    throw new Error(`foot shares read ${evolveShare}% / ${probesShare}%, expected 86.2% / 13.8%, the seeds evolving now in the whole of both`);
  }
  const bodyRows = bodyOnlyRows.split('</tr>').filter(row => /<td/.test(row));
  for (const row of bodyRows) {
    const cells = row.match(/<td[^>]*>[\s\S]*?<\/td>/g) || [];
    const share = cell => { const m = cell && cell.match(/<small class=ladder-share>([0-9.]+)%<\/small>/); return m ? Number(m[1]) : null; };
    const e = share(cells[columnAt['evolve:etime']]), q = share(cells[columnAt['probe:ptime']]);
    if (e !== null && q !== null && Math.abs(e + q - 100) > 0.15) {
      throw new Error(`a rung's etime ${e}% and ptime ${q}% add to ${e + q}%, not 100%: ${row}`);
    }
  }
  const deep = bodyRows.find(row => row.includes('N=65536')) || '';
  const deepCells = deep.match(/<td[^>]*>[\s\S]*?<\/td>/g) || [];
  if (!/89\.0%/.test(deepCells[columnAt['evolve:etime']] || '') || !/11\.0%/.test(deepCells[columnAt['probe:ptime']] || '')) {
    throw new Error(`with seeds evolving at 65,536, etime and ptime are shares of one whole, 89.0% and 11.0%: ${deep}`);
  }
  if (!/<b>19h20m<\/b>/.test(footCells[columnAt['evolve:etime']])) {
    throw new Error(`the evolve total is not the sum of the rungs: ${footCells[columnAt['evolve:etime']]}`);
  }
  if (!/13h14m<small class=ladder-share>89\.0%<\/small>/.test(html)) {
    throw new Error(`the per-rung all-runs cell did not render its sum and share: ${html}`);
  }
  if (columnAt['discon'] !== undefined || columnAt['empty'] !== undefined) {
    throw new Error('the stops by rule are the selection\u2019s ladder now, not the fleet\u2019s work (872)');
  }
  if (/halted/.test(html) || /run before the interruption/.test(html)) {
    throw new Error(`the graphs cell carries no halted note since 791, nor a cell seconds in a hover: ${html}`);
  }
  if (!/<small class=ladder-share><b>100%<\/b><\/small>/.test(footCells[columnAt['total']]) || columnAt['share'] !== undefined) {
    throw new Error('the rung\u2019s share is a line under its total, 100% in the foot row, not a column of its own (2026-11-14)');
  }
  if (!/1h38m<small class=ladder-share>11\.0%<\/small>/.test(html)) {
    throw new Error(`the per-rung all-probes cell did not render its sum and share: ${html}`);
  }
  const colgroup = (html.match(/<colgroup>[\s\S]*?<\/colgroup>/) || [''])[0];
  const cols = (colgroup.match(/<col[ >]/g) || []).length;
  if (cols !== headerCells.length) {
    throw new Error(`the colgroup has ${cols} columns against ${headerCells.length} headers`);
  }
  const peakHead = headerCells[columnAt['memory']];
  if (!/nowrap/.test(peakHead)) throw new Error(`the memory column is not nowrap: ${peakHead}`);
  const peakCol = (colgroup.match(/<col[^>]*>/g) || [])[columnAt['memory']] || '';
  if (!/width:\d+px/.test(peakCol)) throw new Error(`the memory column has no width: ${peakCol}`);
  if (!/>2\.1\/2\.3\/2\.6\/2\.9 G</.test(html)) {
    throw new Error(`a memory band in one unit does not carry it once: ${html}`);
  }
  if (!/>3\.0s\/42s\/4m40s\/16m</.test(html)) {
    throw new Error(`the time band did not render min/median/p95/max: ${html}`);
  }
  if (!/>\u2013\/40s\/\u2013\/1h10m\+</.test(html)) {
    throw new Error(`a max from a seed still running is not marked +: ${html}`);
  }
  if (!/>30M\/838M\/1\.4G\/1\.5G</.test(html)) {
    throw new Error(`the memory band did not render min/median/p95/max, each in its own unit: ${html}`);
  }
  for (const name of ['total']) {
    if (!/g-total/.test(headerCells[columnAt[name]])) {
      throw new Error(`${name} is not in the totals group: ${headerCells[columnAt[name]]}`);
    }
  }
  for (const name of ['time per seed', 'memory', 'ratio', 'evolve:etime']) {
    if (!/g-evolve/.test(headerCells[columnAt[name]])) {
      throw new Error(`${name} is not under evolving the graph: ${headerCells[columnAt[name]]}`);
    }
  }
  if (columnAt['evolve:etime'] + 1 !== columnAt['d_s'] || columnAt['probe:ptime'] + 1 !== columnAt['total']
      || columnAt['probe:running'] !== undefined || columnAt['probe:queue'] !== undefined) {
    throw new Error('each phase does not end on its own sum');
  }
  if (columnAt['graphs'] + 1 !== columnAt['stop:cut'] || columnAt['stop:cut'] + 1 !== columnAt['evolve:running']) {
    throw new Error('with no selection read, the rules hold cut alone and the evolving work follows them (872, 908)');
  }
  if (!/<th class="g-total" colspan=1 title="totals">totals<\/th>/.test(html) || !/<th class="g-cand" colspan=3 title="candidates">candidates<\/th>/.test(html)
      || !/<th class="g-probe" colspan=7 title="probe timings">probe timings<\/th>/.test(html)) {
    throw new Error(`the group headers do not span their columns: ${html}`);
  }
  const firstBodyRow = (bodyOnlyRows.match(/<tr>[\s\S]*?<\/tr>/) || [''])[0];
  const bodyCells = firstBodyRow.match(/<td[^>]*>.*?<\/td>/g) || [];
  if (bodyCells.length !== headerCells.length) {
    throw new Error(`a body row has ${bodyCells.length} cells against ${headerCells.length} headers`);
  }
  for (let i = 0; i < headerCells.length; i += 1) {
    const headGroup = (headerCells[i].match(/g-(cand|stop|evolve|probe|total)/) || [])[1] || '';
    const cellGroup = (bodyCells[i].match(/g-(cand|stop|evolve|probe|total)/) || [])[1] || '';
    if (headGroup !== cellGroup) {
      throw new Error(`column ${i} is "${headerCells[i]}" but its cell is "${bodyCells[i]}": `
        + 'a cell landed under the wrong header, which is build 425\'s defect');
    }
  }
  if (html.includes('7418')) throw new Error('the laws reached are the selection\u2019s ladder now (872)');
  if (!/<td class="num g-cand">6<\/td>/.test(html) || /ladder-share>of/.test(html) || html.includes('11205')) {
    throw new Error('the ladder does not show graphs where it showed attempts, those grown of those bought (898)');
  }
  for (const header of ['evolving laws \u00b7 a law at a size = 3 seeds \u00d7 8 starts = 24 graphs', 'probe timings', 'totals', 'memory', 'ratio']) {
    if (!html.includes(`>${header}<`)) throw new Error(`the ${header} column is missing`);
  }
  const bodyOnly = html.slice(html.indexOf('<tbody>'), html.indexOf('</tbody>'));
  const last = bodyOnly.slice(bodyOnly.lastIndexOf('N=262144'));
  if (/>0(\.0)?s</.test(last)) {
    throw new Error('an unmeasured rung reports a duration of zero');
  }
});

check('919: the ladder\u2019s work is one column of five numbers, 5% / median / 95% / most / limit, in one unit', () => {
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 4096, laws: 9, graphs: 216, completed: 216, starts_per_law: 8, seeds_per_law: 3, median_seconds: 25.0, max_seconds: 153.0,
      work_budget: 1600000000000, work_units_p05: 110000000000, work_units_median: 396000000000, work_units_p95: 1210000000000,
      work_units_most: 1580000000000, work_seeds_read: 27 },
    { n: 16384, laws: 3, graphs: 72, completed: 72, starts_per_law: 8, seeds_per_law: 3, median_seconds: 110.0, max_seconds: 660.0,
      work_budget: 8000000000000, work_units_p05: 700000000000, work_units_median: 2500000000000, work_units_p95: 8000000000000,
      work_units_most: 8000000000000, work_seeds_read: 9, budget_ended_seeds: 2,
      work_by_budget: { 8000000000000: 7, 20000000000000: 2 } },
    { n: 65536, laws: 1, graphs: 24, completed: 24, starts_per_law: 8, seeds_per_law: 3, median_seconds: 900.0, max_seconds: 1200.0,
      work_budget: 24000000000000, work_units_p05: 3000000000000, work_units_median: 6000000000000, work_units_p95: 9000000000000,
      work_units_most: 30000000000000, work_seeds_read: 3, work_past_own: 1, work_first_past_own: 1 },
  ] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  if (!/>0\.11\/0\.4\/1\.21\/1\.58\/1\.6 T<\/td>/.test(html)) throw new Error(`the five numbers of a size are not drawn in one unit: ${html.slice(html.indexOf('<tbody>'), html.indexOf('<tbody>') + 1500)}`);
  if (!/>0\.7\/2\.5\/8\/8\/8 T<\/td>/.test(html) || !/>3\/6\/9\/30\/24 T<\/td>/.test(html)) throw new Error('942: the work column is the five numbers alone, unmarked');
  if (/class=warn>[^<]*T|\u25b2/.test(html)) throw new Error('942: the work column is still lit, or marks a cut the cut column says');
  if (!/\u21911 past<\/small>/.test(html) || !html.includes('the seeds past their own budget in a first chunk')) throw new Error('942: a seed past its own budget is not counted under cut');
  if (/>budget<|>most used</.test(html)) throw new Error('the two older columns are still drawn');
  if (!/>2 priced<\/small>/.test(html) || !html.includes('class work run on a budget its seeds priced')) {
    throw new Error('1009: the runs of class work under a priced budget are not counted apart from the size\'s budget');
  }
  const widths = [...html.matchAll(/<col style="width:(\d+)px">/g)].map((m) => +m[1]);
  if (widths.reduce((a, b) => a + b, 0) > 1650) throw new Error(`the ladder is wider than a laptop screen: ${widths.reduce((a, b) => a + b, 0)} px`);
});

check('the ladder closes: stopped total, done on the laws number, the budget and the four probes summed (2026-11-14)', () => {
  if (!getElementById('rungLadder')) throw new Error('no ladder element');
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 16384, laws: 155, graphs: 465, completed: 465, starts_per_law: 8, seeds_per_law: 3, left: 97, stopped: 97,
      stopped_by_rule: { empty: 18, too_dense: 10, disconnected: 9, over_budget: 8, starts_alike: 52 },
      parked_by_rule: { starts_alike: 52 }, done: 0, done_by_rule: {}, still_here: 0,
      median_seconds: 115.0, p05_seconds: 5.0, p95_seconds: 1200.0, max_seconds: 4804.0, work_budget: 7500000000000,
      budget_seconds: 1200.0,
      d_s_median_seconds: 14.0, d_V_median_seconds: 1.7, d_B_median_seconds: 0.7, d_w_median_seconds: 6.3,
      kappa_median_seconds: 0.3,
      d_s_seconds_total: 1000.0, d_V_seconds_total: 100.0, d_B_seconds_total: 50.0, d_w_seconds_total: 400.0,
      probe_seconds_total: 1560.0, simulation_seconds_total: 118000.0, rung_seconds_total: 119560.0,
      reserved_bytes_median: 1289093530, fallback_reservation_bytes: 1289093530, peak_bytes_median: 83886080,
      reserved_over_observed: 15.37, compute_share: 0.45 },
    { n: 65536, laws: 58, graphs: 174, completed: 174, starts_per_law: 8, left: 58, stopped: 18,
      stopped_by_rule: { empty: 13, disconnected: 5 }, done: 40, done_by_rule: { ladder_complete: 40 },
      still_here: 0, work_budget: 90000000000000, budget_seconds: 14400.0, max_seconds: 7686.0,
      probe_seconds_total: 13740.0, simulation_seconds_total: 146833.0, rung_seconds_total: 160573.0,
      compute_share: 0.55 },
  ] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const headerCells = (html.match(/<thead>[\s\S]*?<\/thead>/) || [''])[0]
    .split('</tr>')[1].match(/<th[^>]*>(.*?)<\/th>/g) || [];
  const at = {};
  headerCells.forEach((cell, index) => {
    const name = cell.replace(/<[^>]*>/g, '').trim();
    const group = (cell.match(/g-(cand|stop|evolve|probe|total)/) || [])[1] || '';
    at[`${group}:${name}`] = index;
  });
  const bodyRows = (html.slice(html.indexOf('<tbody>'), html.indexOf('</tbody>')).match(/<tr>[\s\S]*?<\/tr>/g) || [])
    .map(row => row.match(/<td[^>]*>.*?<\/td>/g) || []);
  const foot = (html.match(/<tr class=ladder-total>[\s\S]*?<\/tr>/) || [''])[0].match(/<td[^>]*>.*?<\/td>/g) || [];
  const last = bodyRows[1];
  if (at['stop:total'] !== undefined || at['cand:laws'] === undefined) throw new Error('893: the candidates read the selection, its stops only once it is read');
  if (at['evolve:work'] !== at['evolve:time per seed'] + 1) throw new Error('the work does not stand beside the per-seed band');
  if (at['evolve:budget'] !== undefined || at['evolve:most used'] !== undefined) throw new Error('919: budget and most used are one column of work');
  const first = bodyRows[0][at['evolve:work']], top = last[at['evolve:work']];
  if (!/>\u2013\/\u2013\/\u2013\/\u2013\/7\.5 T<\/td>/.test(first) || !/>\u2013\/\u2013\/\u2013\/\u2013\/90 T<\/td>/.test(top) || /title=|units|\u2248/.test(first + top)) {
    throw new Error(`a rung no seed of which is read shows its limit alone, no word "units", no sandbox time and no mouse-over: ${first} / ${top}`);
  }
  if (at['probe:sum'] + 1 !== at['probe:ptime']) throw new Error('the four probes\u2019 sum does not stand right before ptime');
  if (!/>23s<\/td>/.test(bodyRows[0][at['probe:sum']])) {
    throw new Error(`the four medians 14 + 1.7 + 0.7 + 6.3 do not add to 23s: ${bodyRows[0][at['probe:sum']]}`);
  }
  if (!/<b>25m50s<\/b>/.test(foot[at['probe:sum']])) throw new Error(`the foot's sum is not the four probes' totals: ${foot[at['probe:sum']]}`);
  if (/>0\.0s\/0\.0s\/0\.0s</.test(last[at['evolve:time per seed']])) {
    throw new Error('a rung with no timed run shows a band of zeros instead of a dash');
  }
  if (!/>\u2013\/\u2013\/\u2013\/2h08m<\/td>/.test(last[at['evolve:time per seed']])) {
    throw new Error(`a rung whose only time is its longest does not show it: ${last[at['evolve:time per seed']]}`);
  }
  if (/title=/.test(html.replace(/<thead>[\s\S]*?<\/thead>/, ''))) throw new Error('787: only the headers carry a mouse-over');
});

check('a probe cell is the median over the seeds the probe ran on, milliseconds under a second, the share it ran on beneath when not all (839)', () => {
  const probes = (values) => Object.assign({}, ...Object.entries(values).map(([p, [all, ran, timed, own]]) => ({
    [`${p}_median_seconds`]: all, [`${p}_ran`]: ran, [`${p}_timed`]: timed, [`${p}_ran_median_seconds`]: own })));
  sandbox.GSD_APP.landscapePayload = null;
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    Object.assign({ n: 64, laws: 2500, graphs: 60000, starts_per_law: 8, seeds_per_law: 3, probe_timed_measurements: 2643 },
      probes({ d_s: [0.677, 2643, 2643, 0.677], d_V: [0.022, 2643, 2643, 0.022], d_B: [0, 0, 2643, null],
               d_w: [0.219, 2643, 2643, 0.22] })),
    Object.assign({ n: 256, laws: 2500, graphs: 60000, starts_per_law: 8, seeds_per_law: 3, probe_timed_measurements: 2475 },
      probes({ d_s: [1.007, 2475, 2475, 1.007], d_V: [0.115, 2450, 2475, 0.116], d_B: [0, 3, 2475, 0.0004],
               d_w: [0.441, 2376, 2475, 0.444] })),
    Object.assign({ n: 65536, laws: 66, graphs: 1584, starts_per_law: 8, seeds_per_law: 3, probe_timed_measurements: 180 },
      probes({ d_s: [77.953, 180, 180, 77.953], d_V: [13.489, 180, 180, 13.489], d_B: [0, 87, 180, 10.946],
               d_w: [28.978, 180, 180, 28.978] }))] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const heads = (html.match(/<thead>[\s\S]*?<\/thead>/) || [''])[0].split('</tr>')[1].match(/<th[^>]*>(.*?)<\/th>/g) || [];
  const at = {};
  heads.forEach((cell, index) => { at[cell.replace(/<[^>]*>/g, '').trim()] = index; });
  const rows = (html.slice(html.indexOf('<tbody>'), html.indexOf('</tbody>')).match(/<tr>[\s\S]*?<\/tr>/g) || [])
    .map((row) => (row.match(/<td[^>]*>.*?<\/td>/g) || []).map((cell) => cell.replace(/^<td[^>]*>|<\/td>$/g, '')));
  const want = [
    { d_s: '677ms', d_V: '22ms', d_B: /^<span class=muted>[^<]<\/span><small class=ladder-share>0%<\/small>$/, d_w: '220ms', sum: '919ms' },
    { d_s: '1.0s', d_V: '116ms', d_B: '400\u00b5s<small class=ladder-share>&lt;1%</small>', d_w: '444ms', sum: '1.6s' },
    { d_s: '1m18s', d_V: '13s', d_B: '11s<small class=ladder-share>48%</small>', d_w: '29s', sum: '2m11s' }];
  want.forEach((cells, i) => {
    for (const [name, text] of Object.entries(cells)) {
      const cell = rows[i][at[name]];
      if (text instanceof RegExp ? !text.test(cell) : cell !== text) throw new Error(`row ${i}, ${name}: ${cell} is not ${text}`);
    }
  });
  if (/0\.0s/.test(rows.map((r) => [at.d_s, at.d_V, at.d_B, at.d_w].map((i) => r[i]).join(' ')).join(' '))) {
    throw new Error('a probe that refused at once on every seed still reads 0.0s');
  }
  if (/ladder-share/.test(rows[1][at.d_V] + rows[1][at.d_w])) {
    throw new Error('a probe that refused at once on 1 or 4 seeds in 100, which leaves its median where it was, carries no share');
  }
  if (/title=/.test(html.replace(/<thead>[\s\S]*?<\/thead>/, ''))) throw new Error('787: only the headers carry a mouse-over');
  const head = (html.match(/<th[^>]*title="([^"]*)"[^>]*>d_B<\/th>/) || [])[1] || '';
  if (!/over the seeds it ran on/.test(head) || !/under it their share/.test(head)) {
    throw new Error(`the header says what the cell and the share under it are: ${head}`);
  }
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 4096, laws: 9, graphs: 216, d_s_median_seconds: 14.0, d_V_median_seconds: 1.7, d_B_median_seconds: 0.7,
      d_w_median_seconds: 6.3 }] };
  sandbox.GSD_APP.rungLadderRow();
  const older = getElementById('rungLadder').innerHTML;
  if (!/>700ms<\/td>/.test(older) || !/>23s<\/td>/.test(older) || /ladder-share>\d+%/.test(older.slice(older.indexOf('<tbody>'), older.indexOf('</tbody>')).split('g-probe').slice(3, 7).join(''))) {
    throw new Error('a ladder recorded before the counts shows its medians as they were, no share beneath');
  }
});

check('908: a probe under a millisecond reads in microseconds, and the peak memory of probing one seed sits under sum', () => {
  const G = 2 ** 30;
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 64, laws: 10, graphs: 240, starts_per_law: 8, seeds_per_law: 3, probe_timed_measurements: 30,
      d_s_median_seconds: 0.3, d_V_median_seconds: 0.017, d_B_median_seconds: 0.000042, d_B_ran: 30, d_B_timed: 30,
      d_B_ran_median_seconds: 0.000042, d_w_median_seconds: 0.2,
      probe_peak_bytes_median: 1.2 * G, probe_peak_bytes_max: 1.5 * G, probe_peaks: 30 },
    { n: 256, laws: 10, graphs: 240, starts_per_law: 8, seeds_per_law: 3, probe_timed_measurements: 30,
      d_s_median_seconds: 0.9, d_V_median_seconds: 0.1, d_B_median_seconds: 0.0, d_w_median_seconds: 0.4 }] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  const heads = (html.match(/<thead>[\s\S]*?<\/thead>/) || [''])[0].split('</tr>')[1].match(/<th[^>]*>(.*?)<\/th>/g) || [];
  const at = {};
  heads.forEach((cell, index) => { at[cell.replace(/<[^>]*>/g, '').trim()] = index; });
  const rows = (html.slice(html.indexOf('<tbody>'), html.indexOf('</tbody>')).match(/<tr>[\s\S]*?<\/tr>/g) || [])
    .map((row) => (row.match(/<td[^>]*>.*?<\/td>/g) || []).map((cell) => cell.replace(/^<td[^>]*>|<\/td>$/g, '')));
  if (rows[0][at.d_B] !== '42\u00b5s') throw new Error(`a probe of 42 microseconds reads ${rows[0][at.d_B]}`);
  if (rows[1][at.d_B] !== '0\u00b5s') throw new Error(`a median of nothing at all reads ${rows[1][at.d_B]}`);
  if (!/<small class="ladder-share ladder-memory">1\.2\/1\.5 G<\/small>/.test(rows[0][at.sum])) {
    throw new Error(`the probing's peak memory, median and heaviest, sits under sum: ${rows[0][at.sum]}`);
  }
  if (/ladder-memory/.test(rows[1][at.sum])) throw new Error('a size with no probing peak recorded shows none');
  const widths = [...html.matchAll(/<col style="width:(\d+)px">/g)].map((m) => +m[1]);
  if (widths[at.sum] !== '1.2/1.5 G'.length * 6 + 13) throw new Error(`942: sum is as wide as its numbers or its small memory line, not both end to end: ${widths[at.sum]} px`);
});

check('no page calls d_V a Hausdorff dimension: each mention says it is not one', () => {
  for (const file of ['app.js', 'candidate.html', 'system.js', 'terms.js', 'index.html']) {
    const full = path.join(uiDir, file);
    if (!fs.existsSync(full)) continue;
    const text = fs.readFileSync(full, 'utf8');
    for (const m of text.matchAll(/Hausdorff/g)) {
      const around = text.slice(Math.max(0, m.index - 12), m.index + 40);
      if (!/[Nn]ot a Hausdorff|has Hausdorff dimension exactly zero/.test(around)) {
        throw new Error(`${file} names a Hausdorff dimension without saying d_V is not one: ${text.slice(Math.max(0, m.index - 80), m.index + 60)}`);
      }
    }
  }
});

check('the explorer caps rendered rows and debounces the search box', () => {
  const app = fs.readFileSync(path.join(uiDir, 'app.js'), 'utf8');
  if (!/EXPLORER_ROW_CAP\s*=\s*1000/.test(app)) throw new Error('the row cap is not 1000');
  if (!/EXPLORER_TYPING_DELAY_MS\s*=\s*150/.test(app)) throw new Error('no typing delay');
  if (!/id==='explorerQ'\?drawExplorerSoon:drawExplorer/.test(app)) {
    throw new Error('the debounce is not scoped to the search box');
  }
});

check('a law of every batch together is never named Cstudy (674), and a law of a study is named Sn-Cn-Gn (871, dashed at 882)', () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, rows = sys.campaignRows;
  try {
    sys.campaignRows = [{ campaign_id: '3', study: '176' }, { campaign_id: '4' }];
    if (app.lawCode({ ensemble_code: 'G-33430' }, 'study') !== 'G-33430') throw new Error('the study scope named a law\'s campaign');
    if (app.lawCode({ ensemble_code: 'G-33430', campaign_id: '3' }) !== 'S176-C3-G33430') throw new Error(app.lawCode({ ensemble_code: 'G-33430', campaign_id: '3' }));
    if (app.lawCode({ ensemble_code: 'G-79', campaign_id: '4' }) !== 'C4-G79') throw new Error('a campaign of no study lost its code');
    if (sys.lawCode('3', null, 'ab12cd34ef') !== 'S176-C3-ab12cd34') throw new Error(sys.lawCode('3', null, 'ab12cd34ef'));
    const read = (q) => JSON.stringify(app.lawCodeQuery(q));
    for (const [q, want] of [['S176C11G79', { study: '176', campaign: '11', ordinal: 79 }], ['s176-c11-g79', { study: '176', campaign: '11', ordinal: 79 }],
                             ['C11-G79', { study: null, campaign: '11', ordinal: 79 }], ['g79', { study: null, campaign: null, ordinal: 79 }]]) {
      if (read(q) !== JSON.stringify(want)) throw new Error(`${q} reads ${read(q)}`);
    }
    if (app.lawCodeQuery('ring') !== null || app.lawCodeQuery('S176') !== null) throw new Error('a word reads as a code');
  } finally {
    sys.campaignRows = rows;
  }
});

check('the fleet ladder\u2019s header says a law\u2019s graphs in whole numbers, a range where the merged campaigns differ (871)', () => {
  const app = sandbox.GSD_APP;
  const one = app.ladderPerLaw([{ n: 64, starts_per_law: 8, seeds_per_law: 3 }]);
  if (one !== ' \u00b7 a law at a size = 3 seeds \u00d7 8 starts = 24 graphs') throw new Error(one);
  const merged = app.ladderPerLaw([{ n: 64, starts_per_law: 8, seeds_per_law: 3.0049875311720697, seeds_per_law_most: 9 },
                                   { n: 4096, starts_per_law: 8, starts_per_law_most: 8, seeds_per_law: 3, seeds_per_law_most: 3 }]);
  if (merged !== ' \u00b7 a law at a size = 3 to 9 seeds \u00d7 8 starts = 24 to 72 graphs') throw new Error(merged);
  if (/\.\d/.test(merged)) throw new Error('a mean was shown unrounded');
  if (app.ladderPerLaw([{ n: 64 }]) !== '') throw new Error('a ladder without seeds says a law\u2019s graphs');
});

check('a ladder with a queue and no running work says so', () => {
  sandbox.GSD_APP.overviewPayload = { active: [], rung_distribution: [
    { n: 65536, running: 0, queued: 2603, measured: 93 },
  ] };
  sandbox.GSD_APP.rungLadderRow();
  const html = getElementById('rungLadder').innerHTML;
  if (!/nothing is running/.test(html)) {
    throw new Error(`a fully stalled ladder does not say so: ${html}`);
  }
});

check('the ladder panel renders before any rung exists', () => {
  sandbox.GSD_APP.overviewPayload = { active: [] };
  sandbox.GSD_APP.rungLadderRow();
  if (!/no rung has been declared/.test(getElementById('rungLadder').innerHTML)) {
    throw new Error('an empty ladder renders blank instead of saying why');
  }
});

check('a Top 100 card says who built its geometry and the largest size it held at', () => {
  sandbox.GSD_APP.landscapePayload = { top_candidates: [
    landscapeRow({ law_score: lawScore(29, 'empty', 'empty', 16384, 4) }),
    landscapeRow({ law_score: lawScore(34, 'random') })] };
  sandbox.GSD_APP.renderTop();
  const html = getElementById('best').innerHTML;
  if (!html.includes('the chain from empty: 4 of 15 at N=16,384')) throw new Error(`the chain from empty is not named: ${html}`);
  if (!html.includes('the random start: 15 of 15 at N=65,536, all four agreeing by Einstein')) throw new Error(`the random start is not named: ${html}`);
  if (/d_s\+d_B|no probe settled/.test(html)) throw new Error('the stability score\'s settled probes are on the card');
});

check('911: a law a dex recorded a score for shows it in the Top 100 until this folder reads its own', () => {
  const unread = { score: 0, by: null, chain: null, to_n: null, top_n: 4096, points: 0, einstein: false };
  sandbox.GSD_APP.landscapePayload = { top_candidates: [
    landscapeRow({ law_score: unread, recorded: { score: 38, verdict: 'confirmed', code: 'S176-C6-G3562', from: 'dex_179', to_n: 4096 } }),
    landscapeRow({ law_score: unread, recorded: { score: 27, verdict: null, code: 'S177-C12-G1570', from: 'dex_179', to_n: null } }),
    landscapeRow({ law_score: lawScore(9, 'lattice', 'cubic', 16384), recorded: { score: 27, verdict: 'confirmed' } }),
    landscapeRow({ law_score: unread })] };
  sandbox.GSD_APP.renderTop();
  const html = getElementById('best').innerHTML;
  for (const want of ['<span class="score-dex confirmed">38<small>dex \u2713</small></span>', '38 in the dex, its chains run again here and the same to N=4,096',
                      '<span class="score-dex waiting">27<small>dex</small></span>', '27 in the dex, not run again here yet',
                      'a lattice start, changed: 15 of 15 at N=16,384', 'not yet at N=16,384']) {
    if (!html.includes(want)) throw new Error(`the Top 100 lacks "${want}": ${html.slice(0, 1500)}`);
  }
  if ((html.match(/score-dex/g) || []).length !== 2) throw new Error('a law scored here shows its own score, not the recorded one');
});

check('a zero-temperature law says so beside its name in the Top 100', () => {
  sandbox.GSD_APP.landscapePayload = { top_candidates: [
    landscapeRow({ law_score: lawScore(17), regime: 'zero_temperature' }),
    landscapeRow({ law_score: lawScore(9, 'lattice', 'cubic', 4096), regime: 'equilibrium' })] };
  sandbox.GSD_APP.renderTop();
  const html = getElementById('best').innerHTML;
  if (!html.includes('regime-chip regime-zero_temperature') || !html.includes('>zero temperature</span>'))
    throw new Error('a zero-temperature law is not marked');
  if ((html.match(/regime-chip/g) || []).length !== 1) throw new Error('an equilibrium law is marked too');
});

check('band geometry scales with the canvas height', () => {
  const land = getElementById('land');
  const measure = (height) => {
    land.rectHeight = height;
    const points = [];
    for (let i = 0; i < 12; i += 1) {
      points.push({...LAW, candidate_id: `h${i}`, d_s_estimate: 1 + i * 0.2,
        landscape_band: 'flowing', settled_probes: []});
    }
    sandbox.GSD_APP.drawLandscape(points);
    return sandbox.GSD_APP.bandLayout.map((b) => ({...b}));
  };

  const at = { 300: measure(300), 400: measure(400), 800: measure(800) };
  land.rectHeight = 400;

  const total = (rows) => rows.reduce((sum, b) => sum + b.height, 0);
  if (!(total(at[800]) > total(at[400]) && total(at[400]) > total(at[300]))) {
    throw new Error(`bands did not follow the canvas: ${total(at[300])}, ${total(at[400])}, ${total(at[800])}`);
  }

  const occupied = (rows) => rows.find((b) => b.count > 0);
  const small = occupied(at[300]), large = occupied(at[400]);
  if (!small || !large) throw new Error('no band reported the laws it was given');
  if (!(large.rowGap > small.rowGap)) {
    throw new Error(`row spacing is not derived from the band: ${small.rowGap} -> ${large.rowGap}`);
  }

  for (const [height, rows] of Object.entries(at)) {
    for (const b of rows) {
      if (!(b.rowGap >= 6 && b.rowGap <= 46)) {
        throw new Error(`${b.id} row spacing ${b.rowGap} is outside its declared clamp at ${height}px`);
      }
      if (b.count > 0 && b.head + 3 * b.rowGap > b.height) {
        throw new Error(`${b.id} draws its last channel row past its own floor at ${height}px`);
      }
    }
  }
});

check('legend labels carry each channel count exactly once', () => {
  const counts = { d_s: 260, d_V: 230, d_B: 119, d_w: 310 };
  sandbox.GSD_APP.channelCounts = counts;
  sandbox.GSD_APP.drawLandscape([{...LAW, candidate_id: 'legend'.padEnd(64, '0')}]);
  const labels = sandbox.GSD_APP.labelHits.filter((l) => l.channel);
  if (labels.length !== 4) throw new Error(`expected four channel labels, got ${labels.length}`);
  for (const [channel, count] of Object.entries(counts)) {
    const hit = labels.find((l) => l.channel === channel);
    if (!hit) throw new Error(`${channel} has no legend entry`);
    const occurrences = hit.label.split(String(count)).length - 1;
    if (occurrences !== 1) {
      throw new Error(`${channel}: count printed ${occurrences} times in "${hit.label}"`);
    }
    if (!hit.label.startsWith(channel)) throw new Error(`${channel}: label is "${hit.label}"`);
    if (!(hit.w > 0)) throw new Error(`${channel}: legend entry has no hit region`);
  }

  sandbox.GSD_APP.channelCounts = {};
  sandbox.GSD_APP.drawLandscape([{...LAW, candidate_id: 'bare'.padEnd(64, '0')}]);
  for (const hit of sandbox.GSD_APP.labelHits.filter((l) => l.channel)) {
    if (hit.label !== hit.channel) {
      throw new Error(`an absent count printed itself: "${hit.label}"`);
    }
  }
});

const EXPLORER_ROWS = [
  { candidate_id: 'a'.padEnd(64, '0'), ensemble_code: 'G-31', law: '+1.0*edge_count', terms: [],
    state: 'PARKED', status_group: 'past', coupling_stratum: 'weak',
    scaling_profile: 'scaled', coefficient_scales: ['one'], term_operators: ['edge_count'],
    largest_n: 16384, created_utc: '2026-09-09T01:00:00Z', probes_valid: 1, rungs: [{ n: 64 }] },
  { candidate_id: 'b'.padEnd(64, '0'), ensemble_code: 'G-4', law: '+2.0*wedge_count', terms: [],
    state: 'ACTIVE', status_group: 'active', coupling_stratum: 'strong',
    scaling_profile: 'mixed', coefficient_scales: ['one'], term_operators: ['wedge_count'],
    largest_n: 262144, created_utc: '2026-09-10T01:00:00Z', probes_valid: 1, rungs: [{ n: 64 }] },
  { candidate_id: 'c'.padEnd(64, '0'), ensemble_code: 'G-208', law: '+3.0*square_count', terms: [],
    state: 'BASE_INCONCLUSIVE', status_group: 'active', coupling_stratum: 'moderate',
    scaling_profile: 'unscaled', coefficient_scales: ['one'], term_operators: ['square_count'],
    largest_n: 4096, created_utc: '2026-09-11T01:00:00Z', probes_valid: 0, rungs: [{ n: 64 }] },
];

function mountExplorer() {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = EXPLORER_ROWS;
  sandbox.GSD_APP.landscape = {
    campaign_id: '1', revision: 'rev-1', lattice_who: LATTICE_WHO,
    dimension_points: [
      { candidate_id: EXPLORER_ROWS[0].candidate_id, law_score: lawScore(17),
        settled_probes: ['d_s'] },
      { candidate_id: EXPLORER_ROWS[1].candidate_id, law_score: lawScore(34, 'random'),
        settled_probes: ['d_s', 'd_V'] },
    ],
  };
  sandbox.GSD_APP.explorerSort = { key: 'created', dir: -1 };
  sandbox.GSD_APP.drawExplorer();
  return getElementById('explorerBody').innerHTML;
}

function bodyRowOrder(html) {
  return EXPLORER_ROWS.map((r) => r.candidate_id)
    .map((id) => ({ id, at: html.indexOf(id) }))
    .filter((e) => e.at >= 0).sort((a, b) => a.at - b.at).map((e) => e.id[0]);
}

check('the Explorer paints a score column from the landscape join', () => {
  const html = mountExplorer();
  if (!/data-sort="score"/.test(html)) throw new Error('no score column header');
  if (!/>17</.test(html)) throw new Error('law a scored 17 and the cell does not say so');
  if (!/>34</.test(html)) throw new Error('law b scored 34 and the cell does not say so');
  if (!/a lattice start, kept \(honeycomb\): 15 of 15 at N=65,536/.test(html)) throw new Error('the cell does not say who built it');
  const cRow = html.slice(html.indexOf(EXPLORER_ROWS[2].candidate_id));
  if (/>0</.test(cRow.slice(0, cRow.indexOf('</tr>')))) {
    throw new Error('a law the landscape has never scored rendered as a zero');
  }
});

check('every Explorer column header is sortable and sorts both ways', () => {
  const html = mountExplorer();
  const keys = [...html.matchAll(/data-sort="([a-z_]+)"/g)].map((m) => m[1]);
  if (keys.length < 8) throw new Error(`only ${keys.length} sortable headers`);
  for (const key of keys) {
    sandbox.GSD_APP.explorerSortBy(key);
    const first = bodyRowOrder(getElementById('explorerBody').innerHTML);
    sandbox.GSD_APP.explorerSortBy(key);
    const second = bodyRowOrder(getElementById('explorerBody').innerHTML);
    if (first.length !== EXPLORER_ROWS.length) throw new Error(`${key}: rows went missing`);
    if (first.join('') === second.join('') && new Set(first).size > 1) {
      throw new Error(`${key}: clicking twice did not reverse the order`);
    }
  }
});

check('a column whose values are all equal does not reorder the table', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = EXPLORER_ROWS.map((r) => ({ ...r, coupling_stratum: 'weak' }));
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerSort = { key: 'created', dir: -1 };
  sandbox.GSD_APP.drawExplorer();
  sandbox.GSD_APP.explorerSortBy('coupling');
  const first = bodyRowOrder(getElementById('explorerBody').innerHTML);
  sandbox.GSD_APP.explorerSortBy('coupling');
  const second = bodyRowOrder(getElementById('explorerBody').innerHTML);
  if (first.join('') !== second.join('')) {
    throw new Error(`a tied column shuffled rows between clicks: ${first} / ${second}`);
  }
});

check('sorting by score puts the unscored law last in both directions', () => {
  mountExplorer();
  sandbox.GSD_APP.explorerSortBy('score');
  const down = bodyRowOrder(getElementById('explorerBody').innerHTML);
  sandbox.GSD_APP.explorerSortBy('score');
  const up = bodyRowOrder(getElementById('explorerBody').innerHTML);
  if (down[0] !== 'b') throw new Error(`descending should lead with the 34: got ${down}`);
  if (up[0] !== 'a') throw new Error(`ascending should lead with the 17: got ${up}`);
  if (down[down.length - 1] !== 'c' || up[up.length - 1] !== 'c') {
    throw new Error(`the unscored law must sort last both ways: ${down} / ${up}`);
  }
});

check('the Explorer renders before the landscape has arrived', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = EXPLORER_ROWS;
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.drawExplorer();
  const html = getElementById('explorerBody').innerHTML;
  if (!/data-sort="score"/.test(html)) throw new Error('the column vanished with the landscape');
  if (/>17</.test(html)) throw new Error('a score appeared with no landscape to read it from');
});

check('every render entry point is exported and callable', () => {
  const required = ['drawLandscape', 'drawExplorer', 'explorerSortBy', 'renderHome',
                    'renderSystem', 'renderStudy', 'renderCalibration',
                    'renderGate', 'renderProbeAtlas', 'renderCampaigns',
                  'renderCampaignPanel', 'renderCampaignAuthor',
                    'renderTop', 'rungLadderRow'];
  const missing = required.filter((name) => typeof sandbox.GSD_APP[name] !== 'function');
  if (missing.length) throw new Error(`not callable on GSD_APP: ${missing.join(', ')}`);
  if (!Array.isArray(sandbox.GSD_APP.hitPoints)) {
    throw new Error('hitPoints is not readable as an array');
  }
});

const GROWS = ['G-1', 'G-2', 'G-9', 'G-10', 'G-100', 'G-10000', 'G-100000'].map((code, i) => ({
  candidate_id: String(i).padEnd(64, 'f'), ensemble_code: code,
  law: '+1.0*edge_count', terms: [], state: 'PARKED', status_group: 'past',
  coupling_stratum: 'weak', scaling_profile: 'unscaled', coefficient_scales: ['one'],
  term_operators: ['edge_count'], largest_n: i === 0 ? null : 1024,
  created_utc: `2026-09-09T0${i}:00:00Z`, probes_valid: 1, rungs: [{ n: 64 }],
}));

function namesShown(html, rows) {
  return rows.map((r) => ({ r, at: html.indexOf(`>${sandbox.GSD_SYSTEM.lawName(r.candidate_id)}</code>`) }))
    .filter((e) => e.at >= 0).sort((a, b) => a.at - b.at).map((e) => e.r);
}

function codeOfRow(r) {
  return `C${r.campaign_id || sandbox.GSD_APP.campaign}-G${String(r.ensemble_code).replace(/^G-/, '')}`;
}

function codeOrder() {
  return namesShown(getElementById('explorerBody').innerHTML, GROWS).map((r) => r.ensemble_code);
}

check('the candidate column sorts G-codes as numbers, not as text', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = GROWS;
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerSort = { key: 'created', dir: -1 };
  sandbox.GSD_APP.drawExplorer();
  sandbox.GSD_APP.explorerSortBy('candidate');
  const up = codeOrder();
  const want = ['G-1', 'G-2', 'G-9', 'G-10', 'G-100', 'G-10000', 'G-100000'];
  if (up.join(',') !== want.join(',')) {
    throw new Error(`ascending gave ${up.join(',')}; wanted ${want.join(',')}`);
  }
  sandbox.GSD_APP.explorerSortBy('candidate');
  const down = codeOrder();
  if (down.join(',') !== want.slice().reverse().join(',')) {
    throw new Error(`descending gave ${down.join(',')}`);
  }
});

check('a law with no measured rung sorts last by largest N, not as a zero', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = GROWS;
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerSort = { key: 'created', dir: -1 };
  sandbox.GSD_APP.drawExplorer();
  sandbox.GSD_APP.explorerSortBy('largest_n');
  if (codeOrder().pop() !== 'G-1') throw new Error('descending: the unmeasured law is not last');
  sandbox.GSD_APP.explorerSortBy('largest_n');
  if (codeOrder().pop() !== 'G-1') {
    throw new Error('ascending: an absent rung sorted as 0 instead of last');
  }
});

check('ties break on the candidate code rather than on load order', () => {
  const shuffled = [...GROWS].reverse();
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerRows = GROWS;
  sandbox.GSD_APP.explorerSort = { key: 'coupling', dir: 1 };
  sandbox.GSD_APP.drawExplorer();
  const first = codeOrder();
  sandbox.GSD_APP.explorerRows = shuffled;
  sandbox.GSD_APP.drawExplorer();
  const second = codeOrder();
  if (first.join(',') !== second.join(',')) {
    throw new Error(`the API's row order leaked into the table: ${first} vs ${second}`);
  }
  if (first[0] !== 'G-1') throw new Error(`tie-break is not the code: ${first.join(',')}`);
});

check('an empty research panel says whether analysis is still running', () => {
  sandbox.GSD_APP.renderHome({
    active: [], campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 0, analysis_busy: 12, total_slots: 32 },
    analysis_backlog: 40,
  });
  const html = getElementById('live').innerHTML;
  if (!/12 graphs being read, 40 waiting/.test(html)) {
    throw new Error(`an idle simulation pool with 12 analyses said: ${html}`);
  }
  if (!/12/.test(html)) throw new Error('the count of running analyses is not shown');
  if (!/40/.test(html)) throw new Error('the queued backlog is not shown');
});

check('a genuinely idle fleet is not described as analysis finishing', () => {
  sandbox.GSD_APP.renderHome({
    active: [], campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 0, analysis_busy: 0, total_slots: 32 },
    analysis_backlog: 0,
  });
  const html = getElementById('live').innerHTML;
  if (/being read/.test(html)) throw new Error('claimed analysis was running when none was');
  if (!/no worker has work\. Where that is not expected, System says why/.test(html)) {
    throw new Error('an idle fleet must point at where the reason lives');
  }
});

check('now researching shows only laws with something running', () => {
  const id = n => String(n).padEnd(64, '0');
  sandbox.GSD_APP.renderHome({
    active: [
      { candidate_id: id(1), ensemble_code: 'G-RUN', state: 'BASE_BLOCK_RUNNING',
        law: '+1*edge_count', terms: [], rungs: [{ n: 64, elapsed_s: 10 }],
        running: [{ n: 256, seed: 0, since_s: 30, lane: 'base', budget_seconds: 1200,
                    eta: { identifiable: true, median_seconds: 100, attempts: 40,
                           candidate_scale: { factor: 2.0, rungs: [64],
                                              reason: 'this law ran 2.00x the population median' },
                           progress: { elapsed_seconds: 30, remaining_seconds: 170,
                                       median_seconds: 200, scaled_by: 2.0, overdue: false } } }],
        queued: [], ladder: [{ n: 64, standing: 'measured' }, { n: 256, standing: 'running' }],
        largest_n: 256 },
      { candidate_id: id(2), ensemble_code: 'G-QUEUED', state: 'BASE_BLOCK_RUNNING',
        law: '+1*edge_count', terms: [], rungs: [], running: [], queued: [{ n: 64 }],
        ladder: [{ n: 64, standing: 'queued' }], largest_n: 64 },
      { candidate_id: id(3), ensemble_code: 'G-PROBE', state: 'PARKED',
        law: '+1*edge_count', terms: [], rungs: [{ n: 64, elapsed_s: 8 }], running: [],
        probing: [{ n: 65536, lane: 'extension', since_s: 12 }],
        queued: [], ladder: [{ n: 65536, standing: 'analyzing' }], largest_n: 65536 },
    ],
    campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 1, analysis_busy: 1, total_slots: 32 },
  });
  const html = getElementById('live').innerHTML;
  if (!/G-RUN/.test(html)) throw new Error('a law with a leased chain is missing');
  if (!/G-PROBE/.test(html)) throw new Error('a law with a leased probe is missing');
  if (/G-QUEUED/.test(html)) {
    throw new Error(`a law with only queued rungs is still listed: ${html}`);
  }
  if (/lease-icon|\u25b8|\u25c9/.test(html) || !/lease-verb graph"[^>]*>evolving</.test(html) || !/lease-verb probe"[^>]*>probing</.test(html)) throw new Error(`1134: the word alone says what a worker does, with no mark in front: ${html}`);
  if (!/<code>N=256<\/code>/.test(html)) throw new Error(`the rung is not a column: ${html}`);
  if (!/lease-bar/.test(html)) throw new Error(`no progress bar drawn: ${html}`);
  if (!/class="lease-typical num"><span[^>]*>1m40\.0s</.test(html)) {
    throw new Error(`typical is not the rung's one number (784): ${html}`);
  }
  if (!/own estimate 3m20\.0s \(the rung\u2019s typical \u00d7 2\), about 2m50\.0s left/.test(html)) {
    throw new Error(`the law's own estimate is not in the mouse-over: ${html}`);
  }
  if (!/2\.00x the population median/.test(html)) {
    throw new Error(`the per-law factor is not explained: ${html}`);
  }
});

check('a probe says what its rung typically costs, and says so when nothing is timed', () => {
  const id = 'p'.padEnd(64, '0');
  const probeLaw = (rungs) => ({
    active: [{ candidate_id: id, ensemble_code: 'G-PR', state: 'PARKED',
               law: '+1*edge_count', terms: [], rungs: [{ n: 64, elapsed_s: 9 }],
               running: [], probing: [{ n: 262144, lane: 'extension', state: 'running', since_s: 40 }],
               queued: [], ladder: [{ n: 262144, standing: 'analyzing' }], largest_n: 262144 }],
    campaigns: [], runtime_counts: {}, rung_distribution: rungs,
    compute_utilization: { simulation_busy: 0, analysis_busy: 1, total_slots: 32 } });
  sandbox.GSD_APP.renderHome(probeLaw([]));
  let html = serialize(liveLaw(id));
  if (/first rung/.test(html)) throw new Error(`a probe at N=262144 was called a first rung: ${html}`);
  if (!/none at N=262144 yet/.test(html)) {
    throw new Error(`a probe with no timings does not say so: ${html}`);
  }
  sandbox.GSD_APP.renderHome(probeLaw([{ n: 262144, d_s_median_seconds: 20, d_V_median_seconds: 5,
                                          d_B_median_seconds: 10, d_w_median_seconds: 5 }]));
  html = serialize(liveLaw(id));
  if (!/<span[^>]*>40\.0s<\/span>/.test(html)) throw new Error(`the typical probe time is missing: ${html}`);
  if (/>typical /.test(html)) throw new Error(`the cell repeats the column heading: ${html}`);
  if (!/probe-split/.test(html) || (html.match(/<b style="width:/g) || []).length !== 4) {
    throw new Error(`the probe bar is not split into the four probes: ${html}`);
  }
});

check('a row is one element for as long as its lease lives, and a single missing frame is not a departure', () => {
  const id = 'q'.padEnd(64, '0');
  const frame = (running) => ({
    active: [{ candidate_id: id, ensemble_code: 'G-FR', state: 'BASE_BLOCK_RUNNING',
               law: '+1*edge_count', terms: [], rungs: [], probing: [], running,
               queued: [], ladder: [{ n: 64, standing: 'running' }], largest_n: 64 }],
    campaigns: [], runtime_counts: {}, compute_utilization: { simulation_busy: 1, analysis_busy: 0, total_slots: 32 } });
  const lease = { n: 64, seed: 0, lane: 'base', since_s: 2 };
  sandbox.GSD_APP.renderHome(frame([lease]));
  const first = liveLeases(id).children[0];
  const writes = first.classWrites;
  for (let poll = 0; poll < 10; poll += 1) {
    sandbox.GSD_APP.renderHome(frame([Object.assign({}, lease, { since_s: 3 + poll })]));
    const now = liveLeases(id).children[0];
    if (now !== first) throw new Error(`poll ${poll} replaced the row element: its animation would restart`);
  }
  if (first.classWrites !== writes) {
    throw new Error(`the row's class was rewritten ${first.classWrites - writes} time(s) with nothing changing`);
  }
  sandbox.GSD_APP.renderHome(frame([]));
  const stillThere = liveLeases(id) && liveLeases(id).children[0];
  if (stillThere !== first || /leaving/.test(first.className)) {
    throw new Error(`one missing frame ended the row: ${first.className}`);
  }
  sandbox.GSD_APP.renderHome(frame([]));
  if (!/leaving/.test(first.className)) throw new Error(`two missing frames did not end the row: ${first.className}`);
});

check('1134: the workers\u2019 box is no campaign\u2019s: another campaign chosen leaves its rows as they are, and one law run by two campaigns is two rows', () => {
  const law = 'm'.padEnd(64, '1');
  const row = (campaign_id, n) => ({ campaign_id, candidate_id: law, state: 'BASE_BLOCK_RUNNING', terms: [], rungs: [], probing: [], filming: [], running: [{ n, start: 'square', seed: 0, lane: 'base', since_s: 5 }] });
  const frame = { active: [row('4', 256), row('1', 1024)], campaigns: [], runtime_counts: {}, compute_utilization: { simulation_busy: 2, analysis_busy: 0, total_slots: 32 } };
  const before = sandbox.GSD_APP.campaign, shown = () => getElementById('live').innerHTML;
  sandbox.GSD_APP.renderHome(frame);
  const first = liveLaw(law);
  if ((shown().match(/data-law="m1/g) || []).length !== 2 || !/campaign=4/.test(shown()) || !/campaign=1/.test(shown())) throw new Error(`a law two campaigns run is not two rows, each with its own page: ${shown()}`);
  sandbox.GSD_APP.campaign = 'switch-test';
  sandbox.GSD_APP.renderLive(Object.assign({}, frame));
  if (liveLaw(law) !== first || (shown().match(/data-law="m1/g) || []).length !== 2) throw new Error('choosing a campaign moved the workers\u2019 rows');
  sandbox.GSD_APP.campaign = before;
  const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8').split('id="gsdHome"')[1].split('</main>')[0];
  if (!/^[^<]*<section class="panel" id="liveBox"><h2[^>]*>Workers </.test(shell.slice(shell.indexOf('>') + 1)) || /liveScope|Now researching/.test(shell)) throw new Error('Home does not open on the workers');
  if (!/is-loading>:not\(#homeLoadingNote,#liveBox\)/.test(fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8'))) throw new Error('the workers are dimmed while another campaign\u2019s landscape loads');
});

check('a law whose last lease ends folds its whole row, not only the lease', () => {
  const id = 'f'.padEnd(64, '0');
  const frame = (running) => ({
    active: [{ candidate_id: id, ensemble_code: 'G-FOLD', state: 'BASE_BLOCK_RUNNING', law: '+1*edge_count', terms: [],
               rungs: [], probing: [], running, queued: [], ladder: [{ n: 1024, standing: 'measured' }], largest_n: 1024 }],
    campaigns: [], runtime_counts: {}, compute_utilization: { simulation_busy: 1, analysis_busy: 0, total_slots: 32 } });
  sandbox.GSD_APP.renderHome(frame([{ n: 1024, seed: 0, lane: 'base', since_s: 3 }]));
  const law = liveLaw(id);
  sandbox.GSD_APP.renderHome(frame([]));
  if (/leaving/.test(law.className)) throw new Error('one missing frame folded the law');
  sandbox.GSD_APP.renderHome(frame([]));
  if (!/live-law leaving/.test(law.className)) throw new Error(`the law row did not start folding: ${law.className}`);
  if (law.style.maxHeight !== '0px') throw new Error(`the law row's height was not released: ${law.style.maxHeight}`);
  if (liveLaw(id) !== law) throw new Error('the folding row was replaced');
});

check('a row that is folding away does not keep its size from the row still running under it', () => {
  const id = 'r'.padEnd(64, '7');
  const frame = (running, probing) => ({
    active: [{ candidate_id: id, ensemble_code: 'G-RUNG', state: 'BASE_BLOCK_RUNNING', law: '+1*edge_count', terms: [],
               rungs: [], probing, running, queued: [], ladder: [{ n: 16384, standing: 'analyzing' }], largest_n: 16384 }],
    campaigns: [], runtime_counts: {}, compute_utilization: { simulation_busy: 1, analysis_busy: 1, total_slots: 32 } });
  const seed = { n: 16384, seed: 2, lane: 'base', since_s: 3 };
  const probe = { n: 16384, seed: 0, lane: 'base', state: 'running', since_s: 3 };
  const rung = (row) => row.children.find((c) => /lease-rung/.test(c.className)).innerHTML;
  sandbox.GSD_APP.renderHome(frame([seed], [probe]));
  const [evolving, probed] = liveLeases(id).children;
  if (!/N=16384/.test(rung(evolving)) || rung(probed) !== '' || !/same-rung/.test(probed.className)) {
    throw new Error(`two rows of one size: the first names it once: ${rung(evolving)} | ${rung(probed)}`);
  }
  sandbox.GSD_APP.renderHome(frame([], [probe]));
  sandbox.GSD_APP.renderHome(frame([], [probe]));
  if (!/leaving/.test(evolving.className)) throw new Error(`the ended row is not folding: ${evolving.className}`);
  const endedBar = evolving.children[4].innerHTML;
  if (/lease-bar[^"]*(stopped|failed)/.test(endedBar)) {
    throw new Error(`970: a row that ended without failing changed its bar's colour: ${endedBar}`);
  }
  const foldCss = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  if (!/\.lease\.leaving\.done, \.lease\.leaving\.stopped, \.lease\.leaving\.gone \{ background: rgba\(63,185,130,0\.12\); \}/.test(foldCss)
      || !/\.lease\.leaving\.failed \{ background: rgba\(210,153,34,0\.12\); \}/.test(foldCss)
      || /\.lease-bar\.stopped/.test(foldCss) || !/\.lease-bar\.failed > span/.test(foldCss)) {
    throw new Error('970: a row that ended folds away green, its bar as it was; only a failed one is amber');
  }
  if (!/N=16384/.test(rung(probed)) || /same-rung/.test(probed.className)) {
    throw new Error(`the row still running lost its size to the row folding above it: "${rung(probed)}" ${probed.className}`);
  }
  if (!/N=16384/.test(rung(evolving))) throw new Error('the folding row no longer says its size');
});

check('the score column reads every scored law, not only the top hundred', () => {
  const id = 's'.padEnd(64, '0');
  sandbox.GSD_APP.landscapePayload = { top_candidates: [],
    dimension_points: [{ candidate_id: id, law_score: lawScore(29, 'empty', 'empty', 4096) },
                       { candidate_id: 't'.padEnd(64, '0'), law_score: { score: 0, by: null, chain: null, to_n: null, top_n: 256 } }],
    selection: { base_sizes: [64, 256, 1024, 4096, 16384] } };
  sandbox.GSD_APP.renderHome({
    active: [{ candidate_id: id, ensemble_code: 'G-SCORED', state: 'PARKED', law: '+1*edge_count', terms: [],
               rungs: [], queued: [], probing: [], running: [{ n: 65536, seed: 1, lane: 'extension', since_s: 5 }],
               ladder: [{ n: 65536, standing: 'running' }], largest_n: 65536 },
             { candidate_id: 't'.padEnd(64, '0'), ensemble_code: 'G-NEW', state: 'BASE_BLOCK_RUNNING', law: '+1*edge_count',
               terms: [], rungs: [], queued: [], probing: [], running: [{ n: 256, seed: 0, lane: 'base', since_s: 1 }],
               ladder: [{ n: 256, standing: 'running' }], largest_n: 256 }],
    campaigns: [], runtime_counts: {}, compute_utilization: { simulation_busy: 2, analysis_busy: 0, total_slots: 32 } });
  const scored = serialize(liveLaw(id));
  if (!/class=live-score>29</.test(scored)) throw new Error(`a law below the top hundred shows no score: ${scored}`);
  const unscored = serialize(liveLaw('t'.padEnd(64, '0')));
  if (!/scored from N=1,024 nodes/.test(unscored) || /class=live-score>0</.test(unscored)) {
    throw new Error(`a law below N=1,024 does not say when it is scored: ${unscored}`);
  }
  sandbox.GSD_APP.landscapePayload = null;
});

check('an overdue rung fills its bar and says how far past typical it is', () => {
  sandbox.GSD_APP.renderHome({
    active: [{ candidate_id: 'y'.padEnd(64, '0'), ensemble_code: 'G-LATE',
               state: 'BASE_BLOCK_RUNNING', law: '+1*edge_count', terms: [],
               rungs: [], running: [{ n: 4096, seed: 1, since_s: 900, lane: 'base', budget_seconds: 1200,
                 budget_units: 7500000000000,
                 eta: { identifiable: true, median_seconds: 300, attempts: 30,
                        progress: { elapsed_seconds: 900, remaining_seconds: null,
                                    overdue: true, overdue_by_seconds: 500 } } }],
               queued: [], ladder: [{ n: 4096, standing: 'running' }], largest_n: 4096 }],
    campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 1, analysis_busy: 0, total_slots: 32 },
  });
  const html = serialize(liveLaw('y'.padEnd(64, '0')));
  if (!/lease-bar overdue/.test(html)) throw new Error(`an overdue lease is not marked: ${html}`);
  if (!/typical 5m00\.0s/.test(html) || !/class="lease-mult"[^>]*>\u00d73\.0</.test(html)) {
    throw new Error(`the multiple of typical is not stated: ${html}`);
  }
  const budgetCell = liveLeases('y'.padEnd(64, '0')).children[0].children[6];
  if (!/>7\.5 T</.test(serialize(budgetCell)) || !/about 20m /.test(serialize(budgetCell))) {
    throw new Error(`the budget in work and its hours are not stated in their own cell: ${serialize(budgetCell)}`);
  }
  const estimateCell = liveLeases('y'.padEnd(64, '0')).children[0].children[5];
});

check('the landscape has one filter, whether lattice starts count, and labels its bands by the probes settled (784)', () => {
  const law = (id, d_s, band, extra) => ({ ...LAW, candidate_id: id.padEnd(64, '0'), d_s_estimate: d_s, landscape_band: band,
    settled_probes: [], ...(extra || {}) });
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r2', top_candidates: [], exposure: { opportunities: 320, selected: 2 }, limits: {}, lattice_who: LATTICE_WHO,
    dimension_points: [law('a', 1.2, 'flowing', { landscape_band_with_lattices: 'flowing' }),
                       law('b', 2.0, 'flowing', { landscape_band_with_lattices: 'tier2' })],
    counts: { measured_candidates: 2, refused_candidates: 4, band_candidates: { flowing: 2 } },
    every_chain: { contract: 'landscape-every-chain-1', names: ['empty', 'random', 'cubic'],
      points: { random: [law('a', 1.3, 'flowing')],
                cubic: [law('b', 2.9, 'flowing', { landscape_band_with_lattices: 'tier2', law_score: { score: 9, by: 'kept', chain: 'cubic' } })] },
      counts: {} } };
  const overview = { active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] };
  sandbox.GSD_APP.renderHome(overview);
  let caption = getElementById('landMeta').innerHTML;
  if (!/id=landLattices>/.test(caption) || !/include lattice starts/.test(caption)) throw new Error(`no lattice toggle: ${caption}`);
  if (!/0 at 1 probe · 0 at 2 · 0 at 3 · 0 at 4/.test(caption)) throw new Error(`the bands are not counted as labelled: ${caption}`);
  if (/opportunit|320/.test(caption)) throw new Error(`the proposer's draws are counted on the landscape: ${caption}`);
  if (!/a 3D law reaches the 5th band only once it is read at 65,536/.test(caption)) throw new Error(`the 5th band does not say why no 3D law is in it: ${caption}`);
  if (sandbox.GSD_APP.landChainPoints().some((p) => p.landscape_band !== 'flowing')) throw new Error('off, a lattice band is drawn');
  sandbox.GSD_APP.chooseLandLattices(true);
  caption = getElementById('landMeta').innerHTML;
  if (!/id=landLattices checked>/.test(caption)) throw new Error(`the toggle does not stay on: ${caption}`);
  if (!/1 at 2/.test(caption)) throw new Error(`on, the lattice start's band is not counted: ${caption}`);
  const drawn = sandbox.GSD_APP.landChainPoints();
  const b = drawn.find((p) => p.candidate_id.startsWith('b'));
  if (drawn.length !== 2 || b.d_s_estimate !== 2.9 || b.landscape_band !== 'tier2') throw new Error('on, the law is not drawn at its scoring lattice start');
  sandbox.GSD_APP.drawLandscape(drawn);
  if (sandbox.GSD_APP.bandLayout.find((x) => x.id === 'tier2').count !== 1) throw new Error('the band is not the one drawn');
  sandbox.GSD_APP.chooseLandLattices(false);
});

check('a resize, which a phone fires as its address bar hides on a scroll, redraws the landscape as the toggle left it', () => {
  if (bootPath !== '/') return;
  const law = (id, d_s, band, extra) => ({ ...LAW, candidate_id: id.padEnd(64, '0'), d_s_estimate: d_s, landscape_band: band,
    settled_probes: [], ...(extra || {}) });
  sandbox.GSD_APP.campaign = '1';
  const points = [law('a', 1.2, 'flowing', { landscape_band_with_lattices: 'flowing' }),
                  law('b', 2.0, 'flowing', { landscape_band_with_lattices: 'tier2' })];
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r839', top_candidates: [], exposure: {}, limits: {}, lattice_who: LATTICE_WHO,
    dimension_points: points,
    counts: { measured_candidates: 2, refused_candidates: 4, band_candidates: { flowing: 2 } },
    every_chain: { contract: 'landscape-every-chain-1', names: ['empty', 'random', 'cubic'],
      points: { random: [law('a', 1.3, 'flowing')],
                cubic: [law('b', 2.9, 'flowing', { landscape_band_with_lattices: 'tier2', law_score: { score: 9, by: 'kept', chain: 'cubic' } })] },
      counts: {} } };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  const inTier2 = () => ((sandbox.GSD_APP.bandLayout.find((x) => x.id === 'tier2') || {}).count) || 0;
  try {
    sandbox.GSD_APP.chooseLandLattices(true);
    sandbox.GSD_APP.drawLandscape(points);
    if (inTier2() !== 0) throw new Error('the plain points put a law in a lattice band');
    for (const type of ['resize', 'rr:hero-metrics']) {
      sandbox.GSD_APP.drawLandscape(points);
      sandbox.dispatchEvent(type === 'resize' ? { type } : new sandbox.CustomEvent(type, { detail: { headerHeight: 176 } }));
      if (inTier2() !== 1) throw new Error(`${type} drew the landscape without the lattice starts while the toggle stayed on`);
    }
    sandbox.GSD_APP.chooseLandLattices(false);
    sandbox.dispatchEvent({ type: 'resize' });
    if (inTier2() !== 0) throw new Error('off, a resize draws a lattice start');
  } finally {
    sandbox.GSD_APP.chooseLandLattices(false);
  }
});

check('every batch together: the toggle brings in each law at its best lattice start, filled by the score (787)', () => {
  const law = (id, cid, d_s, extra) => ({ ...LAW, candidate_id: id.padEnd(64, '0'), campaign_id: cid, d_s_estimate: d_s,
    landscape_band: 'flowing', settled_probes: [], ...(extra || {}) });
  const kept = { landscape_band_with_lattices: 'einstein', settled_probes_with_lattices: ['d_s', 'd_V', 'd_B', 'd_w'],
                 law_score: { score: 17, by: 'kept', chain: 'triangular' } };
  sandbox.GSD_APP.campaign = 'study';
  sandbox.GSD_APP.landscapePayload = { campaign_id: 'study', revision: 's1', top_candidates: [], exposure: {}, limits: {}, lattice_who: LATTICE_WHO,
    dimension_points: [law('a', '1', 1.0, kept)],
    counts: { measured_candidates: 1, band_candidates: { flowing: 1 } },
    every_chain: { contract: 'landscape-every-chain-1', names: ['empty', 'random', 'triangular'],
      points: { triangular: [law('a', '1', 2.0, kept), law('a', '2', 2.1, kept), law('b', '2', 2.0, kept)] }, counts: {} } };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  const off = sandbox.GSD_APP.landChainPoints();
  if (off.length !== 1 || off[0].settled_probes.length !== 0) throw new Error('off, the twins\u2019 point is drawn, filled by the twins\u2019 score');
  sandbox.GSD_APP.chooseLandLattices(true);
  const on = sandbox.GSD_APP.landChainPoints();
  if (on.length !== 3) throw new Error(`a law whose twin starts have no reading, or the same law in two batches, is missing: ${on.length}`);
  if (on.some((p) => p.d_s_estimate < 2 || p.landscape_band !== 'einstein' || p.settled_probes.length !== 4)) {
    throw new Error('on, a law is not drawn at its lattice start, in its band, every probe the score settled filled');
  }
  if (!/3 by Einstein/.test(getElementById('landMeta').innerHTML)) throw new Error(`on, the 5th band is not counted: ${getElementById('landMeta').innerHTML}`);
  sandbox.GSD_APP.chooseLandLattices(false);
});

check('the gates box under the ladder says when it has no counters', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r1', dimension_points: [], top_candidates: [],
    counts: {}, exposure: {}, limits: {},
    selection: { headline: 'window', mechanisms: [{ name: 'stage gate', active: true, applies_from: 'N\u22654096', does: 'x' }],
                 every_rung: [], stages: [{ sizes: [64], lane: 'base', limit_seconds: 60, limit: '1 min', changes: [] }], base_sizes: [64] } };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  const caption = getElementById('landMeta').innerHTML;
  const box = getElementById('gatesBox').innerHTML;
  if (!/no gate counters/.test(box)) throw new Error(`a campaign without counters is not said so: ${box}`);
  sandbox.GSD_APP.landscapePayload = null;
});

check('the gates box under the fleet ladder lists every gate by kind, with what it reads and its counters at each size (789)', () => {
  sandbox.GSD_APP.campaign = '1';
  const ledger = { contract: 'gsd-let-through-ledger-1', from_n: 256, confirm_after: 100, known_result_after: 100, known_result_from: 4096,
    ab_share: 0.5, testing_share: 0.1, confirmed_share: 0.01, signatures_total: 3, decisions_read: 41,
    about: { empty: { kind: 'fact', reads: 'mean degree at most the empty line', order: 0 },
             starts_alike: { kind: 'judgment', reads: 'every start ends alike', order: 3 },
             kept_shape: { kind: 'class', reads: 'only lattice starts that kept their shape', order: 9 },
             no_plateau: { kind: 'depth', reads: 'd_s did not settle before a deep rung', order: 14, let_through: true },
             failed: { kind: 'operational', reads: 'a seed failed for good', order: 20, let_through: false } },
    signatures: [{ signature: 'empty:k2 d1', n: 4096, kept: 120, read_one_size_up: 130, known: true }],
    gates: { kept_shape: { 16384: { held: 6, let_through: 5, clean: 2, same_gate: 2, missed: 1, open: 2, clean_since_last_miss: 0, share: 0.5, label: 'A/B' } },
             empty: { 64: { held: 0, let_through: 900, clean: 880, same_gate: 870, missed: 3, open: 17, clean_since_last_miss: 412, share: 1.0, label: 'records only' },
                      256: { held: 70, let_through: 72, clean: 71, same_gate: 70, missed: 0, open: 1, clean_since_last_miss: 71, share: 0.5, label: 'A/B' } },
             starts_alike: { 4096: { held: 11, let_through: 12, clean: 7, same_gate: 7, missed: 1, open: 4, clean_since_last_miss: 2, share: 0.5, label: 'A/B' } } } };
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r9', dimension_points: [], top_candidates: [],
    counts: {}, exposure: {}, limits: {}, gates_ledger: ledger, selection: {} };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  const box = getElementById('gatesBox').innerHTML;
  for (const needle of [/<b>empty<\/b>/, /mean degree at most the empty line/, />fact</, />judgment</, />class</,
                        /<code>N=256<\/code>/, /A\/B 50%/, /records only all/, />70</, /held back/, /held again/, /passed/,
                        /each law\u2019s arm drawn once for the gate/, /repeats_a_known_result reads from N=4,096/, /1 signature\(s\) of 3/]) {
    if (!needle.test(box)) throw new Error(`the gates box lacks ${needle}: ${box}`);
  }
  const order = ['<b>empty</b>', '<b>starts_alike</b>', '<b>kept_shape</b>'].map((x) => box.indexOf(x));
  if (!(order[0] < order[1] && order[1] < order[2])) throw new Error(`the gates are not in their kinds' order: ${order}`);
  if ((box.match(/<b>empty<\/b>/g) || []).length !== 1) throw new Error('a gate is named on every size');
  if (!/<b>no_plateau<\/b>[\s\S]*not fired yet in this study/.test(box)) throw new Error(`a gate that has not fired is not listed: ${box}`);
  if (/<b>failed<\/b>/.test(box)) throw new Error('a gate that lets nothing through is listed');
  if (/>scored</.test(box)) throw new Error('a ledger without scores draws a scored column');
  sandbox.GSD_APP.landscapePayload = null;
});

check('the gates box counts what each gate let through that scored, over every batch or in one (790)', () => {
  sandbox.GSD_APP.campaign = '1';
  const ledger = { from_n: 256, ab_share: 0.5, decisions_read: 77, scored_from: ['1', '2'], scored_at_least: false,
    about: { starts_alike: { kind: 'judgment', reads: 'every start ends alike', order: 3, let_through: true } },
    gates: { starts_alike: { 65536: { held: 4, let_through: 4, clean: 1, same_gate: 1, missed: 1, open: 2, share: 0.5,
                                      label: 'A/B', scored: 2, best_score: 71, best_law: ['2', '213f65'] },
                             4096: { held: 9, let_through: 8, clean: 8, same_gate: 8, missed: 0, open: 0, share: 0.5,
                                     label: 'A/B', scored: 0, best_score: null, best_law: null } } } };
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r-s1', dimension_points: [], top_candidates: [],
    counts: {}, exposure: {}, limits: {}, gates_ledger: ledger, selection: {} };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  let box = getElementById('gatesBox').innerHTML;
  if (!/>scored</.test(box) || !/<b>2<\/b> <small class=muted>best 71<\/small>/.test(box)) throw new Error(`no scored count: ${box}`);
  if (/campaign 1/.test(box)) throw new Error('scores read over every campaign are named as one campaign\u2019s');
  sandbox.GSD_APP.landscapePayload = { ...sandbox.GSD_APP.landscapePayload, revision: 'r-s2',
    gates_ledger: { ...ledger, decisions_read: 78, scored_from: ['1'], scored_at_least: true } };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {}, rung_distribution: [] });
  box = getElementById('gatesBox').innerHTML;
  if (!/scored <small class=muted>campaign 1<\/small>/.test(box) || !/<b>\u22652<\/b>/.test(box)) throw new Error(`one batch's scores not named so: ${box}`);
  sandbox.GSD_APP.landscapePayload = null;
});

check('the fleet ladder counts chains that are still running', () => {
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {},
    rung_distribution: [{ n: 1048576, running: 3, running_laws: 2, laws: 2, running_seconds: 5400, measured: 0, attempts: 0,
                          simulation_seconds_total: 0, rung_seconds_total: 0 }] });
  const html = getElementById('rungLadder').innerHTML;
  if (!/<b>2<\/b>/.test(html)) throw new Error(`a rung with only running laws shows none running: ${html}`);
  if (!/1h30m</.test(html)) throw new Error(`running time is not counted: ${html}`);
});

check('held laws are counted beside the stranded ones, and holds alone are not a warning', () => {
  const el = getElementById('strandedAlert');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [{ code: 'STRANDED_SCIENTIFIC_WORK', severity: 'info',
    headline: 'no stranded laws · 203 held by the engine, waiting by design', stranded: 0, held: 203, by_state: {},
    candidates: [], explanation: '203 held law(s) own no work by design' }] });
  let html = el.innerHTML;
  if (/alert-box warn/.test(html)) throw new Error(`holds alone render as a warning: ${html}`);
  if (/<table/.test(html)) throw new Error('an empty stranded table is drawn for holds');
  if (!/203 held/.test(html)) throw new Error(`the held count is not shown: ${html}`);
  sandbox.GSD_APP.renderStranded({ operational_alerts: [{ code: 'STRANDED_SCIENTIFIC_WORK', severity: 'warning',
    headline: '1 STRANDED · running with no queued or leased work · 203 held by the engine, waiting by design',
    stranded: 1, held: 203, by_state: { BASE_BLOCK_RUNNING: 1 },
    candidates: [{ candidate_id: 's'.padEnd(64, '0'), state: 'BASE_BLOCK_RUNNING', candidate_state_age_seconds: 42 }] }] });
  html = el.innerHTML;
  if (!/alert-box warn/.test(html) || !/<table/.test(html)) throw new Error(`a stranded law is not a warning with its row: ${html}`);
  if (!/1 STRANDED/.test(html) || !/203 held/.test(html)) throw new Error(`the counts are not both shown: ${html}`);
});

check('a paused fleet empties the workers\u2019 box at once, pointer or no pointer', () => {
  const root = getElementById('live');
  sandbox.GSD_APP.renderLive({ paused: false, active: [{ candidate_id: 'a'.repeat(64), ensemble_code: 'G-1',
    rungs: [], running: [{ n: 4096, seed: 0, sealed: false, owner: 'executor-1', stage: 'rung_n4096',
    started_utc: '2026-09-17T21:00:00Z', since_s: 120 }], probing: [] }], compute_utilization: {} });
  if (!/N=4096/.test(root.innerHTML)) throw new Error(`the running row was not drawn: ${root.innerHTML}`);
  root.dataset.hovering = '1';
  sandbox.GSD_APP.renderLive({ paused: true, active: [], compute_utilization: {} });
  if (/N=4096/.test(root.innerHTML)) throw new Error('a paused fleet still shows work in flight');
  delete root.dataset.hovering;
});

check('1134: a film is a worker\u2019s row like any other, with its bar and its time left, and no list of films stands above the rows', () => {
  const root = getElementById('live'), law = 'f'.repeat(64);
  const film = { attempt: 'film-ffff-square-n4096-s3', start: 'square', n: 4096, seed: 3, started_utc: '2026-12-22T10:00:00Z', since_s: 1131, expected: { total: 1885 },
    left: { phase: 'layout', done: 40, of: 150, share: 0.6, left_seconds: 754, said: 'layout: 40 of 150' } };
  sandbox.GSD_APP.renderLive({ paused: false, compute_utilization: {}, active: [{ campaign_id: '4', candidate_id: law, terms: [], rungs: [], running: [], probing: [{ n: null, start: null, seed: null, joins: true, since_s: 1 }], filming: [film] }] });
  const html = root.innerHTML;
  for (const want of [/data-lease="4:f+:film:4096:square:3"/, /lease-verb film"[^>]*>visualizing</, /<code>N=4096<\/code>/, /<b class=lease-start>square<\/b> 3/, /lease-bar visual live"><span style="width:60%"/, /31m25\.0s/, /12m34\.0s left/, />summing up</]) if (!want.test(html)) throw new Error(`1134: a film's row lacks ${want}: ${html}`);
  if (/what a film takes|newest films|live-film/.test(html)) throw new Error(`1134: films are still a section of their own: ${html}`);
  sandbox.GSD_APP.renderLive({ paused: false, compute_utilization: {}, active: [] });
});

check('laws the controller has not decided for ten minutes are a warning above the stranded box', () => {
  const el = getElementById('strandedAlert');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [
    { code: 'DECISIONS_BEHIND', severity: 'warning', headline: '134 law(s) await a decision, the oldest for 412 min',
      explanation: 'Laws still waiting after ten minutes are laws it is not reaching' },
    { code: 'STRANDED_SCIENTIFIC_WORK', severity: 'warning', headline: '134 STRANDED', stranded: 134, held: 538,
      by_state: {}, candidates: [] }] });
  const html = el.innerHTML;
  if (!/134 law\(s\) await a decision, the oldest for 412 min/.test(html)) throw new Error(`the backlog is not shown: ${html}`);
  if (html.indexOf('await a decision') > html.indexOf('134 STRANDED')) throw new Error('the backlog is not above the stranded box');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [{ code: 'DECISIONS_BEHIND', severity: 'warning',
    headline: '3 law(s) await a decision, the oldest for 11 min', explanation: '' }] });
  if (!/3 law\(s\) await a decision/.test(el.innerHTML)) throw new Error('the backlog alone is not shown');
});

check('a focus step that fails is an error above every other alert, with the place it failed', () => {
  const el = getElementById('strandedAlert');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [
    { code: 'FOCUS_STEP_FAILING', severity: 'error',
      headline: "choosing the next law has failed 3 times since 2026-12-02T00:02:17Z: TypeError: int() argument at operations/focus.py, verdict, line 269",
      explanation: 'A part that fails is passed by and tried again on the next step' },
    { code: 'DECISIONS_BEHIND', severity: 'warning', headline: '3 law(s) await a decision, the oldest for 11 min', explanation: '' }] });
  const html = el.innerHTML;
  if (!/alert-box bad focus-failing/.test(html)) throw new Error(`a failing focus step is not drawn as an error: ${html}`);
  if (!html.includes('operations/focus.py, verdict, line 269')) throw new Error('the place it failed is not shown');
  if (html.indexOf('focus-failing') > html.indexOf('await a decision')) throw new Error('it is not above the other alerts');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [] });
  if (el.innerHTML.includes('focus-failing')) throw new Error('a step that passes again is still drawn as failing');
});

check('the RAM scratch alerts are a banner on the System page', () => {
  const el = getElementById('strandedAlert');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [
    { alert_key: 'scratch:full', source: 'scratch', severity: 'error', message: 'the scratch is full: writes stop',
      first_seen_utc: '2026-09-28T02:00:00Z', occurrences: 4 },
    { code: 'STRANDED_SCIENTIFIC_WORK', severity: 'warning', headline: '2 STRANDED', stranded: 2, held: 0,
      by_state: {}, candidates: [] }] });
  const html = el.innerHTML;
  if (!/the RAM scratch: the scratch is full: writes stop/.test(html)) throw new Error(`the scratch alert is not drawn: ${html}`);
  if (!/alert-box bad scratch-alert/.test(html)) throw new Error('a full scratch is not drawn as an error');
  if (!html.includes('tools/scratch_holders.py')) throw new Error('the banner does not name the tool that says what fills it');
  sandbox.GSD_APP.renderStranded({ operational_alerts: [] });
  if (el.innerHTML.includes('scratch-alert')) throw new Error('a resolved alert is still drawn');
});

check('945: the header names the project before its build, GSD B209', () => {
  const html = String(getElementById('gsdSystemHeader').innerHTML);
  const mark = (/<span class="gsd-build-dot"><\/span><span title="[^"]*">([^<]*)<\/span>/.exec(html) || [])[1];
  if (mark !== 'GSD B209') throw new Error(`the header's build mark reads ${mark}`);
});

check('577, 862 and 889: the nav reads Home, Dex, Top, Custom, Engines, Campaigns, Explorer, Calibration, System', () => {
  const html = String(getElementById('gsdSystemHeader').innerHTML);
  const order = [...html.matchAll(/class="gsd-nav-link" data-gsd-page="([a-z]+)"/g)].map((m) => m[1]);
  if (order.join(',') !== 'home,classes,top,custom,engines,campaigns,explorer,calibration,system') {
    throw new Error(`the nav reads ${order.join(', ')}`);
  }
});

check("a page's address lands on that page, any other on home", () => {
  for (const [asked, page] of [['campaigns', 'campaigns'], ['explorer', 'explorer'], ['map', 'map'], ['nowhere', 'home']]) {
    const lands = sandbox.GSD_APP.landingPage(asked);
    if (lands !== page) throw new Error(`${asked} lands on ${lands}, not ${page}`);
  }
});

check('a budget is written without zero units', () => {
  const t = sandbox.GSD_APP.budgetText;
  if (typeof t !== 'function') throw new Error('budgetText is not reachable');
  const cases = [[3600, '1h'], [14400, '4h'], [921600, '256h'], [900, '15m'], [5400, '1h30m'], [60, '1m'], [45, '45s'], [3690, '1h1m30s']];
  for (const [seconds, text] of cases) {
    if (t(seconds) !== text) throw new Error(`budgetText(${seconds}) = ${t(seconds)}, expected ${text}`);
  }
});

check('a Top 100 card says how deep its law is and what the engine last decided', () => {
  const id = 'k'.padEnd(64, '0');
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r2', dimension_points: [],
    top_candidates: [{ candidate_id: id, ensemble_code: 'G-10630', state: 'PARKED', law_score: lawScore(17),
                       top_rung: 65536, terms: [], mean_degree: 3.93,
                       engine_decision: { action: 'run_next', rule: 'settled', priority: 1, at_n: 65536, next_n: 262144 } }],
    counts: {}, exposure: {}, limits: {}, selection: {} };
  sandbox.GSD_APP.renderHome({ active: [], campaigns: [], runtime_counts: {}, compute_utilization: {} });
  const html = getElementById('best').innerHTML;
  if (!/to N=65536/.test(html) || !/next N=262144/.test(html) || !/settled/.test(html)) {
    throw new Error(`the card lacks its depth or its engine decision: ${html}`);
  }
  sandbox.GSD_APP.landscapePayload = null;
});

check('a rung whose population cannot be estimated draws no guess', () => {
  sandbox.GSD_APP.renderHome({
    active: [{ candidate_id: 'z'.padEnd(64, '0'), ensemble_code: 'G-NEW',
               state: 'BASE_BLOCK_RUNNING', law: '+1*edge_count', terms: [],
               rungs: [], running: [{ n: 65536, seed: 0, since_s: 60, lane: 'extension',
                 eta: { identifiable: false, median_seconds: null,
                        candidate_scale: { factor: null, reason: '0 comparable lower rung(s)' },
                        extrapolation: { seconds: null, basis: null,
                                         reason: 'the first rung of this law: nothing below it to extrapolate from' },
                        progress: { elapsed_seconds: 60, remaining_seconds: null, overdue: false } } }],
               queued: [], ladder: [{ n: 65536, standing: 'running' }], largest_n: 65536 }],
    campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 1, analysis_busy: 0, total_slots: 32 },
  });
  const html = getElementById('live').innerHTML;
  if (!/lease-bar unknown/.test(html)) throw new Error(`an unidentifiable lease guessed: ${html}`);
  if (!/no estimate: first rung/.test(html)) {
    throw new Error(`the refusal does not say why: ${html}`);
  }
  if (!/first rung of this law/.test(html)) throw new Error(`the reason is not on hover: ${html}`);
});

check('a running campaign still lists its candidates', () => {
  sandbox.GSD_APP.renderHome({
    active: [{ candidate_id: 'x'.padEnd(64, '0'), ensemble_code: 'G-7', state: 'BASE_BLOCK_RUNNING',
               law: '+1*edge_count', terms: [], rungs: [{ n: 64 }], running: [{ n: 256 }],
               queued: [], upcoming_rungs: [1024], largest_n: 256 }],
    campaigns: [], runtime_counts: {},
    compute_utilization: { simulation_busy: 1, analysis_busy: 0, total_slots: 32 },
  });
  const html = getElementById('live').innerHTML;
  if (/no active candidates/.test(html) || /in flight/.test(html)) {
    throw new Error('a live candidate rendered the empty state');
  }
  if (!/(C\d+-G7|G-7)\b/.test(html)) throw new Error('the candidate is missing from the table');
});

check('Home says which campaign it is loading and stops saying so when it has landed', () => {
  sandbox.GSD_APP.campaign = '3';
  sandbox.GSD_APP.landscape = { campaign_id: '1', dimension_points: [] };
  sandbox.GSD_APP.homeLoading = { campaign: '3', overview: false };
  sandbox.GSD_APP.markHomeLoading();
  const note = getElementById('homeLoadingNote');
  if (!note || !/loading campaign 3/.test(note.innerHTML)) throw new Error('no loading line for campaign 3');
  sandbox.GSD_APP.homeLoading = { campaign: '3', overview: true };
  sandbox.GSD_APP.markHomeLoading();
  if (!/its landscape is on its way/.test(getElementById('homeLoadingNote').innerHTML)) {
    throw new Error('the line must say what is still on its way');
  }
  sandbox.GSD_APP.landWaiting = { campaign: '3', read: 7, of: 10 };
  sandbox.GSD_APP.markHomeLoading();
  if (!/its landscape is on its way \(7 of 10 campaigns read\)/.test(getElementById('homeLoadingNote').innerHTML)) {
    throw new Error('a study says how many of its batches have their landscape');
  }
  sandbox.GSD_APP.landWaiting = null;
  sandbox.GSD_APP.landscape = { campaign_id: '3', dimension_points: [] };
  sandbox.GSD_APP.markHomeLoading();
  if (sandbox.GSD_APP.homeLoading !== null) throw new Error('loaded: the loading state must end');
});

check('the explorer candidate column is the law\'s one name, C<n> ffff~ffffffff~ffff, sorted by its first graph', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], ensemble_code: 'G-917', candidate_number: 12 },
    { ...EXPLORER_ROWS[1], ensemble_code: null, candidate_number: 1739,
      state: 'PROPOSED', status_group: 'active' },
    { ...EXPLORER_ROWS[2], ensemble_code: null, candidate_number: null,
      state: 'PROPOSED', status_group: 'active' },
  ];
  sandbox.GSD_APP.explorerSort = { key: 'candidate', dir: 1 };
  sandbox.GSD_APP.drawExplorer();
  const html = getElementById('explorerBody').innerHTML;
  const names = sandbox.GSD_APP.explorerRows.map((r) => sandbox.GSD_SYSTEM.lawName(r.candidate_id));
  if (!names.every((name) => /^C(\d+|\?) [0-9a-f]{4}~[0-9a-f]{8}~[0-9a-f]{4}$/.test(name))) throw new Error(`not names: ${names}`);
  if (!/law [0-9a-f]{10}/.test(html)) throw new Error("the law's hash is not beneath its name");
  if (!/not run yet/.test(html)) {
    throw new Error('a law with no graph does not say it has not run');
  }
  const labels = [...html.matchAll(/<code[^>]*>([^<]+)<\/code>/g)].map((m) => m[1]);
  if (labels.slice().sort().join(',') !== names.slice().sort().join(',')) {
    throw new Error(`every law has its name in the column, run or not: ${labels.join(', ')}`);
  }
  if (!html.includes('its code in its study: C1-G917')) throw new Error('the study code is not kept as history');
});

check('the identity column never contradicts the score beside it', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], candidate_id: 'a'.padEnd(64, '0'), ensemble_code: null,
      candidate_number: 7, state: 'PROPOSED', status_group: 'active' },
  ];
  sandbox.GSD_APP.landscapePayload = { campaign_id: '1', revision: 'r2',
    dimension_points: [{ candidate_id: 'a'.padEnd(64, '0'), law_score: lawScore(9, 'lattice', 'cubic', 4096) }],
    top_candidates: [] };
  sandbox.GSD_APP.drawExplorer();
  const html = getElementById('explorerBody').innerHTML;
  if (/not run yet/.test(html)) {
    throw new Error('the column says a scored law has never run');
  }
  if (!html.includes(sandbox.GSD_SYSTEM.lawName('a'.padEnd(64, '0')))) {
    throw new Error('a measured law the index has no code for is not named by its hash');
  }
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], candidate_id: 'z'.padEnd(64, '0'), ensemble_code: null,
      candidate_number: 9, state: 'PROPOSED', status_group: 'active' },
  ];
  sandbox.GSD_APP.drawExplorer();
  if (!/not run yet/.test(getElementById('explorerBody').innerHTML)) {
    throw new Error('an unmeasured law no longer says it has not run');
  }
});

check('a searched code finds its one law: C1-G917, G-917 and G917 alike', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], candidate_id: 'a'.padEnd(64, '0'), ensemble_code: 'G-917' },
    { ...EXPLORER_ROWS[1], candidate_id: 'b'.padEnd(64, '0'), ensemble_code: 'G-9170' },
    { ...EXPLORER_ROWS[2], candidate_id: 'c'.padEnd(64, '0'), ensemble_code: 'G-1917' },
  ];
  const query = getElementById('explorerQ');
  const shownCodes = () => namesShown(getElementById('explorerBody').innerHTML, sandbox.GSD_APP.explorerRows).map(codeOfRow);
  for (const q of ['C1-G917', 'G-917', 'g917', 'a000~', 'C0 a000~00000000~0000']) {
    query.value = q;
    sandbox.GSD_APP.drawExplorer();
    const codes = shownCodes();
    if (codes.join(',') !== 'C1-G917') throw new Error(`"${q}" found ${codes.join(', ') || 'nothing'}`);
  }
  for (const [q, wanted] of [['B855-C1-G917', 'C1-G917'], ['S1-C1', 'C1-G917,C1-G9170,C1-G1917']]) {
    query.value = q;
    sandbox.GSD_APP.drawExplorer();
    const codes = shownCodes();
    if (codes.slice().sort().join(',') !== wanted.split(',').sort().join(',')) throw new Error(`"${q}" found ${codes.join(', ') || 'nothing'}`);
  }
  query.value = 'C2-G917';
  sandbox.GSD_APP.drawExplorer();
  if (shownCodes().length) throw new Error("another campaign's code matched here");
  if (!/is a law of campaign 2/.test(String(getElementById('explorerFilterSummary').textContent || ''))) {
    throw new Error('a code of another campaign does not say whose it is');
  }
  query.value = '';
});
check('the Explorer finds laws by the number of their class, by part of their hash, and by both', () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, query = getElementById('explorerQ');
  const laws = { nine: `9${'a'.repeat(63)}`, ninety: `${'b'.repeat(30)}77${'b'.repeat(32)}`, other: `${'d'.repeat(20)}c9${'d'.repeat(42)}`, none: 'e'.repeat(64) };
  const held = { rows: app.explorerRows, sort: app.explorerSort, classOf: sys.classOf, campaign: app.campaign };
  const classes = { [laws.nine]: 4, [laws.ninety]: 9, [laws.other]: 90 };
  const found = (q) => {
    query.value = q;
    app.drawExplorer();
    return [...getElementById('explorerBody').innerHTML.matchAll(/\/law\/([0-9a-f]{64})/g)].map((m) => m[1])
      .filter((law, at, all) => all.indexOf(law) === at).map((law) => Object.keys(laws).find((name) => laws[name] === law)).join(',');
  };
  try {
    app.campaign = '1';
    sys.classOf = (law) => classes[law] ?? null;
    app.explorerRows = Object.values(laws).map((law, at) => ({ ...EXPLORER_ROWS[0], candidate_id: law, function_hash: 'f'.repeat(24),
      ensemble_code: `G-${at + 1}`, created_utc: `2026-12-0${at + 1}T09:09:09Z` }));
    app.explorerSort = { key: 'created', dir: 1 };
    for (const [q, want] of [['9', 'ninety,nine,other'], ['C9', 'ninety,other'], ['c9', 'ninety,other'], ['c90', 'other'], ['77', 'ninety'],
                             ['C9 bb77', 'ninety'], ['c4 bb77', ''], ['C0', 'none'], ['aaaa', 'nine'], ['dc9d', 'other'], ['c12', '']]) {
      const names = found(q);
      if (names !== want) throw new Error(`"${q}" found ${names || 'nothing'}, not ${want || 'nothing'}`);
    }
    found('9');
    const said = String(getElementById('explorerFilterSummary').innerHTML || '').replace(/<[^>]*>/g, '');
    if (!/1 of class C9 first, 2 with \u201c9\u201d in the hash/.test(said)) throw new Error(`the page does not say which rows are the class: ${said}`);
    if (!/href="[^"]*\/class\/9"/.test(getElementById('explorerFilterSummary').innerHTML)) throw new Error('the class does not link its page');
  } finally {
    query.value = '';
    app.explorerRows = held.rows; app.explorerSort = held.sort; app.campaign = held.campaign; sys.classOf = held.classOf;
  }
});

check('the Explorer\u2019s estimate and sample filters keep the rows they name', () => {
  const app = sandbox.GSD_APP, rows = app.explorerRows, estimate = getElementById('explorerEstimate'), sample = getElementById('explorerSample');
  const row = (name, more) => ({ ...EXPLORER_ROWS[0], candidate_id: name.repeat(64), measured_rungs: 2, probes_valid: 0, limit_hits: [], unfiltered: false, ...more });
  app.explorerRows = [row('a', { probes_valid: 3 }), row('b', {}), row('c', { limit_hits: [256], unfiltered: true }), row('d', { measured_rungs: 0 })];
  try {
    for (const [box, value, want] of [[estimate, 'measured', 'a'], [estimate, 'refused', 'bc'], [estimate, 'limit', 'c'],
                                      [sample, 'unfiltered', 'c'], [sample, 'filtered', 'abd']]) {
      box.value = value;
      app.drawExplorer();
      const found = 'abcd'.split('').filter((name) => getElementById('explorerBody').innerHTML.includes(name.repeat(64))).join('');
      box.value = '';
      if (found !== want) throw new Error(`"${value}" kept ${found || 'nothing'}, not ${want}`);
    }
  } finally {
    estimate.value = ''; sample.value = ''; app.explorerRows = rows;
  }
});

check('1122: the Explorer opens on every campaign, one of them a choice', () => {
  const scope = /<select id="explorerScope">([\s\S]*?)<\/select>/.exec(fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8'))[1];
  const options = [...scope.matchAll(/<option value="([^"]*)"([^>]*)>/g)].map((m) => `${m[1]}${/\bselected\b/.test(m[2]) ? ' selected' : ''}`);
  if (options.join('|') !== 'study selected|') throw new Error(`the first choice is not every campaign: ${options.join('|')}`);
});

check('the Explorer across the study finds a code in its own campaign and links it there', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscape = null;
  getElementById('explorerScope').value = 'study';
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], candidate_id: 'a'.padEnd(64, '0'), ensemble_code: 'G-917', campaign_id: '1' },
    { ...EXPLORER_ROWS[1], candidate_id: 'b'.padEnd(64, '0'), ensemble_code: 'G-917', campaign_id: '2' },
    { ...EXPLORER_ROWS[2], candidate_id: 'c'.padEnd(64, '0'), ensemble_code: 'G-12', campaign_id: '2' },
  ];
  const query = getElementById('explorerQ');
  try {
    for (const [q, want] of [['C2-G917', 'C2-G917'], ['C1-G917', 'C1-G917']]) {
      query.value = q;
      sandbox.GSD_APP.drawExplorer();
      const html = getElementById('explorerBody').innerHTML;
      const codes = namesShown(html, sandbox.GSD_APP.explorerRows).map(codeOfRow);
      if (codes.join(',') !== want) throw new Error(`"${q}" found ${codes.join(', ') || 'nothing'} across the study`);
      if (!html.includes(`campaign=${want[1]}`)) throw new Error(`${want} does not link into campaign ${want[1]}`);
    }
    query.value = '';
    sandbox.GSD_APP.drawExplorer();
    const summary = String(getElementById('explorerFilterSummary').textContent || '');
    if (!/of 2 campaigns/.test(summary)) throw new Error(`the status does not say how many campaigns it shows: ${summary}`);
    if (/is a law of campaign/.test(summary)) throw new Error('across the study, a code is not sent to the header');
    const merged = sandbox.GSD_APP.mergeFilterOptions([{ filter_options: { rungs: [256, 64], states: ['A'] } },
                                                         { filter_options: { rungs: [4096, 64], states: ['B'] } }]);
    if (merged.rungs.join(',') !== '64,256,4096' || merged.states.join(',') !== 'A,B') {
      throw new Error(`the filters are not what any campaign holds: ${JSON.stringify(merged)}`);
    }
  } finally {
    query.value = '';
    getElementById('explorerScope').value = '';
  }
});

check('the candidate column sorts by its first graph, smallest first, every law by its name', () => {
  sandbox.GSD_APP.campaign = '1';
  sandbox.GSD_APP.landscape = null;
  sandbox.GSD_APP.explorerRows = [
    { ...EXPLORER_ROWS[0], candidate_id: 'a'.padEnd(64, '0'), ensemble_code: 'G-9170' },
    { ...EXPLORER_ROWS[1], candidate_id: 'b'.padEnd(64, '0'), ensemble_code: null,
      candidate_number: 5, state: 'PROPOSED', status_group: 'active' },
    { ...EXPLORER_ROWS[2], candidate_id: 'c'.padEnd(64, '0'), ensemble_code: 'G-1' },
  ];
  sandbox.GSD_APP.explorerSort = { key: 'candidate', dir: 1 };
  sandbox.GSD_APP.drawExplorer();
  const html = getElementById('explorerBody').innerHTML;
  const order = namesShown(html, sandbox.GSD_APP.explorerRows).filter((r) => r.ensemble_code).map((r) => codeOfRow(r).slice(3));
  if (order[0] !== 'G1') {
    throw new Error(`ascending did not put the earliest law first: ${order.join(', ')}`);
  }
  if (order.join(',') !== 'G1,G9170') {
    throw new Error(`G-codes are not in numeric order: ${order.join(', ')}`);
  }
  const identities = (html.split('<tbody>')[1] || '').split('<tr>').slice(1)
    .map((row) => (row.split('</td>')[0] || '').replace(/<[^>]*>/g, '').trim());
  if (identities.length !== 3) {
    throw new Error(`expected three rows, read ${identities.length}`);
  }
  if (identities[0] !== sandbox.GSD_SYSTEM.lawName('c'.padEnd(64, '0'))) {
    throw new Error('ascending opens on a law that has never run rather than on '
      + `the earliest G-code: ${identities.join(' | ')}`);
  }
  const notRun = html.indexOf('not run yet');
  if (notRun === -1) throw new Error('the un-run law vanished from the table');
  if (notRun < html.indexOf(sandbox.GSD_SYSTEM.lawName('a'.padEnd(64, '0')))) {
    throw new Error('a law that has never run sorted above laws that have; '
      + 'ascending should open on the earliest G-code');
  }
  sandbox.GSD_APP.explorerSortBy('candidate');
  const down = getElementById('explorerBody').innerHTML;
  const downOrder = namesShown(down, sandbox.GSD_APP.explorerRows).filter((r) => r.ensemble_code).map((r) => codeOfRow(r).slice(3));
  if (downOrder.join(',') !== 'G9170,G1') {
    throw new Error(`descending did not reverse the G-codes: ${downOrder.join(', ')}`);
  }
  if (!/identity-pending/.test(html)) {
    throw new Error('a law with no G-code is not marked as not having one');
  }
});

check('575: a score and its badge never split a word', () => {
  const id = 'e'.repeat(64);
  const kept = sandbox.GSD_APP.landscape;
  const lease = () => ({ paused: false, compute_utilization: {}, rung_distribution: [],
    active: [{ candidate_id: id, ensemble_code: 'G-511', compute_seconds: 341.5, rungs: [], terms: [],
      running: [{ n: 65536, seed: 0, sealed: false, owner: 'executor-1', stage: 'rung_n65536',
                  started_utc: '2026-10-02T21:50:00Z', since_s: 341 }], probing: [] }] });
  try {
    sandbox.GSD_APP.landscape = { campaign_id: sandbox.GSD_APP.campaign, dimension_points: [] };
    sandbox.GSD_APP.renderLive(lease());
    sandbox.GSD_APP.landscape = { campaign_id: sandbox.GSD_APP.campaign,
      dimension_points: [{ candidate_id: id, law_score: lawScore(57, 'empty') }] };
    sandbox.GSD_APP.renderLive(lease());
    const law = liveLaw(id);
    if (!law) throw new Error(`no row was drawn: ${getElementById('live').innerHTML.slice(0, 300)}`);
    const cell = law.children[2].innerHTML;
    if (!/<span class=live-score>57<\/span><wbr><span class="score-move up">first<\/span>/.test(cell)) {
      throw new Error(`the badge has no break opportunity before it: ${cell}`);
    }
    const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
    const rule = /\.score-move\s*\{([^}]*)\}/.exec(css);
    if (!rule || !/white-space:\s*nowrap/.test(rule[1]) || !/display:\s*inline-block/.test(rule[1])) {
      throw new Error(`the badge can still be split: .score-move {${rule && rule[1]}}`);
    }
    if (layoutDump) layoutDump.set('live', [getElementById('live').innerHTML]);
  } finally {
    sandbox.GSD_APP.landscape = kept;
  }
});

check('483: NOW RESEARCHING draws one column per thing, and the three grids line up', () => {
  const root = getElementById('live');
  sandbox.GSD_APP.renderLive({ paused: false, compute_utilization: {},
    rung_distribution: [{ n: 65536, d_s_median_seconds: 30, d_V_median_seconds: 10,
                          d_B_median_seconds: 12, d_w_median_seconds: 8 }],
    active: [{ candidate_id: 'b'.repeat(64), ensemble_code: 'G-7', compute_seconds: 214.2, rungs: [],
      running: [{ n: 4096, seed: 2, sealed: false, owner: 'executor-1', stage: 'rung_n4096',
                  started_utc: '2026-09-18T23:00:00Z', since_s: 45, budget_seconds: 60, budget_units: 375000000000,
                  eta: { progress: { median_seconds: 3.5 }, extrapolation: {} } }],
      probing: [{ n: 65536, start: 'given', seed: 1, since_s: 30 }, { n: 65536, start: 'tesseract', seed: 2, since_s: 10 }] }] });
  const law = liveLaw('b'.repeat(64));
  if (!law) throw new Error(`no law row was drawn: ${root.innerHTML}`);
  if (law.children.length !== 5) {
    throw new Error(`a law row draws ${law.children.length} cells, expected 4 plus the leases`);
  }
  const compute = law.children[3];
  if (!/3m34/.test(compute.innerHTML)) throw new Error(`compute is not its own cell: ${compute.innerHTML}`);

  const leases = liveLeases('b'.repeat(64)).children;
  if (leases.length !== 3) throw new Error(`expected a chain and two probe rows, got ${leases.length}`);
  for (const lease of leases) {
    if (lease.children.length !== 7) {
      throw new Error(`a lease draws ${lease.children.length} cells, expected rung, phase, seed, elapsed, bar, typical, budget`);
    }
  }
  const [chain, probe, probeTwo] = leases;
  if (!/N=4096/.test(chain.children[0].innerHTML) || !/N=65536/.test(probe.children[0].innerHTML)) throw new Error(`954: the lease running longest is not first: ${chain.innerHTML}`);
  if (probeTwo.children[0].innerHTML !== '') throw new Error(`a second lease of the same rung right below the first does not leave its rung blank: ${probeTwo.children[0].innerHTML}`);
  if (!/probing/.test(probe.children[1].innerHTML)) throw new Error(`the phase cell has no verb: ${probe.children[1].innerHTML}`);
  if (!/evolving/.test(chain.children[1].innerHTML)) throw new Error(`the chain's phase cell has no verb: ${chain.children[1].innerHTML}`);
  if (!/>random<\/b> 1</.test(serialize(probe.children[2]))) throw new Error(`the probe does not name its start and seed: ${serialize(probe.children[2])}`);
  if (!/>tesseract<\/b> 2</.test(serialize(probeTwo.children[2]))) throw new Error(`the second probe has no seed: ${serialize(probeTwo.children[2])}`);
  if (!/> 2</.test(serialize(chain.children[2]))) throw new Error(`the chain has no seed cell: ${serialize(chain.children[2])}`);
  if (!/live-clock/.test(chain.children[3].innerHTML)) throw new Error(`elapsed is not a live clock: ${chain.children[3].innerHTML}`);
  if (!/lease-bar/.test(chain.children[4].innerHTML)) throw new Error(`the bar is not in its own cell: ${chain.children[4].innerHTML}`);
  const drawnText = (cell) => cell.innerHTML.replace(/<[^>]*>/g, '');
  if (/typical/i.test(drawnText(chain.children[5]))) throw new Error(`the typical cell repeats its own heading: ${drawnText(chain.children[5])}`);
  if (!/>375 G</.test(serialize(chain.children[6]))) throw new Error(`the budget is not its own cell: ${serialize(chain.children[6])}`);

  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  const tracks = (selector) => {
    const rule = new RegExp(`${selector}\\s*\\{[^}]*grid-template-columns:([^;]+);`).exec(css);
    if (!rule) throw new Error(`${selector} declares no grid-template-columns`);
    return rule[1].trim().split(/\s+(?![^(]*\))/);
  };
  const head = tracks('\\.live-head'), lawCols = tracks('\\.live-law'), leaseCols = tracks('\\.lease');
  if (head.length !== 11) throw new Error(`the header declares ${head.length} columns, expected 11`);
  if (lawCols.length !== 5) throw new Error(`the law row declares ${lawCols.length} columns, expected 5`);
  if (leaseCols.length !== 7) throw new Error(`a lease declares ${leaseCols.length} columns, expected 7`);
  for (let i = 0; i < 4; i += 1) {
    if (lawCols[i] !== head[i]) throw new Error(`law column ${i + 1} is ${lawCols[i]} and the header's is ${head[i]}`);
  }
  for (let i = 0; i < 7; i += 1) {
    if (leaseCols[i] !== head[i + 4]) throw new Error(`lease column ${i + 1} is ${leaseCols[i]} and the header's is ${head[i + 4]}`);
  }
  for (const cls of ['lease-rung', 'lease-phase', 'lease-seed', 'lease-elapsed', 'lease-bar-cell',
                     'lease-typical', 'lease-budget', 'law-compute']) {
    if (!new RegExp(`\\.${cls}\\b`).test(css)) throw new Error(`the panel draws .${cls} and the stylesheet has no rule for it`);
  }
});

check('954: NOW RESEARCHING puts the law running longest first and the one running shortest last, whatever order the fleet lists them in', () => {
  const id = (c) => c.repeat(64);
  const lease = (n, seed, since) => ({ n, start: 'square', seed, sealed: false, owner: `executor-${seed}`, stage: `rung_n${n}`, since_s: since,
                                       budget_seconds: 60, budget_units: 1000, eta: { progress: { median_seconds: 20 }, extrapolation: {} } });
  const payload = (order) => ({ paused: false, compute_utilization: {}, rung_distribution: [],
    active: order.map(([c, rows]) => ({ candidate_id: id(c), ensemble_code: c.toUpperCase(), compute_seconds: 10, rungs: [], running: rows, probing: [] })) });
  sandbox.GSD_APP.renderLive(payload([['p', [lease(256, 0, 6.8)]], ['q', [lease(4096, 0, 40.8), lease(4096, 1, 41.8)]],
                                      ['r', [{ ...lease(65536, 0, 644.8), job_id: 'job-r 1' }]], ['s', [lease(64, 1, 3.8)]]]));
  const verb = (c) => serialize(liveLeases(id(c)).children[0].children[1]);
  if (!/<a class="lease-watch" href="[^"]*\/run\/job-r%201"/.test(verb('r')) || !/evolving/.test(verb('r')) || /lease-watch/.test(verb('s'))) throw new Error(`1150: "evolving" leads to the run's own page: ${verb('r')} | ${verb('s')}`);
  const shown = () => getElementById('live').children.find((c) => /live-grid/.test(c.className)).children
    .find((c) => /live-body/.test(c.className)).children.map((c) => c.dataset.law).filter((c) => ['p', 'q', 'r', 's'].map(id).includes(c)).map((c) => c[0]);
  if (shown().join('') !== 'rqps') throw new Error(`the laws are not longest first: ${shown().join('')}`);
  const seeds = liveLeases(id('q')).children.map((c) => serialize(c.children[2]).replace(/<[^>]*>/g, ''));
  if (seeds.join(',') !== 'square 1,square 0') throw new Error(`a law's seeds are not longest first: ${seeds.join(',')}`);
  sandbox.GSD_APP.renderLive(payload([['s', [lease(64, 1, 4.8)]], ['r', [lease(65536, 0, 645.8)]], ['p', [lease(256, 0, 7.8)]],
                                      ['q', [lease(4096, 0, 41.8), lease(4096, 1, 42.8)]]]));
  if (shown().join('') !== 'rqps') throw new Error(`the next poll, listed in another order, moved the laws: ${shown().join('')}`);
  const bar = liveLeases(id('r')).children[0].children[4].innerHTML;
  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  if (!/class="lease-bar (live|overdue)"/.test(bar) || !/\.lease-bar > span \{ background: var\(--evolve\); \}/.test(css)
      || !/\.lease-verb\.graph \{ color: var\(--evolve\); \}/.test(css)) {
    throw new Error(`954: an evolving lease's bar is not drawn in the colour of the word evolving: ${bar}`);
  }
  sandbox.GSD_APP.renderLive({ paused: false, compute_utilization: {}, active: [] });
});

check('482: the header tiles say active workers and compute spent', () => {
  const payload = (extra) => ({ campaign_id: '1',
    runtime_counts: { graph_jobs_created: 5487, graphs_finished_last_hour: 126,
                      compute: { core_seconds: 10800 } },
    system_resources: { memory_bandwidth: {} },
    compute_utilization: Object.assign({ simulation_busy: 14, analysis_busy: 18, total_slots: 32 }, extra) });
  sandbox.GSD_SYSTEM.updateHeader(payload({}), 20);
  let detail = getElementById('gsdComputeDetail').textContent;
  if (!/core-h/.test(detail)) throw new Error(`compute spend is not the subline: ${detail}`);
  if (!/32 active/.test(getElementById('gsdCompute').textContent)) throw new Error('the headline lost the active count');
  const steady = detail;
  sandbox.GSD_SYSTEM.updateHeader(payload({ scheduler_snapshot_inconsistent: true }), 20);
  detail = getElementById('gsdComputeDetail').textContent;
  if (detail !== steady) throw new Error(`an inconsistent snapshot changed the subline: ${steady} -> ${detail}`);
  const graphs = getElementById('gsdGraphsDetail').textContent;
  if (!/126\/h/.test(graphs)) throw new Error(`the graphs rate is not drawn: ${graphs}`);
});

check('571: a missed CPU reading keeps the last good one, drawn stale, never a 0', () => {
  const busy = { simulation_busy: 14, analysis_busy: 2, total_slots: 32 };
  const header = (cpu, util) => sandbox.GSD_SYSTEM.updateHeader({ campaign_id: '1',
    runtime_counts: { compute: { core_seconds: 10800 } },
    system_resources: { cpu_percent: cpu, memory_bandwidth: {} }, compute_utilization: util }, 20);
  const tile = getElementById('gsdCpu');
  header(37.2, busy);
  if (tile.textContent !== '37%' || tile.classList.contains('stale-reading')) {
    throw new Error(`a good reading is drawn as it is: ${tile.textContent}`);
  }
  for (const missed of [null, 0]) {
    header(missed, busy);
    if (tile.textContent !== '37%' || !tile.classList.contains('stale-reading')) {
      throw new Error(`a missed reading (${missed}) replaced the last good one: ${tile.textContent}`);
    }
    if (!/last good reading/.test(String(tile.title || ''))) throw new Error('the stale reading does not say its age');
  }
  header(52, busy);
  if (tile.textContent !== '52%' || tile.classList.contains('stale-reading')) throw new Error('a new reading is not drawn');
  header(0, { simulation_busy: 0, analysis_busy: 0, total_slots: 32 });
  if (tile.textContent !== '0%' || tile.classList.contains('stale-reading')) {
    throw new Error('0% on an idle fleet is a reading, not a missed one');
  }
  const css = fs.readFileSync(path.join(uiDir, 'system.css'), 'utf8');
  if (!/\.gsd-stat>strong\.stale-reading\{color:var\(--muted\)/.test(css)) throw new Error('no stale colour');
});

check('672: the MEM BW tile says what it reads, and what a run of zeros usually means', () => {
  const header = bw => sandbox.GSD_SYSTEM.updateHeader({ campaign_id: '1', runtime_counts: { compute: {} },
    system_resources: { cpu_percent: 50, memory_bandwidth: bw }, compute_utilization: {} }, 20);
  const tile = getElementById('gsdMembwTile');
  header({ available: true, bandwidth_gbps: 0, utilization_percent: 0, history_gbps: [0, 0, 0, 0],
           source: 'file:/run/membw/latest.json', sample_age_seconds: 0.4, cap_gbps: 96, cap_source: 'umc_mem_clk' });
  const zeros = String(tile.title || '');
  if (!/file:\/run\/membw\/latest\.json/.test(zeros) || !/reads 0/.test(zeros) || !/umc_mem_bandwidth/.test(zeros)) {
    throw new Error(`a run of zeros is not explained: ${zeros}`);
  }
  header({ available: true, bandwidth_gbps: 47.2, utilization_percent: 49, history_gbps: [9.9, 28.5, 47.2],
           source: 'file:/run/membw/latest.json' });
  if (/reads 0/.test(String(tile.title || ''))) throw new Error('a live reading is called zeros');
  header({ available: false, status: 'perf not found in PATH', history_gbps: [] });
  if (!/No memory-bandwidth reading: perf not found in PATH/.test(String(tile.title || ''))) {
    throw new Error(`a missing reading does not say why: ${tile.title}`);
  }
});

const asyncChecks = [];
function checkAsync(label, fn) { if (bootPath === '/') asyncChecks.push([label, fn]); }

checkAsync('1126: the Dex page lists the classes, each with its eight words, and a class opens its own page', async () => {
  const SYS = sandbox.GSD_SYSTEM, held = SYS.getJson, was = sandbox.GSD_ACTIVE_PAGE, where = sandbox.location.pathname;
  const words = { empty: 'a line', given: 'a line', square: 'kept', triangular: 'dark', cubic: 'dark', bcc: 'dark', fcc: 'dark', tesseract: 'refused' };
  const listed = { classes: [{ number: 9, words: { ...words, tesseract: 'dark' }, laws: 79, best: 38, zero_temperature: 54, shared: [],
                               terms: [{ term: 'degree_fourth_sum', laws: 32 }], apart: 3, tags: ['empty: flat'],
                               ends: { empty: { n: 65536, mean_degree: [1.9, 2.0, 2.7], d_s: [0.93, 1.01, 1.14] } } }],
                   waiting: [{ words, laws: ['a'.repeat(64), 'b'.repeat(64)], fits: [9], fits_in_all: 1 }], not_classed: 139,
                   regions: [{ locked: ['triangular'], ends: 'ends as a web', laws: 74, classes: [[9, 73], [25, 1]], classes_in_all: 3 }, { locked: [], ends: 'ends in strings', laws: 6, classes: [[13, 6]], classes_in_all: 1 }, { locked: [], ends: 'empties', knot: true, near: true, laws: 5, classes: [[55, 4], [9, 1]], classes_in_all: 2 }],
                   links: [{ term: 'induced_square_count costs', sets: 68, laws: 111, classes: 25, more: [{ start: 'triangular', word: 'kept', sets: 52, blind: 9.8, of: 57 }], never: [{ start: 'bcc', word: 'kept', sets: 0, blind: 15.9, of: 93 }], seldom: [] },
                           { term: 'edge_count pays', sets: 39, laws: 68, classes: 24, more: [], never: [], seldom: [] }],
                   told: { said: 'told from the law alone', nearest: 9, sure: 0.9, tested: { laws: 10, all: 4, starts: { empty: { told: 10, right: 9, certain: 4, certain_right: 4, sure: 3, sure_right: 3 }, given: { told: 10, right: 7, certain: 0, certain_right: 0, sure: 5, sure_right: 4 } },
                           commonest: { empty: { word: 'empty', share: 0.47 } } }, since: { laws: 2, all: 1, starts: { empty: { told: 2, right: 2, certain: 0, certain_right: 0, sure: 0, sure_right: 0 }, given: { told: 2, right: 1, certain: 0, certain_right: 0, sure: 0, sure_right: 0 } } },
                           wrong: [{ law: 'd'.repeat(64), start: 'given', told: 'dark', share: 0.8, came: 'a line' }] },
                   made_utc: '2026-12-21T14:22:24Z', digest: 'd1' };
  const page = { number: 9, words: listed.classes[0].words, laws: 79, digest: 'p1', terms: [{ term: 'degree_fourth_sum', weights: { laws: 32, least: 0.006, middle: 0.26, most: 3.4 } }],
                 shared: [], dynamics: { laws: 79, zero_temperature: 54, beta: { laws: 25, least: 0.11, middle: 1.03, most: 86.6 } }, sizes: [4096, 65536],
                 starts: { empty: { 65536: { mean_degree: { laws: 73, least: 1.88, middle: 2.0, most: 2.72 }, d_s: { laws: 63, least: 0.93, middle: 1.01, most: 1.14 } } } },
                 apart: [{ law: 'c'.repeat(64), start: 'bcc', n: 65536, what: 'mean_degree', value: 2.41, middle: 2.0, widths: 4, also: [{ start: 'fcc', what: 'd_s', value: 1.3, middle: 1.0 }] }],
                 near: { classes: [{ number: 13, laws: 5, differs: [{ start: 'triangular', here: 'a line', there: 'kept' }],
                                     by: { what: 'weight of induced_square_count', side: 'under', at: 0.23688, mine: 0.962, theirs: 0, told: true } },
                                   { number: 65, laws: 61, differs: [{ start: 'empty', here: 'a line', there: 'dark' }], by: { what: 'beta', side: 'above', at: 24.7, mine: 0.6, theirs: 0.1, told: false } }],
                         small: [{ number: 63, laws: 1, differs: [{ start: 'bcc', here: 'a line', there: 'kept' }] }] },
                 members: [{ law: 'c'.repeat(64), score: 38, code: 'S195-C4-G1', terms: ['degree_cube_sum'], zero_temperature: true, to_n: 65536, apart: 1 }],
                 centre: 'c'.repeat(64), signatures: 2, regions: ['Z3'], tags: { 'empty: flat': 65, 'given: flat': 60, 'bcc: a web': 3 }, asked: [{ name: 'healing', sizes: [1024, 4096], seeds: 3, version: 'v' }],
                 held: { healing: { status: 'partial', sizes: { 1024: 'held' } } },
                 largest: { laws: 5, near: 4, widest: 0.083, terms: ['edge_count', 'degree_anchor k=4'], dynamics: 'zero temperature', bounds: { beta: [2.0, 3.0], swap: [0.5, 0.5] } },
                 limits: { n: 4096, zero_temperature: true, locked: ['empty', 'fcc'], rule: 'worked out, not run', knot: { size: 'small', knot: 'a triangle', while: ['-6 w(degree_square_sum) - w(triangle_count) > 0'] }, knot_rule: 'a knot is a small graph', formulas: { fcc: ['7825 w(degree_fourth_sum) + 12 w(square_count) > 0'] },
                           weights: [{ term: 'degree_fourth_sum', value: 0.0113654, down: [{ at: 0.0111636, start: 'fcc', does: 'is taken apart', by: 'add' }, { at: 0, start: 'given', does: 'ends', from: 'empties', to: 'ends in pieces' }],
                                       up: [{ at: 0.0132893, start: 'bcc', does: 'is locked', by: 'add' }] }, { term: 'square_count', value: -7.28, down: [], up: [] }] },
                 region: { locked: ['triangular'], ends: 'ends as a web', inside: 73, laws: 77, regions: 3, others: [[25, 1]], others_in_all: 1 },
                 links: { sets: 19, of: 397, always: ['induced_square_count costs'], more: [{ term: 'induced_square_count costs', sets: 19, blind: 3.3 }, { term: 'wedge_count pays', sets: 9, blind: 1.5 }],
                          never: [{ term: 'degree_fourth_sum costs', sets: 0, blind: 7.3 }], seldom: [], absent: ['edge_count pays'] },
                 said: { far: 'far from the rest' } };
  const asked = [];
  SYS.getJson = async (url) => { if (url.startsWith('/api/focus/class')) asked.push(url); return url.startsWith('/api/focus/class-films?') ? { films: [{ attempt: 'film-c', law: 'c'.repeat(64), start: 'bcc', n: 1024, seed: 9, cover: true }] } : url.startsWith('/api/focus/class?') ? page : (asked.length > 1 ? { unchanged: true, digest: 'd1' } : listed); };
  try {
    sandbox.GSD_ACTIVE_PAGE = 'classes';
    await sandbox.GSD_CLASSES.refresh(true);
    let html = String(getElementById('classesBody').innerHTML);
    for (const want of ['1 classes</b> hold 79 laws', '2 wait for a start to be read', 'href="/class/9"', '>C9<', 'k 2.0 d 1.01', 'degree_fourth_sum <span class=muted>32',
                        'cls-w-a-line', 'laws that wait for a start to be read', '>C9</a>']) {
      if (!html.includes(want)) throw new Error(`1126: the class list lacks ${want}: ${html.slice(0, 1500)}`);
    }
    for (const want of ['3 regions hold 85 laws; 83 are of the commonest class of theirs', '<td>empties <span class=muted>but a small knot stands</span> <span class=muted>moves near by</span></td>', '<td>triangular</td><td>ends as a web</td><td>74</td><td><a href="/class/9" data-gsd-page="classes">C9</a> 73', 'and 1 more</span>', '<span class=muted>none</span></td><td>ends in strings</td>']) {
      if (!html.includes(want)) throw new Error(`1141: the class list lacks ${want}: ${html.slice(html.indexOf('classesRegionsFold'), html.indexOf('classesRegionsFold') + 3000)}`);
    }
    for (const want of ['what each term makes and what it was never seen to make', 'triangular: kept <span class=muted>52 of 57, 9.8 by chance</span>', 'bcc: kept <span class=muted>15.9 by chance</span>', 'chance would have it: edge_count pays (39 sets).', '2 terms, each by its side',
                        'right for 16 of 20 starts of laws with other terms; decides nothing', '9 of 10 <span class=muted>90%</span>', '3 of 4 <span class=muted>75%</span>', 'from random, told']) {
      if (!html.includes(want)) throw new Error(`1140: the class list lacks ${want}: ${html.slice(html.indexOf('classesTermsFold'), html.indexOf('classesTermsFold') + 4000)}`);
    }
    for (const [text, found] of [['C9', true], ['c1', false], ['Fourth', true], ['square: kept', true], ['random: a line', true], ['empty: flat', true], ['triangled', false]]) {
      if (sandbox.GSD_CLASSES.matches(listed.classes[0], text) !== found) throw new Error(`1126: ${text} ${found ? 'finds' : 'does not find'} the class`);
    }
    await sandbox.GSD_CLASSES.refresh(false);
    if (asked[1] !== '/api/focus/classes?since=d1') throw new Error(`1126: the list is asked again by its digest: ${asked}`);
    sandbox.location.pathname = '/class/9';
    await sandbox.GSD_CLASSES.refresh(true);
    html = String(getElementById('classesBody').innerHTML);
    for (const want of ['every class', '<b>C9</b>', '79 laws, 54 at zero temperature', 'beta 1.03', 'degree_fourth_sum', '2.00 <span class=muted>1.88 to 2.72</span></td>', '(63)',
                        'Apart', 'S195', 'apart 1', 'with 4 of the 5 laws of its terms and dynamics close by', 'The largest of its 2 sets of terms: edge_count, degree_anchor k=4; zero temperature; beta 2 to 3; swap 0.5.',
                        'degree from bcc', '1 more', 'd_s from fcc: 1.300, the middle 1.000', 'href="/class/13"', 'triangular kept, here a line',
                        'weight of induced_square_count under 0.2369: 96% of C9, 0% of C13', 'no single number does; the best: </span>beta above 24.7', 'One start away, of fewer laws: <a href="/class/63"',
                        'Its laws, visualized', 'attempt=film-c&amp;part=cover"', 'bcc, N=1,024, seed 9',
                        'healing: <b>partial</b> 1,024 held, 4,096 missing', 'Zones: Z3.', 'by start: flat: empty 65, random 60; a web: bcc 3.']) {
      if (!html.includes(want)) throw new Error(`1127: the class's page lacks ${want}: ${html.slice(0, 2000)}`);
    }
    for (const want of ['How far its centre can go', 'at N=4,096; nothing was run for it', '<td>0.01116</td><td title="0: random ends in pieces, not empties">fcc is taken apart by an add <span class=muted>and 1 beyond</span></td>',
                        '<td>0.01329</td><td title="">bcc is locked</td>', '<td>square_count</td><td>-7.28</td><td class=muted>no edge</td>', '<b>fcc</b> stays while <code>7825 w(degree_fourth_sum) + 12 w(square_count) &gt; 0</code>']) {
      if (!html.includes(want)) throw new Error(`1138: the class's page lacks ${want}: ${html.slice(html.indexOf('How far'), html.indexOf('How far') + 2500)}`);
    }
    for (const want of ['By its degrees it should empty. <b>A triangle</b> stands by itself while <code>-6 w(degree_square_sum) - w(triangle_count) &gt; 0</code>, so what is left of a start may hold together.']) {
      if (!html.includes(want)) throw new Error(`1143: the class's page does not say which knot stands: ${html.slice(html.indexOf('How far'), html.indexOf('How far') + 2500)}`);
    }
    if (!SYS.limitsHtml(Object.assign({}, page.limits, { knot: null }), {}).includes('No small knot of links stands by itself, so every start that is not locked empties, given time.')) throw new Error('1143: a law with no standing knot is not said to empty');
    for (const want of ['By formulas alone', '<b>triangular</b> is locked and no other start is; by its degrees a node <b>ends as a web</b>. <b>73 of its 77</b> cold laws are so, the rest in 2 other regions; so is 1 law of another class: <a href="/class/25"']) {
      if (!html.includes(want)) throw new Error(`1141: the class's page lacks ${want}: ${html.slice(html.indexOf('By formulas'), html.indexOf('By formulas') + 1500)}`);
    }
    for (const want of ['What makes it <span class=muted>of its 19 sets of terms, among the 397 that have a class', 'In every one: <b>induced_square_count costs</b>.', 'Oftener than chance: <b>wedge_count pays</b> in 9, 1.5 by chance.',
                        'Never seen to make it</b>: <b>degree_fourth_sum costs</b>, 7.3 by chance.', 'which chance alone may explain: edge_count pays.']) {
      if (!html.includes(want)) throw new Error(`1140: the class's page lacks ${want}: ${html.slice(html.indexOf('What makes'), html.indexOf('What makes') + 1500)}`);
    }
    const run = { runs: 577, told: 240, seeds: { empty: { empties: 5 }, given: { 'ends as a web': 4, empties: 1 } }, base: { empty: 'empties' }, weights: [{ term: 'degree_fourth_sum', value: 0.0113654, down: { same_to: 0.01117, other_at: 0.01116, to: { fcc: 'ends in pieces' }, again: { fcc: 'ends in pieces' }, same_again: true }, up: { same_to: 0.034, other_at: null } },
      { term: 'square_count', value: -7.28, down: { same_to: -7.4, other_at: -7.41, to: { fcc: 'ends in pieces', given: 'hits the cap' }, again: { fcc: 'ends in pieces' } }, up: { same_to: 0, other_at: null } }],
      temperature: { value: 0, up: { same_to: 0.006, other_at: 0.0075, to: { empty: 'ends in pieces' }, again: {} } }, locality: { value: 0.65, down: { same_to: 0, other_at: null, to: {} }, up: { same_to: 0.65, other_at: 0.98, to: { given: 'empties' } } },
      swap: { value: 0.29, down: { same_to: 0, other_at: null, to: {} }, up: { same_to: 0.97, other_at: null, to: {} } } };
    const both = SYS.limitsHtml(Object.assign({}, page.limits, { run, run_rule: 'run once' }), { of: 'its centre', startName: (s) => (s === 'given' ? 'random' : s) });
    for (const want of ['every start run at N=1,024 (577 runs, 240 more told by them)', 'on 5 seeds at N=1,024: random ends as a web 4, empties 1; every other start ends the same on all', 'title="the same to 0.01117, otherwise at 0.01116">0.01116</td><td title="the same on another seed">fcc ends in pieces <span class=muted title="">as worked out: fcc is taken apart by an add</span>',
                        '>no edge to 0.034</td>', 'title="1 of 2 the same on another seed">fcc ends in pieces; random hits the cap</td>', '<td>temperature</td><td>0</td><td></td><td></td><td title=', '<td>share of swaps</td><td>0.29</td>', '<td title="one seed">random empties</td>']) {
      if (!both.includes(want)) throw new Error(`1138: a class's limits as run lack ${want}: ${both}`);
    }
    const warm = SYS.limitsHtml({ n: 4096, weights: [], why: 'a finite temperature', run }, { of: 'this law' });
    if (!warm.includes('How far this law can go') || !warm.includes('<td>degree_fourth_sum</td>')) throw new Error(`1138: a warm law's limits are the ones run: ${warm}`);
    for (const lim of [{ n: 4096, weights: [], why: 'a finite temperature: a move that raises the energy is taken at a rate, so no face bounds the start' }, { n: 4096, weights: [] }, null]) {
      if (SYS.limitsHtml(lim, { of: 'this law' }) !== '') throw new Error(`a law of which no limit is known has no section that says so: ${SYS.limitsHtml(lim, { of: 'this law' })}`);
    }
    if (asked[2] !== '/api/focus/class?number=9') throw new Error(`the class is asked by its number: ${asked}`);
  } finally {
    SYS.getJson = held; sandbox.GSD_ACTIVE_PAGE = was; sandbox.location.pathname = where;
  }
});

const DEX_PROGRESS = { contract: 'gsd-dex-progress-1', folder: '/run/196/main/import', level: 4096, first: 4096, sizes: [4096, 16384, 65536], workers: 16, words: 'a larger size waits until it is pressed',
  dexes: [{ name: 'dex_195_x.zip', bundle: 'dex_195_x', in_folder: true, state: 'being checked', laws: 744, new: 744, shared: 12, checked: 0, compared: 312, share: 0.42, differ: 0, not_run: 316 },
          { name: 'dex_194_y.zip', bundle: 'dex_194_y', in_folder: false, state: 'checked', laws: 12, new: 0, shared: 12, checked: 12, compared: 12, share: 1, differ: 1, not_run: 0 },
          { name: 'odd.zip', bundle: 'odd', in_folder: true, state: 'not read', why: 'it is cut short' }],
  larger: [{ n: 16384, laws: 744, seeds: 17856, core_seconds: 277200, seconds: 17325, between_seconds: [10800, 27720] },
           { n: 65536, laws: 0, seeds: 0, core_seconds: 0, seconds: 0, between_seconds: [0, 0] }],
  check: { laws: 744, checked: 3, differ: ['d'.repeat(64)], matching: 310, ended: false, ended_utc: null, share: 0.2151, whole: { left_seconds: 7200, between_seconds: [4500, 11520], ends_utc: '2027-01-01T12:00:00Z' },
           now: { n: 1024, state: 'now', laws: 312, of: 744, left_seconds: 900, between_seconds: [780, 1050], ends_utc: '2027-01-01T10:15:00Z', late: null },
           next: { n: 4096, state: 'ahead', laws: 0, of: 744, left_seconds: 6300, between_seconds: [3938, 10080], ends_utc: '2027-01-01T12:00:00Z' }, quiet: null } };
checkAsync('1133: the Dex page opens on how far the check is, each dex of the folder on its own line, and a larger size waits for its press', async () => {
  const SYS = sandbox.GSD_SYSTEM, C = sandbox.GSD_CLASSES, held = [SYS.getJson, SYS.postJson], was = sandbox.GSD_ACTIVE_PAGE;
  const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8').split('<main id="gsdClasses"')[1].split('</main>')[0];
  if (shell.indexOf('id="dexProgressBox"') < 0 || shell.indexOf('id="dexProgressBox"') > shell.indexOf('id="classesBody"')) throw new Error('1133: the progress box is not the first of the Dex page');
  if (/how the dex is made/.test(shell) || !/dexProgressBox[\s\S]*?data-gsd-route="\/dex\/work"[^>]*>details</.test(shell)) throw new Error('1133: the box links to its details and nothing else names the work page');
  let answer = DEX_PROGRESS; const posted = [];
  SYS.getJson = async (url) => { if (url === '/api/focus/own-films') return null; if (url !== '/api/focus/dex-progress') throw new Error(`1133: the box asks ${url}`); return answer; };
  SYS.postJson = async (url, body) => { posted.push([url, body]); return { dex_level: { n: body.n, before: 4096, laws: 700, let_go: 0 } }; };
  const said = () => String(getElementById('dexProgress').innerHTML);
  try {
    sandbox.GSD_ACTIVE_PAGE = 'classes';
    await C.refreshProgress();
    for (const want of ['744 laws are being checked to N=4,096</b>: N=1,024 is running and <b>312 of 744</b> laws', 'width:21.5%', '21.5% of the work', '<b>310</b> match their record so far', '1 differ</b>',
                        'this size, N=1,024</td><td>15 min</td><td class=muted>13 min to 18 min', 'the next, N=4,096</td><td>1 h 45 min', 'all of it</td><td>2 h 00 min',
                        'data-dex-level="16384">check to N=16,384</button> about 4 h 49 min more (3 h 00 min to 7 h 42 min), 77 h of one worker, up to 744 laws', '/run/196/main/import',
                        '<b>744</b> laws, 744 new, 12 another dex holds too, 312 compared so far, 316 archived, not run', 'width:42.0%', 'all checked', '(taken out of the folder)', 'not read: it is cut short']) {
      if (!said().includes(want)) throw new Error(`1133: the box lacks ${want}: ${said().slice(0, 3000)}`);
    }
    if (said().includes('data-dex-level="65536"') || said().includes('data-dex-level="4096"')) throw new Error('1133: a size no law goes on to, or the size already asked, has no button');
    answer = Object.assign({}, DEX_PROGRESS, { level: 16384 });
    await C.press(16384);
    if (JSON.stringify(posted) !== JSON.stringify([['/api/focus', { do: 'dex_level', n: 16384 }]])) throw new Error(`1133: the press sent ${JSON.stringify(posted)}`);
    for (const want of ['the dex is checked on to N=16,384: 700 laws go on now', 'data-dex-level="4096">stop at N=4,096</button>']) if (!said().includes(want)) throw new Error(`1133: after a press the box lacks ${want}: ${said().slice(0, 3000)}`);
    answer = Object.assign({}, DEX_PROGRESS, { check: Object.assign({}, DEX_PROGRESS.check, { ended: true, ended_utc: '2026-12-22T10:00:00Z', now: null, next: null, whole: null, differ: [], matching: 744 }) });
    await C.refreshProgress();
    if (!/744 laws are checked to N=4,096<\/b>, done [^:]*\d\d:\d\d: <b>744<\/b> match their record, none differ/.test(said()) || said().includes('time left')) throw new Error(`1133: a check that has ended does not say so: ${said().slice(0, 900)}`);
    answer = Object.assign({}, DEX_PROGRESS, { check: null, dexes: [], larger: [] });
    await C.refreshProgress();
    if (!said().includes('put one in the watched folder')) throw new Error(`1133: an empty folder says where a dex goes: ${said().slice(0, 900)}`);
  } finally { [SYS.getJson, SYS.postJson] = held; sandbox.GSD_ACTIVE_PAGE = was; }
});

checkAsync('1145: the Dex page lists the even laws, plays the videos the folder made of them, and sets the share that makes them', async () => {
  const SYS = sandbox.GSD_SYSTEM, C = sandbox.GSD_CLASSES, held = [SYS.getJson, SYS.postJson], was = sandbox.GSD_ACTIVE_PAGE, law = 'b'.repeat(64);
  const film = (start, seed) => ({ attempt: `film-b-${start}-n64-s${seed}`, law, start, n: 64, seed, ends: 'lowest', cover: true });
  const answer = { contract: 'gsd-own-films-1', said: 'a law is even', share: 0.125, shares: [0, 0.125, 0.25, 0.5], at_once: 2, running: 1, queued: 4, made: 3, count: 1, refused: 0,
    laws: [{ law, n: 64, links: 4, starts: ['fcc', 'given', 'square'], settled: ['empty', 'fcc', 'given', 'square'], videos: 2, on_the_way: 2, name: 'C1 bbbb', films: [film('square', 0), film('given', 1)] }] };
  const posted = [], html = () => String(getElementById('dexEven').innerHTML);
  SYS.getJson = async (url) => { if (url !== '/api/focus/own-films') throw new Error(`1145: the box asks ${url}`); return answer; };
  SYS.postJson = async (url, body) => { posted.push([url, body]); return { own_films: Object.assign({}, answer, { share: body.share, let_go: 4 }) }; };
  try {
    sandbox.GSD_ACTIVE_PAGE = 'classes';
    await C.refreshEven(true);
    for (const want of ['data-even-share="0.125" aria-pressed="true">1 in 8<', '>off<', '3 made by themselves, 1 being made, 4 waiting', '<td>64</td><td>4</td>', '>3</td>', 'title="empty">1</td>', 'show 2</button>', '2 on the way']) {
      if (!html().includes(want)) throw new Error(`1145: the even laws lack ${want}: ${html().slice(0, 2500)}`);
    }
    if (html().includes('<video')) throw new Error('1145: the videos wait until they are asked for');
    C.openEven(`${law}:64`);
    if (!html().includes('hide 2</button>') || (html().match(/<video/g) || []).length !== 2 || !html().includes('film-b-given-n64-s1')) throw new Error(`1145: a press shows its videos: ${html().slice(0, 2500)}`);
    await C.pressEven(0);
    if (JSON.stringify(posted) !== JSON.stringify([['/api/focus', { do: 'own_films', share: 0 }]]) || !html().includes('data-even-share="0" aria-pressed="true">off<')) throw new Error(`1145: the share is not sent or not shown: ${JSON.stringify(posted)}`);
  } finally { [SYS.getJson, SYS.postJson] = held; sandbox.GSD_ACTIVE_PAGE = was; }
});

checkAsync('1133: a table of the Dex page is sorted by its column headers, once down, again up, and no row of buttons does it', async () => {
  const SYS = sandbox.GSD_SYSTEM, C = sandbox.GSD_CLASSES, held = SYS.getJson, was = sandbox.GSD_ACTIVE_PAGE, words = Object.fromEntries(C.ORDER.map(s => [s, 'dark']));
  const row = (number, laws, best, apart, empty) => ({ number, laws, best, apart, shared: [], terms: [{ term: `t${10 - number}`, laws: 1 }], words: { ...words, empty }, ends: {}, zero_temperature: 0 });
  const listed = { classes: [row(2, 5, 9, 0, 'kept'), row(10, 50, 3, 2, 'full'), row(3, 5, 40, 1, 'a line')], waiting: [], not_classed: 0, digest: 'sorted' };
  SYS.getJson = async (url) => (url.startsWith('/api/focus/classes') ? listed : DEX_PROGRESS);
  const order = () => [...String(getElementById('classesBody').innerHTML).matchAll(/>C(\d+)<\/a>/g)].map(m => +m[1]).join(' ');
  try {
    sandbox.GSD_ACTIVE_PAGE = 'classes';
    await C.refresh();
    if (order() !== '10 2 3') throw new Error(`1133: the list opens on the largest class: ${order()}`);
    if (sandbox.GSD_SYSTEM.endWord('full') !== 'hit d32 cap' || sandbox.GSD_SYSTEM.endWord('dark') !== 'dark' || sandbox.GSD_SYSTEM.endWord(null) !== 'unread') throw new Error('1133: a run that hit the cap of degree 32 is said to be full');
    for (const [key, want] of [['laws', '2 3 10'], ['number', '2 3 10'], ['number', '10 3 2'], ['best', '3 2 10'], ['best', '10 2 3'], ['apart', '10 3 2'], ['empty', '3 10 2'], ['terms', '10 3 2'], ['laws', '10 2 3']]) {
      C.sortBy('classes', key); C.render();
      if (order() !== want) throw new Error(`1133: sorted by ${key} the list reads ${order()} and not ${want}`);
    }
    const html = String(getElementById('classesBody').innerHTML);
    if (!/<b>hit d32 cap<\/b>/.test(html) || /<b>full<\/b>/.test(html) || !C.matches(listed.classes[1], 'empty: hit d32') || !C.matches(listed.classes[1], 'empty: full')) throw new Error(`1133: the cap is not named on the list: ${html.slice(0, 1500)}`);
    if (/sort by/.test(html) || (html.match(/data-cls-sort="classes:/g) || []).length !== 13 || (html.match(/aria-sort="descending"/g) || []).length !== 1) throw new Error(`1133: every header sorts and one says how: ${html.slice(0, 1500)}`);
  } finally { SYS.getJson = held; sandbox.GSD_ACTIVE_PAGE = was; }
});

checkAsync('the Custom page opens a law as it is, sends what was changed, and shows each run with its film', async () => {
  const SYS = sandbox.GSD_SYSTEM, C = sandbox.GSD_CUSTOM, held = [SYS.getJson, SYS.postJson], was = sandbox.GSD_ACTIVE_PAGE, posted = [], asked = [];
  const base = 'a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe', made = 'f'.repeat(64), weight = (c0) => ({ c0, scale: 'one' });
  const spec = { dsl_version: 1, init: 'empty', terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: weight(5) }, { op: 'induced_square_count', params: {}, coeff: weight(-6) }],
    dynamics: { kind: 'equilibrium', beta: 4, move_mix: { add: 0.425, delete: 0.425, swap: 0.15 }, sweeps: 250 } };
  let laws = [];
  const answer = () => ({ base: { law: base, spec }, operators: [{ op: 'degree_anchor', cost: 1, params: { k: [1, 64] } }, { op: 'induced_square_count', cost: 3, params: {} }, { op: 'wedge_count', cost: 1, params: {} }],
    scales: ['one', 'log_N', 'power'], limits: { c0: 1000, power: [-2, 2], beta: 100 }, sizes: [64, 256, 1024, 4096], first: [64, 256], starts: { empty: 'empty', given: 'random', square: 'square' }, focus: true, laws,
    file: 'gsd-hand-fed-1', join: { n: 1024, said: 'set against the dex' } });
  SYS.getJson = async (url) => { asked.push(url); if (url.startsWith('/api/focus/craft?find=')) return { found: url.endsWith('babe') ? [base] : url.endsWith('two') ? [base, made] : [] }; return url.startsWith('/api/focus/craft-check') ? { problems: [], law: made, here: false, floor: -20 } : answer(); };
  SYS.postJson = async (url, body) => { posted.push([url, body]); return { crafted: { said: '6 runs queued' } }; };
  const said = (id) => String(getElementById(id).innerHTML), needs = (id, wants) => wants.forEach((want) => { if (!said(id).includes(want)) throw new Error(`#${id} lacks ${want}: ${said(id).slice(0, 2500)}`); });
  try {
    sandbox.GSD_ACTIVE_PAGE = 'custom';
    await C.refresh();
    needs('customFrom', ['as it was']);
    needs('customTerms', ['data-part="term:degree_anchor" role="slider" tabindex="0" aria-label="4 links a dot" aria-valuetext="5"', 'data-part="term:induced_square_count" role="slider" tabindex="0" aria-label="Clean squares" aria-valuetext="-6"', 'data-part="term:wedge_count" role="slider" tabindex="0" aria-label="Corners" aria-valuetext="off"', 'data-badge-heat="0.25"', 'data-badge-moves="add:0.4250 swap:0.1500 delete:0.4250"', '>a283~d3182851~babe<']);
    needs('customLaws', ['no hand-crafted law in this folder yet']);
    C.draft().terms[1].coeff.c0 = -14;
    C.render();
    needs('customTerms', ['aria-label="Clean squares" aria-valuetext="-14"']);
    const timed = sandbox.setTimeout;
    let checked;
    sandbox.setTimeout = (fn) => { checked = fn(); return 0; };
    C.look();
    sandbox.setTimeout = timed;
    await checked;
    needs('customCheck', ['new to this folder', 'no graph goes below -20 a node']);
    needs('customTerms', ['>ffff~ffffffff~ffff<']);
    needs('customRunBox', ['6 runs, before the fleet', 'data-cst-size="64" checked', 'data-cst-start="square" checked']);
    if (/id=customRun[^>]* disabled/.test(said('customRunBox'))) throw new Error('a law that is one cannot be run');
    laws = [{ law: made, from: base, changed: ['induced_square_count -6 to -14'], note: 'space?', made_utc: '2026-12-23T17:00:00Z', films: true, going: true, runs: [
      { n: 64, start: 'square', seed: 0, status: 'done', film: { attempt: 'film-1', status: 'done', file: 'C0_ffff.mp4', end_said: 'its lowest energy', cover: true } },
      { n: 64, start: 'given', seed: 0, status: 'leased', film: null }, { n: 64, start: 'empty', seed: 0, status: 'done', film: { attempt: 'film-2', status: 'removed' } }] }];
    await C.run();
    const [[url, body]] = posted;
    if (url !== '/api/focus' || body.do !== 'craft' || body.from !== base || body.spec.terms[1].coeff.c0 !== -14 || body.sizes.join() !== '64,256' || body.films !== true || posted.length !== 1) throw new Error(`the press sent ${JSON.stringify(posted)}`);
    needs('customRunBox', ['6 runs queued']);
    needs('customLaws', ['induced_square_count -6 to -14', 'space?', 'its lowest energy', 'download="C0_ffff.mp4"', 'random, N=64, seed 0', 'running now', 'its video was deleted from the video folder', 'data-cst-stop=', `data-cst-save="${made}"`, 'run it from every start at N=1,024 and it is compared']);
    laws[0].judged = { n: 1024, name: 'keeps square', like: null, new: true, listed: false, file: 'hand_crafted_ffff.json' };
    await C.refresh();
    needs('customLaws', ['at N=1,024 it keeps square: no law of the dex does', 'import/hand_crafted_ffff.json']);
    Object.assign(laws[0].judged, { like: base, new: false, file: null });
    await C.refresh();
    needs('customLaws', ['it keeps square as <a']);
    asked.length = 0;
    await C.search('babe', false);
    needs('customFound', [`data-cst-law="${base}"`]);
    await C.search('zzz', true);
    needs('customFound', ['no law of this folder has zzz in its name']);
    await C.search('two', true);
    if ((said('customFound').match(/data-cst-law=/g) || []).length !== 2) throw new Error(`two laws are both offered: ${said('customFound')}`);
    if (asked.some((one) => one.includes('law=babe'))) throw new Error('the box opens a law by its whole hash');
    const other = { dsl_version: 1, init: 'empty', terms: [{ op: 'wedge_count', params: {}, coeff: weight(3) }], dynamics: spec.dynamics };
    C.upload(JSON.stringify(C.saved([{ law: made, label: 'ffff', note: 'mine', spec: other }])), 'one.json');
    if (JSON.stringify(C.draft().terms) !== JSON.stringify([{ op: 'wedge_count', params: {}, coeff: { scale: 'one', c0: 3 } }])) throw new Error(`a saved law is opened again: ${JSON.stringify(C.draft())}`);
    needs('customRunBox', ['value="mine"']);
    C.upload(JSON.stringify({ capsule_contract: 'gsd-specimen-capsule-1', candidate: { candidate_id: base, spec } }), 'page.json');
    if (C.draft().terms.length !== 2) throw new Error('what a law\u2019s page saves is opened too');
    C.upload(JSON.stringify({ laws: [{ label: 'a', spec }, { label: 'b', spec: other }] }), 'two.json');
    needs('customFound', ['two.json holds 2 laws', 'data-cst-row="1">b<']);
    C.upload('{"terms": 1}', 'no.json');
    needs('customFound', ['no.json holds no law']);
    C.upload('{', 'cut.json');
    needs('customFound', ['cut.json is not JSON']);
  } finally { [SYS.getJson, SYS.postJson] = held; sandbox.GSD_ACTIVE_PAGE = was; }
});

const ENGINES_HERE = [['python', 'Python', true, null, true], ['rust', 'Rust', true, null, true], ['c', 'C', true, null, true], ['base_asm', 'Base assembly', true, null, true], ['vector', 'Vector', true, null, false]]
  .map(([engine, shown, main, covers, available]) => ({ engine, shown, main, covers, available, written_in: shown, fingerprint: available ? `${engine}:1` : null, needs: engine === 'vector' ? ['avx512f'] : [], draws: engine === 'base_asm' || engine === 'python' ? ['mt19937', 'philox4x32-10'] : ['mt19937'], reference: engine === 'python', default: engine === 'rust', runs_here: available, slow_from: engine === 'python' ? 4096 : null }));
const ENGINES_COST = { seeds_core_seconds: 100, by_engine: { python: 4000, rust: 100, c: 90, base_asm: 65, vector: 55 } };
const engineRan = (engine, shown, each, times_rust, more = {}) => ({ engine, shown, runs: 8, seconds: each * 8, each, times_rust, same: 8, apart: [], outside: 0, stopped: 0, errors: [], peak_bytes: 9 * 1048576, sizes: { 64: { runs: 8, seconds: each * 8, each, times_rust } }, ...more });
checkAsync('the Engines page says what a bench costs before its press, races only what this host runs, and sets each engine against Rust', async () => {
  const SYS = sandbox.GSD_SYSTEM, E = sandbox.GSD_ENGINES, held = [SYS.getJson, SYS.postJson], was = sandbox.GSD_ACTIVE_PAGE, posted = [], drawn = {}, ask = getElementById('enginesAsk'), found = ask.querySelector;
  ask.querySelector = (selector) => (drawn[selector] = drawn[selector] || {});
  const base = { sizes: [64, 256, 1024, 4096, 16384], first: 4096, engines: ENGINES_HERE, workers: 16, classes: 78, of_classes: 78, stand_ins: 2, without: [145, 230], starts: 8, skipping: { said: 'they go on with a run', lead: 'each a program of its own', engines: [], asked: null }, lead: 'all five make the same run', random_source: { source: 'mt19937', said: 'where the numbers come from', sources: { mt19937: 'the Mersenne Twister', 'philox4x32-10': 'a counter' } }, costs: { 64: ENGINES_COST, 256: ENGINES_COST, 1024: ENGINES_COST, 4096: ENGINES_COST, 16384: ENGINES_COST }, bench: null, kept: [] };
  let answer = base;
  SYS.getJson = async (url) => { if (url !== '/api/focus/engines') throw new Error(`the page asks ${url}`); return answer; };
  SYS.postJson = async (url, body) => { posted.push([url, body]); return { bench: { number: 3, sizes: body.sizes, laws: 78, let_go: 12 } }; };
  const said = (id) => String(getElementById(id).innerHTML), needs = (id, wants) => wants.forEach((want) => { if (!said(id).includes(want)) throw new Error(`#${id} lacks ${want}: ${said(id).slice(0, 2500)}`); });
  try {
    sandbox.GSD_ACTIVE_PAGE = 'engines';
    await E.refresh();
    needs('enginesAsk', ['The central laws of <b>all 78 classes</b> that run here (for 2 of them the best other law', 'one new seed each at N=4,096, from 8 starts: 624 runs for the dex', 'About <b>5 min</b> on 16 workers', '92% of it Python', 'data-engine="vector" disabled', 'data-engine="python" checked', 'this processor lacks avx512f', 'Left out: ', '>C145</a>', 'value="4096" selected']);
    if (!/data-engine="base_asm" checked/.test(said('enginesAsk'))) throw new Error('the base assembly engine races as the others do');
    const one = drawn['#engineSize'], two = drawn['#engineSecond'];
    one.value = '16384'; one.onchange();
    needs('enginesAsk', ['value="16384" selected', 'one new seed each at N=16,384', 'Python is left out above N=4,096']);
    if (/data-engine="python" checked/.test(said('enginesAsk'))) throw new Error('Python is ticked above N=4,096 unasked');
    one.value = '4096'; one.onchange(); two.value = '256'; two.onchange();
    needs('enginesAsk', ['one new seed each at N=256 and N=4,096, from 8 starts: 1,248 runs', 'About <b>9 min</b>', 'data-engine="python" checked']);
    needs('enginesResult', ['no bench has run in this folder yet']);
    needs('enginesHere', ['all five make the same run', 'the reference', 'runs the fleet', 'every term', 'this processor lacks avx512f', '>philox4x32-10</span>', 'draws from <b>mt19937</b>: the Mersenne Twister']);
    needs('enginesSkipping', ['No study of this folder asks for them']);
    const skipping = { said: 'they go on with a run', lead: 'each a program of its own', engines: [{ engine: 'gsd-quiet-moves', shown: 'Quiet', written_in: 'C', best: 'checking', weak: 'being fast', exactly: 'its 13 terms', does: 'it holds every chance', laws: 'laws of its 13 terms', largest: 4096, lacks: [], available: true, fingerprint: 'q+1' }, { engine: 'gsd-babe-draws', shown: 'Sampler', written_in: 'C with AVX-512', best: 'large graphs', weak: 'small ones', exactly: 'induced squares at -6', does: 'it picks its moves by what each costs', laws: 'a283415b (babe)', largest: 16777216, lacks: ['bmi2'], available: false, fingerprint: 'd+1' }] };
    answer = { ...base, skipping: { ...skipping, asked: { setting: 'gsd-quiet-phase-3', from_sweep: 1000, said: 'how' } } };
    await E.refresh();
    needs('enginesSkipping', ['each a program of its own', '<b>Sampler</b></td><td>C with AVX-512</td><td>large graphs</td><td>small ones</td>', '<td title="induced squares at -6">a283415b (babe)</td>', 'it picks its moves by what each costs', '16,777,216', 'this processor lacks bmi2', 'lets them take over (<b>gsd-quiet-phase-3</b>), from sweep 1,000 on at the soonest']);
    if (said('enginesHere').includes('Sampler')) throw new Error('an engine whose runs are others stands among those whose runs are the same to the bit');
    answer = { ...base, skipping: { ...skipping, asked: { setting: 'gsd-quiet-phase-4', from_sweep: 0, said: 'how' } } };
    await E.refresh();
    needs('enginesSkipping', ['from the first move on at the soonest']);
    answer = base;
    await E.begin();
    if (JSON.stringify(posted) !== JSON.stringify([['/api/focus', { do: 'engine_bench', sizes: [256, 4096], engines: ['python', 'rust', 'c', 'base_asm'] }]])) throw new Error(`the press sent ${JSON.stringify(posted)}`);
    needs('enginesAsk', ['bench 3 has begun: 78 laws, their runs go before everything else']);
    const law = 'e'.repeat(64);
    answer = { ...base, kept: [{ number: 3, sizes: [64], asked_utc: '2026-12-22T22:00:00Z', engines: [], stopped_utc: null }], bench: { number: 3, sizes: [64], going: true, stopped_utc: null, without: [145], share: 0.25, left_seconds: 600, runs: { done: 8, of: 32 }, running: [{ law, n: 64, start: 'empty' }],
      seeds: { made: 8, read: 7, failed: 0, probes_each: 0.4 }, laws: [{ class: 7, law, centre: false, seed: 3, done: 8, asked: 8, seconds: { python: 8, rust: 0.8, c: 0.9 }, same: false }],
      engines: [engineRan('python', 'Python', 1, 0.02), engineRan('rust', 'Rust', 0.1, 1), engineRan('c', 'C', 0.05, 2, { same: 7, apart: [{ law, n: 64, start: 'fcc' }] }), engineRan('asm', 'Assembly, the first five terms (to 1144)', null, null, { runs: 0, seconds: 0, outside: 8, sizes: {} })] } };
    await E.refresh();
    needs('enginesAsk', ['<b>8 of 32</b> runs done. About 10 min left', 'width:25.0%', 'id=engineStop']);
    needs('enginesResult', ['<b>2.00×</b>', '<b>1/50</b>', '1 of 8 differ</b>', 'all 8</span>', '0.45 s', '<b>8</b> new runs made', '<b>7</b> read by the probes', 'not its centre', 'no run (8 outside its terms)', '>C7</a>', '<b class=bad>no</b>']);
    const order = [...said('enginesResult').matchAll(/data-key="e(\w+)"/g)].map((m) => m[1]).join(' ');
    if (order !== 'c rust python') throw new Error(`the fastest engine is not first: ${order}`);
    await E.end();
    if (JSON.stringify(posted[1]) !== JSON.stringify(['/api/focus', { do: 'engine_bench_stop' }])) throw new Error(`the stop sent ${JSON.stringify(posted[1])}`);
    SYS.postJson = async () => { throw new Error('a bench is under way: stop it, or wait until it ends'); };
    await E.begin();
    needs('enginesAsk', ['a bench is under way: stop it, or wait until it ends']);
  } finally { ask.querySelector = found; [SYS.getJson, SYS.postJson] = held; sandbox.GSD_ACTIVE_PAGE = was; }
});

checkAsync('1008 and 1049: Home draws neither the start table nor the fleet’s last hour', async () => {
  const app = sandbox.GSD_APP;
  if ('refreshStarts' in app || 'renderStarts' in app) throw new Error('the start table is still drawn');
  if ('refreshFleetOrder' in app || app.LIVE_HOSTS.includes('fleetOrder')) throw new Error('the fleet’s last hour is still drawn');
  const html = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
  if (/fleet-order|The fleet's last hour/.test(html)) throw new Error('the page still names the fleet’s last hour');
});

check('1027: the Top 100 reads the blind draw\u2019s own rows, so the dex\u2019s laws cannot crowd it out, and its box starts unticked on a line of its own', () => {
  const app = sandbox.GSD_APP, was = app.campaign, held = app.landscape;
  const law = (id, group, score, cid) => ({ candidate_id: id.padEnd(64, '0'), campaign_id: cid, group, law_score: { score } });
  try {
    if (app.topClassedOut) throw new Error('1027: the box to leave out classed laws starts unticked');
    const html = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
    const head = (html.match(/<h2>Top 100[\s\S]*?<\/h2>/) || [''])[0];
    if (head.includes('topClassedOut') || !/<\/h2><label class="top-classed"[^>]*><input type="checkbox" id="topClassedOut">/.test(html)) {
      throw new Error(`1027: the box sits on its own line under the Top 100's title, unticked: ${head}`);
    }
    app.campaign = 'study';
    const crowd = Array.from({ length: 100 }, (_, i) => law(`d${i}`, 'N', 50, '7'));
    app.landscape = { campaign_id: 'study', top_candidates: crowd, blind_top_candidates: [law('a', 'A', 0, '1'), law('b', 'A', 2, '2')],
                      counts: { measured_candidates: 102 }, blind_counts: { measured_candidates: 2 } };
    const top = app.wholeTop().map((p) => p.candidate_id[0]).join('');
    if (top !== 'ba') throw new Error(`1027: the dex's hundred laws crowd the blind draw out of its Top 100: ${top}`);
  } finally {
    app.landscape = held;
    app.campaign = was;
  }
});

check('1006: a law the dex has classed leaves the Top 100, and the blind map leaves the other groups aside', () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, was = app.campaign, held = app.landscape, before = sys.classOf;
  const law = (id, group, score) => ({ candidate_id: id.padEnd(64, '0'), campaign_id: '1', group, law_score: { score } });
  try {
    sys.classOf = (id) => (String(id)[0] === 'b' ? 7 : null);
    app.campaign = 'study';
    app.landscape = { campaign_id: 'study', top_candidates: [law('a', 'A', 3), law('b', 'A', 9), law('c', 'N', 5)],
                      counts: { measured_candidates: 3 }, blind_counts: { measured_candidates: 2 } };
    const top = () => app.wholeTop().map((p) => p.candidate_id[0]).join('');
    app.chooseTopClassed(true);
    if (top() !== 'a') throw new Error(`the blind map with classed laws aside kept ${top()}`);
    if (app.landChainCounts().measured_candidates !== 2) throw new Error('the map\u2019s counts are not the blind batches\u2019');
    app.landscape.blind_batches = ['1'];
    const unmarked = (c) => ({ candidate_id: 'z'.padEnd(64, '0'), campaign_id: c, group: '' });
    if (!app.blindScope(unmarked('1')) || app.blindScope(unmarked('6'))) {
      throw new Error('a law with no group is placed by its campaign among the blind batches or not');
    }
    app.studyNowData = { campaigns: [{ campaign_id: '1', design_kind: 'blind', study_batch: true }, { campaign_id: '6', group: 'N' }] };
    const fact = (c) => app.factPoint([c, 'f'.padEnd(64, '0'), [64], 'under way', null, 64, null, 0, 64], new Map());
    if (fact('1').group !== 'A' || fact('6').group !== 'N' || fact('9').group !== '') {
      throw new Error(`a law not on the map yet carries its campaign's group letter: ${JSON.stringify([fact('1').group, fact('6').group, fact('9').group])}`);
    }
    if (!app.blindScope(fact('1')) || app.blindScope(fact('6'))) throw new Error('the blind map keeps the fleet ladder\u2019s blind laws alone');
    app.studyNowData = null;
    if ('chooseFilter' in app || 'homeFilter' in app) throw new Error('1008: Which laws left Home, and with it the ticks that brought these laws back');
    app.chooseTopClassed(false);
    if (top() !== 'ba') throw new Error(`1011: unticked, the Top 100 keeps the blind draw's classed laws too: ${top()}`);
    app.paintBlindScope();
    if (!/the blind draw/.test(getElementById('ladderScope').textContent || '')) {
      throw new Error('1011: the fleet ladder does not say it reads the blind draw');
    }
    app.studyNowData = { campaigns: [{ campaign_id: '1', design_kind: 'listed', group: 'A' }, { campaign_id: '4', design_kind: 'seed', group: 'A' }] };
    app.paintBlindScope();
    const listed = getElementById('ladderScope').textContent;
    app.studyNowData = null;
    app.paintBlindScope();
    if (listed !== 'the dex and the listed laws' || getElementById('ladderScope').textContent !== 'the blind draw') throw new Error(`1094: a study that draws no law blind says what Home reads: ${listed}`);
    const said = getElementById('topScope').textContent;
    app.chooseTopClassed(true);
    if (top() !== 'a' || getElementById('topScope').textContent !== said) {
      throw new Error('1027: ticked, the classed laws leave the Top 100 and no word of its title changes');
    }
    app.chooseTopClassed(false);
  } finally {
    sys.classOf = before;
    app.landscape = held;
    app.campaign = was;
  }
});

checkAsync('the Explorer draws every batch when the home view is All batches (it stopped silently before 779)', async () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, originalGet = sys.getJson;
  const node = (id, c) => ({ candidate_id: id.padEnd(64, '0'), campaign_id: c, state: 'STOPPED', law: 'H = 1.0 * edges',
    terms: [], created_utc: '2026-11-14T10:00:00Z', rungs: [64] });
  const maps = { 1: [node('a', '1'), node('b', '1')], 2: [node('c', '2')] };
  const before = sys.campaignRows;
  try {
    sys.campaignRows = [{ campaign_id: '1', status: 'active' }, { campaign_id: '2', status: 'active' }];
    sys.getJson = (path) => {
      const m = /\/api\/overview\/([^?]+)\?exploration=1/.exec(path);
      if (/\/api\/campaigns$/.test(path)) return Promise.resolve(sys.campaignRows);
      if (/\/api\/landscape\/study\?meta=1/.test(path)) return Promise.resolve({ batches: ['1', '2'] });
      if (!m) return Promise.resolve({});
      return Promise.resolve({ dashboard_response: {}, exploration_map: { nodes: maps[m[1]] || [], filter_options: {} } });
    };
    const settle = async () => { for (let i = 0; i < 60; i += 1) await new Promise((r) => setImmediate(r)); };
    await settle();
    sys.switchCampaign('study');
    await settle();
    if (app.campaign !== 'study') throw new Error(`the harness left the home view on campaign ${app.campaign}`);
    sys.campaignRows = [{ campaign_id: '1', status: 'active' }, { campaign_id: '2', status: 'active' }];
    app.paintCampaignScope();
    for (const id of ['explorerState', 'explorerCoupling', 'explorerScaling', 'explorerCoeffScale', 'explorerMinN']) {
      const select = getElementById(id);
      if (!select.options) select.options = [];
    }
    if (!/all campaigns/.test(getElementById('explorerScopeOne').textContent)) {
      throw new Error(`the scope reads "${getElementById('explorerScopeOne').textContent}" where every batch is shown`);
    }
    await app.loadExplorer(true);
    if (app.explorerRows.length !== 3) throw new Error(`${app.explorerRows.length} rows loaded from two batches of 2 and 1; status: ${getElementById('explorerStatus').textContent}`);
    if (!/3 candidates loaded/.test(getElementById('explorerStatus').textContent)) {
      throw new Error(`the explorer did not finish: ${getElementById('explorerStatus').textContent}`);
    }
  } finally {
    sys.getJson = originalGet;
    sys.campaignRows = before;
  }
});

checkAsync('the System page sets the worker count and hands it back to the ramp', async () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, originalPost = sys.postJson;
  const sent = [];
  try {
    app.renderWorkerCount({ fleet_workers: { target: null, most: 16, active_slots: 6, reading: '6 executor slot(s) running; the ramp chooses how many, up to 16' } });
    const drawn = getElementById('workerCount').innerHTML;
    if (!/id=workerCountInput[^>]*max="16"[^>]*value="6"/.test(drawn)) throw new Error(`the count box does not show 6 of 16: ${drawn}`);
    if (!/id=workerCountAuto disabled/.test(drawn)) throw new Error('the ramp button is live while the ramp already decides');
    sys.postJson = (path, body) => { sent.push([path, body]); return Promise.resolve(body.workers == null
      ? { ok: true, target: null, most: 16, active_slots: 4, reading: 'the ramp chooses' }
      : { ok: true, target: body.workers, most: 16, active_slots: body.workers, reading: `${body.workers} asked for` }); };
    await app.setWorkerCount(4);
    if (JSON.stringify(sent[0]) !== JSON.stringify(['/api/campaigns/manage', { action: 'fleet_workers', workers: 4 }])) {
      throw new Error(`the page sent ${JSON.stringify(sent[0])}`);
    }
    const asked = getElementById('workerCount').innerHTML;
    if (!/value="4"/.test(asked) || !/you asked for 4/.test(asked) || /id=workerCountAuto disabled/.test(asked)) {
      throw new Error(`after asking for 4 the panel reads: ${asked}`);
    }
    await app.setWorkerCount(null);
    if (sent[1][1].workers !== null) throw new Error(`the ramp button sent ${JSON.stringify(sent[1][1])}`);
    if (!/the ramp decides again/.test(getElementById('workerCount').innerHTML)) throw new Error('handing back to the ramp is not said');
    sys.postJson = () => Promise.reject(new Error('POST /api/campaigns/manage → HTTP 400: choose between 1 and 16 workers'));
    await app.setWorkerCount(40);
    if (!/choose between 1 and 16 workers/.test(getElementById('workerCount').innerHTML)) throw new Error('a refused count is not said');
  } finally {
    sys.postJson = originalPost;
  }
});

check('1035: the System page draws the dashboard\'s capacity from its rows', () => {
  const host = getElementById('dashboardCapacity');
  sandbox.GSD_APP.renderCapacity(host, {
    contract: 'gsd-capacity-1',
    slots: { dashboard: { limit: 4, in_use: 4, waiting: 2, refused: 17, oldest_seconds: 12.5,
                          holders: [{ route: '/api/campaigns/overview', held_seconds: 12.5 }, { route: 'overview rebuild, campaign 3', held_seconds: 0.8 }] },
             control: { limit: 2, in_use: 0, refused: 0 } },
    request_threads: { limit: 16, busy: 9 }, event_streams: { limit: 8, open: 1 },
    answers: { entries: 5, limit: 64, being_computed: 1 }, refreshing: { overviews: ['3'], landscapes: [], heavy: [] },
    web: { connections: { limit: 64, busy: 6 } } });
  const drawn = host.innerHTML;
  for (const want of ['database slots for viewers', 'class="bad" style="text-align:right;font-variant-numeric:tabular-nums">4 of 4',
                      '2 waiting · 17 refused since the start · the oldest held 12.5 s', 'database slots for the operator&#39;s actions',
                      '9 of 16', 'event streams', '1 of 8', 'web connections', '<code>/api/campaigns/overview</code> 12.5 s',
                      'shared answers 5 of 64, 1 being computed', 'rebuilding overviews: 3']) {
    if (!drawn.includes(want)) throw new Error(`the capacity panel does not say "${want}": ${drawn}`);
  }
  sandbox.GSD_APP.renderCapacity(host, { error: 'the API did not answer' });
  if (!/the API did not answer/.test(host.innerHTML)) throw new Error(`an unanswered reading reads: ${host.innerHTML}`);
});

check('1037: a room of campaigns rebuilding is counted, not listed', () => {
  const host = getElementById('dashboardCapacity');
  const ids = Array.from({ length: 366 }, (_, i) => String(i + 1));
  sandbox.GSD_APP.renderCapacity(host, {
    contract: 'gsd-capacity-1',
    slots: { dashboard: { limit: 4, in_use: 3, waiting: 0, refused: 0, holders: [] }, control: { limit: 2, in_use: 0, refused: 0 } },
    event_streams: { limit: 8, open: 1 }, answers: { entries: 0, limit: 64 },
    refreshing: { overviews: ids, landscapes: ['351'], heavy: [] } });
  const drawn = host.innerHTML;
  for (const want of ['366 overviews (1, 2, 3, 4, 5, 6, …)', 'landscapes: 351']) {
    if (!drawn.includes(want)) throw new Error(`the capacity panel does not say "${want}": ${drawn}`);
  }
  if (drawn.includes('366, ') || drawn.includes(', 200,')) throw new Error(`the panel lists every campaign: ${drawn}`);
});

check('1036: the capacity panel draws the dashboard\'s connections and its snapshots', () => {
  const host = getElementById('dashboardCapacity');
  sandbox.GSD_APP.renderCapacity(host, {
    contract: 'gsd-capacity-1',
    slots: { dashboard: { limit: 4, in_use: 1, waiting: 0, refused: 0, holders: [] }, control: { limit: 2, in_use: 0, refused: 0 } },
    pool: { open: true, limit: 12, connections: 5, idle: 3, waiting: 0, refused: 2 },
    request_threads: { limit: 16, busy: 2 }, event_streams: { limit: 8, open: 1 }, answers: { entries: 0, limit: 64 },
    refreshing: {}, snapshots: { overview: { kept: 5, slowest_ms: 1210.5, failing: [] },
                                  'reports status': { kept: 1, slowest_ms: 31.2, failing: ['fleet'] } } });
  const drawn = host.innerHTML;
  for (const want of ['database connections', '2 of 12', '5 open · 0 waiting · 2 refused since the start',
                      'snapshots: overview 5 kept, slowest 1210.5 ms', 'reports status 1 kept, slowest 31.2 ms, failing: fleet']) {
    if (!drawn.includes(want)) throw new Error(`the capacity panel does not say "${want}": ${drawn}`);
  }
});

const FOCUS_PAGE = {
  contract: 'gsd-map-page-1', studies: [{ study: '174', campaigns: 11 }],
  push: { contract: 'gsd-push-list-1', now: { law: 'e1'.repeat(32), campaign: '1', label: 'S174C1G100' },
          pushed: [{ law: 'e1'.repeat(32), of: '1', label: 'S174C1G100', by: 'the operator', to: 4194304, ceiling: 4194304, since: '2026-11-20T07:00:00Z' },
                   { law: 'e2'.repeat(32), of: '1', label: 'S174C1G7', by: 'class Kff5c0f: its central law, to the N limit', ceiling: 1048576, since: '2026-11-20T07:10:00Z' }],
          done: [{ law: 'e3'.repeat(32), of: '8', label: 'S174C8G2', by: 'a lucky hit: random reads 1.621 at N=4,096', at_n: 65536, rule: 'ceiling', action: 'settled', ended_utc: '2026-11-20T08:26:02Z' }] },
  workload: { shares: { A: 0.5, N: 0.25, D: 0.25 }, split: 'A=2,D=1,N=1' },
  focus: {
    study: '174', stopped: false, campaigns: { N: '12', S: '13', D: '14' },
    doing: 'in focus: S174C1G6940, halving its boundaries; the N-push on S174C1G100',
    settings: { radii: [[1e-9, 4], [0.001, 4], [0.1, 8], [0.2, 8]], confirm_radius: 0.1, confirm_share: 0.667,
                contenders: 5, outward_most: 0.8, inside_share: 0.5 },
    next_settings: null,
    current: { law: 'b4d17dcdb3'.padEnd(64, '0'), label: 'C1-G6940', score: 19, kind: 'ring', stage: 'boundaries',
               radii: { '1e-09': { laws: 4, alike: 1, other: 3, waiting: 0 }, '0.1': { laws: 8, alike: 7, other: 1, waiting: 0 },
                        '0.2': { laws: 8, alike: 5, other: 2, waiting: 1 } },
               seeds: { own: { 0: 'ring', 1: 'ring', 2: 'ring' }, more: { 3: 'ring', 4: 'ring', 5: 'ring' }, reproduced: true, other: [], of: 6,
                        compared_at: { 0: 16384, 1: 16384, 2: 4096 } },
               needs: [{ what: 'its kind', done: true, said: 'ring at N=16,384, read in its seeds\u2019 campaign' },
                       { what: 'its depth', done: false, said: 'the depth worker has read it to N=4,096; it must reach N=16,384' }],
               sensitivity: { on: 'its exact parameters', words: 'its 6 seeds, each read alone, agree, and 3 of 4 moves of 0.001 or less read another kind' },
               alike_to: 0.1, depth: { deepest: 65536, holds_to: 65536, invalidated_at: null },
               boundaries: { ['ab'.repeat(32)]: { between: [0.25, 0.3125], kinds: ['ring', 'full'], why: null } } },
    contenders: { ['b4'.repeat(32)]: { label: 'C1-G6940', deepest: 262144, holds_to: 262144, invalidated_at: null, kinds: { 16384: 'ring', 262144: 'ring' } } },
    regions: [{ number: 1, name: 'GG#1', kind: 'ring', labels: ['C2-G64'], members: 41, alike_to: 0.4, boundaries: [],
                ranges: { 'coupling degree_cube_sum': [1.1, 1.3], beta: [0.18, 0.2], 'zero temperature': [0, 0] } }],
    touching: [],
    queue: [{ law: 'b4d17dcdb3'.padEnd(64, '0'), label: 'C1-G6940', score: 19, status: 'in focus' },
            { law: 'cd'.repeat(32), label: 'C2-G64', score: 19, status: 'mapped', region: 'GG#1' },
            { law: 'ef'.repeat(32), label: 'C6-G1015', score: 19, status: 'waiting' },
            { law: '12'.repeat(32), label: 'C8-G33', score: 19, status: 'skipped' }],
    done: [{ law: 'cd'.repeat(32), label: 'C2-G64', stage: 'mapped', region: 'GG#1', why: 'every neighbour to radius 0.4 reads its kind', sensitivity: { on: 'robust' } }],
    lists: { focus: [{ law: 'ef'.repeat(32), label: 'C6-G1015', score: 19, type: 'grown ring', identified_from: 64 },
                     { law: '56'.repeat(32), campaign: '15', label: 'S176C15G3', score: 38, type: null, identified_from: null, standing: 'bundle',
                       origin: { code: 'S174C2G3187', score: 38, study: '174', bundle: 'study_174_2026-11-25T13-04-19Z' } },
                     { law: '34'.repeat(32), label: 'C8-G2983', score: 27, type: 'moved', identified_from: null, placed: true }],
             depth: [{ law: 'b4'.repeat(32), label: 'C1-G6940', score: 19, type: 'grown ring', in_depth: true }] },
  },
  work: { N: { campaign: '12', running: 2, queued: 9, done: 40, deepest: 1024 }, S: { campaign: '13', running: 0, queued: 3, done: 6, deepest: 256 },
          P: { campaign: '14', running: 1, queued: 0, done: 12, deepest: 65536 } },
};

check('the Map page shows the law in focus, its rings, seeds, depth, regions, queue and ended laws', () => {
  const map = sandbox.GSD_MAP, nm = (law) => sandbox.GSD_SYSTEM.lawName(law);
  map.render(FOCUS_PAGE);
  const html = (id) => getElementById(id).innerHTML;
  for (const [id, wants] of [
    ['mapControls', ['in focus: S174C1G6940, halving its boundaries', 'the N-push on S174C1G100', 'study <b>174</b>', 'the fleet\u2019s order within its mode: 1 the zone of the law in focus',
                     'zone worker, neighbours: running 2, queued 9, 40 done, deepest N=1,024', 'the N-push: running 1',
                     'value="1e-9:4, 0.001:4, 0.1:8, 0.2:8"']],
    ['mapFocusList', [nm('ef'.repeat(32)), 'grown ring', 'N=64', nm('34'.repeat(32)), 'placed by hand', 'data-map-move=up', 'the suggested order',
                      nm('56'.repeat(32)) + '</a>', 'from study 174, 38 there', "38 <span class=muted", "in study 174's bundle", '/law/' + '56'.repeat(32) + '?campaign=15']],
    ['mapPushEnded', ['id=dexPushEnded', nm('e3'.repeat(32)), 'a lucky hit', 'N=65,536', 'ceiling', '2026-11-20 09:26']],
    ['mapCurrent', [nm('b4d17dcdb3'.padEnd(64, '0')), 'halving its boundaries', 'its exact parameters', 'its own seeds reproduced', 'between 0.25 and 0.3125']],
    ['mapRegions', ['GG#1', 'coupling degree_cube_sum', '1.100 to 1.300', '41 laws read its kind']],
    ['mapPush', ['id=dexPushList', nm('e1'.repeat(32)), 'the operator', 'N=4,194,304', '<b>pushing now</b>', nm('e2'.repeat(32)), 'its central law',
                 'the N limit (N=1,048,576)', 'waiting', '2026-11-20 08:00']],
    ['mapQueue', [nm('ef'.repeat(32)), 'skip', 'put back', 'mapped \u00b7 GG#1']],
    ['mapDone', [nm('cd'.repeat(32)), 'mapped as GG#1', 'sensitive to robust']]]) {
    for (const want of wants) {
      const text = want.replace('\\u00b7', '\u00b7');
      if (!html(id).includes(text)) throw new Error(`${id} lacks "${text}": ${html(id).slice(0, 400)}`);
    }
  }
  if (/focus now|stop the focus|mapSplit|type=range|mapLean/.test(html('mapQueue') + html('mapControls'))) throw new Error('the fleet\u2019s order replaces the slider, focus now, stop and the split');
  if (/depth 1 worker/.test(html('mapControls'))) throw new Error('the depth seeker is always one worker: the slider does not say so');
  for (const id of ['mapCurrent', 'mapPush', 'mapPushEnded', 'mapQueue', 'mapDone', 'mapFocusList']) {
    if (!/<a class="candidate-link map-law" href="[^"]*\/law\/[0-9a-f]/.test(html(id))) throw new Error(`${id}'s laws do not link to their law page: ${html(id).slice(0, 300)}`);
  }
  if (!/disabled/.test(html('mapFocusList').split('data-map-move=up')[1] || '')) throw new Error('the first law of a list cannot move up');
  for (const want of ['to map it, 1 of 2 still to come:', 'its kind: ring at N=16,384', 'its depth: the depth worker has read it to N=4,096',
                      'its own seeds reproduced at N=16,384', '<th title="neighbours with a reading at 16,384">read</th>']) {
    if (!html('mapCurrent').includes(want)) throw new Error(`the law in focus does not say what it waits for: "${want}"`);
  }
  map.render({ studies: [{ study: '174', campaigns: 11 }], workload: {}, focus: null });
  if (!/start the focus/.test(html('mapControls')) || !/no focus in this folder/.test(html('mapCurrent'))) {
    throw new Error(`a folder with no focus offers no start: ${html('mapControls')}`);
  }
});

const ZONE_NOW = {
  contract: 'gsd-zone-now-1', at: '2026-11-26T16:30:00Z',
  running: [{ role: 'zone', part: 'ring 0.1', campaign: '12', law: '9a'.repeat(32), label: 'S174-C12-G40', n: 4096, seed: 1,
              started_utc: '2026-11-26T16:28:55Z', seconds: 65, typical: 16 },
            { role: 'depth', part: "the depth worker's law", campaign: '14', law: 'b4'.repeat(32), label: 'S174-C14-G1', n: 16384, seed: 0,
              started_utc: '2026-11-26T16:29:00Z', seconds: 60, typical: 87 },
            { role: 'Dex laws', part: 'a Dex law, read again here', campaign: '15', law: '56'.repeat(32), label: 'S174-C15-G3', n: 64, seed: 2,
              started_utc: '2026-11-26T16:29:58Z', seconds: 2, typical: null }],
  workers: { zone: 9, 'zone seeds': 0, depth: 1, 'Dex laws': 5, blind: 1, other: 0 }, analyses: { running: 3, queued: 12 },
  order: { ordered: true, tier: 0, name: 'the zone of the law in focus', names: ['the zone of the law in focus', 'the depth worker', 'the Dex laws read again', 'the blind draw', "earlier laws' leftovers"],
           queued: { 'the zone of the law in focus': 6, 'the blind draw': 1091 } },
  typical: { hours: 6 }, zone_first: { N: { waiting: 37 }, S: { waiting: 0 } },
  zone: { campaign: '12', seeds: 3, ladder: [64, 256, 1024, 4096, 16384], left_seconds: 13680, left_unknown: false, eta_seconds: 1520,
          judged: 'a neighbour is alike when it reads the law\u2019s own kind at N=16,384', needs_at: { 'its kind': '2026-11-26T16:02:00Z' },
          pace: { on_it_seconds: 1680, began_utc: '2026-11-26T16:02:00Z', read: 2, of: 44, read_last_hour: 2, last_read_seconds: 240 },
          rings: { '0.1': { laws: 8, read: 1, running: 3, queued: 2, 'being read': 1, 'waiting for the decider': 0, 'its next size due': 0,
                            held: 1, failed: 0, decided: 0, 'not started': 0, alike_so_far: 4, other_so_far: 1 } },
          points: [{ law: '9a'.repeat(32), label: 'S174-C12-G40', part: 'neighbour', radius: 0.1, reached: 1024, verdict: null, alike: null,
                     where: { stage: 'running', n: 4096, done: 1, running: 1, queued: 1, seeds: 3, since: '2026-11-26T16:28:55Z', seconds: 65 },
                     so_far: { n: 1024, kind: 'moved', law_reads: 'moved', alike: true } },
                   { law: '9b'.repeat(32), label: 'S174-C12-G41', part: 'neighbour', radius: 0.1, reached: 64, verdict: null, alike: null,
                     where: { stage: 'held', n: 64, rule: 'budget_hold', since: '2026-11-26T16:27:00Z', seconds: 180 } },
                   { law: '9c'.repeat(32), label: 'S174-C12-G42', part: 'term off', term: 'square_count', reached: 16384, verdict: 'stopped: starts_alike at 4,096',
                     alike: false, where: { stage: 'read', n: 16384, since: '2026-11-26T16:26:00Z', seconds: 240 } }] },
};

check('the Map page says how the zone is going: its workers, every law where it stands, and timers (2026-11-26 17:22)', () => {
  const map = sandbox.GSD_MAP;
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: ZONE_NOW }));
  const current = getElementById('mapCurrent').innerHTML, working = getElementById('mapWorking').innerHTML;
  for (const want of ['on it for <b><span class=map-since data-map-since="2026-11-26T16:02:00Z">28:00</span></b>', '(since 17:02)',
                      '<b>2 of 44</b> of its laws read', 'about <b>25 min</b> of work left at its 9 zone workers now',
                      'zone <b>9</b>', 'Dex laws <b>5</b>', "earlier laws' zones: 0 running, 37 queued behind this law's", 'probes 3 running, 12 queued',
                      'its kind: ring at N=16,384', '(since 17:02)', 'alike when it reads', '<summary>every law of the zone, where it stands now (3)</summary>',
                      'running at N=4,096: 1 of 3 seeds done, 1 running, 1 queued', '<b class=warn>held at N=64</b> (budget_hold)', 'square_count off',
                      '1,024: moved', 'stopped: starts_alike at 4,096 <b class=warn>other</b>', '4 of 5']) {
    if (!current.includes(want)) throw new Error(`the law in focus lacks "${want}": ${current.slice(0, 600)}`);
  }
  const controls = getElementById('mapControls').innerHTML;
  for (const want of ['1 <b>the zone of the law in focus</b> <span class=muted>(6 queued)</span>', '4 the blind draw <span class=muted>(1,091 queued)</span>',
                      'now on: <b>the zone of the law in focus</b>']) {
    if (!controls.includes(want)) throw new Error(`the fleet\u2019s order lacks "${want}": ${controls.slice(0, 600)}`);
  }
  for (const want of ['<td>zone</td>', 'S174-C12-G40', 'ring 0.1', '4,096', '1:05', '<td>16 s</td>', 'map-run-bar', 'not timed yet', '<td>depth</td>']) {
    if (!working.includes(want)) throw new Error(`Working now lacks "${want}": ${working.slice(0, 600)}`);
  }
  if (map.forText(3725) !== '1 h 02 min' || map.longText(5400) !== '1 h 30 min' || map.longText(1520) !== '25 min') throw new Error('the clock words');
  const done = JSON.parse(JSON.stringify(ZONE_NOW));
  done.zone.eta_seconds = null; done.zone.left_seconds = 0; done.zone.probes_waiting = 93;
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: done }));
  if (!getElementById('mapCurrent').innerHTML.includes('its runs are done: <b>93</b> probe readings to come')) throw new Error('a zone waiting on its probes does not say so');
  const smaller = JSON.parse(JSON.stringify(FOCUS_PAGE));
  smaller.focus.current.confirmed_at = 0.01; smaller.focus.current.alike_to = null;
  map.render(smaller);
  if (!getElementById('mapCurrent').innerHTML.includes('its zone stands at ring 0.01')) throw new Error('a smaller zone is not said');
  const lucky = JSON.parse(JSON.stringify(FOCUS_PAGE));
  lucky.focus.done = [{ law: 'ab'.repeat(32), label: 'S177-C11-G37', stage: 'unconfirmed', why: '2 of 8 neighbours at radius 0.1 read its kind' }];
  lucky.focus.queue = [{ law: 'ab'.repeat(32), label: 'S177-C11-G37', score: 27, status: 'unconfirmed' }];
  map.render(lucky);
  if (!getElementById('mapDone').innerHTML.includes('a lucky hit: no zone found around it') || !getElementById('mapQueue').innerHTML.includes('a lucky hit')) {
    throw new Error('a law with no zone around it is not called a lucky hit');
  }
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: { contract: 'gsd-zone-now-1', error: 'OperationalError: gone' } }));
  if (!getElementById('mapWorking').innerHTML.includes('the live reading failed: OperationalError: gone')) throw new Error('a failed live reading is not said');
  map.render(FOCUS_PAGE);
});

check('the Map page lists the import folder\u2019s bundles to tick, and folds the focus\u2019s settings away (15:11, 15:13)', () => {
  const map = sandbox.GSD_MAP;
  const page = Object.assign({}, FOCUS_PAGE, { imports: { contract: 'gsd-imports-1', folder: '/data/projects/GSD/176/main/import', exists: true, bundles: [
    { name: 'study_174_2026-11-25T13-04-19Z.zip', kind: 'archive', bytes: 180621331, readable: true, bundle: 'study_174_2026-11-25T13-04-19Z',
      study: '174', build: 865, built_utc: '2026-11-25T13:04:19Z', laws: 10058, scoring: 69, regions: 0, science_same: true, science_differ: [], in_folder: true,
      seeded: { at: '2026-11-25T14:14:02Z', selected: true, laws_recorded: true, laws_standing: 72, regions: ['GG#3'] } },
    { name: 'study_174_copy.zip', kind: 'archive', bytes: 180621331, readable: true, bundle: 'study_174_copy', study: '174', build: 865,
      built_utc: '2026-11-25T13:04:19Z', laws: 10058, scoring: 69, regions: 0, science_same: true, science_differ: [], in_folder: true,
      seeded: null, identical_to: 'study_174_2026-11-25T13-04-19Z' },
    { name: 'study_175_b', bundle: 'study_175_b', readable: true, in_folder: false, kind: 'read', study: '175', scoring: 12, science_same: true,
      seeded: { at: '2026-11-25T15:00:00Z', selected: false, let_go_utc: '2026-11-25T16:40:00Z', laws_recorded: true, laws_standing: 12, regions: [] } },
    { name: 'study_170_old.zip', kind: 'archive', bytes: 1000, readable: true, bundle: 'study_170_old', study: '170', build: 790,
      built_utc: '2026-10-01T00:00:00Z', laws: 10, scoring: 1, regions: 0, science_same: false, science_differ: ['probes'], seeded: null },
    { name: 'copying.zip', kind: 'archive', bytes: 10, readable: false, why: 'ValueError: truncated' }],
    reading: 'a dex or a study bundle put into this folder is read in by itself once it has stood unchanged one pass of the folder' } });
  map.render(page);
  const seedHtml = getElementById('mapSeed').innerHTML;
  for (const want of ['put a dex or a study bundle into <code id=mapImportFolder>/data/projects/GSD/176/main/import</code>',
                      'study_174_2026-11-25T13-04-19Z.zip', 'build 865', '172 MiB', '69 scoring laws of 10,058', '>taken</span>', '>waits a pass</span>', '>let go</span>',
                      'another science: laws only', 'not readable yet', 'still being copied?', 'in the map since 2026-11-25 15:14', '72 laws, 1 zone',
                      'identical to study_174_2026-11-25T13-04-19Z: refused', 'let go 2026-11-25 17:40; its readings kept', '(not in the folder)',
                      'read in by itself once it has stood unchanged one pass of the folder']) {
    if (!seedHtml.includes(want)) throw new Error(`the Seeds panel lacks "${want}": ${seedHtml.slice(0, 300)}`);
  }
  const dexHtml = getElementById('mapDex').innerHTML;
  for (const want of ['write the dex now', 'no dex written yet', 'id=mapRegisterDoing']) {
    if (!dexHtml.includes(want)) throw new Error(`the dex's box lacks "${want}": ${dexHtml.slice(0, 300)}`);
  }
  if (/merge dexes into one|map-merge-tick|data-map-do=merge/.test(dexHtml)) throw new Error('1070: the folder merges what it reads in by itself: no merge ticks');
  if (/write the dex now|Upload a dex or a study bundle here/.test(seedHtml)) throw new Error('1061: the import box holds the folder and its uploads alone: the dex is said in its own box, the how-to in the heading\u2019s line');
  if (/mapBundle|path\/to\//.test(seedHtml)) throw new Error('the Seeds panel still asks for a path');
  for (const gone of ['open the folder', 'copy the path', 'data-map-copy', 'open_import', 'upload', 'mapUploadFile', 'map-merge-line']) {
    if (seedHtml.includes(gone)) throw new Error(`1109: the import box says where to put a file and no more: "${gone}" is still there`);
  }
  if (/map-import-tick|type=checkbox|data-map-do=synchronize/.test(seedHtml)) throw new Error('1070: the import folder is read by itself, with no tick or button');
  const dexButton = { getAttribute: (k) => ({ 'data-map-do': 'dex' })[k] || null };
  if (JSON.stringify(map.bodyFor(dexButton)) !== JSON.stringify({ do: 'dex' })) throw new Error('the dex button sends nothing');
  if (!/<b class=warn>refused<\/b><\/td><td><code>study_174_copy.zip/.test(seedHtml)) throw new Error('a bundle identical to one in the map is not said refused');
  if (/seeded so far/.test(seedHtml)) throw new Error('a bundle is one row, not a row and a line of what was seeded');
  const controls = getElementById('mapControls').innerHTML;
  if (!/<details class=map-settings/.test(controls) || / open>/.test(controls.split('<summary>')[0])) throw new Error('the focus\u2019s settings are not folded away');
  for (const want of ['how far from the law its neighbours are drawn', 'a law is pushed only from the push list', 'counts as inside it']) {
    if (!controls.includes(want)) throw new Error(`the settings do not say "${want}"`);
  }
});

check('1026, 1109: the Dex page prices reading each dex again, short, and uploads nothing', () => {
  const map = sandbox.GSD_MAP;
  const prior = { name: 'dex_187_2026-12-06T21-43-59Z.zip', kind: 'archive', bytes: 6153449, readable: true, bundle: 'dex_187_2026-12-06T21-43-59Z',
    study: '187', build: 969, built_utc: '2026-12-06T21:43:56Z', laws: 376, scoring: 0, prior: 376, part: 'dex', regions: 0, science_same: true, science_differ: [], in_folder: true, seeded: null,
    price: { seconds_by_n: { 64: 1152, 256: 2772, 1024: 9612, 4096: 75960, 16384: 165960, 65536: 232452, 262144: 76572, 1048576: 31572 }, said: "the record's own chain seconds" } };
  const recorded = { name: 'dex_190_2026-12-09T07-20-07Z.zip', kind: 'archive', bytes: 1410980, readable: true, bundle: 'dex_190_2026-12-09T07-20-07Z',
    study: '190', build: 1006, built_utc: '2026-12-09T07:20:07Z', laws: 106, scoring: 106, prior: 0, recorded: 0, part: 'dex', regions: 3, science_same: true, science_differ: [], in_folder: true, seeded: null,
    price: { seconds_by_n: { 64: 108, 256: 72, 1024: 504, 4096: 2052, 16384: 9324, 65536: 6660 }, said: "the record's own chain seconds" } };
  const page = Object.assign({}, FOCUS_PAGE, { imports: { contract: 'gsd-imports-2', folder: '/data/projects/GSD/191/main/import', exists: true, level: 16384, workers: 16,
    bundles: [prior, recorded] } });
  map.render(page);
  const seedHtml = getElementById('mapSeed').innerHTML;
  const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
  if (!/In: the import folder<\/h2>/.test(shell) || !shell.includes('put into the import folder') || /upload/i.test(shell.replace(/<main id="gsdCustom"[\s\S]*?<\/main>/, ''))) throw new Error('1109: how a dex comes in is said on the import box\u2019s heading, and nothing is uploaded');
  if (/upload/i.test(fs.readFileSync(path.join(uiDir, 'map.js'), 'utf8'))) throw new Error('1109: the Dex page uploads nothing');
  for (const want of ['about 71 core-hours to N=16,384', '4.4 h on 16 workers', 'every law run again',
                      'about 3.4 core-hours to N=16,384', 'every law run again: an older dex, it records no reading of its laws\u2019 starts to carry']) {
    if (!seedHtml.includes(want)) throw new Error(`the import panel lacks "${want}": ${seedHtml.slice(0, 1600)}`);
  }
  const carried = map.priceText(Object.assign({}, recorded, { recorded: 106 }), { level: 16384, workers: 16 });
  if (!carried.includes('at most, every law run again; read in as recorded, one reading a zone')) throw new Error(`a dex whose laws carry their readings is priced at most: ${carried}`);
  if (!map.priceText(Object.assign({}, recorded, { recorded: 106 }), { level: 65536, check: 'every law' }).includes('every law run again, as the study asks; a size the record never ran for a law is not priced')) throw new Error('1093: a study that runs every law of a dex again says so where it prices it');
  if (seedHtml.includes('to N=65,536')) throw new Error('a dex is priced to the size its read-in reads to, not past it');
  const timed = map.priceText(prior, { level: 16384, workers: 16, ratios: { by_n: { 64: 4.7, 256: 7.94, 1024: 2.61, 4096: 2.18, 16384: 2.12 } } });
  if (!timed.includes('about 158 core-hours to N=16,384') || !timed.includes('by its record\u2019s seconds times a run\u2019s whole time here against them') || !timed.includes('9.9 h on 16 workers')) {
    throw new Error(`1027: a dex is priced by its record's seconds times the host's own ratio at each size: ${timed}`);
  }
  const part = map.priceText(prior, { level: 16384, workers: 16, ratios: { by_n: { 64: 4.7, 256: 7.94, 1024: 2.61, 4096: 2.18 } } });
  if (!part.includes('N=16,384 by its record\u2019s seconds alone (no dex law run at that size here yet)')) throw new Error(`1027: a size not yet run here is said: ${part}`);
  const two = { phases: [{ key: 'check', title: 'dex_190: read in as recorded; dex_187: read in as unverified prior', done: 226, of: 482, run_here: 376, carried: 106,
                           counts: { confirmed: 0, denied: 0, unmatched: 0, carried: 106, read: 120 }, by_n: [] },
                         { key: 'grouped', title: 'every law classed', done: 0, of: 482 }],
                register: { mode: null, modes: ['as recorded', 'unverified prior'], held: 106, verifying: 0, verified: {},
                            reads: [{ bundle: 'dex_190_2026-12-09T07-20-07Z', mode: 'as recorded', words: 'read in as recorded', why: 'the same science on this host model', held: 106,
                                      progress: { laws: 106, judged: 106, verdicts: { carried: 106 } } },
                                    { bundle: 'dex_187_2026-12-06T21-43-59Z', mode: 'unverified prior', words: 'read in as unverified prior', why: 'made before every run carried its verdict', held: 0,
                                      progress: { laws: 376, judged: 120, verdicts: { read: 120 } } }] },
                timeline: [] };
  map.render(Object.assign({}, FOCUS_PAGE, { sync: two }));
  const html = getElementById('mapSync').innerHTML;
  for (const want of ['how each dex was read in:', '<code>dex_190_2026-12-09T07-20-07Z</code> as recorded, 106 held as recorded, 106 of 106 laws judged',
                      '<code>dex_187_2026-12-06T21-43-59Z</code> unverified prior, 120 of 376 laws judged']) {
    if (!html.includes(want)) throw new Error(`two dexes read in lack "${want}": ${html.slice(0, 2400)}`);
  }
  if (html.includes('how the dex was read in: unverified prior')) throw new Error('two dexes are never said as one mode, the last one read');
});

check('1027, 1109: while a dex is in hand the register says so once, and a dex put in meanwhile says that it goes first', () => {
  const map = sandbox.GSD_MAP;
  const held = { bundle: 'dex_190_2026-12-09T07-20-07Z', judged: 40, laws: 106, left: 66,
                 why: 'dex_190_2026-12-09T07-20-07Z is being verified: 40 of 106 of its laws judged; a dex put in meanwhile is read in at once and its laws go first; this one goes on after it' };
  const waiting = { name: 'dex_187_2026-12-06T21-43-59Z.zip', kind: 'archive', bytes: 6153449, readable: true, bundle: 'dex_187_2026-12-06T21-43-59Z',
    study: '187', build: 969, built_utc: '2026-12-06T21:43:56Z', laws: 376, scoring: 0, prior: 376, part: 'dex', regions: 0, science_same: true, science_differ: [], in_folder: true, seeded: null };
  const page = Object.assign({}, FOCUS_PAGE, { imports: { contract: 'gsd-imports-2', folder: '/data/projects/GSD/191/main/import', exists: true, level: 16384, workers: 16,
    in_hand: held, bundles: [waiting] } });
  map.render(page);
  const html = getElementById('mapSeed').innerHTML, dex = getElementById('mapDex').innerHTML;
  if (!html.includes('read in at the next look: its laws go before those of dex_190_2026-12-09T07-20-07Z')) throw new Error(`the later dex does not say that it goes first: ${html.slice(0, 1800)}`);
  if (!dex.includes('<th>import</th>') || !dex.includes('dex_190_2026-12-09T07-20-07Z is being verified: 40 of 106 of its laws judged')) throw new Error(`the register does not say what is in hand: ${dex.slice(0, 1800)}`);
  if (html.includes('a dex is in hand') || html.includes('id=mapInHand')) throw new Error('1109: what is in hand is said once, in the register, not again in the import box');
});

check('a running law says whether the blind draw or the focus drew it (15:18)', () => {
  const app = sandbox.GSD_APP;
  const rows = [{ campaign_id: '3', design_kind: 'blind', group: 'A', study_batch: true }, { campaign_id: '12', design_kind: 'focus', group: 'N', focus_part: 'N' },
                { campaign_id: '13', design_kind: 'focus', group: 'N', focus_part: 'S' }, { campaign_id: '14', design_kind: 'focus', group: 'D', focus_part: 'D' },
                { campaign_id: '15', design_kind: 'seed', group: 'N' }, { campaign_id: '11', name: 'campaign-standing-controls' },
                { campaign_id: '16', design_kind: 'focus', group: 'N', focus_part: 'E' }, { campaign_id: '17', design_kind: 'focus', group: 'D', focus_part: 'P' }];
  const got = ['3', '12', '13', '14', '15', '16', '17', '11', '99'].map((cid) => app.lawGroupOf(rows, cid)[1]).join(',');
  if (got !== 'blind,zone,zone seeds,depth,dex,zone edges,pushed,hand fed,other') throw new Error(`the groups read ${got}`);
  app.paintLiveMode({ mode: 'push', why: 'S178-C15-G2302 is first on the push list' });
  if (!getElementById('liveMode').innerHTML.includes('<b>the N-push</b>')) throw new Error('the workers\u2019 box does not say the mode (893)');
  app.paintLiveGroups({ A: 6, N: 3, P: 1 });
  const said = getElementById('liveGroups').innerHTML;
  if (!/blind<\/span> 6/.test(said) || !/zone<\/span> 3/.test(said) || !/pushed<\/span> 1/.test(said)) throw new Error(`the heading counts ${said}`);
});

check('956: the Top page is the register alone, its table first: no push list, no law being pushed, no classes, nothing above its headings', () => {
  const top = sandbox.GSD_TOP;
  if (!top) throw new Error('no GSD_TOP');
  if ('act' in top) throw new Error('956: the Top page acts on nothing: the push is on the law page');
  const law = 'c8'.repeat(32);
  const register = { contract: 'gsd-register-top-2', made_utc: '2026-12-02T09:10:00Z', home: '8', of: 1, science: {}, counts: { zones: 1, laws: 1, readings: 40 },
    zones: [{ zone: 3, status: 'mapped', class: 'keeps bcc', found: null, dynamics: '', terms: [], law, label: 'S178-C15-G133', central: true, laws: 1,
              deepest: 65536, recorded_to: 65536, here_to: 4096, verified: { here: true, how: 'to the bit' }, otherwise: [], box: {}, edges: null }] };
  top.render({ contract: 'gsd-push-1', focus: true, laws_read: 412, mode: { mode: 'push', why: 'S178-C15-G133 is first on the push list' },
    pushed: [{ law, of: '15', label: 'S178-C15-G133', since: '2026-11-27T01:30:00Z', deepest: 65536 }],
    now: { law, label: 'S178-C15-G133', campaign: '17' }, law: { law, campaign: '15', label: 'S178-C15-G133', running: true, pushed: true },
    slot: { campaign: '17', running: [{ law, n: 16384, seed: 9 }], order: [], waiting: [] },
    classes: { classes: [{ name: 'kept: square', laws: 2, zones: [1] }], laws: 2 }, register });
  const html = getElementById('topRegister').innerHTML;
  if (!html.startsWith('<table class="top-register top-board" id=topRegisterTable><thead><tr>')) throw new Error(`956: the Top page does not open on its table's headings: ${html.slice(0, 300)}`);
  for (const gone of ['top-runs', 'stop pushing', 'data-top-do', 'top-timeline', 'the fleet is in', 'zones (', 'readings', 'As of the dex written',
                      'one row a zone', 'kept: square', '>verified</', 'push to the N limit']) {
    if (html.includes(gone)) throw new Error(`956: the Top page still says "${gone}": ${html.slice(0, 900)}`);
  }
  if (!html.includes('>verified up to<span class=top-sort-arrow>') || !html.includes('top-verified')) throw new Error('956: the verified tick sits in verified up to');
  for (const id of ['topPushed', 'topLaw', 'topClasses', 'topBoardSaid', 'topRegisterHead']) {
    if (getElementById(id).innerHTML) throw new Error(`956: the Top page still draws ${id}`);
  }
  top.render({ contract: 'gsd-push-1', focus: false, pushed: [], top: [], law: null });
  if (!getElementById('topRegister').innerHTML.includes('no focus in this folder')) throw new Error('a folder with no focus is not said');
});

check('919: the Top page reads the register: every zone by its deepest reading, in the record and here, verified or read otherwise, with its coordinates', () => {
  const top = sandbox.GSD_TOP;
  const terms = [{ op: 'degree_anchor_abs', params: { k: 19 }, coeff: { c0: 15.2211, scale: 'one' } },
                 { op: 'degree_cube_sum', params: {}, coeff: { c0: 0.101728, scale: 'one' } }];
  const zone = (more) => Object.assign({ zone: 15, key: '463fc3bf678f', status: 'mapped', class: 'keeps bcc; the rest another dimension', found: 'K4',
    dynamics: 'zero temperature', terms, law: '77'.repeat(32), label: 'S182-C5-77730abf', central: true, laws: 14, deepest: 1048576,
    recorded_to: 1048576, here_to: 16384, readings: { all: 520, here: 3, imported: 517 }, verified: { here: true, how: "within the probes' tolerances" },
    otherwise: [], box: { 'term 1 c0': { from: 15.9175, down: 0.1, up: 0.0125 }, 'term 2 c0': { from: 0.0968842, down: 0.0125, up: 0.1125 } },
    edges: { n: 16384, read: 6, held: 1, found: null } }, more);
  const register = { contract: 'gsd-register-top-1', made_utc: '2026-12-02T09:10:00Z', home: '8', of: 103,
    science: { sha256: 'f5c045e195fdb4d2991632099f59ce3a6ade3c6976eb2e62c2930cfb26ac264d', analysis: 'analysis-5.3.0',
               calibration_table: 'd85f40ed93cb4709dcd60324d70096dcf56956cc523e37c201f4f1d6c1f9f96a' },
    counts: { zones: 103, mapped: 45, not_mapped: 5, parked: 48, one_reading: 5, laws: 289, readings: 11480, here: 68, imported: 11412, verified_zones: 2 },
    zones: [zone({ recorded_by: '7d'.repeat(32), here_by: '77'.repeat(32) }),
            zone({ zone: 17, label: 'S181-C5-02c582c1', law: '02'.repeat(32), here_to: 4096, verified: { here: false, how: null }, found: null,
                   otherwise: [{ law: '02'.repeat(32), code: 'S181-C5-02c582c1', where: [{ start: 'bcc', what: 'd_s', recorded: 2.91, read: 2.48, tolerance: 0.05 }] }] }),
            zone({ zone: 66, status: 'one reading', label: 'S177-C12-G712', law: '71'.repeat(32), central: false, laws: 1, here_to: null,
                   verified: { here: false, how: null }, box: {}, edges: null, class: null, found: null })] };
  top.render({ contract: 'gsd-push-1', focus: true, laws_read: 3, top: [], law: null, pushed: [{ law: '71'.repeat(32), campaign: '8', label: 'S177-C12-G712' }],
               slot: { running: [] }, mode: { mode: 'zone', why: 'a zone is searched' }, register });
  const html = getElementById('topRegister').innerHTML, nm = (law) => sandbox.GSD_SYSTEM.lawName(law);
  for (const want of ['id=topRegisterTable',
                      nm('77'.repeat(32)), 'mapped, its central law · 14 laws', '>1,048,576</a></td><td class=top-n><b><a class="candidate-link top-reach"', '>16,384</a></b>',
                      'title="read here as the dex has it, within the probes&#39; tolerances">✓</span>', '<b>|degree anchor|</b>', '+15.2211', 'k=19',
                      'term 1 <span class="gsd-term-chip', '15.9175 <span class=muted>−10.0% +1.3%</span>', '1 of 6 edges held at N=16,384',
                      `read otherwise: ${nm('02'.repeat(32))} (bcc d_s: recorded 2.91, read 2.48)`, '<b>K4</b><div class=muted>1 zone</div>',
                      '<b>not classed</b><div class=muted>2 zones</div>']) {
    if (!html.includes(want)) throw new Error(`the register on the Top page lacks "${want}": ${html.slice(0, 3200)}`);
  }
  if (html.includes('data-top-do') || html.includes('on the push list')) throw new Error('956: the register offers no push: that is on the law page');
  if (!html.includes(`/law/${'7d'.repeat(32)}?campaign=8&amp;dex=1048576`) || !html.includes(`/law/${'77'.repeat(32)}?campaign=8&amp;dex=16384`)) {
    throw new Error('930: a size in the dex or here opens the law that reached it, at that size under \u2018in the dex\u2019');
  }
  if (!html.includes(`/law/${'02'.repeat(32)}?campaign=8&amp;dex=1048576`)) throw new Error('930: a zone that names no law reaching its size opens the law it shows');
  const titled = sandbox.GSD_SYSTEM.esc(sandbox.GSD_SYSTEM.lawNameTitle('77'.repeat(32), 'S182-C5-77730abf'));
  if (!html.includes(`/law/${'77'.repeat(32)}?campaign=8&amp;tab=dex" title="the law page of ${titled}: every start over N, to the deepest size the dex records">${nm('77'.repeat(32))}</a>`)) {
    throw new Error('956: a law of the register opens its page on its readings in the dex, every start over N to its deepest size');
  }
  if (html.indexOf(nm('77'.repeat(32))) > html.indexOf(nm('02'.repeat(32)))) throw new Error('the zones stand in the order the register gave: deepest first');
  top.render({ contract: 'gsd-push-1', focus: true, laws_read: 0, top: [], law: null, pushed: [], slot: { running: [] }, mode: { mode: 'blind', why: '' }, register: null });
  if (!getElementById('topRegister').innerHTML.includes('no register yet')) throw new Error('a folder that has written no dex says so');
});

check('1095: the Dex page lists every law of the dexes read in, each opening its page, sorted on a press and filtered as typed', () => {
  const laws = sandbox.GSD_LAWS;
  laws.render();
  if (!getElementById('mapLaws').innerHTML.includes('no dex read in or written here yet')) throw new Error('a folder with no dex lists nothing');
  laws.data = { contract: 'gsd-dex-laws-1', campaign: '4', dex: ['dex_193'], laws: [
    { law: 'a1'.repeat(32), name: 'S193-C4-G1', terms: ['edge_count'], words: 'EKLADFKE', at: 65536, read_to: 1048576, here_to: 64, zone: 12, class: 'keeps square' },
    { law: 'b2'.repeat(32), name: 'S193-C4-G2', terms: ['triangle_count'], words: null, at: null, read_to: 64, here_to: null, zone: 9, class: null }] };
  laws.render();
  const html = () => getElementById('mapLaws').innerHTML;
  for (const want of ['S193-C4-G1', `/law/${'a1'.repeat(32)}`, 'campaign=4', '>65,536<', '>1,048,576<', 'square start: kept'.replace('kept', 'a line'), 'its chain from empty alone', 'data-laws-sort="zone"', 'data-laws-filter="words"']) {
    if (!html().includes(want)) throw new Error(`the list of the dex's laws lacks "${want}": ${html().slice(0, 1800)}`);
  }
  if (getElementById('mapLawsCount').textContent !== '(2)') throw new Error('the laws are not counted');
  laws.sortBy('zone'); laws.sortBy('zone');
  if (laws.shown().map((l) => l.zone).join() !== '9,12') throw new Error('a second press does not turn the order');
  laws.filterBy('name', 'g1');
  if (laws.shown().length !== 1 || getElementById('mapLawsCount').textContent !== '(1 of 2)') throw new Error('the filter keeps the laws that hold the text');
  laws.filterBy('name', '');
});

check('1097: the Dex page lists the laws kept as a record only, what each start ended as, and a press runs one or all of them again', () => {
  const laws = sandbox.GSD_LAWS, html = () => getElementById('mapRetired').innerHTML, count = () => getElementById('mapRetiredCount').textContent;
  const law = (id, name, starts, again) => ({ law: id.repeat(32), name, terms: ['edge_count'], words: null, at: 4096, read_to: 4096, here_to: null, zone: 1, class: null, ...(starts ? { retired: { starts, why: 'nothing left to read', again: again || null } } : {}) });
  const eight = Object.fromEntries(['empty', 'given', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'].map((s) => [s, 'empty']));
  laws.data = { campaign: '4', dex: ['dex_194'], retired: { said: 'their records stay in the dex', n: 4096, laws: 3 }, laws: [law('a1', 'S194-C4-G1'), law('b2', 'S194-C4-G2', eight),
    law('c3', 'S187-C3-G7627', { empty: 'in pieces', given: 'full' }), law('d4', 'S194-C4-G4', eight, '2026-12-17T16:34:32Z')] };
  laws.render();
  for (const want of ['their records stay in the dex', '>run all 2 again<', 'at N=4,096', 'empty: every start', 'in pieces: empty; full: random', `data-map-do=bring_back data-map-law="${'c3'.repeat(32)}"`, 'to run again, asked ', 'data-admin-write']) {
    if (!html().includes(want)) throw new Error(`the laws kept as a record only lack "${want}": ${html().slice(0, 2400)}`);
  }
  if (html().includes('S194-C4-G1<') || count() !== '(3 of 4)') throw new Error(`only the laws kept as a record only are listed and counted: ${count()}`);
  const pressed = (attributes) => JSON.stringify(sandbox.GSD_MAP.bodyFor({ getAttribute: (key) => attributes[key] ?? null }));
  if (pressed({ 'data-map-do': 'bring_back', 'data-map-law': 'c3' }) !== '{"do":"bring_back","laws":["c3"]}') throw new Error('a press names its law');
  if (pressed({ 'data-map-do': 'bring_back' }) !== '{"do":"bring_back","laws":"all"}') throw new Error('the press for all of them names them all');
  laws.data = { campaign: '4', dex: [], laws: [law('a1', 'S194-C4-G1')] };
  laws.render();
  if (!html().includes('no law is kept as a record only yet') || count() !== '') throw new Error('with none it says so');
});

check('1101: the Dex page lists every difference between two dexes, law by law, none cut', () => {
  const land = sandbox.GSD_LANDSCAPE, law = 'd4'.repeat(32), html = () => getElementById('mapLandscape').innerHTML;
  const many = Array.from({ length: 75 }, (_, i) => ({ law, from: 64 * (i + 1), to: 65536 }));
  const difference = { laws_in: [{ law, from: 'S194-C1-G7', class: 'C3', read_to: 65536 }],
    laws_out: [{ law, from: 'S193-C2-G9', class: null, read_to: 4096, why: 'no space probe reads it at N=4,096 or above' }],
    deeper: many, classes: [{ law, was: 'C14', now: 'C26' }],
    words: [{ law, n: 4096, start: 'bcc', was: 'dark', now: 'a line' }, { law, n: 1024, start: 'given', was: null, now: 'empty' }],
    numbers: [{ law, n: 65536, start: 'empty', probe: 'mean_degree', was: [5.003, 0.0002], now: [5.002, 0.0001] }],
    counts: { laws_in: 1, laws_out: 1, deeper: 75, classes: 1, words: 2, numbers: 1 }, laws_words: 1, laws_numbers: 1 };
  const made = { verdict: { state: 'nothing', why: [] }, headline: 'Nothing changed.', lines: [], zero: { ok: true, differ: [] }, by_n: {}, ways: [], moved: [], longer: [],
    combinations: { fresh: [], gone: [] }, dimensions: { found: [] }, difference };
  land.data = { state: 'ready', dexes: ['dex_194_a', 'dex_194_b'], before: 'dex_194_a', after: 'dex_194_b', names: { [law]: 'S194-C1-G7' }, made };
  land.render();
  for (const want of ['every difference, law by law', 'id=landIn', 'id=landOut', 'no space probe reads it at N=4,096 or above', 'id=landDeeper', 'C14', 'C26',
    'id=landWords', 'not read', 'a line', 'id=landNumbers', 'mean_degree', '5.003']) {
    if (!html().includes(want)) throw new Error(`the difference lacks "${want}": ${html().slice(0, 3000)}`);
  }
  const rows = (html().split('id=landDeeper')[1] || '').split('</table>')[0].split('<tr').length - 2;
  if (rows !== 75) throw new Error(`every law read deeper is listed, none cut: ${rows} of 75`);
  land.data = Object.assign({}, land.data, { made: Object.assign({}, made, { difference: undefined }) });
  land.render();
  if (html().includes('every difference')) throw new Error('a comparison made before 1101 shows no empty difference');
});

check('1096: the Dex page says whether the landscape changed between two dexes, with the laws that moved, and how far a comparison under way is', () => {
  const land = sandbox.GSD_LANDSCAPE, law = 'c3'.repeat(32), html = () => getElementById('mapLandscape').innerHTML, said = () => getElementById('mapLandscapeSaid').textContent;
  land.data = { state: 'running', share: 0.4, left: 14.2, what: 'reading how each start ends', dexes: ['dex_193', 'dex_194'], before: 'dex_193', after: 'dex_194' };
  land.render();
  for (const want of ['reading how each start ends', 'width:40.0%', '40%, about 14s left', 'data-land-side="before"', '<option value="dex_194" selected>']) {
    if (!html().includes(want)) throw new Error(`a comparison under way lacks "${want}": ${html().slice(0, 1200)}`);
  }
  if (!said().includes('comparing')) throw new Error('the closed fold does not say a comparison is under way');
  const at = (laws, moved) => ({ words: { laws, laws_moved: moved, starts: 8 * laws, starts_moved: 8 * moved, chance: { laws: 197, laws_moved: 3 } }, longer: { laws: 60 } });
  const made = { verdict: { state: 'changed', why: ['words'] }, headline: 'The landscape changed: 12 of 40 laws', lines: ['In the later dex and in no law of the earlier one: the term twist.'], at: 4096, by_n: { 1024: at(41, 1), 4096: at(40, 12) },
    ways: [{ from: 'empty', to: 'a line', starts: 96, laws: 12 }], moved: [{ law, base: law, n: 4096, added: [{ op: 'twist', c0: 0.7 }], starts: [['given', 'empty', 'a line'], ['bcc', null, 'not at rest']] }],
    combinations: { fresh: [{ words: 'LLLLLLLL', laws: [law] }], gone: [{ words: 'EEEEEEEE', laws: 2 }] }, dimensions: { found: [{ law, start: 'bcc', d_s: 3.456, d_V: null }] }, zero: { differ: [] },
    longer: [{ law, base: law, n: 65536, ran: [240, 1920], starts: [['bcc', 'dark', 'a line']] }] };
  land.data = { state: 'ready', dexes: ['dex_193', 'dex_194'], before: 'dex_193', after: 'dex_194', names: { [law]: 'S195-C1-G7' }, made };
  land.render();
  for (const want of ['land-said land-changed">The landscape changed', 'the term twist', '3 of 197', 'random: empty \u2192 a line, bcc: at rest \u2192 not at rest', 'twist 0.7', '>S195-C1-G7</a>', '3.46', 'class=land-lead', 'id=landGone', '>240, 1,920</td><td>bcc: dark \u2192 a line']) {
    if (!html().includes(want)) throw new Error(`the comparison lacks "${want}": ${html().slice(0, 4000)}`);
  }
  if (said() !== '(it changed: dex_193 and dex_194)') throw new Error(`the closed fold does not say the answer: ${said()}`);
  if (html().indexOf('id=landFresh') > html().indexOf('id=landSizes')) throw new Error('what was never seen before comes first');
  land.data = Object.assign({}, land.data, { made: Object.assign({}, made, { verdict: { state: 'broken', why: ['zero'] }, headline: 'Stop here', zero: { differ: [{ law, n: 64, seed: 3, start: 'empty', what: { final_edges: ['10', '11'] } }] } }) });
  land.render();
  if (!html().includes('final edges 10, 11') || html().includes('id=landSizes')) throw new Error('a code that does not repeat the old runs stops the page there');
  land.choose('after', 'dex_193');
  if (land.endpoint() !== '/api/focus/landscape?before=dex_193&after=dex_193') throw new Error(`two dexes chosen are asked for: ${land.endpoint()}`);
});

check('1012: the Top page lists the classes in one table, a leaderboard by the largest size its central law reached here then in the dex, each column sorted on a press and filtered as typed', () => {
  const top = sandbox.GSD_TOP;
  const zone = (more) => Object.assign({ zone: 9, status: 'mapped', class: 'keeps bcc; the rest another dimension', found: 'K3f9a1c', dynamics: 'zero temperature',
    terms: [], law: '02'.repeat(32), label: 'S182-Z9-G0', central: true, laws: 5, deepest: 1048576, recorded_to: 1048576, here_to: 16384,
    recorded_by: '7d'.repeat(32), here_by: 'b5'.repeat(32), verified: { here: true, how: 'to the bit' }, otherwise: [], box: {}, edges: null }, more);
  const nine = zone({}), ten = zone({ zone: 10, law: '03'.repeat(32), label: 'S182-Z10-G1', central: false, laws: 2, deepest: 4096, recorded_to: 4096, here_to: null, verified: { here: false, how: null } });
  const alone = zone({ zone: 104, status: 'one reading', class: null, found: null, label: 'S177-C12-G712', law: '71'.repeat(32), central: false, laws: 1, deepest: 4096, recorded_to: 4096, here_to: null });
  const register = { contract: 'gsd-register-top-2', made_utc: '2026-12-02T09:10:00Z', home: '8', of: 3, science: {}, counts: { zones: 3, laws: 8 },
    zones: [nine, ten, alone],
    classes: [{ name: 'K3f9a1c', said: 'a lattice kept at (2.92, 2.98, -); nothing left', reaches: ['O1', 'O2'], zones: [nine, ten], laws: 7,
                scheme: ['keeps bcc; the rest another dimension'], parked: false, deepest: 1048576, recorded_to: 1048576, here_to: 16384, verified: 1, mapped: 2,
                central: { zone: 9, law: '02'.repeat(32), label: 'S182-Z9-G0', recorded_to: 1048576, here_to: 16384, verified: { here: true, how: 'to the bit' } } }],
    unclassed: [alone] };
  top.render({ contract: 'gsd-push-1', focus: true, laws_read: 0, top: [], law: null, pushed: [], slot: { running: [] }, mode: { mode: 'zone', why: '' }, register });
  let html = getElementById('topRegister').innerHTML;
  for (const want of ['id=topRegisterTable', '<b>K3f9a1c</b>',
                      'a lattice kept at (2.92, 2.98, -); nothing left', 'S182-Z9-G0', 'S177-C12-G712', '<b>K3f9a1c</b><div class=muted>2 zones</div>',
                      'data-top-sort="dex"', 'data-top-filter="class"', 'data-top-filter="law"', '>dex<span class=top-sort-arrow>', '>verified up to<span class=top-sort-arrow>']) {
    if (!html.includes(want)) throw new Error(`938: the Top page's one table lacks "${want}": ${html.slice(0, 2400)}`);
  }
  if (html.includes('<details') || html.includes('id=topUnclassed')) throw new Error('938: the register still folds its zones under their classes');
  if ((html.match(/<tr class="top-class/g) || []).length !== 2 || html.includes('S182-Z10-G1')) throw new Error('1012: the board is not one row a class');
  if (!html.includes('mapped, its central law · 7 laws')) throw new Error('1012: a class row shows its central law and its laws');
  const order = (h) => ['S182-Z9-G0', 'S177-C12-G712'].map((n) => h.indexOf(n));
  const at = order(html);
  if (!(at[0] < at[1])) throw new Error(`1012: the classes are not ranked by the size their central law reached: ${at}`);
  top.sortBy('name');
  html = getElementById('topRegister').innerHTML;
  const byName = order(html);
  if (!(byName[0] < byName[1])) throw new Error(`1012: a press on class does not sort the names: ${byName}`);
  top.sortBy('name');
  const back = order(getElementById('topRegister').innerHTML);
  if (!(back[1] < back[0])) throw new Error('1012: a second press does not turn the sort round');
  top.sortBy('dex');
  const body = getElementById('topBoardBody');
  top.filterBy('class', 'k3f9');
  if ((body.innerHTML.match(/<tr class="top-class/g) || []).length !== 1 || body.innerHTML.includes('S177-C12-G712')) throw new Error(`1012: a filter on the class does not keep it alone: ${body.innerHTML.slice(0, 600)}`);
  top.filterBy('class', '');
  top.filterBy('here', 'verified');
  if ((body.innerHTML.match(/<tr class="top-class/g) || []).length !== 1) throw new Error('956: verified up to filters on its tick too');
  top.filterBy('here', '');
  top.filterBy('class', 'k3f9');
  top.filterBy('here', '16,384');
  if ((body.innerHTML.match(/<tr class="top-class/g) || []).length !== 1) throw new Error('938: two filters do not both hold');
  top.filterBy('class', ''); top.filterBy('here', '');
  top.filterBy('class', 'not classed');
  if (!body.innerHTML.includes('S177-C12-G712') || (body.innerHTML.match(/<tr class="top-class/g) || []).length !== 1) throw new Error('1012: the zones no class holds are one row, not classed');
  top.filterBy('class', 'nothing like this');
  if (!body.innerHTML.includes('no class holds what the filters ask')) throw new Error('1012: an empty board does not say why');
  top.filterBy('class', '');
});

check('the Map page shows the work law by law, each with its progress, and why a dex was written', () => {
  const map = sandbox.GSD_MAP;
  const laws = [{ role: 'Dex laws', part: 'a Dex law, read again here', campaign: '15', law: '56'.repeat(32), label: 'S178-C15-G3',
                  sizes: [64, 256, 1024, 4096], seeds: 3, planned: 12, done: 3, running: 2, queued: 1,
                  now: [{ n: 256, runs: [['empty', 0], ['given', 1]] }], seconds: 40, started_utc: '2026-11-27T00:29:20Z', progress: 0.3 }];
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: Object.assign({}, ZONE_NOW, { laws }) }));
  const working = getElementById('mapWorking').innerHTML;
  for (const want of ['map-working-laws', '>its runs</th>', 'S178-C15-G3', '3 of 12', '(1 queued)', 'N=256: empty 0, random 1', 'map-law-bar',
                      'width:25.0%', 'width:5.0%', '30%', 'each run under way (3)', 'map-run-bar']) {
    if (!working.includes(want)) throw new Error(`Working now by law lacks "${want}": ${working.slice(0, 700)}`);
  }
  const verifying = Object.assign({}, FOCUS_PAGE.focus, { current: null, dex_check: { laws: [], counts: { held: 193 }, zone: null, verify_to: 4096 } });
  map.render(Object.assign({}, FOCUS_PAGE, { focus: verifying, imports: { contract: 'gsd-imports-2', folder: '/x/178/main/import', exists: true, bundles: [] }, dex: { path: '/x/export/dex_178_2026-11-27T00-20-51Z.zip', utc: '2026-11-27T00:20:51Z',
                                                                      counts: { laws: 5, zones: 3, mapped: 1, not_mapped: 0, parked: 1, one_reading: 1, readings: 40, here: 12, imported: 28, verified_zones: 2, outcomes: 4, classes: 2 },
                                                                      kept: { hourly: 24, daily: 7, monthly: 1 }, pruned: 3, why: '3 laws of the dex verified here since the last dex' } }));
  if (!getElementById('mapCurrent').innerHTML.includes('no law is in focus while the dex is verified')) throw new Error('the focus panel does not say it waits for the dex');
  const seed = getElementById('mapZonesHead').innerHTML + getElementById('mapDex').innerHTML;
  for (const want of ['0 of 193 laws read again, each to N=4,096', 'title="laws of the dex read again and judged"', '(3 laws of the dex verified here since the last dex)', 'at most every 10 minutes',
                      'a register of zones', 'id=mapDexTiles', '<b>3</b><span>zones</span><small>1 mapped, 0 not mapped, 1 parked, 1 of one reading</small>', '<b>5</b><span>laws</span>',
                      '<b>40</b><span>readings</span>', '12 run here</span>, 28 imported', '<b>2</b><span>zones verified here</span>',
                      '<b>2</b><span>classes found</span><small>4 outcomes</small>', '<summary>how it is written and kept</summary>', 'a new one when it changes (a zone mapped, a push ended, a class added', 'every hour when a seed was read since the last', 'kept: 24 of the last day, 7 daily, 1 monthly, 3 older removed']) {
    if (!seed.includes(want)) throw new Error(`the Seeds panel lacks "${want}": ${seed.slice(0, 700)}`);
  }
});

check('the Map page lists a dex read in as it is verified, then the first zone and why it was chosen', () => {
  const map = sandbox.GSD_MAP;
  const rows = [{ law: 'aa'.repeat(32), code: 'S176-C12-G4', score: 1, verdict: 'denied', agree: 7, differ: 1, other_length: 0, sizes: [64, 256],
                  first_differ: { n: 256, accepted_moves: [400, 401] } },
                { law: 'bb'.repeat(32), code: 'S177-C12-G565', score: 27, verdict: 'unmatched', agree: 0, differ: 0, other_length: 8, sizes: [] },
                { law: 'cc'.repeat(32), code: 'S176-C12-G2', score: 1, verdict: 'confirmed', agree: 8, differ: 0, other_length: 0, sizes: [64, 256] }];
  const verifying = { contract: 'gsd-dex-check-1', campaign: '15', bundles: ['dex_177_2026-11-26T19-33-48Z'], laws: rows, zone: null,
                      counts: { confirmed: 1, denied: 1, unmatched: 1, controls: 0, laws: 3, owed: 190, held: 193 } };
  const page = (check) => Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { dex_check: check }) });
  map.render(page(verifying));
  let seedHtml = dexCheckHtml();
  for (const want of ['verifying the dex first', '3 of 193 laws read again', 'no law is taken into focus before every law has read',
                      '1 confirmed', '1 denied', '1 unmatched',
                      'S177-C12-G565', '8 of another length', '1 differ', '/law/' + 'cc'.repeat(32) + '?campaign=15']) {
    if (!seedHtml.includes(want)) throw new Error(`the dex check lacks "${want}": ${seedHtml.slice(0, 400)}`);
  }
  if (getElementById('mapDexLawsCount').textContent !== '(3)') throw new Error('1061: the fold of the dex\u2019s laws as they read again says how many it holds');
  if (getElementById('mapSeed').innerHTML.includes('verifying the dex')) throw new Error('1061: the import box does not carry the dex check');
  const zone = { contract: 'gsd-zone-choice-1', radius: 0.1, campaign: '15', centre: 'cc'.repeat(32), code: 'S176-C12-G2',
                 why: 'the most verified laws of one term set nearest one centre: 29 verified laws within 0.1 of S176-C12-G100',
                 chosen: { centre: 'cc'.repeat(32), code: 'S176-C12-G2', near: 29, laws: 45 },
                 groups: [{ centre: 'cc'.repeat(32), code: 'S176-C12-G2', near: 29, laws: 45, terms: ['degree_anchor k=7', 'induced_square_count'],
                            dynamics: 'zero temperature', mean: 0.09 },
                          { centre: 'dd'.repeat(32), code: 'S177-C12-G1015', near: 28, laws: 34, terms: ['degree_cube_sum'], dynamics: 'zero temperature', mean: 0.09 }],
                 taken_utc: '2026-11-27T08:00:00Z' };
  map.render(page(Object.assign({}, verifying, { zone, done_utc: '2026-11-27T07:59:00Z' })));
  seedHtml = dexCheckHtml();
  for (const want of ['the first zone:', 'S176-C12-G2', 'taken into focus 2026-11-27 09:00', '29 verified laws within 0.1 of S176-C12-G100',
                      '29 within 0.1', 'S177-C12-G1015', '28 within 0.1', 'degree_anchor k=7, induced_square_count, zero temperature', '0.090']) {
    if (!seedHtml.includes(want)) throw new Error(`the zone chosen lacks "${want}": ${seedHtml.slice(0, 400)}`);
  }
  map.render(page(Object.assign({}, verifying, { zone: { radius: 0.1, chosen: null, why: 'no two verified laws of one term set lie within 0.1 of each other' } })));
  if (!dexCheckHtml().includes('no zone chosen')) throw new Error('a dex with no zone in it is not said');
  map.render(FOCUS_PAGE);
  if (dexCheckHtml().includes('verifying the dex')) throw new Error('a folder with no dex first shows a dex check');
});

check('929: the Dex page lists every phase from the read in to the push, each a row with its own share, and says which one it is in', () => {
  const map = sandbox.GSD_MAP;
  const curved = 'c9'.repeat(32);
  const check = { key: 'check', title: 'read in as recorded: the same science on this host model, no law run again', done: 311, of: 311, run_here: 12, carried: 298, cannot: 1,
    cannot_laws: [{ law: curved, code: 'S176-C15-G7', why: "operator 'ollivier_curvature' is not whitelisted for this campaign" }],
    counts: { confirmed: 12, denied: 0, unmatched: 1, carried: 298 }, spent_seconds: 2160, began: '2026-12-02T06:04:45Z', finished: '2026-12-02T06:23:43Z',
    by_n: [{ n: 4096, seeds: 36, done: 36, running: 0, queued: 0, left_seconds: 0, rough: false, by_record: 0 }] };
  const grouped = { key: 'grouped', title: 'every law classed by the condition of its eight starts at N=4,096, the keepers parked', done: 264, of: 264,
    zones: 103, classes: 30, alone: 13, offered: 23, parked: { zones: 80, laws: 208, classes: 16 }, differs: 9, compared: 9, finished: '2026-12-02T06:23:43Z' };
  const timeline = [
    { key: 'read', name: 'read in', state: 'done', share: 1, done: 311, of: 311, began: '2026-12-02T06:04:45Z', finished: '2026-12-02T06:04:45Z', elapsed_seconds: 0, left_seconds: 0,
      mode: 'as recorded', carried: 298, run_here: 12, cannot: 1 },
    { key: 'verify', name: 'verify', state: 'done', share: 1, done: 12, of: 12, began: '2026-12-02T06:04:45Z', finished: '2026-12-02T06:10:13Z', elapsed_seconds: 328, left_seconds: 0,
      confirmed: 12, trusted: 298 },
    { key: 'class', name: 'class', state: 'done', share: 1, done: 378, of: 378, began: '2026-12-02T06:10:13Z', finished: '2026-12-02T06:23:43Z', elapsed_seconds: 810, left_seconds: 0,
      steps: [{ n: 4096, done: 260, of: 260 }, { n: 16384, done: 118, of: 118, seeds: 1 }] },
    { key: 'zone', name: 'zone', state: 'under way', share: 0.2917, done: 7, of: 24, began: '2026-12-02T06:23:43Z', finished: null, elapsed_seconds: 7074, left_seconds: 29880,
      searched: 4, mapped: 4, passed_over: 3, zones_left: 17, zones_an_hour: 2.04, searching: [{ zone: 4, place: 4, of: 24 }, { zone: 10, place: 10, of: 24 }] },
    { key: 'push', name: 'push', state: 'under way', share: 0.999, done: 4, of: 4, began: '2026-12-02T06:40:30Z', finished: null, elapsed_seconds: 6067, left_seconds: null,
      to: [65536], on_the_list: 0 }];
  const zoning = { laws: 311, by: { parked: 207, mapped: 8, 'on paper': 3, left: 41, central: 51, 'cannot run here': 1 },
    zones: { offered: 24, searched: 4, mapped: 4, passed_over: 3, left: 17, searching: 2, waiting: 15 }, now: [{ zone: 4, place: 4, of: 24 }], zones_an_hour: 2.04, hours_left: 8.3 };
  const page = (tl) => Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { zoning }),
    groups: { contract: 'gsd-dex-groups-4', n: 4096, laws: 260, families: 75, alone: 13, searched: 4, classes: [], zones: [], differs: [] },
    sync: { contract: 'gsd-dex-groups-4', level: 4096, seeds: 3, running: 0, phases: [check, grouped], timeline: tl, host: 'AMD Ryzen 9 9950X3D, 16 cores' } });
  map.render(page(timeline));
  let html = getElementById('mapSync').innerHTML;
  for (const want of ['<b>29%</b>', 'about 8 h 18 min</td>', 'timed on AMD Ryzen 9 9950X3D, 16 cores, a benchmark of the machine',
                      '<b>1 \u00b7 verify</b>', '<b>2 \u00b7 class</b>', '<b>3 \u00b7 zone</b>', '<b>4 \u00b7 push</b>', '12 confirmed by recorded counters \u00b7 298 trusted, not run here',
                      'N=4,096: 260 of 260 \u00b7 N=16,384 on 1 seed: 118 of 118', 'dealt with: 4 searched (4 mapped), 3 passed over \u00b7 17 left \u00b7 2.04 an hour',
                      'searching now: zone 4 (4th of 24 in the order), zone 10 (10th of 24 in the order)', '4 of 4 central laws pushed to N=65,536', 'more as zones are mapped',
                      'class="dex-phase dex-phase-zone now current"', '1 cannot run here</span>', '12 of 311 laws run here, 298 trusted as recorded',
                      '207 laws parked in 16 classes', '24 zones offered to the search']) {
    if (!html.includes(want)) throw new Error(`the phases lack "${want}": ${html.slice(0, 3000)}`);
  }
  if ((html.match(/<tr class="dex-phase /g) || []).length !== 4 || html.indexOf('<b>1 \u00b7 verify</b>') > html.indexOf('<b>4 \u00b7 push</b>')) throw new Error('954: one row a phase in its order, the read in that took no time left out');
  map.render(page(timeline.map((p) => p.key === 'read' ? Object.assign({}, p, { elapsed_seconds: 42 }) : p)));
  const slowRead = getElementById('mapSync').innerHTML;
  if ((slowRead.match(/<tr class="dex-phase /g) || []).length !== 5 || !slowRead.includes('<b>1 \u00b7 read in</b>')
      || !slowRead.includes('as recorded: 298 trusted as recorded, 12 to run here, <b class=warn>1 cannot run here</b>')) {
    throw new Error(`954: a read in that took time is a phase of its own, with what it took in: ${slowRead.slice(0, 1200)}`);
  }
  map.render(page(timeline.map((p) => Object.assign({}, p, { unit: { read: 'laws', verify: 'laws', class: 'laws read at N=16,384', zone: 'zones', push: 'central laws' }[p.key],
    what: p.key === 'zone' ? 'each candidate zone searched, its couplings stepped and halved until its edges hold, or passed over' : `what ${p.key} does` }))));
  const said = getElementById('mapSync').innerHTML;
  for (const want of ['<b>3 \u00b7 zone</b><div class=dex-phase-what>each candidate zone searched, its couplings stepped and halved until its edges hold, or passed over</div>',
                      '7 of 24 <span class=muted>zones</span>', '<b>2 \u00b7 class</b><div class=dex-phase-what>what class does</div>', '4 of 4 <span class=muted>central laws</span>']) {
    if (!said.includes(want)) throw new Error(`939: a phase does not say what it does and what it counts: "${want}"`);
  }
  map.render(page(timeline));
  if (/dex-sync-seg|UTC|40%|\b1 unmatched\b/.test(html)) throw new Error(`no segmented bar, no time in UTC, no blended share, the law that cannot run not called unmatched: ${html.slice(0, 600)}`);
  if (html.includes('dex-sync-sizes')) throw new Error('a phase done folds its sizes away: the 12 seeds of a law that cannot run are never owed');
  if (!/<td>\d\d:\d\d<\/td><td class="muted dex-phase-note">dealt with: 4 searched/.test(html)) throw new Error('the phase under way says about when it ends, in local time');
  const groupsHtml = groupingHtml();
  for (const want of ['<b>7 of 24</b> class ranges dealt with: 4 searched (4 mapped), 3 passed over, 17 left', 'searching now: zone 4 (4 of 24)',
                      'laws, 311 in all: 207 parked, 8 in mapped zones, 3 on paper, 1 cannot run here, 41 in zones left, 51 central laws the dex recorded',
                      'zones, 7 of 24 dealt with: 4 searched (4 mapped), 3 passed over, 17 left, 2.04 an hour, about 8 h 18 min left']) {
    if (!groupsHtml.includes(want)) throw new Error(`the zoning lines lack "${want}": ${groupsHtml.slice(0, 1500)}`);
  }
  const early = JSON.parse(JSON.stringify(timeline));
  Object.assign(early[1], { state: 'under way', share: 0.917, done: 11, finished: null, left_seconds: 480, running: 3, by_record: 3, confirmed: 11 });
  for (const p of early.slice(2)) Object.assign(p, { state: 'not begun', share: 0, done: 0, began: null, finished: null, elapsed_seconds: null, left_seconds: null });
  Object.assign(early[2], { done: 260, of: 260, steps: [{ n: 4096, done: 260, of: 260 }, { n: 16384, done: 0, of: 0, seeds: 1, chosen: false }] });
  const live = Object.assign(JSON.parse(JSON.stringify(check)), { done: 310, finished: null,
    by_n: [{ n: 4096, seeds: 36, done: 33, running: 3, queued: 0, left_seconds: 480, rough: false, by_record: 3 }] });
  map.render(Object.assign(page(early), { sync: Object.assign({}, page(early).sync, { phases: [live, grouped] }) }));
  html = getElementById('mapSync').innerHTML;
  for (const want of ['class="dex-phase dex-phase-verify now current"', '11 of 12</td>', '<b class=live>3</b> running', '3 seeds priced from the dex\'s own timings',
                      'the 12 laws run here to be compared with the dex, by size; the 298 trusted as recorded are not run', '33 of 36',
                      'class="dex-phase dex-phase-class ahead"', '<span class=muted>not begun</span>',
                      'N=4,096: 260 of 260 already classed from the readings in \u00b7 N=16,384 on 1 seed: its laws chosen once the verify ends']) {
    if (!html.includes(want)) throw new Error(`a verify under way lacks "${want}": ${html.slice(0, 2600)}`);
  }
  const classRow = (/<tr class="dex-phase dex-phase-class[\s\S]*?<\/tr>/.exec(html) || [''])[0];
  if (/<b>\d+%<\/b>/.test(classRow) || classRow.includes('260 of 260</td>')) throw new Error(`938: a class phase not begun shows a share or a count of its own: ${classRow}`);
  const over = JSON.parse(JSON.stringify(timeline)).map((p) => Object.assign(p, { state: 'done', share: 1, left_seconds: 0 }));
  map.render(page(over));
  const doneRows = getElementById('mapSync').innerHTML.match(/<tr class="dex-phase [^"]*"/g) || [];
  if (doneRows.length !== 4 || !doneRows.every((r) => / done[" ]/.test(r)) || (getElementById('mapSync').innerHTML.match(/<span class=good>done<\/span>/g) || []).length !== 4) {
    throw new Error(`a sync every phase of which is done says so on every row: ${doneRows.join(' ')}`);
  }
});

check('1075, 1081: the Dex page opens on one strip of six steps from the import to the heal, the step at work lit, the phases folded under it, the dex\u2019s writing no step', () => {
  const map = sandbox.GSD_MAP;
  const timeline = [
    { key: 'read', name: 'import', state: 'done', share: 1, done: 614, of: 614, elapsed_seconds: 0 },
    { key: 'verify', name: 're-run', state: 'done', share: 1, done: 299, of: 299, confirmed: 299, trusted: 315 },
    { key: 'class', name: 'classify', state: 'under way', share: 0.4, done: 40, of: 100, began: '2026-12-12T21:30:00Z', elapsed_seconds: 600, left_seconds: 900,
      steps: [{ n: 4096, done: 352, of: 352 }, { n: 16384, done: 40, of: 100, seeds: 3, chosen: true }] },
    { key: 'zone', name: 'bounds', state: 'not begun', share: 0, done: 0, of: 0 },
    { key: 'push', name: 'push', state: 'not begun', share: 0, done: 0, of: 0 }];
  const strip = { contract: 'gsd-dex-strip-2', current: 'classify', now: ['classify', 'heal'], steps: [
    { step: 'import', key: 'read', kind: 'phase', state: 'done', share: 1, done: 614, of: 614, what: 'the dex taken in' },
    { step: 're-run', key: 'verify', kind: 'phase', state: 'done', share: 1, done: 299, of: 299, what: 'the laws run again' },
    { step: 'classify', key: 'class', kind: 'phase', state: 'under way', share: 0.4, done: 40, of: 100, what: 'each law classed at 4,096 and 16,384' },
    { step: 'bounds', key: 'zone', kind: 'phase', state: 'not begun', share: 0, done: 0, of: 0, what: 'each zone searched' },
    { step: 'push', key: 'push', kind: 'phase', state: 'not begun', share: 0, done: 0, of: 0, what: 'the central laws pushed' },
    { step: 'heal', key: "healing of the law's own space", kind: 'central', state: 'under way', share: 0.67, done: 47, held: 45, settled: 2, pushed: 4, of: 70, owed: 120, under_way: 6, waits: 3,
      cannot: [{ law: 'ab12cd34ef56aa'.padEnd(64, '7'), n: 16384, seed: 20, why: 'its replay failed for good: exception:ValueError' }],
      sizes: [1024, 4096, 16384], seeds: 6, unit: 'central laws', what: "healing of the law's own space: a law's own end state and a damaged copy" }] };
  const page = (s) => Object.assign({}, FOCUS_PAGE, { strip: s, sync: { contract: 'gsd-dex-groups-4', level: 16384, seeds: 3, running: 0, phases: [], timeline } });
  map.render(page(strip));
  const html = getElementById('mapStrip').innerHTML;
  const names = [...html.matchAll(/<b>(\d) · ([^<]+)<\/b>/g)].map((m) => m[2]);
  if (names.join('|') !== 'import|re-run|classify|bounds|push|heal') throw new Error(`the strip's steps are out of order: ${names.join('|')}`);
  if (/dex written|being written now|<span class=good>written<\/span>/.test(html)) throw new Error('1081: the strip still draws the writing of the dex as a step');
  for (const want of ['class="dex-step dex-step-now current" title="each law classed at 4,096 and 16,384"', '40 of 100', '45 of 70',
                      'class="dex-step dex-step-ahead" title="each zone searched"', '<span class=muted>not begun</span>',
                      '<b>classify now</b>: N=4,096: 352 of 352 · N=16,384 on 3 seeds: 40 of 100',
                      '<b>heal now</b>: 45 of 70 central laws hold it at N=1,024, 4,096, 16,384 on 6 seeds · 120 seed readings owed, <b class=live>6</b> under way, 3 sizes waiting for the law\'s own seeds (4 laws put on the push list for them)',
                      '2 settled with a reading that cannot be made', 'ab12~77777777~7777 N=16,384 seed 20: its replay failed for good: exception:ValueError']) {
    if (!html.includes(want)) throw new Error(`the strip lacks "${want}": ${html.slice(0, 2400)}`);
  }
  if ((html.match(/class="dex-step /g) || []).length !== 6) throw new Error('one step a box of the strip');
  const synced = getElementById('mapSync').innerHTML;
  if (!synced.includes('<details class=dex-fold id=dexPhasesFold><summary') || !synced.includes('<b>2 · classify</b>')) {
    throw new Error(`the phases wait folded under the strip: ${synced.slice(0, 800)}`);
  }
  getElementById('dexPhasesFold').open = true;
  map.render(page(strip));
  if (!getElementById('mapSync').innerHTML.includes('<details class=dex-fold id=dexPhasesFold open>')) throw new Error('the phases folded open stay open when the page is polled again');
  if (!getElementById('mapStrip').innerHTML.includes('<b>classify now</b>')) throw new Error('the strip survives a poll');
  map.render(page(Object.assign({}, strip, { current: null, now: [], steps: strip.steps.map((s) => Object.assign({}, s, { state: 'done', share: 1 })) })));
  if (!getElementById('mapStrip').innerHTML.includes('every step done')) throw new Error('a strip with every step done says so');
  map.render(page({ error: 'KeyError: entries' }));
  if (!getElementById('mapStrip').innerHTML.includes('the steps could not be read: KeyError: entries')) throw new Error('a strip that could not be read says why');
});

check('1094: the Dex page says when the dex and the listed laws are done and how far the run again matches, and Top shows it by class', () => {
  const map = sandbox.GSD_MAP, top = sandbox.GSD_TOP, at = (hours) => new Date(Date.now() + hours * 3600000).toISOString();
  const eta = { dex_ends_utc: at(40), list_ends_utc: at(60), dex_seconds: 40 * 3600 * 16, list_seconds: 20 * 3600 * 16, workers: 16, guessed: [16384, 65536], words: 'each size timed from its own seeds' };
  const soFar = { laws: 7, matching: 6, differ: ['ab12cd34ef56aa'.padEnd(64, '0')], to: { 64: 7, 4096: 5 } };
  const steps = [{ step: 're-run', key: 'verify', kind: 'phase', state: 'under way', share: 0.2, done: 1, of: 710, what: 'the laws run again' },
    { step: 'the listed laws', key: 'listed', kind: 'list', state: 'under way', share: 0.04, done: 2, of: 350, read_to: { 64: 40 }, ended: 0, what: 'the laws the design lists' }];
  const inTurn = { n: 256, held: 3, by: 'its comparison with the dex', words: 'every law of the dex runs a size', quiet: { seconds: 1500, usual_seconds: 300, running: 16 }, sizes: [
    { n: 64, state: 'done', laws: 710, of: 710, seeds_left: 0, took_seconds: 190, expected_seconds: 240 },
    { n: 256, state: 'now', laws: 410, of: 710, seeds_left: 900, ends_utc: at(0.5), left_seconds: 1800, expected_seconds: 1200, began: at(-0.3), late: { takes_seconds: 2880, expected_seconds: 1200, times: 2.4 } },
    { n: 1024, state: 'ahead', laws: 0, of: 710, seeds_left: 2130, guessed: true, ends_utc: at(30), left_seconds: 5400 }] };
  const sync = { contract: 'gsd-dex-groups-4', level: 4096, seeds: 3, running: 16, phases: [], eta, so_far: soFar, in_turn: inTurn,
                 timeline: [{ key: 'verify', name: 're-run', state: 'under way', share: 0.2, done: 1, of: 710, running: 16, so_far: soFar }] };
  map.render(Object.assign({}, FOCUS_PAGE, { sync, strip: { contract: 'gsd-dex-strip-2', current: 're-run', now: ['re-run'], steps } }));
  const html = getElementById('mapStrip').innerHTML, plain = html.replace(/<[^>]+>/g, '');
  if (!/1 · re-run20% of its work, 1 of 710 finisheddone about (Sun|Mon|Tue|Wed|Thu|Fri|Sat) \d\d:\d\d, 40 h left2 · the listed laws4.0% of its work, 2 of 350 finisheddone about (Sun|Mon|Tue|Wed|Thu|Fri|Sat) \d\d:\d\d, 60 h left/.test(plain)) {
    throw new Error(`each step of the strip does not say when it is done: ${plain}`);
  }
  if (!/N=64 ✓ 3 min · N=256 410 of 710 laws, done about ((Sun|Mon|Tue|Wed|Thu|Fri|Sat) )?\d\d:\d\d, 3 being compared with the dex · N=1,024 ~(Sun|Mon|Tue|Wed|Thu|Fri|Sat) \d\d:\d\d/.test(plain)) {
    throw new Error(`the sizes are not one line, the one open now with its laws and its end: ${plain}`);
  }
  for (const want of ['N=256 is taking 2.4 times as long as expected: 48 min instead of 20 min', 'no seed has ended for 25 min, one usually takes 5 min; 16 are running']) {
    if (!plain.includes(want)) throw new Error(`a size past its expected time is not said: ${plain}`);
  }
  if (map.turnLine(null) !== '' || map.warnLine({ sizes: [inTurn.sizes[0]], quiet: null }) !== '') throw new Error('a study within its expected times says nothing of it');
  for (const want of ['6 laws match the dex so far, 5 of 710 through N=4,096, 1 differ:', '16 running']) {
    if (!plain.includes(want)) throw new Error(`the run again lacks "${want}": ${plain}`);
  }
  const write = (spent, steps) => map.dexLine({ dex: { path: '/x/dex_194.zip', counts: {}, steps, writing: { step: 'own', index: 1, of: 3, words: 'the dex', started: Date.now() / 1000 - spent } } }).replace(/<[^>]+>/g, '');
  if (!/so far, about 30 s left by the last one/.test(write(10, { own: 38, archive: 2 })) || !/so far, 5\.\d times as long as the last one \(40 s\)/.test(write(203, { own: 38, archive: 2 })) || /left by|times as long/.test(write(10, undefined))) {
    throw new Error(`a dex being written does not say how long it still takes: ${write(10, { own: 38, archive: 2 }).slice(0, 600)}`);
  }
  if (map.soFarLine({ laws: 0 }, 5) !== '') throw new Error('with nothing to say, nothing is drawn');
  if (!/^(Sun|Mon|Tue|Wed|Thu|Fri|Sat) \d+\.\d+\. \d\d:\d\d$/.test(map.dayClock(at(24 * 9)))) throw new Error('an end more than six days off carries its date');
  const zone = { zone: 3, law: 'cd'.repeat(32), status: 'member', laws: 4, recorded_to: 1048576, here_to: null, terms: [] };
  const page = (again) => ({ focus: true,
    register: { zones: [], classes: [{ name: 'ELLLLLLL', laws: 4, central: null, zones: [zone], run_again: again }], unclassed: [], unclassed_run_again: null } });
  const held = top.data;
  top.render(page({ laws: 4, n: 4096, at: 3, ended: 0, matched_to: 4096, differ: 1 }));
  const board = getElementById('topRegister').innerHTML, words = board.replace(/<[^>]+>/g, ' ');
  for (const want of ['3 of 4 laws at N=4,096', '1 differ from the dex']) if (!words.includes(want)) throw new Error(`Top lacks "${want}": ${words.slice(0, 900)}`);
  if (/id=topAgain|40 h left/.test(board)) throw new Error('1133: how far the check is stands on the Dex page alone');
  if (+top.boardRows(page({ laws: 4, n: 4096, at: 3, ended: 0, matched_to: 4096, differ: 0 }).register)[0].here_to !== 4096) throw new Error('a class is verified up to the size its runs matched at');
  top.render(page({ laws: 4, n: null, at: 0, ended: 0, matched_to: null, differ: 0 }));
  if (!getElementById('topRegister').innerHTML.includes('0 of 4 laws so far')) throw new Error('a class none of whose laws has run says so');
  if (held) top.render(held);
});

check('1092: a study that lists its laws shows, size by size, what their starts became, the skip rule so far and the classes; 1093: the laws of its dex beside them', () => {
  const map = sandbox.GSD_MAP;
  const behaviours = { contract: 'gsd-behaviour-list-1', laws: 4, other_words: {},
    words: { 1024: { empty: 8, 'a line': 16, dark: 8 }, 4096: { empty: 8, 'a line': 12, dark: 4 }, 65536: { empty: 8, 'a line': 7, dark: 1 } },
    kept: [{ n: 1024, to: 65536, same: 15, starts: 16, share: 0.9375 }, { n: 4096, to: 65536, same: 15, starts: 16, share: 0.9375 }],
    classes: { 1024: { laws: 4, classes: 3, once: 2, named: [['LLLLLLLL', 2], ['EEEEEEEE', 1], ['DDDDDDDD', 1]] }, 4096: { laws: 3, classes: 3, named: [['LLLLLLLL', 1], ['EEEEEEEE', 1], ['LLLLDDDD', 1]] }, 65536: { laws: 3, classes: 2, named: [['LLLLLLLD', 2], ['EEEEEEEE', 1]] } },
    main: { rule: 'sharp', starts: 16, wrong: 1, laws: 2, laws_wrong: 1, share_wrong: 0.0625, said: 'a line only where its reach more than doubled', exceptions: [{ law: 'ab12cd34ef56aa', campaign: '1', label: 'S194-C1-G7', start: 'tesseract', word: 'a line', end: 'dark' }] },
    plain: { rule: 'plain', starts: 16, wrong: 1 } };
  const steps = [{ step: 'the listed laws', key: 'listed', kind: 'list', done: 3, ended: 1, of: 4, share: 0.6, state: 'under way', read_to: { 1024: 4, 4096: 3, 65536: 2 }, what: 'the laws the design lists' }];
  const page = Object.assign({}, FOCUS_PAGE, { strip: { contract: 'gsd-dex-strip-2', steps, current: 'the listed laws', now: ['the listed laws'] }, behaviours, sync: null });
  map.render(page);
  const html = getElementById('mapStrip').innerHTML, text = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  for (const want of ['1 \u00b7 the listed laws', '3 of 4', 'the listed laws now : laws read so far: 4 at N=1,024, 3 at N=4,096, 2 at N=65,536; 1 ended below N=65,536', 'the list of behaviours', 'no start did anything else', 'same at 65,536 94% of 16', 'wrong on 1 of 16 starts (6.3%) so far',
                      'the 1 it got wrong', 'a line at 4,096, dark at 65,536', 'the 5 classes', '2 in 3 laws']) {
    if (!text.includes(want)) throw new Error(`1092: the list lacks "${want}": ${text.slice(0, 2600)}`);
  }
  if (!/<a class="candidate-link map-law" href="[^"]*ab12cd34ef56aa/.test(html)) throw new Error('1092: a wrong call links to its law');
  const first = html.slice(html.indexOf('id=listClasses')).match(/title="[a-z0-9]+ start: [a-z ]+"/g).slice(0, 8);
  if (first[0] !== 'title="empty start: a line"' || first[1] !== 'title="random start: a line"' || first[7] !== 'title="tesseract start: dark"') throw new Error(`1092: a class is its eight starts in their order, the most common at the largest size first: ${first}`);
  if (!getElementById('mapSync').innerHTML.includes('no dex read in yet') || !getElementById('mapSync').innerHTML.includes('every law of it runs again here beside the list')) throw new Error('1093: a study that lists its laws says what a dex put into its import folder is for');
  if (text.includes('no study had read at 65,536')) throw new Error('1093: a list alone is judged whole, so nothing is said of which laws');
  const withDex = Object.assign({}, behaviours, { laws: 714, judged_on: 492, parts: [{ part: 'the list', laws: 4 }, { part: 'the dex', laws: 710 }] });
  const check = { key: 'check', title: 'every law run again to N=65,536', done: 5, of: 710, run_here: 710, carried: 0, cannot: 0, counts: { confirmed: 4, unmatched: 1 }, matched_to: { 4096: 3, 65536: 1 }, by_n: [] };
  const import_ = { step: 'import', key: 'read', kind: 'phase', done: 710, of: 710, share: 1, state: 'done', what: 'taken in' };
  map.render(Object.assign({}, page, { strip: { contract: 'gsd-dex-strip-2', steps: [import_, ...steps], current: 'the listed laws', now: [] }, behaviours: withDex, sync: { phases: [check], timeline: [], register: null } }));
  const both = getElementById('mapStrip').innerHTML.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  for (const want of ['1 \u00b7 import', '2 \u00b7 the listed laws', '714 laws (the list 4, the dex 710)', 'the bar is 1%, on the 492 laws no study had read at 65,536 before']) {
    if (!both.includes(want)) throw new Error(`1093: the list beside a dex lacks "${want}": ${both.slice(0, 1600)}`);
  }
  if ((getElementById('mapStrip').innerHTML.match(/class="dex-step /g) || []).length !== 2) throw new Error('1094: a bar a step, none a size');
  const matched = getElementById('mapSync').innerHTML.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  if (!matched.includes('matched up to N=4,096: 3 , N=65,536: 1 laws')) throw new Error(`1093: a confirmed law says up to which N: ${matched.slice(0, 900)}`);
  if (getElementById('mapSync').innerHTML.includes('candidate zones')) throw new Error('1093: no zones are counted where the study takes none');
  map.render(Object.assign({}, page, { behaviours: Object.assign({}, behaviours, { other_words: { 'a torus': 2 }, main: { starts: 0 } }) }));
  const later = getElementById('mapStrip').innerHTML.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  if (!later.includes('a torus 2: not on the list') || !later.includes('no start read at 1,024, 4,096 and 65,536 yet')) throw new Error(`1092: a word outside the six is said, and a rule with nothing to judge says so: ${later.slice(0, 900)}`);
  map.render(Object.assign({}, FOCUS_PAGE, { behaviours: null }));
  if (getElementById('mapStrip').innerHTML.includes('the list of behaviours')) throw new Error('1092: a study with no list draws none');
});

checkAsync('1076: a fold of the Dex page is read when it opens: the payload carries its count, its rows come from /api/focus/fold', async () => {
  const map = sandbox.GSD_MAP, sys = sandbox.GSD_SYSTEM, originalGet = sys.getJson, asked = [];
  const ended = [{ law: 'ac'.repeat(32), of: '15', label: 'S190-C1-G9', stage: 'mapped', region: 'Z9', why: 'its boundaries halved' }];
  const page = Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { done: [], queue: [] }), folded: { done: 1, queue: 7 } });
  const settle = async () => { for (let i = 0; i < 60; i += 1) await new Promise((r) => setImmediate(r)); };
  try {
    sys.getJson = (p) => { asked.push(p); return Promise.resolve(/name=done/.test(p) ? { contract: 'gsd-focus-folds-1', name: 'done', count: 1, rows: ended } : { rows: [] }); };
    getElementById('dexFoldDone').open = false;
    getElementById('dexFoldQueue').open = false;
    map.render(page);
    await settle();
    if (getElementById('mapDoneCount').textContent !== '(1)' || getElementById('mapQueueCount').textContent !== '(7)') {
      throw new Error(`1076: a folded list keeps its count: ${getElementById('mapDoneCount').textContent} and ${getElementById('mapQueueCount').textContent}`);
    }
    if (!getElementById('mapDone').innerHTML.includes('1 row, read when this opens')) throw new Error(`1076: a closed fold says how many rows it holds: ${getElementById('mapDone').innerHTML}`);
    if (asked.length) throw new Error(`1076: a closed fold is not read: ${asked.join(', ')}`);
    getElementById('dexFoldDone').open = true;
    map.render(page);
    await settle();
    if (asked.join(', ') !== '/api/focus/fold?name=done') throw new Error(`1076: an open fold is read, and only it: ${asked.join(', ')}`);
    if (!getElementById('mapDone').innerHTML.includes('its boundaries halved')) throw new Error(`1076: the rows read are drawn in the fold: ${getElementById('mapDone').innerHTML}`);
    map.render(page);
    await settle();
    if (asked.length !== 1) throw new Error(`1076: a fold is read once for each payload: ${asked.length} reads`);
    map.render(Object.assign({}, page));
    await settle();
    if (asked.length !== 2) throw new Error(`1076: an open fold is read again with each new payload: ${asked.length} reads`);
    getElementById('dexFoldDone').open = false;
    map.render(page);
    await settle();
    if (!getElementById('mapDone').innerHTML.includes('read when this opens')) throw new Error('1076: a fold closed again lets its rows go');
  } finally {
    sys.getJson = originalGet;
    getElementById('dexFoldDone').open = false;
    map.render(FOCUS_PAGE);
  }
});

check('919: a term named by its number carries the term\u2019s chip as the law\u2019s title card draws it', () => {
  const map = sandbox.GSD_MAP;
  const terms = [{ op: 'degree_anchor', params: { k: 3 }, coeff: { c0: 3.85785 } }, { op: 'edge_count', params: {}, coeff: { c0: -6.36824 } },
                 { op: 'triangle_count', params: {}, coeff: { c0: 0.581087 } }];
  const row = (label, part) => ({ role: 'zone', part, terms, campaign: '10', law: label.padEnd(64, '0'), label, home: '10',
                                  sizes: [64, 256, 1024, 4096], seeds: 3, planned: 12, done: 3, running: 1, queued: 0,
                                  now: [{ n: 4096, runs: [['bcc', 0]] }], seconds: 12, started_utc: '2026-12-01T16:29:20Z', progress: 0.3 });
  const laws = [row('S183-C10-G2008', 'a step, term 2 c0 up 120%, read to N=4,096'), row('S183-C10-G2925', 'degree_anchor k=20 off, read to N=4,096'),
                Object.assign(row('S183-C10-G591', 'the centre, read where its steps are, to N=4,096'), { terms: [] })];
  const running = laws.map((r) => Object.assign({}, r, { n: 4096, seed: 0 }));
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: Object.assign({}, ZONE_NOW, { laws, running }) }));
  const working = getElementById('mapWorking').innerHTML;
  const step = working;
  if (!/a step, term 2 <span class="gsd-term-chip gsd-term-negative"[^>]*title="[^"]*edge_count[^"]*">.*?<b>edge<\/b>.*? c0 up 120%/.test(step)) {
    throw new Error(`the step does not say which term its "term 2" is: ${step.slice(0, 700)}`);
  }
  const off = working;
  if (!/<b>degree anchor<\/b><\/span><span class="muted dex-term-param">k=20<\/span> off, read to/.test(off)) {
    throw new Error(`a term switched off is not drawn as its chip with its k: ${off.slice(0, 700)}`);
  }
  if (!working.includes('<td>the centre, read where its steps are, to N=4,096</td>')) throw new Error('a row that names no term is left as it is');
  if ((working.match(/a step, term 2 <span class="gsd-term-chip/g) || []).length !== 2) throw new Error('both tables of the work list name the term');
});

check('909: the Dex page opens on a short sync, the work in two kinds, and the dex consolidated into candidate zones, each with its light', () => {
  const map = sandbox.GSD_MAP;
  const header = String(getElementById('gsdSystemHeader').innerHTML);
  if (!/>Dex<\/a>/.test(header) && !/data-gsd-page="map"[^>]*>Dex</.test(header)) throw new Error(`the nav does not read Dex: ${header.slice(0, 600)}`);
  const sync = { contract: 'gsd-dex-groups-2', level: 4096, seeds: 3, running: 6, host: 'AMD Ryzen 9 9950X3D, 16 cores, 32 threads, 92 GiB',
    phases: [
      { key: 'check', title: 'every law run again to N=4,096 and compared, chain by chain', done: 141, of: 231, counts: { confirmed: 141, denied: 0, unmatched: 0 },
        spent_seconds: 18000, began: '2026-11-28T15:43:59Z', finished: null,
        by_n: [{ n: 1024, seeds: 693, done: 600, running: 0, queued: 3, left_seconds: 600, rough: false },
               { n: 4096, seeds: 693, done: 440, running: 6, queued: 20, left_seconds: 15180, rough: false }] },
      { key: 'grouped', title: 'every law grouped by the trend of its four probes over its three highest sizes, to N=4,096', done: 141, of: 231, zones: 60, classes: 44, alone: 49,
        differs: 0, compared: 0, finished: null }] };
  sync.phases[0].run_here = 231;
  const phase = (key, name, state, more) => Object.assign({ key, name, state, share: state === 'done' ? 1 : 0, done: 0, of: 0,
    began: state === 'not begun' ? null : '2026-11-28T15:43:59Z', finished: state === 'done' ? '2026-11-28T15:43:59Z' : null,
    elapsed_seconds: state === 'not begun' ? null : 0, left_seconds: state === 'done' ? 0 : null }, more);
  sync.timeline = [phase('read', 'read in', 'done', { done: 231, of: 231, mode: 'every law', run_here: 231, carried: 0 }),
                   phase('verify', 'verify', 'under way', { done: 141, of: 231, share: 141 / 231, elapsed_seconds: 18000, left_seconds: 2630, running: 6, confirmed: 141, trusted: 0 }),
                   phase('class', 'class', 'not begun'), phase('zone', 'zone', 'not begun'), phase('push', 'push', 'not begun')];
  map.render(Object.assign({}, FOCUS_PAGE, { sync }));
  let html = getElementById('mapSync').innerHTML;
  for (const want of ['<b>1 \u00b7 verify</b>', '<b>61%</b>', '141 of 231</td>', '141 confirmed by recorded counters', '60 candidate zones',
                      '44 classes', '49 laws alone', '<b class=live>6</b> running', 'AMD Ryzen 9 9950X3D', '<td>4,096</td>', '440 of 693', '4.2 h',
                      'no run needed: read from what the check measured', 'dex-phase-bar live']) {
    if (!html.includes(want)) throw new Error(`the sync lacks "${want}": ${html.slice(0, 1600)}`);
  }
  if (/>part</.test(html) || /scores|claims/.test(html)) throw new Error('909: the sync has no part column and no score read again');
  if ((html.match(/<tr class="dex-phase /g) || []).length !== 4 || html.includes('dex-sync-seg')) throw new Error('929, 954: one row a phase, the read in that took no time left out, and no segmented bar');
  if (html.includes('dexRegister')) throw new Error('a folder that says nothing of how its dex was taken shows no line for it');
  const done = JSON.parse(JSON.stringify(sync));
  Object.assign(done.phases[0], { done: 231, finished: '2026-11-28T16:33:51Z', counts: { confirmed: 230, denied: 0, unmatched: 1 },
                                  by_n: done.phases[0].by_n.map((r) => Object.assign(r, { done: r.seeds, running: 0, queued: 0, left_seconds: 0 })) });
  Object.assign(done.phases[1], { done: 231, zones: 116, classes: 94, alone: 97, finished: '2026-11-28T16:34:10Z' });
  done.timeline = done.timeline.map((p) => Object.assign(p, { state: 'done', share: 1, left_seconds: 0, finished: '2026-11-28T16:33:51Z' }));
  done.running = 0;
  map.render(Object.assign({}, FOCUS_PAGE, { sync: done }));
  html = getElementById('mapSync').innerHTML;
  if ((html.match(/<span class=good>done<\/span>/g) || []).length !== 4 || html.includes('dex-sync-sizes')) {
    throw new Error(`a sync done says so and folds its sizes away: ${html.slice(0, 900)}`);
  }
  const recorded = JSON.parse(JSON.stringify(done));
  recorded.register = { mode: 'as recorded', words: 'read in as recorded: no law run again', why: 'the same science, and every chain it names a host for ran on this host model (0ffb4c1e3a1e)', held: 231, verifying: 2,
                        verified: { 'to the bit': 3, "within the probes' tolerances": 1, otherwise: 1 } };
  Object.assign(recorded.phases[0], { title: 'read in as recorded: the same science on this host model, no law run again', run_here: 4, carried: 227, counts: { confirmed: 4, denied: 0, unmatched: 0, carried: 227 }, by_n: [] });
  Object.assign(recorded.phases[1], { as_recorded: 227, awaiting_probes: 2, differs: 5, differs_beyond: 1, compared: 4 });
  map.render(Object.assign({}, FOCUS_PAGE, { sync: recorded }));
  html = getElementById('mapSync').innerHTML;
  for (const want of ['227 trusted as recorded, not run here', '4 of 231 laws run here, 227 trusted as recorded',
                      'id=dexRegister', 'how the dex was read in: as recorded', '5 zones read again here', '3 with matching counters', '1 within the probes', '1 read otherwise', '>2</b> being read again now',
                      'data-map-do=verify_again', 'verify again: one reading a zone', '227 as the dex recorded them', '2 wait for their probes',
                      '5 read otherwise than the dex recorded, 1 beyond the probes']) {
    if (!html.includes(want)) throw new Error(`918: a dex read in as recorded lacks "${want}": ${html.slice(0, 2400)}`);
  }
  const button = { getAttribute: (name) => (name === 'data-map-do' ? 'verify_again' : null) };
  if (JSON.stringify(map.bodyFor(button)) !== '{"do":"verify_again"}') throw new Error('the button asks to verify again');
  if (map.doneNote({ do: 'verify_again' }, { verify_again: { released: 37, zones: 40 } }) !== '37 zones of 40 set to run one reading again here') throw new Error('the page says what the button did');
  map.render(Object.assign({}, FOCUS_PAGE, { sync: null }));
  if (!getElementById('mapSync').innerHTML.includes('nothing to sync')) throw new Error('a folder with no dex says there is nothing to sync');
  const strip = (cells) => ['empty', 'given', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'].map((name, i) => [name].concat(cells[i]));
  const NO = ['none', null];
  const OFF = (state) => [state, [0, 0, 0, 0], null, null, null];
  const bar = (cells) => ['empty', 'given', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'].map((name, i) => [name].concat(cells[i]));
  const groups = { contract: 'gsd-dex-groups-2', n: 4096, sizes: [256, 1024, 4096], ladder: [64, 256, 1024, 4096], campaign: '8', laws: 5, families: 2, alone: 1, searched: 1, searching: 2,
    classes: [{ number: 1, laws: 3, families: 1 }, { number: 2, laws: 1, families: 1 }, { number: 3, laws: 1, families: 1 }], differs: [],
    zones: [{ number: 1, class: 1, laws: ['a1'.repeat(32), 'a2'.repeat(32), 'a3'.repeat(32)], codes: { ['a1'.repeat(32)]: 'S178-C15-G2302' },
              terms: ['degree_anchor k=7', 'induced_square_count'], dynamics: 'zero temperature', best: 27, status: 'searched', region: 'Z1', alike: 2,
              central: { law: 'ce'.repeat(32), of: '5', label: 'S180-C5-G40' },
              bar: bar([OFF('empty'), OFF('moved'), ['unmoved', [0, 2, 4, 4], 2.01, '2', null], OFF('moved'), ['moved', [0, 0, 2, 3], 3.0, null, [2.5, 3.4]],
                        OFF('cap'), OFF('moved'), ['moved', [0, 0, 0, 1], 4.3, '4-5', null]]),
              strip: strip([['empty', NO, NO, NO, NO], ['moved', NO, NO, NO, NO], ['unmoved', ['steady', 2.01], ['steady', 2.0], NO, ['steady', 2.02]], ['moved', NO, NO, NO, NO],
                            ['moved', ['rising', 3.1], ['falling', 2.9], ['turning', 3.0], ['lost', null]], ['cap', NO, NO, NO, NO], ['moved', NO, NO, NO, NO],
                            ['moved', ['appears', 3.9], NO, NO, NO]]) },
            { number: 2, class: 2, laws: ['b1'.repeat(32)], codes: { ['b1'.repeat(32)]: 'S176-C6-G3562' }, terms: ['degree_cube_sum'], dynamics: 'finite temperature',
              best: 38, status: 'searching', strip: strip(Array(8).fill(['moved', NO, NO, NO, NO])) },
            { number: 3, class: 3, laws: ['c1'.repeat(32), 'c2'.repeat(32)], codes: {}, terms: ['square_count'], dynamics: 'zero temperature', best: 1,
              status: 'waiting', strip: strip(Array(8).fill(['empty', NO, NO, NO, NO])) }] };
  map.render(Object.assign({}, FOCUS_PAGE, { groups }));
  const g = groupingHtml();
  for (const want of ['<b>1 of 3</b> class ranges dealt with: 1 searched', 'searching zone 2 now', '5 laws in 2 term sets', '2 class ranges of more than one law holding 5',
                      'class=dex-spectrum', 'dex-state-unmoved', 'dex-state-cap', 'square start: unmoved, d_s steady at 2.01, d_V steady at 2, d_w steady at 2.02',
                      'empty start: empty, no probe reads', 'cubic start: moved, d_s rising at 3.1, d_V falling at 2.9, d_B turning at 3, d_w lost',
                      'each probe\'s trend over N=256, 1,024, 4,096', 'class="dex-trend-rising"', '>\u2191</i>', '>\u2193</i>', '>~</i>', '>+</i>', '>\u00d7</i>',
                      '>e</i>', '>c</i>', 'searched as Z1', 'being searched', sandbox.GSD_SYSTEM.lawName('a1'.repeat(32)), 'the 1 laws alone', 'a law\'s light', '<div class=dex-bar-line><span class=dex-bar>', 'its light, by probe and by size', 'the same light by size: 4 blocks, N=64, 256, 1,024, 4,096',
                      'background:#F2D935;opacity:1.00', 'square at N=1,024: 4 of 4 probes read', '>2.0</b> <small class=muted>\u22482</small>',
                      '>2.5\u22603.4</b>', '<small class=muted>4\u20135</small>', 'they read 2.5 to 3.4, more than a quarter apart', sandbox.GSD_SYSTEM.lawName('ce'.repeat(32)) + '</a></b> <span class=muted>its central law</span>',
                      '<details class=dex-zone-folded id="dexFolded1"><summary>3 laws folded into Z1, 2 read alike to its centre</summary>',
                      '<details class=dex-groups-alone id=dexGroupsAlone>', '/law/' + 'a1'.repeat(32) + '?campaign=8']) {
    if (!g.includes(want)) throw new Error(`the consolidated dex lacks "${want}": ${g.slice(0, 1800)}`);
  }
  map.render(Object.assign({}, FOCUS_PAGE, { groups: Object.assign({}, groups, { differs: [{ law: 'a2'.repeat(32), code: 'S178-C15-G9',
    where: [{ start: 'cubic', what: 'd_s', recorded: 3.1, read: null }] }] }) }));
  if (!groupingHtml().includes('cubic d_s: recorded 3.1, read nothing')) throw new Error('a law read otherwise than the dex recorded says where');
  getElementById('dexGroupsAlone').open = true;
  map.render(Object.assign({}, FOCUS_PAGE, { groups }));
  if (!groupingHtml().includes('<details class=dex-groups-alone id=dexGroupsAlone open>')) throw new Error('the laws alone fold back when the page is drawn again (180: within a second)');
  const starts = (cells) => ['empty', 'given', 'square', 'triangular', 'cubic', 'bcc', 'fcc', 'tesseract'].map((name, i) => [name].concat(cells[i]));
  const DARK = ['dark', 'thinned', 'nothing', null, []];
  const classed = Object.assign({}, groups, { contract: 'gsd-dex-groups-3', conditions: 'gsd-conditions-1', offered: 2,
    parked: { zones: 1, laws: 2, classes: 1 },
    classes: [{ number: 1, name: 'changes tesseract, keeps bcc', role: 'changes', role_words: 'changes a lattice, which then reads another dimension',
                laws: 3, families: 1, term_sets: ['degree_anchor k=7, induced_square_count'], zones: [1], offered: [1], parked: null, moves: 3,
                of: 'a1'.repeat(32), code: 'S178-C15-G2302',
                starts: starts([['empty', 'nothing', 'nothing', null, []], DARK, DARK, DARK, DARK, ['kept', 'thinned', 'its own', 3.05, []], DARK,
                                ['another', 'thinned', 'another', 4.2, ['rising']]]) },
              { number: 2, name: 'makes a line from every start', role: 'line', role_words: 'makes a line from empty or random', laws: 1, families: 1,
                term_sets: ['degree_cube_sum'], zones: [2], offered: [2], parked: null, moves: 0, of: 'b1'.repeat(32), code: 'S176-C6-G3562',
                starts: starts(Array(8).fill(['a line', 'thinned', 'a line', 1.0, []])) },
              { number: 3, name: 'keeps triangular', role: 'keeps', role_words: 'keeps a lattice it was given', laws: 2, families: 1,
                term_sets: ['square_count'], zones: [3], offered: [], parked: 'a lattice kept: no zone drawn, no search, no central law, no push',
                moves: 0, of: 'c1'.repeat(32), code: 'S176-C12-G9',
                starts: starts([['empty', 'nothing', 'nothing', null, []], DARK, DARK, ['kept', 'untouched', 'its own', 2.0, ['early']], DARK, DARK, DARK, DARK]) }],
    zones: groups.zones.map((z, i) => Object.assign({}, z, { name: ['changes tesseract, keeps bcc', 'makes a line from every start', 'keeps triangular'][i],
      role: ['changes', 'line', 'keeps'][i], status: i === 2 ? 'parked' : z.status,
      parked: i === 2 ? 'a lattice kept: no zone drawn, no search, no central law, no push' : null,
      starts: i === 0 ? starts([['empty', 'nothing', 'nothing', null, []], DARK, DARK, DARK, DARK, ['kept', 'thinned', 'its own', 3.05, []], DARK,
                                ['another', 'thinned', 'another', 4.2, ['rising']]]) : undefined })) });
  map.render(Object.assign({}, FOCUS_PAGE, { groups: classed }));
  const c = groupingHtml();
  for (const want of ['<b>1 of 2</b> class ranges dealt with: 1 searched', '<b>2</b> laws parked in 1 classes: no zone, no search, no push',
                      'bcc start: kept (thinned, reads its own at 3.05)', 'tesseract start: another (thinned, reads another at 4.2); rising',
                      'class="dex-cond dex-cond-kept" style="background:#7746E0"', '>K</i>', '>A</i>', 'a class that keeps a lattice is parked',
                      '<td title="alike laws over all term sets share a class">changes tesseract, keeps bcc</td>', 'the 1 laws alone']) {
    if (!c.includes(want)) throw new Error(`913: the classed dex lacks "${want}": ${c.slice(0, 2400)}`);
  }
  if (c.includes('dexFolded3') || /<tr class="dex-zone-parked">/.test(c)) throw new Error('913: a parked zone is not drawn among the zones offered to the search');
  if (/dex-classes|dexGroupingClasses/.test(c)) throw new Error('1126: the classes are the Dex page\u2019s own list, not a table of the work\u2019s page');
  const parkedSync = JSON.parse(JSON.stringify(done));
  Object.assign(parkedSync.phases[1], { offered: 42, parked: { zones: 55, laws: 143, classes: 10 } });
  map.render(Object.assign({}, FOCUS_PAGE, { sync: parkedSync }));
  for (const want of ['143 laws parked in 10 classes', '42 zones offered to the search']) {
    if (!getElementById('mapSync').innerHTML.includes(want)) throw new Error(`913: the sync lacks "${want}"`);
  }
  const laws = [{ role: 'Dex laws', part: 'a Dex law, read again here', campaign: '8', law: '56'.repeat(32), label: 'S180-C8-G3', sizes: [64, 4096], seeds: 3, planned: 6,
                  done: 3, running: 2, queued: 1, now: [{ n: 4096, runs: [['empty', 0], ['empty', 1]] }], seconds: 40, started_utc: '2026-11-27T00:29:20Z', progress: 0.5 },
                { role: 'blind', part: 'the blind draw', campaign: '1', law: '57'.repeat(32), label: 'S180-C1-G9', sizes: [64], seeds: 3, planned: 3, done: 0, running: 1,
                  queued: 0, now: [{ n: 64, runs: [['empty', 0]] }], seconds: 4, started_utc: '2026-11-27T00:29:50Z', progress: 0.1 }];
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: Object.assign({}, ZONE_NOW, { laws }) }));
  const working = getElementById('mapWorking').innerHTML;
  for (const want of ['dex-working-sides', '<b>2</b> confirming what the dex brought', '<b>1</b> scouting: new laws and new zones', 'dex-side-row dex-side-confirming',
                      'dex-side-row dex-side-scouting', 'S180-C8-G3', 'S180-C1-G9']) {
    if (!working.includes(want)) throw new Error(`Working now in two kinds lacks "${want}": ${working.slice(0, 1200)}`);
  }
  if (working.indexOf('S180-C8-G3') > working.indexOf('S180-C1-G9')) throw new Error('confirming comes before scouting');
  const region = { number: 3, name: 'Z3', kind: 'frozen', members: 4, labels: ['S178-C15-G2401'], boundaries: [], ranges: {},
    zones: [{ label: 'S178-C15-G2401', held_to: 16384, box: { beta: { down: 0.8, up: 1.6, from: 8.2 }, 'term 1 c0': { down: 0.95, up: 1.3, from: 0.01 },
                                                         locality: { down: 0.5, up: 2.0, from: 0.4 } },
              edges: { 'beta +': { held: true }, 'locality -': { held: false } } }] };
  map.render(Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { regions: [region] }) }));
  const zones = getElementById('mapRegions').innerHTML;
  if (zones.includes('zone-glyph') || zones.includes('<svg')) throw new Error('the zones are drawn as shapes again (removed at 911)');
  if (!zones.includes('its search from S178-C15-G2401: 1 of 2 edges held at 16,384')) throw new Error(`a zone's line is gone: ${zones.slice(0, 600)}`);
  map.render(Object.assign({}, FOCUS_PAGE, { zone_now: Object.assign({}, ZONE_NOW, { order: { tier: 3, name: 'the blind draw', queued: { 'the blind draw': 591 },
    held: 'the fleet is in the zone search (S180-C6-G1 is in focus), and the blind draw runs only when no zone has work' } }) }));
  const order = getElementById('mapControls').innerHTML + getElementById('mapWorking').innerHTML + getElementById('mapSync').innerHTML;
  if (!order.includes('next in line: <b>the blind draw</b>, <span class=warn>held: the fleet is in the zone search')) throw new Error('a held blind draw reads as running (180: "now on: the blind draw" with no run of it)');
});

check('the Map page lists the zones searched, how each ended and its central law, then the next zone (891)', () => {
  const map = sandbox.GSD_MAP;
  const zones = [{ centre: 'cc'.repeat(32), of: '15', label: 'S178-C15-G2', stage: 'mapped', region: 'Z1', kind: 'made', held_to: 16384,
                   central: { law: 'ee'.repeat(32), of: '11', label: 'S178-C11-G40' }, members: 27, edges: 11 },
                 { centre: 'dd'.repeat(32), of: '15', label: 'S178-C15-G9', stage: 'unconfirmed', region: null, kind: 'moved', held_to: null,
                   central: null, members: 3, edges: 0 }];
  const next = { radius: 0.1, campaign: '15', centre: 'ff'.repeat(32), code: 'S178-C15-G31', chosen: { centre: 'ff'.repeat(32) },
                 why: 'the most verified laws of one term set nearest one centre', passed_over: 31, groups: [] };
  const check = { contract: 'gsd-dex-check-1', campaign: '15', laws: [], counts: { confirmed: 193, held: 193 }, zone: next, zones };
  map.render(Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { dex_check: check }) }));
  const html = dexCheckHtml();
  for (const want of ['the next zone:', 'S178-C15-G31', '31 laws passed over, inside or at the centre of a zone already searched',
                      '<td>Z1</td>', 'S178-C15-G2', 'mapped <span class=muted>(made)</span>', 'held to N=16,384', 'S178-C11-G40',
                      'S178-C15-G9', 'a lucky hit: no zone found around it, kept to revisit']) {
    if (!html.includes(want)) throw new Error(`the zones searched lack "${want}": ${html.slice(0, 900)}`);
  }
  map.render(Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { dex_check: Object.assign({}, check, { zone: { radius: 0.1, chosen: null, why: 'none left' } }) }) }));
  if (!dexCheckHtml().includes('no zone left to choose')) throw new Error('the zones run out unsaid');
});

check('the Map page reads its rings and settings and refuses what is not radius:laws', () => {
  const map = sandbox.GSD_MAP;
  const rings = map.parseRings('1e-9:4, 0.1:8 ,0.4:8');
  if (JSON.stringify(rings) !== JSON.stringify([[1e-9, 4], [0.1, 8], [0.4, 8]])) throw new Error(JSON.stringify(rings));
  let refused = '';
  try { map.parseRings('0.1-8'); } catch (e) { refused = e.message; }
  if (!/radius:laws/.test(refused)) throw new Error(`a bad ring was taken: ${refused}`);
  if (map.ringsText([[1e-9, 4], [0.001, 4], [0.1, 8]]) !== '1e-9:4, 0.001:4, 0.1:8') throw new Error(map.ringsText([[1e-9, 4], [0.001, 4], [0.1, 8]]));
});

check('the Map page shows the zone’s search: each line stepped out and halved, its edges read again, its central law and its cost (890)', () => {
  const map = sandbox.GSD_MAP;
  const search = { stage: 'confirming', judge_n: 4096, confirm_n: 16384, radius: 0.1, centre: { kind: 'made', curves: ['d_s', 'mean_degree'] },
                   members: { a: { near: true, verdict: 'alike' }, b: { near: true, verdict: 'alike' }, c: { near: false, verdict: 'other' } },
                   off: { square_edge_overlap: { verdict: 'other' } },
                   lines: { 'beta +': { param: 'beta', sign: 1, lo: 0.55, hi: 0.6, done: true,
                                        steps: { '0.1': { at: 0.1, verdict: 'alike' }, '0.8': { at: 0.8, verdict: 'other', why: 'reads moved, not made' } } },
                            'swap +': { param: 'swap', sign: 1, lo: 0, hi: null, done: true, why: 'a share cannot leave 0 to 1', steps: {} },
                            'beta -': { param: 'beta', sign: -1, lo: 0.1, hi: null, done: false, steps: { '0.1': { at: 0.1, verdict: 'alike' } } } },
                   edges: { 'beta +': { held: true }, 'beta -': { held: null } },
                   central: { law: 'cd'.repeat(32), of: '11', label: 'S178-C11-G9' },
                   benchmark: { total: { runs: 412, core_hours: 3.1, hours: 2.4 }, ring_method: { words: 'the ring method read 29 neighbours of this zone on 3 seeds at 5 sizes to N=16,384: about 435 runs' },
                                calls: { held: 1, edges: 2 } } };
  const page = JSON.parse(JSON.stringify(FOCUS_PAGE));
  page.focus.current.search = search;
  page.focus.current.search_words = 'its search reads its 2 edges again at N=16,384, 1 read';
  map.render(page);
  const current = getElementById('mapCurrent').innerHTML;
  for (const want of ["the zone's search", 'now: its search reads its 2 edges again at N=16,384, 1 read', 'its laws: 2 of 3 alike, 2 of the 2 within 0.1',
                      'its centre: made at N=4,096, read in its own campaign so far; curves locked in: d_s, mean_degree', 'each term off: square_edge_overlap: other',
                      'between 55% and 60%', '<span class="warn" title="reads moved, not made">80%</span>', 'a share cannot leave 0 to 1', 'stepping out',
                      '<span class=good>held</span>', '<span class=muted>reading</span>', 'S178-C11-G9', 'pushed to the N limit',
                      'the search cost 412 runs, 3.1 core-hours over 2.4 h', 'about 435 runs', '1 of 2 edges held at the larger size',
                      'how the search works', 'within twice what the seeds tell apart', 'another kind or curve']) {
    if (!current.includes(want)) throw new Error(`the zone's search lacks "${want}": ${current.slice(0, 900)}`);
  }
  page.focus.current.radii = {};
  page.focus.current.zone = { code: 'P1', why: 'P1, the lattice law of known answer, before any other law read in' };
  search.centre.read_in = '16';
  search.imported = { study: '178', region: 'Z1', label: 'S178-C15-G2302', edges: 3 };
  map.render(page);
  const searched = getElementById('mapCurrent').innerHTML;
  for (const want of ['the centre of zone <b>P1</b>', 'why zone P1', 'P1, the lattice law of known answer, before any other law read in',
                      'read where its steps are', "<b>searched again</b> from study 178's Z1: its 3 recorded edges read first"]) {
    if (!searched.includes(want)) throw new Error(`904: a law mapped by its search lacks "${want}": ${searched.slice(0, 1500)}`);
  }
  if (/map-rings|its zone reaches|sensitive to/.test(searched)) throw new Error(`904: a law mapped by its search draws the ring method's table: ${searched.slice(0, 900)}`);
  search.lines['swap -'] = { param: 'swap', sign: -1, kinetic: true, done: true, lo: 0.5, hi: null,
                             why: 'alike at 0.5 of its value: at rest, how the chain moves does not change what it reaches',
                             steps: { '0.5': { at: 0.5, verdict: 'alike', why: 'its kind and its 3 curves locked in by both', spread: 1.4 } } };
  page.focus.regions = [{ name: 'Z1', kind: 'frozen', members: 103, labels: ['S178-C15-G2302'], boundaries: [], ranges: {},
                          zones: [{ label: 'S178-C15-G2302', held_to: 16384, edges: { a: { held: true }, b: { held: true }, c: { held: true } },
                                    imported: { study: '178', region: 'Z1' },
                                    central: { law: 'cd'.repeat(32), of: '11', label: 'S178-C11-5e555264' } }] }];
  map.render(page);
  const kinetic = getElementById('mapCurrent').innerHTML, zoned = getElementById('mapRegions').innerHTML;
  for (const want of ['swap <span class=muted>(how the chain moves)</span>', 'does not change what it reaches',
                      'its seeds 1.4 times as spread as the centre', 'how the chain moves</b>: at rest the move mix and locality']) {
    if (!kinetic.includes(want)) throw new Error(`905: the search lacks "${want}": ${kinetic.slice(0, 1500)}`);
  }
  for (const want of ['3 of 3 edges held at 16,384', "searched again from study 178's Z1", 'S178-C11-5e555264']) {
    if (!zoned.includes(want)) throw new Error(`905: the zone lacks "${want}": ${zoned.slice(0, 900)}`);
  }
  delete page.focus.regions;
  delete page.focus.current.search;
  map.render(page);
  if (getElementById('mapCurrent').innerHTML.includes('map-search')) throw new Error('a law in focus with no search draws one');
});

check('914: a Dex row opens on the centre searched, and the focus panel says its zone, what it waits on and what is read beside it', () => {
  const map = sandbox.GSD_MAP;
  const a = (n) => `a${n}`.repeat(32), nm = (law) => sandbox.GSD_SYSTEM.lawName(law);
  const groups = { contract: 'gsd-dex-groups-3', n: 4096, sizes: [4096], ladder: [64, 256, 1024, 4096], campaign: '8', laws: 3, families: 1, alone: 0,
    searched: 0, searching: 1, differs: [],
    classes: [{ number: 25, name: 'changes square and cubic, keeps bcc', role: 'changes', role_words: 'changes a lattice', laws: 3, families: 1,
                term_sets: ['degree_fourth_sum, square_count'], zones: [4], offered: [4], parked: null, moves: 0, of: a(1), code: 'S178-C11-G820',
                starts: [], show: { law: a(2), code: 'S176-C11-G94', why: 'the centre being searched now', order: [a(2), a(3), a(1)], read_to: 16384 } }],
    zones: [{ number: 4, class: 25, name: 'changes square and cubic, keeps bcc', laws: [a(1), a(2), a(3)],
              codes: { [a(1)]: 'S178-C11-G820', [a(2)]: 'S176-C11-G94', [a(3)]: 'S176-C11-G37' }, terms: ['degree_fourth_sum', 'square_count'],
              dynamics: 'zero temperature', best: 27, made: 7.5, status: 'searching', strip: [], bar: [],
              show: { law: a(2), code: 'S176-C11-G94', why: 'the centre being searched now', order: [a(2), a(3), a(1)] } }],
    steadied: 3, scheme: { name: '915', said: '913\u2019s reading and classes, a step other only where numbers are apart',
      parts: { judge: { name: 'margin', said: 'a start differs only where its word differs and a number is apart' },
               scorer: { name: 'makes', said: 'what a law makes or changes' } } } };
  const page = JSON.parse(JSON.stringify(FOCUS_PAGE));
  page.groups = groups;
  page.focus.current.radii = {};
  page.focus.current.zone = { code: 'S176-C11-G94', why: 'the centre of study 178\u2019s Z6' };
  page.focus.current.search = { stage: 'edges', judge_n: 4096, confirm_n: 16384, radius: 0.1, centre: { kind: 'made', curves: [], read_in: '16' },
                                members: {}, off: {}, lines: {}, edges: {}, central: null };
  page.focus.current.search_words = 'its search steps its lines, 1 of 4 done, each step read to N=4,096';
  page.focus.current.place = { zone: 4, class: 25, class_name: 'changes square and cubic, keeps bcc', role: 'changes', region: 'Z6', region_study: '178',
                               words: 'candidate zone 4 of the Dex page' };
  page.focus.waits = { at: '2026-11-29T12:00:00Z', words: 'S176-C11-G94 (in focus): 4 a steps, to N=4,096: 9 seeds running, 3 queued' };
  page.focus.aside = [{ law: a(9), of: '8', label: 'S176-C11-G55', search_words: 'its search reads its 4 edges again at N=16,384, 1 read',
                        place: { zone: 7, class: 31, class_name: 'changes triangular and fcc', words: 'candidate zone 7 of the Dex page' } }];
  page.imports = { folder: '/x/import', bundles: [] };
  page.dex = { path: '/x/export/dex_182.zip', utc: '2026-11-29T12:00:00Z', counts: { laws: 249 },
               changes: ['since dex_181: 249 laws then, 249 now (0 new, 0 gone)', '248 laws classed for the first time'] };
  map.render(page);
  const g = groupingHtml(), c = getElementById('mapCurrent').innerHTML;
  for (const want of ['<b title="the centre being searched now"><a']) {
    if (!g.includes(want)) throw new Error(`914: the Dex rows lack "${want}": ${g.slice(0, 2600)}`);
  }
  for (const want of ['<details class=dex-scheme id=dexScheme><summary>read by scheme <b>915</b> \u00b7 3 laws on a threshold classed as recorded</summary>',
                      '<li><b>judge</b> margin: a start differs only where its word differs and a number is apart</li>',
                      '\u00b7 makes 7.5</small>']) {
    if (!g.includes(want)) throw new Error(`915: the Dex page lacks "${want}": ${g.slice(0, 1500)}`);
  }
  for (const want of ['the centre of <b>candidate zone 4</b>', 'changes square and cubic, keeps bcc</span>', "study 178's <b>Z6</b>, searched again",
                      '<div class=map-waits id=mapWaits', '<b>waits on</b> S176-C11-G94 (in focus): 4 a steps, to N=4,096: 9 seeds running, 3 queued',
                      '<div class=map-aside id=mapAside><b>beside it</b>', nm(a(9)), 'the centre of <b>candidate zone 7</b>',
                      'its search reads its 4 edges again at N=16,384, 1 read']) {
    if (!c.includes(want)) throw new Error(`914: the focus panel lacks "${want}": ${c.slice(0, 2200)}`);
  }
  const d = getElementById('mapDex').innerHTML + groupingHtml() + getElementById('mapSync').innerHTML + getElementById('mapControls').innerHTML;
  if (!d.includes('what this dex adds to the one read in') || !d.includes('<li>248 laws classed for the first time</li>')) {
    throw new Error('914: the page does not say what the dex written adds to the dex read in');
  }
  page.focus.current.search.stage = 'confirming';
  page.focus.current.search.central = { law: a(5), of: '5', label: 'S182-C5-G1', pushed_to: 65536 };
  map.render(page);
  if (!getElementById('mapCurrent').innerHTML.includes(nm(a(5)) + '</a>, pushed to N=65,536')) throw new Error('914: the central law does not say how far it is pushed');
  page.focus.current = null;
  map.render(page);
  const alone = getElementById('mapCurrent').innerHTML;
  if (!alone.includes('no zone is left to begin: the focus waits for the edges read beside it') || !alone.includes('S176-C11-G55')) {
    throw new Error(`914: with no law in focus the searches aside are not shown: ${alone.slice(0, 600)}`);
  }
});

check('916: the page of the work says how far the zoning is and what paper says beside the runs; an edge followed says where it went', () => {
  const map = sandbox.GSD_MAP;
  const page = JSON.parse(JSON.stringify(FOCUS_PAGE));
  page.groups = { contract: 'gsd-dex-groups-3', n: 4096, sizes: [4096], ladder: [64, 256, 1024, 4096], campaign: '8', laws: 0, families: 0, alone: 0,
                  searched: 0, classes: [], zones: [], differs: [] };
  page.focus.zoning = { said: 'the zoning: 152 parked, 12 mapped, 3 alone; 81 laws in 45 zones left, about 6.2 h at the pace so far', done: false,
                        laws: 248, by: { parked: 152, mapped: 12, alone: 3, left: 81 }, hours_left: 6.2,
                        words: { parked: 'its class keeps a lattice' }, zones: { offered: 48, searched: 3, mapped: 2, left: 45 }, zones_an_hour: 7.3 };
  page.paper = { said: 'of 60,000 runs the paper says 10,551 cannot move, and 1 of them did; they took 52.0 of 422.3 core hours; the rest: 9,000 a finite temperature',
                 about: 'each run of one start is set beside what was told of it', forecast_said: 'N=4,096: 120 runs told, none needed longer, their time off by a factor of 1.05 typically', ends_said: 'of 90 runs at zero temperature whose settling was told, 12 could have ended sooner', wrongs: 1, wrong: [{ law: 'e'.repeat(64), start: 'square', n: 256, seed: 21, accepted: 3 }] };
  page.focus.current.radii = {};
  page.focus.current.search = { stage: 'confirming', judge_n: 4096, confirm_n: 16384, radius: 0.1, centre: { kind: 'made', curves: [], read_in: '16' },
    members: {}, off: {}, lines: { 'beta +': { param: 'beta', sign: 1, lo: 0.3, hi: 0.35, done: true, steps: {} } },
    edges: { 'beta +': { held: false, why: 'inside: alike; outside: alike', follow: { way: 'outward' },
                         told: { starts: 16, right: 14, late: [['hi', 'square', 'another', 'dark']], in_word_only: [] },
                         at_confirm: { n: 16384, lo: 0.35, hi: 0.4, why: 'it moved outward with N: between 0.35 and 0.4 at N=16,384' } } },
    central: null, benchmark: { total: { runs: 10, core_hours: 1, hours: 1 }, ring_method: { words: 'the ring method' }, calls: { held: 0, edges: 1 },
                                forecast: { edges: 1, starts: 16, right: 14, late: 1, in_word_only: 0 } } };
  page.focus.current.search_words = 'its search reads its 1 edges again at N=16,384, 1 read';
  map.render(page);
  const g = groupingHtml(), c = getElementById('mapCurrent').innerHTML;
  for (const want of ['<div class="dex-zoning" id=dexZoning', '<b>the zoning</b> \u00b7 laws, 248 in all: 152 parked, 12 in mapped zones, 3 alone, 81 in zones left',
                      'zones, 3 of 48 dealt with: 3 searched (2 mapped), 0 passed over, 45 left, 7.3 an hour, about 6 h 12 min left', 'parked: its class keeps a lattice', '<div class="muted dex-paper" id=dexPaper',
                      '<div class="muted dex-paper" id=dexForecast', 'where a run could have ended sooner, in shadow: of 90 runs at zero temperature', 'told before it began, beside what it took: N=4,096: 120 runs told, none needed longer', 'the proof that a start cannot move, beside the runs: of 60,000 runs the paper says 10,551 cannot move', `<b class=warn>1 wrong</b>: ${sandbox.GSD_SYSTEM.lawName('e'.repeat(64))} square at N=256`]) {
    if (!g.includes(want)) throw new Error(`916: the Dex page lacks "${want}": ${g.slice(0, 1500)}`);
  }
  for (const want of ['<b class=warn>moved</b>', 'it moved outward with N: between 0.35 and 0.4 at N=16,384', 'told 14 of 16, 1 late',
                      'the smaller size told 14 of 16 starts of its edges\' laws, 1 late']) {
    if (!c.includes(want)) throw new Error(`916: the search lacks "${want}": ${c.slice(0, 2600)}`);
  }
  page.groups.second = { said: '116 of 120 laws not parked read at N=16,384 on 1 seed: a class is the words that hold at both sizes', starts_read: 900, starts_unsettled: 150 };
  page.groups.unsettled = { a: ['cubic'], b: ['tesseract'] };
  page.focus.scouts = { said: 'scouts: 40 blind laws looked at at N=4,096, 6 taken to N=16,384 (4 read), 2 pushed on; 1 lucky hit' };
  page.focus.hits = [{ label: 'S183-Z3-G7', n: 16384, starts: [{ start: 'empty', d: 1.514 }, { start: 'given', d: null }], pushed_to: 65536 }];
  page.focus.universality = { said: '9 central laws fall into 4 universality classes', classes: [{ name: 'U1', said: 'empty a line (1, 1, 2)', laws: ['S183-Z1-G0', 'S183-Z2-G0'], term_sets: ['a', 'b'] }] };
  map.render(page);
  const g2 = groupingHtml();
  for (const want of ['<div class="muted dex-second" id=dexSecond', '116 of 120 laws not parked read at N=16,384 on 1 seed', '2 laws with a start unsettled', '150 of 900 starts change their word',
                      '<b>1 lucky hit</b>: S183-Z3-G7 (empty 1.51, random above a line at N=16,384, pushed to 65,536)', '<div class="muted dex-scouts" id=dexScouts', 'scouts: 40 blind laws looked at',
                      '<details class=dex-universality id=dexUniversality', '<td><b>U1</b></td><td>empty a line (1, 1, 2)</td><td>S183-Z1-G0, S183-Z2-G0</td><td>2</td>']) {
    if (!g2.includes(want)) throw new Error(`916: the Dex page lacks "${want}": ${g2.slice(0, 2600)}`);
  }
  if (g2.includes('dexFound')) throw new Error('918: no found classes are shown where the grouping holds none');
  page.groups.zones = [1, 2, 3, 4].map(number => ({ number, class: number, status: number === 4 ? 'waiting' : 'searched', laws: ['l' + number], codes: {} }));
  page.groups.searched = 3;
  page.focus.zoning.zones = { offered: 4, searched: 3, mapped: 2, left: 0, passed_over: 1 };
  map.render(page);
  const passedOver = groupingHtml();
  for (const want of ['<b>4 of 4</b> class ranges dealt with: 3 searched (2 mapped), 1 passed over, 0 left', 'zones, 4 of 4 dealt with: 3 searched (2 mapped), 1 passed over, 0 left']) {
    if (!passedOver.includes(want)) throw new Error(`927: a zone passed over is still counted as one to search (study 183 stood at 24 of 28 with 3 passed over): lacks "${want}": ${passedOver.slice(0, 900)}`);
  }
  page.groups.found = { said: '2,304 readings of 102 zones\u2019 starts: 2,049 settled, in 26 outcomes the instrument tells apart; nothing acts on it',
                        rule: { same: 'two readings are one outcome when the calibration cannot tell them apart' },
                        outcomes: [{ name: 'O1', said: 'full, at the cap', readings: 70, laws: 38, starts: { given: 11, fcc: 33 } },
                                   { name: 'O5', said: 'a lattice kept at (2.89, 2.98, -)', readings: 180, laws: 165, starts: { cubic: 11, bcc: 146, fcc: 23 } }],
                        classes: [{ name: 'K1', said: 'a lattice kept at (2.89, 2.98, -); a graph no probe reads', zones: [3, 7, 9], laws: 28, term_sets: 11 }] };
  map.render(page);
  const g3 = groupingHtml();
  for (const want of ['<details class=dex-universality id=dexFound', 'the outcomes the classes are made of, found and not named beforehand: 2,304 readings', 'title="two readings are one outcome when the calibration cannot tell them apart"',
                      '<td><b>O5</b></td><td>a lattice kept at (2.89, 2.98, -)</td><td>180</td><td>165</td><td class=muted>cubic 11, bcc 146, fcc 23</td>',
                      '<td><b>O1</b></td><td>full, at the cap</td><td>70</td><td>38</td><td class=muted>random 11, fcc 33</td>',
                      '<td><b>K1</b></td><td>a lattice kept at (2.89, 2.98, -); a graph no probe reads</td><td>3</td><td>28</td><td>11</td>']) {
    if (!g3.includes(want)) throw new Error(`918: the found classes lack "${want}": ${g3.slice(g3.indexOf('dexFound') - 60, g3.indexOf('dexFound') + 1800)}`);
  }
  if (g3.indexOf('<b>O5</b>') > g3.indexOf('<b>O1</b>')) throw new Error('918: the outcomes are listed by how many readings reach them');
  page.focus.zoning.done = true;
  delete page.focus.current.search.edges['beta +'].at_confirm;
  map.render(page);
  if (!groupingHtml().includes('<div class="dex-zoning good" id=dexZoning')) throw new Error('916: a zoning that is done is not drawn as done');
  if (!getElementById('mapCurrent').innerHTML.includes('followed: reading')) throw new Error('916: an edge being followed does not say so');
});

checkAsync('a Map page button sends its action to the focus and draws the answer', async () => {
  const map = sandbox.GSD_MAP, sys = sandbox.GSD_SYSTEM, original = sys.postJson, sent = [];
  try {
    map.render(FOCUS_PAGE);
    sys.postJson = (path, body) => { sent.push([path, body]); return Promise.resolve(Object.assign({}, FOCUS_PAGE, { ok: true })); };
    const skip = { getAttribute: (k) => ({ 'data-map-do': 'skip', 'data-map-law': 'ef'.repeat(32) })[k] || null };
    await map.act(map.bodyFor(skip));
    if (JSON.stringify(sent[0]) !== JSON.stringify(['/api/focus', { do: 'skip', law: 'ef'.repeat(32) }])) throw new Error(JSON.stringify(sent[0]));
    if (map.note !== 'done: skip') throw new Error(`the page says "${map.note}"`);
    sys.postJson = () => Promise.reject(new Error('POST /api/focus \u2192 HTTP 403: admin capability required'));
    await map.act({ do: 'stop' });
    if (!/HTTP 403/.test(map.note) || !/HTTP 403/.test(getElementById('mapControls').innerHTML)) throw new Error(`a refusal is not said: ${map.note}`);
  } finally {
    sys.postJson = original;
  }
});

check('a reading one seed of three gave is drawn faint and says what the larger sizes said', () => {
  const lone = { n: 256, seeds: 1, of: 3, refused_above: [[1024, 'NO_SCALING_WINDOW'], [4096, 'EXPONENTIAL_GROWTH']] };
  const app = sandbox.GSD_APP;
  if (!app.oneSeedReading(lone)) throw new Error('one seed of three is not a lone reading');
  if (app.oneSeedReading(Object.assign({}, lone, { seeds: 2 }))) throw new Error('two seeds of three read as lone');
  if (app.oneSeedReading({ n: 64, seeds: 1, of: 1 })) throw new Error('a law run on one seed reads as lone');
  const line = app.readingFromLine(lone);
  for (const want of ['read on 1 of 3 seeds at N=256', 'drawn faint', '1,024 (no scaling window)', '4,096 (exponential growth)']) {
    if (!line.includes(want)) throw new Error(`the tooltip line lacks "${want}": ${line}`);
  }
  const point = { candidate_id: 'f1307c3a2c'.padEnd(64, '0'), landscape_band: 'flowing', d_w_estimate: 8.588,
                  readings_from: { d_w: lone }, law_score: { score: 0, to_n: null, top_n: 4096 } };
  sandbox.GSD_APP.drawLandscape([point]);
});

check('the selection\u2019s ladder counts the laws read at each size and the fleet\u2019s work stays whole (872)', () => {
  const app = sandbox.GSD_APP;
  const id = (c) => c.padEnd(64, '0');
  const row = (c, kind, top) => ({ candidate_id: id(c), campaign_id: '1', kind, law_score: { score: 3, to_n: top, top_n: top }, settled_probes: [] });
  app.campaign = '1';
  app.landscape = { campaign_id: '1', top_candidates: [],
                    dimension_points: [row('a', 'still', 16384), row('b', 'made', 65536), row('c', 'made', 16384)] };
  app.overviewPayload = { active: [], rung_distribution: [{ n: 4096, running: 3, queued: 0, measured: 313, graphs: 939 }] };
  app.selectionData = { campaign: '1', facts: [
    ['1', id('a'), [64, 4096, 16384], 'settled', 'starts_alike', 16384, null, 3, 16384],
    ['1', id('b'), [64, 4096, 16384, 65536], 'waiting', null, 65536, null, 3, 65536],
    ['1', id('c'), [64, 4096, 16384], 'under way', null, 4096, 65536, 3, 16384],
    ['1', id('d'), [64], 'settled', 'empty', 64, null, 0, null]] };
  app.renderSelection();
  let html = getElementById('rungLadder').innerHTML;
  for (const want of ['>broke<', '>no d<', '>known<', '>cost<', '>total<', '>cut<', '>stopped by rule<', '>candidates<', 'N=65536', 'N=4096']) {
    if (!html.includes(want)) throw new Error(`the fleet ladder lacks ${want}: ${html.slice(0, 900)}`);
  }
  if (/>waiting<\/th>|>scoring<\/th>/.test(html)) throw new Error(`904: the ladder is back to its older columns, no waiting or scoring: ${html.slice(0, 900)}`);
  const kinds = (h, n) => ((h.split(`N=${n}</code>`)[1] || '').split('</tr>')[0].match(/<td class="num g-stop">(.*?)<\/td>/g) || []).slice(0, 5);
  const stopHeads = ((html.match(/<thead>[\s\S]*?<\/thead>/) || [''])[0].split('</tr>')[1].match(/<th class="num g-stop"[^>]*>(.*?)<\/th>/g) || []).map((h) => h.replace(/<[^>]*>/g, ''));
  if (stopHeads.join('|') !== 'broke|no d|known|cost|total|cut') throw new Error(`908: the stops in short heads, cut the rule beside them, after total: ${stopHeads.join('|')}`);
  if (/<th class="num g-evolve"[^>]*>cut<\/th>/.test(html)) throw new Error('908: cut is a rule, no longer among the evolving laws');
  if (kinds(html, 16384).join('|') !== ['<span class=muted>0</span>', '1', '<span class=muted>0</span>', '<span class=muted>0</span>', '1'].map((c) => `<td class="num g-stop">${c}</td>`).join('|')
      || kinds(html, 64).join('|') !== ['1', '<span class=muted>0</span>', '<span class=muted>0</span>', '<span class=muted>0</span>', '1'].map((c) => `<td class="num g-stop">${c}</td>`).join('|')) {
    throw new Error(`906: starts alike at 16,384 is no dimension, empty at 64 broke it, each in the total: ${html.slice(0, 1500)}`);
  }
  const reached = (h, n) => (h.match(new RegExp(`N=${n}</code></td><td class="num g-cand">(?:<b>)?(\\d+)`)) || [])[1];
  if (reached(html, '64') !== '4' || reached(html, '16384') !== '3') throw new Error(`every law reached 64 and three 16,384: ${html}`);
  if (!/N=4096<\/code>[\s\S]*?>939</.test(html)) throw new Error(`the fleet\u2019s graphs at 4,096 are not in the box: ${html.slice(0, 900)}`);
  app.landscape = null;
  app.selectionData = null;
});

check('with lattice starts ticked, a frozen or still lattice that scores is drawn at its start, as a changed or kept one', () => {
  const app = sandbox.GSD_APP;
  if (!LATTICE_WHO.includes('frozen') || !LATTICE_WHO.includes('still')) throw new Error(`the server's lattice set: ${LATTICE_WHO}`);
  const law = (id, d_s, by, chain) => ({ candidate_id: id.padEnd(64, '0'), campaign_id: '1', d_s_estimate: d_s,
    landscape_band: 'flowing', landscape_band_with_lattices: 'einstein', settled_probes: [],
    law_score: { score: 1, by, chain, to_n: 65536 } });
  app.campaign = '1';
  app.landscapePayload = { campaign_id: '1', revision: 'rf', top_candidates: [], exposure: {}, limits: {}, lattice_who: LATTICE_WHO,
    dimension_points: [law('f', null, 'frozen', 'square'), law('s', null, 'still', 'cubic'), law('k', null, 'kept', 'bcc')],
    counts: { measured_candidates: 3, band_candidates: { flowing: 3 } },
    every_chain: { contract: 'landscape-every-chain-1', names: ['empty', 'random', 'square', 'cubic', 'bcc'],
      points: { square: [law('f', 2.0, 'frozen', 'square')], cubic: [law('s', 3.0, 'still', 'cubic')],
                bcc: [law('k', 3.0, 'kept', 'bcc')] }, counts: {} } };
  app.chooseLandLattices(true);
  const drawn = app.landChainPoints().filter((p) => p.landscape_band === 'einstein').map((p) => p.d_s_estimate).sort();
  app.chooseLandLattices(false);
  if (drawn.join(',') !== '2,3,3') throw new Error(`the frozen, still and kept lattices drawn at: ${drawn}`);
  app.landscape = null;
});

check('equal scores in the Top 100 keep one order, campaign then graph number', () => {
  const app = sandbox.GSD_APP;
  const row = (cid, g, hash, score) => ({ candidate_id: hash.padEnd(64, '0'), campaign_id: cid, ensemble_code: `G-${g}`,
    kind: 'ring', law_score: { score, to_n: 65536, top_n: 65536 }, settled_probes: [] });
  const rows = [row('6', 1015, '3a', 19), row('1', 6940, 'b4', 19), row('2', 64, '99', 19), row('10', 5, '01', 19),
                row('3', 7363, '00', 7)];
  app.campaign = 'study';
  app.landscape = { campaign_id: 'study', top_candidates: rows.slice(), dimension_points: rows.slice(), lattice_who: LATTICE_WHO };
  const name = (r) => `C${r.campaign_id}-${r.ensemble_code}`;
  const plain = app.wholeTop().map(name).join(' ');
  app.landscape = null;
  const want = 'C1-G-6940 C2-G-64 C6-G-1015 C10-G-5 C3-G-7363';
  if (plain !== want) throw new Error(`the Top 100 reads ${plain}`);
});

checkAsync('the System page shows the groups and the system CPUs and sets them behind the admin link', async () => {
  const app = sandbox.GSD_APP, sys = sandbox.GSD_SYSTEM, originalPost = sys.postJson;
  const sent = [];
  try {
    const before = { shares: { A: 0.5, B: 0.5 }, split: 'A=0.5,B=0.5', system_cpus: [], work_cpus: [0, 1, 2, 3], cpus: 4,
                     shares_a_core: {} };
    app.renderWorkload({ workload: before });
    const drawn = getElementById('workload').innerHTML;
    if (!/A 50%/.test(drawn) || !/B 50%/.test(drawn) || !/system CPUs: none/.test(drawn)) throw new Error(`the panel reads: ${drawn}`);
    if (!/id=workloadSplit data-admin-write/.test(drawn) || !/data-admin-write id=workloadSet/.test(drawn)) {
      throw new Error('the workload control is not behind the admin link');
    }
    sys.postJson = (path, body) => { sent.push([path, body]); return Promise.resolve({ ok: true, ...before,
      system_cpus: [0, 2], work_cpus: [1, 3], shares_a_core: { 0: [1] } }); };
    await app.setWorkload('A=1,B=1', '0,2');
    if (JSON.stringify(sent[0]) !== JSON.stringify(['/api/campaigns/manage', { action: 'workload', split: 'A=1,B=1', system_cpus: '0,2' }])) {
      throw new Error(`the page sent ${JSON.stringify(sent[0])}`);
    }
    const after = getElementById('workload').innerHTML;
    if (!/system CPUs: 0,2/.test(after) || !/simulations on 2 of 4 CPUs/.test(after) || !/CPU 0 shares its core with 1/.test(after)) {
      throw new Error(`after keeping two CPUs the panel reads: ${after}`);
    }
    sys.postJson = () => Promise.reject(new Error('POST /api/campaigns/manage → HTTP 400: the system cannot keep every CPU'));
    await app.setWorkload('', '0-3');
    if (!/the system cannot keep every CPU/.test(getElementById('workload').innerHTML)) throw new Error('a refusal is not said');
    app.renderWorkload({});
    if (!/arrives with the next poll/.test(getElementById('workload').innerHTML)) throw new Error('no workload is not said');
  } finally {
    sys.postJson = originalPost;
  }
});

checkAsync('a failed Campaigns refresh keeps the last table, says why, and retries', async () => {
  const app = sandbox.GSD_APP;
  if (typeof app.refreshCampaigns !== 'function') throw new Error('refreshCampaigns is not exported');
  const originalFetch = sandbox.fetch, originalTimeout = sandbox.setTimeout;
  const good = () => Promise.resolve({ ok: true, status: 200,
    json: () => Promise.resolve(campaignsPayload(false)), text: () => Promise.resolve('') });
  let scheduled = 0;
  try {
    sandbox.fetch = good;
    await app.refreshCampaigns(true);
    const table = getElementById('campaignsBody').innerHTML;
    if (!table || /unavailable/.test(table)) throw new Error('the fixture did not render a table');
    sandbox.setTimeout = () => { scheduled += 1; return 0; };
    sandbox.fetch = () => Promise.resolve({ ok: false, status: 503,
      json: () => Promise.resolve({ error: 'api temporarily unavailable', detail: 'TimeoutError', retryable: true }) });
    await app.refreshCampaigns(true);
    if (getElementById('campaignsBody').innerHTML !== table) throw new Error('a failed refresh replaced the table');
    const stale = getElementById('campaignsStale');
    if (stale.hidden || !/out of date/.test(stale.innerHTML) || !/TimeoutError/.test(stale.innerHTML)) {
      throw new Error(`the marker does not say the table is stale and why: ${stale.innerHTML}`);
    }
    if (!scheduled) throw new Error('no retry was scheduled after a failed refresh');
    sandbox.fetch = good;
    await app.refreshCampaigns(true);
    if (!stale.hidden) throw new Error('the marker stayed after a good refresh');
  } finally {
    sandbox.fetch = originalFetch;
    sandbox.setTimeout = originalTimeout;
  }
});

checkAsync('a landing pause is polled and then says saving done', async () => {
  const app = sandbox.GSD_APP;
  const originalFetch = sandbox.fetch, originalTimeout = sandbox.setTimeout;
  const serve = (state) => () => {
    const payload = campaignsPayload(false);
    payload.campaigns[0].state = state;
    payload.campaigns[0].slots_held = state === 'pausing' ? 10 : 0;
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(payload),
      text: () => Promise.resolve('') });
  };
  const delays = [];
  try {
    sandbox.setTimeout = (fn, ms) => { delays.push(ms); return 0; };
    sandbox.fetch = serve('pausing');
    await app.refreshCampaigns(true);
    if (!getElementById('campaignsBody').innerHTML.includes('10 chain(s) saving')) {
      throw new Error('the pausing row is not drawn');
    }
    if (!delays.includes(4000)) throw new Error(`no poll one tick later while a pause lands: ${delays}`);
    delays.length = 0;
    sandbox.fetch = serve('paused');
    await app.refreshCampaigns(true);
    const html = getElementById('campaignsBody').innerHTML;
    if (!/class="saving-done"[^>]*>saving done</.test(html)) throw new Error(`the landed pause does not say so: ${html.slice(0, 400)}`);
    if (delays.includes(4000)) throw new Error('the page kept polling after the pause landed');
    await app.refreshCampaigns(true);
    if (!getElementById('campaignsBody').innerHTML.includes('saving done')) {
      throw new Error('a re-render inside the four seconds dropped the note');
    }
  } finally {
    sandbox.fetch = originalFetch;
    sandbox.setTimeout = originalTimeout;
  }
});

checkAsync('campaign switches leave one landscape loop, not one per switch', async () => {
  const originalTimeout = sandbox.setTimeout, originalClear = sandbox.clearTimeout;
  const pending = new Map();
  let next = 1;
  const flush = () => new Promise((resolve) => setImmediate(resolve));
  const loops = () => [...pending.values()].filter((fn) => fn && fn.name === 'pollLandscape').length;
  try {
    sandbox.setTimeout = (fn) => { const id = next++; pending.set(id, fn); return id; };
    sandbox.clearTimeout = (id) => { pending.delete(id); };
    for (const id of ['3', '4', '5', '6', '7']) {
      sandbox.dispatchEvent(new sandbox.CustomEvent('rr:campaign', { detail: { campaign: id } }));
      await flush();
    }
    if (loops() !== 1) throw new Error(`${loops()} landscape loops are pending after five switches`);
    for (let tick = 0; tick < 3; tick += 1) {
      const due = [...pending.entries()].filter(([, fn]) => fn && fn.name === 'pollLandscape');
      due.forEach(([id]) => pending.delete(id));
      due.forEach(([, fn]) => fn());
      await flush(); await flush();
      if (loops() !== 1) throw new Error(`${loops()} landscape loops after tick ${tick + 1}`);
    }
  } finally {
    sandbox.setTimeout = originalTimeout;
    sandbox.clearTimeout = originalClear;
  }
});

check('the gate panel says what the switch waits for and what the campaign refused (790)', () => {
  sandbox.GSD_RENDER_GATE = sandbox.GSD_APP.renderGate;
  const rule = { gap_exponent_at_most: -0.3752, diameter_exponent_at_least: 0.1751, gap_window: [4096, 65536],
    diameter_window: [4096, 262144], early_gate_at_n: 16384, gate_at_n: 65536, audit_in_flight_at_most: 4 };
  sandbox.GSD_RENDER_GATE({ rule, early_stage: { switch: true, agreements_needed: 100, agree: 37, disagree: 2, would_refuse: 41 },
    campaign: { campaign_id: '3', laws_by_latest_rule: { no_finite_dimension: 58, gate_audit: 2 } } });
  const html = getElementById('gateBody').innerHTML;
  if (!html.includes('acts once 100 agree (37 so far)')) throw new Error(`the switch does not say what it waits for: ${html.slice(0, 300)}`);
  if (!html.includes('no finite dimension') || !html.includes('>58<')) throw new Error('the campaign refusals are missing');
  if (!html.includes('-0.3752') || !html.includes('0.1751')) throw new Error('the rule is not stated');
  sandbox.GSD_RENDER_GATE({ rule, early_stage: { switch: false, agreements_needed: 100 } });
  if (!getElementById('gateBody').innerHTML.includes('never acted on')) throw new Error('the switch off does not say it is shadow only');
});

check('688: a law link in the study scope carries its batch, never campaign=study', () => {
  const study = sandbox.GSD_APP.candidateHref('abc', 'study');
  if (/campaign=study/.test(study)) throw new Error(`the study scope's id went on a law's link: ${study}`);
  const batch = sandbox.GSD_APP.candidateHref('abc', '3');
  if (!/campaign=3/.test(batch)) throw new Error(`a row's batch did not go on its link: ${batch}`);
});

checkAsync('shared conditional HTTP, retry status and refresh coalescing', async()=>{
  const old=sandbox.fetch, SYS=sandbox.GSD_SYSTEM; let calls=0;
  try{
    const client=SYS.createHttpClient({copy:true,stats:{asked:0,changed:0,unchanged:0}});
    sandbox.fetch=async (url,opts)=>{calls++; if(calls===1)return {ok:true,status:200,headers:{get:k=>k==='ETag'?'one':null},json:async()=>({a:1})};
      if(calls===2){if(opts.headers['If-None-Match']!=='one')throw Error('missing conditional header');return {status:304,headers:{get:()=>null}}}
      return {ok:false,status:503,json:async()=>({error:'warming'})};};
    const [a,b]=await Promise.all([client.getFresh('/shared-test'),client.getFresh('/shared-test')]);
    if(calls!==1)throw Error('duplicate simultaneous requests');a.data.a=99;if(b.data.a!==1)throw Error('mutated copy');
    const c=await client.getFresh('/shared-test');if(c.changed||c.data.a!==1)throw Error('bad 304');
    try{await client.getFresh('/shared-test');throw Error('accepted 503')}catch(e){if(e.status!==503||!e.retryable)throw e}
    let value=null,draws=0,release;
    sandbox.fetch=()=>new Promise(resolve=>{release=resolve});
    const resource=SYS.liveResource({endpoint:'/resource-test',current:()=>value,accept:v=>value=v,onError:()=>{},hasNote:()=>false,render:()=>draws++});
    const p=resource.refresh(false),q=resource.refresh(true);if(p!==q)throw Error('force overlapped refresh');
    resource.suspend();release({ok:true,status:200,json:async()=>({old:true})});await p;resource.resume();
    if(value!==null||draws!==0)throw Error('superseded response was applied');
    if(!SYS.lawHref('ab12','study',{dex:4096}).endsWith('/law/ab12?dex=4096')||!SYS.lawHref('a b',3,{tab:'dex'}).endsWith('/law/a%20b?campaign=3&tab=dex')||!SYS.lawHref('ab12').endsWith('/law/ab12'))throw Error('law link contract');
  }finally{sandbox.fetch=old}
});

check('shared table and formatting policies preserve their distinct boundaries',()=>{
  const S=sandbox.GSD_SYSTEM;
  const expected=[['budget',3661,'1h1m1s'],['ladder',119.8,'2m00s'],['band',599.8,'10m00s'],['band',600,'10m'],['probe',0.001,'1ms'],['probe',0.000002,'2µs'],['clock',null,''],['clock',3599.8,'1 h 00 min'],['long',5370,'1 h 30 min'],['place',null,'?'],['place',5400,'1.5 h'],['dex-hours',0,'0'],['age-hours',48,'2.0 days'],['live',3661.9,'1h01m01s']];
  for(const [style,value,want] of expected)if(S.duration(value,style)!==want)throw Error(`${style} ${value}: ${S.duration(value,style)} != ${want}`);
  const rows=[{v:null,k:'z'},{v:1,k:'c'},{v:1,k:'a'},{v:3,k:'b'},{v:null,k:'d'}];
  const sorted=S.tableSort(rows,{value:r=>r.v,numeric:true,direction:-1,tie:(a,b)=>a.k.localeCompare(b.k)});
  if(sorted.map(r=>r.k).join('')!=='baczd')throw Error('missing values or tie policy changed');
  const kept=S.tableFilter(rows,{k:r=>r.k},{k:' C '});if(kept.length!==1||kept[0].k!=='c')throw Error('filter');
  const live=S.progressState(8,10,{typical:5}),done=S.progressState(1,10,{ended:{cls:'done'}}),failed=S.progressState(2,10,{ended:{cls:'failed'}});
  if(live.cls!=='overdue'||live.fraction!==0.8||done.fraction!==1||failed.fraction!==0.2)throw Error('progress policy');
});

check('1058: the register says what every class’s central law must hold, how many hold it and what the fleet does about it', () => {
  const map = sandbox.GSD_MAP;
  const centre = 'c1'.repeat(32);
  const need = { name: "healing of the law's own space", sizes: [1024, 4096, 16384], seeds: 3, version: 'gsd-own-space-healing-1+own_space_healing_criterion_3' };
  const dex = { path: '/data/192/export/dex_192_2026-12-11T19-00-00Z.zip', utc: '2026-12-11T19:00:00Z', counts: { laws: 331 }, kept: {}, folder: '/data/192/export',
    class_table: { contract: 'gsd-class-table-2', rule: 'r', radius: 0.1, not_classed: 2, required: [need], held_said: 'what every class’s central law must hold',
      held_counts: { [need.name]: { held: 0, partial: 1, outdated: 0, missing: 62 } },
      classes: [{ number: 3, name: 'C3', laws: 7, regions: [], outcomes: [], centre, code: 'S192-Z1-G0', signatures: 1, words: { empty: 'dark' }, groups: [],
        held: { [need.name]: { status: 'partial', sizes: { 1024: 'held', 4096: 'missing', 16384: 'missing' } } } },
        { number: 4, name: 'C4', laws: 2, regions: [], outcomes: [], centre: 'd2'.repeat(32), code: 'S192-Z2-G0', signatures: 1, words: { empty: 'kept' }, groups: [] }] },
    central_work: { at: '2026-12-11T19:05:00Z', said: 'each class’s central law read for what the register asks', owed: 40, under_way: 6,
      queued_now: [{ law: centre, n: 1024, seed: 0 }], waits: 3, store: { readings: 21 } } };
  map.render(Object.assign({}, FOCUS_PAGE, { dex }));
  const html = registerHtml();
  for (const want of ['What each class\u2019s central law must hold: healing of the law&#39;s own space: 0 held, 1 partial, 0 outdated, 62 missing.',
                      'On the fleet: 40 seeds owed, 6 under way, 1 queued at', '3 wait on a size their law has not run here; 21 readings kept.']) {
    if (!html.includes(want)) throw new Error(`the centres' readings lack "${want}": ${html.slice(0, 3000)}`);
  }
});

check('1029: the page of the work is the register: what it is doing (1070: no merge ticks)', () => {
  const map = sandbox.GSD_MAP;
  const centre = 'c1'.repeat(32);
  const dex = { path: '/data/191/export/dex_191_2026-12-09T16-00-00Z.zip', utc: '2026-12-09T16:00:00Z', counts: { laws: 858 }, kept: {}, folder: '/data/191/export',
    class_table: { contract: 'gsd-class-table-2', rule: 'a class’s laws taken by their signature', radius: 0.1, not_classed: 49,
      classes: [{ number: 3, name: 'C3', laws: 7, regions: ['Z3'], outcomes: ['dark everywhere'], centre, code: 'S191-Z117-G0', signatures: 2,
        words: { empty: 'dark', given: 'dark', square: 'dark', triangular: 'dark', cubic: 'dark', bcc: 'kept', fcc: 'dark', tesseract: 'kept' },
        groups: [{ centre, laws: 5, near: 4, widest: 0.083, terms: ['edge_count', 'degree_anchor k=4'], dynamics: 'zero temperature',
                   bounds: { beta: [2.0, 3.0], swap: [0.5, 0.5] } }] }] } };
  const listed = { name: 'dex_190_2026-12-09T07-20-07Z.zip', kind: 'archive', readable: true, part: 'dex', in_folder: true, study: '190', laws: 482, prior: 0 };
  const timeline = [{ key: 'read', name: 'read in', state: 'done', elapsed_seconds: 600, dexes: [{ bundle: 'dex_190_2026-12-09T07-20-07Z', mode: 'as recorded', judged: 482, laws: 482, state: 'done', ended_utc: '2026-12-09T13:10:00Z', since_utc: '2026-12-09T13:00:00Z' },
                                                          { bundle: 'dex_187_2026-12-06T21-43-59Z', mode: 'unverified prior', judged: 112, laws: 376, state: 'under way', ended_utc: null, since_utc: '2026-12-09T15:20:00Z' }] },
                    { key: 'class', state: 'under way', done: 118, of: 120 }];
  const page = Object.assign({}, FOCUS_PAGE, { dex, sync: { phases: [], timeline },
    imports: { folder: '/data/191/import', bundles: [listed], in_hand: { bundle: 'dex_187_2026-12-06T21-43-59Z', why: 'dex_187_2026-12-06T21-43-59Z is being verified: 112 of 376 of its laws judged' } } });
  map.render(page);
  const html = registerHtml();
  for (const want of ['id=mapRegisterDoing', '<th>import</th>', 'dex_187_2026-12-06T21-43-59Z is being verified: 112 of 376', '<th>classing</th>', '118 of 120 laws read at N=16,384',
                      '<th>export</th>', 'the last dex written', 'dex_191_2026-12-09T16-00-00Z.zip']) {
    if (!html.includes(want)) throw new Error(`the register lacks "${want}": ${html.slice(0, 3000)}`);
  }
  if (/<th>merge<\/th>|data-merge-name|data-map-do=merge/.test(html)) throw new Error('1070: no merge ticks on the Dex page');
  map.render(Object.assign({}, page, { dex: Object.assign({}, dex, { heals: [{ record: 'dex_187_2026-12-06T21-43-59Z', seeds: 7495, denied: 0, zero_temperature_longer_here: 30,
    by_size: { 64: { verified: 320, healed: 375, differs: 0, refused: 430, unread: 185 }, 65536: { verified: 0, healed: 0, differs: 0, refused: 0, unread: 793 } },
    unread: { level: 16384, seeds: 3, reasons: { 'above the size its law stopped at here': 0, 'above the size the read-in reads to': 793, 'beyond the seeds a read-in takes': 182, 'its law not run here': 3, 'to come': 0 },
      by_size: { 64: { 'beyond the seeds a read-in takes': 182, 'its law not run here': 3 }, 65536: { 'above the size the read-in reads to': 793 } }, words: {} } }] }) }));
  const healed = registerHtml();
  for (const want of ['<b>dex_187_2026-12-06T21-43-59Z</b> at the last write: 7,495 seeds of the record, 320 verified, 375 healed, 0 differs, 430 refused, 978 unread',
                      '30 zero-temperature seeds healed longer here than recorded', '793 above the size the read-in reads to', '182 beyond the seeds a read-in takes',
                      '(the read-in reads to N=16,384 on 3 seeds)', '<td>65,536</td>', '182 beyond the seeds a read-in takes; 3 its law not run here']) {
    if (!healed.includes(want)) throw new Error(`the heal is not said whole: "${want}" in ${healed.slice(healed.indexOf('map-heal') - 20, healed.indexOf('map-heal') + 1600)}`);
  }
  map.render(Object.assign({}, page, { dex: Object.assign({}, dex, { compression: { contract: 'gsd-class-compression-1', rule: 'a rule is one leaf',
    laws: { said: '106 classed laws in 19 classes (7 of one), 13 terms at play', classes: 19, points: [{ rules: 1, share: 0.245, held_out: 0.245, held_out_by_zone: 0.05 }, { rules: 8, share: 0.745, held_out: 0.641, held_out_by_zone: 0.31 }],
      by_zone: { rule: 'held out by zone', zones: 86, largest: 20 },
      behaviours: { rule: 'a behaviour is the classes that agree', count: 12, single: 3, two_ways: 0, best_held_out: { rules: 12, held_out: 0.7 }, best_by_zone: { rules: 16, held_out: 0.6 },
        behaviours: [{ name: 'B1', laws: 40, classes: ['C4', 'C72'], words: { empty: 'dark', given: 'unknown' } }] },
      starts: { empty: { words: 3, most_common: 0.57, needed: { rules: 3, held_out: 0.87 } }, given: { words: 4, most_common: 0.77, needed: null } },
      branches: [{ class: 'C4', right: 61, laws: 62, of_class: 0.95, conditions: 2, rule: 'induced_square_count coupling > 0.6079 and degree_anchor > 0.5' }] },
    zones: { said: '86 zones, one law of each, in 35 classes' } } }) }));
  const pressed = registerHtml();
  for (const want of ['id=mapCompression', 'How few rules tell the classes</b>: 106 classed laws in 19 classes', "one law of each zone, so a searched zone's near copies count once: 86 zones",
                      '<td>laws told</td><td>25%</td><td>75%</td>', '<td>held out</td><td>25%</td><td>64%</td>', 'empty: 3 rules, 87% held out', 'random: 90% not reached',
                      '<b>C4</b> 61 of 62 laws (95% of its class) by 2 conditions', '<td title="held out by zone">held out by zone</td><td>5%</td><td>31%</td>',
                      '<b>19 classes are 12 behaviours</b> where an unread start is unknown (3 of one): held out the best 70% with 12 rules, by zone 60% with 16',
                      '<td>B1</td><td>40</td><td>C4 C72</td><td>dark</td><td class=muted>unknown</td>']) {
    if (!pressed.includes(want)) throw new Error(`the compression is not said: "${want}" in ${pressed.slice(pressed.indexOf('mapCompression') - 30, pressed.indexOf('mapCompression') + 1500)}`);
  }
  map.render(Object.assign({}, page, { dex: Object.assign({}, dex, { early_gate: { contract: 'gsd-early-gate-1', mode: 'measured', rule: 'a law\'s eight words at N=1,024',
    said: '257 laws read at N=1,024 and at 4,096; the gate would have held 13 laws (5%) and missed none; measured only, the gate holds nothing',
    settings: [{ key: '1024', hits: 20, agree: 0.97, held: 38, spared: 0.08, misses: 0, hidden_words: 0 }, { key: '256 and 1024', hits: 50, agree: 0.98, held: 13, spared: 0.03, misses: 2, hidden_words: 1 }],
    chosen: { missed: [{ law: 'e983637bc1de874a4403bfee57a5721f', class: 'C9', told: ['dark', 'dark'], read: ['full', 'dark'] }] } } }) }));
  const gated = registerHtml();
  for (const want of ['id=mapEarlyGate', '<b>The early gate, measured</b>: 257 laws read at N=1,024 and at 4,096', 'measured only, the gate holds nothing',
                      '<td>the words at 256 and 1024</td><td>50</td><td>98%</td><td>13</td><td>3%</td><td>2</td><td>1</td>', '<code>e983~874a4403~721f</code> C9: told dark | dark; read full | dark']) {
    if (!gated.includes(want)) throw new Error(`the early gate is not said: "${want}" in ${gated.slice(gated.indexOf('mapEarlyGate') - 30, gated.indexOf('mapEarlyGate') + 1500)}`);
  }
  const sync = getElementById('mapSync').innerHTML;
  for (const want of ['<code>dex_190_2026-12-09T07-20-07Z</code> as recorded: 482 of 482 judged, done', '<code>dex_187_2026-12-06T21-43-59Z</code> unverified prior: 112 of 376 judged, under way']) {
    if (!sync.includes(want)) throw new Error(`each dex's own check is not said under its phase: "${want}" in ${sync.slice(0, 1500)}`);
  }
});

check('1061 and 1126: the page of the dex\u2019s work opens on nine boxes: the dex in tiles, the import box alone, a push that waits said first with how long, and every long list behind its count', () => {
  const map = sandbox.GSD_MAP;
  const waits = 'its 3 seeds at N=64 are queued in campaign 41, none running';
  const push = Object.assign({}, FOCUS_PAGE.push, { pushed: FOCUS_PAGE.push.pushed.map((e, i) => (i ? e : Object.assign({}, e, { waits, waits_said: waits, waits_since: '2026-11-20T02:32:00Z' }))) });
  const check = { contract: 'gsd-dex-check-1', campaign: '15', counts: { confirmed: 2, held: 2 }, zone: { radius: 0.1, chosen: null, why: 'none left' },
                  laws: [{ law: 'aa'.repeat(32), code: 'S190-C1-G1', verdict: 'confirmed', agree: 24, sizes: [64, 256] }, { law: 'ab'.repeat(32), code: 'S190-C1-G2', verdict: 'denied', agree: 3, differ: 1, sizes: [64] }],
                  zones: [{ region: 'Z1', centre: 'aa'.repeat(32), of: '15', label: 'S190-C1-G1', stage: 'mapped', kind: 'ring', members: 2, edges: 6, held_to: 16384 }] };
  const dex = { path: '/data/192/export/dex_192_2026-12-11T23-16-56Z.zip', utc: '2026-12-11T23:16:56Z', folder: '/data/192/export', kept: { hourly: 24, daily: 7, monthly: 1 },
                counts: { laws: 582, zones: 375, mapped: 25, not_mapped: 4, parked: 84, one_reading: 262, readings: 7324, here: 2102, imported: 5222, verified_zones: 324, outcomes: 22, classes: 44 },
                steps: { archive: 11.7, own: 66.7 }, parts: { 'the laws': 0.2 } };
  map.render(Object.assign({}, FOCUS_PAGE, { push, dex, focus: Object.assign({}, FOCUS_PAGE.focus, { dex_check: check }),
                                              imports: { contract: 'gsd-imports-2', folder: '/data/192/import', exists: true, bundles: [] } }));
  const html = (id) => getElementById(id).innerHTML, text = (id) => getElementById(id).textContent;
  const dexBox = html('mapDex');
  for (const want of ['id=mapDexTiles', '<b>375</b><span>zones</span><small>25 mapped, 4 not mapped, 84 parked, 262 of one reading</small>', '<b>582</b><span>laws</span>',
                      '<b>7,324</b><span>readings</span>', '2,102 run here</span>, 5,222 imported', '<b>324</b><span>zones verified here</span>', '<b>44</b><span>classes found</span><small>22 outcomes</small>',
                      'the last dex, a register of zones: <code>dex_192_2026-12-11T23-16-56Z.zip</code>', 'write the dex now', '<summary>how it is written and kept</summary>',
                      'kept: 24 of the last day, 7 daily, 1 monthly', 'it took archive', 'in <code>/data/192/export</code>', 'id=mapRegisterDoing']) {
    if (!dexBox.includes(want)) throw new Error(`1061: the dex's box lacks "${want}": ${dexBox.slice(0, 900)}`);
  }
  if (dexBox.indexOf('id=mapDexTiles') > dexBox.indexOf('write the dex now') || /holding 582 laws/.test(dexBox)) throw new Error('1061: the dex opens on its tiles, not on a sentence of every count');
  if (/write the dex now|a register of zones|map-zones-done|map-dex-check/.test(html('mapSeed'))) throw new Error('1061: the import box holds the folder and its uploads alone');
  const head = html('mapPushHead');
  for (const want of ['id=mapPushHeadLine', 'pushing now: <b>', '<span class=warn title="' + waits + '">waits for <span class=map-since data-map-since="2026-11-20T02:32:00Z">', '</span>: ' + waits + '</span>',
                      '2 on the list, 1 waiting on something', '1 ended']) {
    if (!head.includes(want)) throw new Error(`1061: the push's first line lacks "${want}": ${head}`);
  }
  const list = html('mapPush');
  if (!list.includes('<b>pushing now</b> · <span class=warn title="' + waits + '">waits for ')) throw new Error(`1061: the law pushed now says what it waits on and for how long, in its own row: ${list.slice(0, 1200)}`);
  for (const [id, want] of [['mapQueueCount', '(' + FOCUS_PAGE.focus.queue.length + ')'], ['mapDoneCount', '(1)'], ['mapPushEndedCount', '(1)'], ['mapZonesDoneCount', '(1)'],
                            ['mapRegionsCount', '(1)'], ['mapDexLawsCount', '(2)'], ['mapFocusListCount', '(3)']]) {
    if (text(id) !== want) throw new Error(`1061: the fold ${id} says ${JSON.stringify(text(id))}, not ${want}`);
  }
  if (!html('mapZonesDone').includes('<td>Z1</td>') || !html('mapZonesDone').includes('held to N=16,384')) throw new Error('1061: the zones dealt with are in their fold');
  if (!html('mapDexLaws').includes('<b class=warn>denied</b>') || /<details/.test(html('mapDexLaws'))) throw new Error('1061: the dex’s laws as they read again are one table in their fold');
  if (!html('mapZonesHead').includes('no zone left to choose') || !html('mapZonesHead').includes('2 confirmed')) throw new Error('1061: the zones’ box opens on the zone choice and its tally');
  map.render(Object.assign({}, FOCUS_PAGE, { focus: Object.assign({}, FOCUS_PAGE.focus, { queue: [], done: [] }) }));
  if (text('mapQueueCount') !== '' || text('mapDoneCount') !== '') throw new Error('1061: an empty fold carries no count');
  if (html('mapRunOn') !== '') throw new Error('1061: with no run-on list the import box says nothing of one');
  map.render(Object.assign({}, FOCUS_PAGE, { run_on_lists: [{ study: '174', held: 9, gate: 'nothing_read', at_n: 4096, bundle: 'study_174_x', run_on: 4, classes: { ring: 4 } }] }));
  if (!html('mapRunOn').includes('held laws a bundle names, to run on') || !html('mapRunOn').includes('data-map-do=run_on')) throw new Error('1061: a run-on list is offered in the import box');
  const shell = fs.readFileSync(path.join(uiDir, 'index.html'), 'utf8');
  const boxes = (id) => (shell.split(`<main id="${id}"`)[1] || '').split('</main>')[0].split('<section class="panel').length - 1;
  if (boxes('gsdMap') !== 9 || boxes('gsdHome') !== 5) throw new Error(`1061 and 1126: the page of the dex's work holds nine boxes, Home five: ${boxes('gsdMap')} against ${boxes('gsdHome')}`);
  map.render(FOCUS_PAGE);
});

check('1063: the record read again opens on the last doubling the dex counts, by size', () => {
  const map = sandbox.GSD_MAP;
  const doubling = { contract: 'gsd-doubling-2', laws: 386, cells: { cells: 890, no_move: 180, count_unchanged: 230, rearranged: 31, same_way: 472, past_its_seeds: 455 },
                     by_size: { 4096: { cells: 533, frozen: 167, same_way: 256, past_its_seeds: 251 }, 65536: { cells: 92, frozen: 13, same_way: 63, past_its_seeds: 64 } } };
  map.render(Object.assign({}, FOCUS_PAGE, { dex: { path: '/x/dex_192.zip', utc: 'now', counts: {}, kept: {}, doubling } }));
  const html = getElementById('mapVerify').innerHTML;
  for (const want of ['id=mapDoubling', '<b>the last doubling</b> of 890 certified cells', '180 without a move', '230 of an unchanged count (31 of them rearranged)', '472 every seed moving the same way', '455 past their seeds',
                      'N=4,096: 256 of 533', 'N=65,536: 63 of 92']) {
    if (!html.includes(want)) throw new Error(`1063: the last doubling lacks "${want}": ${html.slice(0, 900)}`);
  }
  map.render(Object.assign({}, FOCUS_PAGE, { dex: { path: '/x/dex_191.zip', utc: 'now', counts: {}, kept: {}, doubling: { contract: 'gsd-doubling-2', cells: null, said: 'no chain of this dex carries its course' } } }));
  if (!getElementById('mapVerify').innerHTML.includes('no chain of this dex carries its course')) throw new Error('1063: an older dex says it carries no course');
  map.render(FOCUS_PAGE);
});

const STUDY_ANSWER = {
  operations: { hours: 1204.2, probe_hours: 30.5, given_up_hours: 95.75, given_up_share: 0.0737,
                sizes: [{ n: 64, done: 1200, leased: 0, queued: 0, failed: 0, hours: 2.25, given_up_hours: 0 },
                        { n: 65536, done: 40, leased: 3, queued: 1690, failed: 2, hours: 1201.95, given_up_hours: 95.75 }],
                given_up: [{ ended: 'fleet_paused', words: 'stopped by a pause', runs: 12, hours: 95.75 }],
                failed: [{ ended: 'timeout', words: 'timeout', runs: 2, laws: 1 }],
                readings: { queued: 4, leased: 1, failed: [{ ended: 'memory_hard_cap', words: 'memory hard cap', runs: 3, laws: 2 }] },
                by_hour: [{ hour: '2026-12-22T20:00:00Z', runs: 5, hours: 3 }, { hour: '2026-12-22T21:00:00Z', runs: 10, hours: 6 }] },
  export: { state: 'none' }, access: { local_admin: true },
  bundles: [{ filename: 'log_196_x.zip', built_utc: '2026-12-22T21:10:00Z', bytes: 73400320, build_number: 1135,
              folder: 'export', seconds: 12.7, there: true, by_itself: true, campaigns: [{ campaign_id: '1', laws: 744, graphs: 31000 }, { campaign_id: '2', laws: 56, graphs: 1000 }] },
            { filename: 'log_196_gone.zip', built_utc: '2026-12-21T21:10:00Z', bytes: 1024, build_number: 1134, seconds: null, there: false, campaigns: [] }] };

check('the System page says how the study ran, and nothing of what it found', () => {
  const app = sandbox.GSD_APP;
  app.studyForTest = STUDY_ANSWER;
  app.renderStudy();
  const html = getElementById('studyOperations').innerHTML;
  for (const want of ['<b>1,204</b> core hours in runs', '(7.4%)', '65,536', '1,690', 'stopped by a pause: 12 runs', 'timeout: 2 runs of 1 laws', 'memory hard cap: 3 readings of 2 laws']) {
    if (!html.includes(want)) throw new Error(`the study's section lacks "${want}": ${html.slice(0, 1200)}`);
  }
  if (/score|geometry|verdict/i.test(html)) throw new Error('the study passes a verdict; that is the Dex');
});

check('an export is started and stopped by the admin alone, says its step, and its archive is a row to download or delete', () => {
  const app = sandbox.GSD_APP;
  const box = () => getElementById('studyExport').innerHTML;
  if (!/id=studyExportStart[^>]*>make the log now</.test(box()) || / disabled/.test(box())) throw new Error(`no log offered: ${box()}`);
  const row = getElementById('studyBundles').innerHTML;
  if (/href="[^"]*log_196_gone/.test(row) || !row.includes('log_196_gone.zip, no longer there')) throw new Error('1145: a log whose file is gone is offered for download');
  for (const want of ['href="/reports/study/bundles/log_196_x.zip"', '<th class=num>took</th>', '>12.7s</td>', 'export/', '70.0 MiB', '>800<', '>32,000<', 'data-study-delete="log_196_x.zip"', 'kept by itself']) {
    if (!row.includes(want)) throw new Error(`the archive's row lacks "${want}": ${row}`);
  }
  app.studyForTest = Object.assign({}, STUDY_ANSWER, { export: { state: 'making', started: 1766437000, step: { index: 5, of: 6, words: 'the tables' }, left_seconds: 9, last_seconds: 12.7 } });
  app.renderStudy();
  const making = getElementById('studyBundles').innerHTML;
  if (!/about 9(\.0)? ?s left/.test(box()) || !/study-making.*being made: step 5 of 6, the tables.*about 9(\.0)? ?s left/.test(making)) throw new Error(`1145: a log being made has its row and its time left: ${making}`);
  if (!/step 5 of 6, the tables/.test(box()) || !/id=studyExportStop/.test(box()) || /studyExportStart/.test(box())) throw new Error(`an export being made: ${box()}`);
  app.studyForTest = Object.assign({}, STUDY_ANSWER, { export: { state: 'failed', why: 'the disk filled' }, access: {} });
  app.renderStudy();
  if (!/not made: the disk filled/.test(box()) || !/<button[^>]*studyExportStart[^>]* disabled[^>]*>make the log now</.test(box()) || !box().includes('needs the admin link or the passphrase in this tab')) throw new Error(`1147: a viewer sees the button, not to be pressed, and why: ${box()}`);
  if (/data-study-delete/.test(getElementById('studyBundles').innerHTML)) throw new Error('a viewer is offered to delete an archive');
  if (/Unfinished work/.test(getElementById('studyBundles').innerHTML)) throw new Error('a page whose server says nothing of a blob speaks of one');
  const blob = { said: 'the unfinished work of this folder', last: { filename: 'blob_201_b.zip', made_utc: '2026-12-24T20:09:01Z', why: 'the fleet was stopped', said: '1,110 unfinished runs; 6 go on from where they were saved' },
                 files: [{ filename: 'blob_201_b.zip', bytes: 3681008, modified: 1766606941 }, { filename: 'blob_201_a.zip', bytes: 1024, modified: 1766600000 }],
                 read_in: [{ file: 'blob_200_<x>.zip', read_utc: '2026-12-24T08:00:00Z', left: 1, said: '3 unfinished runs of study 200, build 1147: 2 go on from where they were saved, 1 could not be taken' }] };
  app.studyForTest = Object.assign({}, STUDY_ANSWER, { blob });
  app.renderStudy();
  const shown = getElementById('studyBundles').innerHTML;
  for (const want of ['Unfinished work', 'blob_201_b.zip', '3.5 MiB', 'the fleet was stopped: 1,110 unfinished runs; 6 go on', 'blob_201_a.zip', 'study-blob-read warn', 'blob_200_&lt;x&gt;.zip', '1 could not be taken', 'import/']) {
    if (!shown.includes(want)) throw new Error(`the blob beside the log lacks "${want}": ${shown.slice(-2200)}`);
  }
  if (!shown.includes('log_196_x.zip')) throw new Error('the log is gone from its place');
  app.studyForTest = Object.assign({}, STUDY_ANSWER, { blob: { said: 'x', last: null, files: [], read_in: [] } });
  app.renderStudy();
  if (!getElementById('studyBundles').innerHTML.includes('one is written at every stop and every pause')) throw new Error('an empty folder does not say when a blob is written');
  app.studyForTest = null;
});

checkAsync('1008: every region a redraw writes a dropdown into is patched in place, so the tick never closes an open one', async () => {
  const live = new Set(sandbox.GSD_APP.LIVE_HOSTS);
  const loose = [...elements.values()].filter((el) => el.id && /<select\b/i.test(String(el.innerHTML || '')) && !live.has(el.id))
    .map((el) => el.id);
  if (loose.length) throw new Error(`redrawn whole, so an open dropdown closes at the next tick: ${loose.join(', ')}`);
  if (live.has('fleetOrder') || live.has('startTable') || live.has('homeFilters')) throw new Error(`the live regions: ${[...live].join(', ')}`);
});

(async () => {
  for (const [label, fn] of asyncChecks) {
    try { await fn(); } catch (error) { failures.push(`${label}: ${error && error.message}`); }
  }
  if (layoutDump) fs.writeFileSync(process.env.GSD_LAYOUT_DUMP, JSON.stringify(Object.fromEntries(layoutDump)));
  if (failures.length) {
    console.log('FAIL');
    failures.forEach((line) => console.log(line));
    process.exit(1);
  }
  console.log('OK');
})();
