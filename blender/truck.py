"""MAMMUT 6x6: armoured expedition truck, 7.4 m. Original design."""
from kit import *
from frame import frame, skeleton
from car import blaster, OUT, FWD, UP, FRONT, BACK, DN

SIDE = M(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))           # local XY -> world YZ, facing +X
FACE = rot(90)                                                             # local XY -> world XZ, facing -Y
REAR = M(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))           # faces +Y (mirrored basis is fine)
AX = (-2.45, 1.25, 2.65); WR = .60


def at(x, y, z): return M.Translation((x, y, z))


def build():
    L = []
    def v(name, bone, t, lift=(0, 0, 0), **k):
        p = Part(name, bone, 'v', t, lift, **k); L.append(p); return p
    def rect(p, T, x0, x1, y0, y1, th, mat, bev=.018, ch=.0, inset=1.0):
        c = ch; pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)] if c else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        p.prism(pts, th, T, mat, bev, inset=inset)

    # ================= cab
    p = v('grille_L', 'spine', (.18, .74), (.2, -.8, .3))
    p.prism([(.02, 1.02), (1.05, 1.02), (1.24, 1.18), (1.24, 1.86), (1.14, 2.02), (.02, 2.02)], .10, at(0, -3.50, 0) @ FACE, 'paint', .022)
    p.prism([(.05, 1.12), (.66, 1.12), (.74, 1.22), (.74, 1.84), (.66, 1.92), (.05, 1.92)], .05, at(0, -3.585, 0) @ FACE, 'black', .012)
    for i in range(6): p.box((.66, .07, .045), (.39, -3.64, 1.20 + i * .128), (28, 0, 0), 'steel', .008)
    p.box((.07, .10, .84), (.08, -3.65, 1.52), mat='accent', bev=.014).box((.07, .10, .84), (.76, -3.63, 1.52), mat='accent', bev=.014)
    p.box((.30, .09, .30), (.98, -3.62, 1.60), mat='black', bev=.03).box((.22, .05, .055), (.98, -3.67, 1.68), mat='lamp', bev=.01, bmat='lamp').box((.22, .05, .055), (.98, -3.67, 1.58), mat='lamp', bev=.01, bmat='lamp')
    p.box((.22, .05, .03), (.98, -3.67, 1.50), mat='hot', bev=.006).box((1.0, .16, .10), (.55, -3.42, 1.10), mat='dark').box((.10, .2, .7), (.55, -3.42, 1.5), mat='steel')
    p.bolts([(.88, -3.60, 1.12), (1.12, -3.60, 1.30), (1.12, -3.60, 1.90), (.88, -3.60, 1.95)], .024, .02, (0, -1, 0))
    p.to((.66, -.72, 5.42), FRONT, UP, (.24, -1, .14), (-.05, 0, 1))

    p = v('bumper_L', 'spine', (.24, .82), (.3, -.7, 0))
    p.prism([(.02, .66), (.90, .66), (1.27, .82), (1.27, 1.0), (.02, 1.0)], .30, at(0, -3.50, 0) @ FACE, 'dark', .03, inset=.93)
    p.box((.50, .12, .12), (.30, -3.80, .84), mat='steel', bev=.02).cyl((.14, -3.84, .84), (.46, -3.84, .84), .05, 'worn').box((.09, .16, .16), (.72, -3.82, .84), mat='accent', bev=.02).ring((.72, -3.90, .78), (.72, -3.94, .78), .07, .04, 'worn', seg=12)
    for i in range(4): p.box((.05, .02, .17), (.92 + i * .08, -3.755 + i * .012, .86), (0, 30, 0), 'paint2' if i % 2 else 'black', .003)
    p.to((.60, -.70, 4.66), FRONT, UP, (.34, -1, -.22), (-.10, 0, 1))

    p = v('fender_L', 'spine', (.10, .66), (.8, .5, .1))
    arc = [(-2.45 + .74 * math.cos(a), .60 + .74 * math.sin(a)) for a in [rad(24 + i * 132 / 12) for i in range(13)]]
    p.prism([(-1.53, 1.62), (-1.53, .90)] + arc + [(-3.44, .90), (-3.60, 1.32), (-3.56, 1.62)], .09, at(1.20, 0, 0) @ SIDE, 'paint', .016)
    ar2 = [(-2.45 + r * math.cos(a), .60 + r * math.sin(a)) for r, A in ((.735, range(13)), (.83, range(12, -1, -1))) for a in [rad(24 + i * 132 / 12) for i in A]]
    p.prism(ar2, .13, at(1.21, 0, 0) @ SIDE, 'black', .014)
    p.box((.05, .34, .05), (1.30, -1.72, 1.18), mat='steel').box((.05, .30, .04), (1.32, -1.70, 1.02), mat='worn').box((.2, 1.5, .06), (1.08, -2.4, 1.56), mat='dark')
    p.to((1.15, .98, 4.62), OUT, FWD, (.42, 1, 0), (-.10, 0, 1))
    w = v('wheelF_L', 'spine', (.10, .66), (.8, .5, .1), wheel=0); w.wheel((1.04, AX[0], WR), WR, .44, spokes=6, lugs=20, chunky=True, deep=.42, hub='steel'); w.T = p.T.copy(); w.pivot = (1.04, AX[0], WR)

    p = v('door_L', 'armU_L', (.16, .76), (.9, 0, .2))
    p.prism([(-3.56, 1.66), (-1.53, 1.66), (-1.53, 2.92), (-3.05, 2.92), (-3.50, 2.02)], .09, at(1.18, 0, 0) @ SIDE, 'paint', .02)
    p.prism([(-3.24, 2.10), (-2.02, 2.10), (-2.02, 2.72), (-2.95, 2.72)], .05, at(1.245, 0, 0) @ SIDE, 'glass', .012, bmat='black')
    p.box((.05, .07, .66), (1.30, -2.62, 2.41), (0, 0, 0), 'dark', .012).box((.05, 1.16, .06), (1.30, -2.62, 2.25), mat='dark', bev=.012)
    p.prism([(-3.40, 1.76), (-1.64, 1.76), (-1.64, 1.98), (-3.36, 1.98)], .035, at(1.26, 0, 0) @ SIDE, 'paint2', .01).box((.04, .22, .05), (1.31, -1.84, 1.87), mat='worn', bev=.01)
    p.box((.14, .12, .34), (1.44, -3.20, 2.30), mat='black', bev=.03).box((.16, .04, .04), (1.34, -3.16, 2.14), mat='steel')
    p.bolts([(1.27, -1.60, 2.85), (1.27, -1.60, 2.05), (1.27, -2.98, 2.85), (1.27, -3.47, 1.71)], .022, .018, (1, 0, 0))
    p.box((.08, 1.2, .1), (1.13, -2.4, 1.75), mat='steel').box((.08, .1, .9), (1.13, -1.75, 2.3), mat='steel')
    p.to((2.08, .02, 5.36), OUT, FWD, (1, 0, .16), (-.16, 0, 1))

    p = v('screen_L', 'spine', (.06, .60), (.3, .9, 0))
    T = M.Translation((0, -3.525, 2.05)) @ rot(90 - 25.5)
    rect(p, T, .03, 1.20, .02, .97, .06, 'glass', .012); rect(p, T, .0, 1.24, -.03, .05, .09, 'paint', .012); rect(p, T, .0, 1.24, .93, 1.02, .09, 'paint', .012); rect(p, T, .0, .07, .0, .98, .09, 'paint', .012); rect(p, T, 1.15, 1.24, 0, .98, .09, 'paint', .012)
    rect(p, T, .1, .9, .10, .125, .08, 'black', .004); rect(p, T @ rot(0, 0, 16), .2, .23, .05, .6, .085, 'black', .004)
    p.to((.64, .86, 4.52), (0, -.9, .43), UP, (.12, 1, -.12), (0, 0, 1))

    p = v('cabroof_L', 'armU_L', (.20, .84), (.4, 0, .9))
    p.box((1.24, 1.52, .09), (.62, -2.29, 2.95), mat='paint', bev=.022).box((.84, .9, .05), (.55, -2.2, 3.01), mat='paint2', bev=.015).box((.7, 1.3, .08), (.6, -2.3, 2.88), mat='dark')
    p.box((1.10, .16, .16), (.60, -2.98, 3.07), mat='black', bev=.03)
    for i in range(3): p.box((.26, .05, .09), (.24 + i * .34, -3.065, 3.075), mat='lamp', bev=.012, bmat='lamp').box((.03, .1, .18), (.41 + i * .34, -3.04, 3.075), mat='steel', bev=.006)
    p.to((1.62, .02, 6.34), UP, FWD, (.26, 0, 1), (0, -1, 0))

    # ================= cargo box: 3 bays, upper + lower skins and roof
    bays = [(-1.40, .28), (.32, 1.96), (2.00, 3.64)]
    up_to = [('armF_L', (2.13, 0, 3.86), OUT), ('legT_L', (1.24, .02, 2.98), OUT), ('legS_L', (1.22, -.02, 1.30), OUT)]
    lo_to = [('armF_L', (1.62, .52, 3.86), BACK), ('legT_L', (.70, -.50, 2.94), (.05, -1, .05)), ('legS_L', (.72, -.60, 1.20), (.05, -1, .12))]
    tp_to = [('spine', (.66, .78, 5.52), (.10, 1, .14)), ('pelvis', (.72, .66, 3.18), (.20, 1, .18)), ('legS_L', (.72, .60, 1.28), (0, 1, .04))]
    for i, (a, b) in enumerate(bays):
        c = (a + b) / 2; t0 = .10 + .04 * i
        p = v(f'skinU{i}_L', up_to[i][0], (t0, .72 + .04 * i), (.7, 0, .1))
        rect(p, at(1.22, 0, 0) @ SIDE, a, b, 2.03, 2.84, .07, 'paint', .018, .05)
        for z in (2.20, 2.34, 2.62): rect(p, at(1.285, 0, 0) @ SIDE, a + .10, b - .10, z, z + .07, .035, 'paint', .010)
        rect(p, at(1.285, 0, 0) @ SIDE, a + .10, b - .10, 2.445, 2.565, .02, 'paint2', .006)
        p.box((.06, b - a - .2, .10), (1.19, c, 2.12), mat='steel').box((.06, b - a - .2, .10), (1.19, c, 2.72), mat='steel').box((.07, .10, .7), (1.18, c, 2.42), mat='dark')
        p.bolts([(1.29, a + .07, 2.11), (1.29, b - .07, 2.11), (1.29, a + .07, 2.76), (1.29, b - .07, 2.76)], .02, .015, (1, 0, 0))
        p.to(up_to[i][1], OUT, FWD, up_to[i][2], UP)
        p = v(f'skinL{i}_L', lo_to[i][0], (t0 + .05, .78 + .04 * i), (.6, -.45 if i else .4, 0))
        rect(p, at(1.20, 0, 0) @ SIDE, a, b, 1.24, 1.99, .07, 'dark', .018, .05)
        for k in (0, 1):
            y0 = a + .06 + k * (b - a) / 2; y1 = y0 + (b - a) / 2 - .12
            rect(p, at(1.265, 0, 0) @ SIDE, y0, y1, 1.32, 1.90, .05, 'paint' if (k + i) % 2 else 'paint2', .014, .06, .95)
            p.box((.05, .20, .06), (1.33, (y0 + y1) / 2, 1.78), mat='worn', bev=.012).box((.03, .06, .06), (1.325, (y0 + y1) / 2 - .2, 1.42), mat='black', bev=.008).box((.03, .06, .06), (1.325, (y0 + y1) / 2 + .2, 1.42), mat='black', bev=.008)
        p.box((.06, b - a - .2, .10), (1.17, c, 1.62), mat='steel')
        p.to(lo_to[i][1], OUT, FWD, lo_to[i][2], UP)
        p = v(f'top{i}_L', tp_to[i][0], (.06 + .05 * i, .62 + .06 * i), (.25, .8, .1))
        rect(p, at(0, 0, 2.86), .02, 1.24, a, b, .06, 'paint', .016, .04)
        p.box((.05, b - a - .1, .08), (1.12, c, 2.96), mat='dark', bev=.012).box((.05, b - a - .1, .08), (.32, c, 2.96), mat='dark', bev=.012)
        if i == 0: p.box((.66, 1.1, .22), (.72, c, 3.03), mat='paint2', bev=.04, taper=(.9, .92)).vent((.72, c, 3.145), .42, .8, n=8, d=.04)
        elif i == 1:
            for k in range(3): p.box((.68, .40, .03), (.72, a + .32 + k * .5, 2.97), mat='glass', bev=.008, bmat='steel')
        else: p.cyl((.72, a + .1, 3.02), (.72, b - .1, 3.02), .14, 'dark', bev=.03).cyl((.72, a + .4, 3.02), (.72, a + .48, 3.02), .15, 'accent').cyl((.72, b - .48, 3.02), (.72, b - .4, 3.02), .15, 'accent')
        p.box((1.0, .08, .06), (.62, a + .3, 2.83), mat='steel').box((1.0, .08, .06), (.62, b - .3, 2.83), mat='steel')
        p.to(tp_to[i][1], UP, FWD, tp_to[i][2], UP)

    for nm, z0, z1 in (('rearU_L', 2.04, 2.84), ('rearL_L', 1.24, 2.0)):
        p = v(nm, 'legS_L' if nm[4] == 'U' else 'armF_L', (.26, .88), (.4, -.5 if nm[4] == 'U' else -.4, 0))
        rect(p, at(0, 3.64, 0) @ REAR, .02, 1.24, z0, z1, .07, 'paint', .018, .05)
        rect(p, at(0, 3.70, 0) @ REAR, .14, 1.10, z0 + .12, z1 - .12, .035, 'paint2' if nm[4] == 'U' else 'dark', .010, .05)
        p.box((.05, .06, .68), (.10, 3.75, (z0 + z1) / 2), mat='steel', bev=.01).box((.9, .06, .08), (.6, 3.61, (z0 + z1) / 2), mat='steel')
        if nm[4] == 'L': p.box((.16, .04, .24), (1.08, 3.75, 1.46), mat='tail', bev=.01, bmat='tail').box((.20, .03, .30), (1.08, 3.73, 1.46), mat='black')
        if nm[4] == 'U': p.to((.72, -.66, 2.28), BACK, (1, 0, 0), (.06, -1, .30), UP)
        else: p.to((1.60, -.50, 3.80), BACK, (1, 0, 0), FRONT, UP)

    for i in (1, 2):
        T1 = ('legT_L', (1.62, .40, 2.72)) if i == 1 else ('legS_L', (1.60, .30, 1.02))
        w = v(f'wheel{i}_L', T1[0], (.10 + .04 * i, .72), (.6, .1, 0), wheel=1)
        w.wheel((1.04, AX[i], WR), WR, .44, spokes=6, lugs=20, chunky=True, deep=.42); w.pivot = (1.04, AX[i], WR)
        w.to(T1[1], OUT, FWD, OUT, UP, anchor=(1.04, AX[i], WR))

    p = v('tank_L', 'spine', (.05, .62), (.3, .6, 0))
    p.cyl((.98, -1.25, .96), (.98, .42, .96), .23, 'steel', seg=22, bev=.03)
    for y in (-1.0, -.42, .18): p.cyl((.98, y - .035, .96), (.98, y + .035, .96), .245, 'dark', seg=22)
    p.cyl((1.0, -.72, 1.16), (1.0, -.72, 1.22), .06, 'accent', seg=12).box((.3, 1.3, .06), (.98, -.4, 1.2), mat='dark')
    p.to((.36, 1.02, 5.20), OUT, FWD, (.3, 1, 0), UP)
    p = v('rail_L', 'pelvis', (.05, .55), (.2, .4, 0))
    p.box((.16, 1.62, .24), (.42, 1.95, .90), mat='dark', bev=.02).box((.05, 1.62, .06), (.42, 1.95, 1.03), mat='steel').cyl((.0, 1.25, .62), (.9, 1.25, .62), .08, 'steel').cyl((.0, 2.65, .62), (.9, 2.65, .62), .08, 'steel').cyl((.02, 1.25, .62), (.2, 1.25, .62), .17, 'dark').cyl((.02, 2.65, .62), (.2, 2.65, .62), .17, 'dark')
    p.to((.34, .62, 3.86), OUT, FWD, (.4, 1, 0), (1, -.4, 0))
    p = v('railF_L', 'spine', (.05, .55), (.2, .4, 0))
    p.box((.16, 1.9, .24), (.42, -2.3, .90), mat='dark', bev=.02).cyl((.0, -2.45, .62), (.9, -2.45, .62), .08, 'steel').box((.3, .5, .3), (.3, -1.6, .95), mat='steel', bev=.03)
    p.to((.30, .60, 5.2), OUT, FWD, (.2, 1, 0), UP)

    s, wide = 1.42, 1.12
    parts = frame(s, wide, 1.28, 'slab') + blaster(s, 1.02, None, wide, arm_y=-.16, k=1.2) + L + [q.mirror() for q in L]
    z = 1.72
    veh = dict(pelvis=((0, .55, z), (0, 0, 0)), spine=((0, .15, z), (0, 0, 0)), head=((0, -1.0, z), (0, 0, 0)),
               armU_L=((.80, -.95, z), (0, 0, 0)), armF_L=((.80, .15, z), (0, 0, 0)), hand_L=((.80, 1.15, z), (0, 0, 0)),
               legT_L=((.42, .55, z), (0, 0, 0)), legS_L=((.42, 1.35, z), (0, 0, 0)), foot_L=((.42, 2.55, z), (-72, 0, 0)))
    bones = skeleton(s, veh, wide)
    pokes(parts, bones, lambda x, y: 2.88 if abs(x) < 1.22 and -3.0 < y < 3.64 else 0)
    extra = dict(label='Mammut 6x6', kind='truck', height=7.4, sole=.36 * s, size=[2.72, 3.15, 7.6], gun=(0, -1.95, 3.32),
                 wheels=[dict(x=1.04, z=2.45, y=WR, r=WR, steer=1, drive=1), dict(x=1.04, z=-1.25, y=WR, r=WR, drive=1), dict(x=1.04, z=-2.65, y=WR, r=WR, drive=1)])
    return parts, bones, extra
