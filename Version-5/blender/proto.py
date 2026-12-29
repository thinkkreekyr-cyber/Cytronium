"""Protoform: Cytronium before the first scan. Bare frame with light plating."""
from kit import *
from frame import frame, skeleton
from car import blaster


def build():
    L = []
    def r(name, bone, xf):
        p = Part(name, bone, 'r', (.1, .8)); p.xf = xf; L.append(p); return p
    p = r('pec_L', 'spine', M.Translation((.36, -.24, 4.0)) @ rot(0, 0, 12) @ rot(90))
    p.prism([(-.17, -.02), (-.05, -.24), (.18, -.20), (.24, .08), (.16, .22), (-.10, .20)], .08, None, 'paint', .02, inset=.86).box((.18, .03, .02), (.04, .02, .09), mat='core', bev=.004, bmat='core')
    p = r('rib_L', 'spine', M.Translation((.40, -.18, 3.62)) @ rot(0, 0, 22) @ rot(90)); p.prism([(-.10, .10), (.12, .14), (.08, -.12), (-.08, -.10)], .06, None, 'paint2', .016, inset=.85)
    p = r('pad_L', 'armU_L', M.Translation((1.14, 0, 4.14)) @ rot(0, 72, 0)); p.prism([(-.26, -.16), (.06, -.22), (.26, -.12), (.26, .12), (.06, .22), (-.26, .16)], .07, None, 'paint', .022, inset=.8).box((.20, .06, .02), (.02, 0, .075), mat='accent', bev=.005)
    p = r('shin_L', 'legS_L', M.Translation((.42, -.17, .98)) @ rot(90)); p.prism([(-.13, .34), (.13, .34), (.17, .10), (.09, -.42), (-.09, -.42), (-.17, .10)], .08, None, 'paint', .022, inset=.8).box((.03, .40, .02), (0, 0, .085), mat='accent', bev=.005)
    p = r('hip_L', 'legT_L', M.Translation((.62, 0, 2.22)) @ rot(0, 84, 0)); p.prism([(-.30, -.10), (.28, -.14), (.34, 0), (.28, .14), (-.30, .10)], .05, None, 'paint2', .016, inset=.86)
    parts = frame(1.0, 1.0, 1.04, 'none') + blaster(1.0, 1.02, None) + L + [q.mirror() for q in L]
    return parts, skeleton(1.0, {n: ((0, 0, 0), (0, 0, 0)) for n in ()}), dict(label='Protoform', kind='proto', height=5.2, sole=.36, size=[2, 2, 2], wheels=[])
