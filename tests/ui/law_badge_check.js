const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [uiDir, given] = process.argv.slice(2);
const sandbox = { window: {} };
vm.createContext(sandbox);
for (const name of ['term_visual.js', 'law_badge.js']) vm.runInContext(fs.readFileSync(path.join(uiDir, name), 'utf8'), sandbox, { filename: name });
const B = sandbox.window.GSD_BADGE, failures = [], expect = (ok, what) => { if (!ok) failures.push(what); };
const { operators, laws } = JSON.parse(fs.readFileSync(given, 'utf8'));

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
for (const spec of laws) for (const small of [false, true]) {
  const html = B.html(spec, { small }), own = new Set(spec.terms.map((term) => term.op));
  if (!B.places.every((op) => placeOf(html, op).x === xs[op] && placeOf(html, op).on === own.has(op))) { failures.push(`a term stands at the same place in every law, and only a law's own terms are lit: ${JSON.stringify(spec.terms)}`); break; }
  for (const op of own) { const place = placeOf(html, op), terms = spec.terms.filter((term) => term.op === op); if (place.bars.length !== terms.length || place.bars.some((bar, at) => (bar.to < bar.from) !== (terms[at].coeff.c0 >= 0))) { failures.push(`a term that costs energy points up and one that pays it back points down: ${JSON.stringify(terms)}`); break; } }
  const where = sharesOf(html, 'where'), moves = sharesOf(html, 'moves'), near = spec.dynamics.locality || 0, whole = (shares) => Math.abs(Object.values(shares).reduce((sum, share) => sum + share, 0) - 1) < 1e-3, mix = spec.dynamics.move_mix, all = mix.add + mix.delete + mix.swap;
  if (!whole(where) || Math.abs((where.near || 0) - near) > 1e-4) { failures.push(`one bar says how many of its tries stay near: ${JSON.stringify([where, spec.dynamics])}`); break; }
  if (!whole(moves) || ['add', 'delete', 'swap'].some((kind) => Math.abs((moves[kind] || 0) - mix[kind] / all) > 1e-4)) { failures.push(`and the other what the rest of them try: ${JSON.stringify([moves, spec.dynamics])}`); break; }
  const order = ['data-badge-where', 'data-badge-term', 'data-badge-heat', 'data-badge-moves'].map((name) => html.indexOf(name));
  if (Object.keys(moves).join() !== ['add', 'swap', 'delete'].filter((kind) => mix[kind] > 0).join()) { failures.push(`a swap stands between a new link and a cut: ${Object.keys(moves)}`); break; }
  if (order.some((at, i) => at < 0 || i && at < order[i - 1])) { failures.push(`near or anywhere comes first, then the terms and the heat, and the moves close it: ${order}`); break; }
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
for (const spec of laws) for (const small of [false, true]) {
  const html = B.html(spec, { small }), tips = tipsOf(html), wanted = B.places.length + (small ? 1 : 3) + Object.values(sharesOf(html, 'where')).length + Object.values(sharesOf(html, 'moves')).length;
  if (tips.length !== wanted || html.includes('<title>')) { failures.push(`every sign has its own few words: ${tips.length} of ${wanted}`); break; }
  const long = tips.find(([head, text]) => !head || !text || text.split(/[.] /).some((line) => line.split(' ').length > 18) || /[\u2013\u2014]|undefined|NaN|Hamiltonian|dynamics|induced|clustering|stochastic|Metropolis/.test(head + text));
  if (long) { failures.push(`and they are easy ones: ${JSON.stringify(long)}`); break; }
}
expect(tipOf(first, 'degree_anchor').join(' | ') === '4 links a dot: +5 | Every dot wants 4 links. Twice as far off costs four times as much.', `what a law asks is said in its own number: ${tipOf(first, 'degree_anchor')}`);
expect(tipOf(first, 'induced_square_count')[1].endsWith('This law wants many of them.') && tipOf(first, 'square_edge_overlap')[1].endsWith('This law wants few of them.') && tipOf(first, 'triangle_count')[1].endsWith('Not in this law.'), 'and whether it wants many of a thing, few, or does not ask');
const grown = (scale, p) => tipOf(B.html(law([['triangle_count', 1, null, { scale, ...(p == null ? {} : { p }) }]])), 'triangle_count')[1];
expect(grown('log_N').includes('more in a bigger graph') && grown('power', 0.4).includes('more in a bigger graph') && grown('inv_log_N').includes('less in a bigger graph') && grown('power', -0.4).includes('less in a bigger graph') && !grown('one').includes('bigger graph'), 'and whether it counts for more or for less in a bigger graph');
expect(tipsOf(zero).some(([head, text]) => head === 'Temperature: zero' && text.startsWith('Frozen')) && tipsOf(first).some(([head]) => head === 'Temperature: 0.25 (beta 4)'), 'and how hot it is');

const kept = { terms: BABE.terms, dynamics: BABE.dynamics }, colder = { ...BABE.dynamics, beta: 7 };
expect(B.row(kept.terms, kept.dynamics) === B.html(kept, { small: true }) && B.row(kept.terms, kept.dynamics) === B.row(kept.terms, kept.dynamics), 'a row of the Explorer has the small one');
expect(B.row(kept.terms, colder) === B.html({ terms: kept.terms, dynamics: colder }, { small: true }), 'and another as soon as its temperature is another');
const HASH = 'a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe', named = B.html(BABE, { law: HASH }), size = (n, kinds) => ({ n, kinds: kinds.map(([kind, name, starts]) => ({ kind, name, starts })) });
expect(named.includes(`data-badge-law="${HASH}"`) && />a283~d3182851~babe</.test(named) && tipsOf(named).some(([head, text]) => head === 'a283~d3182851~babe' && text.startsWith(HASH)), 'it carries the name of its law, four, eight and four of its hash, and the whole of it when asked');
expect(tipsOf(named).some(([head]) => head === 'What it becomes: not known yet') && [...named.matchAll(/data-badge-do="(\w+)"/g)].map((m) => m[1]).join() === 'custom,json,picture' && named.includes(`<a href="/custom?law=${HASH}" data-badge-do="custom"`), 'with a place for what it becomes, and three buttons: the Custom page, the file, the picture');
expect(!/data-part=|class="(handle|knob|grip)"/.test(named), 'and nothing on it to take hold of');
for (const plainly of [first, B.html(BABE, { law: '"><b>' }), B.html(BABE, { law: HASH, small: true })]) expect(!plainly.includes('data-badge-hash') && !plainly.includes('data-badge-do') && !plainly.includes('data-badge-ends'), 'without a hash, or small, it has none of these');
const ends = (...sizes) => B.endsOf({ sizes });
expect(JSON.stringify(ends(size(64, [['closed', 'torus', { empty: 20, square: 3 }], ['closed', 'Klein bottle', { random: 5 }], ['unread', 'not read', { empty: 9 }]]))) === JSON.stringify({ n: 64, runs: 25, kinds: [['torus', 20], ['Klein bottle', 5]] }), 'what its runs became is counted, without those that began as a square grid and those not read');
expect(ends(size(64, [['closed', 'torus', { empty: 20 }]]), size(256, [['none', 'no closed sheet', { empty: 9 }]]), size(1024, [['closed', 'torus', { empty: 2 }]])).n === 256 && ends(size(64, [['closed', 'torus', { empty: 3 }]]), size(256, [['apart', '2 closed sheets apart', { empty: 1 }]])).n === 64, 'at the largest size with eight runs or more, else at the one with the most');
expect(ends(size(64, [['closed', 'torus', { square: 4 }]])) === null && B.endsOf(null) === null && ends(size(64, [['apart', '3 closed sheets apart', { empty: 1 }], ['apart', '2 closed sheets apart', { empty: 2 }]])).kinds[0].join() === 'apart,3', 'a law that only ever began as one says nothing of what it becomes');

if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
