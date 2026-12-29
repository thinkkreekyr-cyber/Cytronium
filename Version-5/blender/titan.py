"""TITAN: four-engine heavy airlifter, 14 m, and the 9.4 m juggernaut that unfolds from it. Original design."""
from kit import *
from scout import octa, loft, plate, sym, glow, greeble, joint, hatch, PAR

ROWS = {      # left half: belly centre, lower corner, lower side, upper side, upper corner, roof centre
    -7.00: [(0, 1.32), (.30, 1.34), (.46, 1.58), (.43, 1.95), (.22, 2.14), (0, 2.18)],
    -6.20: [(0, .93), (.62, .96), (1.00, 1.38), (.97, 2.10), (.56, 2.62), (0, 2.72)],
    -5.00: [(0, .77), (.78, .80), (1.29, 1.35), (1.31, 2.45), (.77, 3.27), (0, 3.38)],
    -4.00: [(0, .75), (.80, .78), (1.32, 1.35), (1.35, 2.55), (.80, 3.40), (0, 3.50)],
    2.40: [(0, .75), (.80, .78), (1.32, 1.35), (1.35, 2.55), (.80, 3.40), (0, 3.50)],
    4.00: [(0, 1.32), (.76, 1.35), (1.23, 1.78), (1.26, 2.62), (.76, 3.39), (0, 3.49)],
    5.60: [(0, 2.16), (.52, 2.18), (.84, 2.42), (.86, 2.86), (.54, 3.33), (0, 3.43)],
    7.00: [(0, 2.84), (.16, 2.85), (.26, 2.94), (.26, 3.10), (.17, 3.28), (0, 3.33)],
}
B = Loft(ROWS)
UP, FWD, OUT, BACK, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)
J = dict(root=(0, 0, 0), pelvis=(0, 0, 4.30), spine=(0, 0, 4.62), head=(0, -.12, 7.92),
         armU_L=(2.12, .10, 7.30), armF_L=(2.30, .12, 5.72), hand_L=(2.30, .0, 3.98),
         legT_L=(.92, 0, 4.12), legS_L=(1.02, -.05, 2.48), foot_L=(1.02, .12, .78))
VIEWS = dict(car=(38, 15), carrear=(146, 17))
AIM = dict(front=(6.35, 4.60), iso=(5.70, 4.45), side=(5.70, 4.45), back=(6.35, 4.60), car=(8.3, 2.3), carrear=(8.3, 2.3), head=(1.25, 8.2), chest=(2.3, 6.9), hand=(2.0, 5.0), foot=(2.3, 1.4), arm=(1.85, 4.95, -3.1))
EY, EZ, ER = -1.75, 2.42, .62      # engine pods


def frame():
    L, C = [], []
    def l(name, bone, piv=None, **k): p = Part(name, bone, 'r', **k); p.pivot = piv or J[bone]; L.append(p); return p
    def c(name, bone, piv=None, **k): p = Part(name, bone, 'r', **k); p.pivot = piv or J[bone]; C.append(p); return p
    fl = lambda k, pts: pts if k > 0 else [(-x, y) for x, y in pts][::-1]

    # ---------------- head: small, sunk between the shoulders; welded helmet, twin amber lenses, respirator jaw
    H = lambda z: z + 7.92
    p = c('neck', 'spine', (0, .02, 7.6)); p.cyl((0, .08, 7.45), (0, -.02, 8.06), .23, 'dark', seg=16)
    for i in range(3): p.ring((0, .06 - i * .02, 7.66 + i * .10), (0, .055 - i * .02, 7.715 + i * .10), .29, .2, 'steel', seg=18)
    for k in (-1, 1): p.piston((k * .40, .16, 7.62), (k * .22, .10, 8.06), .055); p.hose([(k * .30, -.16, 7.60), (k * .40, -.22, 7.78), (k * .24, -.20, 8.02)], .040)
    p = c('head', 'head')
    loft(p, [(H(.10), octa(.46, .52)), (H(.34), octa(.60, .66)), (H(.66), octa(.58, .66, y=.03)), (H(.80), octa(.42, .50, y=.05))], 'dark', .016)
    loft(p, [(H(.40), octa(.72, .46, y=.20)), (H(.60), octa(.74, .60, y=.14)), (H(.61), octa(.75, .84, y=.02, front=.80)), (H(.76), octa(.70, .78, y=.04, front=.76)), (H(.90), octa(.46, .52, y=.08, front=.8))], 'paint', .020)
    plate(p, sym([(.12, .10), (.36, .07), (.345, -.055), (.13, -.02)]), .10, (0, -.345, H(.615)), (0, -1, .10), mat='paint2', inset=.90, bolt=[(-.27, .02), (.27, .02), (-.17, .045), (.17, .045)])      # armoured brow
    p.box((.17, .60, .075), (0, .02, H(.905)), (-3, 0, 0), 'paint2', .016).box((.06, .10, .05), (0, -.30, H(.84)), mat='core', bev=.008, bmat='core')
    p.box((.56, .08, .21), (0, -.315, H(.475)), mat='black', bev=.010)
    for k in (-1, 1):
        x = k * .145; p.ring((x, -.345, H(.48)), (x, -.425, H(.48)), .088, .062, 'steel', seg=20).cyl((x, -.34, H(.48)), (x, -.392, H(.48)), .064, 'core', seg=18, bmat='core').cyl((x, -.39, H(.48)), (x, -.402, H(.48)), .026, 'lamp', seg=12, bmat='lamp')
        p.cyl((k * .30, .07, H(.47)), (k * .435, .07, H(.47)), .150, 'steel', seg=20).ring((k * .425, .07, H(.47)), (k * .465, .07, H(.47)), .125, .075, 'dark', seg=18); p.box((.05, .10, .34), (k * .40, .17, H(.74)), (-14, 0, 0), 'paint2', .012)
        loft(p, [(H(.02), [(k * .17, -.40), (k * .25, -.36), (k * .27, -.16), (k * .19, -.16)]), (H(.22), [(k * .24, -.42), (k * .345, -.34), (k * .37, -.02), (k * .26, -.02)]), (H(.42), [(k * .28, -.36), (k * .375, -.28), (k * .39, .06), (k * .29, .06)])], 'paint2', .012)
        p.cyl((k * .115, -.40, H(.17)), (k * .150, -.50, H(.13)), .075, 'steel', seg=16).ring((k * .147, -.49, H(.133)), (k * .156, -.515, H(.123)), .080, .055, 'dark', seg=16); p.hose([(k * .17, -.44, H(.12)), (k * .32, -.40, H(-.06)), (k * .34, -.12, H(-.16))], .032)
    loft(p, [(H(-.03), octa(.28, .24, y=-.24, front=.8)), (H(.08), octa(.40, .34, y=-.22, front=.7)), (H(.26), octa(.46, .34, y=-.20, front=.64)), (H(.36), octa(.42, .26, y=-.18, front=.6))], 'paint2', .014)
    for i in range(3): p.box((.13, .03, .020), (0, -.395 + i * .003, H(.24 - i * .055)), mat='black', bev=.003)

    # ---------------- torso
    p = c('chest_frame', 'spine', (0, 0, 5.9))
    loft(p, [(5.55, octa(1.80, 1.05, y=.05)), (6.0, octa(2.35, 1.35, y=.05)), (7.25, octa(2.55, 1.40, y=.05)), (7.52, octa(2.10, 1.15, y=.08)), (7.62, octa(1.2, .9, y=.10))], 'dark', .03); greeble(p, (0, -.62, 5.80), (0, -1, -.2), 1.6, .4, 5, k=22, d=.08)
    for k in (-1, 1):
        p.cyl((k * .9, .10, 7.30), (k * 1.24, .10, 7.30), .34, 'dark', seg=20)
        for i in range(1): p.ring((k * 1.16, .10, 7.30), (k * 1.25, .10, 7.30), .42, .30, 'steel', seg=22)
        p.piston((k * .95, .45, 5.75), (k * 1.16, .42, 6.95), .10); p.piston((k * .95, -.40, 5.75), (k * 1.16, -.32, 6.95), .10)
        plate(p, fl(k, [(-.24, .30), (.26, .38), (.46, .06), (.18, -.36), (-.16, -.30)]), .13, (k * .88, -.62, 5.78), (k * .40, -1, -.18), mat='paint2', inset=.88, bolt=[(k * -.10, .20), (k * .20, .22)]); glow(p, (k * .93, -.785, 5.80), (k * .40, -1, -.18), .26, .26, bars=4)
        plate(p, fl(k, [(.0, .20), (.62, .32), (.78, .02), (.56, -.36), (.0, -.40)]), .14, (k * .42, -.08, 7.60), (k * .18, -.22, 1), BACK, 'paint', inset=.90, inner='paint2', k=.62, bolt=[(k * .10, .10), (k * .60, .14), (k * .50, -.24)])
    p = c('waist', 'spine', (0, 0, 4.62)); p.cyl((0, .08, 4.45), (0, .08, 5.70), .42, 'dark', seg=18)
    for i in range(4):
        z = 4.70 + i * .27; w = 1.48 + i * .07
        loft(p, [(z - .11, octa(w * .94, .94, y=.03)), (z + .03, octa(w, 1.06, y=.03)), (z + .10, octa(w * .94, .92, y=.04))], 'paint2' if i % 2 else 'dark', .016)
        for k in (-1, 1): plate(p, fl(k, [(.04, -.105), (.04, .085), (.52 + i * .02, .115), (.46 + i * .02, -.06)]), .09, (0, -.49, z), (k * .16, -1, 0), mat='paint' if i % 2 == 0 else 'steel', inset=.90, bev=.012)
    for k in (-1, 1): p.piston((k * .86, .0, 4.55), (k * 1.06, .0, 5.85), .11); p.piston((k * .70, .52, 4.55), (k * .86, .56, 5.85), .10); p.hose([(k * .60, -.50, 4.55), (k * .98, -.56, 5.05), (k * .90, -.50, 5.75)], .055)
    p = c('pelvis', 'pelvis', (0, 0, 4.30))
    loft(p, [(3.62, octa(.80, .80)), (3.95, octa(1.40, 1.02)), (4.40, octa(1.86, 1.10)), (4.62, octa(1.55, .96))], 'dark', .022); p.cyl((-1.05, 0, 4.12), (1.05, 0, 4.12), .27, 'steel', seg=20)
    plate(p, sym([(.22, .44), (.50, .46), (.54, .06), (.26, -.52), (.10, -.72)]), .20, (0, -.50, 4.28), (0, -1, -.08), mat='paint', inner='paint2', inset=.84, k=.66, bolt=[(-.36, .34), (.36, .34), (-.38, .04), (.38, .04)]); p.box((.30, .04, .09), (0, -.745, 4.36), (4, 0, 0), 'core', .010, bmat='core')
    for i in range(3): p.box((.26 - i * .05, .03, .035), (0, -.735 + i * .008, 4.18 - i * .08), (4, 0, 0), 'steel', .004)
    for k in (-1, 1): plate(p, fl(k, [(-.30, .22), (.34, .36), (.50, .10), (.20, -.32), (-.18, -.30)]), .15, (k * .84, -.46, 4.55), (k * .5, -1, .12), mat='paint2', inset=.88, bolt=[(0, .10)])

    # ---------------- legs
    x = J['legT_L'][0]
    p = l('thigh_frame_L', 'legT_L'); joint(p, (x + .10, 0, 4.12), .50, .56)
    loft(p, [(2.62, octa(.78, .82, x=x + .08, y=-.03)), (2.95, octa(.92, .96, x=x + .06, y=-.02)), (3.60, octa(.98, 1.04, x=x + .02)), (3.92, octa(.80, .86, x=x)), (4.02, octa(.60, .66, x=x))], 'dark', .022)
    p.piston((x + .24, .54, 3.80), (x + .28, .42, 2.66), .12); p.piston((x - .16, .54, 3.78), (x - .06, .42, 2.66), .11); p.hose([(x - .46, .14, 3.82), (x - .54, .16, 3.3), (x - .30, .18, 2.75)], .060); greeble(p, (x + .05, .50, 3.3), BACK, .5, .8, 11, k=12, d=.09)
    for z in (2.80, 2.95, 3.10): p.box((.96, 1.0, .05), (x + .07, -.02, z), mat='steel', bev=.010)
    x, y = J['legS_L'][0], J['legS_L'][1]
    p = l('knee_L', 'legS_L'); joint(p, (x, y, 2.48), .42, 1.02)
    plate(p, sym([(.16, .52), (.40, .30), (.42, -.12), (.20, -.46)]), .26, (x, y - .46, 2.52), (0, -1, .10), mat='paint2', inset=.76, inner='paint', k=.55, bolt=[(-.26, .12), (.26, .12), (-.22, -.18), (.22, -.18)])
    p = l('shin_frame_L', 'legS_L'); loft(p, [(.90, octa(.70, .72, x=x, y=.10)), (1.30, octa(.88, .96, x=x, y=.08)), (2.05, octa(.90, .98, x=x, y=.04)), (2.30, octa(.66, .70, x=x, y=.0))], 'dark', .02); greeble(p, (x - .44, .1, 1.7), (-1, 0, 0), .7, .9, 14, k=14, d=.08)
    for k in (-1, 1): p.piston((x + k * .30, -.36, 1.75), (x + k * .26, -.38, .74), .085)
    x, y = J['foot_L'][0], J['foot_L'][1]
    p = l('ankle_L', 'foot_L'); joint(p, (x, y, .78), .27, .72); p.cyl((x, y, .78), (x, y - .10, .40), .26, 'dark', seg=14)
    for k in (-1, 1): p.piston((x + k * .30, y - .62, .42), (x + k * .26, y - .14, 1.0), .070); p.piston((x + k * .24, y + .55, .40), (x + k * .20, y + .12, 1.0), .070)
    side = lambda pts, w, xx, m, b=.022: p.prism(pts, w, M.Translation((xx - w / 2, 0, 0)) @ basis(OUT, UP), m, b)
    p = l('foot_L', 'foot_L', (x, y, .45)); side([(y - .92, .05), (y + .62, .05), (y + .68, .30), (y + .42, .52), (y - .40, .56), (y - .95, .34)], .92, x, 'dark'); p.box((.98, 1.5, .10), (x, y - .15, .06), mat='rubber', bev=.02)
    p = l('toes_L', 'foot_L', (x, y - .85, .24))
    for i, w in ((-1, .30), (0, .34), (1, .30)):
        old = p.xf; p.xf = M.Translation((x + i * .335, y - .84, 0)) @ rot(0, 0, i * 7); side([(-.66, .02), (.10, .02), (.16, .26), (-.04, .46), (-.34, .40), (-.66, .16)], w, 0, 'steel'); side([(-.60, .17), (.04, .26), (.20, .44), (.02, .57), (-.34, .50), (-.60, .27)], w * .84, 0, 'paint', .030); p.xf = old
    p = l('instep_L', 'foot_L', (x, y - .3, .6)); loft(p, [(0, octa(.86, .80, c=.4)), (.14, octa(.62, .52, c=.4, y=.06))], 'paint', .022, M.Translation((x, y - .56, .50)) @ rot(20)); glow(p, (x, y - .60, .655), (0, -.36, 1), .34, .16, BACK, bars=3)
    p = l('heel_L', 'foot_L', (x, y + .55, .3)); side([(y + .40, .03), (y + .92, .03), (y + .98, .22), (y + .72, .54), (y + .46, .50)], .70, x, 'paint2'); p.bolts([(x + k * .22, y + .87, .36) for k in (-1, 0, 1)], .04, .03, (0, .8, .6))

    # ---------------- arms
    x, y = J['armU_L'][0], J['armU_L'][1]
    p = l('shoulder_L', 'armU_L'); joint(p, (x, y, 7.30), .50, .66, (0, 1, 0)); p.cyl((x - 1.05, y, 7.30), (x + .34, y, 7.30), .31, 'dark', seg=18); [p.ring((x - .84 + i * .14, y, 7.30), (x - .775 + i * .14, y, 7.30), .40, .28, 'steel', seg=22) for i in range(3)]
    p = l('upper_arm_L', 'armU_L'); loft(p, [(5.90, octa(.70, .74, x=x + .14, y=y + .02)), (6.15, octa(.84, .88, x=x + .12, y=y)), (6.80, octa(.88, .92, x=x + .05, y=y)), (7.05, octa(.66, .70, x=x, y=y))], 'dark', .02)
    p.piston((x + .04, y + .50, 6.98), (x + .12, y + .40, 5.86), .11); p.hose([(x + .14, y - .50, 6.95), (x + .26, y - .60, 6.4), (x + .14, y - .42, 5.92)], .065)
    for i in range(3): p.box((.90, .94, .05), (x + .12, y, 6.10 + i * .15), mat='steel', bev=.010)
    plate(p, [(-.34, .30), (.26, .40), (.42, .10), (.28, -.42), (-.24, -.40), (-.40, -.04)], .15, (x + .10, y - .44, 6.55), (.10, -1, 0), mat='paint', inset=.86, inner='paint2', k=.6, bolt=[(-.24, .20), (.24, .24), (.18, -.30), (-.18, -.28)])
    x, y = J['armF_L'][0], J['armF_L'][1]
    p = l('elbow_L', 'armF_L'); joint(p, (x, y, 5.72), .39, .84); plate(p, sym([(.14, .36), (.26, .10), (.14, -.34)]), .16, (x, y + .36, 5.72), BACK, mat='paint2', inset=.74)
    p = l('forearm_frame_L', 'armF_L'); loft(p, [(4.14, octa(.62, .66, x=x - .06, y=y - .10)), (4.45, octa(.78, .86, x=x - .08, y=y - .06)), (5.20, octa(.84, .98, x=x - .08, y=y)), (5.50, octa(.62, .74, x=x - .02, y=y))], 'dark', .02); greeble(p, (x - .48, y, 4.9), (-1, 0, 0), .6, .9, 21, k=12, d=.08)
    p = l('forearm_armor_L', 'armF_L', (x, y - .4, 5.4)); plate(p, [(-.38, .60), (.24, .66), (.40, .34), (.30, -.46), (.10, -.66), (-.24, -.62), (-.42, -.14)], .20, (x - .10, y - .43, 4.86), (-.10, -1, -.06), mat='paint', inset=.86, inner='paint2', k=.62, bolt=[(-.28, .44), (.20, .48), (.22, -.36), (-.24, -.40)]); glow(p, (x - .10, y - .640, 4.40), (-.10, -1, -.06), .24, .16, bars=3)
    x, y = J['hand_L'][0], J['hand_L'][1]
    p = l('wrist_L', 'hand_L'); p.cyl((x - .04, y, 4.24), (x - .02, y, 3.90), .23, 'steel', seg=16).ring((x - .03, y, 4.12), (x - .03, y, 4.04), .30, .2, 'dark', seg=18)
    p = l('hand_L', 'hand_L'); loft(p, [(3.24, octa(.36, .74, x=x, y=y)), (3.46, octa(.44, .84, x=x, y=y)), (3.84, octa(.36, .66, x=x, y=y)), (3.94, octa(.24, .44, x=x, y=y))], 'dark', .022); plate(p, [(-.32, .26), (.32, .28), (.37, -.24), (-.37, -.24)], .10, (x + .20, y, 3.56), OUT, mat='paint', inset=.86, bolt=[(-.22, .14), (.22, .14)])
    p = l('fingers_L', 'hand_L', (x, y, 3.28))
    def finger(o, a, ls, w, yaw=0, first=0):
        old = p.xf; q = M.Translation(o) @ rot(0, 0, yaw) @ rot(0, first, 0)
        for i, k in enumerate(ls): q = q @ rot(0, a, 0); p.xf = q; p.cyl((0, -w * .55, 0), (0, w * .55, 0), w * .54, 'steel', seg=12, bev=.005); p.box((w * 1.05, w * .92, k * .90), (0, 0, -k * .5), mat=['dark', 'paint2', 'steel'][i], bev=.016); q = q @ M.Translation((0, 0, -k))
        p.xf = old
    for i in range(4): finger((x + .01, y - .315 + i * .21, 3.24), 17, ([.30, .24, .19], [.33, .26, .20], [.31, .25, .19], [.27, .21, .17])[i], .185)
    finger((x - .12, y - .42, 3.62), 15, [.29, .24, .20], .20, yaw=-62, first=22)
    return L, C


def panels():
    L, C = [], []
    def v(name, bone, piv, side=True, **k): p = Part(name, bone, 'v', **k); p.pivot = piv; (L if side else C).append(p); return p
    K = dict(th=.07, angle=24, bev=.016, gap=.012, cz=2.10); FX = rot(90)
    STAND, HANG = rot(-90), rot(90)      # nose-up with the belly in front / nose-down with the roof in front
    at = lambda m, o, d: M.Translation(d) @ m @ M.Translation(-V(o))
    def rib(p, y, a, b, w=.07, m='paint2'): p.patch(lambda u, t: (lambda q: V((q.x * 1.018, u, 2.1 + (q.z - 2.1) * 1.018)))(B(u, t)), y - w / 2, y + w / 2, a, b, 1, max(2, int((b - a) * 3)), .03, gap=0, mat=m, bev=.004, cz=2.1)
    def rivets(p, y0, y1, t, n):
        for i in range(n): u = y0 + (y1 - y0) * (i + .5) / n; q = B(u, t); d = (V((q.x, 0, q.z - 2.1))).normalized(); p.cyl(q - d * .004, q + d * .014, .022, 'worn', seg=6, bev=0)

    # cockpit roof: the chest guard, windows facing forward
    TC = at(HANG, (0, -5.95, 2.75), (0, -.86, 6.62))
    p = v('cockpit_guard_L', 'spine', (.3, -5.0, 3.2)); p.patch(B, -6.98, -5.02, 2.75, 4.99, 8, 8, **K); rib(p, -5.12, 2.8, 4.98, .12); rivets(p, -6.5, -5.2, 3.4, 7)
    for a, b, c0, c1 in ((-6.13, -5.62, 4.10, 4.95), (-6.13, -5.62, 3.45, 4.02), (-6.02, -5.62, 2.92, 3.38)):
        big = lambda k: (lambda u, t: (lambda q: V((q.x * k, u, 2.0 + (q.z - 2.0) * k)))(B(u, t))); p.patch(big(1.012), a - .05, b + .05, c0 - .04, c1 + .04, 2, 3, .03, gap=0, mat='paint2', bev=.006); p.patch(big(1.030), a, b, c0, c1, 2, 3, .02, gap=.02, mat='glass', bev=.004)
    p.box((.52, .10, .06), (.36, -5.50, 3.165), (18, 10, 0), 'paint2', .012); p.box((.34, .035, .035), (.44, -5.56, 3.185), (18, 10, 0), 'core', .006, bmat='core'); p.T = TC
    p = v('nose_lower_L', 'spine', (.3, -5.0, 1.0)); p.patch(B, -6.98, -5.02, .02, 2.72, 8, 9, **K); rib(p, -5.12, .02, 2.7, .12); p.cyl((.30, -6.2, .95), (.30, -6.2, .90), .07, 'lamp', seg=14, bmat='lamp'); p.to((.62, .92, 5.35), DN, FWD, BACK, DN)

    p = v('radome', 'spine', (0, -7, 1.7), False); nose = [(x, z) for x, z in [(q.x, q.z) for q in (B(-7.0, j) for j in range(6))]]; ring_ = nose + [(-x, z) for x, z in nose[::-1][1:-1]]
    loft(p, [(0, ring_), (.16, [(x * .90, 1.75 + (z - 1.75) * .90) for x, z in ring_]), (.34, [(x * .62, 1.74 + (z - 1.75) * .62) for x, z in ring_]), (.42, [(x * .25, 1.74 + (z - 1.75) * .25) for x, z in ring_])], 'paint2', .02, M.Translation((0, -6.98, 0)) @ FX); p.cyl((0, -7.38, 1.74), (0, -7.62, 1.74), .02, 'steel', seg=8); p.to((0, .62, 7.0), FWD, UP, BACK, UP)

    # fuselage: roof quarters make the shoulders, side panels the flanks and thighs
    p = v('fuselage_roof_front_L', 'armU_L', (.1, -3.9, 3.4)); p.patch(B, -4.97, -2.90, 2.42, 4.985, 8, 10, **K); [rib(p, y, 2.45, 4.98) for y in (-4.86, -3.94, -3.02)]; rivets(p, -4.8, -3.1, 3.5, 10); rivets(p, -4.8, -3.1, 2.7, 10)
    p.prism([(.10, -4.60), (.52, -4.60), (.52, -4.30), (.10, -4.30)], .016, M.Translation((0, 0, 3.475)) @ rot(0, 7), 'accent', .004); p.box((.022, .55, .06), (1.375, -3.5, 2.45), mat='core', bev=.006, bmat='core'); p.T = at(rot(0, 8, 0), (.68, -3.93, 2.95), (2.32, .10, 7.78))
    p = v('fuselage_side_front_L', 'legT_L', (1.3, -4.9, 1.9)); p.patch(B, -4.97, -2.90, .98, 2.39, 7, 6, **K); [rib(p, y, 1.0, 2.38) for y in (-4.86, -3.94, -3.02)]; p.ring((1.33, -4.4, 1.62), (1.375, -4.4, 1.62), .14, .09, 'steel', seg=16, mi='glass').cyl((1.31, -4.4, 1.62), (1.35, -4.4, 1.62), .09, 'glass', seg=16); p.T = at(STAND, (1.20, -3.93, 1.60), (1.56, .02, 3.48))
    p = v('fuselage_roof_mid_L', 'spine', (.4, -2.8, 3.4)); p.patch(B, -2.87, -.42, 2.42, 4.985, 8, 10, **K); [rib(p, y, 2.45, 3.9) for y in (-2.76, -1.65, -.54)]; p.T = at(STAND, (.70, -1.65, 2.95), (.72, .62, 6.55))
    p = v('fuselage_side_mid_L', 'spine', (1.3, -2.8, 1.9)); p.patch(B, -2.87, -.42, .98, 2.39, 8, 6, **K); [rib(p, y, 1.0, 2.38) for y in (-2.76, -1.65, -.54)]; [p.ring((1.33, y, 1.62), (1.375, y, 1.62), .14, .09, 'steel', seg=16).cyl((1.31, y, 1.62), (1.35, y, 1.62), .09, 'glass', seg=16) for y in (-2.2, -1.1)]; p.T = at(STAND, (1.20, -1.65, 1.60), (1.36, .05, 6.20))
    p = v('fuselage_roof_aft_L', 'spine', (.4, -.3, 3.4)); p.patch(B, -.39, 2.37, 2.42, 4.985, 8, 10, **K); [rib(p, y, 2.45, 3.9) for y in (-.28, 1.0, 2.26)]; p.T = at(STAND, (.70, 1.0, 2.95), (.66, .50, 5.55))
    p = v('fuselage_side_aft_L', 'pelvis', (1.3, -.3, 1.9)); p.patch(B, -.39, 2.37, .98, 2.39, 8, 6, **K); [rib(p, y, 1.0, 2.38) for y in (-.28, 1.0, 2.26)]; p.to((.78, .82, 3.75), OUT, FWD, (.40, 1, .04), UP)
    for n, a, b, pos in (('front', -4.97, -2.90, (.42, .86, 6.8)), ('mid', -2.87, -.42, (.42, .92, 6.2)), ('aft', -.39, 2.37, (.42, .98, 5.6))): p = v(f'belly_{n}_L', 'spine', (.4, a, .78)); p.patch(B, a, b, .02, .96, 6, 3, **K); rivets(p, a + .2, b - .2, .5, 8); p.to(pos, DN, FWD, BACK, DN)

    # cargo ramp and tail: the legs
    TL = at(STAND, (.63, 2.42, 1.62), (1.10, .0, 2.46)); saw = [(-.66, 0), (.0, 0), (.0, .12), (-.66, .12)]
    p = v('cargo_ramp_L', 'legS_L', (.4, 2.45, .8)); p.patch(B, 2.41, 4.00, .02, .985, 6, 4, **K); T = lambda y, off=.0: M.Translation(B(y, .5) + V((0, 0, -off))) @ rot(180 + 19.5)
    for i in range(7): q = B(2.60 + i * .20, .5); p.box((.62, .055, .035), (q.x, q.y, q.z - .015), (19.5, 0, 0), 'steel', .008)      # tread bars
    for xx in (.06, .73): q = B(3.2, .5); p.box((.05, 1.45, .07), (xx, q.y, q.z - .01), (19.5, 0, 0), 'accent' if xx > .5 else 'paint2', .010)
    p.T = TL
    p = v('ramp_wall_L', 'legS_L', (1.2, 2.45, 1.6)); p.patch(B, 2.41, 4.00, 1.01, 2.98, 6, 8, **K); rib(p, 2.54, 1.02, 2.96, .10); rib(p, 3.88, 1.02, 2.96, .10); rivets(p, 2.65, 3.8, 1.35, 7); rivets(p, 2.65, 3.8, 2.7, 7); q = B(3.2, 2.0); p.box((.05, .62, .34), (q.x + .005, 3.2, 2.02), (0, 0, 3), 'paint2', .014); glow(p, (q.x + .035, 3.2, 2.02), OUT, .46, .20, bars=4); p.T = TL
    p = v('ramp_door_L', 'legT_L', (.4, 4.02, 1.4)); p.patch(B, 4.02, 5.58, .02, .985, 6, 4, **K); [p.box((.50 - i * .03, .05, .03), (.33, 4.22 + i * .24, B(4.22 + i * .24, .5).z - .012), (28, 0, 0), 'steel', .007) for i in range(5)]; p.to((.90, -.62, 3.38), (0, .47, -.88), (0, -.88, -.47), (0, -1, .03), UP)
    p = v('tail_wall_L', 'legS_L', (1.2, 4.02, 2.2)); p.patch(B, 4.02, 5.58, 1.01, 2.98, 6, 8, **K); rib(p, 4.14, 1.02, 2.96, .10); p.to((.62, .30, 1.66), OUT, BACK, (-1, .10, 0), DN)
    p = v('tail_roof_L', 'pelvis', (.5, 2.45, 3.4)); p.patch(B, 2.41, 5.58, 3.01, 4.985, 8, 8, **K); p.to((.50, .92, 4.55), UP, FWD, BACK, UP)
    p = v('tail_cone', 'pelvis', (0, 5.6, 2.8), False); p.patch(B, 5.61, 6.98, 2.5, 5 - .001, 5, 7, gap=0, both=True, mat='paint', th=.05, bev=.01, cz=2.7, angle=40); p.patch(lambda u, w: B(u, 2.5 - w), 5.61, 6.98, 0, 2.499, 5, 7, gap=0, both=True, mat='paint', th=.05, bev=.01, cz=3.2, angle=40); rib(p, 5.70, 2.5, 4.98, .10); p.box((1.0, .05, .9), (0, 5.64, 2.80), mat='dark', bev=.02); p.cyl((0, 6.96, 3.08), (0, 7.10, 3.08), .10, 'steel', seg=14).cyl((0, 7.09, 3.08), (0, 7.12, 3.08), .06, 'lamp', seg=12, bmat='lamp'); p.to((0, .86, 3.90), UP, BACK, BACK, DN)

    # landing-gear sponsons: the sides of the feet, wheels and all
    p = v('sponson_L', 'foot_L', (1.35, .8, 1.0)); W = [(-.45, .78), (-.15, .56), (1.72, .56), (2.02, .80), (1.90, 1.32), (-.30, 1.32)]; p.prism([(y, z) for y, z in W], .46, M.Translation((1.18, 0, 0)) @ basis(OUT, UP), 'paint', .035, inset=.90, c=(.8, .95)); p.prism([(.02, .72), (1.55, .72), (1.55, 1.16), (.02, 1.16)], .02, M.Translation((1.63, 0, 0)) @ basis(OUT, UP), 'paint2', .008)
    for y in (.22, .80, 1.38): p.ring((1.30, y, .36), (1.62, y, .36), .34, .19, 'rubber', seg=26, bev=.02).cyl((1.32, y, .36), (1.60, y, .36), .19, 'steel', seg=18).cyl((1.59, y, .36), (1.635, y, .36), .08, 'worn', seg=8)
    p.box((.02, 1.2, .05), (1.655, .80, 1.22), mat='core', bev=.006, bmat='core'); p.to((1.66, -.02, .70), OUT, FWD, OUT, FWD, anchor=(1.42, .80, .70))
    p = v('nose_gear', 'spine', (0, -4.6, .8), False); p.cyl((0, -4.6, .95), (0, -4.6, .30), .08, 'steel'); [p.ring((k * .07, -4.6, .27), (k * .25, -4.6, .27), .27, .14, 'rubber', seg=24).cyl((k * .07, -4.6, .27), (k * .24, -4.6, .27), .14, 'steel', seg=16) for k in (-1, 1)]; p.to((0, .62, 6.6), OUT, UP, OUT, UP)

    # wings: hang from the shoulders like a folded cape, tips doubled back up behind
    le, te = (lambda x: -1.55 + (x - .9) * .30), (lambda x: 1.35 + (x - .9) * .045); th = lambda x: .19 - (x - .9) * .018; ZW = 3.52
    def wing(p, x0, x1, n):
        R = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; a, b, t = le(x), te(x), th(x); f = b - a; R.append((x, [(a, ZW), (a + f * .06, ZW + t * .7), (a + f * .32, ZW + t), (a + f * .72, ZW + t * .6), (b, ZW + .02), (b, ZW - .02), (a + f * .72, ZW - t * .45), (a + f * .32, ZW - t * .8), (a + f * .06, ZW - t * .6)]))
        bm = bmesh.new(); Q = [[bm.verts.new((x, y, z)) for y, z in q] for x, q in R]; m = len(Q[0])
        for a, b in zip(Q, Q[1:]):
            for i in range(m): bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
        bm.faces.new(Q[0]); bm.faces.new(Q[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p._add(bm, 'paint', .012, angle=22)
        for x in (x0 + .10, x1 - .10): a, b = le(x), te(x); p.box((.10, (b - a) * .60, .03), (x, a + (b - a) * .38, ZW + th(x) * .92), (-1, 0, 0), 'paint2', .006)
        y0 = lambda x: te(x) - .52; p.prism([(x0 + .08, y0(x0)), (x1 - .08, y0(x1)), (x1 - .08, te(x1) - .06), (x0 + .08, te(x0) - .06)], .02, M.Translation((0, 0, ZW + .052)) @ rot(-4.5) @ M.Translation((0, 0, .055)), 'paint2', .006)
        for i in range(3): x = x0 + (x1 - x0) * (i + .5) / 3; p.box((.07, .62, .12), (x, te(x) - .10, ZW - .10), mat='dark', bev=.02)      # flap tracks
    TW = at(M(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4(), (.95, 0, ZW), (1.52, 1.42, 8.02))
    p = v('wing_inner_L', 'spine', (.95, 0, 3.5)); wing(p, .92, 3.88, 3); p.T = TW
    for ex, n in ((2.72, 'inner'),): p = v('pylon_inner_L', 'spine', (ex, -1, 3.3)); p.prism([(-2.05, 3.10), (-1.25, 3.44), (.55, 3.42), (.05, 3.04), (-1.9, 2.98)], .20, M.Translation((ex - .10, 0, 0)) @ basis(OUT, UP), 'paint2', .02); p.to((.55, 1.16, 4.95), OUT, FWD, BACK, UP)
    p = v('wing_outer_L', 'spine', (3.9, .3, 3.5)); wing(p, 3.90, 7.20, 3); p.box((.10, .55, .07), (7.24, 1.05, ZW), mat='dark', bev=.02).box((.05, .25, .05), (7.30, .98, ZW), mat='core', bev=.008, bmat='core'); h = V((3.89, 0, ZW)); FO = TW @ M.Translation(h + V((0, 0, .34))) @ M.Rotation(rad(-176), 4, 'Y') @ M.Translation(-h); p.T = FO
    p = v('pylon_outer_L', 'spine', (4.95, -.6, 3.3)); p.prism([(-1.75, 3.10), (-.72, 3.45), (.60, 3.42), (.30, 3.04), (-1.6, 2.98)], .18, M.Translation((4.95 - .09, 0, 0)) @ basis(OUT, UP), 'paint2', .02); PO = p
    p = v('wing_box', 'spine', (0, 0, 3.5), False); p.prism([(-.92, -1.95), (.92, -1.95), (1.0, -1.4), (1.0, 1.3), (.6, 2.0), (-.6, 2.0), (-1.0, 1.3), (-1.0, -1.4)], .30, M.Translation((0, 0, 3.42)), 'paint', .03, inset=.84); p.prism([(-.35, -1.2), (.35, -1.2), (.35, .9), (-.35, .9)], .02, M.Translation((0, 0, 3.715)), 'paint2', .006); p.to((0, 1.18, 6.35), UP, FWD, BACK, UP)

    # engines
    def cowl(p, ex, ey, a0, a1, y0=0, y1=1.95, n=8, m='paint'):
        r = lambda t: np.interp(t, [0, .10, .38, 1.05, 1.60, 1.95], [.54, .585, ER, ER, .565, .46]); p.patch(lambda u, w: V((ex + r(u) * math.cos(rad(w)), ey + u, EZ + r(u) * math.sin(rad(w)))), y0, y1, a0, a1, 7, n, .045, gap=.010, mat=m, bev=.008, angle=40, ref=(ex, ey + 1, EZ))
        for t in (.42, 1.12): p.patch(lambda u, w: V((ex + (r(t) + .012) * math.cos(rad(w)), ey + u, EZ + (r(t) + .012) * math.sin(rad(w)))), t - .035, t + .035, a0 + 2, a1 - 2, 1, n, .02, gap=0, mat='paint2', bev=.003, ref=(ex, ey + 1, EZ))
    def core(p, ex, ey, gun):
        A = lambda t: (ex, ey + t, EZ); p.ring(A(.46), A(.56), .55, .20, 'dark', seg=28); p.cyl(A(.50), A(1.55), .36, 'dark', r2=.30, seg=24).ring(A(.70), A(.76), .42, .30, 'steel', seg=24).ring(A(1.0), A(1.06), .41, .30, 'steel', seg=24)
        for i in range(18): a = 2 * math.pi * i / 18; old = p.xf; p.xf = M.Translation((ex, ey + .43, EZ)) @ M.Rotation(a, 4, 'Y'); p.box((.115, .020, .33), (0, 0, .36), (0, 0, 32), 'steel', .004); p.xf = old
        p.ring(A(1.50), A(1.62), .40, .27, 'steel', seg=24, mi='hot').cyl(A(1.54), A(1.57), .28, 'hot', seg=22, bmat='hot').cyl(A(1.55), A(2.18), .17, 'dark', r2=.03, seg=18)
        if gun:
            for i in range(6): a = 2 * math.pi * i / 6; q = V((.135 * math.cos(a), 0, .135 * math.sin(a))); p.cyl(V(A(.50)) + q, V(A(-.02)) + q, .050, 'steel', seg=14).ring(V(A(.06)) + q, V(A(-.045)) + q, .060, .036, 'worn', seg=14, mi='core')
            p.ring(A(.10), A(.17), .225, .08, 'dark', seg=22).ring(A(.28), A(.36), .225, .08, 'paint2', seg=22).cyl(A(.44), A(.02), .07, 'core', seg=14, bmat='core'); p.ring(A(.60), A(.68), .385, .3, 'core', seg=24, bev=.002)
        else: p.cyl(A(.46), A(.14), .20, 'paint2', r2=.03, seg=20)
    TE = at(HANG, (2.72, EY, EZ), (3.02, .12, 4.84))      # intake toward the fist
    p = v('engine_inner_L', 'armF_L', (2.1, EY + .9, EZ)); ey = EY - .98; cowl(p, 2.72, ey, 92, 268, n=14); p.box((.30, 1.30, .36), (2.16, ey + .95, EZ), mat='paint2', bev=.03); p.ring((2.72, ey - .005, EZ), (2.72, ey + .07, EZ), .57, .47, 'worn', seg=32); p.T = TE
    lv = []
    for n, a, b in (('upper', 1.2, 88), ('lower', -88, -1.2)): q = v(f'cowl_door_{n}_L', 'armF_L', (2.72, ey + 1, EZ + (.6 if n == 'upper' else -.6))); cowl(q, 2.72, ey, a, b, .09, 1.93); q.T = TE.copy(); lv.append(q); w = 36 if n == 'upper' else -36; T = M.Translation((2.72, ey + .76, EZ)) @ M.Rotation(rad(-w), 4, 'Y'); old = q.xf; q.xf = T; q.box((.03, .34, .26), (ER + .012, 0, 0), mat='paint2', bev=.008); [q.box((.02, .26, .022), (ER + .034, 0, -.08 + i * .053), (0, 24, 0), 'dark', .003) for i in range(4)]; q.xf = old
    hatch(lv[0], lv[1], 112)
    p = v('engine_cannon_L', 'armF_L', (2.72, ey + 1.5, EZ), weapon=1); core(p, 2.72, ey, True); p.T = TE.copy(); p.robDep = M.Translation((.42, 0, -.62))
    p = v('engine_outer_L', 'legS_L', (4.95, -.6, EZ)); e2 = ey + .36; cowl(p, 4.95, e2, 1, 179, n=14); cowl(p, 4.95, e2, 181, 359, n=14); p.ring((4.95, e2 - .005, EZ), (4.95, e2 + .07, EZ), .57, .47, 'worn', seg=32); TO = at(STAND, (4.95, e2 + 1.0, EZ), (1.10, 1.12, 1.78)); p.T = TO; PO.bone = 'legS_L'; PO.to((1.10, 1.90, 2.15), OUT, FWD, OUT, UP)
    p = v('engine_outer_core_L', 'legS_L', (4.95, -.6, EZ)); core(p, 4.95, e2, False); p.T = TO.copy()

    # T-tail
    p = v('tail_fin', 'spine', (0, 5.2, 3.4), False); f = [(4.45, 3.36), (6.45, 3.36), (6.92, 5.62), (5.95, 5.62), (5.35, 4.1)]
    for sg in (1, -1): p.prism(f, .10 * sg, basis(OUT, UP), 'paint', .012, inset=.93)
    p.prism([(6.28, 3.6), (6.44, 3.6), (6.86, 5.5), (6.70, 5.5)], .20, M.Translation((-.10, 0, 0)) @ basis(OUT, UP), 'paint2', .008); p.prism([(5.65, 4.55), (6.35, 4.55), (6.48, 5.1), (5.85, 5.1)], .215, M.Translation((-.1075, 0, 0)) @ basis(OUT, UP), 'accent', .004); p.box((.30, 1.35, .24), (0, 6.38, 5.68), mat='paint2', bev=.05).cyl((0, 7.05, 5.68), (0, 7.09, 5.68), .06, 'lamp', seg=12, bmat='lamp'); p.to((0, 1.36, 6.50), OUT, UP, BACK, DN)
    p = v('stabilizer_L', 'spine', (.1, 6.3, 5.7)); st = [(.10, 5.85), (2.35, 6.55), (2.35, 6.98), (.10, 7.02)]
    for sg in (1, -1): p.prism(st, .075 * sg, M.Translation((0, 0, 5.70)), 'paint', .010, inset=.92)
    p.prism([(.16, 6.74), (2.28, 6.80), (2.28, 6.95), (.16, 6.98)], .16, M.Translation((0, 0, 5.62)), 'paint2', .006); p.to((1.30, .05, 7.93), UP, OUT, (1, 0, .42), (0, -1, 0))
    return L, C


VEH = dict(pelvis=((0, .30, 2.10), 0), spine=((0, -.10, 2.10), 0), head=((0, -3.55, 2.05), 0), armU_L=((.68, -2.60, 2.05), 0), armF_L=((.62, -1.20, 2.0), 0), hand_L=((.62, .60, 2.0), 0),
           legT_L=((.62, .20, 2.05), 0), legS_L=((.66, .90, 2.10), 0), foot_L=((.62, 1.55, 1.95), 90))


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
