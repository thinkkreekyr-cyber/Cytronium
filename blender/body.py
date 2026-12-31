"""The shaped body every Cytronium shares: sculpted limbs, narrow waist, a real face. Each form sets its own proportions."""
from kit import *

HEX = [(math.cos(rad(60 * i + 30)), math.sin(rad(60 * i + 30))) for i in range(6)]
BASE = dict(sx=.76, sz=4.06, el=3.14, wr=2.26, hx=.35, hip=2.74, knee=1.55, ank=.36, waist=3.06, neck=4.34, pel=2.86,
            arm=1.0, fore=1.0, thigh=1.0, calf=1.0, flare=0, W=.21, C=.50, H=.30, depth=1.0, head=1.12, hand=1.0, foot=1.0, heel=0, face=(1, 1), abs='paint2')


def joints(P):
    return dict(root=(0, 0, 0), pelvis=(0, 0, P['pel']), spine=(0, 0, P['waist']), head=(0, 0, P['neck']), armU_L=(P['sx'], 0, P['sz']), armF_L=(P['sx'] + .03, 0, P['el']), hand_L=(P['sx'] + .03, 0, P['wr']),
                legT_L=(P['hx'], 0, P['hip']), legS_L=(P['hx'], 0, P['knee']), foot_L=(P['hx'], 0, P['ank']))


def body(s=1.0, wide=1.0, P=None, helmet=None, paint=None):
    """returns frame parts in robot space. P overrides BASE"""
    P = {**BASE, **(P or {})}; J = joints(P); out = []; m = dict(plate='paint', plate2='paint2', suit='dark', **(paint or {}))
    m = {**dict(plate='paint', plate2='paint2', suit='dark'), **(paint or {})}
    def part(name, bone, t, **k): p = Part(name, bone, 'r', t, **k); j = J[bone]; p.xf = M.Scale(s, 4) @ M.Translation((j[0] * wide, j[1], j[2])); out.append(p); return p
    W, C, H, D = P['W'], P['C'], P['H'], P['depth']
    # ------------ pelvis
    p = part('pelvis', 'pelvis', (.1, .7)); dz = P['waist'] - P['pel']
    S = [(0, .01, dz + .04, W * .92, .125 * D), (0, .01, dz * .5, W * 1.08, .145 * D), (0, .02, 0, H * .95, .17 * D), (0, .02, -.12, H * .92, .165 * D), (0, .01, -.24, H * .50, .12 * D), (0, 0, -.33, .07, .06)]; p.tube(S, m['suit'], 20)
    p.leaf(S, dz * .7, -.31, 0, 52, .02, .025, m['plate2'], tip=(.9, .22)).leaf(S, -.02, -.27, 0, 15, .045, .02, 'accent', tip=(.8, .3), nv=4)
    for k in (-1, 1): p.leaf(S, dz * .3, -.20, k * 92, 34, .028, .026, m['plate'], tip=(.4, .5)); p.cyl((k * H * .55, 0, P['hip'] - P['pel']), (k * (P['hx'] - .06), 0, P['hip'] - P['pel']), .085, 'steel')
    p.leaf(S, dz * .5, -.22, 180, 46, .022, .024, m['plate2'], tip=(.8, .4))
    # ------------ torso
    p = part('abdomen', 'spine', (.1, .7)); A = [(0, .01, -.03, W * .92, .125 * D), (0, .01, .12, W * .98, .135 * D), (0, .0, .27, W * 1.20, .155 * D), (0, 0, .42, C * .74, .19 * D)]; p.tube(A, m['suit'], 20)
    for i, z in enumerate((.02, .135, .25)):
        for k in (-1, 1): p.leaf(A, z, z + .10, k * 24, 21, .012, .018, m['abs'] if 'abs' in m else P['abs'], nu=4, nv=4, tip=(.85, .85), bev=.004)
        for k in (-1, 1): p.leaf(A, z + .01, z + .09, k * 82, 26, .006, .014, 'steel', nu=3, nv=4, tip=(.8, .8), bev=.003)
    for z in (-.0, .08, .16, .24, .32): p.box((.07, .07, .055), (0, .145 * D, z), mat='steel', bev=.012)
    sh = P['sz'] - P['waist']; p = part('chest', 'spine', (.1, .7))
    R = [(0, 0, .38, C * .70, .185 * D), (0, -.01, .54, C * .92, .225 * D), (0, -.01, .74, C, .245 * D), (0, .01, sh - .06, C * .98, .225 * D), (0, .02, sh + .10, C * .66, .17 * D), (0, .02, sh + .17, C * .28, .11 * D)]; p.tube(R, m['suit'], 24, sub=3); p.secs = R
    for k in (-1, 1):
        p.cyl((k * C * .80, 0, sh), (k * (P['sx'] - .10), 0, sh), .095, m['suit']).cyl((k * (C * .80 + .05), 0, sh), (k * (C * .80 + .10), 0, sh), .12, 'steel')
        p.leaf(R, sh + .16, sh - .10, k * 140, 34, .02, .03, m['plate'], tip=(.5, .4)); p.leaf(R, .42, .60, k * 62, 30, .014, .02, 'steel', nu=4, tip=(.7, .9), bev=.004); p.leaf(R, .44, .86, k * 118, 26, .016, .024, m['plate2'], tip=(.5, .6))
        p.hose([(k * .05, -.13, .36), (k * .13, -.21, .46), (k * .24, -.20 * D, .60)], .014).cyl((k * .05, -.02, sh + .13), (k * .035, .0, P['neck'] - P['waist'] + .06), .022, 'steel', seg=8)
    p.cyl((0, .015, sh + .08), (0, .015, P['neck'] - P['waist'] + .17), .064, m['suit']); [p.cyl((0, .015, z), (0, .015, z + .018), .068, 'steel') for z in (sh + .19, sh + .235, sh + .28, sh + .325)]
    for z in (.46, .56, .66, .76, .86): p.box((.09, .06, .06), (0, .235 * D, z), mat='steel', bev=.012)
    q = part('core', 'spine', (.1, .7), core=1); F = M.Translation((0, -.235 * D, .70)) @ rot(90); k = P.get('coreS', 1)
    q.prism([(a * .115 * k, b * .115 * k) for a, b in HEX], .05, F, 'steel', .012, inset=.86).prism([(a * .078 * k, b * .078 * k) for a, b in HEX], .02, F @ M.Translation((0, 0, .045)), 'core', .006, bmat='core')
    # ------------ head
    from frame import classic_head
    p = part('head', 'head', (.05, .55), tag='head'); hw = P.get('headw', 1.0); p.xf = p.xf @ M.Diagonal((hw, hw, 1, 1)) @ M.Scale(P.get('hs', 1.18), 4); classic_head(p, helmet or 'none')
    # ------------ arms
    L = []; g = P['arm']; La = P['sz'] - P['el']; Lf = P['el'] - P['wr']
    p = part('armU_L', 'armU_L', (.15, .85)); L.append(p); U = [(0, 0, .09, .07 * g, .08 * g), (0, 0, .02, .125 * g, .135 * g), (.012, 0, -.18 * La, .13 * g, .145 * g), (.012, 0, -.45 * La, .095 * g, .112 * g), (0, 0, -.72 * La, .078 * g, .092 * g), (0, 0, -.94 * La, .072 * g, .080 * g)]
    p.tube(U, m['suit'], 16).leaf(U, -.24 * La, -.80 * La, 0, 58, .012, .02, m['plate2'], tip=(.6, .4)).leaf(U, -.20 * La, -.74 * La, 90, 40, .014, .022, m['plate'], tip=(.5, .4)); p.cyl((-.085 * g, 0, -La), (.09 * g, 0, -La), .072 * g, 'steel', bev=.012).cyl((.085 * g, 0, -La), (.10 * g, 0, -La), .04 * g, 'accent'); p.hose([(-.05 * g, .10 * g, -.2 * La), (-.07 * g, .12 * g, -.55 * La), (-.03 * g, .08 * g, -.9 * La)], .012)
    g = P['fore']; p = part('armF_L', 'armF_L', (.2, .9)); L.append(p); F_ = [(0, 0, -.06, .062 * g, .072 * g), (0, 0, -.18 * Lf, .096 * g, .115 * g), (0, .0, -.42 * Lf, .104 * g, .125 * g), (0, 0, -.72 * Lf, .080 * g, .096 * g), (0, 0, -.96 * Lf, .060 * g, .068 * g)]; p.tube(F_, m['suit'], 16)
    p.leaf(F_, -.10 * Lf, -.90 * Lf, 0, 62, .014, .024, m['plate'], tip=(.45, .5)).leaf(F_, -.16 * Lf, -.80 * Lf, 180, 50, .012, .02, m['plate2'], tip=(.5, .4)).cyl((0, 0, -.90 * Lf), (0, 0, -.985 * Lf), .070 * g, 'steel'); p.hose([(.02, .11 * g, -.12 * Lf), (.03, .14 * g, -.45 * Lf), (.01, .08 * g, -.88 * Lf)], .012, 'copper')
    g = P['hand']; p = part('hand_L', 'hand_L', (.2, .85)); L.append(p); hx = p.xf; p.xf = hx @ M.Scale(g, 4)
    p.tube([(0, 0, .01, .042, .055), (.004, 0, -.07, .048, .088), (.004, 0, -.17, .042, .092), (0, 0, -.205, .030, .085)], m['suit'], 14, 3).leaf([(0, 0, .01, .042, .055), (.004, 0, -.07, .048, .088), (.004, 0, -.17, .042, .092)], -.02, -.16, 90, 50, .006, .014, m['plate'], nu=5, nv=5, tip=(.6, .8), bev=.004)
    for i in range(4):
        y = -.066 + i * .044; l = (.115, .13, .125, .10)[i]
        p.tube([(.002, y, -.195, .021, .020), (-.004, y, -.195 - l * .55, .0195, .0185), (-.012, y, -.195 - l, .018, .017)], 'steel', 8, sub=1).tube([(-.012, y, -.195 - l, .018, .017), (-.034, y * .97, -.195 - l * 1.5, .016, .0155), (-.062, y * .94, -.195 - l * 1.86, .009, .010)], m['suit'], 8, sub=1)
    p.tube([(-.01, -.085, -.07, .022, .024), (-.03, -.118, -.14, .020, .021), (-.052, -.128, -.215, .017, .018), (-.07, -.120, -.27, .009, .010)], 'steel', 8, sub=1); p.xf = hx
    # ------------ legs
    g = P['thigh']; Lt = P['hip'] - P['knee']; Ls = P['knee'] - P['ank']; p = part('legT_L', 'legT_L', (.1, .8)); L.append(p)
    T_ = [(0, .0, .10, .08 * g, .10 * g), (0, 0, .0, .145 * g, .16 * g), (.01, -.012, -.16 * Lt, .165 * g, .185 * g), (.01, -.022, -.40 * Lt, .150 * g, .176 * g), (0, -.018, -.68 * Lt, .115 * g, .135 * g), (0, 0, -.92 * Lt, .092 * g, .104 * g)]; p.tube(T_, m['suit'], 18)
    p.leaf(T_, -.10 * Lt, -.84 * Lt, 0, 60, .016, .026, m['plate'], tip=(.55, .35)).leaf(T_, -.06 * Lt, -.66 * Lt, 92, 32, .018, .024, m['plate2'], tip=(.5, .3)).leaf(T_, -.20 * Lt, -.72 * Lt, 180, 44, .012, .022, m['plate2'], tip=(.4, .4))
    g = P['calf']; fl = P['flare']; p = part('legS_L', 'legS_L', (.12, .85)); L.append(p); K = [(0, 0, .03, .078 * g, .085 * g), (0, .008, -.10 * Ls, .102 * g, .115 * g), (.006, .035, -.30 * Ls, .122 * g, .155 * g), (.004, .022, -.55 * Ls, .104 * g + fl * .4, .128 * g + fl * .4), (0, .0, -.82 * Ls, .076 * g + fl, .090 * g + fl), (0, 0, -.97 * Ls, .066 * g + fl * .9, .074 * g + fl * .9)]; p.tube(K, m['suit'], 18)
    p.cyl((-.105 * g, 0, 0), (.105 * g, 0, 0), .086 * g, 'steel', seg=20, bev=.014).cyl((.10 * g, 0, 0), (.12 * g, 0, 0), .05 * g, 'accent').cyl((-.12 * g, 0, 0), (-.10 * g, 0, 0), .05 * g, 'accent')
    kn = [(0, -.02, .15, .05 * g, .06 * g), (0, -.03, .03, .088 * g, .095 * g), (0, -.02, -.12, .06 * g, .085 * g)]; p.leaf(kn, .14, -.11, 0, 74, .022, .028, m['plate2'], nu=8, tip=(.35, .35)); p.leaf(K, -.10 * Ls, -.92 * Ls, 0, 64, .016, .026, m['plate'], tip=(.35, .75)).leaf(K, -.10 * Ls, -.74 * Ls, 128, 34, .016, .024, m['plate2'], tip=(.5, .3)).leaf(K, -.10 * Ls, -.74 * Ls, -128, 34, .016, .024, m['plate2'], tip=(.5, .3))
    p.piston((0, .10 * g, -.60 * Ls), (0, .10, -.98 * Ls), .022)
    g = P['foot']; p = part('foot_L', 'foot_L', (.15, .9)); L.append(p); h = P['heel']; p.cyl((-.08 * g, 0, 0), (.08 * g, 0, 0), .07 * g, 'steel'); Q_ = rot(90)
    if h: ft = [(0, -.05, -.10, .044 * g, .058 * g), (0, -.09, .02, .066 * g, .074 * g), (0, -.18, .17, .080 * g, .076 * g), (0, -.270, .33, .092 * g, .056 * g), (0, -.322, .46, .088 * g, .038 * g), (0, -.338, .56, .048 * g, .022 * g)]; p.tube(ft, m['suit'], 14, 2.8, Q_).leaf(ft, .04, .535, 180, 74, .012, .022, m['plate'], T=Q_, tip=(.5, .7)); p.tube([(0, .10, -.06, .034 * g, .05 * g), (0, .15, -.20, .024 * g, .034 * g), (0, .165, -.36, .017 * g, .026 * g)], 'steel', 10, sub=2)
    else: ft = [(0, -.22, -.24, .06 * g, .09 * g), (0, -.21, -.10, .092 * g, .135 * g), (0, -.20, .06, .105 * g, .150 * g), (0, -.255, .26, .110 * g, .100 * g), (0, -.305, .44, .104 * g, .055 * g), (0, -.33, .60, .066 * g, .028 * g)]; p.tube(ft, m['suit'], 16, 3, Q_).leaf(ft, .02, .57, 180, 80, .012, .026, m['plate'], T=Q_, tip=(.6, .75)); p.leaf(ft, -.20, -.02, 180, 85, .014, .024, m['plate2'], T=Q_, tip=(.7, .8), nu=5)
    return out + [q.mirror() for q in L], J
