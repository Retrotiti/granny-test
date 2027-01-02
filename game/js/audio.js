// 3D sound, tension music and the real microphone
export class Sound {
  constructor() { this.buf = new Map(); this.loops = {}; this.ok = false; this.vol = 1; }
  async load() { const [ix, b] = await Promise.all([fetch('data/sound.json').then(r => r.json()), fetch('data/sound.mp3').then(r => r.arrayBuffer())]); this.ix = ix; this.raw = b; }
  start() { if (this.p) { if (this.c) this.c.resume(); return this.p; } return this.p = this.start_(); }
  async start_() {
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.c = new C({ latencyHint: 'interactive' }); this.ok = true; c.resume();
    this.out = c.createDynamicsCompressor(); this.out.threshold.value = -14; this.out.ratio.value = 5; this.master = c.createGain(); this.master.gain.value = this.vol; this.master.connect(this.out); const lim = c.createDynamicsCompressor(); lim.threshold.value = -5; lim.knee.value = 2; lim.ratio.value = 20; lim.attack.value = .001; lim.release.value = .12; const end = c.createGain(); end.gain.value = .80; this.out.connect(lim); lim.connect(end); end.connect(c.destination); this.an = c.createAnalyser(); this.an.fftSize = 1024; end.connect(this.an); this.end = end; this.ab = new Float32Array(1024);
    const n = c.sampleRate * 1.5 | 0, ir = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = ir.getChannelData(k); let lp = 0; for (let i = 0; i < n; i++) { lp += ((Math.random() * 2 - 1) - lp) * .35; d[i] = lp * Math.exp(-i / c.sampleRate * 4.6) * .9; } } this.rev = c.createConvolver(); this.rev.buffer = ir; const rg = c.createGain(); rg.gain.value = .5; this.rev.connect(rg); rg.connect(this.master);
    this.voiceAn = c.createAnalyser(); this.voiceAn.fftSize = 512; this.vb = new Float32Array(512); const ks = Object.keys(this.ix); let i = 0; const w = async () => { while (i < ks.length) { const k = ks[i++], [o, l] = this.ix[k]; try { this.buf.set(k, await c.decodeAudioData(this.raw.slice(o, o + l))); } catch (e) { console.warn('son illisible', k); } } }; await Promise.all([w(), w(), w(), w()]); this.raw = null;
  }
  listener(p, f) { if (!this.ok) return; const l = this.c.listener, t = this.c.currentTime + .03; if (l.positionX) { l.positionX.linearRampToValueAtTime(p.x, t); l.positionY.linearRampToValueAtTime(p.y, t); l.positionZ.linearRampToValueAtTime(p.z, t); l.forwardX.linearRampToValueAtTime(f.x, t); l.forwardY.linearRampToValueAtTime(f.y, t); l.forwardZ.linearRampToValueAtTime(f.z, t); } else { l.setPosition(p.x, p.y, p.z); l.setOrientation(f.x, f.y, f.z, 0, 1, 0); } }
  chain(o) { const c = this.c, g = c.createGain(); g.gain.value = o.vol ?? 1; let h = g; const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.muf ? 750 : 16000; h.connect(f); h = f; let p = null; if (o.pos) { p = c.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = o.ref ?? 1.6; p.rolloffFactor = o.roll ?? 1.25; this.mv(p, o.pos); h.connect(p); h = p; } h.connect(this.master); if (o.wet !== 0) { const s = c.createGain(); s.gain.value = o.wet ?? .35; h.connect(s); s.connect(this.rev); } return { g, f, p }; }
  mv(p, q) { if (p.positionX) { p.positionX.value = q.x; p.positionY.value = q.y; p.positionZ.value = q.z; } else p.setPosition(q.x, q.y, q.z); }
  play(k, o = {}) { if (!this.ok || !this.buf.has(k)) return null; const s = this.c.createBufferSource(); s.buffer = this.buf.get(k); s.playbackRate.value = (o.rate ?? 1) * (o.var ? 1 + (Math.random() - .5) * o.var : 1); const ch = this.chain(o); s.connect(ch.g); if (o.voice) ch.g.connect(this.voiceAn); s.start(this.c.currentTime + (o.delay || 0)); s.onended = () => { ch.g.disconnect(); ch.f.disconnect(); if (ch.p) ch.p.disconnect(); }; return { s, ...ch, dur: s.buffer.duration }; }
  loop(id, k, o = {}) { if (!this.ok || !this.buf.has(k)) return null; let L = this.loops[id]; if (!L) { const s = this.c.createBufferSource(); s.buffer = this.buf.get(k); s.loop = true; const ch = this.chain({ ...o, vol: 0 }); s.connect(ch.g); s.start(0, Math.random() * s.buffer.duration); L = this.loops[id] = { s, ...ch }; } const t = this.c.currentTime; L.g.gain.setTargetAtTime(o.vol ?? 1, t, o.fade ?? .4); if (o.rate) L.s.playbackRate.setTargetAtTime(o.rate, t, .3); if (o.muf !== undefined) L.f.frequency.setTargetAtTime(o.muf ? 700 : 16000, t, .25); if (o.pos && L.p) this.mv(L.p, o.pos); return L; }
  stopLoops(except = []) { for (const k in this.loops) if (!except.includes(k)) this.loops[k].g.gain.setTargetAtTime(0, this.c.currentTime, .25); }
  rms(a, b) { a.getFloatTimeDomainData(b); let s = 0; for (const v of b) s += v * v; return Math.sqrt(s / b.length); }
  level() { return this.ok ? this.rms(this.an, this.ab) : 0; }
  voice() { return this.ok ? Math.min(1, this.rms(this.voiceAn, this.vb) * 7) : 0; }
}
// The music: long pieces that fade into each other. A piece starts at its first bar, and stops for good once silent.
const PIECES = { menu: [65.45454, 44100], amb1: [44, 24000], amb2: [46, 24000], amb3: [42, 24000], fond: [56, 24000], tension: [20, 32000], search: [20, 32000], chase: [24.61538, 44100], chase2: [24.61538, 44100], seen: [0, 44100], lost: [0, 32000] };
export class Music {
  constructor(snd) { this.s = snd; this.buf = {}; this.raw = {}; this.on = {}; this.vol = 1; this.want = {}; }
  async load(list) { for (const k of list) { if (this.buf[k]) continue; try { const b = await (this.raw[k] ??= fetch('data/m_' + k + '.mp3').then(r => { if (!r.ok) throw new Error(k); return r.arrayBuffer(); })); if (!this.buf[k] && this.s.c) { this.buf[k] = true; this.buf[k] = await new OfflineAudioContext(2, 1, PIECES[k][1]).decodeAudioData(b); this.raw[k] = null; } } catch (e) { this.buf[k] = this.raw[k] = undefined; console.warn('musique illisible', k); } } }
  get bus() { if (!this.g && this.s.master) { this.g = this.s.c.createGain(); this.g.gain.value = this.vol; this.g.connect(this.s.master); } return this.g; }
  volume(v) { this.vol = v; if (this.g) this.g.gain.setTargetAtTime(v, this.s.c.currentTime, .05); }
  // asks for a loudness; starts the piece if it is silent, stops it when it has faded out
  set(k, vol, fade = .8, delay = 0) {
    const o = this.on[k]; if (!(this.buf[k] instanceof AudioBuffer) || !this.bus) return; const c = this.s.c, t = c.currentTime; if (vol <= 0) { if (o) { o.g.gain.cancelScheduledValues(t); o.g.gain.setTargetAtTime(0, t, fade / 3); o.s.stop(t + fade * 2); delete this.on[k]; } return; }
    if (o) { if (Math.abs(o.v - vol) > .01) { o.v = vol; o.g.gain.setTargetAtTime(vol, t, fade / 3); } return; }
    const L = PIECES[k][0], s = c.createBufferSource(), g = c.createGain(); s.buffer = this.buf[k]; if (L) { s.loop = true; s.loopStart = .15; s.loopEnd = .15 + L; } g.gain.setValueAtTime(fade < .1 ? vol : 0, t); if (fade >= .1) g.gain.setTargetAtTime(vol, t + delay, fade / 3); s.connect(g); g.connect(this.bus); s.start(t + delay); const q = this.on[k] = { s, g, v: vol, t0: t + delay }; s.onended = () => { g.disconnect(); if (this.on[k] === q) delete this.on[k]; };
  }
  age(k) { return this.on[k] ? this.s.c.currentTime - this.on[k].t0 : 0; }
  only(list, fade) { for (const k in this.on) if (!list.includes(k)) this.set(k, 0, fade); }
}
// Listens to the room. Only loudness numbers are kept: nothing is recorded or sent.
// The three treatments of the phone (echo, noise, gain) stay OFF: with any of them Android goes into call mode, the sound gets poor and is no longer sent to a television.
// So the microphone also hears the game, from the phone or, later, from the television. The game knows what it plays: in each of 14 bands, whatever could be its own sound, as loud and as late as learnt, does not count.
const NB = 14, STEP = .05, KEEP = 80, EDGE = Array.from({ length: NB + 1 }, (_, i) => 170 * (4200 / 170) ** (i / NB));
export class Ears {
  constructor() { this.m = []; this.g = []; this.cm = new Float32Array(NB).fill(-120); this.cg = new Float32Array(NB).fill(-120); this.t = 0; this.n = 0; this.leak = new Float32Array(NB).fill(-16); this.seen = Array.from({ length: NB }, () => []); this.floor = new Float32Array(NB).fill(-80); this.lag = -1; this.cal = []; this.ready = false; }
  // m, g: loudness in dB of each band, microphone and game, for this picture; gives dB above everything that is not a person, or 0
  hear(dt, m, g) {
    for (let b = 0; b < NB; b++) { this.cm[b] = Math.max(this.cm[b], m[b]); this.cg[b] = Math.max(this.cg[b], g[b]); }
    let over = 0, n = 0; for (let b = 0; b < NB; b++) { const gate = Math.max(this.floor[b] + 10, this.echo(b) + 5); if (m[b] > gate) { over += 10 ** (m[b] / 10) - 10 ** (gate / 10); n++; } }
    this.t += dt; if (this.t >= STEP) { this.t = 0; this.m.push(this.cm.slice()); this.g.push(this.cg.slice()); if (this.m.length > 240) { this.m.shift(); this.g.shift(); } this.cm.fill(-120); this.cg.fill(-120); const M = this.m[this.m.length - 1]; for (let b = 0; b < NB; b++) this.floor[b] = clampF(this.floor[b] + (M[b] < this.floor[b] + 5 ? (M[b] - this.floor[b]) * .05 : .006), -110, -38); if (++this.n % 20 === 0) this.learn(); }
    return n >= 3 && this.ready ? 10 * Math.log10(over + 1e-12) : -120;
  }
  calm() { const k = Math.min(30, this.m.length); for (let b = 0; b < NB; b++) { const a = this.m.slice(-k).map(v => v[b]).sort((p, q) => p - q); if (k) this.floor[b] = clampF(a[k * .6 | 0], -110, -38); } this.ready = true; }
  win() { return this.lag < 0 ? [0, 60] : [Math.max(0, this.lag - 2), this.lag + 4]; }
  echo(b) { const [a, c] = this.win(), L = this.g.length; let v = a === 0 ? this.cg[b] : -120; for (let i = a; i <= c && i < L; i++) v = Math.max(v, this.g[L - 1 - i][b]); return v + this.leak[b]; }
  learn() {
    const L = this.m.length; if (L < 40) return; const tot = (A) => A.map(v => { let s = 0; for (const x of v) s += Math.max(-70, x); return s / NB; });
    // how late does the game come back? the delay at which both loudnesses move together
    if (L >= 120) { const M = tot(this.m), G = tot(this.g); let best = -1, br = 0; for (let d = 0; d <= 60; d++) { let n = 0, a = 0, c = 0, aa = 0, cc = 0, ac = 0; for (let i = 60; i < L; i++) { const x = G[i - d], y = M[i]; n++; a += x; c += y; aa += x * x; cc += y * y; ac += x * y; } const r = (n * ac - a * c) / Math.sqrt(Math.max(1e-6, (n * aa - a * a) * (n * cc - c * c))); if (r > br) { br = r; best = d; } } this.lag = br > .55 ? best : this.lag >= 0 && br > .3 && Math.abs(best - this.lag) < 4 ? this.lag : -1; this.r = br; }
    const [a, c] = this.win(), W = 40; for (let b = 0; b < NB; b++) { let pm = -120, pg = -120; for (let i = Math.max(0, L - W); i < L; i++) pm = Math.max(pm, this.m[i][b]); for (let i = Math.max(0, L - W - c); i < L - a; i++) pg = Math.max(pg, this.g[i][b]); if (pg < -72) continue; const q = this.seen[b]; q.push(pm - pg); if (q.length > 30) q.shift(); const s = q.slice().sort((x, y) => x - y); this.leak[b] = Math.max(-60, Math.min(6, q.length < 3 ? Math.max(this.leak[b], s[0]) : s[s.length * .25 | 0])); }
  }
}
const clampF = (v, a, b) => v < a ? a : v > b ? b : v;
export class Mic {
  constructor() { this.on = false; this.state = 'off'; this.level = 0; this.cal = 0; this.sens = 1; }
  static available() { return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia); }
  async start(ctx, game) {
    if (!Mic.available()) { this.state = 'absent'; return false; } try { const st = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }); this.st = st; this.a = ctx.createAnalyser(); this.a.fftSize = 1024; this.a.smoothingTimeConstant = 0; this.src = ctx.createMediaStreamSource(st); this.src.connect(this.a); this.gm = ctx.createAnalyser(); this.gm.fftSize = 1024; this.gm.smoothingTimeConstant = 0; game.connect(this.gm); this.from = game; this.f = new Float32Array(512); const hz = ctx.sampleRate / 1024; this.bin = Array.from({ length: 512 }, (_, i) => EDGE.findIndex((e, k) => k < NB && i * hz >= e && i * hz < EDGE[k + 1])); this.bm = new Float32Array(NB); this.bg = new Float32Array(NB); this.e = new Ears(); this.on = true; this.state = 'ok'; this.cal = 2; return true; } catch (e) { this.state = e && e.name === 'NotAllowedError' ? 'refuse' : 'absent'; this.on = false; return false; } }
  stop() { if (this.st) this.st.getTracks().forEach(t => t.stop()); this.st = null; for (const n of [this.src, this.a]) if (n) n.disconnect(); if (this.gm && this.from) try { this.from.disconnect(this.gm); } catch { /* already apart */ } this.src = this.a = this.gm = null; this.on = false; this.state = 'off'; this.level = 0; }
  bands(an, o) { an.getFloatFrequencyData(this.f); o.fill(1e-12); for (let i = 0; i < 512; i++) { const b = this.bin[i]; if (b >= 0 && this.f[i] > -150) o[b] += 10 ** (this.f[i] / 10); } for (let b = 0; b < NB; b++) o[b] = 10 * Math.log10(o[b]); return o; }
  // returns 0..1: how loud the players are in real life
  tick(dt) { if (!this.on) return 0; const db = this.e.hear(dt, this.bands(this.a, this.bm), this.bands(this.gm, this.bg)); if (this.cal > 0) { this.cal -= dt; if (this.cal <= 0) this.e.calm(); return 0; } return this.weigh(dt, db); }
  weigh(dt, db) { const v = clampF((db - (Math.max(...this.e.floor) + 11 / this.sens)) / 26 * this.sens, 0, 1); this.level += (v - this.level) * Math.min(1, dt * (v > this.level ? 22 : 5)); return this.level; }
}
