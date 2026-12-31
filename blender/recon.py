"""RECON: electric-blue sportbike, 2.8 m, and the slender 3.7 m assassin that folds out of it. Original design.
Forks are the forearms, the rear wheel splits into two calf halves, the front wheel is the back turbine."""
from kit import *
from scout import octa, loft, plate, sym, glow, greeble, joint, swing, PAR

S = .68      # the robot frame is drawn at 5.4 m and scaled down; bike panels are drawn life size
UP, FWD, OUT, BACK, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)
B = Loft({
    -1.36: [(.012, .800), (.030, .815), (.038, .840), (.022, .868), (0, .875)],
    -1.14: [(.110, .700), (.180, .765), (.200, .850), (.115, .975), (0, 1.010)],
    -0.82: [(.170, .560), (.268, .690), (.285, .850), (.165, 1.060), (0, 1.115)],
    -0.50: [(.165, .390), (.275, .580), (.298, .810), (.185, 1.090), (0, 1.170)],
    -0.15: [(.150, .245), (.262, .440), (.285, .750), (.190, 1.050), (0, 1.140)],
    0.20: [(.135, .235), (.225, .400), (.240, .690), (.165, .920), (0, .970)],
    0.52: [(.095, .620), (.150, .690), (.178, .770), (.140, .865), (0, .885)],
    0.95: [(.060, .850), (.115, .890), (.142, .945), (.098, 1.005), (0, 1.020)],
    1.40: [(.010, 1.160), (.026, 1.172), (.032, 1.190), (.018, 1.212), (0, 1.218)]})
FA, RA, WR = -1.0, 1.0, .40

J = dict(root=(0, 0, 0), pelvis=(0, 0, 2.95), spine=(0, 0, 3.12), head=(0, -.02, 4.68),
         armU_L=(.66, .04, 4.32), armF_L=(.69, .06, 3.50), hand_L=(.69, .0, 2.62),
         legT_L=(.295, 0, 2.88), legS_L=(.325, -.05, 1.70), foot_L=(.325, .15, .46))
fl = lambda k, pts: pts if k > 0 else [(-x, y) for x, y in pts][::-1]


def frame():
    L, C = [], []
    def l(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; L.append(p); return p
    def c(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; C.append(p); return p

    # ---------------- head: hooded helm, one wide slit visor, blank blade mask
    H = lambda z: z + 4.68
    p = c('neck', 'spine', (0, .02, 4.46)); p.cyl((0, .07, 4.36), (0, .0, 4.80), .062, 'dark', seg=14)
    for i in range(6): p.ring((0, .062 - i * .010, 4.44 + i * .05), (0, .060 - i * .010, 4.460 + i * .05), .078, .055, 'steel', seg=16)
    for k in (-1, 1): p.piston((k * .11, .10, 4.42), (k * .065, .05, 4.80), .018)
    p = c('head', 'head')
    loft(p, [(H(.08), octa(.13, .17, y=-.02)), (H(.20), octa(.22, .27, y=-.01)), (H(.42), octa(.25, .32)), (H(.54), octa(.17, .24, y=.03))], 'dark')
    loft(p, [(H(.10), octa(.18, .10, y=.145)), (H(.26), octa(.285, .22, y=.10)), (H(.395), octa(.315, .32, y=.065)), (H(.425), octa(.320, .43, y=.015, front=.50)), (H(.52), octa(.255, .40, y=.055, front=.42)), (H(.605), octa(.10, .26, y=.13, front=.4))], 'paint', .009)      # hood
    p.prism([(-.225, .425), (-.06, .545), (.13, .625), (.34, .625), (.29, .520), (.20, .46), (-.10, .44)], .036, M.Translation((-.018, 0, H(0))) @ basis(OUT, UP), 'paint2', .006)      # centre ridge
    p.prism([(-.05, .545), (.13, .620), (.13, .632), (-.05, .557)], .012, M.Translation((-.006, 0, H(0))) @ basis(OUT, UP), 'core', .002, bmat='core')
    p.box((.262, .06, .075), (0, -.150, H(.352)), mat='black', bev=.005)
    for k in (-1, 1):
        p.prism(fl(k, [(.0, -.018), (.142, .026), (.150, .044), (.0, .008)]), .020, M.Translation((0, -.180, H(.352))) @ basis((k * .10, -1, .06), UP), 'core', .002, bmat='core')      # visor
        p.prism(fl(k, [(0, -.012), (.150, .050), (.165, .100), (.0, .048)]), .055, M.Translation((0, -.155, H(.376))) @ basis((0, -1, .22), UP), 'paint', .007, inset=.94)      # brow
        loft(p, [(H(.02), [(k * .040, -.200), (k * .058, -.190), (k * .072, -.12), (k * .055, -.12)]), (H(.16), [(k * .085, -.200), (k * .118, -.175), (k * .142, -.02), (k * .105, -.02)]), (H(.31), [(k * .118, -.168), (k * .150, -.145), (k * .166, .05), (k * .122, .05)]), (H(.40), [(k * .128, -.120), (k * .152, -.105), (k * .164, .05), (k * .128, .05)])], 'paint', .006)      # long cheek blades
        p.cyl((k * .13, .06, H(.31)), (k * .180, .06, H(.31)), .050, 'steel', seg=18).ring((k * .176, .06, H(.31)), (k * .192, .06, H(.31)), .042, .024, 'dark', seg=16, mi='core')
        p.prism([(-.04, -.028), (.02, .035), (.26, .085), (.46, .200), (.27, .010), (.06, -.036)], .016, M.Translation((k * .172 - .008, .07, H(.32))) @ rot(0, 0, k * -9) @ basis(OUT, UP), 'paint2', .004)      # swept sensor blade
        p.prism([(.10, .060), (.40, .168), (.40, .176), (.10, .070)], .020, M.Translation((k * .172 - .010, .07, H(.32))) @ rot(0, 0, k * -9) @ basis(OUT, UP), 'core', .001, bmat='core')
    loft(p, [(H(.035), octa(.075, .10, y=-.140, front=.5)), (H(.13), octa(.165, .15, y=-.118, front=.36)), (H(.235), octa(.215, .17, y=-.110, front=.30)), (H(.325), octa(.215, .13, y=-.100, front=.40))], 'steel', .006)      # mask
    for k in (-1, 1): p.box((.052, .012, .008), (k * .050, -.176, H(.150)), (0, k * 32, k * 30), 'black', .001).box((.044, .012, .008), (k * .044, -.170, H(.118)), (0, k * 32, k * 30), 'black', .001)

    # ---------------- torso: small rib cage, wasp waist
    p = c('chest_frame', 'spine', (0, 0, 3.75))
    loft(p, [(3.66, octa(.46, .34)), (3.88, octa(.64, .44)), (4.20, octa(.78, .46, y=.01)), (4.42, octa(.70, .38, y=.04)), (4.50, octa(.34, .28, y=.06))], 'dark', .012)
    greeble(p, (0, .23, 4.02), BACK, .55, .55, 6, k=20, d=.04)
    for k in (-1, 1):
        greeble(p, (k * .27, 0, 3.95), (k, 0, -.55), .30, .28, 8, k=9); p.cyl((k * .32, .04, 4.32), (k * .42, .04, 4.32), .082, 'dark', seg=16)
        for i in range(3): p.ring((k * (.345 + i * .030), .04, 4.32), (k * (.360 + i * .030), .04, 4.32), .102, .07, 'steel', seg=18)
        p.piston((k * .24, .14, 3.80), (k * .37, .14, 4.20), .026)
        plate(p, fl(k, [(-.03, .17), (.13, .20), (.17, .04), (.05, -.20), (-.03, -.14)]), .042, (k * .15, -.175, 3.80), (k * .45, -1, -.34), mat='paint2', inset=.86)      # carbon ribs
        for i in range(3): p.box((.13, .016, .014), (k * .19, -.228 + i * .012, 3.86 - i * .062), (0, k * 26, k * -22), 'core', .002, bmat='core')
    p = c('collar', 'spine', (0, 0, 4.46))
    for k in (-1, 1): plate(p, fl(k, [(.0, .03), (.20, .13), (.30, .07), (.23, -.08), (.03, -.13)]), .045, (k * .09, -.05, 4.495), (k * .30, -.42, 1), BACK, 'paint2', inset=.88)
    p = c('core', 'spine', (0, -.25, 4.20)); hx = lambda r: sym([(r * .55, r * 1.15), (r, r * .35), (r * .55, -r * 1.35)]); T = M.Translation((0, -.20, 4.21)) @ basis((0, -1, .10), UP)
    p.prism(hx(.112), .10, T, 'dark', .009).prism(hx(.090), .125, T, 'steel', .007).prism(hx(.066), .012, M.Translation((0, -.322, 4.222)) @ basis((0, -1, .10), UP), 'core', .002, bmat='core')
    p = c('waist', 'spine', (0, 0, 3.12)); p.cyl((0, .05, 3.0), (0, .05, 3.76), .078, 'dark', seg=14)
    for i in range(6):
        z = 3.10 + i * .096; w = .31 + (i - 1.5) ** 2 * .006
        loft(p, [(z - .036, octa(w * .90, .27, y=.0)), (z + .010, octa(w, .32, y=.0)), (z + .032, octa(w * .9, .26))], 'paint2' if i % 2 else 'dark', .006)
        for k in (-1, 1): plate(p, fl(k, [(.006, -.034), (.008, .024), (.110, .044), (.100, -.010)]), .026, (0, -.150, z), (k * .30, -1, 0), mat='paint' if i % 2 == 0 else 'steel', inset=.88, bev=.004)
    for k in (-1, 1): p.piston((k * .19, .0, 3.04), (k * .25, -.02, 3.76), .026); p.piston((k * .12, .17, 3.04), (k * .18, .17, 3.76), .026); p.hose([(k * .15, -.13, 3.06), (k * .215, -.16, 3.34), (k * .19, -.15, 3.70)], .015); p.hose([(k * .17, .10, 3.04), (k * .25, .10, 3.38), (k * .27, .06, 3.80)], .018)
    p = c('pelvis', 'pelvis', (0, 0, 2.95))
    loft(p, [(2.72, octa(.18, .24)), (2.84, octa(.32, .31)), (2.99, octa(.48, .34)), (3.08, octa(.40, .30))], 'dark', .011); p.cyl((-.29, 0, 2.88), (.29, 0, 2.88), .068, 'steel', seg=16)
    plate(p, sym([(.045, .13), (.150, .17), (.135, .05), (.045, -.20), (.012, -.34)]), .070, (0, -.145, 2.91), (0, -1, -.14), mat='paint', inner='paint2', inset=.80, k=.62)
    p.prism(sym([(.030, .040), (.008, -.090)]), .012, M.Translation((0, -.236, 2.920)) @ basis((0, -1, -.14), UP), 'core', .002, bmat='core')
    for k in (-1, 1): plate(p, fl(k, [(-.10, .04), (.09, .15), (.17, .13), (.07, -.10), (-.05, -.13)]), .045, (k * .245, -.120, 3.05), (k * .7, -1, .12), mat='paint2', inset=.86)

    # ---------------- leg
    x = J['legT_L'][0]
    p = l('thigh_frame_L', 'legT_L'); joint(p, (x + .03, 0, 2.88), .150, .21)
    loft(p, [(1.82, octa(.21, .22, x=x + .028, y=-.045)), (1.94, octa(.255, .265, x=x + .026, y=-.04)), (2.24, octa(.275, .30, x=x + .018, y=-.02)), (2.64, octa(.255, .31, x=x + .005)), (2.80, octa(.18, .21, x=x))], 'dark', .010)
    p.piston((x + .09, .155, 2.68), (x + .09, .10, 1.84), .032); p.piston((x - .06, .160, 2.66), (x - .02, .10, 1.84), .028); p.hose([(x - .13, .05, 2.70), (x - .165, .05, 2.34), (x - .08, .06, 1.86)], .018); greeble(p, (x + .02, .145, 2.28), BACK, .16, .5, 11, k=8)
    for z in (1.99, 2.05, 2.11): p.box((.282, .300, .016), (x + .024, -.034, z), mat='steel', bev=.004)
    plate(p, [(-.05, .34), (.07, .40), (.12, .20), (.06, -.30), (-.02, -.36), (-.09, .0)], .035, (x - .125, -.02, 2.34), (-1, -.25, 0), mat='paint2', inset=.86)      # inner thigh
    p = l('thigh_armor_L', 'legT_L', (x, -.10, 2.76)); xx = x + .015
    loft(p, [(2.02, [(xx - .060, -.165), (xx + .01, -.225), (xx + .085, -.165), (xx + .06, -.11), (xx - .04, -.11)]), (2.30, [(xx - .130, -.150), (xx + .01, -.265), (xx + .150, -.140), (xx + .13, -.03), (xx - .11, -.03)]), (2.60, [(xx - .120, -.150), (xx + .012, -.250), (xx + .155, -.130), (xx + .14, .0), (xx - .10, .0)]), (2.80, [(xx - .03, -.150), (xx + .04, -.190), (xx + .120, -.120), (xx + .10, -.04), (xx - .02, -.05)])], 'paint', .009)
    plate(p, [(-.014, .28), (.018, .32), (.034, .04), (.0, -.27), (-.030, .0)], .020, (xx + .010, -.244, 2.42), (0, -1, .04), mat='paint2', inset=.8, bev=.004); p.box((.012, .012, .20), (xx + .012, -.268, 2.36), (3, 0, 0), 'core', .001, bmat='core')
    x, y = J['legS_L'][0], J['legS_L'][1]
    p = l('knee_L', 'legS_L'); joint(p, (x, y, 1.70), .128, .28)
    loft(p, [(1.50, [(x - .050, y - .130), (x, y - .190), (x + .050, y - .130), (x + .03, y - .08), (x - .03, y - .08)]), (1.70, [(x - .105, y - .095), (x, y - .240), (x + .105, y - .095), (x + .08, y - .05), (x - .08, y - .05)]), (1.88, [(x - .066, y - .120), (x, y - .215), (x + .066, y - .120), (x + .04, y - .08), (x - .04, y - .08)]), (2.12, [(x - .008, y - .170), (x, y - .185), (x + .008, y - .170), (x + .005, y - .155), (x - .005, y - .155)])], 'paint', .007)      # knee spike
    p.prism(sym([(.008, .10), (.020, .0), (.004, -.09)]), .010, M.Translation((x, y - .236, 1.70)) @ basis((0, -1, .08), UP), 'core', .001, bmat='core')
    leg = lambda z: y + (1.70 - z) / 1.24 * .20
    p = l('shin_frame_L', 'legS_L')
    loft(p, [(.50, octa(.13, .15, x=x, y=leg(.50))), (.70, octa(.17, .20, x=x, y=leg(.70))), (1.18, octa(.225, .27, x=x, y=leg(1.18))), (1.48, octa(.215, .24, x=x, y=leg(1.48))), (1.60, octa(.14, .16, x=x, y=leg(1.60)))], 'dark', .010)
    p.piston((x - .07, .19, 1.50), (x - .05, .25, .56), .030); p.piston((x + .06, .19, 1.50), (x + .05, .25, .56), .030); greeble(p, (x, leg(1.1) + .13, 1.12), (0, 1, .15), .17, .55, 12, k=10, d=.04); p.hose([(x - .12, .0, 1.54), (x - .17, .10, 1.18), (x - .08, .18, .66)], .017)
    p = l('shin_armor_L', 'legS_L', (x, y - .1, 1.54))
    keel = lambda w, d, z: (z, [(x - w, leg(z) + .01), (x - w * .88, leg(z) - d * .50), (x - .010, leg(z) - d), (x + .010, leg(z) - d), (x + w * .88, leg(z) - d * .50), (x + w, leg(z) + .01)])
    loft(p, [keel(.072, .16, .55), keel(.112, .220, .76), keel(.150, .300, 1.24), keel(.136, .275, 1.46), keel(.072, .215, 1.60)], 'paint', .009)
    loft(p, [keel(.018, .195, .60), keel(.044, .255, .78), keel(.066, .335, 1.24), keel(.038, .300, 1.46), keel(.014, .235, 1.57)], 'paint2', .006)
    for k in (-1, 1): glow(p, (x + k * .116, leg(1.0) - .150, 1.02), (k, -.62, 0), .045, .30, bars=6)
    p = l('calf_L', 'legS_L', (x - .1, .1, 1.5)); plate(p, [(-.12, .34), (.07, .42), (.16, .12), (.10, -.36), (-.04, -.42), (-.13, -.02)], .040, (x - .118, .11, 1.16), (-1, .12, 0), mat='paint2', inset=.88, inner='paint', k=.45); plate(p, sym([(.04, .36), (.105, .14), (.035, -.40)]), .040, (x, .262, 1.20), (0, 1, .16), mat='paint2', inset=.82)

    # ---------------- foot: split toe, raised blade heel
    x, y = J['foot_L'][0], J['foot_L'][1]
    p = l('ankle_L', 'foot_L'); joint(p, (x, y, .46), .092, .19); p.cyl((x, y, .46), (x, y - .05, .22), .064, 'dark', seg=12)
    for k in (-1, 1): p.piston((x + k * .080, y - .22, .20), (x + k * .070, y - .03, .56), .020); p.piston((x + k * .050, y + .16, .20), (x + k * .05, y + .05, .54), .019)
    side = lambda p, pts, w, xx, m, b=.009, ins=1.0: p.prism(pts, w, M.Translation((xx - w / 2, 0, 0)) @ basis(OUT, UP), m, b, inset=ins)
    p = l('foot_L', 'foot_L', (x, y, .28)); side(p, [(y - .32, .03), (y - .08, .06), (y + .10, .17), (y + .05, .27), (y - .10, .285), (y - .34, .15)], .18, x, 'dark')
    p = l('toe_L', 'foot_L', (x, y - .28, .12))
    for k in (-1, 1):
        old = p.xf; p.xf = M.Translation((x + k * .058, y - .24, 0)) @ rot(0, 0, k * 5)
        loft(p, [(0, octa(.092, .06, c=.3, y=.005)), (.20, octa(.100, .10, c=.3, y=.030)), (.40, octa(.070, .07, c=.3, y=.010)), (.60, octa(.016, .02, c=.3, y=-.02))], 'steel', .006, M.Translation((0, .02, .045)) @ rot(90))
        loft(p, [(0, octa(.082, .09, c=.35, y=.09)), (.18, octa(.090, .10, c=.35, y=.098)), (.38, octa(.056, .06, c=.35, y=.058)), (.52, octa(.014, .02, c=.35, y=.012))], 'paint', .007, M.Translation((0, 0, .062)) @ rot(90)); p.xf = old
    p = l('instep_L', 'foot_L', (x, y - .1, .32)); loft(p, [(0, octa(.19, .27, c=.35)), (.05, octa(.12, .16, c=.35, y=.03))], 'paint', .010, M.Translation((x, y - .195, .260)) @ rot(33)); p.box((.016, .15, .014), (x, y - .215, .316), (33, 0, 0), 'core', .002, bmat='core')
    p = l('heel_L', 'foot_L', (x, y + .10, .22)); side(p, [(y + .02, .13), (y + .06, .27), (y + .16, .30), (y + .25, .17), (y + .27, .0), (y + .215, .0), (y + .15, .12)], .050, x, 'steel', .006); plate(p, sym([(.050, .15), (.060, .02), (.012, -.15)]), .032, (x, y + .165, .28), (0, 1, .45), mat='paint2', inset=.8)

    # ---------------- arm: the fork itself makes the forearm, this is the core it closes around
    x, y = J['armU_L'][0], J['armU_L'][1]
    p = l('shoulder_L', 'armU_L'); joint(p, (x, y, 4.32), .138, .20, (0, 1, 0)); p.cyl((x - .27, y, 4.32), (x + .10, y, 4.32), .080, 'dark', seg=16)
    p = l('upper_arm_L', 'armU_L'); loft(p, [(3.60, octa(.17, .19, x=x + .025, y=y + .01)), (3.70, octa(.215, .235, x=x + .022, y=y + .005)), (3.90, octa(.225, .25, x=x + .015, y=y)), (4.14, octa(.205, .235, x=x, y=y)), (4.24, octa(.14, .16, x=x, y=y))], 'dark', .010)
    p.piston((x + .02, y + .145, 4.20), (x + .03, y + .10, 3.58), .025); p.hose([(x + .05, y - .12, 4.18), (x + .09, y - .145, 3.92), (x + .05, y - .09, 3.60)], .016)
    for i in range(3): p.box((.240, .260, .014), (x + .020, y, 3.70 + i * .046), mat='steel', bev=.003)
    plate(p, [(-.075, .17), (.03, .23), (.105, .08), (.03, -.20), (-.03, -.18), (-.10, .0)], .045, (x + .015, y - .118, 4.00), (.15, -1, 0), mat='paint', inset=.82, inner='paint2', k=.5)
    x, y = J['armF_L'][0], J['armF_L'][1]
    p = l('elbow_L', 'armF_L'); joint(p, (x, y, 3.50), .108, .24)
    p = l('forearm_frame_L', 'armF_L'); loft(p, [(2.66, octa(.13, .15, x=x - .035, y=y - .055)), (2.84, octa(.150, .22, x=x - .045, y=y - .045)), (3.18, octa(.155, .28, x=x - .048, y=y)), (3.36, octa(.150, .24, x=x - .040, y=y)), (3.45, octa(.12, .15, x=x, y=y))], 'dark', .009)
    greeble(p, (x - .118, y, 3.06), (-1, 0, -.1), .16, .4, 21, k=7, d=.03)
    plate(p, [(-.09, .28), (.07, .34), (.12, .12), (.06, -.30), (-.05, -.30), (-.11, .0)], .032, (x - .120, y - .01, 3.05), (-1, -.05, -.08), mat='paint2', inset=.86)
    p = l('arm_blade_L', 'armF_L', (x + .115, y, 3.30))      # energy blade, hidden under the fork shroud
    old = p.xf; p.xf = M.Translation((x + .046, y - .008, 3.06))
    p.prism([(-.040, .28), (.044, .28), (.048, -.18), (.012, -.42), (-.040, -.24)], .018, M.Translation((-.009, 0, 0)) @ basis(OUT, UP), 'worn', .004)
    p.prism([(-.050, .22), (-.040, .23), (-.040, -.24), (.012, -.42), (.010, -.452), (-.052, -.25)], .010, M.Translation((-.005, 0, 0)) @ basis(OUT, UP), 'core', .001, bmat='core')
    p.box((.030, .10, .12), (0, .002, .24), mat='dark', bev=.006).box((.036, .04, .07), (0, .002, .24), mat='steel', bev=.004); p.xf = old; p.robDep = M.Translation((.064, -.005, -.66))
    x, y = J['hand_L'][0], J['hand_L'][1]
    p = l('wrist_L', 'hand_L'); p.cyl((x, y, 2.72), (x, y, 2.57), .070, 'steel', seg=14).ring((x, y, 2.665), (x, y, 2.635), .094, .06, 'dark', seg=16)
    p = l('hand_L', 'hand_L'); loft(p, [(2.36, octa(.088, .18, x=x, y=y)), (2.43, octa(.11, .22, x=x, y=y)), (2.56, octa(.095, .18, x=x, y=y)), (2.59, octa(.07, .12, x=x, y=y))], 'dark', .008); plate(p, [(-.085, .07), (.085, .09), (.095, -.06), (-.095, -.06)], .024, (x + .050, y, 2.48), OUT, mat='paint', inset=.84)
    p = l('fingers_L', 'hand_L', (x, y, 2.38))
    def finger(o, a, ls, w, yaw=0, first=0):
        old = p.xf; q = M.Translation(o) @ rot(0, 0, yaw) @ rot(0, first, 0)
        for i, k in enumerate(ls):
            q = q @ rot(0, a, 0); p.xf = q; p.cyl((0, -w * .55, 0), (0, w * .55, 0), w * .56, 'steel', seg=10, bev=.003); p.box((w * .95, w * .86, k * .86), (0, 0, -k * .5), mat=['dark', 'paint2', 'steel'][i], bev=.006, taper=(1, 1)); q = q @ M.Translation((0, 0, -k))
        p.xf = old
    for i in range(4): finger((x + .005, y - .082 + i * .055, 2.36), 15, ([.115, .095, .085], [.125, .105, .09], [.12, .10, .085], [.10, .08, .07])[i], .042)
    finger((x - .034, y - .105, 2.49), 14, [.10, .085, .07], .044, yaw=-62, first=20)
    for p in L + C:      # to life size
        p.v = [v * S for v in p.v]; p.pivot = tuple(V(p.pivot) * S)
        if p.robDep: a, q, _ = p.robDep.decompose(); p.robDep = M.Translation(a * S) @ q.to_matrix().to_4x4()
    return L, C


def tyre(p, c, r, w, half=0, fan=False):
    """slick tyre, lit rim line, swept blades. half=1 keeps only the outer (+X) half of a split wheel"""
    c = V(c); lo = 0 if half else -.5; X = lambda a: c + V((a * w, 0, 0)); seg = 44
    pr = [(r * .80, -.5), (r * .92, -.47), (r * .975, -.30), (r, -.06), (r, .06), (r * .975, .30), (r * .92, .47), (r * .80, .5)]
    if half: pr = [(r * .80, .012), (r * .995, .012)] + pr[4:]
    bm = bmesh.new(); R = [[bm.verts.new(c + V((a * w, rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg)))) for i in range(seg)] for rr, a in pr]
    for a, b in zip(R, R[1:] + R[:1]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p._add(bm, 'rubber')
    for i in range(26):      # tread cuts
        a = 2 * math.pi * i / 26
        for sx in ((1,) if half else (-1, 1)): o = p.xf; p.xf = o @ M.Translation(c) @ M.Rotation(a, 4, 'X'); p.box((w * .30, .012, .006), (sx * w * .24, 0, r * .984), (0, sx * 9, sx * 34), 'black', 0); p.xf = o
    p.ring(X(lo + .03), X(.47), r * .825, r * .73, 'paint2', seg=44, mi='dark')
    for sx in ((1,) if half else (-1, 1)): p.ring(X(sx * .455), X(sx * .50), r * .800, r * .765, 'core', seg=44, bev=0)
    if fan:
        p.cyl(X(-.10), X(.10), r * .70, 'black', seg=36)
        for sx in (-1, 1):
            for i in range(14): o = p.xf; p.xf = o @ M.Translation(c) @ M.Rotation(2 * math.pi * i / 14, 4, 'X'); p.prism([(-.020, .24 * r), (.034, .24 * r), (.075, .74 * r), (.005, .74 * r)], .009, M.Translation((sx * w * .26, 0, 0)) @ rot(0, 0, sx * 24) @ basis(OUT, UP), 'steel', .002); p.xf = o
            p.cyl(X(sx * .20), X(sx * .50), r * .27, 'paint', r2=r * .16, seg=24).ring(X(sx * .34), X(sx * .40), r * .30, r * .20, 'worn', seg=28).cyl(X(sx * .49), X(sx * .53), r * .10, 'core', seg=16, bmat='core')
    else:
        p.cyl(X(lo + .02), X(.16), r * .70, 'black', seg=36); p.cyl(X(.1), X(.44), r * .17, 'steel', seg=20).cyl(X(.43), X(.50), r * .09, 'core', seg=14, bmat='core'); p.ring(X(.18), X(.23), r * .50, r * .30, 'worn', seg=36)
        for i in range(7): o = p.xf; p.xf = o @ M.Translation(c) @ M.Rotation(2 * math.pi * i / 7, 4, 'X'); p.prism([(-.034, .12 * r), (.034, .12 * r), (.088, .76 * r), (.050, .76 * r)], w * .16, M.Translation((w * .27, 0, 0)) @ basis(OUT, UP), 'paint', .003); p.xf = o
        if half:      # the split face: locking teeth
            for i in range(12): a = 2 * math.pi * i / 12; p.box((.010, .05, .03), c + V((.004, r * .62 * math.cos(a), r * .62 * math.sin(a))), (math.degrees(a), 0, 0), 'steel', .002)
    return p


def panels():
    L, C = [], []
    def v(name, bone, piv, side=True, **k): p = Part(name, bone, 'v', **k); p.pivot = piv; (L if side else C).append(p); return p
    def to(p, pos, *a, **k): return p.to(V(pos) * S, *a, **k)
    K = dict(th=.016, gap=.004, bev=.004, angle=24, cz=.75); off = lambda d: (lambda u, w: B(u, w) + V((1, 0, .25)).normalized() * d)
    sd = lambda x: M.Translation((x, 0, 0)) @ basis(OUT, UP)      # local x = +Y, local y = up, pushes along +X

    # split nose and twin headlights: chest armour
    chest = ((.275, -.315, 4.05), (1, 0, .10), FWD, (.38, -1, .16), (-.46, -.14, -1))
    p = v('fairing_front_L', 'spine', (.16, -.82, .98)); p.patch(B, -1.36, -.825, 1.0, 3.30, 7, 6, **K)
    p.patch(off(.004), -1.17, -.93, 1.10, 1.62, 5, 2, **{**K, 'mat': 'black', 'th': .010})
    for i in range(3): p.patch(off(.009), -1.10 + i * .055, -1.075 + i * .055, 1.16, 1.56, 1, 2, **{**K, 'mat': 'core', 'th': .008, 'gap': 0, 'bev': 0})
    to(p, *chest)
    q = v('headlight_L', 'spine', (.18, -1.1, .86)); q.patch(off(.005), -1.285, -.93, 2.02, 2.66, 7, 3, **{**K, 'mat': 'black', 'th': .012}); q.patch(lambda u, w: off(.012)(u, w - .50 * (u + 1.09)), -1.27, -.96, 2.26, 2.46, 7, 1, **{**K, 'mat': 'lamp', 'th': .008, 'gap': 0, 'bev': 0}); q.patch(lambda u, w: off(.011)(u, w - .50 * (u + 1.09)), -1.22, -.96, 2.10, 2.17, 7, 1, **{**K, 'mat': 'core', 'th': .006, 'gap': 0, 'bev': 0}); q.T = p.T.copy()
    p = v('nose_deck_L', 'pelvis', (.07, -.83, 1.08)); p.patch(B, -1.36, -.825, 3.32, 4.985, 7, 3, **K); p.patch(lambda u, w: B(u, w) + V((0, 0, .005)), -1.24, -.86, 4.30, 4.985, 5, 1, **{**K, 'mat': 'paint2', 'th': .010}); to(p, (.262, -.215, 2.72), UP, FWD, (.62, -1, .10), (.20, -.04, -1))
    # windscreen: collar behind the neck
    p = v('windscreen_L', 'spine', (.1, -.62, 1.12)); p.patch(lambda u, w: B(u, w) + V((0, .02, 0.006 + .048 * max(0, (u + 1.10) / .5) ** 1.4 * (.45 + .55 * (w - 3)))), -1.08, -.56, 3.06, 4.985, 7, 5, **{**K, 'mat': 'glass', 'th': .009, 'bev': .002}); to(p, (.150, .200, 4.56), UP, FWD, (.62, 1, .10), (.24, -.10, 1))
    # side fairing: compact pauldron (front) and back flank (rear). lower fairing: thigh guard. belly: calf shell
    p = v('fairing_side_front_L', 'armU_L', (.27, -.45, .95)); p.patch(B, -.818, -.42, 1.92, 2.98, 6, 5, **K); p.patch(off(.004), -.74, -.48, 2.10, 2.50, 4, 1, **{**K, 'mat': 'paint2', 'th': .010}); p.patch(off(.008), -.72, -.50, 2.17, 2.22, 4, 1, **{**K, 'mat': 'core', 'th': .008, 'gap': 0, 'bev': 0})
    to(p, (.835, .035, 4.33), OUT, FWD, (1, -.05, .42), (-.42, -.10, 1))
    p = v('fairing_side_rear_L', 'spine', (.27, -.40, .95)); p.patch(B, -.41, .195, 1.92, 2.98, 8, 5, **K); p.patch(off(.004), -.30, .10, 2.12, 2.46, 5, 1, **{**K, 'mat': 'black', 'th': .010}); [p.patch(off(.010), -.28 + i * .075, -.255 + i * .075, 2.16, 2.42, 1, 1, **{**K, 'mat': 'core', 'th': .008, 'gap': 0, 'bev': 0}) for i in range(5)]
    to(p, (.395, .150, 3.98), OUT, FWD, (1, .62, -.12), (.14, .02, 1))
    p = v('fairing_lower_L', 'legT_L', (.27, -.66, .7)); p.patch(B, -.70, .195, 1.10, 1.90, 11, 4, **K); p.patch(off(.004), -.46, .0, 1.20, 1.78, 6, 1, **{**K, 'mat': 'black', 'th': .010})
    for i in range(5): p.patch(off(.012), -.44 + i * .086, -.395 + i * .086, 1.23, 1.75, 1, 1, **{**K, 'mat': 'paint2', 'th': .012, 'gap': 0, 'bev': .002}); p.patch(off(.008), -.392 + i * .086, -.374 + i * .086, 1.26, 1.72, 1, 1, **{**K, 'mat': 'core', 'th': .006, 'gap': 0, 'bev': 0})
    to(p, (.515, .005, 2.36), (1, 0, -.1), FWD, (1, -.12, .06), (-.10, .02, 1))
    p = v('belly_L', 'legS_L', (.2, -.5, .45)); p.patch(B, -.62, .195, .04, 1.08, 9, 4, **{**K, 'mat': 'paint2'}); p.patch(off(.004), -.50, .10, .96, 1.03, 6, 1, **{**K, 'mat': 'core', 'th': .008, 'gap': 0, 'bev': 0}); to(p, (.350, .285, 1.10), (.8, 0, -.6), FWD, (.25, 1, .14), (0, -.14, 1))
    # tank: hamstring shells. seat: lower back. tail: folded back blades
    p = v('tank_L', 'legT_L', (.12, -.5, 1.1)); p.patch(B, -.548, .195, 3.0, 4.985, 9, 6, **K); p.patch(lambda u, w: B(u, w) + V((0, 0, .005)), -.40, .06, 3.95, 4.985, 6, 2, **{**K, 'mat': 'paint2', 'th': .010}); to(p, (.395, .150, 2.36), (.45, 0, 1), FWD, (.62, 1, .0), (.05, .04, 1))
    p = v('seat_L', 'pelvis', (.1, .2, .95)); p.patch(B, .21, .60, 3.02, 4.985, 5, 5, **{**K, 'mat': 'rubber', 'th': .026, 'bev': .008}); to(p, (.115, .215, 2.98), UP, FWD, (.35, 1, .10), (.05, 0, 1))
    p = v('tail_L', 'spine', (.12, .60, .85)); p.patch(B, .535, 1.40, .05, 2.98, 9, 7, **K); p.patch(lambda u, w: B(u, w), .615, 1.40, 3.0, 4.985, 7, 4, **{**K, 'mat': 'paint2'}); p.patch(off(.006), .72, 1.24, 1.72, 1.86, 5, 1, **{**K, 'mat': 'core', 'th': .008, 'gap': 0, 'bev': 0})
    p.prism([(.72, .985), (.84, 1.075), (1.02, 1.085), (.98, 1.02)], .014, sd(.100), 'paint', .004)      # winglet
    p.box((.030, .012, .016), (.020, 1.400, 1.190), mat='tail', bev=.002, bmat='tail').patch(off(.006), 1.27, 1.385, 1.4, 2.6, 2, 2, **{**K, 'mat': 'tail', 'th': .006, 'gap': 0, 'bev': 0})
    to(p, (.430, .330, 4.46), OUT, BACK, (.85, 1, -.10), (.34, .16, 1))

    # fork, shroud and handlebar: the forearm
    ax = V((0, .447, .894)); f0 = V((.128, FA, WR)); at = lambda d, x=0, y=0: f0 + ax * d + V((x, 0, 0)) + V((0, -.894, .447)) * y
    p = v('fork_L', 'armF_L', tuple(at(0))); p.cyl(at(.10, .010, .062), at(.44, .010, .062), .030, 'paint2', seg=14).cyl(at(.40, .010, .062), at(.66, .010, .062), .021, 'worn', seg=14).ring(at(.41, .010, .062), at(.445, .010, .062), .035, .02, 'core', seg=18)
    p.cyl(at(.10, .010, -.062), at(.44, .010, -.062), .026, 'dark', seg=14).cyl(at(.40, .010, -.062), at(.64, .010, -.062), .018, 'worn', seg=14)
    for i in range(5): p.ring(at(.47 + i * .024, .010, -.062), at(.480 + i * .024, .010, -.062), .028, .017, 'steel', seg=14, bev=.002)
    p.prism([(-.05, -.055), (.05, -.055), (.085, .06), (.075, .16), (-.075, .16), (-.085, .06)], .050, M.Translation(at(0, -.012)) @ basis(OUT, ax), 'paint', .008); p.cyl(at(0, -.02), at(0, .058), .030, 'steel', seg=16).cyl(at(0, .056), at(0, .064), .016, 'core', seg=12, bmat='core')
    for d in (.24, .50):
        for y0 in (-1, 1): p.box((.052, .030, .030), at(d, .036, y0 * .098), (-26.6, 0, 0), 'steel', .004)      # hatch hinges
    p.box((.060, .15, .035), at(.655, .008), (-26.6, 0, 0), 'dark', .007); fk = ((.705, .05, 3.06), OUT, tuple(ax), OUT, DN); to(p, *fk, anchor=at(.34, .010)); lv = []
    for n, a, b, y0 in (('outer', .004, .118, 1), ('inner', -.118, -.004, -1)):      # two leaves, middle seam
        q = v(f'fork_shroud_{n}_L', 'armF_L', tuple(at(.35, .07, y0 * .115))); e = b if y0 > 0 else a; m = a if y0 > 0 else b
        q.prism([(m, .12), (e * .62, .12), (e * .98, .20), (e, .50), (e * .72, .60), (m, .665)] if y0 < 0 else [(m, .665), (e * .72, .60), (e, .50), (e * .98, .20), (e * .62, .12), (m, .12)], .022, M.Translation(f0 + V((.052, 0, 0))) @ basis(OUT, ax) @ M.Diagonal((-1, 1, 1, 1)), 'paint', .006, inset=.90, c=(m, .38))
        q.prism([(m, .22), (e * .50, .25), (e * .60, .46), (m, .56)] if y0 < 0 else [(m, .56), (e * .60, .46), (e * .50, .25), (m, .22)], .008, M.Translation(f0 + V((.072, 0, 0))) @ basis(OUT, ax) @ M.Diagonal((-1, 1, 1, 1)), 'paint2', .003, inset=.92, c=(m, .38))
        q.box((.006, .010, .20), at(.36, .080, y0 * .086), (-26.6, 0, 0), 'core', .001, bmat='core'); to(q, *fk, anchor=at(.34, .010)); lv.append(q)
    for q in lv:
        z = [q.T @ w for w in q.v]; c = sum(z, V()) / len(z); mid = .05 * S; sg = 1 if c.y < mid else -1; e = min(z, key=lambda w: w.y * sg).y; pv = V((min(w.x for w in z), e, c.z)); q.pivot = tuple(q.T.inverted() @ pv); q.robDep = swing(pv, (0, 0, 1), -sg * 112)
    p = v('handlebar_L', 'armF_L', (.12, -.70, 1.07)); p.cyl((.10, -.705, 1.075), (.24, -.665, 1.080), .015, 'steel', seg=12).cyl((.225, -.670, 1.080), (.385, -.610, 1.065), .021, 'rubber', seg=14).ring((.375, -.614, 1.066), (.398, -.605, 1.064), .025, .010, 'paint', seg=16, mi='core').prism([(-.012, 0), (.10, .03), (.16, .075), (.05, .060)], .010, M.Translation((.245, -.715, 1.085)) @ rot(0, 0, 20), 'paint2', .003).cyl((.245, -.690, 1.085), (.345, -.665, 1.070), .006, 'worn', seg=8)
    to(p, (.735, .215, 3.42), UP, (1, .26, 0), (.9, .3, .2), (-.02, .55, 1))

    # wheels
    p = v('fender_front_L', 'armU_L', (.05, -.9, .84)); arc = [(FA + r * math.cos(rad(a)), WR + r * math.sin(rad(a))) for r, A in ((.422, range(34, 137, 8)), (.440, range(130, 33, -8))) for a in A]; p.prism(arc, .088, sd(.002), 'paint', .004); p.prism([(FA + r * math.cos(rad(a)), WR + r * math.sin(rad(a))) for r, A in ((.375, range(30, 115, 7)), (.432, range(114, 29, -7))) for a in A], .010, sd(.082), 'paint2', .003); to(p, (.830, .04, 4.625), UP, FWD, (.42, 0, 1), (0, -1, .0))
    p = v('wheel_front', 'spine', (0, FA, WR), side=False, wheel=0); tyre(p, (0, FA, WR), WR, .130, fan=True); to(p, (0, .420, 4.02), OUT, FWD, BACK, UP, anchor=(0, FA, WR))
    p = v('swingarm_L', 'legS_L', (.16, .42, .52)); p.prism([(.36, .47), (.44, .44), (.92, .365), (1.03, .375), (1.05, .42), (.99, .455), (.70, .500), (.56, .590), (.42, .600)], .036, sd(.128), 'paint2', .008); p.prism([(.46, .485), (.86, .405), (.90, .425), (.62, .475), (.52, .545), (.46, .55)], .014, sd(.160), 'paint', .005); p.box((.008, .30, .010), (.176, .70, .452), (-9, 0, 0), 'core', .001, bmat='core'); p.cyl((.125, RA, WR), (.182, RA, WR), .036, 'steel', seg=16)
    leg = ((.655, .165, 1.02), OUT, BACK, (1, .04, 0), (0, .05, -1)); to(p, (.560, .165, 1.02), *leg[1:], anchor=(.155, RA, WR))
    p = v('wheel_rear_L', 'legS_L', (0, RA, WR), wheel=1); tyre(p, (0, RA, WR), WR, .230, half=1); to(p, *leg, anchor=(.055, RA, WR))

    # engine covers and twin exhausts
    p = v('engine_cover_L', 'pelvis', (.17, .3, .5)); p.prism([(.20, .36), (.36, .33), (.46, .42), (.46, .58), (.34, .66), (.22, .60)], .040, sd(.150), 'dark', .010, inset=.9); p.cyl((.18, .33, .48), (.205, .33, .48), .085, 'steel', seg=24, bev=.008).ring((.200, .33, .48), (.212, .33, .48), .070, .054, 'core', seg=24, bev=0).cyl((.200, .33, .48), (.216, .33, .48), .040, 'paint2', seg=18); to(p, (.375, .05, 3.05), OUT, FWD, (1, .22, .10), UP)
    p = v('exhaust_L', 'pelvis', (.10, .42, .66)); a, b = V((.105, .42, .66)), V((.120, 1.10, .815)); d = (b - a).normalized(); e = lambda t: a + d * t
    p.cyl(e(0), e(.16), .026, 'copper', seg=14).cyl(e(.13), e(.22), .030, 'dark', r2=.044, seg=18).cyl(e(.21), e(.60), .044, 'paint2', seg=20).ring(e(.58), e(.70), .048, .034, 'worn', seg=24, mi='hot').cyl(e(.62), e(.64), .034, 'core', seg=18, bmat='core')
    for t in (.24, .55): p.ring(e(t), e(t + .02), .049, .04, 'steel', seg=20, bev=.002)
    for i in range(4): p.box((.012, .035, .010), e(.31 + i * .055) + V((.043, 0, 0)), (13, 0, 20), 'core', .001, bmat='core')
    to(p, (.235, .335, 2.74), OUT, tuple(d), (1, .3, 0), (.30, .42, -1))
    return L, C


VEH = dict(pelvis=((0, .36, .72), 90), spine=((0, .25, .74), 90), head=((0, -.70, .655), -21), armU_L=((.100, -.10, .940), 270), armF_L=((.128, -1.0, .40), 153.4), hand_L=((.095, -.68, .93), 90),
           legT_L=((.095, .38, .65), -71), legS_L=((.095, -.38, .395), 90), foot_L=((.090, .47, .395), -90))


def bones():
    b = {}
    for n, p in J.items():
        base = n.split('_')[0]; par = PAR.get(base)
        for sd, k in ((('_L', 1), ('_R', -1)) if n.endswith('_L') else (('', 1),)):
            pp = None if not par else par + (sd if par + '_L' in J else ''); vp, r = VEH.get(n, ((0, 0, 0), 0))
            b[base + sd] = (pp, M.Translation((p[0] * k * S, p[1] * S, p[2] * S)), M.Translation((vp[0] * k, vp[1], vp[2])) @ rot(r) if par else M.Identity(4))
    return b


def build():
    L, C = frame(); l2, c2 = panels(); L += l2; C += c2
    return C + L + [p.mirror() for p in L], bones()


VIEWS = dict(armo=(-62, 8), low=(35, 5), legb=(150, 8))
AIM = dict(low=(.62, .42), legb=(1.0, .95), armo=(.66, 2.10, -.98), car=(1.62, .58), carrear=(1.62, .58), carside=(1.62, .60), head=(.50, 3.40), foot=(.85, .52), chest=(.95, 2.78), hand=(.8, 1.95), arm=(.66, 2.10, -.98))
