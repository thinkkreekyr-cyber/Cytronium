"""BASTION: arctic battle tank, 6.8 m hull. The main gun becomes a built-in arm cannon. Original design."""
from kit import *
from frame import frame, skeleton
from car import OUT, FWD, UP, FRONT, BACK, DN
from truck import SIDE, FACE, REAR, at

WY = (-2.20, -1.36, -.52, .32, 1.16, 2.00); WR = .34; Z0 = .44; IDL = (-2.98, .80, .33); SPR = (2.92, .82, .35); TW = .56; TX = 1.46; TH = .07


def path(n=400):
    """track centre line in (y, z), closed, clockwise seen from the left: bottom runs rearward"""
    P_ = []; r = WR + TH
    def arc(c, r, a0, a1, k=16): return [(c[0] + r * math.cos(rad(a0 + (a1 - a0) * i / k)), c[1] + r * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    P_ += [(WY[0], Z0 - r), (WY[-1], Z0 - r)] + arc((WY[-1], Z0), r, -90, -52, 5) + arc(SPR[:2], SPR[2] + TH, -52, 92) + [(0, SPR[1] + SPR[2] + .035)] + arc(IDL[:2], IDL[2] + TH, 92, 232) + arc((WY[0], Z0), r, 232, 270, 5)
    q = np.array(P_); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, d[-1], n + 1)
    return np.c_[np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])], d[-1]


def build():
    L, C = [], []
    def v(name, bone, t, lift=(0, 0, 0), side=True, **k):
        p = Part(name, bone, 'v', t, lift, **k); (L if side else C).append(p); return p
    def rect(p, T, x0, x1, y0, y1, th, mat, bev=.018, c=.0, inset=1.0):
        pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)] if c else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        p.prism(pts, th, T, mat, bev, inset=inset)

    # ---------------- hull
    p = v('glacis_L', 'spine', (.18, .74), (.2, -.8, .3))
    T = M.Translation((0, -3.36, 1.16)) @ rot(28)
    rect(p, T, .02, 1.16, 0, 1.36, .10, 'paint', .024); rect(p, T, .14, .98, .16, .50, .15, 'paint2', .016, .05); rect(p, T, .14, .98, .60, 1.18, .15, 'paint', .016, .06)
    for i in range(3): p.box((.06, .30, .05), (.34 + i * .22, -2.42, 1.80), (28, 0, 0), 'accent', .012)
    p.box((.9, 1.0, .08), (.6, -2.8, 1.36), (28, 0, 0), 'steel').bolts([T @ V((x, y, .10)) for x in (.08, 1.08) for y in (.08, .56, 1.26)], .024, .02, (0, -.47, .88))
    p.prism([(-3.32, .98), (-2.02, .98), (-2.02, 1.80), (-3.32, 1.15)], .09, at(1.07, 0, 0) @ SIDE, 'paint', .014)
    p.to((.66, -.74, 5.42), (0, -.47, .88), (0, .88, .47), (.26, -1, .16), (-.06, 0, 1))
    p = v('lamp_L', 'spine', (.24, .80), (.4, -.5, .3))
    p.box((.52, .34, .26), (1.44, -3.12, 1.40), (12, 0, 0), 'paint', .03).box((.40, .06, .14), (1.44, -3.31, 1.40), (12, 0, 0), 'black', .02).box((.30, .04, .045), (1.44, -3.345, 1.42), (12, 0, 0), 'lamp', .008, bmat='lamp').box((.54, 1.0, .06), (1.44, -2.55, 1.42), (6, 0, 0), 'paint2', .015)
    p.to((.98, -.38, 6.18), FWD, UP, (.35, -1, .25), UP)
    p = v('chin_L', 'spine', (.24, .82), (.3, -.7, 0))
    p.prism([(.02, .56), (1.06, .56), (1.14, .80), (1.14, 1.16), (.02, 1.16)], .10, M.Translation((0, -3.02, 0)) @ rot(90 - 0) @ M.Translation((0, 0, .12)), 'paint2', .02).box((.22, .16, .2), (.72, -3.22, .84), mat='accent', bev=.03).ring((.32, -3.20, .80), (.32, -3.25, .80), .09, .05, 'worn', seg=12)
    for i in range(4): p.box((.18, .07, .06), (.32 + .2 * i, -3.17, 1.04), mat='dark', bev=.012)
    p.to((.56, -.72, 4.60), FRONT, UP, (.34, -1, -.24), (-.12, 0, 1))
    p = v('spons_L', 'legT_L', (.18, .78), (.5, -.5, 0))
    p.box((.56, 2.4, .40), (1.46, -.55, 1.55), mat='paint', bev=.03).box((.04, .9, .22), (1.75, -.9, 1.55), mat='paint2', bev=.012).box((.04, .7, .22), (1.75, .15, 1.55), mat='steel', bev=.012).box((.4, .5, .05), (1.46, -1.1, 1.77), mat='dark').box((.4, .8, .05), (1.46, .1, 1.77), mat='paint2')
    p.to((.76, -.55, 2.96), UP, FWD, (.10, -1, .04), UP)
    p = v('sponsR_L', 'legS_L', (.22, .84), (.4, -.6, 0))
    p.box((.56, 2.6, .40), (1.46, 2.02, 1.55), mat='paint', bev=.03).vent((1.46, 1.6, 1.765), .36, .8, n=7, d=.04).box((.05, 1.0, .10), (1.76, 2.3, 1.60), mat='accent', bev=.01).box((.3, .5, .06), (1.46, 2.7, 1.78), mat='steel')
    p.to((.76, -.58, 1.46), UP, FWD, (.08, -1, .10), UP)
    p = v('deck_L', 'spine', (.08, .64), (.3, .8, 0))
    rect(p, at(0, 0, 1.70), .02, 1.16, 1.62, 3.30, .09, 'paint', .02); p.vent((.60, 2.3, 1.805), .78, .96, n=9, d=.05).box((.24, .3, .12), (.9, 3.05, 1.82), mat='dark', bev=.03).ring((.42, 3.0, 1.79), (.42, 3.0, 1.98), .13, .09, 'steel', mi='hot')
    p.box((.9, 1.4, .10), (.6, 2.4, 1.62), mat='steel')
    p.to((.66, .82, 5.30), UP, FWD, (.12, 1, .12), UP)
    p = v('stern_L', 'legS_L', (.26, .88), (.2, .5, 0))
    rect(p, at(0, 3.30, 0) @ REAR, .02, 1.16, .66, 1.72, .10, 'paint2', .02, .06); p.box((.26, .05, .10), (.94, 3.43, 1.50), mat='tail', bev=.012, bmat='tail').cyl((.45, 3.38, 1.18), (.45, 3.52, 1.18), .22, 'dark', seg=20).cyl((.45, 3.5, 1.18), (.45, 3.54, 1.18), .16, 'accent', seg=20).box((.12, .18, .12), (.9, 3.44, .90), mat='steel', bev=.02)
    p.to((.76, .60, 1.05), BACK, UP, (0, 1, .1), UP)
    for i, (a, b) in enumerate(((-2.95, -.95), (-.93, 1.05), (1.07, 3.2))):
        p = v(f'floor{i}_L', ('armF_L', 'pelvis', 'legT_L')[i], (.10 + .05 * i, .66 + .05 * i), (.4, -.3 if i != 1 else .4, 0))
        rect(p, at(0, 0, .52), .02, 1.10, a + .02, b - .02, .07, 'dark', .016, .06); p.box((.7, (b - a) * .7, .06), (.55, (a + b) / 2, .50), mat='paint2', bev=.015).box((1.0, .10, .10), (.55, a + .4, .63), mat='steel').box((1.0, .10, .10), (.55, b - .4, .63), mat='steel')
        p.to([(1.98 if i == 0 else 0, -.42, 3.98), (.72, .62, 3.55), (1.30, .06, 3.02)][i] if i else (1.72, -.50, 3.98), DN, FWD, [(.1, -1, 0), (.25, 1, .2), (1, 0, .05)][i], UP)
        if i == 0: p.tags['left'] = 1

    # ---------------- running gear: three track cartridges a side
    cart = [('A', 'armU_L', (1.98, .42, 5.55), (.12, .72), (.8, .2, .2)), ('B', 'spine', (1.05, 1.05, 4.75), (.08, .66), (.6, .8, 0)), ('C', 'legS_L', (1.38, .38, 1.52), (.14, .74), (.6, .3, 0))]; cut = (-.94, .74); pp, plen = path(); T_ = {}
    group = lambda y: 0 if y < cut[0] else 1 if y < cut[1] else 2
    for i, (nm, bone, pos, t, lift) in enumerate(cart):
        ys = [y for y in WY if group(y) == i]; p = v(f'cart{nm}_L', bone, t, lift, whole=1); a, b = ((-3.0, -1.0), (-.88, .70), (.80, 2.95))[i]
        p.box((.10, b - a, .26), (TX - .22, (a + b) / 2, .82), mat='dark', bev=.02)
        for y in ys: p.box((.12, .16, .42), (TX - .22, y - .12, .62), (24, 0, 0), 'steel', .02).cyl((TX - .30, y, Z0), (TX - .05, y, Z0), .07, 'steel')
        q = (a + b) / 2; anchor = (TX, q, .75); p.to(pos, OUT, FWD, (1, 0, .0), UP, anchor=anchor); T_[i] = p
        for y in ys:
            w = v(f'road{WY.index(y)}_L', bone, t, lift, wheel=WY.index(y)); w.cyl((TX - TW / 2 + .05, y, Z0), (TX - .05, y, Z0), WR, 'rubber', seg=24, bev=.02, bmat='rubber').cyl((TX + .05, y, Z0), (TX + TW / 2 - .05, y, Z0), WR, 'rubber', seg=24, bev=.02, bmat='rubber').cyl((TX - .2, y, Z0), (TX + TW / 2 - .035, y, Z0), WR * .72, 'paint2', seg=20).cyl((TX, y, Z0), (TX + TW / 2 - .01, y, Z0), WR * .30, 'steel', seg=12)
            w.bolts([(TX + TW / 2 - .035, y + .17 * math.cos(k * 1.047), Z0 + .17 * math.sin(k * 1.047)) for k in range(6)], .024, .016, (1, 0, 0)); w.T = p.T.copy(); w.pivot = (TX, y, Z0)
        for nm2, (y, z, r), j in (('idler', IDL, 0), ('sprocket', SPR, 2)):
            if j != i: continue
            w = v(f'{nm2}_L', bone, t, lift, wheel=20 + j)
            for sx in (-1, 1): w.cyl((TX + sx * .06, y, z), (TX + sx * .22, y, z), r * .92, 'steel', seg=24, bev=.015)
            w.cyl((TX - .28, y, z), (TX + .26, y, z), r * .3, 'dark', seg=14)
            for k in range(12): a_ = k * math.pi / 6; w.box((.34, .07, .10), (TX, y + math.cos(a_) * r * .95, z + math.sin(a_) * r * .95), (math.degrees(a_) - 90, 0, 0), 'worn', .01)
            w.T = p.T.copy(); w.pivot = (TX, y, z)
        # side skirt
        sk = v(f'skirt{nm}_L', ('armU_L', 'legT_L', 'legS_L')[i], (t[0] + .04, t[1] + .06), (.9, 0, .1)); a, b = ((-2.95, -.98), (-.94, .90), (.94, 2.9))[i]
        sk.prism([(a + (.3 if i == 0 else 0), .78), (b - (.3 if i == 2 else 0), .78), (b, .98), (b, 1.33), (a, 1.33), (a, .98)], .07, at(TX + TW / 2 + .02, 0, 0) @ SIDE, 'paint', .018); n = 3
        for k in range(n): yy = a + (b - a) * (k + .5) / n; sk.prism([(yy - .24, .86), (yy + .24, .86), (yy + .24, 1.26), (yy - .24, 1.26)], .06, at(TX + TW / 2 + .08, 0, 0) @ SIDE, 'paint2' if k == 1 else 'paint', .014, inset=.92)
        if i == 1: sk.box((.03, .5, .08), (TX + TW / 2 + .15, 0, 1.06), mat='accent', bev=.006)
        sk.to([(2.28, .0, 5.55), (1.36, -.12, 3.02), (1.78, .34, 1.50)][i], OUT, FWD, [(1, 0, .16), (1, -.1, 0), (1, 0, 0)][i], UP)
    nl = int(round(plen / .30)); links = []
    for k in range(nl):
        s0 = (k + .5) / nl; f = s0 * 400; j = int(f); a = pp[j] + (pp[j + 1] - pp[j]) * (f - j); d = pp[j + 1] - pp[j]; ang = math.degrees(math.atan2(d[1], d[0])); c = cart[group(a[0])]
        lk = v(f'link{k}_L', c[1], c[3], c[4], link=round(s0, 5)); o = lk.xf; lk.xf = at(TX, a[0], a[1]) @ rot(ang)
        lk.box((TW, .25, .05), (0, 0, 0), mat='dark', bev=.01).box((TW * .92, .07, .05), (0, 0, -.04), mat='steel', bev=.01).box((.06, .12, .10), (0, 0, .06), mat='steel', bev=.01).box((TW * 1.02, .05, .04), (0, .13, 0), mat='steel', bev=.006); lk.xf = o
        lk.T = T_[group(a[0])].T.copy(); lk.pivot = (TX, a[0], a[1])

    # ---------------- turret
    for sd in ('_L', '_R'):
        S = M.Diagonal((1 if sd == '_L' else -1, 1, 1, 1)); r_ = sd == '_R'
        def h(name, bone, t, lift): p = Part(name + sd, bone + sd if bone != 'spine' else bone, 'v', t, V((lift[0] * S[0][0], lift[1], lift[2])), tur=1); p.xf = S.copy(); C.append(p); return p
        def put(p, pos, n0, u0, n1, u1): f = lambda a: (a[0] * S[0][0], a[1], a[2]); p.to(f(pos), f(n0), f(u0), f(n1), f(u1))
        p = h('cheek', 'armU', (.14, .76), (.8, -.2, .4))
        p.prism([(.02, -1.42), (.62, -1.42), (1.24, -.55), (1.24, .62), (.02, .62)], .62, at(0, 0, 1.84), 'paint', .03, inset=.90, c=(.02, 0)); p.prism([(.70, -1.20), (1.16, -.55), (1.16, .1), (.80, -.2)], .06, at(.02, 0, 2.44), 'paint2', .014); p.box((.05, .8, .16), (1.245, .1, 2.14), (0, -5, 0), 'accent', .014).box((.24, .34, .22), (.62, -.6, 2.56), mat='dark', bev=.03).box((.17, .03, .13), (.62, -.78, 2.57), mat='glass', bev=.01)
        put(p, (2.10, .0, 6.02), OUT, FWD, (.55, 0, 1), (0, -1, 0))
        p = h('bustle', 'spine', (.10, .70), (.5, .8, .3))
        p.prism([(.02, .64), (1.24, .64), (1.10, 1.70), (.02, 1.70)], .56, at(0, 0, 1.86), 'paint', .03, inset=.93, c=(.02, 1.1)).box((.8, .5, .10), (.55, 1.1, 2.46), mat='paint2', bev=.03).cyl((.72, .95, 2.42), (.72, .95, 2.56), .27, 'dark', seg=22, bev=.03).cyl((.72, .95, 2.54), (.72, .95, 2.60), .20, 'steel', seg=22)
        for i in range(4): p.cyl((1.12 + i * .03, .82 + i * .2, 2.16), (1.32 + i * .02, .76 + i * .2, 2.36), .055, 'dark', seg=10)
        put(p, (.62, .98, 5.92), UP, FWD, (.15, 1, .35), UP)
    # main gun -> right arm cannon. The barrel telescopes around the forearm.
    gz = 2.14; ax = -1.70
    def gun(name, t, lift=(0, 0, 0)): p = Part(name, 'armF_R', 'v', t, lift, tur=2, whole=1); C.append(p); return p
    def arm(p, y_from, z_to): p.T = M.Translation((ax, -.02, z_to)) @ rot(-90).inverted() @ rot(0) @ M.Translation((0, -y_from, -gz)); return p
    # vehicle forward (-Y) maps to robot down (-Z)
    down = M(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    def arm(p, y_from, z_to): p.T = M.Translation((ax, -.02, z_to)) @ down @ M.Translation((0, -y_from, -gz)); return p
    p = gun('mantlet', (.20, .80), (-.4, -.4, 0)); p.box((.74, .52, .52), (0, -1.46, gz), mat='paint2', bev=.05, taper=(.9, .8)).cyl((0, -1.62, gz), (0, -1.86, gz), .25, 'dark', seg=22, bev=.03).box((.10, .3, .10), (.26, -1.72, gz + .14), mat='accent', bev=.02).box((.10, .3, .10), (-.26, -1.72, gz + .14), mat='accent', bev=.02)
    arm(p, -1.46, 4.32)
    p = gun('sleeveA', (.24, .84), (-.3, -.3, 0)); p.ring((0, -1.80, gz), (0, -3.02, gz), .235, .17, 'paint', seg=22).ring((0, -2.0, gz), (0, -2.10, gz), .265, .17, 'steel', seg=22).ring((0, -2.86, gz), (0, -3.02, gz), .275, .16, 'dark', seg=22)
    for k in range(4): a_ = k * math.pi / 2 + .785; p.box((.05, 1.0, .05), (math.cos(a_) * .25, -2.45, gz + math.sin(a_) * .25), (0, 0, 0), 'paint2', .01)
    arm(p, -1.80, 4.06)
    p = gun('sleeveB', (.28, .88), (-.3, -.3, 0)); p.ring((0, -2.95, gz), (0, -4.18, gz), .165, .115, 'dark', seg=20).ring((0, -3.45, gz), (0, -3.72, gz), .235, .12, 'paint', seg=20).ring((0, -3.75, gz), (0, -3.79, gz), .205, .12, 'accent', seg=20)
    arm(p, -2.95, 3.42)
    p = gun('muzzle', (.32, .92), (-.3, -.3, 0)); p.ring((0, -4.10, gz), (0, -4.98, gz), .125, .085, 'steel', seg=20, mi='black').box((.44, .32, .27), (0, -4.78, gz), mat='dark', bev=.03).box((.49, .07, .17), (0, -4.70, gz), mat='steel', bev=.01).box((.49, .07, .17), (0, -4.86, gz), mat='steel', bev=.01).ring((0, -4.92, gz), (0, -5.02, gz), .19, .09, 'worn', seg=20, mi='core')
    arm(p, -4.10, 2.72)
    s, wide = 1.46, 1.14
    parts = [q for q in frame(s, wide, 1.30, 'slab') if q.name != 'hand_R'] + C + L + [q.mirror() for q in L]
    for q in parts:
        if q.name == 'floor0_R': q.lift = V((-.4, .4, 0)); q.T = M.Translation((0, .95, .1)) @ q.T
    z = 1.16
    veh = dict(pelvis=((0, .55, z), (0, 0, 0)), spine=((0, .15, z), (0, 0, 0)), head=((0, -.9, z), (0, 0, 0)), armU_L=((.62, -.9, z), (0, 0, 0)), armF_L=((.62, .2, z), (0, 0, 0)), hand_L=((.62, 1.2, z), (0, 0, 0)),
               legT_L=((.44, .6, z), (0, 0, 0)), legS_L=((.44, 1.35, z), (0, 0, 0)), foot_L=((.44, 2.2, z), (-76, 0, 0)))
    bones = skeleton(s, veh, wide); pokes(parts, bones, lambda x, y: 2.4 if abs(x) < 1.2 and -1.4 < y < 1.6 else 1.74 if abs(x) < 1.74 and -2.2 < y < 3.3 else 1.2 if y > -3.2 and y < 3.3 else 0, .03)
    pts, plen = path(64)
    extra = dict(label='Bastion', kind='tank', height=7.6, sole=.36 * s, size=[3.5, 2.6, 6.9], cannon=1, turret=[0, .05], trun=[gz, 1.3],
                 track=dict(x=TX, len=round(plen, 4), n=nl, path=[[round(-float(a), 4), round(float(b), 4)] for a, b in pts], wy=[-y for y in WY]),
                 wheels=[dict(x=TX, z=-y, y=Z0, r=WR + TH + .03, drive=1) for y in WY])
    return parts, bones, extra
