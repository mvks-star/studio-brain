import bpy, os, numpy as np

root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
crop_dir = os.path.join(root, 'refs', 'crops')

def srgb(a):
    a = np.asarray(a)
    return np.where(a <= 0.0031308, a*12.92, 1.055*np.power(np.clip(a,0,1), 1/2.4)-0.055)*255

for fn in ('sleigh_side.png','sleigh_top.png','sleigh_hero.png'):
    im = bpy.data.images.load(os.path.join(crop_dir, fn), check_existing=False)
    w,h = im.size
    arr = np.array(im.pixels[:], dtype=np.float32).reshape(h,w,4)[::-1,:,:3]
    rgb = srgb(arr).round().astype(np.int32)
    q = (rgb//8)*8
    flat = q.reshape(-1,3)
    vals, counts = np.unique(flat, axis=0, return_counts=True)
    order = np.argsort(counts)[-14:][::-1]
    print('\n', fn, 'size', w, h)
    for i in order:
        print(tuple(vals[i].tolist()), int(counts[i]))
    # approximate non-background mask from corner average
    bg = np.mean(np.concatenate([rgb[:8,:8].reshape(-1,3),rgb[-8:,-8:].reshape(-1,3)]),axis=0)
    mask = np.abs(rgb-bg).sum(axis=2)>45
    ys,xs=np.nonzero(mask)
    print('mask bbox', (int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)), 'area', int(mask.sum()))
    bpy.data.images.remove(im)
