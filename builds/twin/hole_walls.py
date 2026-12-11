"""Hole walls: no hole is broken into by a chamfer, a fillet, a slot, an edge or another cut (Zach, 2026-11-14: "a hole should not be broken
by chafer or other cuts", after the 140 pack box's top came off the printer with holes broken at some corners).

For each hole (x, y, diameter, z0, z1, axis z) a ring of plastic WALL wide round it, over its whole depth, must be all there. The hole's own
mouth chamfer belongs to the hole, so the ring starts MOUTH out from the bore. Anything else that takes plastic out of the ring is a break.

    python builds/twin/hole_walls.py       # runs on every part listed in PARTS, with a control

A library check: import walls() and call it in a part's own check() too.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
from peg_test import cyl, rect, vol, FLOOR
import part_boxes as BX

WALL = 1.0      # * the ring checked round each hole, mm: about two printed lines. Cosmetic parts only since 12-11
WALL_LOAD = 2.0 # a part that takes load: about four printed lines (Zach, 12-11: the cover shield's back holes had 0.6, "larger parts that
                # rely heavy on that will have a very thin piece of plastic that could break"). Pass wall=WALL_LOAD


def ring(x, y, d, z0, z1, mouth=BX.MOUTH, wall=WALL):
    r0 = d / 2 + mouth + 0.02
    return cyl(2 * (r0 + wall), z0, z1, x, y).cut(cyl(2 * r0, z0 - 1, z1 + 1, x, y))


def walls(part, holes, label, wall=WALL, quiet=False, mouth=BX.MOUTH):
    """holes: (x, y, d, z0, z1); mouth: the hole's own chamfer (0 for a plain pilot). Returns the broken ones as (x, y, missing mm3, % of the ring)"""
    bad = []
    for x, y, d, z0, z1 in holes:
        R = ring(x, y, d, z0, z1, mouth=mouth, wall=wall)
        full = R.val().Volume()
        got = vol(part, R)
        miss = full - got
        if miss > 0.02 * full:
            bad.append((x, y, miss, 100 * miss / full))
    if not quiet:
        print('  %-58s %s' % (label, 'whole' if not bad else 'BROKEN at ' + ', '.join('(%.0f, %.1f) %.1f mm3, %.0f %% of the ring' % b for b in bad)))
    return bad


def top_holes(a, b, rim, xs):
    """part_boxes.top_piece's floor holes, over the plate's depth (the ring under it doesn't reach them by design)"""
    z0, z1 = FLOOR + rim, FLOOR + rim + BX.LID_T
    return [(x, y, BX.HOLE, z0, z1) for x, y in BX.grid(xs)]


def main():
    import numpy as np
    import pack_stack as PS
    ok = True
    print('--- the pack stack (2026-11-14, 140 long)')
    xs = np.arange(-60.0, 61.0, 15.0)
    T = PS.pack_top()
    bad = walls(T, top_holes(PS.A_, PS.B_, PS.RIM, xs), 'pack top: its 18 floor holes')
    ok &= not bad
    R = PS.rig_floor()
    bad = walls(R, [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in BX.PACK_PEGS], 'rig floor: the pack\'s peg holes')
    ok &= not bad
    bad = walls(R, [(x, y, PS.PILOT, PS.LID_Z - PS.PILOT_DEEP, PS.LID_Z) for x, y in PS.pilot_xy()], 'rig posts: the M3 tap holes (1.4 of their 1.55)', wall=1.4, mouth=0.0)
    ok &= not bad
    L = PS.lid()
    holes = [(x, y, PS.CLEAR, PS.LID_Z, PS.LID_Z + PS.LID_T) for x, y in PS.pilot_xy()]
    bad = walls(L, holes, 'rig lid: its 3.5 screw holes', mouth=0.0)
    ok &= not bad
    print('--- control')
    r = PS.LID_R; PS.LID_R = 6.0
    cb = walls(PS.lid(), holes, 'control: the printed 11-14 lid (corners R6) breaks its holes', mouth=0.0)
    PS.LID_R = r
    ok &= bool(cb)
    C = T.cut(rect(-61.0, -59.0, 6.0, 14.0, 0.0, 200.0))           # a slot cut through the wall of the hole at (-60, 7.5)
    cb = walls(C, top_holes(PS.A_, PS.B_, PS.RIM, xs), 'control: the top with a slot cut into one hole\'s wall', quiet=False)
    ok &= bool(cb)
    print('hole walls:', 'all whole' if ok else 'SOMETHING BROKEN (or the control failed)')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
