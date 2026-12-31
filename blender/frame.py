"""Cytronium's inner frame: the mechanical skeleton every form is built around."""
from kit import *

# robot joints at size 1 (about 5.2 m tall)
J = dict(root=(0, 0, 0), pelvis=(0, 0, 2.75), spine=(0, 0, 3.05), head=(0, 0, 4.33),
         armU_L=(.98, 0, 4.08), armF_L=(1.02, 0, 3.14), hand_L=(1.02, 0, 2.24),
         legT_L=(.42, 0, 2.62), legS_L=(.42, 0, 1.52), foot_L=(.42, 0, .36))
PAR = dict(root=None, pelvis='root', spine='pelvis', head='spine', armU='spine', armF='armU', hand='armF',
           legT='pelvis', legS='legT', foot='legS')
PRONE = rot(90)


def skeleton(s, veh, wide=1.0):
    """veh: {bone: (pos, (rx,ry,rz) extra local rotation)} in vehicle space (left side only)"""
    B = {}
    def add(n, par, p, vp, vr):
        B[n] = (par, M.Translation(V(p)), M.Translation(V(vp)) @ PRONE @ rot(*vr))
    for n, p in J.items():
        par = PAR[n.split('_')[0]]; vp, vr = veh.get(n, ((0, 0, 0), (0, 0, 0)))
        p = V(p) * s
        if n == 'root': B[n] = (None, M.Identity(4), M.Identity(4)); continue
        if '_L' in n:
            p.x *= wide
            for sd, k in (('_L', 1), ('_R', -1)):
                nn = n.replace('_L', sd); pp = par + sd if par in ('armU', 'armF', 'legT', 'legS') else par
                add(nn, pp, (p.x * k, p.y, p.z), (vp[0] * k, vp[1], vp[2]), (vr[0], vr[1] * k, vr[2] * k))
        else: add(n, par, p, vp, vr)
    return B


def frame(s=1.0, wide=1.0, girth=1.0, crest='low', T=None):
    """returns frame parts, robot space"""
    out = []
    def part(name, bone, t, **k):
        p = Part(name, bone, 'r', t, **k); j = V(J[bone]); 
        c = V((j.x * wide, j.y, j.z)); g_ = girth if bone[:3] in ('arm', 'leg', 'han', 'foo') else 1 + (girth - 1) * .8
        # author around the joint at size 1, girth thickens x/y only
        p.xf = M.Scale(s, 4) @ M.Translation(c) @ M.Diagonal((g_, g_, 1, 1)); out.append(p); return p

    # ---------------- pelvis
    p = part('pelvis', 'pelvis', (.1, .7))
    p.box((.50, .36, .26), (0, .02, 0), bev=.03).box((.30, .44, .16), (0, 0, .1), mat='steel', bev=.02)
    p.prism([(-.17, .13), (.17, .13), (.21, .02), (.09, -.30), (-.09, -.30), (-.21, .02)], .07, M.Translation((0, -.20, 0)) @ rot(90), 'paint', .018, inset=.86)
    p.prism([(-.07, .07), (.07, .07), (.045, -.2), (-.045, -.2)], .03, M.Translation((0, -.265, 0)) @ rot(90), 'accent', .008)
    p.cyl((-.44, 0, -.13), (.44, 0, -.13), .09, 'steel').cyl((-.3, 0, -.13), (.3, 0, -.13), .135, 'dark')
    p.vent((0, .21, 0), .3, .2, rot(-90, 0, 180), n=5)
    p.cyl((0, 0, .1), (0, 0, .34), .15, 'dark').cyl((0, 0, .17), (0, 0, .22), .19, 'steel').cyl((0, 0, .26), (0, 0, .30), .175, 'steel')
    for k in (-1, 1):
        p.box((.14, .20, .30), (k * .27, -.08, -.02), (0, k * 14, 0), 'paint2', .02, taper=(.8, .9)).bolts([(k * .27, -.19, .06), (k * .29, -.19, -.08)], d=(0, -1, 0))
        p.piston((k * .2, .12, .08), (k * .26, .1, .42), .035)
        p.hose([(k * .12, -.14, .1), (k * .2, -.24, .22), (k * .15, -.16, .42)], .018)
    # ---------------- torso
    p = part('abdomen', 'spine', (.1, .7))
    for i, (w, z) in enumerate(((.40, .06), (.45, .17), (.52, .28))):
        p.box((w, .34, .085), (0, 0, z), mat='dark', bev=.018)
        p.prism([(-w * .32, .04), (w * .32, .04), (w * .24, -.045), (-w * .24, -.045)], .05, M.Translation((0, -.165, z)) @ rot(90), 'steel', .012)
        for k in (-1, 1): p.box((.08, .1, .07), (k * w * .45, -.13, z), (0, 0, k * 25), 'paint2', .012)
    for k in (-1, 1): p.piston((k * .24, -.02, -.02), (k * .34, -.04, .42), .036); p.hose([(k * .1, .16, 0), (k * .22, .24, .2), (k * .12, .2, .42)], .022)
    p = part('chest', 'spine', (.1, .7))
    p.prism([(-.40, 0), (.40, 0), (.60, .52), (.56, .86), (-.56, .86), (-.60, .52)], .46, M.Translation((0, .26, .36)) @ rot(90), 'dark', .03)
    for k in (-1, 1):
        for i in range(3): p.box((.30, .06, .07), (k * .27, -.22, .56 + i * .12), (0, k * -8, k * 6), 'steel', .012)
        p.box((.20, .30, .24), (k * .50, 0, .98), mat='steel', bev=.03).cyl((k * .52, 0, 1.03), (k * .72, 0, 1.03), .115, 'dark').cyl((k * .62, 0, 1.03), (k * .68, 0, 1.03), .15, 'steel')
        p.hose([(k * .2, -.2, .45), (k * .36, -.32, .6), (k * .5, -.22, .86)], .024).hose([(k * .16, -.2, .47), (k * .3, -.3, .66), (k * .42, -.22, .92)], .016, 'copper')
        p.box((.16, .16, .30), (k * .22, .26, .92), (-8, 0, 0), 'paint2', .025, taper=(.8, .8)).cyl((k * .22, .30, 1.0), (k * .22, .36, 1.22), .05, 'steel').cyl((k * .22, .36, 1.21), (k * .22, .363, 1.225), .036, 'hot')
        p.box((.2, .26, .1), (k * .22, -.05, 1.24), (0, k * 16, 0), 'paint', .02)
    p.vent((0, .27, .60), .34, .42, rot(-90, 0, 180), n=7)
    p.cyl((0, 0, 1.18), (0, 0, 1.36), .085, 'dark').cyl((0, 0, 1.24), (0, 0, 1.27), .11, 'steel')
    # core: the hexagon that marks every Cytronium
    p = part('core', 'spine', (.1, .7), core=1)
    hexa = [(math.cos(rad(60 * i + 30)), math.sin(rad(60 * i + 30))) for i in range(6)]
    F = M.Translation((0, -.24, .74)) @ rot(90)
    p.prism([(a * .185, b * .185) for a, b in hexa], .09, F, 'steel', .016, inset=.86)
    p.prism([(a * .125, b * .125) for a, b in hexa], .035, F @ M.Translation((0, 0, .075)), 'core', .01, bmat='core')
    for i in range(6): p.box((.05, .02, .05), (math.cos(rad(60 * i)) * .2, -.27, .74 + math.sin(rad(60 * i)) * .2), (0, -60 * i, 0), 'accent', .006)
    # ---------------- head
    p = part('head', 'head', (.05, .55), tag='head'); p.xf = p.xf @ M.Scale(1.18, 4)
    p.box((.25, .28, .30), (0, .03, .24), mat='dark', bev=.03, taper=(.9, .86))
    p.prism([(-.15, .40), (.15, .40), (.18, .26), (.145, .16), (-.145, .16), (-.18, .26)], .34, M.Translation((0, .20, .06)) @ rot(90), 'paint', .022, inset=.94)      # helmet shell
    p.prism([(-.085, .10), (.085, .10), (.095, .02), (.045, -.075), (-.045, -.075), (-.095, .02)], .06, M.Translation((0, -.125, .19)) @ rot(90), 'steel', .012, inset=.8)  # face
    for i in range(3): p.box((.07 - i * .014, .02, .010), (0, -.186, .185 - i * .024), mat='black', bev=0)
    p.box((.27, .06, .06), (0, -.155, .305), (-14, 0, 0), 'black', .008)
    for k in (-1, 1):
        p.box((.095, .03, .024), (k * .062, -.185, .303), (0, k * -13, k * -10), 'core', .005, bmat='core')
        p.prism([(0, 0), (.10, .03), (.12, .20), (.04, .26), (0, .16)], .035, M.Translation((k * .155, -.17, .08)) @ rot(0, 0, 90) @ rot(90), 'paint2', .010)
        p.cyl((k * .14, .03, .25), (k * .215, .03, .25), .062, 'steel').cyl((k * .21, .03, .25), (k * .225, .03, .25), .035, 'accent')
    p.prism([(a * .04, b * .04) for a, b in hexa], .025, M.Translation((0, -.145, .395)) @ rot(90), 'core', .006, bmat='core')
    p.box((.12, .16, .05), (0, .06, .02), mat='steel')
    if crest == 'low':
        p.prism([(-.18, .36), (.02, .45), (.24, .50), (.20, .38)], .035, M.Translation((-.0175, 0, .02)) @ rot(0, 0, 90) @ rot(90), 'accent', .008)
    elif crest == 'slab':
        p.box((.34, .16, .07), (0, -.08, .405), (-10, 0, 0), 'paint', .018, taper=(.8, .8)).box((.12, .26, .06), (0, .02, .465), mat='accent', bev=.012, taper=(.6, .8))
        for k in (-1, 1): p.box((.05, .24, .22), (k * .2, .02, .2), mat='paint', bev=.015, taper=(.7, .8))
    elif crest == 'swept':
        for k in (-1, 1): p.prism([(-.10, .30), (.02, .40), (.42, .66), (.26, .34), (.12, .24)], .03, M.Translation((k * .165 - .015, 0, 0)) @ rot(0, 0, 90) @ rot(90), 'accent' if k else 'paint', .008)
        p.prism([(-.18, .37), (.0, .44), (.3, .46), (.2, .36)], .06, M.Translation((-.03, 0, .01)) @ rot(0, 0, 90) @ rot(90), 'paint2', .01)
    else:
        for k in (-1, 0, 1): p.box((.03, .2, .05), (k * .08, .03, .41), mat='steel', bev=.008)
    # ---------------- arms (left, mirrored below)
    L = []
    p = part('armU_L', 'armU_L', (.15, .85)); L.append(p)
    p.cyl((-.14, 0, 0), (.13, 0, 0), .165, 'dark', seg=22, bev=.02).cyl((.11, 0, 0), (.15, 0, 0), .11, 'steel').cyl((.14, 0, 0), (.165, 0, 0), .05, 'accent')
    p.box((.17, .22, .60), (.02, 0, -.45), mat='dark', bev=.025, taper=(1.1, 1.1))
    p.box((.21, .12, .34), (.02, -.10, -.42), mat='steel', bev=.02).prism([(-.09, .2), (.09, .2), (.11, 0), (.06, -.2), (-.06, -.2), (-.11, 0)], .05, M.Translation((.02, -.15, -.42)) @ rot(90), 'paint2', .014, inset=.85)
    p.piston((-.05, .16, -.12), (-.03, .15, -.78), .04).hose([(.1, .1, -.12), (.17, .13, -.45), (.08, .1, -.8)], .02)
    p.cyl((-.12, 0, -.94), (.14, 0, -.94), .125, 'steel', bev=.015).cyl((-.14, 0, -.94), (.16, 0, -.94), .07, 'dark').cyl((.15, 0, -.94), (.17, 0, -.94), .04, 'accent')
    p = part('armF_L', 'armF_L', (.2, .9)); L.append(p)
    p.box((.23, .28, .68), (0, 0, -.44), mat='dark', bev=.03, taper=(1.12, 1.12))
    p.box((.12, .33, .50), (.02, 0, -.42), mat='steel', bev=.02)
    p.prism([(-.12, .26), (.12, .26), (.14, .08), (.09, -.30), (-.09, -.30), (-.14, .08)], .06, M.Translation((0, -.155, -.42)) @ rot(90), 'paint', .018, inset=.84)
    p.vent((0, -.222, -.34), .12, .2, rot(90), n=4)
    p.piston((-.13, .08, -.12), (-.11, .06, -.74), .032).piston((-.13, -.06, -.14), (-.11, -.05, -.74), .026)
    p.cyl((0, 0, -.76), (0, 0, -.90), .105, 'steel').cyl((0, 0, -.80), (0, 0, -.83), .13, 'dark')
    p.hose([(.05, .15, -.1), (.07, .21, -.4), (.04, .12, -.76)], .02).hose([(-.03, .15, -.12), (-.02, .20, -.42), (-.03, .12, -.76)], .016, 'copper')
    p = part('hand_L', 'hand_L', (.2, .85), tag='hand'); L.append(p)
    p.box((.12, .24, .20), (0, 0, -.12), mat='dark', bev=.02).box((.05, .20, .16), (.065, 0, -.12), mat='paint', bev=.014)
    for i in range(4):
        y = -.09 + i * .06; c = 1 - abs(i - 1.4) * .08
        p.box((.055, .048, .13 * c), (.005, y, -.275), (0, 14, 0), 'steel', .01).box((.048, .042, .12 * c), (-.035, y, -.375), (0, 36, 0), 'dark', .01, taper=(.8, .8)).cyl((-.02, y - .025, -.225), (-.02, y + .025, -.225), .024, 'worn', seg=8, bev=0)
    p.box((.05, .055, .13), (-.05, -.14, -.17), (28, 12, 0), 'steel', .01).box((.045, .045, .10), (-.075, -.17, -.27), (4, 18, 0), 'dark', .01)
    # ---------------- legs
    p = part('legT_L', 'legT_L', (.1, .8)); L.append(p)
    p.cyl((-.16, 0, 0), (.17, 0, 0), .165, 'dark', seg=22, bev=.02).cyl((.16, 0, 0), (.20, 0, 0), .11, 'steel').cyl((.19, 0, 0), (.21, 0, 0), .05, 'accent')
    p.box((.24, .28, .78), (0, .01, -.55), mat='dark', bev=.03, taper=(1.15, 1.1))
    p.box((.30, .14, .5), (0, .02, -.52), mat='steel', bev=.02)
    p.prism([(-.14, .30), (.14, .30), (.16, .1), (.11, -.32), (-.11, -.32), (-.16, .1)], .06, M.Translation((0, -.135, -.52)) @ rot(90), 'paint2', .018, inset=.85)
    for k in (-1, 1): p.piston((k * .15, .1, -.18), (k * .12, .12, -.95), .042)
    p.hose([(.05, .16, -.15), (.09, .23, -.5), (.03, .17, -.9)], .024)
    p = part('legS_L', 'legS_L', (.12, .85)); L.append(p)
    p.cyl((-.17, 0, 0), (.17, 0, 0), .135, 'steel', seg=20, bev=.018).cyl((-.19, 0, 0), (.19, 0, 0), .075, 'dark').cyl((.185, 0, 0), (.20, 0, 0), .045, 'accent').cyl((-.20, 0, 0), (-.185, 0, 0), .045, 'accent')
    p.prism([(-.10, .14), (.10, .14), (.14, .02), (.07, -.16), (-.07, -.16), (-.14, .02)], .08, M.Translation((0, -.12, .0)) @ rot(90), 'paint', .02, inset=.72)
    for k in (-1, 1): p.box((.10, .26, .86), (k * .095, 0, -.55), mat='dark', bev=.022, taper=(1.05, 1.15))
    p.box((.12, .2, .7), (0, .02, -.56), mat='steel', bev=.015)
    for i in range(4): p.box((.10, .05, .05), (0, -.10, -.32 - i * .13), mat='worn', bev=.01)
    p.piston((0, .17, -.18), (0, .14, -1.02), .055, .5).hose([(.12, .12, -.2), (.17, .2, -.6), (.1, .1, -1.0)], .02).hose([(-.12, .12, -.2), (-.17, .2, -.6), (-.1, .1, -1.0)], .02, 'copper')
    p = part('foot_L', 'foot_L', (.15, .9)); L.append(p)
    p.cyl((-.14, 0, 0), (.14, 0, 0), .10, 'steel').cyl((-.155, 0, 0), (.155, 0, 0), .05, 'dark')
    side = M.Translation((-.15, 0, 0)) @ rot(0, 0, 90) @ rot(90)
    p.prism([(-.32, -.36), (.18, -.36), (.20, -.22), (.10, -.06), (-.10, -.04), (-.30, -.20)], .30, side, 'dark', .02)
    for k in (-1, 1):
        q = M.Translation((k * .085 - .07, 0, 0)) @ rot(0, 0, 90) @ rot(90)
        p.prism([(-.62, -.36), (-.28, -.36), (-.24, -.16), (-.40, -.18), (-.60, -.29)], .14, q, 'paint', .016)
        p.box((.10, .10, .05), (k * .085, -.57, -.335), mat='worn', bev=.012)
        p.piston((k * .10, -.06, -.02), (k * .09, -.30, -.17), .03)
    p.prism([(.14, -.36), (.36, -.36), (.34, -.26), (.16, -.14)], .16, M.Translation((-.08, 0, 0)) @ rot(0, 0, 90) @ rot(90), 'paint2', .014)
    p.vent((0, -.34, -.165), .15, .13, rot(24), n=3)
    return out + [q.mirror() for q in L]
