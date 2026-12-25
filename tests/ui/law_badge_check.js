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
const placeOf = (html, op) => { const group = new RegExp(`<g data-badge-term="${op}" class="(on|off)">([\\s\\S]*?)<g transform="translate\\(([\\d.]+) ([\\d.]+)\\)"`).exec(html); return group && { on: group[1] === 'on', bars: [...group[2].matchAll(/<path d="M([\d.]+) ([\d.]+)V([\d.]+)Q[\d.]+ ([\d.]+)/g)].map((m) => ({ from: +m[2], to: +m[4] })), x: +group[3], middle: +group[4] }; };
const tallOf = (html, op) => { const [bar] = placeOf(html, op).bars; return bar.from - bar.to; };
const heatOf = (html) => { const found = /data-badge-heat="([^"]*)"[\s\S]*?<rect[^>]*class="tube"\/>(?:<rect [^>]*height="([\d.]+)")?/.exec(html); return found && { t: found[1], tall: +(found[2] || 0) }; };
const movesOf = (html) => { const found = /data-badge-moves="([^"]*)"/.exec(html); return found && Object.fromEntries(found[1].split(' ').filter(Boolean).map((one) => [one.split(':')[0], +one.split(':')[1]])); };

const missing = operators.filter((op) => op !== 'ollivier_curvature' && !B.places.includes(op));
expect(!missing.length && new Set(B.places).size === B.places.length, `every term a law can have has a place of its own: ${missing}`);
const first = B.html(BABE), xs = Object.fromEntries(B.places.map((op) => [op, placeOf(first, op).x]));
expect(new Set(Object.values(xs)).size === B.places.length, 'no two stand at the same place');
for (const spec of laws) for (const small of [false, true]) {
  const html = B.html(spec, { small }), own = new Set(spec.terms.map((term) => term.op));
  if (!B.places.every((op) => placeOf(html, op).x === xs[op] && placeOf(html, op).on === own.has(op))) { failures.push(`a term stands at the same place in every law, and only a law's own terms are lit: ${JSON.stringify(spec.terms)}`); break; }
  for (const op of own) { const place = placeOf(html, op), terms = spec.terms.filter((term) => term.op === op); if (place.bars.length !== terms.length || place.bars.some((bar, at) => (bar.to < bar.from) !== (terms[at].coeff.c0 >= 0))) { failures.push(`a term that costs energy points up and one that pays it back points down: ${JSON.stringify(terms)}`); break; } }
  const shares = movesOf(html), near = spec.dynamics.locality || 0;
  if (Math.abs(Object.values(shares).reduce((sum, share) => sum + share, 0) - 1) > 1e-3 || Math.abs((shares.near || 0) - near) > 1e-4 || Math.abs((shares.swap || 0) - (1 - near) * spec.dynamics.move_mix.swap) > 1e-4) { failures.push(`its moves are shares of all of them: ${JSON.stringify([shares, spec.dynamics])}`); break; }
}
expect(laws.length > 100, `on many laws: ${laws.length}`);
expect(tallOf(first, 'degree_anchor') > tallOf(first, 'square_edge_overlap') && Math.abs(tallOf(first, 'induced_square_count')) > tallOf(first, 'degree_anchor') && tallOf(first, 'square_edge_overlap') > tallOf(B.html(law([['square_edge_overlap', 0.05]])), 'square_edge_overlap'), 'a larger weight has a longer bar');
expect(placeOf(B.html(law([['degree_anchor', 1, 3], ['degree_anchor', 2, 6]])), 'degree_anchor').bars.length === 2, 'two of a kind stand side by side');

const cold = B.html({ ...BABE, dynamics: { ...BABE.dynamics, beta: 7 } }), zero = B.html({ ...BABE, dynamics: { ...BABE.dynamics, zero_temperature: true } }), without = (html) => html.replace(/<g data-badge-heat[\s\S]*?<\/g>/, '').replace(/>\u03b2 [\d.]+</, '><').replace(/aria-label="[^"]*"/, '');
expect(heatOf(first).tall > heatOf(cold).tall && heatOf(cold).tall > heatOf(zero).tall && heatOf(zero).tall === 0, `the colder, the lower: ${JSON.stringify([heatOf(first), heatOf(cold), heatOf(zero)])}`);
expect(first !== cold && without(first) === without(cold), 'two laws that differ in temperature alone differ in the thermometer alone');
const bare = B.html({ terms: BABE.terms });
expect(!heatOf(bare) && !movesOf(bare) && !B.words({ terms: BABE.terms }).includes('temperature'), 'where only the terms are known no temperature and no moves are drawn');
const strange = B.html(law([['a_new_term"><b>', 1]]));
expect(strange.includes('a_new_term&quot;&gt;&lt;b&gt;') && !strange.includes('<b>'), 'a term it does not know has a place at the end, and its name is only text');
expect(B.html({ terms: [] }) === '' && B.html(null) === '', 'a law without terms has none');
const words = B.words(law([['degree_anchor', 5, 4], ['triangle_count', -0.5, null, { scale: 'power', p: -0.3 }]], { locality: 0.4 }));
for (const want of ['degree anchor k=4: a node whose links are not 4 in number', 'costs 5', 'triangle: a triangle pays 0.5 times N to the power -0.3', 'beta 4, a temperature of 0.25', '40% toggle between two neighbours of one node', '9% two links exchange their ends']) expect(words.includes(want), `in words it lacks "${want}": ${words}`);

if (failures.length) { console.log('FAIL\n' + failures.join('\n')); process.exitCode = 1; } else console.log('OK');
