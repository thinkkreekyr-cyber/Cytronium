"""python3 build.py [proto car truck jet]  ->  ../assets/*.glb + *.json"""
import sys, os, importlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import palettes
from car import mount_blaster
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); os.makedirs(OUT, exist_ok=True)
for n in sys.argv[1:] or ['proto', 'car', 'truck', 'jet', 'tank', 'bike', 'world', 'nature']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = importlib.import_module(n); parts, bones, extra = m.build() if n not in ('world', 'nature') else (*m.build(), dict(label=n, kind='proto', height=5)); pl = getattr(palettes, n.upper())
    if extra.get('kind') != 'proto': parts = [q for p in parts for q in split(p, extra['height'] / 5.2)]
    if extra.get('kind') != 'proto': mount_blaster(parts, bones, extra.pop('gun', (0, -1.30, .95)))
    extra['pal'] = [[*[round(x, 4) for x in pl[k][0]], pl[k][1], pl[k][2], pl[k][3]] for k in PAL]
    finish(n, parts, bones, OUT, extra, ao='each' if n in ('world', 'nature') else True)
    if '--noblend' not in sys.argv and os.environ.get('BLEND'): save_blend(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.blend'), parts, pl, extra.get('kind') != 'proto')
