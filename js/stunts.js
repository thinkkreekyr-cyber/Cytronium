// Every robot changes shape its own way. Each move is a whole-body flip, roll, spin or leap laid over the approved transformation.
import * as THREE from 'three';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => { x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10); }, lerp = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
// p: front flips (minus = backflip)  r: rolls  y: spins  h: height of the leap, in robot heights  l: lean that comes and goes (plus = forward)
// a, b: when the turn happens  pose: how it lands  quake: the landing shakes the ground
const S = {
  scout: { up: { p: -1, h: .34, pose: 'three' }, upRun: { p: 1, h: .28, pose: 'three' }, down: { y: 1, h: .34, l: .35 }, downRun: { r: 1, h: .30 } },
  blade: { up: { y: 2, h: .10, l: -.18, pose: 'guard' }, upRun: { r: 1, h: .32, pose: 'three' }, down: { r: 1, y: 1, h: .34 }, downRun: { y: 1, h: .08, l: -.22 } },
  bike: { up: { p: -1, y: 1, h: .60, pose: 'cross' }, upRun: { p: 2, h: .70, a: .04, b: .90, pose: 'three' }, down: { r: 1, h: .50 }, downRun: { p: 1, r: 1, h: .55 } },
  raptor: { up: { y: 2, h: .55, pose: 'flex' }, upRun: { r: 1, h: .34, l: -.5, pose: 'three' }, upAir: { r: 1, l: -1.0, pose: 'flex' }, down: { p: -1, h: .45 }, downRun: { p: 1, h: .36 }, downAir: { r: 1, l: .55 } },
  titan: { up: { h: .10, l: -.42, pose: 'slam', quake: 1 }, upRun: { p: 1, h: .05, pose: 'slam', quake: 1 }, upAir: { p: 1, pose: 'slam' }, down: { h: .24, l: .34, quake: 1 }, downRun: { r: 1, h: .12, quake: 1 }, downAir: { r: 1 } },
  truck: { up: { r: 1, h: .14, pose: 'pound' }, upRun: { p: 1, h: .16, pose: 'three' }, down: { y: 1, h: .22, quake: .5 }, downRun: { p: 1, h: .18, quake: .5 } },
  tank: { up: { y: 1, h: .06, l: -.2, pose: 'point' }, upRun: { p: 1, h: .07, pose: 'point', quake: .6 }, down: { p: -1, h: .16, quake: .6 }, downRun: { r: 1, h: .10, quake: .6 } },
};
export const STUNTS = S;
/** seconds for a change: 1.2 as approved, a little more for the two giants */
export const TIME = { raptor: 1.35, titan: 1.75 };
export class Stunt {
  constructor(kind, up, moving, air) { const q = S[kind]; this.m = air && q[up ? 'upAir' : 'downAir'] || q[(up ? 'up' : 'down') + (moving ? 'Run' : '')]; this.up = up; this.kind = kind; this.air = air; this.side = Math.random() < .5 ? -1 : 1; this.lift = 0; this.landed = false; this.off = false; }
  /** set the body's turn and height at t (0 vehicle .. 1 robot). half sizes keep any part of it from going through the floor */
  apply(g, t, rig, ground) {
    const m = this.m, k = this.up ? t : 1 - t, a = m.a ?? .08, b = m.b ?? .84, e = ss((k - a) / (b - a)), [w, h, l] = rig.size, H = rig.height, s = ss(t), hum = Math.sin(Math.PI * cl((k - a) / (b - a))), hx = lerp(w / 2, H * .30, s), hy = lerp(h / 2, H / 2, s), hz = lerp(l / 2, H * .20, s);
    _e.set(TAU * (m.p || 0) * e + (m.l || 0) * hum, TAU * (m.y || 0) * e * this.side, TAU * (m.r || 0) * e * this.side, 'YXZ'); _q.setFromEuler(_e); _m.makeRotationFromQuaternion(_q); const E = _m.elements, sup = Math.abs(E[1]) * hx + Math.abs(E[5]) * hy + Math.abs(E[9]) * hz;
    this.lift = ground ? (m.h || 0) * H * Math.pow(hum, .85) + Math.max(0, sup * .94 - hy) : 0; _p.set(0, hy, 0); g.position.sub(_p).applyQuaternion(_q).add(_p); g.position.y += this.lift; g.quaternion.premultiply(_q); this.flying = ground && k > a + .06 && k < b - .05; const was = this.off; this.off = k > a + .04; const hit = k >= b && !this.landed; if (hit) this.landed = true; return { launch: this.off && !was, land: hit };
  }
}
const _e = new THREE.Euler(), _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _p = new THREE.Vector3();
