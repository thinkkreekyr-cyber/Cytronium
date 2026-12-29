// Breakable world. Every building, tree and rock is a set of chunks. A hit knocks chunks loose; whatever is left
// must still be connected to the ground and have enough footing, or it comes down as one piece and shatters on landing.
import * as THREE from 'three';
import { Body, boxPts } from './physics.js';
import { patchVertex } from './robot.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), GRID = 40;
// push = momentum (kg m/s) needed to break one chunk; hp = blaster hits; rho = density of the solid part
const KIND = { fence: [1500, 1, 500, 'wood'], hay: [900, 1, 90, 'straw'], cactus: [1400, 1, 400, 'wood'], lamp: [5200, 2, 900, 'metal'], sign: [6000, 2, 900, 'metal'], pine: [9000, 2, 350, 'wood'], pineSnow: [9000, 2, 350, 'snow'], oak: [13000, 2, 300, 'wood'], barn: [3600, 1, 420, 'wood'], house: [9000, 1, 400, 'wood'], cabin: [8000, 1, 420, 'snow'], silo: [16000, 2, 500, 'metal'], barrier: [19000, 2, 1500, 'stone'], containerA: [30000, 2, 420, 'metal'], containerB: [30000, 2, 420, 'metal'], depot: [21000, 2, 700, 'stone'], hangar: [24000, 2, 260, 'metal'], tower: [42000, 2, 700, 'stone'], tank: [17000, 2, 300, 'metal'], turbine: [52000, 4, 380, 'metal'], bunker: [30000, 3, 700, 'snow'], dome: [12000, 1, 260, 'snow'], dish: [15000, 2, 330, 'metal'], pylon: [9000, 2, 700, 'metal'], rock0: [38000, 3, 900, 'stone'], rock1: [32000, 3, 900, 'stone'], rock2: [70000, 4, 900, 'stone'], crag0: [32000, 3, 900, 'stone'], crag1: [70000, 4, 900, 'stone'], cragSnow: [40000, 3, 800, 'snow'], ice: [5000, 1, 500, 'ice'] };
const matOf = {};
function brokenMat(m) { return matOf[m.uuid] ||= (() => { const c = m; return c; })(); }

export class Destruct {
  constructor(scene, world) { this.scene = scene; this.world = world; this.grid = new Map(); this.types = {}; this.loose = []; this.broken = []; this.on = () => {}; this.depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); this.depth.onBeforeCompile = s => { s.vertexShader = 'attribute vec4 aData;\n' + patchVertex(s.vertexShader); }; }
  type(name, geo, chunks, mat) {
    const K = KIND[name], C = chunks.map(c => ({ c: V(c[0], c[1], c[2]), h: V(c[3], c[4], c[5]), vol: c[6] })), n = C.length, adj = C.map(() => []);
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const a = C[i], b = C[j], g = .16; if (Math.abs(a.c.x - b.c.x) < a.h.x + b.h.x + g && Math.abs(a.c.y - b.c.y) < a.h.y + b.h.y + g && Math.abs(a.c.z - b.c.z) < a.h.z + b.h.z + g) { adj[i].push(j); adj[j].push(i); } }
    const low = Math.min(...C.map(c => c.c.y - c.h.y)), top = Math.max(...C.map(c => c.c.y + c.h.y)), r = Math.max(...C.map(c => Math.hypot(Math.abs(c.c.x) + c.h.x, Math.abs(c.c.z) + c.h.z))); C.forEach(c => { c.g = c.c.y - c.h.y < low + .5; });
    const lv = []; for (let y = low + .4; y < top - 1; y += 1.2) { const L = C.map((c, i) => i).filter(i => C[i].c.y - C[i].h.y < y && C[i].c.y + C[i].h.y > y); if (L.length) lv.push({ y, L, a: L.reduce((s, i) => s + C[i].h.x * C[i].h.z, 0) }); }
    return this.types[name] = { name, geo, C, adj, mat, r, top, lv, push: K[0], hp: K[1], rho: K[2], dust: K[3] };
  }
  /** register one placed copy; inst = [InstancedMesh, index] is hidden once it breaks */
  add(name, m, yaw, s) { const T = this.types[name], e = m.elements, o = { T, m, yaw, s, x: e[12], y: e[13], z: e[14], r: T.r * s, top: T.top * s, dead: null, boxes: null, inst: null }; const R = o.r; for (let a = Math.floor((o.x - R) / GRID); a <= Math.floor((o.x + R) / GRID); a++) for (let b = Math.floor((o.z - R) / GRID); b <= Math.floor((o.z + R) / GRID); b++) { const k = a * 4096 + b; (this.grid.get(k) || this.grid.set(k, []).get(k)).push(o); } return o; }
  boxes(o) { return o.boxes ||= o.T.C.map((c, i) => { const p = c.c.clone().applyMatrix4(o.m), k = .94; return { x: p.x, z: p.z, c: Math.cos(o.yaw), s: Math.sin(o.yaw), w: c.h.x * o.s * k, d: c.h.z * o.s * k, y0: p.y - c.h.y * o.s, y1: p.y + c.h.y * o.s, r: Math.hypot(c.h.x, c.h.z) * o.s, top: true, st: o, ci: i }; }); }
  near(x, z, r, out = []) { const seen = new Set(); for (let a = Math.floor((x - r) / GRID); a <= Math.floor((x + r) / GRID); a++) for (let b = Math.floor((z - r) / GRID); b <= Math.floor((z + r) / GRID); b++) for (const o of this.grid.get(a * 4096 + b) || []) { if (seen.has(o)) continue; seen.add(o); if (Math.hypot(o.x - x, o.z - z) < o.r + r) out.push(o); } return out; }
  /** collision boxes around a point */
  solids(x, z, r, out = []) { for (const o of this.near(x, z, r)) for (const b of this.boxes(o)) if (!(o.dead && o.dead[b.ci]) && Math.abs(b.x - x) < b.r + r && Math.abs(b.z - z) < b.r + r) out.push(b); return out; }
  hitPoint(p) { for (const o of this.grid.get(Math.floor(p.x / GRID) * 4096 + Math.floor(p.z / GRID)) || []) { if (p.y > o.y + o.top + 1 || Math.hypot(o.x - p.x, o.z - p.z) > o.r) continue; for (const b of this.boxes(o)) { if (o.dead && o.dead[b.ci] || p.y < b.y0 || p.y > b.y1) continue; const dx = p.x - b.x, dz = p.z - b.z, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c; if (Math.abs(lx) < b.w + .05 && Math.abs(lz) < b.d + .05) { const px = b.w - Math.abs(lx), pz = b.d - Math.abs(lz); return { st: o, ci: b.ci, n: px < pz ? V(b.c * Math.sign(lx), 0, -b.s * Math.sign(lx)) : V(b.s * Math.sign(lz), 0, b.c * Math.sign(lz)) }; } } } return null; }

  open(o) {   // swap the shared intact copy for its own mesh whose chunks can move
    if (o.dead) return; const T = o.T, n = T.C.length; o.dead = new Uint8Array(n); o.dmg = new Float32Array(n); const [im, i] = o.inst; im.setMatrixAt(i, new THREE.Matrix4().makeScale(0, 0, 0)); im.instanceMatrix.needsUpdate = true;
    o.bones = T.C.map(() => { const b = new THREE.Bone(); b.matrixAutoUpdate = false; b.matrixWorld.copy(o.m); return b; }); const mesh = o.mesh = new THREE.SkinnedMesh(T.geo, T.mat); mesh.customDepthMaterial = this.depth; mesh.castShadow = mesh.receiveShadow = true; mesh.boundingSphere = new THREE.Sphere(V(o.x, o.y + o.top / 2, o.z), Math.hypot(o.r, o.top) + 6); mesh.computeBoundingSphere = () => {}; mesh.bindMode = 'detached'; mesh.bind(new THREE.Skeleton(o.bones, o.bones.map(() => new THREE.Matrix4())), new THREE.Matrix4()); this.scene.add(mesh); this.broken.push(o); this.on('open', o);
  }
  /** make a rigid body out of a group of chunks */
  drop(o, L, vel, spin) {
    const T = o.T, s = o.s, lo = V(1e9, 1e9, 1e9), hi = V(-1e9, -1e9, -1e9); let vol = 0; for (const i of L) { const c = T.C[i]; o.dead[i] = 1; vol += c.vol; lo.min(c.c.clone().sub(c.h)); hi.max(c.c.clone().add(c.h)); }
    const c0 = lo.clone().add(hi).multiplyScalar(.5), h = hi.sub(lo).multiplyScalar(.5 * s), m = Math.max(12, vol * s * s * s * T.rho), b = new Body(m, [h.x * 2 + .1, h.y * 2 + .1, h.z * 2 + .1]); b.pts = boxPts(h.x * .9, -h.y * .92, h.y * .92, h.z * .9, 0, 2).filter((p, i) => i % 5 !== 4); b.rad = h.length(); b.fric = .62; b.rest = .12; b.p.copy(c0).applyMatrix4(o.m); b.q.setFromRotationMatrix(new THREE.Matrix4().extractRotation(o.m)); if (vel) b.v.copy(vel); if (spin) b.w.copy(spin);
    const d = { b, o, L, c0, s, sleep: 0, h, age: 0, size: Math.max(h.x, h.y, h.z) }; this.loose.push(d); if (this.loose.length > 150) { const k = this.loose.findIndex(q => q.sleep >= 1); this.loose.splice(k < 0 ? 0 : k, 1); } return d;
  }
  /** strike a structure. dmg is in blaster hits; anything within `rad` takes it, weakening with distance */
  strike(o, at, rad, dmg, push) {
    this.open(o); const T = o.T, hit = [], q = V(); const inv = new THREE.Matrix4().copy(o.m).invert(), lp = at.clone().applyMatrix4(inv), R = rad / o.s;
    T.C.forEach((c, i) => { if (o.dead[i]) return; q.set(Math.max(0, Math.abs(lp.x - c.c.x) - c.h.x), Math.max(0, Math.abs(lp.y - c.c.y) - c.h.y), Math.max(0, Math.abs(lp.z - c.c.z) - c.h.z)); const d = q.length(); if (d > R) return; o.dmg[i] += dmg * (1 - .6 * d / Math.max(.01, R)); if (o.dmg[i] >= T.hp) hit.push(i); });
    for (const i of hit) { const w = T.C[i].c.clone().applyMatrix4(o.m), v = w.sub(at); const l = v.length() || 1; v.multiplyScalar(1 / l).multiplyScalar(3 + Math.random() * 3); v.y += 2.5; if (push) v.add(push); this.drop(o, [i], v, V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(6)); }
    if (hit.length) this.settle(o, at, push); return hit.length;
  }
  /** a body ran into chunk ci with momentum p; returns the momentum it cost */
  ram(o, ci, vel, mass) { const T = o.T; if (o.dead && o.dead[ci]) return 0; this.open(o); const v = vel.clone().multiplyScalar(.72); v.y += 1.2 + Math.random() * 1.5; const d = this.drop(o, [ci], v, V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(5)); this.settle(o, d.b.p.clone(), vel.clone().multiplyScalar(.3)); this.on('ram', o, d); return T.push + d.b.m * vel.length() * .4; }
  settle(o, at, push) {
    const T = o.T, n = T.C.length, seen = new Uint8Array(n), st = []; T.C.forEach((c, i) => { if (c.g && !o.dead[i]) { seen[i] = 1; st.push(i); } });
    while (st.length) for (const j of T.adj[st.pop()]) if (!seen[j] && !o.dead[j]) { seen[j] = 1; st.push(j); }
    // too little footing left at some level: everything above it goes over, toward the damage
    let cut = null; for (const l of T.lv) { let a = 0, x = 0, z = 0; for (const i of l.L) if (seen[i]) { const c = T.C[i], k = c.h.x * c.h.z; a += k; x += c.c.x * k; z += c.c.z * k; } if (a < l.a * .46) { cut = { y: l.y, x: a ? x / a : 0, z: a ? z / a : 0 }; break; } }
    if (cut) T.C.forEach((c, i) => { if (seen[i] && c.c.y > cut.y) seen[i] = 0; });
    const left = []; for (let i = 0; i < n; i++) if (!o.dead[i] && !seen[i]) left.push(i); const done = new Set();
    for (const i0 of left) { if (done.has(i0)) continue; const g = [i0]; done.add(i0); for (let k = 0; k < g.length && g.length < 26; k++) for (const j of T.adj[g[k]]) if (!done.has(j) && !o.dead[j] && !seen[j]) { done.add(j); g.push(j); }
      const v = V(), w = V(); if (cut || push) { const away = push ? push.clone().setY(0) : at.clone().sub(V(o.x, at.y, o.z)); if (away.lengthSq() < .01) away.set(Math.random() - .5, 0, Math.random() - .5); away.normalize(); w.set(away.z, 0, -away.x).multiplyScalar(.55); v.copy(away).multiplyScalar(.9); } this.drop(o, g, v, w); }
    if (left.length) this.on('fall', o, left.length);
  }
  shatter(d) { const o = d.o; if (d.L.length < 2) return; this.loose.splice(this.loose.indexOf(d), 1); const M = this.matrix(d); for (const i of d.L) { const e = this.drop(o, [i]); e.b.p.copy(o.T.C[i].c).applyMatrix4(M); e.b.q.copy(d.b.q); d.b.velAt(e.b.p, e.b.v); e.b.v.multiplyScalar(.55).add(V((Math.random() - .5) * 4, Math.random() * 2.5, (Math.random() - .5) * 4)); e.b.w.set((Math.random() - .5) * 5, (Math.random() - .5) * 5, (Math.random() - .5) * 5); } }
  matrix(d) { return new THREE.Matrix4().compose(d.b.p, d.b.q, V(d.s, d.s, d.s)).multiply(new THREE.Matrix4().makeTranslation(-d.c0.x, -d.c0.y, -d.c0.z)); }
  step(dt) { for (const d of [...this.loose]) { if (d.sleep >= 1) continue; const b = d.b; d.age += dt; b.contacts = 0; b.hit = 0; b.integrate(dt); b.collide(this.world, []); if (b.hit > 4.5 && d.L.length > 1) { this.on('crash', d, b.hit); this.shatter(d); continue; } if (b.hit > 5) this.on('thud', d, b.hit); if (b.contacts) { b.v.multiplyScalar(1 - 1.6 * dt); b.w.multiplyScalar(1 - 3.2 * dt); } if (b.v.lengthSq() < .16 && b.w.lengthSq() < .3 || d.age > 14) d.sleep += dt * 2.5; else d.sleep = 0; d.dirty = 1; } }
  restore() { for (const o of this.broken) { this.scene.remove(o.mesh); o.mesh.skeleton.dispose(); const [im, i] = o.inst; im.setMatrixAt(i, o.m); im.instanceMatrix.needsUpdate = true; o.dead = o.boxes = o.bones = o.mesh = null; } this.broken.length = this.loose.length = 0; for (const r of this.world.rotors) { r.gone = 0; r.v = .9; r.m.position.copy(r.home); r.m.rotation.x = 0; } }
  draw(cam) { for (const d of this.loose) if (d.dirty) { d.dirty = 0; const M = this.matrix(d); for (const i of d.L) d.o.bones[i].matrixWorld.copy(M); } for (const o of this.broken) o.mesh.visible = Math.hypot(o.x - cam.x, o.z - cam.z) < 620; }
}
