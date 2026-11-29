"""(2026-11-21; main env: python m3d_export.py OUTDIR [deflection]) OCC side of the manifold3d trial: the check_snap pairs, exact overlap + time, and each shape tessellated to STL."""
import os, sys, json, time, pathlib
ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file())
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'builds/head-v2/fixes'), str(ROOT / 'builds/head-v2/checks')]
import config
import numpy as np
from kit import *
from build_snap import POSTS, pin_seated
from export import rd
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
OUT = sys.argv[1]; DEF = float(sys.argv[2]) if len(sys.argv) > 2 else 0.005
bp, bm = part('ball_plus'), part('ball_minus')
bp2, bm2 = rd(config.out('ball_plus_snap.brep')), rd(config.out('ball_minus_snap.brep'))
cam = camera(2.5); TOP = 21.2355
trim, full = servo_trimmed(TOP), servo(TOP, parts=True)
solid = lambda d: fuse(d['body'], d['ear_rear'], d['ear_front'])
S = dict(bp=bp, bm=bm, bp2=bp2, bm2=bm2, cam=cam, servo_trim=fuse(*trim.values()), servo_full=fuse(*full.values()),
         st=solid(trim), sf=solid(full), pins=fuse(*[pin_seated(c) for c in POSTS]))
for k, s in S.items():
    BRepMesh_IncrementalMesh(s, DEF, False, 0.1, True); w = StlAPI_Writer(); w.ASCIIMode = False
    w.Write(s, os.path.join(OUT, k + '.stl'))
pairs = [('cam', 'bp2'), ('cam', 'bp'), ('cam', 'servo_trim'), ('cam', 'servo_full'), ('st', 'bp2'), ('sf', 'bp'),
         ('bp2', 'bm2'), ('bp', 'bm'), ('pins', 'bp2'), ('pins', 'bm2')]
res = {}
for a, b in pairs:
    t = time.time(); v = overlap(S[a], S[b]); res[a + '|' + b] = dict(occ=v, occ_s=time.time() - t)
t = time.time(); wf = wb = 0.0
for dy in np.arange(0.0, 24.01, 1.0):
    wf = max(wf, overlap(moved(S['st'], 0, -dy, 0), bp2)); wb = max(wb, overlap(moved(S['sf'], 0, -dy, 0), bp))
res['slide'] = dict(occ=[wf, wb], occ_s=time.time() - t)
json.dump(res, open(os.path.join(OUT, 'occ.json'), 'w'), indent=1)
for k, v in res.items(): print(k, v)
