// One robot rebuilding itself into another: every plate of the old body swings away, folds flat, turns inside out
// and opens again as a plate of the new body, growing or shrinking to its new size on the way.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => { x = cl(x); return x * x * (3 - 2 * x); };
const AX = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)], WIN = .40, ZERO = new THREE.Matrix4().makeScale(1e-6, 1e-6, 1e-6);

/** size and centre of every plate in its own frame, and where it sits on the standing robot (0 feet .. 1 head) */
function boxes(b) {
  if (b.form.box) return b.form.box; const n = b.parts.length, P = b.form.geo.attributes.position.array, D = b.form.geo.attributes.aData.array, inv = b.mesh.skeleton.boneInverses, B = Array.from({ length: n }, () => new THREE.Box3()), v = V();
  for (let i = 0; i < P.length / 3; i++) { const k = D[i * 4]; B[k].expandByPoint(v.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])); } const H = b.rig.height;
  return b.form.box = B.map((q, i) => { const e = q.getSize(V()), w = q.getCenter(V()), c = w.clone().applyMatrix4(inv[i]); e.max(V(.01, .01, .01).multiplyScalar(H / 5)); const a = [e.x, e.y, e.z], thin = a.indexOf(Math.min(...a)), long = a.indexOf(Math.max(...a)); return { e, c, thin, long: long === thin ? (thin + 1) % 3 : long, n: w.multiplyScalar(1 / H), v: Math.cbrt(e.x * e.y * e.z) / H }; });
}
function match(A, B) { const used = new Uint8Array(B.length); return A.map(a => { let m = 1e9, k = 0; B.forEach((b, j) => { const d = Math.abs(a.n.y - b.n.y) * 1.5 + Math.abs(a.n.x - b.n.x) + Math.abs(a.n.z - b.n.z) * .7 + .10 * Math.abs(Math.log(a.v / b.v)) + used[j] * .12; if (d < m) { m = d; k = j; } }); used[k]++; return k; }); }

export class Reforge {
  constructor(old, nu) {
    this.o = old; this.n = nu; this.k = 0; this.t = 1.65 + .10 * Math.abs(Math.log2(nu.rig.height / old.rig.height)); const A = this.A = boxes(old), B = this.B = boxes(nu); this.from = match(B, A); this.to = match(A, B);
    this.s = B.map((b, i) => (1 - WIN) * cl(.72 * b.n.y + .28 * ((i * 37 % 101) / 101) + (Math.abs(b.n.x) > .12 ? .06 : 0))); this.mO = old.parts.map(() => new THREE.Matrix4()); this.mN = nu.parts.map(() => new THREE.Matrix4());
    for (const b of [old, nu]) { b.root.removeFromParent(); b.struts.visible = false; } nu.u.uO.value = old.u.uA.value;
  }
  /** where plate a (of the old body) turning into plate b (of the new) is at u; half 0 draws the old one, 1 the new one */
  at(i, j, u, half, out) {
    const a = this.A[i], b = this.B[j], q = half ? b : a, w = ss(u), pa = _a.copy(a.c).applyMatrix4(this.mO[i]), pb = _b.copy(b.c).applyMatrix4(this.mN[j]), hump = Math.sin(Math.PI * u), base = this.base; this.mO[i].decompose(_t, _qa, _s); this.mN[j].decompose(_t, _qb, _s);
    const p = pa.lerp(pb, w).sub(base), side = j % 2 ? 1 : -1, H = this.o.rig.height + (this.n.rig.height - this.o.rig.height) * w, spin = side * .75 * hump, c = Math.cos(spin), s = Math.sin(spin), k = 1 + .28 * hump; p.set((p.x * c + p.z * s) * k, p.y + .05 * H * hump, (p.z * c - p.x * s) * k); const r = Math.hypot(p.x, p.z), up = .10 * H * hump; if (r > .01) { p.x += p.x / r * up; p.z += p.z / r * up; } p.add(base);
    _qa.slerp(_qb, w).multiply(_t4.setFromAxisAngle(AX[b.long], side * Math.PI * (half ? w - 1 : w))).multiply(_t4.setFromAxisAngle(AX[b.thin], side * .5 * Math.sin(2 * Math.PI * u) * (half ? 1 : -1)));
    const g = m => { const z = half ? a.e.getComponent(m) / b.e.getComponent(m) : b.e.getComponent(m) / a.e.getComponent(m); return 1 + (cl(z, .12, 9) - 1) * (half ? 1 - w : w); }; _s.set(g(0), g(1), g(2)); const f = Math.abs(Math.cos(Math.PI * w)); _s.setComponent(b.thin, _s.getComponent(b.thin) * Math.max(.03, half ? f * (1 + .10 * Math.sin(Math.PI * cl((u - .6) / .4))) : f));      // flat at the halfway point: that is where the inside becomes the outside
    out.compose(p, _qa, _s); return out.multiply(_m.makeTranslation(-q.c.x, -q.c.y, -q.c.z));
  }
  /** both bodies must have been posed at the player's place first */
  step(dt, pos) {
    this.k = Math.min(1, this.k + dt / this.t); this.base = pos; const { o, n, k } = this; o.parts.forEach((p, i) => this.mO[i].copy(p.matrixWorld)); n.parts.forEach((p, i) => this.mN[i].copy(p.matrixWorld)); const U = j => cl((k - this.s[j]) / WIN);
    o.parts.forEach((p, i) => { const j = this.to[i], u = U(j); if (p.userData.gone || u >= .5) p.matrixWorld.copy(ZERO); else if (u > 0) this.at(i, j, u, 0, p.matrixWorld); });
    n.parts.forEach((p, j) => { const u = U(j); if (p.userData.gone || u < .5) p.matrixWorld.copy(ZERO); else if (u < 1) this.at(this.from[j], j, u, 1, p.matrixWorld); });
    n.u.uRe.value.set(k * 1.6 - .47, .55 / n.rig.height, 2.3); return k >= 1;
  }
  end(scene) { this.o.remove(); scene.add(this.n.root); this.n.u.uRe.value.set(1e3, 0, 1); }
}
const _a = V(), _b = V(), _t = V(), _s = V(), _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion(), _t4 = new THREE.Quaternion(), _m = new THREE.Matrix4();
