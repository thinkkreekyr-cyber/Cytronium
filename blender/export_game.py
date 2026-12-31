"""python3 export_game.py scout blade raptor titan  ->  ../assets/<name>.glb/.json/.bin
Meshes and rig like build.py, plus the approved 1.2 s transformation baked at 60 samples a second (.bin)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import palettes
from morph import Morph, END
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); N = 2 * END + 1
LABEL = dict(scout='Scout', blade='Supercar', raptor='Jet mech', titan='Titan', recon='Recon')
CLS = dict(scout='car', blade='car', raptor='jet', titan='jet', recon='bike')
GUN = dict(scout=['blaster_R'], blade=['exhaust_R', 'exhaust_L'], raptor=['rockets_R', 'rockets_L'], titan=['engine_cannon_R', 'engine_cannon_L'], recon=['arm_blade_R', 'arm_blade_L'])
MOUNT = dict(scout=(0, -1.15, 1.16), blade=(.46, -.95, .98), raptor=(.95, -.9, .92), titan=None, recon=(.40, -.86, .46))      # where the gun sits on the vehicle (left side; right is mirrored)

def about(c, m): return M.Translation(c) @ m @ M.Translation(-V(c))

for mod in sys.argv[1:]:
    out_ = dict(recon='bike').get(mod, mod)
    bpy.ops.wm.read_factory_settings(use_empty=True); mo = Morph(mod); parts, bones = mo.parts, mo.bones; pl = getattr(palettes, mod.upper())
    rv = lambda p: np.array([tuple((p.T if p.space == 'v' else M.Identity(4)) @ v) for v in p.v]); vv = lambda p: np.array([tuple(v) for v in p.v]); by = {p.name: p for p in parts}
    allr = np.concatenate([rv(p) for p in parts]); feet = np.concatenate([rv(p) for p in parts if p.bone == 'foot_L']); head = np.concatenate([rv(p) for p in parts if p.bone == 'head'])
    fz = bones['foot_L'][1].to_translation().z; wh = [p for p in parts if 'wheel' in p.tags]
    if CLS[mod] == 'car':
        wheels = []
        for n, st in (('wheel_front_L', 1), ('wheel_rear_L', 0)): a = vv(by[n]); c = (a.min(0) + a.max(0)) / 2; r = float((a[:, 2].max() - a[:, 2].min()) / 2); wheels.append(dict(x=round(float(c[0]), 3), z=round(float(-c[1]), 3), y=round(float(c[2]), 3), r=round(r, 3), **({'steer': 1} if st else {'drive': 1})))
    elif mod == 'recon': wheels = [dict(x=0, z=1.0, y=.4, r=.4, steer=1), dict(x=0, z=-1.0, y=.4, r=.4, drive=1)]
    elif mod == 'raptor': wheels = [dict(x=0, z=2.52, y=.28, r=.28, steer=1), dict(x=.9, z=-.92, y=.33, r=.33)]
    else: wheels = [dict(x=0, z=4.6, y=.27, r=.27, steer=1), dict(x=round(float(abs(vv(by['sponson_L'])[:, 0]).mean()), 2), z=.9, y=.35, r=.35), dict(x=round(float(abs(vv(by['sponson_L'])[:, 0]).mean()), 2), z=-1.3, y=.35, r=.35)]
    veh = np.concatenate([vv(p) for p in parts if p.space == 'v']); lo, hi = veh.min(0), veh.max(0)
    # gear folds away
    for p in parts:
        if mod == 'raptor' and p.name.startswith('gear'): a = vv(p); c = V((a[:, 0].mean(), a[:, 1].mean(), a[:, 2].max())); p.vehUp = M.Translation((0, 0, .16)) @ about(c, rot(-92))
        if mod == 'titan' and p.name == 'nose_gear': a = vv(p); c = V((a[:, 0].mean(), a[:, 1].mean(), a[:, 2].max())); p.vehUp = M.Translation((0, 0, .45)) @ about(c, rot(-92))
        if mod == 'titan' and p.name.startswith('sponson'): p.tags['whole'] = 1
    muz = []
    for n in GUN[mod]:
        p = by[n]; a = rv(p); z0, z1 = a[:, 2].min(), a[:, 2].max(); tip = a[a[:, 2] < z0 + .06 * (z1 - z0)]; tip = V(((tip[:, 0].min() + tip[:, 0].max()) / 2, (tip[:, 1].min() + tip[:, 1].max()) / 2, z0)); c = (p.T if p.space == 'v' else M.Identity(4)) @ V(p.pivot) if p.pivot else V((a.min(0) + a.max(0)) / 2); q = tip - c
        muz.append(dict(p=n, o=[round(q.x, 3), round(q.z, 3), round(-q.y, 3)])); p.tags['weapon'] = 1; toV = p.T if p.space == 'v' else bones[p.bone][1] @ bones[p.bone][2].inverted()      # vehicle place -> robot place
        fwd = (p.T.inverted().to_3x3() @ V((0, 0, -1))) if p.space == 'v' else None; print('  gun', n, 'tip', tip.to_tuple(2), 'faces on vehicle', fwd and fwd.to_tuple(2), 'veh centre', p.center().to_tuple(2))
        if MOUNT[mod]:
            m = V(MOUNT[mod]); m.x *= -1 if n.endswith('_R') else 1; ctr = V((a.min(0) + a.max(0)) / 2); p.vehDep = M.Translation(m) @ (rot(0, 0, 52 if m.x > 0 else -52) @ M.Rotation(math.pi / 2, 4, 'Y') if mod == 'recon' else M.Identity(4)) @ rot(-90) @ M.Translation(-ctr) @ toV
        else:
            c0 = p.center(); f = p.T.inverted().to_3x3() @ V((0, 0, -1)); p.vehDep = M.Translation(V((0, -1.35, 0))) @ (about(c0, M.Rotation(math.pi, 4, 'Z')) if f.y > 0 else M.Identity(4))
    extra = dict(label=LABEL[mod], kind=out_, cls=CLS[mod], height=round(float(allr[:, 2].max() if mod != 'raptor' else head[:, 2].max()), 2), sole=round(float(fz - feet[:, 2].min()), 3), size=[round(float(x), 2) for x in (hi[0] - lo[0], hi[2], hi[1] - lo[1])], wheels=wheels, muzzles=muz, frames=N, head=round(float(head[:, 2].max()), 2))
    extra['height'] = extra['head']; extra['pal'] = [[*[round(float(x), 4) for x in pl[k][0]], pl[k][1], pl[k][2], pl[k][3]] for k in PAL]; extra['gloss'] = [PAL.index(k) for k in pl.get('gloss', ())]; extra['dusty'] = [PAL.index(k) for k in pl.get('dusty', ())]; extra['weave'] = [PAL.index(k) for k in pl.get('weave', ())]; extra['inky'] = 1 if pl.get('inky') else 0
    keep = {p.name: p.R.copy() for p in parts}; finish(out_, parts, bones, OUT, extra, ao=True); C = {}
    for p in parts: C[p.name] = p.R.copy(); p.R = keep[p.name]      # finish() stores its own origin in p.R
    # baked motion: every joint relative to its parent, every part relative to its joint
    T = np.zeros((N, len(bones) + len(parts), 7), 'f4'); prev = {}
    def put(i, k, m):
        q = g(m); v = np.array(q, 'f4'); z = prev.get(k)
        if z is not None and np.dot(z[3:], v[3:]) < 0: v[3:] *= -1
        prev[k] = v; T[i, k] = v
    for i in range(N):
        W, X = mo.at(i / 2); I = {b: m.inverted() for b, m in W.items()}
        for k, (b, (par, _, _)) in enumerate(bones.items()): put(i, k, (I[par] if par else M.Identity(4)) @ W[b])
        for k, p in enumerate(parts): put(i, len(bones) + k, I[p.bone] @ X[p.name] @ (p.T.inverted() if p.space == 'v' else M.Identity(4)) @ C[p.name])
    out = np.zeros(T.shape, '<i2'); lim = float(np.abs(T[..., :3]).max()); assert lim < 16, lim; out[..., :3] = np.round(T[..., :3] * 2000); out[..., 3:] = np.round(T[..., 3:] * 32767); out.tofile(f'{OUT}/{out_}.bin')
    import json as J; r = J.load(open(f'{OUT}/{out_}.json')); K = len(bones); e0 = max(np.abs(T[0, K + k, :3] - np.array(q['v'][:3])).max() for k, q in enumerate(r['parts'])); e1 = max(np.abs(T[-1, K + k, :3] - np.array(q['r'][:3])).max() for k, q in enumerate(r['parts']))
    print(f'  {mod}: height {extra["height"]} sole {extra["sole"]} size {extra["size"]} wheels {wheels}\n  bake ends match vehicle/robot within {e0:.4f} / {e1:.4f} m, file {os.path.getsize(f"{OUT}/{out_}.bin") // 1024} KB, glb {os.path.getsize(f"{OUT}/{out_}.glb") // 1024} KB')
