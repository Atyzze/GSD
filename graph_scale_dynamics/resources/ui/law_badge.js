(() => {
  'use strict';
  const VERSION = 'law-badge-1';
  const FAMILIES = [['edge_count', 'degree_anchor', 'degree_anchor_abs', 'degree_square_sum', 'degree_cube_sum', 'degree_fourth_sum', 'degree_neighbor_gradient', 'wedge_count'], ['triangle_count', 'triangle_edge_overlap'], ['square_count', 'induced_square_count', 'square_edge_overlap']];
  const MEANS = {
    edge_count: 'every link', degree_anchor: 'a node whose links are not k in number, by the square of how many too many or too few', degree_anchor_abs: 'a node whose links are not k in number, by how many too many or too few',
    degree_square_sum: 'a node, by the square of its links', degree_cube_sum: 'a node, by the third power of its links', degree_fourth_sum: 'a node, by the fourth power of its links',
    degree_neighbor_gradient: 'a link between two nodes of unlike numbers of links', wedge_count: 'two links that meet in a node', triangle_count: 'a triangle', triangle_edge_overlap: 'a link that several triangles share',
    square_count: 'a square, with or without a link across it', induced_square_count: 'a square with no link across it', square_edge_overlap: 'a link that several squares share', ollivier_curvature: 'the curvature of a link'
  };
  const MOVES = [['near', 'near', '#9085e9', 'between two neighbours of one node'], ['add', '+', '#199e70', 'a link more, between any two nodes'], ['delete', '\u2212', '#d95926', 'a link less, any of them'], ['swap', '\u21c4', '#3987e5', 'two links exchange their ends, any two']];
  const SLOT = 23, APART = 6, LEFT = 15, TAGS = 21, REACH = 36, MARK = 24, MOST = 8, COLD = 0.01, HOT = 10;
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const terms = () => window.GSD_TERMS || { color: () => '#8e9aa7', label: (op) => String(op).replaceAll('_', ' ') };
  const plain = (v, digits = 3) => String(+Number(v).toPrecision(digits));
  const tight = (v) => plain(Math.abs(v), 2).replace(/^0\./, '.');
  const f = (v) => (+v).toFixed(1);

  function read(spec) {
    const d = (spec && spec.dynamics) || {}, asked = d.move_mix || {}, mix = ['add', 'delete', 'swap'].some((kind) => +asked[kind] > 0) ? asked : { add: 0.425, delete: 0.425, swap: 0.15 }, whole = ['add', 'delete', 'swap'].reduce((sum, kind) => sum + (+mix[kind] || 0), 0) || 1, near = Math.min(1, Math.max(0, +d.locality || 0));
    return { told: !!(spec && spec.dynamics), terms: ((spec && spec.terms) || []).filter((term) => term && term.op), zero: !!d.zero_temperature, beta: +d.beta || null, near, move: d.local_move || 'toggle', shares: { near, ...Object.fromEntries(['add', 'delete', 'swap'].map((kind) => [kind, (1 - near) * (+mix[kind] || 0) / whole])) } };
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
    return [...law.terms.map(said), ...(law.told ? [heat(law), `moves: ${MOVES.filter(([kind]) => law.shares[kind] > 0).map(([kind, , , what]) => `${percent(law.shares[kind])} ${kind === 'near' ? `${law.move} ` : ''}${what}`).join('; ')}`] : [])].join('. ');
  }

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

  function places(law) {
    const out = [], known = new Set(FAMILIES.flat()), strange = [...new Set(law.terms.map((term) => term.op).filter((op) => !known.has(op)))];
    let x = LEFT;
    [...FAMILIES, ...(strange.length ? [strange] : [])].forEach((family, at) => { if (at) x += APART; family.forEach((op) => { out.push({ op, x: x + SLOT / 2, own: law.terms.filter((term) => term.op === op) }); x += SLOT; }); });
    return { out, end: x };
  }
  const reach = (c) => c ? Math.max(2, REACH * Math.sqrt(Math.min(MOST, Math.abs(c)) / MOST)) : 0;
  function bar(x, wide, c, up, colour, middle) {
    const tall = reach(c), from = up ? middle - MARK / 2 : middle + MARK / 2, r = Math.min(3, wide / 2, tall), to = up ? from - tall : from + tall, turn = up ? r : -r;
    return `<path d="M${f(x - wide / 2)} ${f(from)}V${f(to + turn)}Q${f(x - wide / 2)} ${f(to)} ${f(x - wide / 2 + r)} ${f(to)}H${f(x + wide / 2 - r)}Q${f(x + wide / 2)} ${f(to)} ${f(x + wide / 2)} ${f(to + turn)}V${f(from)}Z" fill="${esc(colour)}"/>`;
  }
  function column(place, middle, bare) {
    const colour = terms().color(place.op), many = place.own.length, wide = many > 1 ? Math.max(4, 14 / many) : 11;
    const bars = place.own.map((term, at) => {
      const c = weight(term), up = c >= 0, x = place.x + (at - (many - 1) / 2) * (wide + 2), tip = middle + (up ? -1 : 1) * (MARK / 2 + reach(c)), tag = grows(term)[0];
      const near = up ? tip - 4 : tip + 10, far = up ? tip - 13 : tip + 19;
      return `<g><title>${esc(said(term))}</title>${bar(x, wide, c, up, colour, middle)}${bare ? '' : `<text x="${f(x)}" y="${f(near)}" text-anchor="middle" class="weight">${tight(c)}</text>${tag ? `<text x="${f(x)}" y="${f(far)}" text-anchor="middle" class="tag">${esc(tag)}</text>` : ''}`}</g>`;
    }).join('');
    const mark = (GLYPHS[place.op] || (() => '<text y="4" text-anchor="middle" class="count">?</text>'))(many ? (place.own[0].params || {}).k : null);
    return `<g data-badge-term="${esc(place.op)}"${many ? ' class="on"' : ' class="off"'}>${bars}<g transform="translate(${f(place.x)} ${f(middle)})" style="--own:${esc(colour)}" class="glyph"><title>${esc(many ? place.own.map(said).join('; ') : `no ${terms().label(place.op)} in this law`)}</title><rect x="${-SLOT / 2}" y="${-MARK / 2}" width="${SLOT}" height="${MARK}" fill="transparent" stroke="none"/>${mark}</g></g>`;
  }
  function thermometer(law, x, top, tall, bare) {
    const least = Math.log10(COLD), most = Math.log10(HOT), t = law.zero ? 0 : law.beta ? 1 / law.beta : null, share = t ? Math.max(0.03, Math.min(1, (Math.log10(t) - least) / (most - least))) : 0;
    const from = top + tall - 9, room = tall - 14, warm = `color-mix(in oklab,#d95926 ${(100 * share).toFixed(0)}%,#3987e5)`, ticks = bare ? '' : [0, 1 / 3, 2 / 3, 1].map((at) => line(x + 7, from - 3 - at * room, x + 10, from - 3 - at * room, ' class="tick"')).join('');
    return `<g data-badge-heat="${t == null ? '' : plain(t)}"><title>${esc(`${heat(law)}. The scale goes from ${COLD} to ${HOT}, by powers of ten`)}</title><rect x="${f(x - 4)}" y="${f(top)}" width="8" height="${f(tall - 7)}" rx="4" class="tube"/>${t ? `<rect x="${f(x - 2.4)}" y="${f(from - 3 - share * room)}" width="4.8" height="${f(share * room + 5)}" rx="2.4" fill="${warm}"/>` : ''}<circle cx="${f(x)}" cy="${f(from + 2)}" r="6.4" fill="${t ? warm : 'var(--panel2)'}" class="bulb"/>${ticks}${law.zero ? `<text x="${f(x)}" y="${f(from + 5.4)}" text-anchor="middle" class="ice">\u2744</text>` : ''}</g>`;
  }
  function moves(law, x, y, wide, tall, bare) {
    let at = x; const on = MOVES.filter(([kind]) => law.shares[kind] > 0), room = wide - 2 * Math.max(0, on.length - 1);
    return `<g data-badge-moves="${on.map(([kind]) => `${kind}:${law.shares[kind].toFixed(4)}`).join(' ')}">${on.map(([kind, sign, colour, what]) => {
      const share = law.shares[kind], own = Math.max(1.5, share * room), from = at; at += own + 2;
      const long = `${sign} ${percent(share)}`, label = bare ? '' : own > long.length * 5.7 + 6 ? long : own > sign.length * 6 + 6 ? sign : '';
      return `<g><title>${esc(`${percent(share)} of its moves: ${what}${kind === 'near' ? ` (a ${law.move})` : ''}`)}</title><rect x="${f(from)}" y="${f(y)}" width="${f(own)}" height="${tall}" rx="${bare ? 1.5 : 3}" fill="${colour}"/>${label ? `<text x="${f(from + 5)}" y="${f(y + tall - 4.2)}" class="move">${esc(label)}</text>` : ''}</g>`;
    }).join('')}</g>`;
  }
  function html(spec, { small = false, title = '' } = {}) {
    const law = read(spec); if (!law.terms.length) return '';
    const { out, end } = places(law), top = small ? 2 : TAGS, middle = top + REACH + MARK / 2, bottom = middle + MARK / 2 + REACH + (small ? 2 : TAGS), stand = end + 15, wide = stand + (small ? 9 : 26), low = bottom + (small ? 3 : 4), tall = law.told ? low + (small ? 7 : 16) + 1 : bottom;
    const signs = small ? '' : `<text x="4" y="${f(middle - MARK / 2 - 8)}" text-anchor="middle" class="sign"><title>up: it costs energy</title>+</text><text x="4" y="${f(middle + MARK / 2 + 15)}" text-anchor="middle" class="sign"><title>down: it pays energy back</title>\u2212</text>`;
    const label = small || !law.told || law.beta == null && !law.zero ? '' : `<text x="${f(stand + 3)}" y="${f(top - 9)}" text-anchor="middle" class="weight">${law.zero ? 'T 0' : `\u03b2 ${plain(law.beta)}`}</text>`;
    return `<span class="law-badge${small ? ' small' : ''}" data-badge="${VERSION}"><svg viewBox="0 0 ${f(wide)} ${f(tall)}" role="img" aria-label="${esc(`${title ? `${title}. ` : ''}${words(spec)}`)}">${line(LEFT, middle - MARK / 2, end, middle - MARK / 2, ' class="axis"')}${line(LEFT, middle + MARK / 2, end, middle + MARK / 2, ' class="axis"')}${signs}${out.map((place) => column(place, middle, small)).join('')}${law.told ? `${thermometer(law, stand, top - (small ? 0 : 3), bottom - top + (small ? 0 : 3), small)}${label}${moves(law, small ? LEFT : 0, low, small ? wide - LEFT : wide, small ? 7 : 16, small)}` : ''}</svg></span>`;
  }
  window.GSD_BADGE = { version: VERSION, html, words, places: FAMILIES.flat() };
})();
