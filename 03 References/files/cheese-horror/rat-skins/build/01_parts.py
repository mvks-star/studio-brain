# Split the welded base rat into parts (by texture colour + connectivity) and print landmarks.
import bpy, bmesh, os, sys, json
import numpy as np
from mathutils import Vector
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(W, "build", "rat_common.py")).read())
obj, px = load_base(W)
bm = bmesh.new(); bm.from_mesh(obj.data); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.active
# connected components (welded)
comp = {}; cid = 0
for f in bm.faces:
    if f.index in comp: continue
    stack = [f]; comp[f.index] = cid
    while stack:
        c = stack.pop()
        for e in c.edges:
            for n in e.link_faces:
                if n.index not in comp: comp[n.index] = cid; stack.append(n)
    cid += 1
out = {"components": []}
for c in range(cid):
    fs = [f for f in bm.faces if comp[f.index] == c]
    pts = np.array([list(v.co) for f in fs for v in f.verts])
    kinds = {}
    for f in fs:
        u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
        k = classify(sample(px, u, v)); kinds[k] = kinds.get(k, 0) + 1
    out["components"].append({"id": c, "faces": len(fs), "min": pts.min(0).round(2).tolist(), "max": pts.max(0).round(2).tolist(), "kinds": kinds})
out["components"].sort(key=lambda d: -d["faces"])
print("PARTS", json.dumps(out))
