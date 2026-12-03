import bpy, bmesh, os
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(W, "build", "rat_common.py")).read())
obj, px = load_base(W)
bm = bmesh.new(); bm.from_mesh(obj.data); bm.faces.ensure_lookup_table()
comp = {}; cid = 0
for f in bm.faces:
    if f.index in comp: continue
    st=[f]; comp[f.index]=cid
    while st:
        c=st.pop()
        for e in c.edges:
            for n in e.link_faces:
                if n.index not in comp: comp[n.index]=cid; st.append(n)
    cid+=1
sizes = {}
for k,v in comp.items(): sizes[v]=sizes.get(v,0)+1
body = max(sizes, key=sizes.get)
pts = np.array([list(v.co) for f in bm.faces if comp[f.index]==body for v in f.verts])
for z in np.arange(3.7, 8.7, 0.25):
    s = pts[(pts[:,2]>=z)&(pts[:,2]<z+0.25)]
    if len(s): print("Z %.2f  x %.2f..%.2f  y %.2f..%.2f  n=%d" % (z, s[:,0].min(), s[:,0].max(), s[:,1].min(), s[:,1].max(), len(s)))
