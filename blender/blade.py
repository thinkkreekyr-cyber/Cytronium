"""BLADE: twin-turbo mid-engine supercar, 4.55 m, and the slim 5.5 m warrior that folds out of it. Original design."""
from kit import *
from scout import octa, loft, plate, sym, glow, greeble, joint, hatch, PAR

ROWS = {
    -2.28: [(.62, .16), (.81, .24), (.81, .36), (.62, .46), (.34, .50), (0, .51)],
    -1.95: [(.86, .13), (.97, .26), (.97, .52), (.81, .64), (.44, .61), (0, .61)],
    -1.42: [(.90, .12), (1.00, .32), (1.00, .73), (.86, .83), (.47, .72), (0, .71)],
    -0.85: [(.90, .12), (.98, .30), (.96, .66), (.84, .79), (.54, .85), (0, .87)],
    -0.05: [(.88, .12), (.95, .28), (.93, .64), (.83, .78), (.55, 1.09), (0, 1.13)],
    0.55: [(.90, .12), (.98, .30), (.97, .68), (.86, .82), (.52, 1.11), (0, 1.14)],
    1.35: [(.94, .13), (1.03, .34), (1.03, .77), (.88, .91), (.46, 1.00), (0, 1.02)],
    1.95: [(.92, .18), (1.01, .38), (1.00, .77), (.86, .89), (.44, .91), (0, .91)],
    2.26: [(.86, .26), (.95, .42), (.94, .72), (.80, .83), (.42, .85), (0, .85)],
}
B = Loft(ROWS)
FA, RA, WR, WW = -1.42, 1.35, .35, .25
UP, FWD, OUT, BACK, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)

J = dict(root=(0, 0, 0), pelvis=(0, 0, 2.92), spine=(0, 0, 3.12), head=(0, -.02, 4.70),
         armU_L=(.89, .05, 4.36), armF_L=(.92, .07, 3.50), hand_L=(.92, .0, 2.58),
         legT_L=(.345, 0, 2.84), legS_L=(.38, -.06, 1.68), foot_L=(.38, .16, .44))


def bulk(p, x, y, kx, ky):
    """thicken a limb part around its own axis"""
    p.xf = M.Translation((x, y, 0)) @ M.Diagonal((kx, ky, 1, 1)) @ M.Translation((-x, -y, 0)); return p


def span(a, b):
    """panel whose front and rear shut lines follow a(v), b(v)"""
    return lambda u, v: B(a(v) + (b(v) - a(v)) * u, v)


def frame():
    L, C = [], []
    def l(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; L.append(p); return p
    def c(name, bone, piv=None): p = Part(name, bone, 'r'); p.pivot = piv or J[bone]; C.append(p); return p
    fl = lambda k, pts: pts if k > 0 else [(-x, y) for x, y in pts][::-1]

    # ---------------- head: narrow racing helm, V visor, one swept dorsal fin
    H = lambda z: z + 4.70
    p = c('neck', 'spine', (0, .02, 4.50)); p.cyl((0, .06, 4.42), (0, .0, 4.80), .068, 'dark', seg=14)
    for i in range(5): p.ring((0, .052 - i * .010, 4.50 + i * .05), (0, .050 - i * .010, 4.520 + i * .05), .084, .06, 'steel', seg=16)
    for k in (-1, 1): p.piston((k * .12, .10, 4.48), (k * .07, .05, 4.80), .020)
    p = c('head', 'head')
    loft(p, [(H(.09), octa(.14, .18, y=-.02)), (H(.20), octa(.22, .28, y=-.01)), (H(.42), octa(.25, .32)), (H(.54), octa(.18, .24, y=.03))], 'dark')
    loft(p, [(H(.25), octa(.285, .20, y=.10)), (H(.40), octa(.305, .30, y=.08)), (H(.42), octa(.31, .40, y=.03, front=.62)), (H(.52), octa(.26, .36, y=.05, front=.50)), (H(.600), octa(.12, .24, y=.08, front=.5))], 'paint', .010)
    p.prism([(-.215, .425), (-.07, .555), (.10, .640), (.30, .640), (.42, .585), (.22, .575), (.12, .48), (-.10, .47)], .030, M.Translation((-.015, 0, H(0))) @ basis(OUT, UP), 'paint2', .006)      # dorsal fin
    p.box((.25, .05, .085), (0, -.150, H(.345)), mat='black', bev=.005)
    for k in (-1, 1):
        p.prism(fl(k, [(.004, -.030), (.125, .022), (.130, .052), (.004, .004)]), .022, M.Translation((0, -.172, H(.350))) @ basis((0, -1, .08), UP), 'core', .003, bmat='core')      # visor
        p.prism(fl(k, [(0, -.01), (.142, .055), (.160, .125), (.03, .060), (0, .035)]), .060, M.Translation((0, -.145, H(.372))) @ basis((0, -1, .22), UP), 'paint', .008, inset=.93)      # brow
        loft(p, [(H(.03), [(k * .070, -.185), (k * .086, -.180), (k * .094, -.11), (k * .076, -.11)]), (H(.18), [(k * .100, -.190), (k * .126, -.170), (k * .142, -.02), (k * .110, -.02)]), (H(.31), [(k * .118, -.165), (k * .146, -.145), (k * .160, .05), (k * .122, .05)]), (H(.40), [(k * .128, -.120), (k * .150, -.105), (k * .160, .05), (k * .128, .05)])], 'paint2', .006)      # cheek
        p.cyl((k * .13, .07, H(.32)), (k * .172, .07, H(.32)), .056, 'steel', seg=18).ring((k * .168, .07, H(.32)), (k * .186, .07, H(.32)), .046, .028, 'dark', seg=16)
        p.prism([(-.05, -.03), (.0, .045), (.20, .10), (.33, .165), (.17, .02), (.05, -.04)], .018, M.Translation((k * (.160 if k > 0 else .178), .08, H(.33))) @ basis(OUT, UP), 'paint', .004)      # swept ear blade
    loft(p, [(H(.160), octa(.205, .15, y=-.105, front=.60)), (H(.235), octa(.225, .16, y=-.106, front=.46)), (H(.325), octa(.215, .12, y=-.095, front=.40))], 'steel', .007)      # faceplate
    loft(p, [(H(.050), octa(.120, .12, y=-.122, front=.62)), (H(.090), octa(.175, .15, y=-.110, front=.50)), (H(.148), octa(.200, .15, y=-.103, front=.60))], 'paint2', .007)      # jaw
    p.box((.165, .10, .016), (0, -.118, H(.154)), mat='black', bev=.002)
    for k in (-1, 1): p.box((.050, .016, .010), (k * .062, -.166, H(.200)), (0, k * -30, k * 26), 'black', .002)

    # ---------------- torso: V taper, narrow waist
    p = c('chest_frame', 'spine', (0, 0, 3.70))
    loft(p, [(3.62, octa(.62, .42)), (3.86, octa(.86, .52)), (4.24, octa(1.08, .54, y=.01)), (4.46, octa(.88, .42, y=.04)), (4.54, octa(.38, .30, y=.06))], 'dark', .014)
    greeble(p, (0, .27, 4.05), BACK, .75, .6, 6, k=24, d=.045)
    for k in (-1, 1):
        greeble(p, (k * .46, 0, 3.98), (k, 0, -.55), .4, .34, 8, k=10)
        p.cyl((k * .45, .05, 4.36), (k * .76, .05, 4.36), .095, 'dark', seg=16)
        for i in range(3): p.ring((k * (.56 + i * .058), .05, 4.36), (k * (.585 + i * .058), .05, 4.36), .118, .08, 'steel', seg=18)
        p.piston((k * .32, .16, 3.80), (k * .74, .16, 4.27), .030)
        plate(p, fl(k, [(-.08, .13), (.10, .17), (.15, .02), (.04, -.17), (-.05, -.10)]), .045, (k * .26, -.205, 3.80), (k * .35, -1, -.30), mat='paint2', inset=.86)      # ribs
        glow(p, (k * .29, -.262, 3.84), (k * .35, -1, -.30), .10, .10, bars=3)
    p = c('collar', 'spine', (0, 0, 4.50))
    for k in (-1, 1):
        plate(p, fl(k, [(.0, .02), (.34, .14), (.44, .06), (.30, -.10), (.04, -.15)]), .05, (k * .12, -.08, 4.545), (k * .22, -.42, 1), BACK, 'paint', inset=.88, inner='paint2', k=.55)
        plate(p, fl(k, [(.0, .16), (.09, .19), (.12, .02), (.03, -.10)]), .035, (k * .10, .10, 4.62), (k * .9, -.2, .3), UP, 'paint2', inset=.85)      # raised neck guards
    p = c('core', 'spine', (0, -.27, 4.22)); tri = sym([(.095, .085), (.115, .035), (.018, -.150)])
    p.prism([(x * 1.45, y * 1.4) for x, y in tri], .10, M.Translation((0, -.23, 4.25)) @ basis((0, -1, .12), UP), 'dark', .010).prism([(x * 1.22, y * 1.2) for x, y in tri], .13, M.Translation((0, -.23, 4.25)) @ basis((0, -1, .12), UP), 'steel', .008).prism([(x * .90, y * .9) for x, y in tri], .012, M.Translation((0, -.360, 4.265)) @ basis((0, -1, .12), UP), 'core', .003, bmat='core')
    p = c('waist', 'spine', (0, 0, 3.12)); bulk(p, 0, .02, 1.66, 1.34); p.cyl((0, .05, 3.02), (0, .05, 3.72), .085, 'dark', seg=14)
    for i in range(5):
        z = 3.14 + i * .108; w = .26 + i * .026
        loft(p, [(z - .040, octa(w * .90, .23, y=-.01)), (z + .012, octa(w, .28, y=-.01)), (z + .036, octa(w * .9, .22))], 'paint2' if i % 2 else 'dark', .007)
        for k in (-1, 1): plate(p, fl(k, [(.008, -.040), (.012, .030), (.095 + i * .008, .050), (.085 + i * .008, -.012)]), .030, (0, -.135, z), (k * .18, -1, 0), mat='paint' if i % 2 == 0 else 'steel', inset=.88, bev=.005)
    for k in (-1, 1): p.piston((k * .17, -.02, 3.08), (k * .27, -.04, 3.72), .028); p.piston((k * .13, .16, 3.08), (k * .22, .18, 3.72), .030); p.hose([(k * .11, -.14, 3.08), (k * .20, -.18, 3.32), (k * .18, -.15, 3.66)], .017); p.hose([(k * .16, .08, 3.06), (k * .28, .08, 3.38), (k * .33, .05, 3.78)], .021)

    p = c('pelvis', 'pelvis', (0, 0, 2.92))
    loft(p, [(2.70, octa(.22, .24)), (2.82, octa(.38, .32)), (2.98, octa(.56, .36)), (3.08, octa(.46, .32))], 'dark', .012); p.cyl((-.33, 0, 2.84), (.33, 0, 2.84), .072, 'steel', seg=16)
    plate(p, sym([(.05, .12), (.155, .17), (.165, .07), (.060, -.19), (.018, -.30)]), .080, (0, -.150, 2.88), (0, -1, -.12), mat='paint', inner='paint2', inset=.80, k=.62)
    p.prism(sym([(.035, .035), (.012, -.055)]), .012, M.Translation((0, -.248, 2.905)) @ basis((0, -1, -.12), UP), 'core', .002, bmat='core')
    for k in (-1, 1): plate(p, fl(k, [(-.11, .05), (.10, .15), (.17, .10), (.06, -.10), (-.06, -.12)]), .05, (k * .29, -.130, 3.02), (k * .6, -1, .12), mat='paint2', inset=.86)

    # ---------------- leg: long, blade-edged
    x = J['legT_L'][0]
    p = l('thigh_frame_L', 'legT_L'); bulk(p, x + .02, 0, 1.42, 1.32); joint(p, (x + .03, 0, 2.84), .155, .17)
    loft(p, [(1.78, octa(.17, .19, x=x + .035, y=-.05)), (1.90, octa(.215, .225, x=x + .03, y=-.045)), (2.20, octa(.215, .23, x=x + .02, y=-.025)), (2.62, octa(.19, .24, x=x + .005)), (2.76, octa(.14, .17, x=x))], 'dark', .010)
    p.piston((x + .08, .12, 2.64), (x + .09, .08, 1.80), .034); p.piston((x - .05, .13, 2.62), (x - .01, .08, 1.80), .028); p.hose([(x - .10, .04, 2.66), (x - .13, .05, 2.3), (x - .05, .05, 1.82)], .019); greeble(p, (x + .02, .115, 2.25), BACK, .13, .5, 11, k=8)
    for z in (1.98, 2.05, 2.12): p.box((.228, .240, .018), (x + .026, -.036, z), mat='steel', bev=.004)
    p = l('thigh_armor_L', 'legT_L', (x, -.10, 2.72)); bulk(p, x + .02, 0, 1.40, 1.26)
    loft(p, [(2.10, [(x - .05, -.145), (x + .02, -.200), (x + .09, -.145), (x + .06, -.10), (x - .02, -.10)]), (2.34, [(x - .105, -.12), (x + .015, -.225), (x + .135, -.10), (x + .12, -.02), (x - .09, -.03)]), (2.60, [(x - .095, -.12), (x + .02, -.215), (x + .150, -.09), (x + .14, .02), (x - .08, .0)]), (2.76, [(x - .02, -.13), (x + .05, -.170), (x + .125, -.09), (x + .11, -.02), (x + .0, -.04)])], 'paint', .009)
    plate(p, [(-.016, .24), (.016, .28), (.030, .02), (.0, -.24), (-.028, .0)], .022, (x + .018, -.206, 2.42), (0, -1, .04), mat='paint2', inset=.8, bev=.004)
    glow(p, (x + .125, -.055, 2.18), (1, -.45, 0), .07, .13, bars=4)
    x, y = J['legS_L'][0], J['legS_L'][1]
    p = l('knee_L', 'legS_L'); bulk(p, x, y, 1.18, 1.10); joint(p, (x, y, 1.68), .122, .25)
    loft(p, [(1.52, [(x - .045, y - .115), (x, y - .175), (x + .045, y - .115), (x + .03, y - .08), (x - .03, y - .08)]), (1.70, [(x - .095, y - .085), (x, y - .215), (x + .095, y - .085), (x + .07, y - .05), (x - .07, y - .05)]), (1.86, [(x - .060, y - .105), (x, y - .195), (x + .060, y - .105), (x + .04, y - .08), (x - .04, y - .08)]), (2.04, [(x - .010, y - .150), (x, y - .170), (x + .010, y - .150), (x + .006, y - .14), (x - .006, y - .14)])], 'paint', .007)      # knee blade
    leg = lambda z: y + (1.68 - z) / 1.24 * .22
    p = l('shin_frame_L', 'legS_L')
    loft(p, [(.48, octa(.12, .14, x=x, y=leg(.48))), (.68, octa(.15, .18, x=x, y=leg(.68))), (1.15, octa(.20, .26, x=x, y=leg(1.15))), (1.46, octa(.20, .23, x=x, y=leg(1.46))), (1.58, octa(.13, .15, x=x, y=leg(1.58)))], 'dark', .010)
    p.piston((x - .07, .19, 1.48), (x - .05, .27, .54), .034); p.piston((x + .06, .19, 1.48), (x + .05, .27, .54), .034); greeble(p, (x, leg(1.1) + .125, 1.1), (0, 1, .15), .17, .55, 12, k=11, d=.045); p.hose([(x - .11, .0, 1.52), (x - .16, .10, 1.15), (x - .08, .20, .64)], .019)
    p = l('shin_armor_L', 'legS_L', (x, y - .1, 1.52))
    keel = lambda w, d, z: (z, [(x - w, leg(z) + .01), (x - w * .88, leg(z) - d * .52), (x - .012, leg(z) - d), (x + .012, leg(z) - d), (x + w * .88, leg(z) - d * .52), (x + w, leg(z) + .01)])
    loft(p, [keel(.070, .15, .53), keel(.105, .215, .72), keel(.155, .300, 1.20), keel(.140, .275, 1.44), keel(.075, .215, 1.58)], 'paint', .009)
    loft(p, [keel(.022, .185, .58), keel(.045, .250, .74), keel(.070, .335, 1.20), keel(.042, .300, 1.44), keel(.016, .235, 1.55)], 'paint2', .006)
    for k in (-1, 1): glow(p, (x + k * .118, leg(1.02) - .165, 1.02), (k, -.62, 0), .055, .26, bars=6)
    p = l('calf_L', 'legS_L', (x - .1, .1, 1.5))
    plate(p, [(-.12, .36), (.08, .42), (.17, .10), (.10, -.38), (-.04, -.42), (-.14, -.02)], .045, (x - .135, .12, 1.14), (-1, .12, 0), mat='paint2', inset=.88, inner='paint', k=.55); plate(p, sym([(.05, .34), (.110, .14), (.045, -.38)]), .045, (x, .270, 1.20), (0, 1, .16), mat='paint', inset=.82)

    # ---------------- foot: raised heel, one long blade toe with side claws
    x, y = J['foot_L'][0], J['foot_L'][1]
    p = l('ankle_L', 'foot_L'); bulk(p, x, y, 1.18, 1.12); joint(p, (x, y, .44), .085, .17); p.cyl((x, y, .44), (x, y - .05, .22), .060, 'dark', seg=12)
    for k in (-1, 1): p.piston((x + k * .080, y - .24, .20), (x + k * .068, y - .04, .54), .021); p.piston((x + k * .055, y + .17, .20), (x + k * .05, y + .05, .52), .020)
    side = lambda pts, w, xx, m, b=.010, ins=1.0: p.prism(pts, w, M.Translation((xx - w / 2, 0, 0)) @ basis(OUT, UP), m, b, inset=ins)
    p = l('foot_L', 'foot_L', (x, y, .28)); side([(y - .34, .03), (y - .08, .06), (y + .10, .17), (y + .04, .27), (y - .10, .285), (y - .36, .15)], .185, x, 'dark')
    p = l('toe_L', 'foot_L', (x, y - .30, .12))
    loft(p, [(0, octa(.20, .05, c=.3, y=.0)), (.22, octa(.225, .10, c=.3, y=.035)), (.44, octa(.15, .07, c=.3, y=.015)), (.66, octa(.035, .02, c=.3, y=-.02))], 'steel', .008, M.Translation((x, y - .20, .045)) @ rot(90))
    loft(p, [(0, octa(.15, .09, c=.35, y=.09)), (.20, octa(.175, .10, c=.35, y=.10)), (.42, octa(.105, .06, c=.35, y=.06)), (.57, octa(.03, .025, c=.35, y=.015))], 'paint', .009, M.Translation((x, y - .22, .060)) @ rot(90))
    p.box((.018, .24, .02), (x, y - .42, .196), (13, 0, 0), 'core', .003, bmat='core')
    for k in (-1, 1): old = p.xf; p.xf = M.Translation((x + k * .125, y - .28, 0)) @ rot(0, 0, k * 13); p.prism([(-.26, .0), (.10, .0), (.13, .10), (-.02, .15), (-.24, .03)], .042, M.Translation((-.021, 0, 0)) @ basis(OUT, UP), 'paint2', .007); p.xf = old
    p = l('instep_L', 'foot_L', (x, y - .1, .32)); loft(p, [(0, octa(.20, .26, c=.35)), (.05, octa(.13, .16, c=.35, y=.03))], 'paint', .010, M.Translation((x, y - .205, .265)) @ rot(32))
    for k in (-1, 1): plate(p, fl(k, [(-.12, .07), (.05, .13), (.15, .10), (.09, -.05), (-.12, -.08)]) if k > 0 else [(-.12, -.08), (.09, -.05), (.15, .10), (.05, .13), (-.12, .07)], .035, (x + k * .092, y - .05, .20), (k, 0, .15), mat='paint2', inset=.86) if k > 0 else plate(p, [(.12, .07), (.12, -.08), (-.09, -.05), (-.15, .10), (-.05, .13)], .035, (x + k * .092, y - .05, .20), (k, 0, .15), mat='paint2', inset=.86)
    p = l('heel_L', 'foot_L', (x, y + .10, .22)); side([(y + .02, .13), (y + .06, .26), (y + .16, .28), (y + .24, .16), (y + .25, .0), (y + .20, .0), (y + .15, .12)], .055, x, 'steel', .007); plate(p, sym([(.055, .13), (.065, .02), (.018, -.12)]), .035, (x, y + .165, .26), (0, 1, .45), mat='paint', inset=.8)

    # ---------------- arm
    x, y = J['armU_L'][0], J['armU_L'][1]
    p = l('shoulder_L', 'armU_L'); joint(p, (x, y, 4.36), .150, .20, (0, 1, 0)); p.cyl((x - .13, y, 4.36), (x + .11, y, 4.36), .10, 'dark', seg=16)
    p = l('upper_arm_L', 'armU_L'); bulk(p, x + .015, y, 1.62, 1.50); loft(p, [(3.60, octa(.14, .165, x=x + .03, y=y + .01)), (3.68, octa(.175, .195, x=x + .025, y=y + .005)), (3.88, octa(.18, .20, x=x + .015, y=y)), (4.17, octa(.165, .19, x=x, y=y)), (4.27, octa(.12, .14, x=x, y=y))], 'dark', .010)
    p.piston((x + .02, y + .125, 4.24), (x + .03, y + .09, 3.58), .028); p.hose([(x + .05, y - .10, 4.20), (x + .08, y - .13, 3.92), (x + .04, y - .08, 3.60)], .018)
    for i in range(3): p.box((.190, .210, .016), (x + .018, y, 3.72 + i * .05), mat='steel', bev=.003)
    plate(p, [(-.07, .15), (.03, .21), (.10, .08), (.03, -.20), (-.03, -.18), (-.09, .0)], .050, (x + .015, y - .095, 4.02), (.15, -1, 0), mat='paint', inset=.82, inner='paint2', k=.55)
    x, y = J['armF_L'][0], J['armF_L'][1]
    p = l('elbow_L', 'armF_L'); bulk(p, x, y, 1.42, 1.30); joint(p, (x, y, 3.50), .105, .20)
    p = l('forearm_frame_L', 'armF_L'); bulk(p, x, y, 1.36, 1.28); loft(p, [(2.64, octa(.13, .14, x=x, y=y - .055)), (2.82, octa(.17, .20, x=x, y=y - .045)), (3.20, octa(.22, .27, x=x, y=y)), (3.38, octa(.18, .22, x=x, y=y)), (3.46, octa(.12, .14, x=x, y=y))], 'dark', .010)
    greeble(p, (x - .10, y, 3.08), (-1, 0, -.1), .16, .4, 21, k=8); p.piston((x - .06, y + .12, 3.36), (x - .04, y + .05, 2.68), .023)
    p = l('forearm_armor_L', 'armF_L', (x, y, 3.38)); bulk(p, x, y, 1.34, 1.24)
    loft(p, [(2.68, [(x - .055, y - .115), (x, y - .165), (x + .055, y - .115), (x + .04, y - .08), (x - .04, y - .08)]), (3.18, [(x - .125, y - .115), (x, y - .235), (x + .115, y - .115), (x + .10, y - .03), (x - .11, y - .03)]), (3.42, [(x - .085, y - .115), (x, y - .200), (x + .080, y - .115), (x + .06, y - .06), (x - .06, y - .06)])], 'paint', .009)
    glow(p, (x - .005, y - .188, 2.90), (0, -1, -.14), .035, .22, bars=6)
    x, y = J['hand_L'][0], J['hand_L'][1]
    p = l('wrist_L', 'hand_L'); bulk(p, x, y, 1.25, 1.25); p.cyl((x, y, 2.68), (x, y, 2.54), .060, 'steel', seg=14).ring((x, y, 2.625), (x, y, 2.598), .080, .05, 'dark', seg=16)
    p = l('hand_L', 'hand_L'); bulk(p, x, y, 1.18, 1.12); loft(p, [(2.325, octa(.080, .17, x=x, y=y)), (2.39, octa(.10, .205, x=x, y=y)), (2.52, octa(.085, .165, x=x, y=y)), (2.55, octa(.06, .11, x=x, y=y))], 'dark', .008); plate(p, [(-.08, .07), (.08, .09), (.09, -.06), (-.09, -.06)], .026, (x + .043, y, 2.44), OUT, mat='paint', inset=.84)
    p = l('fingers_L', 'hand_L', (x, y, 2.34)); bulk(p, x, y, 1.18, 1.12)
    def finger(o, a, ls, w, yaw=0, first=0):
        old = p.xf; q = M.Translation(o) @ rot(0, 0, yaw) @ rot(0, first, 0)
        for i, k in enumerate(ls):
            q = q @ rot(0, a, 0); p.xf = q; p.cyl((0, -w * .55, 0), (0, w * .55, 0), w * .56, 'steel', seg=10, bev=.003); p.box((w * .95, w * .86, k * .86), (0, 0, -k * .5), mat=['dark', 'paint2', 'steel'][i], bev=.006, taper=(1, 1)); q = q @ M.Translation((0, 0, -k))
        p.xf = old
    for i in range(4): finger((x + .005, y - .078 + i * .052, 2.325), 15, ([.105, .085, .075], [.115, .095, .08], [.110, .09, .075], [.09, .07, .065])[i], .038)
    finger((x - .030, y - .100, 2.45), 14, [.095, .08, .065], .041, yaw=-62, first=20)
    return L, C


def panels():
    L, C = [], []
    def v(name, bone, piv, **k): p = Part(name, bone, 'v', **k); p.pivot = piv; L.append(p); return p
    K = dict(th=.028, angle=30, bev=.008); FX = rot(90)

    # sharp front bumper: splits down the middle into a chevron of chest armour
    chev = ((.40, -1, .10), (.80, .0, .56))
    p = v('bumper_front_L', 'spine', (.004, -2.1, .35)); p.patch(B, -2.28, -1.965, .04, 4.985, 4, 16, **K); T = M.Translation((0, -2.262, 0)) @ FX
    p.prism([(.004, .165), (.615, .165), (.80, .24), (.80, .36), (.615, .455), (.34, .495), (.004, .505)], .050, T, 'paint', .010, inset=.94, c=(.30, .34)); F = lambda y: M.Translation((0, y, 0)) @ FX
    p.prism([(.33, .195), (.705, .225), (.755, .325), (.46, .325)], .020, F(-2.300), 'black', .005).prism([(.02, .19), (.27, .19), (.37, .300), (.02, .285)], .020, F(-2.300), 'black', .005)
    for i in range(3): p.prism([(.36 + i * .035, .213 + i * .034), (.725 + i * .012, .235 + i * .032), (.728 + i * .012, .243 + i * .032), (.366 + i * .035, .223 + i * .034)], .010, F(-2.318), 'steel', .001)
    p.prism([(.41, .352), (.775, .338), (.752, .372), (.60, .428), (.47, .425)], .018, F(-2.300), 'black', .004).prism([(.435, .366), (.758, .350), (.745, .367), (.60, .398), (.46, .398)], .010, F(-2.316), 'lamp', .002, bmat='lamp')
    p.prism([(.02, .312), (.36, .325), (.36, .338), (.02, .325)], .012, F(-2.304), 'core', .002, bmat='core')
    p.to((.415, -.355, 4.105), FWD, OUT, *chev)
    p = v('splitter_L', 'spine', (.004, -2.0, .13)); p.prism([(.004, -2.40), (.30, -2.40), (.70, -2.32), (.92, -2.14), (.95, -1.98), (.004, -1.98)], .028, M.Translation((0, 0, .115)), 'paint2', .007); p.prism([(0, 0), (.20, 0), (.20, .10), (.09, .10)], .014, M.Translation((.925, -2.18, .135)) @ basis(OUT, UP), 'paint2', .003)
    p.to((.325, -.285, 3.795), UP, OUT, (.40, -1, -.35), (.80, 0, .60))
    p = v('hood_L', 'spine', (.4, -1.94, .6)); p.patch(B, -1.95, -.865, 3.02, 4.985, 9, 8, **K)
    for i in range(5): y = -1.62 + i * .095; q = B(y, 4.35); p.box((.27 - i * .018, .062, .012), (.30, y, q.z + .004), (6, 0, 0), 'black', .003).box((.25 - i * .018, .034, .012), (.30, y + .008, q.z + .013), (24, 0, 0), 'paint2', .003)
    p.to((.335, .325, 4.06), UP, FWD, (.62, 1, .02), (-.20, 0, 1))

    # front wheels under blade pauldrons, rear wheels in the calves
    arch = lambda y, r=.405: [((.5, y, WR), (1.3, y, WR), r)]
    p = v('fender_front_L', 'armU_L', (.85, -.88, .75)); p.patch(B, -1.95, -.865, .04, 2.98, 16, 9, .030, cuts=arch(FA), angle=30, bev=.009)
    for i in range(4): q = B(-1.62 + i * .08, 2.72); p.box((.09, .035, .012), (q.x, q.y, q.z + .004), (18, 36, 0), 'black', .003)
    p.box((.014, .17, .05), (.975, -.965, .56), (0, 0, 2), 'black', .004).box((.016, .15, .012), (.980, -.965, .56), (0, 0, 2), 'core', .002, bmat='core')
    p.to((1.115, .16, 4.44), OUT, FWD, (1, .22, -.12), (.02, -.75, 1))
    w = v('wheel_front_L', 'armU_L', (.86, FA, WR), wheel=0); w.wheel((.855, FA, WR), WR, WW, spokes=7, lugs=26, acc='paint', hub='dark'); w.T = p.T.copy()
    p = v('quarter_L', 'legS_L', (.9, .95, .6)); p.patch(B, .925, 2.03, .04, 2.98, 14, 9, .030, cuts=arch(RA, .392), angle=30, bev=.009)
    p.box((.014, .22, .018), (1.012, 1.86, .70), mat='core', bev=.002, bmat='core'); [p.box((.012, .13, .012), (1.008, 1.87, .50 + i * .035), mat='black', bev=.002) for i in range(3)]
    p.to((.640, .235, 1.225), OUT, BACK, (1, .06, .02), (.0, .02, 1))
    w = v('wheel_rear_L', 'legS_L', (.86, RA, WR), wheel=1); w.wheel((.865, RA, WR), WR + .008, WW + .03, spokes=7, lugs=26, acc='paint', hub='dark'); w.T = p.T.copy()

    # scissor doors with their glass: swept wings
    da, db = (lambda v: -.85), (lambda v: .30 + .16 * (v - 1))
    wing = ((.55, 1, -.20), (.66, .50, 1)); D = span(da, db)
    p = v('door_L', 'spine', (.93, -.82, .60)); p.patch(D, 0, 1, 1.02, 2.98, 9, 7, .036, angle=30, bev=.009)
    p.prism([(-.60, .33), (.22, .40), (.30, .56), (-.30, .46)], .012, M.Translation((.962, 0, 0)) @ basis(OUT, UP), 'paint2', .004); p.box((.018, .52, .016), (.958, -.18, .295), (3, 0, 0), 'core', .002, bmat='core')
    p.box((.05, .85, .30), (.885, -.22, .47), mat='dark', bev=.01).cyl((.86, -.80, .36), (.86, -.80, .70), .022, 'steel', seg=10); p.box((.15, .09, .07), (1.03, -.62, .885), (0, 0, 14), 'paint2', .014, taper=(.8, .8)).box((.16, .04, .025), (.93, -.62, .845), (0, -22, 0), 'dark', .005)
    p.to((.80, .55, 4.78), OUT, BACK, *wing)
    q = v('door_glass_L', 'spine', (.93, -.82, .60)); q.patch(span(lambda v: -.82 + .56 * (v - 3), lambda v: .60), 0, 1, 3.04, 3.94, 10, 3, .022, mat='glass', bev=.004, cz=.6); q.T = p.T.copy()
    p = v('intake_L', 'pelvis', (.95, .5, .75)); p.patch(span(lambda v: .32 + .16 * (v - 1), lambda v: .92), 0, 1, 1.02, 2.98, 5, 7, **K)
    p.prism([(.52, .40), (.86, .36), (.86, .66), (.68, .68)], .022, M.Translation((.975, 0, 0)) @ basis(OUT, UP), 'black', .006); [p.box((.02, .20, .022), (1.002, .745, .42 + i * .065), (0, 24, 0), 'paint2', .003) for i in range(4)]; p.prism([(.50, .40), (.52, .40), (.68, .69), (.66, .69)], .016, M.Translation((.985, 0, 0)) @ basis(OUT, UP), 'core', .002, bmat='core')
    p.to((.645, .06, 2.66), OUT, FWD, (1, -.10, .12), (-.15, .10, 1))
    # flying buttress: two leaves that part along the forearm over the exhaust blasters
    ref = Part('ref', 'armF_L', 'v'); ref.patch(B, .615, 1.55, 3.02, 3.95, 7, 4, **K); ref.to((1.180, .08, 3.10), (.7, 0, .7), FWD, (1, .10, .04), (.05, .06, 1)); lv = []
    for n, a, b in (('outer', 3.02, 3.475), ('inner', 3.49, 3.95)): p = v(f'buttress_{n}_L', 'armF_L', (.7, .62, .95)); p.patch(B, .615, 1.55, a, b, 7, 2, **K); p.T = ref.T.copy(); lv.append(p)
    lv.sort(key=lambda p: (p.T @ p.center()).y); hatch(*lv)

    for n, a, b in (('front', -.85, .02), ('rear', .035, .92)):
        p = v(f'skirt_{n}_L', 'legT_L' if n == 'front' else 'armF_L', (.9, a, .2)); p.patch(B, a, b, .04, .98, 7, 2, .034, mat='paint2', bev=.006); p.prism([(a + .02, .10), (b - .02, .10), (b - .02, .125), (a + .02, .125)], .05, M.Translation((.93, 0, 0)) @ basis(OUT, UP), 'paint2', .004)
        p.to(*(((.555, .05, 2.20), OUT, FWD, (1, .35, 0), (.02, .02, 1)) if n == 'front' else ((.92, .300, 3.20), OUT, FWD, (.06, 1, .05), (0, -.16, -1))))

    # cabin roof, engine deck, tail
    rf = lambda v: -.25 + .2 * min(1, max(0, v - 4) * 2)
    p = v('windshield_L', 'spine', (.4, -.84, .85)); p.patch(span(lambda v: -.845, lambda v: -.825 + .56 * (v - 3) if v < 4 else rf(v) - .015), 0, 1, 3.05, 4.985, 5, 10, .020, mat='glass', bev=.003, cz=.6); p.to((.27, .395, 3.68), (0, -.4, .9), FWD, (.28, 1, -.12), (-.12, 0, 1))
    p = v('roof_L', 'pelvis', (.3, 0, 1.1)); p.patch(span(rf, lambda v: .60), 0, 1, 3.97, 4.985, 5, 5, **{**K, 'mat': 'paint2'}); p.to((.20, .285, 2.72), UP, FWD, (.30, 1, .05), (-.05, .05, 1))
    p = v('engine_deck_L', 'pelvis', (.3, .62, 1.1)); p.patch(B, .615, 1.55, 3.97, 4.985, 7, 4, **K); [p.box((.34, .075, .012), (.24, .76 + i * .125, 1.108 - i * .021), (16, 4, 0), 'paint2', .003) for i in range(6)]; [p.box((.30, .020, .010), (.24, .82 + i * .125, 1.106 - i * .021), (0, 4, 0), 'core', .001, bmat='core') for i in range(0, 6)]
    p.to((.265, .365, 2.50), UP, FWD, (.38, 1, -.05), (-.20, -.10, 1))
    p = v('rear_deck_L', 'spine', (.4, 1.57, .95)); p.patch(B, 1.565, 2.03, 3.02, 4.985, 4, 7, **K); p.prism([(.0, 0), (.0, .030), (.16, .100), (.19, .095)], .84, M.Translation((.004, 1.93, .895)) @ basis(OUT, UP), 'paint2', .006); p.to((.36, .30, 4.40), UP, BACK, (.15, 1, .25), (0, -.2, 1))
    p = v('tail_L', 'legS_L', (.5, 2.05, .6)); p.patch(B, 2.045, 2.26, 1.02, 4.985, 3, 14, **K); T = M.Translation((0, 2.23, 0)) @ FX
    p.prism([(.004, .44), (.93, .44), (.94, .72), (.80, .825), (.42, .845), (.004, .845)], .035, T, 'paint2', .008); p.prism([(.02, .735), (.86, .725), (.895, .665), (.905, .70), (.80, .770), (.02, .775)], .018, M.Translation((0, 2.250, 0)) @ FX, 'tail', .003, bmat='tail')
    for i in range(4): p.box((.60, .02, .016), (.38, 2.245, .50 + i * .045), (0, 0, 0), 'black', .002)
    p.to((.38, .325, 1.05), BACK, OUT, (0, 1, .16), (0, -.12, 1))
    p = v('diffuser_L', 'spine', (.4, 2.05, .3)); p.patch(B, 2.045, 2.26, .04, .98, 2, 4, **{**K, 'mat': 'paint2'}); p.prism([(.004, .24), (.84, .24), (.93, .425), (.004, .425)], .030, T, 'paint2', .006); [p.prism([(-.10, .20), (.10, .20), (.06, .36), (-.10, .34)], .014, M.Translation((.10 + i * .20, 2.24, 0)) @ basis(OUT, UP), 'paint2', .003) for i in range(4)]
    p.to((.40, .30, 3.92), BACK, OUT, (.2, 1, 0), (1, -.2, .35))

    # twin-turbo exhausts: wrist blasters
    p = v('exhaust_L', 'armF_L', (.30, 1.75, .42))
    for xx in (.225, .355):
        p.cyl((xx, 1.62, .40), (xx, 1.86, .40), .056, 'dark', seg=18).cyl((xx, 1.84, .40), (xx, 2.10, .40), .042, 'steel', seg=18).ring((xx, 2.02, .40), (xx, 2.36, .40), .054, .040, 'worn', seg=22, mi='hot').cyl((xx, 2.06, .40), (xx, 2.10, .40), .039, 'core', seg=16, bmat='core')
        for i in range(4): p.ring((xx, 1.90 + i * .032, .40), (xx, 1.908 + i * .032, .40), .054, .04, 'copper', seg=18, bev=.002)
        p.ring((xx, 2.30, .40), (xx, 2.365, .40), .060, .043, 'paint2', seg=22, mi='hot')
    p.box((.24, .16, .10), (.29, 1.72, .40), mat='paint2', bev=.014).box((.05, .20, .03), (.29, 1.74, .455), mat='core', bev=.004, bmat='core').box((.20, .035, .05), (.29, 2.17, .40), mat='dark', bev=.006)
    p.to((1.080, .08, 3.17), UP, BACK, (1, .08, 0), (.0, .0, -1)); p.robDep = M.Translation((.140, -.01, -.38))
    return L, C


VEH = dict(pelvis=((0, .78, .50), 0), spine=((0, .62, .50), 0), head=((0, -.56, .33), 0), armU_L=((.55, -.40, .46), 0), armF_L=((.52, -.10, .42), 0), hand_L=((.48, .62, .42), 0),
           legT_L=((.32, .70, .50), 0), legS_L=((.34, .72, .50), 0), foot_L=((.34, 1.10, .42), 90))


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
