"""vehicle -> robot in 1.2 s (36 frames at 30 fps), one timing sheet for every robot
python3 morph.py scout out.blend            baked, openable file
python3 morph.py scout frames_dir W H spp [first last step]   preview frames
python3 morph.py scout check                timing report"""
import sys, importlib, os
from kit import *
import palettes
from studio import materials, obj, stage, pose
from mathutils import Quaternion

FPS, END = 30, 36
# ------------------------------------------------ timing sheet (frames)
DIP = (0, 4, 8)                     # squat down, bottom, released
POP = (4, 2.4, 3.2)                 # first panel pops, spread front to back, length of each pop
POP_OUT = .10                       # panels sit 10 % further out from the middle of the vehicle
BONE = dict(pelvis=(6.5, 17), spine=(6.5, 17), legT=(9, 20), legS=(12, 23), foot=(15, 26), armU=(11, 22), armF=(15, 26), hand=(19, 30))      # start, lock
HEAD = (26, 31, 36)                 # pops, overshoots, settled
OVER = 2.0                          # degrees
FLEX = dict(legT=(-62, -10, 0), legS=(104, 0, 0), foot=(-46, 0, 0), armU=(-30, -34, 0), armF=(-88, 0, 0), hand=(-30, 0, 0), spine=(-9, 0, 0))      # joints swing through a bend instead of telescoping
STANCE = dict(armU=(5, -20, 0), armF=(-20, -4, 0), hand=(0, 6, 0), legT=(0, -7, 6), foot=(0, 7, 4))

cl = lambda t: min(1., max(0., t))
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(cl(t))
def back(t, s=.9): t = cl(t) - 1; return 1 + (s + 1) * t ** 3 + s * t * t
def ease(t, s=.8): t = cl(t); return (1 - t) * sm(t) + t * back(t, s)      # soft start, slight overshoot, click home
def slerp(a, b, k):
    d = a.rotation_difference(b)
    if d.w < 0: d = -d
    ang = d.angle
    return a.copy() if ang < 1e-6 else a @ Quaternion(d.axis, ang * k)
def base(b): return b[:-2] if b[-2:] in ('_L', '_R') else b
def mix(A, B, k, r=None):
    a, qa, _ = A.decompose(); b, qb, _ = B.decompose()
    if qa.dot(qb) < 0: qb = -qb
    return M.Translation(a.lerp(b, k)) @ slerp(qa, qb, k if r is None else r).to_matrix().to_4x4()


class Morph:
    def __init__(s, mod):
        s.mod = mod; m = importlib.import_module(mod); s.parts, s.bones = m.build(); s.A = pose(s.bones, STANCE); s.np = {}
        for p in s.parts:
            s.np[p.name] = np.array([tuple(v) for v in p.v]); p.R = s.bones[p.bone][1].inverted() @ (p.T if p.space == 'v' else M.Identity(4))      # robot: relative to its joint
            p.still = p.space == 'v' and ('wheel' in p.tags or 'gear' in p.name or 'sponson' in p.name)
        shell = [p for p in s.parts if p.space == 'v']; allv = np.concatenate([s.np[p.name] for p in shell]); s.lo, s.hi = allv.min(0), allv.max(0); s.C0 = V((s.lo + s.hi) / 2); s.size = s.hi - s.lo
        s.D = {'scout': .070, 'blade': .050, 'raptor': .15, 'titan': .20, 'recon': .050}.get(mod, .06)
        body = [p for p in s.parts if base(p.bone) != 'head']; W = s.A; hd = np.concatenate([s.world(s.np[p.name], W[p.bone] @ p.R) for p in s.parts if p.bone == 'head']); s.hh = hd[:, 2].max() - hd[:, 2].min()
        s.H = hd[:, 2].max() - min(s.world(s.np[p.name], W[p.bone] @ p.R)[:, 2].min() for p in body)
        for i, p in enumerate(shell):
            p.c = V(s.np[p.name].mean(0)); u = (p.c.y - s.lo[1]) / s.size[1]; a = POP[0] + POP[1] * u; p.pop = (a, a + POP[2]); lock = BONE.get(base(p.bone), BONE['spine'])[1]
            late = (i * 5 % 7) / 6 * 1.4; e = lock - .4 + late; p.turn = (max(p.pop[1] + .2, e - 9.5), e)
        s.lift = np.zeros(2 * END + 1); s.lift = s.ground()

    @staticmethod
    def world(v, m): m = np.array(m); return v @ m[:3, :3].T + m[:3, 3]

    def dip(s, f):
        a, b, c = DIP; d = sm((f - a) / (b - a)) if f < b else 1 - back((f - b) / (c - b), 1.4); y = s.hi[1] * .6
        return M.Translation((0, y, -s.D * d)) @ rot(1.1 * d) @ M.Translation((0, -y, 0))

    def joints(s, f, lift=True):
        W, V0 = {}, s.dip(f); hop = M.Translation((0, 0, float(np.interp(f, np.arange(2 * END + 1) / 2, s.lift)) if lift else 0))
        for b, (par, br, bv) in s.bones.items():
            n = base(b); sd = -1 if b.endswith('_R') else 1
            if not par: W[b] = M.Identity(4); continue
            if n == 'pelvis': a, e = BONE[n]; W[b] = mix(V0 @ bv, hop @ s.A[b], sm((f - a) / (e - a))); continue
            Lv, Lr = s.bones[par][2].inverted() @ bv, s.A[par].inverted() @ s.A[b]
            if n == 'head':
                a, e = BONE['spine']; tuck = M.Translation((0, .02 * s.hh, -.86 * s.hh)) @ Lr @ rot(14); L = mix(Lv, tuck, sm((f - a) / (e - a)))
                if f > HEAD[0]:
                    t = (f - HEAD[0]) / (HEAD[1] - HEAD[0]); up = back(t, 1.1); ang = 14 + (-OVER - 14) * sm(t) if t < 1 else -OVER * (1 - sm((f - HEAD[1]) / (HEAD[2] - HEAD[1])))
                    L = M.Translation((0, .02 * s.hh * (1 - up), -.86 * s.hh * (1 - up))) @ Lr @ rot(ang)
                W[b] = W[par] @ L; continue
            a, e = BONE[n]; t = (f - a) / (e - a); k = sm(t); x = FLEX.get(n, (0, 0, 0)); w = math.sin(math.pi * cl(t) ** .8) if 0 < t < 1 else 0
            W[b] = W[par] @ mix(Lv, Lr, ease(t, .6)) @ rot(x[0] * w, x[1] * w * sd, x[2] * w * sd) if t < 1 else W[par] @ Lr
        return W

    def ground(s):
        """legs push the body up: keep the lowest leg part on the floor"""
        P = [p for p in s.parts if base(p.bone) in ('pelvis', 'legT', 'legS', 'foot')]; out = []
        for i in range(2 * END + 1):
            f = i / 2; W = s.joints(f, False); out.append(-min(s.world(s.np[p.name][::3], W[p.bone] @ p.R)[:, 2].min() for p in P))
        out = np.array(out); end = out[-1]; k = np.array([.06, .24, .4, .24, .06]); sm_ = np.convolve(np.pad(out, 2, mode='edge'), k, 'valid'); return np.maximum(sm_, out)      # pelvis uses it only as it lets go of the vehicle

    def carrier(s, W, f):
        """shell that has not peeled off yet leans with the rising torso"""
        b = s.bones['spine'][2]; k = sm((f - 7) / 10); R = (W['spine'] @ b.inverted()).to_quaternion(); q = Quaternion().slerp(R, .42 * k); c, d = b.to_translation(), W['spine'].to_translation()
        return M.Translation(c.lerp(d, .80 * k)) @ q.to_matrix().to_4x4() @ M.Translation(-c)

    def at(s, f):
        W = s.joints(f); X = {}; V0 = s.dip(f); Q = s.carrier(W, f)
        for p in s.parts:
            rob = W[p.bone] @ p.R
            if p.space != 'v': X[p.name] = rob; continue
            a, b = p.pop; out = (p.c - s.C0) * POP_OUT * back((f - a) / (b - a), 1.6); out.z = max(0, out.z) if p.still else out.z; veh = (M.Identity(4) if p.still else V0) @ M.Translation(out if f > a else V()); veh = Q @ veh
            a, b = p.turn; t = (f - a) / (b - a)
            if t <= 0: X[p.name] = veh; continue
            if t >= 1: X[p.name] = rob; continue
            c0, c1 = veh @ p.c, rob @ p.c; mid = c0.lerp(c1, .5) - W['spine'].to_translation(); mid.z *= .25; mid.normalize(); arc = mid * math.sin(math.pi * t) * (.10 * (c1 - c0).length + .03 * s.H)
            r0, r1 = veh.to_quaternion(), rob.to_quaternion(); r1 = -r1 if r0.dot(r1) < 0 else r1; q = slerp(r0, r1, ease(t * 1.12, 1.)); c = c0.lerp(c1, ease(t, .5)) + arc
            m = M.Translation(c) @ q.to_matrix().to_4x4() @ M.Translation(-p.c); X[p.name] = m
        for p in s.parts:      # a panel swinging low clears the floor by itself
            low = s.world(s.np[p.name][::3], X[p.name])[:, 2].min()
            if p.space == 'v' and low < .0 and 3 < f < 28: X[p.name] = M.Translation((0, 0, -low)) @ X[p.name]
        return W, X


def scene(mod, bake=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; mo = Morph(mod); mats = materials(getattr(palettes, mod.upper())); sc = bpy.context.scene; sc.render.fps = FPS
    co = {n: bpy.data.collections.new(n) for n in ('Joints', 'Robot_Frame', 'Vehicle_Panels', 'Wheels_Gear')}; [sc.collection.children.link(c) for c in co.values()]; E, O, last = {}, {}, {}
    for b, (par, _, _) in mo.bones.items():
        e = bpy.data.objects.new('JOINT_' + b, None); e.empty_display_size = .03 * mo.H; e.empty_display_type = 'SPHERE'; e.rotation_mode = 'QUATERNION'; co['Joints'].objects.link(e); E[b] = e; e.parent = E.get(par)
    for p in mo.parts:
        c = V(p.pivot) if p.pivot else V(mo.np[p.name].mean(0)); c = p.center() if 'wheel' in p.tags else c; p.o = M.Translation(c); q = Part(p.name, p.bone); q.f, q.m = p.f, p.m; o = obj(q, [v - c for v in p.v], mats); sc.collection.objects.unlink(o)
        co['Wheels_Gear' if p.still else 'Vehicle_Panels' if p.space == 'v' else 'Robot_Frame'].objects.link(o); o.parent = E[p.bone]; o.rotation_mode = 'QUATERNION'; O[p.name] = o
    def key(o, fr, m):
        l, q, _ = m.decompose(); z = last.get(o.name); q = -q if z is not None and z.dot(q) < 0 else q; last[o.name] = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
    for f in range(END + 1):
        W, X = mo.at(f); I = {b: m.inverted() for b, m in W.items()}
        for b, (par, _, _) in mo.bones.items(): key(E[b], f + 1, (I[par] if par else M.Identity(4)) @ W[b])
        for p in mo.parts: key(O[p.name], f + 1, I[p.bone] @ X[p.name] @ p.o)
    for p in mo.parts:      # weapon: forearm leaves part, then the gun slides out
        if p.robDep:
            gun = not any(k in p.name for k in ('bumper', 'buttress', 'fuselage_side', 'cowl')); B = mo.bones[p.bone][1].inverted(); T = p.T if p.space == 'v' else M.Identity(4); a, b = (56, 64) if gun else (50, 58)
            for i in range(5): t = i / 4; D = mix(M.Identity(4), p.robDep, 0) if i == 0 else None; key(O[p.name], a + (b - a) * t, B @ (partial(p.robDep, back(t, 1.0))) @ T @ p.o)
    sc.frame_start, sc.frame_end = 1, 76
    for n, fr in (('vehicle', 1), ('dip', 5), ('panels pop', 8), ('torso locks', 18), ('arms lock', 31), ('head overshoot', 32), ('settled', 37), ('weapon', 50)): sc.timeline_markers.new(n, frame=fr)
    return mo, sc, O


def partial(D, k):
    """fraction of a hinge move about its own hinge line"""
    q = D.to_quaternion(); ang = q.angle; t = D.to_translation()
    if ang < 1e-4: return M.Translation(t * k)
    ax = q.axis; tp = t - ax * t.dot(ax); c = (tp + ax.cross(tp) / math.tan(ang / 2)) * .5; return M.Translation(c + ax * t.dot(ax) * k) @ M.Rotation(ang * k, 4, ax) @ M.Translation(-c)


CAM = dict(scout=(3.35, 2.42, 34), blade=(3.45, 2.48, 34), raptor=(4.7, 3.65, 36), titan=(6.1, 4.45, 36), recon=(2.45, 1.72, 34))


def camera(mo, sc, aspect):
    half, cz, yaw = CAM[mo.mod]; piv = stage(mo.H); piv.rotation_euler = (0, 0, rad(yaw)); cam = bpy.data.cameras.new('Camera'); o = bpy.data.objects.new('Camera', cam); sc.collection.objects.link(o); sc.camera = o; cam.lens = 50; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
    d = half / (12 / 50); a, e = rad(yaw), rad(9); c = V((0, 0, cz)); o.location = c + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35


def frames(mod, out, W, H, spp, a=1, b=37, st=1):
    mo, sc, O = scene(mod); camera(mo, sc, W / H); os.makedirs(out, exist_ok=True)
    for m in bpy.data.materials:      # film version: skip the slow seam-grime lookup
        n = m.node_tree.nodes
        for x in [x for x in n if x.type == 'AMBIENT_OCCLUSION']: n.remove(x)
        for x in n:
            if x.type == 'MIX' and not x.inputs[0].is_linked: x.inputs[0].default_value = .86
    cy = sc.cycles; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 3; cy.use_adaptive_sampling = False; sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .35
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.image_settings.file_format = 'PNG'
    for f in range(a, b + 1, st): sc.frame_set(f); sc.render.filepath = f'{out}/{f:03d}.png'; bpy.ops.render.render(write_still=True)


def export(mod, path):
    mo, sc, O = scene(mod); camera(mo, sc, 16 / 9); sc.cycles.samples = 64; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print('saved', path, len(O), 'parts')


def check(mod):
    mo = Morph(mod); F = [mo.at(f) for f in np.arange(0, END + .01, .5)]; fin = F[-1][0]; T = np.arange(0, END + .01, .5); print(f'== {mod}: height {mo.H:.2f} m, {END / FPS:.2f} s')
    def rel(W, b): p = mo.bones[b][0]; return W[p].inverted() @ W[b]
    for n in ('pelvis', 'spine', 'legT_L', 'legS_L', 'foot_L', 'armU_L', 'armF_L', 'hand_L', 'head'):
        L = [rel(w, n) for w, _ in F]; e = L[-1]; ok = [(m.to_translation() - e.to_translation()).length < .004 * mo.H and m.to_quaternion().rotation_difference(e.to_quaternion()).angle < rad(.4) for m in L]; i = len(ok)
        while i and ok[i - 1]: i -= 1
        print(f'  {n:8s} locks at frame {T[i]:.1f}')
    ang = [rad(0)] * 0
    for w, _ in F: d = rel(fin, 'head').inverted() @ rel(w, 'head'); ang.append(math.degrees(d.to_euler().x))
    print('  head pitch f26..36:', ' '.join(f'{ang[int(2 * f)]:.2f}' for f in range(26, 37)), '| peak overshoot', round(min(ang[52:]), 2))
    lows = [min(mo.world(mo.np[p.name][::4], X[p.name])[:, 2].min() for p in mo.parts) for _, X in F]; print('  lowest point (m):', round(min(lows), 3), 'at frame', T[int(np.argmin(lows))], '| end', round(lows[-1], 3))
    ft = [min(mo.world(mo.np[p.name][::4], X[p.name])[:, 2].min() for p in mo.parts) for _, X in F]; print('  whole robot off the floor by (m), f8..f30:', ' '.join(f'{ft[2 * f]:.2f}' for f in range(8, 31, 2)))
    p = next(p for p in mo.parts if p.space == 'v' and 'door' in p.name or 'wing_inner' in p.name or 'fuselage_roof_front' in p.name or 'fairing_side' in p.name); print('  pop of', p.name, 'as % of distance from centre:', round(100 * ((mo.at(p.pop[1])[1][p.name] @ p.c - p.c).length) / (p.c - mo.C0).length, 1)); mv = [sum(1 for q in mo.parts if q.space == 'v' and q.turn[0] < f < q.turn[1]) for f in range(END + 1)]; print('  panels turning per frame:', mv, 'of', sum(q.space == 'v' for q in mo.parts))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[1] == 'check': check(a[0])
    elif a[1].endswith('.blend'): export(a[0], a[1])
    else: frames(a[0], a[1], *map(int, a[2:]))
