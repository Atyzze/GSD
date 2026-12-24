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
const LASTS_MS = 2000;
const LAW = 'a1'.repeat(32);
const film = (start, seed) => ({ attempt: `film-${start}-s${seed}`, law: LAW, start, n: 64, seed, ends: 'lowest', cover: false });
const films = [film('empty', 21), film('square', 21), film('cubic', 21)];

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
      .replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1147')
      .replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff')
      .replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
    let sent = 0;
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.message || error).slice(0, 200)}`));
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'gsd.test') return route.abort();
      const file = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(file)) return route.fulfill({ path: file });
      if (!url.pathname.startsWith('/api/')) return route.fulfill({ contentType: 'text/html', body: html });
      if (url.pathname === '/api/events') return route.abort();
      if (url.pathname === '/api/focus/film') { sent += 1; return route.fulfill({ contentType: 'video/mp4', body: fs.readFileSync(videoPath) }); }
      const body = url.pathname !== '/api/focus/own-films' ? {} : { contract: 'gsd-own-films-1', said: '', share: 0.125, shares: [0, 0.125], at_once: 2, running: 0, queued: 0, made: films.length, count: 1, refused: 0,
        laws: [{ law: LAW, n: 64, links: 7, starts: ['empty'], settled: ['empty'], videos: films.length, on_the_way: 0, films }] };
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify(body) });
    });
    await page.goto('http://gsd.test/dex');
    const plays = (within) => page.evaluate((where) => [...document.querySelectorAll(`${where} video`)].map((v) => !v.paused), within);
    const all = (within, count) => page.waitForFunction(([where, many]) => { const found = [...document.querySelectorAll(`${where} video`)];
      return found.length === many && found.every((v) => !v.paused && v.readyState >= 3); }, [within, count], { timeout: 15000 }).then(() => true, () => false);
    await page.waitForSelector('[data-even-open]', { timeout: 15000 });
    expect(sent === 0, 'a video was asked for before it was shown');
    await page.evaluate(() => { window.begun = []; document.addEventListener('play', () => window.begun.push(performance.now()), true); });
    await page.click('[data-even-open]');
    expect(await all('#dexEven', 3), `one press on show plays every video: ${await plays('#dexEven')}`);
    const apart = await page.evaluate(() => Math.max(...window.begun) - Math.min(...window.begun));
    expect(apart >= 0 && apart < 100, `the videos were started ${Math.round(apart)} ms apart`);
    await page.waitForTimeout(LASTS_MS + 700);
    expect((await plays('#dexEven')).every(Boolean), 'a video stopped at its end');

    await page.evaluate(() => document.querySelector('#dexEven video').pause());
    films.push(film('fcc', 21));
    await page.evaluate(() => window.GSD_CLASSES.refreshEven(true));
    await page.waitForFunction(() => [...document.querySelectorAll('#dexEven video')].slice(1).every((v) => !v.paused) && document.querySelectorAll('#dexEven video').length === 4, null, { timeout: 15000 }).catch(() => {});
    expect((await plays('#dexEven')).join() === 'false,true,true,true', `a new video joins and one paused by hand stays paused: ${await plays('#dexEven')}`);
    await page.evaluate(() => document.querySelectorAll('#dexEven video').forEach((v) => v.pause()));
    await page.waitForTimeout(300);
    expect((await plays('#dexEven')).every((on) => !on), 'videos paused by hand went on by themselves');
    await page.evaluate(() => document.querySelectorAll('#dexEven video')[2].play());
    expect(await all('#dexEven', 4), `play on one plays all: ${await plays('#dexEven')}`);

    await page.click('[data-even-open]');
    expect((await plays('#dexEven')).length === 0, 'hide leaves no video');
    await page.evaluate((src) => { const group = document.createElement('div'); group.className = 'cls-films'; group.id = 'column'; group.style.display = 'block';
      group.innerHTML = Array.from({ length: 12 }, () => `<figure class=cls-film style="height:400px"><video controls loop muted playsinline preload=none src="${src}"></video></figure>`).join('');
      document.body.prepend(group); }, '/api/focus/film?attempt=one&part=film');
    await page.evaluate(() => scrollTo(0, 0));
    await page.evaluate(() => document.querySelectorAll('#column video')[1].play());
    await page.waitForTimeout(600);
    const top = await plays('#column');
    expect(top[0] && top[1] && !top[11] && top.filter(Boolean).length <= 4, `a long list plays what is in sight: ${top}`);
    await page.evaluate(() => document.querySelectorAll('#column video')[11].scrollIntoView());
    await page.waitForTimeout(600);
    const end = await plays('#column');
    expect(end[11] && !end[0], `further down the ones in sight play and the ones gone rest: ${end}`);
  } finally {
    await browser.close();
  }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; return; }
  console.log('OK');
})();
