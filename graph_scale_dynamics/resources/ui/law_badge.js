(() => {
  'use strict';
  const VERSION = 'law-badge-4';
  const FAMILIES = [['edge_count', 'degree_anchor', 'degree_anchor_abs', 'degree_square_sum', 'degree_cube_sum', 'degree_fourth_sum', 'degree_neighbor_gradient', 'wedge_count'], ['triangle_count', 'triangle_edge_overlap'], ['square_count', 'induced_square_count', 'square_edge_overlap']];
  const MEANS = {
    edge_count: 'every link', degree_anchor: 'a node whose links are not k in number, by the square of how many too many or too few', degree_anchor_abs: 'a node whose links are not k in number, by how many too many or too few',
    degree_square_sum: 'a node, by the square of its links', degree_cube_sum: 'a node, by the third power of its links', degree_fourth_sum: 'a node, by the fourth power of its links',
    degree_neighbor_gradient: 'a link between two nodes of unlike numbers of links', wedge_count: 'two links that meet in a node', triangle_count: 'a triangle', triangle_edge_overlap: 'a link that several triangles share',
    square_count: 'a square, with or without a link across it', induced_square_count: 'a square with no link across it', square_edge_overlap: 'a link that several squares share', ollivier_curvature: 'the curvature of a link'
  };
  const TIMES = { degree_square_sum: 'four', degree_cube_sum: 'eight', degree_fourth_sum: 'sixteen' };
  const PLAIN = {
    edge_count: ['Links', 'A line between two dots.'], degree_neighbor_gradient: ['Uneven neighbours', 'A busy dot linked to a quiet one.'], wedge_count: ['Corners', 'Two links that meet in one dot.'],
    triangle_count: ['Triangles', 'Three dots, all linked to each other.'], triangle_edge_overlap: ['Triangles that share a side', 'Two triangles with one link in common.'],
    square_count: ['Squares', 'Four links in a ring. A shortcut across is fine.'], induced_square_count: ['Clean squares', 'Four links in a ring, with no shortcut across.'], square_edge_overlap: ['Squares that share a side', 'Two squares with one link in common.'],
    ollivier_curvature: ['Curvature', 'How much the graph bends around a link.']
  };
  const WHERE = [['near', 'near', '#9085e9', 'Near', 'These tries stay close to home: two neighbours of one dot get linked, or unlinked. An empty graph can never start this way.'], ['anywhere', 'anywhere', '#4f5b66', 'Anywhere', 'These tries pick from the whole graph, however far apart the dots are. Only these can start from nothing.']];
  const MOVES = [['add', '+', '#199e70', 'New link', 'Tries to link two dots.'], ['swap', '\u21c4', '#3987e5', 'Swap', 'Cuts two links and ties the same four dots together the other way. Every dot keeps its number of links.'], ['delete', '\u2212', '#d95926', 'Cut a link', 'Tries to take one link away.']];
  const ENDS = {
    torus: ['#c98500', 'Torus', 'The skin of a donut: flat everywhere, two ways round, no edge.'], 'Klein bottle': ['#d55181', 'Klein bottle', 'Like a torus, but one way round brings you back mirrored, so it has no inside.'],
    sphere: ['#3987e5', 'Sphere', 'The skin of a ball.'], 'projective plane': ['#9085e9', 'Projective plane', 'The skin of a ball on which opposite points are one and the same.'],
    apart: ['#199e70', 'Several closed sheets', 'It fell into pieces that do not touch, each a closed sheet of its own.'], none: ['#8e9aa7', 'No closed sheet', 'It ended as something else than a smooth surface.']
  };
  const ENOUGH = 8, ALREADY = 'square', KINDS_SHOWN = 3;
  const SLOT = 23, APART = 6, LEFT = 15, TAGS = 14, REACH = 36, MARK = 24, MOST = 8, COLD = 0.01, HOT = 10, EDGE = 10, DEEP = 19, ROW = 27, LEAST = 0.001, NEAREST = 0.99;
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const terms = () => window.GSD_TERMS || { color: () => '#8e9aa7', label: (op) => String(op).replaceAll('_', ' ') };
  const plain = (v, digits = 3) => String(+Number(v).toPrecision(digits));
  const tight = (v) => plain(Math.abs(v), 2).replace(/^0\./, '.');
  const f = (v) => (+v).toFixed(1);

  function read(spec) {
    const d = (spec && spec.dynamics) || {}, asked = d.move_mix || {}, mix = ['add', 'delete', 'swap'].some((kind) => +asked[kind] > 0) ? asked : { add: 0.425, delete: 0.425, swap: 0.15 }, whole = ['add', 'delete', 'swap'].reduce((sum, kind) => sum + (+mix[kind] || 0), 0) || 1, near = Math.min(1, Math.max(0, +d.locality || 0));
    return { told: !!(spec && spec.dynamics), terms: ((spec && spec.terms) || []).filter((term) => term && term.op), zero: !!d.zero_temperature, beta: +d.beta || null, move: d.local_move || 'toggle', where: { near, anywhere: 1 - near }, mix: Object.fromEntries(['add', 'swap', 'delete'].map((kind) => [kind, (+mix[kind] || 0) / whole])) };
  }
  const weight = (term) => +((term.coeff || {}).c0) || 0;
  function grows(term) {
    const c = term.coeff || {}, p = +c.p;
    return { log_N: ['\u00d7lnN', 'times the logarithm of N'], inv_log_N: ['/lnN', 'over the logarithm of N'], inv_N: ['/N', 'over N'], inv_sqrt_N: ['/\u221aN', 'over the root of N'], power: [`N^${tight(p)}`.replace('^', p < 0 ? '^-' : '^'), `times N to the power ${plain(p)}`] }[c.scale] || ['', ''];
  }
  function said(term) {
    const c = weight(term), k = (term.params || {}).k;
    return `${terms().label(term.op)}${k == null ? '' : ` k=${k}`}: ${(MEANS[term.op] || String(term.op).replaceAll('_', ' ')).replace(' k ', ` ${k ?? 'k'} `)} ${c < 0 ? 'pays' : 'costs'} ${plain(Math.abs(c), 6)}${grows(term)[1] ? ` ${grows(term)[1]}` : ''}`;
  }
  const heat = (law) => law.zero ? 'zero temperature: no move that raises the energy is taken' : law.beta ? `beta ${plain(law.beta, 6)}, a temperature of ${plain(1 / law.beta)}` : 'no temperature given';
  const percent = (share) => `${+(100 * share).toFixed(1)}%`;
  function words(spec) {
    const law = read(spec);
    const what = { add: 'a link more', swap: 'two links exchange their ends', delete: 'a link less' }, kinds = MOVES.filter(([kind]) => law.mix[kind] > 0).map(([kind]) => `${percent(law.mix[kind])} ${what[kind]}`).join(', ');
    return [...law.terms.map(said), ...(law.told ? [heat(law), law.where.near > 0 ? `${percent(law.where.near)} of its moves are near, a ${law.move} between two neighbours of one node; of the rest, anywhere in the graph, ${kinds}` : `its moves are anywhere in the graph: ${kinds}`] : [])].join('. ');
  }

  const tip = (head, text, draw = '') => ` data-tip-head="${esc(head)}" data-tip="${esc(text)}"${draw ? ` data-tip-draw="${draw}"` : ''}`, signed = (c) => `${c < 0 ? '\u2212' : '+'}${plain(Math.abs(c), 6)}`;
  function simply(op, term) {
    const c = term ? weight(term) : 0, k = term ? (term.params || {}).k : null, anchor = op === 'degree_anchor' || op === 'degree_anchor_abs', costs = c >= 0;
    if (anchor && !term) return [op === 'degree_anchor' ? 'A set number of links' : 'A set number of links, gently', 'Would make every dot want the same number of links. Not in this law.'];
    if (anchor) return [`${k} links a dot`, costs ? `Every dot wants ${k} links. ${op === 'degree_anchor' ? 'Twice as far off costs four times as much.' : 'Each one too many or too few costs the same.'}` : `Dots are pushed away from having ${k} links.`];
    if (TIMES[op]) return ['Busy dots', !term ? `Would make a dot with twice the links count ${TIMES[op]} times as much. Not in this law.` : costs ? `Dots with many links are expensive: twice the links, ${TIMES[op]} times the cost.` : `Dots with many links are rewarded: twice the links, ${TIMES[op]} times the reward.`];
    const [name, what] = PLAIN[op] || [String(op).replaceAll('_', ' '), 'A term this page has no words for yet.'];
    return [name, `${what} ${!term ? 'Not in this law.' : op === 'ollivier_curvature' ? `This law wants it ${costs ? 'low' : 'high'}.` : `This law wants ${costs ? 'few' : 'many'} of them.`}`];
  }
  const way = (term) => { const c = term.coeff || {}; return c.scale === 'log_N' || c.scale === 'power' && +c.p > 0 ? 1 : ['inv_log_N', 'inv_N', 'inv_sqrt_N'].includes(c.scale) || c.scale === 'power' && +c.p < 0 ? -1 : 0; };
  const growing = (term) => way(term) ? ` Counts for ${way(term) > 0 ? 'more' : 'less'} in a bigger graph: ${grows(term)[0]}.` : '';
  const columnTip = (place) => { if (!place.own.length) return tip(...simply(place.op, null)); const all = place.own.map((term) => [term, simply(place.op, term)]); return tip(all.map(([term, [name]]) => `${name}: ${signed(weight(term))}`).join(', '), all.map(([term, [, text]]) => text + growing(term)).join(' ')); };
  const heatTip = (law) => law.zero ? tip('Temperature: zero', 'Frozen. It never takes a step that costs energy.') : tip(law.beta ? `Temperature: ${plain(1 / law.beta)} (beta ${plain(law.beta)})` : 'Temperature: not given', 'Hot: it often takes steps that cost energy, so it wanders. Cold: it rarely does, so it settles.');

  const dot = (x, y, r = 1.9) => `<circle cx="${f(x)}" cy="${f(y)}" r="${r}" class="fill"/>`, line = (x1, y1, x2, y2, more = '') => `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}"${more}/>`;
  const spokes = (count, from, to) => Array.from({ length: count }, (_v, at) => { const turn = -Math.PI / 2 + 2 * Math.PI * at / count; return line(from * Math.cos(turn), from * Math.sin(turn), to * Math.cos(turn), to * Math.sin(turn)); }).join('');
  const power = (many) => `${spokes(5, 0, 7)}${dot(0, 0, 2.4)}<text x="7.5" y="-3.5" class="power">${many}</text>`;
  const anchor = (k) => k == null ? `${spokes(6, 4, 8.5)}<circle r="4" class="wash"/>` : `${spokes(Math.max(1, Math.min(12, k)), 5.6, 9.6)}<circle r="5.6" class="wash"/><text y="2.9" text-anchor="middle" class="count">${esc(k)}</text>`;
  const GLYPHS = {
    edge_count: () => line(-6, 5, 6, -5) + dot(-6, 5) + dot(6, -5),
    degree_anchor: anchor, degree_anchor_abs: (k) => `<g transform="scale(.86)">${anchor(k)}</g>${line(-10.4, -9, -10.4, 9)}${line(10.4, -9, 10.4, 9)}`,
    degree_square_sum: () => power(2), degree_cube_sum: () => power(3), degree_fourth_sum: () => power(4),
    degree_neighbor_gradient: () => `${line(-2, 0, 7, 0)}<circle cx="-4.5" r="4.6" class="wash"/>${dot(7.5, 0, 1.9)}`,
    wedge_count: () => line(-7, 6, 0, -6) + line(0, -6, 7, 6) + dot(-7, 6) + dot(0, -6) + dot(7, 6),
    triangle_count: () => `<path d="M-7.5 6L0 -7L7.5 6Z" class="wash"/>${dot(-7.5, 6)}${dot(0, -7)}${dot(7.5, 6)}`,
    triangle_edge_overlap: () => `<path d="M-9 0L0 -7.5L9 0L0 7.5Z" class="wash"/>${line(0, -7.5, 0, 7.5, ' class="thick"')}`,
    square_count: () => `<rect x="-6.5" y="-6.5" width="13" height="13" class="wash"/>${line(-6.5, 6.5, 6.5, -6.5, ' stroke-dasharray="2 2"')}${dot(-6.5, -6.5)}${dot(6.5, -6.5)}${dot(-6.5, 6.5)}${dot(6.5, 6.5)}`,
    induced_square_count: () => `<rect x="-6.5" y="-6.5" width="13" height="13" class="wash"/>${dot(-6.5, -6.5)}${dot(6.5, -6.5)}${dot(-6.5, 6.5)}${dot(6.5, 6.5)}`,
    square_edge_overlap: () => `<rect x="-10" y="-5" width="20" height="10" class="wash"/>${line(0, -5, 0, 5, ' class="thick"')}`,
    ollivier_curvature: () => '<path d="M-8 5Q0 -11 8 5" fill="none"/>' + dot(-8, 5) + dot(8, 5)
  };

  const inFour = (law) => { const text = String(law || ''); if (text.length < 16) return text; const middle = Math.floor((text.length - 8) / 2); return `${text.slice(0, 4)}~${text.slice(middle, middle + 8)}~${text.slice(-4)}`; };
  function places(law, more = []) {
    const out = [], known = new Set(FAMILIES.flat()), strange = [...new Set([...law.terms.map((term) => term.op), ...more].filter((op) => !known.has(op)))];
    let x = LEFT;
    [...FAMILIES, ...(strange.length ? [strange] : [])].forEach((family, at) => { if (at) x += APART; family.forEach((op) => { out.push({ op, x: x + SLOT / 2, own: law.terms.filter((term) => term.op === op) }); x += SLOT; }); });
    return { out, end: x };
  }
  function laid(law, { small = false, row = false, more = [] } = {}) {
    const { out, end } = places(law, more), over = small ? 3 : TAGS, deep = law.told ? small ? 11 : DEEP : 0, top = deep + over + (small ? 3 : 5), middle = top + REACH + MARK / 2, bottom = middle + MARK / 2 + REACH, stand = end + 15, inner = law.told ? stand + (small ? 9 : 14) : end, wide = inner + 2 * EDGE, high = row ? ROW : 0, low = bottom + over + (small ? 3 : 4);
    return { out, end, over, deep, top, middle, bottom, stand, wide, high, low, tall: low + high + deep, heat: { top, tall: bottom - top + (small ? 0 : 8) } };
  }
  const spot = (of) => of.edit ? ` data-part="${esc(of.part)}" role="slider" tabindex="0" aria-label="${esc(of.name)}" aria-valuetext="${esc(of.value)}"${of.chosen ? ' data-chosen=""' : ''}` : '';
  const reach = (c) => c ? Math.max(2, REACH * Math.sqrt(Math.min(MOST, Math.abs(c)) / MOST)) : 0;
  function bar(x, wide, c, up, colour, middle) {
    const tall = reach(c), from = up ? middle - MARK / 2 : middle + MARK / 2, r = Math.min(3, wide / 2, tall), to = up ? from - tall : from + tall, turn = up ? r : -r;
    return `<path d="M${f(x - wide / 2)} ${f(from)}V${f(to + turn)}Q${f(x - wide / 2)} ${f(to)} ${f(x - wide / 2 + r)} ${f(to)}H${f(x + wide / 2 - r)}Q${f(x + wide / 2)} ${f(to)} ${f(x + wide / 2)} ${f(to + turn)}V${f(from)}Z" fill="${esc(colour)}"/>`;
  }
  function column(place, middle, bare, edit = null) {
    const colour = terms().color(place.op), many = place.own.length, wide = many > 1 ? Math.max(4, 14 / many) : 11;
    const bars = place.own.map((term, at) => {
      const c = weight(term), up = c >= 0, x = place.x + (at - (many - 1) / 2) * (wide + 2), end = middle + (up ? -1 : 1) * (MARK / 2 + reach(c)), y = up ? end - 4 : end + 10, turn = way(term), aside = x + tight(c).length * 2.9 + 2.5;
      const arrow = turn ? `<path d="${turn > 0 ? `M${f(aside)} ${f(y)}l4.6 -4.6m-3.2 0h3.2v3.2` : `M${f(aside)} ${f(y - 5)}l4.6 4.6m-3.2 0h3.2v-3.2`}" class="scale"/>` : '';
      return `<g>${bar(x, wide, c, up, colour, middle)}${bare ? '' : `<text x="${f(turn ? x - 2 : x)}" y="${f(y)}" text-anchor="middle" class="weight">${tight(c)}</text>${arrow}`}${edit ? `<path d="M${f(x - 3.4)} ${f(end)}h6.8" class="grip"/>` : ''}</g>`;
    }).join('');
    const mark = (GLYPHS[place.op] || (() => '<text y="4" text-anchor="middle" class="count">?</text>'))(many ? (place.own[0].params || {}).k : null), over = bare ? 0 : TAGS;
    return `<g data-badge-term="${esc(place.op)}"${many ? ' class="on"' : ' class="off"'}${columnTip(place)}${edit ? spot({ edit, part: `term:${place.op}`, name: simply(place.op, place.own[0])[0], value: many ? place.own.map((term) => plain(weight(term), 6)).join(', ') : 'off', chosen: edit.chosen === `term:${place.op}` }) : ''}><rect class="hit" x="${f(place.x - SLOT / 2)}" y="${f(middle - MARK / 2 - REACH - over)}" width="${SLOT}" height="${f(MARK + 2 * REACH + 2 * over)}"/>${bars}<g transform="translate(${f(place.x)} ${f(middle)})" style="--own:${esc(colour)}" class="glyph">${mark}</g></g>`;
  }
  function thermometer(law, x, top, tall, bare, edit = null) {
    const least = Math.log10(COLD), most = Math.log10(HOT), t = law.zero ? 0 : law.beta ? 1 / law.beta : null, share = t ? Math.max(0.03, Math.min(1, (Math.log10(t) - least) / (most - least))) : 0;
    const from = top + tall - 9, room = tall - 14, warm = `color-mix(in oklab,#d95926 ${(100 * share).toFixed(0)}%,#3987e5)`, ticks = bare ? '' : [0, 1 / 3, 2 / 3, 1].map((at) => line(x + 7, from - 3 - at * room, x + 10, from - 3 - at * room, ' class="tick"')).join('');
    return `<g data-badge-heat="${t == null ? '' : plain(t)}"${heatTip(law)}${edit ? spot({ edit, part: 'heat', name: 'Temperature', value: law.zero ? 'zero' : plain(t || 0), chosen: edit.chosen === 'heat' }) : ''}><rect class="hit" x="${f(x - 11)}" y="${f(top - 14)}" width="24" height="${f(tall + 14)}"/><rect x="${f(x - 4)}" y="${f(top)}" width="8" height="${f(tall - 7)}" rx="4" class="tube"/>${t ? `<rect x="${f(x - 2.4)}" y="${f(from - 3 - share * room)}" width="4.8" height="${f(share * room + 5)}" rx="2.4" fill="${warm}"/>` : ''}<circle cx="${f(x)}" cy="${f(from + 2)}" r="6.4" fill="${t ? warm : 'var(--panel2)'}" class="bulb"/>${ticks}${law.zero ? `<text x="${f(x)}" y="${f(from + 5.4)}" text-anchor="middle" class="ice">\u2744\ufe0e</text>` : ''}${edit ? law.zero ? `<circle cx="${f(x)}" cy="${f(from + 2)}" r="8.4" class="ring"/>` : `<circle cx="${f(x)}" cy="${f(from - 3 - share * room)}" r="5" class="knob"/>` : ''}</g>`;
  }
  const knobsOf = (name, shares) => name === 'where' ? [shares.near] : [shares.add, 1 - shares.delete];
  function parts(name, kinds, shares, y, wide, tall, bare, more = '', edit = null) {
    let at = 0; const on = kinds.filter(([kind]) => shares[kind] > 0), room = wide - 2 * Math.max(0, on.length - 1);
    return `<g data-badge-${name}="${on.map(([kind]) => `${kind}:${shares[kind].toFixed(4)}`).join(' ')}"${edit ? spot({ edit, part: name, name: name === 'where' ? 'Near or anywhere' : 'Moves', value: on.map(([kind, , , head]) => `${head} ${percent(shares[kind])}`).join(', '), chosen: edit.chosen === name }) : ''}>${on.map(([kind, sign, colour, head, text]) => {
      const share = shares[kind], own = Math.max(2.5, share * room), from = at; at += own + 2;
      const long = `${sign} ${percent(share)}`, label = bare ? '' : own > long.length * 5.9 + 2 * EDGE ? long : own > sign.length * 5.9 + EDGE ? sign : '', inset = label === long ? EDGE : Math.max(3, (own - sign.length * 5.9) / 2);
      return `<g${tip(`${head}: ${percent(share)}`, text + more, kind)}><rect x="${f(from)}" y="${f(y)}" width="${f(own)}" height="${f(tall)}" fill="${colour}"/>${label ? `<text x="${f(from + inset)}" y="${f(y + tall / 2 + 3.4)}" class="move">${esc(label)}</text>` : ''}</g>`;
    }).join('')}${edit ? knobsOf(name, shares).map((share, at, all) => `<rect x="${f(Math.max(1, Math.min(wide - 6, share * wide - 2.5 + (all.length > 1 && all[1] - all[0] < 0.02 ? at ? 3 : -3 : 0))))}" y="${f(y + 2.5)}" width="5" height="${f(tall - 5)}" rx="2.5" class="handle"/>`).join('') : ''}</g>`;
  }

  const TOLD = new Map(), SPECS = new Map();
  const KEPT = 400, keep = (shelf, key, value) => { shelf.delete(key); shelf.set(key, value); if (shelf.size > KEPT) shelf.delete(shelf.keys().next().value); };
  function endsOf(found) {
    const sizes = ((found && found.sizes) || []).map((size) => {
      const own = {};
      for (const one of size.kinds || []) { const runs = Object.entries(one.starts || {}).reduce((sum, [start, many]) => sum + (start === ALREADY ? 0 : +many || 0), 0), name = one.kind === 'closed' ? one.name : one.kind; if (runs && one.kind !== 'unread') own[name] = (own[name] || 0) + runs; }
      return { n: +size.n, runs: Object.values(own).reduce((sum, many) => sum + many, 0), kinds: Object.entries(own).sort((a, b) => b[1] - a[1]) };
    }).filter((size) => size.runs);
    return sizes.filter((size) => size.runs >= ENOUGH).sort((a, b) => b.n - a.n)[0] || sizes.sort((a, b) => b.runs - a.runs || b.n - a.n)[0] || null;
  }
  const donut = (r) => `<ellipse rx="${f(r)}" ry="${f(r * 0.66)}" class="wash"/><path d="M${f(-r * 0.5)} ${f(-r * 0.12)}Q0 ${f(r * 0.34)} ${f(r * 0.5)} ${f(-r * 0.12)}M${f(-r * 0.34)} ${f(r * 0.03)}Q0 ${f(-r * 0.26)} ${f(r * 0.34)} ${f(r * 0.03)}"/>`;
  const SHAPES = {
    torus: () => donut(10), 'Klein bottle': () => '<path d="M-1.4 -3.2C-7.6 -0.6 -8.2 9 0 9C8.2 9 7.6 0.4 3.4 -3.4C1.2 -5.6 0.4 -9 -3.2 -9C-7.4 -9 -7.4 -3.8 -4 -1.4C-1.6 0.4 -0.6 3 -0.6 8.8" class="wash"/>',
    sphere: () => '<circle r="8.4" class="wash"/><path d="M-8.4 0Q0 5.4 8.4 0"/>', 'projective plane': () => '<circle r="8.4" class="wash"/><path d="M-5.9 -5.9L5.9 5.9M5.9 -5.9L-5.9 5.9"/>',
    apart: () => `<g transform="translate(-5.2 -3)">${donut(5.6)}</g><g transform="translate(5.2 3.4)">${donut(5.6)}</g>`, none: () => '<path d="M-8 4L-2 -7L3 5L8 -4L-6 -3L6 7Z"/>'
  };
  function endsHtml(law) {
    const found = TOLD.get(law) || null;
    if (!found) return `<g${tip('What it becomes: not known yet', 'No run of this law has said what it ended as.')}><rect class="hit" x="-2" y="-12" width="26" height="24"/><circle cx="11" cy="0" r="8.4" class="unknown"/></g>`;
    let x = 0;
    return found.kinds.slice(0, KINDS_SHOWN).map(([name, runs]) => {
      const [colour, head, text] = ENDS[name] || ['#8e9aa7', name, 'A closed sheet.'], share = `${runs === found.runs ? 100 : Math.min(99, Math.max(1, Math.round(100 * runs / found.runs)))}%`, from = x; x += 32 + share.length * 5.9;
      return `<g data-badge-end="${esc(name)}:${runs}"${tip(`${head}: ${share}`, `${text} ${runs} of ${found.runs} runs of ${found.n.toLocaleString('en-US')} dots ended like this. Runs that began as a square grid are left out.`)}><rect class="hit" x="${f(from - 2)}" y="-12" width="${f(x - from - 2)}" height="24"/><g transform="translate(${f(from + 11)} 0)" style="--own:${colour}" class="glyph">${(SHAPES[name] || SHAPES.sphere)()}</g><text x="${f(from + 24)}" y="3.4" class="weight">${share}</text></g>`;
    }).join('');
  }
  const ICONS = { custom: '<path d="M-1.5 -7.6H1.5L2 -5.6L3.8 -4.8L5.6 -5.9L7.2 -3.2L5.7 -1.9V0.1L7.2 1.4L5.6 4.1L3.8 3L2 3.8L1.5 5.8H-1.5L-2 3.8L-3.8 3L-5.6 4.1L-7.2 1.4L-5.7 0.1V-1.9L-7.2 -3.2L-5.6 -5.9L-3.8 -4.8L-2 -5.6Z"/><circle cy="-0.9" r="2.3"/>', json: '<path d="M-3.4 -6.5C-6 -6.5 -4.6 -1.6 -7.4 -1C-4.6 -0.4 -6 4.5 -3.4 4.5M3.4 -6.5C6 -6.5 4.6 -1.6 7.4 -1C4.6 -0.4 6 4.5 3.4 4.5M0 -5V2.4M-2.4 0.2L0 2.6L2.4 0.2"/>', picture: '<path d="M-7 -6.5H7V4.5H-7ZM-7 2L-3 -2L0 1L3 -1.6L7 2.2"/><circle cx="3.4" cy="-3.8" r="1"/>' };
  const customOf = (law) => { const system = window.GSD_SYSTEM, to = `/custom?law=${encodeURIComponent(law)}`; return system && system.route ? system.route(to) : to; };
  function rowHtml(law, y, wide, edit = null) {
    const sign = (kind, x, head, text) => `data-badge-do="${kind}" aria-label="${esc(head)}"${tip(head, text)} transform="translate(${f(x)} ${f(y)})"><rect class="hit" x="-12" y="-12" width="24" height="24" rx="4"/>${ICONS[kind]}`, button = (...of) => `<g role="button" tabindex="0" ${sign(...of)}</g>`;
    const named = law ? inFour(law) : '\u00b7\u00b7\u00b7\u00b7~\u00b7\u00b7\u00b7\u00b7\u00b7\u00b7\u00b7\u00b7~\u00b7\u00b7\u00b7\u00b7', right = wide - (edit ? 62 : 87);
    return `<g data-badge-ends="${edit && edit.stale ? '' : esc(law)}" transform="translate(${EDGE + 1} ${f(y)})">${endsHtml(edit && edit.stale ? '' : law)}</g><g data-badge-hash="${esc(law)}"${edit && (edit.stale || !law) ? ' class="stale"' : ''}${law ? tip(named, `${law} The fingerprint of this make-up. Change any number in it and it is another law.`) : tip('No name yet', 'A law gets its name from its make-up, as soon as it is one.')}><rect class="hit" x="${f(right - 126)}" y="${f(y - 12)}" width="130" height="24"/><text x="${f(right)}" y="${f(y + 4)}" text-anchor="end" class="hash">${esc(named)}</text></g>${edit ? '' : `<a href="${esc(customOf(law))}" ${sign('custom', wide - 70, 'Make your own from it', 'Opens this law on the Custom page, where every part of the card can be changed.')}</a>`}${button('json', wide - 44, 'Save as a file', 'The whole law as JSON: everything it takes to run it again.')}${button('picture', wide - 18, 'Save as a picture', 'This card as a PNG.')}`;
  }
  function html(spec, { small = false, title = '', law: hash = '', edit = null } = {}) {
    const law = read(spec), id = /^[0-9a-f]{16,64}$/.test(String(hash)) ? String(hash) : ''; if (!law.terms.length && !edit) return '';
    if (id && !edit) keep(SPECS, id, spec);
    const row = !small && !!(id || edit), g = laid(law, { small, row, more: edit ? edit.ops : [] }), { middle, end, stand, wide } = g;
    const signs = small ? '' : `<text x="4" y="${f(middle - MARK / 2 - 8)}" text-anchor="middle" class="sign"${tip('Up: costs energy', 'The graph tries to avoid these. A longer bar counts for more.')}>+</text><text x="4" y="${f(middle + MARK / 2 + 15)}" text-anchor="middle" class="sign"${tip('Down: gives energy back', 'The graph likes to make these. A longer bar counts for more.')}>\u2212</text>`;
    const label = small || !law.told || law.beta == null && !law.zero ? '' : `<text x="${f(stand)}" y="${f(g.top - 4)}" text-anchor="middle" class="weight" pointer-events="none">\u03b2 ${law.zero ? '\u221e' : plain(law.beta)}</text>`;
    return `<span class="law-badge${small ? ' small' : ''}${edit ? ' edit' : ''}" data-badge="${VERSION}"${id ? ` data-badge-law="${id}"` : ''}><svg viewBox="0 0 ${f(wide)} ${f(g.tall)}" role="${row ? 'group' : 'img'}" aria-label="${esc(`${title ? `${title}. ` : ''}${words(spec)}`)}">${law.told ? parts('where', WHERE, law.where, 0, wide, g.deep, small, '', edit) : ''}<g transform="translate(${EDGE} 0)">${line(LEFT, middle - MARK / 2, end, middle - MARK / 2, ' class="axis"')}${line(LEFT, middle + MARK / 2, end, middle + MARK / 2, ' class="axis"')}${signs}${g.out.map((place) => column(place, middle, small, edit)).join('')}${law.told ? `${thermometer(law, stand, g.heat.top, g.heat.tall, small, edit)}${label}` : ''}</g>${row ? rowHtml(id, g.low + ROW / 2 - 3, wide, edit) : ''}${law.told ? parts('moves', MOVES, law.mix, g.low + g.high, wide, g.deep, small, law.where.near > 0 ? ' A share of the tries that pick from anywhere.' : '', edit) : ''}</svg></span>`;
  }
  function tell(law, surfaces) {
    const found = endsOf(surfaces); if (!law || !found) return;
    keep(TOLD, law, found);
    for (const row of document.querySelectorAll('.law-badge [data-badge-ends]')) if (row.getAttribute('data-badge-ends') === law) row.innerHTML = endsHtml(law);
  }

  const PAINT = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'opacity', 'font-family', 'font-size', 'font-weight', 'text-anchor'];
  async function picture(badge, scale = 3) {
    const svg = badge.querySelector('svg'), copy = svg.cloneNode(true), own = [svg, ...svg.querySelectorAll('*')], theirs = [copy, ...copy.querySelectorAll('*')], [, , wide, tall] = svg.getAttribute('viewBox').split(' ').map(Number), card = getComputedStyle(badge);
    own.forEach((node, at) => { const style = getComputedStyle(node); theirs[at].setAttribute('style', PAINT.map((name) => `${name}:${style.getPropertyValue(name)}`).join(';')); });
    copy.querySelectorAll('[data-badge-do], .hit, .grip, .knob, .ring, .handle').forEach((node) => node.remove());
    copy.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); copy.setAttribute('width', wide * scale); copy.setAttribute('height', tall * scale);
    const image = new Image(); image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(new XMLSerializer().serializeToString(copy))}`; await image.decode();
    const canvas = document.createElement('canvas'), pen = canvas.getContext('2d'); canvas.width = Math.round(wide * scale); canvas.height = Math.round(tall * scale);
    const edge = () => { pen.beginPath(); pen.roundRect(0, 0, canvas.width, canvas.height, 8 * scale); };
    edge(); pen.clip(); pen.fillStyle = card.backgroundColor; pen.fillRect(0, 0, canvas.width, canvas.height); pen.drawImage(image, 0, 0, canvas.width, canvas.height); edge(); pen.strokeStyle = card.borderTopColor; pen.lineWidth = 2 * scale; pen.stroke();
    return new Promise((done, failed) => canvas.toBlob((blob) => blob ? done(blob) : failed(new Error('the browser made no picture')), 'image/png'));
  }
  function save(blob, name) { const url = URL.createObjectURL(blob), link = document.createElement('a'); link.href = url; link.download = name; document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 2000); }
  function fileOf(law, spec) { const given = !spec && window.GSD_BADGE.file && window.GSD_BADGE.file(law); return given || `${JSON.stringify(spec ? { ...(law ? { law } : {}), spec } : { law, spec: SPECS.get(law) }, null, 2)}\n`; }
  async function act(button) {
    const badge = button.closest('.law-badge'), own = editing && editing.host.contains(badge) ? editing : null, known = badge.getAttribute('data-badge-law'), law = own && own.hooks.name().stale ? null : known, name = law ? `${inFour(law)}.json` : 'a_new_law.json';
    try { if (button.getAttribute('data-badge-do') === 'json') save(new Blob([fileOf(law, own && own.hooks.spec())], { type: 'application/json' }), name); else save(await picture(badge), name.replace(/\.json$/, '.png')); button.classList.add('done'); }
    catch (failed) { button.classList.add('failed'); show(button); box.lastChild.textContent = `It could not be saved: ${failed.message}`; }
    setTimeout(() => button.classList.remove('done', 'failed'), 1600);
  }

  const four = (links) => `${links}${[[10, 9], [40, 9], [10, 33], [40, 33]].map(([x, y]) => dot(x, y, 3.4)).join('')}`, two = (links) => `${links}${dot(10, 21, 3.4)}${dot(40, 21, 3.4)}`, three = (links) => `${line(25, 9, 10, 33)}${line(25, 9, 40, 33)}${links}${dot(25, 9, 3.4)}${dot(10, 33, 3.4)}${dot(40, 33, 3.4)}`;
  const NEW = ' class="new"', GONE = ' class="gone"', MANY = [[8, 12], [20, 30], [28, 8], [42, 24], [60, 10], [58, 34], [76, 22], [94, 9], [92, 33], [112, 20]].map(([x, y]) => dot(x, y, 2.6)).join('');
  const pair = (before, after, both = false) => `<g>${before}</g><path d="M58 21H78M73 17L78 21L73 25${both ? 'M63 17L58 21L63 25' : ''}" class="turn"/><g transform="translate(86 0)">${after}</g>`;
  const DRAWN = {
    near: pair(three(line(10, 33, 40, 33, GONE)), three(line(10, 33, 40, 33, NEW)), true), anywhere: `${line(8, 12, 92, 33, NEW)}${MANY}`,
    add: pair(two(''), two(line(10, 21, 40, 21, NEW))), delete: pair(two(line(10, 21, 40, 21, NEW)), two(line(10, 21, 40, 21, GONE))), swap: pair(four(line(10, 9, 40, 9, NEW) + line(10, 33, 40, 33, NEW)), four(line(10, 9, 10, 33, NEW) + line(40, 9, 40, 33, NEW)))
  };
  let shown = null, box = null, pinned = false, put = null, editing = null;
  function hide() { shown = null; pinned = false; if (box) { box.hidden = true; box.classList.remove('edit'); } if (editing && editing.chosen) { editing.chosen = null; editing.draw(); } }
  function show(part, more = '', under = null, kinds = []) {
    if (!box) { box = document.createElement('div'); box.className = 'law-tip'; box.setAttribute('role', 'tooltip'); box.append(document.createElement('b'), document.createElement('div'), document.createElement('span'), document.createElement('div')); box.addEventListener('click', (event) => { if (box.classList.contains('edit')) event.stopPropagation(); }); document.body.append(box); }
    const kind = part.getAttribute('data-tip-draw'), colour = kind && [...WHERE, ...MOVES].find(([name]) => name === kind), [head, draw, text, last] = box.children;
    box.classList.remove('pinned', 'edit'); shown = part; head.textContent = part.getAttribute('data-tip-head'); text.textContent = part.getAttribute('data-tip'); last.innerHTML = more; draw.innerHTML = colour ? `<svg viewBox="0 0 ${kind === 'anywhere' ? 120 : 136} 42" style="--own:${kind === 'anywhere' ? 'var(--text)' : colour[2]}" aria-hidden="true">${DRAWN[kind]}</svg>` : ''; box.classList.add(...kinds); box.hidden = false; stand(part, under);
  }
  function stand(part, below = null) {
    box.style.left = '0px'; box.style.top = '0px'; box.classList.remove('beside');
    if (below) {
      const card = below.getBoundingClientRect(), own = box.getBoundingClientRect(), at = part.getBoundingClientRect(), y = at.top + at.height / 2, top = Math.max(card.top, Math.min(card.bottom - own.height, y - own.height / 2));
      if (card.right + own.width + 18 < document.documentElement.clientWidth) { box.classList.remove('under'); box.classList.add('beside'); box.style.setProperty('--tail', `${Math.max(12, Math.min(own.height - 12, y - top)).toFixed(1)}px`); box.style.left = `${card.right + 12 + scrollX}px`; box.style.top = `${top + scrollY}px`; return; }
    }
    const at = part.getBoundingClientRect(), own = box.getBoundingClientRect(), x = at.left + at.width / 2, left = Math.max(6, Math.min(document.documentElement.clientWidth - own.width - 6, x - own.width / 2)), foot = below ? below.getBoundingClientRect().bottom : at.bottom, under = !!below || (part.closest('[data-badge-moves]') ? at.bottom + own.height + 12 < innerHeight : at.top - own.height - 10 < 6);
    box.classList.toggle('under', under); box.style.setProperty('--tail', `${Math.max(12, Math.min(own.width - 12, x - left)).toFixed(1)}px`);
    box.style.left = `${left + scrollX}px`; box.style.top = `${(under ? foot + 9 : at.top - own.height - 9) + scrollY}px`;
  }
  const partOf = (event) => event.target && event.target.closest ? event.target.closest('.law-badge [data-tip]') : null;
  const askOf = (part) => { const badge = part.closest('.law-badge'), law = badge.getAttribute('data-badge-law'); return law && !badge.classList.contains('edit') ? `<a class="law-ask" href="${esc(customOf(law))}"><svg viewBox="-9 -9 18 16" aria-hidden="true">${ICONS.custom}</svg><span>Change it? This one is locked. It opens unlocked on the Custom page.</span></a>` : ''; };
  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('pointerover', (event) => { if (editing && (editing.drag || event.target === editing.host)) return; const part = partOf(event), own = editing && editing.quiet && part && part.closest('[data-part]'); if (own && own.getAttribute('data-part') === editing.quiet) return; if (editing) editing.quiet = null; if (part !== put) put = null; if (pinned || part && (part === put || part === shown)) return; if (part) show(part); else hide(); });
    document.addEventListener('click', (event) => {
      const part = partOf(event), button = part && part.closest('[data-badge-do]');
      if (button) { if (button.getAttribute('data-badge-do') === 'custom') return; event.preventDefault(); act(button); return; }
      if (event.target && event.target.closest && event.target.closest('.law-tip a')) return;
      if (!part || part.closest('a, button')) { hide(); return; }
      if (pinned && part === shown) { hide(); put = part; } else { show(part, askOf(part)); pinned = true; box.classList.add('pinned'); }
    });
    document.addEventListener('keydown', (event) => { if (event.key === 'Escape') hide(); const button = (event.key === 'Enter' || event.key === ' ') && partOf(event); if (button && button.hasAttribute('data-badge-do') && button.getAttribute('data-badge-do') !== 'custom') { event.preventDefault(); act(button); } });
    document.addEventListener('scroll', (event) => { if (event.target !== document) hide(); }, { capture: true, passive: true });
  }

  const SCALES = { one: 'the same at every N', log_N: '\u00d7 ln N', inv_log_N: '/ ln N', inv_N: '/ N', inv_sqrt_N: '/ \u221aN', power: '\u00d7 N^p' };
  const exact = (v) => +(+v).toPrecision(12), within = (v, least, most) => Math.max(least, Math.min(most, v));
  const nice = (c) => { const size = Math.abs(c), step = size < 0.1 ? 0.01 : size < 0.5 ? 0.05 : size < 2 ? 0.1 : 0.5; return exact(Math.sign(c) * Math.max(0.01, Math.round(size / step) * step)); };
  const height = (c) => Math.sign(c) * REACH * Math.sqrt(Math.abs(c) / MOST), strength = (high) => Math.abs(high) < 1.5 ? 0 : nice(Math.sign(high) * MOST * (high / REACH) ** 2);
  function mixed(add, cut) { const a = within(add, LEAST, 1 - LEAST), d = within(cut, LEAST, 1 - a); return { add: exact(a), delete: exact(d), swap: Math.max(0, Math.round((1 - exact(a) - exact(d)) * 1e12) / 1e12) }; }
  function slid(start, which, share) {
    const at = share < 0.0075 ? LEAST : share > 0.9925 ? 1 - LEAST : Math.round(share * 200) / 200;
    return which === 'add' ? mixed(at, Math.min(1 - at, start.delete)) : mixed(Math.min(at, start.add), 1 - at);
  }
  function edit(host, hooks) {
    const me = { host, hooks, chosen: null, drag: null, quiet: null, draw, choose }, left = new Map();
    const spec = () => hooks.spec(), dynamics = () => (spec().dynamics = spec().dynamics || {}), rules = () => hooks.rules() || {}, own = (op) => spec().terms.filter((term) => term.op === op);
    const partAt = (key) => [...host.querySelectorAll('[data-part]')].find((part) => part.getAttribute('data-part') === key);
    function draw() {
      const held = document.activeElement && host.contains && host.contains(document.activeElement) ? document.activeElement.getAttribute('data-part') : null, name = hooks.name() || {};
      host.innerHTML = html(spec(), { law: name.law || '', edit: { ops: (rules().operators || []).map((one) => one.op), chosen: me.chosen, stale: !!name.stale } });
      if (held) { const again = partAt(held); if (again) again.focus({ preventScroll: true }); }
      if (me.chosen && pinned && box) { const part = partAt(me.chosen); if (part) { shown = part; stand(part, host.querySelector('.law-badge')); } }
    }
    function changed() { hooks.changed(); draw(); }
    function put(op, terms) { const all = spec().terms, at = all.findIndex((term) => term.op === op), rest = all.filter((term) => term.op !== op); rest.splice(at < 0 ? rest.length : at, 0, ...terms); spec().terms = rest; }
    function fresh(op) {
      const known = left.get(op) || ((hooks.was() || {}).terms || []).filter((term) => term.op === op), params = ((rules().operators || []).find((one) => one.op === op) || {}).params || {};
      return known.length ? JSON.parse(JSON.stringify(known)) : [{ op, params: Object.fromEntries(Object.keys(params).map((name) => [name, 4])), coeff: { c0: 1, scale: 'one' } }];
    }
    function toggle(op) { const lit = own(op); if (lit.length) { left.set(op, JSON.parse(JSON.stringify(lit))); put(op, []); } else put(op, fresh(op)); return !lit.length; }
    function choose(key) {
      me.chosen = key; draw(); const part = partAt(key); if (!part) return;
      show(part, fieldsOf(key), host.querySelector('.law-badge'), ['pinned', 'edit']); pinned = true;
      if (key === 'moves' || key === 'where') { box.children[0].textContent = key === 'moves' ? 'How it moves' : 'Where it tries'; box.children[1].innerHTML = ''; box.children[2].textContent = key === 'moves' ? 'A new link, a swap, or a cut. A law needs a little of each of the outer two, so that every step can be undone.' : 'Near: two neighbours of one dot. Anywhere: the whole graph. All near is not allowed: nothing could grow from empty.'; stand(part, host.querySelector('.law-badge')); }
      wire(key);
    }
    const number = (set, value, words, wide = 5) => `<label>${words} <input data-set="${set}" value="${esc(value)}" inputmode="decimal" size="${wide}"></label>`;
    function wasOf(term) { const found = ((hooks.was() || {}).terms || []).find((one) => one.op === term.op && JSON.stringify(one.params || {}) === JSON.stringify(term.params || {})); return found && (found.coeff.c0 !== term.coeff.c0 || found.coeff.scale !== term.coeff.scale) ? `<i>was ${esc(signed(found.coeff.c0))}</i>` : ''; }
    function fieldsOf(key) {
      if (key === 'heat') { const d = dynamics(); return `<div class="law-set">${number('T', d.beta ? plain(1 / d.beta, 6) : '', 'T')}${number('beta', d.beta ? plain(d.beta, 6) : '', '\u03b2')}<button type="button" data-set="freeze" aria-pressed="${!!d.zero_temperature}">\u2744\ufe0e ${d.zero_temperature ? 'frozen' : 'freeze'}</button></div>`; }
      if (key === 'where') return `<div class="law-set">${number('near', plain(100 * (+dynamics().locality || 0), 6), 'near')} %</div>`;
      if (key === 'moves') { const mix = read(spec()).mix; return `<div class="law-set">${number('add', plain(100 * mix.add, 6), '+')}<span class="law-swap">\u21c4 <b data-say="swap">${percent(mix.swap)}</b></span>${number('delete', plain(100 * mix.delete, 6), '\u2212')}<button type="button" data-set="even" title="as many cuts as new links">+ = \u2212</button></div>`; }
      const op = key.slice(5), lit = own(op), span = (((rules().operators || []).find((one) => one.op === op) || {}).params || {}).k;
      return `${lit.map((term, at) => `<div class="law-set">${number(`weight:${at}`, term.coeff.c0, '\u2195')}${span ? number(`k:${at}`, (term.params || {}).k, 'links', 3) : ''}<select data-set="scale:${at}" title="how it goes with the size of the graph">${(rules().scales || ['one']).map((name) => `<option value="${esc(name)}"${name === (term.coeff.scale || 'one') ? ' selected' : ''}>${esc(SCALES[name] || name)}</option>`).join('')}</select>${term.coeff.scale === 'power' ? number(`p:${at}`, term.coeff.p ?? 0, 'p', 4) : ''}${wasOf(term)}</div>`).join('')}<div class="law-set"><button type="button" data-set="toggle">${lit.length ? 'off' : 'on'}</button>${span && lit.length ? '<button type="button" data-set="another" title="a second one, for another number of links">+ one more</button>' : ''}</div>`;
    }
    const typed = (text) => { const said = String(text).trim().replace(',', '.'); return said === '' || !Number.isFinite(+said) ? null : +said; };
    function wire(key) {
      const op = key.slice(5), d = dynamics(), limits = rules().limits || {};
      const write = (name, value) => { const field = box.querySelector(`[data-set="${name}"]`); if (field && field !== document.activeElement) field.value = value; };
      const set = (name, value) => {
        const [what, at] = name.split(':'), term = own(op)[+at || 0];
        if (what === 'weight') { if (!value || Math.abs(value) > (limits.c0 || 1000)) return false; term.coeff.c0 = value; }
        else if (what === 'k') { if (!Number.isInteger(value) || value < 1 || value > 64 || own(op).some((one) => one !== term && one.params.k === value)) return false; term.params.k = value; }
        else if (what === 'p') { const [least, most] = limits.power || [-2, 2]; if (value == null || value < least || value > most) return false; term.coeff.p = value; }
        else if (what === 'T' || what === 'beta') { const beta = value > 0 ? what === 'T' ? exact(1 / value) : value : 0; if (!beta || beta > (limits.beta || 100)) return false; d.beta = beta; delete d.zero_temperature; write(what === 'T' ? 'beta' : 'T', plain(what === 'T' ? beta : 1 / beta, 6)); }
        else if (what === 'near') { if (value == null || value < 0 || value >= 100) return false; if (value) d.locality = exact(value / 100); else delete d.locality; }
        else { const mix = read(spec()).mix, other = what === 'add' ? mix.delete : mix.add; if (value == null || value < 100 * LEAST || value / 100 + other > 1 + 1e-9) return false; d.move_mix = what === 'add' ? mixed(value / 100, other) : mixed(other, value / 100); box.querySelector('[data-say="swap"]').textContent = percent(d.move_mix.swap); }
        return true;
      };
      box.querySelectorAll('input[data-set]').forEach((field) => { field.oninput = () => { const fine = set(field.dataset.set, typed(field.value)); field.setAttribute('aria-invalid', String(!fine)); if (fine) changed(); }; field.onkeydown = (event) => { if (event.key === 'Enter') hide(); }; });
      box.querySelectorAll('select[data-set]').forEach((field) => { field.onchange = () => { const { coeff } = own(op)[+field.dataset.set.split(':')[1]]; coeff.scale = field.value; if (field.value === 'power') coeff.p = coeff.p ?? 0; else delete coeff.p; hooks.changed(); choose(key); }; });
      box.querySelectorAll('button[data-set]').forEach((field) => { field.onclick = () => {
        const what = field.dataset.set;
        if (what === 'toggle') toggle(op);
        else if (what === 'another') { const lit = own(op), used = new Set(lit.map((one) => one.params.k)), next = Array.from({ length: 64 }, (_v, at) => at + 1).find((k) => k > lit[lit.length - 1].params.k && !used.has(k)) || 1; put(op, [...lit, { op, params: { k: next }, coeff: { c0: 1, scale: 'one' } }]); }
        else if (what === 'freeze') { if (d.zero_temperature) delete d.zero_temperature; else d.zero_temperature = true; }
        else { const { mix } = read(spec()), half = (mix.add + mix.delete) / 2; d.move_mix = mixed(half, half); }
        hooks.changed(); choose(key);
      }; });
    }
    function where(event) { const svg = host.querySelector('svg'), at = new DOMPoint(event.clientX, event.clientY).matrixTransform(svg.getScreenCTM().inverse()), g = laid(read(spec()), { row: true, more: (rules().operators || []).map((one) => one.op) }); return { x: at.x, y: at.y, g }; }
    function heated(y, g) {
      const d = dynamics(), from = g.heat.top + g.heat.tall - 9, room = g.heat.tall - 14, share = (from - 3 - y) / room;
      if (share < -0.02) { d.zero_temperature = true; return; }
      const least = Math.log10(COLD), t = 10 ** (least + within(share, 0, 1) * (Math.log10(HOT) - least)); delete d.zero_temperature; d.beta = +(1 / t).toPrecision(2);
    }
    function nearer(x, g) { const share = Math.round(100 * within(x / g.wide, 0, NEAREST)) / 100, d = dynamics(); if (share < 0.015) delete d.locality; else d.locality = share; }
    function follow(event) {
      const drag = me.drag, { x, y, g } = where(event);
      if (!drag.moved && Math.hypot(event.clientX - drag.from.x, event.clientY - drag.from.y) < 4) return;
      drag.moved = true;
      if (drag.kind === 'term') { const c = strength(within(drag.high + drag.y - y, -Math.max(REACH, Math.abs(drag.high)), Math.max(REACH, Math.abs(drag.high)))), terms = JSON.parse(JSON.stringify(drag.terms)); terms[drag.which].coeff.c0 = c; put(drag.op, c ? terms : terms.filter((_one, at) => at !== drag.which)); }
      else if (drag.kind === 'heat') heated(y, g);
      else if (drag.kind === 'where') nearer(x, g);
      else dynamics().move_mix = slid(drag.mix, drag.knob, x / g.wide);
      changed();
    }
    host.addEventListener('pointerdown', (event) => {
      const part = event.target.closest && event.target.closest('[data-part]'); if (!part || event.button) return;
      const key = part.getAttribute('data-part'), kind = key.split(':')[0], { x, y, g } = where(event), law = read(spec()); event.preventDefault(); hide(); me.quiet = key;
      me.drag = { key, kind, from: { x: event.clientX, y: event.clientY }, x, y, moved: false, before: JSON.stringify(spec()) };
      if (kind === 'term') {
        const op = key.slice(5), lit = own(op), terms = lit.length ? JSON.parse(JSON.stringify(lit)) : fresh(op), place = g.out.find((one) => one.op === op), many = terms.length, wide = many > 1 ? Math.max(4, 14 / many) : 11, which = many > 1 ? within(Math.round((x - EDGE - place.x) / (wide + 2) + (many - 1) / 2), 0, many - 1) : 0;
        Object.assign(me.drag, { op, terms, which, lit: !!lit.length, high: lit.length ? height(terms[which].coeff.c0) : 0, band: Math.abs(y - g.middle) <= MARK / 2 + 3 });
      }
      if (kind === 'moves') { const a = law.mix.add, b = 1 - law.mix.delete, at = x / g.wide; me.drag.mix = { ...law.mix }; me.drag.knob = at <= a ? 'add' : at >= b ? 'delete' : at - a < b - at ? 'add' : 'delete'; }
      host.setPointerCapture(event.pointerId); const now = partAt(key); if (now) now.focus({ preventScroll: true });
    });
    host.addEventListener('pointermove', (event) => { if (me.drag) follow(event); });
    host.addEventListener('pointerup', (event) => {
      const drag = me.drag; if (!drag) return; me.drag = null; me.quiet = drag.key;
      if (!drag.moved) {
        const { x, y, g } = where(event);
        if (drag.kind === 'term') { if (drag.lit && drag.band) { toggle(drag.op); changed(); return; } if (!drag.lit) { toggle(drag.op); if (!drag.band) { const c = strength(Math.sign(g.middle - y) * (Math.abs(g.middle - y) - MARK / 2)); if (c) own(drag.op)[0].coeff.c0 = c; } hooks.changed(); } }
        else if (drag.kind === 'heat') { const d = dynamics(), bulb = y > g.heat.top + g.heat.tall - 15; if (bulb && d.zero_temperature) delete d.zero_temperature; else if (bulb) d.zero_temperature = true; else heated(y, g); hooks.changed(); }
        else if (drag.kind === 'where') { nearer(x, g); hooks.changed(); }
        else { dynamics().move_mix = slid(drag.mix, drag.knob, x / g.wide); hooks.changed(); }
      }
      if (drag.kind === 'term' && !own(drag.op).length) { left.set(drag.op, drag.terms); draw(); return; }
      choose(drag.key);
    });
    host.addEventListener('pointercancel', () => { const drag = me.drag; me.drag = null; if (drag && drag.moved) { Object.assign(spec(), JSON.parse(drag.before)); changed(); } });
    host.addEventListener('click', (event) => { if (!(event.target.closest && event.target.closest('[data-badge-do], [data-badge-hash], [data-badge-end], .sign'))) event.stopPropagation(); });
    host.addEventListener('keydown', (event) => {
      const part = event.target.closest && event.target.closest('[data-part]'); if (!part) return;
      const key = part.getAttribute('data-part'), kind = key.split(':')[0], turn = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[event.key];
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); if (kind === 'term') { const on = toggle(key.slice(5)); hooks.changed(); if (on) choose(key); else { hide(); draw(); } } else choose(key); return; }
      if (!turn) return; event.preventDefault();
      if (kind === 'term') { const op = key.slice(5), lit = own(op), c = strength(height(lit.length ? lit[0].coeff.c0 : 0) + 1.6 * turn); if (!lit.length) put(op, fresh(op).slice(0, 1)); if (c) own(op)[0].coeff.c0 = c; else { left.set(op, JSON.parse(JSON.stringify(own(op)))); put(op, []); } }
      else if (kind === 'heat') { const d = dynamics(); if (d.zero_temperature) { if (turn > 0) delete d.zero_temperature; } else d.beta = within(+((d.beta || 1) * (turn > 0 ? 1 / 1.1 : 1.1)).toPrecision(2), 1 / HOT, 1 / COLD); }
      else if (kind === 'where') { const d = dynamics(), share = within(Math.round(100 * (+d.locality || 0) + turn) / 100, 0, NEAREST); if (share) d.locality = share; else delete d.locality; }
      else { const { mix } = read(spec()), knob = event.shiftKey ? 'delete' : 'add', at = (knob === 'add' ? mix.add : 1 - mix.delete) + 0.01 * turn; dynamics().move_mix = slid(mix, knob, at); }
      changed();
    });
    editing = me; if (host.classList) host.classList.add('law-card-edit');
    return me;
  }

  const drawn = new WeakMap();
  function row(terms, dynamics) {
    const had = drawn.get(terms); if (had && had.dynamics === dynamics) return had.html;
    const made = html({ terms, dynamics }, { small: true }); drawn.set(terms, { dynamics, html: made }); return made;
  }
  window.GSD_BADGE = { version: VERSION, html, row, words, tell, endsOf, picture, edit, inFour, file: null, places: FAMILIES.flat() };
})();
