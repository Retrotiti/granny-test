// House logic without any graphics: walls, floors, doors, sight lines, path finding, sound distance.
export class World {
  constructor(plan, more = []) {
    this.P = plan; const T = plan.T; this.boxes = []; this.doors = []; const R = plan.rect; this.floors = {}; 
    for (const z in R) this.floors[z] = R[z][4];
    const add = (x0, x1, y0, y1, z0, z1, o = {}) => { const b = { x0, x1, y0, y1, z0, z1, ...o }; this.boxes.push(b); return b; };
    // walls with their openings
    const walls = {}; const wall = (ax, c, a0, a1, y0, y1) => { const k = ax + c + '|' + y0 + '|' + a0 + '|' + a1; if (walls[k]) return; walls[k] = 1; const ops = [];
      for (const d of plan.doors) if (d[1] === ax && Math.abs(d[2] - c) < .01 && Math.abs(d[4] - y0) < .01) ops.push([d[3] - plan.DW / 2, d[3] + plan.DW / 2, y0 + plan.DH]);
      if (ax === 'z' && c === plan.front.z && y0 === 0) ops.push([plan.front.x - plan.front.w / 2, plan.front.x + plan.front.w / 2, 2.12]); if (ax === 'z' && c === plan.gdoor.z && y0 < -1) ops.push([plan.gdoor.x - plan.gdoor.w / 2, plan.gdoor.x + plan.gdoor.w / 2, y0 + 2.2]);
      const inr = ops.filter(o => o[0] > a0 - .01 && o[1] < a1 + .01).sort((p, q) => p[0] - q[0]); let p = a0; const put = (u, v, l, h) => { if (v - u > .01 && h - l > .01) ax === 'x' ? add(c - T, c + T, l, h, u, v, { wall: 1 }) : add(u, v, l, h, c - T, c + T, { wall: 1 }); };
      for (const o of inr) { put(p, o[0], y0, y1); put(o[0], o[1], o[2], y1); p = o[1]; } put(p, a1, y0, y1); };
    for (const z in R) { const [x0, x1, z0, z1, y0, y1] = R[z]; const Y1 = y0 === 3 ? 5.6 : y0 === 0 ? 3 : 0; /* up to the next floor, without a slit */ wall('x', x0, z0, z1, y0, Y1); wall('x', x1, z0, z1, y0, Y1); wall('z', z0, x0, x1, y0, Y1); wall('z', z1, x0, x1, y0, Y1); }
    // stairs: closed side in the hall, cellar stair walls, landing railing
    const S = plan.SX, SW = plan.SW; for (let i = 0; i < 9; i++) { const a = 6.6 - 4.2 * i / 9, b = 6.6 - 4.2 * (i + 1) / 9; const h = (6.6 - b) / 4.2 * 3; add(S - .04, S + .02, 0, Math.min(h + .95, 2.95), b, a, { rail: 1 }); add(S - .05, SW, -2.9, 0, b, a, { wall: 1 }); }
    add(0, SW, -2.9, -.35, 2.3, 2.4, { wall: 1 }); add(S, S + .08, 3, 3.98, 2.4, 5.55, { rail: 1 }); add(0, S + .08, 3, 3.98, 5.5, 5.58, { rail: 1 }); add(1.05, S + .02, 0, 2.95, 2.33, 2.47, { wall: 1 }); add(0, .07, 0, 2.06, 2.33, 2.47, { wall: 1 }); add(0, S, 2.06, 2.95, 2.33, 2.47, { wall: 1 });
    for (const e of plan.extra) add(e[1], e[2], e[3], e[4], e[5], e[6], e[7].includes('w') ? { wall: 1 } : { low: e[4] - e[3] < 1.15, prop: 'built', under: e[7].includes('u') });
    // furniture
    for (const c of plan.cols) { const n = c[7]; add(c[1] + .03, c[4] - .03, c[2], c[5], c[3] + .03, c[6] - .03, { prop: n, low: c[5] - c[2] < 1.15, under: n === 'dining_table' || n.includes('bed') || n === 'GothicBed_01' }); }
    plan.doors.forEach((d, i) => { const ax = d[1], c = d[2], a = d[3], y = d[4]; const w = plan.DW / 2; const o = { i, id: d[0], ax, c, a, y, za: d[5], zb: d[6], hinge: d[7], dir: d[8], ang: 0, target: 0, open: 0 }; o.x = ax === 'x' ? c : a; o.z = ax === 'x' ? a : c; o.box = ax === 'x' ? { x0: c - .05, x1: c + .05, y0: y, y1: y + plan.DH, z0: a - w, z1: a + w, door: o } : { x0: a - w, x1: a + w, y0: y, y1: y + plan.DH, z0: c - .05, z1: c + .05, door: o }; this.doors.push(o); });
    this.front = { x0: plan.front.x - .55, x1: plan.front.x + .55, y0: 0, y1: 2.15, z0: plan.front.z - .07, z1: plan.front.z + .07, wall: 1 }; this.boxes.push(this.front); add(plan.gdoor.x - 1.7, plan.gdoor.x + 1.7, -2.9, -.6, plan.gdoor.z - .1, plan.gdoor.z + .1, { wall: 1 });
    this.boxes.push(...more); this.hash(); this.buildNav();
  }
  // ---- things that are thrown or put down (the walls are the same as for the player, the furniture has its real height: plan.relief, made by tools/relief.py)
  relief() { const r = this.P.relief, b = typeof atob === 'function' ? Uint8Array.from(atob(r.d), c => c.charCodeAt(0)) : Buffer.from(r.d, 'base64'), H = new Uint16Array(r.nx * r.nz * 3); let n = 0; for (let i = 0; i < b.length; i += 3) { H.fill(b[i] | b[i + 1] << 8, n, n + b[i + 2]); n += b[i + 2]; } return this.rl = { ...r, H }; }
  onStairs(x, z) { return x < this.P.SX + .02 && z > 2.4 && z < 6.6; }
  // the room of a thing in the air, even close to the ceiling
  room(x, y, z) { return this.zone(x, this.onStairs(x, z) ? y : Math.min(y, (y < -.1 ? -2.9 : y < 2.9 ? 0 : 3) + 1.9), z); }
  // around a point: [height of what is under it, height of what is above it, 0 nothing stays there | 1 a thing can lie there | 2 a step of the stairs]
  gap(x, y, z) {
    const r = this.rl || this.relief(), l = y < -.1 ? 0 : y < 2.9 ? 1 : 2; if (this.onStairs(x, z)) { const i = Math.min(83, Math.floor((z - 2.4) / .05)), up = r.up[i]; if (y < up - .1) return [r.dn[i], up - .3, 2]; if (z < 5.5) return [up, 5.6, 2]; if (l < 2) return [up, 2.75, 2]; }
    const i = Math.floor(x / r.c), k = Math.floor(z / r.c), b = this.L[l], top = [-.25, 2.75, 5.6][l]; if (i < 0 || k < 0 || i >= r.nx || k >= r.nz) return [top, top, 0]; const v = r.H[(l * r.nz + k) * r.nx + i], h = (v & 0x7fff) / 1000; return [b + h, top, v & 0x8000 || h > 1.35 ? 0 : 1];
  }
  // the walls, rails and shut doors that a ball would touch there
  touch(x, y, z, r) { const L = [], t = (b) => { if (x > b.x0 - r && x < b.x1 + r && y > b.y0 - r && y < b.y1 + r && z > b.z0 - r && z < b.z1 + r) L.push(b); }; for (const b of this.near(x, z)) if (!b.prop) t(b); for (const d of this.doors) if (d.open < .55) t(d.box); return L; }
  // moves a ball by very small steps, one axis after the other: a step that would enter something is not taken, so that it never goes through. Stops at the first shock and says which: 'wall' or 'top'
  move(p, v, dt, r = .06) {
    const n = Math.max(1, Math.ceil(Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)) * dt / .045)), s = dt / n; let hit = '';
    for (let k = 0; k < n && !hit; k++) for (const a of ['x', 'z', 'y']) {
      if (!v[a]) continue; const o = p[a], was = this.touch(p.x, p.y, p.z, r), [f0, c0] = this.gap(p.x, p.y, p.z); p[a] += v[a] * s; let no = this.touch(p.x, p.y, p.z, r).some(b => !was.includes(b)); const [f, c] = a === 'y' ? [f0, c0] : this.gap(p.x, p.y, p.z);
      if (a !== 'y') no ||= (f > p.y - r + .06 && f > f0 + .01) || (p.y > c - .02 && p.y <= c0 - .02); else if (!no && v.y < 0 && p.y < f + r) { p.y = f + r; return 'top'; } else if (v.y > 0 && p.y > c - r) no = true;
      if (no) { p[a] = o; v[a] *= -.28; hit = a === 'y' && v.y > 0 ? 'edge' : 'wall'; }
    } return hit;
  }
  // does the eye at c see a thing lying there? (it may lie inside the box of a low piece of furniture: the last half metre does not count in the same room)
  sees(cx, cy, cz, zone, x, y, z) { const dx = x - cx, dy = y - cy, dz = z - cz, k = this.zone(x, y + .2, z) === zone ? Math.max(.05, 1 - .5 / Math.hypot(dx, dy, dz)) : .9; return this.los(cx, cy, cz, cx + dx * k, cy + dy * k, cz + dz * k); }
  // the places around where one can walk, in sight, the closest first
  around(x, y, z) { const l = y < -.1 ? 0 : y < 2.9 ? 1 : 2, M = this.NX * this.NZ, out = []; for (let n = l * M; n < (l + 1) * M; n++) if (this.free[n]) { const a = this.pos[n * 3], c = this.pos[n * 3 + 2], d = Math.hypot(a - x, c - z); if (d < 2.5) out.push([a, c, d]); } return out.sort((a, b) => a[2] - b[2]).filter(q => this.los(x, y + 1.4, z, q[0], y + .6, q[1])); }
  // can the player easily pick it up? (from several places, not only squeezed in a corner)
  reach(x, y, z) {
    const C = this.C, l = y < -.1 ? 0 : y < 2.9 ? 1 : 2, M = this.NX * this.NZ, I = Math.floor(x / C), K = Math.floor(z / C), ok = (n) => { if (!this.free[n]) return false; const a = this.pos[n * 3], b = this.pos[n * 3 + 1] + 1.5, c = this.pos[n * 3 + 2], d = Math.hypot(a - x, c - z); return d < 1.4 && Math.hypot(d, b - y) < 1.95 && this.sees(a, b, c, this.zone(a, b - 1, c), x, y + .08, z); };
    let m = 0; for (let q = 0; q < 8; q++) for (let i = I - q; i <= I + q; i++) for (let k = K - q; k <= K + q; k += Math.abs(i - I) === q ? 1 : 2 * q || 1) if (i >= 0 && k >= 0 && i < this.NX && k < this.NZ && ok(l * M + k * this.NX + i) && ++m > 5) return true; for (let n = this.N0; n < this.N0 + 64; n++) if (ok(n) && (m += 3) > 5) return true; return false;
  }
  hash() { this.grid = new Map(); const C = 1; this.boxes.forEach((b, i) => { for (let x = Math.floor(b.x0 - .5); x <= Math.floor(b.x1 + .5); x++) for (let z = Math.floor(b.z0 - .5); z <= Math.floor(b.z1 + .5); z++) { const k = x * 100 + z; if (!this.grid.has(k)) this.grid.set(k, []); this.grid.get(k).push(b); } }); }
  near(x, z) { return this.grid.get(Math.floor(x) * 100 + Math.floor(z)) || []; }
  // height of the floor under a point, given the current height
  floor(x, z, y) {
    const S = this.P.SX; let best = null; const t = (h) => { if (h <= y + .5 && (best === null || h > best)) best = h; };
    if (x < S + .02 && z <= 6.6 && z >= 2.4) { t((6.6 - z) / 4.2 * 3); t(-(z - 2.4) / 4.2 * 2.9); if (z > 5.5) t(3); } else { t(0); t(3); t(-2.9); }
    return best === null ? -2.9 : best;
  }
  // which room is this? by floor first, then the rectangle (or the closest one, for a point inside a wall)
  zone(x, y, z) {
    const S = this.P.SX; if (x < S && z > 2.4 && z < 6.6) return y < -.02 ? 6 : y > 2.0 ? 1 : 3; const L = this.byFloor ??= [-2.9, 0, 3].map(h => Object.entries(this.P.rect).filter(r => r[1][4] === h).map(([k, r]) => [+k, r])); let best = -1, bd = 1e9;
    for (const [k, r] of L[y < -.35 ? 0 : y > 2.0 ? 2 : 1]) { const d = Math.max(r[0] - x, x - r[1], r[2] - z, z - r[3]); if (d <= 0) return k; if (d < bd) { bd = d; best = k; } } return best;
  }
  // push a round body out of walls and furniture
  collide(p, r, h, opt = {}) {
    for (let it = 0; it < 3; it++) { let hit = false; const L = this.near(p.x, p.z); const t = (b) => { if (b.y1 < p.y + .28 || b.y0 > p.y + h) return; const cx = Math.max(b.x0, Math.min(p.x, b.x1)), cz = Math.max(b.z0, Math.min(p.z, b.z1)); let dx = p.x - cx, dz = p.z - cz; const d2 = dx * dx + dz * dz; if (d2 >= r * r) return; hit = true;
      if (d2 > 1e-9) { const d = Math.sqrt(d2); p.x = cx + dx / d * r; p.z = cz + dz / d * r; } else { const l = p.x - b.x0, rr = b.x1 - p.x, f = p.z - b.z0, n = b.z1 - p.z, m = Math.min(l, rr, f, n); if (m === l) p.x = b.x0 - r; else if (m === rr) p.x = b.x1 + r; else if (m === f) p.z = b.z0 - r; else p.z = b.z1 + r; } };
      for (const b of L) t(b); if (!opt.noDoors) for (const d of this.doors) if (d.open < .55 && Math.abs(d.y - p.y) < 1.5) t(d.box); if (!hit) break; }
  }
  seg(b, ax, ay, az, dx, dy, dz) { let t0 = 0, t1 = 1; for (const [o, d, l, h] of [[ax, dx, b.x0, b.x1], [ay, dy, b.y0, b.y1], [az, dz, b.z0, b.z1]]) { if (Math.abs(d) < 1e-9) { if (o < l || o > h) return false; } else { let a = (l - o) / d, c = (h - o) / d; if (a > c) [a, c] = [c, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, c); if (t0 > t1) return false; } } return true; }
  // is there a clear line between two points?
  los(ax, ay, az, bx, by, bz, ign) {
    const dx = bx - ax, dy = by - ay, dz = bz - az; if (ay * by < 0 || (ay > 2.9) !== (by > 2.9)) { // through a floor: only by the stairs
      const pl = (ay > 2.9) !== (by > 2.9) ? 2.9 : -.1; const t = (pl - ay) / dy; if (t > 0 && t < 1) { const x = ax + dx * t, z = az + dz * t; if (!(x < this.P.SX && z > 2.4 && z < (pl > 1 ? 5.5 : 6.6))) return false; } }
    for (const b of this.boxes) if (b !== ign && !b.rail && !(b.low && b.prop && Math.min(ay, by) > b.y1) && this.seg(b, ax, ay, az, dx, dy, dz)) return false;
    for (const d of this.doors) if (d.open < .3 && this.seg(d.box, ax, ay, az, dx, dy, dz)) return false; return true;
  }
  buildNav() {
    const C = this.C = .2, NX = this.NX = Math.round(Math.max(...Object.values(this.P.rect).map(r => r[1])) / C), NZ = this.NZ = Math.round(Math.max(...Object.values(this.P.rect).map(r => r[3])) / C); this.L = [-2.9, 0, 3]; const N = NX * NZ * 3; this.free = new Uint8Array(N + 64); this.pos = new Float32Array((N + 64) * 3); this.links = new Map(); this.cost = new Float32Array(N + 64).fill(1); this.doorAt = new Map();
    // a cell whose middle is a little too close to something is moved aside, by half a cell at most: this is how she gets through every gap the player gets through
    const S = this.P.SX, hit = (x, y, z, r) => { for (const b of this.near(x, z)) { if (b.y1 < y + .28 || b.y0 > y + 1.58) continue; const cx = Math.max(b.x0, Math.min(x, b.x1)), cz = Math.max(b.z0, Math.min(z, b.z1)), d = Math.hypot(x - cx, z - cz); if (d < r - 1e-4) return [x - cx, z - cz, d]; } return null; };
    const fit = (x, y, z) => { const p = [x, z]; for (let k = 0; k < 6; k++) { const h = hit(p[0], y, p[1], .232); if (!h) return p; if (h[2] < 1e-4) return null; const s = (.234 - h[2]) / h[2]; p[0] += h[0] * s; p[1] += h[1] * s; if (Math.abs(p[0] - x) > .1 || Math.abs(p[1] - z) > .1) return null; } return null; };
    for (let l = 0; l < 3; l++) for (let i = 0; i < NX; i++) for (let k = 0; k < NZ; k++) { const n = l * NX * NZ + k * NX + i, x = (i + .5) * C, z = (k + .5) * C, y = this.L[l]; this.pos.set([x, y, z], n * 3); let ok = fit(x, y, z); if (x < S + .15 && z > 2.25 && z < 6.7 && !(l === 2 && z > 5.7)) ok = null; this.free[n] = ok ? 1 : 0; if (ok) { this.pos[n * 3] = ok[0]; this.pos[n * 3 + 2] = ok[1]; if (hit(x, y, z, .27)) this.cost[n] = 2.6; else if (hit(x, y, z, .42)) this.cost[n] = 1.8; } }
    this.N0 = N; let id = N; const chain = (pts) => { let prev = -1; for (const p of pts) { this.pos.set(p, id * 3); this.free[id] = 1; if (prev >= 0) this.link(prev, id); prev = id++; } return [id - pts.length, id - 1]; };
    const x = .56, up = [], dn = []; for (let z = 6.9; z >= 2.1; z -= .3) up.push([x, Math.max(0, Math.min(3, (6.6 - z) / 4.2 * 3)), z]); for (let z = 2.1; z <= 6.95; z += .3) dn.push([x, -Math.max(0, Math.min(2.9, (z - 2.4) / 4.2 * 2.9)), z]);
    const a = chain(up), b = chain(dn); for (const e of [...a, ...b]) { const [px, py, pz] = this.pos.slice(e * 3, e * 3 + 3); let c = 0; for (let n = 0; n < N; n++) if (this.free[n] && Math.abs(this.pos[n * 3 + 1] - py) < .05 && Math.hypot(this.pos[n * 3] - px, this.pos[n * 3 + 2] - pz) < .42) { this.link(e, n); c++; } if (!c) console.warn('stairs not connected', px, py, pz); }
    { const ok = new Uint8Array(id), Q = [a[0]], M = NX * NZ; ok[a[0]] = 1; while (Q.length) { const n = Q.pop(), t = (m) => { if (this.free[m] && !ok[m]) { ok[m] = 1; Q.push(m); } }; if (n < N) { const i = n % NX, k = Math.floor((n % M) / NX); if (i) t(n - 1); if (i < NX - 1) t(n + 1); if (k) t(n - NX); if (k < NZ - 1) t(n + NX); } for (const m of this.links.get(n) || []) t(m); } for (let n = 0; n < N; n++) if (!ok[n]) this.free[n] = 0; }
    this.solid = this.boxes.filter(b => b.wall || b.rail);
    for (const d of this.doors) { const n = this.nearest(d.x, d.y, d.z, true); if (n >= 0) this.doorAt.set(n, d); }
    this.g = new Float32Array(id); this.from = new Int32Array(id); this.mark = new Uint32Array(id); this.tick = 0; this.count = id;
  }
  link(a, b) { for (const [p, q] of [[a, b], [b, a]]) { if (!this.links.has(p)) this.links.set(p, []); this.links.get(p).push(q); } }
  nearest(x, y, z) { let best = -1, bd = 9; for (let n = this.N0; n < this.N0 + 64; n++) if (this.free[n]) { const d = Math.hypot(this.pos[n * 3] - x, (this.pos[n * 3 + 1] - y) * 2, this.pos[n * 3 + 2] - z); if (d < bd) { bd = d; best = n; } } if (bd < .3 && y > -2.8 && Math.abs(y) > .1 && y < 2.9) return best;
    // the closest place on the same side of the walls
    const l = y < -1.5 ? 0 : y < 1.5 ? 1 : 2, I = Math.floor(x / this.C), K = Math.floor(z / this.C), h = this.L[l] + .9; let back = -1; for (let r = 0; r < 12; r++) { const c = []; for (let i = I - r; i <= I + r; i++) for (let k = K - r; k <= K + r; k++) { if (Math.max(Math.abs(i - I), Math.abs(k - K)) !== r || i < 0 || k < 0 || i >= this.NX || k >= this.NZ) continue; const n = l * this.NX * this.NZ + k * this.NX + i; if (this.free[n]) c.push([Math.hypot(this.pos[n * 3] - x, this.pos[n * 3 + 2] - z), n]); } c.sort((a, b) => a[0] - b[0]);
      for (const [d, n] of c) { if (back < 0) back = n; const X = this.pos[n * 3] - x, Z = this.pos[n * 3 + 2] - z; if (r > 0 && this.solid && this.solid.some(b => b.y0 < h && b.y1 > h && this.seg(b, x, h, z, X, 0, Z) && !(x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1))) continue; return bd < d * .6 ? best : n; } } return bd < 9 ? best : back; }
  // A*: returns points or null; also gives path length
  path(ax, ay, az, bx, by, bz) {
    const s = this.nearest(ax, ay, az), e = this.nearest(bx, by, bz); if (s < 0 || e < 0) return null; const T = ++this.tick, g = this.g, P = this.pos, H = []; const h = (n) => Math.hypot(P[n * 3] - P[e * 3], P[n * 3 + 2] - P[e * 3 + 2]) + Math.abs(P[n * 3 + 1] - P[e * 3 + 1]) * 1.2;
    const push = (n, f) => { let i = H.length; H.push([f, n]); while (i) { const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } }, pop = () => { const r = H[0], l = H.pop(); if (H.length) { H[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[i][0] <= H[c][0]) break; [H[c], H[i]] = [H[i], H[c]]; i = c; } } return r; };
    g[s] = 0; this.mark[s] = T; this.from[s] = -1; push(s, h(s)); const done = new Set(); const N = this.NX, M = N * this.NZ;
    while (H.length) { const [, n] = pop(); if (n === e) break; if (done.has(n)) continue; done.add(n); const go = (m, c) => { if (!this.free[m] || done.has(m)) return; const v = g[n] + c * this.cost[m]; if (this.mark[m] !== T || v < g[m]) { this.mark[m] = T; g[m] = v; this.from[m] = n; push(m, v + h(m)); } };
      if (n < this.N0) { const i = n % N, k = Math.floor((n % M) / N); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if (!a && !b) continue; const x = i + a, z = k + b; if (x < 0 || z < 0 || x >= N || z >= this.NZ) continue; const m = n + a + b * N; if (a && b && (!this.free[n + a] || !this.free[n + b * N])) continue; go(m, a && b ? .283 : .2); } } const l = this.links.get(n); if (l) for (const m of l) go(m, Math.hypot(P[m * 3] - P[n * 3], P[m * 3 + 1] - P[n * 3 + 1], P[m * 3 + 2] - P[n * 3 + 2])); }
    if (this.mark[e] !== T) return null; const out = []; for (let n = e; n >= 0; n = this.from[n]) out.push({ x: P[n * 3], y: P[n * 3 + 1], z: P[n * 3 + 2] }); out.reverse(); out.len = g[e]; return this.smooth(out);
  }
  walk(a, b) { if (Math.abs(a.y - b.y) > .02) return false; const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(d / .1); const l = a.y < -1.5 ? 0 : a.y < 1.5 ? 1 : 2; for (let i = 0; i <= n; i++) { const x = a.x + (b.x - a.x) * i / n, z = a.z + (b.z - a.z) * i / n; const c = l * this.NX * this.NZ + Math.floor(z / this.C) * this.NX + Math.floor(x / this.C); if (!this.free[c] || this.cost[c] > 1.5) return false; } return true; }
  smooth(p) { const o = [p[0]]; let i = 0; while (i < p.length - 1) { let j = Math.min(p.length - 1, i + 24); while (j > i + 1 && !this.walk(p[i], p[j])) j--; o.push(p[j]); i = j; } o.len = p.len; return o; }
  // how far a sound really travels (around walls), closed doors muffle it
  hear(ax, ay, az, bx, by, bz) { const d = Math.hypot(ax - bx, (ay - by) * 1.6, az - bz); if (d < 1.2) return d; const p = this.path(ax, ay, az, bx, by, bz); if (!p) return d * 2; let m = p.len; for (let i = 1; i < p.length; i++) for (const q of this.doors) if (q.open < .3 && Math.abs(q.y - p[i].y) < .5) { const a = p[i - 1], b = p[i]; const s = q.ax === 'x' ? [a.x - q.c, b.x - q.c, (a.z + b.z) / 2 - q.a] : [a.z - q.c, b.z - q.c, (a.x + b.x) / 2 - q.a]; if (s[0] * s[1] <= 0 && Math.abs(s[2]) < 1.6) m += 2.5; } return Math.min(m, d * 1.15 + 4.5); }
}
