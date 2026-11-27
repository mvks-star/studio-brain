import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SKILL = r'C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts'
if SKILL not in sys.path:
    sys.path.insert(0, SKILL)
import lpm
import lpm_kit as kit

P = lpm.Palette([
    ('body_red', '#c82020', 0.0, 0.62),
    ('body_red_dark', '#980008', 0.0, 0.72),
    ('seat_red', '#a90d20', 0.0, 0.62),
    ('seat_red_dark', '#700008', 0.0, 0.78),
    ('gold', '#e8d090', 0.85, 0.28),
    ('gold_dark', '#9a6418', 0.8, 0.38),
    ('background', '#e8e8e8', 0.0, 0.9),
])

OUT = os.path.join(ROOT, 'review')
MODEL = os.path.join(ROOT, 'models')
WORK = os.path.join(ROOT, 'codex_work')
REF = os.path.join(ROOT, 'refs', 'crops')
os.makedirs(OUT, exist_ok=True); os.makedirs(MODEL, exist_ok=True); os.makedirs(WORK, exist_ok=True)

def side_sweep(name, outline, depth, x, color):
    ob = lpm.sweep(name, outline, depth, at=(0,0,0), color=P[color], axis='y')
    lpm.rotate(ob, 90, 'Z', about=(0,0,0))
    lpm.move(ob, x, 0, 0)
    return ob

def arc_side(name, radius, thickness, arc_deg, x, y, z, color='gold', flip=False):
    ob = kit.handle_arc(name, radius, thickness, arc_deg, at=(0,0,0), color=P[color], plane='xz', segments=8, flip=flip)[0]
    lpm.rotate(ob, 90, 'Z', about=(0,0,0))
    lpm.move(ob, x, y, z)
    return ob

def mirrored(ob, name=None):
    m = lpm.mirror_x(ob)
    if name: m.name = name
    return m

def ribbon_from_path(name, path, width, depth, x, color='gold'):
    # Use independent quads per path segment. A single concave cap can be
    # triangulated across the ribbon by Blender's ngon solver, creating the
    # large false gold panels seen in the first hero render.
    out=[]
    for i,((y0,z0),(y1,z1)) in enumerate(zip(path,path[1:])):
        dy,dz=y1-y0,z1-z0; ln=max((dy*dy+dz*dz)**0.5,1e-6); ny,nz=-dz/ln*width,dy/ln*width
        poly=[(y0+ny,z0+nz),(y1+ny,z1+nz),(y1-ny,z1-nz),(y0-ny,z0-nz)]
        out.append(side_sweep('%s_%02d'%(name,i),poly,depth,x,color))
    return out

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z','Y').to_euler()

def material_scene():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 512; sc.render.resolution_y = 512; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    if sc.world is None: sc.world = bpy.data.worlds.new('World')
    sc.world.color = (0.80,0.80,0.80)
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.80,0.80,0.80,1.0)
        bg.inputs['Strength'].default_value = 0.15
    # soft studio lights for the comparison renders
    for o in list(sc.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)
    for i,(az,el,en) in enumerate(((-40,50,3.0),(130,35,1.2),(60,70,0.8))):
        ld=bpy.data.lights.new('SleighKey%d'%i,'SUN'); ld.energy=en; ld.angle=math.radians(8)
        lo=bpy.data.objects.new('SleighKey%d'%i,ld); bpy.context.scene.collection.objects.link(lo)
        lo.rotation_euler=(math.radians(90-el),0,math.radians(az+90))

def camera(name, loc, target, ortho, path):
    sc=bpy.context.scene
    cd=bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cam=bpy.data.objects.get(name) or bpy.data.objects.new(name,cd)
    if not cam.name in sc.collection.objects: sc.collection.objects.link(cam)
    cam.location=loc; cam.data.type='ORTHO'; cam.data.ortho_scale=ortho; look_at(cam,target)
    sc.camera=cam; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    return cam

def load_top(path):
    im=bpy.data.images.load(path, check_existing=False); w,h=im.size
    a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1]
    bpy.data.images.remove(im); return a

def resize(a, h, w):
    yi=np.clip((np.arange(h)*a.shape[0]/h).astype(int),0,a.shape[0]-1)
    xi=np.clip((np.arange(w)*a.shape[1]/w).astype(int),0,a.shape[1]-1)
    return a[yi][:,xi]

def composite(items, out_path, tile_w=275, tile_h=318):
    sheet=np.ones((tile_h,tile_w*len(items),4),dtype=np.float32); sheet[:,:,:3]=0.91; sheet[:,:,3]=1
    for i,(path,label) in enumerate(items):
        a=load_top(path); scale=min((tile_w-8)/a.shape[1],(tile_h-30)/a.shape[0]); nw=max(1,int(a.shape[1]*scale)); nh=max(1,int(a.shape[0]*scale))
        a=resize(a,nh,nw); x=(tile_w-nw)//2+i*tile_w; y=(tile_h-nh)//2
        sheet[y:y+nh,x:x+nw]=a
    im=bpy.data.images.new('sleigh_compare',tile_w*len(items),tile_h,alpha=True); im.pixels=sheet[::-1].ravel().tolist(); im.filepath_raw=out_path; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)

def build_parts():
    lpm.reset(wipe_scene=True)
    parts=[]
    # S-shaped side shell: local x is sled length (Y after rotation), local z is height.
    # Side contour traced from the measured red/gold silhouette (screen x->world Y,
    # screen y->world Z); Z is divided by the later global 1.68 height correction.
    body_outline=[
        (2.75,3.75/1.68),(-1.46,3.68/1.68),(-2.11,3.14/1.68),(-3.11,0.32/1.68),
        (-2.36,0.21/1.68),(-1.25,0.39/1.68),(-0.18,0.86/1.68),(0.61,1.43/1.68),
        (1.11,2.00/1.68),(1.43,2.14/1.68),(1.71,2.86/1.68),(2.29,2.93/1.68),
        (2.54,2.39/1.68),(2.43,1.64/1.68),(2.61,0.89/1.68),(3.04,0.18/1.68),
        (3.43,0.43/1.68),(3.50,0.79/1.68),(3.18,1.29/1.68),(3.04,1.71/1.68),
        (3.07,2.29/1.68),(3.18,2.86/1.68),(3.00,3.39/1.68)
    ]
    body=side_sweep('SleighBody_L',body_outline,3.45,0,'body_red'); parts += [body, mirrored(body)]
    # Curved footprint/deck, sunk into the side shell so no coplanar seam appears.
    deck_outline=[(-1.55,-3.02),(1.55,-3.02),(1.86,-2.70),(1.98,-2.20),(1.98,2.36),(1.82,2.78),(1.52,3.02),(-1.52,3.02),(-1.82,2.78),(-1.98,2.36),(-1.98,-2.20),(-1.86,-2.70)]
    deck=lpm.sweep('SleighDeck',deck_outline,0.28,at=(0,0,0.98),color=P['body_red'],axis='z'); parts.append(deck)
    # Seat cushion and bent back.
    seat=lpm.grid_box('SleighSeat',(2.70,3.05,0.24),at=(0,0.22,1.20),color=P['seat_red'],nx=6,nz=1); parts.append(seat)
    back=lpm.grid_box('SleighSeatBack',(2.70,0.38,1.45),at=(0,1.72,1.20),color=P['seat_red_dark'],nx=6,nz=6); lpm.bend(back,4.4,axis='x'); parts.append(back)
    # Gold side trim follows the S contour on both visible side faces.
    trim_path=[(-3.28,2.20),(-2.72,2.40),(-2.08,2.46),(-1.52,2.18),(-1.14,1.75),(-0.64,1.51),(0.02,1.48),(0.86,1.60),(1.78,1.84),(2.62,2.08),(3.27,2.04)]
    for x in (-1.82,1.82): parts += ribbon_from_path('SleighTrim',trim_path,0.095,0.11,x,'gold')
    # Gold runners: each side is a continuous swept outline with a raised front curl.
    runner=[(y,z+0.72) for y,z in [(-3.58,0.15),(-3.48,0.42),(-3.28,0.74),(-3.02,1.02),(-2.72,1.14),(-2.46,1.02),(-2.34,0.82),(-2.48,0.62),(-2.70,0.58),(-2.90,0.44),(-2.98,0.24),(3.12,0.24),(3.38,0.16),(3.38,0.04),(-3.02,0.04),(-3.42,0.08)]]
    for x in (-2.02,2.02): parts.append(side_sweep('SleighRunner',runner,0.16,x,'gold'))
    # Dark gold undersides add a readable contact edge without flattening the curl.
    under=[(y,z+0.72) for y,z in [(-3.10,0.10),(-2.96,0.20),(3.28,0.11),(3.20,0.04),(-3.08,0.04)]]
    for x in (-2.02,2.02): parts.append(side_sweep('RunnerShadow',under,0.18,x,'gold_dark'))
    # Three top scroll loops per side and two small loops between body and runners.
    for x in (-1.88,1.88):
        for j,(y,z,flip) in enumerate([(-2.30,2.34,False),(-1.34,2.30,True),(-0.25,2.12,False)]):
            parts.append(arc_side('TopScroll',0.34,0.105,230,x,y,z,'gold',flip))
        for j,y in enumerate((-2.16,2.15)):
            parts.append(arc_side('LowScroll',0.24,0.10,225,x,y,0.72,'gold',j%2==0))
    # Four struts under the body and a rear finial curl.
    for x in (-1.78,1.78):
        for y in (-2.25,2.12): parts.append(lpm.prism('RunnerStrut',8,0.095,0.65,at=(x,y,0.28),color=P['gold_dark']))
    parts.append(arc_side('RearFinial',0.26,0.10,210,-1.88,2.65,1.72,'gold',False))
    return parts

def main():
    parts=build_parts()
    # Proportion correction from the measured side/top silhouettes: the reference is taller
    # and slightly wider than the first assembled pass. Scale all raw geometry before finish.
    for p in parts:
        lpm.scale(p, sx=1.15, sz=1.68, about=(0,0,0))
    material_scene()
    # Renders used for gates. Side and top are build views; hero remains held out until this point.
    side_path=os.path.join(OUT,'sleigh_side_build.png')
    top_path=os.path.join(OUT,'sleigh_top_build.png')
    hero_path=os.path.join(OUT,'sleigh_hero_build.png')
    camera('SleighSideCam',(-13,0,2.0),(0,0,1.85),8.70,side_path)
    camera('SleighTopCam',(0,0,14),(0,0,0),9.25,top_path)
    camera('SleighHeroCam',(10,-12,8.0),(0,0,1.2),10.0,hero_path)
    # Compare inside Blender, as required by the hybrid method.
    g={}; exec(open(os.path.join(SKILL,'bl_compare.py'),encoding='utf-8').read(),g)
    cmp_side=g['compare'](os.path.join(REF,'sleigh_side.png'),side_path,WORK,'sleigh_side',parts={'body_red':(200,32,32),'gold':(232,208,144)},ref_tol=40,part_tol=100,fit='height')
    cmp_top=g['compare'](os.path.join(REF,'sleigh_top.png'),top_path,WORK,'sleigh_top',parts={'body_red':(152,0,0),'gold':(232,208,144)},ref_tol=40,part_tol=100,fit='height')
    metrics={'side':cmp_side,'top':cmp_top,'aspect_max':max(abs(cmp_side.get('aspect_diff',9)),abs(cmp_top.get('aspect_diff',9))),'round':1}
    with open(os.path.join(WORK,'sleigh_metrics.json'),'w',encoding='utf-8') as f: json.dump(metrics,f,indent=2)
    composite([(os.path.join(REF,'sleigh_hero.png'),'hero ref'),(hero_path,'our hero'),(os.path.join(REF,'sleigh_side.png'),'side ref'),(side_path,'our side'),(os.path.join(REF,'sleigh_top.png'),'top ref'),(top_path,'our top')],os.path.join(WORK,'sleigh_compare.png'))
    print('[sleigh metrics]',json.dumps(metrics))
    # Finish Roblox objects after comparison; static parts become one mesh per palette cell.
    objs, rep=lpm.finish_roblox('Sled_Sleigh',parts,P,budget=2000,ground=True,keep_parts=False)
    # lpm.export_roblox iterates a stale Blender 5.3 view-layer slot after finish_roblox
    # removes the source parts; select from the live scene objects for the same FBX settings.
    for o in list(bpy.context.scene.objects): o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(MODEL,'Sled_Sleigh.fbx'), use_selection=True,
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             mesh_smooth_type='FACE', axis_forward='-Z', axis_up='Y',
                             object_types={'MESH'}, bake_anim=False)
    # QA and owner review renders use the finished game-ready collection.
    q={}; exec(open(os.path.join(SKILL,'bl_qa.py'),encoding='utf-8').read(),q)
    qa=q['gates']('Sled_SleighGameReady',budget=2000)
    review=q['review']('Sled_SleighGameReady',OUT,'sleigh',size=900,hero_az=-55,hero_el=22,frames=8)
    with open(os.path.join(WORK,'sleigh_qa.json'),'w',encoding='utf-8') as f: json.dump({'finish':rep,'qa':qa,'review':review},f,indent=2)
    # Master blend contains the finished game-ready collection and all camera/render evidence.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODEL,'sleds_r3.blend'))
    print('[sleigh qa]',json.dumps(qa)); print('[sleigh review]',review)

if __name__ == '__main__': main()
