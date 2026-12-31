// A Cytronium body: rigid parts on a small skeleton. Each part has a place on the
// vehicle and a place on the robot; `t` (0 vehicle .. 1 robot) drives every hinge and slide.
import * as THREE from 'three';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const poseOf = a => ({ p: V(a[0], a[1], a[2]), q: new THREE.Quaternion(a[3], a[4], a[5], a[6]) });

/** how much bigger or smaller than its Blender model each form is in the world, so they are true to each other: 2.2 m motorcycle, 17 m jet, 38 m transport */
export const SCALE = { bike: .79, raptor: 2.0, titan: 2.6 };
function resize(rig, K) {
  const P = a => { if (a) for (let i = 0; i < 3; i++) a[i] *= K; }; for (const b of rig.bones) { P(b.r); P(b.v); } for (const p of rig.parts) { P(p.r); P(p.v); P(p.rd); P(p.vd); P(p.vu); P(p.l); P(p.flap); }
  for (const w of rig.wheels || []) for (const k of ['x', 'y', 'z', 'r']) w[k] *= K; for (const m of rig.muzzles || []) P(m.o); for (const k of ['height', 'sole', 'head']) if (rig[k]) rig[k] *= K; rig.size = rig.size.map(x => x * K);
}

// ---- minimal GLB reader for our own files (positions, normals, part/material/shade, indices)
export async function loadForm(name, base = 'assets/') {
  const [buf, rig] = await Promise.all([fetch(base + name + '.glb').then(r => r.arrayBuffer()), fetch(base + name + '.json').then(r => r.json())]);
  const dv = new DataView(buf), jl = dv.getUint32(12, true);
  const js = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), at = 28 + jl;
  const slice = k => { const b = js.bufferViews[k]; return buf.slice(at + b.byteOffset, at + b.byteOffset + b.byteLength); };
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(slice(0)), 3));
  const K = rig.k = SCALE[name] || 1; if (K !== 1) { resize(rig, K); const a = g.attributes.position.array; for (let i = 0; i < a.length; i++) a[i] *= K; }
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(slice(1)), 4, true));
  g.setAttribute('aData', new THREE.BufferAttribute(new Uint8Array(slice(2)), 4));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(slice(3)), 1));
  if (rig.frames) { const b = await fetch(base + name + '.bin').then(r => r.arrayBuffer()); rig.motion = { n: rig.frames, k: rig.bones.length, w: (rig.bones.length + rig.parts.length) * 7, a: new Int16Array(b), s: 2000 / K }; }   // baked transformation: joints first, then parts
  return { name, rig, geo: g };
}

const SKIN_BASE = `#ifdef USE_SKINNING\nmat4 bM = getBoneMatrix(aData.x);\n#endif`;
const SKIN_NORMAL = `#ifdef USE_SKINNING\nobjectNormal = (bindMatrixInverse * bM * bindMatrix * vec4(objectNormal, 0.)).xyz;\n#endif`;
const SKIN_VERT = `#ifdef USE_SKINNING\ntransformed = (bindMatrixInverse * bM * bindMatrix * vec4(transformed, 1.)).xyz;\n#endif`;
function patchVertex(s) {
  return s.replace('#include <skinbase_vertex>', SKIN_BASE).replace('#include <skinnormal_vertex>', SKIN_NORMAL).replace('#include <skinning_vertex>', SKIN_VERT);
}
const depthMat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
depthMat.onBeforeCompile = s => { s.vertexShader = 'attribute vec4 aData;\n' + patchVertex(s.vertexShader); };

export { patchVertex, depthMat };
export function bodyMaterial(pal, rig = {}) {
  const gain = p => rig.motion && !p[5] ? 1.6 : 1, cap = x => Math.min(.92, x);      // the studio pictures were lit brighter than the desert sun
  const A = pal.map(p => new THREE.Vector4(cap(p[0] * gain(p)), cap(p[1] * gain(p)), cap(p[2] * gain(p)), p[3])), B = pal.map(p => new THREE.Vector2(rig.motion ? p[4] * .72 : p[4], rig.motion && p[5] ? p[5] * 1.35 : p[5]));
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 1, side: THREE.DoubleSide, shadowSide: THREE.DoubleSide });
  const U = m.userData.u = { uA: { value: A }, uB: { value: B }, uCut: { value: new THREE.Vector4(1e6, 1, 0, 0) }, uGlow: { value: 1 }, uShape: { value: 1 }, uBand: { value: new THREE.Vector4(0, 0, 1, -1e6) }, uTime: { value: 0 }, uK: { value: rig.k || 1 }, uO: { value: A }, uRe: { value: new THREE.Vector3(1e3, 0, 1) }, uC: { value: pal.map((_, i) => new THREE.Vector4(rig.gloss?.includes(i) ? 1 : 0, rig.weave?.includes(i) ? 1 : 0, rig.dusty?.includes(i) ? 1 : 0, rig.inky ? 1 : 0)) } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = `attribute vec4 aData; uniform float uShape, uK; flat varying float vPal; varying float vAO; varying vec3 vO; varying vec3 vWp;\n` +
      patchVertex(s.vertexShader).replace('#include <begin_vertex>', `#include <begin_vertex>\nvPal = aData.y;  vAO = mix(aData.w, aData.z, uShape) / 255.; vO = position / uK;`)
        .replace('#include <project_vertex>', `#include <project_vertex>\n
#ifdef USE_INSTANCING\nvWp = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;\n#else\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;\n#endif`);
    s.fragmentShader = `flat varying float vPal; varying float vAO; varying vec3 vO; varying vec3 vWp;
uniform vec4 uA[16]; uniform vec2 uB[16]; uniform vec4 uC[16]; uniform vec4 uCut, uBand; uniform float uGlow, uTime, uK; uniform vec4 uO[16]; uniform vec3 uRe;
float h3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
` + s.fragmentShader
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
 float cutD = (vWp.y - uCut.x) * uCut.y; if (cutD > 0.) discard;`)
      .replace('#include <color_fragment>', `int pi_ = int(vPal + .5); float rk = clamp((uRe.x - vO.y * uK * uRe.y) * uRe.z, 0., 1.); vec4 pA = mix(uO[pi_], uA[pi_], rk); vec2 pB = uB[pi_];
 float big = n3(vO * 2.3), fine = n3(vO * vec3(23., 7., 23.)), grit = n3(vO * 61.);
 float grime = smoothstep(.35, .9, big * .6 + fine * .4) * step(pB.y, .01) * (pi_ == 7 ? 0. : 1.);
 vec4 pC = uC[pi_]; grime *= 1. - pC.x * .85; float shade = mix(.34, 1., vAO);
 diffuseColor.rgb = pA.rgb * shade * (1. - .26 * grime) * (.95 + .1 * grit);
 diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105,.085,.065) * shade, .22 * grime * (1. - vAO * .6));
 if (pC.w > .5 && pB.y > .01) diffuseColor.rgb *= .15;
 if (pC.y > .5) { vec3 w = vO * 46.; float ck = step(0., sin(w.x + w.y) * sin(w.y - w.z)); diffuseColor.rgb *= mix(.6, 2.6, ck); }
 if (pC.z > .5) { diffuseColor.rgb = mix(diffuseColor.rgb, pA.rgb * 1.7 + .012, smoothstep(.52, .8, big) * .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.17,.165,.155), smoothstep(.80, .84, grit * .6 + fine * .4) * .7); }`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = clamp(pA.w + grime * .22 + (grit - .5) * .08, .04, 1.);`)
      .replace('#include <metalnessmap_fragment>', `float metalnessFactor = pB.x * (1. - .35 * grime);`)
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += pA.rgb * pB.y * (pi_ == 8 ? uGlow : 1.);
 totalEmissiveRadiance += vec3(.25, .95, 1.) * rk * (1. - rk) * .07;
 float eg = exp(cutD * 14.); totalEmissiveRadiance += vec3(.25, .95, 1.) * eg * 3. * uCut.z;
 float bd = abs(dot(vWp, uBand.xyz) - uBand.w); totalEmissiveRadiance += vec3(.2, .9, 1.) * (exp(-bd * 9.) * 2.2 + smoothstep(.9, 0., bd) * .18);`)
      .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse *= vAO; reflectedLight.indirectSpecular *= mix(.18, 1., vAO * vAO);`);
  };
  return m;
}

// when each joint moves during a change; the windows overlap so the body never stops flowing
const BONE_T = { pelvis: [0, .70], spine: [.05, .76], head: [.46, .94], armU: [.08, .80], armF: [.16, .90], hand: [.35, .96], legT: [.0, .66], legS: [.04, .74], foot: [.16, .82] };
const flow = x => { x = clamp(x); const s = x * x * x * (x * (x * 6 - 15) + 10); return s + Math.sin(x * Math.PI) * x * x * (1 - x) * .62; };   // eases in, whips through, settles past the stop
const hump = x => { x = clamp(x); return Math.sin(Math.PI * Math.pow(x, .82)); };

// baked robots: when each joint hands over from the baked pose to the live animation (share of the change)
const HAND = { pelvis: [.18, .47], spine: [.18, .47], legT: [.25, .56], legS: [.33, .64], foot: [.42, .72], armU: [.31, .61], armF: [.42, .72], hand: [.53, .83], head: [.72, 1] };
export class Robot {
  constructor(form) {
    const { rig, geo } = form; this.mo = rig.motion || null; this.rig = rig; this.form = form; this.name = form.name;
    this.group = new THREE.Group(); this.bones = {}; this.boneList = []; this.parts = []; this.byName = {}; const inv = [], sk = [];
    for (const b of rig.bones) {
      const o = new THREE.Object3D(), key = b.n.split('_')[0]; o.name = b.n;
      o.userData = { rob: poseOf(b.r), veh: poseOf(b.v), t: BONE_T[key] || [0, 1], pos: V(), rot: new THREE.Quaternion(), key, side: b.n.endsWith('_R') ? -1 : 1 }; if (this.mo) { const e = o.userData.end = { p: V(), q: new THREE.Quaternion() }; this.sample(rig.bones.indexOf(b), this.mo.n - 1, e.p, e.q); e.qi = e.q.clone().invert(); }
      o.userData.pos.copy(o.userData.rob.p); o.position.copy(o.userData.rob.p); o.quaternion.copy(o.userData.rob.q);
      (b.p < 0 ? this.group : this.boneList[b.p]).add(o); o.updateMatrixWorld(true); this.boneList.push(o); this.bones[b.n] = o;
    }
    for (const p of rig.parts) {
      const o = new THREE.Bone(); o.name = p.n; const r = poseOf(p.r), v = poseOf(p.v), bone = this.boneList[p.b], limb = /^(arm|leg)/.test(bone.name), torso = bone.name === 'spine';
      const d = o.userData = { r, v, rd: p.rd && poseOf(p.rd), vd: p.vd && poseOf(p.vd), vu: p.vu && poseOf(p.vu), t: p.t, lift: p.l && V(...p.l), wheel: p.wheel, weapon: p.weapon, link: p.link, tur: p.tur, sub: p.s || 0, side: p.n.endsWith('_R') ? -1 : 1, steer: 0, spin: 0, drop: 0, live: false };
      if (p.flap) { const [x, y, z, ax, ay, az, deg] = p.flap, k = d.side, q = bone.getWorldPosition(V()); d.fp = V(x * k, z, -y).sub(q); d.fa = V(ax, az * k, -ay * k).normalize(); d.fd = deg * Math.PI / 180; }
      if (this.mo && d.rd) d.hinge = hingeOf(d.r, d.rd);
      if (p.h) { d.hx = V(p.h[0], p.h[1], p.h[2]); d.ha = p.h[3]; }
      if (rig.kind === 'bike' && /^(fork|guardF|wheelF|screen|wheel_front|fender_front|handlebar)/.test(p.n)) d.fork = 1;
      // panels orbit the limb they belong to instead of cutting straight through it
      const rad = q => Math.hypot(q.x, q.z); if (!this.mo && (limb || torso) && rad(v.p) > .06 && rad(r.p) > .06) { const a0 = Math.atan2(v.p.x, v.p.z), a1 = Math.atan2(r.p.x, r.p.z); let da = a1 - a0; da -= Math.round(da / 6.28318) * 6.28318; if (Math.abs(da) > .35) d.orb = [a0, da, rad(v.p), rad(r.p)]; }
      o.position.copy(r.p); o.quaternion.copy(r.q); bone.add(o); this.parts.push(o); this.byName[p.n] = o; sk.push(o);
    }
    this.group.updateMatrixWorld(true); for (const o of sk) inv.push(o.matrixWorld.clone().invert());
    this.material = bodyMaterial(rig.pal, rig); this.u = this.material.userData.u;
    const m = this.mesh = new THREE.SkinnedMesh(geo, this.material); m.customDepthMaterial = depthMat; m.frustumCulled = false; m.castShadow = m.receiveShadow = true;
    m.boundingSphere = new THREE.Sphere(V(0, 3, 0), 12); m.computeBoundingSphere = () => {}; m.bindMode = 'detached'; m.bind(new THREE.Skeleton(sk, inv), new THREE.Matrix4());   // the mesh sits in world space; its bones carry the motion
    this.root = new THREE.Group(); this.root.add(this.group); this.t = 1; this.w = 0; this.g = 0; this.turYaw = 0; this.turPitch = 0; this.track = [0, 0]; this.recoil = 0; this.phase = 1; this.rest = 0; this.shrug = [0, 0]; this.flex = 0; this.pump = 0; this.clock = 0;
    if (rig.kind !== 'proto') this.prepVehicle();
  }
  /** remember where each moving vehicle part sits in the vehicle's own space, so wheels, turret and tracks turn about their true axes */
  prepVehicle() {
    this.pose(0, 0, 0); this.group.updateMatrixWorld(true); const T = this.rig.track;
    for (const p of this.parts) { const d = p.userData; if (d.wheel === undefined && !d.tur && d.link === undefined && !d.fork) continue; const b = p.parent; b.userData.qi ||= b.getWorldQuaternion(new THREE.Quaternion()).invert(); b.userData.pw ||= b.getWorldPosition(V()); d.P = p.getWorldPosition(V()); d.Q = p.getWorldQuaternion(new THREE.Quaternion()); d.vx = d.P.x; d.vz = d.P.z; d.ax = V(1, 0, 0).applyQuaternion(d.Q.clone().invert()); d.live = true; d.lp = { p: d.v.p.clone(), q: d.v.q.clone() }; }
    if (T) { const L = T.path, n = L.length - 1; this.pathAt = (s, o) => { s = ((s % 1) + 1) % 1 * n; const i = Math.floor(s), f = s - i, a = L[i], b = L[i + 1]; o.z = a[0] + (b[0] - a[0]) * f; o.y = a[1] + (b[1] - a[1]) * f; o.a = Math.atan2(b[1] - a[1], b[0] - a[0]); return o; }; }
    this.pose(1, 0, 0);
  }
  addTo(scene) { scene.add(this.root); scene.add(this.mesh); if (!this.struts) this.buildStruts(); scene.add(this.struts); return this; }
  remove() { this.root.removeFromParent(); this.mesh.removeFromParent(); this.struts?.removeFromParent(); }

  livePart(p) {
    const d = p.userData, b = p.parent.userData; _v.copy(d.P); _q2.copy(d.Q);
    if (d.wheel !== undefined) { if (!this.mo) _q2.premultiply(_q.setFromAxisAngle(_x, d.spin)); if (!d.fork) _q2.premultiply(_q.setFromAxisAngle(_y, d.steer)); _v.y += d.drop; }
    if (d.fork) { _q.setFromAxisAngle(RAKE, d.steer); { const h = _hd.copy(HEAD).multiplyScalar(this.rig.k); _v.sub(h).applyQuaternion(_q).add(h); } _q2.premultiply(_q); if (d.wheel === undefined) _v.y += d.drop * .5; }
    if (d.link !== undefined) { const T = this.rig.track, s = d.side > 0 ? 0 : 1, ph = ((this.track[s] / T.len * T.n) % 1 + 1) % 1 / T.n; const a = this.pathAt(d.link, _l0), a0 = a.a, c = this.pathAt(d.link + ph, _l1); let y = c.y; if (y < .45 && this.sus) { const W = T.wy, S = this.sus[s]; let i = 0; while (i < W.length - 2 && c.z < W[i + 1]) i++; const k = clamp((c.z - W[i]) / (W[i + 1] - W[i])); y += (S[i] + (S[i + 1] - S[i]) * k) * clamp((.45 - y) * 6); } _v.set(d.P.x, y, c.z); let da = c.a - a0; _q2.premultiply(_q.setFromAxisAngle(_x, -da)); }
    if (d.tur) { const [tx, tz] = [this.rig.turret[0], -this.rig.turret[1]], [gy, gz] = this.rig.trun; if (d.tur === 2) { _v.z -= this.recoil * (/^mantlet/.test(p.name) ? .1 : 1); _q.setFromAxisAngle(_x, -this.turPitch); _v.y -= gy; _v.z -= gz; _v.applyQuaternion(_q); _v.y += gy; _v.z += gz; _q2.premultiply(_q); } _q.setFromAxisAngle(_y, this.turYaw); _v.x -= tx; _v.z -= tz; _v.applyQuaternion(_q); _v.x += tx; _v.z += tz; _q2.premultiply(_q); }
    d.lp.p.copy(_v).sub(b.pw).applyQuaternion(b.qi); d.lp.q.copy(b.qi).multiply(_q2); return d.lp;
  }
  /** one track of the baked motion at frame f (fractions allowed) */
  sample(i, f, p, q) {
    const m = this.mo, a = m.a, j = Math.min(m.n - 1, Math.floor(f)), k = f - j, o = j * m.w + i * 7, e = k > 0 ? o + m.w : o, L = (c, s) => (a[o + c] + (a[e + c] - a[o + c]) * k) / s;
    p.set(L(0, m.s), L(1, m.s), L(2, m.s)); q.set(L(3, 32767), L(4, 32767), L(5, 32767), L(6, 32767)).normalize();
  }
  /** the approved 1.2 s change, played from the bake; joints hand over to the live animation as they lock */
  poseBaked(t, w, gear) {
    this.u.uShape.value = smooth(t); const f = t * (this.mo.n - 1), K = this.mo.k, near = 1 - smooth(t / .22), ws = smooth(w);
    this.boneList.forEach((b, i) => { const d = b.userData; if (d.key === 'root') return; if (t === 1) { b.position.copy(d.pos); b.quaternion.copy(d.rot); return; } this.sample(i, f, b.position, b.quaternion); const h = HAND[d.key], k = smooth((t - h[0]) / (h[1] - h[0])); if (k > 0) { b.position.addScaledVector(_v.subVectors(d.pos, d.end.p), k); b.quaternion.multiply(_q.identity().slerp(_q2.copy(d.end.qi).multiply(d.rot), k)); } });
    this.parts.forEach((p, i) => {
      const d = p.userData; if (t === 1) { p.position.copy(d.r.p); p.quaternion.copy(d.r.q); } else this.sample(K + i, f, p.position, p.quaternion);
      if (near > 0) { let l = d.live ? this.livePart(p) : null; if (d.vu && gear > 0) { const k = smooth(gear); l = _lv; l.p.lerpVectors(d.v.p, d.vu.p, k); l.q.copy(d.v.q).slerp(d.vu.q, k); } if (l) { p.position.addScaledVector(_v.subVectors(l.p, d.v.p), near); _q2.copy(d.v.q).invert().premultiply(l.q); p.quaternion.premultiply(_q.identity().slerp(_q2, near)); } }   // steering, suspension and folded gear fade out first
      if (d.wheel !== undefined && d.ax && d.spin) p.quaternion.multiply(_q.setFromAxisAngle(d.ax, d.spin));
      if (w > 0 && (t > .5 ? d.hinge : d.vd)) { const k = d.weapon ? smooth((ws - .3) / .7) : smooth(ws * 1.8); if (t > .5) hinge(p, d.hinge, k); else { p.position.lerp(d.vd.p, k); p.quaternion.slerp(d.vd.q, k); if (d.vd.p.distanceToSquared(d.v.p) > 4 * this.rig.k ** 2 && this.rig.cls === 'car') p.position.addScaledVector(_v.copy(_y).applyQuaternion(p.parent.userData.qi || _q.identity()), Math.sin(Math.PI * k) * .75); } }   // guns swing over the roof
      if (t === 1 && this.flex && /^wing/.test(p.name)) { _q.setFromAxisAngle(_y, -d.side * this.flex * .22); p.position.applyQuaternion(_q); p.quaternion.premultiply(_q); }
      this.armor(p, d); if (d.blade ??= /^arm_blade/.test(p.name)) { const k = 1 + 1.15 * smooth((ws - .5) / .5); if (!d.gone) p.scale.y = k; }      // the energy edge grows as it comes out
    });
  }
  /** armour that has been blown off is not drawn; a repaired plate flies back in */
  armor(p, d) { const s = d.gone ? 0 : d.mend ? smooth(1 - d.mend) : 1; if (p.scale.x !== (s || 1e-6)) p.scale.setScalar(s || 1e-6); if (d.mend) p.position.addScaledVector(_v.copy(p.position).setY(p.position.y * .4).normalize(), d.mend * d.mend * 1.6 * this.rig.height / 5.2); }
  /** t: 0 vehicle .. 1 robot, w: 0..1 weapon out, gear: 0 down .. 1 up (jet) */
  pose(t = this.t, w = this.w, gear = this.g) {
    this.t = t; this.w = w; this.g = gear; const busy = t > 0 && t < 1; if (this.mo) return this.poseBaked(t, w, gear);
    for (const b of this.boneList) {
      const d = b.userData; if (d.key === 'root') continue; const x = clamp((t - d.t[0]) / (d.t[1] - d.t[0])), e = busy ? flow(x) : t; b.position.lerpVectors(d.veh.p, d.pos, e); b.quaternion.copy(d.veh.q).slerp(d.rot, e);
      if (busy) { const k = Math.sin(Math.PI * Math.pow(x, 1.4)), s = d.side; // the body coils and unwinds: crouch, twist, arms swing wide
        if (d.key === 'legT') b.quaternion.multiply(_q.setFromAxisAngle(_x, -.55 * k)).premultiply(_q.setFromAxisAngle(_z, s * .20 * k)); else if (d.key === 'legS') b.quaternion.multiply(_q.setFromAxisAngle(_x, .95 * k)); else if (d.key === 'foot') b.quaternion.multiply(_q.setFromAxisAngle(_x, -.40 * k));
        else if (d.key === 'armU') b.quaternion.premultiply(_q.setFromAxisAngle(_z, s * .85 * k)).multiply(_q.setFromAxisAngle(_x, -.45 * k * (1 + .3 * s))); else if (d.key === 'armF') b.quaternion.multiply(_q.setFromAxisAngle(_x, -1.0 * k)); else if (d.key === 'spine') b.quaternion.multiply(_q.setFromAxisAngle(_y, .42 * Math.sin(x * 6.283) * this.phase)).multiply(_q.setFromAxisAngle(_x, .22 * k)); }
    }
    const ws = smooth(w);
    for (const p of this.parts) {
      const d = p.userData, x = clamp((t - d.t[0]) / (d.t[1] - d.t[0])), e = busy ? flow(x) : t; let vp = d.v.p, vq = d.v.q;
      if (t < 1) { if (d.live) { const l = this.livePart(p); vp = l.p; vq = l.q; } if (d.vu && gear > 0) { const k = smooth(gear); vp = _g.lerpVectors(vp, d.vu.p, k); vq = _gq.copy(vq).slerp(d.vu.q, k); } }
      if (busy && d.orb && !d.live) { const o = d.orb, a = o[0] + o[1] * e, r = o[2] + (o[3] - o[2]) * e + .16 * Math.min(o[2], o[3]) * hump(x); p.position.set(Math.sin(a) * r, vp.y + (d.r.p.y - vp.y) * e, Math.cos(a) * r); } else p.position.lerpVectors(vp, d.r.p, e);
      if (d.wheel !== undefined && d.ax && t > 0 && d.spin) p.quaternion.copy(vq).slerp(_gq.copy(d.r.q).multiply(_q.setFromAxisAngle(d.ax, d.spin)), e); else p.quaternion.copy(vq).slerp(d.r.q, e);
      if (busy) { const k = hump(x); if (d.lift) p.position.addScaledVector(d.lift, k * .58); if (d.hx) p.quaternion.multiply(_q.setFromAxisAngle(d.hx, d.ha * k)); }
      if (w > 0 && d.rd) { const k = d.t[1] <= .56 ? smooth(ws * 1.8) : smooth((ws - .3) / .7), o = e > .5 || !d.vd ? d.rd : d.vd; p.position.lerp(o.p, k); p.quaternion.slerp(o.q, k); }
      if (t === 1 && this.rest > 0) {   // armour settles: a slow wave lifts each plate a little and seats it again
        if (d.lift) { const k = Math.max(0, Math.sin(this.clock * 1.15 - d.r.p.y * .8 - d.sub * .5 + d.side * .4)) ** 14 * this.rest; if (k > .001) { p.position.addScaledVector(d.lift, k * .085); if (d.hx) p.quaternion.multiply(_q.setFromAxisAngle(d.hx, d.ha * k * .10)); } }
        if (this.flex && /^(wing|tail|stab)/.test(p.name)) { _q.setFromAxisAngle(_y, -d.side * this.flex * .30); p.position.applyQuaternion(_q); p.quaternion.premultiply(_q); } }
      if (t > .9 && d.fp) { const k = this.shrug[d.side > 0 ? 0 : 1] * (t - .9) * 10; if (k) { _q.setFromAxisAngle(d.fa, d.fd * k); p.position.sub(d.fp).applyQuaternion(_q).add(d.fp); p.quaternion.premultiply(_q); } }   // doors and wings ride on the shoulder blades
      if (t === 1 && d.tur === 2 && this.recoil) p.position.y += this.recoil * (/^mantlet/.test(p.name) ? .15 : 1);
      this.armor(p, d);
    }
  }
  /** lowest point of the feet below the group origin (robot side of a transformation) */
  soleGap() { let lo = 0; const h = this.rig.sole; for (const n of ['foot_L', 'foot_R']) { this.bones[n].getWorldPosition(_v); this.root.worldToLocal(_v); lo = Math.max(lo, h - _v.y); } return lo; }

  /** two-stage struts from the frame to every panel, so nothing floats while it moves */
  buildStruts() {
    const L = this.mo ? [] : this.parts.filter(p => { const d = p.userData; return !d.weapon && d.wheel === undefined && d.link === undefined && !d.sub && !/^(pelvis|abdomen|chest|core|head|arm|hand|leg|foot|gear)/.test(p.name); });
    const g = new THREE.CylinderGeometry(1, 1, 1, 6, 1); g.translate(0, .5, 0); this.strutParts = L; this.struts = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: 0x9a9da3, metalness: .95, roughness: .35 }), Math.max(1, L.length * 2));
    this.struts.frustumCulled = false; this.struts.castShadow = true; const s = this.rig.height / 5.2; this.strutR = .034 * s;
    for (const p of L) { const key = p.parent.name.split('_')[0], y = p.userData.r.p.y, len = { spine: 1.2, pelvis: .3, armU: .8, armF: .7, legT: .95, legS: .95, foot: .2 }[key] * s; p.userData.root = V(0, key === 'spine' ? clamp(y, .3, len) : key === 'pelvis' ? 0 : clamp(y, -len, -.05), 0); if (p.userData.fp) p.userData.root.set(p.userData.fp.x * .6, p.userData.fp.y, 0); }
  }
  updateStruts() {
    const m = this.struts, on = this.t > .02 && this.strutParts.length > 0; m.visible = on; if (!on) return;
    this.strutParts.forEach((p, i) => {
      if (p.userData.gone) { _m.makeScale(0, 0, 0); m.setMatrixAt(i * 2, _m); m.setMatrixAt(i * 2 + 1, _m); return; }
      _p.copy(p.userData.root).applyMatrix4(p.parent.matrixWorld); _g.setFromMatrixPosition(p.matrixWorld); if (p.userData.fp && this.t > .9) _g.lerp(_v.copy(p.userData.fp).applyMatrix4(p.parent.matrixWorld), .75); _v.subVectors(_g, _p); const L = _v.length(); _q.setFromUnitVectors(_y, _v.normalize());
      const r = this.strutR; _s.set(r * 1.5, L * .56, r * 1.5); _m.compose(_p, _q, _s); m.setMatrixAt(i * 2, _m); _s.set(r, L * .98, r); _m.compose(_p, _q, _s); m.setMatrixAt(i * 2 + 1, _m);
    }); m.instanceMatrix.needsUpdate = true;
  }
}
/** a move from a to b as a turn about one hinge line plus a slide, so doors swing instead of drifting */
function hingeOf(a, b) { const q = b.q.clone().multiply(a.q.clone().invert()); if (q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); const t = b.p.clone().sub(a.p.clone().applyQuaternion(q)), ang = 2 * Math.acos(clamp(q.w, -1, 1)); if (ang < 1e-3) return { t }; const ax = V(q.x, q.y, q.z).normalize(), sl = t.dot(ax), tp = t.clone().addScaledVector(ax, -sl), c = tp.clone().add(ax.clone().cross(tp).divideScalar(Math.tan(ang / 2))).multiplyScalar(.5); return { ax, ang, c, sl }; }
function hinge(p, h, k) { if (h.t) { p.position.addScaledVector(h.t, k); return; } _q.setFromAxisAngle(h.ax, h.ang * k); p.position.sub(h.c).applyQuaternion(_q).add(h.c).addScaledVector(h.ax, h.sl * k); p.quaternion.premultiply(_q); }
const _lv = { p: V(), q: new THREE.Quaternion() }, _s = V(), _m = new THREE.Matrix4(), _g = V(), _gq = new THREE.Quaternion(), _p = V(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _v = V(), _x = V(1, 0, 0), _y = V(0, 1, 0), _z = V(0, 0, 1), RAKE = V(0, .894, -.447).normalize(), HEAD = V(0, 1.07, .665), _hd = V(), _l0 = {}, _l1 = {};
