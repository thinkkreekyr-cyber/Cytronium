"""RAPTOR: twin-engine stealth fighter, 8.3 m, and the tall 6.7 m aerial mech that unfolds from it. Original design."""
from kit import *
from scout import octa, loft, plate, sym, glow, greeble, joint, hatch, PAR

ROWS = {      # left half: belly centre, lower facet, chine, upper facet, spine
    -3.05: [(0, 1.08), (.31, 1.10), (.48, 1.38), (.24, 1.62), (0, 1.68)],
    -2.10: [(0, 1.00), (.42, 1.02), (.66, 1.38), (.34, 1.71), (0, 1.80)],
    -1.20: [(0, .97), (.54, .99), (.86, 1.39), (.46, 1.75), (0, 1.84)],
    -0.30: [(0, .98), (.72, 1.00), (1.06, 1.40), (.58, 1.77), (0, 1.84)],
    1.00: [(0, 1.00), (.76, 1.02), (1.04, 1.42), (.64, 1.79), (0, 1.82)],
    2.00: [(0, 1.05), (.78, 1.05), (.98, 1.42), (.68, 1.77), (0, 1.75)],
    3.20: [(0, 1.14), (.76, 1.13), (.90, 1.42), (.66, 1.68), (0, 1.64)],
}
B = Loft(ROWS)
CAN = Loft({-3.02: [(.15, 1.64), (.10, 1.67), (0, 1.69)], -2.45: [(.29, 1.70), (.21, 1.89), (0, 1.97)], -1.95: [(.33, 1.76), (.24, 2.01), (0, 2.10)], -1.30: [(.30, 1.80), (.20, 1.97), (0, 2.04)], -.12: [(.20, 1.80), (.10, 1.86), (0, 1.88)]})
UP, FWD, OUT, BACK, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)

J = dict(root=(0, 0, 0), pelvis=(0, 0, 3.52), spine=(0, 0, 3.78), head=(0, -.04, 5.88),
         armU_L=(1.24, .05, 5.38), armF_L=(1.28, .08, 4.32), hand_L=(1.28, .02, 3.14),
         legT_L=(.44, 0, 3.42), legS_L=(.50, -.04, 2.08), foot_L=(.50, -.02, .50))
NOSE_DOWN = lambda x, y, z: M.Translation((x, y, z)) @ rot(90)       # jet nose points at the ground, its back faces forward
ENG = M.Translation((-.10, -1.14, 3.98)) @ rot(-90)                  # engine stands on its nozzle, belly forward

VIEWS = dict(car=(38, 17), carrear=(148, 20))
AIM = dict(car=(5.0, 1.25), carrear=(5.0, 1.25), head=(.85, 6.15), chest=(1.6, 5.1), hand=(1.4, 3.7), foot=(1.5, .9), arm=(1.15, 3.95, -1.85))


from blade import bulk


def frame():
    L, C = [], []
    def l(name, bone, piv=None, **k): p = Part(name, bone, 'r', **k); p.pivot = piv or J[bone]; L.append(p); return p
    def c(name, bone, piv=None, **k): p = Part(name, bone, 'r', **k); p.pivot = piv or J[bone]; C.append(p); return p
    fl = lambda k, pts: pts if k > 0 else [(-x, y) for x, y in pts][::-1]

    # ---------------- head: faceted hood like a stealth nose, two narrow eyes, pointed mask
    H = lambda z: z + 5.88
    p = c('neck', 'spine', (0, .02, 5.62)); p.cyl((0, .06, 5.52), (0, .0, 5.98), .100, 'dark', seg=14)
    for i in range(4): p.ring((0, .055 - i * .012, 5.62 + i * .065), (0, .053 - i * .012, 5.650 + i * .065), .125, .09, 'steel', seg=16)
    for k in (-1, 1): p.piston((k * .19, .12, 5.60), (k * .10, .06, 5.98), .028)
    p = c('head', 'head')
    loft(p, [(H(.10), octa(.18, .22, y=-.02)), (H(.24), octa(.28, .34, y=-.01)), (H(.44), octa(.27, .32, y=.04)), (H(.54), octa(.20, .22, y=.09))], 'dark')
    hood = lambda w, f, bk: [(-w, f + .16), (0, f), (w, f + .16), (w * .92, bk - .05), (0, bk), (-w * .92, bk - .05)]
    loft(p, [(H(.30), hood(.175, .02, .24)), (H(.455), hood(.190, -.235, .27)), (H(.500), hood(.185, -.250, .28)), (H(.640), hood(.125, -.070, .28)), (H(.720), hood(.040, .060, .25))], 'paint', .009)
    p.prism([(-.235, .515), (-.05, .665), (.12, .765), (.34, .700), (.27, .60), (.10, .60)], .026, M.Translation((-.013, 0, H(0))) @ basis(OUT, UP), 'paint2', .005)      # centre keel
    p.box((.30, .06, .10), (0, -.165, H(.405)), mat='black', bev=.006)
    for k in (-1, 1):
        p.prism(fl(k, [(.030, -.004), (.140, .036), (.146, .062), (.030, .022)]), .020, M.Translation((0, -.190, H(.385))) @ basis(FWD, UP), 'core', .003, bmat='core')      # eyes
        loft(p, [(H(.02), [(k * .050, -.215), (k * .072, -.205), (k * .100, -.12), (k * .070, -.12)]), (H(.20), [(k * .115, -.215), (k * .150, -.185), (k * .175, .0), (k * .125, .0)]), (H(.38), [(k * .145, -.165), (k * .180, -.140), (k * .200, .10), (k * .150, .10)]), (H(.47), [(k * .155, -.110), (k * .180, -.095), (k * .196, .10), (k * .155, .10)])], 'paint2', .007)      # cheek blades
        p.box((.040, .15, .15), (k * .205, .08, H(.38)), (0, 0, 0), 'paint', .010, taper=(.6, .7)); glow(p, (k * .226, .08, H(.37)), (k, 0, .05), .08, .08, bars=3)
        p.prism([(-.04, -.05), (.05, .06), (.30, .20), (.27, .13), (.10, -.04)], .020, M.Translation((k * (.205 if k > 0 else .225), .10, H(.42))) @ basis(OUT, UP), 'paint', .004)      # canted ear fin, echoes the tail
    loft(p, [(H(.175), octa(.235, .16, y=-.115, front=.46)), (H(.255), octa(.255, .17, y=-.115, front=.40)), (H(.36), octa(.245, .13, y=-.100, front=.36))], 'steel', .008)
    loft(p, [(H(.0), octa(.075, .10, y=-.165, front=.40)), (H(.075), octa(.165, .16, y=-.135, front=.36)), (H(.165), octa(.225, .16, y=-.112, front=.46))], 'paint2', .008); p.box((.17, .10, .016), (0, -.135, H(.170)), mat='black', bev=.002)

    # ---------------- torso
    p = c('chest_frame', 'spine', (0, 0, 4.60))
    loft(p, [(4.40, octa(.86, .44, y=.06)), (4.75, octa(1.14, .54, y=.05)), (5.42, octa(1.52, .54, y=.06)), (5.60, octa(1.24, .42, y=.08)), (5.66, octa(.56, .34, y=.09))], 'dark', .016); greeble(p, (0, .33, 5.0), BACK, 1.0, .9, 6, k=26, d=.05)
    for k in (-1, 1):
        greeble(p, (k * .60, .05, 4.85), (k, 0, -.3), .4, .5, 8, k=12); p.cyl((k * .65, .05, 5.38), (k * .92, .05, 5.38), .120, 'dark', seg=16)
        for i in range(2): p.ring((k * (.80 + i * .055), .05, 5.38), (k * (.828 + i * .055), .05, 5.38), .145, .10, 'steel', seg=18)
        p.piston((k * .48, .22, 4.55), (k * 1.04, .20, 5.24), .042)
        plate(p, fl(k, [(-.10, .16), (.13, .22), (.22, .04), (.07, -.24), (-.08, -.16)]), .06, (k * .43, -.185, 4.50), (k * .45, -1, -.22), mat='paint2', inset=.86); glow(p, (k * .465, -.262, 4.52), (k * .45, -1, -.22), .13, .15, bars=4)
        plate(p, fl(k, [(.0, .03), (.42, .15), (.52, .02), (.34, -.16), (.02, -.17)]), .065, (k * .17, .02, 5.70), (k * .20, -.25, 1), BACK, 'paint', inset=.88, inner='paint2', k=.6)      # collar
    p = c('waist', 'spine', (0, 0, 3.78)); p.cyl((0, .06, 3.66), (0, .06, 4.50), .15, 'dark', seg=14)
    for i in range(5):
        z = 3.80 + i * .145; w = .66 + i * .030
        loft(p, [(z - .055, octa(w * .92, .40, y=.02)), (z + .015, octa(w, .47, y=.02)), (z + .050, octa(w * .92, .38, y=.03))], 'paint2' if i % 2 else 'dark', .009)
        for k in (-1, 1): plate(p, fl(k, [(.02, -.052), (.02, .038), (.24 + i * .01, .062), (.215 + i * .01, -.018)]), .036, (0, -.205, z), (k * .20, -1, 0), mat='paint' if i % 2 == 0 else 'steel', inset=.88, bev=.006)
    for k in (-1, 1): p.piston((k * .38, .0, 3.72), (k * .50, .0, 4.52), .044); p.piston((k * .30, .24, 3.72), (k * .40, .26, 4.52), .044); p.hose([(k * .26, -.20, 3.72), (k * .43, -.24, 4.05), (k * .40, -.20, 4.45)], .026)
    p = c('pelvis', 'pelvis', (0, 0, 3.52))
    loft(p, [(3.22, octa(.34, .36)), (3.38, octa(.60, .46)), (3.60, octa(.86, .50)), (3.74, octa(.70, .44))], 'dark', .014); p.cyl((-.52, 0, 3.42), (.52, 0, 3.42), .115, 'steel', seg=16)
    plate(p, sym([(.08, .20), (.22, .24), (.25, .08), (.10, -.28), (.02, -.44)]), .10, (0, -.225, 3.50), (0, -1, -.10), mat='paint', inner='paint2', inset=.80, k=.64); p.prism(sym([(.05, .05), (.016, -.085)]), .014, M.Translation((0, -.347, 3.53)) @ basis((0, -1, -.10), UP), 'core', .002, bmat='core')
    for k in (-1, 1): plate(p, fl(k, [(-.16, .10), (.16, .20), (.26, .10), (.10, -.17), (-.08, -.17)]), .07, (k * .43, -.20, 3.68), (k * .6, -1, .15), mat='paint2', inset=.86)

    # ---------------- legs: thick thighs, then the engines
    x = J['legT_L'][0]
    p = l('thigh_frame_L', 'legT_L'); bulk(p, x + .03, 0, 1.22, 1.15); joint(p, (x + .05, 0, 3.42), .235, .27)
    loft(p, [(2.18, octa(.30, .32, x=x + .055, y=-.03)), (2.40, octa(.36, .38, x=x + .045, y=-.025)), (2.90, octa(.40, .44, x=x + .02)), (3.20, octa(.36, .42, x=x)), (3.34, octa(.26, .30, x=x))], 'dark', .014)
    p.piston((x + .10, .21, 3.20), (x + .12, .16, 2.22), .052); p.piston((x - .08, .21, 3.18), (x - .02, .16, 2.22), .046); p.hose([(x - .19, .06, 3.22), (x - .23, .07, 2.8), (x - .11, .08, 2.26)], .030); greeble(p, (x + .03, .22, 2.75), BACK, .24, .6, 11, k=10)
    for z in (2.34, 2.42, 2.50): p.box((.375, .405, .024), (x + .045, -.028, z), mat='steel', bev=.005)
    p = l('thigh_armor_L', 'legT_L', (x, -.16, 3.26)); bulk(p, x + .02, 0, 1.24, 1.14)
    fac = lambda z, w, d, dx=0: (z, [(x + dx - w, -.06), (x + dx - w * .80, -d * .72), (x + dx + .01, -d), (x + dx + w * .86, -d * .66), (x + dx + w, -.03), (x + dx, .02)])
    loft(p, [fac(2.52, .12, .28, .05), fac(2.80, .225, .335, .03), fac(3.12, .235, .33, .01), fac(3.30, .13, .27, .02)], 'paint', .011); plate(p, [(-.06, .20), (.06, .25), (.085, .02), (.0, -.27), (-.07, -.05)], .03, (x + .13, -.265, 2.92), (.42, -1, .02), mat='paint2', inset=.84); glow(p, (x - .125, -.275, 2.92), (-.42, -1, .02), .055, .26, bars=6)
    x, y = J['legS_L'][0], J['legS_L'][1]
    p = l('knee_L', 'legS_L'); joint(p, (x, y, 2.08), .19, .42)
    k6 = lambda z, w, d: (z, [(x - w, y - .12), (x, y - d), (x + w, y - .12), (x + w * .6, y - .04), (x - w * .6, y - .04)]); loft(p, [k6(1.86, .13, .27), k6(2.10, .20, .34), k6(2.30, .13, .31), k6(2.48, .02, .24)], 'paint2', .010)
    p = l('shin_frame_L', 'legS_L'); loft(p, [(.62, octa(.20, .18, x=x, y=.06)), (1.10, octa(.30, .24, x=x, y=.16)), (1.70, octa(.32, .26, x=x, y=.15)), (1.94, octa(.24, .24, x=x, y=.03))], 'dark', .012)
    for k in (-1, 1): p.piston((x + k * .12, .06, 1.00), (x + k * .09, -.03, .52), .034)

    # ---------------- feet: broad split talons in front, the nozzle fires behind them
    x, y = J['foot_L'][0], J['foot_L'][1]
    p = l('ankle_L', 'foot_L'); joint(p, (x, y, .50), .115, .27); p.cyl((x, y, .50), (x, y - .06, .24), .095, 'dark', seg=12)
    for k in (-1, 1): p.piston((x + k * .115, y - .30, .23), (x + k * .10, y - .08, .60), .030)
    side = lambda pts, w, xx, m, b=.012: p.prism(pts, w, M.Translation((xx - w / 2, 0, 0)) @ basis(OUT, UP), m, b)
    p = l('foot_L', 'foot_L', (x, y, .30)); side([(y - .44, .03), (y + .12, .03), (y + .15, .16), (y + .06, .30), (y - .16, .32), (y - .46, .17)], .29, x, 'dark')
    p = l('toes_L', 'foot_L', (x, y - .40, .13))
    for k in (-1, 1):
        old = p.xf; p.xf = M.Translation((x + k * .085, y - .36, 0)) @ rot(0, 0, k * 5)
        side([(-.58, .0), (.06, .0), (.10, .14), (-.02, .27), (-.24, .21), (-.56, .06)], .145, 0, 'steel'); side([(-.52, .07), (.03, .13), (.12, .26), (.0, .335), (-.24, .275), (-.51, .12)], .120, 0, 'paint', .018); p.xf = old
    for k in (-1, 1): old = p.xf; p.xf = M.Translation((x + k * .185, y - .18, 0)) @ rot(0, 0, k * 26); side([(-.34, .0), (.10, .0), (.15, .14), (-.04, .21), (-.31, .04)], .062, 0, 'paint2', .008); p.xf = old
    p = l('instep_L', 'foot_L', (x, y - .12, .36)); loft(p, [(0, octa(.32, .36, c=.4)), (.07, octa(.20, .22, c=.4, y=.04))], 'paint', .012, M.Translation((x, y - .27, .30)) @ rot(30)); glow(p, (x, y - .325, .360), (0, -.55, 1), .13, .08, BACK, bars=3)
    p = l('heel_L', 'foot_L', (x, y + .12, .16))
    for k in (-1, 1): old = p.xf; p.xf = M.Translation((x + k * .13, y + .08, 0)) @ rot(0, 0, k * -24); side([(-.04, .06), (.02, .24), (.16, .20), (.36, .0), (.25, .0), (.12, .06)], .070, 0, 'steel', .008); p.xf = old

    # ---------------- arms
    x, y = J['armU_L'][0], J['armU_L'][1]
    p = l('shoulder_L', 'armU_L'); joint(p, (x, y, 5.38), .225, .30, (0, 1, 0)); p.cyl((x - .36, y, 5.38), (x + .16, y, 5.38), .125, 'steel', seg=16).cyl((x - .18, y, 5.38), (x + .16, y, 5.38), .155, 'dark', seg=16)
    p = l('upper_arm_L', 'armU_L'); loft(p, [(4.44, octa(.26, .29, x=x + .035, y=y + .01)), (4.60, octa(.32, .34, x=x + .03, y=y)), (5.08, octa(.33, .35, x=x + .01, y=y)), (5.26, octa(.25, .27, x=x, y=y))], 'dark', .012)
    p.piston((x + .02, y + .20, 5.20), (x + .03, y + .16, 4.44), .044); p.hose([(x + .07, y - .19, 5.16), (x + .11, y - .23, 4.8), (x + .05, y - .16, 4.46)], .027)
    for i in range(3): p.box((.345, .365, .022), (x + .03, y, 4.58 + i * .07), mat='steel', bev=.004)
    x, y = J['armF_L'][0], J['armF_L'][1]
    p = l('elbow_L', 'armF_L'); joint(p, (x, y, 4.32), .165, .33)
    p = l('forearm_frame_L', 'armF_L'); loft(p, [(3.22, octa(.22, .24, x=x - .02, y=y - .04)), (3.42, octa(.27, .32, x=x - .03, y=y - .02)), (3.95, octa(.29, .40, x=x - .04, y=y)), (4.16, octa(.27, .34, x=x - .02, y=y)), (4.26, octa(.18, .22, x=x, y=y))], 'dark', .012); greeble(p, (x - .185, y, 3.8), (-1, 0, -.08), .24, .5, 21, k=9)
    p = l('forearm_armor_L', 'armF_L', (x, y, 4.2)); f6 = lambda z, w, d: (z, [(x - .03 - w, y - .06), (x - .03 - w * .7, y - d * .8), (x - .03, y - d), (x - .03 + w * .8, y - d * .72), (x - .03 + w, y - .05), (x - .03, y - .02)])
    loft(p, [f6(3.30, .085, .20), f6(3.90, .165, .305), f6(4.20, .110, .25)], 'paint', .010); glow(p, (x - .125, y - .245, 3.80), (-.45, -1, -.10), .05, .30, bars=7)
    p = l('rockets_L', 'armF_L', (x + .12, y, 4.05))      # hidden under the forearm hatch: triple rocket rail with a pulse barrel
    X = x + .045; p.box((.10, .30, .50), (X, y, 3.86), mat='dark', bev=.012).box((.055, .06, .46), (X + .055, y, 3.88), mat='core', bev=.005, bmat='core')
    for yy, zz in ((-.100, 0), (.100, 0), (0, -.07)):
        p.cyl((X + .035, y + yy, 4.05 + zz), (X + .035, y + yy, 3.52 + zz), .048, 'steel', seg=16); p.cyl((X + .035, y + yy, 3.56 + zz), (X + .035, y + yy, 3.40 + zz), .038, 'worn', r2=.008, seg=16); p.ring((X + .035, y + yy, 3.62 + zz), (X + .035, y + yy, 3.585 + zz), .056, .03, 'core', seg=16, bev=.002)
        for a in range(3): p.box((.012, .035, .10), (X + .035 + .046 * math.cos(2.1 * a), y + yy + .040 * math.sin(2.1 * a), 3.98 + zz), (0, 0, math.degrees(2.1 * a) + 90), 'paint2', .002)
    p.robDep = M.Translation((.40, 0, -.12))
    x, y = J['hand_L'][0], J['hand_L'][1]
    p = l('wrist_L', 'hand_L'); p.cyl((x - .02, y, 3.28), (x - .01, y, 3.08), .095, 'steel', seg=14).ring((x - .015, y, 3.20), (x - .015, y, 3.165), .125, .08, 'dark', seg=16)
    p = l('hand_L', 'hand_L'); loft(p, [(2.80, octa(.13, .27, x=x, y=y)), (2.90, octa(.16, .32, x=x, y=y)), (3.06, octa(.135, .25, x=x, y=y)), (3.10, octa(.09, .17, x=x, y=y))], 'dark', .011); plate(p, [(-.12, .11), (.12, .12), (.14, -.09), (-.14, -.09)], .036, (x + .072, y, 2.95), OUT, mat='paint', inset=.84)
    p = l('fingers_L', 'hand_L', (x, y, 2.82))
    def finger(o, a, ls, w, yaw=0, first=0):
        old = p.xf; q = M.Translation(o) @ rot(0, 0, yaw) @ rot(0, first, 0)
        for i, k in enumerate(ls):
            q = q @ rot(0, a, 0); p.xf = q; p.cyl((0, -w * .55, 0), (0, w * .55, 0), w * .56, 'steel', seg=10, bev=.003); t = (.45, .55) if i == 2 else (1, 1); p.box((w * .95, w * .86, k * .9), (0, 0, -k * .5), (180, 0, 0), ['dark', 'paint2', 'steel'][i], .007, taper=t); q = q @ M.Translation((0, 0, -k))
        p.xf = old
    for i in range(4): finger((x + .006, y - .122 + i * .081, 2.80), 14, ([.15, .12, .13], [.165, .13, .14], [.155, .125, .13], [.13, .10, .11])[i], .060)
    finger((x - .045, y - .155, 2.98), 13, [.14, .115, .11], .064, yaw=-62, first=20)
    return L, C


def panels():
    L, C = [], []
    def v(name, bone, piv, side=True, **k): p = Part(name, bone, 'v', **k); p.pivot = piv; (L if side else C).append(p); return p
    K = dict(th=.035, angle=14, bev=.009, gap=.006, cz=1.40); FX = rot(90)
    def saw(p, y, x0, x1, z, n=4, d=.05, m='paint2'):      # stealth saw-tooth seam
        for i in range(n): a = x0 + (x1 - x0) * i / n; w = (x1 - x0) / n; p.prism([(a, y), (a + w / 2, y - d), (a + w, y)], .010, M.Translation((0, 0, z)), m, .002)

    # canopy and spine: straight down the middle of the torso
    TC = NOSE_DOWN(0, 1.47, 7.06)
    p = v('canopy', 'spine', (0, -1.30, 1.95), False); p.patch(CAN, -2.98, -1.32, .02, 2.0, 12, 4, .025, gap=0, mat='glass', bev=.003, both=True, angle=60); p.T = TC
    p = v('canopy_frame', 'spine', (0, -1.30, 1.82), False)
    big = lambda k: (lambda u, w: (lambda q: V((q.x * k, u, 1.70 + (q.z - 1.70) * k)))(CAN(u, w)))
    for a, b in ((-3.04, -2.93), (-2.30, -2.24), (-1.74, -1.68), (-1.38, -1.28)): p.patch(big(1.035), a, b, 0, 2.0, 1, 4, .03, gap=0, mat='paint2', bev=.004, both=True, angle=60)
    for k in (-1, 1): p.hose([(k * .165, -2.98, 1.655), (k * .30, -2.45, 1.70), (k * .345, -1.95, 1.755), (k * .31, -1.32, 1.80)], .022, 'paint2', seg=6)
    p.box((.40, 1.55, .20), (0, -2.12, 1.66), mat='black', bev=.02).box((.13, .10, .16), (0, -1.75, 1.82), mat='steel', bev=.02).box((.16, .05, .05), (0, -2.52, 1.77), (20, 0, 0), 'core', .004, bmat='core'); p.T = TC
    p = v('spine_fairing', 'spine', (0, -.7, 1.8), False); p.patch(CAN, -1.27, -.14, 0, 2.0, 5, 4, gap=0, mat='paint', bev=.007, both=True, th=.03, angle=40); p.to((0, .30, 5.80), UP, FWD, (0, .75, 1), (0, -1, .75))

    p = v('nose', 'spine', (0, -3.06, 1.4), False)
    sec = lambda y, w, zc, h: (y, [(0, zc - h), (w * .66, zc - h * .92), (w, zc), (w * .5, zc + h * .82), (0, zc + h), (-w * .5, zc + h * .82), (-w, zc), (-w * .66, zc - h * .92)])
    loft(p, [(0, [(x, z) for x, z in sec(0, .475, 1.38, .295)[1]]), (.75, [(x, z) for x, z in sec(0, .30, 1.36, .19)[1]]), (1.45, [(x, z) for x, z in sec(0, .075, 1.33, .05)[1]]), (1.62, [(x, z) for x, z in sec(0, .008, 1.325, .006)[1]])], 'paint', .009, M.Translation((0, -3.065, 0)) @ FX)
    loft(p, [(0, [(x, z) for x, z in sec(0, .310, 1.36, .196)[1]]), (.045, [(x, z) for x, z in sec(0, .300, 1.359, .190)[1]])], 'paint2', .003, M.Translation((0, -3.795, 0)) @ FX); p.box((.16, .13, .06), (0, -3.42, 1.10), mat='black', bev=.01).cyl((0, -3.42, 1.09), (0, -3.42, 1.055), .045, 'lamp', seg=12, bmat='lamp')
    p.to((0, .50, 4.62), UP, FWD, BACK, DN)

    # fuselage sides become the forearms: the chine is the seam that parts over the rockets
    TA = NOSE_DOWN(1.00, 1.45, 6.22); lv = []
    for n, a, b in (('lower', .86, 1.985), ('upper', 2.015, 3.22)):
        p = v(f'fuselage_side_{n}_L', 'armF_L', (.4, -2.4, 1.4)); p.patch(B, -3.03, -1.93, a, b, 5, 4, **K); p.T = TA.copy(); lv.append(p)
        if n == 'upper': p.box((.012, .55, .030), (.455, -2.42, 1.570), (0, 43, -10), 'core', .002, bmat='core')
        else: saw(p, -2.2, .12, .40, 1.0, 3)
    hatch(lv[1], lv[0], 100)
    p = v('fuselage_mid_L', 'armU_L', (.7, -1.55, 1.4)); p.patch(B, -1.90, -1.245, .86, 3.22, 3, 8, **K); p.box((.014, .30, .12), (.70, -1.56, 1.60), (0, 42, -8), 'paint2', .004); p.T = NOSE_DOWN(.74, 1.46, 6.45)

    # intakes: the chest
    p = v('intake_L', 'spine', (.6, -1.2, 1.5)); p.patch(B, -1.225, -.135, 1.90, 3.80, 6, 8, **K)
    M0 = M.Translation((0, -1.205, 0)) @ FX; p.prism([(.54, 1.44), (.845, 1.42), (.80, 1.475), (.50, 1.70), (.36, 1.715)], .035, M0, 'black', .004); [p.prism([(.52 + i * .02, 1.50 + i * .05), (.76 - i * .07, 1.485 + i * .05), (.75 - i * .07, 1.50 + i * .05), (.52 + i * .02, 1.515 + i * .05)], .045, M0, 'core', .001, bmat='core') for i in range(4)]
    p.prism([(.62, -1.10), (.86, -.60), (.84, -.30), (.62, -.40)], .014, M.Translation((-.005, 0, 2.115)) @ rot(0, 37.5), 'paint2', .004) if False else None
    for i in range(4): q = B(-.95 + i * .13, 2.55); p.box((.15, .045, .014), (q.x, q.y, q.z + .004), (0, 38, 0), 'paint2', .003)
    p.box((.012, .55, .024), tuple(B(-.62, 2.98) + V((0, 0, .008))), (0, 20, -3), 'core', .002, bmat='core'); p.T = NOSE_DOWN(0, 1.36, 5.90)

    # belly, bay doors, back decks
    p = v('belly_front_L', 'spine', (.35, -1.2, .97)); p.patch(B, -3.03, -1.40, .03, .84, 6, 2, **K); saw(p, -1.60, .06, .46, .972); p.to((.24, .40, 4.95), DN, FWD, BACK, DN)
    p = v('bay_door_L', 'legT_L', (.75, .4, 1.0)); p.patch(B, -.70, .72, .03, 1.02, 5, 3, **K); p.prism([(.10, -.55), (.58, -.55), (.66, -.40), (.66, .45), (.58, .58), (.10, .58)], .012, M.Translation((0, 0, .978)), 'paint2', .003); saw(p, -.58, .10, .60, .968); p.to((.800, .0, 2.92), DN, FWD, (1, -.10, .05), (-.05, .04, 1))
    p = v('belly_mid_L', 'spine', (.35, -1.0, .97)); p.patch(B, -1.38, -.72, .03, .98, 3, 3, **K); p.to((.28, .36, 4.12), DN, FWD, (.25, 1, 0), DN)
    p = v('belly_rear_L', 'pelvis', (.4, .75, 1.0)); p.patch(B, .74, 1.72, .03, 1.02, 4, 3, **K); saw(p, .92, .10, .64, 1.000); p.to((.30, .31, 3.22), DN, FWD, (.30, 1, 0), DN)
    p = v('deck_front_L', 'spine', (.5, -.1, 1.8)); p.patch(B, -.115, .80, 2.02, 4.985, 4, 8, **K); p.prism([(.10, .10), (.44, .16), (.44, .58), (.10, .66)], .014, M.Translation((0, 0, 1.835)) @ rot(0, 2), 'paint2', .003); p.to((.50, .40, 5.16), UP, FWD, (.10, 1, .05), (0, -.05, 1))
    p = v('deck_rear_L', 'spine', (.5, .85, 1.8)); p.patch(B, .82, 1.72, 2.02, 4.985, 4, 8, **K)
    for i in range(5): p.box((.32, .055, .014), (.34, 1.0 + i * .13, 1.812 - i * .006), (14, 3, 0), 'paint2', .003).box((.28, .016, .012), (.34, 1.05 + i * .13, 1.804 - i * .006), (0, 3, 0), 'core', .001, bmat='core')
    p.to((.50, .50, 4.22), UP, FWD, (.06, 1, 0), (0, 0, 1))
    p = v('tail_boom', 'pelvis', (0, 1.75, 1.7), False); p.patch(B, 1.74, 3.20, 3.66, 5 - .001, 5, 3, gap=0, both=True, mat='paint2', bev=.006, th=.03, angle=30); p.box((.40, 1.42, .45), (0, 2.46, 1.42), mat='dark', bev=.02); p.prism([(-.18, 3.18), (.18, 3.18), (.05, 3.55), (-.05, 3.55)], .20, M.Translation((0, 0, 1.34)), 'paint2', .010); p.to((0, .24, 3.62), UP, FWD, BACK, UP)

    # engines: the whole lower leg, nozzle at the heel
    p = v('engine_lower_L', 'legS_L', (.6, 1.8, 1.4)); p.patch(B, 1.74, 3.14, .30, 1.985, 6, 6, **K)
    p.prism([(.34, 1.95), (.64, 2.02), (.68, 2.75), (.52, 3.02), (.34, 2.90)], .018, M.Translation((0, 0, 1.040)) @ rot(4.3), 'paint2', .005) if False else None
    for i in range(6): p.box((.030, .10, .015), (.90 - i * .001, 2.08 + i * .15, 1.268 + i * .008), (0, -52, -4), 'core', .002, bmat='core')
    p.prism([(.36, 1.84), (.70, 1.90), (.72, 2.70), (.56, 2.98), (.40, 2.98)], .020, M.Translation((0, 0, .888)) @ rot(3.8), 'paint2', .005).box((.030, .95, .014), (.55, 2.36, 1.040), (3.8, 0, 0), 'accent', .003); saw(p, 3.10, .30, .74, 1.115, 4, .06); p.T = ENG
    p = v('engine_upper_L', 'legS_L', (.6, 1.8, 1.4)); p.patch(B, 1.74, 3.14, 2.015, 3.64, 6, 6, **K); p.vent((.47, 2.10, 1.775), .26, .34, rot(-2, 3), n=5, d=.035, mat='core', slat='dark'); p.box((.012, .80, .024), tuple(B(2.5, 2.10) + V((.006, 0, .004))), (0, 0, 4), 'core', .002, bmat='core'); saw(p, 3.10, .30, .64, 1.675, 3, .06); p.T = ENG
    p = v('engine_wall_L', 'legS_L', (.26, 1.8, 1.4)); p.box((.05, 1.36, .56), (.265, 2.44, 1.40), mat='dark', bev=.012); greeble(p, (.24, 2.44, 1.40), (-1, 0, 0), .42, 1.1, 31, u=BACK, k=16, d=.02); p.T = ENG
    p = v('thruster_L', 'legS_L', (.60, 3.15, 1.40))
    ring = lambda w, h, t=0: [(-w, -h * .55), (-w * .62, -h), (w * .62, -h), (w, -h * .55), (w, h * .55), (w * .62, h), (-w * .62, h), (-w, h * .55)]
    TN = M.Translation((.60, 3.10, 1.405)) @ rot(-90); loft(p, [(0, ring(.30, .255)), (.16, ring(.29, .245)), (.16, ring(.245, .20)), (.02, ring(.235, .19))], 'dark', .006, TN)
    loft(p, [(.045, ring(.306, .261)), (.085, ring(.306, .261))], 'core', 0, TN, 'core')
    for i in range(8):      # petals
        a, b = ring(.285, .24)[i], ring(.285, .24)[(i + 1) % 8]; c1, c2 = ring(.225, .185)[i], ring(.225, .185)[(i + 1) % 8]; m = lambda q, r, t: (q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t); s = .94
        o = [(0, [m(a, b, .04), m(a, b, .96), tuple(k * s for k in m(a, b, .96)), tuple(k * s for k in m(a, b, .04))]), (.42, [m(c1, c2, .08), m(c1, c2, .92), tuple(k * .92 for k in m(c1, c2, .92)), tuple(k * .92 for k in m(c1, c2, .08))])]; loft(p, o, 'steel' if i % 2 else 'dark', .005, TN @ M.Translation((0, 0, .14)))
    loft(p, [(.20, ring(.215, .175)), (.215, ring(.215, .175))], 'hot', 0, TN, 'hot')
    for t, w in ((.26, .80), (.31, .52)): loft(p, [(t, ring(.235 * w, .195 * w)), (t + .02, ring(.235 * w, .195 * w)), (t + .02, ring(.18 * w, .145 * w)), (t, ring(.18 * w, .145 * w))], 'dark', .002, TN)
    p.T = ENG

    # wings: inner panel stands behind the shoulder, outer panel folds flat over it
    def wing(p, pts, z=1.42, t=.075, m='paint'): c = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)); [p.prism(pts, t * .5 * sg, M.Translation((0, 0, z)), m, .006, inset=.90, c=c) for sg in (1, -1)]
    IN = [(1.00, -.95), (2.02, .52), (2.02, 2.66), (1.60, 2.80), (1.02, 2.62)]; OU = [(2.04, .55), (3.28, 2.33), (3.28, 2.62), (2.66, 2.84), (2.04, 2.665)]
    p = v('wing_inner_L', 'spine', (1.0, 1.0, 1.42)); wing(p, IN); p.prism([(1.14, -.36), (1.90, .74), (1.90, 2.00), (1.14, 1.70)], .010, M.Translation((0, 0, 1.452)), 'paint2', .003); p.prism([(1.10, 2.28), (1.94, 2.36), (1.94, 2.60), (1.60, 2.71), (1.10, 2.55)], .012, M.Translation((0, 0, 1.448)), 'paint2', .003); p.prism([(1.00, -.95), (2.02, .52), (2.02, .57), (1.00, -.88)], .080, M.Translation((0, 0, 1.38)), 'accent', .006); p.cyl((2.02, .75, 1.42), (2.02, 2.5, 1.42), .045, 'dark', seg=10)
    p.box((.50, .020, .012), (1.52, 1.86, 1.462), (0, 0, 21), 'core', .002, bmat='core'); TW = M.Translation((.66, .70, 5.36)) @ rot(-4, 19, 0) @ rot(-90) @ M.Translation((-1.02, -.85, -1.42)); p.T = TW
    p = v('wing_outer_L', 'spine', (2.03, 1.6, 1.42)); wing(p, OU); p.prism([(2.16, .92), (3.10, 2.28), (3.10, 2.40), (2.16, 2.20)], .010, M.Translation((0, 0, 1.452)), 'paint2', .003); p.prism([(2.04, .55), (3.28, 2.33), (3.28, 2.39), (2.04, .62)], .080, M.Translation((0, 0, 1.38)), 'accent', .006); p.box((.07, .30, .05), (3.29, 2.47, 1.42), mat='dark', bev=.01).box((.03, .16, .03), (3.325, 2.44, 1.42), mat='core', bev=.004, bmat='core')
    h = V((2.03, 1.6, 1.42)); p.T = TW @ M.Translation(h + V((0, 0, .10))) @ M.Rotation(rad(-171), 4, 'Y') @ M.Translation(-h)

    # canted fins and stabilators
    p = v('tail_fin_L', 'legS_L', (.80, 2.5, 1.70)); q = M.Translation((.80, 0, 1.685)) @ rot(0, 28, 0); fin = [(1.88, 0), (3.02, 0), (3.30, .92), (2.86, 1.05)]
    for sg in (1, -1): p.prism(fin, .034 * sg, q @ basis(OUT, UP), 'paint', .005, inset=.92)
    p.prism([(2.72, .10), (3.00, .10), (3.22, .84), (3.02, .86)], .010, q @ M.Translation((.032, 0, 0)) @ basis(OUT, UP), 'paint2', .002); p.prism([(1.88, 0), (1.95, 0), (2.91, 1.05), (2.86, 1.05)], .07, q @ M.Translation((-.035, 0, 0)) @ basis(OUT, UP), 'accent', .005); p.box((.018, .24, .020), tuple(q @ V((.036, 2.55, .42))), (0, 28, 0), 'core', .002, bmat='core')
    p.to((.985, .26, 1.62), tuple((q.to_3x3() @ V((1, 0, 0)))), BACK, (1, .10, .0), (.05, .28, 1))
    p = v('stabilator_L', 'armU_L', (.95, 3.0, 1.42)); st = [(.93, 2.66), (1.86, 3.42), (1.86, 3.62), (1.42, 3.74), (.93, 3.50)]; wing(p, st, 1.42, .07); p.prism([(1.04, 2.92), (1.74, 3.46), (1.74, 3.56), (1.04, 3.40)], .010, M.Translation((0, 0, 1.450)), 'paint2', .003); p.prism([(.93, 2.66), (1.86, 3.42), (1.86, 3.47), (.93, 2.72)], .074, M.Translation((0, 0, 1.383)), 'accent', .005)
    p.to((1.50, .05, 5.50), UP, FWD, (1, -.10, .75), (.05, -1, -.10))

    # landing gear
    p = v('gear_nose', 'spine', (0, -2.6, 1.05), False); p.cyl((0, -2.60, 1.10), (0, -2.60, .30), .045, 'steel').cyl((0, -2.60, .72), (0, -2.60, .22), .032, 'worn').piston((0, -2.25, 1.05), (0, -2.58, .62), .026); [p.ring((k * .05, -2.60, .20), (k * .135, -2.60, .20), .20, .10, 'rubber', seg=22).cyl((k * .05, -2.60, .20), (k * .13, -2.60, .20), .10, 'steel', seg=14) for k in (-1, 1)]; p.to((0, .22, 4.10), OUT, UP, OUT, DN)
    p = v('gear_main_L', 'legT_L', (.80, 1.0, 1.05)); p.cyl((.80, 1.0, 1.10), (.92, 1.0, .34), .055, 'steel').piston((.80, .60, 1.05), (.90, .98, .62), .030); p.ring((.90, 1.0, .25), (1.06, 1.0, .25), .25, .13, 'rubber', seg=24).cyl((.91, 1.0, .25), (1.05, 1.0, .25), .13, 'steel', seg=16); p.to((.50, .16, 2.74), OUT, UP, OUT, UP)
    return L, C


VEH = dict(pelvis=((0, 1.05, 1.40), 0), spine=((0, 1.28, 1.36), 0), head=((0, -.80, 1.36), 0), armU_L=((.50, -.10, 1.38), 0), armF_L=((.45, .15, 1.36), 0), hand_L=((.50, .85, 1.36), 0),
           legT_L=((.50, .55, 1.40), 0), legS_L=((.55, 1.35, 1.40), 0), foot_L=((.52, 1.75, 1.20), 90))


def bones():
    b = {}
    for n, p in J.items():
        base = n.split('_')[0]; par = PAR.get(base)
        for sd, k in ((('_L', 1), ('_R', -1)) if n.endswith('_L') else (('', 1),)):
            pp = None if not par else par + (sd if par + '_L' in J else ''); vp, r = VEH.get(n, ((0, 0, 0), 0))
            b[base + sd] = (pp, M.Translation((p[0] * k, p[1], p[2])), M.Translation((vp[0] * k, vp[1], vp[2])) @ rot(90) @ rot(r) if par else M.Identity(4))
    return b


def build():
    L, C = frame(); l2, c2 = panels(); L += l2; C += c2
    return C + L + [p.mirror() for p in L], bones()
