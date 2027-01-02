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
const tmpV = new T.Vector3();
export const QUAL = { leger: { dpr: 1.0, tex: [.5, .5, .5], cube: 256, lc: 192, ms: 0 }, normal: { dpr: 1.5, tex: [.75, .65, .5], cube: 512, lc: 320, ms: 4 }, beau: { dpr: 2.1, tex: [.88, .72, .5], cube: 768, lc: 448, ms: 4 } };

export class Engine {
  constructor(canvas, quality) {
    this.q = QUAL[quality] || QUAL.normal; this.canvas = canvas;
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false, stencil: false });
    r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.autoClear = true; r.info.autoReset = false;
    this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = true;
    this.cam = new T.PerspectiveCamera(72, 2, .06, 40); this.cam.rotation.order = 'YXZ'; this.cam.layers.set(0);
    const v3 = () => new T.Vector3(), arr = (n, f) => Array.from({ length: n }, f);
    const blank = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blank.needsUpdate = true; this.white = blank;
    // shadow maps: six directions per light in one pile of pictures, a single number per point
    const pile = (n, k) => { const a = new T.WebGLArrayRenderTarget(n, n, k, { type: T.HalfFloatType, format: T.RedFormat, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: true }); return a; };
    this.lanRT = pile(this.q.cube, 6); this.lampRT = pile(this.q.lc, 24); this.slots = [0, 1, 2, 3].map(() => ({ z: -1, sig: new Float64Array(6).fill(-1), p: v3() })); this.want = []; this.mv = [];
    const depth = (n) => new T.WebGLRenderTarget(n, n, { type: T.FloatType, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
    this.sunRT = depth(1024); this.torRT = depth(1024);
    this.G = {
      uTime: { value: 0 }, uRng: { value: 4 }, uDecay: { value: 0 }, uMist: { value: 1 }, uLampC: { value: arr(SH.NZ, v3) }, uLampP: { value: arr(SH.NZ, v3) }, uSecC: { value: arr(SH.NZ, v3) }, uSecP: { value: arr(SH.NZ, v3) },
      uSunC: { value: v3() }, uSunD: { value: new T.Vector3(.62, 0, .78).normalize().multiplyScalar(Math.cos(.576)).setY(Math.sin(.576)) }, uSkyC: { value: v3() }, uLanC: { value: v3() }, uLanP: { value: v3() }, uAmb: { value: new T.Vector3(.004, .005, .008) },
      uSlot: { value: new Int32Array(4).fill(-1) }, uFace: { value: new Int32Array(4) }, uLanF: { value: arr(6, v3) }, uCamZ: { value: 0 }, uSlotP: { value: arr(4, v3) }, uSecG: { value: arr(SH.NZ, v3) },
      uSunMat: { value: new T.Matrix4() }, uTorMat: { value: new T.Matrix4() }, uTorC: { value: v3() }, uTorP: { value: v3() }, uTorD: { value: v3() },
      uDoor: { value: arr(SH.ND, () => new T.Vector4()) }, uDoorB: { value: arr(SH.ND, () => new T.Vector4()) }, uPortD: { value: new Int32Array(SH.NZ * 8).fill(-1) }, uPortZ: { value: new Int32Array(SH.NZ * 8).fill(0) },
      uAvg: { value: arr(SH.NZ, v3) }, uAvg2: { value: arr(SH.NZ, () => new T.Vector2()) }, uFlash: { value: 0 },
    };
    this.GS = { uLanS: { value: this.lanRT.texture }, uCS: { value: this.lampRT.texture }, uSunM: { value: this.sunRT.texture }, uTorM: { value: this.torRT.texture } };
    // the shared settings block (see BLOCK in shaders.js)
    let o = 0; this.pk = SH.BLOCK.map(([n, k, c]) => { if (k !== 'f' && k !== 'i') o = (o + 3) & ~3; const at = o; o += k === 'f' || k === 'i' ? 1 : k === 'm4' ? 16 : 4 * (typeof c === 'number' ? Math.max(1, c) : 1); return [this.G[n], k, at, k === 'v3f' && c ? this.G[c] : null]; }); o = (o + 3) & ~3;
    this.ubF = new Float32Array(o); this.ubI = new Int32Array(this.ubF.buffer); const gl = this.gl = r.getContext(); this.ub = gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER, this.ub); gl.bufferData(gl.UNIFORM_BUFFER, this.ubF, gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, this.ub);
    // the six directions of a shadow map, same order as cubeF() in shaders.js
    this.face = [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]]].map(([f, u]) => { const F = new T.Vector3(...f), U = new T.Vector3(...u), R = new T.Vector3().crossVectors(F, U); return { F, U, R, q: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(R, U, F.clone().negate())) }; });
    const fc = (near) => { const c = new T.PerspectiveCamera(90, 1, near, 12); c.layers.enableAll(); return c; }; this.lanCam = fc(.05); this.lampCam = fc(.1); this.lanN = 0; this.lanOn = false; this.cl = [];
    this.shS = new T.Scene(); this.shS.matrixWorldAutoUpdate = false; this.scene.matrixWorldAutoUpdate = false; this.SG = new T.Group(); this.SG.matrixAutoUpdate = false; this.scene.add(this.SG);
    this.distM = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.SHADOW_V, fragmentShader: SH.DIST_F, uniforms: { uO: { value: v3() }, uDead: { value: 0 } }, side: T.DoubleSide });
    this.depM = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.SHADOW_V, fragmentShader: SH.DEPTH_F, uniforms: { uDead: { value: 0 } }, side: T.DoubleSide });
    this.sunCam = new T.OrthographicCamera(-6, 6, 5, -5, .5, 24); this.sunCam.layers.enableAll(); this.sunSig = 0;
    this.torCam = new T.PerspectiveCamera(62, 1, .12, 14); this.torCam.layers.enableAll();
    // full-screen passes
    const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.fsS = new T.Scene(); this.fsM = new T.Mesh(tri); this.fsM.frustumCulled = false; this.fsS.add(this.fsM); this.fsC = new T.Camera();
    const fm = (f, u) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SH.FS_V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.downM = fm(SH.DOWN_F, { t: { value: null }, px: { value: new T.Vector2() }, th: { value: 0 } }); this.upM = fm(SH.UP_F, { t: { value: null }, t2: { value: null }, px: { value: new T.Vector2() } });
    this.P = { t: { value: null }, tb: { value: null }, uTime: this.G.uTime, uExp: { value: 1 }, uFear: { value: 0 }, uGrain: { value: .012 }, uBlack: { value: 0 }, uBlur: { value: 0 }, uRed: { value: 0 }, uHide: { value: 0 }, uHideK: { value: new T.Vector3() }, uRes: { value: new T.Vector2() } };
    this.finM = fm(SH.FINAL_F, this.P); this.scale = 1; this.dyn = []; this.stat = []; this.castM = []; this.useLan = false; this.useTorch = false;
  }
  resize() {
    const w = Math.max(320, innerWidth), h = Math.max(180, innerHeight), d = Math.min(devicePixelRatio || 1, this.q.dpr) * this.scale;
    this.r.setPixelRatio(1); const W = Math.round(w * d) & ~1, H = Math.round(h * d) & ~1; if (this.W === W && this.H === H) return; this.W = W; this.H = H;
    this.r.setSize(W, H, false); this.cam.aspect = w / h; const v = w / h > 1 ? 68 : 84; this.baseFov = v; this.cam.fov = v; this.cam.updateProjectionMatrix();
    if (this.main) { this.main.dispose(); for (const a of this.chain) { a.dispose(); } for (const a of this.ups) a.dispose(); }
    const o = { type: T.UnsignedInt101111Type, format: T.RGBFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false };
    this.main = new T.WebGLRenderTarget(W, H, { ...o, samples: this.q.ms, depthBuffer: true }); this.chain = []; this.ups = []; let a = W >> 1, b = H >> 1;
    for (let i = 0; i < 5; i++) { this.chain.push(new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...o, depthBuffer: false })); if (i < 4) this.ups.push(new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...o, depthBuffer: false })); a >>= 1; b >>= 1; }
    this.P.uRes.value.set(W, H);
  }
  async load(onp) {
    const total = 1; const got = {}; const sizes = {}; const W = this.W_ = await grab('world.json', 'json');
    const rep = () => { let s = 0; for (const k in got) s += got[k]; onp(Math.min(.62, s / (W.bytes || 2.6e7) * .62), 'Ouverture de la maison'); };
    const g = (u) => grab(u, 'bin', n => { got[u] = n; rep(); });
    const pics = Promise.all(W.sheets.map(g)), lmb = Promise.all(W.lm.map(L => Promise.all(L.map(g)))); const her = this.herFiles(g); pics.catch(() => 0); lmb.catch(() => 0); her.catch(() => 0); const z = await g('world.bin'), hd = new Uint8Array(z, 0, 2); this.bin = hd[0] === 31 && hd[1] === 139 ? await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : z; /* kept compressed: half the download */ this.G.uRng.value = W.rng;
    W.avg.forEach((a, i) => { this.G.uAvg.value[i].set(a[1], a[2], 0); this.G.uAvg2.value[i].set(a[3], a[4]); });
    for (const [z, p] of Object.entries(W.plan.lamps)) this.G.uLampP.value[z].fromArray(p); for (let z = 0; z < SH.NZ; z++) { const s = W.plan.sec[z]; if (s) this.G.uSecP.value[z].set(s[0], s[1], s[2]); else this.G.uSecP.value[z].set(0, -50, 0); this.G.uSecG.value[z].copy(this.G.uSecP.value[z]); }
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
    for (const [z, d] of Object.entries(W.cast)) { const ge = this.geo(d, true); const m = new T.Mesh(ge, this.distM); m.matrixAutoUpdate = false; m.zone = +z; this.castM[z] = m; }
    this.panes(); onp(.95, 'Mamie se réveille'); await this.herBody(await her); return W;
  }
  // Mamie has her own files: every part in two states, and the pictures of both
  async herFiles(g) { const J = await grab('mamie/mamie.json', 'json'), n = Object.keys(J.tex), [bin, ...pic] = await Promise.all([g('mamie/mamie.bin'), ...n.map(k => g('mamie/m_' + k + '.webp'))]); return { J, bin, n, pic }; }
  async herBody({ J, bin: b, n, pic }) {
    const raw = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, tx = {}, an = Math.min(8, this.r.capabilities.getMaxAnisotropy()); let qi = 0;
    const work = async () => { while (qi < n.length) { const i = qi++, [w, h] = J.tex[n[i]], k = w < 300 ? 1 : this.q.tex[/_n[ab]?$/.test(n[i]) ? 1 : 0], im = await createImageBitmap(new Blob([pic[i]], { type: 'image/webp' }), k === 1 ? raw : { ...raw, resizeWidth: w * k | 0, resizeHeight: h * k | 0, resizeQuality: 'medium' }); pic[i] = null; const t = new T.Texture(im); t.flipY = false; t.premultiplyAlpha = false; t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = an; t.needsUpdate = true; this.r.initTexture(t); t.image = { width: im.width, height: im.height }; im.close(); tx[n[i]] = t; } };
    await Promise.all([work(), work()]);
    const F = (o, c, k) => new T.BufferAttribute(new Float32Array(b, o, k * c), c), N = (o, k) => new T.BufferAttribute(new Int8Array(b, o, k * 4), 4, true), U = (o, k, norm) => new T.BufferAttribute(new Uint8Array(b, o, k * 4), 4, norm);
    const geo = (s) => { const k = s.nv, g = new T.BufferGeometry(); g.setAttribute('position', F(s.p, 3, k)); g.setAttribute('aPB', F(s.pb, 3, k)); g.setAttribute('skinIndex', U(s.j, k)); g.setAttribute('skinWeight', U(s.w, k, true)); g.setIndex(new T.BufferAttribute(new Uint16Array(b, s.i, s.ni), 1)); if (s.u !== undefined) { g.setAttribute('normal', N(s.n, k)); g.setAttribute('aNB', N(s.nb, k)); g.setAttribute('uv', F(s.u, 2, k)); } if (s.d1 !== undefined) g.setAttribute('aD1', F(s.d1, 3, k)); g.computeBoundingSphere(); return g; };
    for (const s of J.subs) s.geo = geo(s); this.M_ = { bones: J.bones, subs: J.subs, tx, shadow: geo(J.shadow) };
  }
  geo(d, bare) {
    const b = this.bin, g = new T.BufferGeometry(), n = d.nv; const dec = (o, k, s, lo, r) => { const a = new Uint16Array(b, o, n * s), f = new Float32Array(n * k); for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) f[i * k + c] = lo[c] + a[i * s + c] / 65535 * r[c]; return new T.BufferAttribute(f, k); };
    g.setAttribute('position', dec(d.p, 3, 4, d.pl, d.pr)); const I = n > 65535 ? new Uint32Array(b, d.i, d.ni) : new Uint16Array(b, d.i, d.ni); g.setIndex(new T.BufferAttribute(I, 1));
    if (bare) { g.setAttribute('normal', new T.BufferAttribute(new Int8Array(n * 4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Uint8Array(n * 4), 2, false)); g.attributes.uv = new T.BufferAttribute(new Uint8Array(n * 2), 2); g.computeBoundingSphere(); return g; }
    g.setAttribute('normal', new T.BufferAttribute(new Int8Array(b, d.n, n * 4), 4, true)); g.setAttribute('uv', dec(d.u, 2, 2, d.ul, d.ur));
    if (d.l !== undefined) { const ib = new T.InterleavedBuffer(new Uint8Array(b, d.l, n * 8), 8); g.setAttribute('aL1', new T.InterleavedBufferAttribute(ib, 4, 0, true)); g.setAttribute('aL2', new T.InterleavedBufferAttribute(ib, 4, 4, true)); }
    if (d.lm !== undefined) g.setAttribute('aLm', new T.BufferAttribute(new Uint16Array(b, d.lm, n * 2), 2, true));
    g.computeBoundingSphere(); return g;
  }
  uni(m, extra) {
    const M = this.W_.mats[m], t = (e) => e ? this.texs.get(e[0]) : this.white;
    return { ...this.GS, tD: { value: t(M.d) }, tN: { value: t(M.n) }, tR: { value: t(M.r) }, uTint: { value: new T.Vector3(...M.tint) }, uRf: { value: M.rf }, uMetal: { value: M.metal === null ? (M.r ? -1 : 0) : M.metal }, uHasN: { value: M.n ? 1 : 0 }, uHasR: { value: M.r ? 1 : 0 }, uEmi: { value: 0 }, uWet: { value: 0 }, ...extra };
  }
  mat(vs, fs, uniforms, o = {}) { return new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, ...o }); }
  addStatic(d, lm) {
    const M = this.W_.mats[d.m]; let m; const zu = { value: d.z };
    if (M.k === 'bulb') m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.GS, uZoneD: zu, uKind: { value: 1 }, uCol: { value: new T.Vector3() }, uGlow: { value: 1 } });
    else if (M.k === 'flame') m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.GS, uZoneD: zu, uKind: { value: 2 }, uCol: { value: new T.Vector3(7, 3.1, .9) } });
    else if (M.k === 'glass') m = this.mat(SH.DYN_V, SH.GLASS_F, { ...this.GS, uZoneD: zu }, { transparent: true, depthWrite: false });
    else { const u = this.uni(d.m, { uZone: zu, uHi: { value: 0 }, tL1: { value: lm ? lm[0] : this.white }, tL2: { value: lm ? lm[1] : this.white } }); u.uTint.value.multiply(new T.Vector3(...d.t)); m = this.mat(SH.STATIC_V(!!lm), SH.STATIC_F(!!lm), u, { side: d.m.includes('|') || d.m === '@velvet' ? T.DoubleSide : T.FrontSide }); }
    const g = this.geo(d); const o = new T.Mesh(g, m); o.matrixAutoUpdate = false; o.zone = d.z; o.kind = M.k; o.mname = d.m; if (d.mv === undefined) o.bb = [...d.pl, d.pl[0] + d.pr[0], d.pl[1] + d.pr[1], d.pl[2] + d.pr[2]]; this.SG.add(o); this.stat.push(o); if (d.mv !== undefined) (this.mv[d.mv] ??= []).push(o); return o;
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
    const F = P.front; /* and the glass above the front door */ for (const [z, ax, c, a, y, nb, ws, ww, wh, sd] of [...P.windows, [3, 'z', F.z, F.x, 0, 0, F.h, F.w, .42, -1]]) { const m = this.mat(SH.PANE_V, SH.PANE_F, { ...this.GS, uZoneD: { value: z } }, { side: T.DoubleSide }); const o = new T.Mesh(new T.PlaneGeometry(ww, wh), m); const h = y + ws + wh / 2, e = c - sd * .03; if (ax === 'x') { o.position.set(e, h, a); o.rotation.y = sd * Math.PI / 2; } else { o.position.set(a, h, e); o.rotation.y = sd > 0 ? 0 : Math.PI; } o.zone = z; this.SG.add(o); this.stat.push(o); this.paneM.push(o); }
    // glow sprites for lamps
  }
  // movable object made of a named part
  make(name, opt = {}) {
    const g = new T.Group(); const zu = { value: opt.zone ?? 0 }, hi = { value: 0 }, gl = { value: 0 }, wall = { value: new T.Vector4(-1, 0, 0, 0) }, side = { value: [0, 0] }; if (opt.wall) { wall.value.set(opt.wall[0], opt.wall[1], 0, 0); side.value = opt.side; } g.uz = zu; g.uhi = hi; g.ugl = gl; g.glow = [];
    for (const d of this.W_.dyn[name]) { const M = this.W_.mats[d.m]; let m; if (M.k === 'glass' && !opt.glass) continue;
      if (M.k === 'bulb' || M.k === 'flame') { m = this.mat(SH.DYN_V, SH.GLOW_F, { ...this.GS, uZoneD: zu, uKind: { value: 2 }, uCol: { value: new T.Vector3(6, 2.6, .7) } }); g.glow.push(m); } else if (M.k === 'glass') m = this.mat(SH.DYN_V, SH.GLASS_F, { ...this.GS, uZoneD: zu }, { transparent: true, depthWrite: false, side: T.DoubleSide }); else m = this.mat(SH.DYN_V, SH.DYN_F(''), this.uni(d.m, { uZoneD: zu, uHi: hi, uWall: wall, uSide: side, uSkin: { value: 0 }, uGl: gl }), { side: T.DoubleSide });
      const o = new T.Mesh(this.gcache(name, d), m); o.mname = d.m; if (opt.cast !== false && M.k !== 'glass') o.layers.enable(2); g.add(o); }
    this.scene.add(g); return g;
  }
  gcache(n, d) { this._gc ??= new Map(); const k = n + d.m; if (!this._gc.has(k)) this._gc.set(k, this.geo(d)); return this._gc.get(k); }
  // rooms: what part of the screen each visible room can cover
  setVisible(rooms, onScreen, all) { for (const o of this.stat) { const R = onScreen ? rooms.get(o.zone) : rooms.has(o.zone), b = o.bb; o.visible = !!R && (!b || !onScreen || R === all || !!onScreen(b[0], b[1], b[2], b[3], b[4], b[5], R)); } this.visSet = rooms; }
  compile() { for (const o of this.stat) o.visible = true; this.r.compile(this.scene, this.cam); }
  // draws everything once behind the loading screen, so that nothing has to be prepared in the middle of the game
  warm() {
    const keep = []; this.scene.traverse(o => { if (o === this.scene) return; keep.push([o, o.visible, o.frustumCulled]); o.visible = true; o.frustumCulled = false; }); const G = this.G, s = G.uSunC.value.z; G.uSunC.value.z = 1; this.useLan = this.useTorch = true; this.lanZones = new Set(SH.ALLZ); this.visSet ??= this.lanZones; this.want = [0, 1, 2, 3]; this.render(); this.want = []; this.useLan = this.useTorch = this.lanOn = false; G.uSunC.value.z = s; this.sunSig = 0; for (const q of this.slots) { q.z = -1; q.sig.fill(-1); } for (const [o, v, f] of keep) { o.visible = v; o.frustumCulled = f; }
  }
  // every movable thing that can throw a shadow, with a counter that changes when it moves
  casters() {
    const L = this.cl; L.length = 0; const walk = (o) => { if (!o.visible) return; if (o.isMesh && (o.layers.mask & 4)) L.push(o); for (const c of o.children) walk(c); }; for (const c of this.scene.children) if (c !== this.SG) walk(c);
    for (const o of L) { const k = o.sh ??= { v: ++this.ver_, c: new T.Vector3(), r: 1, m: new Float32Array(16) }, e = o.matrixWorld.elements; if (o.isSkinnedMesh) { k.v = ++this.ver_; { const s = Math.hypot(e[0], e[1], e[2]); k.c.set(e[12], e[13] + .85 * s, e[14]); k.r = 1.15 * s; } continue; } let same = true; for (let i = 0; i < 16; i++) if (Math.abs(k.m[i] - e[i]) > 1e-5) { same = false; break; } if (same) continue; k.m.set(e); k.v = ++this.ver_; const b = o.geometry.boundingSphere; k.c.copy(b.center).applyMatrix4(o.matrixWorld); k.r = b.radius * o.matrixWorld.getMaxScaleOnAxis(); } return L;
  }
  ver_ = 1;
  inFace(k, P, f) { const x = k.c.x - P.x, y = k.c.y - P.y, z = k.c.z - P.z, r = k.r * 1.4143; const w = x * f.F.x + y * f.F.y + z * f.F.z; if (w < -k.r) return false; return w - Math.abs(x * f.R.x + y * f.R.y + z * f.R.z) > -r && w - Math.abs(x * f.U.x + y * f.U.y + z * f.U.z) > -r; }
  shoot(list, cam, rt, layer, mat) { this.shS.children = list; this.shS.overrideMaterial = mat; this.r.setRenderTarget(rt, layer); this.r.render(this.shS, cam); }
  cubeFace(cam, P, i, list, rt, layer) { cam.position.copy(P); cam.quaternion.copy(this.face[i].q); this.distM.uniforms.uO.value.copy(P); this.shoot(list, cam, rt, layer, this.distM); }
  // the lantern moves all the time: three directions per picture, each one remembers where the lantern was
  lantern(L) {
    const P = this.G.uLanP.value, F = this.G.uLanF.value; let n = this.fast ? 2 : 3; if (!this.lanOn || F[this.lanN].distanceToSquared(P) > .09) n = 6; this.lanOn = true; const st = this.castM.filter(c => this.lanZones.has(c.zone)), far = (k) => (k.c.x - P.x) ** 2 + (k.c.y - P.y) ** 2 + (k.c.z - P.z) ** 2 < (8.5 + k.r) ** 2;
    for (let a = 0; a < n; a++) { const i = this.lanN = (this.lanN + 1) % 6; F[i].copy(P); this.cubeFace(this.lanCam, P, i, [...st, ...L.filter(o => (o.only === undefined || this.lanZones.has(o.only)) && far(o.sh) && this.inFace(o.sh, P, this.face[i]))], this.lanRT, i); }
  }
  // room lamps: only the directions where something moved since last time are drawn again
  lamps(L) {
    const G = this.G; for (const q of this.slots) if (q.z >= 0 && !this.want.includes(q.z)) q.z = -1;
    for (const z of this.want) if (!this.slots.some(q => q.z === z)) { const q = this.slots.find(a => a.z < 0); if (!q) break; q.z = z; q.sig.fill(-1); q.p.copy(G.uLampP.value[z]); }
    this.slots.forEach((q, s) => { G.uSlot.value[s] = q.z; if (q.z < 0) { G.uFace.value[s] = 0; return; } const P = q.p; G.uSlotP.value[s].copy(P); const low = q.z === 1 || q.z === 3 || q.z === 6 ? 9 : 3.2, near = L.filter(o => { if (o.only !== undefined && o.only !== q.z) return false; const k = o.sh, dy = k.c.y - P.y; return dy - k.r < .5 && dy + k.r > -low && (k.c.x - P.x) ** 2 + dy * dy + (k.c.z - P.z) ** 2 < (9 + k.r) ** 2; }); let bits = 0;
      for (let i = 0; i < 6; i++) { let h = 0; const on = []; for (const o of near) if (this.inFace(o.sh, P, this.face[i])) { on.push(o); h = (h * 31 + o.id * 7 + o.sh.v) % 9007199254740; } if (!on.length) { q.sig[i] = 0; continue; } bits |= 1 << i; if (q.sig[i] === h) continue; if (q.sig[i] > 0 && this.want.indexOf(q.z) > 1 && ((this.odd_ + i) & 1)) continue; q.sig[i] = h; this.cubeFace(this.lampCam, P, i, on, this.lampRT, s * 6 + i); }
      G.uFace.value[s] = bits; }); this.odd_ = (this.odd_ | 0) + 1;
  }
  // moonlight and torch
  sun(L) {
    const G = this.G, c = this.sunCam, p = this.cam.position, D = G.uSunD.value, a = tmpV.set(Math.round(p.x * 2) / 2, Math.round(p.y * 2) / 2, Math.round(p.z * 2) / 2); let h = a.x * 1000 + a.y * 77 + a.z * 13.7; const on = L.filter(o => (o.only === undefined || o.only === G.uCamZ.value) && o.sh.c.distanceToSquared(a) < 81); for (const o of on) h = (h * 31 + o.sh.v) % 9007199254740; if (h === this.sunSig) return; this.sunSig = h;
    c.position.copy(a).addScaledVector(D, 11); c.up.set(0, 1, 0); c.lookAt(a); c.updateMatrixWorld(); G.uSunMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.shoot(on, c, this.sunRT, 0, this.depM);
  }
  torch(L) { const G = this.G, c = this.torCam, P = G.uTorP.value, D = G.uTorD.value; c.position.copy(P); c.up.set(0, 1, 0); c.lookAt(P.x + D.x, P.y + D.y, P.z + D.z); c.updateMatrixWorld(); G.uTorMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.shoot([...this.castM.filter(k => this.visSet.has(k.zone)), ...L], c, this.torRT, 0, this.depM); }
  pack() {
    const f = this.ubF, I = this.ubI; for (const [u, k, at, x] of this.pk) { const v = u.value; if (k === 'f') f[at] = v; else if (k === 'i') I[at] = v; else if (k === 'i4') I.set(v, at); else if (k === 'm4') f.set(v.elements, at); else if (k === 'v3f') { f[at] = v.x; f[at + 1] = v.y; f[at + 2] = v.z; if (x) f[at + 3] = x.value; } else for (let i = 0; i < v.length; i++) { const q = v[i], a = at + i * 4; f[a] = q.x; f[a + 1] = q.y; if (k !== 'v2') f[a + 2] = q.z; if (k === 'v4') f[a + 3] = q.w; } }
    const gl = this.gl; gl.bindBuffer(gl.UNIFORM_BUFFER, this.ub); gl.bufferData(gl.UNIFORM_BUFFER, f, gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, this.ub);
  }
  pass(m, rt) { this.fsM.material = m; this.r.setRenderTarget(rt); this.r.render(this.fsS, this.fsC); }
  render() {
    const r = this.r, G = this.G; r.info.reset(); this.scene.updateMatrixWorld(); const L = this.casters(); r.setClearColor(0xffffff, 1);
    if (this.useLan) this.lantern(L); else this.lanOn = false; this.lamps(L); if (G.uSunC.value.z > .002) this.sun(L); if (this.useTorch) this.torch(L);
    this.pack(); r.setClearColor(0x000000, 1); if (this.extra) this.extra(); r.setRenderTarget(this.main); r.render(this.scene, this.cam);
    // glow
    let src = this.main.texture, w = this.W, h = this.H; this.downM.uniforms.th.value = .55; for (const c of this.chain) { this.downM.uniforms.t.value = src; this.downM.uniforms.px.value.set(1 / w, 1 / h); this.pass(this.downM, c); this.downM.uniforms.th.value = 0; src = c.texture; w = c.width; h = c.height; }
    for (let i = 3; i >= 0; i--) { this.upM.uniforms.t.value = src; this.upM.uniforms.t2.value = this.chain[i].texture; this.upM.uniforms.px.value.set(1 / this.chain[i + 1].width, 1 / this.chain[i + 1].height); this.pass(this.upM, this.ups[i]); src = this.ups[i].texture; }
    this.P.t.value = this.main.texture; this.P.tb.value = src; this.pass(this.finM, null);
  }
}
export { T };
