const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const global = path.join(path.dirname(path.dirname(process.execPath)), 'lib', 'node_modules', 'playwright');
  for (const name of ['playwright', global]) {
    try { return require(name); } catch (error) {  }
  }
  return null;
}

const [uiDir, wayPath] = process.argv.slice(2);
const { ways, ends, n } = JSON.parse(fs.readFileSync(wayPath, 'utf8'));
const LAW = 'a1'.repeat(32), JOB = 'job-1';
const saved = (end) => ({ at: new Date().toISOString(), moves: end.sweeps * n, sweeps: end.sweeps, seconds: 300, energy: end.energy * n, h: end.energy, above: end.energy + 4, edges: end.edges.length, mean_degree: 4, graph: end.drawn, video: 'v' });
let end = ends[0], way = { ...ways[0], count: 0, frames: '', state: 'making' }, over = false, refused = false;
const curvesOf = (last) => ({ sweeps: [1 / n, 8.328, 166.547, last.sweeps], h: [80, 5, -2, last.energy], mean_degree: [0, 3.5, 4.1, 2 * last.edges.length / n], largest: [1 / n, 1 / n, 1, 1], taken: [null, 0.5, 0.1, 0.01], taken_add: [null, 0.6, 0.05, null], taken_swap: [null, 0.4, 0.2, null], taken_delete: [null, 0.5, 0.05, null] });
const run = () => ({ contract: 'gsd-run-window-3', job: JOB, law: LAW, name: 'C0 a1a1~a1a1a1a1~a1a1', campaign: '3', spec: { terms: [{ op: 'degree_anchor', params: { k: 4 }, coeff: { c0: 5, scale: 'one' } }], dynamics: { beta: 4, move_mix: { add: 0.5, delete: 0.5, swap: 0 } } }, n, start: 'empty', seed: 5, in_motion: true, state: over ? 'over' : 'running', status: 'leased', asked_utc: '2026-12-24T18:00:00Z',
  spent: { before: 600, since: null }, line: { press: null, first: false, but: null }, lowest: -4, saved: over ? null : saved(end), not_saved: null, graph: over ? null : { ...end, same: false, sheets: { whole: false, said: 'no closed sheet yet' } }, curves: over ? null : curvesOf(end), decisions: null, engines: null, videos: { kept: [], films: [] } });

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
  const failures = [], asked = [], expect = (ok, what) => { if (!ok) failures.push(what); };
  const html = fs.readFileSync(path.join(uiDir, 'run.html'), 'utf8').replace(/__GSD_BASE_PATH_JSON__/g, '""').replace(/__GSD_BUILD_NUMBER__/g, '1').replace(/__GSD_RUNTIME_FINGERPRINT__/g, 'f'.repeat(16)).replace(/__GSD_RUNTIME_SHORT__/g, 'ffffffff').replace(/__GSD_HOME_HREF__/g, '/').replace(/__GSD_DEV_MODE__/g, 'false');
  const opened = async (more = {}) => {
    const page = await (await browser.newContext({ viewport: { width: 1400, height: 1000 }, ...more })).newPage();
    page.on('pageerror', (error) => failures.push(`an error in the page: ${String(error.stack || error).slice(0, 300)}`));
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()), json = (body) => route.fulfill({ contentType: 'application/json', body: JSON.stringify(body) }), asset = path.join(uiDir, url.pathname.replace(/^\/assets\//, ''));
      if (url.pathname.startsWith('/assets/') && fs.existsSync(asset)) return route.fulfill({ path: asset });
      if (url.pathname.startsWith('/run/')) return route.fulfill({ contentType: 'text/html', body: html });
      if (url.pathname !== '/api/focus/run') return json({});
      if (!url.searchParams.has('way')) return json(run());
      const [reel, after] = [url.searchParams.get('way'), +url.searchParams.get('after')]; asked.push([reel, after]);
      if (refused) return json({ reel: 'r', state: 'refused', why: 'it is another run', count: 0, from: 0, frames: '' });
      const from = reel === way.reel ? Math.min(after, way.count) : 0;
      return json({ ...way, from, frames: way.count ? way.parts[from] : '' });
    });
    await page.goto(`http://gsd.test/run/${JOB}`);
    await page.waitForSelector('#runMotion canvas', { timeout: 15000 });
    return page;
  };
  const now = (page) => page.evaluate(() => { const p = window.GSD_RUN.view.player, told = document.querySelector('.motion-now').innerText; return { at: p.at, end: p.end, links: [...p.links.keys()].sort((a, b) => a - b), turn: p.turn, tilt: p.tilt, playing: p.playing, told, said: document.querySelector('.motion-said').textContent }; });
  const lit = (page) => page.evaluate(() => { const c = document.querySelector('#runMotion canvas'), data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let count = 0; for (let at = 3; at < data.length; at += 4) if (data[at]) count += 1; return count; });
  const linksOf = (graph) => graph.edges.map(([a, b]) => a * 65536 + b).sort((a, b) => a - b).join();
  const until = (page, what, given) => page.waitForFunction(what, given, { timeout: 30000 }).then(() => true, () => false);
  try {
    let page = await opened();
    await page.waitForTimeout(800);
    let was = await now(page);
    expect(was.links.join() === linksOf(ends[0]) && await lit(page) > 500 && was.said.includes('being filled in'), `before its way is there the last graph stands, drawn: ${JSON.stringify([was.at, was.said])}`);
    const turned = was.turn; await page.waitForTimeout(500);
    expect((await now(page)).turn > turned + 0.05, 'and turns by itself');

    way = { ...ways[0], state: 'making' };
    expect(await until(page, (count) => window.GSD_RUN.view.made.length === count, ways[0].count), 'the frames come as they are made');
    expect(await until(page, () => window.GSD_RUN.view.player.at < 30), 'and it begins again, from the start');
    was = await now(page); await page.waitForTimeout(1500); const later = await now(page);
    expect(later.at > was.at + 5 && later.end === ways[0].count, `by itself it goes on to the last graph: ${was.at}, ${later.at} of ${later.end}`);
    expect(/^sweep [\d.,]+\n[\d.]+ a node above the lowest\nno shape yet$/.test(later.told), `it says which moment that is: ${JSON.stringify(later.told)}`);
    await page.evaluate(() => { const p = window.GSD_RUN.view.player; p.seek(1); });
    expect(await until(page, () => window.GSD_RUN.view.player.at < 20), 'after a rest at the end it begins anew');

    const stage = await (await page.$('#runMotion canvas')).boundingBox(), middle = [stage.x + stage.width / 2, stage.y + stage.height / 2];
    await page.mouse.move(...middle); await page.mouse.down(); await page.mouse.move(middle[0] + 5, middle[1], { steps: 2 });
    was = await now(page); await page.waitForTimeout(400);
    expect(Math.abs((await now(page)).turn - was.turn) < 1e-9, 'held, it does not turn by itself');
    await page.mouse.move(middle[0] + 105, middle[1] + 40, { steps: 5 }); const dragged = await now(page); await page.mouse.up();
    expect(Math.abs(dragged.turn - was.turn - 1) < 0.02 && Math.abs(dragged.tilt - was.tilt - 0.4) < 0.02, `it is turned by hand: ${JSON.stringify([was.turn, dragged.turn, was.tilt, dragged.tilt])}`);

    const cursor = () => page.evaluate(() => { const { plot, frames, player } = window.GSD_RUN.view; return { x: +/translate\(([\d.]+)/.exec(plot.mark.getAttribute('transform'))[1], now: plot.x(frames[Math.max(0, player.at)].sweeps), next: plot.x(frames[Math.min(player.end, Math.max(0, player.at) + 1)].sweeps), wide: plot.wide }; });
    await page.evaluate(() => window.GSD_RUN.view.player.seek(0.3)); await page.waitForTimeout(250);
    const before = await cursor(); await page.waitForTimeout(900); const after = await cursor();
    expect(after.x > before.x + 5 && [before, after].every((one) => one.x >= one.now - 1.5 && one.x <= one.next + 1.5), `as it plays the mark goes over the lines, at the sweep of the graph that is shown: ${JSON.stringify([before, after])}`);
    const keyAt = (sweeps) => page.evaluate((at) => { const { plot } = window.GSD_RUN.view; plot.looksAt(at); const said = Object.fromEntries(Object.entries(plot.cells).map(([name, one]) => [name, one.textContent])); plot.looksAt(null); return said; }, sweeps);
    const largest = (frames, at) => { const links = new Map(); frames.slice(0, at + 1).forEach((frame) => { for (let k = 0; k < frame.went.length; k += 2) links.delete(`${frame.went[k]}/${frame.went[k + 1]}`); for (let k = 0; k < frame.came.length; k += 2) links.set(`${frame.came[k]}/${frame.came[k + 1]}`, [frame.came[k], frame.came[k + 1]]); }); const beside = Array.from({ length: n }, () => []); links.forEach(([a, b]) => { beside[a].push(b); beside[b].push(a); }); const seen = new Set(); let most = 0; for (let from = 0; from < n; from += 1) { if (seen.has(from)) continue; const reached = [from]; seen.add(from); for (const node of reached) for (const other of beside[node]) if (!seen.has(other)) { seen.add(other); reached.push(other); } most = Math.max(most, reached.length); } return most / n; };
    const kept = await page.evaluate(() => window.GSD_RUN.view.frames.map((frame) => ({ sweeps: frame.sweeps, largest: frame.largest, came: [...frame.came], went: [...frame.went] })));
    expect(kept.every((frame, at) => at % 7 || Math.abs(frame.largest - largest(kept, at)) < 1e-9), 'the size of the largest piece is that of the graph of each moment');
    const forming = kept.findIndex((frame) => frame.largest >= 0.3), share = `${+(100 * kept[forming].largest).toPrecision(3)}%`, told = await keyAt(kept[forming].sweeps);
    expect(kept[forming].sweeps < 166 && told.largest === share && kept[forming].largest < 0.9, `where the run counted it only at its start and at sweep 167, the plot goes by the graphs between: ${told.largest}, ${share}`);
    const [stale, there] = [await keyAt(8.33), kept.filter((frame) => frame.sweeps <= 8.33).pop()];
    expect(there.largest > 0.5 && stale.largest === `${+(100 * there.largest).toPrecision(3)}%`, `and not by the count the run still held from its start: ${stale.largest}, ${there.largest}`);
    const risen = await page.evaluate(() => [...document.querySelectorAll('#runRise [data-rise]')].map((one) => [+one.dataset.rise, +one.getAttribute('cx'), +one.getAttribute('cy')]));
    const apart = risen.slice(1).map(([sweeps, x], at) => (x - risen[at][1]) / (sweeps - risen[at][0]));
    expect(risen.length >= 12 && risen[0][2] > 140 && risen[risen.length - 1][2] < 34 && risen[risen.length - 1][0] < 64 && Math.max(...apart) < 1.05 * Math.min(...apart), `how it first formed has a window of its own, graph by graph, its sweeps evenly spaced: ${JSON.stringify([risen, apart])}`);
    const dot = await (await page.$(`#runRise [data-rise="${risen[8][0]}"]`)).boundingBox(); await page.mouse.click(dot.x + dot.width / 2, dot.y + 40);
    const gone = await page.evaluate(() => { const { frames, player } = window.GSD_RUN.view; return [frames[player.at].sweeps, player.playing]; }); await page.waitForTimeout(250);
    expect(gone[0] === risen[8][0] && !gone[1] && (await page.textContent('#runRise .rise-now')).startsWith(`${+(100 * kept.find((frame) => frame.sweeps === risen[8][0]).largest).toPrecision(3)}% at sweep`), `a press in it goes to that graph: ${gone}, ${await page.textContent('#runRise .rise-now')}`);

    await page.locator('.motion-line').scrollIntoViewIfNeeded(); const line = await (await page.$('.motion-line')).boundingBox();
    const wanted = await page.evaluate(() => { const { plot, frames } = window.GSD_RUN.view, at = Math.round(frames.length / 2); return { at, x: plot.x(frames[at].sweeps) }; });
    await page.mouse.click(line.x + wanted.x, line.y + 60);
    was = await now(page); await page.waitForTimeout(700); let held = await now(page);
    expect(was.at === wanted.at && held.at === was.at && !held.playing, `a press on the plot goes to that moment, and it stays there: ${JSON.stringify([was.at, held.at, was.end])}`);
    expect(await page.evaluate(() => { const v = window.GSD_RUN.view, wanted = window.GSD_MOTION.linksAfter(v.frames, v.player.at + 1); return wanted.size === v.player.links.size && [...wanted.keys()].every((link) => v.player.links.has(link)); }), 'with the links of that moment');
    end = ends[1]; way = { ...ways[1], state: 'whole' };
    expect(await until(page, ([count, drawn]) => window.GSD_RUN.view.made.length === count && window.GSD_RUN.view.graph.drawn === drawn, [ways[1].count, ends[1].drawn]), 'once the run has saved itself again its film is longer');
    held = await now(page);
    expect(held.at === was.at && held.end === ways[1].count && held.links.join() === was.links.join() && held.said === '', `the moment that is looked at stays where it is: ${JSON.stringify([was.at, held.at, held.end, held.said])}`);
    expect(asked.some(([reel, after]) => reel === ways[0].reel && after === ways[0].count), 'only what is new is asked for');
    const count = asked.length; await page.waitForTimeout(2500);
    expect(asked.length === count, `and with all of it there it asks no more: ${asked.length - count}`);
    await page.click('.motion-play');
    await page.evaluate(() => window.GSD_RUN.view.player.seek(0.97));
    expect(await until(page, () => { const p = window.GSD_RUN.view.player; return p.playing && p.at === p.end; }) && (await now(page)).links.join() === linksOf(ends[1]), 'let run, it ends on the graph as it was last saved, link for link');
    const laid = await page.evaluate(() => { window.GSD_RUN.view.plays(false); window.laid = window.GSD_RUN.view.player.goal; return window.GSD_RUN.view.frames[window.GSD_RUN.view.frames.length - 1].sweeps; });
    end = { ...ends[1], sweeps: 4 * ends[1].sweeps };
    expect(await until(page, (sweeps) => { const { frames, player, plot } = window.GSD_RUN.view; return frames[frames.length - 1].sweeps === sweeps && player.at === player.end && plot.end === sweeps && window.laid === player.goal; }, 4 * laid), 'a run that saves the same graph again goes on along the plot, and its picture stands still');
    const rests = await cursor(); expect(Math.abs(rests.x - (rests.wide - 8)) < 1, `and the mark stands at its end: ${JSON.stringify(rests)}`);
    const names = await page.evaluate(() => [...document.querySelectorAll('.motion-line rect title')].map((one) => one.textContent.split(': ')[1]));
    expect(names[0] === 'no shape yet' && names.includes(ends[1].looks), `its line is coloured by what the graph looked like: ${names}`);

    await page.evaluate(() => { window.canvas = document.querySelector('#runMotion canvas'); });
    over = true; way = { ...ways[1], state: 'whole', ended: true };
    expect(await until(page, () => document.querySelector('.run-state').textContent === 'over' && window.GSD_RUN.view.player.end + 1 === window.GSD_RUN.view.made.length) && await page.evaluate(() => window.canvas === document.querySelector('#runMotion canvas')), 'a run that is over goes on being shown');
    refused = true; over = false; end = { ...ends[1], drawn: 'three', sweeps: ends[1].sweeps + 1 };
    expect(await until(page, () => document.querySelector('.motion-said').textContent === 'Only its last graph is shown: it is another run.' && window.GSD_RUN.view.frames.length === 1), 'what cannot be made again says why');
    expect((await now(page)).links.join() === linksOf(ends[1]) && await lit(page) > 500, 'and its last graph still stands there');
    await page.close(); refused = false;

    page = await opened({ reducedMotion: 'reduce' });
    await until(page, (count) => window.GSD_RUN.view.made.length === count, ways[1].count); await page.waitForTimeout(300);
    was = await now(page); await page.waitForTimeout(700); held = await now(page);
    expect(was.at === was.end && held.turn === was.turn && held.at === was.at && await lit(page) > 500, `who asks for less movement sees the last graph, at rest: ${JSON.stringify([was.at, was.end, held.turn - was.turn])}`);
    const rest = await (await page.$('#runMotion canvas')).boundingBox();
    await page.mouse.move(rest.x + 200, rest.y + 200); await page.mouse.down(); await page.mouse.move(rest.x + 300, rest.y + 200); await page.mouse.up();
    expect((await now(page)).turn > was.turn + 0.9, 'and can turn it');
    await page.close();
  } finally {
    await browser.close();
  }
  if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; return; }
  console.log('OK');
})();
