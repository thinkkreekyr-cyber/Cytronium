"""Map buildings and props. One part per prop, base centred on the origin."""
from kit import *
from truck import SIDE, FACE, at
import random


def rock(p, seed, sx, sy, sz, sub=3):
    rng = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    planes = [(V(rng.normal(size=3)).normalized(), rng.uniform(.50, .90)) for _ in range(26)]
    for v in bm.verts:
        for n, d in planes:
            k = v.co.dot(n)
            if k > d: v.co -= n * (k - d) * .92
        v.co = V((v.co.x * sx, v.co.y * sy, max(-.25, v.co.z) * sz))
    p._add(bm, 'paintworn')


def build():
    out = []
    def P_(n): p = Part(n, 'root', 'r'); out.append(p); return p
    # container
    for nm, m in (('containerA', 'copper'), ('containerB', 'hot')):
        p = P_(nm); L, W, H = 6.1, 2.44, 2.6
        p.box((W - .1, L - .1, H - .1), (0, 0, H / 2), mat=m, bev=0)
        for x in (-1, 1):
            for y in (-1, 1): p.box((.16, .16, H), (x * (W / 2 - .08), y * (L / 2 - .08), H / 2), mat=m, bev=.02, bmat='worn')
            for z in (.09, H - .09): p.box((.14, L, .18), (x * (W / 2 - .07), 0, z), mat=m, bev=.02, bmat='worn')
            for i in range(17): p.box((.06, .18, H - .4), (x * (W / 2 - .04), -L / 2 + .42 + i * .33, H / 2), mat=m, bev=.02)
        for y in (-1, 1):
            for z in (.09, H - .09): p.box((W, .14, .18), (0, y * (L / 2 - .07), z), mat=m, bev=.02, bmat='worn')
        for x in (-.75, -.3, .3, .75): p.cyl((x, -L / 2 - .02, .15), (x, -L / 2 - .02, H - .15), .03, 'steel', seg=8)
        p.box((W - .3, .06, H - .4), (0, -L / 2 + .04, H / 2), mat=m, bev=.02).box((.04, .08, H - .3), (0, -L / 2 + .01, H / 2), mat='dark')
        for i in range(16): p.box((W - .2, .16, .05), (0, -L / 2 + .5 + i * .34, H - .03), mat=m, bev=.012)
    # crate, barrel
    p = P_('crate'); S = 1.3; p.box((S - .1, S - .1, S - .1), (0, 0, S / 2), mat='paint2', bev=0)
    for a in range(3):
        for i in (-1, 1):
            for j in (-1, 1):
                c = [0, 0, 0]; s = [.13] * 3; s[a] = S; c[(a + 1) % 3] = i * (S / 2 - .065); c[(a + 2) % 3] = j * (S / 2 - .065); p.box(s, (c[0], c[1], c[2] + S / 2), mat='dark', bev=.018, bmat='worn')
    for r in (0, 90, 180, 270):
        o = p.xf; p.xf = rot(0, 0, r); p.box((.55, .03, .34), (0, -S / 2 + .04, S / 2), mat='accent', bev=.01).box((.10, .04, .10), (0, -S / 2 + .02, S * .82), mat='steel', bev=.012); p.xf = o
    p = P_('barrel'); p.cyl((0, 0, 0), (0, 0, 1.25), .42, 'accent', seg=22, bev=.03, bmat='worn')
    for z in (.03, .42, .83, 1.22): p.cyl((0, 0, z - .03), (0, 0, z + .03), .445, 'accent', seg=22, bev=.015, bmat='worn')
    p.cyl((.2, 0, 1.25), (.2, 0, 1.29), .06, 'steel', seg=10).box((.02, .3, .3), (.44, 0, .62), mat='black')
    # lamp mast
    p = P_('lamp'); p.cyl((0, 0, 0), (0, 0, .5), .28, 'paint', seg=12, bev=.03).cyl((0, 0, .4), (0, 0, 9), .10, 'steel', r2=.07, seg=10).box((.09, 2.0, .09), (0, -.8, 9), mat='steel').box((.34, .9, .12), (0, -1.6, 8.96), mat='dark', bev=.03).box((.26, .8, .03), (0, -1.6, 8.89), mat='lamp', bev=0)
    # jersey barrier
    p = P_('barrier'); p.prism([(-.34, 0), (.34, 0), (.34, .14), (.14, .40), (.09, .95), (-.09, .95), (-.14, .40), (-.34, .14)], 3.0, at(0, 1.5, 0) @ FACE, 'paint', .03, bmat='worn')
    for y in (-.9, 0, .9): p.box((.25, .32, .12), (0, y, .78), mat='accent', bev=.01)
    # steel jump ramp: rises toward -Y (travel direction), 6 wide, 9 long, 2.6 high
    p = P_('ramp'); W, L, H = 6.4, 9.0, 2.6
    p.prism([(4.5, 0), (4.5, .04), (-4.5, H), (-4.5, H - .16), (4.1, 0)], W, at(-W / 2, 0, 0) @ SIDE, 'steel', .02)
    for x in (-3.0, -1, 1, 3.0):
        for y in (-4.3, -2.2, -.1, 2): z = (4.5 - y) / 9 * H - .1; p.box((.16, .16, z), (x, y, z / 2), mat='dark', bev=.02)
        p.box((.12, 8.2, .12), (x, -.2, .08), mat='dark')
    for x in (-3.1, 3.1): p.prism([(4.5, .05), (4.5, .16), (-4.5, H + .14), (-4.5, H)], .14, at(x - .07, 0, 0) @ SIDE, 'accent', .015)
    for i in range(4): p.box((.5, .9, .03), (-1.8 + i * 1.2, -3.6, 2.6 * 8.1 / 9 + .02), (-16.1, 0, 30), 'accent', 0)
    # hangar, 26 wide, 22 deep, open toward -Y
    p = P_('hangar'); W, D = 13, 11
    arc = [(W * math.cos(a) * 1.0, 3.2 + 6.6 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]]
    pts = [(W, 0)] + arc + [(-W, 0)]; inn = [(x * .965, z - .22 if z > 3.2 else z) for x, z in pts]
    for i in range(len(pts) - 1):
        q = [pts[i], pts[i + 1], inn[i + 1], inn[i]]; p.prism(q, 2 * D, at(0, D, 0) @ FACE, 'paint2', .0)
    for y in (-11, -6.6, -2.2, 2.2, 6.6, 11):
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; k = 1.02; p.prism([(a[0] * k, a[1] + .1), (b[0] * k, b[1] + .1), (b[0] * .93, b[1] - .45), (a[0] * .93, a[1] - .45)], .45, at(0, y + .22, 0) @ FACE, 'steel' if abs(y) < 11 else 'accent', .03)
    p.prism([(x * .97, z - (.1 if z > 3 else 0)) for x, z in pts], .25, at(0, D - .1, 0) @ FACE, 'paint2', .0)
    for i in range(9): p.box((.12, .1, 5), (-8 + i * 2, D - .4, 2.5), mat='worn', bev=0)
    for y in (-7, 0, 7): p.box((8, .5, .12), (0, y, 9.1), mat='lamp', bev=.02)
    for x in (-1, 1):
        p.box((.8, 4, 1.0), (x * 11.6, 3, .5), mat='hot', bev=.04).box((.7, 1.6, 2.0), (x * 11.6, -3, 1.0), mat='accent', bev=.05).box((.8, 1.8, .1), (x * 11.5, -3, 2.05), mat='dark')
    # warehouse / garage, 20 x 14 x 7.4, hollow: wall slabs, posts, roof slabs
    p = P_('depot'); p.box((20.2, 14.2, .14), (0, 0, .07), mat='black', bev=0)
    for x in (-9.75, -3.2, 3.2, 9.75):
        for y in (-6.75, 6.75): p.box((.55, .55, 6.9), (x, y, 3.45), mat='worn', bev=.05)
    for x in (-6.4, 0, 6.4):
        p.box((5.9, .3, 6.7), (x, 6.8, 3.35), mat='paint', bev=.04, bmat='worn').box((3, .12, 1.0), (x, 6.98, 4.8), mat='glass', bev=.03).box((5.9, .3, 1.7), (x, -6.8, 6.0), mat='paint', bev=.04, bmat='worn').box((5.3, .5, .3), (x, -7.0, 5.15), mat='accent', bev=.04).box((.8, .4, .18), (x, -7.15, 5.6), mat='lamp', bev=.03)
        for i in range(12): p.box((5.0, .12, .39), (x, -6.85, .22 + i * .405), mat='paint2', bev=.03)
    for x in (-9.85, 9.85):
        for y in (-4.4, 0, 4.4): p.box((.3, 4.2, 6.7), (x, y, 3.35), mat='paint', bev=.04, bmat='worn')
    for x in (-7.6, -2.55, 2.55, 7.6):
        for y in (-4.8, 0, 4.8): p.box((5.0, 4.75, .32), (x, y, 7.1), mat='dark', bev=.06)
        p.box((.3, 13.6, .4), (x, 0, 6.75), mat='steel', bev=.03)
    for x, y in ((-5, 2), (4, -1), (6.5, 3.5)): p.box((2.4, 2.0, 1.1), (x, y, 7.82), mat='paint2', bev=.06).cyl((x, y, 8.3), (x, y, 8.5), .7, 'dark', seg=18)
    for i in range(3): p.cyl((-8, 4 - i, 7.2), (-8, 4 - i, 9.0), .16, 'steel', seg=10)
    p.box((9, .12, 1.3), (0, -7.12, 6.3), mat='hot', bev=.04).box((8.4, .06, .18), (0, -7.2, 6.3), mat='core', bev=.01)
    for x, y in ((-7, 3), (-7, 4.4), (6, 4)): p.box((1.2, 1.2, 1.2), (x, y, .75), mat='paint2', bev=.05)
    # control tower
    p = P_('tower'); p.box((5, 5, .6), (0, 0, .3), mat='black', bev=.05).box((3.4, 3.4, 13), (0, 0, 6.8), mat='paint', bev=.08, taper=(.86, .86))
    for z in (3, 6, 9): p.box((3.3, 3.3, .2), (0, 0, z), mat='worn')
    p.box((5.2, 5.2, .5), (0, 0, 13.3), mat='dark', bev=.06).box((4.6, 4.6, 2.2), (0, 0, 14.6), mat='glass', bev=.05, taper=(1.12, 1.12)).box((5.8, 5.8, .45), (0, 0, 15.9), mat='accent', bev=.08)
    for a in range(4):
        o = p.xf; p.xf = rot(0, 0, a * 90)
        for x in (-2.3, -.77, .77): p.box((.12, .14, 2.3), (x, -2.42, 14.6), (6, 0, 0), 'dark')
        p.box((5.2, .06, .06), (0, -2.6, 14.4), mat='steel'); p.xf = o
    p.cyl((0, 0, 16), (0, 0, 20), .08, 'steel', r2=.03, seg=8).cyl((1.4, 1.2, 16.1), (1.4, 1.2, 16.8), .1, 'steel').cyl((1.4, 1.2, 16.8), (1.4, .9, 17.2), .8, 'paint2', r2=.2, seg=20).box((.16, .16, .16), (0, 0, 20), mat='tail', bmat='tail')
    for i in range(24): p.box((.7, .06, .05), (0, 1.86 - .01 * i, .8 + i * .5), mat='steel', bev=0)
    # water tower
    p = P_('tank')
    for x in (-1, 1):
        for y in (-1, 1): p.cyl((x * 2.6, y * 2.6, 0), (x * 1.9, y * 1.9, 8.2), .16, 'steel', seg=10)
    for z in (2.6, 5.4):
        w = 2.6 - .7 * z / 8.2
        for a in range(4): o = p.xf; p.xf = rot(0, 0, a * 90); p.cyl((-w, -w, z), (w, -w, z), .07, 'steel', seg=8).cyl((-w, -w, z), (w * .93, -w * .93, z + 2.6), .035, 'worn', seg=6); p.xf = o
    p.cyl((0, 0, 8.1), (0, 0, 8.4), 3.1, 'dark', seg=28).cyl((0, 0, 8.4), (0, 0, 12.2), 2.8, 'paint2', seg=28, bev=.05).cyl((0, 0, 12.2), (0, 0, 13.4), 2.95, 'copper', r2=.3, seg=28).cyl((0, 0, 0), (0, 0, 8.2), .22, 'steel')
    for z in (9.2, 11.2): p.cyl((0, 0, z - .05), (0, 0, z + .05), 2.84, 'copper', seg=28)
    # rocks and scrub
    for i, (a, b, c) in enumerate(((2.2, 1.7, 1.5), (1.5, 2.1, 1.1), (3.2, 2.6, 4.2))): p = P_(f'rock{i}'); rock(p, 10 + i, a, b, c)
    p = P_('scrub'); rng = random.Random(4)
    for i in range(46):
        a = rng.uniform(0, 6.28); e = rng.uniform(.35, 1.35); l = rng.uniform(.5, .95); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bm = bmesh.new(); vs = [bm.verts.new(q @ V(v)) for v in ((-.05, 0, .02), (.05, 0, .02), (.09, .03, l * .6), (0, .05, l), (-.09, .03, l * .6))]; bm.faces.new(vs); bm.faces.new([bm.verts.new(v.co + V((0, 0, -.004))) for v in vs[::-1]]); p._add(bm, 'paint2worn')
    p = P_('cactus'); p.cyl((0, 0, 0), (0, 0, 3.4), .26, 'paint2worn', r2=.2, seg=9, bev=.09, bmat='paint2worn').hose([(0, 0, 1.4), (.7, 0, 1.5), (.85, 0, 2.7)], .16, 'paint2worn').hose([(0, 0, 1.0), (-.6, .1, 1.1), (-.75, .12, 2.0)], .15, 'paint2worn')
    # billboard
    p = P_('sign'); p.box((.25, .25, 5), (-2.4, 0, 2.5), mat='steel').box((.25, .25, 5), (2.4, 0, 2.5), mat='steel').box((7, .2, 3), (0, -.1, 5.3), mat='hot', bev=.03).box((6.4, .06, 2.4), (0, -.22, 5.3), mat='black', bev=.02)
    hx = [(math.cos(rad(60 * i + 30)), math.sin(rad(60 * i + 30))) for i in range(6)]
    p.prism([(x * .85, y * .85) for x, y in hx], .05, at(-2.0, -.25, 5.3) @ FACE, 'core', .01, bmat='core').prism([(x * .5, y * .5) for x, y in hx], .08, at(-2.0, -.26, 5.3) @ FACE, 'black', .01)
    for i in range(3): p.box((3.2 - i * .7, .05, .26), (1.2 - i * .35, -.27, 6.0 - i * .65), mat='lamp' if i == 0 else 'accent', bev=.01)
    R = M.Identity(4)
    CELL = dict(containerA=(1.3, 1.6, 1.35), containerB=(1.3, 1.6, 1.35), lamp=(9, 9, 2.4), barrier=(9, 1.0, 9), ramp=None, hangar=(4.6, 4.4, 3.4), depot=(4.4, 4.0, 2.5), tower=(2.0, 2.0, 2.3), tank=(2.2, 2.2, 2.3), rock0=(1.5, 1.5, 1.3), rock1=(1.3, 1.5, 1.2), rock2=(2.1, 2.1, 1.7), cactus=(9, 9, 1.0), sign=(2.4, 9, 1.8), crate=None, barrel=None, scrub=None)
    for i, q in enumerate(out):
        if CELL[q.name]: fracture(q, CELL[q.name], 5 + i, 'paintworn' if 'rock' in q.name else 'paint2worn' if q.name == 'cactus' else None)
    for q in out: q.pivot = (0, 0, 0)
    return out, dict(root=(None, R, R))
