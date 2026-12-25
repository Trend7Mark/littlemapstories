"""Door-lock explainer: Blender (bpy) scene kit. Usage: python sahne.py <kapi|tel|yuksek|dogru> out.png [samples] [scale%]"""
import bpy, math, sys, random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PINS = [.62, .98, .50, .84, .70]          # lower-pin lengths: the "secret" of this lock
R1, R2, RP, REST = 1.0, 1.5, .27, -.15    # plug, shell, pin radius, resting height without a key

def mat(n, c, r=.5, m=0., emit=0., bump=0., wood=None):
    k = bpy.data.materials.new(n); k.use_nodes = True; nt = k.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    if wood or bump:
        co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); no = nt.nodes.new('ShaderNodeTexNoise')
        mp.inputs['Scale'].default_value = wood or (6, 6, 6); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 5
        nt.links.new(co.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector'])
        if wood:
            ra = nt.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .35; ra.color_ramp.elements[1].position = .68
            ra.color_ramp.elements[0].color = (*[v * .5 for v in c], 1); ra.color_ramp.elements[1].color = (*[min(1, v * 1.25) for v in c], 1)
            nt.links.new(no.outputs[0], ra.inputs[0]); nt.links.new(ra.outputs[0], b.inputs['Base Color'])
        bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump or .15; nt.links.new(no.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
    return k
M = dict(shell=mat('shell', (.10, .17, .30), .38, .75), plug=mat('plug', (.50, .55, .66), .42, .55), key=mat('key', (1., .60, .10), .3, .6), wire=mat('wire', (.78, .80, .84), .26, .95),
         low=mat('low', (1., .24, .03), .35, .2), top=mat('top', (.02, .62, .66), .35, .2), spring=mat('spring', (.75, .77, .8), .25, 1),
         line=mat('line', (.1, 1., .75), .5, 0, 5), bad=mat('bad', (1., .04, .03), .5, 0, 5), door=mat('door', (.36, .15, .06), .55, wood=(1.2, 1.2, .12)),
         iron=mat('iron', (.09, .10, .12), .42, .8), steel=mat('steel', (.6, .63, .68), .3, .95), wall=mat('wall', (.80, .55, .30), .9, bump=.05),
         floor=mat('floor', (.42, .2, .08), .5, wood=(1.5, .15, 1)), stone=mat('stone', (.12, .15, .2), .6, bump=.4), grass=mat('grass', (.03, .10, .05), .9, bump=.6),
         rain=mat('rain', (.55, .75, 1.), .3, 0, 1.2), lamp=mat('lamp', (1., .62, .25), .5, 0, 9), bag=mat('bag', (.62, .42, .22), .9, bump=.2), fruit=mat('fruit', (1., .3, .02), .45), leaf=mat('leaf', (.06, .4, .08), .6), trim=mat('trim', (.75, .72, .65), .6))

def fin(o, m, bev=0., smooth=False):
    o.data.materials.clear(); o.data.materials.append(M[m])
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth: bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=.6); o.select_set(False)
    return o
def box(c, s, m, bev=.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False); return fin(o, m, bev)
def cyl(c, r, d, m, ax='z', bev=0., v=64, r2=None):
    rot = {'z': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0)}[ax]
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=c, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=d, location=c, rotation=rot)
    return fin(bpy.context.object, m, bev, True)
def ball(c, r, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=32, ring_count=16); return fin(bpy.context.object, m, 0, True)
def boo(o, cut, op='DIFFERENCE'):
    d = o.modifiers.new('x', 'BOOLEAN'); d.object = cut; d.operation = op; d.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='x'); bpy.data.objects.remove(cut)
def prism(pts, y0, y1, m, bev=.02):
    n = len(pts); v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new('p'); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    return fin(o, m, bev)
def wire(pts, r, m, cyc=False):
    cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_smooth = True; o = bpy.data.objects.new('w', cu); sc.collection.objects.link(o); cu.materials.append(M[m]); return o
def light(kind, loc, e, col, size=2, aim=(0, 0, 0)):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    elif kind != 'SUN': l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
def cam(loc, aim, lens=50, f=None):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('c', c); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
    if f: c.dof.use_dof = True; c.dof.focus_distance = (Vector(aim) - Vector(loc)).length; c.dof.aperture_fstop = f
def world(c, e): w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e

def lock(pins, key=None, xs=None, L=None):
    """Lock cut open along its length. key: list of heights of the key's top edge."""
    n = len(pins); L = L or n + .6; cx = L / 2 - .1; xs = xs or [i + .7 for i in range(n)]
    sh = cyl((cx, 0, 0), R2, L, 'shell', 'x', v=96); boo(sh, box((cx, 0, 1.6), (L, 1.5, 3.4), 'shell'), 'UNION'); boo(sh, cyl((cx, 0, 0), R1 + .015, L + 1, 'shell', 'x', v=96))
    pl = cyl((cx, 0, 0), R1 - .015, L + .16, 'plug', 'x', v=96); boo(pl, box((cx, 0, -.12), (L + 1, .34, 1.32), 'plug'))
    for i in range(n):
        x = xs[i]; boo(sh, cyl((x, 0, 1.95), RP + .03, 2.4, 'shell')); boo(pl, cyl((x, 0, .5), RP + .03, 1.3, 'plug'))
    for o in (sh, pl): boo(o, box((cx, -5, 0), (30, 10, 30), 'shell'))
    fin(sh, 'shell', .03); fin(pl, 'plug', .02); sh.name, pl.name = 'shell', 'plug'
    for i, l in enumerate(pins):
        x = xs[i]; z = REST if key is None else key[i]; wrong = abs(z + l - 1) > .02
        cyl((x, 0, z + .06), RP * .45, .12, 'low', r2=RP).name = f'low{i}_a'; cyl((x, 0, z + .12 + (l - .13) / 2), RP, l - .13, 'low', bev=.02).name = f'low{i}_b'
        t = z + l + .012; cyl((x, 0, t + .35), RP, .7, 'top', bev=.03).name = f'top{i}'
        a, b = t + .72, 3.1; N = 150; wire([(x + .19 * math.cos(k / N * 14 * math.pi), .19 * math.sin(k / N * 14 * math.pi), a + (b - a) * k / N) for k in range(N + 1)], .035, 'spring').name = f'spring{i}'
    return cx, L
def keyshape(h, x0=-.35):
    p = [(x0, -.70), (x0, .52), (.25, .52)]
    for i, z in enumerate(h):
        x = i + .7; p += [(x - .16, z), (x + .16, z)]
        if i < len(h) - 1: p.append((x + .5, max(z, h[i + 1]) + .16))
    e = len(h) + .2; p += [(e, h[-1] + .1), (e + .28, -.28), (e + .1, -.70)]
    prism(p, -.13, .13, 'key', .025).name = 'key_a'
    prism([(x0 - .28, -.95), (x0 - .28, .78), (x0, .78), (x0, -.95)], -.17, .17, 'key', .04).name = 'key_b'
    b = cyl((x0 - 1.45, 0, -.08), 1.3, .3, 'key', 'y', v=96); boo(b, cyl((x0 - 1.95, 0, -.08), .33, 1, 'key', 'y')); fin(b, 'key', .05); b.name = 'key_c'
def studio():
    for i in range(9): box((-5 + i * 1.9, 3.4, 1), (1.84, .3, 24), 'door', .05)
    world((.16, .26, .45), .55)
    light('AREA', (-3, -7, 7), 900, (1, .86, .68), 3, (2.5, 0, 1)); light('AREA', (9, -5, 1), 380, (.45, .7, 1), 4, (2.5, 0, 1)); light('AREA', (3, 1.5, 7), 260, (1, .75, .5), 2, (3, 1, 1))

S = sys.argv[1]
if S == 'dogru':
    studio(); h = [1 - l for l in PINS]; cx, L = lock(PINS, h); keyshape(h)
    box((cx, -.30, 1), (L + .1, .02, .035), 'line'); cam((1.2, -18.6, 4.2), (2.0, 0, .55), 46, 8)
elif S == 'tek': lock([.7], None, [1.5], 3.2)          # one-pin lock, geometry only
elif S == 'yuksek':
    studio(); l = [.7]; h = [.62]; cx, L = lock(l, h); keyshape(h)
    box((cx, -.30, 1), (L + .1, .02, .03), 'bad'); cam((-1.0, -9.2, 2.3), (.55, 0, 1.0), 50, 4)
elif S == 'tel':
    for i in range(7): box((-5 + i * 1.7, .5, 0), (1.64, .5, 16), 'door', .05)
    b = box((0, .0, 0), (3.6, .9, 4.6), 'iron', .12); boo(b, box((0, -.4, 0), (3.1, 1.2, 4.1), 'iron')); boo(b, box((1.6, -.1, 1.0), (1, .5, .76), 'iron')); fin(b, 'iron', .05)
    bo = box((.95, -.12, 1.0), (3.3, .34, .7), 'steel', .05); boo(bo, box((.15, -.12, .68), (.55, 1, .5), 'steel')); fin(bo, 'steel', .04)
    box((3.1, .1, 1.0), (.7, 1.3, 7), 'trim', .06)
    for r in (.62, .95):                                          # the walls inside an old lock
        wire([(-.05 + r * math.cos(a), -.05, -.65 + r * math.sin(a)) for a in [math.radians(150 + 250 * k / 40) for k in range(41)]], .07, 'low')
    cyl((-.05, .1, -.65), .26, .2, 'steel', 'y', .03)
    wire([(-.05, .1, -.65), (-.05, -1.0, -.65), (-.12, -2.3, -.75), (-.45, -3.0, -1.0), (-1.1, -3.3, -1.5)], .085, 'wire')   # bent wire
    wire([(-.05, -.32, -.65), (.02, -.34, .1), (.13, -.34, .62)], .085, 'wire')
    world((.16, .26, .45), .5); light('AREA', (-4, -7, 6), 850, (1, .84, .64), 2.5); light('AREA', (6, -5, -2), 330, (.4, .65, 1), 4)
    cam((-2.3, -11.5, 2.2), (.35, 0, -.1), 46, 4)
elif S == 'kapi':
    # house cut open: warm room on the left, rainy night on the right, one door between them
    box((-4, 0, -.6), (8, 14, 1.2), 'floor'); box((4.6, 2, -.35), (9.2, 24, .3), 'stone'); box((-4, 6.2, 5), (8, .3, 10.4), 'wall'); box((-4, 6.0, .3), (8, .12, .6), 'trim')
    box((0, 1.3, 2.35), (.3, 2.7, 4.7), 'door', .04); box((0, 4.6, 5), (.42, 3.7, 10.4), 'wall'); box((0, 1.3, 7.4), (.42, 2.9, 5.2), 'wall'); box((0, 1.3, 4.82), (.52, 2.9, .18), 'trim', .02)
    for z in (1.2, 3.4): box((-.17, 1.3, z), (.08, 1.9, 1.5), 'door', .04)
    box((-.27, .75, 2.4), (.12, 1.3, .62), 'iron', .03); cyl((-.44, .25, 2.4), .17, 2.2, 'steel', 'y', .03); cyl((-.66, .75, 2.4), .08, .42, 'steel', 'x', .02); ball((-.9, .75, 2.4), .15, 'steel')
    for y in (.35, 1.15): box((-.42, y, 2.4), (.36, .12, .42), 'iron', .03)
    box((-2.2, 5.0, 1.0), (1.3, .9, .12), 'door', .03); [box((x, 5.0, .5), (.1, .8, .95), 'door') for x in (-2.75, -1.65)]
    cyl((-2.2, 5, 1.35), .09, .6, 'iron'); cyl((-2.2, 5, 1.95), .5, .65, 'lamp', r2=.3)
    light('POINT', (-2.2, 4.4, 2.6), 260, (1, .6, .28), .4); light('AREA', (-3.5, -3, 5), 330, (1, .72, .45), 3, (-.5, 1.5, 2))
    random.seed(4)
    for i in range(26): ball((random.uniform(1.0, 7), random.uniform(7, 10), random.uniform(-.2, 1.3)), random.uniform(.6, 1.2), 'grass')
    for i in range(170):
        x, y, z = random.uniform(.5, 5), random.uniform(-1.5, 7), random.uniform(0, 7.5); wire([(x, y, z), (x - .05, y, z + random.uniform(.25, .5))], .008, 'rain')
    b = box((1.25, .9, .35), (.8, .6, 1.1), 'bag', .03); b.rotation_euler = (0, 0, .3)
    for p in ((1.05, .8, 1.05), (1.35, 1.0, 1.08), (1.95, .3, 0), (2.25, .75, 0), (1.7, -.1, 0)): ball(p, .19, 'fruit')
    for k in range(5): wire([(1.2, .95, .9), (1.2 + .1 * (k - 2), .95, 1.35 + .05 * (k % 2)), (1.2 + .2 * (k - 2), .95, 1.55)], .045, 'leaf')
    world((.03, .06, .16), 1.0); light('AREA', (6, -4, 8), 800, (.35, .55, 1), 4, (1, 1, 1)); light('AREA', (3, 8, 5), 200, (.3, .5, 1), 4, (0, 1, 2))
    cam((-2.7, -8.6, 3.5), (.2, 1.2, 2.2), 42, 5.6)
if sys.argv[2].endswith('.glb'):          # geometry for the three.js version (three/)
    bpy.ops.export_scene.gltf(filepath=sys.argv[2], export_apply=True, export_cameras=False, export_lights=False); sys.exit()
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(sys.argv[3]) if len(sys.argv) > 3 else 48; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; r.threads_mode = 'FIXED'; r.threads = 2; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(sys.argv[4]) if len(sys.argv) > 4 else 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; r.filepath = sys.argv[2]
bpy.ops.render.render(write_still=True)
