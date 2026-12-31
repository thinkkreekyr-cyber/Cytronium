// Small rigid-body physics: sprung wheels, tyre grip, wings. Behaviour comes from the forces, not scripts.
import * as THREE from 'three';
import { SCALE } from './robot.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const G = 14; const Y = V(0, 1, 0);
const a = V(), b = V(), c = V(), n = V(), f = V(), s = V(), F = V(), t1 = V(), t2 = V(), dq = new THREE.Quaternion(), iq = new THREE.Quaternion();

export class Body {
  constructor(m, size, cg = 0) { this.m = m; this.p = V(); this.q = new THREE.Quaternion(); this.v = V(); this.w = V(); this.cg = cg; const [x, y, z] = size; this.I = V((y * y + z * z) / 12 * m, (x * x + z * z) / 12 * m, (x * x + y * y) / 12 * m); this.F = V(); this.T = V(); this.pts = []; this.fric = .5; this.rest = .1; this.hit = 0; this.contacts = 0; }
  force(fv, at) { this.F.add(fv); this.T.add(t1.subVectors(at, this.p).cross(fv)); }
  velAt(p, o) { return o.subVectors(p, this.p).cross(t2.copy(this.w).negate()).add(this.v); }
  invI(v) { v.applyQuaternion(iq.copy(this.q).invert()); v.set(v.x / this.I.x, v.y / this.I.y, v.z / this.I.z); return v.applyQuaternion(this.q); }
  impulse(j, at) { this.v.addScaledVector(j, 1 / this.m); this.w.add(this.invI(t1.subVectors(at, this.p).cross(j))); }
  integrate(dt) { this.v.addScaledVector(this.F, dt / this.m); this.v.y -= G * dt; this.w.addScaledVector(this.invI(this.T), dt); this.F.set(0, 0, 0); this.T.set(0, 0, 0); this.p.addScaledVector(this.v, dt); const l = this.w.length(); if (l > 14) this.w.multiplyScalar(14 / l); if (l > 1e-6) { dq.setFromAxisAngle(t1.copy(this.w).normalize(), this.w.length() * dt); this.q.premultiply(dq).normalize(); } }
  /** push out along normal nn by depth d and cancel approach speed with friction */
  contact(at, nn, d) {
    const r = V().subVectors(at, this.p); this.velAt(at, a); const vn = a.dot(nn); this.p.addScaledVector(nn, d * .6); this.contacts++;
    if (vn < 0) {
      const k = q => 1 / this.m + this.invI(b.copy(r).cross(q)).cross(r).dot(q); const j = -(1 + (vn < -2 ? this.rest : 0)) * vn / k(nn); this.impulse(F.copy(nn).multiplyScalar(j), at); if (-vn > this.hit) { this.hit = -vn; this.hitN = nn.clone(); this.hitP = at.clone(); }
      const tv = a.addScaledVector(nn, -vn), tl = tv.length(); if (tl > .01) { tv.multiplyScalar(1 / tl); const jt = Math.min(this.fric * j, tl / k(tv)); this.impulse(F.copy(tv).multiplyScalar(-jt), at); }
    }
  }
  collide(world, solids) {
    const near = solids.length ? solids.filter(o => !o.gone && Math.hypot(o.x - this.p.x, o.z - this.p.z) < o.r + this.rad && this.p.y - this.rad < o.y1 && this.p.y + this.rad > o.y0) : solids;
    for (const l of this.pts) {
      c.copy(l).applyQuaternion(this.q).add(this.p); const g = world.ground(c.x, c.z, this.p.y); if (c.y < g) this.contact(V().copy(c), world.normal(c.x, c.z, n).clone(), (g - c.y) * n.y);
      for (const o of near) { if (o.gone) continue; const e = inside(o, c.x, c.y, c.z); if (!e) continue;
        if (o.st) { this.velAt(c, a); const vn = -a.dot(e.n); if (vn > 2 && this.m * vn > o.st.T.push && (e.n.y < .5 || vn > 9)) { o.gone = true; const v = this.v.clone(), cost = Math.min(world.D.ram(o.st, o.ci, this.v, this.m), this.m * vn * .85); this.impulse(F.copy(e.n).multiplyScalar(cost).setY(F.y * .2), V().copy(c).lerp(this.p, .6)); this.broke = (this.broke || 0) + cost / this.m; this.brokeP = c.clone(); continue; } }
        this.contact(V().copy(c), e.n, e.d); }
    }
  }
}
/** point inside an oriented box: nearest way out */
export function inside(o, x, y, z) {
  if (y > o.y1 || y < o.y0) return null; const dx = x - o.x, dz = z - o.z, lx = dx * o.c - dz * o.s, lz = dx * o.s + dz * o.c; const px = o.w - Math.abs(lx), pz = o.d - Math.abs(lz); if (px < 0 || pz < 0) return null; const py = o.y1 - y;
  if (py < Math.min(px, pz)) return { d: py, n: V(0, 1, 0) }; const sx = Math.sign(lx) || 1, sz = Math.sign(lz) || 1; return px < pz ? { d: px, n: V(o.c * sx, 0, -o.s * sx) } : { d: pz, n: V(o.s * sz, 0, o.c * sz) };
}
export function boxPts(x, y0, y1, z, cg, k = 5) { const P = []; for (const y of [y0, y1]) { for (let i = 0; i < k; i++) for (const e of [-1, 1]) P.push(V((i / (k - 1) * 2 - 1) * x, y - cg, e * z)); for (const e of [-1, 1]) for (const zz of [-.5, 0, .5]) P.push(V(e * x, y - cg, zz * z)); } return P; }

/** what a form behaves like: 'jet' for anything that flies */
export const clsOf = k => SPEC[k]?.cls || (SPEC[k]?.snd ? 'car' : k);
export const SPEC = { // m mass, spool: seconds for the engine to answer, slick: how much soft ground matters
  bike: { m: 260, cg: .55, drive: 17, power: 420, top: 66, brake: 14, mu: 1.35, steer: .5, droop: .11, zeta: .42, boost: 13, lat: .96, base: 2.0, spool: .10, slick: .85 },
  truck: { m: 9800, cg: 1.15, drive: 8.5, power: 120, top: 33, brake: 12, mu: 1.12, steer: .50, droop: .24, zeta: .32, boost: 5, lat: .62, base: 4.4, spool: .5, slick: .55 },
  tank: { m: 41000, cg: 1.0, drive: 7.5, power: 95, top: 19, brake: 11, mu: 1.15, steer: 0, droop: .20, zeta: .34, boost: 5, lat: .45, base: 4.2, spool: .6, slick: .4 },
  scout: { m: 1150, cg: .45, drive: 14, power: 330, top: 54, brake: 17, mu: 1.32, steer: .60, droop: .14, zeta: .36, boost: 9, lat: .34, base: 2.58, spool: .16, slick: .9, snd: 'car' },
  blade: { m: 1350, cg: .36, drive: 18, power: 620, top: 76, brake: 20, mu: 1.55, steer: .52, droop: .09, zeta: .42, boost: 14, lat: .30, base: 2.77, spool: .12, slick: 1.05, snd: 'super' },
  raptor: { cls: 'jet', m: 19000, cg: 1.3, drive: 0, power: 0, top: 155, brake: 13, mu: 1.0, steer: .60, droop: .16, zeta: .5, boost: 26, lat: .85, base: 3.44, spool: .3, slick: .9, snd: 'jet', body: [5, 2, 8], solid: [2.4, 2.3, 8.4],
    pts: [[.95, .85, 1.9, 3.3], [0, 1.3, 4.6], [3.25, 1.6, -1.6], [-3.25, 1.6, -1.6], [1.5, 2.6, -3.2], [-1.5, 2.6, -3.2]], fl: { th: 22, ab: 24, v0: 18, v1: 52, roll: 5.0, rmax: 5, turn: 6.8, vr: 48, up: 58, lift: .048, drag: 1 } },
  titan: { cls: 'jet', m: 125000, cg: 1.9, drive: 0, power: 0, top: 105, brake: 12, mu: 1.0, steer: .80, droop: .22, zeta: .55, boost: 12, lat: .85, base: 5.6, spool: .6, slick: .8, snd: 'heavy', body: [9, 4, 13], solid: [3.6, 4.4, 14.6],
    pts: [[1.4, .7, 3.6, 5.6], [0, 1.8, 7.4], [7.2, 3.6, -.4], [-7.2, 3.6, -.4], [0, 5.6, -6.6], [2.7, 1.5, 2.2], [-2.7, 1.5, 2.2]], fl: { th: 14.5, ab: 11, v0: 14, v1: 38, roll: 1.9, rmax: 1.25, turn: 2.6, vr: 34, up: 48, lift: .085, drag: 1.9, lev: 80 } },
};
for (const f in SCALE) { const k = SPEC[f], K = SCALE[f]; for (const a of ['cg', 'droop', 'base']) k[a] *= K; for (const a of ['body', 'solid']) if (k[a]) k[a] = k[a].map(x => x * K); if (k.pts) k.pts = k.pts.map(p => p.map(x => x * K)); }      // lengths follow the size of the form
export class Vehicle {
  constructor(rig) {
    const k = this.k = SPEC[rig.kind], S = rig.k || 1; this.kind = rig.kind; const jet = this.jet = k.cls === 'jet'; const [w, h, l] = rig.size; const b = this.body = new Body(k.m, jet ? k.body : [w, h, l], k.cg); b.rad = Math.hypot(w, l) / 2;
    b.pts = jet ? [...boxPts(...k.pts[0], k.cg, 3), ...k.pts.slice(1).map(q => V(q[0], q[1] - k.cg, q[2]))] : rig.kind === 'bike' ? [...boxPts(.25 * S, .45 * S, 1.05 * S, 1.38 * S, k.cg, 2), V(.40 * S, 1.08 * S - k.cg, .62 * S), V(-.40 * S, 1.08 * S - k.cg, .62 * S)] : boxPts(w / 2 * .96, { truck: .85, tank: .62 }[rig.kind] || .26, h * (k.snd ? .9 : .95), l / 2 * .98, k.cg);
    this.wheels = []; for (const q of rig.wheels) for (const e of q.x ? [1, -1] : [1]) this.wheels.push({ l: V(q.x * e, q.y - k.cg, q.z), r: q.r, steer: q.steer, drive: q.drive, front: q.z > 0, comp: k.droop, prev: k.droop, spin: 0, w: 0, slip: 0, on: false, side: e });
    this.nd = this.wheels.filter(w => w.drive).length || 1; this.steer = 0; this.speed = 0; this.gear = 0; this.air = 0; this.thr = 0; this.slip = 0; this.alpha = 0; this.gload = 1; this.tq = 0; this.track = [0, 0]; this.lean = 0; this.acc = 0; this.surf = null;
  }
  setPose(pos, q, vel) { const b = this.body; b.q.copy(q); b.p.set(0, this.k.cg, 0).applyQuaternion(q).add(pos); b.v.copy(vel); b.w.set(0, 0, 0); for (const w of this.wheels) { w.comp = w.prev = this.k.droop; } }
  origin(o) { return o.set(0, -this.k.cg, 0).applyQuaternion(this.body.q).add(this.body.p); }
  step(dt, inp, world, solids) {
    const B = this.body, k = this.k, nw = this.wheels.length, up = V(0, 1, 0).applyQuaternion(B.q), fw = V(0, 0, 1).applyQuaternion(B.q), sp = B.v.dot(fw), V_ = B.v.length(); this.speed = sp; let on = 0; this.slip = 0;
    // most steering the tyres can use at this speed (wheelbase * grip / v^2), a little more when sliding on the handbrake
    const tank = this.kind === 'tank', bike = this.kind === 'bike'; let surfMu = 1; const maxS = Math.min(k.steer, k.base * k.mu * G / Math.max(9, sp * sp) * (inp.hand ? 2.2 : bike ? .56 : 1.05) + (inp.hand ? .16 : bike ? .004 : .035)); this.steer += clamp(inp.steer * maxS - this.steer, -dt * 2.6, dt * 2.6);
    const kk = B.m * G / (nw * k.droop), cc = 2 * k.zeta * Math.sqrt(kk * B.m / nw);
    let thr = inp.throttle, brake = inp.brake; if (thr < 0 && sp > 1) { brake = Math.max(brake, -thr); thr = 0; } if (thr > 0 && sp < -1 && !tank) { brake = 1; thr = 0; } this.tq += (thr - this.tq) * (1 - Math.exp(-dt / k.spool)); if (brake) this.tq *= Math.exp(-dt * 9); thr = Math.abs(this.tq) < .02 ? 0 : this.tq * (bike ? 1 - .75 * Math.min(1, Math.abs(this.lean) / .8) : 1);
    const gearUp = this.jet && this.gear > .5;
    for (const w of this.wheels) {
      w.on = false; w.slip = 0; if (gearUp) { w.w *= .99; w.spin += w.w * dt; continue; }
      a.copy(w.l).applyQuaternion(B.q).add(B.p); const gh = world.ground(a.x, a.z, a.y), bottom = a.y - w.r * (bike ? Math.max(.5, up.y) : 1); const comp = clamp((gh - bottom) / Math.max(.35, up.y) + k.droop, 0, k.droop * 3.2); w.prev = w.comp; w.comp = comp;
      if (comp <= 0 || up.y < .25) { w.w += (thr * 30 - w.w * .4) * dt * 2; w.spin += w.w * dt; continue; }
      on++; w.on = true; world.normal(a.x, a.z, n); let N = kk * comp + cc * (comp - w.prev) / dt; if (comp > k.droop * 2.4) N += kk * 5 * (comp - k.droop * 2.4); N = clamp(N, 0, B.m * G * 3); w.N = N;
      const sf = world.surface(a.x, a.z), pave = sf.n === 'road', mu = k.mu * (1 - (1 - sf.g) * k.slick); w.surf = sf; const at = V(a.x, bottom + comp - k.droop, a.z); B.velAt(at, c);
      f.copy(fw); if (w.steer) f.applyAxisAngle(up, this.steer); f.addScaledVector(n, -f.dot(n)).normalize(); s.crossVectors(n, f); const vl = c.dot(f), vs = c.dot(s), mw = B.m / nw;
      const still = Math.abs(sp) < 1.2 && !thr; let lat = -vs * mw * (still ? 40 : 13), lon = 0;
      if (tank) { // tracks: each side is driven to its own speed, so it can turn on the spot
        const tgt = thr * k.top * (inp.boost ? 1.3 : 1) - inp.steer * w.side * (3.6 + Math.abs(sp) * .26), mF = mw * (thr || inp.steer ? k.drive * (inp.boost ? 1.4 : 1) : 2.2); lat = -vs * mw * (inp.steer ? 6 : 12); lon = clamp((tgt - vl) * mw * 5, -mF, mF); w.tv = vl; if (brake) lon = -clamp(vl * mw * 20, -k.brake * mw, k.brake * mw);
      } else if (w.drive && thr) { const boost = inp.boost && thr > 0 ? k.boost : 0; lon += clamp(thr, -.5, 1) * Math.min(k.drive, k.power / Math.max(4, Math.abs(vl))) * B.m / this.nd * (vl > k.top * (boost ? 1.35 : 1) || vl < -12 ? 0 : 1); }
      const bk = tank ? 0 : brake * k.brake + (still ? 6 : 0) + (thr ? 0 : .55); lon -= clamp(vl * mw * 25, -bk * mw, bk * mw);
      let grip = mu * N; if (inp.hand && (tank || !w.front)) { grip *= .52; lon -= clamp(vl * mw * 8, -grip * .75, grip * .75); }
      const tot = Math.hypot(lat, lon); if (tot > grip) { lat *= grip / tot; lon *= grip / tot; w.slip = clamp((tot / grip - 1) * .6 + Math.abs(vs) * .12, 0, 1); if (V_ < 3) w.slip *= V_ / 3; this.slip = Math.max(this.slip, w.slip); }
      F.copy(n).multiplyScalar(N); B.force(F, at); F.copy(f).multiplyScalar(lon).addScaledVector(s, lat); at.addScaledVector(up, k.cg * k.lat); B.force(F, at);
      w.w = inp.hand && !w.front ? 0 : vl / w.r + (w.drive && w.slip > .2 && thr && !tank ? thr * 12 : 0); w.spin += w.w * dt; w.at = at.clone().addScaledVector(up, -k.cg * k.lat); w.paved = pave; w.brk = brake && Math.abs(vl) > 3 ? 1 : 0; w.push = lon / (mw * G);
    }
    if (tank) { const S = [0, 0], c_ = [0, 0]; for (const w of this.wheels) if (w.on) { const i = w.side > 0 ? 0 : 1; S[i] += w.tv; c_[i]++; } for (const i of [0, 1]) { this.track[i] += (c_[i] ? S[i] / c_[i] : 0) * dt; } }
    if (bike) { // balance: lean into the corner just as far as the turn needs, like a rider would
      const yr = B.w.dot(up), want = clamp(Math.atan(sp * (on ? sp * Math.tan(this.steer) / k.base : yr) / G), -.82, .82), R_ = V(0, 1, 0).cross(fw).normalize(), u = V(0, 1, 0).multiplyScalar(Math.cos(want)).addScaledVector(R_, Math.sin(want)); const err = V().crossVectors(up, u).dot(fw), rr = B.w.dot(fw); B.w.addScaledVector(fw, (err * 95 - rr * 15) * dt); s.set(1, 0, 0).applyQuaternion(B.q); B.w.addScaledVector(s, -B.w.dot(s) * 2.2 * dt); if (fw.y > .32 && on) B.w.addScaledVector(s, 9 * dt); this.lean = want; }
    this.air = on ? 0 : this.air + dt; this.on = on;
    if (inp.boost && !this.jet && inp.throttle > 0 && on) B.F.addScaledVector(fw, B.m * k.boost * (sp < k.top * 1.35 ? 1 : 0));
    if (this.jet) this.fly(dt, inp, fw, up, V_, on); else {
      B.F.addScaledVector(B.v, -B.m * V_ * ({ scout: .0011, blade: .0008, bike: .0010, tank: .004 }[this.kind] || .0025)); if (on) B.F.addScaledVector(up, -B.m * Math.min(5, V_ * V_ * .0016));
      if (!on) { // in the air the body settles along its flight path, like a weighted dart
        B.w.multiplyScalar(Math.exp(-1.6 * dt)); const lv = s.crossVectors(up, Y); B.w.addScaledVector(lv, 5 * dt); if (B.v.length() > 6) { const d = f.copy(B.v).normalize(); d.y *= .45; const e = t1.crossVectors(fw, d); e.y = 0; B.w.addScaledVector(e, 3 * dt); } B.w.addScaledVector(up, inp.steer * 1.4 * dt); } }
    const v0 = B.v.dot(fw); B.contacts = 0; B.integrate(dt); this.acc += ((B.v.dot(fw) - v0) / dt - this.acc) * Math.min(1, dt * 10); B.collide(world, solids);
  }
  fly(dt, inp, fw, up, sp, on) {
    const L_ = this.k.fl, B = this.body, R = V(1, 0, 0).applyQuaternion(B.q); this.thr += clamp(inp.jet - this.thr, -dt * 1.2, dt * 1.6);
    const thrust = this.thr * L_.th + (inp.boost ? L_.ab : 0); B.F.addScaledVector(fw, B.m * thrust); const vd = V().copy(B.v); if (sp > .5) vd.divideScalar(sp); else vd.copy(fw);
    const aoa = -vd.dot(up), beta = vd.dot(R), q = sp * sp; this.alpha = aoa; const Cl = clamp(aoa, -.24, .30) * (Math.abs(aoa) > .4 ? .5 : 1);
    const L = clamp(q * L_.lift * Cl, -45, 118); this.gload = L / G; const lift = V().crossVectors(vd, R).normalize(); if (lift.dot(up) < 0) lift.negate(); if (fw.dot(vd) > .1) { B.F.addScaledVector(lift, B.m * L); B.F.addScaledVector(R, -B.m * clamp(q * .030 * beta, -45, 45)); }
    B.F.addScaledVector(B.v, -B.m * sp * L_.drag * (.00125 + .03 * aoa * aoa + inp.brake * .006 + (this.gear < .5 ? .0008 : 0)));
    const auth = clamp((sp - L_.v0) / (L_.v1 - L_.v0), 0, 1); if (!auth || !inp.aim) { if (!on) B.w.multiplyScalar(1 - dt * .6); return; }
    // fly toward where the camera looks: aim the velocity, hold enough nose-up to carry the weight, bank into turns
    const aim = inp.aim.clone(); if (on && aim.y < .04) aim.y = 0; aim.normalize(); const err = aim.clone().addScaledVector(vd, -aim.dot(vd)); const need = err.multiplyScalar(clamp(sp * 1.25, 26, 122)); need.y += G * (on && aim.y < .05 ? .2 : 1);
    const side = need.dot(V().crossVectors(V(0, 1, 0), aim).normalize()); let bank = V(0, 1, 0).multiplyScalar(on ? 60 : L_.lev || 15).add(need); if (inp.steer && !on) bank.addScaledVector(R, inp.steer * (L_.lev ? 20 : 40)); bank.addScaledVector(fw, -bank.dot(fw)).normalize();
    const align = Math.max(0, up.dot(bank)), pull = clamp(need.dot(up) / Math.max(60, q * L_.lift), -.12, .30), nose = vd.clone().addScaledVector(up, pull * (.35 + .65 * align)).addScaledVector(R, clamp(need.dot(R) * .0015, -.05, .05)).normalize(); if (on && sp < L_.vr - 2) nose.copy(fw).setY(fw.y).normalize();
    const wx = V().crossVectors(fw, nose).multiplyScalar(L_.turn), roll = Math.atan2(bank.dot(R), bank.dot(up)); wx.addScaledVector(fw, -clamp(roll * L_.roll, -L_.rmax, L_.rmax)); if (on) { wx.x *= .7; wx.addScaledVector(up, -wx.dot(up)); wx.addScaledVector(up, B.w.dot(up)); }
    B.w.lerp(wx, 1 - Math.exp(-dt * 8 * auth));
  }
}
