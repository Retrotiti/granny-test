// The grandmother's mind. She only knows what she sees, hears and remembers.
// how much bigger than the original model she is drawn: her steps follow, what she sees and hears does not change
export const TALL = 1.28;
export const LEVELS = {
  entrainement: { name: 'Entraînement', none: true, v: 0, see: 0, hear: 0, stun: 0, checks: 0, open: 0, traps: 0 },
  // open: the chance that she opens a hiding place of the room she searches; otherwise she only walks past it, or stops in front of it
  facile: { name: 'Facile', v: 1.5, see: .7, hear: .72, stun: 60, checks: 1, open: .12, traps: 0 }, normal: { name: 'Normal', v: 1.8, see: 1, hear: 1, stun: 40, checks: 2, open: .32, traps: 1 },
  difficile: { name: 'Difficile', v: 2.05, see: 1.3, hear: 1.2, stun: 25, checks: 3, open: .5, traps: 2 }, extreme: { name: 'Extrême', v: 2.35, see: 1.7, hear: 1.45, stun: 15, checks: 4, open: .8, traps: 3 } };
const TAU = Math.PI * 2, wrap = (a) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
export class Mind {
  constructor(world, level, emit, rnd = Math.random) {
    this.w = world; this.L = LEVELS[level] || LEVELS.normal; this.emit = emit; this.rnd = rnd; this.mem = { hides: {}, decoys: [], zones: {} }; this.p = { x: 5.2, y: 3, z: 3.2 }; this.yaw = 0; this.look = 0; this.mood = 'calme'; this.day = 1; this.reset();
  }
  reset(spawn) {
    this.path = null; this.pi = 0; this.wait = 2; this.mood = 'calme'; this.see = 0; this.stun = 0; this.bend = 0; this.task = null; this.poi = null; this.last = null; this.tSeen = 99; this.alert = 0; this.sayT = 4; this.v = 0; this.phase = 0; this.foot = 0; this.doorWait = 0; this.queue = []; this.visited = {}; this.been = {}; this.know = { doors: this.w.doors.map(d => d.open > .5), lamps: [], spots: {} }; this.trapT = 40 + this.rnd() * 40; this.stuck = 0; this.grace = 6; this.sawHide = null; this.attack = 0; this.stareT = 0; this.peer = 0; this.stareGap = 25 + this.rnd() * 35; this.passed = {}; this.was = null; this.heardIn = -99;
    if (spawn) { this.p.x = spawn[1]; this.p.y = spawn[2]; this.p.z = spawn[3]; }
  }
  say(k, gap = 5) { if (this.sayT <= 0) { this.emit('say', k); this.sayT = gap + this.rnd() * 4; } }
  pick(a) { return a[Math.floor(this.rnd() * a.length)]; }
  go(x, y, z) { const p = this.w.path(this.p.x, this.p.y, this.p.z, x, y, z); if (!p) return false;
    // a new path starts from the middle of the closest step: never walk back to a step already passed (she used to hesitate at the foot of the stairs)
    while (p.length > 2) { const a = p[1], b = p[2], ux = b.x - a.x, uz = b.z - a.z, l = ux * ux + uz * uz || 1e-6, t = ((this.p.x - a.x) * ux + (this.p.z - a.z) * uz) / l; if (t <= 0 || Math.abs(this.p.y - a.y) > .6 || Math.hypot(a.x + ux * Math.min(1, t) - this.p.x, a.z + uz * Math.min(1, t) - this.p.z) > .25) break; p.splice(1, 1); }
    this.path = p; this.pi = 0; this.dest = { x, y, z }; return true; }
  setMood(m) { if (this.mood === m) return; const o = this.mood; this.mood = m; this.stareT = 0; this.emit('mood', m, o); }
  // she sometimes stops in front of a wardrobe and stares at the slit. Chosen by distance and chance only: she must never know whether somebody is inside
  wardrobe(at, far, not = []) { let b = null, bd = far; for (const h of this.w.P.hides) { if (h[5].k !== 'porte' || not.includes(h) || Math.abs(h[3][1] - at.y) > 1) continue; const d = Math.hypot(h[3][0] - at.x, h[3][2] - at.z); if (d < bd) { bd = d; b = h; } } return b; }
  before(h) { const dx = h[3][0] - h[4][0], dz = h[3][2] - h[4][2], k = .88 / Math.hypot(dx, dz), q = { x: h[4][0] + dx * k, y: h[3][1], z: h[4][2] + dz * k }; /* her face a hand away from the slit, not through it */ this.w.collide(q, .25, 1.6, { noDoors: true }); return q; }
  stare(dt) { const h = this.task.h, t = wrap(Math.atan2(h[4][0] - this.p.x, h[4][2] - this.p.z) - this.yaw); this.yaw += Math.max(-2.6 * dt, Math.min(2.6 * dt, t)); this.look *= Math.exp(-dt * 4); const o = this.stareT; this.stareT -= dt; if (this.scratchT && o > this.scratchT && this.stareT <= this.scratchT) this.emit('scratch', h[0]);
    if (this.stareT <= 0) { this.stareT = 0; this.task = null; this.wait = .3; this.leave = true; this.stareGap = 70 + this.rnd() * 80; } }
  // a sound happened: loud = how many metres it carries
  noise(n) {
    if (this.L.none || this.stun > 0 || this.grace > 0) return 0; const reach = n.loud * this.L.hear; if (Math.hypot(n.x - this.p.x, n.y - this.p.y, n.z - this.p.z) > reach) return 0; const d = this.w.hear(n.x, n.y, n.z, this.p.x, this.p.y, this.p.z); if (d >= reach) return 0;
    const c = 1 - d / reach, e = (1 - c) * 2.6; const at = { x: n.x + (this.rnd() - .5) * 2 * e, y: n.y, z: n.z + (this.rnd() - .5) * 2 * e };
    if (this.mood === 'chasse' && this.tSeen < 1.5) return c; this.alert = Math.min(1.6, this.alert + .25 + c * .6);
    if (n.kind === 'jet') { const t = this.time; this.mem.decoys = this.mem.decoys.filter(k => t - k < 75); this.mem.decoys.push(t); if (this.mem.decoys.length >= 3) { // not fooled again: she looks around the noise instead
      this.say('d1', 8); this.startSearch(at, true); return c; } }
    if (this.hideOf && n.kind === 'voix' && d < 3.2 && c > .35) { // a voice in the furniture: she comes and listens; whoever speaks again, or speaks while she stares at it, is found
      const h = this.hideOf, t = this.task, ago = this.time - this.heardIn; if (t && t.k === 'check' && t.h === h) return c; if (!(this.stareT > 0 && t && t.h === h) && ago < 1.5) return c; const sure = this.stareT > 0 && t && t.h === h || ago < 12; this.stareT = 0; this.bendT = 0; this.task = { k: sure ? 'check' : 'near', h }; if (!sure) this.heardIn = this.time; this.wait = 0; this.go(...h[3]); this.setMood('fouille'); this.say('m1', 6); return c; }
    if (n.kind === 'voix') this.say(this.pick(['m1', 'm2', 'm3', 'm4']), 7); else if (this.mood === 'calme') this.say(this.pick(['c1', 'c2', 'c3', 'c4', 'c5']), 7);
    // somebody who keeps talking only changes where she goes: the pause of surprise comes once, otherwise she would stand still for as long as the noise lasts
    this.poi = at; if (this.mood !== 'chasse') { const first = this.mood === 'calme'; if (first) this.setMood('mefiante'); this.calmT = 0; this.bendT = 0; this.stareT = 0; if (this.task && this.task.k === 'check') this.queue.unshift(this.task); this.task = { k: 'goto', ...at }; this.wait = first ? .55 + this.rnd() * .5 : Math.min(this.wait, .3); this.turnTo = Math.atan2(at.x - this.p.x, at.z - this.p.z); if (!this.go(at.x, at.y, at.z)) this.task = null; }
    else { this.last = { ...at }; this.go(at.x, at.y, at.z); } return c;
  }
  startSearch(at, wide) {
    this.setMood('fouille'); this.stareT = 0; const z = this.w.zone(at.x, at.y + .5, at.z), P = this.w.P; const q = []; if (!wide) q.push({ k: 'goto', ...at });
    // the hiding places of this room, and those where she already found somebody on this floor. Each one is a gamble, decided once per minute: open it, stop in front of it, or walk past it
    let n = this.L.checks + (this.day > 3 ? 1 : 0); for (const [, h, m] of P.hides.map(h => [this.rnd(), h, this.mem.hides[h[0]] || 0]).sort((a, b) => a[0] - b[0])) { if (Math.abs(h[3][1] - at.y) > 1) continue; const same = this.w.zone(h[3][0], h[3][1] + .5, h[3][2]) === z; if (!same && (!m || Math.hypot(h[3][0] - at.x, h[3][2] - at.z) > 11)) continue;
      const a = this.rnd(), b = this.rnd(); if (this.time - (this.passed[h[0]] ?? -99) < 60) continue; this.passed[h[0]] = this.time; if (n > 0 && a < Math.min(.9, (this.L.open + .03 * (this.day - 1)) * (same ? 1 : .5) + .2 * m)) { n--; q.push({ k: 'check', h, mem: m }); } else if (same && b < .5) q.push({ k: 'near', h }); }
    const pn = P.patrol.filter(p => p[0] === z); if (pn.length) { const k = this.pick(pn); q.splice(1 + Math.floor(this.rnd() * q.length), 0, { k: 'goto', x: k[1], y: k[2], z: k[3] }); }
    if (wide) { const o = this.pick(P.patrol.filter(p => p[0] !== z && Math.abs(p[2] - at.y) < 1)); if (o) q.unshift({ k: 'goto', x: o[1], y: o[2], z: o[3] }); }
    if (this.stareGap <= 0) { const h = this.wardrobe(at, 6.5, q.filter(k => k.h).map(k => k.h)); if (h && this.rnd() < .6) q.splice(Math.min(q.length, 1 + Math.floor(this.rnd() * q.length)), 0, { k: 'stare', h }); } this.queue = q; this.task = null; this.path = null; this.wait = .5; this.say(this.pick(['s1', 's2', 's3', 's4', 's6', 's7']), 6);
  }
  sight(S, dt) {
    const p = S.player, e = this.p; const ey = e.y + 1.35, dx = p.x - e.x, dz = p.z - e.z, hy = p.y + (p.crouch ? .75 : 1.45), d = Math.hypot(dx, hy - ey, dz); this.canSee = false; if (this.stun > 0 || this.grace > 0) return; const a = Math.abs(wrap(Math.atan2(dx, dz) - (this.yaw + this.look)));
    if (p.hidden) { this.see = Math.max(0, this.see - dt * .6); return; } if (d > 13 || (a > 1.05 && d > 1.15)) { this.see = Math.max(0, this.see - dt * .35); return; }
    if (!this.w.los(e.x, ey, e.z, p.x, hy, p.z) && !this.w.los(e.x, ey, e.z, p.x, p.y + .5, p.z)) { this.see = Math.max(0, this.see - dt * .35); return; }
    // lantern: she lights what is close to her
    const lit = Math.min(1, p.lit + (S.lantern ? 1.1 / (1 + d * d * .55) : 0)); const still = p.speed < .12; let rng = 1.3 + 11 * Math.pow(lit, .8); if (still) rng *= p.crouch ? .55 : .75; else if (p.crouch) rng *= .8; if (this.mood !== 'calme') rng *= 1.2; if (this.mood === 'chasse') rng = Math.max(rng, 8);
    if (d > rng) { this.see = Math.max(0, this.see - dt * .25); this.glimpse = 0; return; } const k = (1 - d / rng) * 2.6 + .35; this.see += dt * k * this.L.see * (a < .5 ? 1.25 : .7) * (d < 1.6 ? 3 : 1); this.canSee = true;
    if (this.mood === 'chasse') this.see = 1.2; if (this.see >= 1) { this.see = 1.2; this.last = { x: p.x, y: p.y, z: p.z, vx: p.vx, vz: p.vz }; if (this.mood !== 'chasse') { this.setMood('chasse'); this.emit('spotted'); this.sayT = Math.min(this.sayT, 0); this.say(this.pick(['h1', 'h3', 'h6', 'h7']), 4); this.repath = 0; } this.tSeen = 0; }
    else if (this.see > .45 && this.mood === 'calme') { this.setMood('mefiante'); this.say(this.pick(['c1', 'c3']), 6); this.task = { k: 'goto', x: p.x, y: p.y, z: p.z }; this.turnTo = Math.atan2(dx, dz); this.wait = .9; this.go(p.x, p.y, p.z); }
  }
  // she knows her house: anything that changed is a clue
  notice(S) {
    if (this.mood === 'chasse' || this.stun > 0 || this.grace > 0) return; const e = this.p, z = this.w.zone(e.x, e.y + .5, e.z);
    this.w.doors.forEach((d, i) => { const op = d.open > .5; if (op === this.know.doors[i] || Math.hypot(d.x - e.x, d.z - e.z) > 4 || Math.abs(d.y - e.y) > 1.2) return; const a = Math.abs(wrap(Math.atan2(d.x - e.x, d.z - e.z) - this.yaw)); if (a > 1.1 && Math.hypot(d.x - e.x, d.z - e.z) > 1.2) return; this.know.doors[i] = op; if (d.by === 'player') { d.by = null; this.clue({ x: d.x, y: d.y, z: d.z }, op ? 'n1' : 'n1', d.za === z ? d.zb : d.za); } });
    if (S.lamps) { if (this.know.lamps[z] === undefined) this.know.lamps[z] = true; if (!S.lamps[z] && this.know.lamps[z] && !S.blackout) { this.know.lamps[z] = false; this.clue({ ...e }, 'n2', z); this.queue.unshift({ k: 'lamp', z }); } else if (S.lamps[z]) this.know.lamps[z] = true; }
    for (const s of this.w.P.spots) if (s[1] === z && Math.hypot(s[2] - e.x, s[4] - e.z) < 2.6) { const has = !!S.spots[s[0]]; const k = this.know.spots[s[0]]; if (k === true && !has) { this.know.spots[s[0]] = false; this.clue({ x: s[2], y: e.y, z: s[4] }, 'n3', z); } else this.know.spots[s[0]] = has; }
  }
  clue(at, line, z) { this.alert = Math.min(1.6, this.alert + .45); this.say(line, 7); this.emit('clue', line); if (this.mood === 'calme') this.setMood('mefiante'); if (this.mood === 'mefiante') { this.queue = []; this.stareT = 0; const pn = this.w.P.patrol.filter(p => p[0] === z); const k = pn.length ? this.pick(pn) : null; this.task = k ? { k: 'goto', x: k[1], y: k[2], z: k[3] } : null; this.path = null; this.wait = .8; if (this.task && !this.go(this.task.x, this.task.y, this.task.z)) this.task = null; } }
  update(dt, S) {
    this.time = S.time; if (this.L.none) return; this.sayT -= dt; this.stareGap -= dt; this.peer += ((this.stareT > 0 ? 1 : 0) - this.peer) * Math.min(1, dt * (this.stareT > 0 ? 1.1 : 3)); this.S = S; this.hideOf = S.player.hidden ? this.w.P.hides.find(h => h[0] === S.player.hidden) : null; if (this.grace > 0) this.grace -= dt;
    if (this.stun > 0) { this.stun -= dt; this.v = 0; this.bend = 0; if (this.stun <= 0) { this.emit('wake'); this.startSearch({ ...this.p }, false); } return; }
    this.tSeen += dt; this.alert = Math.max(0, this.alert - dt * .03); this.sight(S, dt); this.notT = (this.notT || 0) - dt; if (this.notT <= 0) { this.notT = .3; this.been[this.w.zone(this.p.x, this.p.y + .5, this.p.z)] = S.time; this.notice(S); } const pl = S.player;
    // catching
    const dp = Math.hypot(pl.x - this.p.x, pl.z - this.p.z); if (this.mood === 'chasse' && !pl.hidden && dp < .95 && Math.abs(pl.y - this.p.y) < 1 && this.tSeen < .6) { this.emit('catch', 'chasse'); return; }
    if (this.mood === 'chasse') {
      if (pl.hidden && !this.was && this.tSeen < .4) { this.sawHide = pl.hidden; this.emit('saw'); } /* only if she was looking at that very moment */ if (this.sawHide && pl.hidden === this.sawHide) { const h = this.hideOf; if (Math.hypot(h[3][0] - this.p.x, h[3][2] - this.p.z) < 1.0 && Math.abs(h[3][1] - this.p.y) < 1) { this.found(h); return; } this.last = { x: h[3][0], y: h[3][1], z: h[3][2] }; } else if (this.sawHide && !pl.hidden) this.sawHide = null;
      this.repath = (this.repath || 0) - dt; if (this.repath <= 0 && this.last) { this.repath = this.tSeen < .4 ? .25 : .8; let t = this.last; if (this.tSeen > .3 && this.tSeen < 2.5 && t.vx !== undefined) t = { x: t.x + t.vx * .8, y: t.y, z: t.z + t.vz * .8 }; if (!this.go(t.x, t.y, t.z)) this.go(this.last.x, this.last.y, this.last.z); }
      if (this.tSeen < .5) this.say(this.pick(['h2', 'h3', 'h4', 'h5', 'h6', 'h7']), 5); if (this.tSeen > 2.2 && (!this.path || this.pi >= this.path.length - 1) && !this.sawHide) { this.say(this.pick(['l1', 'l3']), 5); const l = this.last; this.startSearch({ x: l.x, y: l.y, z: l.z }, false); this.emit('lost'); }
    } else if (this.stareT > 0) this.stare(dt);
    else if (this.wait > 0) { this.wait -= dt; this.look = Math.sin(S.time * 1.5) * .75 * Math.min(1, this.wait + .3); if (this.turnTo !== undefined) { const t = wrap(this.turnTo - this.yaw); this.yaw += Math.max(-3 * dt, Math.min(3 * dt, t)); if (Math.abs(t) < .05) this.turnTo = undefined; } }
    else if (!this.path || this.pi >= this.path.length - 1) this.arrive(S); this.look *= this.wait > 0 ? 1 : Math.exp(-dt * 4); if (this.task && this.task.k === 'check' && this.bendT > 0) { this.bendT -= dt; this.bend = Math.min(1, this.bend + dt * 2.2); if (this.bendT <= 0) { this.bendT = 0; if (S.player.hidden === this.task.h[0]) { this.found(this.task.h); return; } if (this.task.mem > 0) this.mem.hides[this.task.h[0]] = Math.max(0, this.task.mem - .5); this.task = null; this.wait = .5; } } else this.bend = Math.max(0, this.bend - dt * 2);
    this.was = pl.hidden; this.move(dt, S); this.unstick(dt); this.traps(dt, S);
  }
  found(h) { this.mem.hides[h[0]] = (this.mem.hides[h[0]] || 0) + 1; this.emit('catch', 'cachette', h); }
  arrive(S) {
    this.path = null; const t = this.task; if (t && t.k === 'check' && !this.bendT) { const h = t.h; if (Math.hypot(h[3][0] - this.p.x, h[3][2] - this.p.z) < .8) { this.turnTo = Math.atan2(h[4][0] - this.p.x, h[4][2] - this.p.z); this.yaw = this.turnTo; this.bendT = 1.7; if (t.mem > 0) this.say('s5', 6); this.emit('check', h[0]); return; } this.task = null; } if (this.bendT > 0) return;
    if (t && t.k === 'stare') { const q = this.before(t.h); if (Math.hypot(q.x - this.p.x, q.z - this.p.z) < .5) { this.stareT = 3.2 + this.rnd() * 1.4; this.scratchT = this.rnd() < .45 ? 1.3 : 0; this.emit('stare', t.h[0]); return; } }
    if (t && t.k === 'near' && Math.hypot(t.h[3][0] - this.p.x, t.h[3][2] - this.p.z) < .8) { /* she stops in front of it, sniffs, listens, and goes away */ this.turnTo = Math.atan2(t.h[4][0] - this.p.x, t.h[4][2] - this.p.z); this.wait = 1.8 + this.rnd() * 1.4; this.task = null; this.emit('near', t.h[0]); if (this.rnd() < .5) this.say('s7', 6); return; }
    if (t && t.k === 'lamp') { this.emit('lamp', t.z); this.task = null; this.wait = .8; return; } this.task = null;
    if (this.queue.length) { const n = this.queue.shift(); this.task = n; if (n.k === 'check' || n.k === 'near') { if (!this.go(...n.h[3])) this.task = null; } else if (n.k === 'stare') { const q = this.before(n.h); if (!this.go(q.x, q.y, q.z)) this.task = null; } else if (n.k === 'lamp') { const s = S.switches[n.z]; if (!s || !this.go(s[0], s[1], s[2])) this.task = null; } else if (!this.go(n.x, n.y, n.z)) this.task = null; this.wait = this.mood === 'fouille' ? .35 : .8; return; }
    if (this.mood === 'mefiante') { if (this.alert > 1.0) { this.startSearch({ ...this.p }, false); return; } if (!this.calmT) { this.calmT = 1; this.wait = 1.6; return; } this.calmT = 0; this.setMood('calme'); this.wait = .3; return; }
    if (this.mood === 'fouille') { if (this.alert > .9 && this.rnd() < .5) { this.alert -= .4; this.startSearch({ ...this.p }, true); return; } this.setMood('calme'); this.say('l2', 8); this.wait = .9; return; }
    if (this.stareGap <= 0) { const h = this.wardrobe(this.p, 7); if (h && this.rnd() < .4) { const q = this.before(h); this.task = { k: 'stare', h }; if (this.go(q.x, q.y, q.z)) { this.wait = .4 + this.rnd(); return; } this.task = null; } else if (h) this.stareGap = 15; }
    // calm: wander, preferring rooms not seen for long and the ones where she found someone
    const P = this.w.P.patrol, here = this.w.zone(this.p.x, this.p.y + .5, this.p.z); let best = null, bs = -1e9; for (let i = 0; i < P.length; i++) { const p = P[i]; if (Math.hypot(p[1] - this.p.x, p[2] - this.p.y, p[3] - this.p.z) < 1) { this.visited[i] = S.time; continue; } /* already there */ const s = Math.min(S.time - (this.visited[i] ?? -60), 140) * .008 + Math.min(S.time - (this.been[p[0]] ?? -60), 320) * .016 + this.rnd() * 2 + (this.mem.zones[p[0]] || 0) * .7 - Math.hypot(p[1] - this.p.x, (p[2] - this.p.y) * 2.2, p[3] - this.p.z) * .09 - (p[0] === here ? .6 : 0); if (s > bs) { bs = s; best = i; } }
    this.visited[best] = S.time; this.go(P[best][1], P[best][2], P[best][3]); this.wait = .4 + this.rnd() * (this.leave ? .3 : 1.8); this.leave = false;
  }
  move(dt, S) {
    const P = this.path; let want = 0; const M = this.mood, pl = S.player; if (M === 'chasse' && this.canSee && !pl.hidden && (!P || this.pi >= P.length - 1) && Math.abs(pl.y - this.p.y) < .6) {
      const dx = pl.x - this.p.x, dz = pl.z - this.p.z, d = Math.hypot(dx, dz) || 1, da = wrap(Math.atan2(dx, dz) - this.yaw); this.yaw += Math.max(-9 * dt, Math.min(9 * dt, da)); want = this.L.v; const s = Math.min(d, this.v * dt); this.p.x += dx / d * s; this.p.z += dz / d * s; this.w.collide(this.p, .2, 1.6, { noDoors: true });
    } else if (P && this.pi < P.length - 1 && (this.wait <= 0 || M === 'chasse') && !(this.bendT > 0) && !(this.stareT > 0)) {
      const t = P[this.pi + 1]; const dx = t.x - this.p.x, dz = t.z - this.p.z, d = Math.hypot(dx, dz); if (d < .14) { this.pi++; } else {
        // doors on the way
        let blocked = false; for (const q of this.w.doors) if (q.open < .62 && Math.abs(q.y - this.p.y) < .9) { const ux = dx / d, uz = dz / d, c = q.ax === 'x' ? q.c - this.p.x : q.c - this.p.z, lat = q.ax === 'x' ? Math.abs(q.a - this.p.z - uz * (ux ? c / ux : 0)) : Math.abs(q.a - this.p.x - ux * (uz ? c / uz : 0)); const along = q.ax === 'x' ? c * ux : c * uz; if (Math.abs(c) < .75 && along > 0 && lat < .6) { blocked = true; if (q.target < .9) { q.target = 1; q.fast = M === 'chasse'; q.by = 'mamie'; this.know.doors[q.i] = true; this.emit('door', q, M === 'chasse'); } } }
        const a = Math.atan2(dx, dz), da = wrap(a - this.yaw); this.yaw += Math.max(-1, Math.min(1, da * (M === 'chasse' ? 9 : 5) * dt / Math.max(.02, Math.abs(da)) )) * Math.abs(da) ; const sp = { calme: .86, mefiante: 1.05, fouille: 1.25, chasse: this.L.v * (1 + .025 * (this.day - 1)) }[M]; const st = Math.abs(t.y - this.p.y) > .05 ? .82 : 1; want = blocked ? 0 : sp * st * Math.max(.15, Math.cos(Math.min(1.5, Math.abs(da)))); const s = Math.min(d, this.v * dt); this.p.x += dx / d * s; this.p.z += dz / d * s; } }
    this.v += (want - this.v) * Math.min(1, dt * (want > this.v ? 4 : 9)); const fy = this.w.floor(this.p.x, this.p.z, this.p.y + .05); this.p.y += (fy - this.p.y) * Math.min(1, dt * 14);
    const stride = (.30 + this.v * .17) * TALL; this.phase += this.v * dt / stride; const f = Math.floor(this.phase); if (f !== this.foot) { this.foot = f; this.emit('step', f & 1, this.v); if (this.v > .1 && (M !== 'chasse' ? f & 1 : f % 2 === 0)) this.emit('heavy', this.v); }
    // she shuts doors behind her when calm
    if (M === 'calme') for (const q of this.w.doors) if (q.by === 'mamie' && q.target > .5 && Math.hypot(q.x - this.p.x, q.z - this.p.z) > 1.15 && Math.hypot(q.x - this.p.x, q.z - this.p.z) < 2.2 && Math.abs(q.y - this.p.y) < 1) { if (this.rnd() < .6) { q.target = 0; this.know.doors[q.i] = false; this.emit('door', q, false); } q.by = null; }
  }
  // safety net: if she has somewhere to go and has not moved for four seconds, she gives up that idea
  unstick(dt) { const a = this.at_ ??= { x: 0, y: 0, z: 0, t: 0 }; if (Math.hypot(this.p.x - a.x, this.p.y - a.y, this.p.z - a.z) > .3 || this.bendT > 0 || this.stareT > 0) { a.x = this.p.x; a.y = this.p.y; a.z = this.p.z; a.t = 0; return; } if (this.wait > 0 && this.mood !== 'chasse') return; /* she is resting on purpose */ a.t += dt; if (a.t < 4) return; a.t = 0; this.path = null; this.task = null; this.queue.length = Math.min(this.queue.length, 4); this.wait = 0; if (this.mood === 'chasse') { this.repath = 0; if (this.tSeen > 2) this.startSearch({ ...this.p }, true); } }
  traps(dt, S) { if (!this.L.traps || this.mood !== 'calme') return; this.trapT -= dt; if (this.trapT <= 0 && this.v > .3) { this.trapT = 70 + this.rnd() * 60; if (S.traps < this.L.traps && Math.abs(this.p.y - Math.round(this.p.y)) < .12 && this.p.x > 1.4) this.emit('trap', { x: this.p.x, y: this.p.y, z: this.p.z }); } }
  hit() { this.stun = this.L.stun; this.path = null; this.task = null; this.queue = []; this.mood = 'calme'; this.see = 0; this.bendT = 0; this.stareT = 0; }
}
