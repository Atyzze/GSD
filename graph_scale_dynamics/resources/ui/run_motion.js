(() => {
  const WIDE = 65536, REST_SECONDS = 4, ALL_PAIRS = 420, SAMPLE = 56, FRESH_MS = 420, HEAD_BYTES = 24, FACES_TO = 4400;
  const INK = [231, 239, 241], PLAIN = [93, 116, 126], WRONG = [240, 122, 122], BACK = [8, 14, 18];
  const KINDS = [PLAIN, [74, 156, 245], [231, 102, 36], [0, 168, 136], [192, 106, 214], [179, 155, 31], [224, 96, 154]];
  const OPEN = 'no shape yet';
  const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const mixed = (a, b, t) => a.map((v, at) => v + (b[at] - v) * t);
  const css = ([r, g, b]) => `rgb(${r | 0},${g | 0},${b | 0})`;
  const linkOf = (a, b) => (a < b ? a * WIDE + b : b * WIDE + a);
  const between = (v, low, high) => Math.max(low, Math.min(high, v));

  function kindOf(name) {
    if (!name || name === OPEN) return 0;
    if (/pinched/.test(name)) return 4;
    if (/tangle/.test(name)) return /one-sided/.test(name) ? 6 : 4;
    if (/tube/.test(name)) return 5;
    const torus = /tor(us|i)\b|two-sided/.test(name), klein = /Klein|one-sided/.test(name), many = /^\d+ | \+ /.test(name);
    if (torus && klein) return 4;
    if (klein) return many ? 6 : 2;
    return torus ? (many ? 3 : 1) : 5;
  }
  const colourOf = (name) => KINDS[kindOf(name)];

  function framesOf(bytes) {
    const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength), out = [], text = new TextDecoder();
    const ends = (at, count) => new Uint16Array(bytes.buffer.slice(bytes.byteOffset + at, bytes.byteOffset + at + 4 * count));
    for (let at = 0; at + HEAD_BYTES <= bytes.byteLength;) {
      const letters = view.getUint8(at + 13), came = view.getUint32(at + 16, true), went = view.getUint32(at + 20, true), names = at + HEAD_BYTES, links = names + letters;
      out.push({ sweeps: view.getFloat64(at, true), energy: view.getFloat32(at + 8, true), right: view.getUint8(at + 12) / 255, pieces: view.getUint16(at + 14, true), name: text.decode(bytes.subarray(names, links)) || OPEN, came: ends(links, came), went: ends(links + 4 * came, went) });
      at = links + 4 * (came + went);
    }
    return out;
  }
  const unpacked = (text) => Uint8Array.from(atob(text), (one) => one.charCodeAt(0));

  function applied(frame, links, born, back = false) {
    const [off, on] = back ? [frame.came, frame.went] : [frame.went, frame.came];
    for (let at = 0; at < off.length; at += 2) links.delete(linkOf(off[at], off[at + 1]));
    for (let at = 0; at < on.length; at += 2) { const link = linkOf(on[at], on[at + 1]); if (!links.has(link)) links.set(link, born); }
  }
  function linksAfter(frames, count = frames.length) { const links = new Map(); for (let at = 0; at < count; at += 1) applied(frames[at], links, 0); return links; }
  const linksOf = (graph) => new Map(graph.edges.map(([a, b]) => [linkOf(a, b), 0]));

  function lastFrame(links, now, graph) {
    const came = [], went = [];
    for (const link of now.keys()) if (!links.has(link)) came.push(Math.floor(link / WIDE), link % WIDE);
    for (const link of links.keys()) if (!now.has(link)) went.push(Math.floor(link / WIDE), link % WIDE);
    return { sweeps: graph.sweeps, energy: graph.energy, right: graph.right || 0, pieces: graph.pieces, name: graph.looks || OPEN, came: Uint16Array.from(came), went: Uint16Array.from(went) };
  }

  function piecesOf(n, links) {
    const up = Int32Array.from({ length: n }, (_v, at) => at), top = (at) => { while (up[at] !== at) { up[at] = up[up[at]]; at = up[at]; } return at; };
    for (const link of links.keys()) up[top(Math.floor(link / WIDE))] = top(link % WIDE);
    const held = new Map();
    for (let node = 0; node < n; node += 1) { const at = top(node); if (!held.has(at)) held.set(at, []); held.get(at).push(node); }
    return [...held.values()].sort((a, b) => b.length - a.length);
  }
  function centred(place, n) { for (let axis = 0; axis < 3; axis += 1) { let mean = 0; for (let at = axis; at < 3 * n; at += 3) mean += place[at] / n; for (let at = axis; at < 3 * n; at += 3) place[at] -= mean; } }
  function straightened(own, count) {
    for (let axis = 0; axis < 3; axis += 1) {
      let mean = 0; for (let at = 0; at < count; at += 1) mean += own[3 * at + axis] / count;
      for (let at = 0; at < count; at += 1) own[3 * at + axis] -= mean;
      for (let before = 0; before < axis; before += 1) { let along = 0; for (let at = 0; at < count; at += 1) along += own[3 * at + axis] * own[3 * at + before]; for (let at = 0; at < count; at += 1) own[3 * at + axis] -= along * own[3 * at + before]; }
      let long = 0; for (let at = 0; at < count; at += 1) long += own[3 * at + axis] ** 2;
      long = Math.sqrt(long) + 1e-12; for (let at = 0; at < count; at += 1) own[3 * at + axis] /= long;
    }
  }
  function smoothest(piece, near, chance) {
    const count = piece.length, place = new Map(piece.map((node, at) => [node, at])), beside = piece.map((node) => near[node].map((other) => place.get(other)));
    let own = Float64Array.from({ length: 3 * count }, chance);
    for (let step = 0; count > 3 && step < 300; step += 1) {
      const next = new Float64Array(3 * count);
      for (let at = 0; at < count; at += 1) for (let axis = 0; axis < 3; axis += 1) { let sum = 0; for (const other of beside[at]) sum += own[3 * other + axis]; next[3 * at + axis] = 0.5 * own[3 * at + axis] + 0.5 * sum / Math.max(1, beside[at].length); }
      own = next; if (step % 6 === 5) straightened(own, count);
    }
    return own;
  }

  function pushed(place, force, n, ends, count, rest, apart, most) {
    force.fill(0);
    const few = n > ALL_PAIRS, k = rest ** 3 * (few ? n / SAMPLE : 1) * 0.35, soft = rest * rest * 0.02, cap = k / (rest * rest * 4), far = rest * rest * 90;
    for (let a = 0; a < 3 * n; a += 3) {
      const px = place[a], py = place[a + 1], pz = place[a + 2]; let fx = 0, fy = 0, fz = 0;
      if (few) for (let tried = 0; tried < SAMPLE; tried += 1) {
        const b = 3 * ((Math.random() * n) | 0), x = px - place[b], y = py - place[b + 1], z = pz - place[b + 2], d = x * x + y * y + z * z + soft; if (d > far) continue;
        const w = Math.min(cap / Math.sqrt(d), k / (d * Math.sqrt(d))); fx += x * w; fy += y * w; fz += z * w;
      } else for (let b = a + 3; b < 3 * n; b += 3) {
        const x = px - place[b], y = py - place[b + 1], z = pz - place[b + 2], d = x * x + y * y + z * z + soft, w = k / (d * Math.sqrt(d));
        fx += x * w; fy += y * w; fz += z * w; force[b] -= x * w; force[b + 1] -= y * w; force[b + 2] -= z * w;
      }
      force[a] += fx; force[a + 1] += fy; force[a + 2] += fz;
    }
    for (let at = 0; at < count; at += 2) {
      const a = 3 * ends[at], b = 3 * ends[at + 1], x = place[b] - place[a], y = place[b + 1] - place[a + 1], z = place[b + 2] - place[a + 2], d = Math.sqrt(x * x + y * y + z * z) + 1e-9, w = 0.22 * (d - rest) / d;
      force[a] += x * w; force[a + 1] += y * w; force[a + 2] += z * w; force[b] -= x * w; force[b + 1] -= y * w; force[b + 2] -= z * w;
    }
    for (let at = 0; at < 3 * n; at += 1) place[at] += between(force[at] - apart * place[at], -most, most);
  }

  class Laid {
    constructor(n, links, before) {
      Object.assign(this, { n, links, rest: 1.7 / Math.sqrt(n), place: new Float32Array(3 * n), force: new Float32Array(3 * n), heat: 1, left: n <= 300 ? 340 : n <= 1100 ? 200 : 110, ends: new Uint16Array(2 * links.size) });
      const near = Array.from({ length: n }, () => []); let end = 0, kept = 0;
      for (const link of links.keys()) { const a = Math.floor(link / WIDE), b = link % WIDE; this.ends[end] = a; this.ends[end + 1] = b; end += 2; near[a].push(b); near[b].push(a); if (before && before.links.has(link)) kept += 1; }
      const pieces = piecesOf(n, links); this.apart = pieces.length > 1 ? 0.03 : 0;
      if (before && before.n === n && 2 * kept >= links.size) { this.place.set(before.place); this.heat = 0.5; return; }
      this._from(pieces, near);
    }
    _from(pieces, near) {
      const { place, n } = this, radius = pieces.map((piece) => Math.max(0.35, Math.sqrt(piece.length))), wide = 1.15 * Math.sqrt(radius.reduce((sum, r) => sum + 4 * r * r, 0));
      let x = 0, y = 0, high = 0, seed = 7; const chance = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647 - 0.5; };
      pieces.forEach((piece, at) => {
        const own = smoothest(piece, near, chance), r = radius[at], most = own.reduce((far, v) => Math.max(far, Math.abs(v)), 1e-9);
        if (x + 2 * r > wide && x > 0) { x = 0; y += high * 1.1; high = 0; }
        piece.forEach((node, k) => { place[3 * node] = own[3 * k] * r / most + x + r; place[3 * node + 1] = own[3 * k + 1] * r / most + y + r; place[3 * node + 2] = own[3 * k + 2] * r / most; });
        x += 2.2 * r; high = Math.max(high, 2 * r);
      });
      centred(place, n); const far = place.reduce((most, v) => Math.max(most, Math.abs(v)), 1e-9); for (let at = 0; at < 3 * n; at += 1) place[at] /= far;
    }
    step(times) { for (; times > 0 && this.left > 0; times -= 1) { this.left -= 1; pushed(this.place, this.force, this.n, this.ends, this.ends.length, this.rest, this.apart, this.rest * 0.6 * this.heat); this.heat *= this.n <= 300 ? 0.988 : 0.98; } }
    size() { let far = 0; for (let at = 0; at < 3 * this.n; at += 3) far = Math.max(far, Math.hypot(this.place[at], this.place[at + 1], this.place[at + 2])); return far; }
  }

  class Player {
    constructor(canvas, ticked) {
      Object.assign(this, { canvas, ticked, frames: [], at: -1, time: 0, resting: 0, playing: true, turn: 0.6, tilt: 0.42, near: 1, held: null, visible: true, links: new Map(), scale: 0, colour: PLAIN, wanted: PLAIN, last: 0, drawnFor: '' });
      canvas.addEventListener('pointerdown', (event) => { this.held = { x: event.clientX, y: event.clientY }; canvas.setPointerCapture(event.pointerId); });
      canvas.addEventListener('pointermove', (event) => { if (!this.held) return; this.turned(event.clientX - this.held.x, event.clientY - this.held.y); this.held = { x: event.clientX, y: event.clientY }; });
      for (const kind of ['pointerup', 'pointercancel']) canvas.addEventListener(kind, () => { this.held = null; });
      canvas.addEventListener('wheel', (event) => { if (!event.ctrlKey) return; event.preventDefault(); this.near = between(this.near * Math.exp(-event.deltaY * 0.004), 0.4, 8); this.stale = true; }, { passive: false });
      if (window.IntersectionObserver) new IntersectionObserver((seen) => { this.visible = seen[seen.length - 1].isIntersecting; }).observe(canvas);
      const next = (now) => { if (!canvas.isConnected) return; requestAnimationFrame(next); if (this.visible && !document.hidden) this.frame(now); };
      requestAnimationFrame(next);
    }
    turned(dx, dy) { this.turn += dx * 0.01; this.tilt = between(this.tilt + dy * 0.01, -1.55, 1.55); this.stale = true; }
    get end() { return this.frames.length - 1; }
    get seconds() { return between(this.frames.length / 18, 7, 17); }
    get share() { return this.end > 0 ? between(this.at < 0 ? 0 : this.at >= this.end ? 1 : this.time / this.seconds, 0, 1) : 1; }

    show(run, frames, whole, n, degree) {
      const same = this.run === run && this.n === n && this.frames.length > 0, stood = same ? this.frames[Math.max(0, this.at)] : null, ended = same && this.at === this.end;
      Object.assign(this, { run, n, degree, frames, whole });
      const sign = `${n}/${frames[this.end].sweeps}/${this.whole.size}`;
      if (this.sign !== sign || !same) { this.goal = new Laid(n, this.whole, same ? this.goal : null); this.sign = sign; }
      if (!same) { Object.assign(this, { place: new Float32Array(3 * n), force: new Float32Array(3 * n), X: new Float32Array(n), Y: new Float32Array(n), Z: new Float32Array(n), scale: 0 }); this.again(); if (calm() || frames.length < 3) this.stands(); return; }
      if (calm() || frames.length < 3) { this.stands(); return; }
      if (this.at < 0) return;
      let to = this.at;
      if (frames[to] !== stood) {
        to = Math.max(0, frames.findLastIndex((frame) => frame.sweeps <= stood.sweeps));
        const held = linksAfter(frames, to + 1); for (const link of this.links.keys()) if (!held.has(link)) this.links.delete(link); for (const link of held.keys()) if (!this.links.has(link)) this.links.set(link, performance.now());
      }
      Object.assign(this, { at: to, time: to / Math.max(1, this.end) * this.seconds, resting: ended && to === this.end ? this.resting : 0, changed: true });
    }
    stands() { this.jump(this.end); this.goal.step(this.n <= ALL_PAIRS ? 400 : 60); this.place.set(this.goal.place); this.time = this.seconds; this.scale = 0; }
    again() {
      Object.assign(this, { at: -1, time: 0, resting: 0, changed: true }); this.links.clear();
      const r = Math.max(0.6, this.goal.size() * 0.9);
      for (let at = 0; at < 3 * this.n; at += 3) { const up = Math.random() * 2 - 1, round = Math.random() * 6.283, d = r * Math.cbrt(Math.random()), flat = Math.sqrt(1 - up * up); this.place[at] = d * flat * Math.cos(round); this.place[at + 1] = d * up; this.place[at + 2] = d * flat * Math.sin(round); }
    }
    jump(to) {
      const now = performance.now();
      for (; this.at < to; this.at += 1) applied(this.frames[this.at + 1], this.links, now);
      for (; this.at > to; this.at -= 1) applied(this.frames[this.at], this.links, 0, true);
      this.changed = true;
    }
    seek(share) { this.time = between(share, 0, 1) * this.seconds; this.resting = 0; this.jump(Math.round(this.time / this.seconds * this.end)); }

    frame(now) {
      const gone = this.gone = Math.min(0.1, (now - (this.last || now)) / 1000); this.last = now;
      if (!this.frames.length) return;
      if (calm()) { const size = `${this.canvas.clientWidth}/${this.sign}/${this.at}`; if (this.changed) this.looked(); if (this.changedSize !== size || this.stale) { this.changedSize = size; this.stale = false; this.colour = this.wanted; this.draw(now); this.ticked(this); } return; }
      if (this.playing && this.end > 1) {
        if (this.at < this.end) { this.time += gone; this.jump(Math.max(this.at, Math.min(this.end, Math.floor(this.time / this.seconds * this.end)))); }
        else if ((this.resting += gone) > REST_SECONDS) { this.again(); this.scale = 0; }
      }
      if (this.changed) this.looked();
      this.moved(); if (!this.held) this.turn += 0.28 * gone;
      this.draw(now); this.ticked(this);
    }
    looked() {
      const { n, links } = this, near = Array.from({ length: n }, () => []), faces = []; let end = 0, there = 0;
      if (!this.ends || this.ends.length < 2 * links.size) this.ends = new Uint16Array(2 * links.size + 512);
      for (const link of links.keys()) { const a = Math.floor(link / WIDE), b = link % WIDE; this.ends[end] = a; this.ends[end + 1] = b; end += 2; near[a].push(b); near[b].push(a); if (this.whole.has(link)) there += 1; }
      if (n <= FACES_TO) near.forEach((own, a) => {
        if (own.length > 12) return;
        for (let p = 0; p < own.length; p += 1) for (let q = 0; q < own.length; q += 1) { const b = own[p], d = own[q]; if (b >= d || near[b].includes(d)) continue; for (const c of near[b]) if (c > a && near[c].includes(d) && !own.includes(c)) faces.push(a, b, c, d); }
      });
      const told = this.frames[Math.max(0, this.at)], named = told.name !== OPEN;
      Object.assign(this, { changed: false, count: end, there: this.whole.size ? there / Math.max(this.whole.size, links.size) : 0, off: near.map((own) => this.degree != null && own.length !== this.degree), faces, told, wanted: named ? mixed(PLAIN, colourOf(told.name), 0.35 + 0.65 * Math.min(1, told.right * 1.1)) : PLAIN });
    }
    moved() {
      const { n, goal, place } = this, few = n <= 120, ended = this.at === this.end, pull = ended ? 0.09 : 0.1 * this.there ** 3;
      goal.step(few ? 12 : n <= ALL_PAIRS ? 4 : 2);
      for (let beats = between(Math.round(60 * this.gone), 1, n <= ALL_PAIRS ? 4 : 2); beats > 0; beats -= 1) {
        for (let times = few ? 3 : n <= ALL_PAIRS ? 2 : 1; times > 0; times -= 1) pushed(place, this.force, n, this.ends, this.count, goal.rest, this.count ? 0.012 : 0.02, goal.rest * (ended ? 0.12 : 0.3));
        if (pull > 1e-4) for (let at = 0; at < 3 * n; at += 1) place[at] += pull * (goal.place[at] - place[at]);
        this.colour = mixed(this.colour, this.wanted, 0.08);
      }
      centred(place, n);
    }
    draw(now) {
      const { canvas, n, place, X, Y, Z, faces } = this, dense = Math.min(2, devicePixelRatio || 1), w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
      if (canvas.width !== Math.round(w * dense) || canvas.height !== Math.round(h * dense)) { canvas.width = Math.round(w * dense); canvas.height = Math.round(h * dense); }
      const ctx = canvas.getContext('2d'); ctx.setTransform(dense, 0, 0, dense, 0, 0); ctx.clearRect(0, 0, w, h);
      const reach = Float32Array.from({ length: n }, (_v, at) => Math.hypot(place[3 * at], place[3 * at + 1], place[3 * at + 2])).sort(), far = reach[Math.floor((this.there > 0.9 ? 1 : 0.985) * (n - 1))] * 1.04 + 1e-6, wanted = 0.47 * Math.min(w, h) / far;
      this.scale = this.scale ? this.scale + (1 - (wanted < this.scale ? 1e-4 : 0.025) ** this.gone) * (wanted - this.scale) : wanted;
      const s = this.scale * this.near, ca = Math.cos(this.turn), sa = Math.sin(this.turn), cb = Math.cos(this.tilt), sb = Math.sin(this.tilt);
      for (let at = 0; at < n; at += 1) { const x = place[3 * at], y = place[3 * at + 1], z = place[3 * at + 2], u = x * ca + z * sa, v = z * ca - x * sa, depth = (y * sb + v * cb) / far, wide = s * (1 + 0.16 * depth); X[at] = w / 2 + u * wide; Y[at] = h / 2 + (y * cb - v * sb) * wide; Z[at] = depth; }
      this._faces(ctx, faces, s); this._links(ctx, now, Math.min(w, h) < 330 ? 0.8 : 1); this._nodes(ctx, Math.min(w, h) < 330 ? 0.72 : 1); ctx.globalAlpha = 1;
    }
    _faces(ctx, faces, s) {
      if (!faces || !faces.length) return;
      const { X, Y, Z } = this, order = [], whole = (s * this.goal.rest) ** 2 * 1.1 + 1e-6, shades = Array.from({ length: 10 }, (_v, at) => css(mixed(BACK, this.colour, 0.18 + 0.075 * at)));
      for (let at = 0; at < faces.length; at += 4) order.push([Z[faces[at]] + Z[faces[at + 1]] + Z[faces[at + 2]] + Z[faces[at + 3]], at]);
      order.sort((one, two) => one[0] - two[0]); ctx.globalAlpha = 0.34;
      for (const [depth, at] of order) {
        const a = faces[at], b = faces[at + 1], c = faces[at + 2], d = faces[at + 3], area = Math.abs((X[c] - X[a]) * (Y[d] - Y[b]) - (Y[c] - Y[a]) * (X[d] - X[b])) / 2;
        ctx.fillStyle = shades[between(Math.floor(Math.min(1, area / whole) * 6 + (depth / 4 + 1) * 1.9), 0, 9)];
        ctx.beginPath(); ctx.moveTo(X[a], Y[a]); ctx.lineTo(X[b], Y[b]); ctx.lineTo(X[c], Y[c]); ctx.lineTo(X[d], Y[d]); ctx.fill();
      }
    }
    _links(ctx, now, small) {
      const { X, Y, Z, ends } = this, lots = [[], [], [], [], []], fresh = [], wide = (this.n > 1100 ? 0.55 : this.n > 300 ? 0.85 : 1.45) * small; let end = 0;
      for (const born of this.links.values()) { const a = ends[end], b = ends[end + 1]; end += 2; (born && now - born < FRESH_MS ? fresh : lots[between(Math.floor(((Z[a] + Z[b]) / 2 + 1) / 2 * 5), 0, 4)]).push(a, b); }
      const drawn = (lot, alpha) => { ctx.globalAlpha = alpha; ctx.beginPath(); for (let at = 0; at < lot.length; at += 2) { ctx.moveTo(X[lot[at]], Y[lot[at]]); ctx.lineTo(X[lot[at + 1]], Y[lot[at + 1]]); } ctx.stroke(); };
      ctx.lineWidth = wide; ctx.strokeStyle = css(this.colour); lots.forEach((lot, at) => drawn(lot, 0.2 + 0.8 * (at / 4) ** 1.2));
      ctx.lineWidth = 1.25 * wide; ctx.strokeStyle = css(mixed(this.colour, INK, 0.6)); drawn(fresh, 0.85);
    }
    _nodes(ctx, small) {
      const { X, Y, Z, n } = this, loud = this.told && this.told.right > 0.4, r = (n > 1100 ? 0.8 : n > 300 ? 1.2 : 2.1) * small;
      for (const wrong of [false, true]) {
        ctx.fillStyle = css(wrong && loud ? WRONG : INK);
        for (let at = 0; at < n; at += 1) if (this.off[at] === wrong) { ctx.globalAlpha = between((0.35 + 0.65 * (Z[at] + 1) / 2) * (wrong && !loud ? 0.55 : 1), 0, 1); ctx.beginPath(); ctx.arc(X[at], Y[at], wrong && loud ? 1.6 * r : r, 0, 6.3); ctx.fill(); }
      }
    }
  }

  const short = (v) => v >= 1e9 ? `${+(v / 1e9).toPrecision(3)}G` : v >= 1e6 ? `${+(v / 1e6).toPrecision(3)}M` : v >= 1e3 ? `${+(v / 1e3).toPrecision(3)}k` : String(+(+v).toPrecision(2));
  const swept = (v) => v < 10 ? v.toFixed(1) : Math.floor(v).toLocaleString('en-US');

  class View {
    constructor(host, { lowest = null } = {}) {
      host.innerHTML = '<div class="motion-stage"><canvas role="img" aria-label="how the graph of this run came to be, turning: drag to turn it yourself"></canvas><div class="motion-now"></div></div><div class="motion-ways"><button type="button" class="motion-play"></button><svg class="motion-line" role="slider" tabindex="0" aria-label="the moment that is shown: press or drag to go to another"></svg></div><p class="motion-said"></p>';
      Object.assign(this, { host, lowest, reel: null, made: [], links: new Map(), graph: null, shown: '', rows: '', readAt: 0, line: host.querySelector('.motion-line'), now: host.querySelector('.motion-now'), said: host.querySelector('.motion-said'), press: host.querySelector('.motion-play') });
      this.player = new Player(host.querySelector('canvas'), () => this.tick());
      this.press.onclick = () => this.plays(!this.player.playing);
      this.plays(true); this.dragged();
      new ResizeObserver(() => { if (this.frames) this.lined(); }).observe(this.line);
    }
    plays(on) { this.player.playing = on; this.press.textContent = on ? '\u275a\u275a' : '\u25b6'; this.press.title = on ? 'hold it here' : 'let it run'; this.press.setAttribute('aria-label', this.press.title); }
    dragged() {
      let held = false;
      const to = (event) => { const box = this.line.getBoundingClientRect(); this.plays(false); this.player.seek((event.clientX - box.left - 8) / Math.max(1, box.width - 16)); };
      this.line.addEventListener('pointerdown', (event) => { held = true; this.line.setPointerCapture(event.pointerId); to(event); });
      this.line.addEventListener('pointermove', (event) => { if (held) to(event); });
      for (const kind of ['pointerup', 'pointercancel']) this.line.addEventListener(kind, () => { held = false; });
      this.line.addEventListener('keydown', (event) => { const by = { ArrowLeft: -0.02, ArrowRight: 0.02 }[event.key]; if (!by) return; event.preventDefault(); this.plays(false); this.player.seek(this.player.share + by); });
    }
    complete(over) { const f = this.found; return !!f && (f.state === 'whole' || f.state === 'refused') && (over ? !!f.ended : !!this.graph && Math.abs(f.goal - this.graph.sweeps) < 1e-6); }
    get held() { return { reel: this.reel, count: this.made.length }; }
    way(found) {
      if (found.reel && found.reel !== this.reel) Object.assign(this, { reel: found.reel, made: [], links: new Map() });
      if (found.state === 'refused') Object.assign(this, { made: [], links: new Map() });
      else if (found.count && found.from === this.made.length) for (const frame of framesOf(unpacked(found.frames))) { this.made.push(frame); applied(frame, this.links, 0); }
      this.found = found; this.drawn();
    }
    saved(graph) { this.graph = graph && graph.edges ? graph : null; this.drawn(); }
    drawn() {
      const { graph, made } = this, sign = `${this.reel}/${made.length}/${graph ? graph.drawn : ''}`; if (this.shown === sign || (!made.length && !graph)) { this.told(); return; }
      this.shown = sign;
      const before = graph ? made.filter((frame) => frame.sweeps < graph.sweeps - 1e-9) : made, links = before.length === made.length ? this.links : linksAfter(before), whole = graph ? linksOf(graph) : new Map(links);
      this.frames = graph ? [...before, lastFrame(links, whole, graph)] : before;
      this.player.show(made.length ? this.reel : 'saved', this.frames, whole, this.n, this.degree); this.lined(); this.told();
    }
    of(n, degree) { this.n = n; this.degree = degree; return this; }
    told() {
      const f = this.found || {}, last = this.made.length ? this.made[this.made.length - 1].sweeps : 0, goal = this.graph ? this.graph.sweeps : f.goal || 0, words = f.state === 'refused' ? `Only its last graph is shown: ${f.why}.` : f.state === 'waits' ? 'Its way here is filled in once two others are done.' : f.state !== 'making' || goal <= last * 1.12 ? ''
        : !last ? 'Its way here is being filled in, from its first move on.' : `Filled in up to sweep ${swept(last)} of ${swept(goal)}${this.graph ? ': from there it jumps to the last graph, for now' : ' so far'}.`;
      if (this.said.textContent !== words) this.said.textContent = words;
    }
    lined() {
      const { frames, line } = this, wide = Math.max(200, line.clientWidth), end = Math.max(1, frames.length - 1), x = (at) => 8 + (wide - 16) * at / end, out = [];
      for (let at = 0, from = 0; at < frames.length; at += 1) if (at + 1 === frames.length || frames[at + 1].name !== frames[from].name) { out.push(`<rect x="${x(from).toFixed(1)}" y="7" width="${Math.max(2, x(Math.min(end, at + 1)) - x(from)).toFixed(1)}" height="7" fill="${css(colourOf(frames[from].name))}"><title>from sweep ${swept(frames[from].sweeps)}: ${frames[from].name}</title></rect>`); from = at + 1; }
      for (let power = 0, before = -99; power < 16; power += 1) { const at = frames.findIndex((frame) => frame.sweeps >= 10 ** power); if (at < 0) break; if (x(at) - before > 44 && x(at) < wide - 12) { before = x(at); out.push(`<text x="${x(at).toFixed(1)}" y="28" text-anchor="middle">${short(10 ** power)}</text>`); } }
      line.setAttribute('viewBox', `0 0 ${wide} 32`); line.innerHTML = `${out.join('')}<g class="motion-at"><path d="M0 2V19"/><circle r="5" cy="10.5"/></g>`; this.mark = line.querySelector('.motion-at'); this.wide = wide;
    }
    tick() {
      const { player } = this, now = performance.now(), told = player.told; if (!told || !this.mark) return;
      this.mark.setAttribute('transform', `translate(${(8 + (this.wide - 16) * player.share).toFixed(1)} 0)`);
      if (now - this.readAt < 90 && !calm()) return; this.readAt = now;
      const above = this.lowest == null ? null : Math.max(0, told.energy - this.lowest), rows = [`<b>sweep ${swept(told.sweeps)}</b>`, above == null ? `energy a node ${told.energy.toFixed(3)}` : above < 5e-7 ? 'at the lowest energy' : `${above.toFixed(above < 0.1 ? 4 : 2)} a node above the lowest`];
      if (this.degree != null) rows.push(`<i style="background:${css(colourOf(told.name))}"></i>${told.name}${told.name === OPEN ? '' : `, ${Math.floor(100 * told.right)}% right`}`);
      const html = rows.map((row) => `<span>${row}</span>`).join(''); if (this.rows !== html) { this.rows = html; this.now.innerHTML = html; }
      this.line.setAttribute('aria-valuenow', Math.round(100 * player.share)); this.line.setAttribute('aria-valuetext', `sweep ${swept(told.sweeps)}`);
    }
  }
  window.GSD_MOTION = { View, framesOf, unpacked, linksAfter, kindOf };
})();
