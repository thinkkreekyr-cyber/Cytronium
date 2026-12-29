"""VANTA GT: mid-engine sports car, 4.7 m. Original design."""
from kit import *
from frame import frame, skeleton

ROWS = {
    -2.32: [(.70, .22), (.80, .34), (.80, .46), (.66, .55), (.38, .58), (0, .59)],
    -2.00: [(.86, .17), (.95, .36), (.96, .58), (.80, .68), (.45, .68), (0, .69)],
    -1.42: [(.92, .16), (1.00, .38), (1.00, .73), (.84, .86), (.46, .77), (0, .77)],
    -0.78: [(.92, .16), (.99, .36), (.97, .70), (.84, .83), (.50, .85), (0, .87)],
    -0.02: [(.90, .16), (.97, .34), (.96, .70), (.85, .84), (.57, 1.13), (0, 1.17)],
    0.62: [(.91, .16), (.98, .34), (.98, .74), (.87, .88), (.55, 1.13), (0, 1.17)],
    1.38: [(.95, .16), (1.02, .38), (1.03, .80), (.88, .94), (.48, .98), (0, 1.00)],
    2.00: [(.93, .20), (1.00, .40), (1.00, .78), (.86, .89), (.46, .87), (0, .87)],
    2.32: [(.88, .26), (.95, .42), (.94, .70), (.82, .84), (.44, .85), (0, .85)],
}
B = Loft(ROWS)
FA, RA, WR = -1.42, 1.38, .36
UP, FWD, OUT, BACK, FRONT, DN = (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)


def section(y, k=1.0, z0=None):
    pts = [(B(y, j).x * k, B(y, j).z) for j in range(6)]
    pts[-1] = (.004, pts[-1][1]); return pts + [(.004, pts[0][1])]


def build():
    L, C = [], []
    def v(name, bone, t, lift=(0, 0, 0), side=True, **k):
        p = Part(name, bone, 'v', t, lift, **k); (L if side else C).append(p); return p

    p = v('hood_L', 'spine', (.18, .72), (.25, -.55, .1))
    p.patch(B, -1.98, -1.37, 3.02, 4.98, 5, 6, .04)
    p.box((.05, .5, .012), (.10, -1.66, .745), (7, 0, 0), 'accent', .004).box((.22, .40, .02), (.45, -1.62, .740), (7, 0, 0), 'paint2', .008)
    p.box((.62, .05, .05), (.42, -1.66, .655), mat='dark').box((.05, .5, .05), (.42, -1.66, .650), mat='steel')
    p.to((.43, -.50, 4.04), UP, FWD, (.24, -1, .10), (-.10, 0, 1))
    p = v('hoodB_L', 'spine', (.22, .78), (.35, -.40, 0))
    p.patch(B, -1.355, -.80, 3.02, 4.98, 5, 6, .04)
    p.vent((.43, -1.10, .815), .20, .34, rot(9), n=6, d=.03).box((.05, .46, .012), (.10, -1.08, .818), (10, 0, 0), 'accent', .004)
    p.box((.62, .05, .05), (.42, -1.1, .70), mat='dark').box((.05, .46, .05), (.42, -1.1, .70), mat='steel')
    p.to((.37, -.385, 3.50), UP, FWD, (.34, -1, -.30), (-.22, 0, 1))

    p = v('nose_L', 'spine', (.25, .80), (.35, -.35, .25))
    p.patch(B, -2.32, -2.02, .05, 4.98, 3, 14, .035, angle=30)
    sec = section(-2.33); T = M.Translation((0, -2.31, 0)) @ rot(90)
    p.prism([(x * .97, z) for x, z in sec], .03, T, 'paint', .008)
    p.box((.42, .06, .12), (.46, -2.35, .33), mat='black', bev=.01)
    for i in range(4): p.box((.40, .05, .012), (.46, -2.365, .29 + i * .027), (12, 0, 0), 'dark', .003)
    p.box((.34, .05, .025), (.50, -2.35, .485), (0, 6, 0), 'lamp', .004, bmat='lamp').box((.36, .05, .06), (.50, -2.335, .485), (0, 6, 0), 'black', .006)
    p.box((.03, .05, .10), (.70, -2.35, .43), (0, -18, 0), 'lamp', .004, bmat='lamp')
    p.box((.80, .16, .025), (.40, -2.36, .20), mat='black', bev=.006).box((.02, .14, .07), (.70, -2.36, .235), mat='accent', bev=.004)
    p.to((.53, -.36, 4.43), FWD, UP, (.34, -1, .12), (-.12, 0, 1))

    arch = lambda y, r=.425: [((.5, y, WR), (1.3, y, WR), r)]
    p = v('fender_L', 'armU_L', (.10, .70), (.55, 0, .25))
    p.patch(B, -2.0, -.79, .05, 2.98, 14, 9, .035, cuts=arch(FA), angle=30)
    p.box((.02, .22, .08), (.985, -.92, .52), mat='black', bev=.006).box((.015, .20, .012), (.992, -.92, .53), mat='accent', bev=.003)
    p.to((1.26, .02, 4.16), OUT, FWD, (1, 0, .30), (-.30, 0, 1))
    w = v('wheelF_L', 'armU_L', (.10, .70), (.55, 0, .25), wheel=0)
    w.wheel((.87, FA, WR), WR, .25); w.T = p.T.copy(); w.pivot = (.87, FA, WR)

    p = v('door_L', 'armF_L', (.22, .84), (.60, 0, .1))
    p.patch(B, -.77, .60, 1.02, 2.98, 8, 6, .045)
    p.box((.012, .16, .022), (.985, .38, .66), mat='black', bev=.004).box((.02, .9, .03), (.985, -.08, .40), (0, 0, 0), 'accent', .005)
    p.box((.17, .09, .10), (1.05, -.50, .93), (0, 0, 8), 'paint2', .018, taper=(.85, .8)).box((.10, .03, .03), (.95, -.49, .875), (0, -30, 0), 'dark', .005)
    p.to((1.20, .02, 2.72), OUT, FWD, (1, 0, 0), (0, 0, 1))

    p = v('window_L', 'armU_L', (.15, .75), (.4, .35, .2))
    p.patch(B, -.66, .98, 3.04, 3.94, 10, 2, .025, mat='glass', bev=.005)
    p.to((1.14, .22, 3.62), (.7, 0, .7), FWD, (.55, 1, 0), (0, 0, 1))

    p = v('sill_L', 'legT_L', (.22, .80), (.5, 0, 0))
    p.patch(B, -.76, .92, .04, .98, 8, 2, .04, mat='paint2')
    p.to((.70, .03, 2.02), OUT, FWD, (1, 0, 0), (0, 0, 1))

    p = v('screen_L', 'spine', (.05, .60), (.2, .55, 0))
    p.patch(B, -.76, -.04, 4.02, 4.99, 5, 4, .03, mat='glass', bev=.006)
    p.box((.03, .74, .03), (.535, -.40, 1.005), (21.5, 0, -4.5), 'paint', .006)
    p.to((.30, .46, 3.66), (0, -.38, 1), FWD, (.25, 1, .1), (0, 0, 1))

    p = v('roof', 'spine', (.05, .60), (0, .7, 0), side=False)
    p.patch(B, -.02, .66, 4.03, 5, 5, 4, .035, both=True, mat='paint')
    p.box((.20, .50, .05), (0, .34, 1.18), mat='paint2', bev=.015, taper=(.7, .7)).vent((0, .30, 1.207), .11, .3, rot(), n=5, d=.025)
    p.to((0, .60, 3.98), UP, FWD, (0, 1, .15), (0, 0, 1))

    p = v('louvre_L', 'legT_L', (.20, .80), (.2, -.45, .1))
    p.patch(B, .69, 1.74, 4.03, 4.99, 6, 3, .035, mat='paint2')
    for i in range(5): p.box((.36, .11, .02), (.25, .82 + i * .18, 1.165 - .034 * i - .008 * i * i), (-14 + 16, 0, 0), 'black', .005).box((.36, .02, .012), (.25, .77 + i * .18, 1.178 - .034 * i - .008 * i * i), mat='accent' if i == 0 else 'steel', bev=.003)
    p.to((.42, -.255, 2.06), (0, .2, 1), FWD, (.06, -1, .1), (0, 0, 1))

    p = v('deck_L', 'legS_L', (.25, .85), (.35, -.4, 0))
    p.patch(B, 1.77, 2.31, 3.02, 4.99, 4, 6, .035)
    p.box((.86, .15, .025), (.43, 2.31, .925), (8, 0, 0), 'paint2', .008).box((.025, .10, .07), (.55, 2.26, .885), mat='dark')
    p.to((.43, -.25, .93), UP, FWD, (.08, -1, .14), (1, 0, .0), None)

    p = v('quarter_L', 'legS_L', (.12, .72), (.45, 0, 0))
    p.patch(B, .63, 2.31, .05, 2.98, 16, 9, .035, cuts=arch(RA, .43), angle=30)
    p.patch(B, 1.02, 2.31, 3.03, 3.97, 8, 3, .03)
    p.prism([(0, 0), (.34, .05), (.30, .22), (.05, .20)], .03, M.Translation((.955, .66, .50)) @ rot(0, 0, 90) @ rot(90), 'black', .008)
    for i in range(3): p.box((.02, .24, .014), (.993, .83, .555 + i * .05), (6, 0, 0), 'steel', .003)
    p.to((.74, .06, .92), OUT, FWD, (1, 0, .06), (0, 0, 1))
    w = v('wheelR_L', 'legS_L', (.12, .72), (.45, 0, 0), wheel=1)
    w.wheel((.88, RA, WR), WR, .29); w.T = p.T.copy(); w.pivot = (.88, RA, WR)

    p = v('tail_L', 'legS_L', (.30, .90), (.1, .45, 0))
    p.prism([(x * .985, z) for x, z in section(2.32)], .04, M.Translation((0, 2.36, 0)) @ rot(90), 'black', .01)
    p.prism([(.02, .60), (.86, .56), (.88, .74), (.80, .81), (.02, .82)], .035, M.Translation((0, 2.39, 0)) @ rot(90), 'paint', .01)
    p.box((.74, .03, .028), (.44, 2.395, .70), (0, 2.5, 0), 'tail', .004, bmat='tail').box((.78, .025, .07), (.44, 2.388, .70), (0, 2.5, 0), 'black', .006)
    for i in range(3): p.box((.02, .26, .16), (.18 + i * .2, 2.32, .26), mat='dark', bev=.005)
    p.ring((.42, 2.30, .45), (.42, 2.44, .45), .075, .058, 'steel', mi='hot', seg=18)
    p.to((.42, .33, .62), BACK, UP, (0, 1, .1), (1, 0, 0))

    # underbody
    p = v('belly_L', 'pelvis', (.05, .55), (.2, .3, 0))
    p.box((.60, 1.02, .03), (.31, .0, .17), mat='paint2', bev=.01)
    for k in (.12, .5): p.box((.06, .94, .03), (k, .0, .15), mat='dark')
    p.vent((.31, .1, .152), .24, .5, rot(180), n=6, d=.03)
    p.to((.36, .30, 2.36), DN, FWD, (.30, 1, .22), (-.12, 0, 1))
    p = v('tray_L', 'spine', (.05, .55), (.3, 0, 0))
    p.box((.60, .62, .03), (.31, -.86, .17), mat='paint2', bev=.01).box((.08, .56, .03), (.31, -.86, .15), mat='steel')
    p.to((.56, -.02, 3.42), DN, FWD, (1, -.25, -.1), (0, 0, 1))

    parts = frame(1.0, 1.0, 1.0, 'low')
    # ---- wrist blaster: folds out of the right forearm, or up through the hood
    parts += blaster(1.0, 1.02, hood=V((0, -1.30, .80)))
    parts += C + L + [q.mirror() for q in L]
    veh = dict(pelvis=((0, .30, .46), (0, 0, 0)), spine=((0, .10, .44), (0, 0, 0)), head=((0, -.62, .44), (0, 0, 0)),
               armU_L=((.66, -.72, .44), (0, 0, 0)), armF_L=((.66, .04, .44), (0, 0, 0)), hand_L=((.64, .72, .44), (0, 0, 0)),
               legT_L=((.28, .30, .45), (0, 0, 0)), legS_L=((.28, .92, .48), (0, 0, 0)), foot_L=((.28, 1.78, .52), (-72, 0, 0)))
    bones = skeleton(1.0, veh)
    pokes(parts, bones, lambda x, y: max((B(y, 5 * i / 40).z for i in range(41) if B(y, 5 * i / 40).x >= abs(x) - .03), default=.2) if abs(y) < 2.3 else 0)
    extra = dict(label='Vanta GT', kind='car', height=5.2, sole=.36, size=[2.06, 1.20, 4.75],
                 wheels=[dict(x=.87, z=1.42, y=WR, r=WR, steer=1), dict(x=.88, z=-1.38, y=WR, r=WR, drive=1)])
    return parts, bones, extra


def blaster(s, armx, hood, wide=1.0, arm_y=0.0, k=1.0):
    """weapon parts: stowed on the right forearm; 'rd' = unfolded on the arm; 'vd' = unfolded on the vehicle"""
    out = []; x = -armx * wide
    def w(name, t, **q):
        p = Part(name, 'armF_R', 'r', t, weapon=1, **q); p.xf = M.Scale(s, 4) @ M.Translation((x, arm_y, 2.55)) @ M.Scale(k, 4); out.append(p); return p
    # stowed on the front of the forearm, which is the top when the arm is raised to aim
    G = -.33
    a = w('gun_body', (.0, .55)); a.box((.20, .16, .44), (0, G, .10), mat='paint2', bev=.022, taper=(.85, .9)).box((.12, .06, .34), (0, G - .09, .10), mat='accent', bev=.012)
    a.vent((-.105, G, .1), .1, .3, rot(0, -90), n=5, d=.03); a.vent((.105, G, .1), .1, .3, rot(0, 90), n=5, d=.03)
    a.cyl((0, G, -.12), (0, G, -.20), .085, 'steel')
    b = w('gun_barrel', (.35, .95)); b.ring((0, G, -.18), (0, G, .26), .062, .036, 'dark', mi='core').ring((0, G, -.18), (0, G, -.10), .078, .038, 'steel', mi='core').ring((0, G, .02), (0, G, .06), .074, .04, 'steel')
    for i in range(6): b.box((.018, .018, .30), (math.cos(i * math.pi / 3) * .066, G + math.sin(i * math.pi / 3) * .066, .06), mat='worn', bev=.003)
    c1 = w('gun_fin_a', (.45, 1.0)); c1.prism([(-.18, -.05), (.14, -.05), (.20, .02), (-.10, .06)], .03, M.Translation((-.13, G, .1)) @ rot(0, -90), 'paint', .008)
    c2 = w('gun_fin_b', (.45, 1.0)); c2.prism([(-.18, -.05), (.14, -.05), (.20, .02), (-.10, .06)], .03, M.Translation((.10, G, .1)) @ rot(0, -90), 'paint', .008)
    # deployed: body slides past the wrist, barrel telescopes, fins swing out
    S = lambda *v: V(v) * s * k
    c = V((x, arm_y, 2.55)) * s
    def about(pt, r): pt = V(pt); return M.Translation(pt) @ r @ M.Translation(-pt)
    body = M.Translation(S(0, .14, -.40))
    a.robDep = body; b.robDep = M.Translation(S(0, .14, -.76))
    c1.robDep = body @ about(c + S(-.11, G, .1), rot(0, 38, 0)); c2.robDep = body @ about(c + S(.11, G, .1), rot(0, -38, 0))
    out_hood = hood; a.G = b.G = c1.G = c2.G = G
    a.tags['hood'] = 1
    a.mount = b.mount = c1.mount = c2.mount = (c, S, out_hood)
    return out


def mount_blaster(parts, bones, hood, k=1.0):
    """place the unfolded blaster on the vehicle, muzzle forward"""
    br, bv = bones['armF_R'][1], bones['armF_R'][2]; ride = bv @ br.inverted()
    for p in parts:
        if not p.tags.get('weapon'): continue
        c, S, _ = p.mount; ctr = c + S(0, p.G, .10)
        world = M.Translation(V(hood)) @ rot(-90) @ M.Translation(-ctr)
        rel = p.robDep if p.name != 'gun_body' else M.Identity(4)
        if p.name == 'gun_barrel': rel = M.Translation(S(0, 0, -.36))
        elif 'fin' in p.name: rel = M.Translation(-S(0, .14, -.40)) @ p.robDep
        p.vehDep = world @ rel @ ride.inverted()
