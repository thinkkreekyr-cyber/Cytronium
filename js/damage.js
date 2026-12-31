// Modular damage: at 75, 50 and 25 % health an armour plate breaks off as real debris and the frame under it sparks.
// Below 25 % the robot limps and walks 30 % slower. Every form keeps its own health.
import * as THREE from 'three';
import { bodyMaterial, clamp } from './robot.js';
import { Body, boxPts } from './physics.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a = 1) => (Math.random() - .5) * 2 * a;
export const STAGES = [.75, .50, .25], LIMP = .25, LIMP_SPEED = .7;
// per stage: which plates go, and the inner part that is laid bare
const ARMOR = {
  proto: [[/^pad_L$/, 'armU_L'], [/^pec_R$/, 'chest'], [/^shin_L$/, 'legS_L']],
  scout: [[/^fender_front_L$/, 'shoulder_L'], [/^(hood_front|headlight)_R$/, 'chest_frame'], [/^thigh_armor_L$/, 'thigh_frame_L']],
  blade: [[/^fender_front_L$/, 'shoulder_L'], [/^bumper_front_R$/, 'chest_frame'], [/^thigh_armor_L$/, 'thigh_frame_L']],
  raptor: [[/^stabilator_L$/, 'shoulder_L'], [/^intake_R$/, 'chest_frame'], [/^engine_lower_L$/, 'shin_frame_L']],
  titan: [[/^fuselage_roof_front_L$/, 'shoulder_L'], [/^cockpit_guard_R$/, 'chest_frame'], [/^cargo_ramp_L$/, 'shin_frame_L']],
  truck: [[/^door\d_L$/, 'armU_L'], [/^(grille|bumper)\d_R$/, 'chest'], [/^skinU1\d_L$/, 'legT_L']],
  tank: [[/^skirtA\d_L$/, 'armU_L'], [/^glacis\d_R$/, 'chest'], [/^skirtB\d_L$/, 'legT_L']],
  bike: [[/^fairing_side_front_L$/, 'shoulder_L'], [/^(fairing_front|headlight)_R$/, 'chest_frame'], [/^fairing_lower_L$/, 'thigh_frame_L']],
};

export class Damage {
  constructor(scene, fx, sound, world, robots) {
    Object.assign(this, { scene, fx, sound, world, debris: [], S: {} });
    for (const k in robots) { const b = robots[k].body; this.S[k] = { k, b, hp: 100, mat: null, geo: new Map(), st: (ARMOR[k] || []).map(([re, frame], i) => ({ at: STAGES[i], parts: b.parts.filter(p => re.test(p.name)), frame: b.byName[frame], broken: false, next: 0 })) }; }
  }
  share(k) { return this.S[k].hp / 100; }
  limping(k) { return this.S[k].hp > 0 && this.share(k) < LIMP; }
  /** takes health off and breaks every stage that was crossed; returns the number of stages that broke */
  hurt(k, n, vel) { const s = this.S[k]; if (!(n > 0) || s.hp <= 0) return 0; s.hp = Math.max(0, s.hp - n); let c = 0; for (const e of s.st) if (!e.broken && s.hp / 100 <= e.at) { this.break(s, e, vel); c++; } return c; }
  break(s, e, vel = V()) {
    e.broken = true; e.next = 0; const root = s.b.root, mid = root.localToWorld(V(0, s.b.t > .5 ? s.b.rig.height * .55 : .6, 0)); root.updateMatrixWorld(true);
    for (const p of e.parts) {
      const at = p.getWorldPosition(V()), out = at.clone().sub(mid); out.y *= .3; if (out.lengthSq() < .01) out.set(rnd(), 0, rnd()); out.normalize();
      const g = this.geometry(s, p), z = g.boundingBox.getSize(V()), h = s.b.rig.height / 5.2, m = clamp(z.x * z.y * z.z * 900, 30, 5000), b = new Body(m, [Math.max(.12, z.x), Math.max(.12, z.y), Math.max(.12, z.z)]), c = g.boundingBox.getCenter(V());
      b.pts = boxPts(z.x / 2 * .9, -z.y / 2 * .9, z.y / 2 * .9, z.z / 2 * .9, 0, 2); b.rad = z.length() / 2; b.fric = .6; b.rest = .28; p.getWorldQuaternion(b.q); b.p.copy(c).applyQuaternion(b.q).add(at); b.v.copy(vel);
      b.impulse(out.multiplyScalar(6.5 + Math.random() * 2).add(V(0, 5.5 + Math.random() * 2, 0)).multiplyScalar(m * Math.sqrt(h)), b.p.clone().add(V(rnd(.25), rnd(.25), rnd(.25)).multiplyScalar(b.rad)));      // outward and up, a little off centre so it tumbles
      const mesh = new THREE.Mesh(g, s.mat ||= bodyMaterial(s.b.rig.pal, s.b.rig)); mesh.castShadow = mesh.receiveShadow = true; this.scene.add(mesh); this.debris.push({ b, c, mesh, age: 0, sleep: 0 }); p.userData.gone = true; p.userData.mend = 0;
      this.fx.sparks(at, 26, 9, [2.2, 1.2, .4], out.normalize()); this.fx.glow.emit(at, V(), .14, 3.4 * h, .8, 2.4, 1.5, .7, 1);
    }
    this.sound.clank(0, .6, .7); this.sound.clank(.05, .45, .45);
    while (this.debris.length > 24) this.drop(0);
  }
  /** one plate cut out of the robot's shared mesh, around its own origin */
  geometry(s, p) {
    const hit = s.geo.get(p); if (hit) return hit; const i = s.b.parts.indexOf(p), src = s.b.form.geo, ix = src.index.array, D = src.attributes.aData.array, P = src.attributes.position.array, N = src.attributes.normal.array, inv = s.b.mesh.skeleton.boneInverses[i], nm = new THREE.Matrix3().setFromMatrix4(inv), map = new Map(), a = [], n = [], d = [], I = [], v = V();
    for (let t = 0; t < ix.length; t += 3) if (D[ix[t] * 4] === i) for (let c = 0; c < 3; c++) { const q = ix[t + c]; let r = map.get(q); if (r === undefined) { r = map.size; map.set(q, r); v.set(P[q * 3], P[q * 3 + 1], P[q * 3 + 2]).applyMatrix4(inv); a.push(v.x, v.y, v.z); v.set(N[q * 4], N[q * 4 + 1], N[q * 4 + 2]).applyMatrix3(nm).normalize(); n.push(v.x, v.y, v.z); d.push(0, D[q * 4 + 1], D[q * 4 + 2], D[q * 4 + 2]); } I.push(r); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('aData', new THREE.BufferAttribute(new Uint8Array(d), 4)); g.setIndex(I); g.computeBoundingBox(); g.computeBoundingSphere(); s.geo.set(p, g); return g;
  }
  drop(i) { this.scene.remove(this.debris[i].mesh); this.debris.splice(i, 1); }
  /** full health; the plates fly back on one after another */
  repair(k, quick) { const s = this.S[k]; s.hp = 100; let n = 0; for (const e of s.st) { if (e.broken) for (const p of e.parts) { p.userData.gone = false; p.userData.mend = quick ? 0 : 1 + .25 * n; n++; } e.broken = false; } return n; }
  repairAll() { for (const k in this.S) this.repair(k, true); while (this.debris.length) this.drop(0); }
  step(dt) {
    for (let i = this.debris.length - 1; i >= 0; i--) { const d = this.debris[i], b = d.b; d.age += dt; if (d.age > 13) { this.drop(i); continue; } if (d.sleep < 1) { b.contacts = 0; b.hit = 0; b.integrate(dt); b.collide(this.world, []); if (b.contacts) { b.v.multiplyScalar(1 - 1.4 * dt); b.w.multiplyScalar(1 - 3 * dt); } if (b.hit > 3 && d.age < 5) { this.sound.clank(0, Math.min(.35, b.hit * .03), .8); this.fx.sparks(b.hitP, 6, 5, undefined, b.hitN); } d.sleep = b.v.lengthSq() < .1 && b.w.lengthSq() < .2 ? d.sleep + dt * 2 : 0; } }
  }
  /** sparks from every bare frame, and the plates' places on screen */
  draw(dt, k, shown) {
    for (const d of this.debris) { d.mesh.quaternion.copy(d.b.q); const s = clamp((13 - d.age) / .8); d.mesh.scale.setScalar(Math.max(1e-4, s)); d.mesh.position.copy(d.c).multiplyScalar(-s).applyQuaternion(d.b.q).add(d.b.p); }
    const s = this.S[k]; for (const p of s.b.parts) { const u = p.userData; if (u.mend > 0) { u.mend = Math.max(0, u.mend - dt / .55); if (!u.mend) { this.sound.clank(0, .35, 1.1); this.fx.sparks(p.getWorldPosition(V()), 8, 4); } } } if (!shown) return;
    const h = s.b.rig.height / 5.2, mid = s.b.root.localToWorld(V(0, s.b.rig.height * .5 * s.b.t, 0));
    for (const e of s.st) if (e.broken && (e.next -= dt) <= 0) { e.next = Math.random() < .3 ? .35 + Math.random() * .5 : .04 + Math.random() * .1; const p = e.parts[Math.random() * e.parts.length | 0]; if (!p) continue; const at = p.getWorldPosition(V()).lerp(e.frame.getWorldPosition(V()), .35).add(V(rnd(.12), rnd(.12), rnd(.12)).multiplyScalar(h)), out = at.clone().sub(mid).setY(.25).normalize(); for (let i = 5 + Math.random() * 7 | 0; i--;) this.fx.glow.emit(at, V(rnd(3.6), rnd(3.6) + 1, rnd(3.6)).addScaledVector(out, 4), .3 + Math.random() * .5, .19 * h, .06 * h, 2.1, .62, .07, 1, 1.4, 12); if (Math.random() < .35) { this.fx.glow.emit(at, V(), .09, 1.5 * h, .3, 1.2, 1.6, 2.6, 1); if (this.fx.light.intensity < 40) { this.fx.light.position.copy(at); this.fx.light.color.setHex(0xffc080); this.fx.light.intensity = 60; this.fx.light.distance = 14; } } }
    if (s.hp < 25 && Math.random() < dt * 7) { const e = s.st[Math.random() * s.st.length | 0], p = e?.parts[0]; if (p) this.fx.cloud(p.getWorldPosition(V()), V(rnd(.4), 1.6, rnd(.4)), .75 * h, [.16, .15, .15], .8, 1.4, -1e3); }
  }
}
