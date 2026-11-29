"""Insert plate: which hole holds Zach's M3 heat-set inserts, and does an insert hold as well as a nut under the floor? (2026-11-22)

Zach, 2026-11-22, after pressing inserts into a 5.1 peg hole: "its slightly too large. Tester plate it is ... Depending on the size
will it ever really get as strong as just a nut on the outside?" The inserts are the 300 labelled "M3*4*5" that came 2026-11-21
(read as 4 long, 5 across the knurl; not calipered).

The requirement (design-part step 1). If inserts work, a box's screws thread into brass instead of a nut held under the floor, and
brass threads don't wear out with reuse the way PLA ones do (L29). An insert needs a hole a little under its knurl, so melted plastic
flows into the knurl; in the floor's 5.1 it is loose. What would kill it: the insert spins when the screw is tightened, or pulls out
under a load the nut joint would have held. The bench test, the test itself:
  set     soldering iron about 220 C, each insert pressed straight in until flush. Note which sit on the mouth and need the heat,
          and which drop in.
  torque  an M3 x 10 into each, tightened hard with the hex key, then out. Did the insert turn?
  pull    hold the plate, hook the luggage scale under the head of an M3 in the insert, pull straight up to the scale's top or
          until it lets go. Then the same on the nut tab: an M3 down through the tab's 5.1 hole into a nut under it, which is the
          floor's joint today (2.6 plate, 5.1 hole, nut under it). That pair answers his question with his own parts.

    python builds/twin/insert_plate.py       # build, check, write out/print/insert_plate.stl and the page

Frame: the plate x 0..TAB_X1, y 0..W, z up from the bed; holes open upward as they print. * = picked.
"""
import base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, mesh_of, FLOOR
import hole_walls as HW

HOLES = [4.0, 4.2, 4.4, 4.6, 4.8, 5.1]   # * under a 5 mm knurl, up to the floor's 5.1, which he found slightly too large
PITCH = 11.0                    # * hole to hole
X0 = 7.0
W, H = 20.0, 8.0                # * the block: 8 thick, so the insert's 5.5 well keeps 2.5 under it
HOLE_Y = 8.0
DEPTH = 5.5                     # * the insert's well: 4 long by its label, 1.5 for the plastic it pushes down (fits one 5 long too)
PILOT = 3.4                     # * through the rest, so any screw length passes and an insert can be pushed out from under to look
TEXT_H, TEXT_D, TEXT_Y = 3.2, 0.4, 16.0   # * hole size engraved behind each hole: "42" = 4.2
BLOCK_X1 = X0 + PITCH * (len(HOLES) - 1) + 7.0      # 69
TAB_T = FLOOR                   # the nut tab: the floor spec, 2.6 thick with a 5.1 hole
TAB_HOLE = 5.1
TAB_X1 = BLOCK_X1 + 16.0
TAB_X = (BLOCK_X1 + TAB_X1) / 2
INSERT = (5.0, 4.0)             # the insert as the page draws it, from its label (not calipered; nothing here hangs on it)
NUT_AF, NUT_H = 5.5, 2.2        # ISO 4032 across flats; his nuts measure 2.1-2.3 tall (2026-11-20). For the page only

OUT = os.path.join(config.TWIN_OUT, 'print')


def xs():
    return [X0 + PITCH * i for i in range(len(HOLES))]


def plate():
    P = rect(0, BLOCK_X1, 0, W, 0, H).union(rect(BLOCK_X1 - 0.5, TAB_X1, 0, W, 0, TAB_T))
    for x, d in zip(xs(), HOLES):
        P = P.cut(cyl(d, H - DEPTH, H + 1, x, HOLE_Y)).cut(cyl(PILOT, -1, H - DEPTH + 0.01, x, HOLE_Y))
        txt = cq.Workplane('XY').workplane(offset=H - TEXT_D).center(x, TEXT_Y).text(
            '%02d' % round(d * 10), TEXT_H, TEXT_D + 0.5, kind='bold', halign='center', valign='center')
        P = P.cut(txt)
    return P.cut(cyl(TAB_HOLE, -1, TAB_T + 1, TAB_X, W / 2))


def check(P):
    bad = []
    n = len(P.solids().vals()); print('  solids: %d' % n); bad += [] if n == 1 else ['not one solid']
    bb = P.val().BoundingBox()
    print('  plate %.1f x %.1f x %.1f, bottom z %.2f' % (bb.xlen, bb.ylen, bb.zlen, bb.zmin))
    bad += [] if abs(bb.zmin) < 1e-6 and abs(bb.zlen - H) < 1e-6 else ['not on the bed or wrong height']
    for x, d in zip(xs(), HOLES):
        well = vol(P, cyl(d - 0.02, H - DEPTH + 0.05, H - 0.05, x, HOLE_Y))           # plastic in the well: ~0
        pilot = vol(P, cyl(PILOT - 0.02, 0.05, H - DEPTH - 0.05, x, HOLE_Y))          # plastic in the pilot: ~0
        ledge = vol(P, cyl(d - 0.02, H - DEPTH - 0.3, H - DEPTH - 0.05, x, HOLE_Y))   # the well's floor is there to stop the insert
        print('  %.1f well: %.3f mm3 inside, pilot %.3f, floor under it %.2f mm3' % (d, well, pilot, ledge))
        bad += ['%.1f not cut' % d] if well > 0.01 or pilot > 0.01 else []
        bad += ['%.1f has no floor' % d] if ledge < 0.5 else []
    tab = vol(P, cyl(TAB_HOLE - 0.02, 0.05, TAB_T - 0.05, TAB_X, W / 2))
    tab_t = vol(P, rect(TAB_X1 - 2, TAB_X1 - 1, 1, 2, 0, 10))
    print('  nut tab: %.3f mm3 in its 5.1 hole, %.2f thick' % (tab, tab_t))
    bad += [] if tab < 0.01 and abs(tab_t - TAB_T) < 1e-3 else ['nut tab']
    # control for the cut check: an uncut well must read plastic inside
    blank = rect(0, BLOCK_X1, 0, W, 0, H)
    c = vol(blank, cyl(HOLES[0] - 0.02, H - DEPTH + 0.05, H - 0.05, xs()[0], HOLE_Y))
    print('  control, an uncut block: %.1f mm3 in the 4.0 well -> %s' % (c, 'caught' if c > 0.01 else 'MISSED'))
    bad += [] if c > 0.01 else ['cut control']
    # every hole keeps its wall (no chamfer: an insert wants a plain mouth)
    holes = [(x, HOLE_Y, d, H - DEPTH, H) for x, d in zip(xs(), HOLES)] + [(TAB_X, W / 2, TAB_HOLE, 0.0, TAB_T)]
    bad += ['hole wall'] if HW.walls(P, holes, 'insert wells and the nut tab hole', mouth=0.0) else []
    slot = P.cut(rect(xs()[-1] - 0.4, xs()[-1] + 0.4, HOLE_Y, W + 1, H - 4, H + 1))
    ctl = HW.walls(slot, holes[len(HOLES) - 1:len(HOLES)], 'control: a slot cut into the 5.1 well', mouth=0.0)
    bad += [] if ctl else ['hole wall control missed']
    print('CHECK', 'PASS' if not bad else 'FAIL: ' + ', '.join(bad))
    return bad


def hardware():
    """for the page only: an insert over each well, a screw in the tab with its nut under it"""
    ins = [cyl(INSERT[0], 0, INSERT[1], x, HOLE_Y).cut(cyl(3.0, -1, INSERT[1] + 1, x, HOLE_Y)).translate((0, 0, H + 3)) for x in xs()]
    nut = (cq.Workplane('XY').workplane(offset=-NUT_H).center(TAB_X, W / 2).polygon(6, NUT_AF / np.cos(np.pi / 6)).extrude(NUT_H)
           .cut(cyl(3.0, -NUT_H - 1, 1, TAB_X, W / 2)))
    screw = cyl(3.0, -NUT_H - 0.5, TAB_T + 0.01, TAB_X, W / 2).union(cyl(5.7, TAB_T, TAB_T + 1.65, TAB_X, W / 2))
    return ins, nut, screw


def page(P):
    T = lambda w, c, k, n: dict(k=k, name=n, color=c, **dict(zip(('v', 'f'), [base64.b64encode(a.tobytes()).decode() for a in mesh_of(w, 0.03)])))
    ins, nut, screw = hardware()
    items = [T(P, 0x9aa7b4, 'plate', 'Plate')]
    items += [T(w, 0xc9a227, 'ins', 'Inserts (over their wells)') for w in ins]
    items += [T(nut, 0x55606a, 'nut', 'Screw and nut (the floor joint)'), T(screw, 0x2b2f33, 'nut', 'Screw and nut (the floor joint)')]
    html = open(os.path.join(HERE, 'insert_plate_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';')
    p = os.path.join(config.TWIN_OUT, 'insert_plate_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.2f MB)' % (p, len(html) / 1e6))
    return p


if __name__ == '__main__':
    P = plate()
    bad = check(P)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'insert_plate.stl'); write_stl(P.val().wrapped, p); print('  insert_plate:', health(p))
    page(P)
    sys.exit(1 if bad else 0)
