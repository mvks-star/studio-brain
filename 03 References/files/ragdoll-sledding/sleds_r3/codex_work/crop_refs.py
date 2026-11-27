import bpy, os

src = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'refs', '02_sleds_6-10.png'))
out = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'refs', 'crops'))
os.makedirs(out, exist_ok=True)
img = bpy.data.images.load(src, check_existing=False)
w, h = img.size
px = list(img.pixels[:])

def crop(name, x0, y0, x1, y1):
    cw, ch = x1-x0, y1-y0
    out_img = bpy.data.images.new(name, cw, ch, alpha=True)
    vals = [0.0] * (cw*ch*4)
    for yy in range(ch):
        sy = h - 1 - (y0 + yy)
        for xx in range(cw):
            sx = x0 + xx
            si = (sy*w + sx)*4
            di = (yy*cw + xx)*4
            vals[di:di+4] = px[si:si+4]
    out_img.pixels = vals
    out_img.filepath_raw = os.path.join(out, name + '.png')
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)

# Sheet 02: five equal columns; sled 9 is fourth column.
x0, x1 = 825, 1100
crop('sleigh_hero', x0, 20, x1, 275)
crop('sleigh_side', x0, 295, x1, 465)
crop('sleigh_top', x0, 450, x1, 768)
# The adjacent rocket's red nose intrudes into the fourth-column side crop by ~20 px.
# Replace only that non-sleigh strip with the crop's neutral background colour.
im2 = bpy.data.images.load(os.path.join(out, 'sleigh_side.png'), check_existing=False)
w2,h2=im2.size; vals=list(im2.pixels[:]); bg=vals[(h2-4)*w2*4 + 4*4: (h2-4)*w2*4 + 4*4+4]
for yy in range(h2):
    for xx in range(22):
        di=(yy*w2+xx)*4; vals[di:di+4]=bg
im2.pixels=vals; im2.filepath_raw=os.path.join(out,'sleigh_side.png'); im2.file_format='PNG'; im2.save(); bpy.data.images.remove(im2)
print('[crop_refs] saved', out, 'source size', w, h)
bpy.data.images.remove(img)
