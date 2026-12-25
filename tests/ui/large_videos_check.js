const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [port, many] = process.argv.slice(2).map(Number);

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
    const page = await browser.newPage();
    let refused = 0;
    page.on('response', (response) => { if (response.url().includes('/api/focus/film') && response.status() >= 400) refused += 1; });
    await page.goto(`http://127.0.0.1:${port}/run/a1`);
    await page.evaluate((count) => {
      document.body.innerHTML = '';
      window.looped = new Set();
      for (let at = 0; at < count; at += 1) {
        const video = document.createElement('video');
        Object.assign(video, { muted: true, loop: true, playsInline: true, width: 108, src: `/api/focus/film?law=a1&file=v${at}.mp4` });
        document.body.append(video);
        video.play().catch(() => {});
      }
    }, many);
    const moving = () => page.evaluate(() => [...document.querySelectorAll('video')].filter((video) => !video.paused && video.readyState >= 3 && video.currentTime > 0.5).length);
    for (let at = 0; at < 40 && await moving() < many; at += 1) await page.waitForTimeout(500);
    const playing = await moving();
    await page.evaluate(() => document.querySelectorAll('video').forEach((video) => { video.currentTime = video.duration - 1; }));
    for (let at = 0; at < 30; at += 1) { await page.waitForTimeout(400); await page.evaluate(() => document.querySelectorAll('video').forEach((video, at) => { if (video.currentTime > 0.1 && video.currentTime < 20) window.looped.add(at); })); }
    console.log(JSON.stringify({ playing, refused, looped: await page.evaluate(() => window.looped.size) }));
  } finally {
    await browser.close();
  }
})();
