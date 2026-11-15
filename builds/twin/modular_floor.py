"""Does a design work on the modular floor as it is? (K52, 2026-11-15)

Zach, 2026-11-15: the screw pads and their 6.3 holes "break the modular floor design as well ... breaking the modular floor
design is another thing that's been going wrong pretty frequently but i dont know if theres really a good check for it."

The floor is a spec, not a part: a 2.6 plate with 5.1 holes every 15 mm (part_boxes.floor()). A design's floor strip is only
a stand-in for a piece of it. So each design is read against the spec, three ways:
  a  the stand-in has nothing outside the 2.6 slab: no posts, pads, feet, rails or loops (it may leave holes out)
  b  the stand-in lacks no plastic the spec has: no slot, odd-sized hole or hole off the 15 mm grid
  c  no other part (screws, nuts and straps included) meets the spec's plastic or reaches under the floor
All three zero: it drops onto any piece of the real floor.

    python builds/twin/modular_floor.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
from peg_test import rect, vol, FLOOR, PITCH
import part_boxes as BX

TOL = 0.05      # mm3: exact OCC volumes; anything real is far above this


def lattice():
    x, y = BX.PACK_PEGS[0]
    return x % PITCH, y % PITCH


def spec(x0, x1, y0, y1):
    """the real floor's plastic over a box, holes on the grid the pack pegs sit on"""
    ox, oy = lattice()
    F = rect(x0, x1, y0, y1, 0.0, FLOOR)
    i0, i1 = int((x0 - ox) // PITCH) - 1, int((x1 - ox) // PITCH) + 2
    j0, j1 = int((y0 - oy) // PITCH) - 1, int((y1 - oy) // PITCH) + 2
    for i in range(i0, i1):
        for j in range(j0, j1):
            F = BX.through(F, ox + i * PITCH, oy + j * PITCH, 0.0, FLOOR)
    return F


def footprint(stand_in):
    """the stand-in's outline in the slab, filled: what floor it stands for"""
    b = stand_in.val().BoundingBox()
    s = stand_in.intersect(rect(b.xmin - 1, b.xmax + 1, b.ymin - 1, b.ymax + 1, 0.0, FLOOR))
    top = s.faces('>Z').val()
    face = cq.Face.makeFromWires(top.outerWire())
    return cq.Workplane('XY').add(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, -FLOOR))), b


def read(stand_in, parts, label='', quiet=False, allow_under=()):
    """parts: {name: workplane}. allow_under: parts Zach has said may hang under the floor (11-15: "put a nut under the
    floor"); they still may not meet the floor's plastic. Returns (ok, dict of mm3)."""
    fp, b = footprint(stand_in)
    S = spec(b.xmin - 1, b.xmax + 1, b.ymin - 1, b.ymax + 1)
    slab = rect(b.xmin - 1, b.xmax + 1, b.ymin - 1, b.ymax + 1, 0.0, FLOOR)
    out = {}
    out['a: stand-in outside the slab'] = float(stand_in.cut(slab).val().Volume()) if stand_in.cut(slab).vals() else 0.0
    lack = S.intersect(fp).cut(stand_in)
    out['b: spec plastic the stand-in lacks'] = float(lack.val().Volume()) if lack.vals() else 0.0
    under = rect(b.xmin - 50, b.xmax + 50, b.ymin - 50, b.ymax + 50, -60.0, 0.0)
    for k, P in parts.items():
        out['c: %s in the spec floor' % k] = vol(P, S)
        if k not in allow_under:
            out['c: %s under the floor' % k] = vol(P, under)
    ok = all(v < TOL for v in out.values())
    if not quiet:
        print('--- %s: %s' % (label, 'fits the modular floor' if ok else 'BREAKS the modular floor'))
        for k, v in out.items():
            if v >= TOL or not quiet:
                print('  %-52s %9.2f mm3 %s' % (k, v, '' if v < TOL else '<-'))
    return ok, out


def main():
    import pack_stack as PS, pack_screwed as SC, strap_patch as SP
    good = True
    # negative control: the 140 box on a plain strip with its peg holes (what printed 11-14, posts left off)
    hx, hy = PS.IX + PS.POST_T, PS.IY + PS.POST_T
    plain = rect(-hx, hx, -hy, hy, 0.0, PS.RIG_FLOOR).edges('|Z').fillet(PS.RIG_R)
    for x, y in BX.PACK_PEGS:
        plain = BX.through(plain, x, y, 0.0, PS.RIG_FLOOR)
    A = PS.build()
    ok, _ = read(plain, dict(box=A['box'], pack=A['pack'], top=A['top']), 'control: the 140 box on a plain strip')
    good &= ok
    ok, _ = read(A['rig'], dict(box=A['box'], lid=A['lid'], screws=A['screws']), 'the 11-14 rig (posts, screwed lid)')
    good &= not ok
    S = SC.build()
    ok, _ = read(S['strip'], dict(box=S['box'], floor_screws=S['fscrews'], top=S['top'], corner_screws=S['tscrews']), 'the screwed box (pads, hollow 6 mm pegs)')
    good &= not ok
    P = SP.build()
    ok, _ = read(P['patch'], dict(box=P['box'], strap=P['strap']), 'the strap patch (slots, rails)')
    good &= not ok
    print('controls: %s' % ('the plain box passes, the three that broke the floor fail' if good else 'FAIL'))
    return good


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
