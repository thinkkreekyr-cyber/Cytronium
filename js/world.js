// The map: one height grid shared by the visuals and the physics, a road loop, an airfield, a quarry and the yard.
import * as THREE from 'three';
import { bodyMaterial } from './robot.js';
import { skyMaterial, SUN } from './env.js';
import { Destruct } from './destruct.js';

const lerp = (a, b, t) => a + (b - a) * t, sat = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = sat((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const PERM = (() => { const r = rng(77), p = [...Array(256).keys()]; for (let i = 255; i; i--) { const j = r() * (i + 1) | 0; [p[i], p[j]] = [p[j], p[i]]; } return new Uint8Array([...p, ...p]); })();
function noise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * xf * (xf * (xf * 6 - 15) + 10), v = yf * yf * yf * (yf * (yf * 6 - 15) + 10);
  const g = (a, b, dx, dy) => { const h = PERM[PERM[a & 255] + (b & 255)] * .02454; return Math.cos(h) * dx + Math.sin(h) * dy; };
  return lerp(lerp(g(xi, yi, xf, yf), g(xi + 1, yi, xf - 1, yf), u), lerp(g(xi, yi + 1, xf, yf - 1), g(xi + 1, yi + 1, xf - 1, yf - 1), u), v) * 1.4;
}
const fbm = (x, y, o = 4) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * noise(x, y); x = x * 2.03 + 11; y = y * 2.03 + 7; a *= .5; } return s; };

const SURF = { road: { g: 1, c: [.60, .58, .56], n: 'road' }, roadIce: { g: .72, c: [.86, .90, .95], n: 'road' }, sand: { g: .82, c: [.66, .52, .36], n: 'sand' }, snow: { g: .52, c: [.92, .95, 1], n: 'snow' }, grass: { g: .86, c: [.46, .40, .27], n: 'grass' }, rock: { g: .90, c: [.52, .50, .47], n: 'rock' }, ice: { g: .17, c: [.88, .94, 1], n: 'ice' } };
export const X0 = -620, SIZE = 1960, N = 384, CELL = SIZE / N, X1 = X0 + SIZE;
const ROAD_A = [[0, 0], [-88, 52], [-112, 190], [-10, 292], [150, 268], [268, 150], [300, -30], [252, -178], [120, -262], [-30, -236], [-96, -120]];
const ROAD_B = [[-10, 292], [44, 460], [10, 650], [70, 800], [230, 900], [430, 960], [610, 900], [760, 980], [905, 930], [1010, 1010], [1110, 900], [1020, 760], [1100, 600], [1040, 420], [890, 330], [850, 170], [905, 10], [860, -150], [690, -230], [500, -170], [300, -30]];
export const LAKE = { x: 1070, z: 150, r: 112, h: 5 };

export class World {
  constructor(scene, forms) {
    this.scene = scene; this.ramps = []; this.H = new Float32Array((N + 1) * (N + 1)); this.B = new Uint8Array((N + 1) * (N + 1) * 4); this.D = new Destruct(scene, this);
    const V3 = p => new THREE.Vector3(p[0], 0, p[1]); this.curve = new THREE.CatmullRomCurve3(ROAD_A.map(V3), true, 'centripetal'); this.curveB = new THREE.CatmullRomCurve3(ROAD_B.map(V3), false, 'centripetal');
    this.flats = [ // x, z, half sizes, height, blend
      { x: -206, z: 0, a: 74, b: 285, h: 1.5, e: 70 }, { x: 52, z: 56, a: 56, b: 52, h: 1.2, e: 46 }, { x: 236, z: -236, a: 46, b: 40, h: 13, e: 40 }, { x: 150, z: 1010, a: 58, b: 50, h: 5, e: 60 }, { x: 960, z: -60, a: 46, b: 40, h: 9, e: 50 }, { x: 830, z: 1090, a: 40, b: 36, h: 52, e: 60 }, { x: LAKE.x, z: LAKE.z, a: 40, b: 40, h: LAKE.h, e: 0, r: LAKE.r }];
    this.buildHeights(); this.buildTerrain(); this.buildRoads(); this.buildSky(); this.place(forms);
  }
  /** biome weights at a point: [snow, plains, mountains]; what is left is desert. w is the blend width */
  biome(x, z, w = 45) {
    const n = noise(x * .006 + 5, z * .006) * 55 + noise(x * .021, z * .021 + 9) * 16, m = ss(-w, w, Math.min(x - 500, z - 500) + n), p = ss(-w, w, z - 620 + n) * (1 - m), s = ss(-w, w, x - 620 - n) * (1 - m); const k = Math.max(1, p + s + m); return [s / k, p / k, m / k];
  }
  raw(x, z) {
    const [s, p, m] = this.biome(x, z, 95), d = Math.max(0, 1 - s - p - m); let h = 0; const r = Math.hypot(x, z);
    if (d > 0) { let a = fbm(x * .0052 + 3, z * .0052 - 9, 5) * 17 + fbm(x * .022, z * .022, 3) * 2.2; const mesa = ss(.10, .20, fbm(x * .0066 + 40, z * .0066 + 21, 3) + .22 * ss(250, 470, r) - .10); a += mesa * (24 + 20 * fbm(x * .004 + 9, z * .004, 2)) * ss(120, 230, r); h += a * d; }
    if (p > 0) h += p * (5 + fbm(x * .0042 + 70, z * .0042, 3) * 17 + fbm(x * .02, z * .02, 2) * .9);
    if (s > 0) h += s * (9 + fbm(x * .0058 - 30, z * .0058 + 8, 4) * 26 + (1 - Math.abs(noise(x * .016 + z * .006, z * .011))) * 2.4);
    if (m > 0) { let g = 0, a = .55, f = .0046; for (let i = 0; i < 5; i++) { const q = 1 - Math.abs(noise(x * f + 11 * i, z * f - 7 * i)); g += a * q * q; a *= .46; f *= 2.1; } h += m * (4 + Math.pow(Math.max(0, g - .28), 1.45) * 178); }
    const e = Math.max(-x, -z, x - 720, z - 720), rim = ss(500, 592, e); return h + rim * ((d + .55 * p) * (56 + 46 * fbm(x * .012, z * .012, 3)) + (s + m) * (62 + 60 * fbm(x * .011, z * .011, 3)));
  }
  buildHeights() {
    const mk = (c, n, it, closed) => { const pts = c.getSpacedPoints(n), hs = pts.map(p => this.shape(p.x, p.z, this.raw(p.x, p.z) * (closed ? .55 : .8))), M = hs.length; for (let k = 0; k < it; k++) { const q = hs.slice(); for (let i = 0; i < M; i++) hs[i] = closed ? (q[(i + M - 2) % (M - 1)] + q[i] * 2 + q[(i + 1) % (M - 1)]) / 4 : (q[Math.max(0, i - 1)] + q[i] * 2 + q[Math.min(M - 1, i + 1)]) / 4; } const g = (closed ? .30 : .17) * c.getLength() / n; for (let k = 0; k < 3; k++) { for (let i = 1; i < M; i++) hs[i] = Math.min(hs[i], hs[i - 1] + g); for (let i = M - 2; i >= 0; i--) hs[i] = Math.min(hs[i], hs[i + 1] + g); } for (let k = 0; k < 14; k++) { const q = hs.slice(); for (let i = 1; i < M - 1; i++) hs[i] = (q[i - 1] + q[i] * 2 + q[i + 1]) / 4; } return [pts, hs]; };   // no grade steeper than a real mountain pass
    const [pa, ha] = mk(this.curve, 420, 40, true), nb = Math.round(this.curveB.getLength() / 4), [pb, hb] = mk(this.curveB, nb, 160, false); this.roadPts = pa; this.roadB = pb;
    const nearA = p => { let d = 1e9, h = 0; pa.forEach((q, i) => { const e = Math.hypot(q.x - p.x, q.z - p.z); if (e < d) { d = e; h = ha[i]; } }); return h; }; const h0 = nearA(pb[0]), h1 = nearA(pb[nb]); hb.forEach((h, i) => { hb[i] = lerp(h0, lerp(h1, h, ss(0, 26, nb - i)), ss(0, 26, i)); });
    const pts = [...pa, ...pb], hs = [...ha, ...hb], cell = new Map(), G = 40; pts.forEach((p, i) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const k = (Math.floor(p.x / G) + a) * 4096 + Math.floor(p.z / G) + b; (cell.get(k) || cell.set(k, []).get(k)).push(i); } });
    this.near = (x, z) => { let d = 1e9, h = 0; for (const i of cell.get(Math.floor(x / G) * 4096 + Math.floor(z / G)) || []) { const e = Math.hypot(pts[i].x - x, pts[i].z - z); if (e < d) { d = e; h = i; } } if (d > 60) return [d, 0]; const i = h; let best = d; h = hs[i]; for (const k of [i - 1, i]) { if (k < 0 || k + 1 >= pts.length || k === pa.length - 1) continue; const a = pts[k], b = pts[k + 1], ux = b.x - a.x, uz = b.z - a.z, t = sat(((x - a.x) * ux + (z - a.z) * uz) / (ux * ux + uz * uz)), e = Math.hypot(a.x + ux * t - x, a.z + uz * t - z); if (e <= best + 1e-6) { best = e; h = hs[k] + (hs[k + 1] - hs[k]) * t; } } return [best, h]; };
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = X0 + i * CELL, z = X0 + j * CELL, k = j * (N + 1) + i; let h = this.shape(x, z, this.raw(x, z)); const [d, rh] = this.near(x, z); if (d < 40) h = lerp(rh, h, ss(9.5, 38, d)); this.H[k] = h; const b = this.biome(x, z, 30); this.B.set([b[0] * 255, b[1] * 255, b[2] * 255, 255 * sat(1 - (d - 6) / 12)], k * 4); }
  }
  shape(x, z, h) { for (const f of this.flats) { if (f.r) { h = lerp(f.h, h, ss(f.r, f.r + 60, Math.hypot(x - f.x, z - f.z))); continue; } const dx = Math.max(0, Math.abs(x - f.x) - f.a), dz = Math.max(0, Math.abs(z - f.z) - f.b); h = lerp(f.h, h, ss(0, f.e, Math.hypot(dx, dz))); } return h; }
  /** exact height of the drawn triangle */
  terrain(x, z) {
    const u = (x - X0) / CELL, v = (z - X0) / CELL, i = Math.min(N - 1, Math.max(0, Math.floor(u))), j = Math.min(N - 1, Math.max(0, Math.floor(v))), a = sat(u - i), b = sat(v - j), H = this.H, k = j * (N + 1) + i;
    const h00 = H[k], h10 = H[k + 1], h01 = H[k + N + 1], h11 = H[k + N + 2]; return a + b <= 1 ? h00 + (h10 - h00) * a + (h01 - h00) * b : h11 + (h01 - h11) * (1 - a) + (h10 - h11) * (1 - b);
  }
  at(x, z) { const i = Math.min(N, Math.max(0, Math.round((x - X0) / CELL))), j = Math.min(N, Math.max(0, Math.round((z - X0) / CELL))), k = (j * (N + 1) + i) * 4, B = this.B; return [B[k] / 255, B[k + 1] / 255, B[k + 2] / 255]; }
  /** ground including ramps; `from` lets things under a ramp stay under it */
  ground(x, z, from = 1e9) {
    let h = this.terrain(x, z);
    for (const r of this.ramps) { const dx = x - r.x, dz = z - r.z; if (dx * dx + dz * dz > 40) continue; const lx = dx * r.c - dz * r.s, lz = dx * r.s + dz * r.c; if (Math.abs(lx) < 3.2 && Math.abs(lz) < 4.5) { const y = r.y + (lz + 4.5) / 9 * 2.6; if (y < from + 1.1 && y > h) h = y; } }
    return h;
  }
  normal(x, z, out) { const e = .6, a = this.ground(x - e, z), b = this.ground(x + e, z), c = this.ground(x, z - e), d = this.ground(x, z + e); return out.set(a - b, 2 * e, c - d).normalize(); }
  paved(x, z) { if (Math.abs(x + 206) < 17.5 && Math.abs(z) < 262) return 1; if (x > -192 && x < -132 && Math.abs(z + 30) < 72) return 1; if (Math.abs(x - 52) < 46 && Math.abs(z - 56) < 40) return 1; return this.near(x, z)[0] < 6.6 ? 1 : 0; }
  /** what you are standing on: grip factor, dust colour, name */
  surface(x, z) { const p = this.paved(x, z), b = this.at(x, z); if (Math.hypot(x - LAKE.x, z - LAKE.z) < LAKE.r - 3) return SURF.ice; const cold = b[0] > .5 || (b[2] > .5 && this.terrain(x, z) > 62); if (p) return cold ? SURF.roadIce : SURF.road; return cold ? SURF.snow : b[1] > .5 ? SURF.grass : b[2] > .5 ? SURF.rock : SURF.sand; }

  buildTerrain() {
    const n = N + 1, T_ = 48, TN = N / T_, base = n * n, skirt = TN * TN * 4 * (T_ + 1), P = new Float32Array((base + skirt) * 3), Nn = new Float32Array((base + skirt) * 3), Bb = new Uint8Array((base + skirt) * 4), H = this.H;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i; P[k * 3] = X0 + i * CELL; P[k * 3 + 1] = H[k]; P[k * 3 + 2] = X0 + j * CELL; const l = H[j * n + Math.max(0, i - 1)], r = H[j * n + Math.min(N, i + 1)], u = H[Math.max(0, j - 1) * n + i], d = H[Math.min(N, j + 1) * n + i], q = Math.hypot(l - r, 2 * CELL, u - d); Nn[k * 3] = (l - r) / q; Nn[k * 3 + 1] = 2 * CELL / q; Nn[k * 3 + 2] = (u - d) / q; } Bb.set(this.B);
    const pos = new THREE.BufferAttribute(P, 3), nor = new THREE.BufferAttribute(Nn, 3), bio = new THREE.BufferAttribute(Bb, 4, true); let sk = base; this.tiles = [];
    for (let tj = 0; tj < TN; tj++) for (let ti = 0; ti < TN; ti++) {
      const id = (i, j) => (tj * T_ + j) * n + ti * T_ + i, S = []; for (const e of [i => [i, 0], i => [i, T_], i => [0, i], i => [T_, i]]) { const row = []; for (let i = 0; i <= T_; i++) { const k = id(...e(i)); P.copyWithin(sk * 3, k * 3, k * 3 + 3); P[sk * 3 + 1] -= 9; Nn.copyWithin(sk * 3, k * 3, k * 3 + 3); Bb.copyWithin(sk * 4, k * 4, k * 4 + 4); row.push([k, sk++]); } S.push(row); }
      const geos = [1, 2, 4].map(st => { const I = []; for (let j = 0; j < T_; j += st) for (let i = 0; i < T_; i += st) { const a = id(i, j), b = id(i + st, j), c = id(i, j + st), d = id(i + st, j + st); I.push(a, c, b, b, c, d); } S.forEach((row, e) => { for (let i = 0; i < T_; i += st) { const [a, a2] = row[i], [b, b2] = row[i + st]; if (e === 0 || e === 3) I.push(a, b, a2, b, b2, a2); else I.push(a, a2, b, b, a2, b2); } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setAttribute('aBio', bio); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1)); return g; });
      let lo = 1e9, hi = -1e9; for (let j = 0; j <= T_; j += 2) for (let i = 0; i <= T_; i += 2) { const h = H[id(i, j)]; lo = Math.min(lo, h); hi = Math.max(hi, h); } const c = new THREE.Vector3(X0 + (ti + .5) * T_ * CELL, (lo + hi) / 2, X0 + (tj + .5) * T_ * CELL), R = Math.hypot(T_ * CELL * .7072, (hi - lo) / 2 + 9); for (const g of geos) g.boundingSphere = new THREE.Sphere(c, R); this.tiles.push({ geos, c });
    }
    const T = 256, D = new Uint8Array(T * T * 4), wrap = (f, x, y) => { const a = x / T, b = y / T; return lerp(lerp(f(a, b), f(a - 1, b), a), lerp(f(a, b - 1), f(a - 1, b - 1), a), b); };
    for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const k = (y * T + x) * 4; D[k] = 128 + 190 * wrap((a, b) => fbm(a * 6 + 20, b * 6 + 20, 5), x, y); D[k + 1] = 128 + 170 * wrap((a, b) => fbm(a * 22 + 60, b * 22 + 60, 4), x, y); D[k + 2] = 128 + 190 * wrap((a, b) => noise(a * 60 + 5, b * 60 + 5), x, y); D[k + 3] = 255; }
    const tex = this.noiseTex = new THREE.DataTexture(D, T, T); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true; tex.anisotropy = 8; tex.needsUpdate = true;
    const m = new THREE.MeshStandardMaterial({ roughness: .96, metalness: 0, side: THREE.DoubleSide });
    m.onBeforeCompile = s => { s.uniforms.tN = { value: tex }; s.uniforms.uLake = { value: new THREE.Vector3(LAKE.x, LAKE.z, LAKE.r) };
      s.vertexShader = 'attribute vec4 aBio; varying vec4 vB; varying vec3 vP; varying vec3 vNw;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvB = aBio; vP = position; vNw = normal;');
      s.fragmentShader = 'uniform sampler2D tN; uniform vec3 uLake; varying vec4 vB; varying vec3 vP; varying vec3 vNw; float gIce, gSnow;\n' + s.fragmentShader.replace('#include <color_fragment>', `
 vec3 a = texture2D(tN, vP.xz * .0061).rgb, b = texture2D(tN, vP.xz * .053).rgb, c = texture2D(tN, vP.xz * .31).rgb; float slope = 1. - normalize(vNw).y, k = (b.r - .5) * .22;
 vec4 w = vB; w.xyz = smoothstep(.32, .68, w.xyz + (b.g - .5) * .5); float dry = clamp(1. - w.x - w.y - w.z, 0., 1.);
 float band = texture2D(tN, vec2(vP.y * .031 + b.r * .02, .37)).r, fineb = texture2D(tN, vec2(vP.y * .16 + a.r * .1, .81)).g, det = .62 + .62 * fineb;
 vec3 sand = mix(vec3(.56,.40,.255), vec3(.68,.53,.36), a.r); sand = mix(sand, vec3(.40,.335,.21), smoothstep(.50,.72,a.g) * .65); sand *= .80 + .40 * mix(b.g, c.g, .5); sand = mix(sand, vec3(.36,.29,.22), smoothstep(.62, .74, c.b) * smoothstep(.45, .6, b.r) * .55);
 vec3 red = mix(vec3(.46,.235,.145), vec3(.70,.46,.30), band) * det, grey = mix(vec3(.20,.20,.205), vec3(.40,.385,.365), band) * (.55 + .8 * mix(fineb, c.g, .5));
 vec3 turf = mix(vec3(.17,.235,.075), vec3(.36,.36,.13), smoothstep(.35, .7, a.g + (b.g - .5) * .6)); turf *= .62 + .72 * mix(b.g, c.g, .6); turf = mix(turf, vec3(.30,.23,.14) * (.7 + .5 * c.g), smoothstep(.70, .80, b.r) * .7);
 vec3 snow = mix(vec3(.80,.86,.94), vec3(.95,.97,1.), smoothstep(.3, .7, b.g * .5 + a.r * .5)) * (.92 + .1 * c.g);
 vec3 col = dry * mix(sand, red, smoothstep(.12, .34, slope + k)) + w.y * mix(turf, mix(red, grey, .55), smoothstep(.16, .34, slope + k)); float cap = smoothstep(52., 74., vP.y + (a.r - .5) * 46. + (b.g - .5) * 18.); gSnow = w.x * (1. - smoothstep(.20, .38, slope + k)) + w.z * cap * (1. - smoothstep(.24, .40, slope + k));
 vec3 alp = mix(turf * .8, vec3(.27,.26,.22) * (.7 + .5 * c.g), smoothstep(14., 40., vP.y + (a.g - .5) * 30.)); col += w.x * mix(snow, grey * .9, smoothstep(.20, .38, slope + k)) + w.z * mix(mix(alp, grey, smoothstep(.10, .26, slope + k)), snow, cap * (1. - smoothstep(.24, .40, slope + k)));
 float ld = uLake.z - length(vP.xz - uLake.xy) + (b.g - .5) * 14.; gIce = smoothstep(0., 3., ld); float crack = smoothstep(.035, .0, abs(b.r - .5)) + smoothstep(.03, .0, abs(a.g - .52)) * .8; vec3 ice = mix(vec3(.30,.50,.60), vec3(.52,.70,.78), a.r) * (.85 + .3 * c.g); ice = mix(ice, vec3(.86,.94,.98), clamp(crack, 0., 1.) * .6 + smoothstep(.62, .75, a.r) * .7); col = mix(col, ice, gIce);
 col = mix(col, mix(vec3(.50,.41,.30), vec3(.72,.76,.80), w.x) * (.8 + .4 * c.g) * mix(1., .75, w.y), vB.w * .75 * (1. - gIce)); diffuseColor.rgb = col;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(mix(roughness, .72, gSnow), .14 + .3 * c.g, gIce);')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
 { float e = .35; float k0 = c.g * .5 + b.g; float kx = texture2D(tN, (vP.xz + vec2(e,0.)) * .31).g * .5 + texture2D(tN, (vP.xz + vec2(e,0.)) * .053).g; float kz = texture2D(tN, (vP.xz + vec2(0.,e)) * .31).g * .5 + texture2D(tN, (vP.xz + vec2(0.,e)) * .053).g;
   float fade = exp(-length(vViewPosition) * .012) * (1. - .9 * gIce) * (1. - .5 * gSnow); normal = normalize(normal + (viewMatrix * vec4((k0 - kx) * 1.3, 0., (k0 - kz) * 1.3, 0.)).xyz * fade); }`); };
    for (const t of this.tiles) { t.mesh = new THREE.Mesh(t.geos[0], m); t.mesh.receiveShadow = true; this.scene.add(t.mesh); }
  }
  ribbon(pts, w, close, tex, rep, y = .06) {
    const P = [], U = [], I = [], M = 4; let d = 0; const n = pts.length;
    for (let i = 0; i < n; i++) { const a = pts[close ? (i + n - 1) % n : Math.max(0, i - 1)], b = pts[close ? (i + 1) % n : Math.min(n - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z), nx = -(b.z - a.z) / l, nz = (b.x - a.x) / l; if (i) d += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z);
      for (let k = 0; k <= M; k++) { const o = (k / M - .5) * w, x = pts[i].x + nx * o, z = pts[i].z + nz * o; P.push(x, this.terrain(x, z) + y, z); U.push(k / M, d / rep); } if (i) for (let k = 0; k < M; k++) { const q = (i - 1) * (M + 1) + k; I.push(q, q + 1, q + M + 1, q + 1, q + M + 2, q + M + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
    if (g.attributes.normal.getY(0) < 0) { g.setIndex(I.reverse()); g.computeVertexNormals(); }
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, roughness: .88, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })); m.receiveShadow = true; m.renderOrder = 1; this.scene.add(m); return m;
  }
  buildRoads() {
    const paint = (w, h, f, seed = 4) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), r = rng(seed); f(x, r); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
    const asphalt = (x, r, w, h, base, edge) => { x.fillStyle = base; x.fillRect(0, 0, w, h); for (let i = 0; i < w * h / 26; i++) { const v = r() * 60 | 0; x.fillStyle = `rgba(${v + 50},${v + 46},${v + 40},.28)`; x.fillRect(r() * w, r() * h, 1.6, 1.6); }
      for (let i = 0; i < 9; i++) { x.fillStyle = `rgba(20,18,16,${.08 + r() * .1})`; x.fillRect(r() * w, r() * h, 30 + r() * 90, 20 + r() * 90); } x.strokeStyle = 'rgba(18,16,15,.55)'; for (let i = 0; i < 7; i++) { x.beginPath(); let a = r() * w, b = r() * h; x.moveTo(a, b); for (let k = 0; k < 9; k++) x.lineTo(a += (r() - .5) * 34, b += r() * 26); x.stroke(); }
      if (edge) { x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 260; i++) { const s = 3 + r() * 9, e = i % 2 ? r() * 7 : w - r() * 7; x.beginPath(); x.arc(e, r() * h, s, 0, 7); x.fill(); } x.globalCompositeOperation = 'source-over'; } };
    const road = paint(256, 512, (x, r) => { asphalt(x, r, 256, 512, '#5a554e', true); x.fillStyle = 'rgba(232,222,196,.85)'; x.fillRect(22, 0, 5, 512); x.fillRect(229, 0, 5, 512); x.fillStyle = 'rgba(226,160,60,.9)'; x.fillRect(125, 40, 6, 220); x.fillStyle = 'rgba(30,27,24,.18)'; for (const a of [58, 98, 152, 192]) x.fillRect(a, 0, 14, 512); });
    this.ribbon(this.curve.getSpacedPoints(420), 13, false, road, 16); this.ribbon(this.roadB, 13, false, road, 16, .075);
    const st = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => new THREE.Vector3(lerp(a[0], b[0], i / n), 0, lerp(a[1], b[1], i / n)));
    const rw = paint(512, 512, (x, r) => { asphalt(x, r, 512, 512, '#4e4b47'); x.fillStyle = 'rgba(236,230,214,.9)'; x.fillRect(10, 0, 7, 512); x.fillRect(495, 0, 7, 512); x.fillRect(249, 60, 14, 260); x.fillStyle = 'rgba(14,13,12,.22)'; x.fillRect(200, 0, 22, 512); x.fillRect(290, 0, 22, 512); }, 9);
    this.ribbon(st([-206, -262], [-206, 262], 90), 35, false, rw, 40, .05);
    const slab = paint(512, 512, (x, r) => { asphalt(x, r, 512, 512, '#8d877b'); x.strokeStyle = 'rgba(40,36,32,.6)'; x.lineWidth = 3; for (let i = 0; i <= 4; i++) { x.beginPath(); x.moveTo(i * 128, 0); x.lineTo(i * 128, 512); x.moveTo(0, i * 128); x.lineTo(512, i * 128); x.stroke(); } x.fillStyle = 'rgba(30,24,18,.18)'; for (let i = 0; i < 6; i++) { x.beginPath(); x.ellipse(r() * 512, r() * 512, 20 + r() * 40, 14 + r() * 26, r() * 3, 0, 7); x.fill(); } }, 14);
    const pad = (x, z, w, d) => { const m = this.ribbon(st([x, z - d / 2], [x, z + d / 2], Math.ceil(d / 5)), w, false, slab, 24, .035); const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * w / 24); m.renderOrder = 0; };
    pad(-162, -30, 60, 144); pad(-162, -148, 60, 92); pad(52, 56, 92, 80); this.ribbon(st([-90, 52], [-134, 30], 12), 12, false, road, 16, .07);
    const num = paint(512, 256, x => { x.clearRect(0, 0, 512, 256); x.fillStyle = 'rgba(238,232,216,.92)'; for (let i = 0; i < 12; i++) if (i !== 6) x.fillRect(16 + i * 41, 130, 24, 120); x.font = '700 120px sans-serif'; x.textAlign = 'center'; x.fillText('07', 256, 108); }); num.wrapS = num.wrapT = THREE.ClampToEdgeWrapping;
    for (const s of [-1, 1]) { const q = new THREE.Mesh(new THREE.PlaneGeometry(33, 17), new THREE.MeshStandardMaterial({ map: num, transparent: true, roughness: .9, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 })); q.rotation.set(-Math.PI / 2, 0, s > 0 ? 0 : Math.PI); q.position.set(-206, this.terrain(-206, s * 246) + .09, s * 246); q.receiveShadow = true; q.renderOrder = 2; this.scene.add(q); }
  }
  buildSky() { const s = this.sky = new THREE.Mesh(new THREE.SphereGeometry(4, 48, 24), skyMaterial()); s.frustumCulled = false; s.renderOrder = -5; this.scene.add(s); this.scene.fog = new THREE.FogExp2(new THREE.Color().setRGB(.72, .655, .56), .00125); this.haze = [[.72, .655, .56], [.74, .80, .88], [.70, .75, .74], [.62, .69, .78]].map(c => new THREE.Color().setRGB(...c)); }

  // ---------------------------------------------------------------- buildings, props, rocks, trees
  place(forms) {
    this.geo = {}; const mats = {}, chunksOf = {};
    for (const f of [forms.world, forms.nature]) {
      const src = f.geo, ix = src.index.array, dat = src.attributes.aData.array, pa = src.attributes.position.array, na = src.attributes.normal.array, mat = bodyMaterial(f.rig.pal); mat.side = THREE.DoubleSide;
      const per = f.rig.parts.map(() => []); for (let i = 0; i < ix.length; i += 3) per[dat[ix[i] * 4]].push(ix[i], ix[i + 1], ix[i + 2]);
      f.rig.parts.forEach((p, k) => { const map = new Map(), P = [], Q = [], D = [], J = per[k].map(i => { let q = map.get(i); if (q === undefined) { q = map.size; map.set(i, q); P.push(pa[i * 3], pa[i * 3 + 1], pa[i * 3 + 2]); Q.push(na[i * 4], na[i * 4 + 1], na[i * 4 + 2], 0); D.push(dat[i * 4 + 3], dat[i * 4 + 1], dat[i * 4 + 2], 0); } return q; });
        const c = new THREE.BufferGeometry(); c.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); c.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(Q), 4, true)); c.setAttribute('aData', new THREE.BufferAttribute(new Uint8Array(D), 4)); c.setIndex(J); c.computeBoundingSphere(); c.computeBoundingBox(); this.geo[p.n] = c; mats[p.n] = mat; chunksOf[p.n] = p.chunks; if (p.chunks) this.D.type(p.n, c, p.chunks, mat); });
    }
    this.mat = mats.crate; this.natMat = mats.grass; const Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), S = new THREE.Vector3(), Pp = new THREE.Vector3(), lists = {}, D = Math.PI / 180;
    const put = (n, x, z, yaw = 0, s = 1, dy = 0, tilt) => { Q.setFromAxisAngle(Y, yaw); if (tilt) Q.multiply(tilt); const y = this.terrain(x, z) + dy, M = new THREE.Matrix4().compose(Pp.set(x, y, z), Q, S.setScalar(s)); (lists[n] ||= []).push({ M, o: chunksOf[n] ? this.D.add(n, M, yaw, s) : null }); return y; };
    // --- desert: yard, airfield, quarry
    put('depot', 62, 82, 180 * D);
    for (const [x, z, a, k, l] of [[18, 84, 0, 'A', 0], [21, 84, 0, 'B', 0], [19.5, 84, 0, 'A', 1], [88, 34, 90, 'B', 0], [88, 31, 90, 'A', 0], [30, 90, 90, 'A', 0], [92, 70, 12, 'A', 0], [212, -262, 30, 'B', 0], [218, -266, 34, 'A', 0], [258, -258, 80, 'A', 0], [-148, -86, 0, 'B', 0], [-144, -86, 0, 'A', 0], [978, -36, 0, 'B', 0], [982, -36, 0, 'A', 0], [930, -88, 90, 'B', 0]]) put('container' + k, x, z, a * D, 1, l * 2.6);
    put('tank', 12, 66, .3); put('sign', 4, -14, -20 * D); for (const [x, z, a] of [[14, 20, 90], [40, 22, -90], [90, 50, 180], [14, 60, 0], [-134, -10, 180], [-134, 34, 180], [-134, -92, 180], [926, -30, 90], [990, -84, -90]]) put('lamp', x, z, a * D);
    put('hangar', -152, -66, -90 * D); put('tower', -140, 22, 200 * D); for (let i = 0; i < 5; i++) put('barrier', -133, -26 + i * 3.3, 0);
    const rp = (x, z, a) => { const g = put('ramp', x, z, a); this.ramps.push({ x, z, y: g, c: Math.cos(a), s: Math.sin(a) }); }, onRoad = (c, u, side) => { const p = c.getPointAt(u), t = c.getTangentAt(u), a = Math.atan2(t.x, t.z); rp(p.x + Math.cos(a) * side, p.z - Math.sin(a) * side, a); };
    onRoad(this.curve, .27, 12); onRoad(this.curve, .52, -12); onRoad(this.curve, .80, 12); rp(60, -40, 150 * D); rp(72, -62, -30 * D); rp(-40, 130, 70 * D); rp(130, 60, 200 * D); onRoad(this.curveB, .12, 12); onRoad(this.curveB, .72, -12);
    // --- plains: farm, wind turbines
    put('barn', 128, 1026, 200 * D); put('silo', 146, 1036); put('silo', 152.5, 1036, 1); put('house', 182, 998, 100 * D);
    for (const [x0, z0, x1, z1] of [[104, 972, 146, 972], [158, 972, 202, 972], [104, 972, 104, 1048], [202, 972, 202, 1048], [104, 1048, 202, 1048]]) { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 4.2); for (let i = 0; i < n; i++) put('fence', lerp(x0, x1, (i + .5) / n), lerp(z0, z1, (i + .5) / n), Math.abs(x1 - x0) > 1 ? 0 : 90 * D); }
    this.rotors = []; for (const [x, z] of [[-240, 860], [-330, 960], [-160, 1090], [330, 1120], [-420, 780]]) { const y = put('turbine', x, z, 200 * D), m = new THREE.Mesh(this.geo.rotor, this.natMat); m.position.set(x + Math.sin(200 * D) * 2.35, y + 29.6, z + Math.cos(200 * D) * 2.35); m.rotation.order = 'YXZ'; m.rotation.y = 200 * D; m.castShadow = true; this.scene.add(m); this.rotors.push({ m, home: m.position.clone(), o: lists.turbine.at(-1).o, a: x, v: .9 }); }
    // --- snow base and mountain station
    put('bunker', 962, -76, 0); put('dome', 938, -52); put('cabin', 990, -58, -90 * D); put('cabin', 842, 300, 40 * D); put('cabin', 1168, 238, -120 * D);
    put('dish', 818, 1100, 160 * D); put('dish', 846, 1106, 200 * D); put('bunker', 832, 1072, 180 * D); for (let i = 0; i < 9; i++) { const p = this.curveB.getPointAt(.40 + i * .033), t = this.curveB.getTangentAt(.40 + i * .033); put('pylon', p.x + t.z * 17, p.z - t.x * 17, Math.atan2(t.x, t.z)); }
    // --- scatter
    const r = rng(21), tq = new THREE.Quaternion(), eu = new THREE.Euler(), free = (x, z, m) => this.near(x, z)[0] > m && !this.flats.some(f => f.r ? Math.hypot(x - f.x, z - f.z) < f.r + 5 : Math.abs(x - f.x) < f.a + 6 && Math.abs(z - f.z) < f.b + 6) && !this.ramps.some(q => Math.hypot(q.x - x, q.z - z) < 26), steep = (x, z) => 1 - this.normal(x, z, Pp).y, any = () => [X0 + 60 + r() * (SIZE - 120), X0 + 60 + r() * (SIZE - 120)], tl = () => tq.setFromEuler(eu.set((r() - .5) * .3, 0, (r() - .5) * .3));
    for (const [x, z, s] of [[204, -232, 2.2], [262, -212, 1.8], [276, -236, 2.4], [240, -274, 2.1], [206, -206, 1.4]]) put('rock2', x, z, x, s, -.4);
    for (let i = 0; i < 4200; i++) {
      const [x, z] = any(), b = this.at(x, z), dry = 1 - b[0] - b[1] - b[2], q = r(), wood = noise(x * .011 + 60, z * .011); if (!free(x, z, 12)) continue; const st = steep(x, z);
      if (dry > .6) { if (i % 11 === 0) { const k = r() < .3 ? 2 : r() < .6 ? 0 : 1, s = .6 + r() * r() * 2.4; put('rock' + k, x, z, r() * 6.3, s, -.2 * s, tl()); } else if (i % 11 === 1) put('cactus', x, z, r() * 6.3, .8 + r() * .8, -.1); else if (noise(x * .02, z * .02) > -.12) put('scrub', x, z, r() * 6.3, .7 + r() * 1.3, -.05); }
      else if (b[1] > .6) { if (st < .2 && wood > .16 && q < .30) put('oak', x, z, r() * 6.3, .85 + r() * .8, -.1); else if (st < .2 && q < .035) put('oak', x, z, r() * 6.3, 1 + r() * .7, -.1); else if (st < .1 && q > .93 && z > 700) put('hay', x, z, r() * 6.3, 1); else if (q > .5 && q < .52) put('crag0', x, z, r() * 6.3, .6 + r(), -.2, tl()); }
      else if (b[0] > .6) { if (st < .28 && wood > .02 && q < .62) put('pineSnow', x, z, r() * 6.3, .75 + r() * .85, -.2); else if (q > .93) put('cragSnow', x, z, r() * 6.3, .7 + r() * 1.6, -.3, tl()); }
      else if (b[2] > .6) { const y = this.terrain(x, z); if (y < 46 && st < .3 && wood > -.08 && q < .6) put('pine', x, z, r() * 6.3, .75 + r() * .8, -.2); else if (q > .86) put(y > 60 ? 'cragSnow' : q > .95 ? 'crag1' : 'crag0', x, z, r() * 6.3, .7 + r() * 1.5, -.3, tl()); }
    }
    for (let i = 0; i < 34; i++) { const a = r() * 6.3, d = LAKE.r + r() * 14; put('ice', LAKE.x + Math.cos(a) * d, LAKE.z + Math.sin(a) * d, r() * 6.3, .8 + r() * 1.4, -.1); }
    this.chunks = [];
    for (const n in lists) { const L = lists[n], cells = {}, many = L.length > 14; for (const e of L) (cells[many ? Math.floor(e.M.elements[12] / 196) + ',' + Math.floor(e.M.elements[14] / 196) : e.M.elements[12]] ||= []).push(e);
      for (const k in cells) { const m = new THREE.InstancedMesh(this.geo[n], mats[n], cells[k].length); cells[k].forEach((e, i) => { m.setMatrixAt(i, e.M); if (e.o) e.o.inst = [m, i]; }); m.castShadow = n !== 'scrub'; m.receiveShadow = true; m.computeBoundingSphere(); m.userData.far = { scrub: 300, fence: 420, hay: 420, cactus: 420, ice: 500, lamp: 600, rock0: 620, rock1: 620, crag0: 620, cragSnow: 620 }[n] || 1100; this.scene.add(m); this.chunks.push(m); } }
    this.spots = { scout: { x: 33, z: 40, yaw: 2.3 }, blade: { x: 53, z: 37, yaw: 2.7 }, raptor: { x: -176, z: -26, yaw: 0 }, titan: { x: -163, z: -146, yaw: 0 }, truck: { x: 236, z: -232, yaw: -.7 }, tank: { x: 950, z: -42, yaw: -1.9 }, bike: { x: 152, z: 1000, yaw: 2.6 } }; this.propSpots = [];
    for (const [x, z, n, k] of [[74, 60, 6, 'crate'], [30, 62, 5, 'barrel'], [-150, -34, 6, 'barrel'], [-146, 0, 5, 'crate'], [222, -222, 6, 'barrel'], [250, -240, 5, 'crate'], [60, 28, 4, 'crate'], [2, -30, 5, 'barrel'], [136, 1006, 4, 'crate'], [172, 1016, 3, 'barrel'], [974, -62, 5, 'barrel'], [944, -76, 5, 'crate'], [840, 1088, 5, 'barrel']]) for (let i = 0; i < n; i++) this.propSpots.push({ k, x: x + (i % 3) * 1.7 + r() * .3, z: z + (i / 3 | 0) * 1.8 + r() * .3, yaw: r() * .5 });
    // grass that follows the camera across the plains
    const g = this.grass = new THREE.InstancedMesh(this.geo.grass, this.natMat, 2300); g.frustumCulled = false; g.receiveShadow = true; g.count = 0; this.scene.add(g); this.gx = 1e9;
  }
  growGrass(cam) {
    const step = 2.05, R = 48; if (Math.hypot(cam.x - this.gx, cam.z - this.gz) < 5) return; this.gx = cam.x; this.gz = cam.z; const g = this.grass, M = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s = new THREE.Vector3(); let n = 0; const b0 = this.at(cam.x, cam.z); if (b0[1] + b0[2] < .02 && this.at(cam.x + R, cam.z)[1] + this.at(cam.x, cam.z + R)[1] + this.at(cam.x - R, cam.z)[1] < .02) { g.count = 0; return; }
    for (let a = Math.floor((cam.x - R) / step); a < (cam.x + R) / step; a++) for (let b = Math.floor((cam.z - R) / step); b < (cam.z + R) / step && n < 2300; b++) { const h = PERM[(a & 255) + PERM[b & 255]] / 255, h2 = PERM[(b & 255) + PERM[(a + 31) & 255]] / 255, x = (a + h) * step, z = (b + h2) * step, d = Math.hypot(x - cam.x, z - cam.z); if (d > R) continue; const w = this.at(x, z), gr = w[1] + w[2] * (this.terrain(x, z) < 30 ? .5 : 0); if (gr < .45 + h * .3 || this.near(x, z)[0] < 8) continue; const k = (.65 + h2 * .8) * Math.min(1, (R - d) / 12); M.compose(p.set(x, this.terrain(x, z), z), q.setFromAxisAngle(Y, h * 6.3), s.set(k, k * (.7 + h * .7), k)); g.setMatrixAt(n++, M); }
    g.count = n; g.instanceMatrix.needsUpdate = true;
  }
  update(cam, dt = .016) {
    const c = cam.position; this.sky.position.copy(c); for (const m of this.chunks) { const s = m.boundingSphere; m.visible = s.center.distanceTo(c) - s.radius < m.userData.far; } for (const t of this.tiles) { const d = Math.max(0, t.c.distanceTo(c) - 175); t.mesh.geometry = t.geos[d < 130 ? 0 : d < 420 ? 1 : 2]; }
    this.growGrass(c); for (const r of this.rotors) { if (r.o.dead && !r.gone) { r.gone = 1; r.vy = 0; } r.a += r.v * dt; r.m.rotation.z = r.a; if (r.gone && r.m.visible) { r.vy -= 14 * dt; r.m.position.y += r.vy * dt; r.m.rotation.x += dt * .5; if (r.m.position.y < this.terrain(r.m.position.x, r.m.position.z) + 1) { r.m.position.y = this.terrain(r.m.position.x, r.m.position.z) + .8; r.m.rotation.x = Math.PI / 2; r.v = 0; r.vy = 0; } } }
    const w = this.at(c.x, c.z), k = 1 - Math.exp(-dt * .8), f = this.scene.fog.color, t = this._f ||= new THREE.Color(); t.copy(this.haze[0]).multiplyScalar(Math.max(0, 1 - w[0] - w[1] - w[2])); for (let i = 0; i < 3; i++) t.add((this._g ||= new THREE.Color()).copy(this.haze[i + 1]).multiplyScalar(w[i])); if (this.first === undefined) { this.first = 1; f.copy(t); } f.lerp(t, k); this.sky.material.uniforms.hz.value.copy(f); this.snowy = (this.snowy || 0) + ((w[0] + (w[2] > .5 && c.y > 60 ? .6 : 0)) - (this.snowy || 0)) * k;
  }
  /** small top-down map */
  map(n) { const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), I = x.createImageData(n, n), P = [[196, 154, 104], [226, 234, 243], [122, 138, 62], [120, 118, 112]]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = X1 - (i + .5) / n * SIZE, Z = X1 - (j + .5) / n * SIZE, b = this.at(X, Z), w = [Math.max(0, 1 - b[0] - b[1] - b[2]), ...b], s = 1 + (this.terrain(X + 6, Z) - this.terrain(X - 6, Z)) * .035, k = (j * n + i) * 4; const y = this.terrain(X, Z), cap = b[2] > .4 && y > 62; for (let q = 0; q < 3; q++) I.data[k + q] = (cap ? 235 : w.reduce((a, v, e) => a + v * P[e][q], 0)) * Math.min(1.25, Math.max(.55, s)); if (Math.hypot(X - LAKE.x, Z - LAKE.z) < LAKE.r) I.data.set([120, 180, 200], k); I.data[k + 3] = 255; } x.putImageData(I, 0, 0); x.strokeStyle = '#4a443d'; x.lineWidth = Math.max(1.5, n / 110); for (const L of [this.roadPts, this.roadB]) { x.beginPath(); L.forEach((p, i) => x[i ? 'lineTo' : 'moveTo']((X1 - p.x) / SIZE * n, (X1 - p.z) / SIZE * n)); x.stroke(); } return c; }
}
