"""The cover's rim test (2026-12-08): the shell's bottom 16 mm, printed alone before the 12-hour shell.

Zach, 12-08: "i guess we can do the rim test". The requirement: the shell lowers straight over the thick floor's sides (152 inside, his
caliper 151 across the floor: 0.5 a side), its rim stands on the floor's bottom lip, its back chin passes the floor's back end (0.5 off it),
and the four side screws pass the wall into the nuts in the floor's lips. What would kill it: it won't go on, it rocks loose, or a side
screw misses its nut. It is the shell itself cut at z 12 (the lips' tops are at 10), turned over as the shell prints (rim up), so it
shrinks and prints its sideways holes the way the shell will. The coupling slots run open down through it, so it comes off the bed as
four pieces, as cut: a front U, a back U and the two side strips (the shell's deck joins them; a closed ring can't pass the axles). The
bench test: each U lowered over its end of the floor (the width, the chin), each strip screwed to its lips (the screws, the rim on the lip).

Frame: the mule fit's (mule_cover). * = picked.   python builds/twin/mule_cover_rim.py [export]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import config
from peg_test import rect, vol
import mule_cover as C
import mule_floor_thick as FT
import mule_body as MB
import hole_walls as HW

TOP = 12.0                     # * the cut: 16 tall from the rim (z -4), past the lips' tops (10) and the side screws (z 4)
A_FLOOR = 151.0                # the floor across its sides, his caliper 12-08 ("A. 151mm"; drawn 151.4)
OUT = os.path.join(config.TWIN_OUT, 'print-mule-cover')


def band():
    return C.shell().intersect(rect(-60, 340, -120, 120, C.Z_RIM - 1.0, TOP))


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += 0 if good else 1
        print('  %-4s %-78s %s' % ('ok' if good else 'FAIL', what, got))
    R = band()
    pcs = R.solids().vals()
    ok("four valid pieces: the coupling slots, open down, cut each side twice (the shell's deck joins them)",
       len(pcs) == 4 and all(p.isValid() for p in pcs), '%d pieces, %s' % (len(pcs), sorted(round(p.BoundingBox().xlen) for p in pcs)))
    ok('control: the band without its slots is one piece', len(R.union(rect(0, 250, -78, -76, C.Z_RIM, TOP)).union(
        rect(0, 250, 76, 78, C.Z_RIM, TOP)).solids().vals()) == 1)
    F = FT.floor()
    v = vol(F, R); g = MB.gap(F, R) if v < 0.001 else 0.0
    ok("its rim stands on the floor's lip (touching, not cutting)", v < 0.01 and g < 0.01, 'gap %.3f, %.3f mm3' % (g, v))
    up = F.intersect(rect(-10, 260, -80, 80, FT.Z_LEDGE + 0.5, 20))
    meas = up.intersect(rect(-10, 260, -A_FLOOR / 2, A_FLOOR / 2, -50, 50))
    gm = MB.gap(meas, R)
    ok("over the floor at his 151, the walls clear its sides, lips and back end by 0.45", gm >= 0.45, 'gap %.2f' % gm)
    v0 = vol(rect(10, 240, -76.1, 76.1, FT.Z_LEDGE + 0.1, FT.Z_TOP), R)
    ok('control: a floor 152.2 across cuts the walls', v0 > 0.01, '%.1f mm3' % v0)
    v1 = vol(up.union(rect(-1.0, 10, -60, 60, FT.Z_LEDGE + 0.5, FT.Z_TOP)), R)
    ok('control: a floor 1 longer at the back hits the chin', v1 > 0.01, '%.1f mm3' % v1)
    sw = C.belly_hardware()['side screws']
    hit = vol(sw, F) + vol(sw, R)
    ok("the side screws and their nuts sit in the band's holes and the lips' slots", hit < 0.05, '%.3f mm3' % hit)
    rx = lambda W_: W_.rotate((0, 0, 0), (1, 0, 0), 90)
    sh = [(x, -C.SIDE_Z, C.PASS, min(sg * C.Y_SIDE, sg * (C.Y_SIDE - C.T)), max(sg * C.Y_SIDE, sg * (C.Y_SIDE - C.T))) for x in C.LIPS for sg in (1, -1)]
    ok("every side hole keeps its wall", not HW.walls(rx(R), sh, "the band's side holes", mouth=0))
    slot = rect(C.LIPS[0] - 0.5, C.LIPS[0] + 0.5, C.Y_SIDE - 3, C.Y_SIDE + 1, -50, 50)
    ok('control: a slot through a side hole breaks it', bool(HW.walls(rx(R.cut(slot)), sh[:1], 'control', mouth=0, quiet=True)))
    bb = R.val().BoundingBox()
    ok("it fits the K2's 300 bed (with 4 to spare)", max(bb.xlen, bb.ylen) <= 296, '%.0f x %.0f x %.0f' % (bb.xlen, bb.ylen, bb.zlen))
    print('%d failed' % bad)
    return bad


def export():
    from export import write_stl, health
    os.makedirs(OUT, exist_ok=True)
    W = band().rotate((0, 0, 0), (1, 0, 0), 180)                       # rim up, as the shell prints (deck down)
    bb = W.val().BoundingBox()
    W = W.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    p = os.path.join(OUT, 'cover_rim_test.stl')
    write_stl(W.val().wrapped, p, lin=0.01, ang=0.1)
    good, msg = health(p)
    print(p, msg, '%.1f cm3' % (W.val().Volume() / 1000))
    return 0 if good else 1


def view():
    """the 3D page: the four pieces on the thick floor, and as they lie on the bed"""
    import json
    pub = os.path.join(OUT, 'rim_view'); os.makedirs(pub, exist_ok=True)
    M = MB.mule()
    R = band()
    data = dict(floor=MB.mesh(FT.floor(), 0.1), screws=MB.mesh(C.belly_hardware()['side screws'], 0.05))
    for i, s in enumerate(sorted(R.solids().vals(), key=lambda s: (s.BoundingBox().ylen < 100, s.BoundingBox().xmin, s.BoundingBox().ymin))):
        data['piece%d' % i] = MB.mesh(cq_wp(s), 0.05)
    for k in ('brackets', 'motors', 'shafts', 'couplings'):
        data[k] = MB.mesh(M[k], 0.2)
    W = R.rotate((0, 0, 0), (1, 0, 0), 180)
    bb = W.val().BoundingBox()
    data['bed'] = MB.mesh(W.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin)), 0.05)
    tpl = open(os.path.join(HERE, 'mule_cover_rim_view_template.html'), encoding='utf-8').read()
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl)
    json.dump(dict(mesh=data), open(os.path.join(pub, 'mule_cover_rim_mesh.json'), 'w'))
    print('wrote', pub, '%.1f MB' % (os.path.getsize(os.path.join(pub, 'mule_cover_rim_mesh.json')) / 1e6))
    return 0


def cq_wp(solid):
    import cadquery as cq
    return cq.Workplane('XY').add(solid)


if __name__ == '__main__':
    a = sys.argv[1:2]
    sys.exit(export() if a == ['export'] else view() if a == ['view'] else check())
