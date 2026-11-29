"""(2026-11-21; trial venv: python m3d_run.py OUTDIR) manifold3d side of the trial: the same pairs from the exported STLs."""
import os, sys, json, time
import numpy as np, trimesh, manifold3d as m3
D = sys.argv[1]
occ = json.load(open(os.path.join(D, 'occ.json')))
cache, info = {}, {}
def M(k):
    if k not in cache:
        t = time.time()
        tm = trimesh.load(os.path.join(D, k + '.stl'), process=True); tm.merge_vertices()
        man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
        info[k] = dict(status=str(man.status()), tris=len(tm.faces), watertight=bool(tm.is_watertight), vol=man.volume(), load_s=time.time() - t)
        cache[k] = man
    return cache[k]
rows = []
for key, v in occ.items():
    if key == 'slide':
        t = time.time(); wf = wb = 0.0
        for dy in np.arange(0.0, 24.01, 1.0):
            wf = max(wf, (M('st').translate([0, -dy, 0]) ^ M('bp2')).volume()); wb = max(wb, (M('sf').translate([0, -dy, 0]) ^ M('bp')).volume())
        rows.append((key, v['occ'], [wf, wb], v['occ_s'], time.time() - t))
    else:
        a, b = key.split('|'); M(a); M(b)
        t = time.time(); w = (M(a) ^ M(b)).volume(); rows.append((key, v['occ'], w, v['occ_s'], time.time() - t))
for k, i in info.items(): print('%-11s %-22s tris %7d watertight %-5s vol %10.2f load %.2f s' % (k, i['status'], i['tris'], i['watertight'], i['vol'], i['load_s']))
print('%-16s %18s %18s %8s %8s' % ('pair', 'OCC mm3', 'manifold mm3', 'OCC s', 'man s'))
for k, a, b, ta, tb in rows:
    f = lambda x: '/'.join('%.3f' % y for y in x) if isinstance(x, list) else '%.3f' % x
    print('%-16s %18s %18s %8.3f %8.3f' % (k, f(a), f(b), ta, tb))
json.dump(dict(rows=rows, info=info), open(os.path.join(D, 'man.json'), 'w'), indent=1)
