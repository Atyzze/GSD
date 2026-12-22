const fs = require('fs');
const path = require('path');
const vm = require('vm');

const uiDir = process.argv[2];
const source = fs.readFileSync(path.join(uiDir, 'system.js'), 'utf8');
const failures = [];
const expect = (ok, what) => { if (!ok) failures.push(what); };

function makeClock() {
  const clock = { now: Date.parse('2026-12-10T09:00:00Z'), queue: [], seq: 0 };
  clock.setTimeout = (fn, ms) => { const id = ++clock.seq; clock.queue.push({ id, at: clock.now + Math.max(0, +ms || 0), fn }); return id; };
  clock.clearTimeout = (id) => { clock.queue = clock.queue.filter((t) => t.id !== id); };
  clock.setInterval = (fn, ms) => {
    const id = ++clock.seq;
    const again = () => { clock.queue.push({ id, at: clock.now + Math.max(1, +ms || 1), fn: () => { again(); fn(); } }); };
    again();
    return id;
  };
  clock.clearInterval = clock.clearTimeout;
  clock.advance = async (ms) => {
    const end = clock.now + ms;
    for (;;) {
      clock.queue.sort((a, b) => a.at - b.at || a.id - b.id);
      const next = clock.queue[0];
      if (!next || next.at > end) break;
      clock.queue.shift();
      clock.now = next.at;
      next.fn();
      for (let i = 0; i < 6; i += 1) await new Promise((done) => setImmediate(done));
    }
    clock.now = end;
    for (let i = 0; i < 6; i += 1) await new Promise((done) => setImmediate(done));
  };
  return clock;
}

function makeBrowser(clock, withLocks) {
  const store = new Map();
  const channels = new Map();
  const browser = { sources: [], store, locks: null };
  browser.localStorage = {
    getItem: (key) => (store.has(key) ? store.get(key) : null),
    setItem: (key, value) => { store.set(key, String(value)); },
    removeItem: (key) => { store.delete(key); },
  };
  browser.BroadcastChannel = class {
    constructor(name) { this.name = name; this.onmessage = null; (channels.get(name) || channels.set(name, []).get(name)).push(this); }
    postMessage(data) {
      for (const other of channels.get(this.name) || []) {
        if (other !== this && other.onmessage) Promise.resolve().then(() => other.onmessage({ data: JSON.parse(JSON.stringify(data)) }));
      }
    }
    close() {}
  };
  if (withLocks) {
    const held = new Map();
    browser.locks = {
      request(name, fn) {
        const waiting = held.get(name) || held.set(name, []).get(name);
        return new Promise((done, fail) => {
          waiting.push(() => Promise.resolve().then(fn).then(done, fail));
          if (waiting.length === 1) waiting[0]();
        });
      },
    };
  }
  browser.EventSource = class {
    constructor(url) { this.url = url; this.listeners = {}; this.closed = false; browser.sources.push(this); }
    addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
    emit(type, data) { (this.listeners[type] || []).forEach((fn) => fn({ data: JSON.stringify(data) })); }
    close() { this.closed = true; }
  };
  return browser;
}

function openTab(clock, browser, answer) {
  const asked = [];
  const document = { hidden: false, getElementById: () => null, addEventListener() {}, removeEventListener() {},
                     documentElement: { dataset: {}, style: { setProperty() {} } }, body: null, querySelector: () => null,
                     querySelectorAll: () => [], readyState: 'complete', scripts: [] };
  const FakeDate = class extends Date {
    constructor(...given) { super(...(given.length ? given : [clock.now])); }
    static now() { return clock.now; }
  };
  const sandbox = {
    console, Math, JSON, Number, String, Array, Object, Boolean, Error, RangeError, Set, Map, Intl, isNaN, isFinite,
    parseFloat, parseInt, encodeURIComponent, decodeURIComponent, URLSearchParams, URL, Promise, AbortController,
    TextEncoder, TextDecoder, structuredClone, Date: FakeDate, document,
    setTimeout: clock.setTimeout, clearTimeout: clock.clearTimeout, setInterval: clock.setInterval, clearInterval: clock.clearInterval,
    location: { href: 'http://127.0.0.1:8765/reports', pathname: '/reports', search: '', hash: '' },
    history: { pushState() {}, replaceState() {} },
    localStorage: browser.localStorage, BroadcastChannel: browser.BroadcastChannel, EventSource: browser.EventSource,
    navigator: browser.locks ? { locks: browser.locks } : {},
    addEventListener() {}, removeEventListener() {}, dispatchEvent() { return true; },
    CustomEvent: class { constructor(type, init) { this.type = type; this.detail = (init || {}).detail; } },
    GSD_UI_CONFIG: { basePath: '', buildNumber: '1035', runtimeFingerprint: 'test', runtimeShort: 'test', homeHref: '/' },
    fetch: (url, init) => {
      asked.push(String(url));
      return answer(String(url), init || {});
    },
  };
  sandbox.window = sandbox;
  sandbox.globalThis = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(source, sandbox, { filename: 'system.js' });
  return { sandbox, document, asked, sys: sandbox.GSD_SYSTEM };
}

const ok = (body) => Promise.resolve({ ok: true, status: 200, headers: { get: () => null }, json: () => Promise.resolve(body),
                                       text: () => Promise.resolve(JSON.stringify(body)) });

async function oneStreamPerBrowser(withLocks) {
  const clock = makeClock();
  const browser = makeBrowser(clock, withLocks);
  const tabs = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(() => openTab(clock, browser, () => ok({ link: 'none' })));
  const heard = tabs.map(() => []);
  tabs.forEach((tab, i) => { tab.sys.onWork((said) => heard[i].push(said)); });
  await clock.advance(3000);
  const how = withLocks ? 'with Web Locks' : 'with the shared lease (no Web Locks off a secure origin)';
  expect(browser.sources.filter((s) => !s.closed).length === 1, `${how}: ten tabs of one browser opened ${browser.sources.filter((s) => !s.closed).length} event streams`);
  const leader = browser.sources.find((s) => !s.closed);
  if (!leader) return;
  leader.emit('hello', { contract: 'gsd-events-2' });
  await clock.advance(10);
  leader.emit('work', { tables: ['jobs'], runs: true, readings: false });
  await clock.advance(10);
  await clock.advance(3000);
  expect(heard.every((said) => said.length === 1 && said[0].runs === true),
         `${how}: the leader's work event did not reach every tab: ${JSON.stringify(heard.map((said) => said.length))}`);
  expect(tabs.every((tab) => tab.sys.eventsLive), `${how}: a tab does not know the shared stream is live`);
  expect(tabs.filter((tab) => tab.sys.eventsLeading).length === 1, `${how}: not exactly one tab leads`);
  const late = openTab(clock, browser, () => ok({ link: 'none' }));
  late.sys.followEvents();
  await clock.advance(3000);
  expect(late.sys.eventsLive && !late.sys.eventsLeading, `${how}: a tab opened after the stream began does not know it is live`);
  expect(browser.sources.filter((s) => !s.closed).length === 1, `${how}: a tab opened later opened a stream of its own`);
}

async function theStreamSaysWhenToAsk() {
  const clock = makeClock();
  const browser = makeBrowser(clock, true);
  const tab = openTab(clock, browser, () => ok({ link: 'none' }));
  const asked = { told: 0, resting: 0 };
  let last = 0, late = 0;
  tab.sys.followEvents();
  await clock.advance(500);
  const stream = browser.sources[0];
  stream.emit('hello', { contract: 'gsd-events-2' });
  tab.sys.every('told', () => { asked.told += 1; last = clock.now; });
  tab.sys.every('resting', () => { asked.resting += 1; }, { rest: () => 4000 });
  let frames = 0;
  tab.sys.every.frame('clocks', () => { frames += 1; });
  await clock.advance(10000);
  expect(asked.told >= 9 && asked.told <= 11, `a box with nothing said to it asked ${asked.told} times in 10 s, not once a second`);
  expect(asked.resting >= 2 && asked.resting <= 4, `a box that rests four seconds asked ${asked.resting} times in 10 s`);
  expect(frames >= 39 && frames <= 41, `the clocks were drawn ${frames} times in 10 s, not four times a second`);
  for (let i = 0; i < 12; i += 1) {
    await clock.advance(1700);
    const before = asked.resting, at = clock.now;
    tab.sys.every.tell('resting', 'told');
    await clock.advance(300);
    late += asked.resting === before + 1 && last >= at ? 0 : 1;
  }
  expect(late === 0, `${late} of 12 times a box told that something moved had not asked within 0.3 s`);
  const before = asked.told;
  for (let i = 0; i < 40; i += 1) { tab.sys.every.tell(); await clock.advance(250); }
  expect(asked.told - before <= 20, `told four times a second for 10 s, a box asked ${asked.told - before} times, more than twice a second`);
  const heard = [];
  tab.sandbox.dispatchEvent = (event) => { if (event.type === 'gsd:moved') heard.push(event.detail); return true; };
  stream.emit('pulse', { at: clock.now, moved: ['landscape:study'] });
  stream.emit('pulse', { at: clock.now, host: { cpu_percent: 7 } });
  expect(JSON.stringify(heard) === '[["landscape:study"]]', `the page heard ${JSON.stringify(heard)} move`);
  expect(tab.sys.live.pulses === 2, `${tab.sys.live.pulses} pulses heard of 2`);
  tab.document.hidden = true;
  const drawn = frames;
  await clock.advance(10000);
  expect(frames === drawn, `a hidden tab drew ${frames - drawn} frames`);
}

async function aBoxThatTakesLongRestsFourTimesThat() {
  const clock = makeClock();
  const tab = openTab(clock, makeBrowser(clock, true), () => ok({ link: 'none' }));
  let asked = 0;
  tab.sys.every('slow', () => { asked += 1; return new Promise((done) => clock.setTimeout(done, 1000)); });
  await clock.advance(20000);
  expect(asked >= 3 && asked <= 5, `a box answered in 1 s was asked ${asked} times in 20 s: one second in five is its share`);
}

async function hiddenTabsAreSilent() {
  const clock = makeClock();
  const browser = makeBrowser(clock, true);
  const tab = openTab(clock, browser, () => ok({ link: 'none' }));
  let polls = 0;
  tab.sys.every('probe', () => { polls += 1; return tab.sys.getJson('/api/overview/study'); });
  await clock.advance(9000);
  expect(polls >= 2, `a visible tab polled ${polls} times in 9 s`);
  tab.document.hidden = true;
  const before = tab.asked.length;
  await clock.advance(120000);
  expect(tab.asked.length === before, `a hidden tab asked ${tab.asked.length - before} times in two minutes: ${tab.asked.slice(before, before + 5).join(', ')}`);
  tab.document.hidden = false;
  await clock.advance(9000);
  expect(tab.asked.length > before, 'the tab did not ask again once it was shown');
}

async function busyServerIsLeftAlone() {
  const clock = makeClock();
  const browser = makeBrowser(clock, true);
  let busy = true;
  const tab = openTab(clock, browser, (url) => (busy && /overview/.test(url)
    ? Promise.resolve({ ok: false, status: 503, headers: { get: (name) => (name === 'Retry-After' ? '20' : null) },
                        json: () => Promise.resolve({ error: 'dashboard database capacity busy', retryable: true }) })
    : ok({ link: 'none' })));
  tab.sys.every('probe', () => tab.sys.getJson('/api/overview/study').catch(() => null));
  await clock.advance(5000);
  const first = tab.asked.filter((url) => /overview/.test(url)).length;
  await clock.advance(14000);
  const during = tab.asked.filter((url) => /overview/.test(url)).length - first;
  expect(first === 1 && during === 0, `a 503 with Retry-After: 20 was asked ${first} times in 5 s and ${during} times more within 19 s`);
  busy = false;
  await clock.advance(30000);
  expect(tab.asked.filter((url) => /overview/.test(url)).length > first, 'the tab never asked again after the wait');
}

async function aSilentServerFreesTheConnection() {
  const clock = makeClock();
  const browser = makeBrowser(clock, true);
  const tab = openTab(clock, browser, (url, init) => (/overview/.test(url)
    ? new Promise((_done, fail) => { if (init.signal) init.signal.addEventListener('abort', () => fail(new Error('aborted'))); })
    : ok({ link: 'none' })));
  let ended = null;
  tab.sys.getJson('/api/overview/study').then(() => { ended = 'answered'; }, (error) => { ended = error; });
  await clock.advance(36000);
  expect(ended && ended.retryable && /no answer in 35 s/.test(String(ended.message)),
         `a request the server never answers was not given up after 35 s: ${ended && ended.message}`);
}

(async () => {
  for (const [label, run] of [['one stream per browser, Web Locks', () => oneStreamPerBrowser(true)],
                              ['one stream per browser, shared lease', () => oneStreamPerBrowser(false)],
                              ['the stream says when to ask', theStreamSaysWhenToAsk],
                              ['a box that takes long rests', aBoxThatTakesLongRestsFourTimesThat],
                              ['hidden tabs are silent', hiddenTabsAreSilent],
                              ['a busy server is left alone', busyServerIsLeftAlone],
                              ['a silent server frees the connection', aSilentServerFreesTheConnection]]) {
    try { await run(); } catch (error) { failures.push(`${label}: ${error && error.stack}`); }
  }
  if (failures.length) {
    console.log('FAIL');
    failures.forEach((line) => console.log(line));
    process.exit(1);
  }
  console.log('OK');
})();
