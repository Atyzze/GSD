const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (err) { if (err.code !== 'MODULE_NOT_FOUND') throw err; }
  }
  return null;
}

const uiDir = process.argv[2], read = (name) => fs.readFileSync(path.join(uiDir, name), 'utf8');
const LAW = { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }, { op: 'a <i>new</i> term', params: {}, coeff: { c0: -1, scale: 'one' } }], dynamics: { beta: 4, locality: 0.4, move_mix: { add: 0.4, delete: 0.4, swap: 0.2 } } };

async function opened(browser, options) {
  const context = await browser.newContext({ acceptDownloads: true, ...options }), page = await context.newPage();
  await page.setContent(`<html data-theme="dark"><head><style>${read('system.css')}</style></head><body style="padding:140px 0 1600px"><div id="left" style="width:300px"></div><div id="right" style="width:180px;margin-left:auto"></div><p id="away">away</p><div id="room"></div></body></html>`);
  for (const name of ['term_visual.js', 'law_badge.js']) await page.addScriptTag({ content: read(name) });
  await page.evaluate((law) => { document.querySelector('#left').innerHTML = window.GSD_BADGE.html(law, { law: 'ab12'.repeat(16) }); document.querySelector('#right').innerHTML = window.GSD_BADGE.html(law); document.querySelector('#room').innerHTML = window.GSD_BADGE.row(law.terms, law.dynamics, 'cd34'.repeat(16)); }, LAW);
  return page;
}
const told = (page) => page.evaluate(() => { const box = document.querySelector('.law-tip'); if (!box || box.hidden) return null; const at = box.getBoundingClientRect(); return { head: box.children[0].textContent, text: box.children[2].textContent, inside: at.left >= 0 && at.right <= innerWidth && at.top >= 0 && at.bottom <= innerHeight, tags: box.querySelectorAll('i').length }; });

async function main() {
  const playwright = loadPlaywright();
  if (!playwright) { console.log('SKIP playwright is not installed'); return; }
  let browser;
  try { browser = await playwright.chromium.launch(); } catch (err) { console.log(`SKIP no browser: ${String(err.message).split('\n')[0]}`); return; }
  const failures = [], expect = (ok, what) => { if (!ok) failures.push(what); };
  try {
    const page = await opened(browser, { viewport: { width: 720, height: 600 } });
    expect(await told(page) === null, 'nothing is told before a sign is pointed at');
    const count = await page.locator('#left [data-tip]').count() + await page.locator('#right [data-tip]').count();
    expect(count > 40, `every sign can be pointed at: ${count}`);
    for (const side of ['#left', '#right']) for (let at = 0; at < await page.locator(`${side} [data-tip]`).count(); at += 1) {
      const one = page.locator(`${side} [data-tip]`).nth(at), want = await one.getAttribute('data-tip-head');
      await one.hover();
      const got = await told(page);
      if (!got || got.head !== want || !got.inside || got.tags) { failures.push(`pointing at "${want}" tells it at once, inside the window and as text: ${JSON.stringify(got)}`); break; }
    }
    await page.hover('#away');
    expect(await told(page) === null, 'and it goes when the pointer leaves');
    await page.hover('#left [data-badge-where] [data-tip]');
    expect((await told(page)).head === 'Near: 40%', 'the bar at the top says how many stay near');
    await page.click('#left [data-badge-moves] [data-tip]:nth-child(2)');
    const swap = await page.evaluate(() => { const box = document.querySelector('.law-tip'), drawn = [...box.querySelectorAll('svg g')]; return { pieces: drawn.map((g) => [g.querySelectorAll('line.new').length, g.querySelectorAll('circle').length]), words: box.textContent }; });
    expect(JSON.stringify(swap.pieces) === '[[2,4],[2,4]]' && swap.words.includes('Cuts two links and ties the same four dots together the other way'), `a swap is drawn as it is, two links before and two others after, on four dots: ${JSON.stringify(swap)}`);
    await page.mouse.move(700, 590);
    expect(((await told(page)) || {}).head === 'Swap: 20%', 'one that was tapped stays when the pointer leaves');
    await page.hover('#left [data-badge-heat]');
    expect((await told(page)).head === 'Swap: 20%', 'and when it passes another');
    const asked = () => page.evaluate(() => { const link = document.querySelector('.law-tip:not([hidden]) .law-ask'); return link && [link.getAttribute('href'), link.textContent]; });
    expect(((await asked()) || [])[0] === `/custom?law=${'ab12'.repeat(16)}` && (await asked())[1].includes('This one is locked'), `and asks whether to change it on the Custom page, since it cannot be changed here: ${JSON.stringify(await asked())}`);
    await page.click('#left [data-badge-moves] [data-tip]:nth-child(2)');
    expect(await told(page) === null, 'a second tap puts it away');
    await page.click('#left [data-badge-heat]'); await page.click('.law-tip');
    expect(await told(page) === null, 'as does a tap on what is told');
    await page.click('#left [data-badge-heat]'); await page.keyboard.press('Escape');
    expect(await told(page) === null, 'and so does Escape');
    await page.click('#left [data-badge-heat]');
    const gap = () => page.evaluate(() => Math.round(document.querySelector('#left [data-badge-heat]').getBoundingClientRect().top - document.querySelector('.law-tip').getBoundingClientRect().bottom)), before = await gap();
    await page.evaluate(() => window.scrollTo(0, 60)); await page.waitForTimeout(100);
    expect(await told(page) !== null && await gap() === before, 'it goes along with its sign when the page is scrolled');
    await page.keyboard.press('Escape'); await page.evaluate(() => window.scrollTo(0, 0));
    await page.click('#right [data-badge-heat]');
    expect(await asked() === null, 'a card that does not know its law asks nothing');
    await page.keyboard.press('Escape');

    const LAW_ID = 'ab12'.repeat(16), becomes = () => page.evaluate(() => [...document.querySelectorAll('#left [data-badge-end]')].map((one) => `${one.dataset.badgeEnd} ${one.querySelector('text').textContent}`)), said = () => page.evaluate(() => [...document.querySelectorAll('#left .law-seen text')].map((one) => one.textContent).join(' '));
    expect((await becomes()).length === 0, 'what it becomes is open at first');
    await page.evaluate(() => { window.touched = []; window.above = document.querySelector('#left .law-is').outerHTML; new MutationObserver((all) => all.forEach((one) => window.touched.push(one.target.closest('svg').getAttribute('class')))).observe(document.querySelector('#left'), { subtree: true, childList: true, attributes: true, characterData: true }); });
    const surfaces = { sizes: [{ n: 64, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 35, square: 8 } }, { kind: 'closed', name: 'Klein bottle', starts: { random: 9 } }] }] };
    await page.evaluate(([law, answer]) => window.GSD_BADGE.tell(law, answer), [LAW_ID, { surfaces }]);
    expect(JSON.stringify(await becomes()) === '["torus:35 80%","Klein bottle:9 20%"]', `and told on the card that stands there once it is known: ${JSON.stringify(await becomes())}`);
    await page.evaluate(() => { window.GSD_SYSTEM = { classOf: () => 12, route: (to) => to }; window.dispatchEvent(new CustomEvent('gsd:names')); });
    expect(await said() === 'C12 N=64 44 runs 80% 20%', `as is its class when another is given: ${await said()}`);
    expect(await page.evaluate(() => window.touched.length > 1 && window.touched.every((one) => one === 'law-seen') && window.above === document.querySelector('#left .law-is').outerHTML), `only the lower part is touched by it: ${JSON.stringify(await page.evaluate(() => window.touched))}`);
    expect(await page.evaluate((law) => window.GSD_BADGE.html(law, { law: 'ab12'.repeat(16) }).includes('data-badge-end="torus:35"'), LAW), 'and on every card of that law made after');
    const lower = () => page.evaluate(() => { const part = document.querySelector('#left .law-seen'), at = part.getBoundingClientRect(), box = part.getAttribute('viewBox').split(' ').map(Number); return { high: at.height, ratio: Math.abs(at.height / at.width - box[3] / box[2]), out: [...part.querySelectorAll('text, rect:not(.hit)')].filter((one) => { const own = one.getBoundingClientRect(); return own.bottom > at.bottom || own.top < at.top || own.left < at.left || own.right > at.right; }).length, order: [...part.querySelectorAll('[data-badge-size]')].map((one) => one.dataset.badgeSize).join() }; }), short = await lower();
    await page.evaluate(([law, answer]) => window.GSD_BADGE.tell(law, answer), [LAW_ID, { surfaces: { sizes: [...surfaces.sizes, { n: 256, kinds: [{ kind: 'closed', name: 'torus', starts: { empty: 52 } }, { kind: 'apart', name: '2 closed sheets apart', starts: { empty: 37 } }] }, { n: 1024, kinds: [{ kind: 'closed', name: 'Klein bottle', starts: { empty: 2 } }] }] } }]);
    const long = await lower(); expect(long.order === '1024:2,256:89,64:44' && long.high > short.high + 30 && long.ratio < 0.02 && !long.out, `a card that stands there grows by a line for each size that ends, the largest on top, and all of it stays inside: ${JSON.stringify([short, long])}`);
    await page.hover('#left [data-badge-size="256:89"] + [data-badge-end="torus:52"] > text'); expect(((await told(page)) || {}).head === 'Torus: 58%' && (await told(page)).text.includes('52 of 89 runs of 256 dots'), `each share tells of its own size: ${JSON.stringify(await told(page))}`); await page.hover('#away');
    const three = await page.evaluate(() => window.GSD_BADGE.drawing(document.querySelector('#left .law-badge'), true)), one64 = await page.evaluate(() => window.GSD_BADGE.drawing(document.querySelector('#left .law-badge'))); expect(['N=1,024<', 'N=256<', 'N=64<', 'as seen on'].every((part) => three.text.includes(part)) && three.tall > one64.tall + 100, `the picture has every size too: ${three.tall}, ${one64.tall}`);
    await page.evaluate(([law, answer]) => window.GSD_BADGE.tell(law, answer), [LAW_ID, { surfaces }]); expect((await lower()).high === short.high, 'and it is as short as before when they are gone');
    const saved = async (press) => { const [file] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }), press()]); return [file.suggestedFilename(), fs.readFileSync(await file.path())]; };
    const [name, text] = await saved(() => page.click('#left [data-badge-do="json"]')), law = JSON.parse(text);
    expect(name === 'ab12~ab12ab12~ab12.json' && law.law === 'ab12'.repeat(16) && JSON.stringify(law.spec) === JSON.stringify(LAW), `the law is saved whole: ${name}`);
    await page.evaluate(() => { window.GSD_BADGE.file = () => 'the page has a better one'; });
    expect(String((await saved(async () => { await page.focus('#left [data-badge-do="json"]'); await page.keyboard.press('Enter'); }))[1]) === 'the page has a better one', 'as the page keeps it where it does, by the keyboard too');

    const box = await page.locator('#left .law-is').evaluate((svg) => svg.getAttribute('viewBox').split(' ').map(Number)), sizeOf = (png) => [png.readUInt32BE(16), png.readUInt32BE(20)].join(), [picture, png] = await saved(() => page.click('#left [data-badge-do="picture"]'));
    expect(picture === 'ab12~ab12ab12~ab12.png' && png.subarray(1, 4).toString() === 'PNG' && sizeOf(png) === [3 * (box[2] + 2), 3 * (box[3] + 2)].map(Math.round).join(), `one press saves the law alone, as a picture: ${picture}, ${sizeOf(png)}`);
    const seenOn = (bytes, points) => page.evaluate(async ([bytes, points]) => { const image = await createImageBitmap(new Blob([new Uint8Array(bytes)])), canvas = document.createElement('canvas'), pen = canvas.getContext('2d'); canvas.width = image.width; canvas.height = image.height; pen.drawImage(image, 0, 0); return points.map(([x, y]) => [...pen.getImageData(Math.round(3 * (x + 1)), Math.round(3 * (y + 1)), 1, 1).data].join()); }, [[...bytes], points]);
    const colours = await seenOn(png, [[0.35 * box[2], 32], [0.95 * box[2], box[3] - 3], [-0.6, -0.6]]);
    expect(colours.join(' ') === '144,133,233,255 217,89,38,255 0,0,0,0', `with its own colours and round corners: ${JSON.stringify(colours)}`);
    const ways = await page.evaluate(() => { const box = document.querySelector('.law-tip'); return box.hidden ? null : [...box.querySelectorAll('[data-badge-way]')].map((one) => one.dataset.badgeWay).join(); });
    expect(ways === 'law.png,law.svg,seen.png,seen.svg', `and what is told offers the others: ${ways}`);
    await page.keyboard.press('Escape'); await page.hover('#away'); await page.hover('#left [data-badge-do="picture"]');
    const at = await page.locator('.law-tip').boundingBox(), from = await page.locator('#left [data-badge-do="picture"]').boundingBox(), to = await page.locator('[data-badge-way="seen.png"]').boundingBox();
    await page.mouse.move(from.x + from.width / 2, from.y + from.height / 2); await page.mouse.move(from.x + from.width / 2, at.y > from.y ? at.y - 5 : at.y + at.height + 5, { steps: 4 }); await page.mouse.move(to.x + to.width / 2, to.y + to.height / 2, { steps: 6 });
    const [whole, both] = await saved(() => page.mouse.click(to.x + to.width / 2, to.y + to.height / 2));
    expect(/^ab12~ab12ab12~ab12_seen_\d{4}-\d\d-\d\d\.png$/.test(whole) && both.readUInt32BE(20) > png.readUInt32BE(20) + 100, `the pointer can go there from the button, and the card with what was seen carries its day: ${whole}, ${sizeOf(both)}`);
    const drawn = await saved(() => page.click('[data-badge-way="seen.svg"]')), alone = await saved(() => page.click('[data-badge-way="law.svg"]')), day = await page.evaluate(() => new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }));
    expect(drawn[0].endsWith('.svg') && String(drawn[1]).includes(`as seen on ${day}`) && /N=64<[\s\S]*44 runs</.test(drawn[1]) && String(drawn[1]).includes('C12'), `as an SVG too, with the day in it: ${drawn[0]}`);
    expect(alone[0] === 'ab12~ab12ab12~ab12.svg' && !/as seen|44 runs|C12/.test(alone[1]) && String(alone[1]).includes('ab12~ab12ab12~ab12</text>'), `and the law alone says nothing of it: ${alone[0]}`);
    const stands = await page.evaluate((all) => all.map((text) => { const read = new DOMParser().parseFromString(text, 'image/svg+xml'); return [read.querySelector('parsererror') ? 'broken' : 'whole', read.querySelectorAll('a, [class], [data-tip], [href]').length, /color\(|oklab|color-mix|var\(/.test(text)].join(); }), [String(drawn[1]), String(alone[1])]);
    expect(stands.join(' ') === 'whole,0,false whole,0,false', `each stands by itself, in colours any program reads: ${stands}`);
    expect(await page.evaluate(() => !document.querySelector('#left .law-badge').children[2]), 'and nothing is left behind on the card');
    await page.keyboard.press('Escape');

    await page.click('#room .law-is', { position: { x: 30, y: 60 } });
    const opens = () => page.evaluate(() => { const over = document.querySelector('.law-full'); return over && { wide: over.querySelector('.law-badge').getBoundingClientRect().width, law: over.querySelector('[data-badge-law]').dataset.badgeLaw, reach: over.querySelectorAll('[tabindex="0"]').length }; }), one = await opens();
    expect(one && one.wide > 500 && one.law === 'cd34'.repeat(16) && one.reach === 4 && await told(page) === null, `a press on one drawn small opens it at full size: ${JSON.stringify(one)}`);
    expect((await saved(() => page.click('.law-full [data-badge-do="picture"]')))[0] === 'cd34~cd34cd34~cd34.png', 'where its buttons work');
    await page.keyboard.press('Escape'); expect(await told(page) === null && await opens(), 'Escape puts away what is told first'); await page.keyboard.press('Escape');
    expect(await opens() === null && await page.evaluate(() => document.activeElement === document.querySelector('#room .law-room')), 'and then the card, back to where it was opened');
    await page.keyboard.press('Enter'); expect(!!await opens(), 'the keyboard opens it too'); await page.click('.law-full .gsd-control'); expect(await opens() === null, 'and a press on close closes it');
    let downloads = 0; page.on('download', () => { downloads += 1; }); await page.click('#room [data-badge-do="json"]'); await page.waitForTimeout(200);
    expect(await opens() && downloads === 0, 'its small buttons open it as well, and save nothing by mistake'); await page.mouse.click(3, 300); expect(await opens() === null, 'a press beside it closes it');

    const phone = await opened(browser, { viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true });
    await phone.tap('#left [data-badge-heat]');
    expect(((await told(phone)) || {}).head === 'Temperature: 0.25 (beta 4)', 'on a phone a tap tells it');
    await phone.tap('#left [data-badge-heat]');
    expect(await told(phone) === null, 'and a second tap puts it away');
    await phone.tap('#left [data-badge-heat]'); await phone.tap('#away');
    expect(await told(phone) === null, 'as does a tap elsewhere');
    await phone.evaluate(() => { window.GSD_BADGE.here = 'ab12'.repeat(16); }); await phone.tap('#left [data-badge-hash]');
    expect(((await told(phone)) || {}).head === 'ab12~ab12ab12~ab12' && phone.url() === 'about:blank', 'on its own page its name leads nowhere, and tells the whole hash');
  } finally { await browser.close(); }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
}
main().catch((err) => { console.log('FAIL ' + err.stack); process.exitCode = 1; });
