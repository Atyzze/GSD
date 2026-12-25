const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [port, law, screen, many] = process.argv.slice(2);
const SCREENS = { phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }, desktop: { viewport: { width: 1280, height: 1400 } } };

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
  try {
    const page = await browser.newPage(SCREENS[screen]), errors = [], pages = {}, at = `http://127.0.0.1:${port}`;
    page.on('pageerror', (error) => errors.push(String(error.message || error).slice(0, 200)));
    const shown = (where) => page.evaluate((within) => { const found = [...document.querySelectorAll(`${within} video`)], small = (url) => url.includes('size=small');
      return [found.length, found.filter((video) => small(video.getAttribute('src')) && small(video.getAttribute('poster'))).length]; }, where);
    const drawn = async (name, address, where, press) => { await page.goto(at + address); if (press) { await page.waitForSelector(press, { timeout: 15000 }); await page.evaluate((what) => document.querySelector(what).click(), press); }
      await page.waitForSelector(`${where} video`, { state: 'attached', timeout: 15000 }); pages[name] = await shown(where); };
    await drawn('law', `/law/${law}`, '#lawVideos');
    await page.click('#videosPlay');
    await page.waitForFunction((count) => { const found = [...document.querySelectorAll('#lawVideos video')]; return found.length === count && found.every((video) => !video.paused && video.currentTime > 0.1 && video.videoWidth > 0); }, Number(many), { timeout: 60000 }).catch(() => {});
    const playing = await page.evaluate(() => [...document.querySelectorAll('#lawVideos video')].map((video) => (video.paused || !(video.currentTime > 0) ? 0 : video.videoWidth)));
    const downloads = await page.evaluate(() => { const found = [...document.querySelectorAll('#lawVideos [data-film-get]')]; return [found.length, found.filter((link) => link.href.includes('size=small')).length]; });
    await page.evaluate(() => document.querySelector('[data-video-larger]').click());
    await page.waitForFunction(() => { const video = document.querySelector('#filmPlayer video'); return video && video.currentTime > 0.1; }, null, { timeout: 30000 }).catch(() => {});
    const larger = await page.evaluate(() => { const video = document.querySelector('#filmPlayer video'); return video && { wide: video.videoWidth, whole_first: video.src.startsWith('blob:') }; });
    const late = (url) => url.pathname === '/api/focus/film' && (url.searchParams.get('file') || '').includes('square');
    await page.route(late, (route) => route.fulfill({ status: 503, contentType: 'application/json', body: '{}' }));
    await drawn('law', `/law/${law}`, '#lawVideos');
    await page.click('#videosPlay');
    const moving = () => page.evaluate(() => [...document.querySelectorAll('#lawVideos video')].filter((video) => !video.paused && video.currentTime > 0.1).length);
    for (let look = 0; look < 60 && await moving() < Number(many) - 1; look += 1) await page.waitForTimeout(250);
    const beside = await moving();
    await page.click('#videosPlay');
    await page.unroute(late);
    await page.waitForTimeout(4500);
    const rested = await page.evaluate(() => [...document.querySelectorAll('#lawVideos video')].filter((video) => !video.paused).length);
    await page.click('#videosPlay');
    for (let look = 0; look < 60 && await moving() < Number(many); look += 1) await page.waitForTimeout(250);
    const again = await moving();
    await drawn('run', '/run/job-1', '.run-videos');
    await drawn('dex', '/dex', '#dexEven', '[data-even-open]');
    await drawn('custom', '/custom', '#customLaws');
    console.log(JSON.stringify({ errors, pages, playing, downloads, larger, late: { beside, rested, again } }));
  } finally {
    await browser.close();
  }
})();
