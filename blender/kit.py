"""Cytronium modelling kit, runs inside Blender's Python (bpy).

Every robot is a set of rigid parts. A part has exactly one mesh and two (or
more) placements: where it sits on the vehicle and where it sits on the robot.
Nothing is ever scaled or morphed between the two.

Axes: forward = -Y, left = +X, up = +Z  (metres).
"""
import bpy, bmesh, math, json, struct
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from mathutils.bvhtree import BVHTree

PAL = ['paint', 'paint2', 'accent', 'dark', 'steel', 'worn', 'rubber', 'glass',
       'core', 'lamp', 'tail', 'black', 'copper', 'paintworn', 'paint2worn', 'hot']
P = {n: i for i, n in enumerate(PAL)}
EDGE = {'paint': 'paintworn', 'paint2': 'paint2worn', 'accent': 'worn', 'dark': 'steel',
        'steel': 'worn', 'black': 'dark', 'copper': 'worn'}
rad = math.radians


def rot(x=0, y=0, z=0):
    return (M.Rotation(rad(z), 4, 'Z') @ M.Rotation(rad(y), 4, 'Y') @ M.Rotation(rad(x), 4, 'X'))


def basis(n, u):
    z = V(n).normalized(); u = V(u)
    y = (u - z * u.dot(z)).normalized(); x = y.cross(z)
    m = M.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2] = x[i], y[i], z[i]
    return m


class Part:
    """space 'r': drawn in robot pose, rides its bone. 'v': drawn on the vehicle, placed with .to()"""
    def __init__(s, name, bone, space='r', t=(0.1, 0.8), lift=(0, 0, 0), **tags):
        s.name, s.bone, s.space, s.t, s.lift, s.tags = name, bone, space, t, V(lift), tags
        s.v, s.f, s.m = [], [], []; s.pr = []; s.ch = None; s.sub = 0; s.hinge = None
        s.T = M.Identity(4); s.xf = M.Identity(4); s.pivot = None
        s.robDep = None; s.vehDep = None; s.vehUp = None

    # ---- low level
    def _add(s, bm, mat, bev=0.0, bmat=None, seg=1, angle=28, T=None):
        mi = P[mat]
        for f in bm.faces:
            if f.material_index == 0: f.material_index = mi
            elif f.material_index >= 100: f.material_index -= 100
        if bev > 0:
            ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(angle)]
            if ed:
                bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=seg, affect='EDGES', profile=0.6,
                                clamp_overlap=True, material=P[bmat or EDGE.get(mat, mat)])
        m = s.xf @ (T or M.Identity(4))
        flip = m.determinant() < 0
        base = len(s.v); s.pr.append((base, len(s.f))); bm.verts.index_update()
        s.v += [m @ v.co for v in bm.verts]
        for f in bm.faces:
            idx = [base + v.index for v in f.verts]
            s.f.append(idx[::-1] if flip else idx); s.m.append(f.material_index)
        bm.free(); return s

    def box(s, size, loc=(0, 0, 0), r=(0, 0, 0), mat='dark', bev=0.014, bmat=None, taper=(1, 1), shift=(0, 0)):
        """taper: x,y scale of the top face; shift moves the top face"""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            top = v.co.z > 0
            v.co.x *= size[0] * (taper[0] if top else 1); v.co.y *= size[1] * (taper[1] if top else 1)
            v.co.z *= size[2]
            if top: v.co.x += shift[0]; v.co.y += shift[1]
        return s._add(bm, mat, min(bev, min(size) * .3), bmat, T=M.Translation(loc) @ rot(*r))

    def prism(s, pts, depth, T=None, mat='paint', bev=0.014, bmat=None, inset=1.0, c=None):
        """polygon in local XY pushed along +Z by depth; inset scales the far face"""
        bm = bmesh.new()
        c = V(c) if c else V((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
        a = [bm.verts.new((p[0], p[1], 0)) for p in pts]
        b = [bm.verts.new((c.x + (p[0] - c.x) * inset, c.y + (p[1] - c.y) * inset, depth)) for p in pts]
        bm.faces.new(a[::-1]); bm.faces.new(b); n = len(pts)
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return s._add(bm, mat, min(bev, depth * .4), bmat, T=T)

    def cyl(s, p0, p1, r, mat='steel', r2=None, seg=16, bev=0.008, bmat=None):
        p0, p1 = V(p0), V(p1); d = p1 - p0
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        T = M.Translation((p0 + p1) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return s._add(bm, mat, min(bev, r * .25), bmat, angle=50, T=T)

    def ring(s, p0, p1, r, ri, mat='steel', seg=20, bev=0.006, mi=None):
        """hollow tube"""
        p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; bm = bmesh.new(); R = []
        for rr, z in ((r, -L / 2), (r, L / 2), (ri, L / 2), (ri, -L / 2)):
            R.append([bm.verts.new((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
        for k in range(4):
            A, B = R[k], R[(k + 1) % 4]
            for i in range(seg):
                f = bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
                if k == 2 and mi: f.material_index = 100 + P[mi]
        T = M.Translation((p0 + p1) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return s._add(bm, mat, bev, None, angle=60, T=T)

    def hose(s, pts, r=.02, mat='rubber', seg=7, n=10):
        pts = [V(p) for p in pts]; path = []
        pp = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
        for i in range(1, len(pp) - 2):
            for k in range(n if len(pts) == 2 else max(4, n // (len(pts) - 1))):
                t = k / (n if len(pts) == 2 else max(4, n // (len(pts) - 1)))
                a, b, c, d = pp[i - 1:i + 3]
                path.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
        path.append(pts[-1]); bm = bmesh.new(); prev = None
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            q = d.to_track_quat('Z', 'Y')
            R = [bm.verts.new(p + q @ V((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
            if prev:
                for k in range(seg): bm.faces.new((prev[k], prev[(k + 1) % seg], R[(k + 1) % seg], R[k]))
            prev = R
        return s._add(bm, mat)

    def tube(s, secs, mat='dark', seg=18, n=2.5, T=None, caps=True, sub=3):
        """smooth body volume through cross-sections (x, y, z, rx, ry), z running along the limb"""
        S = smooth(secs, sub); bm = bmesh.new(); R = []
        for x, y, z, rx, ry in S:
            R.append([bm.verts.new(sect(x, y, z, rx, ry, 2 * math.pi * i / seg, n)) for i in range(seg)])
        for a, b in zip(R, R[1:]):
            for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        if caps: bm.faces.new(R[0]); bm.faces.new(R[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s._add(bm, mat, T=T)

    def leaf(s, secs, z0, z1, ang, w, off=.018, th=.022, mat='paint', n=2.5, nu=10, nv=8, tip=(.35, .25), bev=.006, T=None, bulge=0.0):
        """armour plate that wraps a tube() volume: centred on angle ang (0 = front), half-width w degrees, narrowing toward its ends"""
        S = smooth(secs, 6); zs = [q[2] for q in S]; up = zs[-1] > zs[0]
        def at(z):
            for a, b in zip(S, S[1:]):
                if (a[2] - z) * (b[2] - z) <= 0 and a[2] != b[2]: t = (z - a[2]) / (b[2] - a[2]); return [a[i] + (b[i] - a[i]) * t for i in range(5)]
            return S[0] if abs(S[0][2] - z) < abs(S[-1][2] - z) else S[-1]
        def fn(u, v):
            x, y, z, rx, ry = at(z0 + (z1 - z0) * u); k = 1 - (1 - tip[0]) * max(0, 1 - u / .28) ** 2 - (1 - tip[1]) * max(0, (u - .62) / .38) ** 2
            a = rad(ang + (2 * v - 1) * w * k) - math.pi / 2; o = off + bulge * math.sin(math.pi * u) ; p = sect(x, y, z, rx + o, ry + o, a, n); return p
        xf = s.xf
        if T is not None: s.xf = xf @ T
        c = at((z0 + z1) / 2); s.patch(fn, 0, 1, 0, 1, nu, nv, th=th, gap=0, mat=mat, bev=bev, ref=(c[0], c[1], c[2]), angle=50); s.xf = xf; return s

    # ---- assemblies
    def piston(s, p0, p1, r=.045, frac=.55, mat='dark'):
        p0, p1 = V(p0), V(p1); m = p0.lerp(p1, frac)
        s.cyl(p0, m, r, mat, seg=12); s.cyl(m, p1, r * .55, 'worn', seg=10)
        s.cyl(p0.lerp(p1, frac - .06), p0.lerp(p1, frac + .02), r * 1.25, 'steel', seg=12)
        return s

    def vent(s, c, w, h, T=None, n=5, d=.05, mat='black', slat='steel'):
        """louvred recess: local XY face, looks along +Z"""
        T = M.Translation(c) @ (T or M.Identity(4)); old = s.xf; s.xf = old @ T
        s.box((w, h, d * .5), (0, 0, -d * .2), mat=mat, bev=.004)
        for i in range(n):
            y = -h / 2 + h * (i + .5) / n
            s.box((w * .94, h / n * .62, d * .28), (0, y, d * .12), (32, 0, 0), slat, .004)
        s.xf = old; return s

    def bolts(s, pts, r=.018, h=.014, d=(0, 0, 1), mat='worn'):
        for p in pts: s.cyl(V(p), V(p) + V(d) * h, r, mat, seg=6, bev=0)
        return s

    def wheel(s, c, r, w, side=1, spokes=5, lugs=22, hub='steel', deep=.35, acc='accent', chunky=False):
        """axle along X, outer face toward side"""
        c = V(c); X = V((side, 0, 0)); prof = []
        ri = r * .68; sh = .1 * r
        pr = [(ri, -.5), (r - sh * .5, -.5), (r - sh * .12, -.42), (r, -.3), (r, .3), (r - sh * .12, .42), (r - sh * .5, .5), (ri, .5)]
        seg = 32; bm = bmesh.new(); R = []
        for rr, a in pr:
            R.append([bm.verts.new(c + V((a * w * side, rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg)))) for i in range(seg)])
        for k in range(len(pr) - 1):
            for i in range(seg): bm.faces.new((R[k][i], R[k][(i + 1) % seg], R[k + 1][(i + 1) % seg], R[k + 1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # open tube: make sure the tread faces outward
        f = max(bm.faces, key=lambda f: V((0, f.calc_center_median().y - c.y, f.calc_center_median().z - c.z)).length)
        if f.normal.dot(V((0, f.calc_center_median().y - c.y, f.calc_center_median().z - c.z))) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        s._add(bm, 'rubber')
        for i in range(lugs):                      # tread blocks
            a = 2 * math.pi * i / lugs; q = M.Translation(c) @ M.Rotation(a, 4, 'X')
            for sx in ((-1, 1) if chunky else (0,)):
                old = s.xf; s.xf = old @ q
                hh = .05 * r if chunky else .02 * r
                s.box((w * (.42 if chunky else .8), 2 * math.pi * r / lugs * .55, hh * 2), (sx * w * .24, 0, r), (0, 0, 14 * (sx or .6)), 'rubber', .006 if chunky else .003)
                s.xf = old
        s.ring(c - X * w * .46, c + X * w * .46, ri * 1.02, ri * .9, hub, seg=28, mi='dark')
        face = c + X * w * (.5 - deep)
        s.cyl(c - X * w * .4, face, ri * .9, 'dark', seg=24)
        s.cyl(face, face + X * .02, ri * .62, 'steel', seg=20)      # brake disc
        s.cyl(face, c + X * w * .42, r * .17, hub, seg=12)
        for i in range(spokes):
            q = M.Translation(c + X * w * (.5 - deep * .55)) @ M.Rotation(2 * math.pi * i / spokes, 4, 'X')
            old = s.xf; s.xf = old @ q
            s.box((w * .16, r * .13, ri * .78), (0, r * .045, ri * .53), (0, 0, 0), hub, .008, taper=(1, 1.5))
            s.box((w * .1, r * .05, ri * .7), (0, -r * .085, ri * .55), (4, 0, 0), acc, .005)
            s.xf = old
        s.bolts([c + X * w * .42 + V((0, r * .1 * math.cos(a), r * .1 * math.sin(a))) for a in [i * math.pi / 2.5 for i in range(5)]], .016 * r / .36, .012, X)
        return s

    def patch(s, fn, u0, u1, v0, v1, nu=8, nv=4, th=.035, gap=.007, mat='paint', cuts=(), bev=.009, us=None, vs=None, both=False, angle=40, cz=.45, ref=None):
        """curved panel cut from a lofted body. fn(u,v)->point on the left half. cuts: [(p0,p1,r)] wheel arches"""
        us = us or [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
        vs = vs or [v0 + (v1 - v0) * i / nv for i in range(nv + 1)]
        g = [[V(fn(u, v)) for v in vs] for u in us]
        if both:  # mirror to one full-width panel; vs must end on the centre line
            g = [row + [V((-p.x, p.y, p.z)) for p in row[-2::-1]] for row in g]
        nu, nv = len(g) - 1, len(g[0]) - 1
        N = [[None] * (nv + 1) for _ in range(nu + 1)]
        for i in range(nu + 1):
            for j in range(nv + 1):
                a = g[min(i + 1, nu)][j] - g[max(i - 1, 0)][j]; b = g[i][min(j + 1, nv)] - g[i][max(j - 1, 0)]
                N[i][j] = a.cross(b).normalized()
        cen = sum((p for r in g for p in r), V()) / ((nu + 1) * (nv + 1))
        mid = N[nu // 2][nv // 2]
        out = V((cen.x if not both else 0, 0, cen.z - cz)) if abs(cen.x) + abs(cen.z) > 0 else V((0, 0, 1))
        if ref is not None: out = cen - V(ref)
        sg = 1 if mid.dot(out) >= 0 else -1
        for i in range(nu + 1):        # shut-line gaps
            for j in (0, nv):
                k = 1 if j == 0 else nv - 1; d = g[i][k] - g[i][j]
                if d.length > 1e-6: g[i][j] = g[i][j] + d.normalized() * min(gap, d.length * .4)
        for j in range(nv + 1):
            for i in (0, nu):
                k = 1 if i == 0 else nu - 1; d = g[k][j] - g[i][j]
                if d.length > 1e-6: g[i][j] = g[i][j] + d.normalized() * min(gap, d.length * .4)
        bm = bmesh.new()
        A = [[bm.verts.new(g[i][j]) for j in range(nv + 1)] for i in range(nu + 1)]
        B = [[bm.verts.new(g[i][j] - N[i][j] * sg * th) for j in range(nv + 1)] for i in range(nu + 1)]
        q = lambda a, b, c, d: bm.faces.new((a, b, c, d))
        for i in range(nu):
            for j in range(nv):
                q(A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]); f = q(B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]); f.material_index = 100 + P['dark']
        for i in range(nu): q(A[i][0], B[i][0], B[i + 1][0], A[i + 1][0]); q(A[i][nv], A[i + 1][nv], B[i + 1][nv], B[i][nv])
        for j in range(nv): q(A[0][j], A[0][j + 1], B[0][j + 1], B[0][j]); q(A[nu][j], B[nu][j], B[nu][j + 1], A[nu][j + 1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for c in cuts: bm = boolean(bm, *c)
        return s._add(bm, mat, bev, angle=angle)

    # ---- placement
    def center(s):
        a = np.array(s.v); return V((a.min(0) + a.max(0)) / 2)

    def to(s, pos, n0, u0, n1, u1, anchor=None):
        """vehicle->robot: normal n0 becomes n1, axis u0 becomes u1, centre lands on pos (robot space)"""
        anchor = V(anchor) if anchor else s.center()
        s.T = M.Translation(pos) @ basis(n1, u1) @ basis(n0, u0).transposed() @ M.Translation(-anchor)
        return s

    def mirror(s):
        S = M.Diagonal((-1, 1, 1, 1)); n = lambda x: x.replace('_L', '_R')
        p = Part(n(s.name), n(s.bone), s.space, s.t, S @ s.lift, **{**s.tags})
        p.v = [S @ v for v in s.v]; p.f = [f[::-1] for f in s.f]; p.m = list(s.m); p.T = S @ s.T @ S; p.pr = list(s.pr)
        if s.pivot: p.pivot = S @ V(s.pivot)
        if s.robDep: p.robDep = S @ s.robDep @ S
        if s.vehDep: p.vehDep = S @ s.vehDep @ S
        if s.vehUp: p.vehUp = S @ s.vehUp @ S
        return p


def sect(x, y, z, rx, ry, a, n):
    c, q = math.cos(a), math.sin(a); f = lambda t: math.copysign(abs(t) ** (2 / n), t); return V((x + rx * f(c), y + ry * f(q), z))


def smooth(secs, sub):
    if len(secs) < 3 or sub < 2: return [tuple(q) for q in secs]
    t = [0]
    for a, b in zip(secs, secs[1:]): t.append(t[-1] + max(1e-4, abs(b[2] - a[2]) + abs(b[3] - a[3]) * .5))
    f = [pchip(t, [q[i] for q in secs]) for i in range(5)]; out = []
    for i in range(len(secs) - 1):
        for k in range(sub): u = t[i] + (t[i + 1] - t[i]) * k / sub; out.append(tuple(g(u) for g in f))
    return out + [tuple(secs[-1])]


def prims(p):
    ends = p.pr[1:] + [(len(p.v), len(p.f))]
    for (v0, f0), (v1, f1) in zip(p.pr, ends): yield v0, v1, f0, f1


def split(p, s):
    """cut one body panel into 2-4 interlocking plates that ripple through the transformation one after another"""
    if p.space != 'v' or any(k in p.tags for k in ('wheel', 'weapon', 'core', 'nozzle', 'link', 'tur', 'whole')): return [p]
    a = np.array(p.v); lo, hi = a.min(0), a.max(0); d = hi - lo; ax = int(np.argmax(d)); L = d[ax]
    n = 1 if L < .62 * s else 2 if L < 1.25 * s else 3 if L < 2.1 * s else 4
    if n == 1: return [p]
    cuts = [lo[ax] + L * (i + 1) / n for i in range(n - 1)]; out = []
    order = range(n) if ax != 1 else range(n)
    for k in order:
        q = Part(f'{p.name[:-2]}{k}{p.name[-2:]}' if p.name[-2:] in ('_L', '_R') else f'{p.name}{k}', p.bone, 'v', p.t, p.lift, **p.tags)
        q.T = p.T.copy(); q.vehUp = p.vehUp; q.sub = k; A = cuts[k - 1] if k else -1e9; B = cuts[k] if k < n - 1 else 1e9
        for v0, v1, f0, f1 in prims(p):
            pv = a[v0:v1]; plo, phi = pv[:, ax].min(), pv[:, ax].max(); mid = (plo + phi) / 2
            if phi - plo < L * .42 or (plo >= A - 1e-6 and phi <= B + 1e-6):
                if not (A <= mid < B): continue
                q.pr.append((len(q.v), len(q.f))); b = len(q.v) - v0; q.v += p.v[v0:v1]; q.f += [[i + b for i in f] for f in p.f[f0:f1]]; q.m += p.m[f0:f1]; continue
            if phi <= A or plo >= B: continue
            bm = bmesh.new(); vs = [bm.verts.new(v) for v in p.v[v0:v1]]
            for f, m in zip(p.f[f0:f1], p.m[f0:f1]):
                try: bm.faces.new([vs[i - v0] for i in f]).material_index = m
                except ValueError: pass
            for c, sg in ((A, -1), (B, 1)):
                if abs(c) > 1e8: continue
                no = [0, 0, 0]; no[ax] = sg; co = [0, 0, 0]; co[ax] = c
                r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
                ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
                for f in bmesh.ops.holes_fill(bm, edges=ed, sides=0)['faces']: f.material_index = P['steel']
            bm.verts.index_update(); b = len(q.v); q.pr.append((b, len(q.f))); q.v += [v.co.copy() for v in bm.verts]
            for f in bm.faces: q.f.append([b + v.index for v in f.verts]); q.m.append(f.material_index)
            bm.free()
        if not q.f: continue
        q.t = (min(p.t[0] + .055 * k, .62), min(p.t[1] + .05 * k, .97)); q.lift = p.lift * (1 + .22 * (k % 2)); h = V((0, 0, 0)); h[(ax + (1 if ax != 0 else 1)) % 3] = 1.0; q.hinge = (h, (.55 + .2 * k) * (1 if k % 2 else -1)); out.append(q)
    return out


def fracture(p, cell, seed=1, inner=None, tilt=.13):
    """break a prop into chunks: small pieces stay whole, big ones are sliced along rough planes. Fills p.ch (chunk per face)"""
    rng = np.random.default_rng(seed); a = np.array(p.v); lo, hi = a.min(0), a.max(0); planes = []
    for ax in range(3):
        n = max(1, int(round((hi[ax] - lo[ax]) / cell[ax]))); st = []
        for i in range(1, n):
            no = rng.normal(size=3) * tilt; no[ax] = 1; no /= np.linalg.norm(no); co = (lo + hi) / 2; co[ax] = lo[ax] + (hi[ax] - lo[ax]) * (i + rng.uniform(-.22, .22)) / n; st.append((co.copy(), no))
        planes.append(st)
    V0, F0, M0, C0, vol = [], [], [], [], {}
    def key(c): return tuple(sum(1 for co, no in st if np.dot(c - co, no) > 0) for st in planes)
    def emit(bm, k, m):
        bm.verts.index_update(); b = len(V0); V0.extend(v.co.copy() for v in bm.verts); vol[k] = vol.get(k, 0) + abs(bm.calc_volume(signed=False)) * m
        for f in bm.faces: F0.append([b + v.index for v in f.verts]); M0.append(f.material_index); C0.append(k)
    for v0, v1, f0, f1 in prims(p):
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in p.v[v0:v1]]
        for f, m in zip(p.f[f0:f1], p.m[f0:f1]):
            try: bm.faces.new([vs[i - v0] for i in f]).material_index = m
            except ValueError: pass
        pv = a[v0:v1]; ext = pv.max(0) - pv.min(0); small = all(ext[i] < cell[i] * 1.25 for i in range(3)); cap = P[inner] if inner else p.m[f0]
        if small: emit(bm, key((pv.max(0) + pv.min(0)) / 2), 1); bm.free(); continue
        work = [(bm, [])]
        for ax in range(3):
            if ext[ax] < cell[ax] * .9: continue
            for co, no in planes[ax]:
                nxt = []
                for g_, _ in work:
                    q = np.array([v.co[:] for v in g_.verts]); dd = (q - co) @ no
                    if dd.min() > -1e-3 or dd.max() < 1e-3: nxt.append((g_, _)); continue
                    for sg in (1, -1):
                        h = g_.copy(); r = bmesh.ops.bisect_plane(h, geom=h.verts[:] + h.edges[:] + h.faces[:], plane_co=co, plane_no=no * sg, clear_outer=True)
                        ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
                        if ed:
                            for f in bmesh.ops.holes_fill(h, edges=ed, sides=0)['faces']: f.material_index = cap
                        if h.faces: nxt.append((h, _))
                        else: h.free()
                    g_.free()
                work = nxt
        for g_, _ in work:
            q = np.array([v.co[:] for v in g_.verts]); emit(g_, key((q.max(0) + q.min(0)) / 2), 1); g_.free()
    ids = {k: i for i, k in enumerate(sorted(vol, key=lambda k: (k[2], k[0], k[1])))}
    p.v, p.f, p.m, p.ch = V0, F0, M0, [ids[k] for k in C0]; p.pr = [(0, 0)]; info = []
    for k, i in ids.items():
        vi = {v for f, c in zip(F0, C0) if c == k for v in f}; q = np.array([V0[v] for v in vi]); l, h = q.min(0), q.max(0); c, e = (l + h) / 2, np.maximum((h - l) / 2, .05)
        info.append([*(round(float(x), 2) for x in (c[0], c[2], -c[1], e[0], e[2], e[1])), round(vol[k], 3)])
    p.tags['chunks'] = info; return p


def boolean(bm, p0, p1, r, seg=36):
    me = bpy.data.meshes.new('a');
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); a = bpy.data.objects.new('a', me)
    for i in range(130):
        pass
    b2 = bmesh.new(); d = V(p1) - V(p0)
    bmesh.ops.create_cone(b2, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length,
                          matrix=M.Translation((V(p0) + V(p1)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    mb = bpy.data.meshes.new('b'); b2.to_mesh(mb); b2.free(); b = bpy.data.objects.new('b', mb)
    sc = bpy.context.scene.collection; sc.objects.link(a); sc.objects.link(b)
    md = a.modifiers.new('x', 'BOOLEAN'); md.object = b; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    bpy.context.view_layer.update()
    ev = a.evaluated_get(bpy.context.evaluated_depsgraph_get()); out = bmesh.new(); out.from_mesh(ev.to_mesh())
    bpy.data.objects.remove(a); bpy.data.objects.remove(b)
    bmesh.ops.dissolve_limit(out, angle_limit=rad(1.0), verts=out.verts, edges=out.edges, delimit={'MATERIAL'})
    for f in out.faces:
        if f.material_index < 100: f.material_index = 0
    return out


def pchip(xs, ys):
    """monotone cubic, keeps body lines from overshooting"""
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]

    def f(x):
        x = max(xs[0], min(xs[-1], x)); i = 0
        while i < n - 2 and x > xs[i + 1]: i += 1
        t = (x - xs[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


class Loft:
    """rows: {y: [(x,z) for each rung]}"""
    def __init__(s, rows):
        ys = sorted(rows); s.k = len(rows[ys[0]])
        s.fx = [pchip(ys, [rows[y][j][0] for y in ys]) for j in range(s.k)]
        s.fz = [pchip(ys, [rows[y][j][1] for y in ys]) for j in range(s.k)]

    def __call__(s, u, v):
        j = min(int(v), s.k - 2); t = v - j
        return V((s.fx[j](u) * (1 - t) + s.fx[j + 1](u) * t, u, s.fz[j](u) * (1 - t) + s.fz[j + 1](u) * t))


# ------------------------------------------------------------------ export
def quat(m):
    q = m.to_quaternion(); return q


def g(m):
    """Blender (x,y,z) -> glTF (x,z,-y): position + quaternion"""
    t = m.to_translation(); q = m.to_quaternion().normalized()
    r = lambda a: round(a, 5)
    return [r(t.x), r(t.z), r(-t.y), r(q.x), r(q.z), r(-q.y), r(q.w)]


def finish(name, parts, bones, outdir, extra, veh=True, ao=True):
    """bones: {name:(parent, robotMatrix, vehicleMatrix)}"""
    order = list(bones); bi = {b: i for i, b in enumerate(order)}
    rig = dict(name=name, bones=[], parts=[], **extra)
    for b in order:
        par, br, bv = bones[b]
        pr, pv = (bones[par][1], bones[par][2]) if par else (M.Identity(4), M.Identity(4))
        rig['bones'].append(dict(n=b, p=bi[par] if par else -1, r=g(pr.inverted() @ br), v=g(pv.inverted() @ bv)))
    # robot-pose geometry
    allv, tris, tm, tp = [], [], [], []
    for k, p in enumerate(parts):
        br, bv = bones[p.bone][1], bones[p.bone][2]
        if p.space == 'r':
            Trob = M.Identity(4); veh2 = bv @ br.inverted()
        else:
            Trob = p.T; veh2 = p.T.inverted()
        rv = [Trob @ v for v in p.v]
        c = (Trob @ V(p.pivot)) if p.pivot else V((np.array(rv).min(0) + np.array(rv).max(0)) / 2)
        R = M.Translation(c); W = veh2 @ R
        d = dict(n=p.name, b=bi[p.bone], r=g(br.inverted() @ R), v=g(bv.inverted() @ W), t=list(p.t))
        if p.robDep: d['rd'] = g(br.inverted() @ p.robDep @ R)
        if p.vehDep: d['vd'] = g(bv.inverted() @ p.vehDep @ W)
        if p.vehUp: d['vu'] = g(bv.inverted() @ p.vehUp @ W)
        if p.lift.length > 0: d['l'] = [round(p.lift.x, 3), round(p.lift.z, 3), round(-p.lift.y, 3)]
        if p.hinge: h = (R.inverted() @ Trob).to_3x3() @ p.hinge[0]; d['h'] = [round(h.x, 3), round(h.z, 3), round(-h.y, 3), p.hinge[1]]
        if p.sub: d['s'] = p.sub
        d.update(p.tags); rig['parts'].append(d)
        p.rv = rv; p.W = W; p.R = R
        b0 = len(allv); allv += rv
        for f, m in zip(p.f, p.m): tris.append([b0 + i for i in f]); tm.append(m); tp.append(k)
    # corner normals (area weighted across soft edges)
    VV = np.array([tuple(v) for v in allv]); fn, fa = [], []
    for f in tris:
        q = VV[f]; n = np.zeros(3)
        for i in range(1, len(f) - 1): n += np.cross(q[i] - q[0], q[i + 1] - q[0])
        a = np.linalg.norm(n); fn.append(n / a if a > 1e-14 else n); fa.append(a)
    adj = [[] for _ in allv]
    for i, f in enumerate(tris):
        for v in f: adj[v].append(i)
    # ambient occlusion baked per vertex, in robot pose
    bvh = BVHTree.FromPolygons([tuple(v) for v in VV], tris) if ao is True else None
    solo = {}
    if ao == 'each':
        for k in range(len(parts)): solo[k] = BVHTree.FromPolygons([tuple(v) for v in VV], [f for f, q in zip(tris, tp) if q == k])
    vbvh, Vq = None, None
    if extra.get('frames'):      # baked robots also get shading for the closed vehicle
        Vv = np.concatenate([np.array([tuple(p.W @ p.R.inverted() @ v) for v in p.rv]) for p in parts]); Vq = [(p.W @ p.R.inverted()).to_quaternion() for p in parts]; vbvh = BVHTree.FromPolygons([tuple(v) for v in Vv], tris)
    rng = np.random.default_rng(3); dirs = []
    for i in range(20):
        z = 1 - (i + .5) / 20; a = i * 2.39996; r = math.sqrt(1 - z * z); dirs.append(V((r * math.cos(a), r * math.sin(a), z)))
    reach = extra['height'] * .11
    faceted = [name in ('world', 'nature') and m == P['paintworn'] for m in tm]      # rocks keep hard facets
    tch = [c for p in parts for c in (p.ch or [0] * len(p.f))]
    cache = {}; out = []; idx = []; cosl = math.cos(rad(48))
    for i, f in enumerate(tris):
        if fa[i] < 1e-12: continue
        cs = []
        for v in f:
            n = np.zeros(3)
            for j in adj[v]:
                if j == i or (not faceted[i] and fn[j].dot(fn[i]) > cosl): n += fn[j] * fa[j]
            l = np.linalg.norm(n); n = n / l if l > 0 else fn[i]
            key = (v, tm[i], tch[i], round(n[0], 2), round(n[1], 2), round(n[2], 2))
            if key not in cache:
                o = 1.0
                bv_ = bvh or solo.get(tp[i])
                if bv_:
                    nn = V(n); q = nn.to_track_quat('Z', 'Y'); org = V(VV[v]) + nn * .012; h = 0
                    for d in dirs:
                        hit = bv_.ray_cast(org, q @ d, reach)
                        if hit[0]: h += 1 - hit[3] / reach * .8
                    o = max(0, 1 - h / 20 * 1.05)
                last = tch[i]
                if vbvh:
                    nn = Vq[tp[i]] @ V(n); q = nn.to_track_quat('Z', 'Y'); org = V(Vv[v]) + nn * .012; h = 0
                    for d in dirs:
                        hit = vbvh.ray_cast(org, q @ d, reach * .7)
                        if hit[0]: h += 1 - hit[3] / (reach * .7) * .8
                    last = round(max(0, 1 - h / 20 * 1.05) * 255)
                cache[key] = len(out); out.append((*VV[v], *n, tp[i], tm[i], o, last))
            cs.append(cache[key])
        if len(cs) == 3: idx.append(cs)
        elif len(cs) == 4: idx += [[cs[0], cs[1], cs[2]], [cs[0], cs[2], cs[3]]]
        else:
            nrm = V(fn[i]); q = nrm.to_track_quat('Z', 'Y').inverted()
            from mathutils.geometry import tessellate_polygon
            poly = [q @ V(VV[v]) for v in f]
            for a, b, c in tessellate_polygon([[V((p.x, p.y, 0)) for p in poly]]):
                t = [cs[a], cs[b], cs[c]]; A, B, C = VV[f[a]], VV[f[b]], VV[f[c]]
                if np.cross(B - A, C - A).dot(fn[i]) < 0: t = [t[0], t[2], t[1]]
                idx.append(t)
    o = np.array(out); pos = np.stack([o[:, 0], o[:, 2], -o[:, 1]], 1).astype('<f4')
    nor = np.zeros((len(o), 4), 'i1'); nor[:, :3] = np.round(np.stack([o[:, 3], o[:, 5], -o[:, 4]], 1) * 127)
    dat = np.zeros((len(o), 4), 'u1'); dat[:, 0] = o[:, 6]; dat[:, 1] = o[:, 7]; dat[:, 2] = np.clip(o[:, 8] * 255, 0, 255); dat[:, 3] = o[:, 9]
    I = np.array(idx, '<u4')
    write_glb(f'{outdir}/{name}.glb', pos, nor, dat, I)
    json.dump(rig, open(f'{outdir}/{name}.json', 'w'), separators=(',', ':'))
    print(f'== {name}: parts {len(parts)}  verts {len(o)}  tris {len(I)}')
    return rig


def pokes(parts, bones, top, tol=.0):
    """report frame pieces that stick out of the closed vehicle"""
    for p in parts:
        if p.space != 'r': continue
        D = bones[p.bone][2] @ bones[p.bone][1].inverted(); w = 0; at = None
        for v in p.v:
            q = D @ v; o = q.z - top(q.x, q.y)
            if o > w: w, at = o, q
        if w > tol: print(f'   pokes {p.name}: {w:.2f} m at ({at.x:.2f},{at.y:.2f},{at.z:.2f})')


def write_glb(path, pos, nor, dat, I):
    blobs = [pos.tobytes(), nor.tobytes(), dat.tobytes(), I.tobytes()]; off = 0; bv = []
    for k, b in enumerate(blobs):
        bv.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=34963 if k == 3 else 34962)); off += len(b)
    for k in (1, 2): bv[k]['byteStride'] = 4
    js = dict(asset=dict(version='2.0', generator='Cytronium Blender kit'), extensionsUsed=['KHR_mesh_quantization'],
              extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='body')],
              meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, _DATA=2), indices=3)])],
              accessors=[dict(bufferView=0, componentType=5126, count=len(pos), type='VEC3', min=pos.min(0).tolist(), max=pos.max(0).tolist()),
                         dict(bufferView=1, componentType=5120, normalized=True, count=len(pos), type='VEC3'),
                         dict(bufferView=2, componentType=5121, count=len(pos), type='VEC4'),
                         dict(bufferView=3, componentType=5125, count=I.size, type='SCALAR')],
              bufferViews=bv, buffers=[dict(byteLength=off)])
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    b = b''.join(blobs); b += b'\0' * (-len(b) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)


def save_blend(path, parts, palette, veh=True):
    """an openable .blend: one object per part, keyed vehicle (frame 1) -> robot (frame 75)"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = []
    for n in PAL:
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
        c = palette[n]; m.diffuse_color = (*c[0], 1); m.metallic = c[2]; m.roughness = c[1]
        if b:
            b.inputs['Base Color'].default_value = (*c[0], 1); b.inputs['Roughness'].default_value = c[1]; b.inputs['Metallic'].default_value = c[2]
        mats.append(m)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 75
    for p in parts:
        me = bpy.data.meshes.new(p.name); inv = p.R.inverted()
        me.from_pydata([inv @ v for v in p.rv], [], p.f)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', p.m); me.update()
        ob = bpy.data.objects.new(p.name, me); sc.collection.objects.link(ob); ob.rotation_mode = 'QUATERNION'
        for fr, mt in (((1, p.W), (75, p.R)) if veh else ((75, p.R),)):
            l, q, _ = mt.decompose(); ob.location = l; ob.rotation_quaternion = q
            ob.keyframe_insert('location', frame=fr); ob.keyframe_insert('rotation_quaternion', frame=fr)
    sc.frame_set(75)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
