import bpy, os, numpy as np
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def srgb(a): return np.where(a<=0.0031308,a*12.92,1.055*np.power(np.clip(a,0,1),1/2.4)-0.055)*255
for fn in ('Sleigh_side.png','Sleigh_top.png','Sleigh_front.png','Sleigh_back.png'):
    im=bpy.data.images.load(os.path.join(root,'refs','views',fn),check_existing=False)
    w,h=im.size
    a=srgb(np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1,:,:3])
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    red=(r>80)&(r>g*1.30)&(r>b*1.18)
    gold=(r>125)&(g>85)&(b<205)&(r>b*1.10)&(g>b*0.98)
    print('\n',fn,w,h)
    for nm,m in [('red',red),('gold',gold)]:
        ys,xs=np.nonzero(m)
        print(nm,'bbox',tuple(map(int,(xs.min(),ys.min(),xs.max()+1,ys.max()+1))),'area',int(m.sum()))
    bpy.data.images.remove(im)
