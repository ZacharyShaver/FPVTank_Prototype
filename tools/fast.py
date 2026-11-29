"""Fast overlap volumes with manifold3d (2026-11-21). OCC (`kit.overlap`) stays the reference for anything shipped; this is for
checks that repeat a boolean many times: slide-ins, tilt sweeps, clash scans.

Parity (research/existing-tools/README.md): check_snap's 11 overlaps, controls included, within 0.04 mm³ of OCC, 100-500 times
faster. His parts go in as the STLs he sent (no loss); generated OCC solids are meshed at `DEFLECTION` (0.005 mm: volumes within
0.02 %). A mesh manifold3d won't accept raises: never a silent zero.

    import fast
    m = fast.mesh(shape_or_stl_path)          # cached per object / path
    fast.overlap(a, b)                        # mm³; a, b are OCC shapes, STL paths or Manifolds
    fast.overlap(a, b, move=(0, -3, 0))       # a moved first
    python tools/fast.py                      # the parity test again (needs builds/head-v2/out/)
"""
import os, sys, tempfile
import numpy as np
import trimesh
import manifold3d as m3

DEFLECTION = 0.005
_cache = {}


def _from_stl(path):
    tm = trimesh.load(path, process=True)
    tm.merge_vertices()
    man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
    if man.status() != m3.Error.NoError or (man.volume() <= 0 and len(tm.faces)):
        raise ValueError('manifold3d refused %s: %s' % (path, man.status()))
    return man


def _from_occ(shape, deflection):
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    BRepMesh_IncrementalMesh(shape, deflection, False, 0.1, True)
    fd, path = tempfile.mkstemp(suffix='.stl'); os.close(fd)
    try:
        w = StlAPI_Writer(); w.ASCIIMode = False; w.Write(shape, path)
        return _from_stl(path)
    finally:
        os.remove(path)


def mesh(x, deflection=DEFLECTION):
    """a Manifold from an OCC shape, an STL path or a Manifold"""
    if isinstance(x, m3.Manifold):
        return x
    key = (os.path.abspath(x) if isinstance(x, (str, os.PathLike)) else id(x), deflection)
    if key not in _cache:
        _cache[key] = (x, _from_stl(str(x)) if isinstance(x, (str, os.PathLike)) else _from_occ(x, deflection))
    return _cache[key][1]                      # the shape is kept alongside so its id isn't reused while cached


def overlap(a, b, move=None, deflection=DEFLECTION):
    A = mesh(a, deflection)
    if move is not None:
        A = A.translate(list(map(float, move)))
    return max(0.0, (A ^ mesh(b, deflection)).volume())


if __name__ == '__main__':
    # the parity test: check_snap's pairs, OCC against manifold3d, within 0.1 mm³ (the control rows must stay nonzero)
    import pathlib, time
    sys.path[:0] = [str(p) for p in (pathlib.Path(__file__).resolve().parent,)]
    import config
    ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file())
    sys.path[:0] = [str(ROOT / 'builds/head-v2/fixes'), str(ROOT / 'builds/head-v2/checks')]
    from kit import part, camera, servo, servo_trimmed, fuse, overlap as occ_overlap, moved
    from build_snap import POSTS, pin_seated
    from export import rd
    bp, bm = part('ball_plus'), part('ball_minus')
    bp2, bm2 = rd(config.out('ball_plus_snap.brep')), rd(config.out('ball_minus_snap.brep'))
    cam = camera(2.5); trim, full = servo_trimmed(21.2355), servo(21.2355, parts=True)
    st, sf = fuse(trim['body'], trim['ear_rear'], trim['ear_front']), fuse(full['body'], full['ear_rear'], full['ear_front'])
    pins = fuse(*[pin_seated(c) for c in POSTS])
    pairs = [('camera vs ball_plus (fixed)', cam, bp2), ('camera vs ball_plus (control)', cam, bp),
             ('camera vs servo (control)', cam, fuse(*full.values())), ('servo vs ball_plus (control)', sf, bp),
             ('halves', bp2, bm2), ('pins vs ball_plus', pins, bp2), ('pins vs ball_minus', pins, bm2)]
    bad = 0
    for name, a, b in pairs:
        t = time.time(); o = occ_overlap(a, b); to = time.time() - t
        t = time.time(); f = overlap(a, b); tf = time.time() - t
        ok = abs(o - f) < 0.1; bad += not ok
        print('%-32s OCC %8.3f (%.2f s)  fast %8.3f (%.3f s)  %s' % (name, o, to, f, tf, 'ok' if ok else 'OFF'))
    t = time.time(); w = max(overlap(sf, bp, move=(0, -dy, 0)) for dy in np.arange(0.0, 24.01, 1.0)); tf = time.time() - t
    ok = abs(w - 8.605) < 0.1; bad += not ok
    print('%-32s OCC %8.3f (recorded) fast %8.3f (%.3f s)  %s' % ('servo slide, worst (control)', 8.605, w, tf, 'ok' if ok else 'OFF'))
    print('PARITY', 'PASS' if not bad else 'FAIL (%d off)' % bad)
    sys.exit(1 if bad else 0)
