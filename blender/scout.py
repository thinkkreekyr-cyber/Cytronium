"""SCOUT: four-door hatchback, 4.2 m, and the 5.3 m robot that folds out of it. Original design."""
from kit import *

ROWS = {
    -2.12: [(.67, .22), (.79, .36), (.81, .56), (.74, .72), (.42, .78), (0, .80)],
    -1.88: [(.81, .18), (.90, .36), (.91, .66), (.82, .84), (.47, .90), (0, .92)],
    -1.30: [(.86, .17), (.935, .38), (.935, .79), (.84, .95), (.49, 1.01), (0, 1.03)],
    -0.82: [(.86, .17), (.915, .36), (.92, .78), (.85, .98), (.57, 1.07), (0, 1.10)],
    -0.12: [(.85, .17), (.910, .36), (.92, .78), (.85, .99), (.61, 1.39), (0, 1.44)],
    0.50: [(.85, .17), (.910, .36), (.92, .79), (.85, 1.00), (.61, 1.43), (0, 1.48)],
    1.20: [(.86, .17), (.93, .38), (.94, .81), (.865, 1.02), (.60, 1.38), (0, 1.43)],
    1.62: [(.85, .20), (.93, .40), (.935, .82), (.86, 1.04), (.58, 1.29), (0, 1.33)],
    2.05: [(.76, .28), (.85, .42), (.87, .76), (.81, .95), (.57, 1.02), (0, 1.04)],
}
B = Loft(ROWS)
FA, RA, WR, WW = -1.30, 1.28, .335, .22
UP, FWD, OUT, BACK, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)

J = dict(root=(0, 0, 0), pelvis=(0, 0, 2.80), spine=(0, 0, 3.02), head=(0, -.02, 4.60),
         armU_L=(.99, .04, 4.28), armF_L=(1.02, .06, 3.42), hand_L=(1.02, .0, 2.50),
         legT_L=(.37, 0, 2.72), legS_L=(.41, -.05, 1.60), foot_L=(.41, .12, .40))
PAR = dict(pelvis='root', spine='pelvis', head='spine', armU='spine', armF='armU', hand='armF', legT='pelvis', legS='legT', foot='legS')


# ------------------------------------------------------------------ hard-surface helpers
def octa(w, d, c=.28, x=0, y=0, front=1.0):
    """chamfered rectangle; front<1 narrows the front face"""
    a, b = w / 2, d / 2; k = min(a, b) * c * 2; f = a * front
    return [(x - f + k, y - b), (x + f - k, y - b), (x + a, y - b + k), (x + a, y + b - k), (x + a - k, y + b), (x - a + k, y + b), (x - a, y + b - k), (x - a, y - b + k)]


def loft(p, secs, mat='dark', bev=.012, T=None, bmat=None):
    """solid through polygon sections [(z, [(x, y)..])]"""
    bm = bmesh.new(); R = [[bm.verts.new((x, y, z)) for x, y in q] for z, q in secs]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return p._add(bm, mat, bev, bmat, angle=16, T=T)


def plate(p, pts, d, pos, n, u=UP, mat='paint', inset=.92, inner=None, bev=.010, k=.70, bolt=None):
    """armour plate: polygon facing n, local +Y along u; optional raised inner panel"""
    T = M.Translation(pos) @ basis(n, u); p.prism(pts, d, T, mat, bev, inset=inset)
    cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
    if inner: p.prism([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts], .016, T @ M.Translation((0, 0, d - .003)), inner, .005, inset=.93)
    if bolt:
        for x, y in bolt: p.cyl(T @ V((x, y, d - .004)), T @ V((x, y, d + .010)), .016, 'worn', seg=6, bev=0)
    return p


def sym(pts): return pts + [(-x, y) for x, y in pts[::-1]]


def glow(p, pos, n, w, h, u=UP, bars=4):
    """lit vent: bright slots behind slats"""
    T = M.Translation(pos) @ basis(n, u); old = p.xf; p.xf = old @ T
    p.box((w + .035, h + .035, .035), (0, 0, 0), mat='black', bev=.006)
    p.box((w, h, .012), (0, 0, .016), mat='core', bev=0)
    for i in range(bars + 1): p.box((w + .01, h / bars * .42, .022), (0, -h / 2 + h * i / bars, .026), (18, 0, 0), 'dark', .003)
    p.xf = old; return p


def greeble(p, pos, n, w, h, seed, u=UP, k=10, d=.035):
    """small machinery on a hidden surface"""
    T = M.Translation(pos) @ basis(n, u); old = p.xf; p.xf = old @ T; r = np.random.default_rng(seed)
    for i in range(k):
        x, y = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2); a, b = r.uniform(.04, .12), r.uniform(.03, .14); z = d * r.uniform(.6, 1.6)
        m = ['dark', 'steel', 'steel', 'black', 'dark'][r.integers(5)]
        if r.random() < .3: p.cyl((x, y - b / 2, z * .6), (x, y + b / 2, z * .6), a * .28, 'steel', seg=8, bev=.003)
        else: p.box((a, b, z), (x, y, z / 2), mat=m, bev=.006)
    p.xf = old; return p


def joint(p, c, r, w, ax=(1, 0, 0), mat='steel'):
    """layered pivot disc along ax"""
    c, a = V(c), V(ax).normalized()
    p.cyl(c - a * w / 2, c + a * w / 2, r * .86, 'dark', seg=20).cyl(c - a * w * .36, c + a * w * .36, r, mat, seg=20)
    for s in (-1, 1): p.ring(c + a * s * w * .5, c + a * s * (w * .5 + .025), r * .70, r * .42, 'worn', seg=18); p.cyl(c + a * s * w * .5, c + a * s * (w * .5 + .035), r * .26, 'steel', seg=6, bev=0)
    return p


def swing(piv, axis, deg, slide=(0, 0, 0)):
    """robot-space hinge move"""
    return M.Translation(V(piv) + V(slide)) @ M.Rotation(rad(deg), 4, V(axis)) @ M.Translation(-V(piv))


def hatch(front, back, deg=108):
    """two forearm leaves that part down a middle seam: each hinges on its own outer edge"""
    for p, sg in ((front, 1), (back, -1)):
        q = [p.T @ v for v in p.v]; y = min(v.y * sg for v in q) * sg; e = [v for v in q if abs(v.y - y) < .03]
        piv = V((sum(v.x for v in e) / len(e), y, sum(v.z for v in q) / len(q))); p.pivot = p.T.inverted() @ piv; p.robDep = swing(piv, (0, 0, 1), -sg * deg)


# ------------------------------------------------------------------ robot frame
def frame():
    L, C = [], []
    def l(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; L.append(p); return p
    def c(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; C.append(p); return p

    # ---------------- head: narrow, helmet over a machine face
    H = lambda z: z + 4.60
    p = c('neck', 'spine', (0, .02, 4.40))
    p.cyl((0, .05, 4.34), (0, .0, 4.68), .085, 'dark', seg=14)
    for i in range(4): p.ring((0, .045 - i * .012, 4.41 + i * .06), (0, .043 - i * .012, 4.435 + i * .06), .105, .07, 'steel', seg=16)
    for k in (-1, 1): p.piston((k * .15, .10, 4.40), (k * .09, .05, 4.68), .024); p.hose([(k * .12, -.07, 4.40), (k * .13, -.12, 4.52), (k * .07, -.07, 4.66)], .016)
    p = c('head', 'head')
    loft(p, [(H(.08), octa(.17, .20, y=-.02)), (H(.18), octa(.25, .30, y=-.01)), (H(.40), octa(.29, .34)), (H(.54), octa(.22, .26, y=.02))], 'dark')
    loft(p, [(H(.24), octa(.33, .22, y=.09)), (H(.40), octa(.345, .30, y=.07)), (H(.405), octa(.35, .39, y=.02, front=.80)), (H(.52), octa(.31, .34, y=.03, front=.74)), (H(.595), octa(.17, .20, y=.05))], 'paint', .012)
    p.box((.285, .05, .085), (0, -.150, H(.335)), mat='black', bev=.006)
    for k in (-1, 1):
        p.prism([(0, .0), (.165, .052), (.170, .098), (.04, .055), (0, .06)] if k > 0 else [(0, .0), (0, .06), (-.04, .055), (-.170, .098), (-.165, .052)], .055, M.Translation((0, -.150, H(.355))) @ basis((0, -1, .18), UP), 'paint2', .008, inset=.94)      # brow
        p.prism([(-.048, -.012), (.050, -.002), (.044, .026), (-.040, .008)] if k > 0 else [(.048, -.012), (.040, .008), (-.044, .026), (-.050, -.002)], .018, M.Translation((k * .072, -.170, H(.332))) @ basis(FWD, UP), 'core', .003, bmat='core')      # eyes
        loft(p, [(H(.05), [(k * .098, -.165), (k * .118, -.160), (k * .122, -.10), (k * .104, -.10)]), (H(.17), [(k * .118, -.185), (k * .148, -.170), (k * .160, -.04), (k * .128, -.04)]), (H(.32), [(k * .135, -.170), (k * .166, -.150), (k * .178, .02), (k * .140, .02)]), (H(.40), [(k * .145, -.130), (k * .172, -.115), (k * .178, .02), (k * .145, .02)])], 'paint2', .007)      # cheek guard
        p.cyl((k * .15, .055, H(.33)), (k * .200, .055, H(.33)), .072, 'steel', seg=18).ring((k * .195, .055, H(.33)), (k * .218, .055, H(.33)), .060, .038, 'dark', seg=16).cyl((k * .195, .055, H(.33)), (k * .212, .055, H(.33)), .028, 'core', seg=12, bmat='core')
        p.prism([(-.01, -.055), (.02, .055), (.20, .115), (.245, .10), (.10, .0)], .020, M.Translation((k * (.192 if k > 0 else .212), .075, H(.345))) @ basis(OUT, UP), 'paint', .004)      # ear blade
    p.prism(sym([(.022, .20), (.040, .06), (.020, .0)]), .045, M.Translation((0, -.152, H(.40))) @ basis((0, -1, .62), UP), 'paint2', .008, inset=.8)      # forehead crest
    loft(p, [(H(.125), octa(.215, .15, y=-.110, front=.74)), (H(.20), octa(.235, .16, y=-.112, front=.66)), (H(.290), octa(.215, .13, y=-.105, front=.50))], 'steel', .008)      # upper face
    loft(p, [(H(.020), octa(.115, .12, y=-.125, front=.80)), (H(.055), octa(.165, .16, y=-.120, front=.70)), (H(.108), octa(.195, .16, y=-.112, front=.74))], 'paint2', .008)      # jaw
    p.box((.17, .10, .03), (0, -.125, H(.115)), mat='black', bev=.003)
    p.prism(sym([(.012, .125), (.026, .05), (.046, .0)]), .026, M.Translation((0, -.180, H(.165))) @ basis((0, -1, .20), UP), 'worn', .006, inset=.7)      # nose guard
    for k in (-1, 1): p.box((.052, .016, .012), (k * .066, -.176, H(.185)), (0, k * -34, k * 22), 'black', .002)

    # ---------------- torso: wide chest, waist you can see through
    p = c('chest_frame', 'spine', (0, 0, 3.60))
    loft(p, [(3.52, octa(.62, .46)), (3.72, octa(.98, .62)), (4.18, octa(1.30, .66)), (4.40, octa(1.06, .52, y=.03)), (4.46, octa(.50, .36, y=.05))], 'dark', .016)
    greeble(p, (0, -.24, 3.62), (0, -1, -.35), .62, .22, 5, k=16); greeble(p, (0, .32, 3.95), BACK, .95, .7, 6, k=26, d=.05)
    for k in (-1, 1):
        greeble(p, (k * .57, 0, 3.86), (k, 0, -.4), .5, .4, 8, k=12)
        p.cyl((k * .55, .04, 4.28), (k * .86, .04, 4.28), .115, 'dark', seg=16)
        for i in range(3): p.ring((k * (.66 + i * .065), .04, 4.28), (k * (.69 + i * .065), .04, 4.28), .140, .1, 'steel', seg=18)
        p.piston((k * .40, .18, 3.72), (k * .84, .16, 4.18), .034)
        glow(p, (k * .30, -.262, 3.60), (k * .25, -1, -.45), .20, .10, bars=3)
    p = c('collar', 'spine', (0, 0, 4.42))
    for k in (-1, 1):
        plate(p, [(.0, .0), (.30, .055), (.36, -.03), (.30, -.13), (.05, -.12)] if k > 0 else [(-x, y) for x, y in [(.0, .0), (.30, .055), (.36, -.03), (.30, -.13), (.05, -.12)]][::-1], .05, (k * .13, -.10, 4.475), (k * -.12, -.45, 1), BACK, 'paint2', inset=.9)
    plate(p, sym([(.16, .10), (.20, -.02), (.09, -.10)]), .07, (0, .16, 4.44), (0, .35, 1), BACK, 'paint', inset=.85)
    p = c('core', 'spine', (0, -.30, 4.06)); p.xf = M.Translation((0, .07, 0)); hx = [(math.cos(rad(60 * i)), math.sin(rad(60 * i))) for i in range(6)]
    p.prism([(x * .115, y * .135) for x, y in hx], .30, M.Translation((0, -.26, 4.02)) @ basis(FWD, UP), 'steel', .01).prism([(x * .078, y * .092) for x, y in hx], .012, M.Translation((0, -.558, 4.02)) @ basis(FWD, UP), 'core', .003, bmat='core')
    p.prism([(x * .135, y * .158) for x, y in hx], .20, M.Translation((0, -.26, 4.02)) @ basis(FWD, UP), 'dark', .01)

    p = c('waist', 'spine', (0, 0, 3.02))
    p.cyl((0, .04, 2.94), (0, .04, 3.60), .105, 'dark', seg=14)
    for i in range(4):
        z = 3.06 + i * .125; w = .33 + i * .035
        loft(p, [(z - .045, octa(w * .92, .30, y=-.01)), (z + .012, octa(w, .35, y=-.01)), (z + .042, octa(w * .9, .28, y=0))], ['paint', 'dark'][i % 2] if i < 3 else 'dark', .008)
        plate(p, sym([(.075, .034), (.095, 0), (.065, -.036)]), .035, (0, -.165 - i * .004, z), FWD, mat='paint2' if i % 2 == 0 else 'steel', inset=.85, bev=.006)
    for k in (-1, 1):
        p.piston((k * .22, -.06, 3.00), (k * .33, -.10, 3.58), .034); p.piston((k * .18, .20, 3.00), (k * .30, .22, 3.62), .036)
        p.hose([(k * .14, -.20, 3.00), (k * .25, -.25, 3.22), (k * .22, -.22, 3.55)], .021); p.hose([(k * .20, .12, 2.98), (k * .34, .10, 3.25), (k * .40, .06, 3.62)], .026)

    p = c('pelvis', 'pelvis', (0, 0, 2.80))
    loft(p, [(2.58, octa(.26, .28)), (2.70, octa(.44, .38)), (2.86, octa(.56, .40)), (2.95, octa(.40, .32))], 'dark', .014)
    p.cyl((-.40, 0, 2.72), (.40, 0, 2.72), .085, 'steel', seg=16)
    plate(p, sym([(.17, .15), (.215, .04), (.10, -.20), (.045, -.25)]), .085, (0, -.185, 2.75), (0, -1, -.10), mat='paint2', inner='paint', inset=.84, k=.62)
    p.box((.08, .02, .030), (0, -.300, 2.80), mat='core', bev=.004, bmat='core')
    for k in (-1, 1): plate(p, [(-.12, .09), (.12, .11), (.14, -.02), (.02, -.13), (-.10, -.08)], .06, (k * .30, -.15, 2.90), (k * .55, -1, .15), mat='paint', inset=.88)
    plate(p, sym([(.16, .13), (.18, -.02), (.08, -.20)]), .07, (0, .18, 2.76), BACK, mat='paint', inner='dark', inset=.88)

    # ---------------- leg
    x = .37
    p = l('thigh_frame_L', 'legT_L')
    joint(p, (x + .03, 0, 2.72), .185, .20)
    loft(p, [(1.70, octa(.17, .20, x=x + .035, y=-.045)), (2.10, octa(.20, .23, x=x + .02, y=-.02)), (2.50, octa(.23, .27, x=x + .005)), (2.64, octa(.17, .20, x=x))], 'dark', .012)
    p.piston((x + .10, .14, 2.52), (x + .11, .10, 1.72), .040); p.piston((x - .06, .15, 2.50), (x - .02, .10, 1.72), .034); p.hose([(x - .12, .05, 2.55), (x - .16, .06, 2.2), (x - .06, .06, 1.75)], .024)
    greeble(p, (x + .02, .135, 2.15), BACK, .16, .5, 11, k=9)
    for z in (1.98, 2.06, 2.14): p.box((.215, .245, .022), (x + .022, -.025, z), mat='steel', bev=.005)
    p = l('thigh_armor_L', 'legT_L', (x, -.12, 2.60))
    plate(p, [(-.115, .33), (.06, .38), (.145, .26), (.12, -.17), (.055, -.29), (-.05, -.27), (-.115, -.10)], .075, (x, -.145, 2.30), (.12, -1, .04), mat='paint2', inner='paint', inset=.84, k=.66)
    plate(p, [(-.10, .25), (.10, .29), (.13, .10), (.06, -.24), (-.06, -.24), (-.12, .02)], .05, (x - .115, -.01, 2.30), (-1, -.15, 0), mat='paint', inset=.88)
    glow(p, (x + .135, -.06, 2.02), (1, -.35, 0), .10, .13, bars=4)

    x, y = J['legS_L'][0], J['legS_L'][1]
    p = l('knee_L', 'legS_L')
    joint(p, (x, y, 1.60), .150, .30)
    plate(p, sym([(.055, .235), (.115, .14), (.125, -.03), (.06, -.17)]), .085, (x, y - .125, 1.63), (0, -1, .16), mat='paint2', inset=.72, inner='paint', k=.5)
    p = l('shin_frame_L', 'legS_L')
    leg = lambda z: y + (1.60 - z) / 1.2 * .17
    loft(p, [(.44, octa(.15, .17, x=x, y=leg(.44))), (.62, octa(.19, .22, x=x, y=leg(.62))), (1.05, octa(.26, .32, x=x, y=leg(1.05))), (1.40, octa(.25, .28, x=x, y=leg(1.4))), (1.50, octa(.16, .18, x=x, y=leg(1.5)))], 'dark', .012)
    p.piston((x - .09, .22, 1.42), (x - .06, .235, .50), .042); p.piston((x + .07, .22, 1.42), (x + .06, .235, .50), .042); greeble(p, (x, .20, 1.05), (0, 1, .1), .22, .55, 12, k=12, d=.05)
    p.hose([(x - .14, .02, 1.45), (x - .20, .10, 1.1), (x - .10, .18, .60)], .024)
    p = l('shin_armor_L', 'legS_L', (x, y - .1, 1.45))                                     # keeled greave, widest under the knee
    keel = lambda w, d, z, dy=0: (z, [(x - w, leg(z) - .02 + dy), (x - w * .92, leg(z) - d * .62 + dy), (x - .028, leg(z) - d + dy), (x + .028, leg(z) - d + dy), (x + w * .92, leg(z) - d * .62 + dy), (x + w, leg(z) - .02 + dy)])
    loft(p, [keel(.10, .20, .50), keel(.135, .235, .64), keel(.185, .30, 1.10), keel(.175, .285, 1.36), keel(.115, .235, 1.47)], 'paint', .012)
    loft(p, [keel(.055, .235, .56), keel(.075, .275, .70), keel(.10, .335, 1.10), keel(.075, .315, 1.32), keel(.045, .275, 1.40)], 'paint2', .010)
    glow(p, (x - .160, leg(.98) - .185, .98), (-1, -.62, 0), .085, .20, bars=5); glow(p, (x + .160, leg(.98) - .185, .98), (1, -.62, 0), .085, .20, bars=5)
    p = l('calf_L', 'legS_L', (x - .1, .1, 1.4))
    plate(p, [(-.15, .34), (.10, .38), (.20, .12), (.13, -.34), (-.05, -.38), (-.17, -.05)], .055, (x - .165, .13, 1.06), (-1, .10, 0), mat='paint', inset=.88, inner='dark', k=.6)
    plate(p, sym([(.085, .30), (.135, .10), (.075, -.33)]), .055, (x, .285, 1.12), (0, 1, .10), mat='paint2', inset=.85)

    # ---------------- ankle and foot: narrow ankle, split toes, heel spurs
    x, y = J['foot_L'][0], J['foot_L'][1]
    p = l('ankle_L', 'foot_L')
    joint(p, (x, y, .40), .098, .20); p.cyl((x, y, .40), (x, y - .03, .20), .075, 'dark', seg=12)
    for k in (-1, 1): p.piston((x + k * .105, y - .20, .19), (x + k * .085, y - .05, .50), .026); p.piston((x + k * .07, y + .20, .16), (x + k * .06, y + .06, .47), .024)
    p = l('foot_L', 'foot_L', (x, y, .25))
    side = lambda pts, w, xx, m, ins=.9, b=.012: p.prism(pts, w, M.Translation((xx - w / 2, 0, 0)) @ basis(OUT, UP), m, b, inset=ins)
    side([(y - .40, .03), (y + .16, .03), (y + .17, .13), (y + .06, .235), (y - .12, .245), (y - .38, .13)], .235, x, 'dark', 1.0)
    p = l('toes_L', 'foot_L', (x, y - .36, .10))
    for k, w in ((-1, .118), (1, .118)):
        xx = x + k * .068
        side([(y - .74, .0), (y - .26, .0), (y - .22, .11), (y - .30, .215), (y - .46, .175), (y - .73, .055)], w, xx + k * .006, 'steel', 1.0)
        side([(y - .70, .055), (y - .27, .10), (y - .20, .20), (y - .29, .265), (y - .47, .225), (y - .70, .10)], w * .84, xx + k * .012, 'paint', 1.0, .016)
    p.box((.030, .30, .10), (x, y - .42, .11), mat='black', bev=.006)
    p = l('instep_L', 'foot_L', (x, y - .1, .3))
    loft(p, [(0, octa(.26, .30, c=.35)), (.055, octa(.20, .20, c=.35, y=.02))], 'paint2', .012, M.Translation((x, y - .215, .245)) @ rot(24))
    glow(p, (x, y - .265, .292), (0, -.42, 1), .11, .07, BACK, bars=3)
    for k in (-1, 1): plate(p, [(-.17, .10), (.03, .14), (.17, .04), (.15, -.09), (-.15, -.10)], .045, (x + k * .118, y - .02, .145), (k, 0, .22), mat='paint', inset=.86, bolt=[(0, .02)])
    p = l('heel_L', 'foot_L', (x, y + .14, .16))
    for k in (-1, 1):
        old = p.xf; p.xf = M.Translation((x + k * .062, y + .10, 0)) @ rot(0, 0, k * -14)
        p.prism([(0, .06), (.05, .19), (.17, .15), (.33, .0), (.24, .0), (.12, .05)], .062, M.Translation((-.031, 0, 0)) @ basis(OUT, UP), 'steel', .008); p.xf = old
    plate(p, sym([(.075, .11), (.09, .0), (.045, -.07)]), .05, (x, y + .155, .175), (0, 1, .35), mat='paint2', inset=.82)

    # ---------------- arm: thin upper arm, heavy forearm
    x, y = J['armU_L'][0], J['armU_L'][1]
    p = l('shoulder_L', 'armU_L')
    joint(p, (x, y, 4.28), .185, .22, (0, 1, 0)); p.cyl((x - .16, y, 4.28), (x + .13, y, 4.28), .125, 'dark', seg=16)
    p = l('upper_arm_L', 'armU_L')
    loft(p, [(3.52, octa(.16, .19, x=x + .03, y=y + .01)), (3.80, octa(.19, .23, x=x + .015, y=y)), (4.08, octa(.20, .23, x=x, y=y)), (4.18, octa(.15, .17, x=x, y=y))], 'dark', .012)
    p.piston((x + .02, y + .15, 4.14), (x + .03, y + .11, 3.50), .034); p.piston((x - .10, y + .02, 4.12), (x - .08, y + .02, 3.50), .028); p.hose([(x + .06, y - .12, 4.12), (x + .10, y - .15, 3.85), (x + .05, y - .10, 3.52)], .022)
    for i in range(3): p.box((.20, .235, .020), (x + .018, y, 3.64 + i * .055), mat='steel', bev=.004)
    plate(p, [(-.10, .16), (.06, .19), (.125, .06), (.07, -.17), (-.06, -.17), (-.115, .0)], .055, (x + .015, y - .115, 3.92), (.10, -1, 0), mat='paint2', inset=.84, inner='paint', k=.6)
    x, y = J['armF_L'][0], J['armF_L'][1]
    p = l('elbow_L', 'armF_L')
    joint(p, (x, y, 3.42), .128, .235); plate(p, sym([(.05, .15), (.085, .03), (.045, -.13)]), .06, (x, y + .10, 3.42), BACK, mat='paint2', inset=.72)
    p = l('forearm_frame_L', 'armF_L')
    loft(p, [(2.56, octa(.17, .18, x=x, y=y - .05)), (2.72, octa(.22, .25, x=x, y=y - .04)), (3.12, octa(.29, .33, x=x, y=y)), (3.30, octa(.24, .27, x=x, y=y)), (3.38, octa(.15, .17, x=x, y=y))], 'dark', .012)
    greeble(p, (x - .13, y, 3.0), (-1, 0, -.1), .2, .4, 21, k=9); greeble(p, (x, y + .15, 2.98), BACK, .18, .5, 22, k=9)
    p.piston((x - .08, y + .15, 3.28), (x - .05, y + .07, 2.60), .028)
    p = l('forearm_armor_L', 'armF_L', (x, y, 3.3))
    plate(p, [(-.13, .33), (.10, .37), (.165, .20), (.125, -.24), (.05, -.37), (-.06, -.35), (-.14, -.05)], .070, (x, y - .165, 2.98), (.05, -1, -.10), mat='paint', inset=.84, inner='paint2', k=.55)
    glow(p, (x - .005, y - .222, 2.70), (.05, -1, -.10), .085, .10, bars=3)
    x, y = J['hand_L'][0], J['hand_L'][1]
    p = l('wrist_L', 'hand_L'); p.cyl((x, y, 2.60), (x, y, 2.46), .075, 'steel', seg=14).ring((x, y, 2.545), (x, y, 2.515), .098, .06, 'dark', seg=16)
    p = l('hand_L', 'hand_L')
    loft(p, [(2.225, octa(.095, .20, x=x, y=y)), (2.30, octa(.115, .235, x=x, y=y)), (2.44, octa(.10, .19, x=x, y=y)), (2.47, octa(.07, .13, x=x, y=y))], 'dark', .010)
    plate(p, [(-.095, .08), (.095, .08), (.11, -.07), (-.11, -.07)], .030, (x + .050, y, 2.35), OUT, mat='paint2', inset=.86)
    p = l('fingers_L', 'hand_L', (x, y, 2.24))
    def finger(o, a, ls, w, yaw=0, first=0):
        old = p.xf; q = M.Translation(o) @ rot(0, 0, yaw) @ rot(0, first, 0)
        for i, k in enumerate(ls):
            q = q @ rot(0, a, 0); p.xf = q; p.cyl((0, -w * .55, 0), (0, w * .55, 0), w * .56, 'steel', seg=10, bev=.003); p.box((w * .95, w * .86, k * .86), (0, 0, -k * .5), mat=['dark', 'paint2', 'steel'][i], bev=.007, taper=(1, 1)); q = q @ M.Translation((0, 0, -k))
        p.xf = old
    for i in range(4): finger((x + .005, y - .090 + i * .060, 2.225), 15, ([.110, .085, .070], [.120, .095, .075], [.115, .09, .07], [.095, .07, .06])[i], .044)
    finger((x - .035, y - .115, 2.36), 14, [.10, .085, .065], .048, yaw=-62, first=20)
    return L, C


def blaster():
    """slim gun carried along the outside of the right forearm; folds into the forearm"""
    x, y = -J['armF_L'][0], J['armF_L'][1]; X = x - .150; Y = y + .005
    p = Part('blaster_R', 'armF_R', 'r'); p.robDep = M.Translation((-.215, 0, -.16)); p.pivot = (x - .15, y, 3.22)
    loft(p, [(2.74, octa(.115, .15, x=X, y=Y)), (2.80, octa(.145, .19, x=X, y=Y)), (3.16, octa(.155, .21, x=X, y=Y)), (3.25, octa(.10, .14, x=X, y=Y))], 'dark', .012)
    plate(p, [(-.075, .20), (.05, .23), (.085, .10), (.06, -.20), (-.06, -.20), (-.085, 0)], .035, (X - .070, Y, 3.0), (-1, 0, 0), mat='paint', inset=.86)
    p.ring((X, Y, 2.76), (X, Y, 2.40), .062, .042, 'steel', seg=18, mi='core').ring((X, Y, 2.46), (X, Y, 2.37), .080, .045, 'dark', seg=18, mi='core')
    for i in range(3): p.ring((X, Y, 2.70 - i * .06), (X, Y, 2.675 - i * .06), .076, .05, 'paint2', seg=18)
    p.cyl((X, Y + .085, 2.60), (X, Y + .085, 2.78), .024, 'dark', seg=10); p.box((.10, .10, .10), (X + .09, Y, 3.12), mat='steel').box((.10, .08, .08), (X + .09, Y, 2.86), mat='steel')
    p.box((.018, .035, .20), (X - .095, Y - .015, 2.98), mat='core', bev=.004, bmat='core')
    return p


# ------------------------------------------------------------------ car panels
def panels():
    L, C = [], []
    def v(name, bone, piv, side=True, **k): p = Part(name, bone, 'v', **k); p.pivot = piv; (L if side else C).append(p); return p
    K = dict(th=.032, angle=30, bev=.010)

    # hood: two leaves, angled across the chest
    p = v('hood_front_L', 'spine', (.42, -1.95, .74)); p.patch(B, -1.955, -1.405, 3.02, 4.985, 5, 7, **K)
    p.box((.05, .42, .014), (.11, -1.68, .969), (10, 0, 0), 'paint2', .005); p.vent((.50, -1.60, .957), .20, .15, rot(9, 6), n=4, d=.03, mat='core', slat='dark')
    p.to((.430, -.405, 3.985), UP, FWD, (.50, -1, -.12), (.32, -.0, 1))
    p = v('hood_rear_L', 'spine', (.42, -.84, .95)); p.patch(B, -1.395, -.84, 3.02, 4.985, 5, 7, **K); p.box((.05, .42, .014), (.11, -1.12, 1.052), (8, 0, 0), 'paint2', .005)
    p.to((.40, .425, 4.13), UP, FWD, (.22, 1, .05), (-.10, 0, 1))

    # headlight unit: chest optics
    p = v('headlight_L', 'spine', (.40, -2.05, .60)); T = M.Translation((0, -2.105, 0)) @ rot(90)
    p.patch(B, -2.12, -1.965, 1.92, 4.985, 2, 12, **K); p.prism([(.004, .550), (.800, .550), (.805, .57), (.735, .712), (.42, .770), (.004, .79)], .035, T, 'paint', .008)
    p.prism([(.27, .592), (.770, .586), (.768, .632), (.70, .706), (.33, .696)], .030, M.Translation((0, -2.13, 0)) @ rot(90), 'black', .006)
    p.prism([(.31, .611), (.750, .605), (.746, .630), (.685, .687), (.36, .679)], .014, M.Translation((0, -2.155, 0)) @ rot(90), 'lamp', .003, bmat='lamp')
    p.prism([(.33, .636), (.73, .631), (.73, .641), (.34, .647)], .010, M.Translation((0, -2.166, 0)) @ rot(90), 'black', .001)
    p.box((.22, .03, .075), (.13, -2.145, .655), mat='black', bev=.006)
    for i in range(3): p.box((.21, .02, .012), (.13, -2.158, .633 + i * .022), (12, 0, 0), 'steel', .002)
    p.to((.435, -.455, 4.325), FWD, UP, (.46, -1, .14), (.17, .06, 1))
    # front bumper: two leaves with a seam along the grille, so the forearm can open over the blaster
    lo = v('bumper_lower_L', 'armF_L', (.70, -2.0, .24)); lo.patch(B, -2.12, -1.965, .04, 1.0, 2, 4, **K); lo.prism([(.004, .225), (.665, .225), (.775, .36), (.777, .374), (.004, .374)], .04, T, 'paint2', .008); lo.box((.50, .035, .065), (.27, -2.15, .328), mat='black', bev=.006); [lo.box((.49, .03, .011), (.27, -2.168, .312 + i * .030), (12, 0, 0), 'steel', .002) for i in range(2)]
    up = v('bumper_upper_L', 'armF_L', (.70, -2.0, .54)); up.patch(B, -2.12, -1.965, 1.06, 1.90, 2, 4, **K); up.prism([(.004, .384), (.779, .384), (.797, .540), (.004, .540)], .04, T, 'paint2', .008); up.box((.50, .035, .045), (.27, -2.15, .412), mat='black', bev=.006).box((.49, .03, .011), (.27, -2.168, .412), (12, 0, 0), 'steel', .002).box((.12, .03, .035), (.66, -2.15, .455), (0, 0, 0), 'core', .005, bmat='core')
    for p in (lo, up): p.to((1.275, .07, 2.99), FWD, OUT, (1, .06, .05), (.06, 0, 1), anchor=(.40, -2.075, .38))
    hatch(up, lo)

    # wheels and arches
    arch = lambda y, r=.395: [((.5, y, WR), (1.3, y, WR), r)]
    p = v('fender_front_L', 'armU_L', (.85, -.82, .85)); p.patch(B, -1.955, -.835, .04, 2.98, 16, 9, .032, cuts=arch(FA), angle=30, bev=.010)
    p.box((.014, .16, .05), (.930, -.90, .60), mat='black', bev=.004).box((.016, .14, .012), (.934, -.90, .60), mat='core', bev=.002, bmat='core')
    p.to((1.225, .13, 4.33), OUT, FWD, (1, .22, -.10), (.02, -.55, 1))
    w = v('wheel_front_L', 'armU_L', (.80, FA, WR), wheel=0); w.wheel((.80, FA, WR), WR, WW, spokes=5, acc='steel'); w.T = p.T.copy()
    p = v('quarter_L', 'legS_L', (.85, 1.05, .6)); p.patch(B, 1.055, 1.99, .04, 2.98, 14, 9, .032, cuts=arch(RA), angle=30, bev=.010)
    p.box((.014, .20, .022), (.925, 1.84, .70), mat='core', bev=.003, bmat='core')
    p.to((.645, .165, 1.10), OUT, BACK, (1, .06, .02), (.0, .10, 1))
    w = v('wheel_rear_L', 'legS_L', (.80, RA, WR), wheel=1); w.wheel((.80, RA, WR), WR, WW, spokes=5, acc='steel'); w.T = p.T.copy()

    # doors: front pair folds back over the hips, rear pair stands up behind the shoulders
    for n, a, b in (('front', -.82, .235), ('rear', .25, 1.04)):
        p = v(f'door_{n}_L', 'pelvis' if n == 'front' else 'spine', (.90, a, .60)); p.patch(B, a, b, 1.02, 2.98, 8, 6, .040, angle=30, bev=.010, cuts=arch(RA) if n == 'rear' else ())
        p.box((.016, .15, .024), (.916, b - .17, .830), mat='paint2', bev=.005); p.box((.014, b - a - .12, .030), (.912, (a + b) / 2 - (.05 if n == 'rear' else 0), .44), mat='paint2', bev=.004)
        p.box((.05, b - a - .2, .42), (.855, (a + b) / 2, .60), mat='dark', bev=.01).cyl((.83, a + .05, .45), (.83, a + .05, .80), .022, 'steel', seg=10)
        if n == 'front':
            p.box((.17, .10, .10), (1.00, -.62, 1.045), (0, 0, 8), 'paint', .018, taper=(.85, .8)).box((.13, .05, .04), (.90, -.61, 1.005), (0, -24, 0), 'dark', .008)
            p.to((.735, .165, 2.36), OUT, FWD, (1, .30, .10), (-.13, .04, 1))
        else: p.to((.665, .60, 4.70), OUT, BACK, (.32, 1, .10), (.52, .10, 1))
        q = v(f'window_{n}_L', p.bone, (.85, a, .93)); q.patch(B, a + (.10 if n == 'front' else 0), b if n == 'front' else 1.42, 3.04, 3.93, 8, 2, .022, mat='glass', bev=.004)
        q.to(*(((.640, .16, 2.40), (.87, 0, .5), FWD, (1, .30, .10), (-.13, .04, 1)) if n == 'front' else ((.50, .54, 4.36), (.87, 0, .5), BACK, (.32, 1, .10), (.52, .10, 1))))
    for n, a, b in (('front', -.82, .105), ('rear', .12, 1.04)):
        p = v(f'sill_{n}_L', 'legT_L' if n == 'front' else 'armF_L', (.86, a, .27)); p.patch(B, a, b, .04, .98, 7, 2, .04, mat='paint2', bev=.008)
        p.to(*(((.545, -.075, 2.18), OUT, FWD, (1, -.45, 0), (.0, 0, 1)) if n == 'front' else ((1.02, .245, 2.96), OUT, FWD, (.1, 1, 0), (0, -.08, 1))))

    # greenhouse, hatch and tail
    p = v('pillar_L', 'spine', (.75, 1.45, 1.05)); p.patch(B, 1.435, 1.60, 3.02, 3.95, 3, 3, .03, bev=.008); p; p.to((.56, .30, 3.62), (.87, 0, .5), UP, (.8, 1, 0), UP)
    p = v('windshield_L', 'spine', (.4, -.82, .97)); p.patch(B, -.80, -.13, 3.05, 4.985, 5, 6, .022, mat='glass', bev=.004, cz=.7); p.to((.30, .475, 3.70), (0, -.5, .85), FWD, (.30, 1, -.10), (-.12, 0, 1))
    for n, a, b in (('front', -.115, .70), ('rear', .715, 1.56)):
        p = v(f'roof_{n}_L', 'spine' if n == 'front' else 'pelvis', (.3, a, 1.42)); p.patch(B, a, b, 3.96, 4.985, 6, 4, .034, angle=30, bev=.009)
        p.to(*(((.31, .545, 4.02), UP, FWD, (.10, 1, .02), (-.08, 0, 1)) if n == 'front' else ((.27, .30, 2.52), UP, FWD, (.25, 1, .05), (-.05, .05, 1))))
        if n == 'rear': p.box((.57, .17, .026), (.29, 1.605, 1.352), (-9, 0, 0), 'paint', .008).box((.02, .10, .06), (.40, 1.55, 1.335), (0, 0, 0), 'dark', .004)
    p = v('hatch_L', 'pelvis', (.3, 1.60, 1.33)); p.patch(B, 1.575, 2.03, 3.02, 4.985, 5, 6, .030, mat='glass', bev=.006, cz=.7)
    p.to((.27, .25, 2.55), (0, .6, .8), BACK, (.25, 1, .05), (-.05, .05, 1))
    p = v('taillight_L', 'spine', (.4, 2.05, .85)); T = M.Translation((0, 2.075, 0)) @ rot(90); p.patch(B, 2.0, 2.05, 1.6, 4.985, 2, 12, **K)
    p.prism([(.004, .60), (.855, .60), (.86, .74), (.805, .935), (.565, 1.005), (.004, 1.025)], .035, T, 'paint', .010); p.prism([(.30, .79), (.835, .77), (.815, .835), (.76, .87), (.32, .85)], .030, M.Translation((0, 2.092, 0)) @ rot(90), 'black', .005); p.prism([(.33, .805), (.815, .787), (.80, .820), (.74, .85), (.35, .835)], .014, M.Translation((0, 2.103, 0)) @ rot(90), 'tail', .002, bmat='tail')
    p.to((.45, .34, 4.47), BACK, UP, (.15, 1, .3), (0, -.2, 1))
    p = v('bumper_rear_L', 'legS_L', (.4, 2.05, .4)); p.patch(B, 2.0, 2.05, .04, 1.58, 2, 6, **K); p.prism([(.004, .285), (.755, .285), (.85, .42), (.855, .59), (.004, .59)], .045, T, 'paint2', .010); p.box((.42, .03, .10), (.25, 2.085, .37), mat='black', bev=.006).ring((.60, 2.06, .345), (.60, 2.12, .345), .045, .032, 'steel', mi='black')
    p.to((.41, .335, .98), BACK, OUT, (0, 1, .10), (0, -.08, 1))
    return L, C


VEH = dict(pelvis=((0, .62, .62), 0), spine=((0, .50, .60), 0), head=((0, -.72, .62), 0), armU_L=((.60, -.42, .62), 0), armF_L=((.56, -.15, .52), 0), hand_L=((.50, .55, .48), 0),
           legT_L=((.37, .55, .60), 0), legS_L=((.37, .72, .56), 0), foot_L=((.36, 1.08, .52), 90))


def bones():
    b = {}; PR = rot(90)
    for n, p in J.items():
        base = n.split('_')[0]; par = PAR.get(base)
        for sd, k in ((('_L', 1), ('_R', -1)) if n.endswith('_L') else (('', 1),)):
            pp = None if not par else par + (sd if par + '_L' in J else '')
            vp = VEH.get(n, ((0, 0, 0), 0))[0]
            b[base + sd] = (pp, M.Translation((p[0] * k, p[1], p[2])), M.Translation((vp[0] * k, vp[1], vp[2])) @ PR @ rot(VEH.get(n, (0, 0))[1]) if par else M.Identity(4))
    return b


def build():
    L, C = frame(); l2, c2 = panels(); L += l2; C += c2
    R = [p.mirror() for p in L]
    for p in L: p.robDep = None      # only the right arm carries a gun
    return C + L + R + [blaster()], bones()
