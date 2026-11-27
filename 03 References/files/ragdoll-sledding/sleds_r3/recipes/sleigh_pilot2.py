import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SKILL = r'C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts'
if SKILL not in sys.path:
    sys.path.insert(0, SKILL)
import lpm
import lpm_kit as kit

# Pilot 2 is a clean recipe. The dimensions below come from the four supplied
# 1024 px orthographic views, not from the prior pilot recipe.
P = lpm.Palette([
    ('body_red', '#c82020', 0.0, 0.62),
    ('body_red_dark', '#980008', 0.0, 0.76),
    ('seat_red', '#ad1025', 0.0, 0.60),
    ('seat_red_dark', '#700008', 0.0, 0.78),
    ('gold', '#e8d090', 0.82, 0.25),
    ('gold_dark', '#9a6418', 0.78, 0.38),
])
OUT = os.path.join(ROOT, 'review')
MODEL = os.path.join(ROOT, 'models')
WORK = os.path.join(ROOT, 'codex_work')
REFV = os.path.join(ROOT, 'refs', 'views')
REFC = os.path.join(ROOT, 'refs', 'crops')
os.makedirs(OUT, exist_ok=True); os.makedirs(MODEL, exist_ok=True); os.makedirs(WORK, exist_ok=True)

def side_sweep(name, screen_outline, depth, x, color):
    # Camera from -X has -Y on screen-right. Convert screen s to world y=-s.
    outline = [(-s, z) for s, z in screen_outline]
    ob = lpm.sweep(name, outline, depth, at=(x, 0, 0), color=P[color], axis='y')
    lpm.rotate(ob, 90, 'Z', about=(x, 0, 0))
    return ob

def side_ribbon(name, path, width, depth, x, color='gold'):
    out = []
    for i, ((s0, z0), (s1, z1)) in enumerate(zip(path, path[1:])):
        ds, dz = s1 - s0, z1 - z0
        ln = max((ds * ds + dz * dz) ** 0.5, 1e-6)
        ns, nz = -dz / ln * width, ds / ln * width
        poly = [(s0 + ns, z0 + nz), (s1 + ns, z1 + nz),
                (s1 - ns, z1 - nz), (s0 - ns, z0 - nz)]
        out.append(side_sweep(f'{name}_{i:02d}', poly, depth, x, color))
    return out

def side_arc(name, radius, thickness, arc_deg, x, screen_s, z, color='gold', flip=False):
    # handle_arc plane xz becomes world yz after +90° Z. Its origin is moved
    # to y=-screen_s so the side-view position is explicit.
    ob = kit.handle_arc(name, radius, thickness, arc_deg, at=(0, 0, 0),
                        color=P[color], plane='xz', segments=5, flip=flip)[0]
    lpm.rotate(ob, 90, 'Z', about=(0, 0, 0))
    lpm.move(ob, 0, -screen_s, z)
    return ob

def front_arc(name, radius, thickness, arc_deg, x, y, z, color='gold', flip=False):
    ob = kit.handle_arc(name, radius, thickness, arc_deg, at=(0, 0, 0),
                        color=P[color], plane='xz', segments=5, flip=flip)[0]
    lpm.move(ob, x, y, z)
    return ob

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def scene_setup():
    sc = bpy.context.scene
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    sc.render.resolution_x = 1024; sc.render.resolution_y = 1024; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    sc.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in {i.name for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items} else sc.view_settings.look
    if sc.world is None: sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.80, 0.80, 0.80, 1.0)
        bg.inputs['Strength'].default_value = 0.22
    for o in list(sc.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)
    for i, (az, el, energy) in enumerate(((-35, 55, 4.0), (120, 35, 1.5), (35, 75, 0.8))):
        ld = bpy.data.lights.new(f'SleighPilot2_Key{i}', 'AREA')
        ld.energy = energy * 450; ld.shape = 'DISK'; ld.size = 5.0
        lo = bpy.data.objects.new(f'SleighPilot2_Key{i}', ld); sc.collection.objects.link(lo)
        lo.location = (math.cos(math.radians(az)) * 8, math.sin(math.radians(az)) * 8, 8)
        look_at(lo, (0, 0, 1.7))

def render_cam(name, loc, target, ortho, path):
    sc = bpy.context.scene
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cam = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.location = loc; cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    look_at(cam, target); sc.camera = cam; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def build_parts():
    lpm.reset(wipe_scene=True)
    parts = []

    # Side mask trace: 7.50 stud length x 4.20 stud height. The points follow
    # the red S-panel from the supplied side view; front is positive screen s.
    body = [
        (-2.52, 0.66), (-2.82, 1.05), (-2.98, 2.55), (-2.98, 3.42),
        (-2.72, 3.72), (-2.32, 3.76), (-1.78, 3.45), (-1.18, 3.08),
        (-0.48, 2.80), (0.24, 2.72), (0.72, 2.55), (0.98, 2.14),
        (1.10, 1.62), (1.28, 1.24), (1.68, 1.16), (2.04, 1.36),
        (2.16, 1.84), (2.10, 2.38), (2.08, 2.92), (2.22, 3.30),
        (2.38, 3.40), (2.30, 2.96), (2.18, 2.60), (2.20, 2.10),
        (2.35, 1.55), (2.40, 1.14), (2.22, 0.82), (2.05, 0.66),
    ]
    for x, tag in ((-1.66, 'L'), (1.66, 'R')):
        parts.append(side_sweep(f'SleighBody_{tag}', body, 0.25, x, 'body_red'))

    # Curved floor/deck: the top view anchor is width 3.94 / length 7.50.
    footprint = [
        (-1.42, -3.00), (1.42, -3.00), (1.68, -2.75), (1.78, -2.25),
        (1.67, -1.40), (1.58, 0.0), (1.68, 1.45), (1.79, 2.22),
        (1.68, 2.62), (1.42, 2.86), (-1.42, 2.86), (-1.68, 2.62),
        (-1.79, 2.22), (-1.68, 1.45), (-1.58, 0.0), (-1.67, -1.40),
        (-1.78, -2.25), (-1.68, -2.75),
    ]
    parts.append(lpm.sweep('SleighFloor', footprint, 0.26, at=(0, 0, 0.90), color=P['body_red_dark'], axis='z'))
    # Broad rear panel is deliberately separate so the back reference reads red.
    rear = lpm.grid_box('SleighRearPanel', (3.28, 0.24, 2.65), at=(0, 2.58, 1.05), color=P['body_red_dark'], nx=8, nz=6)
    lpm.bend(rear, 7.0, axis='x'); parts.append(rear)

    # Gold trim follows the measured S upper edge and lower body edge.
    upper = [(-3.02, 3.58), (-2.55, 3.88), (-1.78, 3.47), (-1.15, 3.08),
             (-0.45, 2.78), (0.30, 2.72), (0.85, 2.50), (1.08, 2.12),
             (1.25, 1.56), (1.63, 1.19), (2.10, 1.18), (2.48, 1.42),
             (2.62, 1.90), (2.58, 2.48), (2.58, 2.92), (2.82, 3.28)]
    lower = [(-2.78, 0.70), (-1.70, 0.61), (-0.55, 0.60), (0.65, 0.60),
             (1.70, 0.60), (2.35, 0.76), (2.62, 1.02)]
    for x in (-1.80, 1.80):
        parts += side_ribbon('BodyTrimUpper', upper, 0.115, 0.12, x, 'gold')
        parts += side_ribbon('BodyTrimLower', lower, 0.105, 0.12, x, 'gold')

    # Back and front crest curls on the side profile.
    for x in (-1.82, 1.82):
        parts.append(side_arc('BackCrestCurl', 0.39, 0.13, 255, x, -2.82, 3.36, 'gold', False))
        parts.append(side_arc('FrontCrestCurl', 0.35, 0.13, 245, x, 2.72, 3.18, 'gold', True))

    # Runner trace: rail + large front curl at screen-right, with a small rear lift.
    runner = [
        (-3.68, 0.12), (-3.60, 0.34), (-3.40, 0.48), (-3.18, 0.43),
        (-3.00, 0.24), (2.82, 0.18), (3.22, 0.20), (3.47, 0.36),
        (3.61, 0.66), (3.64, 0.98), (3.55, 1.28), (3.37, 1.54),
        (3.10, 1.68), (2.83, 1.60), (2.68, 1.40), (2.75, 1.22),
        (2.93, 1.15), (3.08, 1.26), (3.11, 1.42), (3.00, 1.52),
        (2.90, 1.44), (2.94, 1.34), (3.03, 1.35), (3.07, 1.42),
        (3.02, 1.51), (2.86, 1.64), (2.64, 1.66), (2.50, 1.52),
        (2.58, 1.30), (2.78, 1.16), (3.00, 1.08), (3.24, 0.96),
        (3.36, 0.70), (3.24, 0.42), (2.92, 0.26), (-3.20, 0.26),
        (-3.52, 0.22), (-3.68, 0.12),
    ]
    for x in (-1.82, 1.82):
        parts.append(side_sweep('GoldRunner', runner, 0.18, x, 'gold'))
        under = [(-3.32, 0.12), (-2.75, 0.10), (2.85, 0.10), (3.25, 0.16), (3.05, 0.22), (-3.32, 0.22)]
        parts.append(side_sweep('RunnerUnderside', under, 0.20, x, 'gold_dark'))

    # Three scroll chains per side under the body, as required by the side ref.
    for x in (-1.94, 1.94):
        for i, (s, z, flip) in enumerate(((-2.15, 0.52, False), (-0.35, 0.49, True), (1.55, 0.49, False))):
            parts.append(side_arc(f'UnderScroll_{i}', 0.30, 0.105, 235, x, s, z, 'gold', flip))
        # The large front runner curl is the signature; the small side loops
        # below the body carry the repeated scroll rhythm without over-budgeting.

    # Supports and cross bars.
    for x in (-1.80, 1.80):
        for y in (-2.25, 1.95):
            parts.append(lpm.prism('RunnerStrut', 8, 0.12, 0.62, at=(x, y, 0.24), color=P['gold_dark']))
    parts.append(lpm.grid_box('BackCrossBar', (3.15, 0.14, 0.14), at=(0, 2.65, 0.40), color=P['gold_dark'], nx=8, nz=1))
    parts.append(lpm.grid_box('LowerCrossBar', (3.10, 0.14, 0.14), at=(0, 0.45, 0.48), color=P['gold_dark'], nx=8, nz=1))

    # Seat cushion and bent back cushion.
    seat = lpm.grid_box('SeatCushion', (2.45, 2.70, 0.30), at=(0, 0.55, 1.22), color=P['seat_red'], nx=8, nz=2)
    lpm.bend(seat, 9.0, axis='z'); parts.append(seat)
    back = lpm.grid_box('SeatBackCushion', (2.55, 0.34, 1.60), at=(0, 2.00, 1.22), color=P['seat_red_dark'], nx=8, nz=6)
    lpm.bend(back, 6.5, axis='x'); parts.append(back)

    # Front gold roll across the front panel with curled end plates.
    roll = lpm.prism('FrontGoldRoll', 12, 0.27, 3.25, at=(0, 0, -1.625), color=P['gold'], rotate=0)
    lpm.rotate(roll, 90, 'Y', about=(0, 0, 0)); lpm.move(roll, 0, -2.88, 2.72); parts.append(roll)
    for x, flip in ((-1.60, False), (1.60, True)):
        parts.append(front_arc('FrontRollCurl', 0.32, 0.12, 230, x, -2.90, 2.72, 'gold', flip))

    return parts

def composite(paths, out_path, tile_w=275, tile_h=318):
    sheet = np.ones((tile_h, tile_w * len(paths), 4), dtype=np.float32)
    sheet[:, :, :3] = 0.88; sheet[:, :, 3] = 1.0
    for i, path in enumerate(paths):
        im = bpy.data.images.load(path, check_existing=False); w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
        bpy.data.images.remove(im)
        scale = min((tile_w - 8) / w, (tile_h - 8) / h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        yi = np.clip((np.arange(nh) * h / nh).astype(int), 0, h - 1)
        xi = np.clip((np.arange(nw) * w / nw).astype(int), 0, w - 1)
        a = a[yi][:, xi]
        x = (tile_w - nw) // 2 + i * tile_w; y = (tile_h - nh) // 2
        if a.shape[2] == 4:
            alpha = a[:, :, 3:4]; sheet[y:y+nh, x:x+nw, :3] = a[:, :, :3] * alpha + sheet[y:y+nh, x:x+nw, :3] * (1-alpha)
        else: sheet[y:y+nh, x:x+nw] = a
    im = bpy.data.images.new('sleigh_compare_pilot2', tile_w * len(paths), tile_h, alpha=True)
    im.pixels = sheet[::-1].ravel().tolist(); im.filepath_raw = out_path; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)

def main():
    parts = build_parts(); scene_setup()
    # Material renders matched to the supplied view orientation, for the owner sheet.
    side_render = os.path.join(OUT, 'sleigh_side_build.png')
    top_render = os.path.join(OUT, 'sleigh_top_build.png')
    front_render = os.path.join(OUT, 'sleigh_front_build.png')
    back_render = os.path.join(OUT, 'sleigh_back_build.png')
    hero_render = os.path.join(OUT, 'sleigh_hero_build.png')
    render_cam('Pilot2SideCam', (-14, 0, 2.1), (0, 0, 2.1), 8.90, side_render)
    render_cam('Pilot2TopCam', (0, 0, 15), (0, 0, 0), 8.90, top_render)
    render_cam('Pilot2FrontCam', (0, -14, 2.1), (0, 0, 2.1), 5.15, front_render)
    render_cam('Pilot2BackCam', (0, 14, 2.1), (0, 0, 2.1), 5.15, back_render)
    render_cam('Pilot2HeroCam', (9.5, -11.0, 7.0), (0, 0, 1.8), 9.0, hero_render)

    # Delivery collection and FBX are created only after the reference renders exist.
    objs, finish_report = lpm.finish_roblox('Sled_Sleigh', parts, P, budget=2000, ground=True, keep_parts=False)
    for o in list(bpy.context.scene.objects): o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(MODEL, 'Sled_Sleigh.fbx'), use_selection=True,
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             mesh_smooth_type='FACE', axis_forward='-Z', axis_up='Y',
                             object_types={'MESH'}, bake_anim=False)

    q = {}; exec(open(os.path.join(SKILL, 'bl_qa.py'), encoding='utf-8').read(), q)
    gate_dir = os.path.join(WORK, 'pilot2_gate_r3')
    os.makedirs(gate_dir, exist_ok=True)
    q['ortho_views']('Sled_SleighGameReady', gate_dir, 'sleigh', views=('side','top','front','back'), size=1024, side_from='-X')
    c = {}; exec(open(os.path.join(SKILL, 'bl_compare.py'), encoding='utf-8').read(), c)
    part_colors = {'red': (200, 32, 32), 'gold': (232, 208, 144)}
    refs = {'side':'Sleigh_side.png','top':'Sleigh_top.png','front':'Sleigh_front.png','back':'Sleigh_back.png'}
    comp = {}
    for view, fn in refs.items():
        comp[view] = c['compare'](os.path.join(REFV, fn), os.path.join(gate_dir, f'sleigh_{view}.png'), WORK, f'pilot2_{view}_r3', parts=part_colors, ref_tol=55, part_tol=110, fit='height')
    qa = q['gates']('Sled_SleighGameReady', budget=2000)
    review = q['review']('Sled_SleighGameReady', OUT, 'sleigh', size=900, hero_az=-55, hero_el=22, frames=8)
    composite([os.path.join(REFC, 'sleigh_hero.png'), hero_render,
               os.path.join(REFV, 'Sleigh_side.png'), side_render,
               os.path.join(REFV, 'Sleigh_top.png'), top_render,
               os.path.join(REFV, 'Sleigh_front.png'), front_render],
              os.path.join(WORK, 'sleigh_compare.png'))
    metrics = {'round': 3, 'comparisons': comp, 'qa': qa, 'finish': finish_report, 'review': review,
               'aspect_diff_max': max(abs(float(v.get('aspect_diff', 9))) for v in comp.values())}
    with open(os.path.join(WORK, 'sleigh_metrics.json'), 'w', encoding='utf-8') as f: json.dump(metrics, f, indent=2, default=str)
    with open(os.path.join(WORK, 'sleigh_qa.json'), 'w', encoding='utf-8') as f: json.dump({'finish': finish_report, 'qa': qa, 'review': review}, f, indent=2, default=str)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODEL, 'sleds_r3.blend'))
    print('[pilot2 metrics]', json.dumps(metrics, default=str))

if __name__ == '__main__':
    main()
