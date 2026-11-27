import bpy, os, numpy as np
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def srgb(a): return np.where(a<=0.0031308,a*12.92,1.055*np.power(np.clip(a,0,1),1/2.4)-0.055)*255
for fn in ('sleigh_side.png','sleigh_top.png'):
 im=bpy.data.images.load(os.path.join(root,'refs','crops',fn),check_existing=False); w,h=im.size
 a=srgb(np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1,:,:3])
 r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
 red=(r>90)&(r>g*1.35)&(r>b*1.15)
 gold=(r>130)&(g>90)&(b<190)&(r>b*1.12)&(g>b*1.0)
 print('\n',fn,w,h)
 for nm,m in [('red',red),('gold',gold)]:
  ys,xs=np.nonzero(m)
  print(nm,'bbox', (int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)),'area',int(m.sum()))
  # row span bands
  for frac in (0.1,0.25,0.5,0.75,0.9):
   y=int(ys.min()+(ys.max()-ys.min())*frac); xx=np.nonzero(m[y])[0]
   if len(xx): print(' ',round(frac,2),'row',y,'span',int(xx.max()-xx.min()+1))
 bpy.data.images.remove(im)
