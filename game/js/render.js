import * as T from './three.module.js';
import * as SH from './shaders.js';
const DATA = 'data/';
async function grab(u, kind, onp) {
  const r = await fetch(DATA + u); if (!r.ok) throw new Error('Fichier manquant : ' + u);
  if (kind === 'json') return r.json();
  if (!r.body || !onp) return r.arrayBuffer();
  const rd = r.body.getReader(); const ch = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; ch.push(value); n += value.length; onp(n); }
  const o = new Uint8Array(n); let p = 0; for (const c of ch) { o.set(c, p); p += c.length; } return o.buffer;
}
export const QUAL = { leger: { dpr: 1.0, tex: [.5, .5, .5], cube: 256, lc: 192, ms: 0 }, normal: { dpr: 1.5, tex: [.8, .7, .5], cube: 512, lc: 320, ms: 4 }, beau: { dpr: 2.1, tex: [1, 1, 1], cube: 768, lc: 448, ms: 4 } };

export class Engine {
  constructor(canvas, quality) {
    this.q = QUAL[quality] || QUAL.normal; this.canvas = canvas;
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false, stencil: false });
    r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.autoClear = true; r.info.autoReset = false;
    this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = true;
    this.cam = new T.PerspectiveCamera(72, 2, .06, 40); this.cam.rotation.order = 'YXZ'; this.cam.layers.set(0);
    const v3 = () => new T.Vector3(), arr = (n, f) => Array.from({ length: n }, f);
    const blank = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blank.needsUpdate = true; this.white = blank;
    const cube = (n) => { const c = new T.WebGLCubeRenderTarget(n, { type: T.HalfFloatType, format: T.RGBAFormat, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }); return c; };
    this.lanRT = cube(this.q.cube); this.slots = [0, 1, 2, 3].map(() => ({ rt: cube(this.q.lc), z: -1, dirty: true })); this.want = []; this.dirtyZ = new Set(); this.mv = [];
    const depth = (n) => new T.WebGLRenderTarget(n, n, { type: T.FloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
    this.sunRT = depth(1024); this.torRT = depth(1024);
    this.G = {
      uTime: { value: 0 }, uRng: { value: 4 }, uDecay: { value: 0 }, uMist: { value: 1 }, uLampC: { value: arr(7, v3) }, uLampP: { value: arr(7, v3) }, uSecC: { value: arr(7, v3) }, uSecP: { value: arr(7, v3) },
      uSunC: { value: v3() }, uSunD: { value: new T.Vector3(.62, 0, .78).normalize().multiplyScalar(Math.cos(.576)).setY(Math.sin(.576)) }, uSkyC: { value: v3() }, uLanC: { value: v3() }, uLanP: { value: v3() }, uAmb: { value: new T.Vector3(.004, .005, .008) },
      uLanS: { value: this.lanRT.texture }, uCA: { value: this.slots[0].rt.texture }, uCB: { value: this.slots[1].rt.texture }, uCC: { value: this.slots[2].rt.texture }, uCD: { value: this.slots[3].rt.texture }, uSlot: { value: [-1, -1, -1, -1] }, uCamZ: { value: 0 }, uSlotP: { value: arr(4, v3) }, uSecG: { value: arr(7, v3) },
      uSunM: { value: this.sunRT.texture }, uTorM: { value: this.torRT.texture }, uSunMat: { value: new T.Matrix4() }, uTorMat: { value: new T.Matrix4() }, uTorC: { value: v3() }, uTorP: { value: v3() }, uTorD: { value: v3() },
      uDoor: { value: arr(8, () => new T.Vector4()) }, uDoorB: { value: arr(8, () => new T.Vector4()) }, uPortD: { value: new Int32Array(28).fill(-1) }, uPortZ: { value: new Int32Array(28).fill(0) },
      uAvg: { value: arr(7, v3) }, uAvg2: { value: arr(7, () => new T.Vector2()) }, uFlash: { value: 0 },
    };
    const cc = (rt, near) => { const c = new T.CubeCamera(near, 12, rt); c.coordinateSystem = null; return c; };
    this.lanCam = cc(this.lanRT, .05); this.lanCam.layers.disableAll(); this.lanCam.layers.enable(1); this.lanCam.layers.enable(2);
    for (const s of this.slots) { s.cam = cc(s.rt, .1); s.cam.layers.disableAll(); s.cam.layers.enable(2); }
    for (const c of [this.lanCam, ...this.slots.map(s => s.cam)]) c.traverse(o => o.layers.mask = c.layers.mask);
    this.distM = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.DYN_V, fragmentShader: SH.DIST_F, uniforms: { uO: { value: v3() } }, side: T.DoubleSide });
    this.depM = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.DYN_V, fragmentShader: SH.DEPTH_F, side: T.DoubleSide });
    this.sunCam = new T.OrthographicCamera(-6, 6, 5, -5, .5, 24); this.sunCam.layers.set(2);
    this.torCam = new T.PerspectiveCamera(62, 1, .12, 14); this.torCam.layers.disableAll(); this.torCam.layers.enable(1); this.torCam.layers.enable(2);
    // full-screen passes
    const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.fsS = new T.Scene(); this.fsM = new T.Mesh(tri); this.fsM.frustumCulled = false; this.fsS.add(this.fsM); this.fsC = new T.Camera();
    const fm = (f, u) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.FS_V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.downM = fm(SH.DOWN_F, { t: { value: null }, px: { value: new T.Vector2() }, th: { value: 0 } }); this.upM = fm(SH.UP_F, { t: { value: null }, t2: { value: null }, px: { value: new T.Vector2() } });
    this.P = { t: { value: null }, tb: { value: null }, uTime: this.G.uTime, uExp: { value: 1 }, uFear: { value: 0 }, uGrain: { value: .055 }, uBlack: { value: 0 }, uBlur: { value: 0 }, uRed: { value: 0 }, uHide: { value: 0 }, uRes: { value: new T.Vector2() } };
    this.finM = fm(SH.FINAL_F, this.P); this.scale = 1; this.dyn = []; this.stat = []; this.castM = []; this.useLan = false; this.useTorch = false;
  }
  resize() {
    const w = Math.max(320, innerWidth), h = Math.max(180, innerHeight), d = Math.min(devicePixelRatio || 1, this.q.dpr) * this.scale;
    this.r.setPixelRatio(1); const W = Math.round(w * d) & ~1, H = Math.round(h * d) & ~1; if (this.W === W && this.H === H) return; this.W = W; this.H = H;
    this.r.setSize(W, H, false); this.cam.aspect = w / h; const v = w / h > 1 ? 68 : 84; this.baseFov = v; this.cam.fov = v; this.cam.updateProjectionMatrix();
    if (this.main) { this.main.dispose(); for (const a of this.chain) { a.dispose(); } for (const a of this.ups) a.dispose(); }
    const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false };
    this.main = new T.WebGLRenderTarget(W, H, { ...o, samples: this.q.ms, depthBuffer: true }); this.chain = []; this.ups = []; let a = W >> 1, b = H >> 1;
    for (let i = 0; i < 5; i++) { this.chain.push(new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...o, depthBuffer: false })); if (i < 4) this.ups.push(new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...o, depthBuffer: false })); a >>= 1; b >>= 1; }
    this.P.uRes.value.set(W, H);
  }
  async load(onp) {
    const total = 1; const got = {}; const sizes = {}; const W = this.W_ = await grab('world.json', 'json');
    const rep = () => { let s = 0; for (const k in got) s += got[k]; onp(Math.min(.62, s / (W.bytes || 2.6e7) * .62), 'Ouverture de la maison'); };
    const g = (u) => grab(u, 'bin', n => { got[u] = n; rep(); });
    const pics = Promise.all(W.sheets.map(g)), lmb = Promise.all(W.lm.map(L => Promise.all(L.map(g)))); pics.catch(() => 0); lmb.catch(() => 0); this.bin = await g('world.bin'); this.G.uRng.value = W.rng;
    W.avg.forEach((a, i) => { this.G.uAvg.value[i].set(a[1], a[2], 0); this.G.uAvg2.value[i].set(a[3], a[4]); });
    for (const [z, p] of Object.entries(W.plan.lamps)) this.G.uLampP.value[z].fromArray(p); for (let z = 0; z < 7; z++) { const s = W.plan.sec[z]; if (s) this.G.uSecP.value[z].set(s[0], s[1], s[2]); else this.G.uSecP.value[z].set(0, -50, 0); this.G.uSecG.value[z].copy(this.G.uSecP.value[z]); }
    // textures
    const keys = new Map(); const want = (e, k) => { if (e && !keys.has(e[0])) { e.k = k; keys.set(e[0], e); } }; for (const m of Object.values(W.mats)) { want(m.d, 0); want(m.n, 1); want(m.r, 2); }
    const aniso = Math.min(8, this.r.capabilities.getMaxAnisotropy()); const texs = new Map(); let done = 0; const list = [...keys.values()];
    const raw = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, type = (n) => ({ type: n.endsWith('.jpg') ? 'image/jpeg' : 'image/webp' });
    const tex = (im, repeat) => { const t = new T.Texture(im); t.flipY = false; t.premultiplyAlpha = false; t.wrapS = t.wrapT = repeat ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.generateMipmaps = repeat; t.minFilter = repeat ? T.LinearMipmapLinearFilter : T.LinearFilter; t.anisotropy = repeat ? aniso : 1; t.needsUpdate = true; this.r.initTexture(t); const w = im.width, h = im.height; im.close(); t.image = { width: w, height: h }; return t; };
    const sb = await pics, bySheet = W.sheets.map((_, k) => list.filter(e => e[1] === k)); let qi = 0;
    const work = async () => { while (qi < sb.length) { const k = qi++; const big = await createImageBitmap(new Blob([sb[k]], type(W.sheets[k])), raw); sb[k] = null; for (const e of bySheet[k]) { const px = e[4], w = Math.max(128, px * this.q.tex[e.k] | 0); texs.set(e[0], tex(await createImageBitmap(big, e[2], e[3], px, px, w === px ? raw : { ...raw, resizeWidth: w, resizeHeight: w, resizeQuality: 'medium' }), true)); done++; onp(.62 + .28 * done / list.length, 'Peinture des murs'); } big.close(); } };
    await Promise.all([work(), work()]); this.texs = texs;
    const lms = []; for (const L of await lmb) lms.push(await Promise.all(L.map(async b => tex(await createImageBitmap(new Blob([b], type('.webp')), raw), false)))); this.lms = lms; onp(.93, 'Allumage des lampes');
    // static meshes
    for (const d of W.stat) this.addStatic(d, null); for (const d of W.pan) this.addStatic(d, lms[d.z]);
    for (const [z, d] of Object.entries(W.cast)) { const ge = this.geo(d, true); const m = new T.Mesh(ge, this.distM); m.layers.set(1); m.matrixAutoUpdate = false; m.zone = +z; this.scene.add(m); this.castM[z] = m; }
    this.panes(); onp(.96, 'Mamie se réveille'); return W;
  }
  geo(d, bare) {
    const b = this.bin, g = new T.BufferGeometry(), n = d.nv; const dec = (o, k, s, lo, r) => { const a = new Uint16Array(b, o, n * s), f = new Float32Array(n * k); for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) f[i * k + c] = lo[c] + a[i * s + c] / 65535 * r[c]; return new T.BufferAttribute(f, k); };
    g.setAttribute('position', dec(d.p, 3, 4, d.pl, d.pr)); const I = n > 65535 ? new Uint32Array(b, d.i, d.ni) : new Uint16Array(b, d.i, d.ni); g.setIndex(new T.BufferAttribute(I, 1));
    if (bare) { g.setAttribute('normal', new T.BufferAttribute(new Int8Array(n * 4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Uint8Array(n * 4), 2, false)); g.attributes.uv = new T.BufferAttribute(new Uint8Array(n * 2), 2); g.computeBoundingSphere(); return g; }
    g.setAttribute('normal', new T.BufferAttribute(new Int8Array(b, d.n, n * 4), 4, true)); g.setAttribute('uv', dec(d.u, 2, 2, d.ul, d.ur));
    if (d.l !== undefined) { const ib = new T.InterleavedBuffer(new Uint8Array(b, d.l, n * 8), 8); g.setAttribute('aL1', new T.InterleavedBufferAttribute(ib, 4, 0, true)); g.setAttribute('aL2', new T.InterleavedBufferAttribute(ib, 4, 4, true)); }
    if (d.lm !== undefined) g.setAttribute('aLm', new T.BufferAttribute(new Uint16Array(b, d.lm, n * 2), 2, true));
    if (d.j !== undefined) { g.setAttribute('skinIndex', new T.BufferAttribute(new Uint8Array(b, d.j, n * 4), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(new Uint8Array(b, d.w, n * 4), 4, true)); }
    if (d.d1 !== undefined) { g.setAttribute('aD1', new T.BufferAttribute(new Float32Array(b, d.d1, n * 3), 3)); g.setAttribute('aD2', new T.BufferAttribute(new Float32Array(b, d.d2, n * 3), 3)); }
    g.computeBoundingSphere(); return g;
  }
  uni(m, extra) {
    const M = this.W_.mats[m], t = (e) => e ? this.texs.get(e[0]) : this.white;
    return { ...this.G, tD: { value: t(M.d) }, tN: { value: t(M.n) }, tR: { value: t(M.r) }, uTint: { value: new T.Vector3(...M.tint) }, uRf: { value: M.rf }, uMetal: { value: M.metal === null ? (M.r ? -1 : 0) : M.metal }, uHasN: { value: M.n ? 1 : 0 }, uHasR: { value: M.r ? 1 : 0 }, uEmi: { value: 0 }, uWet: { value: 0 }, ...extra };
  }
  mat(vs, fs, uniforms, o = {}) { return new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, ...o }); }
  addStatic(d, lm) {
    const M = this.W_.mats[d.m]; let m; const zu = { value: d.z };
    if (M.k === 'bulb') m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.G, uZoneD: zu, uKind: { value: 1 }, uCol: { value: new T.Vector3() }, uGlow: { value: 1 } });
    else if (M.k === 'flame') m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.G, uZoneD: zu, uKind: { value: 2 }, uCol: { value: new T.Vector3(7, 3.1, .9) } });
    else if (M.k === 'glass') m = this.mat(SH.DYN_V, SH.GLASS_F, { ...this.G, uZoneD: zu }, { transparent: true, depthWrite: false });
    else { const u = this.uni(d.m, { uZone: zu, uHi: { value: 0 }, tL1: { value: lm ? lm[0] : this.white }, tL2: { value: lm ? lm[1] : this.white } }); u.uTint.value.multiply(new T.Vector3(...d.t)); m = this.mat(SH.STATIC_V(!!lm), SH.STATIC_F(!!lm), u, { side: d.m.includes('|') || d.m === '@velvet' ? T.DoubleSide : T.FrontSide }); }
    const g = this.geo(d); const o = new T.Mesh(g, m); o.matrixAutoUpdate = false; o.zone = d.z; o.kind = M.k; o.mname = d.m; this.scene.add(o); this.stat.push(o); if (d.mv !== undefined) (this.mv[d.mv] ??= []).push(o); return o;
  }
  // drawers, doors and lids of the furniture: a = 0 closed, 1 open
  moveTo(k, a) {
    const q = this.W_.plan.mv[k], r = q.rot * Math.PI / 180, M = new T.Matrix4(), A = new T.Matrix4(); if (q.kind === 'slide') M.makeTranslation(Math.sin(r) * q.amt * a, 0, Math.cos(r) * q.amt * a);
    else { M.makeTranslation(...q.piv); A.makeRotationAxis(q.kind === 'turn' ? new T.Vector3(0, 1, 0) : new T.Vector3(Math.cos(r), 0, -Math.sin(r)), q.amt * a * Math.PI / 180); M.multiply(A).multiply(A.makeTranslation(-q.piv[0], -q.piv[1], -q.piv[2])); }
    for (const o of this.mv[k] || []) { o.matrix.copy(M); o.matrixWorldNeedsUpdate = true; }
  }
  light(k, v) { for (const o of this.mv[k] || []) if (o.material.uniforms.uHi) o.material.uniforms.uHi.value = v; }
  panes() {
    const P = this.W_.plan; this.paneM = [];
    for (const [z, ax, c, a, y, nb] of P.windows) { const m = this.mat(SH.PANE_V, SH.PANE_F, { ...this.G, uZoneD: { value: z } }, { side: T.DoubleSide }); const o = new T.Mesh(new T.PlaneGeometry(P.WW, P.WH), m); const h = y + P.WS + P.WH / 2; if (ax === 'x') { o.position.set(c + .03, h, a); o.rotation.y = -Math.PI / 2; } else { o.position.set(a, h, c + .03); o.rotation.y = Math.PI; } o.zone = z; this.scene.add(o); this.stat.push(o); this.paneM.push(o); }
    // glow sprites for lamps
  }
  // movable object made of a named part
  make(name, opt = {}) {
    const g = new T.Group(); const zu = { value: opt.zone ?? 0 }, hi = { value: 0 }, gl = { value: 0 }, wall = { value: new T.Vector4(-1, 0, 0, 0) }, side = { value: [0, 0] }; if (opt.wall) { wall.value.set(opt.wall[0], opt.wall[1], 0, 0); side.value = opt.side; } g.uz = zu; g.uhi = hi; g.ugl = gl; g.glow = [];
    for (const d of this.W_.dyn[name]) { const M = this.W_.mats[d.m]; let m; if (M.k === 'glass') continue;
      if (M.k === 'bulb' || M.k === 'flame') { m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.G, uZoneD: zu, uKind: { value: 2 }, uCol: { value: new T.Vector3(6, 2.6, .7) } }); g.glow.push(m); } else m = this.mat(SH.DYN_V, SH.DYN_F(''), this.uni(d.m, { uZoneD: zu, uHi: hi, uWall: wall, uSide: side, uAlphaT: { value: 0 }, uSkin: { value: 0 }, uGl: gl }), { side: T.DoubleSide });
      const o = new T.Mesh(this.gcache(name, d), m); if (opt.cast !== false) o.layers.enable(2); g.add(o); }
    this.scene.add(g); return g;
  }
  gcache(n, d) { this._gc ??= new Map(); const k = n + d.m; if (!this._gc.has(k)) this._gc.set(k, this.geo(d)); return this._gc.get(k); }
  setVisible(set) { for (const o of this.stat) o.visible = set.has(o.zone); this.visSet = set; }
  compile() { for (const o of this.stat) o.visible = true; this.r.compile(this.scene, this.cam); }
  cube(cam, pos, mat) { cam.position.copy(pos); cam.updateMatrixWorld(true); mat.uniforms.uO.value.copy(pos); this.scene.overrideMaterial = mat; this.r.setClearColor(0xffffff, 1); cam.update(this.r, this.scene); this.scene.overrideMaterial = null; }
  pass(m, rt) { this.fsM.material = m; this.r.setRenderTarget(rt); this.r.render(this.fsS, this.fsC); }
  render(o) {
    const r = this.r, G = this.G; r.info.reset(); this.scene.updateMatrixWorld(); const vis = this.visSet;
    // moving shadows only
    const st = this.stat, sv = st.map(s => s.visible); for (const s of st) s.visible = false;
    if (this.useLan) { for (const c of this.castM) c.visible = this.lanZones.has(c.zone); this.cube(this.lanCam, G.uLanP.value, this.distM); }
    for (const c of this.castM) c.visible = false;
    // every lit room in view keeps its own shadow map, so shadows never appear or vanish when walking through a door
    for (const q of this.slots) if (q.z >= 0 && !this.want.includes(q.z)) q.z = -1;
    for (const z of this.want) if (!this.slots.some(q => q.z === z)) { const q = this.slots.find(a => a.z < 0); if (!q) break; q.z = z; q.dirty = true; }
    this.slots.forEach((q, i) => { G.uSlot.value[i] = q.z; if (q.z >= 0 && (q.dirty || q.late || this.dirtyZ.has(q.z))) { if (!q.dirty && this.want.indexOf(q.z) > 1 && (this.odd_ & 1)) { q.late = true; return; } q.dirty = q.late = false; G.uSlotP.value[i].copy(G.uLampP.value[q.z]); this.cube(q.cam, G.uSlotP.value[i], this.distM); } }); this.dirtyZ.clear(); this.odd_ = (this.odd_ | 0) + 1; // rooms further away: every other picture is enough
    if (G.uSunC.value.z > .002) { const c = this.sunCam, p = this.cam.position; c.position.copy(p).addScaledVector(G.uSunD.value, 11); c.up.set(0, 1, 0); c.lookAt(p); c.updateMatrixWorld(); G.uSunMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.scene.overrideMaterial = this.depM; r.setClearColor(0xffffff, 1); r.setRenderTarget(this.sunRT); r.render(this.scene, c); this.scene.overrideMaterial = null; }
    if (this.useTorch) { const c = this.torCam; c.position.copy(G.uTorP.value); c.up.set(0, 1, 0); c.lookAt(c.position.x + G.uTorD.value.x, c.position.y + G.uTorD.value.y, c.position.z + G.uTorD.value.z); c.updateMatrixWorld(); G.uTorMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); for (const k of this.castM) k.visible = vis.has(k.zone); this.scene.overrideMaterial = this.depM; r.setClearColor(0xffffff, 1); r.setRenderTarget(this.torRT); r.render(this.scene, c); this.scene.overrideMaterial = null; }
    for (const c of this.castM) c.visible = false; st.forEach((s, i) => s.visible = sv[i]);
    r.setClearColor(0x000000, 1); r.setRenderTarget(this.main); r.render(this.scene, this.cam);
    // glow
    let src = this.main.texture, w = this.W, h = this.H; this.downM.uniforms.th.value = .55; for (const c of this.chain) { this.downM.uniforms.t.value = src; this.downM.uniforms.px.value.set(1 / w, 1 / h); this.pass(this.downM, c); this.downM.uniforms.th.value = 0; src = c.texture; w = c.width; h = c.height; }
    for (let i = 3; i >= 0; i--) { this.upM.uniforms.t.value = src; this.upM.uniforms.t2.value = this.chain[i].texture; this.upM.uniforms.px.value.set(1 / this.chain[i + 1].width, 1 / this.chain[i + 1].height); this.pass(this.upM, this.ups[i]); src = this.ups[i].texture; }
    this.P.t.value = this.main.texture; this.P.tb.value = src; this.pass(this.finM, null);
  }
}
export { T };
