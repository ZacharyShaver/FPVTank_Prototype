"""The Pi box's shelf on the mule, motors inside (B): a first look (2026-11-29). Not for the printer yet.

Why a shelf: in B the motors and their steel brackets take both ends of the floor, and the two pack boxes and two ESC boxes fill the
middle, so the Pi box (74 x 98.5) has no place on the floor and no top takes its four screws (mule_fit.py, 11-27). Zach picked B
("B: brackets inside", 11-29) and "Yes, draw it" for the shelf.

What the robot needs from it (requirement before part):
  - hold the Pi box (205 g with its stack) clear of the rear motors, brackets, wheels and leads, through the mule's drops (15 and 30 cm,
    the gauge drops), a kick, and an upside-down landing (the Pi box is the mule's highest point);
  - leave every pack lid free to lift (a pack swaps by hand), and the leads a way forward from the rear motors to the ESCs;
  - come off with four screws, and keep the Pi box's own screw-down (four M3 x 8 dropped in from inside) as it is.
  What would kill it: a leg snapping at the floor in a drop (L27), the deck or its threads letting the Pi box go upside down, covering a
  pack lid, or blocking the leads. The bench test: the whole mule's drops with the Pi box on it, then upside down and shaken.

The shape (propped, 2026-11-29 night; Zach picked "Rear shelf, propped" after the first look "looks unstable and irritating to print"):
the deck rests on the two rear steel brackets' top edges, 1.5 over the gearboxes, with short lips hanging just outside the brackets'
faces so it can't slide across. In front it stands on two leg boxes (closed tubes, so no wall is a lone post, after L27), one each side
in the strip between the packs' rear ends and the rear brackets; the middle stays open for an ESC box and the rear motors' leads. No
cantilever: steel at the back, the legs at the front. To make room for the legs the mule floor's holes start 7.5 from its front edge
(mule_fit.LAT_X): the packs then reach 1.3 off the front brackets and end at 183.5. The Pi box hangs 9.6 past the floor's rear edge
(the deck 10.6), inside the wheels (which reach 13.6 past). The first look (one leg box across, the deck cantilevered over the motors)
is superseded; shelf(joined=True) builds its legs for the control.

How it goes on: brackets and motors first; the shelf lowered straight down, its lips outside the rear brackets' faces, onto their top
edges; four M3 x 12 from under the floor up into tapped columns in the leg boxes; then the Pi box onto the deck, its four M3 x 8 dropped
in from inside into tapped holes in the deck. Upside down: the shelf hangs on its four feet (the steel only pushes, never holds); the Pi
box on its four screws in the deck's threads.

Frame: the mule fit's (x 0..250 along the floor, y across, z up from the floor's underside, the floor 0..2.6). * = picked.

    python builds/twin/pi_shelf.py          # build, check, export out/print-mule/pi_shelf.stl
    python builds/twin/pi_shelf.py check    # the checks only
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from peg_test import rect, cyl, vol, FLOOR, PITCH
import hole_walls as HW
import mule_fit as MU

TAP = 3.1                      # M3 into bare PLA, tested through 10 mm, vertical (print-on-k2 section 5)
COL_D = 8.0                    # * the tapped columns: 2.45 of wall round the tap
TAP_DEEP = 10.0                # the tap's tested depth; an M3 x 12 bites 9.4 of it after the 2.6 floor
DECK_T = 6.5                   # * the Pi box's M3 x 8 bites 6.2 into it, 0.3 short of the underside
WALL = 3.0                     # * the leg boxes' walls
GAP = 1.0                      # * to the packs in front and the brackets behind
EDGE = 1.0                     # * the deck past the Pi box
LIPS = False                   # 2026-11-29: lips off. The face's top is round and two motor screws sit 30 degrees either side of it,
                               # where the lips were; Zach: "Simple is good with the shelf". The front legs locate it
LIP_T, LIP_GAP, LIP_H = 2.0, 0.3, 8.0   # the lips, kept for LIPS = True
LIP_SKIP = 9.0
PI_R = 3                       # * the Pi box turned so its USB-C and HDMI face forward, its USB-A to one side
M_SHELF = 52.9                 # g: Orca, --draft PLA, 2026-11-29, the propped shelf (1 h 28 m, no supports; the first look was 48.3)

PACK_END = 183.5               # the packs' rear ends with the floor's holes from 7.5 (mule_fit re-pack checks it)
BR_X0 = MU.AX[1] - MU.BR_W / 2                 # 209.8, the rear brackets' front edge
BR_TOP = FLOOR + MU.BR_H                       # 49.6, the rear brackets' tops (the listing's 47 tall): the deck rests on them
BR_OUT = MU.HW                                 # 69.75, their faces' outer side
MOTOR_TOP = MU.OPTS['B']['centre'] + MU.GB_D / 2   # 48.1, the gearboxes' tops, under the deck
LEG_X0, LEG_X1 = PACK_END + GAP, BR_X0 - GAP   # 184.5..208.8
DECK_Z0 = BR_TOP                               # 49.6: on the steel
DECK_Z1 = DECK_Z0 + DECK_T                     # 56.1, the Pi box's bottom
PI_HX, PI_HY = 37.05, 49.25                    # the Pi box's half-sizes along the mule (x) and across (y), turned
PI_X = LEG_X0 + EDGE + PI_HX                   # 222.55
PI_H = 58.2                                    # the Pi box, its bottom to its plugs' tops (brain_planner unit h - 2.6)
DECK_X1 = PI_X + PI_HX + EDGE                  # 260.6
DHW = BR_OUT + 1.0                             # 70.75: the deck reaches over both rear brackets
LEG_Y = (22.0, 52.0)                           # * each leg box across (|y|): the packs' rear ends in front, the middle left open
RIB_Y = 37.5                                   # the feet on the mule floor's hole rows
FEET = [(x, s * RIB_Y) for x in (187.5, 202.5) for s in (1, -1)]       # on the mule floor's lattice (x 7.5 + 15k, y 7.5 + 15k)
PI_SITES = [(PI_X + a, b) for a in (-22.5, 22.5) for b in (-30.0, 30.0)]   # pi_through.SCREWS (+-30, +-22.5), turned
PI_BOX = (PI_X - PI_HX, PI_X + PI_HX, -PI_HY, PI_HY, DECK_Z1, DECK_Z1 + PI_H)
SHELF_BOX = (LEG_X0, DECK_X1, -DHW, DHW, FLOOR, DECK_Z1)
SCREW_L = 12.0                                 # * M3 x 12 from under the floor


def legs(leg_x0=LEG_X0, joined=False):
    """the two leg boxes (closed tubes), or one across the middle (joined: the first look's, the control)"""
    y0, y1 = (0.0, LEG_Y[1]) if joined else LEG_Y
    out = []
    for s in (1, -1):
        ya, yb = sorted((s * y0, s * y1))
        outer = rect(leg_x0, LEG_X1, ya, yb, FLOOR, DECK_Z0 + 0.5)
        inner = rect(leg_x0 + WALL, LEG_X1 - WALL, ya + WALL, yb - WALL, FLOOR - 1, DECK_Z0 - 0.01)
        out.append(outer.cut(inner))
    L = out[0].union(out[1])
    if joined:
        L = L.union(rect(leg_x0, LEG_X1, -1, 1, FLOOR, DECK_Z0 + 0.5))
    return L


def shelf(leg_x0=LEG_X0, deck_z0=DECK_Z0, joined=False, feet=FEET, sites=PI_SITES):
    """the shelf, one part, in the mule frame: the deck on the rear brackets, its lips outside them, the two leg boxes in front"""
    dz1 = deck_z0 + DECK_T
    S = rect(leg_x0, DECK_X1, -DHW, DHW, deck_z0, dz1)
    for s in ((1, -1) if LIPS else ()):                # lips outside each rear bracket's face (off: LIPS)
        ya, yb = sorted((s * (BR_OUT + LIP_GAP), s * DHW))
        for xa, xb in ((BR_X0, MU.AX[1] - LIP_SKIP), (MU.AX[1] + LIP_SKIP, MU.CAP[0])):
            S = S.union(rect(xa, xb, ya, yb, deck_z0 - LIP_H, deck_z0 + 0.5))
    S = S.union(legs(leg_x0, joined))
    box = rect(leg_x0, LEG_X1, -DHW, DHW, FLOOR - 1, dz1 + 1)
    for x, y in feet:                                   # full-height columns: nothing hangs when it prints deck down
        S = S.union(cyl(COL_D, FLOOR, deck_z0 + 0.5, x, y).intersect(box))
    for x, y in feet:
        S = S.cut(cyl(TAP, FLOOR - 1, FLOOR + TAP_DEEP, x, y))
    for x, y in sites:
        S = S.cut(cyl(TAP, deck_z0 - 1, dz1 + 1, x, y))
    return S


def screws():
    """the feet's M3 x 12, heads under the floor; the Pi box's M3 x 8 are pi_through's"""
    import pack_corners as PC
    return PC.union(cyl(2.9, -PC.HEAD_H, SCREW_L, x, y).union(cyl(PC.HEAD_D, -PC.HEAD_H, 0.0, x, y)) for x, y in FEET)


def holes():
    return ([(x, y, TAP, FLOOR, FLOOR + TAP_DEEP) for x, y in FEET] +
            [(x, y, TAP, DECK_Z0, DECK_Z1) for x, y in PI_SITES])


def keep_outs():
    """(2D on the floor, 3D boxes) for the packer: the two leg boxes, the deck and its lips, the Pi box on it"""
    k2 = [(LEG_X0, LEG_X1, LEG_Y[0], LEG_Y[1]), (LEG_X0, LEG_X1, -LEG_Y[1], -LEG_Y[0])]
    k3 = [(LEG_X0, LEG_X1, LEG_Y[0], LEG_Y[1], FLOOR, DECK_Z0), (LEG_X0, LEG_X1, -LEG_Y[1], -LEG_Y[0], FLOOR, DECK_Z0),
          (LEG_X0, DECK_X1, -DHW, DHW, DECK_Z0, DECK_Z1), PI_BOX]           # the lips stand outside the floor
    return k2, k3


def box_of(w):
    b = w.val().BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def drive_solids():
    """B's rear motors, brackets, shafts and wheels, as solids"""
    o, corners = MU.drive('B')
    rear = [c for c in corners if c['x'] > MU.CAP[0] / 2]
    out = []
    for c in rear:
        out += c['bracket'] + c['motor'] + [c['shaft'], c['wheel']]
    return out


def print_part(S):
    """deck down: the deck's top on the bed"""
    P = S.rotate((0, 0, 0), (1, 0, 0), 180)
    b = P.val().BoundingBox()
    return P.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))


def check(quiet=False):
    """each check with its control. Returns the number failed"""
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    S = shelf()
    D = drive_solids()
    hitv = sum(vol(S, cq.Workplane('XY').add(d)) for d in D)
    ok('the shelf clears the rear brackets, motors, shafts and wheels', hitv < 0.01, '%.2f mm3' % hitv)
    low = shelf(deck_z0=MOTOR_TOP - 1.0)
    ok('control: the deck 1 lower than the gearboxes\' tops reads a clash', sum(vol(low, cq.Workplane('XY').add(d)) for d in D) > 1.0)
    o, corners = MU.drive('B'); rear = [c for c in corners if c['x'] > MU.CAP[0] / 2]
    tops = [max(cq.Workplane('XY').add(m).val().BoundingBox().zmax for m in c['motor']) for c in rear]
    gap = DECK_Z0 - max(tops)
    ok('the deck clears the rear gearboxes under it', gap >= 1.0, '%.2f mm' % gap)
    br = max(cq.Workplane('XY').add(b_).val().BoundingBox().zmax for c in rear for b_ in c['bracket'])
    ok('the deck rests on the rear brackets\' tops', abs(DECK_Z0 - br) < 1e-6, 'deck %.2f, brackets %.2f' % (DECK_Z0, br))
    # the motor screws' heads on the brackets' outer faces: six M3 on a 31 circle about the gearbox centre, the top two 30 degrees
    # either side of the top (his photos), button heads 5.7 across and 1.65 proud. Nothing of the shelf may come down to them
    import math
    head_top = MU.OPTS['B']['centre'] + 15.5 * math.cos(math.radians(30)) + 5.7 / 2
    low = min(DECK_Z0, DECK_Z0 - LIP_H if LIPS else DECK_Z0)
    ok('nothing of the shelf comes down to the motor screws\' heads', low - head_top >= 1.0, 'shelf down to %.2f, heads up to %.2f' % (low, head_top))
    ok('control: the first propped shelf\'s lips reach the heads', (DECK_Z0 - LIP_H) - head_top < 1.0, 'lips down to %.2f' % (DECK_Z0 - LIP_H))
    wheel_in = min(c['y_wheel'] - MU.TW_W / 2 for c in rear)
    ok('the deck stays inside the wheels', DHW < wheel_in - 2.0, 'deck to %.2f across, wheels from %.2f' % (DHW, wheel_in))
    # the Pi box on the deck: clear of the wheels; its screw spots on the deck's holes
    pib = rect(*PI_BOX)
    wv = sum(vol(pib, cq.Workplane('XY').add(c['wheel'])) for c in MU.drive('B')[1])
    ok('the Pi box on the deck clears the wheels', wv < 0.01, '%.2f mm3' % wv)
    import pi_through as PI
    turned = [(-y, x) if PI_R == 1 else (y, -x) for x, y in PI.SCREWS]
    spots = sorted((round(PI_X + a, 2), round(b, 2)) for a, b in turned)
    ok('the Pi box\'s four screw spots land on the deck\'s four holes', spots == sorted((round(x, 2), round(y, 2)) for x, y in PI_SITES), str(spots))
    ok('control: the Pi box 7.5 off misses its holes', sorted((round(x + 7.5, 2), y) for x, y in spots) != sorted((round(x, 2), round(y, 2)) for x, y in PI_SITES))
    # every hole keeps its wall
    hb = HW.walls(S, holes(), 'shelf: feet and the Pi box\'s holes', mouth=0.0, quiet=quiet)
    ok('every hole keeps its wall', not hb)
    tight = shelf(leg_x0=LEG_X0 + 1.0)
    ok('control: the leg box 1 shorter in front breaks the front feet\'s walls', bool(HW.walls(tight, holes(), 'control', mouth=0.0, quiet=True)))
    # the middle between the leg boxes stays open (an ESC box, the rear motors' leads), probed for open space
    lane = rect(LEG_X0 - 2, LEG_X1 + 2, -LEG_Y[0] + 1, LEG_Y[0] - 1, FLOOR + 0.5, DECK_Z0 - 0.5)
    ok('the middle between the leg boxes is open, floor to deck', vol(S, lane) < 0.01, '%.2f mm3' % vol(S, lane))
    ok('control: the first look\'s single leg box across reads blocked', vol(shelf(joined=True), lane) > 1.0)
    # the feet on the mule floor's holes: the screws pass the floor's 5.1 holes (the floor's lattice from 7.5)
    ok('the feet sit on the mule floor\'s hole rows', all(abs(((x - MU.LAT_X) / PITCH) - round((x - MU.LAT_X) / PITCH)) < 1e-6 and
                                                       abs(((y - 7.5) / PITCH) - round((y - 7.5) / PITCH)) < 1e-6 for x, y in FEET))
    tail = SCREW_L - FLOOR
    ok('M3 x 12 from under the floor: it bites the tapped column, short of its end', 0.5 <= TAP_DEEP - tail and tail >= 8.0, '%.1f in, %.1f to spare' % (tail, TAP_DEEP - tail))
    pi_tail = 8.0 - 1.8
    ok('the Pi box\'s M3 x 8 bites the deck, short of its underside', DECK_T - pi_tail >= 0.2, '%.1f in, %.1f to spare' % (pi_tail, DECK_T - pi_tail))
    return bad


def main(argv):
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule'); os.makedirs(out, exist_ok=True)
    S = shelf()
    p = os.path.join(out, 'pi_shelf.stl')
    write_stl(print_part(S).val().wrapped, p, lin=0.02, ang=0.2)
    good, msg = health(p)
    print('mesh report:', 'ok' if good else 'BAD', msg)
    bad += not good
    print('volume %.1f cm3' % (S.val().Volume() / 1000))
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
