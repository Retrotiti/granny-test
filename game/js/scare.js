// The capture: one or two seconds that must frighten every time, so it has three forms and never plays the same one twice in a row.
//   sourire  the lights die, she smiles at you like a kind grandmother, close, too long. The lantern goes out. When it comes back...
//   noir     everything goes black, one only hears a breath and a heart beat, then she is there.
//   brutal   no warning at all.
// Then her hands close around your head, her mouth opens further than a mouth should, and it swallows the picture.
import { T } from './render.js';
const V = T.Vector3, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); }, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), R = Math.random;
const FORMS = { sourire: 1.5, noir: 1.15, brutal: .12 };
export class Scare {
  constructor(E, gm, snd, W) { Object.assign(this, { E, gm, snd, W }); this.k = -1; this.last = ''; }
  get on() { return this.k >= 0; }
  // S.pl: the player, g: where Mamie stands, hid: the hiding place one is pulled out of, or null
  start(S, mind, hid, form) {
    const g = mind.p, P = S.pl, c = this.E.cam.position; this.k = 0; this.S = S; this.mind = mind; const L = Object.keys(FORMS).filter(f => f !== this.last); this.form = this.last = form || (hid && P.hidden === 'h7' ? 'noir' /* out of the car: one must not see the picture go through the door */ : L[R() * L.length | 0]); this.at = FORMS[this.form]; this.done = {}; this.twT = 0; this.tw = 0; this.ro = 0;
    if (hid && P.hidden !== 'h7') { const h = hid[3]; g.x = h[0]; g.z = h[2]; g.y = h[1]; }
    this.c0 = c.clone(); this.y0 = P.yaw; this.p0 = P.pitch; // where can she hold you without the picture going through a wall?
    const a0 = Math.atan2(c.x - g.x, c.z - g.z); this.a = a0; for (const o of [0, .4, -.4, .8, -.8, 1.2, -1.2, 1.7, -1.7, 2.3, -2.3, 3.1]) { const q = { x: g.x + Math.sin(a0 + o) * .8, y: g.y, z: g.z + Math.cos(a0 + o) * .8 }, x = q.x, z = q.z; this.W.collide(q, .14, 1.6); if (Math.hypot(q.x - x, q.z - z) < .01 && this.W.los(g.x, g.y + 1.35, g.z, x, g.y + 1.35, z)) { this.a = a0 + o; break; } }
    this.snd.play('slam', { vol: .5, rate: 1.6 }); if (this.form === 'brutal') this.bang(); else { this.snd.play('coeur', { vol: .9, delay: .34, wet: .1 }); if (this.form === 'noir') this.snd.play('breath', { vol: .7, wet: 0, delay: .15 }); else this.snd.play('coeur', { vol: 1, delay: 1.0, wet: .1 }); }
  }
  bang() { if (this.done.b) return; this.done.b = 1; this.at = Math.min(this.at, this.k + .001); this.snd.play(R() < .5 ? 'cri1' : 'cri2', { vol: 1.55, wet: .15 }); if (navigator.vibrate) try { navigator.vibrate([420, 40, 260, 40, 200]); } catch { /* no motor */ } }
  // before gm.update: how she stands and what her face looks like
  pose() { const k = this.k, b = k - this.at, hit = b >= 0; return { dead: hit ? 1 : 0, attack: hit ? 1 : .0, grab: hit ? ss(-.02, .09, b) : ss(.2, 1.2, k) * .35, jaw: hit ? Math.min(1.75, .9 + b * 6) - .18 * Math.abs(Math.sin(b * 31)) : .05, roll: hit ? this.ro : .24 * ss(.15, 1.1, k), eyes: hit ? 1.16 : 1, bare: hit, look: 0 }; }
  // light of the lantern for this picture: [loudness, under the chin or not]
  lamp(t) { const k = this.k, b = k - this.at; if (b >= 0) return [(b < .07 ? 9 : 4.6) * (.74 + .26 * Math.sin(t * 47) * Math.sin(t * 29)), 1]; if (this.form === 'noir') return [0, 1]; if (this.form === 'brutal') return [1, 0]; const d = k > this.at - .30 ? 0 : k > .74 && k < .80 || k > .95 && k < .99 ? .1 : 1; return [d * .5 * (.9 + .1 * Math.sin(t * 23)), ss(.1, .5, k)]; }
  // after gm.update: the camera. True when it is over
  step(dt, t, fear) {
    this.k += dt; const k = this.k, c = this.E.cam, U = this.E.P, { mind, gm } = this, g = mind.p, P = this.S.pl, b = k - this.at, hit = b >= 0; if (hit) this.bang();
    mind.yaw += wrap(this.a - mind.yaw) * Math.min(1, dt * 18); const cd = Math.hypot(this.c0.x - g.x, this.c0.z - g.z); if (cd > .95 && !P.hidden) { const s = Math.min(cd - .95, dt * 5); g.x += Math.sin(mind.yaw) * s; g.z += Math.cos(mind.yaw) * s; } if (Math.abs(g.y - P.y) < .8) g.y += (P.y - g.y) * Math.min(1, dt * 9);
    // her head jumps from one angle to the next, as if pictures were missing
    this.twT -= dt; if (this.twT <= 0) { this.twT = .045 + R() * .07; this.ro = hit ? (R() - .5) * .62 : 0; this.tw = hit ? (R() - .5) * .05 : 0; }
    const fw = new V(Math.sin(mind.yaw), 0, Math.cos(mind.yaw)), sd = new V(fw.z, 0, -fw.x), hp = gm.headPos.clone().addScaledVector(fw, .07 * gm.tall); hp.y += .045 * gm.tall; const mouth = hp.clone().addScaledVector(fw, .035 * gm.tall); mouth.y -= .135 * gm.tall;
    // far, near, nearer by jerks, then into the mouth
    const jerk = hit ? .17 * Math.exp(-b * 26) + .05 * (b < .34 ? 1 : 0) + .045 * (b < .68 ? 1 : 0) : 0, eat = ss(.98, 1.16, b), dist = (hit ? .165 + jerk - .03 * b : lerp(.62, .50, ss(.1, 1.3, k))) * gm.tall, aim = hp.clone().lerp(mouth, hit ? .30 + .70 * eat : .12), to = aim.clone().addScaledVector(fw, lerp(dist, .045, eat)); to.y += lerp(-.03, .01, eat); to.addScaledVector(sd, this.tw * (1 - eat));
    const a = this.form === 'brutal' ? ss(0, .10, k) : ss(.03, .34, k), w = this.form === 'brutal' ? ss(0, .09, k) : ss(0, .24, k); c.position.lerpVectors(this.c0, to, a); c.near = .012; const f0 = this.E.baseFov; c.fov = hit ? lerp(f0 + 16 * Math.exp(-b * 9), 54, ss(0, .5, b)) : lerp(f0, 50, a); c.updateProjectionMatrix();
    const d = aim.clone().sub(c.position), ty = Math.atan2(-d.x, -d.z), tp = Math.atan2(d.y, Math.hypot(d.x, d.z)), sk = hit ? .058 * Math.exp(-b * 2.6) + .016 : .0015; c.rotation.set(lerp(this.p0, tp, w) + (Math.sin(t * 91) + Math.sin(t * 57)) * sk * .6, this.y0 + wrap(ty - this.y0) * w + (Math.sin(t * 73) + Math.sin(t * 113)) * sk * .6, (hit ? .16 * Math.sin(b * 17) * Math.exp(-b * 2) : .05 * a) + Math.sin(t * 83) * sk);
    const end = b > 1.17; U.uExp.value = (hit ? 1.25 : 1.05) * this.lum; U.uFear.value = hit ? .8 : .15; U.uRed.value = hit ? .10 + .45 * ss(.75, 1.1, b) : 0; U.uBlack.value = end ? 1 : hit ? 0 : this.form === 'noir' ? clamp(k * 14, 0, 1) : k > this.at - .30 ? 1 : 0; U.uHide.value = 0; U.uBlur.value = 0; this.E.G.uMist.value = .07;
    if (end && !this.done.e) { this.done.e = 1; this.snd.play('apres', { vol: 1.1, wet: .1 }); this.snd.play('v_' + ['k1', 'k2', 'k3'][(this.S.day - 1) % 3], { vol: 1.1, wet: .9, delay: 1.15 }); }
    if (b > 4.0) { this.stop(); return true; } return false;
  }
  skip() { if (this.k > this.at + 1.5) this.k = Math.max(this.k, this.at + 3.9); }   // a touch in the dark goes on to the next day
  stop() { if (this.k < 0) return; this.k = -1; const c = this.E.cam; c.near = .06; c.fov = this.E.baseFov; c.updateProjectionMatrix(); }
}
