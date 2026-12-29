"""renders and exports a robot: python3 blender/studio.py scout out.png view[,view..] W H samples | --blend path"""
import sys, importlib
from kit import *
import palettes


def pose(bones, turn):
    """turn: {bone: (rx, ry, rz)} degrees about the joint -> world matrix per bone"""
    W = {}
    for b, (par, br, _) in bones.items():
        loc = (bones[par][1].inverted() @ br) if par else br; s = -1 if b.endswith('_R') else 1; r = turn.get(b[:-2] if b[-2:] in ('_L', '_R') else b, (0, 0, 0))
        W[b] = (W[par] if par else M.Identity(4)) @ loc @ rot(r[0], r[1] * s, r[2] * s)
    return W


APOSE = dict(armU=(4, -30, 0), armF=(-14, -4, 0), hand=(0, 6, 0), legT=(0, -7, 6), foot=(0, 7, 4), head=(-3, 0, 0))


def materials(pal):
    out = []
    for n in PAL:
        c, ro, me, gl = pal[n]; m = bpy.data.materials.new(n); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ro; m.diffuse_color = (*c, 1)
        if gl: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = gl
        if gl and pal.get('inky'): b.inputs['Base Color'].default_value = (*[x * .12 for x in c], 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Roughness'].default_value = .9
        if not gl and n != 'glass':
            no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 7; co = N.new('ShaderNodeTexCoord'); K.new(co.outputs['Object'], no.inputs['Vector'])
            mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; g_ = .25 if n in pal.get('gloss', ()) else 1; mr.inputs['To Min'].default_value = ro - .09 * g_; mr.inputs['To Max'].default_value = min(1, ro + .12 * g_); K.new(no.outputs['Fac'], mr.inputs['Value']); K.new(mr.outputs[0], b.inputs['Roughness'])
            ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .10; ao.samples = 4; ao.inputs['Color'].default_value = (*c, 1)      # grime in the seams
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*[x * .22 for x in c], 1); mx.inputs[7].default_value = (*c, 1); K.new(ao.outputs['AO'], mx.inputs[0]); K.new(mx.outputs[2], b.inputs['Base Color'])
        if n in pal.get('dusty', ()):      # sun-faded patches, grime and chipped paint
            n1, n2 = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.7; n1.inputs['Detail'].default_value = 9; n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 12; n2.inputs['Roughness'].default_value = .72; K.new(co.outputs['Object'], n1.inputs['Vector']); K.new(co.outputs['Object'], n2.inputs['Vector'])
            def ramp(src, lo, hi): q = N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = lo; q.inputs['From Max'].default_value = hi; K.new(src.outputs['Fac'], q.inputs['Value']); return q.outputs[0]
            def blend(fac, A, col): q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; K.new(fac, q.inputs[0]); K.new(A, q.inputs[6]); q.inputs[7].default_value = (*col, 1); return q.outputs[2]
            x_ = blend(ramp(n1, .52, .80), mx.outputs[2], [min(1, v * 1.75 + .012) for v in c]); x_ = blend(ramp(n1, .47, .25), x_, [v * .42 for v in c]); x_ = blend(ramp(n2, .660, .675), x_, (.17, .165, .155)); K.new(x_, b.inputs['Base Color'])
        if n in pal.get('gloss', ()): b.inputs['Coat Weight'].default_value = .85; b.inputs['Coat Roughness'].default_value = .06
        if n in pal.get('weave', ()):      # carbon fibre: two-tone 2 cm twill
            ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 95; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (.6, .5, .78); K.new(tc.outputs['Object'], mp.inputs[0]); K.new(mp.outputs[0], ck.inputs[0])
            ck.inputs[1].default_value = (*[x * .55 for x in c], 1); ck.inputs[2].default_value = (*[min(1, x * 4.2) for x in c], 1); K.new(ck.outputs[0], b.inputs['Base Color'])
        out.append(m)
    return out


def obj(p, verts, mats, name=None):
    me = bpy.data.meshes.new(name or p.name); me.from_pydata([tuple(v) for v in verts], [], p.f)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', p.m); me.polygons.foreach_set('use_smooth', [True] * len(p.f)); me.update(); me.set_sharp_from_angle(angle=rad(38))
    o = bpy.data.objects.new(name or p.name, me); bpy.context.scene.collection.objects.link(o); return o


def stage(h):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .60, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    def area(loc, at, size, e, col=(1, 1, 1)):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return o
    k = h / 5.3; area_ = area; area = lambda l, a, sz, e, c: area_([x * k for x in l], a, sz * k, e * k * k, c)
    L = [area((-4.5, -6, 7), (0, 0, h * .55), 3.0, 1350, (1, .97, .93)), area((6, -4, 3.5), (0, 0, h * .5), 4, 520, (.85, .92, 1)), area((3.5, 6, 6.5), (0, 0, h * .6), 2.5, 1900, (.80, .90, 1)), area((-5, 5, 4), (0, 0, h * .5), 2.5, 1100, (.9, .95, 1))]
    B0 = 4 * max(1, k) ** 2; prof = [(-70, 0), (B0, 0)] + [(B0 + 7 * math.sin(rad(k)), 7 - 7 * math.cos(rad(k))) for k in range(6, 91, 6)] + [(B0 + 7, 40)]      # studio sweep, turns with the camera
    me = bpy.data.meshes.new('floor'); me.from_pydata([(x, y, z) for y, z in prof for x in (-120, 120)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('floor', me); sc.collection.objects.link(o); m = bpy.data.materials.new('floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.115, .125, .14, 1); b.inputs['Roughness'].default_value = .75; me.materials.append(m)
    piv = bpy.data.objects.new('rig', None); sc.collection.objects.link(piv)
    for l in L + [o]: l.parent = piv
    return piv


VIEWS = dict(front=(0, 6), iso=(36, 10), side=(90, 5), back=(180, 6), rear=(145, 14), car=(38, 16), carrear=(145, 18), carside=(90, 4), head=(24, 4), foot=(40, 16), chest=(20, 4), hand=(-30, 4), arm=(-62, 8))
AIM = dict(car=(2.7, .62), carrear=(2.7, .62), carside=(2.5, .7), head=(.72, 4.85), foot=(1.25, .75), chest=(1.35, 4.0), hand=(1.2, 2.9), arm=(.95, 3.15, -1.45))


def render(mod, out, views, W, H, spp, turn=APOSE, zoom=None, dep=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); mdl = importlib.import_module(mod); parts, bones = mdl.build(); mats = materials(getattr(palettes, mod.upper()))
    P_ = pose(bones, turn); sc = bpy.context.scene; R, Vh = [], []
    for p in parts:
        D = P_[p.bone] @ bones[p.bone][1].inverted() @ (p.robDep if dep and p.robDep else M.Identity(4)); T = p.T if p.space == 'v' else M.Identity(4); R.append(obj(p, [D @ (T @ v) for v in p.v], mats))
        if any(x.startswith('car') for x in views): Dv = M.Identity(4) if p.space == 'v' else bones[p.bone][2] @ bones[p.bone][1].inverted(); Vh.append(obj(p, [Dv @ v for v in p.v], mats))
    lo = min((o.matrix_world @ V(v.co)).z for o in R for v in o.data.vertices); hi = max(v.co.z for o in R for v in o.data.vertices)
    for o in R: o.location.z = -lo
    print('height', round(hi - lo, 2), 'tris', sum(len(f) - 2 for p in parts for f in p.f), 'parts', len(parts)); hgt = hi - lo
    VW, AM = {**VIEWS, **getattr(mdl, 'VIEWS', {})}, {**AIM, **getattr(mdl, 'AIM', {})}; piv = stage(hgt); cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 5; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35; sc.render.image_settings.file_format = 'PNG'
    for n in views:
        yaw, pit = VW[n]; isc = n.startswith('car')
        for o in R: o.hide_render = isc
        for o in Vh: o.hide_render = not isc
        half, cz, *ox = AM.get(n, (zoom or hgt * .56, hgt * .485)); lens = 70; cam.lens = lens; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; d = half / (12 / lens); a, e = rad(yaw), rad(pit)
        if isc: d = AM[n][0] / (12 / lens) * H / W 
        cx = V((ox[0] if ox else 0, 0, cz))
        if n in ('foot',): cx.x = 0
        co.location = cx + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (cx - co.location).to_track_quat('-Z', 'Y').to_euler(); piv.rotation_euler = (0, 0, a)
        sc.render.filepath = out.replace('.png', f'_{n}.png'); bpy.ops.render.render(write_still=True)



def export(mod, path, turn=APOSE, f0=1, f1=80):
    """openable .blend: every panel, wheel and joint its own object, origin on its hinge, parented to JOINT_ empties. Frame 1 = vehicle, frame 80 = robot in A-pose"""
    bpy.ops.wm.read_factory_settings(use_empty=True); mdl = importlib.import_module(mod); parts, bones = mdl.build(); mats = materials(getattr(palettes, mod.upper())); A = pose(bones, turn); sc = bpy.context.scene; E = {}
    co = {n: bpy.data.collections.new(n) for n in ('Joints', 'Robot_Frame', 'Car_Panels', 'Wheels')}; [sc.collection.children.link(c) for c in co.values()]
    lift = -min((A[p.bone] @ bones[p.bone][1].inverted() @ ((p.T if p.space == 'v' else M.Identity(4)) @ v)).z for p in parts for v in p.v); A = {b: (M.Translation((0, 0, lift)) @ m) for b, m in A.items()}
    J_ = max(5.2, bones['head'][1].to_translation().z * 1.13)
    def key(o, fr, m): o.location, o.rotation_quaternion, _ = m.decompose(); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
    for b, (par, br, bv) in bones.items():
        e = bpy.data.objects.new('JOINT_' + b, None); e.empty_display_size = .15; e.empty_display_type = 'SPHERE'; e.rotation_mode = 'QUATERNION'; co['Joints'].objects.link(e); E[b] = e; e.parent = E.get(par)
        ia, iv = (A[par].inverted(), bones[par][2].inverted()) if par else (M.Identity(4),) * 2; key(e, f0 + 8, iv @ bv); key(e, f1 - 12, ia @ A[b])
    for i, p in enumerate(parts):
        T = p.T if p.space == 'v' else M.Identity(4); c = M.Translation(V(p.pivot) if p.pivot else (sum(p.v, V()) / len(p.v))); w = 'wheel' in p.tags
        if w: c = M.Translation(p.center())
        br, bv = bones[p.bone][1], bones[p.bone][2]; q = Part(p.name, p.bone); q.f, q.m = p.f, p.m; o = obj(q, [c.inverted() @ v for v in p.v], mats); sc.collection.objects.unlink(o); co['Wheels' if w else 'Car_Panels' if p.space == 'v' else 'Robot_Frame'].objects.link(o)
        o.parent = E[p.bone]; o.rotation_mode = 'QUATERNION'; k = (i * 7) % 12 if p.space == 'v' else 0; vh = bv.inverted() @ (c if p.space == 'v' else bv @ br.inverted() @ c); key(o, f0 + k, vh); key(o, f1 - 12 + k, br.inverted() @ T @ c)
        if p.robDep: key(o, f1 + 5, br.inverted() @ T @ c); key(o, f1 + (12 if p.space == 'v' and 'exhaust' not in p.name else 25), br.inverted() @ p.robDep @ T @ c)      # hatch opens, then the weapon slides out
    sc.frame_start, sc.frame_end = f0, f1 + 25; sc.frame_set(f1); sc.timeline_markers.new('vehicle', frame=f0); sc.timeline_markers.new('robot', frame=f1); sc.timeline_markers.new('weapon out', frame=f1 + 25); K_ = J_ / 5.2; stage(J_); cam = bpy.data.cameras.new('Camera'); cam.lens = 60; o = bpy.data.objects.new('Camera', cam); o.location = V((7.2, -9.8, 3.6)) * K_ * (1.25 if K_ > 1.2 else 1); o.rotation_euler = (V((0, 0, 2.5 * K_)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; sc.render.engine = 'CYCLES'; sc.cycles.samples = 64
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print('saved', path, len(parts), 'parts', len(E), 'joints')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[1].endswith('.blend'): export(a[0], a[1]); sys.exit()
    render(a[0], a[1], a[2].split(','), int(a[3]), int(a[4]), int(a[5]), dep='deploy' in a)
