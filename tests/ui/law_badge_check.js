const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [uiDir, given] = process.argv.slice(2);
const sandbox = { window: {} };
vm.createContext(sandbox);
for (const name of ['term_visual.js', 'law_badge.js']) vm.runInContext(fs.readFileSync(path.join(uiDir, name), 'utf8'), sandbox, { filename: name });
const B = sandbox.window.GSD_BADGE, failures = [], expect = (ok, what) => { if (!ok) failures.push(what); };
const { operators, laws, follows } = JSON.parse(fs.readFileSync(given, 'utf8'));

const law = (terms, dynamics) => ({ terms: terms.map(([op, c0, k, more]) => ({ op, params: k == null ? {} : { k }, coeff: { c0, scale: 'one', ...more } })), dynamics: { beta: 4, move_mix: { add: 0.425, delete: 0.425, swap: 0.15 }, ...dynamics } });
const BABE = law([['degree_anchor', 5, 4], ['induced_square_count', -6], ['square_edge_overlap', 1]]);
const placeOf = (html, op) => { const group = new RegExp(`<g data-badge-term="${op}" class="(on|off)"[^>]*>([\\s\\S]*?)<g transform="translate\\(([\\d.]+) ([\\d.]+)\\)"`).exec(html); return group && { on: group[1] === 'on', bars: [...group[2].matchAll(/<path d="M([\d.]+) ([\d.]+)V([\d.]+)Q[\d.]+ ([\d.]+)/g)].map((m) => ({ from: +m[2], to: +m[4] })), x: +group[3], middle: +group[4] }; };
const tallOf = (html, op) => { const [bar] = placeOf(html, op).bars; return bar.from - bar.to; };
const heatOf = (html) => { const found = /data-badge-heat="([^"]*)"[\s\S]*?<rect[^>]*class="tube"\/>(?:<rect [^>]*height="([\d.]+)")?/.exec(html); return found && { t: found[1], tall: +(found[2] || 0) }; };
const sharesOf = (html, name) => { const found = new RegExp(`data-badge-${name}="([^"]*)"`).exec(html); return found && Object.fromEntries(found[1].split(' ').filter(Boolean).map((one) => [one.split(':')[0], +one.split(':')[1]])); };

const missing = operators.filter((op) => op !== 'ollivier_curvature' && !B.places.includes(op));
expect(!missing.length && new Set(B.places).size === B.places.length, `every term a law can have has a place of its own: ${missing}`);
const first = B.html(BABE), xs = Object.fromEntries(B.places.map((op) => [op, placeOf(first, op).x]));
expect(new Set(Object.values(xs)).size === B.places.length, 'no two stand at the same place');
for (const spec of laws) {
  const html = B.html(spec), own = new Set(spec.terms.map((term) => term.op));
  if (!B.places.every((op) => placeOf(html, op).x === xs[op] && placeOf(html, op).on === own.has(op))) { failures.push(`a term stands at the same place in every law, and only a law's own terms are lit: ${JSON.stringify(spec.terms)}`); break; }
  for (const op of own) { const place = placeOf(html, op), terms = spec.terms.filter((term) => term.op === op); if (place.bars.length !== terms.length || place.bars.some((bar, at) => (bar.to < bar.from) !== (terms[at].coeff.c0 >= 0))) { failures.push(`a term that costs energy points up and one that pays it back points down: ${JSON.stringify(terms)}`); break; } }
  const where = sharesOf(html, 'where'), moves = sharesOf(html, 'moves'), near = spec.dynamics.locality || 0, whole = (shares) => Math.abs(Object.values(shares).reduce((sum, share) => sum + share, 0) - 1) < 1e-3, mix = spec.dynamics.move_mix, all = mix.add + mix.delete + mix.swap;
  if (!whole(where) || Math.abs((where.near || 0) - near) > 1e-4) { failures.push(`one bar says how many of its tries stay near: ${JSON.stringify([where, spec.dynamics])}`); break; }
  if (!whole(moves) || ['add', 'delete', 'swap'].some((kind) => Math.abs((moves[kind] || 0) - mix[kind] / all) > 1e-4)) { failures.push(`and the other what the rest of them try: ${JSON.stringify([moves, spec.dynamics])}`); break; }
  const order = ['data-badge-hash', 'data-badge-do', 'data-badge-where', 'data-badge-term', 'data-badge-heat', 'data-badge-moves', 'data-badge-seen'].map((name) => html.indexOf(name));
  if (Object.keys(moves).join() !== ['add', 'swap', 'delete'].filter((kind) => mix[kind] > 0).join()) { failures.push(`a swap stands between a new link and a cut: ${Object.keys(moves)}`); break; }
  if (order.some((at, i) => at < 0 || i && at < order[i - 1])) { failures.push(`its name is on top, with its buttons; near or anywhere comes next, then the terms and the heat, the moves close it, and what was seen of it stands under them: ${order}`); break; }
  const shown = [...html.matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map((m) => m[1]).join(' ').match(/[a-zA-Z]{2,}/g) || [];
  if (shown.some((word) => !['near', 'anywhere'].includes(word))) { failures.push(`near and anywhere are the only words on it: ${shown}`); break; }
}
expect(laws.length > 100, `on many laws: ${laws.length}`);
expect(tallOf(first, 'degree_anchor') > tallOf(first, 'square_edge_overlap') && Math.abs(tallOf(first, 'induced_square_count')) > tallOf(first, 'degree_anchor') && tallOf(first, 'square_edge_overlap') > tallOf(B.html(law([['square_edge_overlap', 0.05]])), 'square_edge_overlap'), 'a larger weight has a longer bar');
expect(placeOf(B.html(law([['degree_anchor', 1, 3], ['degree_anchor', 2, 6]])), 'degree_anchor').bars.length === 2, 'two of a kind stand side by side');

const cold = B.html({ ...BABE, dynamics: { ...BABE.dynamics, beta: 7 } }), zero = B.html({ ...BABE, dynamics: { ...BABE.dynamics, zero_temperature: true } }), without = (html) => html.replace(/<g data-badge-heat[\s\S]*?<\/g>/, '').replace(/>\u03b2 [\d.]+</, '><').replace(/aria-label="[^"]*"/, '');
expect(heatOf(first).tall > heatOf(cold).tall && heatOf(cold).tall > heatOf(zero).tall && heatOf(zero).tall === 0, `the colder, the lower: ${JSON.stringify([heatOf(first), heatOf(cold), heatOf(zero)])}`);
expect(first !== cold && without(first) === without(cold), 'two laws that differ in temperature alone differ in the thermometer alone');
const bare = B.html({ terms: BABE.terms });
expect(!heatOf(bare) && !sharesOf(bare, 'where') && !sharesOf(bare, 'moves') && !B.words({ terms: BABE.terms }).includes('temperature'), 'where only the terms are known no temperature and no moves are drawn');
const strange = B.html(law([['a_new_term"><b>', 1]]));
expect(strange.includes('a_new_term&quot;&gt;&lt;b&gt;') && !strange.includes('<b>'), 'a term it does not know has a place at the end, and its name is only text');
expect(B.html({ terms: [] }) === '' && B.html(null) === '', 'a law without terms has none');
const words = B.words(law([['degree_anchor', 5, 4], ['triangle_count', -0.5, null, { scale: 'power', p: -0.3 }]], { locality: 0.4 }));
for (const want of ['degree anchor k=4: a node whose links are not 4 in number', 'costs 5', 'triangle: a triangle pays 0.5 times N to the power -0.3', 'beta 4, a temperature of 0.25', '40% of its moves are near, a toggle between two neighbours of one node', 'of the rest, anywhere in the graph, 42.5% a link more, 15% two links exchange their ends, 42.5% a link less']) expect(words.includes(want), `in words it lacks "${want}": ${words}`);

const plainly = (text) => text.replaceAll('&quot;', '"').replaceAll('&lt;', '<').replaceAll('&gt;', '>').replaceAll('&amp;', '&');
const tipsOf = (html) => [...html.matchAll(/data-tip-head="([^"]*)" data-tip="([^"]*)"/g)].map(([, head, text]) => [plainly(head), plainly(text)]);
const tipOf = (html, op) => { const found = new RegExp(`<g data-badge-term="${op}"[^>]* data-tip-head="([^"]*)" data-tip="([^"]*)"`).exec(html); return found ? found.slice(1).map(plainly) : ['', '']; };
for (const spec of laws) {
  const html = B.html(spec), tips = tipsOf(html), wanted = B.places.length + 7 + Object.values(sharesOf(html, 'where')).length + Object.values(sharesOf(html, 'moves')).length;
  if (tips.length !== wanted || html.includes('<title>')) { failures.push(`every sign has its own few words: ${tips.length} of ${wanted}`); break; }
  const long = tips.find(([head, text]) => !head || !text || text.split(/[.] /).some((line) => line.split(' ').length > 18) || /[\u2013\u2014]|undefined|NaN|Hamiltonian|dynamics|induced|clustering|stochastic|Metropolis/.test(head + text));
  if (long) { failures.push(`and they are easy ones: ${JSON.stringify(long)}`); break; }
}
expect(tipOf(first, 'degree_anchor').join(' | ') === '4 links a dot: +5 | Every dot wants 4 links. Twice as far off costs four times as much.', `what a law asks is said in its own number: ${tipOf(first, 'degree_anchor')}`);
expect(tipOf(first, 'induced_square_count')[1].endsWith('This law wants many of them.') && tipOf(first, 'square_edge_overlap')[1].endsWith('This law wants few of them.') && tipOf(first, 'triangle_count')[1].endsWith('Not in this law.'), 'and whether it wants many of a thing, few, or does not ask');
const grown = (scale, p) => tipOf(B.html(law([['triangle_count', 1, null, { scale, ...(p == null ? {} : { p }) }]])), 'triangle_count')[1];
expect(grown('log_N').includes('more in a bigger graph') && grown('power', 0.4).includes('more in a bigger graph') && grown('inv_log_N').includes('less in a bigger graph') && grown('power', -0.4).includes('less in a bigger graph') && !grown('one').includes('bigger graph'), 'and whether it counts for more or for less in a bigger graph');
for (const { spec, betas } of follows) {
  const html = B.html(spec), told = Object.fromEntries((/data-badge-follows="([^"]*)"/.exec(html) || ['', ''])[1].split(' ').filter(Boolean).map((one) => one.split(':').map(Number))), up = betas[4096] > betas[64], [head, text] = tipsOf(html).find(([name]) => name.startsWith('Temperature')), how = JSON.stringify(spec.dynamics.beta_scale);
  if (Object.entries(betas).some(([n, beta]) => !(Math.abs(B.betaAt(spec.dynamics, +n) / beta - 1) < 1e-9 && Math.abs(told[n] / beta - 1) < 1e-4))) failures.push(`the card reckons the beta of each size as the law's own language does, ${how}: ${JSON.stringify([told, betas])}`);
  if (head !== 'Temperature: 0.246 (beta 4.07) at 256 dots' || !text.includes(`A bigger graph is ${up ? 'colder' : 'hotter'}: beta ${+betas[64].toPrecision(3)} at 64 dots, ${+betas[1024].toPrecision(3)} at 1,024`) || text.split(/[.] /).some((line) => line.split(' ').length > 18)) failures.push(`and says it in words, ${how}: ${head} | ${text}`);
  const plainly = B.html({ ...spec, dynamics: { ...spec.dynamics, beta_scale: undefined } });
  if (without(html).replace(/<text x="[\d.]+"([^>]*)><\/text>/g, '') !== without(plainly).replace(/<text x="[\d.]+"([^>]*)><\/text>/g, '') || plainly.includes('data-badge-follows') || !B.words(spec).includes('for 256 nodes; at N beta is that')) failures.push(`on the thermometer and nowhere else, ${how}`);
}
expect(follows.length === 8 && ![{ scale: 'one' }, { scale: 'power', p: 0 }].some((same) => B.html({ ...BABE, dynamics: { ...BABE.dynamics, beta_scale: same } }).includes('data-badge-follows')) && !B.html({ ...BABE, dynamics: { ...BABE.dynamics, zero_temperature: true, beta_scale: { scale: 'log_N' } } }).includes('data-badge-follows'), 'and a law whose temperature does not follow its size says nothing of it');
expect(tipsOf(zero).some(([head, text]) => head === 'Temperature: zero' && text.startsWith('Frozen')) && tipsOf(first).some(([head]) => head === 'Temperature: 0.25 (beta 4)'), 'and how hot it is');

const HASH = 'a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe', named = B.html(BABE, { law: HASH }), size = (n, kinds) => ({ n, kinds: kinds.map(([kind, name, starts]) => ({ kind, name, starts })) });
const upper = (html) => { const found = /<svg class="law-is"[\s\S]*?<\/svg>/.exec(html); return found ? found[0] : ''; }, lower = (html) => { const found = /<svg class="law-seen"[\s\S]*?<\/svg>/.exec(html); return found ? found[0] : ''; };
expect(named.includes(`data-badge-law="${HASH}"`) && />a283~d3182851~babe</.test(named) && tipsOf(named).some(([head, text]) => head === 'a283~d3182851~babe' && text.startsWith(HASH)), 'it carries the name of its law, four, eight and four of its hash, and the whole of it when asked');
expect([...upper(named).matchAll(/data-badge-do="(\w+)"/g)].map((m) => m[1]).join() === 'custom,json,picture' && named.includes(`<a href="/custom?law=${HASH}" data-badge-do="custom"`) && named.includes(`<a href="/law/${HASH}" tabindex="0" data-badge-hash="${HASH}"`), 'with three buttons, the Custom page, the file and the picture, and its name leads to its page');
expect(!/data-part=|class="(handle|knob|grip)"/.test(named), 'and nothing on it to take hold of');
const asked = B.html(BABE, { law: '"><b>' });
expect(!asked.includes('<b>') && !asked.includes('data-badge-do="custom"') && asked.includes('data-badge-seen=""'), 'what is no hash is no name');

const textsOf = (html) => [...upper(html).matchAll(/<text [^>]*>[^<]*<\/text>/g)].map(([one]) => one).join();
const unread = B.html(BABE, { law: HASH }), said = (html) => [...lower(html).matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map((m) => m[1]).join(' '), states = [unread];
let number = null; sandbox.window.GSD_SYSTEM = { classOf: () => number };
const seen = (answer) => { B.know(HASH, answer); const html = B.html(BABE, { law: HASH }); states.push(html); return said(html); };
expect(said(unread) === 'C0', `before anything is known of it, it claims nothing: ${said(unread)}`);
expect(seen({ ran: { ended: {}, under_way: 0 } }) === 'C0 no run yet', `a law that never ran says so: ${said(states.at(-1))}`);
expect(seen({ ran: { ended: {}, under_way: 1 } }) === 'C0 no run ended yet', `one whose first run is under way too: ${said(states.at(-1))}`);
expect(seen({ ran: { ended: {}, from_the_grid: 3, under_way: 1 }, surfaces: { sizes: [size(64, [['closed', 'torus', { square: 3 }]])] } }) === 'C0 only from the grid yet' && tipsOf(lower(states.at(-1))).some(([head]) => head === '3 runs ended, all from the grid'), `one whose only ended runs began as a square grid says that: ${said(states.at(-1))}`);
expect(seen({ ran: { ended: { 64: 3, 4096: 8 }, under_way: 0 } }) === 'C0 N=4,096 8 runs not looked at N=64 3 runs not looked at' && lower(states.at(-1)).includes('class="unknown"') && !lower(states.at(-1)).includes('data-badge-end='), `runs whose shape nobody told are counted, and no shape is claimed: ${said(states.at(-1))}`);
expect(seen({ surfaces: { sizes: [size(64, [['closed', 'torus', { empty: 82, square: 9 }], ['closed', 'Klein bottle', { given: 17 }], ['apart', '2 closed sheets apart', { given: 1 }]])] } }) === 'C0 N=64 100 runs 82% 17% 1%', `a share stands there with its number of runs and their size: ${said(states.at(-1))}`);
number = 7;
expect(said(B.html(BABE, { law: HASH })) === 'C7 N=64 100 runs 82% 17% 1%' && states.push(B.html(BABE, { law: HASH })), 'before them its class, as the program gives it');
number = null; const spread = { ran: { ended: { 64: 100, 256: 89, 1024: 2 }, under_way: 3 }, surfaces: { sizes: [size(64, [['closed', 'torus', { empty: 77 }], ['closed', 'Klein bottle', { empty: 23 }]]), size(256, [['closed', 'torus', { empty: 52 }], ['closed', 'Klein bottle', { empty: 13 }], ['apart', '2 tori', { empty: 18 }], ['apart', 'torus + Klein bottle', { empty: 6 }]]), size(1024, [['closed', 'Klein bottle', { empty: 1 }], ['apart', '2 tori', { empty: 1 }]])] } };
expect(seen(spread) === 'C0 N=1,024 2 runs 0% 50% 50% N=256 89 runs 58% 15% 27% N=64 100 runs 77% 23% 0%', `every size that has ended runs has a line, the largest on top, however few they are: ${said(states.at(-1))}`);
const linesOf = (html) => [...lower(html).matchAll(/<g data-badge-size="(\d+):(\d+)"[\s\S]*?(?=<g data-badge-size=|<\/svg>)/g)].map(([text, n, runs]) => ({ n: +n, runs: +runs, at: [...text.matchAll(/<text x="([\d.]+)" y="[\d.]+" text-anchor="middle"[^>]*>[^<]*</g)].map(([, x]) => +x), stripes: [...text.matchAll(/<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="5" fill="([^"]+)"/g)].map(([, x, wide, colour]) => [+x, +wide, colour]), texts: [...text.matchAll(/<text x="([\d.]+)" y="([\d.]+)"(?: text-anchor="(\w+)")?[^>]*>([^<]*)</g)].map(([, x, y, anchor, words]) => { const long = 5.9 * words.length, from = +x - (anchor === 'end' ? long : anchor === 'middle' ? long / 2 : 0); return [from, from + long, +y]; }) }));
const laidOut = (html) => { const [, wide, tall] = /viewBox="0 0 ([\d.]+) ([\d.]+)/.exec(lower(html)), lines = linesOf(html); return { wide: +wide, tall: +tall, lines, columns: new Set(lines.filter((line) => line.at.length > 1).map((line) => line.at.join())).size, apart: lines.every(({ texts }) => texts.map((one) => one).sort((a, b) => a[0] - b[0]).every(([from, to, y], at, all) => from > 0 && to < +wide && y < +tall && (!at || from > all[at - 1][1]))) }; };
const three = laidOut(states.at(-1));
expect(three.columns === 1 && three.apart && three.lines.length === 3, `a shape stands in the same column at every size: ${JSON.stringify(three)}`);
expect(three.lines.every(({ stripes }) => Math.abs(stripes.at(-1)[0] + stripes.at(-1)[1] - stripes[0][0] - (three.wide - 22)) < 0.3) && Math.abs(three.lines[1].stripes[0][1] / three.lines[1].stripes[1][1] - 52 / 13) < 0.05 && three.lines[0].stripes[0][2] === three.lines[1].stripes[1][2], `under it a stripe as long as the line is shared out like the runs, one colour a shape: ${JSON.stringify(three.lines.map((line) => line.stripes))}`);
expect([...lower(states.at(-1)).matchAll(/data-badge-kind="([^"]*)"/g)].map(([, name]) => name).join() === 'torus,Klein bottle,apart' && tipsOf(lower(states.at(-1))).some(([head, text]) => head === 'Several closed sheets: 27%' && text.endsWith('24 of 89 runs of 256 dots ended like this. 2 tori: 18. torus + Klein bottle: 6.')) && tipsOf(lower(states.at(-1))).some(([head, text]) => head === '2 runs of 1,024 dots' && text.includes('These are few')) && !tipsOf(lower(states.at(-1))).some(([head, text]) => head === '89 runs of 256 dots' && text.includes('These are few')), `its drawing stands over the column, what is counted together is told apart, and few runs are said to be few: ${JSON.stringify(tipsOf(lower(states.at(-1))))}`);
expect(/at 1,024 nodes 2 runs: Klein bottle 50%, Several closed sheets 50%; at 256 nodes 89 runs: Torus 58%/.test(lower(states.at(-1))), 'and it is read out in the same order');
const EVERY = [['closed', 'torus'], ['closed', 'Klein bottle'], ['closed', 'sphere'], ['closed', 'projective plane'], ['closed', 'closed sheet of Euler number -16'], ['apart', '2 closed sheets apart'], ['none', 'no closed sheet']];
for (const [n, runs] of [[64, [25, 25, 25, 25]], [64, [40, 20, 10, 10, 10, 6, 4]], [1048576, [800, 200, 134, 100, 90, 80, 70]], [1048576, [30000, 30000, 30000, 30000, 1, 1, 1]]]) {
  number = 123; seen({ surfaces: { sizes: [size(n, runs.map((many, at) => [...EVERY[at], { empty: many }])), size(4096, [['closed', 'torus', { empty: 9 }]])] } });
  const own = laidOut(states.at(-1)), line = own.lines.find((one) => one.n === n); expect(line.stripes.length === runs.length && own.apart && own.columns === 1 && line.stripes.every(([, wide], at) => wide > 1.5 && (!at || line.stripes[at][0] > line.stripes[at - 1][0] + line.stripes[at - 1][1])), `every shape there is fits on one line, and none is left out: ${JSON.stringify([n, runs, own])}`);
}
expect(tipsOf(lower(states.at(-1))).some(([head, text]) => head === 'Another closed sheet: 1%' && text.endsWith('closed sheet of Euler number -16: 1.')) && !/no closed sheet: /.test(tipsOf(lower(states.at(-1))).join()), 'a closed sheet that has no name of its own is one, and says which');
seen({ ran: { ended: { 64: 20, 4096: 8 } }, surfaces: { sizes: [size(64, [['closed', 'torus', { empty: 9 }], ['unread', 'not read', { empty: 2 }]])] } });
expect(said(states.at(-1)) === 'C123 N=4,096 8 runs not looked at N=64 9 runs 100%' && tipsOf(lower(states.at(-1))).some(([head, text]) => head === '9 runs of 64 dots' && text.includes('11 more ended and were not looked at.')), `a size nobody looked at has its line too, and so has the rest of one looked at in part: ${said(states.at(-1))}`);
expect(new Set(states.map(upper)).size === 1 && new Set(states.map(lower)).size === states.length, `whatever is seen of a law and whichever class it is given, the law above is the same to the letter: ${new Set(states.map(upper)).size} of ${states.length}`);
for (const html of states) { const long = tipsOf(lower(html)).find(([head, text]) => !head || !text || text.split(/[.] /).some((line) => line.split(' ').length > 18) || /[\u2013\u2014]|undefined|NaN|null/.test(head + text)); if (long) { failures.push(`what stands there is said in easy words: ${JSON.stringify(long)}`); break; } }

const spoken = [...textsOf(named).matchAll(/>([^<]*)</g)].map((m) => m[1]).join(' ') + tipsOf(upper(named)).join(' ');
expect(!/C\d|class|torus|Klein|ended/i.test(spoken), `and it says nothing of what became of it: ${spoken}`);
const small = B.row(BABE.terms, BABE.dynamics, HASH), reached = (html) => html.replaceAll(' tabindex="-1"', ' tabindex="0"');
expect(small.startsWith('<div class="law-room" role="button" tabindex="0"') && reached(small).includes(B.html(BABE, { law: HASH })), 'a row of the Explorer has the same card, whole');
expect(upper(B.row(BABE.terms, { ...BABE.dynamics, beta: 7 }, HASH)) !== upper(small), 'and another as soon as its temperature is another');
const held = B.html(BABE, { law: HASH, edit: { ops: [], chosen: null, stale: false } }), bareOf = (html) => [...upper(html).matchAll(/data-badge-(?:hash|do|where|term|heat|moves)="[^"]*"/g)].map(([one]) => one);
expect(bareOf(held).join() === bareOf(named).filter((one) => one !== 'data-badge-do="custom"').join() && textsOf(held) === textsOf(named), 'on the Custom page it has the same parts in the same places, but for the gear');
const other = B.html(BABE, { law: HASH, edit: { ops: [], chosen: null, stale: true } });
expect(said(other) === '' && lower(other).includes('class="unknown"') && lower(held).includes('data-badge-end='), 'and once a part of the law is changed nothing is said to be seen of it');
const spreadOf = (...sizes) => B.spreadOf({ sizes });
expect(JSON.stringify(spreadOf(size(64, [['closed', 'torus', { empty: 20, square: 3 }], ['closed', 'Klein bottle', { random: 5 }], ['unread', 'not read', { empty: 9 }]]))) === JSON.stringify([{ n: 64, runs: 25, kinds: [['torus', 20, []], ['Klein bottle', 5, []]] }]), 'what its runs became is counted, without those that began as a square grid and those not read');
expect(spreadOf(size(64, [['closed', 'torus', { empty: 20 }]]), size(1024, [['closed', 'torus', { empty: 2 }]]), size(256, [['none', 'no closed sheet', { empty: 9 }]]), size(4096, [['closed', 'torus', { square: 9 }]])).map((one) => one.n).join() === '1024,256,64', 'at every size that has any, the largest first');
expect(spreadOf(size(64, [['closed', 'torus', { square: 4 }]])).length === 0 && B.spreadOf(null).length === 0 && JSON.stringify(spreadOf(size(64, [['apart', '3 closed sheets apart', { empty: 1 }], ['apart', '2 closed sheets apart', { empty: 2 }]]))[0].kinds) === '[["apart",3,[["2 closed sheets apart",2],["3 closed sheets apart",1]]]]', 'a law that only ever began as one says nothing of what it becomes');

if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
