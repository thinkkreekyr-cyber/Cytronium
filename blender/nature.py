"""Plains, mountain and snow props. One part per prop, base centred on the origin, already cut into chunks."""
from kit import *
from truck import SIDE, FACE, at
from world import rock
import random


def build():
    out = []
    def P_(n): p = Part(n, 'root', 'r'); out.append(p); return p
    def cone(p, z, r, h, mat, seg=9, wob=.12, rng=None, top=0):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=top, depth=h)
        for v in bm.verts:
            if v.co.z < 0: k = 1 + rng.uniform(-wob, wob) * 2; v.co.x *= k; v.co.y *= k; v.co.z -= rng.uniform(0, .25) * h * .3
        p._add(bm, mat, T=at(0, 0, z + h / 2) @ rot(0, 0, rng.uniform(0, 90)))
    # pines, bare and snowy
    for nm, snow in (('pine', 0), ('pineSnow', 1)):
        p = P_(nm); rng = random.Random(3); p.cyl((0, 0, -.3), (0, 0, 3.2), .28, 'copper', r2=.2, seg=8, bev=0).cyl((0, 0, 3.2), (0, 0, 9), .2, 'copper', r2=.05, seg=7, bev=0)
        for i in range(6):
            z, r, h = 1.7 + i * 1.32, 2.25 * (1 - i / 7.2), 2.0 - i * .12; cone(p, z, r, h, 'paint2worn', rng=rng)
            if snow: cone(p, z + .30, r * .84, h * .82, 'hot', rng=rng, wob=.18)
    # broadleaf tree
    p = P_('oak'); rng = random.Random(8); p.cyl((0, 0, -.3), (.1, 0, 2.6), .34, 'copper', r2=.24, seg=9, bev=0)
    for a, b in (((.1, 0, 2.5), (1.3, .5, 4.2)), ((.1, 0, 2.5), (-1.1, .7, 4.4)), ((.1, 0, 2.4), (.2, -1.2, 4.3)), ((.1, 0, 2.6), (0, .1, 5.0))): p.cyl(a, b, .16, 'copper', r2=.07, seg=7, bev=0)
    for i, (x, y, z, r) in enumerate(((1.4, .5, 4.6, 1.35), (-1.2, .8, 4.8, 1.4), (.2, -1.4, 4.7, 1.35), (0, .1, 5.7, 1.6), (.7, 1.3, 5.3, 1.15), (-.9, -.7, 5.4, 1.2))):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in bm.verts: v.co *= rng.uniform(.82, 1.12); v.co.z *= .82
        p._add(bm, 'core' if i % 2 else 'tail', T=at(x, y, z))
    # hay bale, fence, wind pump
    p = P_('hay'); p.cyl((-.75, 0, .78), (.75, 0, .78), .78, 'accent', seg=22, bev=.06, bmat='accent')
    for x in (-.4, 0, .4): p.cyl((x - .02, 0, .78), (x + .02, 0, .78), .795, 'worn', seg=22, bev=0)
    p = P_('fence')
    for x in (-2, 0, 2): p.box((.16, .16, 1.5), (x, 0, .65), mat='worn', bev=.02, bmat='worn')
    for z in (.45, .85, 1.2): p.box((4.2, .06, .16), (0, -.1, z), (0, (z - .85) * 3, 0), 'worn', .01, 'worn')
    # barn, 13 x 17 x 9, hollow
    p = P_('barn'); prof = [(-6.5, 0), (-6.5, 4.6), (-4.4, 7.4), (0, 9.2), (4.4, 7.4), (6.5, 4.6), (6.5, 0)]
    for y in (-8.4, 8.2):
        for i in range(12):
            x0, x1 = -6.5 + i * 13 / 12, -6.5 + (i + 1) * 13 / 12; xm = (x0 + x1) / 2; h = np.interp(xm, [q[0] for q in prof[1:6]], [q[1] for q in prof[1:6]]) - .1; door = y < 0 and abs(xm) < 2.3; z0 = 4.3 if door else 0
            p.box((13 / 12 - .02, .2, h - z0), (xm, y, (h + z0) / 2), mat='paint', bev=.02, bmat='rubber')
    for x in (-6.45, 6.45):
        for i in range(15): p.box((.2, 16.6 / 15 - .02, 4.6), (x, -8.3 + (i + .5) * 16.6 / 15, 2.3), mat='paint', bev=.02, bmat='rubber')
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)):
        if a in (0, 5): continue
        q0, q1 = V((prof[a][0], 0, prof[a][1])), V((prof[a + 1][0], 0, prof[a + 1][1])); d = q1 - q0
        for i in range(6): p.box((d.length + .35, 17.6 / 6 - .03, .18), ((q0.x + q1.x) / 2, -8.7 + (i + .5) * 17.6 / 6, (q0.z + q1.z) / 2 + .08), (0, -math.degrees(math.atan2(d.z, d.x)), 0), 'steel', .03)
    for x in (-2.35, 2.35): p.box((.24, .3, 4.4), (x, -8.55, 2.2), mat='paint2', bev=.03)
    p.box((5.0, .3, .28), (0, -8.55, 4.4), mat='paint2', bev=.03).box((1.6, .12, 1.4), (0, -8.55, 6.3), mat='paint2', bev=.03).box((1.2, .14, 1.0), (0, -8.57, 6.3), mat='black', bev=.02)
    for y in (-4, 0, 4):
        for x in (-3.4, 3.4): p.box((.3, .3, 7.4), (x, y, 3.7), mat='worn', bev=.03, bmat='worn')
        p.box((7, .28, .3), (0, y, 5.2), mat='worn', bev=.03, bmat='worn')
    for x, y, z in ((-4.8, 5, .8), (-4.8, 3.2, .8), (4.9, 6, .8)): p.cyl((x - .7, y, z), (x + .7, y, z), .78, 'accent', seg=16, bev=.05, bmat='accent')
    # silo, farmhouse, wind turbine
    p = P_('silo')
    for i in range(8): p.ring((0, 0, i * 1.5), (0, 0, i * 1.5 + 1.48), 2.4, 2.25, 'paint2' if i % 4 else 'steel', seg=20, bev=0)
    p.cyl((0, 0, 12), (0, 0, 13.6), 2.55, 'paint', r2=.3, seg=20).box((.5, .08, 11.5), (0, -2.45, 5.9), mat='steel', bev=.01)
    p = P_('house'); p.box((9.4, 7.4, .4), (0, 0, .2), mat='paintworn', bev=.03)
    for y in (-3.4, 3.4):
        for x in (-3.4, 0, 3.4): p.box((3.3, .22, 3.2), (x, y, 2.0), mat='paint2', bev=.02).box((1.2, .1, 1.2), (x, y * 1.035, 2.2), mat='glass' if x else 'rubber', bev=.03, bmat='paint')
    for x in (-5, 5):
        for y in (-1.7, 1.7): p.box((.22, 3.3, 3.2), (x, y, 2.0), mat='paint2', bev=.02)
        p.prism([(-3.4, 3.6), (3.4, 3.6), (0, 6.3)], .2, at(x - .1, 0, 0) @ SIDE, 'paint2', .02)
    for sg in (-1, 1):
        for x in (-4.1, -1.37, 1.37, 4.1): p.box((2.7, 4.7, .16), (x, sg * 1.98, 5.05), (sg * -38, 0, 0), 'rubber', .03)
    p.box((.9, .9, 3), (3, 1.4, 5.8), mat='paint', bev=.03).box((9.4, 2.0, .18), (0, -4.5, .5), mat='worn', bev=.02, bmat='worn')
    for x in (-4.4, -1.5, 1.5, 4.4): p.box((.16, .16, 2.7), (x, -5.3, 1.8), mat='paint2', bev=.02)
    p.box((9.6, 2.3, .14), (0, -4.5, 3.2), (-6, 0, 0), 'rubber', .02)
    p = P_('turbine'); p.cyl((0, 0, 0), (0, 0, .6), 1.5, 'paintworn', seg=14)
    for i in range(8): z = .5 + i * 3.6; r = .95 - i * .06; p.cyl((0, 0, z), (0, 0, z + 3.6), r, 'paint2', r2=r - .06, seg=16, bev=0)
    p.box((1.6, 4.0, 1.6), (0, .5, 29.6), mat='paint2', bev=.25).cyl((0, -1.5, 29.6), (0, -2.4, 29.6), .7, 'paint', r2=.2, seg=16)
    p = P_('rotor'); p.cyl((0, .2, 0), (0, -.4, 0), .6, 'paint2', seg=14)
    for i in range(3): o = p.xf; p.xf = rot(0, 120 * i, 0); p.prism([(-.35, .4), (.35, .4), (.9, 3), (.35, 11.5), (0, 12), (-.15, 11.5), (-.3, 3)], .16, at(0, 0, 0) @ FACE, 'paint2', .04); p.xf = o
    # snow base: bunker, dome, cabin, tent-like shelter
    p = P_('bunker'); p.box((11, 8, .4), (0, 0, .2), mat='dark', bev=.04)
    for x in (-3.6, 0, 3.6): p.box((3.5, .5, 3.4), (x, 3.7, 2.0), mat='paintworn', bev=.05, bmat='steel')
    for x in (-3.9, 3.9): p.box((3.0, .5, 3.4), (x, -3.7, 2.0), mat='paintworn', bev=.05, bmat='steel').box((1.6, .1, .5), (x, -3.98, 2.6), mat='glass', bev=.03)
    p.box((4.6, .5, .7), (0, -3.7, 3.35), mat='accent', bev=.04).box((3.6, .1, .16), (0, -4.0, 3.35), mat='lamp', bev=.02)
    for x in (-5.3, 5.3):
        for y in (-1.8, 1.8): p.box((.5, 3.4, 3.4), (x, y, 2.0), mat='paintworn', bev=.05, bmat='steel')
    for x in (-3.7, 0, 3.7):
        for y in (-2, 2): p.box((3.65, 3.95, .4), (x, y, 3.9), mat='dark', bev=.05).box((3.5, 3.8, .3), (x, y, 4.2), mat='hot', bev=.12, bmat='hot')
    p.cyl((4, 2, 4.2), (4, 2, 9), .07, 'steel', seg=8).box((.16, .16, .16), (4, 2, 9), mat='tail')
    p = P_('dome'); p.cyl((0, 0, 0), (0, 0, 2.6), 3.6, 'paintworn', seg=20, bev=.05, bmat='steel')
    for i in range(5):
        for k in range(10):
            a0, a1 = rad(36 * k), rad(36 * (k + 1)); b0, b1 = rad(18 * i), rad(18 * (i + 1)); f = lambda a, b, r: V((r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), 2.6 + r * math.sin(b)))
            bm = bmesh.new(); vs = [bm.verts.new(f(a, b, r)) for r in (3.9, 3.7) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                try: bm.faces.new([vs[j] for j in q])
                except ValueError: pass
            p._add(bm, 'paint2' if (i + k) % 4 else 'steel', .02 if i < 4 else 0)
    p = P_('cabin'); p.box((7.4, 5.8, .3), (0, 0, .15), mat='paintworn', bev=.03)
    for i in range(9):
        z = .5 + i * .34
        for y in (-2.6, 2.6): p.cyl((-3.7, y, z), (-1.0 if y < 0 and i < 6 else 0, y, z), .18, 'worn', seg=8, bev=0).cyl((1.0 if y < 0 and i < 6 else 0, y, z), (3.7, y, z), .18, 'worn', seg=8, bev=0)
        for x in (-3.4, 3.4): p.cyl((x, -2.9, z + .17), (x, 2.9, z + .17), .18, 'worn', seg=8, bev=0)
    for x in (-3.4, 3.4): p.prism([(-2.8, 3.5), (2.8, 3.5), (0, 5.6)], .16, at(x - .08, 0, 0) @ SIDE, 'copper', .02)
    for sg in (-1, 1):
        for x in (-3, -1, 1, 3): p.box((1.98, 3.9, .16), (x, sg * 1.62, 4.5), (sg * -37, 0, 0), 'rubber', .02).box((1.94, 3.8, .24), (x, sg * 1.68, 4.68), (sg * -37, 0, 0), 'hot', .08, 'hot')
    p.box((.9, .9, 3.4), (2.3, .9, 4.9), mat='paintworn', bev=.04)
    # mountain relay station: dish + hut
    p = P_('dish'); p.cyl((0, 0, 0), (0, 0, .8), 2.6, 'paintworn', seg=16, bev=.05).cyl((0, 0, .8), (0, 0, 5.5), .8, 'steel', r2=.6, seg=14).box((1.8, 1.8, 1.4), (0, 0, 6.0), mat='dark', bev=.12)
    for i in range(3):
        for k in range(12):
            r0, r1 = .5 + i * 1.5, .5 + (i + 1) * 1.5; a0, a1 = rad(30 * k), rad(30 * (k + 1)); h = lambda r: r * r * .06; T = at(0, 0, 6.4) @ rot(52)
            bm = bmesh.new(); vs = [bm.verts.new(V((r * math.cos(a), r * math.sin(a), h(r) + d))) for d in (0, -.12) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([vs[j] for j in q])
            p._add(bm, 'paint2', T=T)
    T = at(0, 0, 6.4) @ rot(52)
    for a in (0, 120, 240): p.cyl(T @ V((3.6 * math.cos(rad(a)), 3.6 * math.sin(rad(a)), .8)), T @ V((0, 0, 4)), .06, 'steel', seg=6)
    p.cyl(T @ V((0, 0, 3.7)), T @ V((0, 0, 4.4)), .3, 'accent', seg=12)
    p = P_('pylon')
    for a in range(4):
        o = p.xf; p.xf = rot(0, 0, a * 90); p.cyl((1.5, 1.5, 0), (.35, .35, 13), .11, 'steel', r2=.08, seg=6)
        for i in range(6): z0, z1 = i * 2.1, (i + 1) * 2.1; w0, w1 = 1.5 - 1.15 * z0 / 13, 1.5 - 1.15 * z1 / 13; p.cyl((-w0, w0, z0), (w1, w1, z1), .05, 'steel', seg=5, bev=0).cyl((-w1, w1, z1), (w1, w1, z1), .05, 'steel', seg=5, bev=0)
        p.xf = o
    for z in (9.5, 12): p.box((5.5, .2, .2), (0, 0, z), mat='steel', bev=.02)
    # rocks: grey and snow-capped
    for nm, seed, d in (('crag0', 40, (1.9, 1.5, 1.4)), ('crag1', 41, (3.0, 2.4, 3.9))): p = P_(nm); rock(p, seed, *d)
    p = P_('cragSnow'); rock(p, 43, 2.4, 2.0, 1.9)
    for i, f in enumerate(p.f):
        a = [p.v[k] for k in f]; n = (a[1] - a[0]).cross(a[2] - a[0]).normalized()
        if n.z > .45: p.m[i] = P['hot']
    p = P_('ice'); rng = random.Random(5)
    for i in range(7): a = rng.uniform(0, 6.3); r = rng.uniform(0, .9); x, y = r * math.cos(a), r * math.sin(a); p.cyl((x, y, -.2), (x * 1.6, y * 1.6, rng.uniform(1.2, 3.4)), rng.uniform(.22, .42), 'lamp' if 0 else 'hot', r2=.03, seg=6, bev=0)
    # grass tuft (one instance is a clump of blades)
    p = P_('grass'); rng = random.Random(6)
    for i in range(26):
        a = rng.uniform(0, 6.3); r = rng.uniform(0, .75); h = rng.uniform(.35, .8); x, y = r * math.cos(a), r * math.sin(a); b = rng.uniform(0, 6.3); dx, dy = math.cos(b) * .035, math.sin(b) * .035; lx, ly = rng.uniform(-.2, .2), rng.uniform(-.2, .2)
        bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((x - dx, y - dy, -.05), (x + dx, y + dy, -.05), (x + dx * .6 + lx * .5, y + dy * .6 + ly * .5, h * .6), (x + lx, y + ly, h), (x - dx * .6 + lx * .5, y - dy * .6 + ly * .5, h * .6))]); p._add(bm, 'core' if i % 3 else 'accent')
    CELL = dict(pine=(9, 9, 1.6), pineSnow=(9, 9, 1.6), oak=(1.9, 1.9, 1.7), hay=(.8, .8, .8), fence=(1.4, 9, 9), barn=(3.3, 4.2, 2.6), silo=(2.4, 2.4, 1.6), house=(3.2, 3.6, 2.2), turbine=(9, 9, 3.6), rotor=None, bunker=(3.7, 3.9, 2.3), dome=(2.4, 2.4, 1.8), cabin=(2.5, 2.9, 1.5), dish=(2.6, 2.6, 2.0), pylon=(1.6, 1.6, 2.4), crag0=(1.4, 1.4, 1.2), crag1=(2.0, 2.0, 1.7), cragSnow=(1.5, 1.5, 1.3), ice=(.7, .7, 1.2), grass=None)
    for i, q in enumerate(out):
        if CELL[q.name]: fracture(q, CELL[q.name], 20 + i, dict(pine='copper', pineSnow='copper', oak='copper').get(q.name, 'paintworn' if 'crag' in q.name else None))
        q.pivot = (0, 0, 0)
    R = M.Identity(4); return out, dict(root=(None, R, R))
